"""Contenu versionné et progression du parcours vers l’alternance."""
from decimal import Decimal, ROUND_HALF_UP

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models, transaction
from django.db.models import Q
from django.utils import timezone

from comptes.models import Centre, Utilisateur


class ConfigurationParcoursCentre(models.Model):
    """Réglage d’activation du parcours pour un centre CFA."""

    centre = models.OneToOneField(
        Centre,
        on_delete=models.CASCADE,
        related_name="configuration_parcours",
        verbose_name="centre",
    )
    est_actif = models.BooleanField(
        "parcours actif",
        default=True,
        help_text="La désactivation suspend l’accès stagiaire sans supprimer les contenus ni les résultats.",
    )
    modifie_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="configurations_parcours_modifiees",
        null=True,
        blank=True,
        verbose_name="modifié par",
    )
    date_modification = models.DateTimeField("date de modification", auto_now=True)

    class Meta:
        verbose_name = "configuration du parcours par centre"
        verbose_name_plural = "configurations du parcours par centre"

    def __str__(self):
        etat = "actif" if self.est_actif else "suspendu"
        return f"Parcours {etat} — {self.centre.nom}"


class ParcoursCentre(models.Model):
    """Parcours nommé d’un centre ; chaque parcours possède son historique de versions."""

    class Structure(models.TextChoices):
        STANDARD = "standard", "Socle recherche d’alternance"
        LIBRE = "libre", "Parcours vierge indépendant"

    centre = models.ForeignKey(
        Centre,
        on_delete=models.PROTECT,
        related_name="parcours",
        verbose_name="centre",
    )
    nom = models.CharField("nom du parcours", max_length=160)
    description = models.TextField(
        "présentation du parcours",
        blank=True,
        max_length=1200,
        help_text="Explique l’objectif du parcours et à qui il s’adresse pour aider le stagiaire à choisir.",
    )
    structure = models.CharField(
        "structure du parcours",
        max_length=12,
        choices=Structure.choices,
        default=Structure.STANDARD,
    )
    date_creation = models.DateTimeField("date de création", auto_now_add=True)

    class Meta:
        ordering = ["centre__nom", "nom"]
        constraints = [
            models.UniqueConstraint(fields=["centre", "nom"], name="uniq_parcours_centre_nom"),
        ]
        verbose_name = "parcours CFA"
        verbose_name_plural = "parcours CFA"

    def __str__(self):
        return f"{self.nom} — {self.centre.nom}"


