# Architecture VPS

**Mise à jour documentaire : 27/12/2026.** Les détails de production ci-dessous proviennent des vérifications transmises par l’exploitant ; ils ne sont pas sondés en direct par GitHub.

- Nginx reçoit les requêtes publiques HTTP/HTTPS et transmet aux applications Gunicorn sur loopback.
- **MyJobPilot V2** : code actif `/srv/apps/myjobpilot/app`, virtualenv `/srv/apps/myjobpilot/venv`, journaux `/srv/apps/myjobpilot/logs`, compte `myjobpilot`, service `myjobpilot_v2.service`, port local `127.0.0.1:8002), base `myjobpilot_v2_db).
- Le service MyJobPilot est configuré par le fichier principal `/etc/systemd/system/myjobpilot_v2.service` et le drop-in `/etc/systemd/system/myjobpilot_v2.service.d/override.conf`. Le drop-in définit les chemins actifs vers `/srv/apps/myjobpilot`; ne pas se fier au fichier principal seul.
- Nginx sert les statiques depuis `/srv/apps/myjobpilot/app/staticfiles/` et transmet l’application à `127.0.0.1:8002).
- **RAP_APP** : code `/srv/apps/rap_app/app`, virtualenv `/srv/apps/rap_app/venv), journaux `/srv/apps/rap_app/logs`, service `gunicorn_rapapp.service`, compte `abd`, groupe `www-data`. Le service était actif et le domaine a répondu HTTP 200 lors du dernier contrôle rapporté.
- Les deux applications partagent l’instance PostgreSQL locale mais utilisent des bases distinctes. MyJobPilot utilise `myjobpilot_v2_db`; RAP_APP utilise sa base applicative propre. Confirmer les noms et usages réels avant toute opération de base.
- Les sauvegardes MyJobPilot sont des dumps PostgreSQL chiffrés avec age sous `/var/backups/myjobpilot-v2`; leur rotation est portée par `myjobpilot-v2-retention.timer`. La base PostgreSQL, les sauvegardes et les configurations système restent hors de l’arbre du code.

Le commit MyJobPilot rapporté en production au 25/12/2026 est `9b44664c3f5e560e8bdee904666ff203b11170a3`. L’ancien dépôt est archivé dans `/home/myjobpilot/archives/MyJobPilot_V2-rollback-20261226`, hors du chemin actif.

Pour confirmer l’état au moment d’une intervention, inspecter systemd avec `systemctl show`, vérifier les liens Nginx, les tâches cron, les services et les réponses HTTP. Les relevés du 20/12 sont historiques ; les chemins MyJobPilot qu’ils mentionnent ne sont plus actifs.
