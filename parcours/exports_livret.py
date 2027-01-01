"""Livret complet d'une progression, généré à la demande pour le stagiaire."""

import json
import re
from io import BytesIO
from xml.sax.saxutils import escape

import pypdfium2 as pdfium
from docx import Document
from docx.shared import Mm
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pypdf import PdfReader, PdfWriter
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer

from django.utils import timezone

from .models import (
    ProgressionParcours,
    RessourcePedagogique,
    TentativeQCM,
)


def _clean(value):
    text = "" if value is None else str(value)
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]", "", text)


def _date(value):
    if not value:
        return "Non renseignée"
    return timezone.localtime(value).strftime("%d/%m/%Y à %H:%M")


def _json_text(value):
    if value in (None, "", [], {}):
        return "Non renseigné"
    if isinstance(value, str):
        return value
    return json.dumps(value, ensure_ascii=False, indent=2, default=str)


def _choice(question, selected):
    try:
        index = int(selected)
    except (TypeError, ValueError):
        return "Aucune réponse enregistrée"
    if 1 <= index <= len(question.choix):
        return question.choix[index - 1]
    return "Réponse enregistrée invalide"


def _progression_data(progression):
    version = progression.version
    etapes = []
    ressources = []
    for etape in version.etapes.prefetch_related(
        "sous_etapes", "objectifs__questions_qcm",
        "objectifs__supports_pedagogiques__fichier", "supports_pedagogiques__fichier",
    ).all():
        reponse = progression.reponses_etapes.filter(etape=etape).first()
        if reponse:
            objectifs_progression = {
                item.objectif_id: item
                for item in reponse.progressions_objectifs.prefetch_related(
                    "historique_auto_evaluations", "tentatives_qcm"
                ).all()
            }
            sous_progression = {
                item.sous_etape_id: item
                for item in reponse.progressions_sous_etapes.all()
            }
        else:
            objectifs_progression = {}
            sous_progression = {}

        objectifs = []
        for objectif in etape.objectifs.all():
            progression_objectif = objectifs_progression.get(objectif.pk)
            tentatives = list(
                TentativeQCM.objects.filter(progression_objectif=progression_objectif)
                .order_by("date_tentative", "pk")
            ) if progression_objectif else []
            questions = list(objectif.questions_qcm.all())
            objectifs.append({
                "objectif": objectif,
                "progression": progression_objectif,
                "historique_auto": (
                    list(progression_objectif.historique_auto_evaluations.all())
                    if progression_objectif else []
                ),
                "tentatives": tentatives,
                "questions": questions,
            })
            for ressource in objectif.supports_pedagogiques.select_related("fichier").all():
                ressources.append((etape, objectif, ressource))

        etapes.append({
            "etape": etape,
            "reponse": reponse,
            "sous_progression": sous_progression,
            "objectifs": objectifs,
        })
        for ressource in etape.supports_pedagogiques.select_related("fichier").all():
            ressources.append((etape, None, ressource))

    return {
        "progression": progression,
        "etapes": etapes,
        "ressources": ressources,
    }


