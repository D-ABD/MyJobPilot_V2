import logging
import os
import stat
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from django.test import RequestFactory, SimpleTestCase

from comptes.emails import _envoyer
from comptes.middleware import ValidationCompteMiddleware
from myjobpilot.logging_utils import PrivateRotatingFileHandler, SafeRequestFilter, safe_request_path


class JournalisationTests(SimpleTestCase):
    def test_chemin_sans_parametres_ni_controles(self):
        self.assertEqual(safe_request_path(SimpleNamespace(path="/test/" + chr(10) + "?token=secret")), "/test/?")
        self.assertEqual(len(safe_request_path(SimpleNamespace(path="/" * 1000))), 512)

    def test_erreur_middleware_sans_exception_ni_donnees_de_requete(self):
        request = RequestFactory().post("/exemple/?token=secret", {"password": "secret"})
        request.user = SimpleNamespace(is_authenticated=True, pk=42)
        middleware = ValidationCompteMiddleware(lambda req: None)
        with self.assertLogs("comptes", level="ERROR") as logs:
            middleware.process_exception(request, ValueError("secret"))
        self.assertIn("/exemple/", logs.output[0])
        self.assertIn("42", logs.output[0])
        self.assertNotIn("secret", logs.output[0])
        self.assertIsNone(logs.records[0].exc_info)

    def test_filtre_django_retire_exception_et_requete(self):
        request = RequestFactory().get("/exemple/?token=secret")
        try:
            raise ValueError("secret")
        except ValueError:
            import sys
            record = logging.LogRecord("django.request", logging.ERROR, "", 1, "secret", (), sys.exc_info())
        record.request = request
        record.status_code = 500
        self.assertTrue(SafeRequestFilter().filter(record))
        self.assertIn("/exemple/", record.getMessage())
        self.assertNotIn("secret", record.getMessage())
        self.assertIsNone(record.exc_info)
        self.assertIsNone(record.request)

    def test_email_ne_journalise_pas_le_destinataire(self):
        user = SimpleNamespace(email="private@example.test")
        with patch("comptes.emails.render_to_string", return_value="<p>Test</p>"), patch(
            "comptes.emails.send_mail", return_value=1,
        ), self.assertLogs("comptes", level="INFO") as logs:
            _envoyer(user, "Sujet", "test.html", {}, "test")
        self.assertNotIn(user.email, " ".join(logs.output))

    def test_fichier_prive_et_rotation(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "app.log"
            handler = PrivateRotatingFileHandler(path, maxBytes=20, backupCount=2, encoding="utf-8")
            try:
                for _ in range(5):
                    handler.emit(logging.LogRecord("test", logging.INFO, "", 1, "x" * 12, (), None))
            finally:
                handler.close()
            self.assertTrue(Path(str(path) + ".1").exists())
            self.assertTrue(Path(str(path) + ".2").exists())
            self.assertFalse(Path(str(path) + ".3").exists())
            if os.name == "posix":
                self.assertEqual(stat.S_IMODE(path.stat().st_mode) & 0o077, 0)

    def test_refuse_fichier_existant_non_prive(self):
        if os.name != "posix":
            self.skipTest("Permissions POSIX uniquement.")
        with TemporaryDirectory() as directory:
            path = Path(directory) / "app.log"
            path.touch()
            path.chmod(0o644)
            with self.assertRaises(PermissionError):
                PrivateRotatingFileHandler(path, maxBytes=20, backupCount=2, encoding="utf-8")
