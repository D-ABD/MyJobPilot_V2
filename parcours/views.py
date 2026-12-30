"""Administration du contenu du parcours, cloisonnée par centre CFA."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from comptes.centre_permissions import centres_administrables
from .forms import EtapeParcoursForm
from .models import EtapeParcours, SousEtapeParcours, VersionParcours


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
                etape = EtapeParcours.objects.create(
                    version=brouillon,
                    code=code,
                    ordre=ordre,
                    titre=origine.titre if origine else libelle,
                    objectif=origine.objectif if origine else "À définir par le CFA.",
                    actions=origine.actions if origine else [],
                    questions=origine.questions if origine else [],
                    exemples=origine.exemples if origine else [],
                    checklist=origine.checklist if origine else [],
                    ressources=origine.ressources if origine else [],
                )
                if origine:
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
