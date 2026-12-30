"""Configuration Django, pilotée par les variables d'environnement."""
import os
import sys
from pathlib import Path

import dj_database_url
from dotenv import load_dotenv
from django.core.exceptions import ImproperlyConfigured

from myjobpilot.cache_config import cache_configuration

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.getenv("SECRET_KEY", "")
if not SECRET_KEY:
    raise ImproperlyConfigured("La variable SECRET_KEY doit être définie dans .env ou dans l'environnement.")

def _env_bool(name, default=False):
    return os.getenv(name, str(default)).strip().lower() in {"1", "true", "yes", "on"}


def _env_list(name, default=""):
    return [value.strip() for value in os.getenv(name, default).split(",") if value.strip()]


DEBUG = _env_bool("DEBUG")
# Cette détection couvre `manage.py test`, mais pas pytest qui n'ajoute pas "test" à sys.argv.
TESTING = "test" in sys.argv
ALLOWED_HOSTS = _env_list("ALLOWED_HOSTS", "localhost,127.0.0.1")
SITE_URL = (os.getenv("SITE_URL") or "http://localhost:8000").rstrip("/")

# Les origines explicites incluent le schéma HTTPS et, si nécessaire, le port.
_default_csrf_origins = ",".join(
    f"https://{host}" for host in ALLOWED_HOSTS
    if host not in ("localhost", "127.0.0.1", "*")
)
CSRF_TRUSTED_ORIGINS = _env_list("CSRF_TRUSTED_ORIGINS", _default_csrf_origins)

DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'db.sqlite3'}")
DATABASES = {"default": dj_database_url.parse(DATABASE_URL, conn_max_age=600)}

CACHES = cache_configuration((os.getenv("CACHE_URL") or "").strip())

# Quotas documents
DOCUMENT_MAX_SIZE_BYTES = 5 * 1024 * 1024
DOCUMENT_QUOTA_BYTES = 20 * 1024 * 1024
DATA_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024  # 10 Mo par requête
FILE_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024   # 5 Mo par fichier en mémoire

# Rétention RGPD
RETENTION_COMPTE_DESACTIVE_JOURS = 1095
RETENTION_COMPTE_NON_VALIDE_JOURS = 180
RETENTION_JOURNAL_JOURS = 1095

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "core.apps.CoreConfig",
    "comptes.apps.ComptesConfig",
    "entreprises.apps.EntreprisesConfig",
    "staff.apps.StaffConfig",
    "documents.apps.DocumentsConfig",
    "rgpd.apps.RgpdConfig",
    "admin_dashboard.apps.AdminDashboardConfig",
    "parcours.apps.ParcoursConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "admin_dashboard.middleware.ImportCSVContentLengthMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "comptes.middleware.ValidationCompteMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "myjobpilot.urls"
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "myjobpilot.context_processors.notifications_non_lues",
                "parcours.context_processors.parcours_permissions",
            ],
        },
    },
]

WSGI_APPLICATION = "myjobpilot.wsgi.application"
ASGI_APPLICATION = "myjobpilot.asgi.application"
AUTH_USER_MODEL = "comptes.Utilisateur"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "fr-fr"
TIME_ZONE = "Europe/Paris"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGIN_URL = "comptes:connexion"
LOGIN_REDIRECT_URL = "comptes:redirection_apres_login"
LOGOUT_REDIRECT_URL = "comptes:connexion"

# Les tests et le développement local restent utilisables en HTTP.
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
SECURE_SSL_REDIRECT = False
SECURE_HSTS_SECONDS = 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = False
SECURE_HSTS_PRELOAD = False
SECURE_PROXY_SSL_HEADER = None

