"""Administration du contenu du parcours, cloisonnée par centre CFA."""
from io import BytesIO
from decimal import Decimal, ROUND_HALF_UP
from uuid import uuid4

from django.core.exceptions import PermissionDenied
from django.http import FileResponse, Http404
from django.utils.text import slugify
from django.utils import timezone
from django.utils.http import content_disposition_header
from django.utils.http import url_has_allowed_host_and_scheme

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from django.db.models import Max, Q
from django.views.decorators.http import require_POST

from comptes.centre_permissions import centres_administrables
from comptes.models import ScopeSuperviseur
from .forms import (
    AideEtapeForm,
    EtapeParcoursForm,
    EtapePersonnaliseeForm,
    ObjectifParcoursForm,
    ParcoursCentreForm,
    ProgressionEtapeForm,
    ProgressionSousEtapeForm,
    QuestionQCMForm,
    RessourcePedagogiqueForm,
    SousEtapeContenuForm,
)
from .contenu_initial import CONTENU_INITIAL
from .contenu_cv import OBJECTIFS_CV_INITIAUX
from .contenu_etapes_suivantes import OBJECTIFS_AUTRES_ETAPES_INITIAUX
from .models import (
    ConfigurationParcoursCentre,
    DemandeChangementParcours,
    EtapeParcours,
    FichierPedagogique,
    HistoriqueAutoEvaluationObjectif,
    ObjectifParcours,
    ParcoursCentre,
    ProgressionParcours,
    ProgressionObjectif,
    ProgressionSousEtape,
    QuestionQCM,
    RessourcePedagogique,
    ReponseEtapeParcours,
    SousEtapeParcours,
    TentativeQCM,
    VersionParcours,
)
from comptes.models import JournalAction, Utilisateur
from core.models import ConfigurationGamificationCentre
from documents.validation import sanitize_filename


def _centre_autorise(request, centre_pk):
    return get_object_or_404(centres_administrables(request.user), pk=centre_pk)


