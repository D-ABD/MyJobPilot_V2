import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("parcours", "0006_ressource_pedagogique"),
    ]

    operations = [
        migrations.CreateModel(
            name="ConfigurationParcoursCentre",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("est_actif", models.BooleanField(default=True, help_text="La désactivation suspend l’accès stagiaire sans supprimer les contenus ni les résultats.", verbose_name="parcours actif")),
                ("date_modification", models.DateTimeField(auto_now=True, verbose_name="date de modification")),
                ("centre", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="configuration_parcours", to="comptes.centre", verbose_name="centre")),
                ("modifie_par", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="configurations_parcours_modifiees", to=settings.AUTH_USER_MODEL, verbose_name="modifié par")),
            ],
            options={
                "verbose_name": "configuration du parcours par centre",
                "verbose_name_plural": "configurations du parcours par centre",
            },
        ),
    ]
