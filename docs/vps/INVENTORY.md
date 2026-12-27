# Inventaire du VPS

**Révision documentaire : 27/12/2026.** Le relevé matériel et logiciel ci-dessous date du 20/12/2026 à 10:04 UTC et reste historique. Les changements applicatifs plus récents sont rapportés par l’exploitant. Vérifier de nouveau sur le VPS avant toute intervention.

## Relevé de base du 20/12

- Ubuntu 24.04.3 LTS, noyau 6.8, 1 vCPU, 3,8 GiB de RAM, 2 GiB de swap, racine ext4 48 GiB dont environ 39 GiB disponibles à la mesure.
- Fuseau UTC. Python système 3.12.3, PostgreSQL 16.16, Nginx 1.24, Git 2.43, age 1.1.1, msmtp 1.8.24.
- Nginx, PostgreSQL, UFW, Fail2Ban, AppArmor, mises à jour automatiques et Certbot étaient rapportés actifs.
- Voir [Architecture](ARCHITECTURE.md), [Scripts](SCRIPTS.md) et [Planifications](SCHEDULES.md).

## Mises à jour rapportées après ce relevé

- MyJobPilot a été migré vers `/srv/apps/myjobpilot`; le commit de production communiqué après déploiement est `9b44664`.
- L’ancien dépôt a été déplacé sous `/home/myjobpilot/archives/MyJobPilot_V2-rollback-20261226`.
- Le service effectif, Nginx, les crons, la rétention et les deux sites ont été contrôlés par l’exploitant ; les détails figurent dans [STATUS](../../Audit/STATUS.md) et [Architecture](ARCHITECTURE.md).
- Une mesure disque rapportée après le nettoyage indiquait environ 9,3 GiB utilisés et 39 GiB disponibles sur la racine. Cette mesure est ponctuelle.

## Sécurité et limites

Ce document n’est pas un audit de sécurité actuel. Les observations et risques du relevé du 20/12 doivent être revalidés avant d’être traités comme présents. Les états de SSH, sudo, permissions, comptes, paquets et moniteurs externes ne sont pas attestés par les mises à jour applicatives ci-dessus.

Ne jamais publier de secret, fichier `.env`, clé privée, dump, donnée personnelle ou configuration d’accès. Les chemins exacts sont des repères d’exploitation et non une preuve que les droits ou services sont encore identiques. Pour les restaurations, suivre le [runbook PostgreSQL](../runbooks/backup_postgresql.md).
