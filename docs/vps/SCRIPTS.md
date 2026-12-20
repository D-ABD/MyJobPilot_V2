# Scripts d’administration

Inventaire issu du rapport VPS du 20/12/2026. Ne pas exécuter un script inconnu pour comprendre son rôle. Vérifier propriétaire, permissions et chaîne d’appels avant modification.

## MyJobPilot V2

| Script | Rôle et déclencheur |
|---|---|
| /usr/local/sbin/myjobpilot-v2-backup | Sauvegarde PostgreSQL chiffrée avec age et manifeste SHA-256 ; timer quotidien et workflow de déploiement. Aucune purge automatique. |
| /usr/local/libexec/myjobpilot-v2-mail-latest.py | Timer hebdomadaire ; vérifie fraîcheur et checksum puis joint archive chiffrée et manifeste. |
| /home/abd/backup_myjobpilot.sh | Ancien dump SQL gzip non chiffré, avec purge après sept jours. Cron retiré le 20/12 ; ne pas relancer sans examen. |
| /usr/local/bin/systemd-email.sh | Helper d’alerte OnFailure générique ; profil SMTP distinct à vérifier. |

## RAP_APP et surveillance

Les scripts RAP sont notamment dans /srv/apps/rap_app/app/deploy. Leur décommissionnement reste à planifier.

| Script | Rôle |
|---|---|
| monitor_system_root.sh | Surveillance système lancée par root. Le rapport signale une chaîne d’appel vers du code modifiable par un compte non root. Priorité haute. |
| backup_rap_app.sh | Sauvegarde DB et médias, cron quotidien, rétention sept jours rapportée. Vérifier chiffrement et permissions. |
| deploy_backend.sh | Déploiement manuel backend, dépendances, migrations et statiques. Peut changer les permissions de configuration. |
| deploy_frontend.sh | Déploiement manuel frontend ; utilise rsync --delete. Examiner la destination avant toute exécution. |
| monitor_http_user.sh | Contrôle HTTP périodique ; validation TLS désactivée dans le rapport. |
| monitor_services_user.sh | Contrôle services et fraîcheur des sauvegardes. |
| send_daily_report.sh | Rapport quotidien des services et ressources. |
| send_db_backup_email.sh | Envoi d’un dump SQL gzip ; données sensibles non chiffrées par age. |
| send_email_via_django.sh | Helper d’envoi pour RAP_APP. |
| send_deploy_notification.sh | Notifications de déploiement RAP_APP. |

Les scripts de test sous scripts/ de RAP_APP ont un usage à confirmer. Aucune exécution n’a été réalisée pendant l’inventaire.
