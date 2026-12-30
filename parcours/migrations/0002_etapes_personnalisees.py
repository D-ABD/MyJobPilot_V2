from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("parcours", "0001_initial"),
    ]

    operations = [
        migrations.AlterField(
            model_name="etapeparcours",
            name="code",
            field=models.SlugField(max_length=60, verbose_name="code"),
        ),
        migrations.AddField(
            model_name="etapeparcours",
            name="est_personnalisee",
            field=models.BooleanField(default=False, verbose_name="étape complémentaire du CFA"),
        ),
    ]
