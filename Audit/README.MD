# Audits techniques — MyJobPilot V2

## État courant

Le statut courant du projet et les dernières informations de production rapportées sont maintenus dans [STATUS.md](STATUS.md). Ce fichier est la référence pour l’état d’avancement. Les rapports ci-dessous sont des pièces historiques attachées à une date et à un commit : ils ne décrivent pas nécessairement la branche ou le VPS actuels.

## Rapports conservés

- [Audit initial](audit_myjobpilot_v2_13dec_23H20.txt) — audit statique sur la baseline `ea9089f`, 13/12/2026.
- [Rapport de vérification du plan](rapport_verification_plan_myjobpilot_v2_20261214_00h21.txt) — HEAD `9d0aac3`, 14/12/2026.
- [Plan d’action validé](plan_action_myjobpilot_v2_20261214_01h21_VALIDE.txt) — cadre du 14/12/2026 ; historique de la planification, pas le statut présent.
- [Audit de déploiement VPS](audit_V2_DEPLOIEMENT_VPS.md) — compte rendu historique de la mise en production initiale. Il contient des chemins et tâches qui ont changé depuis.

Ces documents sont gardés pour la traçabilité. Les commandes ou chemins figurant dans un ancien rapport ne constituent pas une procédure actuelle. Utiliser les runbooks et vérifier le système avant une intervention.

## Mesures Phase 0 — résultats historiques du 14/12/2026

Les quatre mesures ont été exécutées sur la baseline `f5d7e47`. Elles ne doivent pas être présentées comme des résultats actuels.

- [Couverture](mesures_20261214_coverage.txt) — L0.1, 559 tests à la date du relevé.
- [pip-audit](mesures_20261214_pip_audit.txt) — L0.2, avis connus à la date du scan ; le code et les dépendances ont évolué depuis.
- [Gitleaks](mesures_20261214_gitleaks.txt) — L0.3, périmètre et références visibles au moment du scan seulement.
- [Django check --deploy](mesures_20261214_check_deploy.txt) — L0.4, configuration de l’époque ; ne remplace pas un contrôle de production actuel.

La CI actuelle est définie dans `.github/workflows/ci.yml`. Elle exécute pip-audit, `manage.py check`, les tests avec couverture, les tests de rotation de sauvegardes et le seuil de couverture configuré. Consulter le résultat CI du commit examiné au lieu d’inférer la réussite depuis une ancienne mesure.

## Confidentialité

- Ne jamais versionner un secret, fichier `.env`, dump, donnée personnelle ou rapport brut contenant des valeurs détectées.
- Les scans de secrets ne certifient ni les secrets de production ni les versions ajoutées après le scan.
- Avant de publier un nouveau rapport, expurger les identifiants et relire le contenu manuellement.
- Les chemins d’infrastructure publiés sont des repères documentaires, pas des identifiants d’accès.

## Référence opérationnelle

Voir [STATUS.md](STATUS.md), [l’architecture VPS](../docs/vps/ARCHITECTURE.md), [les planifications](../docs/vps/SCHEDULES.md), [le runbook de déploiement](../docs/runbooks/deploy.md) et [la procédure de sauvegarde/restauration](../docs/runbooks/backup_postgresql.md).
