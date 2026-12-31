from django.test import TestCase
from django.urls import reverse

from comptes.models import AdministrationCentre, Centre, Formation, JournalAction, Utilisateur
from parcours.models import (
    EtapeParcours,
    ObjectifParcours,
    ParcoursCentre,
    ProgressionParcours,
    QuestionQCM,
    VersionParcours,
)


class AdministrationParcoursTests(TestCase):
    def setUp(self):
        self.centre_a = Centre.objects.create(nom="CFA Alpha editor", departement="75")
        self.centre_b = Centre.objects.create(nom="CFA Beta editor", departement="69")
        self.admin_cfa = Utilisateur.objects.create_user(
            username="admin_cfa", password="secret",
            role=Utilisateur.Role.SUPERVISEUR, centre=self.centre_a, is_valide=True,
        )
        self.admin_autre = Utilisateur.objects.create_user(
            username="admin_autre", password="secret",
            role=Utilisateur.Role.SUPERVISEUR, centre=self.centre_b, is_valide=True,
        )
        AdministrationCentre.objects.create(administrateur=self.admin_cfa, centre=self.centre_a)
        AdministrationCentre.objects.create(administrateur=self.admin_autre, centre=self.centre_b)
        self.client.force_login(self.admin_cfa)

    def test_l_administrateur_ne_voit_que_son_centre(self):
        response = self.client.get(reverse("parcours:administration_index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.centre_a.nom)
        self.assertNotContains(response, self.centre_b.nom)

    def test_l_administrateur_ne_peut_pas_ouvrir_un_autre_centre(self):
        response = self.client.get(
            reverse("parcours:administration_centre", args=[self.centre_b.pk])
        )
        self.assertEqual(response.status_code, 404)

    def test_creation_du_brouillon_cree_les_quatre_etapes(self):
        response = self.client.post(
            reverse("parcours:creer_brouillon", args=[self.centre_a.pk])
        )
        self.assertEqual(response.status_code, 302)
        version = VersionParcours.objects.get(centre=self.centre_a)
        self.assertEqual(version.statut, VersionParcours.Statut.BROUILLON)
        self.assertEqual(version.etapes.count(), 4)
        self.assertEqual(
            set(version.etapes.values_list("code", flat=True)),
            set(EtapeParcours.Code.values),
        )


    def test_creation_d_un_parcours_vierge_et_brouillon_sans_etapes(self):
        response = self.client.post(
            reverse("parcours:creer_parcours", args=[self.centre_a.pk]),
            {"nom": "Parcours accueil", "structure": ParcoursCentre.Structure.LIBRE},
        )
        self.assertRedirects(
            response,
            reverse("parcours:administration_centre", args=[self.centre_a.pk]),
        )
        parcours = ParcoursCentre.objects.get(centre=self.centre_a, nom="Parcours accueil")
        self.assertEqual(parcours.structure, ParcoursCentre.Structure.LIBRE)

        response = self.client.post(
            reverse("parcours:creer_brouillon_parcours", args=[parcours.pk])
        )
        self.assertEqual(response.status_code, 302)
        brouillon = VersionParcours.objects.get(parcours=parcours)
        self.assertEqual(brouillon.etapes.count(), 0)

    def test_un_parcours_vierge_peut_publier_un_contenu_independant(self):
        parcours = ParcoursCentre.objects.create(
            centre=self.centre_a,
            nom="Parcours accueil",
            structure=ParcoursCentre.Structure.LIBRE,
        )
        version = VersionParcours.objects.create(
            centre=self.centre_a,
            parcours=parcours,
            numero=1,
            cree_par=self.admin_cfa,
        )
        etape = EtapeParcours.objects.create(
            version=version,
            code="accueil",
            est_personnalisee=True,
            ordre=1,
            titre="Découvrir le centre",
            objectif="Comprendre les services disponibles.",
        )
        objectif = ObjectifParcours.objects.create(
            etape=etape,
            code="services-centre",
            ordre=1,
            titre="Identifier les services",
            competence="Savoir vers qui se tourner.",
            contenu="Le CFA propose plusieurs services d’accompagnement.",
        )
        QuestionQCM.objects.create(
            objectif=objectif,
            ordre=1,
            texte="À qui demander un rendez-vous de suivi ?",
            choix=["Au référent", "À une entreprise"],
            bonne_reponse=1,
            explication="Le référent accompagne le stagiaire.",
        )

        version.publier()
        version.refresh_from_db()
        self.assertEqual(version.statut, VersionParcours.Statut.PUBLIEE)
        self.assertTrue(version.est_courante)
        self.assertEqual(version.etapes.count(), 1)
        self.assertEqual(version.etapes.first().code, "accueil")

    def test_un_brouillon_peut_etre_adapte_par_formulaire(self):
        version = VersionParcours.objects.create(centre=self.centre_a, numero=1, cree_par=self.admin_cfa)
        etape = EtapeParcours.objects.create(
            version=version, code=EtapeParcours.Code.CV, ordre=1,
            titre="CV", objectif="Objectif initial",
        )
        response = self.client.post(
            reverse("parcours:modifier_etape", args=[version.pk, etape.pk]),
            {
                "titre": "Mon CV",
                "objectif": "Présenter mes expériences.",
                "actions": "Lister mes expériences\nDemander un avis",
                "questions": "Qu’ai-je appris ?",
                "exemples": "",
                "checklist": "Coordonnées à jour",
                "ressources": "",
            },
        )
        self.assertEqual(response.status_code, 302)
        etape.refresh_from_db()
        self.assertEqual(etape.titre, "Mon CV")
        self.assertEqual(etape.actions, ["Lister mes expériences", "Demander un avis"])

    def test_un_centre_sans_droit_ne_peut_pas_creer_de_brouillon(self):
        response = self.client.post(
            reverse("parcours:creer_brouillon", args=[self.centre_b.pk])
        )
        self.assertEqual(response.status_code, 404)
        self.assertFalse(VersionParcours.objects.filter(centre=self.centre_b).exists())

    def test_un_brouillon_peut_etre_publie_et_son_contenu_est_fige(self):
        version = VersionParcours.objects.create(centre=self.centre_a, numero=1, cree_par=self.admin_cfa)
        etapes = []
        for ordre, code in enumerate(EtapeParcours.Code.values, start=1):
            etapes.append(EtapeParcours.objects.create(
                version=version, code=code, ordre=ordre, titre=code, objectif="Objectif"
            ))
        response = self.client.post(
            reverse("parcours:publier_version", args=[version.pk])
        )
        self.assertEqual(response.status_code, 302)
        version.refresh_from_db()
        self.assertEqual(version.statut, VersionParcours.Statut.PUBLIEE)
        self.assertTrue(version.est_courante)
        etapes[0].titre = "Changement interdit"
        from django.core.exceptions import ValidationError
        with self.assertRaises(ValidationError):
            etapes[0].save()

    def test_ajouter_et_publier_une_etape_complementaire(self):
        self.client.post(reverse("parcours:creer_brouillon", args=[self.centre_a.pk]))
        version = VersionParcours.objects.get(centre=self.centre_a)
        response = self.client.post(
            reverse("parcours:ajouter_etape_personnalisee", args=[version.pk]),
            {"titre": "Découvrir les métiers", "objectif": "Explorer les pistes."},
        )
        self.assertEqual(response.status_code, 302)
        etape = version.etapes.get(est_personnalisee=True)
        self.assertEqual(etape.ordre, 5)
        response = self.client.post(reverse("parcours:publier_version", args=[version.pk]))
        self.assertEqual(response.status_code, 302)
        version.refresh_from_db()
        self.assertEqual(version.statut, VersionParcours.Statut.PUBLIEE)
        self.assertEqual(version.etapes.count(), 5)

    def test_nouveau_brouillon_recopie_les_etapes_complementaires(self):
        version = VersionParcours.objects.create(
            centre=self.centre_a, numero=1, cree_par=self.admin_cfa
        )
        for ordre, code in enumerate(EtapeParcours.Code.values, start=1):
            EtapeParcours.objects.create(
                version=version, code=code, ordre=ordre, titre=code, objectif="Objectif"
            )
        EtapeParcours.objects.create(
            version=version, code="complement-stage", est_personnalisee=True,
            ordre=5, titre="Étape complémentaire", objectif="Objectif complémentaire",
        )
        version.publier()
        response = self.client.post(
            reverse("parcours:creer_brouillon", args=[self.centre_a.pk])
        )
        self.assertEqual(response.status_code, 302)
        brouillon = VersionParcours.objects.get(centre=self.centre_a, numero=2)
        self.assertEqual(brouillon.etapes.count(), 5)
        self.assertTrue(brouillon.etapes.filter(
            est_personnalisee=True, titre="Étape complémentaire"
        ).exists())


    def _parcours_publie_avec_progression(self):
        formation = Formation.objects.create(centre=self.centre_a, nom="Formation pilote")
        stagiaire = Utilisateur.objects.create_user(
            username="stagiaire_effacement",
            password="secret",
            role=Utilisateur.Role.ELEVE,
            centre=self.centre_a,
            formation=formation,
            is_valide=True,
        )
        parcours = ParcoursCentre.objects.create(
            centre=self.centre_a,
            nom="Parcours à effacer",
        )
        version = VersionParcours.objects.create(
            centre=self.centre_a,
            parcours=parcours,
            numero=1,
            statut=VersionParcours.Statut.PUBLIEE,
            est_courante=True,
            cree_par=self.admin_cfa,
        )
        progression = ProgressionParcours.objects.create(
            stagiaire=stagiaire,
            version=version,
        )
        return parcours, version, progression

    def test_effacement_force_supprime_parcours_et_progression_apres_confirmation(self):
        parcours, version, progression = self._parcours_publie_avec_progression()

        response = self.client.post(
            reverse("parcours:supprimer_parcours_force", args=[parcours.pk]),
            {"confirmation": parcours.nom},
        )

        self.assertRedirects(
            response,
            reverse("parcours:administration_centre", args=[self.centre_a.pk]),
        )
        self.assertFalse(ParcoursCentre.objects.filter(pk=parcours.pk).exists())
        self.assertFalse(VersionParcours.objects.filter(pk=version.pk).exists())
        self.assertFalse(ProgressionParcours.objects.filter(pk=progression.pk).exists())
        action = JournalAction.objects.get(
            action=JournalAction.Action.PARCOURS_SUPPRIME_FORCE,
        )
        self.assertEqual(action.cible_id, str(parcours.pk))
        self.assertEqual(action.details["progressions"], 1)
        self.assertEqual(action.details["stagiaires_concernes"], 1)

    def test_effacement_force_refuse_si_le_nom_n_est_pas_saisi_exactement(self):
        parcours, version, progression = self._parcours_publie_avec_progression()

        response = self.client.post(
            reverse("parcours:supprimer_parcours_force", args=[parcours.pk]),
            {"confirmation": "mauvais nom"},
        )

        self.assertRedirects(
            response,
            reverse("parcours:administration_centre", args=[self.centre_a.pk]),
        )
        self.assertTrue(ParcoursCentre.objects.filter(pk=parcours.pk).exists())
        self.assertTrue(VersionParcours.objects.filter(pk=version.pk).exists())
        self.assertTrue(ProgressionParcours.objects.filter(pk=progression.pk).exists())
        self.assertFalse(
            JournalAction.objects.filter(
                action=JournalAction.Action.PARCOURS_SUPPRIME_FORCE,
            ).exists()
        )
