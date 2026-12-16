from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from comptes.models import Centre, Formation, Utilisateur
from rgpd.models import DemandeRGPD


class DemandesRGPDViewsTests(TestCase):
    def setUp(self):
        self.centre, _ = Centre.objects.get_or_create(nom="Centre Paris", defaults={"departement": "75 - Paris"})
        self.formation, _ = Formation.objects.get_or_create(centre=self.centre, nom="BTS Test")
        self.user = Utilisateur.objects.create_user(
            username="rgpd_eleve", password="MotDePasse2026!", role="eleve",
            centre=self.centre, formation=self.formation, is_valide=True,
        )
        self.admin = Utilisateur.objects.create_user(username="rgpd_admin", password="p", role="admin", is_staff=True)

    def test_eleve_cree_demande_avec_description(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("rgpd:demande_rgpd_create"), {"type": "acces", "description": "Mon profil"})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(DemandeRGPD.objects.get().description, "Mon profil")

    def test_eleve_cree_demande_sans_description(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("rgpd:demande_rgpd_create"), {"type": "rectification"})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(DemandeRGPD.objects.get().description, "")

    def test_eleve_ne_voit_pas_demande_autre_utilisateur(self):
        other = Utilisateur.objects.create_user(username="autre", password="p")
        demande = DemandeRGPD.objects.create(utilisateur=other, type="acces")
        self.client.force_login(self.user)
        response = self.client.get(reverse("rgpd:demande_rgpd_detail", args=[demande.pk]))
        self.assertEqual(response.status_code, 404)

    def test_admin_traite_demande_date_aware(self):
        demande = DemandeRGPD.objects.create(utilisateur=self.user, type="opposition")
        self.client.force_login(self.admin)
        response = self.client.post(reverse("rgpd:admin_demande_rgpd_traiter", args=[demande.pk]), {
            "statut": "traitee", "motif_refus": "",
        })
        self.assertEqual(response.status_code, 302)
        demande.refresh_from_db()
        self.assertEqual(demande.traitee_par, self.admin)
        self.assertTrue(timezone.is_aware(demande.date_traitement))

    def test_export_rgpd_ne_contient_que_les_donnees_de_l_eleve_connecte(self):
        from documents.models import Document
        from entreprises.models import Commentaire, Entreprise, Prospection

        autre = Utilisateur.objects.create_user(
            username="rgpd_autre_eleve", email="autre-rgpd@example.test",
            password="p", role=Utilisateur.Role.ELEVE,
            centre=self.centre, formation=self.formation, is_valide=True,
        )
        entreprise_propre = Entreprise.objects.create(nom="Entreprise export propre")
        entreprise_autre = Entreprise.objects.create(nom="Entreprise export tiers")
        prospection_propre = Prospection.objects.create(
            eleve=self.user, entreprise=entreprise_propre, notes="NOTE_PROPRE_EXPORT",
        )
        prospection_autre = Prospection.objects.create(
            eleve=autre, entreprise=entreprise_autre, notes="NOTE_TIERS_CONFIDENTIELLE",
        )
        Commentaire.objects.create(
            auteur=self.user, prospection=prospection_propre, contenu="COMMENTAIRE_PROPRE",
        )
        Commentaire.objects.create(
            auteur=autre, prospection=prospection_autre, contenu="COMMENTAIRE_TIERS_CONFIDENTIEL",
        )
        Document.objects.create(
            eleve=self.user, nom="document-propre.pdf", type="cv",
            contenu=b"propre", taille=6, content_type="application/pdf",
        )
        Document.objects.create(
            eleve=autre, nom="document-tiers-secret.pdf", type="cv",
            contenu=b"tiers", taille=5, content_type="application/pdf",
        )
        DemandeRGPD.objects.create(
            utilisateur=self.user, type="acces", description="DEMANDE_PROPRE",
        )
        DemandeRGPD.objects.create(
            utilisateur=autre, type="acces", description="DEMANDE_TIERS_CONFIDENTIELLE",
        )

        self.client.force_login(self.user)
        response = self.client.get(reverse("rgpd:export_rgpd"))

        self.assertEqual(response.status_code, 200)
        contenu = response.content.decode("utf-8")
        self.assertIn("NOTE_PROPRE_EXPORT", contenu)
        self.assertIn("COMMENTAIRE_PROPRE", contenu)
        self.assertIn("DEMANDE_PROPRE", contenu)
        for valeur_tiers in (
            "autre-rgpd@example.test",
            "NOTE_TIERS_CONFIDENTIELLE",
            "COMMENTAIRE_TIERS_CONFIDENTIEL",
            "document-tiers-secret.pdf",
            "DEMANDE_TIERS_CONFIDENTIELLE",
            "Entreprise export tiers",
        ):
            self.assertNotIn(valeur_tiers, contenu)
        self.assertTrue(Document.objects.filter(eleve=autre).exists())

    def test_export_rgpd_est_refuse_aux_roles_non_eleve(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse("rgpd:export_rgpd"))
        self.assertEqual(response.status_code, 403)
        self.assertNotContains(response, "rgpd_eleve", status_code=403)

    def test_notice_indique_les_delais_appliques(self):
        response = self.client.get(reverse("rgpd:confidentialite"))
        self.assertEqual(response.status_code, 200)
        for texte in ("1 095 jours", "180 jours", "dernière connexion",
                      "depuis leur création", "depuis leur enregistrement"):
            with self.subTest(texte=texte):
                self.assertContains(response, texte)
