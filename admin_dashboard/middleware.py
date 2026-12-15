"""Garde défensive des imports CSV, exécutée avant le contrôle CSRF."""
from django.http import HttpResponse
from django.utils.deprecation import MiddlewareMixin


class ImportCSVContentLengthMiddleware(MiddlewareMixin):
    """Refuse les tailles déclarées excessives avant lecture du corps par Django."""

    MAX_DECLARED_LENGTH = 10 * 1024 * 1024
    IMPORT_VIEWS = {
        "admin_dashboard:import_eleves",
        "admin_dashboard:import_entreprises",
    }

    def process_view(self, request, view_func, view_args, view_kwargs):
        if request.method != "POST" or request.resolver_match.view_name not in self.IMPORT_VIEWS:
            return None
        try:
            longueur = int(request.META.get("CONTENT_LENGTH") or "0")
        except (TypeError, ValueError):
            return None
        if longueur > self.MAX_DECLARED_LENGTH:
            return HttpResponse("Requête trop volumineuse.", status=413)
        return None
