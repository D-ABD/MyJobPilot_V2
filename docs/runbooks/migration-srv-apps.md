# Migration MyJobPilot vers /srv/apps

## État et portée

Cette procédure prépare une migration de chemins de production. Elle n’a encore modifié aucun fichier du VPS. Ne pas lancer le workflow de déploiement ni déplacer l’installation actuelle avant la fenêtre de bascule.

La branche de migration met à jour `scripts/deploy-remote.sh` vers la nouvelle arborescence. Ce script refuse de continuer tant que le service systemd ne pointe pas lui aussi vers le nouvel emplacement.

## État vérifié sur le VPS le 25 décembre 2026

Les contrôles ont confirmé :

- Le service `myjobpilot_v2` tourne sous `myjobpilot:www-data`.
- `WorkingDirectory`, Gunicorn et le dépôt actifs sont dans `/home/myjobpilot/MyJobPilot_V2`.
- Gunicorn utilise 3 workers. Conserver ses autres arguments actuels lors du changement de chemin.
- Le compte SSH `DEPLOY_USER` configuré pour le déploiement est `myjobpilot`.
- Aucun `EnvironmentFile` systemd n’est déclaré. Un fichier `.env` existe dans le dépôt et `myjobpilot/settings.py` le charge depuis `BASE_DIR/.env`.
- Nginx sert les statiques depuis `/home/myjobpilot/MyJobPilot_V2/staticfiles/` et transmet les requêtes à `127.0.0.1:8002`.
- Deux tâches cron du compte `myjobpilot` sont planifiées à 03 h et 04 h. Elles utilisent l’ancien virtualenv et écrivent dans `logs/cron_rgpd.log` et `logs/cron_journal.log`.
- Les documents utilisateur sont stockés en `BinaryField` dans PostgreSQL. Aucun dossier média local n’est à transférer.
- `/srv/apps` appartient à `abd:abd`, mode 0755; RAP_APP est déjà sous `/srv/apps/rap_app`. Ne pas modifier RAP_APP ni les permissions du parent.
- Le contrôle disque a indiqué 39 Go disponibles. Refaire le contrôle juste avant la migration.

Aucun secret n’a été lu ou affiché.

La commande Gunicorn active a été relevée intégralement :

```text
/home/myjobpilot/MyJobPilot_V2/venv/bin/gunicorn --workers 3 --bind 127.0.0.1:8002 myjobpilot.wsgi:application
```

La commande cible doit conserver exactement les mêmes arguments :

```text
/srv/apps/myjobpilot/venv/bin/gunicorn --workers 3 --bind 127.0.0.1:8002 myjobpilot.wsgi:application
```

## Préparation parallèle vérifiée le 25 décembre 2026

La nouvelle installation est présente sous `/srv/apps/myjobpilot`, toujours sans être utilisée par le service actif :

- Clone `main` propre à `851dbb1`, détenu par `myjobpilot`.
- Python 3.12.3; dépendances installées, dont Gunicorn 27.0.1.
- `manage.py check` réussi; `collectstatic` a copié 163 fichiers.
- `www-data` peut lire un fichier statique de la nouvelle installation.
- Le fichier `.env` copié est détenu par `myjobpilot`, mode 0600. Aucun `LOG_FILE` n’y est défini.
- Les contrôles après préparation confirment toujours le service actif sur l’ancien chemin et le site HTTPS en HTTP 200.

## Arborescence cible

```text
/srv/apps/
├── myjobpilot/                 # propriétaire myjobpilot
│   ├── app/                    # clone Git MyJobPilot_V2
│   │   ├── .env                # copie privée, jamais committée
│   │   └── staticfiles/        # généré par collectstatic
│   ├── venv/                   # nouvel environnement Python 3.12
│   └── logs/
└── rap_app/                    # inchangé
```

Conserver `/home/myjobpilot` comme home du compte et y garder le verrou et le marqueur de déploiement. Garder les données PostgreSQL, sauvegardes et configurations système à leurs emplacements actuels. Ne pas créer de dossier `shared/media` pour MyJobPilot : les documents sont dans la base.

## Correspondance des chemins

| Élément | Actuel | Cible |
|---|---|---|
| Dépôt Django | `/home/myjobpilot/MyJobPilot_V2` | `/srv/apps/myjobpilot/app` |
| Virtualenv | `/home/myjobpilot/MyJobPilot_V2/venv` | `/srv/apps/myjobpilot/venv`, recréé |
| Fichier privé `.env` | `/home/myjobpilot/MyJobPilot_V2/.env` | `/srv/apps/myjobpilot/app/.env`, mode 0600 |
| Journaux cron | `.../logs/cron_*.log` | `/srv/apps/myjobpilot/logs/cron_*.log` |
| Gunicorn / systemd | ancien virtualenv et répertoire | nouveau virtualenv et `app/` |
| Alias statique Nginx | ancien `staticfiles/` | `/srv/apps/myjobpilot/app/staticfiles/` |
| Proxy Nginx | `127.0.0.1:8002` | inchangé |
| Marqueur et verrou de déploiement | `/home/myjobpilot/` | inchangés |

Le code versionné utilise `BASE_DIR` pour les templates et fichiers statiques. Le script de déploiement de la branche cible explicitement `/srv/apps/myjobpilot/app` et `/srv/apps/myjobpilot/venv`. Il vérifie aussi que systemd pointe vers ces chemins avant de créer une sauvegarde ou de lancer une commande.

