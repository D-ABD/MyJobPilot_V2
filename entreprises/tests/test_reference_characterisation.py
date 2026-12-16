"""Contrats de recherche du référentiel partagé."""
from types import SimpleNamespace

from django.test import SimpleTestCase

from entreprises.views import _filtrer_entreprises_par_texte


class RechercheReferenceHelpersTests(SimpleTestCase):
    def test_recherche_ignore_accents_et_conserve_ordre(self):
        entreprises = [
            SimpleNamespace(nom="École A", secteur="", ville=""),
            SimpleNamespace(nom="Autre", secteur="", ville=""),
            SimpleNamespace(nom="B", secteur="École", ville=""),
        ]
        self.assertEqual(_filtrer_entreprises_par_texte(entreprises, "ecole"), entreprises[::2])
        self.assertIs(_filtrer_entreprises_par_texte(entreprises, ""), entreprises)
