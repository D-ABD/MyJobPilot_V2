# Audits techniques — MyJobPilot V2

## Portée et limites

Les audits techniques sont des évaluations statiques du code et des documents
disponibles au commit indiqué. Ils ne constituent pas une certification de sécurité. Ils ne constituent pas
une mesure de couverture, une preuve de déploiement réussi ni un avis de
conformité RGPD.

Les mesures Phase 0 ci-dessous sont des résultats d’outils exécutés à leur
date et au commit de référence précisés. Elles ne décrivent pas nécessairement
l’état courant de la branche. En particulier, le résultat de
`check --deploy` précède les changements de configuration L1.5 et ne remplace
pas un nouveau contrôle de la configuration de staging.

## Chaîne de traçabilité

1. [Audit initial](audit_myjobpilot_v2_13dec_23H20.txt) — audit statique,
   baseline `ea9089f`, 13/12/2026.
2. [Rapport de vérification](rapport_verification_plan_myjobpilot_v2_20261214_00h21.txt)
   — vérification du plan contre le code, HEAD `9d0aac3`, 14/12/2026.
3. [Plan d’action corrigé](plan_action_myjobpilot_v2_20261214_01h21_VALIDE.txt)
   — cadre validé le 14/12/2026. Chaque lot nécessite sa validation individuelle.
4. Les quatre mesures L0.1 à L0.4 suivent ci-dessous. Elles ont été exécutées
   le 14/12/2026 sur la baseline `f5d7e47`.

## Mesures Phase 0

- [mesures_20261214_coverage.txt](mesures_20261214_coverage.txt) — L0.1.
  559 tests exécutés avec succès, couverture globale 95 % sur 8 508 statements,
  397 non couverts. Il s’agit du résultat mesuré à la baseline, pas d’une
  couverture actuelle garantie.
- [mesures_20261214_pip_audit.txt](mesures_20261214_pip_audit.txt) — L0.2.
  Cinq entrées signalées, quatre identifiants distincts dans deux paquets.
  Deux avis HIGH à impact réel concernaient DRF à cette date. Les lots suivants
  ont mis à jour DRF en 3.18.2 et python-dotenv en 1.2.2. Le résultat historique
  ne remplace pas un nouveau scan des dépendances.
- [mesures_20261214_gitleaks.txt](mesures_20261214_gitleaks.txt) — L0.3.
  Zéro alerte sur six commits et toutes les références visibles via `--all`
  au moment du scan. Ce résultat ne certifie pas les secrets du serveur ni
  les commits ajoutés après le scan.
- [mesures_20261214_check_deploy.txt](mesures_20261214_check_deploy.txt) —
  L0.4. Code de sortie 0 et aucun avertissement Django à la baseline
  `f5d7e47`. Rejouer le contrôle sur la configuration effective du staging.

## Confidentialité et conservation

- Ne jamais versionner de secret, fichier `.env`, dump de base, donnée
  personnelle, rapport brut Gitleaks ou répertoire HTML de couverture volumineux.
- Les rapports bruts Gitleaks restent hors Git. Ne jamais copier leurs valeurs
  détectées dans une issue, un commit ou un résumé.
- Seuls des rapports expurgés peuvent être commités. Vérifier les sorties et
  retirer les identifiants, valeurs sensibles et données personnelles avant
  archivage.
- Chaque nouveau plan ou rapport indique sa date et son commit de référence.
- Le scan Gitleaks historique à zéro alerte ne garantit pas l’absence de secret
  dans les changements ultérieurs. Relancer le scan lorsque le périmètre Git
  change de façon importante.

## Emplacement

Les rapports et mesures de ce dépôt sont rangés dans `Audit/`. Le plan d’action
emploie parfois le chemin `docs/audits/` pour cet emplacement documentaire ;
le dossier réellement présent dans le dépôt est `Audit/`.

## Étapes suivantes

La suite du plan couvre la Phase 3 de durcissement et la Phase 4 de répétition
préproduction. La Phase 4 ne s’ouvre qu’après J1. Le jalon J4 est le contrôle
bloquant avant tout déploiement en production. Voir le plan d’action pour les
lots, dépendances et critères de passage.
