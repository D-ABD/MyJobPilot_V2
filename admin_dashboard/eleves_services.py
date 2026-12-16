"""Contexte de la fiche élève pour le tableau de bord administrateur."""
from core.gamification import (
    calculer_derniers_badges,
    calculer_progression_categories,
    calculer_progression_utilisateur,
    verifier_et_attribuer_badges,
)
from documents.models import Document
from entreprises.models import Commentaire, Prospection, Relance, TypeContrat
from rgpd.models import DemandeRGPD


def _contexte_eleve_detail(eleve, type_contrat="tous"):
    verifier_et_attribuer_badges(eleve)
    progression = calculer_progression_utilisateur(eleve)
    prospections = Prospection.objects.filter(eleve=eleve).select_related(
        "entreprise",
    ).prefetch_related("historique__auteur")
    if type_contrat in {choix for choix, _ in TypeContrat.choices}:
        prospections = prospections.filter(type_contrat=type_contrat)
    return {
        "breadcrumb_items": [
            ("Accueil", "/"),
            ("Dashboard admin", "/admin-dashboard/"),
            ("Élèves", "/admin-dashboard/eleves/"),
            (eleve.get_full_name() or eleve.username, ""),
        ],
        "eleve": eleve,
        **progression["resume_badges"],
        "progression": progression,
        "progression_categories": calculer_progression_categories(eleve),
        "derniers_badges": calculer_derniers_badges(eleve, 5),
        "prospections": prospections,
        "historique_relances": Relance.objects.filter(
            prospection__eleve=eleve
        ).select_related("auteur", "prospection__entreprise")[:50],
        "types_contrat": TypeContrat.choices,
        "filtre_type_contrat": type_contrat,
        "documents": Document.objects.listing().filter(eleve=eleve),
        "commentaires": Commentaire.objects.filter(
            prospection__eleve=eleve,
        ).select_related("auteur", "prospection__entreprise").order_by("-date"),
        "demandes_rgpd": DemandeRGPD.objects.filter(utilisateur=eleve),
    }
