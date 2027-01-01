from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("parcours", "0010_parcourscentre_description"),
    ]

    operations = [
        migrations.AddField(
            model_name="etapeparcours",
            name="conseils_apres_parcours",
            field=models.JSONField(
                blank=True,
                default=list,
                verbose_name="conseils après le parcours",
            ),
        ),
        migrations.AddField(
            model_name="etapeparcours",
            name="erreurs_a_eviter",
            field=models.JSONField(
                blank=True,
                default=list,
                verbose_name="erreurs à éviter après le parcours",
            ),
        ),
        migrations.AddField(
            model_name="ressourcepedagogique",
            name="inclure_livret_final",
            field=models.BooleanField(
                default=False,
                verbose_name="inclure dans le livret de fin de parcours",
            ),
        ),
    ]
