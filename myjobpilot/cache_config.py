"""Configuration du cache Django, locale par défaut."""
from urllib.parse import urlsplit

from django.core.exceptions import ImproperlyConfigured


def cache_configuration(url):
    if not url:
        return {
            "default": {
                "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
                "LOCATION": "myjobpilot-v2",
            }
        }
    try:
        parsed = urlsplit(url)
        valid = parsed.scheme in {"redis", "rediss"} and bool(parsed.hostname)
        _ = parsed.port
    except ValueError:
        valid = False
    if not valid:
        raise ImproperlyConfigured("CACHE_URL doit être une URL redis:// ou rediss:// valide.")
    return {
        "default": {
            "BACKEND": "django.core.cache.backends.redis.RedisCache",
            "LOCATION": url,
            "KEY_PREFIX": "myjobpilot-v2",
            "OPTIONS": {"socket_connect_timeout": 3, "socket_timeout": 3},
        }
    }
