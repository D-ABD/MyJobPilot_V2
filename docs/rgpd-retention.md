# Rétention et purges RGPD

**Code de référence : `main`, commit de production rapporté `9b44664`.** Les durées ci-dessous sont les paramètres techniques présents dans `myjobpilot/settings.py`; leur justification juridique reste à confirmer par le responsable du traitement.

- `RETENTION_COMPTE_DESACTIVE_JOURS = 1095` : tout compte inactif (`is_active=False`) dont la dernière connexion est antérieure à la limite. Sans dernière connexion, la date de création sert de référence.
- `RETENTION_COMPTE_NON_VALIDE_JOURS = 180` : comptes élèves (`role=eleve`, `is_valide=False`) créés avant la limite. Le filtre ne dépend pas de `is_active`. Les comptes déjà sélectionnés comme désactivés ne sont pas comptés deux fois.
- `RETENTION_JOURNAL_JOURS = 1095` : entrées de `JournalAction` dont la date est antérieure à la limite.

Les commandes `purge_rgpd` et `purge_journal` utilisent une comparaison stricte (<). Une entrée exactement à la limite reste conservée. Les valeurs sont exprimées en jours, ce qui peut différer de mois ou années calendaires.

Les options `--dry-run` permettent une simulation. La commande de purge des comptes supprime les objets liés en cascade selon les modèles et journalise le motif et l’identifiant du compte. Le journal conserve cet identifiant jusqu’à sa propre purge.

## Planification et résultat de production rapporté

Le crontab du compte `myjobpilot` exécute :
- `purge_rgpd` chaque jour à 03:00 UTC ;
- `purge_journal` chaque jour à 04:00 UTC.

Les tâches utilisent le dépôt `/srv/apps/myjobpilot/app`, le Python `/srv/apps/myjobpilot/venv/bin/python` et écrivent dans `/srv/apps/myjobpilot/logs/cron_rgpd.log` et `cron_journal.log`. Les logs du 26/12 rapportés par l’exploitant indiquent zéro compte purgé et zéro entrée de journal supprimée. Cela confirme une exécution sans suppression ce jour-là ; cela ne prouve pas à lui seul la qualité juridique des durées ni toutes les exécutions antérieures.

## Points à arbitrer

- Confirmer les durées et leur base juridique avec le responsable du traitement.
- La date de désactivation n’est pas utilisée. Un élève non validé peut être sélectionné même si son compte a été désactivé récemment.
- Aucune durée distincte pour les demandes RGPD ou les documents n’est définie ici. Leur suppression peut résulter de la suppression du compte.
- Les horloges, sorties et erreurs doivent être surveillées ; le compte rendu d’une exécution sans suppression ne remplace pas l’examen régulier des journaux.