if not DEBUG and not TESTING:
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = int(os.getenv("SECURE_HSTS_SECONDS", "31536000"))
    # Activer ces options seulement après validation TLS de tous les sous-domaines.
    SECURE_HSTS_INCLUDE_SUBDOMAINS = _env_bool("SECURE_HSTS_INCLUDE_SUBDOMAINS")
    SECURE_HSTS_PRELOAD = _env_bool("SECURE_HSTS_PRELOAD")
    if SECURE_HSTS_PRELOAD and (
        not SECURE_HSTS_INCLUDE_SUBDOMAINS or SECURE_HSTS_SECONDS < 31536000
    ):
        raise ImproperlyConfigured("HSTS preload exige includeSubDomains et au moins un an.")
    SECURE_CONTENT_TYPE_NOSNIFF = True
    # Activer uniquement si le proxy de confiance remplace l'en-tête fourni par le client.
    if _env_bool("TRUST_PROXY_SSL_HEADER"):
        SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_REFERRER_POLICY = "same-origin"

# Les journaux vont sur la sortie standard d'erreur par défaut.
# LOG_FILE est facultatif. Son répertoire doit déjà exister et être inscriptible.
_LOG_FORMATTERS = {
    "standard": {"format": "%(asctime)s %(levelname)s %(name)s %(message)s"},
}
_LOG_HANDLERS = {
    "console": {"class": "logging.StreamHandler", "formatter": "standard"},
}
_LOG_FILE = (os.getenv("LOG_FILE") or "").strip()
if _LOG_FILE:
    _LOG_HANDLERS["file"] = {
        "class": "myjobpilot.logging_utils.PrivateRotatingFileHandler",
        "filename": _LOG_FILE,
        "maxBytes": int(os.getenv("LOG_MAX_BYTES", str(5 * 1024 * 1024))),
        "backupCount": int(os.getenv("LOG_BACKUP_COUNT", "3")),
        "formatter": "standard",
        "encoding": "utf-8",
    }
# La rotation doit rester active lorsque LOG_FILE est configuré.
if _LOG_FILE and (
    _LOG_HANDLERS["file"]["maxBytes"] <= 0 or _LOG_HANDLERS["file"]["backupCount"] <= 0
):
    raise ImproperlyConfigured("LOG_MAX_BYTES et LOG_BACKUP_COUNT doivent être positifs.")
_ACTIVE_HANDLERS = list(_LOG_HANDLERS)
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": _LOG_FORMATTERS,
    "filters": {"safe_request": {"()": "myjobpilot.logging_utils.SafeRequestFilter"}},
    "handlers": _LOG_HANDLERS,
    "loggers": {
        "django.request": {
            "filters": ["safe_request"],
            "handlers": _ACTIVE_HANDLERS,
            "level": "ERROR",
            "propagate": False,
        },
        "comptes": {
            "handlers": _ACTIVE_HANDLERS,
            "level": "INFO",
            "propagate": False,
        },
    },
}

# REST Framework
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
}

def _parse_admins(raw_value):
    """Parse ADMINS au format « Nom:email,Autre nom:autre@email »."""
    admins = []
    for item in raw_value.split(","):
        item = item.strip()
        if not item:
            continue
        name, separator, email = item.partition(":")
        if not separator or not name.strip() or not email.strip():
            raise ImproperlyConfigured(
                "ADMINS doit contenir des entrées au format Nom:email."
            )
        admins.append((name.strip(), email.strip()))
    return admins


# Emails transactionnels (Brevo SMTP)
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = os.getenv("EMAIL_HOST", "smtp-relay.brevo.com")
EMAIL_PORT = int(os.getenv("EMAIL_PORT", "587"))
EMAIL_USE_TLS = os.getenv("EMAIL_USE_TLS", "True").lower() == "true"
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD", "")
DEFAULT_FROM_EMAIL = os.getenv("DEFAULT_FROM_EMAIL") or "noreply@example.com"
SUPPORT_EMAIL = os.getenv("SUPPORT_EMAIL") or "support@example.com"

# Alertes email en cas d'erreur 500
ADMINS = _parse_admins(os.getenv("ADMINS") or "")
MANAGERS = ADMINS

# Durée de session (7 jours)
SESSION_COOKIE_AGE = 60 * 60 * 24 * 7
