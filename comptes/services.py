"""Création validée des comptes hors ModelForm."""
from .models import Utilisateur


def creer_utilisateur_valide(*, username, email=None, password=None, using=None, **extra_fields):
    """Valide les champs et les règles métier avant de persister le compte."""
    utilisateur = Utilisateur(
        username=Utilisateur.normalize_username(username),
        email=Utilisateur.objects.normalize_email(email or ""),
        **extra_fields,
    )
    utilisateur.set_password(password)
    utilisateur.full_clean()
    utilisateur.save(using=using)
    return utilisateur
