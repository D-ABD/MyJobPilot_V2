"""Contrats des helpers de recherche d'offres utilisés par les vues."""
from django.test import RequestFactory, SimpleTestCase

from core.views import _pagination_contexte, _trier_offres


class RechercheOffresHelpersTests(SimpleTestCase):
    def test_tri_rome_stable_et_sans_correspondance(self):
        offres = [
            {"id": 1, "_rome_codes": ["B"]},
            {"id": 2, "_rome_codes": ["A", "B"]},
            {"id": 3, "_rome_codes": []},
        ]
        self.assertEqual(
            [offre["id"] for offre in _trier_offres(offres, "rome", ["A", "B"])],
            [2, 1, 3],
        )

    def test_pagination_conserve_les_parametres(self):
        request = RequestFactory().get("/offres/", {"page_offres": "2"})
        params = request.GET.copy()
        params.pop("page_offres")
        params["ville"] = "Paris"
        contexte = _pagination_contexte(request, list(range(26)), "page_offres", params)
        self.assertEqual(contexte["page_obj"].number, 2)
        self.assertIn("ville=Paris", contexte["previous_url"])
        self.assertIsNone(contexte["next_url"])
