from datetime import timedelta

from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from comptes.models import Centre, Formation, Utilisateur


class PurgeRGPDTests(TestCase):
    def test_dry_run_ne_supprime_pas(self):
        user = Utilisateur.objects.create_user(username="ancien", password="p", is_active=False)
        Utilisateur.objects.filter(pk=user.pk).update(last_login=timezone.now() - timedelta(days=1100))
        call_command("purge_rgpd", dry_run=True, verbosity=0)
        self.assertTrue(Utilisateur.objects.filter(pk=user.pk).exists())

    def test_purge_compte_inactif_ancien(self):
        user = Utilisateur.objects.create_user(username="ancien2", password="p", is_active=False)
        Utilisateur.objects.filter(pk=user.pk).update(last_login=timezone.now() - timedelta(days=1100))
        call_command("purge_rgpd", verbosity=0)
        self.assertFalse(Utilisateur.objects.filter(pk=user.pk).exists())

    def test_purge_eleve_non_valide_ancien(self):
        centre, _ = Centre.objects.get_or_create(nom="Centre Paris", defaults={"departement": "75 - Paris"})
        formation, _ = Formation.objects.get_or_create(centre=centre, nom="BTS Test")
        user = Utilisateur.objects.create_user(username="attente_ancienne", password="p", role="eleve", centre=centre, formation=formation, is_valide=False)
        Utilisateur.objects.filter(pk=user.pk).update(date_joined=timezone.now() - timedelta(days=190))
        call_command("purge_rgpd", verbosity=0)
        self.assertFalse(Utilisateur.objects.filter(pk=user.pk).exists())

class RetentionRGPDTests(TestCase):
    def setUp(self):
        self.centre = Centre.objects.create(nom="Centre rétention", departement="75")
        self.formation = Formation.objects.create(centre=self.centre, nom="Formation rétention")

    def creer_compte(self, username, *, role, actif, valide, creation, connexion=None):
        user = Utilisateur.objects.create_user(
            username=username, password=None, role=role, centre=self.centre,
            formation=self.formation, is_active=actif, is_valide=valide,
        )
        Utilisateur.objects.filter(pk=user.pk).update(date_joined=creation, last_login=connexion)
        return user

    def test_durees_configurees(self):
        from django.conf import settings

        self.assertEqual(settings.RETENTION_COMPTE_DESACTIVE_JOURS, 1095)
        self.assertEqual(settings.RETENTION_COMPTE_NON_VALIDE_JOURS, 180)

    def test_purge_aux_limites_simulation_et_idempotence(self):
        from io import StringIO
        from unittest.mock import patch
        from django.conf import settings
        from comptes.models import JournalAction

        now = timezone.now()
        inactif = now - timedelta(days=settings.RETENTION_COMPTE_DESACTIVE_JOURS)
        attente = now - timedelta(days=settings.RETENTION_COMPTE_NON_VALIDE_JOURS)
        seconde = timedelta(seconds=1)
        ancien = inactif - timedelta(days=10)
        inactif_avec_connexion = self.creer_compte(
            "inactif_ancien", role=Utilisateur.Role.ADMIN, actif=False, valide=True,
            creation=ancien, connexion=inactif - seconde,
        )
        sans_connexion = self.creer_compte(
            "inactif_sans_connexion", role=Utilisateur.Role.ADMIN, actif=False,
            valide=True, creation=inactif - seconde,
        )
        limite_inactif = self.creer_compte(
            "inactif_limite", role=Utilisateur.Role.ADMIN, actif=False,
            valide=True, creation=ancien, connexion=inactif,
        )
        recent_inactif = self.creer_compte(
            "inactif_recent", role=Utilisateur.Role.ADMIN, actif=False,
            valide=True, creation=inactif + seconde,
        )
        eleve_expire = self.creer_compte(
            "eleve_expire", role=Utilisateur.Role.ELEVE, actif=True,
            valide=False, creation=attente - seconde,
        )
        eleve_limite = self.creer_compte(
            "eleve_limite", role=Utilisateur.Role.ELEVE, actif=True,
            valide=False, creation=attente,
        )
        eleve_valide = self.creer_compte(
            "eleve_valide", role=Utilisateur.Role.ELEVE, actif=True,
            valide=True, creation=attente - seconde,
        )
        expires = {inactif_avec_connexion.pk, sans_connexion.pk, eleve_expire.pk}
        conserves = {limite_inactif.pk, recent_inactif.pk, eleve_limite.pk, eleve_valide.pk}

        with patch("rgpd.management.commands.purge_rgpd.timezone.now", return_value=now):
            simulation = StringIO()
            call_command("purge_rgpd", dry_run=True, stdout=simulation, verbosity=0)
            self.assertIn("3 compte(s) seraient purgés.", simulation.getvalue())
            self.assertEqual(Utilisateur.objects.filter(pk__in=expires | conserves).count(), 7)
            self.assertFalse(JournalAction.objects.filter(action=JournalAction.Action.PURGE_RGPD).exists())

            sortie = StringIO()
            call_command("purge_rgpd", stdout=sortie, verbosity=0)
            self.assertIn("3 compte(s) purgés.", sortie.getvalue())
            self.assertFalse(Utilisateur.objects.filter(pk__in=expires).exists())
            self.assertEqual(Utilisateur.objects.filter(pk__in=conserves).count(), 4)
            journal = JournalAction.objects.filter(action=JournalAction.Action.PURGE_RGPD)
            self.assertEqual({ligne.details["user_id"] for ligne in journal}, expires)

            seconde_purge = StringIO()
            call_command("purge_rgpd", stdout=seconde_purge, verbosity=0)
            self.assertIn("0 compte(s) purgés.", seconde_purge.getvalue())
            self.assertEqual(journal.count(), 3)
