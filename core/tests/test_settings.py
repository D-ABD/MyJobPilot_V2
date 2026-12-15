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


    def _lire_reglages_securite(self, variables=None, mode_test=False):
        env = os.environ.copy()
        env.update({
            "DJANGO_SETTINGS_MODULE": "myjobpilot.settings",
            "SECRET_KEY": "test-only-secret-key-not-used-outside-tests-123456789",
            "DEBUG": "False",
            "DATABASE_URL": "sqlite:///:memory:",
            "ALLOWED_HOSTS": "v2.example.test,admin.example.test",
            "CSRF_TRUSTED_ORIGINS": "https://v2.example.test,https://admin.example.test",
            "TRUST_PROXY_SSL_HEADER": "False",
            "SECURE_HSTS_SECONDS": "31536000",
            "SECURE_HSTS_INCLUDE_SUBDOMAINS": "False",
            "SECURE_HSTS_PRELOAD": "False",
            "LOG_FILE": "",
            "LOG_MAX_BYTES": "5242880",
            "LOG_BACKUP_COUNT": "3",
        })
        env.update(variables or {})
        script = """
import json
import sys
from pathlib import Path
from unittest.mock import patch

if sys.argv[1] == "test":
    sys.argv.append("test")

# L'import des réglages ne doit pas créer de répertoire.
with patch.object(Path, "mkdir", side_effect=AssertionError("mkdir interdit")):
    from django.conf import settings
    values = {name: getattr(settings, name) for name in (
        "DEBUG", "TESTING", "SESSION_COOKIE_HTTPONLY", "SESSION_COOKIE_SAMESITE",
        "CSRF_COOKIE_SAMESITE", "SESSION_COOKIE_SECURE", "CSRF_COOKIE_SECURE",
        "SECURE_SSL_REDIRECT", "SECURE_HSTS_SECONDS", "SECURE_HSTS_INCLUDE_SUBDOMAINS",
        "SECURE_HSTS_PRELOAD", "SECURE_PROXY_SSL_HEADER", "ALLOWED_HOSTS",
        "CSRF_TRUSTED_ORIGINS", "LOGGING",
    )}

from django.test import RequestFactory
values["proxy_secure"] = RequestFactory().get("/", HTTP_X_FORWARDED_PROTO="https").is_secure()
print(json.dumps(values))
"""
        result = subprocess.run(
            [sys.executable, "-c", script, "test" if mode_test else "production"],
            cwd=Path(__file__).resolve().parents[2],
            env=env, check=True, capture_output=True, text=True, timeout=10,
        )
        return json.loads(result.stdout.strip().splitlines()[-1])

    def test_production_cookies_https_et_origines(self):
        actual = self._lire_reglages_securite({"TRUST_PROXY_SSL_HEADER": "True"})

        self.assertIs(actual["DEBUG"], False)
        self.assertIs(actual["TESTING"], False)
        self.assertIs(actual["SESSION_COOKIE_HTTPONLY"], True)
        self.assertEqual(actual["SESSION_COOKIE_SAMESITE"], "Lax")
        self.assertEqual(actual["CSRF_COOKIE_SAMESITE"], "Lax")
        self.assertIs(actual["SESSION_COOKIE_SECURE"], True)
        self.assertIs(actual["CSRF_COOKIE_SECURE"], True)
        self.assertIs(actual["SECURE_SSL_REDIRECT"], True)
        self.assertEqual(actual["SECURE_PROXY_SSL_HEADER"], ["HTTP_X_FORWARDED_PROTO", "https"])
        self.assertIs(actual["proxy_secure"], True)
        self.assertEqual(actual["ALLOWED_HOSTS"], ["v2.example.test", "admin.example.test"])
        self.assertEqual(actual["CSRF_TRUSTED_ORIGINS"], [
            "https://v2.example.test", "https://admin.example.test",
        ])

    def test_hsts_et_proxy_conditionnels(self):
        default = self._lire_reglages_securite()
        self.assertEqual(default["SECURE_HSTS_SECONDS"], 31536000)
        self.assertIs(default["SECURE_HSTS_INCLUDE_SUBDOMAINS"], False)
        self.assertIs(default["SECURE_HSTS_PRELOAD"], False)
        self.assertIs(default["proxy_secure"], False)

        enabled = self._lire_reglages_securite({
            "SECURE_HSTS_INCLUDE_SUBDOMAINS": "True",
            "SECURE_HSTS_PRELOAD": "True",
        })
        self.assertIs(enabled["SECURE_HSTS_INCLUDE_SUBDOMAINS"], True)
        self.assertIs(enabled["SECURE_HSTS_PRELOAD"], True)

    def test_mode_test_conserve_http(self):
        actual = self._lire_reglages_securite(mode_test=True)
        self.assertIs(actual["TESTING"], True)
        self.assertIs(actual["SECURE_SSL_REDIRECT"], False)
        self.assertIs(actual["SESSION_COOKIE_SECURE"], False)
        self.assertIs(actual["CSRF_COOKIE_SECURE"], False)
        self.assertEqual(actual["SECURE_HSTS_SECONDS"], 0)

    def test_journalisation_console_sans_repertoire_et_fichier_optionnel(self):
        default = self._lire_reglages_securite()["LOGGING"]
        self.assertEqual(set(default["handlers"]), {"console"})
        self.assertEqual(default["loggers"]["comptes"]["handlers"], ["console"])

        configured = self._lire_reglages_securite({
            "LOG_FILE": "/var/log/myjobpilot/app.log",
            "LOG_MAX_BYTES": "1048576",
            "LOG_BACKUP_COUNT": "4",
        })["LOGGING"]
        handler = configured["handlers"]["file"]
        self.assertEqual(handler["filename"], "/var/log/myjobpilot/app.log")
        self.assertEqual(handler["maxBytes"], 1048576)
        self.assertEqual(handler["backupCount"], 4)
        self.assertIn("file", configured["loggers"]["comptes"]["handlers"])
