from datetime import timedelta

from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from comptes.models import JournalAction, Utilisateur


class PurgeJournalTests(TestCase):
    def test_dry_run_conserve_anciennes_entrees(self):
        user = Utilisateur.objects.create_user(username="journal_user", password="p")
        row = JournalAction.objects.create(utilisateur=user, action=JournalAction.Action.LOGIN)
        JournalAction.objects.filter(pk=row.pk).update(date=timezone.now() - timedelta(days=1100))
        call_command("purge_journal", dry_run=True, verbosity=0)
        self.assertTrue(JournalAction.objects.filter(pk=row.pk).exists())

    def test_purge_supprime_anciennes_entrees(self):
        user = Utilisateur.objects.create_user(username="journal_user2", password="p")
        row = JournalAction.objects.create(utilisateur=user, action=JournalAction.Action.LOGIN)
        JournalAction.objects.filter(pk=row.pk).update(date=timezone.now() - timedelta(days=1100))
        call_command("purge_journal", verbosity=0)
        self.assertFalse(JournalAction.objects.filter(pk=row.pk).exists())

    def test_duree_et_limite_de_purge_du_journal(self):
        from io import StringIO
        from unittest.mock import patch
        from django.conf import settings

        self.assertEqual(settings.RETENTION_JOURNAL_JOURS, 1095)
        now = timezone.now()
        limite = now - timedelta(days=settings.RETENTION_JOURNAL_JOURS)
        lignes = []
        for date in (limite - timedelta(seconds=1), limite, limite + timedelta(seconds=1)):
            ligne = JournalAction.objects.create(action=JournalAction.Action.LOGIN)
            JournalAction.objects.filter(pk=ligne.pk).update(date=date)
            lignes.append(ligne.pk)

        with patch("comptes.management.commands.purge_journal.timezone.now", return_value=now):
            simulation = StringIO()
            call_command("purge_journal", dry_run=True, stdout=simulation, verbosity=0)
            self.assertIn("1 entrée(s) seraient supprimées.", simulation.getvalue())
            self.assertEqual(JournalAction.objects.filter(pk__in=lignes).count(), 3)
            sortie = StringIO()
            call_command("purge_journal", stdout=sortie, verbosity=0)
            self.assertIn("1 entrée(s) supprimées.", sortie.getvalue())
            self.assertFalse(JournalAction.objects.filter(pk=lignes[0]).exists())
            self.assertEqual(JournalAction.objects.filter(pk__in=lignes[1:]).count(), 2)
            seconde_purge = StringIO()
            call_command("purge_journal", stdout=seconde_purge, verbosity=0)
            self.assertIn("0 entrée(s) supprimées.", seconde_purge.getvalue())
