"""Administration du contenu du parcours, cloisonnée par centre CFA."""
from uuid import uuid4

from django.http import Http404
from django.utils.text import slugify

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.db.models import Max
from django.views.decorators.http import require_POST

from comptes.centre_permissions import centres_administrables
from .forms import (
    EtapeParcoursForm,
    EtapePersonnaliseeForm,
    ProgressionEtapeForm,
    ProgressionSousEtapeForm,
    SousEtapeContenuForm,
)
from .contenu_initial import CONTENU_INITIAL
from .models import (
    EtapeParcours,
    ProgressionParcours,
    ProgressionSousEtape,
    ReponseEtapeParcours,
    SousEtapeParcours,
    VersionParcours,
)
from comptes.models import Utilisateur


def _centre_autorise(request, centre_pk):
    return get_object_or_404(centres_administrables(request.user), pk=centre_pk)


@login_required
def administration_index(request):
    centres = centres_administrables(request.user).order_by("nom")
    return render(request, "parcours/administration_index.html", {"centres": centres})


@login_required
def administration_centre(request, centre_pk):
    centre = _centre_autorise(request, centre_pk)
    versions = VersionParcours.objects.filter(centre=centre).select_related("cree_par")
    return render(request, "parcours/administration_centre.html", {
        "centre": centre,
        "versions": versions,
        "version_courante": versions.filter(est_courante=True).first(),
    })


@login_required
@require_POST
def creer_brouillon(request, centre_pk):
    centre = _centre_autorise(request, centre_pk)
    try:
        with transaction.atomic():
            dernier = VersionParcours.objects.filter(centre=centre).order_by("-numero").first()
            numero = (dernier.numero if dernier else 0) + 1
            brouillon = VersionParcours.objects.create(
                centre=centre,
                numero=numero,
                cree_par=request.user,
            )
            source = (
                VersionParcours.objects.filter(centre=centre, est_courante=True)
                .prefetch_related("etapes__sous_etapes")
                .first()
            )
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
                    )
                    for item in origine.sous_etapes.all():
                        SousEtapeParcours.objects.create(
                            etape=etape, code=item.code, ordre=item.ordre,
                            titre=item.titre, consigne=item.consigne,
                        )
    except IntegrityError:
        messages.error(request, "Une version a été créée simultanément. Recharge la page et réessaie.")
        return redirect("parcours:administration_centre", centre_pk=centre.pk)
    messages.success(request, f"Le brouillon v{brouillon.numero} est prêt à être adapté.")
    return redirect("parcours:administration_version", version_pk=brouillon.pk)


@login_required
def administration_version(request, version_pk):
    version = get_object_or_404(
        VersionParcours.objects.select_related("centre"),
        pk=version_pk,
        centre__in=centres_administrables(request.user),
    )
    return render(request, "parcours/administration_version.html", {
        "version": version,
        "etapes": version.etapes.prefetch_related("sous_etapes").all(),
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


def _progression_stagiaire(request):
    if request.user.role != Utilisateur.Role.ELEVE or not request.user.is_valide or not request.user.centre_id:
        raise Http404
    progression = (
        ProgressionParcours.objects.filter(
            stagiaire=request.user,
            version__centre_id=request.user.centre_id,
            statut=ProgressionParcours.Statut.EN_COURS,
        )
        .select_related("version", "version__centre")
        .order_by("-date_debut")
        .first()
    )
    if progression is None:
        version = VersionParcours.objects.filter(
            centre_id=request.user.centre_id,
            est_courante=True,
            statut=VersionParcours.Statut.PUBLIEE,
        ).first()
        if version is None:
            return None
        progression, _ = ProgressionParcours.objects.get_or_create(
            stagiaire=request.user,
            version=version,
        )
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
    if progression is None:
        return render(request, "parcours/mon_parcours.html", {"progression": None, "etapes": []})
    etapes = progression.version.etapes.prefetch_related("sous_etapes").all()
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
        })
    return render(request, "parcours/mon_parcours.html", {
        "progression": progression,
        "etapes": donnees_etapes,
    })


@login_required
def etape_stagiaire(request, etape_pk):
    progression = _progression_stagiaire(request)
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

    if request.method == "POST":
        form = ProgressionEtapeForm(request.POST, instance=reponse)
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
        "questions_reponses": questions_reponses,
        "sous_etape_etats": ProgressionSousEtape.Etat.choices,
        "form": form,
    })


@login_required
@require_POST
def sous_etape_stagiaire(request, etape_pk, sous_etape_pk):
    progression = _progression_stagiaire(request)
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
