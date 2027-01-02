"""Livret de fin de parcours, sélectionné par progression et remis au stagiaire."""

import re
import zipfile
from io import BytesIO
from pathlib import PurePath
from xml.sax.saxutils import escape

import pypdfium2 as pdfium
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor
from pypdf import PdfReader, PdfWriter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image as ReportLabImage,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from django.utils import timezone

from .models import ConfigurationLivretFinal, ProgressionParcours, TentativeQCM

SECTIONS_PAR_DEFAUT = ["synthese", "competences", "outils", "continuer", "supports"]
IMAGE_TYPES = {"image/png", "image/jpeg"}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg"}
BINARY_TYPES = {
    "application/msword", "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/vnd.oasis.opendocument.text",
}


def _clean(value):
    text = "" if value is None else str(value)
    return re.sub(r"[\\x00-\\x08\\x0b\\x0c\\x0e-\\x1f\\ufffe\\uffff]", "", text)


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


def _configuration(progression):
    config = ConfigurationLivretFinal.objects.filter(progression=progression).first()
    if config:
        rubriques = config.rubriques if isinstance(config.rubriques, list) else []
        return config, set(rubriques)
    return None, set(SECTIONS_PAR_DEFAUT)


def _progression_data(progression):
    configuration, rubriques = _configuration(progression)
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
                and TentativeQCM.objects.filter(progression_objectif=progression_objectif).exists()
            )
            valide = bool(
                progression_objectif
                and TentativeQCM.objects.filter(
                    progression_objectif=progression_objectif, est_validee=True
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
            "etape": etape, "reponse": reponse, "objectifs": objectifs,
            "sub_progresses": sub_progresses,
        })
        resources.extend(
            (etape, None, resource)
            for resource in etape.supports_pedagogiques.select_related("fichier").filter(
                inclure_livret_final=True
            )
        )
    selected_documents = list(configuration.documents.all()) if configuration else []
    return {
        "progression": progression,
        "etapes": etapes,
        "ressources": resources if "supports" in rubriques else [],
        "documents": selected_documents,
        "rubriques": rubriques,
        "total_valides_qcm": total_valides_qcm,
        "total_objectifs_qcm": total_objectifs_qcm,
        "etapes_terminees": sum(
            item["reponse"] is not None
            and item["reponse"].etat == item["reponse"].Etat.TERMINEE
            for item in etapes
        ),
    }


def _competence_rows(data):
    rows = []
    for item in data["etapes"]:
        for obj in item["objectifs"]:
            objective = obj["objectif"]
            if obj["valide"]:
                state = "Validée par QCM (seuil de 70 %)"
            elif obj["a_qcm"] and obj["tentee"]:
                state = "À consolider"
            elif obj["a_qcm"]:
                state = "Non validée"
            else:
                state = "Non évaluée par QCM"
            rows.append([
                _clean(item["etape"].titre),
                _clean(objective.competence or objective.titre),
                _clean(obj["auto_evaluation"] or "—"),
                state,
            ])
    return rows


def _document_format(document):
    mime = (getattr(document, "content_type", "") or "").lower()
    suffix = PurePath(document.nom).suffix.lower()
    if mime == "application/pdf" or suffix == ".pdf":
        return "pdf"
    if mime in IMAGE_TYPES or suffix in IMAGE_EXTENSIONS:
        return "image"
    return "original"


def _blocks(data):
    progression = data["progression"]
    for item in data["etapes"]:
        etape, reponse = item["etape"], item["reponse"]
        if "outils" in data["rubriques"] and reponse and isinstance(reponse.reponses, dict):
            outputs = [
                (key, value) for key, value in reponse.reponses.items()
                if isinstance(value, (str, int, float)) and str(value).strip()
            ]
            if outputs:
                yield "Heading 2", _clean(etape.titre)
                for key, value in outputs:
                    yield "Label", _clean(_reponse_label(etape, key))
                    yield "Normal", _clean(value)

    if "continuer" in data["rubriques"]:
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
            for label, entries in (
                ("Repères à retenir", advice),
                ("Points de vigilance", avoid),
                ("Ma check-list", checklist),
                ("Mes prochaines actions", next_actions),
            ):
                if entries:
                    yield "Label", label
                    for entry in entries:
                        yield "Bullet", _clean(entry)
        if not has_followup:
            yield "Normal", "Aucun conseil de continuation ni aucune prochaine action n’a été renseigné."

    if "supports" in data["rubriques"] and data["ressources"]:
        yield "Heading 1", "Supports pédagogiques sélectionnés"
        yield "Normal", "Les supports du CFA sélectionnés pour ce parcours sont joints en annexe."
        for number, (etape, objectif, resource) in enumerate(data["ressources"], start=1):
            attached_to = etape.titre + (f" · {objectif.titre}" if objectif else "")
            yield "Heading 2", f"Support {number} — {_clean(resource.titre)}"
            if resource.description:
                yield "Normal", _clean(resource.description)
            yield "Normal", f"À retrouver dans : {_clean(attached_to)}"

    if data["documents"]:
        yield "Heading 1", "Documents personnels joints"
        yield "Normal", (
            "Les PDF et images sont intégrés aux annexes. Les documents bureautiques "
            "sont conservés dans le dossier ZIP fourni avec le livret."
        )
        for document in data["documents"]:
            yield "Bullet", _clean(document.nom)