def _redirect_apres_configuration(request, centre):
    destination = request.POST.get("next", "")
    if destination and url_has_allowed_host_and_scheme(
        destination,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return redirect(destination)
    return redirect("parcours:administration_centre", centre_pk=centre.pk)


def _parcours_est_actif(centre_id):
    configuration = ConfigurationParcoursCentre.objects.filter(centre_id=centre_id).first()
    return configuration is None or configuration.est_actif


def _creer_objectifs(etape, definitions):
    for ordre, definition in enumerate(definitions, start=1):
        objectif = ObjectifParcours.objects.create(
            etape=etape,
            code=definition["code"],
            ordre=ordre,
            titre=definition["titre"],
            competence=definition["competence"],
            contenu=definition.get("contenu", ""),
            exemple=definition.get("exemple", ""),
            sous_etapes=definition.get("sous_etapes", []),
        )
        for question_ordre, question in enumerate(definition.get("questions", []), start=1):
            QuestionQCM.objects.create(
                objectif=objectif,
                ordre=question_ordre,
                texte=question["texte"],
                choix=question["choix"],
                bonne_reponse=question["bonne_reponse"],
                explication=question["explication"],
            )


def _serialiser_objectifs(etape_source):
    return [
        {
            "code": objectif.code,
            "titre": objectif.titre,
            "competence": objectif.competence,
            "contenu": objectif.contenu,
            "exemple": objectif.exemple,
            "sous_etapes": objectif.sous_etapes,
            "questions": [
                {
                    "texte": question.texte,
                    "choix": question.choix,
                    "bonne_reponse": question.bonne_reponse,
                    "explication": question.explication,
                }
                for question in objectif.questions_qcm.all()
            ],
        }
        for objectif in etape_source.objectifs.prefetch_related("questions_qcm").all()
    ]


def _copier_supports_pedagogiques(etape_source, etape_cible):
    objectifs_cibles = {
        objectif.code: objectif for objectif in etape_cible.objectifs.all()
    }
    for support in etape_source.supports_pedagogiques.select_related("objectif").all():
        objectif_cible = (
            objectifs_cibles.get(support.objectif.code)
            if support.objectif_id
            else None
        )
        RessourcePedagogique.objects.create(
            etape=etape_cible,
            objectif=objectif_cible,
            titre=support.titre,
            description=support.description,
            fichier=support.fichier,
            telechargeable=support.telechargeable,
            inclure_livret_final=support.inclure_livret_final,
            ordre=support.ordre,
        )

def _copier_etape_vers_version(etape_source, version_cible):
    etape_cible = EtapeParcours.objects.create(
        version=version_cible,
        code=etape_source.code,
        est_personnalisee=etape_source.est_personnalisee,
        ordre=etape_source.ordre,
        titre=etape_source.titre,
        objectif=etape_source.objectif,
        actions=etape_source.actions,
        questions=etape_source.questions,
        exemples=etape_source.exemples,
        checklist=etape_source.checklist,
        ressources=etape_source.ressources,
        conseils_apres_parcours=etape_source.conseils_apres_parcours,
        erreurs_a_eviter=etape_source.erreurs_a_eviter,
    )
    for item in etape_source.sous_etapes.all():
        SousEtapeParcours.objects.create(
            etape=etape_cible,
            code=item.code,
            ordre=item.ordre,
            titre=item.titre,
            consigne=item.consigne,
        )
    _creer_objectifs(etape_cible, _serialiser_objectifs(etape_source))
    _copier_supports_pedagogiques(etape_source, etape_cible)
    return etape_cible


@login_required
def administration_index(request):
    centres = centres_administrables(request.user).order_by("nom")
    return render(request, "parcours/administration_index.html", {"centres": centres})


@login_required
def administration_centre(request, centre_pk):
    centre = _centre_autorise(request, centre_pk)
    parcours_liste = []
    for parcours in ParcoursCentre.objects.filter(centre=centre).order_by("nom"):
        versions = list(parcours.versions.select_related("cree_par").order_by("-numero"))
        parcours_liste.append({
            "parcours": parcours,
            "versions": versions,
            "progressions_count": ProgressionParcours.objects.filter(version__parcours=parcours).count(),
            "version_courante": next((item for item in versions if item.est_courante), None),
            "version_source": next((item for item in versions if item.est_courante), versions[0] if versions else None),
        })
    return render(request, "parcours/administration_centre.html", {
        "centre": centre,
        "parcours_liste": parcours_liste,
        "parcours_actif": _parcours_est_actif(centre.pk),
        "gamification_active": (
            ConfigurationGamificationCentre.objects.filter(centre=centre)
            .values_list("est_active", flat=True).first() is not False
        ),
    })


@login_required
@require_POST
def creer_parcours(request, centre_pk):
    centre = _centre_autorise(request, centre_pk)
    nom = (request.POST.get("nom") or "").strip()
    structure = request.POST.get("structure") or ParcoursCentre.Structure.STANDARD
    description = (request.POST.get("description") or "").strip()
    if not nom or len(nom) > 160:
        messages.error(request, "Saisis un nom de parcours de 1 à 160 caractères.")
    elif len(description) > 1200:
        messages.error(request, "La présentation ne peut pas dépasser 1 200 caractères.")
    elif structure not in ParcoursCentre.Structure.values:
        messages.error(request, "Choisis une structure de parcours valide.")
    elif ParcoursCentre.objects.filter(centre=centre, nom__iexact=nom).exists():
        messages.error(request, "Un parcours de ce nom existe déjà dans ce centre.")
    else:
        parcours = ParcoursCentre.objects.create(
            centre=centre,
            nom=nom,
            description=description,
            structure=structure,
        )
        if structure == ParcoursCentre.Structure.LIBRE:
            message = (
                f"Le parcours vierge « {parcours.nom} » est créé. "
                "Son brouillon sera vide ; tu pourras construire ses étapes et son contenu."
            )
        else:
            message = (
                f"Le parcours « {parcours.nom} » est créé. "
                "Son brouillon reprendra le socle recherche d’alternance."
            )
        messages.success(request, message)
    return redirect("parcours:administration_centre", centre_pk=centre.pk)


@login_required
@require_POST
def modifier_parcours(request, parcours_pk):
    parcours = get_object_or_404(
        ParcoursCentre,
        pk=parcours_pk,
        centre__in=centres_administrables(request.user),
    )
    form = ParcoursCentreForm(request.POST, instance=parcours)
    if form.is_valid():
        form.save()
        messages.success(request, f"La présentation de « {parcours.nom} » a été enregistrée.")
    else:
        messages.error(
            request,
            "Présentation non enregistrée : " + " ".join(
                str(error) for errors in form.errors.values() for error in errors
            ),
        )
    return redirect("parcours:administration_centre", centre_pk=parcours.centre_id)


@login_required
@require_POST
def changer_activation_parcours(request, centre_pk):
    centre = _centre_autorise(request, centre_pk)
    action = request.POST.get("action")
    if action not in {"activer", "desactiver"}:
        messages.error(request, "Action de configuration inconnue.")
        return _redirect_apres_configuration(request, centre)

    est_actif = action == "activer"
    with transaction.atomic():
        configuration, _ = ConfigurationParcoursCentre.objects.get_or_create(
            centre=centre,
            defaults={"est_actif": True},
        )
        actif_precedent = configuration.est_actif
        if actif_precedent != est_actif:
            configuration.est_actif = est_actif
            configuration.modifie_par = request.user
            configuration.save(update_fields=["est_actif", "modifie_par", "date_modification"])
            JournalAction.objects.create(
                utilisateur=request.user,
                action=JournalAction.Action.CONFIGURATION_FONCTION_CFA,
                cible_type="Centre",
                cible_id=str(centre.pk),
                details={
                    "centre_id": centre.pk,
                    "fonctionnalite": "parcours",
                    "est_actif": est_actif,
                },
            )
            if est_actif:
                messages.success(request, "Le parcours est de nouveau accessible aux stagiaires.")
            else:
                messages.success(
                    request,
                    "Le parcours est suspendu pour les stagiaires. Les contenus et résultats sont conservés.",
                )
        else:
            messages.info(request, "Le parcours est déjà dans cet état.")

    return _redirect_apres_configuration(request, centre)


@login_required
@require_POST
def changer_activation_gamification(request, centre_pk):
    centre = _centre_autorise(request, centre_pk)
    action = request.POST.get("action")
    if action not in {"activer", "desactiver"}:
        messages.error(request, "Action de configuration inconnue.")
        return _redirect_apres_configuration(request, centre)

    est_active = action == "activer"
    with transaction.atomic():
        configuration, _ = ConfigurationGamificationCentre.objects.get_or_create(
            centre=centre,
            defaults={"est_active": True},
        )
        actif_precedent = configuration.est_active
        if actif_precedent != est_active:
            configuration.est_active = est_active
            configuration.modifie_par = request.user
            configuration.save(update_fields=["est_active", "modifie_par", "date_modification"])
            JournalAction.objects.create(
                utilisateur=request.user,
                action=JournalAction.Action.CONFIGURATION_FONCTION_CFA,
                cible_type="Centre",
                cible_id=str(centre.pk),
                details={
                    "centre_id": centre.pk,
                    "fonctionnalite": "gamification",
                    "est_actif": est_active,
                },
            )
            if est_active:
                messages.success(
                    request,
                    "La gamification est réactivée. Les badges correspondant aux démarches seront rattrapés lors de la prochaine visite de l’élève.",
                )
            else:
                messages.success(
                    request,
                    "La gamification est suspendue. Les démarches continuent et les badges déjà obtenus sont conservés.",
                )
        else:
            messages.info(request, "La gamification est déjà dans cet état.")

    return _redirect_apres_configuration(request, centre)


@login_required
@require_POST
def creer_brouillon_centre(request, centre_pk):
    centre = _centre_autorise(request, centre_pk)
    parcours = ParcoursCentre.objects.filter(centre=centre).order_by("pk").first()
    if parcours is None:
        parcours = ParcoursCentre.objects.create(
            centre=centre,
            nom="Parcours vers l’alternance",
        )
    return creer_brouillon(request, parcours.pk)


@login_required
@require_POST
def creer_brouillon(request, parcours_pk):
    parcours = get_object_or_404(
        ParcoursCentre.objects.select_related("centre"),
        pk=parcours_pk,
        centre__in=centres_administrables(request.user),
    )
    centre = parcours.centre
    try:
        with transaction.atomic():
            dernier = VersionParcours.objects.filter(parcours=parcours).order_by("-numero").first()
            numero = (dernier.numero if dernier else 0) + 1
            brouillon = VersionParcours.objects.create(
                centre=centre,
                parcours=parcours,
                numero=numero,
                cree_par=request.user,
            )
            source = (
                VersionParcours.objects.filter(parcours=parcours, est_courante=True)
                .prefetch_related(
                    "etapes__sous_etapes",
                    "etapes__objectifs__questions_qcm",
                    "etapes__supports_pedagogiques__objectif",
                )
                .first()
            )
            if parcours.structure == ParcoursCentre.Structure.LIBRE:
                if source:
                    for origine in source.etapes.all():
                        _copier_etape_vers_version(origine, brouillon)
            else:
                for ordre, (code, libelle) in enumerate(EtapeParcours.Code.choices, start=1):
                    origine = source.etapes.filter(code=code).first() if source else None
                    contenu = CONTENU_INITIAL[code]
                    etape = EtapeParcours.objects.create(
                        version=brouillon,
                        code=code,
                        ordre=ordre,
                        titre=origine.titre if origine else libelle,
                        objectif=origine.objectif if origine else contenu["objectif"],
                        actions=origine.actions if origine else contenu["actions"],
                        questions=origine.questions if origine else contenu["questions"],
                        exemples=origine.exemples if origine else contenu["exemples"],
                        checklist=origine.checklist if origine else contenu["checklist"],
                        ressources=origine.ressources if origine else contenu["ressources"],
                    )
                    if origine:
                        for item in origine.sous_etapes.all():
                            SousEtapeParcours.objects.create(
                                etape=etape, code=item.code, ordre=item.ordre,
                                titre=item.titre, consigne=item.consigne,
                            )
                    else:
                        for sous_ordre, item in enumerate(contenu["sous_etapes"], start=1):
                            SousEtapeParcours.objects.create(
                                etape=etape,
                                code=item["code"],
                                ordre=sous_ordre,
                                titre=item["titre"],
                                consigne=item["consigne"],
                            )
                    objectifs_origine = _serialiser_objectifs(origine) if origine else []
                    if objectifs_origine:
                        _creer_objectifs(etape, objectifs_origine)
                    elif code == EtapeParcours.Code.CV:
                        _creer_objectifs(etape, OBJECTIFS_CV_INITIAUX)
                    elif code in OBJECTIFS_AUTRES_ETAPES_INITIAUX:
                        _creer_objectifs(etape, OBJECTIFS_AUTRES_ETAPES_INITIAUX[code])
                    if origine:
                        _copier_supports_pedagogiques(origine, etape)
                if source:
                    for origine in source.etapes.filter(est_personnalisee=True):
                        etape = EtapeParcours.objects.create(
                            version=brouillon,
                            code=origine.code,
                            est_personnalisee=True,
                            ordre=origine.ordre,
                            titre=origine.titre,
                            objectif=origine.objectif,
                            actions=origine.actions,
                            questions=origine.questions,
                            exemples=origine.exemples,
                            checklist=origine.checklist,
                            ressources=origine.ressources,
                    conseils_apres_parcours=origine.conseils_apres_parcours,
                    erreurs_a_eviter=origine.erreurs_a_eviter,
                        )
                        for item in origine.sous_etapes.all():
                            SousEtapeParcours.objects.create(
                                etape=etape, code=item.code, ordre=item.ordre,
                                titre=item.titre, consigne=item.consigne,
                            )
                        objectifs_origine = _serialiser_objectifs(origine)
                        if objectifs_origine:
                            _creer_objectifs(etape, objectifs_origine)
                        _copier_supports_pedagogiques(origine, etape)
    except IntegrityError:
        messages.error(request, "Une version a été créée simultanément. Recharge la page et réessaie.")
        return redirect("parcours:administration_centre", centre_pk=centre.pk)
    messages.success(request, f"Le brouillon v{brouillon.numero} est prêt à être adapté.")
    return redirect("parcours:administration_version", version_pk=brouillon.pk)


@login_required
@require_POST
def dupliquer_version(request, version_pk):
    source = get_object_or_404(
        VersionParcours.objects.select_related("centre", "parcours"),
        pk=version_pk,
        centre__in=centres_administrables(request.user),
    )
    try:
        with transaction.atomic():
            source = (
                VersionParcours.objects.select_for_update()
                .select_related("centre", "parcours")
                .prefetch_related(
                    "etapes__sous_etapes",
                    "etapes__objectifs__questions_qcm",
                    "etapes__supports_pedagogiques__objectif",
                )
                .get(pk=source.pk)
            )
            dernier_numero = (
                VersionParcours.objects.filter(parcours=source.parcours)
                .aggregate(max_numero=Max("numero"))["max_numero"]
                or 0
            )
            copie = VersionParcours.objects.create(
                centre=source.centre,
                parcours=source.parcours,
                numero=dernier_numero + 1,
                cree_par=request.user,
            )
            for origine in source.etapes.all():
                etape = EtapeParcours.objects.create(
                    version=copie,
                    code=origine.code,
                    est_personnalisee=origine.est_personnalisee,
                    ordre=origine.ordre,
                    titre=origine.titre,
                    objectif=origine.objectif,
                    actions=origine.actions,
                    questions=origine.questions,
                    exemples=origine.exemples,
                    checklist=origine.checklist,
                    ressources=origine.ressources,
                    conseils_apres_parcours=origine.conseils_apres_parcours,
                    erreurs_a_eviter=origine.erreurs_a_eviter,
                )
                for item in origine.sous_etapes.all():
                    SousEtapeParcours.objects.create(
                        etape=etape,
                        code=item.code,
                        ordre=item.ordre,
                        titre=item.titre,
                        consigne=item.consigne,
                    )
                _creer_objectifs(etape, _serialiser_objectifs(origine))
                _copier_supports_pedagogiques(origine, etape)
    except IntegrityError:
        messages.error(request, "Une version a été créée simultanément. Recharge la page et réessaie.")
        return redirect("parcours:administration_centre", centre_pk=source.centre_id)

    messages.success(
        request,
        f"La version v{source.numero} a été dupliquée en brouillon v{copie.numero}. "
        "Les réponses et résultats des stagiaires ne sont pas copiés.",
    )
    return redirect("parcours:administration_version", version_pk=copie.pk)


@login_required
@require_POST
def dupliquer_parcours(request, version_pk):
    source = get_object_or_404(
        VersionParcours.objects.select_related("centre", "parcours").prefetch_related(
            "etapes__sous_etapes",
            "etapes__objectifs__questions_qcm",
            "etapes__supports_pedagogiques__objectif",
        ),
        pk=version_pk,
        centre__in=centres_administrables(request.user),
    )
    nom = (request.POST.get("nom") or "").strip()
    if not nom or len(nom) > 160:
        messages.error(request, "Saisis un nom de parcours de 1 à 160 caractères.")
        return redirect("parcours:administration_centre", centre_pk=source.centre_id)
    if ParcoursCentre.objects.filter(centre=source.centre, nom__iexact=nom).exists():
        messages.error(request, "Un parcours de ce nom existe déjà dans ce centre.")
        return redirect("parcours:administration_centre", centre_pk=source.centre_id)

    try:
        with transaction.atomic():
            parcours_copie = ParcoursCentre.objects.create(
                centre=source.centre,
                nom=nom,
                structure=source.parcours.structure,
            )
            copie = VersionParcours.objects.create(
                centre=source.centre,
                parcours=parcours_copie,
                numero=1,
                cree_par=request.user,
            )
            for origine in source.etapes.all():
                etape = EtapeParcours.objects.create(
                    version=copie,
                    code=origine.code,
                    est_personnalisee=origine.est_personnalisee,
                    ordre=origine.ordre,
                    titre=origine.titre,
                    objectif=origine.objectif,
                    actions=origine.actions,
                    questions=origine.questions,
                    exemples=origine.exemples,
                    checklist=origine.checklist,
                    ressources=origine.ressources,
                    conseils_apres_parcours=origine.conseils_apres_parcours,
                    erreurs_a_eviter=origine.erreurs_a_eviter,
                )
                for item in origine.sous_etapes.all():
                    SousEtapeParcours.objects.create(
                        etape=etape,
                        code=item.code,
                        ordre=item.ordre,
                        titre=item.titre,
                        consigne=item.consigne,
                    )
                _creer_objectifs(etape, _serialiser_objectifs(origine))
                _copier_supports_pedagogiques(origine, etape)
    except IntegrityError:
        messages.error(request, "Un parcours de ce nom vient d’être créé. Recharge la page et réessaie.")
        return redirect("parcours:administration_centre", centre_pk=source.centre_id)

    messages.success(
        request,
        f"« {parcours_copie.nom} » est créé comme brouillon v1. Aucun résultat stagiaire n’a été copié.",
    )
    return redirect("parcours:administration_version", version_pk=copie.pk)


@login_required
@require_POST
def supprimer_brouillon(request, version_pk):
    centre_pk = None
    numero = None
    try:
        with transaction.atomic():
            version = get_object_or_404(
                VersionParcours.objects.select_for_update().select_related("centre"),
                pk=version_pk,
                centre__in=centres_administrables(request.user),
                statut=VersionParcours.Statut.BROUILLON,
                est_courante=False,
            )
            centre_pk = version.centre_id
            numero = version.numero
            if version.progressions.exists():
                messages.error(
                    request,
                    "Ce brouillon est utilisé par une progression de stagiaire et ne peut pas être supprimé.",
                )
                return redirect("parcours:administration_centre", centre_pk=centre_pk)
            for ressource in RessourcePedagogique.objects.filter(
                etape__version=version
            ).select_related("fichier"):
                ressource.delete()
            version.delete()
    except ProtectedError:
        messages.error(
            request,
            "Le brouillon est encore référencé par des données de suivi et n’a pas été supprimé.",
        )
        return redirect("parcours:administration_centre", centre_pk=centre_pk)

    messages.success(request, f"Le brouillon v{numero} a été supprimé.")
    return redirect("parcours:administration_centre", centre_pk=centre_pk)


@login_required
@require_POST
def supprimer_parcours(request, parcours_pk):
    centre_pk = None
    try:
        with transaction.atomic():
            parcours = get_object_or_404(
                ParcoursCentre.objects.select_for_update().select_related("centre"),
                pk=parcours_pk,
                centre__in=centres_administrables(request.user),
            )
            centre_pk = parcours.centre_id
            if ProgressionParcours.objects.filter(version__parcours=parcours).exists():
                messages.error(
                    request,
                    "Ce parcours ne peut pas être supprimé car il est référencé par une progression stagiaire.",
                )
                return redirect("parcours:administration_centre", centre_pk=centre_pk)
            fichiers = FichierPedagogique.objects.filter(
                supports_pedagogiques__etape__version__parcours=parcours
            ).distinct()
            RessourcePedagogique.objects.filter(
                etape__version__parcours=parcours
            ).delete()
            for fichier in fichiers:
                if not fichier.supports_pedagogiques.exists():
                    fichier.delete()
            nom = parcours.nom
            parcours.delete()
    except ProtectedError:
        messages.error(
            request,
            "Ce parcours est encore référencé par un historique de changement et n’a pas été supprimé.",
        )
        return redirect("parcours:administration_centre", centre_pk=centre_pk)

    messages.success(request, f"Le parcours « {nom} » et ses versions inutilisées ont été supprimés.")
    return redirect("parcours:administration_centre", centre_pk=centre_pk)


@login_required
@require_POST
def supprimer_parcours_force(request, parcours_pk):
    centre_pk = None
    nom = None
    try:
        with transaction.atomic():
            parcours = get_object_or_404(
                ParcoursCentre.objects.select_for_update().select_related("centre"),
                pk=parcours_pk,
                centre__in=centres_administrables(request.user),
            )
            centre_pk = parcours.centre_id
            nom = parcours.nom
            if (request.POST.get("confirmation") or "").strip() != nom:
                messages.error(
                    request,
                    "Le nom saisi ne correspond pas. Aucun élément n’a été supprimé.",
                )
                return redirect("parcours:administration_centre", centre_pk=centre_pk)

            versions = VersionParcours.objects.select_for_update().filter(parcours=parcours)
            progressions = ProgressionParcours.objects.select_for_update().filter(version__parcours=parcours)
            nombre_versions = versions.count()
            nombre_progressions = progressions.count()
            nombre_stagiaires = progressions.values("stagiaire_id").distinct().count()
            demandes = DemandeChangementParcours.objects.filter(
                Q(progression_source__version__parcours=parcours)
                | Q(version_cible__parcours=parcours)
            ).distinct()
            nombre_demandes = demandes.count()

            # Remove protected historical references before deleting the versions.
            demandes.delete()
            fichiers = FichierPedagogique.objects.filter(
                supports_pedagogiques__etape__version__parcours=parcours
            ).distinct()
            RessourcePedagogique.objects.filter(
                etape__version__parcours=parcours
            ).delete()
            for fichier in fichiers:
                if not fichier.supports_pedagogiques.exists():
                    fichier.delete()
            progressions.delete()
            versions.delete()
            parcours_id = parcours.pk
            parcours.delete()

            JournalAction.objects.create(
                utilisateur=request.user,
                action=JournalAction.Action.PARCOURS_SUPPRIME_FORCE,
                cible_type="ParcoursCentre",
                cible_id=str(parcours_id),
                details={
                    "centre_id": centre_pk,
                    "parcours_nom": nom,
                    "effacement_force": True,
                    "versions": nombre_versions,
                    "progressions": nombre_progressions,
                    "stagiaires_concernes": nombre_stagiaires,
                    "demandes_changement": nombre_demandes,
                },
            )
    except ProtectedError:
        messages.error(
            request,
            "Une autre donnée protège encore ce parcours. Rien n’a été supprimé.",
        )
        return redirect("parcours:administration_centre", centre_pk=centre_pk)

    messages.success(
        request,
        f"Le parcours « {nom} » et toutes ses données de progression ont été définitivement supprimés.",
    )
    return redirect("parcours:administration_centre", centre_pk=centre_pk)


@login_required
def administration_version(request, version_pk):
    version = get_object_or_404(
        VersionParcours.objects.select_related("centre"),
        pk=version_pk,
        centre__in=centres_administrables(request.user),
    )
    return render(request, "parcours/administration_version.html", {
        "version": version,
        "etapes": version.etapes.prefetch_related("sous_etapes", "objectifs").all(),
        "modifiable": version.statut == VersionParcours.Statut.BROUILLON,
    })


@login_required
def modifier_etape(request, version_pk, etape_pk):
    version = get_object_or_404(
        VersionParcours,
        pk=version_pk,
        centre__in=centres_administrables(request.user),
        statut=VersionParcours.Statut.BROUILLON,
    )
    etape = get_object_or_404(EtapeParcours, pk=etape_pk, version=version)
    form = EtapeParcoursForm(request.POST or None, instance=etape)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "L’étape a été enregistrée dans le brouillon.")
        return redirect("parcours:administration_version", version_pk=version.pk)
    return render(request, "parcours/modifier_etape.html", {
        "version": version, "etape": etape, "form": form,
    })


