from django import forms

from .models import EtapeParcours


class EtapeParcoursForm(forms.ModelForm):
    LIST_FIELDS = ("actions", "questions", "exemples", "checklist", "ressources")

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

    class Meta:
        model = EtapeParcours
        fields = ["titre", "objectif", "actions", "questions", "exemples", "checklist", "ressources"]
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
        from .models import SousEtapeParcours

        model = SousEtapeParcours
        fields = ["titre", "consigne"]
        widgets = {
            "titre": forms.TextInput(attrs={"class": "form-control"}),
            "consigne": forms.Textarea(attrs={"rows": 3, "class": "form-control"}),
        }


class ProgressionEtapeForm(forms.ModelForm):
    class Meta:
        from .models import ReponseEtapeParcours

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
        from .models import ProgressionSousEtape

        model = ProgressionSousEtape
        fields = ["etat", "action_en_cours", "aide_souhaitee", "prochaine_action"]
        widgets = {
            "etat": forms.Select(attrs={"class": "form-select"}),
            "action_en_cours": forms.Textarea(attrs={"rows": 2, "class": "form-control"}),
            "aide_souhaitee": forms.Textarea(attrs={"rows": 2, "class": "form-control"}),
            "prochaine_action": forms.Textarea(attrs={"rows": 2, "class": "form-control"}),
        }