def _styles():
    return {
        "Title": ParagraphStyle("livret_title", fontName="Helvetica-Bold", fontSize=25, leading=31, textColor="#163659", spaceAfter=12, alignment=1),
        "CoverSubtitle": ParagraphStyle("livret_cover_subtitle", fontName="Helvetica", fontSize=15, leading=20, textColor="#145c67", alignment=1, spaceAfter=10),
        "Heading 1": ParagraphStyle("livret_h1", fontName="Helvetica-Bold", fontSize=16, leading=20, textColor="#145c67", spaceBefore=14, spaceAfter=6, keepWithNext=True),
        "Heading 2": ParagraphStyle("livret_h2", fontName="Helvetica-Bold", fontSize=12, leading=16, textColor="#163659", spaceBefore=9, spaceAfter=4, keepWithNext=True),
        "Label": ParagraphStyle("livret_label", fontName="Helvetica-Bold", fontSize=10.5, leading=14, spaceBefore=5, spaceAfter=2, keepWithNext=True),
        "Normal": ParagraphStyle("livret_body", fontName="Helvetica", fontSize=10.5, leading=14, spaceAfter=4, wordWrap="CJK"),
        "Bullet": ParagraphStyle("livret_bullet", fontName="Helvetica", fontSize=10.5, leading=14, leftIndent=12, firstLineIndent=-8, bulletIndent=0, spaceAfter=3, wordWrap="CJK"),
        "Table": ParagraphStyle("livret_table", fontName="Helvetica", fontSize=8.5, leading=11, wordWrap="CJK"),
        "TableHead": ParagraphStyle("livret_table_head", fontName="Helvetica-Bold", fontSize=8.5, leading=11, textColor=colors.white, wordWrap="CJK"),
    }


def _cover_story(data):
    progression = data["progression"]
    version = progression.version
    eleve = progression.stagiaire
    centre = version.centre
    styles = _styles()
    return [
        Spacer(1, 34 * mm),
        Paragraph("LIVRET DE FIN DE PARCOURS", styles["CoverSubtitle"]),
        Spacer(1, 7 * mm),
        Paragraph(escape(_clean(version.parcours.nom)), styles["Title"]),
        Paragraph(escape(_clean(eleve.get_full_name() or eleve.username)), styles["CoverSubtitle"]),
        Spacer(1, 10 * mm),
        Paragraph(escape(_clean(centre.nom)), styles["Heading 2"]),
        Paragraph(f"Version {version.numero}", styles["Normal"]),
        Paragraph(f"Parcours terminé le {_date(progression.date_fin)}", styles["Normal"]),
        Paragraph(f"Livret préparé le {timezone.localdate():%d/%m/%Y}", styles["Normal"]),
        Spacer(1, 28 * mm),
        Paragraph(
            "Une trace de vos compétences validées, de vos productions et des ressources choisies pour la suite.",
            styles["CoverSubtitle"],
        ),
        PageBreak(),
    ]


