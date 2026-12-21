from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase

from myjobpilot.cache_config import cache_configuration


class CacheConfigurationTests(SimpleTestCase):
    def test_default_is_local(self):
        config = cache_configuration("")["default"]
        self.assertEqual(config["BACKEND"], "django.core.cache.backends.locmem.LocMemCache")

    def test_redis_configuration(self):
        url = "redis://127.0.0.1:6379/2"
        config = cache_configuration(url)["default"]
        self.assertEqual(config["BACKEND"], "django.core.cache.backends.redis.RedisCache")
        self.assertEqual(config["LOCATION"], url)
        self.assertEqual(config["KEY_PREFIX"], "myjobpilot-v2")

    def test_invalid_urls_are_rejected_without_exposing_credentials(self):
        for url in ("http://localhost", "redis:///0", "redis://localhost:bad"):
            with self.subTest(url=url):
                with self.assertRaises(ImproperlyConfigured):
                    cache_configuration(url)
