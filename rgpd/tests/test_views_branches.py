import json
from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse

from comptes.models import Centre, Formation, JournalAction, Utilisateur
from rgpd.models import DemandeRGPD, StatutDemande


class RgpdBranchesTests(TestCase):
    def setUp(self):
        centre = Centre.objects.create(nom="Centre RGPD branches", departement="75")
        formation = Formation.objects.create(centre=centre, nom="Formation RGPD")
        self.eleve = Utilisateur.objects.create_user(
            username="rgpd-branches-eleve", role=Utilisateur.Role.ELEVE,
            centre=centre, formation=formation, is_valide=True,
        )
        self.admin = Utilisateur.objects.create_user(
            username="rgpd-branches-admin", role=Utilisateur.Role.ADMIN, is_staff=True, is_valide=True,
        )

    def test_creation_conservee_si_envoi_accuse_echoue(self):
        self.client.force_login(self.eleve)
        with patch("rgpd.views.envoyer_email_accuse_rgpd", side_effect=RuntimeError("test")), self.assertLogs(
            "comptes", level="ERROR",
        ):
            response = self.client.post(reverse("rgpd:demande_rgpd_create"), {"type": "acces"})
        self.assertRedirects(response, reverse("rgpd:demandes_rgpd_list"))
        self.assertTrue(DemandeRGPD.objects.filter(utilisateur=self.eleve, type="acces").exists())

    def test_traitement_conserve_si_envoi_reponse_echoue(self):
        demande = DemandeRGPD.objects.create(utilisateur=self.eleve, type="acces")
        self.client.force_login(self.admin)
        with patch("rgpd.views.envoyer_email_reponse_rgpd", side_effect=RuntimeError("test")), self.assertLogs(
            "comptes", level="ERROR",
        ):
            response = self.client.post(reverse("rgpd:admin_demande_rgpd_traiter", args=[demande.pk]), {
                "statut": StatutDemande.TRAITEE, "motif_refus": "",
            })
        self.assertRedirects(response, reverse("rgpd:admin_demandes_rgpd_list"))
        demande.refresh_from_db()
        self.assertEqual(demande.statut, StatutDemande.TRAITEE)
        self.assertEqual(demande.traitee_par, self.admin)
        self.assertIsNotNone(demande.date_traitement)

    def test_statut_inchange_ne_journalise_pas_de_modification(self):
        demande = DemandeRGPD.objects.create(utilisateur=self.eleve, type="acces")
        self.client.force_login(self.admin)
        count = JournalAction.objects.count()
        with patch("rgpd.views.envoyer_email_reponse_rgpd"):
            response = self.client.post(reverse("rgpd:admin_demande_rgpd_traiter", args=[demande.pk]), {
                "statut": StatutDemande.RECUE, "motif_refus": "",
            })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(JournalAction.objects.count(), count)

    def test_roles_et_formulaire_invalide(self):
        demande = DemandeRGPD.objects.create(utilisateur=self.eleve, type="acces")
        self.client.force_login(self.eleve)
        self.assertEqual(self.client.get(reverse("rgpd:admin_demandes_rgpd_list")).status_code, 403)
        self.assertEqual(self.client.get(reverse("rgpd:admin_demande_rgpd_traiter", args=[demande.pk])).status_code, 403)
        response = self.client.post(reverse("rgpd:demande_rgpd_create"), {"type": "inconnu"})
        self.assertEqual(response.status_code, 200)
        self.assertIn("type", response.context["form"].errors)
        self.client.force_login(self.admin)
        for name in ("rgpd:demandes_rgpd_list", "rgpd:demande_rgpd_create", "rgpd:export_rgpd"):
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 403)

    def test_export_sans_consentement_ni_donnees(self):
        self.client.force_login(self.eleve)
        response = self.client.get(reverse("rgpd:export_rgpd"))
        self.assertEqual(response.status_code, 200)
        payload = json.loads(response.content)
        self.assertIsNone(payload["consentement"])
        self.assertEqual(payload["prospections"], [])
        self.assertEqual(payload["documents"], [])
        self.assertEqual(payload["commentaires"], [])
        self.assertEqual(payload["demandes_rgpd"], [])
