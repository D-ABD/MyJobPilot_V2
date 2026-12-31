import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("parcours", "0005_recalcul_etat_etape_qcm"),
    ]

    operations = [
        migrations.CreateModel(
            name="FichierPedagogique",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("nom_fichier", models.CharField(max_length=200, verbose_name="nom du fichier")),
                ("contenu", models.BinaryField(verbose_name="contenu PDF")),
                ("taille", models.PositiveIntegerField(verbose_name="taille en octets")),
                ("date_ajout", models.DateTimeField(auto_now_add=True, verbose_name="date d’ajout")),
            ],
            options={
                "verbose_name": "fichier pédagogique PDF",
                "verbose_name_plural": "fichiers pédagogiques PDF",
            },
        ),
        migrations.CreateModel(
            name="RessourcePedagogique",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("titre", models.CharField(max_length=180, verbose_name="titre")),
                ("description", models.TextField(blank=True, verbose_name="description")),
                ("telechargeable", models.BooleanField(default=False, verbose_name="téléchargement autorisé")),
                ("ordre", models.PositiveSmallIntegerField(default=1, verbose_name="ordre")),
                ("date_ajout", models.DateTimeField(auto_now_add=True, verbose_name="date d’ajout")),
                ("etape", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="supports_pedagogiques", to="parcours.etapeparcours", verbose_name="étape")),
                ("fichier", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="supports_pedagogiques", to="parcours.fichierpedagogique", verbose_name="fichier PDF")),
                ("objectif", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name="supports_pedagogiques", to="parcours.objectifparcours", verbose_name="objectif")),
            ],
            options={
                "verbose_name": "support pédagogique PDF",
                "verbose_name_plural": "supports pédagogiques PDF",
                "ordering": ["ordre", "pk"],
            },
        ),
    ]
