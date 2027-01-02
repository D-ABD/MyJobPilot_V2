"""Livret de fin de parcours, synthétique et orienté vers l'autonomie."""

import re
from io import BytesIO
from xml.sax.saxutils import escape

import pypdfium2 as pdfium
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm
from pypdf import PdfReader, PdfWriter
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer

from django.utils import timezone

from .models import ProgressionParcours, TentativeQCM


def _clean(value):
    text = "" if value is None else str(value)
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]", "", text)


def _date(value):
    if not value:
        return "Non renseignée"
    return timezone.localtime(value).strftime("%d/%m/%Y")


def _items(value):
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    if isinstance(value, str) and value.strip():
        return [line.strip() for line in value.splitlines() if line.strip()]
    return []


def _reponse_label(etape, key):
    try:
        index = int(key)
    except (TypeError, ValueError):
        return f"Élément {key}"
    questions = etape.questions if isinstance(etape.questions, list) else []
    if 0 <= index < len(questions):
        question = questions[index]
        if isinstance(question, str):
            return question
        if isinstance(question, dict):
            return question.get("question") or question.get("titre") or f"Élément {index + 1}"
    return f"Élément {index + 1}"


def _progression_data(progression):
    etapes = []
    resources = []
    total_valides_qcm = 0
    total_objectifs_qcm = 0
    for etape in progression.version.etapes.prefetch_related(
        "sous_etapes", "objectifs__questions_qcm",
        "objectifs__supports_pedagogiques__fichier",
        "supports_pedagogiques__fichier",
    ).all():
        reponse = progression.reponses_etapes.filter(etape=etape).first()
        if reponse:
            progresses = {
                item.objectif_id: item
                for item in reponse.progressions_objectifs.all()
            }
            sub_progresses = {
                item.sous_etape_id: item
                for item in reponse.progressions_sous_etapes.all()
            }
        else:
            progresses, sub_progresses = {}, {}

        objectifs = []
        for objectif in etape.objectifs.all():
            progression_objectif = progresses.get(objectif.pk)
            has_qcm = objectif.questions_qcm.exists()
            has_attempt = bool(
                progression_objectif
                and TentativeQCM.objects.filter(
                    progression_objectif=progression_objectif,
                ).exists()
            )
            valide = bool(
                progression_objectif
                and TentativeQCM.objects.filter(
                    progression_objectif=progression_objectif,
                    est_validee=True,
                ).exists()
            )
            objectifs.append({
                "objectif": objectif,
                "valide": valide,
                "a_qcm": has_qcm,
                "tentee": has_attempt,
                "auto_evaluation": (
                    progression_objectif.get_auto_evaluation_display()
                    if progression_objectif and progression_objectif.auto_evaluation
                    else ""
                ),
            })
            if has_qcm:
                total_objectifs_qcm += 1
                total_valides_qcm += int(valide)
            for resource in objectif.supports_pedagogiques.select_related("fichier").filter(
                inclure_livret_final=True
            ):
                resources.append((etape, objectif, resource))
        etapes.append({
            "etape": etape,
            "reponse": reponse,
            "objectifs": objectifs,
            "sub_progresses": sub_progresses,
        })
        resources.extend(
            (etape, None, resource)
            for resource in etape.supports_pedagogiques.select_related("fichier").filter(
                inclure_livret_final=True
            )
        )
    return {
        "progression": progression,
        "etapes": etapes,
        "ressources": resources,
        "total_valides_qcm": total_valides_qcm,
        "total_objectifs_qcm": total_objectifs_qcm,
        "etapes_terminees": sum(
            item["reponse"] is not None
            and item["reponse"].etat == item["reponse"].Etat.TERMINEE
            for item in etapes
        ),
    }