## Préparation avant la fenêtre

1. Vérifier de nouveau l’espace disque, les permissions et l’absence de déploiement ou sauvegarde en cours.
2. Confirmer le contenu exact de la commande Gunicorn active. Garder ses options et son module WSGI identiques; remplacer uniquement le chemin de l’exécutable.
3. Relever les deux lignes cron complètes localement. Ne partager aucune valeur secrète. Préserver leurs horaires et arguments; remplacer seulement les chemins du dépôt, de la venv et des journaux.
4. Vérifier que la PR de bascule a été relue et que sa CI est verte. La garder non fusionnée jusqu’à ce que la nouvelle arborescence, la venv et le `.env` soient prêts; la fusionner au début de la fenêtre de bascule.
5. Conserver l’ancienne installation, le virtualenv et le fichier `.env` intacts pour le retour arrière.
6. Préparer une sauvegarde restaurable et vérifier que la sauvegarde MyJobPilot récente est valide.

## Préparation parallèle

Créer la destination sans toucher à l’installation active. Le compte `myjobpilot` doit être propriétaire du répertoire cible et pouvoir écrire dans le dépôt, la venv et les journaux. L’accès de traversée et de lecture des statiques doit rester suffisant pour `www-data`.

1. Cloner le dépôt dans `/srv/apps/myjobpilot/app` sous `myjobpilot`.
2. Créer une nouvelle venv Python 3.12 dans `/srv/apps/myjobpilot/venv`; ne pas déplacer l’ancienne venv.
3. Installer les dépendances épinglées depuis `requirements.txt`.
4. Copier le fichier `.env` existant vers le nouvel emplacement avec propriétaire `myjobpilot`, mode 0600. Ne jamais afficher son contenu, le committer ou le transférer par un canal non protégé.
5. Créer `/srv/apps/myjobpilot/logs` avec droits privés pour `myjobpilot`.
6. Exécuter les contrôles Django et préparer les statiques dans la nouvelle installation. Ne pas exécuter de migration de schéma ni de tâche cron sur la base de production pendant ces essais.
7. Vérifier que le compte `www-data` peut traverser les répertoires nécessaires et lire les statiques générées, sans pouvoir modifier le code ou les secrets.

Le nouveau service ne doit pas recevoir de trafic ni exécuter les tâches cron de production pendant la préparation.

## Bascule coordonnée

Réserver une courte fenêtre de maintenance. Suspendre les déploiements manuels pendant la bascule.

1. Confirmer que le clone, la venv, le `.env`, les journaux et les statiques sont prêts et que l’ancienne application répond encore correctement.
2. Confirmer qu’aucun déploiement, sauvegarde ou tâche de rétention n’est en cours.
3. Fusionner la PR approuvée pendant cette fenêtre; ne pas lancer de déploiement automatique ou manuel avant la mise à jour des chemins.
4. Mettre à jour le service systemd : `WorkingDirectory=/srv/apps/myjobpilot/app`; remplacer le chemin de l’exécutable Gunicorn par `/srv/apps/myjobpilot/venv/bin/gunicorn`, en gardant les autres arguments identiques.
5. Mettre à jour dans la configuration Nginx MyJobPilot l’alias statique vers `/srv/apps/myjobpilot/app/staticfiles/`. Garder le proxy sur `127.0.0.1:8002`.
6. Mettre à jour les deux tâches cron pour utiliser `/srv/apps/myjobpilot/venv/bin/python`, les commandes Django sous `/srv/apps/myjobpilot/app` et les journaux sous `/srv/apps/myjobpilot/logs/`. Préserver leurs horaires existants.
7. Vérifier les fichiers de configuration, recharger systemd et tester Nginx avant le redémarrage du service.
8. Vérifier que `systemctl show` indique le nouveau `WorkingDirectory` et le nouveau Gunicorn.
9. Déployer ensuite le commit `main` approuvé. Le script de déploiement refusera de commencer si systemd pointe encore vers l’ancien chemin.
10. Vérifier le service, le domaine HTTPS, les statiques, l’authentification, les documents et les journaux. Confirmer que RAP_APP répond toujours.
11. Vérifier séparément les prochaines exécutions cron, à 03 h et 04 h.

## Retour arrière

Tant que la validation n’est pas terminée, ne supprimer ni déplacer l’ancienne installation. Si la nouvelle instance échoue, restaurer dans systemd, Nginx et cron les anciens chemins, puis redémarrer l’ancien service. Vérifier immédiatement le site.

Ne pas restaurer une base SQL pour un échec de changement de chemins. Ne pas supprimer la nouvelle arborescence ni ses journaux avant diagnostic.

## Périmètres à garder en place

- `/home/myjobpilot` : home, verrou et marqueur de déploiement.
- `/var/lib/postgresql/16/main` : données PostgreSQL.
- `/var/backups/myjobpilot-v2/` : sauvegardes chiffrées et rotation.
- `/etc/myjobpilot-v2/`, `/etc/systemd/system/`, `/etc/nginx/` : configurations système.
- `/usr/local/sbin/myjobpilot-v2-backup` et outils de rotation.
- Toute l’installation RAP_APP, ses fichiers CERFA, ses sauvegardes et sa règle Nginx `internal`.

Aucune modification de base ou de schéma n’est nécessaire pour cette migration.
