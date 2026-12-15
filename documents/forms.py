"""Formulaires d'envoi de documents avec limites de taille et de quota."""
from django import forms
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db.models import Sum

from .models import Document, TypeDocument
from .validation import MIME_BY_EXTENSION, sanitize_filename, validate_upload


MO_OCTETS = 1024 * 1024


def _mo(octets):
    return f"{octets / MO_OCTETS:.2f}"


class DocumentUploadForm(forms.Form):
    nom = forms.CharField(
        label="Nom du document",
        max_length=200,
        required=False,
        help_text="Sans nom, le nom du fichier sera utilisé.",
    )
    type = forms.ChoiceField(
        label="Type de document",
        choices=TypeDocument.choices,
        initial=TypeDocument.AUTRE,
    )
    contenu = forms.FileField(label="Fichier")

    def __init__(self, *args, eleve, **kwargs):
        super().__init__(*args, **kwargs)
        self.eleve = eleve

    def clean_nom(self):
        nom = self.cleaned_data["nom"]
        if not nom:
            return ""
        nom = sanitize_filename(nom)
        if len(nom) > 200:
            raise ValidationError("Le nom du document est trop long.")
        return nom

    def clean_contenu(self):
        fichier = self.cleaned_data["contenu"]
        if fichier.size > settings.DOCUMENT_MAX_SIZE_BYTES:
            raise ValidationError(
                "Le fichier dépasse la taille maximale autorisée de 5 Mo."
            )
        self.document_extension = validate_upload(fichier)
        return fichier

    def clean(self):
        cleaned_data = super().clean()
        fichier = cleaned_data.get("contenu")
        if fichier is None or self.eleve is None:
            return cleaned_data

        quota = settings.DOCUMENT_QUOTA_BYTES
        deja_utilise = (
            Document.objects.filter(eleve=self.eleve).aggregate(total=Sum("taille"))["total"]
            or 0
        )
        total_apres_envoi = deja_utilise + fichier.size
        if total_apres_envoi > quota:
            restant = max(0, quota - deja_utilise)
            raise ValidationError(
                "Quota dépassé : "
                f"{_mo(total_apres_envoi)} Mo / {quota // MO_OCTETS} Mo, "
                f"reste {_mo(restant)} Mo."
            )
        return cleaned_data

    def save(self, commit=True):
        if not self.is_valid():
            raise ValueError("Le formulaire doit être valide avant l'enregistrement.")
        fichier = self.cleaned_data["contenu"]
        contenu = fichier.read()
        document = Document(
            eleve=self.eleve,
            nom=self.cleaned_data["nom"] or sanitize_filename(fichier.name)[:200],
            type=self.cleaned_data["type"],
            contenu=contenu,
            taille=len(contenu),
            content_type=MIME_BY_EXTENSION[self.document_extension],
        )
        if commit:
            document.save()
        return document
