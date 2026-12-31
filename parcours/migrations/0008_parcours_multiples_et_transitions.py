import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models
from django.db.models import Q


def creer_parcours_par_defaut(apps, schema_editor):
    ParcoursCentre = apps.get_model("parcours", "ParcoursCentre")
    VersionParcours = apps.get_model("parcours", "VersionParcours")
    alias = schema_editor.connection.alias
    centre_ids = (
        VersionParcours.objects.using(alias)
        .order_by()
        .values_list("centre_id", flat=True)
        .distinct()
    )
    for centre_id in centre_ids:
        parcours, _ = ParcoursCentre.objects.using(alias).get_or_create(
            centre_id=centre_id,
            nom="Parcours vers l’alternance",
        )
        VersionParcours.objects.using(alias).filter(
            centre_id=centre_id,
            parcours__isnull=True,
        ).update(parcours_id=parcours.pk)


class Migration(migrations.Migration):
    dependencies = [
        ("parcours", "0007_configuration_parcours_centre"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="ParcoursCentre",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("nom", models.CharField(max_length=160, verbose_name="nom du parcours")),
                ("date_creation", models.DateTimeField(auto_now_add=True, verbose_name="date de création")),
                ("centre", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="parcours", to="comptes.centre", verbose_name="centre")),
            ],
            options={
                "verbose_name": "parcours CFA",
                "verbose_name_plural": "parcours CFA",
                "ordering": ["centre__nom", "nom"],
            },
        ),
        migrations.AddConstraint(
            model_name="parcourscentre",
            constraint=models.UniqueConstraint(fields=("centre", "nom"), name="uniq_parcours_centre_nom"),
        ),
        migrations.AddField(
            model_name="versionparcours",
            name="parcours",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="versions", to="parcours.parcourscentre", verbose_name="parcours"),
        ),
        migrations.RunPython(creer_parcours_par_defaut, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="versionparcours",
            name="parcours",
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="versions", to="parcours.parcourscentre", verbose_name="parcours"),
        ),
        migrations.RemoveConstraint(
            model_name="versionparcours",
            name="uniq_version_centre_numero",
        ),
        migrations.RemoveConstraint(
            model_name="versionparcours",
            name="uniq_vparcours_centre_current",
        ),
        migrations.AddConstraint(
            model_name="versionparcours",
            constraint=models.UniqueConstraint(fields=("parcours", "numero"), name="uniq_version_parcours_numero"),
        ),
        migrations.AddConstraint(
            model_name="versionparcours",
            constraint=models.UniqueConstraint(condition=Q(est_courante=True), fields=("parcours",), name="uniq_vparcours_parcours_current"),
        ),
        migrations.AlterModelOptions(
            name="versionparcours",
            options={
                "verbose_name": "version de parcours",
                "verbose_name_plural": "versions de parcours",
                "ordering": ["parcours__centre__nom", "parcours__nom", "-numero"],
            },
        ),
        migrations.AlterField(
            model_name="progressionparcours",
            name="statut",
            field=models.CharField(choices=[("en_cours", "En cours"), ("terminee", "Terminée"), ("abandonnee", "Abandonnée / remplacée")], default="en_cours", max_length=12, verbose_name="statut"),
        ),
        migrations.CreateModel(
            name="DemandeChangementParcours",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("motif", models.TextField(blank=True, verbose_name="motif du changement")),
                ("statut", models.CharField(choices=[("en_attente", "En attente"), ("acceptee", "Acceptée"), ("refusee", "Refusée"), ("annulee", "Annulée")], default="en_attente", max_length=12, verbose_name="statut")),
                ("motif_decision", models.TextField(blank=True, verbose_name="commentaire du référent")),
                ("date_demande", models.DateTimeField(auto_now_add=True, verbose_name="date de demande")),
                ("date_decision", models.DateTimeField(blank=True, null=True, verbose_name="date de décision")),
                ("decide_par", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="decisions_changement_parcours", to=settings.AUTH_USER_MODEL, verbose_name="référent décisionnaire")),
                ("progression_source", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="demandes_changement", to="parcours.progressionparcours", verbose_name="progression actuelle")),
                ("stagiaire", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="demandes_changement_parcours", to=settings.AUTH_USER_MODEL, verbose_name="stagiaire")),
                ("version_cible", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="demandes_changement", to="parcours.versionparcours", verbose_name="version demandée")),
            ],
            options={
                "verbose_name": "demande de changement de parcours",
                "verbose_name_plural": "demandes de changement de parcours",
                "ordering": ["-date_demande"],
            },
        ),
        migrations.AddConstraint(
            model_name="demandechangementparcours",
            constraint=models.UniqueConstraint(condition=Q(statut="en_attente"), fields=("stagiaire",), name="uniq_demande_parcours_en_attente"),
        ),
    ]
