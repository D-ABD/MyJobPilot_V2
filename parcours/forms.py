from django import forms
from django.conf import settings
from django.core.exceptions import ValidationError

from documents.models import Document
from documents.validation import validate_upload

from .models import (
    EtapeParcours,
    ParcoursCentre,
    ObjectifParcours,
    QuestionQCM,
    ProgressionSousEtape,
    ReponseEtapeParcours,
    SousEtapeParcours,
)


class ParcoursCentreForm(forms.ModelForm):
    class Meta:
        model = ParcoursCentre
        fields = ["nom", "description"]
        widgets = {
            "nom": forms.TextInput(attrs={"class": "form-control", "maxlength": 160}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3, "maxlength": 1200}),
        }

    def clean_nom(self):
        nom = self.cleaned_data["nom"].strip()
        parcours = ParcoursCentre.objects.filter(
            centre=self.instance.centre, nom__iexact=nom
        ).exclude(pk=self.instance.pk)
        if parcours.exists():
            raise forms.ValidationError("Un parcours de ce nom existe déjà dans ce centre.")
        return nom


class EtapeParcoursForm(forms.ModelForm):
    LIST_FIELDS = ("actions", "questions", "exemples", "checklist", "ressources", "conseils_apres_parcours", "erreurs_a_eviter")

    actions = forms.CharField(
        required=False,
        label="Actions",
        widget=forms.Textarea(attrs={"rows": 5, "class": "form-control"}),
        help_text="Une action par ligne.",
    )
    questions = forms.CharField(
        required=False,
        label="Questions et exercices",
        widget=forms.Textarea(attrs={"rows": 6, "class": "form-control"}),
        help_text="Une question ou un exercice par ligne.",
    )
    exemples = forms.CharField(
        required=False,
        label="Exemples",
        widget=forms.Textarea(attrs={"rows": 5, "class": "form-control"}),
        help_text="Un exemple par ligne.",
    )
    checklist = forms.CharField(
        required=False,
        label="Checklist",
        widget=forms.Textarea(attrs={"rows": 5, "class": "form-control"}),
        help_text="Un point à vérifier par ligne.",
    )
    ressources = forms.CharField(
        required=False,
        label="Ressources",
        widget=forms.Textarea(attrs={"rows": 5, "class": "form-control"}),
        help_text="Une ressource par ligne.",
    )
    conseils_apres_parcours = forms.CharField(
        required=False,
        label="Conseils pour continuer après le parcours",
        widget=forms.Textarea(attrs={"rows": 4, "class": "form-control"}),
        help_text="Un conseil court par ligne, affiché dans le livret final.",
    )
    erreurs_a_eviter = forms.CharField(
        required=False,
        label="Erreurs à éviter après le parcours",
        widget=forms.Textarea(attrs={"rows": 4, "class": "form-control"}),
        help_text="Un point de vigilance par ligne, affiché dans le livret final.",
    )

    class Meta:
        model = EtapeParcours
        fields = ["titre", "objectif", "actions", "questions", "exemples", "checklist", "ressources", "conseils_apres_parcours", "erreurs_a_eviter"]
        widgets = {
            "titre": forms.TextInput(attrs={"class": "form-control"}),
            "objectif": forms.Textarea(attrs={"rows": 4, "class": "form-control"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.is_bound and self.instance and self.instance.pk:
            for field in self.LIST_FIELDS:
                values = getattr(self.instance, field) or []
                self.initial[field] = "\n".join(str(value) for value in values)

    def clean(self):
        cleaned = super().clean()
        for field in self.LIST_FIELDS:
            text = cleaned.get(field) or ""
            cleaned[field] = [line.strip() for line in text.splitlines() if line.strip()]
        return cleaned



class EtapePersonnaliseeForm(forms.Form):
    titre = forms.CharField(
        label="Titre de l’étape",
        max_length=160,
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    objectif = forms.CharField(
        label="Objectif",
        widget=forms.Textarea(attrs={"rows": 4, "class": "form-control"}),
    )


class SousEtapeContenuForm(forms.ModelForm):
    class Meta:
        model = SousEtapeParcours
        fields = ["titre", "consigne"]
        widgets = {
            "titre": forms.TextInput(attrs={"class": "form-control"}),
            "consigne": forms.Textarea(attrs={"rows": 3, "class": "form-control"}),
        }


class ProgressionEtapeForm(forms.ModelForm):
    class Meta:
        model = ReponseEtapeParcours
        fields = ["etat", "auto_evaluation", "demande_aide", "detail_aide", "prochaine_action"]
        widgets = {
            "etat": forms.Select(attrs={"class": "form-select"}),
            "auto_evaluation": forms.Select(attrs={"class": "form-select"}),
            "demande_aide": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "detail_aide": forms.Textarea(attrs={"rows": 3, "class": "form-control"}),
            "prochaine_action": forms.Textarea(attrs={"rows": 2, "class": "form-control"}),
        }


class ProgressionSousEtapeForm(forms.ModelForm):
    class Meta:
        model = ProgressionSousEtape
        fields = ["etat", "action_en_cours", "aide_souhaitee", "prochaine_action"]
        widgets = {
            "etat": forms.Select(attrs={"class": "form-select"}),
            "action_en_cours": forms.Textarea(attrs={"rows": 2, "class": "form-control"}),
            "aide_souhaitee": forms.Textarea(attrs={"rows": 2, "class": "form-control"}),
            "prochaine_action": forms.Textarea(attrs={"rows": 2, "class": "form-control"}),
        }


class ObjectifParcoursForm(forms.ModelForm):
    sous_etapes = forms.CharField(
        required=False,
        label="Sous-étapes à cocher",
        widget=forms.Textarea(attrs={"rows": 5, "class": "form-control"}),
        help_text="Une sous-étape par ligne.",
    )

    class Meta:
        model = ObjectifParcours
        fields = ["titre", "competence", "contenu", "exemple", "sous_etapes"]
        widgets = {
            "titre": forms.TextInput(attrs={"class": "form-control"}),
            "competence": forms.Textarea(attrs={"rows": 3, "class": "form-control"}),
            "contenu": forms.Textarea(attrs={"rows": 5, "class": "form-control"}),
            "exemple": forms.Textarea(attrs={"rows": 4, "class": "form-control"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.is_bound and self.instance and self.instance.pk:
            self.initial["sous_etapes"] = "\n".join(self.instance.sous_etapes or [])

    def clean_sous_etapes(self):
        return [line.strip() for line in (self.cleaned_data.get("sous_etapes") or "").splitlines() if line.strip()]


class QuestionQCMForm(forms.ModelForm):
    choix = forms.CharField(
        label="Propositions de réponse",
        widget=forms.Textarea(attrs={"rows": 4, "class": "form-control"}),
        help_text="Une proposition par ligne. Numérote ensuite la bonne réponse ci-dessous.",
    )
    bonne_reponse = forms.IntegerField(
        label="Numéro de la bonne réponse",
        min_value=1,
        widget=forms.NumberInput(attrs={"class": "form-control", "min": 1}),
    )

    class Meta:
        model = QuestionQCM
        fields = ["texte", "choix", "bonne_reponse", "explication"]
        widgets = {
            "texte": forms.Textarea(attrs={"rows": 3, "class": "form-control"}),
            "explication": forms.Textarea(attrs={"rows": 3, "class": "form-control"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.is_bound and self.instance and self.instance.pk:
            self.initial["choix"] = "\n".join(self.instance.choix or [])

    def clean_choix(self):
        values = [line.strip() for line in (self.cleaned_data.get("choix") or "").splitlines() if line.strip()]
        if len(values) < 2:
            raise forms.ValidationError("Ajoute au moins deux propositions.")
        return values

    def clean(self):
        cleaned = super().clean()
        choices = cleaned.get("choix") or []
        correct = cleaned.get("bonne_reponse")
        if correct is not None and correct > len(choices):
            self.add_error("bonne_reponse", "Le numéro doit correspondre à une proposition existante.")
        return cleaned


class RessourcePedagogiqueForm(forms.Form):
    titre = forms.CharField(
        label="Titre du support",
        max_length=180,
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )
    description = forms.CharField(
        label="Description",
        required=False,
        widget=forms.Textarea(attrs={"rows": 3, "class": "form-control"}),
    )
    ordre = forms.IntegerField(
        label="Ordre d’affichage",
        min_value=1,
        max_value=32767,
        widget=forms.NumberInput(attrs={"class": "form-control", "min": 1}),
        help_text="Les PDF sont affichés du plus petit numéro au plus grand.",
    )
    fichier = forms.FileField(
        label="PDF",
        widget=forms.ClearableFileInput(
            attrs={"accept": ".pdf,application/pdf", "class": "form-control"}
        ),
        help_text="PDF valide, 5 Mo maximum.",
    )
    telechargeable = forms.BooleanField(
        label="Autoriser le stagiaire à télécharger ce PDF pendant le parcours",
        required=False,
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"}),
    )
    inclure_livret_final = forms.BooleanField(
        label="Joindre ce PDF au livret remis en fin de parcours",
        required=False,
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"}),
    )

    def clean_titre(self):
        return self.cleaned_data["titre"].strip()

    def clean_fichier(self):
        fichier = self.cleaned_data["fichier"]
        if fichier.size > settings.DOCUMENT_MAX_SIZE_BYTES:
            raise ValidationError("Le PDF dépasse la taille maximale autorisée de 5 Mo.")
        extension = validate_upload(fichier)
        if extension != "pdf":
            raise ValidationError("Seuls les fichiers PDF sont acceptés.")
        return fichier


class AideEtapeForm(forms.ModelForm):
    class Meta:
        model = ReponseEtapeParcours
        fields = ["demande_aide", "detail_aide"]
        widgets = {
            "demande_aide": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "detail_aide": forms.Textarea(attrs={"rows": 3, "class": "form-control"}),
        }


class ConfigurationLivretFinalForm(forms.ModelForm):
    RUBRIQUES = (
        ("synthese", "Page de garde et synthèse du parcours"),
        ("competences", "Tableau des compétences et validations"),
        ("outils", "Productions et outils du stagiaire"),
        ("continuer", "Repères et plan d’action pour continuer"),
        ("supports", "Supports pédagogiques du CFA marqués pour le livret"),
    )

    rubriques = forms.MultipleChoiceField(
        label="Rubriques du livret",
        choices=RUBRIQUES,
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )
    documents = forms.ModelMultipleChoiceField(
        label="Documents personnels à joindre",
        queryset=Document.objects.none(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
        help_text=(
            "Les PDF et images seront intégrés au DOCX/PDF. Les fichiers bureautiques "
            "seront ajoutés à l’archive ZIP avec le livret."
        ),
    )

    class Meta:
        from .models import ConfigurationLivretFinal

        model = ConfigurationLivretFinal
        fields = ["rubriques", "documents"]

    def __init__(self, *args, progression, **kwargs):
        from documents.models import Document

        super().__init__(*args, **kwargs)
        self.progression = progression
        self.fields["documents"].queryset = Document.objects.filter(
            eleve_id=progression.stagiaire_id
        ).defer("contenu").order_by("nom", "pk")
        if not self.is_bound and not self.instance.pk:
            self.initial.setdefault(
                "rubriques",
                ["synthese", "competences", "outils", "continuer", "supports"],
            )

    def clean_documents(self):
        documents = self.cleaned_data["documents"]
        if any(document.eleve_id != self.progression.stagiaire_id for document in documents):
            raise forms.ValidationError("Un document doit appartenir au stagiaire de cette progression.")
        return documents
