from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("parcours", "0008_parcours_multiples_et_transitions"),
    ]

    operations = [
        migrations.AddField(
            model_name="parcourscentre",
            name="structure",
            field=models.CharField(
                choices=[
                    ("standard", "Socle recherche d’alternance"),
                    ("libre", "Parcours vierge indépendant"),
                ],
                default="standard",
                max_length=12,
                verbose_name="structure du parcours",
            ),
        ),
    ]
