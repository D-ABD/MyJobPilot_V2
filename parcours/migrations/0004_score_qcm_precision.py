from decimal import Decimal, ROUND_HALF_UP

from django.db import migrations, models
from django.db.models import F, Q


def remplir_comptages(apps, schema_editor):
    TentativeQCM = apps.get_model("parcours", "TentativeQCM")
    QuestionQCM = apps.get_model("parcours", "QuestionQCM")
    database = schema_editor.connection.alias

    for tentative in TentativeQCM.objects.using(database).all().iterator():
        total = QuestionQCM.objects.using(database).filter(
            objectif_id=tentative.progression_objectif.objectif_id
        ).count()
        total = max(total, 1)
        questions = QuestionQCM.objects.using(database).in_bulk(
            [int(question_id) for question_id in tentative.reponses if str(question_id).isdigit()]
        )
        correctes = sum(
            1
            for question_id, choix in tentative.reponses.items()
            if str(question_id).isdigit()
            and int(question_id) in questions
            and choix == questions[int(question_id)].bonne_reponse
        )
        correctes = min(correctes, total)
        TentativeQCM.objects.using(database).filter(pk=tentative.pk).update(
            nombre_bonnes_reponses=correctes,
            nombre_questions=total,
            est_validee=correctes * 100 >= total * 70,
        )


def recalculer_scores(apps, schema_editor):
    TentativeQCM = apps.get_model("parcours", "TentativeQCM")
    database = schema_editor.connection.alias
    for tentative in TentativeQCM.objects.using(database).all().iterator():
        score = (
            Decimal(tentative.nombre_bonnes_reponses)
            * Decimal(100)
            / Decimal(tentative.nombre_questions)
        ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        TentativeQCM.objects.using(database).filter(pk=tentative.pk).update(score=score)


class Migration(migrations.Migration):

    dependencies = [
        ("parcours", "0003_objectifs_et_qcm"),
    ]

    operations = [
        migrations.AddField(
            model_name="tentativeqcm",
            name="nombre_bonnes_reponses",
            field=models.PositiveSmallIntegerField(null=True, verbose_name="bonnes réponses"),
        ),
        migrations.AddField(
            model_name="tentativeqcm",
            name="nombre_questions",
            field=models.PositiveSmallIntegerField(null=True, verbose_name="nombre de questions"),
        ),
        migrations.RunPython(remplir_comptages, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="tentativeqcm",
            name="score",
            field=models.DecimalField(decimal_places=2, max_digits=5, verbose_name="score en pourcentage"),
        ),
        migrations.RunPython(recalculer_scores, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="tentativeqcm",
            name="nombre_bonnes_reponses",
            field=models.PositiveSmallIntegerField(verbose_name="bonnes réponses"),
        ),
        migrations.AlterField(
            model_name="tentativeqcm",
            name="nombre_questions",
            field=models.PositiveSmallIntegerField(verbose_name="nombre de questions"),
        ),
        migrations.AddConstraint(
            model_name="tentativeqcm",
            constraint=models.CheckConstraint(
                condition=Q(nombre_questions__gt=0),
                name="qcm_total_questions_positive",
            ),
        ),
        migrations.AddConstraint(
            model_name="tentativeqcm",
            constraint=models.CheckConstraint(
                condition=Q(nombre_bonnes_reponses__lte=F("nombre_questions")),
                name="qcm_correct_count_lte_total",
            ),
        ),
    ]