@login_required
def gerer_objectifs(request, version_pk, etape_pk):
    version = get_object_or_404(
        VersionParcours,
        pk=version_pk,
        centre__in=centres_administrables(request.user),
        statut=VersionParcours.Statut.BROUILLON,
    )
    etape = get_object_or_404(EtapeParcours, pk=etape_pk, version=version)
    form = ObjectifParcoursForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        base = slugify(form.cleaned_data["titre"], allow_unicode=False)[:48] or "objectif"
        code = base
        suffixe = 2
        while etape.objectifs.filter(code=code).exists():
            code = f"{base[:48]}-{suffixe}"
            suffixe += 1
        ordre = (etape.objectifs.aggregate(max_ordre=Max("ordre"))["max_ordre"] or 0) + 1
        objectif = form.save(commit=False)
        objectif.etape = etape
        objectif.code = code
        objectif.ordre = ordre
        objectif.save()
        messages.success(request, "L’objectif pédagogique a été ajouté au brouillon.")
        return redirect("parcours:modifier_objectif", version_pk=version.pk, etape_pk=etape.pk, objectif_pk=objectif.pk)
    return render(request, "parcours/gerer_objectifs.html", {
        "version": version,
        "etape": etape,
        "objectifs": etape.objectifs.all(),
        "form": form,
    })


