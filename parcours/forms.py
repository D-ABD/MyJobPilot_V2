from django import forms

from .models import EtapeParcours


class EtapeParcoursForm(forms.ModelForm):
    actions = forms.JSONField(required=False, widget=forms.Textarea(attrs={"rows": 5, "class": "form-control"}))
    questions = forms.JSONField(required=False, widget=forms.Textarea(attrs={"rows": 6, "class": "form-control"}))
    exemples = forms.JSONField(required=False, widget=forms.Textarea(attrs={"rows": 5, "class": "form-control"}))
    checklist = forms.JSONField(required=False, widget=forms.Textarea(attrs={"rows": 5, "class": "form-control"}))
    ressources = forms.JSONField(required=False, widget=forms.Textarea(attrs={"rows": 5, "class": "form-control"}))

    class Meta:
        model = EtapeParcours
        fields = ["titre", "objectif", "actions", "questions", "exemples", "checklist", "ressources"]
        widgets = {
            "titre": forms.TextInput(attrs={"class": "form-control"}),
            "objectif": forms.Textarea(attrs={"rows": 4, "class": "form-control"}),
        }

    def clean(self):
        cleaned = super().clean()
        for field in ("actions", "questions", "exemples", "checklist", "ressources"):
            if cleaned.get(field) is None:
                cleaned[field] = []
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
