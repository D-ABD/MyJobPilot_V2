# Migration MyJobPilot vers /srv/apps

## État

**Migration terminée le 26 décembre 2026, selon les contrôles transmis par l’exploitant.** Cette page conserve le résultat et les repères de retour arrière. Les étapes de préparation et de bascule ci-dessous ne sont plus une procédure à exécuter.

- Application active : `/srv/apps/myjobpilot/app`
- Virtualenv : `/srv/apps/myjobpilot/venv`
- Journaux d’exploitation MyJobPilot : `/srv/apps/myjobpilot/logs`
- Compte du service : `myjobpilot`, groupe `www-data`
- Commit de production rapporté après déploiement : `9b44664c3f5e560e8bdee904666ff203b11170a3`
- Ancienne installation : `/home/myjobpilot/archives/MyJobPilot_V2-rollback-20261226`
- RAP_APP reste indépendante sous `/srv/apps/rap_app`.

## Configuration active rapportée

Le service est `myjobpilot_v2.service`. Le fichier principal sous `/etc/systemd/system/myjobpilot_v2.service` conserve les chemins initiaux, mais le drop-in `/etc/systemd/system/myjobpilot_v2.service.d/override.conf` définit la configuration effective :

```ini
[Service]
Environment="PATH=/srv/apps/myjobpilot/venv/bin"
WorkingDirectory=/srv/apps/myjobpilot/app
ExecStart=
ExecStart=/srv/apps/myjobpilot/venv/bin/gunicorn --workers 3 --bind 127.0.0.1:8002 myjobpilot.wsgi:application
```

Nginx sert les statiques sous `/srv/apps/myjobpilot/app/staticfiles/` et transmet les requêtes à `127.0.0.1:8002`. Les deux tâches du crontab `myjobpilot` exécutent `purge_rgpd` à 03:00 UTC et `purge_journal` à 04:00 UTC depuis le nouveau dépôt ; leurs logs sont sous `/srv/apps/myjobpilot/logs/`.

Ces éléments ont été vérifiés à partir de sorties fournies par l’exploitant ; consulter `systemctl show`, Nginx et la crontab pour confirmer l’état effectif avant une intervention future.

## Résultat de validation rapporté

- `myjobpilot_v2.service` actif après redémarrage avec le drop-in.
- `https://myjobpilot.adserv.fr/` a répondu HTTP 200 après un 502 transitoire au redémarrage.
- Les chemins service, cron et alias statique pointent vers `/srv/apps/myjobpilot`.
- Les logs cron ont été créés et leurs sorties du 26/12 indiquaient zéro compte et zéro entrée supprimés.
- RAP_APP est restée active ; son site a répondu HTTP 200 après le changement.
- L’ancien dépôt a été déplacé sous `/home/myjobpilot/archives/` et conservé comme retour arrière.

## Déploiements ultérieurs

Après la migration, le déploiement du 25/12 a installé le commit `9b44664` depuis le Mac après CI réussie. La sortie rapportée indique sauvegarde age et SHA-256 valides, `manage.py check` réussi, aucune migration à appliquer, collecte des statiques réussie et HTTP 200 au contrôle final.

Le script de déploiement utilise toujours `/home/myjobpilot` pour son verrou et son marqueur. Ce home reste donc nécessaire même si le code actif réside sous `/srv/apps`.

## Retour arrière

L’ancien arbre est conservé à :

```text
/home/myjobpilot/archives/MyJobPilot_V2-rollback-20261226
```

Ne pas le déplacer ou le supprimer dans le cadre d’un nettoyage courant. Avant tout retour arrière, comparer le schéma de base avec le code visé, vérifier le dépôt et les dépendances archivés, puis préparer une modification coordonnée de systemd (y compris le drop-in), Nginx et cron. Une restauration des chemins ne restaure pas automatiquement les données ni un schéma PostgreSQL.

Ne pas supprimer le drop-in actif. Pour voir la configuration fusionnée, utiliser `systemctl show myjobpilot_v2.service -p FragmentPath -p DropInPaths -p WorkingDirectory -p ExecStart`.

## Limites de ce relevé

Les sorties de production sont rapportées par l’exploitant ; ce document n’effectue aucune connexion au VPS. Les identifiants, secrets et contenu de `.env` sont volontairement exclus.
