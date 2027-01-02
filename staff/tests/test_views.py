"""Tests des dashboards et de l'isolation du périmètre staff."""
from io import BytesIO

from django.test import TestCase
from django.urls import reverse
from docx import Document
from pypdf import PdfReader

from comptes.models import Centre, Formation, ScopeSuperviseur, Utilisateur
from entreprises.models import Entreprise, Prospection, Statut
from parcours.models import EtapeParcours, ProgressionParcours, VersionParcours


class VuesStaffTests(TestCase):
    def setUp(self):
        self.centre_a = Centre.objects.create(nom="Centre staff vues A", departement="75 - Paris")
        self.centre_b = Centre.objects.create(nom="Centre staff vues B", departement="69 - Rhône")
        self.formation_a = Formation.objects.create(centre=self.centre_a, nom="Formation staff A")
        self.formation_b = Formation.objects.create(centre=self.centre_b, nom="Formation staff B")
        self.superviseur = self.creer_superviseur()
        self.eleve_a = self.creer_eleve("alice", "Martin", self.centre_a, self.formation_a)
        self.eleve_b = self.creer_eleve("bob", "Durand", self.centre_b, self.formation_b)

    def creer_superviseur(self):
        return Utilisateur.objects.create_user(
            username="superviseur_staff",
            password=None,
            role=Utilisateur.Role.SUPERVISEUR,
            centre=self.centre_a,
            is_staff=True,
            is_valide=True,
        )

    def creer_eleve(self, username, nom, centre, formation, is_valide=True):
        return Utilisateur.objects.create_user(
            username=username,
            password=None,
            first_name="Prénom",
            last_name=nom,
            email=f"{username}@example.com",
            role=Utilisateur.Role.ELEVE,
            centre=centre,
            formation=formation,
            is_valide=is_valide,
        )

    def ajouter_scope(self, centre=None):
        return ScopeSuperviseur.objects.create(
            superviseur=self.superviseur,
            centre=centre or self.centre_a,
        )

    def connecter(self, utilisateur=None):
        self.client.force_login(utilisateur or self.superviseur)

    def test_dashboard_sans_authentification_redirige_vers_connexion(self):
        response = self.client.get(reverse("staff:dashboard"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("comptes:connexion"), response.url)

    def test_dashboard_refuse_un_eleve(self):
        self.connecter(self.eleve_a)
        response = self.client.get(reverse("staff:dashboard"))
        self.assertEqual(response.status_code, 403)

    def test_dashboard_refuse_un_administrateur(self):
        administrateur = Utilisateur.objects.create_superuser(
            username="admin_staff", email="admin@example.com", password="mot-de-passe"
        )
        self.connecter(administrateur)
        response = self.client.get(reverse("staff:dashboard"))
        self.assertEqual(response.status_code, 403)

    def test_dashboard_superviseur_sans_scope_est_vide(self):
        self.connecter()
        response = self.client.get(reverse("staff:dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_count"], 0)
        self.assertContains(response, "Aucun élève dans votre périmètre.")

    def test_dashboard_affiche_uniquement_les_eleves_dans_le_scope(self):
        self.ajouter_scope()
        self.connecter()
        response = self.client.get(reverse("staff:dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "alice")
        self.assertNotContains(response, "bob")
        self.assertEqual(list(response.context["eleves"]), [self.eleve_a])

    def test_dashboard_recherche_filtre_les_eleves(self):
        self.ajouter_scope()
        self.connecter()
        response = self.client.get(reverse("staff:dashboard"), {"q": "martin"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_count"], 1)
        self.assertEqual(list(response.context["eleves"]), [self.eleve_a])

    def test_dashboard_filtre_par_centre_dans_le_scope(self):
        self.ajouter_scope(self.centre_a)
        self.ajouter_scope(self.centre_b)
        self.connecter()
        response = self.client.get(reverse("staff:dashboard"), {"centre": str(self.centre_b.pk)})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["eleves"]), [self.eleve_b])

    def test_dashboard_ne_permet_pas_de_filtrer_sur_un_centre_hors_scope(self):
        self.ajouter_scope(self.centre_a)
        self.connecter()
        response = self.client.get(reverse("staff:dashboard"), {"centre": str(self.centre_b.pk)})
        self.assertEqual(response.status_code, 403)

    def test_dashboard_filtre_par_etat_de_validation(self):
        self.ajouter_scope()
        self.creer_eleve("attente", "En attente", self.centre_a, self.formation_a, is_valide=False)
        self.connecter()
        response = self.client.get(reverse("staff:dashboard"), {"is_valide": "false"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual([eleve.username for eleve in response.context["eleves"]], ["attente"])

    def test_dashboard_trie_par_colonne_et_conserve_les_filtres(self):
        self.ajouter_scope()
        self.creer_eleve("charlie", "Zulu", self.centre_a, self.formation_a)
        self.connecter()
        response = self.client.get(
            reverse("staff:dashboard"),
            {"tri": "last_name", "ordre": "desc", "q": ""},
        )
        self.assertEqual(
            [eleve.last_name for eleve in response.context["eleves"]],
            ["Zulu", "Martin"],
        )
        self.assertIn("tri=username", response.context["tri_urls"]["username"])
        self.assertIn("ordre=asc", response.context["tri_urls"]["username"])

    def test_dashboard_pagine_vingt_cinq_eleves(self):
        self.ajouter_scope()
        for numero in range(26):
            self.creer_eleve(f"eleve{numero:02d}", f"Nom{numero:02d}", self.centre_a, self.formation_a)
        self.connecter()
        response = self.client.get(reverse("staff:dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["eleves"]), 25)
        self.assertEqual(response.context["page_obj"].paginator.per_page, 25)

    def creer_bilan(self, statut=ProgressionParcours.Statut.TERMINEE):
        version = VersionParcours.objects.create(centre=self.centre_a, numero=1)
        for ordre, code in enumerate(EtapeParcours.Code.values, 1):
            etape = version.etapes.create(
                ordre=ordre, code=code, titre=f"Étape {ordre}", objectif="Préparation"
            )
        objectifs = []
        for ordre in range(1, 4):
            objectif = etape.objectifs.create(
                ordre=ordre,
                code=f"obj-{ordre}",
                titre=f"Objectif {ordre}",
                competence="Rédiger <CV> & lettre",
            )
            objectif.questions_qcm.create(
                ordre=1,
                texte="Question",
                choix=["Oui", "Non"],
                bonne_reponse=1,
                explication="Correction privée",
            )
            objectifs.append(objectif)
        version.publier()
        progression = ProgressionParcours.objects.create(
            stagiaire=self.eleve_a,
            version=version,
            statut=statut,
        )
        reponse = progression.reponses_etapes.create(
            etape=etape,
            demande_aide=True,
            detail_aide="Aide privée",
            reponses={"texte": "Réponse privée"},
        )
        for objectif, notes in zip(objectifs, [[70, 90, 30], [20, 60]]):
            suivi = reponse.progressions_objectifs.create(objectif=objectif, auto_evaluation="seul")
            for note in notes:
                suivi.tentatives_qcm.create(
                    score=note,
                    nombre_questions=10,
                    nombre_bonnes_reponses=note // 10,
                    est_validee=note >= 70,
                    reponses={"1": 1},
                )
        return progression

    def texte_bilan(self, response, extension):
        fichier = BytesIO(b"".join(response.streaming_content))
        if extension == "docx":
            document = Document(fichier)
            paragraphs = [p.text for p in document.paragraphs]
            cells = [cell.text for table in document.tables for row in table.rows for cell in row.cells]
            return "\n".join(paragraphs + cells)
        return "\n".join(p.extract_text() for p in PdfReader(fichier).pages)

    def test_bilan_actif_docx_et_pdf(self):
        self.ajouter_scope()
        self.connecter()
        progression = self.creer_bilan(ProgressionParcours.Statut.EN_COURS)
        for extension in ("docx", "pdf"):
            with self.subTest(extension=extension):
                url = reverse(
                    "staff:exporter_bilan", args=[self.eleve_a.pk, progression.pk, extension]
                )
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                texte = self.texte_bilan(response, extension)
                self.assertIn("En cours", texte)
                self.assertNotIn("Fin le", texte)
                self.assertIn("1 compétence(s) validée(s) par QCM sur 3 évaluée(s).", texte)
                self.assertEqual(texte.count("Validée par QCM"), 1)
                self.assertEqual(texte.count("Seul(e)"), 2)
                self.assertIn("Réponse privée", texte)
                self.assertNotIn("Aide privée", texte)
                self.assertNotIn("Aide demandée", texte)

    def test_bilan_historique_docx_et_pdf(self):
        self.ajouter_scope()
        self.connecter()
        progression = self.creer_bilan()
        version = VersionParcours.objects.create(centre=self.centre_a, numero=2)
        for ordre, code in enumerate(EtapeParcours.Code.values, 1):
            version.etapes.create(
                ordre=ordre, code=code, titre="Nouvelle étape", objectif="Préparation"
            )
        version.publier()
        self.eleve_a.progressions_parcours.create(version=version)
        fiche = self.client.get(reverse("staff:detail_eleve", args=[self.eleve_a.pk]))
        self.assertContains(fiche, "Nouvelle étape")
        self.assertContains(fiche, "Aide privée")
        for extension, mime in [
            ("pdf", "application/pdf"),
            ("docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
        ]:
            with self.subTest(extension=extension):
                url = reverse(
                    "staff:exporter_bilan", args=[self.eleve_a.pk, progression.pk, extension]
                )
                self.assertContains(fiche, url)
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response["Content-Type"], mime)
                self.assertIn("no-store", response["Cache-Control"])
                self.assertEqual(
                    response["Content-Disposition"],
                    f'attachment; filename="livret-parcours-{progression.pk}.{extension}"',
                )
                texte = self.texte_bilan(response, extension)
                for extrait in (
                    "Prénom Martin",
                    "Terminée",
                    "1 compétence(s) validée(s) par QCM sur 3 évaluée(s).",
                    "Rédiger <CV> & lettre",
                    "Seul(e)",
                    "Validée par QCM",
                    "(seuil de 70 %)",
                    "À consolider",
                    "Non validée",
                        ):
                    self.assertIn(extrait, texte)
                for exclu in ("Nouvelle étape", "Aide privée", "30,00 %", "90,00 %", "20,00 %"):
                    self.assertNotIn(exclu, texte)

    def test_acces_bilan_limite_a_la_fiche_et_a_sa_progression(self):
        progression = self.creer_bilan()

        def url(eleve, extension="pdf"):
            return reverse("staff:exporter_bilan", args=[eleve.pk, progression.pk, extension])

        self.assertEqual(self.client.get(url(self.eleve_a)).status_code, 302)
        self.connecter(self.eleve_a)
        self.assertEqual(self.client.get(url(self.eleve_a)).status_code, 403)
        self.ajouter_scope()
        self.connecter()
        self.assertEqual(self.client.get(url(self.eleve_b)).status_code, 403)
        self.assertEqual(self.client.get(url(self.eleve_a, "html")).status_code, 404)
        self.assertEqual(self.client.post(url(self.eleve_a)).status_code, 405)
        self.connecter(
            Utilisateur.objects.create_superuser(
                username="admin_bilan",
                email="admin@example.com",
                password=None,
            )
        )
        self.assertEqual(self.client.get(url(self.eleve_b)).status_code, 404)
        self.assertEqual(self.client.get(url(self.eleve_a, "docx")).status_code, 200)

    def test_detail_eleve_dans_le_scope_est_visible(self):
        self.ajouter_scope()
        self.connecter()
        response = self.client.get(reverse("staff:detail_eleve", args=[self.eleve_a.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["eleve"], self.eleve_a)

    def test_detail_eleve_hors_scope_est_refuse(self):
        self.ajouter_scope()
        self.connecter()
        response = self.client.get(reverse("staff:detail_eleve", args=[self.eleve_b.pk]))
        self.assertEqual(response.status_code, 403)

    def test_detail_eleve_refuse_un_eleve_connecte(self):
        self.connecter(self.eleve_a)
        response = self.client.get(reverse("staff:detail_eleve", args=[self.eleve_a.pk]))
        self.assertEqual(response.status_code, 403)

    def test_detail_eleve_autorise_un_admin(self):
        administrateur = Utilisateur.objects.create_superuser(
            username="admin_detail_staff", email="detail@example.com", password="mot-de-passe"
        )
        self.connecter(administrateur)
        response = self.client.get(reverse("staff:detail_eleve", args=[self.eleve_a.pk]))
        self.assertEqual(response.status_code, 200)

    def test_detail_eleve_superviseur_peut_changer_statut_sans_modifier_ni_supprimer(self):
        self.ajouter_scope()
        entreprise = Entreprise.objects.create(nom="Entreprise visible")
        Prospection.objects.create(eleve=self.eleve_a, entreprise=entreprise, statut=Statut.A_RELANCER)
        self.connecter()
        response = self.client.get(reverse("staff:detail_eleve", args=[self.eleve_a.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Entreprise visible")
        self.assertContains(response, "À relancer")
        self.assertContains(response, "Changer le statut")
        self.assertNotContains(response, ">Modifier</a>")
        self.assertNotContains(response, ">Supprimer</a>")

    def test_redirection_apres_login_superviseur_vers_staff(self):
        self.connecter()
        response = self.client.get(reverse("comptes:redirection_apres_login"))
        self.assertRedirects(response, reverse("staff:dashboard"))

    def test_superviseur_hors_scope_ne_peut_pas_modifier_le_profil_eleve(self):
        self.ajouter_scope()
        self.connecter()
        response = self.client.post(
            reverse("staff:modifier_codes_rome", args=[self.eleve_b.pk]),
            {"codes_rome": "M1805"},
        )
        self.assertEqual(response.status_code, 403)
        self.eleve_b.refresh_from_db()
        self.assertEqual(self.eleve_b.codes_rome, "")

    def test_dashboard_requetes_stables_avec_plusieurs_eleves(self):
        from django.db import connection
        from django.test.utils import CaptureQueriesContext

        self.ajouter_scope()
        self.connecter()
        with CaptureQueriesContext(connection) as avant:
            reponse = self.client.get(reverse("staff:dashboard"))
        self.assertEqual(reponse.status_code, 200)
        for index in range(3):
            self.creer_eleve(f"lot_perf_{index}", "Test", self.centre_a, self.formation_a)
        with CaptureQueriesContext(connection) as apres:
            reponse = self.client.get(reverse("staff:dashboard"))
        self.assertEqual(reponse.status_code, 200)
        self.assertContains(reponse, "lot_perf_0")
        self.assertNotContains(reponse, "bob")
        self.assertLessEqual(len(apres), len(avant) + 2)
