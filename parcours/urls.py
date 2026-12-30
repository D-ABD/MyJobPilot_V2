from django.urls import path

from . import views

app_name = "parcours"

urlpatterns = [
    path("administration/", views.administration_index, name="administration_index"),
    path("administration/centres/<int:centre_pk>/", views.administration_centre, name="administration_centre"),
    path("administration/centres/<int:centre_pk>/brouillon/", views.creer_brouillon, name="creer_brouillon"),
    path("administration/versions/<int:version_pk>/", views.administration_version, name="administration_version"),
    path("administration/versions/<int:version_pk>/publier/", views.publier_version, name="publier_version"),
    path("administration/versions/<int:version_pk>/etapes/ajouter/", views.ajouter_etape_personnalisee, name="ajouter_etape_personnalisee"),
    path("administration/versions/<int:version_pk>/etapes/<int:etape_pk>/", views.modifier_etape, name="modifier_etape"),
    path("administration/versions/<int:version_pk>/etapes/<int:etape_pk>/sous-etapes/", views.gerer_sous_etapes_page, name="gerer_sous_etapes"),
    path("administration/versions/<int:version_pk>/etapes/<int:etape_pk>/sous-etapes/action/", views.gerer_sous_etapes, name="gerer_sous_etapes_action"),
    path("mon-parcours/", views.mon_parcours, name="mon_parcours"),
    path("mon-parcours/etapes/<int:etape_pk>/", views.etape_stagiaire, name="etape_stagiaire"),
    path("mon-parcours/etapes/<int:etape_pk>/sous-etapes/<int:sous_etape_pk>/", views.sous_etape_stagiaire, name="sous_etape_stagiaire"),
]