def _blocks(data):
    progression = data["progression"]
    version = progression.version
    eleve = progression.stagiaire
    est_terminee = progression.statut == ProgressionParcours.Statut.TERMINEE
    yield "Title", (
        "Mon livret de fin de parcours"
        if est_terminee
        else "Mon point d’étape de parcours"
    )
    yield "Normal", f"{_clean(eleve.get_full_name() or eleve.username)} · {_clean(version.centre.nom)}"
    yield "Normal", f"{_clean(version.parcours.nom)} · version {version.numero}"
    if est_terminee:
        yield "Normal", (
            f"Parcours terminé le {_date(progression.date_fin)} · "
            f"Document préparé le {timezone.localdate():%d/%m/%Y}"
        )
    else:
        yield "Normal", f"Parcours en cours · Document préparé le {timezone.localdate():%d/%m/%Y}"
    yield "Normal", (
        "Ce livret garde une trace de ton accompagnement et rassemble des repères "
        "pour poursuivre après le parcours."
    )

    yield "Heading 1", "Mon parcours"
    yield "Normal", (
        f"{data['etapes_terminees']} étape(s) terminée(s) sur {len(data['etapes'])}."
    )
    if data["total_objectifs_qcm"]:
        yield "Normal", (
            f"{data['total_valides_qcm']} compétence(s) validée(s) sur "
            f"{data['total_objectifs_qcm']} évaluée(s) par QCM."
        )
    for item in data["etapes"]:
        etape, reponse = item["etape"], item["reponse"]
        status = reponse.get_etat_display() if reponse else "À faire"
        yield "Heading 2", f"{etape.ordre}. {_clean(etape.titre)} — {status}"
        if item["objectifs"]:
            yield "Normal", "Compétences travaillées :"
            for obj in item["objectifs"]:
                if obj["valide"]:
                    state = "Validée par QCM"
                elif obj["a_qcm"] and obj["tentee"]:
                    state = "À consolider"
                elif obj["a_qcm"]:
                    state = "À évaluer"
                else:
                    state = "Non évaluée par QCM"
                detail = f"{_clean(obj['objectif'].titre)} — {state}"
                if obj["auto_evaluation"]:
                    detail += f" · Autoévaluation : {obj['auto_evaluation']}"
                yield "Bullet", detail
        if reponse and reponse.auto_evaluation:
            yield "Normal", f"Mon autoévaluation : {reponse.get_auto_evaluation_display()}"

    yield "Heading 1", "Mes outils et productions"
    has_outputs = False
    for item in data["etapes"]:
        etape, reponse = item["etape"], item["reponse"]
        if not reponse or not isinstance(reponse.reponses, dict):
            continue
        outputs = [
            (key, value) for key, value in reponse.reponses.items()
            if isinstance(value, (str, int, float)) and str(value).strip()
        ]
        if not outputs:
            continue
        has_outputs = True
        yield "Heading 2", _clean(etape.titre)
        for key, value in outputs:
            yield "Label", _clean(_reponse_label(etape, key))
            yield "Normal", _clean(value)
    if not has_outputs:
        yield "Normal", "Aucune production personnelle n’est enregistrée dans ce parcours."

    yield "Heading 1", "Pour continuer après le parcours"
    has_followup = False
    for item in data["etapes"]:
        etape, reponse = item["etape"], item["reponse"]
        advice = _items(etape.conseils_apres_parcours)
        avoid = _items(etape.erreurs_a_eviter)
        checklist = _items(etape.checklist)
        next_actions = []
        if reponse and reponse.prochaine_action.strip():
            next_actions.append(reponse.prochaine_action.strip())
        for sub in etape.sous_etapes.all():
            state = item["sub_progresses"].get(sub.pk)
            if state and state.prochaine_action.strip():
                next_actions.append(f"{sub.titre} : {state.prochaine_action.strip()}")
        if not advice and not avoid and not checklist and not next_actions:
            continue
        has_followup = True
        yield "Heading 2", _clean(etape.titre)
        if advice:
            yield "Label", "Repères à retenir"
            for entry in advice:
                yield "Bullet", _clean(entry)
        if avoid:
            yield "Label", "Points de vigilance"
            for entry in avoid:
                yield "Bullet", _clean(entry)
        if checklist:
            yield "Label", "Ma check-list"
            for entry in checklist:
                yield "Bullet", _clean(entry)
        if next_actions:
            yield "Label", "Mes prochaines actions"
            for entry in next_actions:
                yield "Bullet", _clean(entry)
    if not has_followup:
        yield "Normal", (
            "Aucun conseil de continuation ni aucune prochaine action n’a été renseigné "
            "pour ce parcours."
        )

    if data["ressources"]:
        yield "Heading 1", "Ressources à conserver"
        yield "Normal", "Les supports sélectionnés par le CFA sont joints à la fin du livret."
        for number, (etape, objectif, resource) in enumerate(data["ressources"], start=1):
            attached_to = f"{etape.titre}"
            if objectif:
                attached_to += f" · {objectif.titre}"
            yield "Heading 2", f"Annexe {number} — {_clean(resource.titre)}"
            if resource.description:
                yield "Normal", _clean(resource.description)
            yield "Normal", f"À retrouver dans : {_clean(attached_to)}"
            yield "Normal", f"Fichier : {_clean(resource.fichier.nom_fichier)}"


def _safe_blocks(data):
    for style, text in _blocks(data):
        yield style, _clean(text)