class VersionParcours(models.Model):
    class Statut(models.TextChoices):
        BROUILLON = "brouillon", "Brouillon"
        PUBLIEE = "publiee", "Publiée"
        ARCHIVEE = "archivee", "Archivée"

    centre = models.ForeignKey(
        Centre,
        on_delete=models.PROTECT,
        related_name="versions_parcours",
        verbose_name="centre",
    )
    parcours = models.ForeignKey(
        ParcoursCentre,
        on_delete=models.PROTECT,
        related_name="versions",
        verbose_name="parcours",
    )
    numero = models.PositiveIntegerField("numéro de version")
    statut = models.CharField(
        "statut",
        max_length=12,
        choices=Statut.choices,
        default=Statut.BROUILLON,
    )
    est_courante = models.BooleanField("version courante", default=False)
    cree_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="versions_parcours_creees",
        null=True,
        blank=True,
        verbose_name="créée par",
    )
    date_creation = models.DateTimeField("date de création", auto_now_add=True)
    date_publication = models.DateTimeField("date de publication", null=True, blank=True)

    class Meta:
        ordering = ["parcours__centre__nom", "parcours__nom", "-numero"]
        constraints = [
            models.UniqueConstraint(
                fields=["parcours", "numero"],
                name="uniq_version_parcours_numero",
            ),
            models.UniqueConstraint(
                fields=["parcours"],
                condition=Q(est_courante=True),
                name="uniq_vparcours_parcours_current",
            ),
        ]
        verbose_name = "version de parcours"
        verbose_name_plural = "versions de parcours"

    def __str__(self):
        return f"{self.parcours.nom} — v{self.numero} ({self.get_statut_display()})"

    def clean(self):
        super().clean()
        if self.parcours_id and self.centre_id and self.parcours.centre_id != self.centre_id:
            raise ValidationError({"parcours": "Le parcours doit appartenir au centre de la version."})
        if self.est_courante and self.statut != self.Statut.PUBLIEE:
            raise ValidationError({
                "est_courante": "Seule une version publiée peut être la version courante."
            })

    def publier(self):
        """Publie cette version complète et archive l’ancienne version courante."""
        etapes = self.etapes.prefetch_related("objectifs__questions_qcm")
        if self.parcours.structure == ParcoursCentre.Structure.STANDARD:
            codes_requis = set(EtapeParcours.Code.values)
            codes_presents = set(etapes.values_list("code", flat=True))
            if not codes_requis.issubset(codes_presents):
                raise ValidationError(
                    "La version doit contenir les quatre étapes communes avant publication."
                )
        else:
            if not etapes.exists():
                raise ValidationError(
                    "Ajoute au moins une étape à ce parcours vierge avant publication."
                )
            if any(not etape.objectifs.exists() for etape in etapes):
                raise ValidationError(
                    "Chaque étape du parcours vierge doit contenir au moins un objectif pédagogique."
                )
        objectifs_incomplets = [
            objectif.titre
            for etape in etapes
            for objectif in etape.objectifs.all()
            if not objectif.questions_qcm.exists()
        ]
        if objectifs_incomplets:
            raise ValidationError(
                "Chaque objectif doit avoir au moins une question de QCM avant publication : "
                + ", ".join(objectifs_incomplets)
            )
        with transaction.atomic():
            VersionParcours.objects.filter(
                parcours=self.parcours,
                est_courante=True,
            ).exclude(pk=self.pk).update(
                est_courante=False,
                statut=self.Statut.ARCHIVEE,
            )
            self.statut = self.Statut.PUBLIEE
            self.est_courante = True
            self.date_publication = timezone.now()
            self.full_clean()
            self.save()

    def save(self, *args, **kwargs):
        if self.centre_id and not self.parcours_id:
            self.parcours, _ = ParcoursCentre.objects.get_or_create(
                centre_id=self.centre_id,
                nom="Parcours vers l’alternance",
            )
        self.full_clean()
        return super().save(*args, **kwargs)


class EtapeParcours(models.Model):
    class Code(models.TextChoices):
        CV = "cv", "Préparer son CV"
        PITCH = "pitch", "Construire son pitch"
        ENTRETIEN = "entretien", "Préparer un entretien"
        DEMARCHES = "demarches", "Candidater et suivre ses démarches"

    version = models.ForeignKey(
        VersionParcours,
        on_delete=models.CASCADE,
        related_name="etapes",
        verbose_name="version",
    )
    code = models.SlugField("code", max_length=60)
    est_personnalisee = models.BooleanField("étape complémentaire du CFA", default=False)
    ordre = models.PositiveSmallIntegerField("ordre")
    titre = models.CharField("titre", max_length=160)
    objectif = models.TextField("objectif")
    actions = models.JSONField("actions", default=list, blank=True)
    questions = models.JSONField("questions et exercices", default=list, blank=True)
    exemples = models.JSONField("exemples", default=list, blank=True)
    checklist = models.JSONField("checklist", default=list, blank=True)
    ressources = models.JSONField("ressources locales", default=list, blank=True)
    conseils_apres_parcours = models.JSONField("conseils après le parcours", default=list, blank=True)
    erreurs_a_eviter = models.JSONField("erreurs à éviter après le parcours", default=list, blank=True)
    date_modification = models.DateTimeField("date de modification", auto_now=True)

    class Meta:
        ordering = ["version__centre__nom", "version__numero", "ordre"]
        constraints = [
            models.UniqueConstraint(
                fields=["version", "code"],
                name="uniq_etape_version_code",
            ),
            models.UniqueConstraint(
                fields=["version", "ordre"],
                name="uniq_etape_version_ordre",
            ),
        ]
        verbose_name = "étape de parcours"
        verbose_name_plural = "étapes de parcours"

    def __str__(self):
        return f"{self.titre} — v{self.version.numero}"

    def clean(self):
        super().clean()
        if self.version_id and self.version.statut != VersionParcours.Statut.BROUILLON:
            raise ValidationError(
                "Le contenu d’une version publiée ou archivée est conservé. Créez une nouvelle version pour le modifier."
            )
        code_est_commun = self.code in self.Code.values
        if self.est_personnalisee and code_est_commun:
            raise ValidationError({"code": "Une étape complémentaire doit avoir un code distinct des quatre étapes communes."})
        if not self.est_personnalisee and not code_est_commun:
            raise ValidationError({"code": "Une étape non complémentaire doit utiliser l’un des quatre codes communs."})

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)


