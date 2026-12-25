# Préparer la migration MyJobPilot vers /srv/apps

## Statut

Ce document prépare une migration future. Il ne modifie aucun chemin de production et ne constitue pas une autorisation de déploiement.

L’instantané VPS analysé date du 24 décembre 2026. Refaire les contrôles de chemins, montages, propriétaires, permissions et configurations chargées sur le VPS au début de l’intervention.

## Architecture cible

Conserver RAP_APP sous son emplacement actuel et installer MyJobPilot à côté :

```text
/srv/apps/
├── myjobpilot/
│   ├── app/       # dépôt Git MyJobPilot_V2
│   ├── venv/      # nouvel environnement Python
│   ├── logs/
│   └── shared/    # seulement si un stockage persistant local est confirmé
└── rap_app/       # ne pas déplacer
    ├── app/
    ├── venv/
    ├── logs/
    └── shared/media/
```

Conserver `/home/myjobpilot` comme home du compte de service. Ne pas déplacer PostgreSQL, les sauvegardes, les configurations protégées ou les programmes système :

- `/var/lib/postgresql/`
- `/var/backups/myjobpilot-v2/`
- `/etc/myjobpilot-v2/`
- `/etc/systemd/system/`
- `/etc/nginx/`
- `/usr/local/bin/`, `/usr/local/sbin/`, `/usr/local/libexec/`
- `/srv/backups/rap_app/`
- `/var/www/rap_app_front/`

## Dépendance Python à rendre reproductible

L’instantané indique Gunicorn 27.0.1 dans l’environnement MyJobPilot alors que `requirements.txt` ne le déclare pas. Le contrôle direct effectué sur le VPS le 24 décembre 2026 confirme `Version: 27.0.1`. La dépendance est maintenant ajoutée sous forme épinglée à `requirements.txt`. Ne pas mettre à niveau les autres dépendances dans le même chantier.

Avant migration, vérifier que l’installation des dépendances correspond bien au mode de déploiement.

## Chemins MyJobPilot à coordonner

La bascule devra traiter l’ensemble de ces références dans une même intervention :

| Composant | Chemin actuel | Cible |
|---|---|---|
| Dépôt et code | `/home/myjobpilot/MyJobPilot_V2` | `/srv/apps/myjobpilot/app` |
| Virtualenv | `/home/myjobpilot/MyJobPilot_V2/venv` | recréé dans `/srv/apps/myjobpilot/venv` |
| Gunicorn | ancien virtualenv | nouveau virtualenv |
| Journaux Django/cron | dans le dépôt | `/srv/apps/myjobpilot/logs/` |
| Sources statiques | `app/static/` | `app/static/` |
| Statics collectés | `app/staticfiles/` | `app/staticfiles/` pour la première migration |
| Service systemd | `myjobpilot_v2.service` | garder son nom, changer ses chemins |
| Site Nginx | `myjobpilot_v2` | garder le site, mettre à jour l’alias statique |
| Cron du compte `myjobpilot` | ancien dépôt et virtualenv | mettre à jour les deux commandes et journaux |
| Script de déploiement | chemins absolus actuels | mettre à jour la source versionnée avant bascule |
| Marqueur de commit et verrou | `/home/myjobpilot/` | conserver initialement, gérer la première bascule explicitement |

Le script `scripts/deploy-remote.sh` utilise actuellement le chemin du dépôt, un virtualenv relatif à `$PWD`, ainsi qu’un marqueur de commit dans le home. Une adaptation limitée à systemd serait incomplète. Les workflows GitHub et le lanceur local de déploiement doivent rester cohérents avec la version de ce script.

Le virtualenv ne doit pas être déplacé : plusieurs lanceurs contiennent son ancien chemin absolu. Le reconstruire au nouvel emplacement.

## Prérequis avant toute bascule

1. Vérifier les unités systemd réellement chargées, leurs éventuels drop-ins et les processus actifs.
2. Confirmer les montages et l’espace disponible sous `/srv/apps`.
3. Confirmer les versions Python, Django, Gunicorn et des dépendances installées.
4. Vérifier comment la configuration de production est chargée sans afficher ni copier les secrets dans un rapport.
5. Confirmer le stockage des documents téléversés et des autres données persistantes.
6. Confirmer les propriétaires, groupes, modes, ACL et accès de traversée nécessaires à `myjobpilot` et `www-data`.
7. Confirmer une sauvegarde et une restauration récente des données réellement nécessaires.
8. Geler les déploiements automatiques pendant la préparation de la bascule.

## Préparation en parallèle

- Créer la nouvelle arborescence sans toucher à l’ancienne.
- Récupérer une révision Git validée dans `app/`.
- Recréer le virtualenv à sa destination finale depuis les dépendances épinglées.
- Transférer les configurations sensibles par un canal protégé, sans les committer ni les afficher.
- Créer les journaux avec des permissions privées.
- Préparer les fichiers statiques de la nouvelle installation.
- Garder le nouveau service isolé pendant les tests : port temporaire disponible, base de test séparée, aucun envoi de courriel, aucune purge et aucune tâche cron de production.
- Ne pas tester avec des écritures sur la base de production.

## Bascule et retour arrière

Réserver une fenêtre de maintenance, même si l’interruption attendue est courte.

1. Confirmer que sauvegardes, purges et déploiements ne sont pas en cours.
2. Conserver l’ancienne installation, son virtualenv et ses configurations intacts.
3. Mettre à jour ensemble le script de déploiement versionné, systemd, l’alias Nginx, les tâches cron et la gestion du marqueur de commit.
4. Valider les configurations avant rechargement.
5. Basculer MyJobPilot seulement ; laisser RAP_APP en service.
6. Vérifier le backend local, le domaine public, l’authentification, les documents, les statiques et les journaux.
7. Vérifier les deux tâches cron au cycle suivant avant de considérer la migration achevée.
8. Maintenir l’ancienne installation disponible pendant une période de validation.

Préparer un retour arrière qui restaure les anciens chemins dans systemd, Nginx et cron, puis relance l’ancien service et son ancien virtualenv. Ne pas restaurer automatiquement une base SQL : un changement de chemin ne justifie pas une restauration de données.

## Protection RAP_APP à préserver

La configuration installée `/etc/nginx/sites-available/rap_app.conf` contient une règle `internal` pour `/media/cerfa_remplis/`. Les modèles Nginx présents dans le dépôt RAP_APP et dans les anciennes copies n’ont pas cette règle.

Ne pas remplacer ni régénérer la configuration RAP_APP pendant cette migration. Vérifier après le rechargement de Nginx que les deux sites répondent et que la protection des CERFA est toujours effective.

## Validation finale

- `myjobpilot_v2.service` actif, avec son nouveau `WorkingDirectory` et le nouveau Gunicorn.
- Le site MyJobPilot répond correctement en HTTPS.
- Le site RAP_APP et son API restent fonctionnels.
- La règle de protection des CERFA est présente et testée.
- Les fichiers statiques sont lisibles par Nginx sans droits d’écriture inutiles.
- Les sauvegardes, la rotation, l’envoi hebdomadaire et les deux cron MyJobPilot sont toujours configurés et réussissent.
- Le prochain déploiement GitHub utilise bien les nouveaux chemins et le marqueur de déploiement n’empêche pas la première bascule.

Aucune modification de base de données ni de schéma n’est prévue dans ce chantier.
