from django.urls import path

from . import views

app_name = "parcours"

urlpatterns = [
    path("administration/", views.administration_index, name="administration_index"),
    path("administration/centres/<int:centre_pk>/", views.administration_centre, name="administration_centre"),
    path("administration/centres/<int:centre_pk>/configuration/", views.changer_activation_parcours, name="changer_activation_parcours"),
    path("administration/centres/<int:centre_pk>/gamification/", views.changer_activation_gamification, name="changer_activation_gamification"),
    path("administration/centres/<int:centre_pk>/parcours/ajouter/", views.creer_parcours, name="creer_parcours"),
    path("administration/centres/<int:centre_pk>/brouillon/", views.creer_brouillon_centre, name="creer_brouillon"),
    path("administration/parcours/<int:parcours_pk>/brouillon/", views.creer_brouillon, name="creer_brouillon_parcours"),
    path("administration/parcours/<int:parcours_pk>/supprimer/", views.supprimer_parcours, name="supprimer_parcours"),
    path("administration/versions/<int:version_pk>/dupliquer/", views.dupliquer_version, name="dupliquer_version"),
    path("administration/versions/<int:version_pk>/dupliquer-parcours/", views.dupliquer_parcours, name="dupliquer_parcours"),
    path("administration/versions/<int:version_pk>/supprimer/", views.supprimer_brouillon, name="supprimer_brouillon"),
    path("administration/versions/<int:version_pk>/", views.administration_version, name="administration_version"),
    path("administration/versions/<int:version_pk>/publier/", views.publier_version, name="publier_version"),
    path("administration/versions/<int:version_pk>/etapes/ajouter/", views.ajouter_etape_personnalisee, name="ajouter_etape_personnalisee"),
    path("administration/versions/<int:version_pk>/etapes/<int:etape_pk>/", views.modifier_etape, name="modifier_etape"),
    path("administration/versions/<int:version_pk>/etapes/<int:etape_pk>/supports/", views.gerer_ressources, name="gerer_ressources"),
    path("administration/versions/<int:version_pk>/etapes/<int:etape_pk>/objectifs/<int:objectif_pk>/supports/", views.gerer_ressources, name="gerer_ressources_objectif"),
    path("administration/versions/<int:version_pk>/etapes/<int:etape_pk>/supports/<int:ressource_pk>/supprimer/", views.supprimer_ressource, name="supprimer_ressource"),
    path("administration/versions/<int:version_pk>/etapes/<int:etape_pk>/objectifs/", views.gerer_objectifs, name="gerer_objectifs"),
    path("administration/versions/<int:version_pk>/etapes/<int:etape_pk>/objectifs/<int:objectif_pk>/", views.modifier_objectif, name="modifier_objectif"),
    path("administration/versions/<int:version_pk>/etapes/<int:etape_pk>/objectifs/<int:objectif_pk>/questions/ajouter/", views.ajouter_question_qcm, name="ajouter_question_qcm"),
    path("administration/versions/<int:version_pk>/etapes/<int:etape_pk>/objectifs/<int:objectif_pk>/questions/<int:question_pk>/", views.modifier_question_qcm, name="modifier_question_qcm"),
    path("administration/versions/<int:version_pk>/etapes/<int:etape_pk>/objectifs/<int:objectif_pk>/questions/<int:question_pk>/supprimer/", views.supprimer_question_qcm, name="supprimer_question_qcm"),
    path("administration/versions/<int:version_pk>/etapes/<int:etape_pk>/sous-etapes/", views.gerer_sous_etapes_page, name="gerer_sous_etapes"),
    path("administration/versions/<int:version_pk>/etapes/<int:etape_pk>/sous-etapes/action/", views.gerer_sous_etapes, name="gerer_sous_etapes_action"),
    path("demandes-parcours/", views.demandes_changement_parcours, name="demandes_changement_parcours"),
    path("demandes-parcours/<int:demande_pk>/traiter/", views.traiter_demande_changement, name="traiter_demande_changement"),
    path("mon-parcours/", views.mon_parcours, name="mon_parcours"),
    path("mon-parcours/commencer/<int:version_pk>/", views.commencer_parcours, name="commencer_parcours"),
    path("mon-parcours/demander-changement/", views.demander_changement_parcours, name="demander_changement_parcours"),
    path("mon-parcours/etapes/<int:etape_pk>/", views.etape_stagiaire, name="etape_stagiaire"),
    path("mon-parcours/supports/<int:ressource_pk>/", views.consulter_ressource, name="consulter_ressource"),
    path("mon-parcours/etapes/<int:etape_pk>/objectifs/<int:objectif_pk>/auto-evaluer/", views.auto_evaluer_objectif, name="auto_evaluer_objectif"),
    path("mon-parcours/etapes/<int:etape_pk>/objectifs/<int:objectif_pk>/checklist/", views.enregistrer_checklist_objectif, name="enregistrer_checklist_objectif"),
    path("mon-parcours/etapes/<int:etape_pk>/objectifs/<int:objectif_pk>/qcm/", views.soumettre_qcm_objectif, name="soumettre_qcm_objectif"),
    path("mon-parcours/etapes/<int:etape_pk>/sous-etapes/<int:sous_etape_pk>/", views.sous_etape_stagiaire, name="sous_etape_stagiaire"),
]