def _styles():
    return {
        "Title": ParagraphStyle("livret_title", fontName="Helvetica-Bold", fontSize=22, leading=27, textColor="#163659", spaceAfter=8),
        "Heading 1": ParagraphStyle("livret_h1", fontName="Helvetica-Bold", fontSize=16, leading=20, textColor="#145c67", spaceBefore=14, spaceAfter=6, keepWithNext=True),
        "Heading 2": ParagraphStyle("livret_h2", fontName="Helvetica-Bold", fontSize=12, leading=16, textColor="#163659", spaceBefore=9, spaceAfter=4, keepWithNext=True),
        "Label": ParagraphStyle("livret_label", fontName="Helvetica-Bold", fontSize=10.5, leading=14, spaceBefore=5, spaceAfter=2, keepWithNext=True),
        "Normal": ParagraphStyle("livret_body", fontName="Helvetica", fontSize=10.5, leading=14, spaceAfter=4, wordWrap="CJK"),
        "Bullet": ParagraphStyle("livret_bullet", fontName="Helvetica", fontSize=10.5, leading=14, leftIndent=12, firstLineIndent=-8, bulletIndent=0, spaceAfter=3, wordWrap="CJK"),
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
        title="Mon livret de fin de parcours",
        leftMargin=20 * mm,
        rightMargin=20 * mm,
        topMargin=18 * mm,
        bottomMargin=20 * mm,
    )
    styles = _styles()
    story = []
    for style, text in _safe_blocks(data):
        if style == "Bullet":
            story.append(Paragraph("• " + escape(text).replace("\n", "<br/>"), styles[style]))
        else:
            story.append(Paragraph(escape(text).replace("\n", "<br/>"), styles[style]))
    doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    output.seek(0)
    return output


def _annexe_cover(number, etape, objectif, resource):
    cover = BytesIO()
    document = SimpleDocTemplate(
        cover, pagesize=A4, title=f"Annexe {number} — {resource.titre}",
        leftMargin=20 * mm, rightMargin=20 * mm, topMargin=30 * mm, bottomMargin=20 * mm,
    )
    linked_to = etape.titre
    if objectif:
        linked_to += f" · {objectif.titre}"
    styles = _styles()
    story = [
        Spacer(1, 45 * mm),
        Paragraph(escape(f"Annexe {number}"), styles["Heading 1"]),
        Paragraph(escape(_clean(resource.titre)), styles["Title"]),
        Paragraph(escape(f"À retrouver dans : {linked_to}"), styles["Normal"]),
        Paragraph(escape(f"Fichier d’origine : {resource.fichier.nom_fichier}"), styles["Normal"]),
    ]
    document.build(story)
    cover.seek(0)
    return cover


def _pdf(data):
    writer = PdfWriter()
    writer.append(PdfReader(_main_pdf(data)))
    for number, (etape, objectif, resource) in enumerate(data["ressources"], start=1):
        content = bytes(resource.fichier.contenu)
        reader = PdfReader(BytesIO(content), strict=True)
        if reader.is_encrypted or not reader.pages:
            raise ValueError(f"Le support PDF « {resource.titre} » ne peut pas être inclus.")
        writer.append(PdfReader(_annexe_cover(number, etape, objectif, resource)))
        writer.append(reader, outline_item=f"Annexe {number} — {resource.titre}")
    output = BytesIO()
    writer.write(output)
    output.seek(0)
    return output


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
        if style == "Bullet":
            document.add_paragraph(text, "List Bullet")
        else:
            document.add_paragraph(text, style)
    for number, (etape, objectif, resource) in enumerate(data["ressources"], start=1):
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
                linked_to = etape.titre
                if objectif:
                    linked_to += f" · {objectif.titre}"
                document.add_paragraph(f"À retrouver dans : {linked_to}")
            document.add_picture(image_file, width=Mm(165))
            page.close()
        pdf_document.close()
    output = BytesIO()
    document.save(output)
    output.seek(0)
    return output


def generer_livret(progression, format_fichier, *, autoriser_progression_en_cours=False):
    """Renvoie le livret final, ou un point d’étape réservé au staff, en mémoire."""
    if not isinstance(progression, ProgressionParcours):
        raise TypeError("Une progression de parcours est requise.")
    statuts_autorises = {ProgressionParcours.Statut.TERMINEE}
    if autoriser_progression_en_cours:
        statuts_autorises.add(ProgressionParcours.Statut.EN_COURS)
    if progression.statut not in statuts_autorises:
        raise ValueError("Le livret final ou point d’étape n’est pas disponible pour ce statut.")
    data = _progression_data(progression)
    if format_fichier == "pdf":
        return _pdf(data)
    if format_fichier == "docx":
        return _docx(data)
    raise ValueError("Format de livret non pris en charge.")
