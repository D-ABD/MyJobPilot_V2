"""Tests des réglages spécifiques à l'exécution de la suite Django."""
import json
import os
import subprocess
import sys
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase


class SettingsTests(SimpleTestCase):
    def test_testing_flag_active_pendant_les_tests(self):
        self.assertIs(settings.TESTING, True)

    def test_secure_ssl_redirect_desactive_pendant_les_tests(self):
        self.assertIs(settings.SECURE_SSL_REDIRECT, False)

    def _charger_reglages_email_isoles(self, variables):
        env = os.environ.copy()
        for key in (
            "SECRET_KEY",
            "DEBUG",
            "DATABASE_URL",
            "ALLOWED_HOSTS",
            "SITE_URL",
            "DEFAULT_FROM_EMAIL",
            "SUPPORT_EMAIL",
            "ADMINS",
            "DJANGO_SETTINGS_MODULE",
        ):
            env.pop(key, None)
        env.update({
            "SECRET_KEY": "test-only-secret-key-not-used-outside-tests-123456789",
            "DEBUG": "False",
            "DATABASE_URL": "sqlite:///:memory:",
            "ALLOWED_HOSTS": "localhost,127.0.0.1",
            "SITE_URL": "",
            "DEFAULT_FROM_EMAIL": "",
            "SUPPORT_EMAIL": "",
            "ADMINS": "",
            "DJANGO_SETTINGS_MODULE": "myjobpilot.settings",
        })
        env.update(variables)
        script = (
            "import json; from django.conf import settings; "
            "print(json.dumps({"
            "'SITE_URL': settings.SITE_URL, "
            "'DEFAULT_FROM_EMAIL': settings.DEFAULT_FROM_EMAIL, "
            "'SUPPORT_EMAIL': settings.SUPPORT_EMAIL, "
            "'ADMINS': settings.ADMINS"
            "}))"
        )
        result = subprocess.run(
            [sys.executable, "-c", script],
            cwd=Path(__file__).resolve().parents[2],
            env=env,
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        return json.loads(result.stdout.strip().splitlines()[-1])

    def test_reglages_email_utilisent_les_variables_environnement(self):
        actual = self._charger_reglages_email_isoles({
            "SITE_URL": "https://v2.example.test/",
            "DEFAULT_FROM_EMAIL": "no-reply@v2.example.test",
            "SUPPORT_EMAIL": "support@v2.example.test",
            "ADMINS": "Responsable:admin@v2.example.test, Sécurité:securite@v2.example.test",
        })

        self.assertEqual(actual["SITE_URL"], "https://v2.example.test")
        self.assertEqual(actual["DEFAULT_FROM_EMAIL"], "no-reply@v2.example.test")
        self.assertEqual(actual["SUPPORT_EMAIL"], "support@v2.example.test")
        self.assertEqual(
            actual["ADMINS"],
            [
                ["Responsable", "admin@v2.example.test"],
                ["Sécurité", "securite@v2.example.test"],
            ],
        )

    def test_reglages_email_utilisent_des_defauts_surs_sans_variables(self):
        actual = self._charger_reglages_email_isoles({})

        self.assertEqual(actual["SITE_URL"], "http://localhost:8000")
        self.assertEqual(actual["DEFAULT_FROM_EMAIL"], "noreply@example.com")
        self.assertEqual(actual["SUPPORT_EMAIL"], "support@example.com")
        self.assertEqual(actual["ADMINS"], [])
