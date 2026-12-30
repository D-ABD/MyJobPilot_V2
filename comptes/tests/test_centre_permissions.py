from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase

from comptes.centre_permissions import centres_administrables, peut_administrer_centre
from comptes.models import AdministrationCentre, Centre, Formation, Utilisateur


class PermissionsAdministrationCentreTests(TestCase):
    def setUp(self):
        self.centre_a = Centre.objects.create(nom="CFA Alpha", departement="75")
        self.centre_b = Centre.objects.create(nom="CFA Beta", departement="69")
        self.superviseur = Utilisateur.objects.create_user(
            username="referent_alpha",
            password="test",
            role=Utilisateur.Role.SUPERVISEUR,
            centre=self.centre_a,
            is_valide=True,
            is_active=True,
        )
        self.admin_global = Utilisateur.objects.create_user(
            username="admin_global",
            password="test",
            role=Utilisateur.Role.ADMIN,
            is_active=True,
        )
        self.eleve = Utilisateur.objects.create_user(
            username="eleve_alpha",
            password="test",
            role=Utilisateur.Role.ELEVE,
            centre=self.centre_a,
            formation=Formation.objects.create(centre=self.centre_a, nom="Formation Alpha"),
            is_valide=True,
            is_active=True,
        )
        self.autorisation = AdministrationCentre.objects.create(
            administrateur=self.superviseur,
            centre=self.centre_a,
        )

    def test_superviseur_autorise_uniquement_sur_son_centre_affecte(self):
        self.assertTrue(peut_administrer_centre(self.superviseur, self.centre_a))
        self.assertFalse(peut_administrer_centre(self.superviseur, self.centre_b))

    def test_centres_administrables_limite_le_queryset_aux_affectations_actives(self):
        self.assertEqual(list(centres_administrables(self.superviseur)), [self.centre_a])
        AdministrationCentre.objects.create(
            administrateur=self.superviseur,
            centre=self.centre_b,
            is_active=False,
        )
        self.assertEqual(list(centres_administrables(self.superviseur)), [self.centre_a])

    def test_desactivation_retire_immediatement_l_acces(self):
        self.autorisation.is_active = False
        self.autorisation.save(update_fields=["is_active"])
        self.assertFalse(peut_administrer_centre(self.superviseur, self.centre_a))

    def test_administrateur_global_conserve_l_acces_global(self):
        self.assertTrue(peut_administrer_centre(self.admin_global, self.centre_a))
        self.assertTrue(peut_administrer_centre(self.admin_global, self.centre_b))
        self.assertEqual(
            set(centres_administrables(self.admin_global)),
            {self.centre_a, self.centre_b},
        )

    def test_eleve_ne_peut_pas_administrer_un_centre(self):
        self.assertFalse(peut_administrer_centre(self.eleve, self.centre_a))
        self.assertFalse(peut_administrer_centre(self.eleve, self.centre_b))

    def test_utilisateur_anonyme_ne_peut_pas_administrer(self):
        self.assertFalse(peut_administrer_centre(AnonymousUser(), self.centre_a))
        self.assertFalse(peut_administrer_centre(None, self.centre_a))

    def test_compte_superviseur_inactif_ou_non_valide_ne_peut_pas_administrer(self):
        self.superviseur.is_active = False
        self.superviseur.save(update_fields=["is_active"])
        self.assertFalse(peut_administrer_centre(self.superviseur, self.centre_a))
        self.superviseur.is_active = True
        self.superviseur.is_valide = False
        self.superviseur.save(update_fields=["is_active", "is_valide"])
        self.assertFalse(peut_administrer_centre(self.superviseur, self.centre_a))

    def test_seul_un_compte_superviseur_peut_recevoir_une_affectation(self):
        affectation = AdministrationCentre(administrateur=self.eleve, centre=self.centre_a)
        with self.assertRaises(ValidationError):
            affectation.full_clean()

    def test_affectation_est_unique_par_utilisateur_et_centre(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                AdministrationCentre.objects.create(
                    administrateur=self.superviseur,
                    centre=self.centre_a,
                )
