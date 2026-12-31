from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("comptes", "0015_alter_journalaction_action"),
    ]

    operations = [
        migrations.AlterField(
            model_name="journalaction",
            name="action",
            field=models.CharField(
                choices=[
                    ('login', 'Connexion'),
                    ('logout', 'Déconnexion'),
                    ('login_failed', 'Échec de connexion'),
                    ('inscription_soumise', 'Inscription soumise'),
                    ('compte_valide', 'Compte validé'),
                    ('compte_refuse', 'Compte refusé'),
                    ('compte_desactive', 'Compte désactivé'),
                    ('session_invalidee', 'Session invalidée'),
                    ('changement_statut', 'Changement de statut'),
                    ('scope_cree', 'Scope superviseur créé'),
                    ('acces_scope_refuse', 'Accès hors périmètre refusé'),
                    ('action_staff_eleve', 'Action staff sur un élève'),
                    ('changement_centre', 'Changement de centre'),
                    ('document_upload', 'Document téléversé'),
                    ('document_download', 'Document téléchargé'),
                    ('document_supprime', 'Document supprimé'),
                    ('commentaire_cree', 'Commentaire créé'),
                    ('export_rgpd', 'Export RGPD'),
                    ('purge_rgpd', 'Purge RGPD'),
                    ('consentement_modifie', 'Consentement modifié'),
                    ('demande_rgpd_maj', 'Demande RGPD mise à jour'),
                    ('export_csv', 'Export CSV'),
                    ('import_csv', 'Import CSV'),
                    ('tache_cree', 'Tâche créée'),
                    ('tache_terminee', 'Tâche terminée'),
                    ('tache_supprimee', 'Tâche supprimée'),
                    ('relance_email_envoye', 'Email de relance envoyé'),
                    ('objectif_cree', 'Objectif créé'),
                    ('objectif_modifie', 'Objectif modifié'),
                    ('objectif_supprime', 'Objectif supprimé'),
                    ('configuration_fonction_cfa', 'Configuration de fonctionnalité CFA'),
                    ('parcours_supprime_force', 'Suppression forcée d’un parcours'),
                ],
                max_length=40,
                verbose_name="action",
            ),
        ),
    ]