def _story(data):
    styles = _styles()
    story = _cover_story(data)
    if "synthese" in data["rubriques"]:
        story.extend([
            Paragraph("Mon parcours", styles["Heading 1"]),
            Paragraph(
                f"{data['etapes_terminees']} étape(s) terminée(s) sur {len(data['etapes'])}.",
                styles["Normal"],
            ),
        ])
        if data["total_objectifs_qcm"]:
            story.append(Paragraph(
                f"{data['total_valides_qcm']} compétence(s) validée(s) par QCM sur "
                f"{data['total_objectifs_qcm']} évaluée(s).",
                styles["Normal"],
            ))
    if "competences" in data["rubriques"]:
        story.append(Paragraph("Mes compétences", styles["Heading 1"]))
        rows = [[
            Paragraph("Étape", styles["TableHead"]),
            Paragraph("Compétence travaillée", styles["TableHead"]),
            Paragraph("Autoévaluation", styles["TableHead"]),
            Paragraph("Validation", styles["TableHead"]),
        ]]
        for row in _competence_rows(data):
            rows.append([Paragraph(escape(str(value)), styles["Table"]) for value in row])
        if len(rows) == 1:
            rows.append([Paragraph("Aucune compétence n’est configurée.", styles["Table"])] + [
                Paragraph("", styles["Table"]) for _ in range(3)
            ])
        table = Table(rows, colWidths=[35 * mm, 67 * mm, 34 * mm, 34 * mm], repeatRows=1)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#163659")),
            ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#cbd5df")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f3f7fa")]),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(table)
        story.append(Spacer(1, 5 * mm))
    if "outils" in data["rubriques"]:
        story.append(Paragraph("Mes productions et outils", styles["Heading 1"]))
        before = len(story)
        for style, text in _blocks(data):
            if style in {"Heading 2", "Label", "Normal", "Bullet"} and text not in {
                "Aucun conseil de continuation ni aucune prochaine action n’a été renseigné."
            }:
                if style == "Heading 2" and any(
                    item["etape"].titre == text for item in data["etapes"]
                ):
                    # Heading 2 is emitted here only for non-empty learner productions.
                    pass
                story.append(Paragraph(
                    ("• " if style == "Bullet" else "") + escape(_clean(text)).replace("\n", "<br/>"),
                    styles[style],
                ))
        if len(story) == before:
            story.append(Paragraph("Aucune production personnelle n’est enregistrée.", styles["Normal"]))
    if "continuer" in data["rubriques"]:
        story.append(Paragraph("Pour continuer après le parcours", styles["Heading 1"]))
        follow_story = []
        # _blocks emits tools first; keep only the follow-up material between its marker and supports.
        active = False
        for style, text in _blocks(data):
            if style == "Heading 2" and active is False:
                active = True
            if active and style in {"Heading 2", "Label", "Normal", "Bullet"}:
                if text == "Aucun conseil de continuation ni aucune prochaine action n’a été renseigné.":
                    follow_story.append(Paragraph(escape(text), styles["Normal"]))
                elif style == "Heading 2":
                    follow_story.append(Paragraph(escape(text), styles[style]))
                elif style == "Label":
                    follow_story.append(Paragraph(escape(text), styles[style]))
                elif style in {"Bullet", "Normal"}:
                    follow_story.append(Paragraph(
                        ("• " if style == "Bullet" else "") + escape(text).replace("\n", "<br/>"),
                        styles[style],
                    ))
            if style == "Heading 1" and text == "Supports pédagogiques sélectionnés":
                break
        # The preceding parser can encounter tools headings first; build continuation directly.
        follow_story = []
        has_followup = False
        for item in data["etapes"]:
            etape, reponse = item["etape"], item["reponse"]
            entries = [
                ("Repères à retenir", _items(etape.conseils_apres_parcours)),
                ("Points de vigilance", _items(etape.erreurs_a_eviter)),
                ("Ma check-list", _items(etape.checklist)),
            ]
            actions = []
            if reponse and reponse.prochaine_action.strip():
                actions.append(reponse.prochaine_action.strip())
            for sub in etape.sous_etapes.all():
                state = item["sub_progresses"].get(sub.pk)
                if state and state.prochaine_action.strip():
                    actions.append(f"{sub.titre} : {state.prochaine_action.strip()}")
            entries.append(("Mes prochaines actions", actions))
            if not any(values for _, values in entries):
                continue
            has_followup = True
            follow_story.append(Paragraph(escape(_clean(etape.titre)), styles["Heading 2"]))
            for label, values in entries:
                if values:
                    follow_story.append(Paragraph(label, styles["Label"]))
                    for value in values:
                        follow_story.append(Paragraph("• " + escape(_clean(value)), styles["Bullet"]))
        if not has_followup:
            follow_story.append(Paragraph("Aucun conseil de continuation ni aucune prochaine action n’a été renseigné.", styles["Normal"]))
        story.extend(follow_story)
    if "supports" in data["rubriques"] and data["ressources"]:
        story.append(Paragraph("Supports pédagogiques sélectionnés", styles["Heading 1"]))
        for number, (_, _, resource) in enumerate(data["ressources"], start=1):
            story.append(Paragraph(f"{number}. {escape(_clean(resource.titre))}", styles["Normal"]))
    if data["documents"]:
        story.append(Paragraph("Documents personnels joints", styles["Heading 1"]))
        for document in data["documents"]:
            story.append(Paragraph("• " + escape(_clean(document.nom)), styles["Bullet"]))
    return story


