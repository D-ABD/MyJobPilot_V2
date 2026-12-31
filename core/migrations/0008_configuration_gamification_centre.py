import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("comptes", "0013_administration_centre"),
        ("core", "0007_seed_niveaux"),
    ]

    operations = [
        migrations.CreateModel(
            name="ConfigurationGamificationCentre",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("est_active", models.BooleanField(default=True, help_text="La pause masque les indicateurs sans effacer les badges acquis ni les démarches.", verbose_name="gamification active")),
                ("date_modification", models.DateTimeField(auto_now=True)),
                ("centre", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="configuration_gamification", to="comptes.centre", verbose_name="centre")),
                ("modifie_par", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="configurations_gamification_modifiees", to=settings.AUTH_USER_MODEL, verbose_name="modifié par")),
            ],
            options={
                "verbose_name": "configuration de gamification par centre",
                "verbose_name_plural": "configurations de gamification par centre",
            },
        ),
    ]
