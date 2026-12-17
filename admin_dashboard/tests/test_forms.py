from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase

from admin_dashboard.forms import (
    AdminEleveCentreForm,
    AdminEleveFormationForm,
    ImportElevesCSVForm,
    MotDePasseSuperviseurForm,
    ScopeCreateForm,
    SuperviseurCreateForm,
)
from comptes.models import Centre, Formation, ScopeSuperviseur, Utilisateur


class AdminFormsBranchesTests(TestCase):
    def setUp(self):
        self.centre = Centre.objects.create(nom="Centre formulaires A", departement="75")
        self.autre = Centre.objects.create(nom="Centre formulaires B", departement="78")
        self.formation = Formation.objects.create(centre=self.centre, nom="Formation A")
        self.autre_formation = Formation.objects.create(centre=self.autre, nom="Formation B")
        self.superviseur = Utilisateur.objects.create_user(
            username="super-form-test", role=Utilisateur.Role.SUPERVISEUR, centre=self.centre,
        )
        self.eleve = Utilisateur.objects.create_user(
            username="eleve-form-test", role=Utilisateur.Role.ELEVE,
            centre=self.centre, formation=self.formation,
        )

    def test_identifiant_existant_refuse(self):
        form = SuperviseurCreateForm(data={
            "username": self.superviseur.username, "email": "test@example.test",
            "password": "test-password", "centre": self.centre.pk,
        })
        self.assertFalse(form.is_valid())
        self.assertIn("username", form.errors)

    def test_creation_scope_exclut_les_centres_deja_lies(self):
        ScopeSuperviseur.objects.create(superviseur=self.superviseur, centre=self.centre, is_active=False)
        form = ScopeCreateForm(data={"centre": self.centre.pk}, superviseur=self.superviseur)
        self.assertFalse(form.is_valid())
        self.assertIn("centre", form.errors)
        self.assertTrue(ScopeCreateForm(data={"centre": self.autre.pk}, superviseur=self.superviseur).is_valid())

    def test_formation_doit_correspondre_avec_le_centre(self):
        form = AdminEleveCentreForm(
            data={"centre": self.centre.pk, "formation": self.autre_formation.pk}, instance=self.eleve,
        )
        self.assertFalse(form.is_valid())
        self.assertIn("formation", form.errors)
        form = AdminEleveFormationForm(data={"formation": self.autre_formation.pk}, instance=self.eleve)
        self.assertFalse(form.is_valid())
        self.assertIn("formation", form.errors)
        self.assertTrue(AdminEleveFormationForm(
            data={"formation": self.formation.pk}, instance=self.eleve,
        ).is_valid())

    def test_mots_de_passe_incompatibles_ou_refuses(self):
        form = MotDePasseSuperviseurForm(
            data={"nouveau_mot_de_passe": "premier", "confirmation": "second"}, user=self.superviseur,
        )
        self.assertFalse(form.is_valid())
        self.assertIn("confirmation", form.errors)
        with patch("admin_dashboard.forms.validate_password", side_effect=ValidationError("Mot de passe refusé.")):
            form = MotDePasseSuperviseurForm(
                data={"nouveau_mot_de_passe": "identique", "confirmation": "identique"}, user=self.superviseur,
            )
            self.assertFalse(form.is_valid())
            self.assertIn("nouveau_mot_de_passe", form.errors)

    def test_import_verifie_extension_et_signature(self):
        for nom, contenu in (("test.txt", b"a,b"), ("test.csv", b"%PDF-1.7")):
            with self.subTest(nom=nom):
                form = ImportElevesCSVForm(files={"fichier": SimpleUploadedFile(nom, contenu)})
                self.assertFalse(form.is_valid())
                self.assertIn("fichier", form.errors)
        form = ImportElevesCSVForm(files={"fichier": SimpleUploadedFile("test.CSV", b"a,b\n1,2")})
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data["fichier"].read(), b"a,b\n1,2")
