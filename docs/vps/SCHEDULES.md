# Planifications

**État MyJobPilot révisé le 27/12/2026** à partir des sorties communiquées par l’exploitant. Le VPS utilise UTC. Les lignes RAP_APP proviennent du relevé historique du 20/12 et ne sont pas toutes revalidées.

## MyJobPilot V2

| Tâche | Horaire UTC rapporté | Mécanisme | Dernier résultat rapporté |
|---|---:|---|---|
| Sauvegarde PostgreSQL chiffrée | Tous les jours 02:00 | `myjobpilot-v2-backup.timer` | Exécution du 25/12 réussie ; archive et SHA-256 vérifiés |
| Rétention des sauvegardes | Tous les jours 03:00 | `myjobpilot-v2-retention.timer` | Timer activé ; exécution réussie, aucun lot expiré |
| Purge RGPD | Tous les jours 03:00 | Crontab `myjobpilot` | Log du 26/12 : 0 compte purgé |
| Purge journal | Tous les jours 04:00 | Crontab `myjobpilot` | Log du 26/12 : 0 entrée supprimée |
| Email de sauvegarde | Dimanche 03:00 | `myjobpilot-v2-mail.timer` | Timer présent au dernier relevé fourni ; vérifier son prochain passage |

Le dimanche, rotation, envoi d’email et purge RGPD peuvent se chevaucher à 03:00. Examiner les verrous, journaux et durées avant de changer une planification.

## RAP_APP et tâches système

Le relevé historique du 20/12 mentionnait une sauvegarde RAP à 02:15, des contrôles périodiques, un rapport à 07:00, un email de sauvegarde à 07:30 et un monitor root toutes les dix minutes. Ces fréquences n’ont pas toutes été revalidées après les changements de permissions. Vérifier les crontabs autorisés avant toute modification.

Les timers système incluent notamment Certbot, apt, logrotate, sysstat et fstrim dans le relevé historique. Utiliser `systemctl list-timers --all` pour connaître les échéances présentes.