class SousEtapeParcours(models.Model):
    etape = models.ForeignKey(
        EtapeParcours,
        on_delete=models.CASCADE,
        related_name="sous_etapes",
        verbose_name="étape",
    )
    code = models.SlugField("code stable", max_length=50)
    ordre = models.PositiveSmallIntegerField("ordre")
    titre = models.CharField("titre", max_length=160)
    consigne = models.TextField("consigne", blank=True)

    class Meta:
        ordering = ["etape__ordre", "ordre"]
        constraints = [
            models.UniqueConstraint(
                fields=["etape", "code"],
                name="uniq_sous_etape_code",
            ),
            models.UniqueConstraint(
                fields=["etape", "ordre"],
                name="uniq_sous_etape_ordre",
            ),
        ]
        verbose_name = "sous-étape de parcours"
        verbose_name_plural = "sous-étapes de parcours"

    def __str__(self):
        return f"{self.etape.titre} — {self.titre}"

    def clean(self):
        super().clean()
        if self.etape_id and self.etape.version.statut != VersionParcours.Statut.BROUILLON:
            raise ValidationError(
                "Les sous-étapes d’une version publiée ou archivée sont conservées."
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)


class ObjectifParcours(models.Model):
    """Compétence visée et contenu pédagogique d’une étape versionnée."""

    etape = models.ForeignKey(
        EtapeParcours,
        on_delete=models.CASCADE,
        related_name="objectifs",
        verbose_name="étape",
    )
    code = models.SlugField("code stable", max_length=60)
    ordre = models.PositiveSmallIntegerField("ordre")
    titre = models.CharField("objectif pédagogique", max_length=180)
    competence = models.TextField("compétence visée")
    contenu = models.TextField("explication et méthode", blank=True)
    exemple = models.TextField("exemple", blank=True)
    sous_etapes = models.JSONField("sous-étapes", default=list, blank=True)

    class Meta:
        ordering = ["etape__ordre", "ordre"]
        constraints = [
            models.UniqueConstraint(fields=["etape", "code"], name="uniq_objectif_etape_code"),
            models.UniqueConstraint(fields=["etape", "ordre"], name="uniq_objectif_etape_ordre"),
        ]
        verbose_name = "objectif pédagogique"
        verbose_name_plural = "objectifs pédagogiques"

    def __str__(self):
        return f"{self.etape.titre} — {self.titre}"

    def clean(self):
        super().clean()
        if self.etape_id and self.etape.version.statut != VersionParcours.Statut.BROUILLON:
            raise ValidationError("Les objectifs d’une version publiée ou archivée sont conservés.")
        if not isinstance(self.sous_etapes, list) or not all(
            isinstance(item, str) and item.strip() for item in self.sous_etapes
        ):
            raise ValidationError({"sous_etapes": "Les sous-étapes doivent être une liste de textes non vides."})

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)


class FichierPedagogique(models.Model):
    """Octets d’un PDF privé, partagés entre les versions qui le réutilisent."""

    nom_fichier = models.CharField("nom du fichier", max_length=200)
    contenu = models.BinaryField("contenu PDF")
    taille = models.PositiveIntegerField("taille en octets")
    date_ajout = models.DateTimeField("date d’ajout", auto_now_add=True)

    class Meta:
        verbose_name = "fichier pédagogique PDF"
        verbose_name_plural = "fichiers pédagogiques PDF"

    def clean(self):
        super().clean()
        if self.taille and self.taille > settings.DOCUMENT_MAX_SIZE_BYTES:
            raise ValidationError({"contenu": "Le PDF dépasse la taille maximale de 5 Mo."})

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)