def _footer(canvas, document):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#506174"))
    canvas.drawString(20 * mm, 12 * mm, "MyJobPilot · Livret personnel et confidentiel")
    canvas.drawRightString(190 * mm, 12 * mm, f"Page {document.page}")
    canvas.restoreState()


def _main_pdf(data):
    output = BytesIO()
    doc = SimpleDocTemplate(
        output,
        pagesize=A4,
        title="Mon livret de fin de parcours",
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=17 * mm,
        bottomMargin=20 * mm,
    )
    doc.build(_story(data), onFirstPage=_footer, onLaterPages=_footer)
    output.seek(0)
    return output


def _image_pdf_page(document):
    output = BytesIO()
    image = ReportLabImage(BytesIO(bytes(document.contenu)))
    image._restrictSize(170 * mm, 245 * mm)
    doc = SimpleDocTemplate(output, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=20 * mm, bottomMargin=20 * mm)
    doc.build([Paragraph(escape(_clean(document.nom)), _styles()["Heading 2"]), Spacer(1, 5 * mm), image])
    output.seek(0)
    return output


def _pdf(data):
    writer = PdfWriter()
    writer.append(PdfReader(_main_pdf(data)))
    annexes = []
    for _, _, resource in data["ressources"]:
        annexes.append((resource.titre, bytes(resource.fichier.contenu), "application/pdf"))
    for document in data["documents"]:
        if _document_format(document) in {"pdf", "image"}:
            annexes.append((document.nom, bytes(document.contenu), _document_format(document)))
    for title, content, kind in annexes:
        if kind == "image":
            reader = PdfReader(_image_pdf_page(type("Attachment", (), {"nom": title, "contenu": content})()))
        else:
            reader = PdfReader(BytesIO(content), strict=True)
            if reader.is_encrypted:
                raise ValueError(f"Le document « {title} » est chiffré et ne peut pas être intégré.")
        if not reader.pages:
            raise ValueError(f"Le document « {title} » ne contient aucune page.")
        writer.append(reader, outline_item=f"Annexe — {title}")
    output = BytesIO()
    writer.write(output)
    output.seek(0)
    return output


def _add_docx_pdf_pages(document, name, content):
    pdf_document = pdfium.PdfDocument(content)
    for page_number in range(len(pdf_document)):
        page = pdf_document[page_number]
        rendered = page.render(scale=1.35).to_pil()
        image_file = BytesIO()
        rendered.save(image_file, format="PNG", optimize=True)
        image_file.seek(0)
        document.add_page_break()
        if page_number == 0:
            document.add_heading(f"Annexe — {name}", level=1)
        document.add_picture(image_file, width=Mm(165))
        page.close()
    pdf_document.close()


