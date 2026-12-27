# Scripts d’administration

**État révisé le 27/12/2026.** Les services et chemins ci-dessous sont issus des sorties communiquées par l’exploitant. Vérifier propriétaire, permissions et chaîne d’appels avant toute modification. Ne pas exécuter un script inconnu pour comprendre son rôle.

## MyJobPilot V2

| Emplacement | Rôle et état rapporté |
|---|---|
| `/usr/local/sbin/myjobpilot-v2-backup` | Crée une sauvegarde PostgreSQL chiffrée avec age et un manifeste SHA-256. Appelée par le timer quotidien et par le déploiement. |
| `/usr/local/sbin/myjobpilot-v2-retention` | Rotation des lots chiffrés anciens. La tâche vérifie les permissions, le format et le checksum ; elle ne supprime pas en l’absence d’une sauvegarde valide du jour. Timer quotidien à 03:00, installé et activé selon l’exploitant. |
| `/usr/local/libexec/myjobpilot-v2-mail-latest.py` | Envoi hebdomadaire rapporté ; vérifie fraîcheur et checksum avant de joindre l’archive et son manifeste. |
| `/home/abd/backup_myjobpilot.sh` | Cette ancienne référence est périmée : le script a été déplacé par l’exploitant dans `/home/abd/archives-techniques/2026-12-24/myjobpilot/backup/`. Aucun cron actif n’avait été trouvé lors du contrôle communiqué. Ne pas relancer l’ancien script sans audit. |

Le code versionné de rétention et ses tests se trouvent dans `scripts/myjobpilot_v2_retention.py` et `scripts/tests/test_myjobpilot_v2_retention.py`. Le runbook de sauvegarde/restauration décrit l’installation et la politique applicative.

## RAP_APP et surveillance

Le code RAP_APP reste sous `/srv/apps/rap_app/app`. Les chemins ci-dessous proviennent du relevé du 20/12 ; vérifier leur état actuel dans le dépôt RAP_APP et sur le VPS avant de les utiliser.

- Les scripts d’installation et de sauvegarde RAP sont dans `deploy/`.
- Le service `gunicorn_rapapp.service` fonctionne avec `WorkingDirectory=/srv/apps/rap_app/app`.
- Les journaux sont dans `/srv/apps/rap_app/logs`. Le 26/12, le répertoire était rapporté en 0700, les fichiers appartenant à abd en 0600 et le log monitor root en root:root 0644.
- Les permissions serrées sur le répertoire limitent l’accès au contenu du log root. Confirmer que les producteurs et rotations conservent les droits attendus.

Ce fichier n’est pas une liste exhaustive des programmes installés sur le VPS. Pour les déclencheurs, consulter [SCHEDULES.md](SCHEDULES.md).