def _blocks(data):
    progression = data["progression"]
    version = progression.version
    eleve = progression.stagiaire
    yield "Title", "Mon livret de parcours"
    yield "Normal", f"{_clean(eleve.get_full_name() or eleve.username)} · {_clean(version.centre.nom)}"
    yield "Normal", (
        f"{_clean(version.parcours.nom)} · version {version.numero} · "
        f"{progression.get_statut_display()}"
    )
    yield "Normal", f"Généré le {timezone.localdate():%d/%m/%Y}"
    yield "Normal", (
        "Document personnel et confidentiel. Il contient les contenus du parcours, "
        "les réponses et les demandes d’aide enregistrées."
    )
    if version.parcours.description:
        yield "Heading 1", "Présentation du parcours"
        yield "Normal", _clean(version.parcours.description)

    for item in data["etapes"]:
        etape, reponse = item["etape"], item["reponse"]
        yield "Heading 1", f"Étape {etape.ordre} — {_clean(etape.titre)}"
        yield "Normal", f"Objectif de l’étape : {_clean(etape.objectif)}"
        for label, values in (
            ("Actions proposées", etape.actions),
            ("Questions et exercices", etape.questions),
            ("Exemples", etape.exemples),
            ("Checklist de l’étape", etape.checklist),
            ("Ressources indiquées", etape.ressources),
        ):
            if values:
                yield "Heading 2", label
                yield "Normal", _json_text(values)
        if reponse:
            yield "Heading 2", "Mon travail et mon bilan"
            yield "Normal", f"État : {reponse.get_etat_display()}"
            yield "Normal", f"Autoévaluation de l’étape : {reponse.get_auto_evaluation_display() or 'Non renseignée'}"
            yield "Normal", "Réponses enregistrées :"
            yield "Normal", _json_text(reponse.reponses)
            yield "Normal", f"Prochaine action : {reponse.prochaine_action or 'Non renseignée'}"
            yield "Normal", (
                f"Demande d’aide : {'Oui' if reponse.demande_aide else 'Non'}"
            )
            if reponse.detail_aide:
                yield "Normal", f"Aide souhaitée : {reponse.detail_aide}"
            yield "Normal", f"Dernière modification : {_date(reponse.date_modification)}"
        else:
            yield "Heading 2", "Mon travail et mon bilan"
            yield "Normal", "Aucune réponse enregistrée pour cette étape."

        if item["sous_progression"]:
            yield "Heading 2", "Sous-étapes"
            for sous_etape in etape.sous_etapes.all():
                state = item["sous_progression"].get(sous_etape.pk)
                yield "Normal", (
                    f"{sous_etape.ordre}. {_clean(sous_etape.titre)} — "
                    f"{state.get_etat_display() if state else 'À faire'}"
                )
                if state:
                    yield "Normal", f"Action en cours : {state.action_en_cours or 'Non renseignée'}"
                    yield "Normal", f"Aide souhaitée : {state.aide_souhaitee or 'Non renseignée'}"
                    yield "Normal", f"Prochaine action : {state.prochaine_action or 'Non renseignée'}"

        for objdata in item["objectifs"]:
            objectif = objdata["objectif"]
            prog = objdata["progression"]
            yield "Heading 2", f"Objectif pédagogique — {_clean(objectif.titre)}"
            yield "Normal", f"Compétence visée : {_clean(objectif.competence)}"
            if objectif.contenu:
                yield "Normal", f"Explication et méthode : {objectif.contenu}"
            if objectif.exemple:
                yield "Normal", f"Exemple : {objectif.exemple}"
            if objectif.sous_etapes:
                yield "Normal", f"Sous-étapes de travail : {_json_text(objectif.sous_etapes)}"
            yield "Normal", (
                "Autoévaluation actuelle : "
                + (prog.get_auto_evaluation_display() if prog and prog.auto_evaluation else "Non renseignée")
            )
            for history in objdata["historique_auto"]:
                yield "Normal", f"Historique d’autoévaluation — {_date(history.date_creation)} : {history.get_valeur_display()}"
            if prog and prog.sous_etapes_etats:
                yield "Normal", f"État de la checklist : {_json_text(prog.sous_etapes_etats)}"

            if objdata["questions"]:
                yield "Heading 3", "QCM de validation"
                for question in objdata["questions"]:
                    yield "Normal", f"Question {question.ordre} : {question.texte}"
                    for index, choice in enumerate(question.choix, start=1):
                        yield "Normal", f"{index}. {choice}"
                    yield "Normal", f"Réponse attendue : {_choice(question, question.bonne_reponse)}"
                    yield "Normal", f"Correction : {question.explication}"
                if not objdata["tentatives"]:
                    yield "Normal", "Aucune tentative enregistrée."
                for number, attempt in enumerate(objdata["tentatives"], start=1):
                    yield "Heading 3", f"Tentative {number} — {_date(attempt.date_tentative)}"
                    yield "Normal", (
                        f"Résultat : {attempt.score} % · "
                        f"{attempt.nombre_bonnes_reponses}/{attempt.nombre_questions} bonnes réponses · "
                        f"{'Objectif validé' if attempt.est_validee else 'Objectif non validé'}"
                    )
                    for question in objdata["questions"]:
                        selected = attempt.reponses.get(str(question.pk))
                        yield "Normal", f"Q{question.ordre} — Ta réponse : {_choice(question, selected)}"
                        yield "Normal", f"Réponse attendue : {_choice(question, question.bonne_reponse)}"
                        yield "Normal", f"Correction : {question.explication}"
            else:
                yield "Normal", "Aucun QCM de validation configuré pour cet objectif."

    if data["ressources"]:
        yield "Heading 1", "Annexes pédagogiques"
        yield "Normal", (
            "Les supports PDF du CFA suivent ci-dessous, dans l’ordre des étapes "
            "et objectifs auxquels ils sont rattachés."
        )
        for number, (etape, objectif, resource) in enumerate(data["ressources"], start=1):
            attached_to = f"Étape {etape.ordre} — {etape.titre}"
            if objectif:
                attached_to += f" · Objectif : {objectif.titre}"
            yield "Heading 2", f"Annexe {number} — {_clean(resource.titre)}"
            if resource.description:
                yield "Normal", _clean(resource.description)
            yield "Normal", f"Rattaché à : {_clean(attached_to)}"
            yield "Normal", f"Fichier : {_clean(resource.fichier.nom_fichier)}"


def _safe_blocks(data):
    for style, text in _blocks(data):
        yield style, _clean(text)


