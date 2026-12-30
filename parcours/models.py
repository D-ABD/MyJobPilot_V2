"""Contenu versionné et progression du parcours vers l’alternance."""
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models, transaction
from django.db.models import Q
from django.utils import timezone

from comptes.models import Centre, Utilisateur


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
        ordering = ["centre__nom", "-numero"]
        constraints = [
            models.UniqueConstraint(
                fields=["centre", "numero"],
                name="uniq_version_centre_numero",
            ),
            models.UniqueConstraint(
                fields=["centre"],
                condition=Q(est_courante=True),
                name="uniq_vparcours_centre_current",
            ),
        ]
        verbose_name = "version de parcours"
        verbose_name_plural = "versions de parcours"

    def __str__(self):
        return f"{self.centre.nom} — v{self.numero} ({self.get_statut_display()})"

    def clean(self):
        super().clean()
        if self.est_courante and self.statut != self.Statut.PUBLIEE:
            raise ValidationError({
                "est_courante": "Seule une version publiée peut être la version courante."
            })

    def publier(self):
        """Publie cette version complète et archive l’ancienne version courante."""
        codes_requis = set(EtapeParcours.Code.values)
        codes_presents = set(self.etapes.values_list("code", flat=True))
        if not codes_requis.issubset(codes_presents):
            raise ValidationError(
                "La version doit contenir les quatre étapes communes avant publication."
            )
        with transaction.atomic():
            VersionParcours.objects.filter(
                centre=self.centre,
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


class ProgressionParcours(models.Model):
    class Statut(models.TextChoices):
        EN_COURS = "en_cours", "En cours"
        TERMINEE = "terminee", "Terminée"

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