@login_required
def modifier_objectif(request, version_pk, etape_pk, objectif_pk):
    version = get_object_or_404(
        VersionParcours,
        pk=version_pk,
        centre__in=centres_administrables(request.user),
        statut=VersionParcours.Statut.BROUILLON,
    )
    etape = get_object_or_404(EtapeParcours, pk=etape_pk, version=version)
    objectif = get_object_or_404(ObjectifParcours, pk=objectif_pk, etape=etape)
    form = ObjectifParcoursForm(request.POST or None, instance=objectif)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "L’objectif a été enregistré dans le brouillon.")
        return redirect("parcours:modifier_objectif", version_pk=version.pk, etape_pk=etape.pk, objectif_pk=objectif.pk)
    return render(request, "parcours/modifier_objectif.html", {
        "version": version,
        "etape": etape,
        "objectif": objectif,
        "form": form,
        "questions": objectif.questions_qcm.all(),
        "question_form": QuestionQCMForm(),
        "supports": objectif.supports_pedagogiques.all(),
    })


@login_required
def gerer_ressources(request, version_pk, etape_pk, objectif_pk=None):
    version = get_object_or_404(
        VersionParcours,
        pk=version_pk,
        centre__in=centres_administrables(request.user),
        statut=VersionParcours.Statut.BROUILLON,
    )
    etape = get_object_or_404(EtapeParcours, pk=etape_pk, version=version)
    objectif = None
    if objectif_pk is not None:
        objectif = get_object_or_404(ObjectifParcours, pk=objectif_pk, etape=etape)
    supports = RessourcePedagogique.objects.select_related("fichier").filter(
        etape=etape, objectif=objectif
    )
    prochain_ordre = (supports.aggregate(max_ordre=Max("ordre"))["max_ordre"] or 0) + 1
    form = RessourcePedagogiqueForm(
        request.POST or None,
        request.FILES or None,
        initial={"ordre": prochain_ordre},
    )
    if request.method == "POST" and form.is_valid():
        fichier = form.cleaned_data["fichier"]
        contenu = fichier.read()
        with transaction.atomic():
            fichier_pedagogique = FichierPedagogique.objects.create(
                nom_fichier=sanitize_filename(fichier.name)[:200],
                contenu=contenu,
                taille=len(contenu),
            )
            RessourcePedagogique.objects.create(
                etape=etape,
                objectif=objectif,
                titre=form.cleaned_data["titre"],
                description=form.cleaned_data["description"],
                fichier=fichier_pedagogique,
                telechargeable=form.cleaned_data["telechargeable"],
                inclure_livret_final=form.cleaned_data["inclure_livret_final"],
                ordre=form.cleaned_data["ordre"],
            )
        messages.success(request, "Le PDF a été ajouté au brouillon du parcours.")
        if objectif:
            return redirect("parcours:modifier_objectif", version_pk=version.pk, etape_pk=etape.pk, objectif_pk=objectif.pk)
        return redirect("parcours:gerer_ressources", version_pk=version.pk, etape_pk=etape.pk)
    return render(request, "parcours/gerer_ressources.html", {
        "version": version,
        "etape": etape,
        "objectif": objectif,
        "supports": supports,
        "form": form,
    })


@login_required
@require_POST
def supprimer_ressource(request, version_pk, etape_pk, ressource_pk):
    version = get_object_or_404(
        VersionParcours,
        pk=version_pk,
        centre__in=centres_administrables(request.user),
        statut=VersionParcours.Statut.BROUILLON,
    )
    etape = get_object_or_404(EtapeParcours, pk=etape_pk, version=version)
    ressource = get_object_or_404(RessourcePedagogique, pk=ressource_pk, etape=etape)
    objectif = ressource.objectif
    ressource.delete()
    messages.success(request, "Le support PDF a été retiré du brouillon.")
    if objectif:
        return redirect("parcours:modifier_objectif", version_pk=version.pk, etape_pk=etape.pk, objectif_pk=objectif.pk)
    return redirect("parcours:gerer_ressources", version_pk=version.pk, etape_pk=etape.pk)


@login_required
def consulter_ressource(request, ressource_pk):
    ressource = get_object_or_404(
        RessourcePedagogique.objects.select_related("etape__version", "fichier"),
        pk=ressource_pk,
    )
    est_admin_centre = centres_administrables(request.user).filter(
        pk=ressource.etape.version.centre_id
    ).exists()
    est_stagiaire_autorise = False
    if getattr(request.user, "role", None) == Utilisateur.Role.ELEVE:
        progression = _progression_stagiaire(request)
        est_stagiaire_autorise = bool(
            progression and progression.version_id == ressource.etape.version_id
        )
    if not est_admin_centre and not est_stagiaire_autorise:
        raise PermissionDenied

    telecharger = request.GET.get("telecharger") == "1"
    if telecharger and est_stagiaire_autorise and not ressource.telechargeable:
        raise PermissionDenied
    response = FileResponse(
        BytesIO(bytes(ressource.fichier.contenu)),
        as_attachment=telecharger,
        filename=ressource.fichier.nom_fichier,
        content_type="application/pdf",
    )
    response["Content-Disposition"] = content_disposition_header(
        telecharger, ressource.fichier.nom_fichier
    )
    response["X-Content-Type-Options"] = "nosniff"
    response["X-Frame-Options"] = "SAMEORIGIN"
    response["Cache-Control"] = "private, no-store"
    return response


@login_required
@require_POST
def ajouter_question_qcm(request, version_pk, etape_pk, objectif_pk):
    version = get_object_or_404(
        VersionParcours,
        pk=version_pk,
        centre__in=centres_administrables(request.user),
        statut=VersionParcours.Statut.BROUILLON,
    )
    etape = get_object_or_404(EtapeParcours, pk=etape_pk, version=version)
    objectif = get_object_or_404(ObjectifParcours, pk=objectif_pk, etape=etape)
    form = QuestionQCMForm(request.POST)
    if form.is_valid():
        question = form.save(commit=False)
        question.objectif = objectif
        question.ordre = (objectif.questions_qcm.aggregate(max_ordre=Max("ordre"))["max_ordre"] or 0) + 1
        question.save()
        messages.success(request, "La question a été ajoutée au QCM.")
    else:
        messages.error(request, "Vérifie la question, les propositions et le numéro de la bonne réponse.")
    return redirect("parcours:modifier_objectif", version_pk=version.pk, etape_pk=etape.pk, objectif_pk=objectif.pk)


@login_required
def modifier_question_qcm(request, version_pk, etape_pk, objectif_pk, question_pk):
    version = get_object_or_404(
        VersionParcours,
        pk=version_pk,
        centre__in=centres_administrables(request.user),
        statut=VersionParcours.Statut.BROUILLON,
    )
    etape = get_object_or_404(EtapeParcours, pk=etape_pk, version=version)
    objectif = get_object_or_404(ObjectifParcours, pk=objectif_pk, etape=etape)
    question = get_object_or_404(QuestionQCM, pk=question_pk, objectif=objectif)
    form = QuestionQCMForm(request.POST or None, instance=question)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "La question du QCM a été enregistrée.")
        return redirect("parcours:modifier_objectif", version_pk=version.pk, etape_pk=etape.pk, objectif_pk=objectif.pk)
    return render(request, "parcours/modifier_question_qcm.html", {
        "version": version,
        "etape": etape,
        "objectif": objectif,
        "question": question,
        "form": form,
    })


