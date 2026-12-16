"""Contrats des helpers de navigation et d'objectifs staff."""
from django.test import RequestFactory, SimpleTestCase

from staff.views import _objectifs_avec_atteinte, _url_tri


class HelpersStaffTests(SimpleTestCase):
    def test_tri_retire_page_et_conserve_filtres(self):
        request = RequestFactory().get("/staff/", {"page": "2", "q": "Alice"})
        url = _url_tri(request, "username", "username", "asc")
        self.assertIn("q=Alice", url)
        self.assertIn("ordre=desc", url)
        self.assertNotIn("page=", url)

    def test_objectifs_vides(self):
        self.assertEqual(_objectifs_avec_atteinte([]), [])
