"""Journalisation sans contenu de requête et fichiers privés optionnels."""
import logging
import os
import stat
from logging.handlers import RotatingFileHandler


def safe_request_path(request):
    """Conserve le chemin sans paramètres ni caractères de contrôle."""
    path = str(getattr(request, "path", "") or "").split("?", 1)[0]
    return "".join(char if char.isprintable() else "?" for char in path)[:512]


class SafeRequestFilter(logging.Filter):
    """Évite de journaliser les exceptions et objets de requête de Django."""

    def filter(self, record):
        request = getattr(record, "request", None)
        status = getattr(record, "status_code", None)
        record.msg = "Requête HTTP status=%s path=%s"
        record.args = (status if isinstance(status, int) else "-", safe_request_path(request))
        record.exc_info = None
        record.exc_text = None
        record.stack_info = None
        record.request = None
        return True


class PrivateRotatingFileHandler(RotatingFileHandler):
    """Crée les fichiers en mode privé et refuse les fichiers trop ouverts."""

    def _open(self):
        flags = os.O_WRONLY | os.O_APPEND | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0)
        fd = os.open(self.baseFilename, flags, 0o600)
        try:
            info = os.fstat(fd)
            if not stat.S_ISREG(info.st_mode):
                raise OSError("Le journal doit être un fichier ordinaire.")
            if os.name == "posix" and info.st_mode & 0o077:
                raise PermissionError("Le fichier de journal doit être privé (0600).")
            return os.fdopen(fd, self.mode, encoding=self.encoding, errors=self.errors)
        except BaseException:
            os.close(fd)
            raise