@login_required
@require_POST
def supprimer_question_qcm(request, version_pk, etape_pk, objectif_pk, question_pk):
    version = get_object_or_404(
        VersionParcours,
        pk=version_pk,
        centre__in=centres_administrables(request.user),
        statut=VersionParcours.Statut.BROUILLON,
    )
    etape = get_object_or_404(EtapeParcours, pk=etape_pk, version=version)
    objectif = get_object_or_404(ObjectifParcours, pk=objectif_pk, etape=etape)
    question = get_object_or_404(QuestionQCM, pk=question_pk, objectif=objectif)
    if objectif.progressions.exists():
        messages.error(request, "Cette question est déjà utilisée par une progression ; elle ne peut pas être supprimée.")
    else:
        question.delete()
        for ordre, item in enumerate(objectif.questions_qcm.order_by("ordre", "pk"), start=1):
            QuestionQCM.objects.filter(pk=item.pk).update(ordre=ordre)
        messages.success(request, "La question a été supprimée du brouillon.")
    return redirect("parcours:modifier_objectif", version_pk=version.pk, etape_pk=etape.pk, objectif_pk=objectif.pk)


@login_required
@require_POST
def ajouter_etape_personnalisee(request, version_pk):
    version = get_object_or_404(
        VersionParcours,
        pk=version_pk,
        centre__in=centres_administrables(request.user),
        statut=VersionParcours.Statut.BROUILLON,
    )
    form = EtapePersonnaliseeForm(request.POST)
    if not form.is_valid():
        erreurs = " ".join(error for values in form.errors.values() for error in values)
        messages.error(request, "Étape non ajoutée : " + erreurs)
        return redirect("parcours:administration_version", version_pk=version.pk)
    ordre = (version.etapes.aggregate(max_ordre=Max("ordre"))["max_ordre"] or 0) + 1
    EtapeParcours.objects.create(
        version=version,
        code=f"complement-{uuid4().hex[:12]}",
        est_personnalisee=True,
        ordre=ordre,
        titre=form.cleaned_data["titre"],
        objectif=form.cleaned_data["objectif"],
    )
    messages.success(request, "L’étape complémentaire a été ajoutée au brouillon.")
    return redirect("parcours:administration_version", version_pk=version.pk)


@login_required
@require_POST
def publier_version(request, version_pk):
    version = get_object_or_404(
        VersionParcours,
        pk=version_pk,
        centre__in=centres_administrables(request.user),
    )
    try:
        version.publier()
    except ValidationError as exc:
        messages.error(request, "Publication impossible : " + " ".join(exc.messages))
    else:
        messages.success(request, f"La version v{version.numero} est publiée pour {version.centre.nom}.")
    return redirect("parcours:administration_version", version_pk=version.pk)


@login_required
@require_POST
def gerer_sous_etapes(request, version_pk, etape_pk):
    """Gère les sous-étapes uniquement dans un brouillon du centre autorisé."""
    version = get_object_or_404(
        VersionParcours,
        pk=version_pk,
        centre__in=centres_administrables(request.user),
        statut=VersionParcours.Statut.BROUILLON,
    )
    etape = get_object_or_404(EtapeParcours, pk=etape_pk, version=version)
    operation = request.POST.get("operation")

    if operation == "ajouter":
        form = SousEtapeContenuForm(request.POST)
        if form.is_valid():
            base = slugify(form.cleaned_data["titre"], allow_unicode=False)[:40] or "sous-etape"
            code = base
            suffixe = 2
            while etape.sous_etapes.filter(code=code).exists():
                code = f"{base[:44]}-{suffixe}"
                suffixe += 1
            ordre = (etape.sous_etapes.aggregate(max_ordre=Max("ordre"))["max_ordre"] or 0) + 1
            SousEtapeParcours.objects.create(
                etape=etape,
                code=code,
                ordre=ordre,
                titre=form.cleaned_data["titre"],
                consigne=form.cleaned_data["consigne"],
            )
            messages.success(request, "La sous-étape a été ajoutée.")
        else:
            messages.error(request, "Vérifie le titre et la consigne de la sous-étape.")
    elif operation in {"modifier", "supprimer", "monter", "descendre"}:
        sous_etape = get_object_or_404(SousEtapeParcours, pk=request.POST.get("sous_etape"), etape=etape)
        if operation == "modifier":
            form = SousEtapeContenuForm(request.POST, instance=sous_etape)
            if form.is_valid():
                form.save()
                messages.success(request, "La sous-étape a été enregistrée.")
            else:
                messages.error(request, "Vérifie les informations de la sous-étape.")
        elif operation == "supprimer":
            if sous_etape.progressions.exists():
                messages.error(request, "Cette sous-étape a déjà une progression et ne peut pas être supprimée.")
            else:
                sous_etape.delete()
                for ordre, item in enumerate(etape.sous_etapes.order_by("ordre", "pk"), start=1):
                    SousEtapeParcours.objects.filter(pk=item.pk).update(ordre=ordre)
                messages.success(request, "La sous-étape a été supprimée.")
        else:
            autres = list(etape.sous_etapes.order_by("ordre", "pk"))
            position = next(i for i, item in enumerate(autres) if item.pk == sous_etape.pk)
            cible_index = position - 1 if operation == "monter" else position + 1
            if 0 <= cible_index < len(autres):
                cible = autres[cible_index]
                ordre_initial = sous_etape.ordre
                ordre_cible = cible.ordre
                with transaction.atomic():
                    temporaire = max(item.ordre for item in autres) + 1
                    SousEtapeParcours.objects.filter(pk=sous_etape.pk).update(ordre=temporaire)
                    SousEtapeParcours.objects.filter(pk=cible.pk).update(ordre=ordre_initial)
                    SousEtapeParcours.objects.filter(pk=sous_etape.pk).update(ordre=ordre_cible)
                messages.success(request, "L’ordre des sous-étapes a été mis à jour.")
    else:
        messages.error(request, "Action inconnue.")

    return redirect("parcours:gerer_sous_etapes", version_pk=version.pk, etape_pk=etape.pk)


@login_required
def gerer_sous_etapes_page(request, version_pk, etape_pk):
    version = get_object_or_404(
        VersionParcours,
        pk=version_pk,
        centre__in=centres_administrables(request.user),
    )
    etape = get_object_or_404(EtapeParcours, pk=etape_pk, version=version)
    return render(request, "parcours/gerer_sous_etapes.html", {
        "version": version,
        "etape": etape,
        "sous_etapes": etape.sous_etapes.all(),
        "modifiable": version.statut == VersionParcours.Statut.BROUILLON,
    })


def _progression_stagiaire(request, etape_pk=None):
    if request.user.role != Utilisateur.Role.ELEVE or not request.user.is_valide or not request.user.centre_id:
        raise Http404
    if not _parcours_est_actif(request.user.centre_id):
        return None
    progressions = ProgressionParcours.objects.filter(
        stagiaire=request.user,
        version__centre_id=request.user.centre_id,
        statut=ProgressionParcours.Statut.EN_COURS,
    ).select_related("version", "version__centre", "version__parcours")
    if etape_pk is not None:
        etape = EtapeParcours.objects.filter(pk=etape_pk).select_related("version").first()
        if etape is None or etape.version.centre_id != request.user.centre_id:
            raise Http404
        progressions = progressions.filter(version_id=etape.version_id)
    else:
        progression_id = request.GET.get("progression")
        if progression_id and progression_id.isdigit():
            progressions = progressions.filter(pk=progression_id)
    progression = progressions.order_by("-date_debut").first()
    if progression is None:
        return None

    etapes = progression.version.etapes.prefetch_related("sous_etapes").all()
    for etape in etapes:
        reponse, _ = ReponseEtapeParcours.objects.get_or_create(
            progression=progression,
            etape=etape,
        )
        for sous_etape in etape.sous_etapes.all():
            ProgressionSousEtape.objects.get_or_create(
                reponse_etape=reponse,
                sous_etape=sous_etape,
            )
    return progression


