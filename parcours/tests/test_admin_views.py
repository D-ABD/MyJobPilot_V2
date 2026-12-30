from django.test import TestCase
from django.urls import reverse

from comptes.models import AdministrationCentre, Centre, Utilisateur
from parcours.models import EtapeParcours, VersionParcours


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
                "actions": "Lister mes expériences\\nDemander un avis",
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