def _pdf_styles():
    return {
        "Title": ParagraphStyle("livret_title", fontName="Helvetica-Bold", fontSize=22, leading=27, textColor="#163659", spaceAfter=8),
        "Heading 1": ParagraphStyle("livret_h1", fontName="Helvetica-Bold", fontSize=16, leading=20, textColor="#145c67", spaceBefore=14, spaceAfter=6, keepWithNext=True),
        "Heading 2": ParagraphStyle("livret_h2", fontName="Helvetica-Bold", fontSize=12, leading=16, textColor="#163659", spaceBefore=9, spaceAfter=4, keepWithNext=True),
        "Heading 3": ParagraphStyle("livret_h3", fontName="Helvetica-Bold", fontSize=11, leading=14, spaceBefore=7, spaceAfter=3, keepWithNext=True),
        "Normal": ParagraphStyle("livret_body", fontName="Helvetica", fontSize=10.5, leading=14, spaceAfter=4, wordWrap="CJK"),
    }


def _footer(canvas, document):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.drawString(20 * mm, 12 * mm, "MyJobPilot · Livret personnel et confidentiel")
    canvas.drawRightString(190 * mm, 12 * mm, f"Page {document.page}")
    canvas.restoreState()


def _main_pdf(data):
    output = BytesIO()
    doc = SimpleDocTemplate(
        output,
        pagesize=A4,
        title="Mon livret de parcours",
        leftMargin=20 * mm,
        rightMargin=20 * mm,
        topMargin=18 * mm,
        bottomMargin=20 * mm,
    )
    styles = _pdf_styles()
    story = [
        Paragraph(escape(text).replace("\n", "<br/>"), styles[style])
        for style, text in _safe_blocks(data)
    ]
    doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return output


def _annexe_cover(number, etape, objectif, resource):
    cover = BytesIO()
    document = SimpleDocTemplate(
        cover, pagesize=A4, title=f"Annexe {number} — {resource.titre}",
        leftMargin=20 * mm, rightMargin=20 * mm, topMargin=30 * mm, bottomMargin=20 * mm,
    )
    styles = _pdf_styles()
    linked_to = f"Étape {etape.ordre} — {etape.titre}"
    if objectif:
        linked_to += f" · Objectif : {objectif.titre}"
    story = [
        Spacer(1, 45 * mm),
        Paragraph(escape(f"Annexe {number}"), styles["Heading 1"]),
        Paragraph(escape(_clean(resource.titre)), styles["Title"]),
        Paragraph(escape(f"Rattaché à : {linked_to}"), styles["Normal"]),
        Paragraph(escape(f"Fichier d’origine : {resource.fichier.nom_fichier}"), styles["Normal"]),
    ]
    document.build(story)
    cover.seek(0)
    return cover


def _pdf_with_annexes(data):
    main = _main_pdf(data)
    main.seek(0)
    writer = PdfWriter()
    writer.append(PdfReader(main))
    for number, (etape, objectif, resource) in enumerate(data["ressources"], start=1):
        content = bytes(resource.fichier.contenu)
        reader = PdfReader(BytesIO(content), strict=True)
        if reader.is_encrypted or not reader.pages:
            raise ValueError(f"Le support PDF « {resource.titre} » ne peut pas être inclus.")
        cover = _annexe_cover(number, etape, objectif, resource)
        writer.append(PdfReader(cover))
        writer.append(reader, outline_item=f"Annexe {number} — {resource.titre}")
    result = BytesIO()
    writer.write(result)
    result.seek(0)
    return result


def _docx(data):
    document = Document()
    section = document.sections[0]
    section.page_width, section.page_height = Mm(210), Mm(297)
    section.left_margin = section.right_margin = Mm(20)
    section.top_margin = section.bottom_margin = Mm(18)
    footer = section.footer.paragraphs[0]
    footer.add_run("MyJobPilot · Livret personnel et confidentiel · Page ")
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    footer._p.append(field)
    for style, text in _safe_blocks(data):
        document.add_paragraph(text, style)
    for number, (_, _, resource) in enumerate(data["ressources"], start=1):
        pdf_document = pdfium.PdfDocument(bytes(resource.fichier.contenu))
        for page_number in range(len(pdf_document)):
            page = pdf_document[page_number]
            image = page.render(scale=1.35).to_pil()
            image_file = BytesIO()
            image.save(image_file, format="PNG", optimize=True)
            image_file.seek(0)
            document.add_page_break()
            if page_number == 0:
                document.add_heading(f"Annexe {number} — {resource.titre}", level=1)
                if resource.description:
                    document.add_paragraph(resource.description)
                attached_to = f"Étape {resource.etape.ordre} — {resource.etape.titre}"
                if resource.objectif:
                    attached_to += f" · Objectif : {resource.objectif.titre}"
                document.add_paragraph(f"Rattaché à : {attached_to}")
            document.add_picture(image_file, width=Mm(165))
            page.close()
        pdf_document.close()
    output = BytesIO()
    document.save(output)
    output.seek(0)
    return output


def generer_livret(progression, format_fichier):
    """Renvoie un flux DOCX ou PDF; le résultat n'est pas conservé sur disque."""
    if not isinstance(progression, ProgressionParcours):
        raise TypeError("Une progression de parcours est requise.")
    data = _progression_data(progression)
    if format_fichier == "pdf":
        return _pdf_with_annexes(data)
    if format_fichier == "docx":
        return _docx(data)
    raise ValueError("Format de livret non pris en charge.")
