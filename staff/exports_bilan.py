"""Bilan individuel en mémoire, sans réponses libres ni demandes d’aide."""

import re
from io import BytesIO
from xml.sax.saxutils import escape

from django.utils import timezone
from docx import Document
from docx.shared import Mm
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate


def _date(valeur):
    return timezone.localdate(valeur).strftime("%d/%m/%Y")


def _resultat(ligne):
    validation = ligne["validation"]
    tentative = ligne["derniere_tentative"]
    if validation:
        score = str(validation.score).replace(".", ",")
        return f"Compétence validée par QCM le {_date(validation.date_tentative)} ({score} %)"
    if tentative:
        score = str(tentative.score).replace(".", ",")
        return f"Compétence à valider · Dernier QCM à {score} %"
    return "Aucun QCM tenté"


def _paragraphes(eleve, bilan):
    # XML interdit certains caractères de contrôle issus de textes copiés-collés.
    for style, texte in _contenu(eleve, bilan):
        yield style, re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]", "", texte)


def _contenu(eleve, bilan):
    progression = bilan["progression"]
    version = progression.version
    yield "Title", "Bilan de parcours"
    yield (
        "Normal",
        f"{eleve.get_full_name() or eleve.username} · Édité le {timezone.localdate():%d/%m/%Y}",
    )
    yield "Heading 1", f"{version.parcours.nom} · v{version.numero}"
    periode = f"Début le {_date(progression.date_debut)}"
    if progression.date_fin:
        periode += f" · Fin le {_date(progression.date_fin)}"
    yield "Normal", f"{progression.get_statut_display()} · {periode}"
    yield (
        "Normal",
        (
            f"Compétences validées par QCM (seuil de 70 %) · "
            f"{bilan['nombre_objectifs_valides']}/{bilan['nombre_objectifs']}"
        ),
    )
    for item in bilan["etapes"]:
        yield "Heading 1", f"{item['etape'].titre} · {item['etat']}"
        if not item["objectifs"]:
            yield "Normal", "Aucun objectif pédagogique dans cette étape."
        for ligne in item["objectifs"]:
            objectif = ligne["objectif"]
            yield "Heading 2", objectif.titre
            yield "Normal", objectif.competence
            yield "Normal", f"Autoévaluation : {ligne['auto_evaluation'] or 'non renseignée'}"
            yield "Normal", _resultat(ligne)


def _docx(eleve, bilan):
    document = Document()
    section = document.sections[0]
    section.page_width, section.page_height = Mm(210), Mm(297)
    section.footer.paragraphs[0].text = "MyJobPilot · Bilan de parcours confidentiel"
    for style, texte in _paragraphes(eleve, bilan):
        document.add_paragraph(texte, style)
    fichier = BytesIO()
    document.save(fichier)
    return fichier


def _pied_page(canvas, document):
    canvas.setFont("Helvetica", 9)
    canvas.drawString(20 * mm, 12 * mm, "MyJobPilot · Bilan de parcours confidentiel")
    canvas.drawRightString(190 * mm, 12 * mm, f"Page {document.page}")


def _pdf(eleve, bilan):
    fichier = BytesIO()
    document = SimpleDocTemplate(
        fichier,
        pagesize=A4,
        title="Bilan de parcours",
        leftMargin=20 * mm,
        rightMargin=20 * mm,
        topMargin=18 * mm,
        bottomMargin=22 * mm,
    )
    styles = {
        "Title": ParagraphStyle(
            "titre",
            fontName="Helvetica-Bold",
            fontSize=22,
            leading=27,
            textColor="#163659",
            spaceAfter=8,
        ),
        "Heading 1": ParagraphStyle(
            "etape",
            fontName="Helvetica-Bold",
            fontSize=15,
            leading=19,
            textColor="#145c67",
            spaceBefore=14,
            spaceAfter=6,
            keepWithNext=True,
        ),
        "Heading 2": ParagraphStyle(
            "objectif",
            fontName="Helvetica-Bold",
            fontSize=12,
            leading=16,
            spaceBefore=8,
            spaceAfter=4,
            keepWithNext=True,
        ),
        "Normal": ParagraphStyle(
            "texte", fontName="Helvetica", fontSize=11, leading=15, spaceAfter=4
        ),
    }
    contenu = [
        Paragraph(escape(texte).replace("\n", "<br/>"), styles[style])
        for style, texte in _paragraphes(eleve, bilan)
    ]
    document.build(contenu, onFirstPage=_pied_page, onLaterPages=_pied_page)
    return fichier


EXPORTS = {
    "docx": (_docx, "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
    "pdf": (_pdf, "application/pdf"),
}
