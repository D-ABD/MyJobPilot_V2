from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("documents", "0001_initial"),
        ("parcours", "0011_livret_final_config"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="ConfigurationLivretFinal",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("rubriques", models.JSONField(
                    default=list,
                    verbose_name="rubriques à inclure",
                )),
                ("date_modification", models.DateTimeField(auto_now=True, verbose_name="date de modification")),
                ("documents", models.ManyToManyField(
                    blank=True,
                    related_name="livrets_parcours",
                    to="documents.document",
                    verbose_name="documents du stagiaire à joindre",
                )),
                ("modifie_par", models.ForeignKey(
                    blank=True,
                    null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name="configurations_livrets_modifiees",
                    to=settings.AUTH_USER_MODEL,
                    verbose_name="préparé par",
                )),
                ("progression", models.OneToOneField(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name="configuration_livret_final",
                    to="parcours.progressionparcours",
                    verbose_name="progression",
                )),
            ],
            options={
                "verbose_name": "configuration du livret final",
                "verbose_name_plural": "configurations des livrets finaux",
            },
        ),
    ]