class RessourcePedagogique(models.Model):
    """Support PDF privé, rattaché à une étape ou à l’un de ses objectifs."""

    etape = models.ForeignKey(
        EtapeParcours,
        on_delete=models.CASCADE,
        related_name="supports_pedagogiques",
        verbose_name="étape",
    )
    objectif = models.ForeignKey(
        ObjectifParcours,
        on_delete=models.CASCADE,
        related_name="supports_pedagogiques",
        null=True,
        blank=True,
        verbose_name="objectif",
    )
    titre = models.CharField("titre", max_length=180)
    description = models.TextField("description", blank=True)
    fichier = models.ForeignKey(
        FichierPedagogique,
        on_delete=models.PROTECT,
        related_name="supports_pedagogiques",
        verbose_name="fichier PDF",
    )
    telechargeable = models.BooleanField("téléchargement autorisé", default=False)
    inclure_livret_final = models.BooleanField(
        "inclure dans le livret de fin de parcours",
        default=False,
    )
    ordre = models.PositiveSmallIntegerField("ordre", default=1)
    date_ajout = models.DateTimeField("date d’ajout", auto_now_add=True)

    class Meta:
        ordering = ["ordre", "pk"]
        verbose_name = "support pédagogique PDF"
        verbose_name_plural = "supports pédagogiques PDF"

    def __str__(self):
        return f"{self.titre} — {self.etape.titre}"

    def clean(self):
        super().clean()
        if self.objectif_id and self.etape_id and self.objectif.etape_id != self.etape_id:
            raise ValidationError({"objectif": "L’objectif doit appartenir à l’étape choisie."})
        if self.etape_id and self.etape.version.statut != VersionParcours.Statut.BROUILLON:
            raise ValidationError("Les supports d’une version publiée ou archivée sont conservés.")
    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        if self.etape.version.statut != VersionParcours.Statut.BROUILLON:
            raise ValidationError("Les supports d’une version publiée ou archivée sont conservés.")
        fichier = self.fichier
        result = super().delete(*args, **kwargs)
        if not fichier.supports_pedagogiques.exists():
            fichier.delete()
        return result


class QuestionQCM(models.Model):
    objectif = models.ForeignKey(
        ObjectifParcours,
        on_delete=models.CASCADE,
        related_name="questions_qcm",
        verbose_name="objectif",
    )
    ordre = models.PositiveSmallIntegerField("ordre")
    texte = models.TextField("question")
    choix = models.JSONField("propositions", default=list)
    bonne_reponse = models.PositiveSmallIntegerField("numéro de la bonne réponse")
    explication = models.TextField("correction expliquée")

    class Meta:
        ordering = ["ordre", "pk"]
        constraints = [
            models.UniqueConstraint(fields=["objectif", "ordre"], name="uniq_qcm_question_ordre"),
        ]
        verbose_name = "question de QCM"
        verbose_name_plural = "questions de QCM"

    def __str__(self):
        return f"{self.objectif.titre} — question {self.ordre}"

    def clean(self):
        super().clean()
        if self.objectif_id and self.objectif.etape.version.statut != VersionParcours.Statut.BROUILLON:
            raise ValidationError("Les questions d’une version publiée ou archivée sont conservées.")
        if not isinstance(self.choix, list) or len(self.choix) < 2 or not all(
            isinstance(item, str) and item.strip() for item in self.choix
        ):
            raise ValidationError({"choix": "Il faut au moins deux propositions non vides."})
        if self.bonne_reponse is None or self.bonne_reponse < 1 or self.bonne_reponse > len(self.choix):
            raise ValidationError({"bonne_reponse": "Choisis le numéro d’une proposition existante."})

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)


class ProgressionParcours(models.Model):
    class Statut(models.TextChoices):
        EN_COURS = "en_cours", "En cours"
        TERMINEE = "terminee", "Terminée"
        ABANDONNEE = "abandonnee", "Abandonnée / remplacée"

    stagiaire = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="progressions_parcours",
        verbose_name="stagiaire",
    )
    version = models.ForeignKey(
        VersionParcours,
        on_delete=models.PROTECT,
        related_name="progressions",
        verbose_name="version suivie",
    )
    statut = models.CharField(
        "statut",
        max_length=12,
        choices=Statut.choices,
        default=Statut.EN_COURS,
    )
    date_debut = models.DateTimeField("date de début", auto_now_add=True)
    date_modification = models.DateTimeField("date de modification", auto_now=True)
    date_fin = models.DateTimeField("date de fin", null=True, blank=True)

    class Meta:
        ordering = ["-date_modification"]
        constraints = [
            models.UniqueConstraint(
                fields=["stagiaire", "version"],
                name="uniq_progression_user_version",
            ),
        ]
        verbose_name = "progression de parcours"
        verbose_name_plural = "progressions de parcours"

    def __str__(self):
        return f"{self.stagiaire.username} — {self.version}"

    def clean(self):
        super().clean()
        if not self.stagiaire_id or not self.version_id:
            return
        if self.stagiaire.role != Utilisateur.Role.ELEVE:
            raise ValidationError({"stagiaire": "Une progression de parcours est réservée à un stagiaire."})
        if self.stagiaire.centre_id != self.version.centre_id:
            raise ValidationError({"version": "La version doit appartenir au centre du stagiaire."})
        if not self.pk and self.version.statut != VersionParcours.Statut.PUBLIEE:
            raise ValidationError({"version": "Un stagiaire ne peut commencer qu’une version publiée."})
        if self.statut == self.Statut.TERMINEE and self.date_fin is None:
            self.date_fin = timezone.now()
        if self.statut == self.Statut.EN_COURS:
            self.date_fin = None

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)




