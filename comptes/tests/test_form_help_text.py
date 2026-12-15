"""Vérifie l'échappement des aides dans le champ de formulaire partagé."""
from django import forms
from django.template.loader import render_to_string
from django.test import SimpleTestCase


class FormHelpTextRenderingTests(SimpleTestCase):
    def render_help_text(self, help_text):
        form = forms.Form()
        form.fields["exemple"] = forms.CharField(help_text=help_text)
        return render_to_string("partials/_form_field.html", {"field": form["exemple"]})

    def test_html_inoffensif_est_affiche_comme_texte(self):
        html = self.render_help_text("<strong>Conseil</strong>")

        self.assertIn("&lt;strong&gt;Conseil&lt;/strong&gt;", html)
        self.assertNotIn("<strong>Conseil</strong>", html)

    def test_balises_malveillantes_sont_echappees(self):
        html = self.render_help_text('<script>alert(1)</script><img src=x onerror=alert(1)>')

        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html)
        self.assertIn("&lt;img", html)
        self.assertNotIn("<script>", html)
        self.assertNotIn("<img", html)

    def test_texte_simple_reste_lisible(self):
        html = self.render_help_text("Conseil : saisissez votre nom.")

        self.assertIn("Conseil : saisissez votre nom.", html)
