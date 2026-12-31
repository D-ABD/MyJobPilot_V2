from django.db import migrations
from django.utils import timezone


def recalculer_etats_etapes(apps, schema_editor):
    ReponseEtapeParcours = apps.get_model("parcours", "ReponseEtapeParcours")
    ObjectifParcours = apps.get_model("parcours", "ObjectifParcours")
    ProgressionObjectif = apps.get_model("parcours", "ProgressionObjectif")
    TentativeQCM = apps.get_model("parcours", "TentativeQCM")
    database = schema_editor.connection.alias

    reponses = (
        ReponseEtapeParcours.objects.using(database)
        .filter(etape__objectifs__isnull=False)
        .select_related("etape")
        .distinct()
    )
    for reponse in reponses.iterator():
        objectifs = list(
            ObjectifParcours.objects.using(database)
            .filter(etape_id=reponse.etape_id)
            .values_list("pk", flat=True)
        )
        if not objectifs:
            continue

        validations = [
            TentativeQCM.objects.using(database)
            .filter(
                progression_objectif__reponse_etape_id=reponse.pk,
                progression_objectif__objectif_id=objectif_id,
                est_validee=True,
            )
            .exists()
            for objectif_id in objectifs
        ]
        if all(validations):
            etat = "terminee"
        else:
            progressions = ProgressionObjectif.objects.using(database).filter(
                reponse_etape_id=reponse.pk,
                objectif_id__in=objectifs,
            )
            a_commence = (
                TentativeQCM.objects.using(database)
                .filter(progression_objectif__reponse_etape_id=reponse.pk)
                .exists()
                or progressions.exclude(auto_evaluation="").exists()
                or progressions.exclude(sous_etapes_etats={}).exists()
            )
            etat = "en_cours" if a_commence else "a_faire"

        if reponse.etat != etat:
            ReponseEtapeParcours.objects.using(database).filter(pk=reponse.pk).update(
                etat=etat,
                date_modification=timezone.now(),
            )


class Migration(migrations.Migration):

    dependencies = [
        ("parcours", "0004_score_qcm_precision"),
    ]

    operations = [
        migrations.RunPython(recalculer_etats_etapes, migrations.RunPython.noop),
    ]