@login_required
def mon_parcours(request):
    progression = _progression_stagiaire(request)
    progressions_actives = ProgressionParcours.objects.filter(
        stagiaire=request.user,
        version__centre_id=request.user.centre_id,
        statut=ProgressionParcours.Statut.EN_COURS,
    ).select_related("version", "version__parcours").order_by("-date_debut")
    versions_deja_traitees = ProgressionParcours.objects.filter(
        stagiaire=request.user,
        statut__in=[
            ProgressionParcours.Statut.EN_COURS,
            ProgressionParcours.Statut.TERMINEE,
        ],
    ).values_list("version_id", flat=True)
    versions_disponibles = VersionParcours.objects.filter(
        centre_id=request.user.centre_id,
        est_courante=True,
        statut=VersionParcours.Statut.PUBLIEE,
    ).exclude(pk__in=versions_deja_traitees).select_related(
        "parcours"
    ).order_by("parcours__nom")
    historique = []
    anciennes = ProgressionParcours.objects.filter(
        stagiaire=request.user,
        statut__in=[
            ProgressionParcours.Statut.ABANDONNEE,
            ProgressionParcours.Statut.TERMINEE,
        ],
    ).select_related("version", "version__parcours").order_by("-date_modification")
    for ancienne in anciennes:
        total_objectifs = ObjectifParcours.objects.filter(etape__version=ancienne.version).count()
        objectifs_valides_ids = TentativeQCM.objects.filter(
            progression_objectif__reponse_etape__progression=ancienne,
            est_validee=True,
        ).values_list("progression_objectif__objectif_id", flat=True).distinct()
        objectifs_valides = list(
            ObjectifParcours.objects.filter(
                etape__version=ancienne.version,
                pk__in=objectifs_valides_ids,
            ).select_related("etape").order_by("etape__ordre", "ordre")
        )
        historique.append({
            "progression": ancienne,
            "total_objectifs": total_objectifs,
            "objectifs_valides": objectifs_valides,
        })
    demande_en_attente = DemandeChangementParcours.objects.filter(
        stagiaire=request.user,
        statut=DemandeChangementParcours.Statut.EN_ATTENTE,
    ).select_related("version_cible", "version_cible__parcours").first()
    derniere_demande = DemandeChangementParcours.objects.filter(
        stagiaire=request.user,
    ).exclude(
        statut=DemandeChangementParcours.Statut.EN_ATTENTE,
    ).select_related("version_cible", "version_cible__parcours").order_by("-date_decision").first()
    if progression is None:
        return render(request, "parcours/mon_parcours.html", {
            "progression": None,
            "progressions_actives": progressions_actives,
            "etapes": [],
            "versions_disponibles": versions_disponibles,
            "demande_en_attente": None,
            "derniere_demande": derniere_demande,
            "historique": historique,
            "parcours_desactive": not _parcours_est_actif(request.user.centre_id),
        })
    etapes = progression.version.etapes.prefetch_related("sous_etapes", "objectifs").all()
    donnees_etapes = []
    for etape in etapes:
        reponse = ReponseEtapeParcours.objects.get(progression=progression, etape=etape)
        sous_etapes = [
            (sous_etape, ProgressionSousEtape.objects.get(
                reponse_etape=reponse, sous_etape=sous_etape
            ))
            for sous_etape in etape.sous_etapes.all()
        ]
        donnees_etapes.append({
            "etape": etape,
            "reponse": reponse,
            "sous_etapes": sous_etapes,
            "total_objectifs": etape.objectifs.count(),
            "objectifs_valides": sum(
                TentativeQCM.objects.filter(
                    progression_objectif__reponse_etape=reponse,
                    progression_objectif__objectif=objectif,
                    est_validee=True,
                ).exists()
                for objectif in etape.objectifs.all()
            ),
        })
    return render(request, "parcours/mon_parcours.html", {
        "progression": progression,
        "progressions_actives": progressions_actives,
        "etapes": donnees_etapes,
        "versions_disponibles": versions_disponibles,
        "demande_en_attente": demande_en_attente,
        "derniere_demande": derniere_demande,
        "historique": historique,
    })


@login_required
@require_POST
def commencer_parcours(request, version_pk=None):
    if request.user.role != Utilisateur.Role.ELEVE or not request.user.is_valide or not request.user.centre_id:
        raise Http404
    if not _parcours_est_actif(request.user.centre_id):
        raise Http404
    version_pk = version_pk or request.POST.get("version_pk")
    version = get_object_or_404(
        VersionParcours,
        pk=version_pk,
        centre_id=request.user.centre_id,
        est_courante=True,
        statut=VersionParcours.Statut.PUBLIEE,
    )
    progression, creee = ProgressionParcours.objects.get_or_create(
        stagiaire=request.user,
        version=version,
        defaults={"statut": ProgressionParcours.Statut.EN_COURS},
    )
    if progression.statut == ProgressionParcours.Statut.TERMINEE:
        messages.info(request, f"Tu as déjà terminé « {version.parcours.nom} », v{version.numero}.")
    else:
        if progression.statut == ProgressionParcours.Statut.ABANDONNEE:
            progression.statut = ProgressionParcours.Statut.EN_COURS
            progression.date_fin = None
            progression.save(update_fields=["statut", "date_fin", "date_modification"])
        if creee:
            messages.success(request, f"Tu as commencé « {version.parcours.nom} », v{version.numero}.")
        else:
            messages.success(request, f"« {version.parcours.nom} », v{version.numero}, est ajouté à tes parcours en cours.")
    return redirect("parcours:mon_parcours")


@login_required
@require_POST
def demander_changement_parcours(request):
    if request.user.role != Utilisateur.Role.ELEVE or not request.user.is_valide or not request.user.centre_id:
        raise Http404
    if not _parcours_est_actif(request.user.centre_id):
        raise Http404
    progression_id = request.POST.get("progression_source", "")
    if progression_id and not progression_id.isdigit():
        messages.error(request, "Sélection de parcours invalide.")
        return redirect("parcours:mon_parcours")
    progression = ProgressionParcours.objects.filter(
        pk=progression_id,
        stagiaire=request.user,
        version__centre_id=request.user.centre_id,
        statut=ProgressionParcours.Statut.EN_COURS,
    ).select_related("version", "version__parcours").first() if progression_id else _progression_stagiaire(request)
    if progression is None:
        messages.error(request, "Sélectionne le parcours que tu souhaites remplacer.")
        return redirect("parcours:mon_parcours")
    if DemandeChangementParcours.objects.filter(
        stagiaire=request.user,
        statut=DemandeChangementParcours.Statut.EN_ATTENTE,
    ).exists():
        messages.info(request, "Une demande de changement est déjà en attente de décision.")
        return redirect("parcours:mon_parcours")
    version = get_object_or_404(
        VersionParcours,
        pk=request.POST.get("version_cible"),
        centre_id=request.user.centre_id,
        est_courante=True,
        statut=VersionParcours.Statut.PUBLIEE,
    )
    motif = (request.POST.get("motif") or "").strip()
    try:
        demande = DemandeChangementParcours(
            stagiaire=request.user,
            progression_source=progression,
            version_cible=version,
            motif=motif,
        )
        demande.full_clean()
        demande.save()
    except (ValidationError, IntegrityError) as exc:
        erreurs = " ".join(exc.messages) if isinstance(exc, ValidationError) else "Une autre demande vient d’être créée."
        messages.error(request, "Demande non enregistrée : " + erreurs)
    else:
        messages.success(
            request,
            f"Ta demande pour « {version.parcours.nom} », v{version.numero}, a été envoyée à ton référent. "
            "Ton parcours actuel reste accessible jusqu’à sa décision.",
        )
    return redirect("parcours:mon_parcours")



@login_required
@require_POST
def attribuer_parcours_eleve(request, eleve_pk):
    eleve = get_object_or_404(
        Utilisateur,
        pk=eleve_pk,
        role=Utilisateur.Role.ELEVE,
        is_valide=True,
    )
    if not eleve.centre_id or not _version_est_dans_perimetre_referent(
        request.user, eleve.centre_id
    ):
        raise Http404

    identifiants = request.POST.getlist("versions")
    if any(not identifiant.isdigit() for identifiant in identifiants):
        raise Http404
    if not identifiants:
        messages.info(request, "Sélectionne au moins un parcours publié à attribuer.")
        return redirect("staff:detail_eleve", pk=eleve.pk)
    versions = list(
        VersionParcours.objects.filter(
            pk__in=identifiants,
            centre_id=eleve.centre_id,
            statut=VersionParcours.Statut.PUBLIEE,
            est_courante=True,
        ).select_related("parcours")
    )
    if len(versions) != len(set(identifiants)):
        raise Http404

    ajoutees = 0
    deja_actives = 0
    deja_terminees = 0
    with transaction.atomic():
        for version in versions:
            progression, creee = ProgressionParcours.objects.get_or_create(
                stagiaire=eleve,
                version=version,
                defaults={"statut": ProgressionParcours.Statut.EN_COURS},
            )
            if creee:
                ajoutees += 1
            elif progression.statut == ProgressionParcours.Statut.ABANDONNEE:
                progression.statut = ProgressionParcours.Statut.EN_COURS
                progression.date_fin = None
                progression.save(update_fields=["statut", "date_fin", "date_modification"])
                ajoutees += 1
            elif progression.statut == ProgressionParcours.Statut.TERMINEE:
                deja_terminees += 1
            else:
                deja_actives += 1

    messages.success(
        request,
        f"{ajoutees} parcours attribué(s) au stagiaire. "
        f"{deja_actives} déjà en cours ; {deja_terminees} déjà terminé(s).",
    )
    return redirect("staff:detail_eleve", pk=eleve.pk)


