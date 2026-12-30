"""Permissions d’administration explicites et limitées à un centre."""
from .models import AdministrationCentre, Centre, Utilisateur


def centres_administrables(user):
    """Renvoie les centres accessibles en administration CFA pour cet utilisateur."""
    if not user or not user.is_authenticated or not user.is_active:
        return Centre.objects.none()
    if user.role == Utilisateur.Role.ADMIN or user.is_superuser:
        return Centre.objects.all()
    if user.role != Utilisateur.Role.SUPERVISEUR or not user.is_valide:
        return Centre.objects.none()
    return Centre.objects.filter(
        administrations_centre__administrateur=user,
        administrations_centre__is_active=True,
    ).distinct()


def peut_administrer_centre(user, centre):
    """Vérifie côté serveur l'autorisation d'administration sur un centre précis."""
    if not user or not user.is_authenticated or not user.is_active:
        return False
    centre_id = getattr(centre, "pk", centre)
    if centre_id is None:
        return False
    if user.role == Utilisateur.Role.ADMIN or user.is_superuser:
        return True
    if user.role != Utilisateur.Role.SUPERVISEUR or not user.is_valide:
        return False
    return AdministrationCentre.objects.filter(
        administrateur=user,
        centre_id=centre_id,
        is_active=True,
    ).exists()
