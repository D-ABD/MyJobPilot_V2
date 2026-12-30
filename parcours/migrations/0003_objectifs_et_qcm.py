import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models
from django.db.models import Q


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("parcours", "0002_etapes_personnalisees"),
    ]

    operations = [
        migrations.CreateModel(
            name="ObjectifParcours",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("code", models.SlugField(max_length=60, verbose_name="code stable")),
                ("ordre", models.PositiveSmallIntegerField(verbose_name="ordre")),
                ("titre", models.CharField(max_length=180, verbose_name="objectif pédagogique")),
                ("competence", models.TextField(verbose_name="compétence visée")),
                ("contenu", models.TextField(blank=True, verbose_name="explication et méthode")),
                ("exemple", models.TextField(blank=True, verbose_name="exemple")),
                ("sous_etapes", models.JSONField(blank=True, default=list, verbose_name="sous-étapes")),
                ("etape", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="objectifs", to="parcours.etapeparcours", verbose_name="étape")),
            ],
            options={
                "verbose_name": "objectif pédagogique",
                "verbose_name_plural": "objectifs pédagogiques",
                "ordering": ["etape__ordre", "ordre"],
            },
        ),
        migrations.CreateModel(
            name="ProgressionObjectif",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("auto_evaluation", models.CharField(blank=True, choices=[("seul", "Seul(e)"), ("avec_aide", "Avec de l’aide"), ("pas_encore", "Pas encore")], default="", max_length=16, verbose_name="autoévaluation")),
                ("sous_etapes_etats", models.JSONField(blank=True, default=dict, verbose_name="état des sous-étapes")),
                ("date_modification", models.DateTimeField(auto_now=True, verbose_name="date de modification")),
                ("objectif", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="progressions", to="parcours.objectifparcours", verbose_name="objectif")),
                ("reponse_etape", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="progressions_objectifs", to="parcours.reponseetapeparcours", verbose_name="réponse d’étape")),
            ],
            options={
                "verbose_name": "progression d’objectif",
                "verbose_name_plural": "progressions d’objectifs",
            },
        ),
        migrations.CreateModel(
            name="QuestionQCM",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("ordre", models.PositiveSmallIntegerField(verbose_name="ordre")),
                ("texte", models.TextField(verbose_name="question")),
                ("choix", models.JSONField(default=list, verbose_name="propositions")),
                ("bonne_reponse", models.PositiveSmallIntegerField(verbose_name="numéro de la bonne réponse")),
                ("explication", models.TextField(verbose_name="correction expliquée")),
                ("objectif", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="questions_qcm", to="parcours.objectifparcours", verbose_name="objectif")),
            ],
            options={
                "verbose_name": "question de QCM",
                "verbose_name_plural": "questions de QCM",
                "ordering": ["ordre", "pk"],
            },
        ),
        migrations.CreateModel(
            name="HistoriqueAutoEvaluationObjectif",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("valeur", models.CharField(choices=[("seul", "Seul(e)"), ("avec_aide", "Avec de l’aide"), ("pas_encore", "Pas encore")], max_length=16, verbose_name="autoévaluation")),
                ("date_creation", models.DateTimeField(auto_now_add=True, verbose_name="date de création")),
                ("progression_objectif", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="historique_auto_evaluations", to="parcours.progressionobjectif", verbose_name="progression d’objectif")),
            ],
            options={
                "verbose_name": "historique d’autoévaluation",
                "verbose_name_plural": "historiques d’autoévaluation",
                "ordering": ["date_creation", "pk"],
            },
        ),
        migrations.CreateModel(
            name="TentativeQCM",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("reponses", models.JSONField(default=dict, verbose_name="réponses sélectionnées")),
                ("score", models.PositiveSmallIntegerField(verbose_name="score en pourcentage")),
                ("est_validee", models.BooleanField(default=False, verbose_name="objectif validé")),
                ("date_tentative", models.DateTimeField(auto_now_add=True, verbose_name="date de tentative")),
                ("progression_objectif", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="tentatives_qcm", to="parcours.progressionobjectif", verbose_name="progression d’objectif")),
            ],
            options={
                "verbose_name": "tentative de QCM",
                "verbose_name_plural": "tentatives de QCM",
                "ordering": ["-date_tentative", "-pk"],
            },
        ),
        migrations.AddConstraint(
            model_name="objectifparcours",
            constraint=models.UniqueConstraint(fields=("etape", "code"), name="uniq_objectif_etape_code"),
        ),
        migrations.AddConstraint(
            model_name="objectifparcours",
            constraint=models.UniqueConstraint(fields=("etape", "ordre"), name="uniq_objectif_etape_ordre"),
        ),
        migrations.AddConstraint(
            model_name="progressionobjectif",
            constraint=models.UniqueConstraint(fields=("reponse_etape", "objectif"), name="uniq_progression_objectif"),
        ),
        migrations.AddConstraint(
            model_name="questionqcm",
            constraint=models.UniqueConstraint(fields=("objectif", "ordre"), name="uniq_qcm_question_ordre"),
        ),
        migrations.AddConstraint(
            model_name="tentativeqcm",
            constraint=models.CheckConstraint(condition=Q(score__lte=100), name="qcm_score_max_100"),
        ),
    ]