class DemandeChangementParcours(models.Model):
    """Demande d’un stagiaire pour abandonner sa progression et en commencer une autre."""

    class Statut(models.TextChoices):
        EN_ATTENTE = "en_attente", "En attente"
        ACCEPTEE = "acceptee", "Acceptée"
        REFUSEE = "refusee", "Refusée"
        ANNULEE = "annulee", "Annulée"

    stagiaire = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="demandes_changement_parcours",
        verbose_name="stagiaire",
    )
    progression_source = models.ForeignKey(
        ProgressionParcours,
        on_delete=models.PROTECT,
        related_name="demandes_changement",
        verbose_name="progression actuelle",
    )
    version_cible = models.ForeignKey(
        VersionParcours,
        on_delete=models.PROTECT,
        related_name="demandes_changement",
        verbose_name="version demandée",
    )
    motif = models.TextField("motif du changement", blank=True)
    statut = models.CharField(
        "statut",
        max_length=12,
        choices=Statut.choices,
        default=Statut.EN_ATTENTE,
    )
    decide_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="decisions_changement_parcours",
        null=True,
        blank=True,
        verbose_name="référent décisionnaire",
    )
    motif_decision = models.TextField("commentaire du référent", blank=True)
    date_demande = models.DateTimeField("date de demande", auto_now_add=True)
    date_decision = models.DateTimeField("date de décision", null=True, blank=True)

    class Meta:
        ordering = ["-date_demande"]
        constraints = [
            models.UniqueConstraint(
                fields=["stagiaire"],
                condition=Q(statut="en_attente"),
                name="uniq_demande_parcours_en_attente",
            ),
        ]
        verbose_name = "demande de changement de parcours"
        verbose_name_plural = "demandes de changement de parcours"

    def __str__(self):
        return f"{self.stagiaire.username} — {self.version_cible} ({self.get_statut_display()})"

    def clean(self):
        super().clean()
        if not self.stagiaire_id or not self.progression_source_id or not self.version_cible_id:
            return
        if self.progression_source.stagiaire_id != self.stagiaire_id:
            raise ValidationError({"progression_source": "La progression doit appartenir au stagiaire."})
        if self.progression_source.version.centre_id != self.version_cible.centre_id:
            raise ValidationError({"version_cible": "Le nouveau parcours doit appartenir au même centre."})
        if self.version_cible.statut != VersionParcours.Statut.PUBLIEE or not self.version_cible.est_courante:
            raise ValidationError({"version_cible": "Choisis une version actuellement publiée."})
        if self.progression_source.version_id == self.version_cible_id:
            raise ValidationError({"version_cible": "Le stagiaire suit déjà cette version."})

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)


