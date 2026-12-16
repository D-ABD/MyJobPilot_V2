# Rétention et purges RGPD

État du code au commit 58e9049. Les durées ci-dessous
sont les valeurs techniques configurées dans `myjobpilot/settings.py`.
Leur justification juridique reste à confirmer par le responsable du traitement.

- `RETENTION_COMPTE_DESACTIVE_JOURS = 1095` : tout compte inactif
  (`is_active=False`) dont la dernière connexion est antérieure à la limite.
  Sans dernière connexion, la date de création sert de référence.
- `RETENTION_COMPTE_NON_VALIDE_JOURS = 180` : comptes élèves
  (`role=eleve`, `is_valide=False`) créés avant la limite. Le filtre ne dépend
  pas de `is_active`. Les comptes déjà sélectionnés comme désactivés ne sont
  pas comptés deux fois.
- `RETENTION_JOURNAL_JOURS = 1095` : entrées de `JournalAction` dont la date
  est antérieure à la limite.

Les commandes `purge_rgpd` et `purge_journal` utilisent une comparaison
stricte (<). Une entrée exactement à la limite reste conservée. Les valeurs
sont exprimées en jours, ce qui peut différer de mois ou années calendaires.

Les options `--dry-run` permettent une simulation. La commande de purge des
comptes supprime les objets liés en cascade selon les modèles et journalise
le motif et l’identifiant du compte. Le journal conserve cet identifiant
jusqu’à sa propre purge.

## Points à arbitrer

- Confirmer les durées et leur base juridique avec le responsable du traitement.
- La date de désactivation n’est pas utilisée. Un élève non validé peut être
  sélectionné même si son compte est désactivé récemment.
- Aucune durée distincte pour les demandes RGPD ou les documents n’est définie
  ici. Leur suppression peut résulter de la suppression du compte.
- La fréquence effective des purges et la durée des sauvegardes restent à
  confirmer chez l’exploitant. Les commandes seules ne planifient pas leur exécution.