def _docx(data):
    document = Document()
    section = document.sections[0]
    section.page_width, section.page_height = Mm(210), Mm(297)
    section.left_margin = section.right_margin = Mm(18)
    section.top_margin = section.bottom_margin = Mm(18)
    footer = section.footer.paragraphs[0]
    footer.add_run("MyJobPilot · Livret personnel et confidentiel · Page ")
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    footer._p.append(field)

    title = document.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("LIVRET DE FIN DE PARCOURS")
    run.bold, run.font.size, run.font.color.rgb = True, Pt(22), RGBColor(22, 54, 89)
    subtitle = document.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run(data["progression"].version.parcours.nom)
    run.bold, run.font.size, run.font.color.rgb = True, Pt(18), RGBColor(20, 92, 103)
    student = document.add_paragraph()
    student.alignment = WD_ALIGN_PARAGRAPH.CENTER
    student.add_run(data["progression"].stagiaire.get_full_name() or data["progression"].stagiaire.username)
    document.add_paragraph(f"{data['progression'].version.centre.nom} · version {data['progression'].version.numero}")
    document.add_paragraph(f"Parcours terminé le {_date(data['progression'].date_fin)}")
    document.add_paragraph(f"Livret préparé le {timezone.localdate():%d/%m/%Y}")
    document.add_paragraph("Une trace de vos compétences validées, de vos productions et des ressources choisies pour la suite.")
    document.add_page_break()

    if "synthese" in data["rubriques"]:
        document.add_heading("Mon parcours", level=1)
        document.add_paragraph(f"{data['etapes_terminees']} étape(s) terminée(s) sur {len(data['etapes'])}.")
        if data["total_objectifs_qcm"]:
            document.add_paragraph(f"{data['total_valides_qcm']} compétence(s) validée(s) par QCM sur {data['total_objectifs_qcm']} évaluée(s).")
    if "competences" in data["rubriques"]:
        document.add_heading("Mes compétences", level=1)
        table = document.add_table(rows=1, cols=4)
        table.style = "Light Shading Accent 1"
        for cell, label in zip(table.rows[0].cells, ("Étape", "Compétence travaillée", "Autoévaluation", "Validation")):
            cell.text = label
        for row in _competence_rows(data):
            cells = table.add_row().cells
            for cell, value in zip(cells, row):
                cell.text = value
        if not _competence_rows(data):
            cells = table.add_row().cells
            cells[0].merge(cells[-1]).text = "Aucune compétence n’est configurée."
    if "outils" in data["rubriques"]:
        document.add_heading("Mes productions et outils", level=1)
        has_outputs = False
        for item in data["etapes"]:
            reponse = item["reponse"]
            if not reponse or not isinstance(reponse.reponses, dict):
                continue
            outputs = [
                (key, value) for key, value in reponse.reponses.items()
                if isinstance(value, (str, int, float)) and str(value).strip()
            ]
            if outputs:
                has_outputs = True
                document.add_heading(item["etape"].titre, level=2)
                for key, value in outputs:
                    document.add_paragraph(_reponse_label(item["etape"], key), style="Heading 3")
                    document.add_paragraph(_clean(value))
        if not has_outputs:
            document.add_paragraph("Aucune production personnelle n’est enregistrée.")
    if "continuer" in data["rubriques"]:
        document.add_heading("Pour continuer après le parcours", level=1)
        has_followup = False
        for item in data["etapes"]:
            etape, reponse = item["etape"], item["reponse"]
            entries = [
                ("Repères à retenir", _items(etape.conseils_apres_parcours)),
                ("Points de vigilance", _items(etape.erreurs_a_eviter)),
                ("Ma check-list", _items(etape.checklist)),
            ]
            actions = []
            if reponse and reponse.prochaine_action.strip():
                actions.append(reponse.prochaine_action.strip())
            for sub in etape.sous_etapes.all():
                state = item["sub_progresses"].get(sub.pk)
                if state and state.prochaine_action.strip():
                    actions.append(f"{sub.titre} : {state.prochaine_action.strip()}")
            entries.append(("Mes prochaines actions", actions))
            if any(values for _, values in entries):
                has_followup = True
                document.add_heading(etape.titre, level=2)
                for label, values in entries:
                    if values:
                        document.add_paragraph(label, style="Heading 3")
                        for value in values:
                            document.add_paragraph(_clean(value), style="List Bullet")
        if not has_followup:
            document.add_paragraph("Aucun conseil de continuation ni aucune prochaine action n’a été renseigné.")
    if data["ressources"] or data["documents"]:
        document.add_heading("Documents et annexes", level=1)
    for _, _, resource in data["ressources"]:
        _add_docx_pdf_pages(document, resource.titre, bytes(resource.fichier.contenu))
    for learner_doc in data["documents"]:
        kind = _document_format(learner_doc)
        if kind == "pdf":
            _add_docx_pdf_pages(document, learner_doc.nom, bytes(learner_doc.contenu))
        elif kind == "image":
            document.add_page_break()
            document.add_heading(learner_doc.nom, level=1)
            document.add_picture(BytesIO(bytes(learner_doc.contenu)), width=Mm(165))
        else:
            document.add_paragraph(
                f"{learner_doc.nom} : original inclus dans le dossier ZIP du livret."
            )
    output = BytesIO()
    document.save(output)
    output.seek(0)
    return output


def generer_livret(progression, format_fichier, *, autoriser_progression_en_cours=False):
    """Renvoie le livret final, ou un point d’étape staff, en mémoire."""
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


def generer_dossier_livret(progression):
    """Archive DOCX/PDF et originaux des documents sélectionnés, en mémoire."""
    if not isinstance(progression, ProgressionParcours) or progression.statut != ProgressionParcours.Statut.TERMINEE:
        raise ValueError("Le dossier complet est réservé à une progression terminée.")
    data = _progression_data(progression)
    output = BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("livret-final.pdf", _pdf(data).getvalue())
        archive.writestr("livret-final.docx", _docx(data).getvalue())
        used_names = set()
        for index, document in enumerate(data["documents"], start=1):
            original = PurePath(document.nom).name or f"document-{index}"
            safe = re.sub(r"[^A-Za-z0-9._-]+", "_", original).strip("._") or f"document-{index}"
            filename = safe
            counter = 2
            while filename.casefold() in used_names:
                stem, suffix = PurePath(safe).stem, PurePath(safe).suffix
                filename = f"{stem}-{counter}{suffix}"
                counter += 1
            used_names.add(filename.casefold())
            archive.writestr(f"documents-originaux/{filename}", bytes(document.contenu))
    output.seek(0)
    return output
