from django.core.exceptions import ValidationError
from django.test import TestCase

from comptes.models import Centre, Formation, Utilisateur
from parcours.models import (
    EtapeParcours,
    ProgressionParcours,
    ProgressionSousEtape,
    ReponseEtapeParcours,
    SousEtapeParcours,
    VersionParcours,
)


class ParcoursVersionneTests(TestCase):
    def setUp(self):
        self.centre = Centre.objects.create(nom="CFA Alpha A2", departement="75")
        self.autre_centre = Centre.objects.create(nom="CFA Beta A2", departement="69")
        self.formation = Formation.objects.create(centre=self.centre, nom="Formation A2")
        self.stagiaire = Utilisateur.objects.create_user(
            username="stagiaire_a2",
            password="test",
            role=Utilisateur.Role.ELEVE,
            centre=self.centre,
            formation=self.formation,
            is_valide=True,
        )

    def creer_version_complete(self, centre=None, numero=1):
        version = VersionParcours.objects.create(
            centre=centre or self.centre,
            numero=numero,
        )
        etapes = {}
        for ordre, code in enumerate(EtapeParcours.Code.values, start=1):
            etapes[code] = EtapeParcours.objects.create(
                version=version,
                code=code,
                ordre=ordre,
                titre=f"Étape {code}",
                objectif=f"Objectif {code}",
            )
        return version, etapes

    def test_publication_exige_les_quatre_etapes(self):
        version = VersionParcours.objects.create(centre=self.centre, numero=1)
        with self.assertRaises(ValidationError):
            version.publier()

    def test_publication_archive_la_version_courante_sans_effacer_les_reponses(self):
        version_1, etapes_1 = self.creer_version_complete(numero=1)
        version_1.publier()
        progression = ProgressionParcours.objects.create(
            stagiaire=self.stagiaire,
            version=version_1,
        )
        reponse = ReponseEtapeParcours.objects.create(
            progression=progression,
            etape=etapes_1[EtapeParcours.Code.CV],
            etat=ReponseEtapeParcours.Etat.TERMINEE,
            auto_evaluation=ReponseEtapeParcours.AutoEvaluation.AVEC_AIDE,
            reponses={"experience": "Stage en vente"},
            prochaine_action="Relire le CV avec le référent",
        )

        version_2, _ = self.creer_version_complete(numero=2)
        version_2.publier()

        version_1.refresh_from_db()
        reponse.refresh_from_db()
        self.assertEqual(version_1.statut, VersionParcours.Statut.ARCHIVEE)
        self.assertFalse(version_1.est_courante)
        self.assertEqual(reponse.reponses["experience"], "Stage en vente")
        self.assertEqual(reponse.etape.version_id, version_1.pk)
        self.assertTrue(version_2.est_courante)

    def test_contenu_publie_ne_peut_pas_etre_modifie(self):
        version, etapes = self.creer_version_complete()
        version.publier()
        etape = etapes[EtapeParcours.Code.CV]
        etape.titre = "Titre modifié"
        with self.assertRaises(ValidationError):
            etape.save()

    def test_progression_refuse_une_version_d_un_autre_centre(self):
        version, _ = self.creer_version_complete(centre=self.autre_centre)
        version.publier()
        progression = ProgressionParcours(stagiaire=self.stagiaire, version=version)
        with self.assertRaises(ValidationError):
            progression.save()

    def test_progression_reservee_aux_stagiaires(self):
        version, _ = self.creer_version_complete()
        version.publier()
        superviseur = Utilisateur.objects.create_user(
            username="referent_a2",
            password="test",
            role=Utilisateur.Role.SUPERVISEUR,
            centre=self.centre,
            is_valide=True,
        )
        with self.assertRaises(ValidationError):
            ProgressionParcours.objects.create(stagiaire=superviseur, version=version)

    def test_reponse_refuse_une_etape_d_une_autre_version(self):
        version_1, etapes_1 = self.creer_version_complete(numero=1)
        version_2, etapes_2 = self.creer_version_complete(numero=2)
        version_1.publier()
        version_2.publier()
        progression = ProgressionParcours.objects.create(
            stagiaire=self.stagiaire,
            version=version_1,
        )
        with self.assertRaises(ValidationError):
            ReponseEtapeParcours.objects.create(
                progression=progression,
                etape=etapes_2[EtapeParcours.Code.CV],
            )

    def test_sous_etape_doit_appartenir_a_l_etape_repondue(self):
        version, etapes = self.creer_version_complete()
        sous_etape = SousEtapeParcours.objects.create(
            etape=etapes[EtapeParcours.Code.DEMARCHES],
            code="rechercher",
            ordre=1,
            titre="Rechercher des entreprises",
        )
        version.publier()
        progression = ProgressionParcours.objects.create(
            stagiaire=self.stagiaire,
            version=version,
        )
        reponse_cv = ReponseEtapeParcours.objects.create(
            progression=progression,
            etape=etapes[EtapeParcours.Code.CV],
        )
        with self.assertRaises(ValidationError):
            ProgressionSousEtape.objects.create(
                reponse_etape=reponse_cv,
                sous_etape=sous_etape,
            )

    def test_une_seule_version_courante_par_centre(self):
        version_1, _ = self.creer_version_complete(numero=1)
        version_2, _ = self.creer_version_complete(numero=2)
        version_1.publier()
        version_2.publier()
        self.assertFalse(VersionParcours.objects.get(pk=version_1.pk).est_courante)
        self.assertTrue(VersionParcours.objects.get(pk=version_2.pk).est_courante)


    def test_publication_accepte_des_etapes_complementaires(self):
        version, _ = self.creer_version_complete()
        extra = EtapeParcours.objects.create(
            version=version,
            code="complement-orientation",
            est_personnalisee=True,
            ordre=5,
            titre="Découvrir les métiers",
            objectif="Explorer les métiers accessibles.",
        )
        version.publier()
        version.refresh_from_db()
        self.assertEqual(version.statut, VersionParcours.Statut.PUBLIEE)
        self.assertTrue(extra.est_personnalisee)
        self.assertEqual(version.etapes.count(), 5)
        extra.titre = "Modification après publication"
        with self.assertRaises(ValidationError):
            extra.save()
