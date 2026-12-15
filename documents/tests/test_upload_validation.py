"""Tests de validation des formats et noms de documents."""
from io import BytesIO
from zipfile import ZipFile

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase

from documents.forms import DocumentUploadForm
from documents.tests.fixtures import JPEG_IMAGE, PDF_MINIMAL, png_image, word_document
from documents.validation import (
    MIME_BY_EXTENSION,
    OLE_SIGNATURE,
    download_filename,
    sanitize_filename,
    validate_upload,
)


def office_zip(entries):
    buffer = BytesIO()
    with ZipFile(buffer, "w") as archive:
        for name, content in entries.items():
            archive.writestr(name, content)
    return buffer.getvalue()


def sample_files():
    return {
        "pdf": PDF_MINIMAL,
        "jpg": JPEG_IMAGE,
        "jpeg": JPEG_IMAGE,
        "png": png_image(),
        "doc": word_document(),
        "docx": office_zip({
            "[Content_Types].xml": (
                b'<Types><Override PartName="/word/document.xml" ContentType="'
                b'application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
                b'</Types>'
            ),
            "word/document.xml": b"<document/>",
        }),
        "odt": office_zip({
            "mimetype": b"application/vnd.oasis.opendocument.text",
            "content.xml": b"<document/>",
        }),
    }


class DocumentValidationTests(SimpleTestCase):
    def test_formats_autorises_et_mime_determine_par_le_contenu(self):
        for extension, content in sample_files().items():
            with self.subTest(extension=extension):
                upload = SimpleUploadedFile(
                    f"CV.{extension}", content, content_type="application/octet-stream"
                )
                self.assertEqual(validate_upload(upload), extension)
                self.assertEqual(upload.tell(), 0)
                form = DocumentUploadForm(
                    {"nom": "CV", "type": "cv"}, {"contenu": upload}, eleve=None
                )
                self.assertTrue(form.is_valid(), form.errors)
                document = form.save(commit=False)
                self.assertEqual(document.content_type, MIME_BY_EXTENSION[extension])
                self.assertEqual(document.contenu, content)

    def test_extensions_interdites_et_mime_mensonger(self):
        for name in ("script.exe", "script.sh", "page.php", "notes.txt"):
            with self.subTest(name=name):
                upload = SimpleUploadedFile(name, PDF_MINIMAL, content_type="application/pdf")
                with self.assertRaises(ValidationError):
                    validate_upload(upload)

    def test_signature_incorrecte_fichier_vide_ou_malforme(self):
        cases = (
            ("fichier.pdf", b"MZ\x90\x00"),
            ("vide.pdf", b""),
            ("tronque.pdf", b"%PDF-1.7\n"),
            ("image.png", b"not a png"),
            ("image.jpg", b"\xff\xd8\xffincomplet"),
            ("document.doc", OLE_SIGNATURE + b"\x00" * 504),
            ("document.docx", office_zip({"content.xml": b"<x/>"})),
            ("document.odt", office_zip({"mimetype": b"application/zip"})),
        )
        for name, content in cases:
            with self.subTest(name=name):
                upload = SimpleUploadedFile(name, content, content_type="application/pdf")
                with self.assertRaises(ValidationError):
                    validate_upload(upload)

    def test_noms_rejetes_et_nom_assaini(self):
        for name in ("../../etc/passwd", r"dir\CV.pdf", "a..b.pdf", ".cache.pdf", "a\r\nb.pdf"):
            with self.subTest(name=name):
                with self.assertRaises(ValidationError):
                    sanitize_filename(name)
        self.assertNotIn("<script>", sanitize_filename('CV"<script>.pdf'))

    def test_nom_unique_et_longueur_maximale(self):
        name = "É" * 200 + ".pdf"
        premier = download_filename(name, "application/pdf", 1)
        second = download_filename(name, "application/pdf", 2)
        self.assertLessEqual(len(premier), 100)
        self.assertTrue(premier.endswith(".pdf"))
        self.assertNotEqual(premier, second)
        self.assertEqual(premier, download_filename(name, "application/pdf", 1))
