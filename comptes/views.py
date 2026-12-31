"""Vues publiques, authentification et workflow d'attente."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.shortcuts import redirect, render
from django.urls import reverse

from comptes.centre_permissions import centres_administrables
from core.models import ConfigurationGamificationCentre
from parcours.models import ConfigurationParcoursCentre

from .forms import ConnexionForm, InscriptionForm, PreferencesUtilisateurForm
from .models import JournalAction, Utilisateur
from .utils import log_action


def accueil(request):
    return render(request, "accueil.html")


def inscription(request):
    if request.method == "POST":
        form = InscriptionForm(request.POST, request=request)
        if form.is_valid():
            utilisateur = form.save()
            log_action(
                JournalAction.Action.INSCRIPTION_SOUMISE,
                utilisateur=utilisateur,
                cible=utilisateur,
                request=request,
            )
            return redirect("comptes:connexion")
    else:
        form = InscriptionForm(request=request)
    return render(request, "comptes/inscription.html", {"form": form})


class ConnexionView(LoginView):
    template_name = "comptes/connexion.html"
    authentication_form = ConnexionForm
    redirect_authenticated_user = True


class DeconnexionView(LogoutView):
    next_page = "comptes:connexion"


@login_required
def redirection_apres_login(request):
    utilisateur = request.user
    if utilisateur.role == Utilisateur.Role.ADMIN:
        return redirect("/admin/")
    if utilisateur.role == Utilisateur.Role.SUPERVISEUR:
        return redirect("staff:dashboard")
    if not utilisateur.is_valide:
        return redirect("comptes:en_attente")
    return redirect("entreprises:dashboard")


@login_required
def mon_compte(request):
    """Affiche en lecture seule les informations du compte connecté."""
    return render(request, "comptes/mon_compte.html", {
        "utilisateur": request.user,
        "breadcrumb_items": [("Accueil", "/"), ("Mon profil", "")],
    })


@login_required
def en_attente(request):
    return render(request, "comptes/en_attente.html")


@login_required
@require_POST
def changer_theme(request):
    """Enregistre le thème choisi depuis le bouton d’affichage."""
    theme = request.POST.get("theme")
    if theme not in {"light", "dark"}:
        return JsonResponse({"error": "Thème invalide."}, status=400)
    request.user.theme_preference = theme
    request.user.save(update_fields=["theme_preference"])
    return JsonResponse({"theme": theme})


@login_required
def parametres(request):
    """Affiche les préférences personnelles et les réglages des centres autorisés."""
    centres = centres_administrables(request.user).order_by("nom")
    centre_id = request.POST.get("centre_id") if request.method == "POST" else request.GET.get("centre")
    centre = centres.filter(pk=centre_id).first() if centre_id else centres.first()
    if centre_id and centre is None:
        messages.error(request, "Ce centre n’est pas accessible avec votre compte.")
        centre = centres.first()

    if request.method == "POST":
        form = PreferencesUtilisateurForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Tes préférences personnelles ont été enregistrées.")
            suffixe = f"?centre={centre.pk}" if centre else ""
            return redirect(f"{reverse('comptes:parametres')}{suffixe}")
    else:
        form = PreferencesUtilisateurForm(instance=request.user)

    parcours_value = (
        ConfigurationParcoursCentre.objects.filter(centre=centre)
        .values_list("est_actif", flat=True).first()
        if centre else None
    )
    gamification_value = (
        ConfigurationGamificationCentre.objects.filter(centre=centre)
        .values_list("est_active", flat=True).first()
        if centre else None
    )
    return render(request, "comptes/parametres.html", {
        "form": form,
        "centres": centres,
        "centre": centre,
        "parcours_actif": True if parcours_value is None else parcours_value,
        "gamification_active": True if gamification_value is None else gamification_value,
        "breadcrumb_items": [("Accueil", "/"), ("Paramètres", "")],
    })
