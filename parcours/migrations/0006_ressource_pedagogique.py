import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("parcours", "0005_recalcul_etat_etape_qcm"),
    ]

    operations = [
        migrations.CreateModel(
            name="RessourcePedagogique",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("titre", models.CharField(max_length=180, verbose_name="titre")),
                ("description", models.TextField(blank=True, verbose_name="description")),
                ("nom_fichier", models.CharField(max_length=200, verbose_name="nom du fichier")),
                ("contenu", models.BinaryField(verbose_name="contenu PDF")),
                ("taille", models.PositiveIntegerField(verbose_name="taille en octets")),
                ("telechargeable", models.BooleanField(default=False, verbose_name="téléchargement autorisé")),
                ("ordre", models.PositiveSmallIntegerField(default=1, verbose_name="ordre")),
                ("date_ajout", models.DateTimeField(auto_now_add=True, verbose_name="date d’ajout")),
                ("ajoute_par", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="supports_pedagogiques_ajoutes", to=settings.AUTH_USER_MODEL, verbose_name="ajouté par")),
                ("etape", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="supports_pedagogiques", to="parcours.etapeparcours", verbose_name="étape")),
                ("objectif", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name="supports_pedagogiques", to="parcours.objectifparcours", verbose_name="objectif")),
            ],
            options={
                "verbose_name": "support pédagogique PDF",
                "verbose_name_plural": "supports pédagogiques PDF",
                "ordering": ["ordre", "pk"],
            },
        ),
    ]
