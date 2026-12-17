import os
from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase

from comptes.models import Centre, Formation, Utilisateur


class CreerDemoTests(TestCase):
    def setUp(self):
        centre, _ = Centre.objects.get_or_create(
            nom="Centre Paris", defaults={"departement": "75 - Paris"},
        )
        Formation.objects.get_or_create(centre=centre, nom="BTS SIO")

    def test_creation_et_reexecution_avec_mot_de_passe_env(self):
        output = StringIO()
        with patch.dict(os.environ, {"DEMO_PASSWORD": "demo-test-password"}):
            call_command("creer_demo", stdout=output)
        self.assertNotIn("demo-test-password", output.getvalue())
        users = Utilisateur.objects.filter(
            username__in=["admin_demo", "superviseur_demo", "eleve_demo", "eleve_attente_demo"],
        )
        self.assertEqual(users.count(), 4)
        self.assertTrue(users.get(username="admin_demo").is_superuser)
        self.assertFalse(users.get(username="eleve_attente_demo").is_valide)
        self.assertEqual(users.get(username="eleve_demo").formation.nom, "BTS SIO")
        self.assertTrue(users.get(username="eleve_demo").check_password("demo-test-password"))
        with patch.dict(os.environ, {"DEMO_PASSWORD": ""}), patch(
            "comptes.management.commands.creer_demo.getpass.getpass",
        ) as prompt:
            call_command("creer_demo", stdout=StringIO())
        prompt.assert_not_called()
        self.assertTrue(users.get(username="eleve_demo").check_password("demo-test-password"))

    def test_sans_mot_de_passe_non_interactif(self):
        with patch.dict(os.environ, {"DEMO_PASSWORD": ""}), patch(
            "comptes.management.commands.creer_demo.sys.stdin.isatty", return_value=False,
        ):
            with self.assertRaises(CommandError):
                call_command("creer_demo", stdout=StringIO())
        self.assertFalse(Utilisateur.objects.filter(username="admin_demo").exists())

    def test_saisie_interactive_invalide(self):
        for saisies in (("", ""), ("premier", "second")):
            with self.subTest(saisies=saisies), patch.dict(os.environ, {"DEMO_PASSWORD": ""}), patch(
                "comptes.management.commands.creer_demo.sys.stdin.isatty", return_value=True,
            ), patch("comptes.management.commands.creer_demo.getpass.getpass", side_effect=saisies):
                with self.assertRaises(CommandError):
                    call_command("creer_demo", stdout=StringIO())
            self.assertFalse(Utilisateur.objects.filter(username="admin_demo").exists())

    def test_saisie_interactive_valide(self):
        with patch.dict(os.environ, {"DEMO_PASSWORD": ""}), patch(
            "comptes.management.commands.creer_demo.sys.stdin.isatty", return_value=True,
        ), patch("comptes.management.commands.creer_demo.getpass.getpass", return_value="demo-test-password"):
            call_command("creer_demo", stdout=StringIO())
        self.assertTrue(Utilisateur.objects.get(username="eleve_demo").check_password("demo-test-password"))
