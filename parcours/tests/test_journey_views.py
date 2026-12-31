from django.test import TestCase
from django.urls import reverse

from comptes.models import AdministrationCentre, Centre, Formation, ScopeSuperviseur, Utilisateur
from parcours.models import (
    EtapeParcours,
    ParcoursCentre,
    ProgressionParcours,
    ProgressionSousEtape,
    ReponseEtapeParcours,
    SousEtapeParcours,
    VersionParcours,
)


class SousEtapesEtParcoursStagiaireTests(TestCase):
    def setUp(self):
        self.centre = Centre.objects.create(nom="CFA Alpha sous-etapes", departement="75")
        self.autre_centre = Centre.objects.create(nom="CFA Beta sous-etapes", departement="69")
        self.formation = Formation.objects.create(centre=self.centre, nom="Formation A2")
        self.admin = Utilisateur.objects.create_user(
            username="admin_sous_etapes",
            password="secret",
            role=Utilisateur.Role.SUPERVISEUR,
            centre=self.centre,
            is_valide=True,
        )
        AdministrationCentre.objects.create(administrateur=self.admin, centre=self.centre)
        self.stagiaire = Utilisateur.objects.create_user(
            username="stagiaire_sous_etapes",
            password="secret",
            role=Utilisateur.Role.ELEVE,
            centre=self.centre,
            formation=self.formation,
            is_valide=True,
        )
        self.version = VersionParcours.objects.create(
            centre=self.centre, numero=1, cree_par=self.admin
        )
        self.etapes = {}
        for ordre, code in enumerate(EtapeParcours.Code.values, start=1):
            self.etapes[code] = EtapeParcours.objects.create(
                version=self.version,
                code=code,
                ordre=ordre,
                titre=f"Étape {code}",
                objectif=f"Objectif {code}",
                questions=["Quelle est ma prochaine action ?"] if code == EtapeParcours.Code.CV else [],
            )

    def publier(self):
        self.version.publier()

    def test_cfa_ajoute_modifie_reordonne_et_supprime_une_sous_etape(self):
        self.client.force_login(self.admin)
        etape = self.etapes[EtapeParcours.Code.CV]
        page = reverse("parcours:gerer_sous_etapes", args=[self.version.pk, etape.pk])
        action = reverse("parcours:gerer_sous_etapes_action", args=[self.version.pk, etape.pk])

        self.assertEqual(self.client.get(page).status_code, 200)
        self.client.post(action, {"operation": "ajouter", "titre": "Rédiger le CV", "consigne": "Faire un premier jet."})
        premiere = etape.sous_etapes.get(titre="Rédiger le CV")
        self.client.post(action, {"operation": "ajouter", "titre": "Relire le CV", "consigne": ""})
        seconde = etape.sous_etapes.get(titre="Relire le CV")
        self.assertEqual((premiere.ordre, seconde.ordre), (1, 2))

        self.client.post(action, {"operation": "monter", "sous_etape": seconde.pk})
        premiere.refresh_from_db()
        seconde.refresh_from_db()
        self.assertEqual((seconde.ordre, premiere.ordre), (1, 2))

        self.client.post(action, {
            "operation": "modifier", "sous_etape": seconde.pk,
            "titre": "Améliorer le CV", "consigne": "Demander une relecture.",
        })
        seconde.refresh_from_db()
        self.assertEqual(seconde.titre, "Améliorer le CV")
        self.assertEqual(seconde.consigne, "Demander une relecture.")

        self.client.post(action, {"operation": "supprimer", "sous_etape": seconde.pk})
        self.assertFalse(etape.sous_etapes.filter(pk=seconde.pk).exists())

    def test_cfa_ne_peut_pas_modifier_une_version_publiee(self):
        self.client.force_login(self.admin)
        self.publier()
        etape = self.etapes[EtapeParcours.Code.CV]
        action = reverse("parcours:gerer_sous_etapes_action", args=[self.version.pk, etape.pk])
        response = self.client.post(action, {"operation": "ajouter", "titre": "Interdit"})
        self.assertEqual(response.status_code, 404)
        self.assertEqual(etape.sous_etapes.count(), 0)

    def test_stagiaire_voit_et_enregistre_sa_progression_et_ses_reponses(self):
        self.client.force_login(self.stagiaire)
        etape = self.etapes[EtapeParcours.Code.CV]
        sous_etape = SousEtapeParcours.objects.create(
            etape=etape, code="rediger-cv", ordre=1, titre="Rédiger le CV",
            consigne="Faire un premier jet.",
        )
        self.publier()
        parcours_brouillon = ParcoursCentre.objects.create(
            centre=self.centre,
            nom="Parcours encore en préparation",
        )
        VersionParcours.objects.create(
            centre=self.centre,
            parcours=parcours_brouillon,
            numero=1,
            cree_par=self.admin,
        )

        response = self.client.get(reverse("parcours:mon_parcours"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Parcours vers l’alternance")
        self.assertNotContains(response, "Parcours encore en préparation")
        self.assertContains(response, "Commencer ce parcours")
        self.assertFalse(ProgressionParcours.objects.filter(stagiaire=self.stagiaire).exists())

        self.client.post(reverse("parcours:commencer_parcours", args=[self.version.pk]))
        self.assertTrue(ProgressionParcours.objects.filter(
            stagiaire=self.stagiaire, version=self.version,
            statut=ProgressionParcours.Statut.EN_COURS,
        ).exists())
        response = self.client.get(reverse("parcours:mon_parcours"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "1 sous-étape")

        detail_url = reverse("parcours:etape_stagiaire", args=[etape.pk])
        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Quelle est ma prochaine action ?")
        self.assertContains(response, "Rédiger le CV")

        self.client.post(detail_url, {
            "etat": ReponseEtapeParcours.Etat.EN_COURS,
            "auto_evaluation": ReponseEtapeParcours.AutoEvaluation.AVEC_AIDE,
            "demande_aide": "on",
            "detail_aide": "Relire mon CV.",
            "prochaine_action": "Écrire mes expériences.",
            "reponse_0": "Lister mes expériences.",
        })
        progression = ProgressionParcours.objects.get(stagiaire=self.stagiaire, version=self.version)
        reponse = ReponseEtapeParcours.objects.get(progression=progression, etape=etape)
        self.assertEqual(reponse.reponses["0"], "Lister mes expériences.")
        self.assertTrue(reponse.demande_aide)

        self.client.post(reverse(
            "parcours:sous_etape_stagiaire", args=[etape.pk, sous_etape.pk]
        ), {
            "etat": ProgressionSousEtape.Etat.TERMINEE,
            "action_en_cours": "CV rédigé.",
            "aide_souhaitee": "",
            "prochaine_action": "Demander une relecture.",
        })
        avancement = ProgressionSousEtape.objects.get(reponse_etape=reponse, sous_etape=sous_etape)
        self.assertEqual(avancement.etat, ProgressionSousEtape.Etat.TERMINEE)
        self.assertEqual(avancement.prochaine_action, "Demander une relecture.")


    def _creer_version_publiee(self, nom, numero):
        parcours = ParcoursCentre.objects.create(centre=self.centre, nom=nom)
        version = VersionParcours.objects.create(
            centre=self.centre,
            parcours=parcours,
            numero=numero,
            cree_par=self.admin,
        )
        for ordre, code in enumerate(EtapeParcours.Code.values, start=1):
            EtapeParcours.objects.create(
                version=version,
                code=code,
                ordre=ordre,
                titre=f"{nom} — {code}",
                objectif=f"Objectif {code}",
            )
        version.publier()
        return version

    def test_stagiaire_peut_commencer_plusieurs_parcours_publies_en_parallele(self):
        second = self._creer_version_publiee("Parcours métier", 1)
        self.publier()
        self.client.force_login(self.stagiaire)

        self.client.post(reverse("parcours:commencer_parcours", args=[self.version.pk]))
        response = self.client.post(reverse("parcours:commencer_parcours", args=[second.pk]))

        self.assertRedirects(response, reverse("parcours:mon_parcours"))
        self.assertEqual(
            ProgressionParcours.objects.filter(
                stagiaire=self.stagiaire,
                statut=ProgressionParcours.Statut.EN_COURS,
            ).count(),
            2,
        )
        response = self.client.get(reverse("parcours:mon_parcours"))
        self.assertContains(response, "Mes parcours en cours")
        self.assertContains(response, "Parcours vers l’alternance")
        self.assertContains(response, "Parcours métier")
        detail = self.client.get(reverse(
            "parcours:etape_stagiaire",
            args=[self.etapes[EtapeParcours.Code.CV].pk],
        ))
        self.assertEqual(detail.status_code, 200)
        self.assertContains(detail, "Étape cv")

    def test_formateur_peut_attribuer_plusieurs_parcours_publies(self):
        second = self._creer_version_publiee("Parcours métier", 1)
        self.publier()
        ScopeSuperviseur.objects.create(superviseur=self.admin, centre=self.centre)
        self.client.force_login(self.admin)

        response = self.client.post(
            reverse("parcours:attribuer_parcours_eleve", args=[self.stagiaire.pk]),
            {"versions": [str(self.version.pk), str(second.pk)]},
        )

        self.assertRedirects(response, reverse("staff:detail_eleve", args=[self.stagiaire.pk]))
        self.assertEqual(
            ProgressionParcours.objects.filter(
                stagiaire=self.stagiaire,
                statut=ProgressionParcours.Statut.EN_COURS,
            ).count(),
            2,
        )

    def test_formateur_d_un_autre_centre_ne_peut_pas_attribuer_de_parcours(self):
        second = self._creer_version_publiee("Parcours métier", 1)
        self.publier()
        autre_admin = Utilisateur.objects.create_user(
            username="admin_autre_scope_parcours",
            password="secret",
            role=Utilisateur.Role.SUPERVISEUR,
            centre=self.autre_centre,
            is_valide=True,
        )
        ScopeSuperviseur.objects.create(superviseur=autre_admin, centre=self.autre_centre)
        self.client.force_login(autre_admin)

        response = self.client.post(
            reverse("parcours:attribuer_parcours_eleve", args=[self.stagiaire.pk]),
            {"versions": [str(self.version.pk), str(second.pk)]},
        )

        self.assertEqual(response.status_code, 404)
        self.assertFalse(ProgressionParcours.objects.filter(stagiaire=self.stagiaire).exists())

    def test_un_stagiaire_ne_peut_pas_ouvrir_une_etape_hors_de_sa_version(self):
        self.client.force_login(self.stagiaire)
        autre_version = VersionParcours.objects.create(centre=self.autre_centre, numero=1)
        autre_etape = EtapeParcours.objects.create(
            version=autre_version,
            code=EtapeParcours.Code.CV,
            ordre=1,
            titre="Étape étrangère",
            objectif="Objectif",
        )
        self.publier()
        self.client.post(reverse("parcours:commencer_parcours", args=[self.version.pk]))
        response = self.client.get(reverse("parcours:etape_stagiaire", args=[autre_etape.pk]))
        self.assertEqual(response.status_code, 404)


    def test_administrateur_d_un_autre_centre_ne_peut_pas_gerer_les_sous_etapes(self):
        autre_admin = Utilisateur.objects.create_user(
            username="admin_autre_centre",
            password="secret",
            role=Utilisateur.Role.SUPERVISEUR,
            centre=self.autre_centre,
            is_valide=True,
        )
        AdministrationCentre.objects.create(
            administrateur=autre_admin,
            centre=self.autre_centre,
        )
        self.client.force_login(autre_admin)
        etape = self.etapes[EtapeParcours.Code.CV]
        response = self.client.get(reverse(
            "parcours:gerer_sous_etapes",
            args=[self.version.pk, etape.pk],
        ))
        self.assertEqual(response.status_code, 404)
