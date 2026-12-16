"""Tri et pagination des résultats de recherche d'offres."""
from datetime import datetime, time, timezone as datetime_timezone

from django.core.paginator import Paginator
from django.utils import timezone
from django.utils.dateparse import parse_date, parse_datetime

NB_MAX_RESULTATS = 20


def _date_publication(offre):
    valeur = offre.get("_publication_creation")
    if not valeur:
        return None
    date_heure = parse_datetime(valeur)
    if date_heure is None:
        date = parse_date(valeur)
        if date is None:
            return None
        date_heure = datetime.combine(date, time.min)
    if timezone.is_naive(date_heure):
        date_heure = date_heure.replace(tzinfo=datetime_timezone.utc)
    return date_heure


def _trier_offres(offres, tri, codes_rome):
    """Trie les offres de façon stable après le dédoublonnage effectué par le service LBA."""
    if tri == "lba":
        return offres
    if tri == "rome":
        ordre_codes = {code: index for index, code in enumerate(codes_rome)}
        groupes = {code: [] for code in codes_rome}
        sans_correspondance = []
        for offre in offres:
            rangs = [ordre_codes[code] for code in offre.get("_rome_codes", []) if code in ordre_codes]
            if rangs:
                groupes[codes_rome[min(rangs)]].append(offre)
            else:
                sans_correspondance.append(offre)
        return [offre for code in codes_rome for offre in groupes[code]] + sans_correspondance

    avec_date = []
    sans_date = []
    for offre in offres:
        date = _date_publication(offre)
        (avec_date if date is not None else sans_date).append((date, offre))
    avec_date.sort(key=lambda couple: couple[0], reverse=True)
    return [offre for _, offre in avec_date] + [offre for _, offre in sans_date]


def _pagination_contexte(request, resultats, parametre_page, params_base):
    page_obj = Paginator(resultats, NB_MAX_RESULTATS).get_page(request.GET.get(parametre_page))

    def url_page(numero):
        params = params_base.copy()
        params[parametre_page] = numero
        return f"?{params.urlencode()}"

    return {
        "page_obj": page_obj,
        "page_links": [{
            "number": numero,
            "url": url_page(numero),
            "current": numero == page_obj.number,
        } for numero in page_obj.paginator.page_range],
        "previous_url": url_page(page_obj.previous_page_number()) if page_obj.has_previous() else None,
        "next_url": url_page(page_obj.next_page_number()) if page_obj.has_next() else None,
    }
