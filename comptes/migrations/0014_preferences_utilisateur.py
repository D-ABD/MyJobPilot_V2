from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("comptes", "0013_administration_centre"),
    ]

    operations = [
        migrations.AddField(
            model_name="utilisateur",
            name="theme_preference",
            field=models.CharField(
                choices=[("system", "Suivre l’appareil"), ("light", "Clair"), ("dark", "Sombre")],
                default="system",
                max_length=8,
                verbose_name="thème d’affichage",
            ),
        ),
        migrations.AddField(
            model_name="utilisateur",
            name="notifications_prospection",
            field=models.BooleanField(
                default=True,
                help_text="Autorise les notifications in-app liées aux prospections et relances.",
                verbose_name="notifications de suivi des démarches",
            ),
        ),
        migrations.AddField(
            model_name="utilisateur",
            name="notifications_gamification",
            field=models.BooleanField(
                default=True,
                help_text="Autorise les notifications in-app liées aux badges et à la progression.",
                verbose_name="notifications de gamification",
            ),
        ),
    ]
