from importlib import import_module
from types import SimpleNamespace

from django.apps import apps
from django.db import connection
from django.test import TestCase

from comptes.models import Utilisateur
from core.models import Badge, BadgeObtenu

seed = import_module("core.migrations.0005_seed_badges")


class SeedBadgesTests(TestCase):
    def setUp(self):
        self.editor = SimpleNamespace(connection=connection)
        seed.seed_badges(apps, self.editor)

    def test_seed_cree_les_badges_manquants_sans_modifier_les_existants(self):
        slug = seed.BADGES[0][0]
        Badge.objects.filter(slug=slug).delete()
        seed.seed_badges(apps, self.editor)
        self.assertEqual(Badge.objects.filter(slug__in=[b[0] for b in seed.BADGES]).count(), len(seed.BADGES))
        Badge.objects.filter(slug=slug).update(nom="Nom personnalisé")
        seed.seed_badges(apps, self.editor)
        self.assertEqual(Badge.objects.get(slug=slug).nom, "Nom personnalisé")

    def test_reverse_preserve_les_badges_hors_seed(self):
        Badge.objects.create(slug="test-hors-seed", nom="Test")
        seed.unseed_badges(apps, self.editor)
        self.assertFalse(Badge.objects.filter(slug__in=[b[0] for b in seed.BADGES]).exists())
        self.assertTrue(Badge.objects.filter(slug="test-hors-seed").exists())

    def test_reverse_refuse_si_badge_deja_obtenu(self):
        user = Utilisateur.objects.create_user(username="seed-test", role=Utilisateur.Role.ADMIN)
        badge = Badge.objects.get(slug=seed.BADGES[0][0])
        BadgeObtenu.objects.create(utilisateur=user, badge=badge)
        with self.assertRaises(RuntimeError):
            seed.unseed_badges(apps, self.editor)
        self.assertTrue(Badge.objects.filter(pk=badge.pk).exists())
