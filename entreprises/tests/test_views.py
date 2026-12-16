"""Tests des vues de prospection élève et de leur isolation."""
from datetime import date

from django.test import TestCase
from django.utils import timezone
from django.urls import reverse

from comptes.models import Centre, Formation, JournalAction, Notification, ScopeSuperviseur, TypeNotification, Utilisateur
from entreprises.forms import ProspectionForm
from entreprises.models import Entreprise, HistoriqueStatut, Prospection, Statut, TypeContrat


class VuesEntreprisesTests(TestCase):
    def setUp(self):
        self.centre, _ = Centre.objects.get_or_create(
            nom="Centre Paris",
            defaults={"departement": "75 - Paris"},
        )
        self.formation, _ = Formation.objects.get_or_create(centre=self.centre, nom="BTS SIO")
        self.autre_centre, _ = Centre.objects.get_or_create(
            nom="Centre vues autre",
            defaults={"departement": "69 - Rhône"},
        )
        self.autre_formation, _ = Formation.objects.get_or_create(
            centre=self.autre_centre,
            nom="BUT vues autre",
        )
        self.eleve = self.creer_eleve("eleve_vues")
        self.autre_eleve = self.creer_eleve("autre_vues", self.autre_centre, self.autre_formation)

    def creer_eleve(self, username, centre=None, formation=None):
        return Utilisateur.objects.create_user(
            username=username,
            password="MotDePasse2026!",
            role=Utilisateur.Role.ELEVE,
            centre=centre or self.centre,
            formation=formation or self.formation,
            is_valide=True,
        )

    def creer_entreprise(self, nom="Entreprise", **kwargs):
        return Entreprise.objects.create(nom=nom, **kwargs)

    def creer_prospection(self, eleve=None, nom="Entreprise", statut=Statut.A_CONTACTER, **kwargs):
        entreprise = self.creer_entreprise(nom)
        return Prospection.objects.create(eleve=eleve or self.eleve, entreprise=entreprise, statut=statut, **kwargs)

    def connecter(self, utilisateur=None):
        self.client.force_login(utilisateur or self.eleve)

    def test_dashboard_sans_authentification_redirige_vers_connexion(self):
        response = self.client.get(reverse("entreprises:dashboard"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("comptes:connexion"), response.url)

    def test_dashboard_eleve_ne_montre_que_ses_prospections(self):
        ma_prospection = self.creer_prospection(nom="ACME")
        autre_prospection = self.creer_prospection(self.autre_eleve, "Beta")
        self.connecter()
        response = self.client.get(reverse("entreprises:dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "ACME")
        self.assertNotContains(response, "Beta")
        self.assertEqual(list(response.context["prospections"]), [ma_prospection])
        self.assertNotIn(autre_prospection, response.context["prospections"])
        response_toutes = self.client.get(reverse("entreprises:prospections_toutes"))
        self.assertEqual(response_toutes.status_code, 200)
        self.assertEqual(list(response_toutes.context["prospections"]), [ma_prospection])

    def test_dashboard_refuse_un_superviseur(self):
        superviseur = Utilisateur.objects.create_user(
            username="superviseur_vues",
            password="MotDePasse2026!",
            role=Utilisateur.Role.SUPERVISEUR,
            centre=self.centre,
            is_staff=True,
            is_valide=True,
        )
        self.connecter(superviseur)
        response = self.client.get(reverse("entreprises:dashboard"))
        self.assertEqual(response.status_code, 403)

    def test_dashboard_refuse_un_administrateur(self):
        administrateur = Utilisateur.objects.create_superuser(
            username="admin_vues", email="admin-vues@example.com", password="MotDePasse2026!"
        )
        self.connecter(administrateur)
        response = self.client.get(reverse("entreprises:dashboard"))
        self.assertEqual(response.status_code, 403)

    def test_dashboard_filtre_par_type_contrat(self):
        self.creer_prospection(nom="Stage", type_contrat=TypeContrat.STAGE)
        self.creer_prospection(nom="Alternance", type_contrat=TypeContrat.ALTERNANCE)
        self.connecter()
        response = self.client.get(reverse("entreprises:dashboard"), {"type_contrat": TypeContrat.STAGE})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["prospections"])[0].type_contrat, TypeContrat.STAGE)
        self.assertEqual(response.context["total_count"], 1)

    def test_dashboard_filtre_par_statut(self):
        self.creer_prospection(nom="À contacter")
        self.creer_prospection(nom="À relancer", statut=Statut.A_RELANCER)
        self.connecter()
        response = self.client.get(reverse("entreprises:dashboard"), {"statut": Statut.A_RELANCER})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_count"], 1)
        self.assertContains(response, "À relancer")
        self.assertNotContains(response, "badge-statut-a_contacter")

    def test_dashboard_page_limitee_a_vingt_cinq_prospections(self):
        for numero in range(26):
            self.creer_prospection(nom=f"Entreprise vues {numero:02d}")
        self.connecter()
        response = self.client.get(reverse("entreprises:dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["prospections"]), 25)
        self.assertEqual(response.context["page_obj"].paginator.per_page, 25)

    def test_dashboard_pagination_conserve_les_filtres(self):
        for numero in range(26):
            self.creer_prospection(nom=f"Entreprise vues {numero:02d}")
        self.connecter()
        response = self.client.get(reverse("entreprises:dashboard"), {"q": "Entreprise", "statut": "tous"})
        self.assertEqual(response.status_code, 200)
        self.assertIn("q=Entreprise", response.context["pagination_query"])
        self.assertIn("statut=tous", response.context["pagination_query"])

    def test_formulaire_type_contrat_obligatoire(self):
        entreprise = self.creer_entreprise("Form obligatoire")
        form = ProspectionForm(data={
            "entreprise_id": entreprise.pk, "entreprise_nom": entreprise.nom,
            "statut": Statut.A_CONTACTER,
        })
        self.assertFalse(form.is_valid())
        self.assertIsNone(ProspectionForm().fields["type_contrat"].initial)
        self.assertIn("type_contrat", form.errors)

    def test_get_creation_affiche_le_formulaire(self):
        self.connecter()
        response = self.client.get(reverse("entreprises:create"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("form", response.context)
        self.assertIn("entreprise_form", response.context)

    def test_post_creation_depuis_une_entreprise_existante_cree_historique(self):
        entreprise = self.creer_entreprise("ACME Corp", ville="Paris")
        self.connecter()
        response = self.client.post(
            reverse("entreprises:create"),
            {"entreprise_id": entreprise.pk, "entreprise_nom": entreprise.nom, "statut": Statut.A_CONTACTER, "type_contrat": TypeContrat.STAGE},
        )
        prospection = Prospection.objects.get(eleve=self.eleve, entreprise=entreprise)
        self.assertRedirects(response, reverse("entreprises:detail", args=[prospection.pk]))
        historique = prospection.historique.get()
        self.assertEqual(historique.ancien_statut, "")
        self.assertEqual(historique.nouveau_statut, Statut.A_CONTACTER)
        self.assertEqual(historique.auteur, self.eleve)
        self.assertEqual(Entreprise.objects.filter(nom="ACME Corp").count(), 1)

    def test_post_creation_cree_un_nouveau_referentiel_et_une_prospection(self):
        self.connecter()
        response = self.client.post(
            reverse("entreprises:create"),
            {
                "entreprise_nom": "Nouvelle société",
                "nom": "Nouvelle société",
                "secteur": "Conseil",
                "ville": "Paris",
                "statut": Statut.A_CONTACTER,
                "type_contrat": TypeContrat.ALTERNANCE,
            },
        )
        entreprise = Entreprise.objects.get(nom="Nouvelle société")
        prospection = Prospection.objects.get(eleve=self.eleve, entreprise=entreprise)
        self.assertRedirects(response, reverse("entreprises:detail", args=[prospection.pk]))

    def test_ajout_prospection_eleve_ne_notifie_pas_les_superviseurs(self):
        superviseur = Utilisateur.objects.create_user(
            username="sup_notif_creation", password="p", role=Utilisateur.Role.SUPERVISEUR,
            centre=self.centre, is_valide=True,
        )
        ScopeSuperviseur.objects.create(superviseur=superviseur, centre=self.centre, is_active=True)
        self.connecter()
        self.client.post(reverse("entreprises:create"), {
            "entreprise_nom": "Prospection notif élève", "nom": "Prospection notif élève",
            "statut": Statut.A_CONTACTER, "type_contrat": TypeContrat.ALTERNANCE,
        })
        self.assertFalse(Notification.objects.filter(
            destinataire=superviseur, type=TypeNotification.AJOUT_PROSPECTION,
        ).exists())

    def test_post_creation_sans_entreprise_est_refuse(self):
        self.connecter()
        response = self.client.post(reverse("entreprises:create"), {"statut": Statut.A_CONTACTER, "type_contrat": TypeContrat.ALTERNANCE})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors)
        self.assertFalse(Prospection.objects.filter(eleve=self.eleve).exists())

    def test_post_creation_doublon_de_prospection_est_refuse(self):
        prospection = self.creer_prospection(nom="ACME Corp")
        self.connecter()
        response = self.client.post(
            reverse("entreprises:create"),
            {
                "entreprise_id": prospection.entreprise_id,
                "entreprise_nom": prospection.entreprise.nom,
                "statut": Statut.A_CONTACTER,
                "type_contrat": TypeContrat.ALTERNANCE,
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            response.url,
            reverse("entreprises:detail", args=[prospection.pk]),
        )
        self.assertEqual(
            Prospection.objects.filter(
                eleve=self.eleve,
                entreprise=prospection.entreprise,
            ).count(),
            1,
        )

    def test_detail_est_visible_par_le_proprietaire(self):
        prospection = self.creer_prospection()
        self.connecter()
        response = self.client.get(reverse("entreprises:detail", args=[prospection.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["prospection"], prospection)

    def test_detail_hors_propriete_retourne_404(self):
        prospection = self.creer_prospection(self.autre_eleve, "Privée")
        self.connecter()
        response = self.client.get(reverse("entreprises:detail", args=[prospection.pk]))
        self.assertEqual(response.status_code, 404)

    def test_get_modification_affiche_les_donnees_de_la_prospection(self):
        prospection = self.creer_prospection()
        self.connecter()
        response = self.client.get(reverse("entreprises:update", args=[prospection.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["prospection"], prospection)

    def test_post_modification_met_a_jour_la_prospection(self):
        prospection = self.creer_prospection()
        self.connecter()
        response = self.client.post(
            reverse("entreprises:update", args=[prospection.pk]),
            {"statut": Statut.A_CONTACTER, "type_contrat": TypeContrat.STAGE, "notes": "Rappeler lundi", "source": "Salon", "entreprise_nom": prospection.entreprise.nom},
        )
        prospection.refresh_from_db()
        self.assertEqual(prospection.notes, "Rappeler lundi")
        self.assertEqual(prospection.source, "Salon")
        self.assertRedirects(response, reverse("entreprises:detail", args=[prospection.pk]))

    def test_post_suppression_efface_la_prospection_et_son_historique_mais_conserve_entreprise(self):
        prospection = self.creer_prospection()
        entreprise = prospection.entreprise
        HistoriqueStatut.objects.create(prospection=prospection, nouveau_statut=Statut.A_CONTACTER, auteur=self.eleve)
        self.connecter()
        response = self.client.post(reverse("entreprises:delete", args=[prospection.pk]))
        self.assertRedirects(response, reverse("entreprises:dashboard"))
        self.assertFalse(Prospection.objects.filter(pk=prospection.pk).exists())
        self.assertFalse(HistoriqueStatut.objects.filter(prospection_id=prospection.pk).exists())
        self.assertTrue(Entreprise.objects.filter(pk=entreprise.pk).exists())

    def test_post_changement_statut_journalise_la_prospection(self):
        prospection = self.creer_prospection()
        self.connecter()
        response = self.client.post(
            reverse("entreprises:changer_statut", args=[prospection.pk]),
            {"nouveau_statut": Statut.A_RELANCER, "date_associee": "2026-11-15", "commentaire": "Rappeler."},
        )
        prospection.refresh_from_db()
        self.assertRedirects(response, reverse("entreprises:detail", args=[prospection.pk]))
        self.assertEqual(prospection.statut, Statut.A_RELANCER)
        self.assertEqual(prospection.date_relance, date(2026, 11, 15))
        historique = prospection.historique.get()
        self.assertEqual(historique.ancien_statut, Statut.A_CONTACTER)
        self.assertEqual(historique.nouveau_statut, Statut.A_RELANCER)
        self.assertEqual(historique.date_associee, date(2026, 11, 15))
        journal = JournalAction.objects.get(action=JournalAction.Action.CHANGEMENT_STATUT)
        self.assertEqual(journal.details["prospection_id"], prospection.pk)
        self.assertEqual(journal.cible_type, "entreprises.Prospection")
        self.assertEqual(journal.cible_id, str(prospection.pk))

    def test_changement_statut_par_eleve_ne_notifie_pas_les_superviseurs(self):
        superviseur = Utilisateur.objects.create_user(
            username="sup_statut_vue", password="p", role=Utilisateur.Role.SUPERVISEUR,
            centre=self.centre, is_valide=True,
        )
        ScopeSuperviseur.objects.create(superviseur=superviseur, centre=self.centre)
        prospection = self.creer_prospection(nom="Notif superviseur")
        self.connecter()
        response = self.client.post(
            reverse("entreprises:changer_statut", args=[prospection.pk]),
            {"nouveau_statut": Statut.A_RELANCER, "date_associee": "2026-11-15"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Notification.objects.exists())

    def test_changement_statut_par_eleve_ne_notifie_pas_eleve_lui_meme(self):
        superviseur = Utilisateur.objects.create_user(
            username="sup_statut_self", password="p", role=Utilisateur.Role.SUPERVISEUR,
            centre=self.centre, is_valide=True,
        )
        ScopeSuperviseur.objects.create(superviseur=superviseur, centre=self.centre)
        prospection = self.creer_prospection(nom="Sans notification auteur")
        self.connecter()
        response = self.client.post(
            reverse("entreprises:changer_statut", args=[prospection.pk]),
            {"nouveau_statut": Statut.A_RELANCER, "date_associee": "2026-11-15"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Notification.objects.filter(
            destinataire=self.eleve, type=TypeNotification.STATUT_CHANGE,
        ).exists())

    def test_changement_a_relancer_sans_date_est_rejete(self):
        prospection = self.creer_prospection()
        self.connecter()
        response = self.client.post(
            reverse("entreprises:changer_statut", args=[prospection.pk]),
            {"nouveau_statut": Statut.A_RELANCER},
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("date_associee", response.context["form"].errors)
        prospection.refresh_from_db()
        self.assertEqual(prospection.statut, Statut.A_CONTACTER)
        self.assertFalse(prospection.historique.exists())

    def test_changement_entretien_enregistre_une_date_avec_fuseau(self):
        prospection = self.creer_prospection()
        self.connecter()
        self.client.post(
            reverse("entreprises:changer_statut", args=[prospection.pk]),
            {"nouveau_statut": Statut.ENTRETIEN_PROGRAMME, "date_associee": "2026-11-20"},
        )
        prospection.refresh_from_db()
        self.assertIsNotNone(prospection.date_entretien)
        self.assertTrue(timezone.is_aware(prospection.date_entretien))
        self.assertEqual(timezone.localtime(prospection.date_entretien).date(), date(2026, 11, 20))

    def test_detail_entreprise_ne_revele_pas_les_notes_dune_autre_prospection(self):
        entreprise = self.creer_entreprise("Entreprise partagée")
        Prospection.objects.create(eleve=self.eleve, entreprise=entreprise, notes="Mon secret")
        Prospection.objects.create(eleve=self.autre_eleve, entreprise=entreprise, notes="Secret tiers")
        self.connecter()
        response = self.client.get(reverse("entreprises:detail", args=[Prospection.objects.get(eleve=self.eleve).pk]))
        self.assertContains(response, "Mon secret")
        self.assertNotContains(response, "Secret tiers")

    def test_redirection_apres_login_eleve_valide_vers_dashboard(self):
        self.connecter()
        response = self.client.get(reverse("comptes:redirection_apres_login"))
        self.assertRedirects(response, reverse("entreprises:dashboard"))

    def test_eleve_hors_propriete_ne_peut_pas_modifier_ni_supprimer(self):
        prospection = self.creer_prospection(
            self.autre_eleve, "Prospection privée", notes="NE_PAS_DIVULGUER",
        )
        self.connecter(self.eleve)

        detail = self.client.get(reverse("entreprises:detail", args=[prospection.pk]))
        modification = self.client.post(
            reverse("entreprises:update", args=[prospection.pk]),
            {"notes": "modification interdite", "statut": Statut.REFUS},
        )
        suppression = self.client.post(reverse("entreprises:delete", args=[prospection.pk]))

        self.assertEqual(detail.status_code, 404)
        self.assertNotContains(detail, "NE_PAS_DIVULGUER", status_code=404)
        self.assertEqual(modification.status_code, 403)
        self.assertEqual(suppression.status_code, 403)
        prospection.refresh_from_db()
        self.assertEqual(prospection.notes, "NE_PAS_DIVULGUER")
        self.assertTrue(Prospection.objects.filter(pk=prospection.pk).exists())

    def test_commentaires_refusent_les_prospections_hors_scope_et_auteur_tiers(self):
        from entreprises.models import Commentaire

        prospection = self.creer_prospection(
            self.autre_eleve, "Prospection commentaire privée",
        )
        commentaire = Commentaire.objects.create(
            auteur=self.autre_eleve,
            prospection=prospection,
            contenu="Commentaire confidentiel",
        )
        self.connecter(self.eleve)

        ajout = self.client.post(
            reverse("entreprises:commentaire_ajouter", args=[prospection.pk]),
            {"contenu": "Tentative hors propriétaire"},
        )
        suppression = self.client.post(
            reverse("entreprises:commentaire_supprimer", args=[commentaire.pk])
        )

        self.assertEqual(ajout.status_code, 403)
        self.assertEqual(suppression.status_code, 403)
        self.assertTrue(Prospection.objects.filter(pk=prospection.pk).exists())
        self.assertTrue(Commentaire.objects.filter(pk=commentaire.pk).exists())
        self.assertFalse(Commentaire.objects.filter(
            contenu="Tentative hors propriétaire",
        ).exists())

    def test_superviseur_dans_le_scope_peut_commenter_et_admin_peut_supprimer(self):
        from entreprises.models import Commentaire

        superviseur = Utilisateur.objects.create_user(
            username="superviseur_commentaire_scope", password="p",
            role=Utilisateur.Role.SUPERVISEUR, centre=self.centre, is_valide=True,
        )
        ScopeSuperviseur.objects.create(
            superviseur=superviseur, centre=self.centre, is_active=True,
        )
        prospection = self.creer_prospection(self.eleve, "Entreprise commentaire scope")
        self.connecter(superviseur)
        ajout = self.client.post(
            reverse("entreprises:commentaire_ajouter", args=[prospection.pk]),
            {"contenu": "Commentaire du superviseur autorisé"},
        )
        self.assertEqual(ajout.status_code, 302)
        commentaire = Commentaire.objects.get(prospection=prospection)

        admin = Utilisateur.objects.create_superuser(
            username="admin_commentaire_scope",
            email="admin-commentaire@example.test", password="p",
        )
        self.connecter(admin)
        suppression = self.client.post(
            reverse("entreprises:commentaire_supprimer", args=[commentaire.pk])
        )
        self.assertEqual(suppression.status_code, 302)
        self.assertFalse(Commentaire.objects.filter(pk=commentaire.pk).exists())

    def test_superviseur_dans_le_scope_ne_modifie_pas_prospection_via_route_eleve(self):
        superviseur = Utilisateur.objects.create_user(
            username="superviseur_update_scope", password="p",
            role=Utilisateur.Role.SUPERVISEUR, centre=self.centre, is_valide=True,
        )
        ScopeSuperviseur.objects.create(
            superviseur=superviseur, centre=self.centre, is_active=True,
        )
        prospection = self.creer_prospection(self.eleve, "Prospection supervisée", notes="Initial")
        self.connecter(superviseur)

        response = self.client.post(
            reverse("entreprises:update", args=[prospection.pk]),
            {"notes": "Modification interdite", "statut": Statut.REFUS},
        )

        self.assertEqual(response.status_code, 403)
        prospection.refresh_from_db()
        self.assertEqual(prospection.notes, "Initial")
        self.assertEqual(prospection.statut, Statut.A_CONTACTER)
