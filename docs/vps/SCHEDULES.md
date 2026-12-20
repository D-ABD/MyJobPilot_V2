# Planifications

Relevé rapporté le 20/12/2026. Le serveur utilise UTC. Vérifier les calendriers avec systemctl list-timers et les crontabs avec les droits appropriés.

| Tâche | Horaire UTC | Mécanisme |
|---|---|---|
| Sauvegarde V2 | Tous les jours 02:00 | myjobpilot-v2-backup.timer |
| Envoi V2 chiffré | Dimanche 03:00 | myjobpilot-v2-mail.timer |
| Purge RGPD V2 | Tous les jours 03:00 | Cron myjobpilot |
| Purge journal V2 | Tous les jours 04:00 | Cron myjobpilot |
| Sauvegarde RAP | Tous les jours 02:15 | Cron abd |
| Moniteurs HTTP et services RAP | Toutes les 30 minutes | Cron abd |
| Rapport quotidien RAP | 07:00 | Cron abd |
| Email sauvegarde RAP | 07:30 | Cron abd |
| Surveillance système | Toutes les 10 minutes | Cron root |

Le cron legacy de sauvegarde MyJobPilot a été retiré. Le script subsiste. Les autres entrées du crontab abd ont été préservées selon le rapport du 20/12.

Les timers système incluent notamment Certbot, apt, logrotate, sysstat et fstrim. Consulter systemctl list-timers --all pour les échéances réelles. Un chevauchement de tâches existe le dimanche à 03:00 entre purge RGPD et mail V2, impact à mesurer avant changement.

Les unités d’échec V2 écrivent dans journald. Une supervision externe de ces échecs reste à confirmer.