class ReponseEtapeParcours(models.Model):
    class Etat(models.TextChoices):
        A_FAIRE = "a_faire", "À faire"
        EN_COURS = "en_cours", "En cours"
        TERMINEE = "terminee", "Terminée"
        A_REPRENDRE = "a_reprendre", "À reprendre"

    class AutoEvaluation(models.TextChoices):
        SEUL = "seul", "Seul"
        AVEC_AIDE = "avec_aide", "Avec de l’aide"
        PAS_ENCORE = "pas_encore", "Pas encore"

    progression = models.ForeignKey(
        ProgressionParcours,
        on_delete=models.CASCADE,
        related_name="reponses_etapes",
        verbose_name="progression",
    )
    etape = models.ForeignKey(
        EtapeParcours,
        on_delete=models.PROTECT,
        related_name="reponses",
        verbose_name="étape",
    )
    etat = models.CharField(
        "état",
        max_length=16,
        choices=Etat.choices,
        default=Etat.A_FAIRE,
    )
    auto_evaluation = models.CharField(
        "bilan",
        max_length=16,
        choices=AutoEvaluation.choices,
        blank=True,
        default="",
    )
    reponses = models.JSONField("réponses saisies", default=dict, blank=True)
    demande_aide = models.BooleanField("aide demandée", default=False)
    detail_aide = models.TextField("aide souhaitée", blank=True)
    prochaine_action = models.TextField("prochaine action", blank=True)
    date_modification = models.DateTimeField("date de modification", auto_now=True)

    class Meta:
        ordering = ["etape__ordre"]
        constraints = [
            models.UniqueConstraint(
                fields=["progression", "etape"],
                name="uniq_reponse_progression_etape",
            ),
        ]
        verbose_name = "réponse à une étape"
        verbose_name_plural = "réponses aux étapes"

    def __str__(self):
        return f"{self.progression.stagiaire.username} — {self.etape.titre}"

    def clean(self):
        super().clean()
        if (
            self.progression_id
            and self.etape_id
            and self.progression.version_id != self.etape.version_id
        ):
            raise ValidationError({"etape": "La réponse doit concerner une étape de la version suivie."})

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)


class ProgressionSousEtape(models.Model):
    class Etat(models.TextChoices):
        A_FAIRE = "a_faire", "À faire"
        EN_COURS = "en_cours", "En cours"
        TERMINEE = "terminee", "Terminée"
        A_REPRENDRE = "a_reprendre", "À reprendre"

    reponse_etape = models.ForeignKey(
        ReponseEtapeParcours,
        on_delete=models.CASCADE,
        related_name="progressions_sous_etapes",
        verbose_name="réponse d’étape",
    )
    sous_etape = models.ForeignKey(
        SousEtapeParcours,
        on_delete=models.PROTECT,
        related_name="progressions",
        verbose_name="sous-étape",
    )
    etat = models.CharField(
        "état",
        max_length=16,
        choices=Etat.choices,
        default=Etat.A_FAIRE,
    )
    action_en_cours = models.TextField("action en cours", blank=True)
    aide_souhaitee = models.TextField("aide souhaitée", blank=True)
    prochaine_action = models.TextField("prochaine action", blank=True)
    date_modification = models.DateTimeField("date de modification", auto_now=True)

    class Meta:
        ordering = ["sous_etape__ordre"]
        constraints = [
            models.UniqueConstraint(
                fields=["reponse_etape", "sous_etape"],
                name="uniq_progression_sous_etape",
            ),
        ]
        verbose_name = "progression de sous-étape"
        verbose_name_plural = "progressions de sous-étape"

    def __str__(self):
        return f"{self.reponse_etape} — {self.sous_etape.titre}"

    def clean(self):
        super().clean()
        if (
            self.reponse_etape_id
            and self.sous_etape_id
            and self.reponse_etape.etape_id != self.sous_etape.etape_id
        ):
            raise ValidationError(
                {"sous_etape": "La sous-étape doit appartenir à l’étape de la réponse."}
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)


class ProgressionObjectif(models.Model):
    class AutoEvaluation(models.TextChoices):
        SEUL = "seul", "Seul(e)"
        AVEC_AIDE = "avec_aide", "Avec de l’aide"
        PAS_ENCORE = "pas_encore", "Pas encore"

    reponse_etape = models.ForeignKey(
        ReponseEtapeParcours,
        on_delete=models.CASCADE,
        related_name="progressions_objectifs",
        verbose_name="réponse d’étape",
    )
    objectif = models.ForeignKey(
        ObjectifParcours,
        on_delete=models.PROTECT,
        related_name="progressions",
        verbose_name="objectif",
    )
    auto_evaluation = models.CharField(
        "autoévaluation",
        max_length=16,
        choices=AutoEvaluation.choices,
        blank=True,
        default="",
    )
    sous_etapes_etats = models.JSONField("état des sous-étapes", default=dict, blank=True)
    date_modification = models.DateTimeField("date de modification", auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["reponse_etape", "objectif"],
                name="uniq_progression_objectif",
            ),
        ]
        verbose_name = "progression d’objectif"
        verbose_name_plural = "progressions d’objectifs"

    def clean(self):
        super().clean()
        if self.reponse_etape_id and self.objectif_id:
            if self.reponse_etape.etape_id != self.objectif.etape_id:
                raise ValidationError({"objectif": "L’objectif doit appartenir à l’étape suivie."})

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)