def _version_est_dans_perimetre_referent(user, centre_id):
    if user.is_superuser or user.role == Utilisateur.Role.ADMIN:
        return True
    return (
        user.role == Utilisateur.Role.SUPERVISEUR
        and user.is_valide
        and ScopeSuperviseur.objects.filter(
            superviseur=user,
            centre_id=centre_id,
            is_active=True,
        ).exists()
    )


@login_required
def demandes_changement_parcours(request):
    if request.user.is_superuser or request.user.role == Utilisateur.Role.ADMIN:
        demandes = DemandeChangementParcours.objects.all()
    elif request.user.role == Utilisateur.Role.SUPERVISEUR and request.user.is_valide:
        centres = ScopeSuperviseur.objects.filter(
            superviseur=request.user,
            is_active=True,
        ).values_list("centre_id", flat=True)
        demandes = DemandeChangementParcours.objects.filter(
            version_cible__centre_id__in=centres
        )
    else:
        raise Http404
    demandes = demandes.select_related(
        "stagiaire", "progression_source__version__parcours",
        "version_cible__parcours", "decide_par",
    )
    return render(request, "parcours/demandes_changement.html", {
        "demandes": demandes,
        "en_attente": DemandeChangementParcours.Statut.EN_ATTENTE,
    })


@login_required
@require_POST
def traiter_demande_changement(request, demande_pk):
    demande = get_object_or_404(
        DemandeChangementParcours.objects.select_related(
            "stagiaire", "progression_source", "version_cible", "version_cible__parcours"
        ),
        pk=demande_pk,
    )
    if not _version_est_dans_perimetre_referent(request.user, demande.version_cible.centre_id):
        raise Http404
    action = request.POST.get("action")
    if action not in {"accepter", "refuser"}:
        messages.error(request, "Décision inconnue.")
        return redirect("parcours:demandes_changement_parcours")

    try:
        with transaction.atomic():
            demande = DemandeChangementParcours.objects.select_for_update().select_related(
                "progression_source", "version_cible", "version_cible__parcours"
            ).get(pk=demande.pk)
            if demande.statut != DemandeChangementParcours.Statut.EN_ATTENTE:
                messages.info(request, "Cette demande a déjà été traitée.")
                return redirect("parcours:demandes_changement_parcours")
            if action == "accepter":
                source = ProgressionParcours.objects.select_for_update().get(
                    pk=demande.progression_source_id
                )
                cible = demande.version_cible
                if source.statut != ProgressionParcours.Statut.EN_COURS:
                    messages.error(request, "La progression de départ a changé ; la demande doit être réexaminée.")
                    return redirect("parcours:demandes_changement_parcours")
                if cible.statut != VersionParcours.Statut.PUBLIEE or not cible.est_courante:
                    messages.error(request, "La version demandée n’est plus courante ; la demande reste en attente.")
                    return redirect("parcours:demandes_changement_parcours")
                cible_existante = ProgressionParcours.objects.filter(
                    stagiaire=demande.stagiaire,
                    version=cible,
                ).first()
                if cible_existante and cible_existante.statut == ProgressionParcours.Statut.TERMINEE:
                    messages.error(request, "Le stagiaire a déjà terminé cette version ; choisis une autre version.")
                    return redirect("parcours:demandes_changement_parcours")
                source.statut = ProgressionParcours.Statut.ABANDONNEE
                source.date_fin = timezone.now()
                source.save(update_fields=["statut", "date_fin", "date_modification"])
                if cible_existante:
                    cible_existante.statut = ProgressionParcours.Statut.EN_COURS
                    cible_existante.date_fin = None
                    cible_existante.save(update_fields=["statut", "date_fin", "date_modification"])
                else:
                    ProgressionParcours.objects.create(
                        stagiaire=demande.stagiaire,
                        version=cible,
                    )
                demande.statut = DemandeChangementParcours.Statut.ACCEPTEE
            else:
                demande.statut = DemandeChangementParcours.Statut.REFUSEE
            demande.decide_par = request.user
            demande.motif_decision = (request.POST.get("motif_decision") or "").strip()
            demande.date_decision = timezone.now()
            demande.save(update_fields=[
                "statut", "decide_par", "motif_decision", "date_decision"
            ])
    except IntegrityError:
        messages.error(request, "La progression a changé pendant le traitement. Recharge et réessaie.")
        return redirect("parcours:demandes_changement_parcours")

    messages.success(
        request,
        "La demande est acceptée ; le nouveau parcours démarre et l’ancien reste dans l’historique."
        if action == "accepter"
        else "La demande est refusée ; la progression actuelle est conservée.",
    )
    return redirect("parcours:demandes_changement_parcours")

def _recalculer_etat_etape_objectifs(reponse):
    objectifs = list(reponse.etape.objectifs.all())
    if not objectifs:
        return
    valides = [
        TentativeQCM.objects.filter(
            progression_objectif__reponse_etape=reponse,
            progression_objectif__objectif=objectif,
            est_validee=True,
        ).exists()
        for objectif in objectifs
    ]
    if all(valides):
        nouvel_etat = ReponseEtapeParcours.Etat.TERMINEE
    elif any(valides) or reponse.progressions_objectifs.exclude(auto_evaluation="").exists() or reponse.progressions_objectifs.exclude(
        sous_etapes_etats={}
    ).exists() or TentativeQCM.objects.filter(
        progression_objectif__reponse_etape=reponse
    ).exists():
        nouvel_etat = ReponseEtapeParcours.Etat.EN_COURS
    else:
        nouvel_etat = ReponseEtapeParcours.Etat.A_FAIRE
    if reponse.etat != nouvel_etat:
        reponse.etat = nouvel_etat
        reponse.save()


@login_required
def etape_stagiaire(request, etape_pk):
    progression = _progression_stagiaire(request, etape_pk=etape_pk)
    if progression is None:
        return redirect("parcours:mon_parcours")
    etape = get_object_or_404(EtapeParcours, pk=etape_pk, version=progression.version)
    reponse, _ = ReponseEtapeParcours.objects.get_or_create(progression=progression, etape=etape)
    sous_etapes = []
    for sous_etape in etape.sous_etapes.all():
        progression_sous_etape, _ = ProgressionSousEtape.objects.get_or_create(
            reponse_etape=reponse,
            sous_etape=sous_etape,
        )
        sous_etapes.append((sous_etape, progression_sous_etape))

    objectifs_data = []
    for objectif in etape.objectifs.prefetch_related(
        "questions_qcm", "supports_pedagogiques__fichier"
    ).all():
        progression_objectif, _ = ProgressionObjectif.objects.get_or_create(
            reponse_etape=reponse,
            objectif=objectif,
        )
        tentatives = list(progression_objectif.tentatives_qcm.all())
        tentative_recente = tentatives[0] if tentatives else None
        questions_qcm = []
        for question in objectif.questions_qcm.all():
            selected = None
            est_correcte = None
            if tentative_recente:
                selected = tentative_recente.reponses.get(str(question.pk))
                est_correcte = selected == question.bonne_reponse
            questions_qcm.append({
                "question": question,
                "selected": selected,
                "selected_text": (
                    question.choix[selected - 1]
                    if selected and 0 < selected <= len(question.choix)
                    else ""
                ),
                "est_correcte": est_correcte,
                "bonne_reponse_texte": (
                    question.choix[question.bonne_reponse - 1]
                    if 0 < question.bonne_reponse <= len(question.choix)
                    else ""
                ),
            })
        objectifs_data.append({
            "objectif": objectif,
            "supports": objectif.supports_pedagogiques.all(),
            "progression": progression_objectif,
            "sous_etapes": [
                {"index": index, "texte": texte, "faite": progression_objectif.sous_etapes_etats.get(str(index), False)}
                for index, texte in enumerate(objectif.sous_etapes or [])
            ],
            "questions": questions_qcm,
            "tentative_recente": tentative_recente,
            "nombre_tentatives": len(tentatives),
            "meilleur_score": max((item.score for item in tentatives), default=None),
            "est_valide": any(item.est_validee for item in tentatives),
        })

    if request.method == "POST":
        form_class = AideEtapeForm if objectifs_data else ProgressionEtapeForm
        form = form_class(request.POST, instance=reponse)
        if form.is_valid():
            reponse = form.save(commit=False)
            reponse.reponses = {
                str(index): request.POST.get(f"reponse_{index}", "").strip()
                for index, _ in enumerate(etape.questions)
            }
            reponse.save()
            messages.success(request, "Ton point d’avancement a été enregistré.")
            return redirect("parcours:etape_stagiaire", etape_pk=etape.pk)
    else:
        form = ProgressionEtapeForm(instance=reponse)

    if request.method == "POST" and form.errors:
        reponses_saisies = {
            str(index): request.POST.get(f"reponse_{index}", "")
            for index, _ in enumerate(etape.questions)
        }
    else:
        reponses_saisies = reponse.reponses
    questions_reponses = [
        {"question": question, "reponse": reponses_saisies.get(str(index), "")}
        for index, question in enumerate(etape.questions)
    ]
    return render(request, "parcours/etape_stagiaire.html", {
        "progression": progression,
        "etape": etape,
        "reponse": reponse,
        "sous_etapes": sous_etapes,
      "supports_etape": etape.supports_pedagogiques.select_related("fichier").filter(
          objectif__isnull=True
      ),
        "objectifs_data": objectifs_data,
        "objectifs_total": len(objectifs_data),
        "objectifs_valides": sum(item["est_valide"] for item in objectifs_data),
        "auto_evaluation_choices": ProgressionObjectif.AutoEvaluation.choices,
        "questions_reponses": questions_reponses,
        "sous_etape_etats": ProgressionSousEtape.Etat.choices,
        "form": form,
    })


