"""Sélection et contrôle des objectifs accessibles au personnel."""
from django.core.exceptions import PermissionDenied

from comptes.models import Utilisateur
from comptes.scope_utils import centres_du_superviseur, verifier_superviseur
from core.models import Objectif
from core.stats import calculer_atteinte_objectif


def _utilisateur_gestion_objectifs(request):
    if request.user.role not in {Utilisateur.Role.ADMIN, Utilisateur.Role.SUPERVISEUR}:
        raise PermissionDenied
    if request.user.role == Utilisateur.Role.SUPERVISEUR:
        verifier_superviseur(request)


def _objectifs_gestionnables(request):
    objectifs = Objectif.objects.select_related("eleve", "createur")
    if request.user.role == Utilisateur.Role.SUPERVISEUR:
        objectifs = objectifs.filter(eleve__centre_id__in=centres_du_superviseur(request.user))
    return objectifs


def _eleves_objectifs(request):
    eleves = Utilisateur.objects.filter(role=Utilisateur.Role.ELEVE)
    if request.user.role == Utilisateur.Role.SUPERVISEUR:
        eleves = eleves.filter(centre_id__in=centres_du_superviseur(request.user))
    return eleves


def _verifier_eleve_poste(request):
    """Refuse explicitement un élève situé hors du scope du superviseur."""
    eleve_id = request.POST.get("eleve")
    if request.user.role == Utilisateur.Role.SUPERVISEUR and eleve_id and eleve_id.isdigit():
        if not _eleves_objectifs(request).filter(pk=int(eleve_id)).exists():
            raise PermissionDenied


def _objectifs_avec_atteinte(objectifs):
    return [
        {"objectif": objectif, "atteinte": calculer_atteinte_objectif(objectif)}
        for objectif in objectifs
    ]
