"""Contrats des helpers de liste et de formatage admin."""
from datetime import date

from django.test import RequestFactory, SimpleTestCase

from admin_dashboard.views import _format_date, _query_params


class HelpersAdminTests(SimpleTestCase):
    def test_date_absente_et_date_iso(self):
        self.assertEqual(_format_date(None), "")
        self.assertEqual(_format_date(date(2026, 1, 2)), "2026-01-02")

    def test_query_params_omet_page_sans_modifier_requete(self):
        request = RequestFactory().get("/", {"page": "2", "q": "Paris"})
        self.assertEqual(_query_params(request), "q=Paris")
        self.assertEqual(request.GET["page"], "2")
