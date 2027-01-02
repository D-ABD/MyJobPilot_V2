"""Routes du tableau de bord superviseur."""
from django.urls import path

from documents.views import staff_documents_eleve

from . import views

app_name = "staff"

urlpatterns = [
    path("", views.dashboard_staff, name="dashboard"),
    path(
        "eleves/<int:pk>/parcours/<int:progression_id>/bilan.<str:format_export>",
        views.exporter_bilan,
        name="exporter_bilan",
    ),
    path(
        "eleves/<int:pk>/parcours/<int:progression_id>/livret/configurer/",
        views.configurer_livret_final,
        name="configurer_livret_final",
    ),
    path(
        "eleves/<int:pk>/parcours/<int:progression_id>/livret/imprimer/",
        views.imprimer_livret,
        name="imprimer_livret",
    ),
    path("eleves/<int:pk>/", views.detail_eleve_staff, name="detail_eleve"),
    path("eleves/<int:pk>/centre/", views.changer_centre_eleve_staff, name="changer_centre"),
    path("eleves/<int:pk>/codes-rome/", views.modifier_codes_rome_eleve, name="modifier_codes_rome"),
    path("eleves/<int:pk>/entreprises/ajouter/", views.ajouter_entreprise_staff, name="ajouter_entreprise"),
    path("eleves/<int:pk>/documents/", staff_documents_eleve, name="documents_eleve"),
]