class HistoriqueAutoEvaluationObjectif(models.Model):
    progression_objectif = models.ForeignKey(
        ProgressionObjectif,
        on_delete=models.CASCADE,
        related_name="historique_auto_evaluations",
        verbose_name="progression d’objectif",
    )
    valeur = models.CharField("autoévaluation", max_length=16, choices=ProgressionObjectif.AutoEvaluation.choices)
    date_creation = models.DateTimeField("date de création", auto_now_add=True)

    class Meta:
        ordering = ["date_creation", "pk"]
        verbose_name = "historique d’autoévaluation"
        verbose_name_plural = "historiques d’autoévaluation"

    def clean(self):
        super().clean()
        if self.progression_objectif_id and self.valeur not in ProgressionObjectif.AutoEvaluation.values:
            raise ValidationError({"valeur": "Choisis une autoévaluation valide."})

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)


class TentativeQCM(models.Model):
    progression_objectif = models.ForeignKey(
        ProgressionObjectif,
        on_delete=models.CASCADE,
        related_name="tentatives_qcm",
        verbose_name="progression d’objectif",
    )
    reponses = models.JSONField("réponses sélectionnées", default=dict)
    score = models.DecimalField("score en pourcentage", max_digits=5, decimal_places=2)
    nombre_bonnes_reponses = models.PositiveSmallIntegerField("bonnes réponses")
    nombre_questions = models.PositiveSmallIntegerField("nombre de questions")
    est_validee = models.BooleanField("objectif validé", default=False)
    date_tentative = models.DateTimeField("date de tentative", auto_now_add=True)

    class Meta:
        ordering = ["-date_tentative", "-pk"]
        constraints = [
            models.CheckConstraint(condition=Q(score__lte=100), name="qcm_score_max_100"),
            models.CheckConstraint(
                condition=Q(nombre_questions__gt=0),
                name="qcm_total_questions_positive",
            ),
            models.CheckConstraint(
                condition=Q(nombre_bonnes_reponses__lte=models.F("nombre_questions")),
                name="qcm_correct_count_lte_total",
            ),
        ]
        verbose_name = "tentative de QCM"
        verbose_name_plural = "tentatives de QCM"

    def clean(self):
        super().clean()
        if (
            self.score is None
            or self.nombre_questions is None
            or self.nombre_bonnes_reponses is None
        ):
            return
        if self.nombre_questions < 1 or self.nombre_bonnes_reponses > self.nombre_questions:
            raise ValidationError({
                "nombre_questions": "Le nombre de bonnes réponses doit être compris dans le total."
            })
        score_attendu = (
            Decimal(self.nombre_bonnes_reponses) * Decimal(100) / Decimal(self.nombre_questions)
        ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if self.score != score_attendu:
            raise ValidationError({"score": "Le score doit correspondre aux réponses enregistrées."})
        seuil_atteint = self.nombre_bonnes_reponses * 100 >= self.nombre_questions * 70
        if self.est_validee != seuil_atteint:
            raise ValidationError({"est_validee": "La validation doit correspondre au seuil de 70 %."})

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)


class ConfigurationLivretFinal(models.Model):
    """Sélection propre à une progression pour le document remis au stagiaire."""

    progression = models.OneToOneField(
        ProgressionParcours,
        on_delete=models.CASCADE,
        related_name="configuration_livret_final",
        verbose_name="progression",
    )
    rubriques = models.JSONField(
        "rubriques à inclure",
        default=lambda: ["synthese", "competences", "outils", "continuer", "supports"],
    )
    documents = models.ManyToManyField(
        "documents.Document",
        blank=True,
        related_name="livrets_parcours",
        verbose_name="documents du stagiaire à joindre",
    )
    modifie_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="configurations_livrets_modifiees",
        null=True,
        blank=True,
        verbose_name="préparé par",
    )
    date_modification = models.DateTimeField("date de modification", auto_now=True)

    class Meta:
        verbose_name = "configuration du livret final"
        verbose_name_plural = "configurations des livrets finaux"

    def __str__(self):
        return f"Livret final — {self.progression}"