@login_required
@require_POST
def auto_evaluer_objectif(request, etape_pk, objectif_pk):
    progression = _progression_stagiaire(request, etape_pk=etape_pk)
    if progression is None:
        return redirect("parcours:mon_parcours")
    etape = get_object_or_404(EtapeParcours, pk=etape_pk, version=progression.version)
    objectif = get_object_or_404(ObjectifParcours, pk=objectif_pk, etape=etape)
    valeur = request.POST.get("auto_evaluation", "")
    if valeur not in ProgressionObjectif.AutoEvaluation.values:
        messages.error(request, "Choisis une autoévaluation avant de l’enregistrer.")
        return redirect("parcours:etape_stagiaire", etape_pk=etape.pk)
    reponse, _ = ReponseEtapeParcours.objects.get_or_create(progression=progression, etape=etape)
    progression_objectif, _ = ProgressionObjectif.objects.get_or_create(
        reponse_etape=reponse,
        objectif=objectif,
    )
    if progression_objectif.auto_evaluation != valeur:
        progression_objectif.auto_evaluation = valeur
        progression_objectif.save()
        HistoriqueAutoEvaluationObjectif.objects.create(
            progression_objectif=progression_objectif,
            valeur=valeur,
        )
    _recalculer_etat_etape_objectifs(reponse)
    messages.success(request, "Ton autoévaluation a été enregistrée.")
    return redirect("parcours:etape_stagiaire", etape_pk=etape.pk)


@login_required
@require_POST
def enregistrer_checklist_objectif(request, etape_pk, objectif_pk):
    progression = _progression_stagiaire(request, etape_pk=etape_pk)
    if progression is None:
        return redirect("parcours:mon_parcours")
    etape = get_object_or_404(EtapeParcours, pk=etape_pk, version=progression.version)
    objectif = get_object_or_404(ObjectifParcours, pk=objectif_pk, etape=etape)
    reponse, _ = ReponseEtapeParcours.objects.get_or_create(progression=progression, etape=etape)
    progression_objectif, _ = ProgressionObjectif.objects.get_or_create(
        reponse_etape=reponse,
        objectif=objectif,
    )
    progression_objectif.sous_etapes_etats = {
        str(index): request.POST.get(f"sous_etape_{index}") == "on"
        for index, _ in enumerate(objectif.sous_etapes or [])
    }
    progression_objectif.save()
    _recalculer_etat_etape_objectifs(reponse)
    messages.success(request, "Ta checklist a été enregistrée.")
    return redirect("parcours:etape_stagiaire", etape_pk=etape.pk)


@login_required
@require_POST
def soumettre_qcm_objectif(request, etape_pk, objectif_pk):
    progression = _progression_stagiaire(request, etape_pk=etape_pk)
    if progression is None:
        return redirect("parcours:mon_parcours")
    etape = get_object_or_404(EtapeParcours, pk=etape_pk, version=progression.version)
    objectif = get_object_or_404(ObjectifParcours, pk=objectif_pk, etape=etape)
    questions = list(objectif.questions_qcm.all())
    if not questions:
        messages.error(request, "Ce QCM n’est pas encore disponible.")
        return redirect("parcours:etape_stagiaire", etape_pk=etape.pk)
    reponses = {}
    correctes = 0
    for question in questions:
        raw = request.POST.get(f"question_{question.pk}", "")
        try:
            choix = int(raw)
        except (TypeError, ValueError):
            choix = 0
        if choix < 1 or choix > len(question.choix):
            messages.error(request, "Réponds à chaque question avant de valider le QCM.")
            return redirect("parcours:etape_stagiaire", etape_pk=etape.pk)
        reponses[str(question.pk)] = choix
        if choix == question.bonne_reponse:
            correctes += 1
    nombre_questions = len(questions)
    score = (Decimal(correctes) * Decimal(100) / Decimal(nombre_questions)).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    reponse, _ = ReponseEtapeParcours.objects.get_or_create(progression=progression, etape=etape)
    progression_objectif, _ = ProgressionObjectif.objects.get_or_create(
        reponse_etape=reponse,
        objectif=objectif,
    )
    tentative = TentativeQCM.objects.create(
        progression_objectif=progression_objectif,
        reponses=reponses,
        score=score,
        nombre_bonnes_reponses=correctes,
        nombre_questions=nombre_questions,
        est_validee=correctes * 100 >= nombre_questions * 70,
    )
    _recalculer_etat_etape_objectifs(reponse)
    if tentative.est_validee:
        messages.success(request, f"Objectif validé avec {score} %. Tu peux recommencer pour t’entraîner si tu le souhaites.")
    else:
        messages.info(request, f"Tu as obtenu {score} %. Revois les explications et recommence quand tu veux.")
    return redirect("parcours:etape_stagiaire", etape_pk=etape.pk)


@login_required
@require_POST
def sous_etape_stagiaire(request, etape_pk, sous_etape_pk):
    progression = _progression_stagiaire(request, etape_pk=etape_pk)
    if progression is None:
        return redirect("parcours:mon_parcours")
    etape = get_object_or_404(EtapeParcours, pk=etape_pk, version=progression.version)
    sous_etape = get_object_or_404(SousEtapeParcours, pk=sous_etape_pk, etape=etape)
    reponse, _ = ReponseEtapeParcours.objects.get_or_create(progression=progression, etape=etape)
    progression_sous_etape, _ = ProgressionSousEtape.objects.get_or_create(
        reponse_etape=reponse,
        sous_etape=sous_etape,
    )
    form = ProgressionSousEtapeForm(request.POST, instance=progression_sous_etape)
    if form.is_valid():
        form.save()
        messages.success(request, "Ta progression dans la sous-étape a été enregistrée.")
    else:
        messages.error(request, "Vérifie les informations de cette sous-étape.")
    return redirect("parcours:etape_stagiaire", etape_pk=etape.pk)



@login_required
def telecharger_dossier_livret(request, progression_pk):
    """Le stagiaire récupère le livret et les originaux retenus pour sa progression."""
    if (
        getattr(request.user, "role", None) != Utilisateur.Role.ELEVE
        or not request.user.is_valide
        or not request.user.centre_id
    ):
        raise Http404
    progression = get_object_or_404(
        ProgressionParcours.objects.select_related(
            "stagiaire", "version__centre", "version__parcours"
        ),
        pk=progression_pk,
        stagiaire=request.user,
        version__centre_id=request.user.centre_id,
        statut=ProgressionParcours.Statut.TERMINEE,
    )
    from .exports_livret import generer_dossier_livret

    flux = generer_dossier_livret(progression)
    nom_eleve = slugify(progression.stagiaire.get_full_name() or progression.stagiaire.username)
    nom_parcours = slugify(progression.version.parcours.nom)
    return FileResponse(
        flux,
        as_attachment=True,
        filename=f"livret-complet-{nom_eleve}-{nom_parcours}.zip",
        content_type="application/zip",
    )


@login_required
def telecharger_livret(request, progression_pk, format_fichier):
    """Le stagiaire télécharge le livret complet de sa propre progression."""
    if format_fichier not in {"docx", "pdf"}:
        raise Http404
    if (
        getattr(request.user, "role", None) != Utilisateur.Role.ELEVE
        or not request.user.is_valide
        or not request.user.centre_id
    ):
        raise Http404
    progression = get_object_or_404(
        ProgressionParcours.objects.select_related(
            "stagiaire", "version__centre", "version__parcours"
        ),
        pk=progression_pk,
        stagiaire=request.user,
        version__centre_id=request.user.centre_id,
        statut=ProgressionParcours.Statut.TERMINEE,
    )
    from .exports_livret import generer_livret

    flux = generer_livret(progression, format_fichier)
    nom_eleve = slugify(progression.stagiaire.get_full_name() or progression.stagiaire.username)
    nom_parcours = slugify(progression.version.parcours.nom)
    extension = (
        "application/pdf" if format_fichier == "pdf"
        else "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )
    return FileResponse(
        flux,
        as_attachment=True,
        filename=f"livret-{nom_eleve}-{nom_parcours}-v{progression.version.numero}.{format_fichier}",
        content_type=extension,
    )
