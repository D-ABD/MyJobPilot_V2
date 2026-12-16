"""Sélection et recherche du référentiel selon le périmètre utilisateur."""
import unicodedata

from django.core.exceptions import PermissionDenied
from django.db.models import Count, Q

from comptes.models import Utilisateur
from comptes.scope_utils import centres_du_superviseur
from .models import Entreprise, Prospection


def _prospections_reference_visibles(user):
    """Retourne les prospections que ce rôle peut consulter dans le référentiel."""
    queryset = Prospection.objects.select_related("entreprise", "eleve")
    if user.role == Utilisateur.Role.ELEVE:
        return queryset.filter(eleve=user)
    if user.role == Utilisateur.Role.SUPERVISEUR:
        centres = centres_du_superviseur(user)
        return queryset.filter(
            Q(eleve=user)
            | Q(eleve__role=Utilisateur.Role.ELEVE, eleve__centre__in=centres)
        )
    if user.role == Utilisateur.Role.ADMIN:
        return queryset
    raise PermissionDenied


def _normaliser_recherche_entreprise(texte):
    """Normalise casse et accents pour la recherche du référentiel partagé."""
    texte = unicodedata.normalize("NFKD", texte or "")
    return "".join(caractere for caractere in texte if not unicodedata.combining(caractere)).casefold()


def _filtrer_entreprises_par_texte(entreprises, recherche):
    """Filtre une liste de référentiels par nom, secteur ou ville sans accents."""
    terme = _normaliser_recherche_entreprise(recherche)
    if not terme:
        return entreprises
    return [
        entreprise for entreprise in entreprises
        if any(
            terme in _normaliser_recherche_entreprise(valeur)
            for valeur in (entreprise.nom, entreprise.secteur, entreprise.ville)
        )
    ]


def _entreprises_reference_base(user):
    """Construit le queryset partagé du référentiel avec les compteurs autorisés."""
    if not user.is_authenticated or user.role not in {
        Utilisateur.Role.ELEVE, Utilisateur.Role.SUPERVISEUR, Utilisateur.Role.ADMIN,
    }:
        raise PermissionDenied
    prospections_visibles = _prospections_reference_visibles(user)
    queryset = Entreprise.objects.all()
    if user.role != Utilisateur.Role.ADMIN:
        queryset = queryset.filter(pk__in=prospections_visibles.values("entreprise_id"))
    queryset = queryset.annotate(
        nb_prospections=Count(
            "prospections",
            filter=Q(prospections__in=prospections_visibles),
        )
    ).distinct()
    return queryset


def entreprises_reference_filtrees(user, params):
    """Retourne les mêmes entreprises filtrées pour la liste, le CSV et l'API."""
    queryset = _entreprises_reference_base(user)

    secteur = params.get("secteur", "").strip()
    ville = params.get("ville", "").strip()
    if secteur:
        queryset = queryset.filter(secteur=secteur)
    if ville:
        queryset = queryset.filter(ville=ville)

    champs_triables = {"nom": "nom", "ville": "ville", "date_creation": "date_creation"}
    tri = params.get("tri", "nom")
    if tri not in champs_triables:
        tri = "nom"
    ordre = params.get("ordre", "asc")
    if ordre not in {"asc", "desc"}:
        ordre = "asc"
    champ_tri = champs_triables[tri]
    queryset = queryset.order_by(("-" if ordre == "desc" else "") + champ_tri, "pk")

    return _filtrer_entreprises_par_texte(list(queryset), params.get("q", "").strip())
