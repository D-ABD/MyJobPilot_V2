# MyJobPilot V2 — état actuel

**Mise à jour : 27/12/2026**  
**Branche de référence : `main`**  
**Code de production rapporté : `9b44664c3f5e560e8bdee904666ff203b11170a3`**  
**Source opérationnelle : sorties de commandes transmises par l’exploitant.** Les contrôles VPS ci-dessous sont rapportés par l’exploitant ; ils n’ont pas été exécutés depuis ce dépôt.

## Résumé

MyJobPilot V2 est déployé sous `/srv/apps/myjobpilot`. La migration depuis l’ancien dépôt est terminée et l’ancien arbre a été rangé comme retour arrière. Les services web et tâches planifiées communiqués fonctionnent. Les audits et mesures datés plus bas dans `Audit/` restent des photographies historiques, pas des diagnostics actuels.

| Domaine | État observé/rapporté | Référence |
|---|---|---|
| Code actif | `/srv/apps/myjobpilot/app`, commit `9b44664` | Déploiement confirmé le 25/12 |
| Environnement Python | `/srv/apps/myjobpilot/venv` | Python 3.12.3, Gunicorn 27.0.1 |
| Journaux MyJobPilot | `/srv/apps/myjobpilot/logs` | Écriture des journaux cron confirmée |
| systemd | `myjobpilot_v2.service` actif ; drop-in appliquant les chemins `/srv/apps` | Service redémarré et site revenu HTTP 200 |
| Nginx | statiques servis depuis `/srv/apps/myjobpilot/app/staticfiles/`, proxy vers `127.0.0.1:8002` | Configuration et accès vérifiés |
| Cron MyJobPilot | purge RGPD 03:00 UTC, purge journal 04:00 UTC | Exécutions du 26/12 consignées, zéro élément supprimé |
| Sauvegarde PostgreSQL | timer quotidien 02:00 UTC, archive age + SHA-256 | Exécution du 25/12 réussie, archive 106506 octets |
| Rétention | timer quotidien 03:00 UTC activé | Exécution manuelle réussie ; aucun lot expiré à retirer |
| Site public | HTTP 200 lors des derniers contrôles communiqués | MyJobPilot et RAP_APP |
| Ancien code | `/home/myjobpilot/archives/MyJobPilot_V2-rollback-20261226` | Déplacement confirmé après migration |
| RAP_APP | séparée sous `/srv/apps/rap_app` | Service actif ; son code et ses données ne font pas partie de cette migration |

## Migration vers `/srv/apps`

La migration décrite dans [le runbook](../docs/runbooks/migration-srv-apps.md) est terminée. Le service effectif utilise `/srv/apps/myjobpilot/app`, le virtualenv est séparé dans `/srv/apps/myjobpilot/venv`, et les journaux cron sont dans `/srv/apps/myjobpilot/logs`. Les deux tâches cron ont été corrigées pour exécuter `manage.py` depuis le nouveau dépôt. Les deux fichiers de log ont été créés puis les sorties du 26/12 ont été vérifiées.

Le fichier systemd principal contient encore ses anciennes valeurs, mais le drop-in actif les remplace. Toute lecture de configuration doit donc utiliser `systemctl show` et tenir compte de `/etc/systemd/system/myjobpilot_v2.service.d/override.conf`. Ne pas supprimer le drop-in ni remettre le service sur l’ancien chemin.

L’ancien arbre a été déplacé sous `/home/myjobpilot/archives/`; il ne sert pas au trafic courant. Il reste une copie de retour arrière. Ne le supprimer qu’après une décision distincte de fin de conservation et une sauvegarde indépendante validée.

## Code et déploiement

Le dépôt de production rapporté est à `9b44664`. Le déploiement du 25/12 a été lancé depuis le Mac après CI réussie. La sauvegarde chiffrée et son checksum ont été vérifiés ; `manage.py check` n’a signalé aucun problème, aucune migration n’était en attente, `collectstatic` a terminé et le contrôle HTTP a fini par retourner 200 après un premier 502 transitoire.

La suite de rétention comporte six tests unitaires rapportés verts. Ce résultat valide les cas testés par le fichier de test, pas une restauration de sauvegarde sur le VPS.

## Planifications MyJobPilot

| Tâche | Horaire UTC rapporté | Statut |
|---|---:|---|
| Sauvegarde PostgreSQL chiffrée | Tous les jours à 02:00 | Timer actif ; sauvegarde du 25/12 validée |
| Rotation des lots de sauvegarde | Tous les jours à 03:00 | Timer activé ; exécution réussie, aucun lot expiré |
| Purge RGPD | Tous les jours à 03:00 | Cron actif ; log du 26/12 indique 0 compte purgé |
| Purge du journal | Tous les jours à 04:00 | Cron actif ; log du 26/12 indique 0 entrée supprimée |
| Email de sauvegarde | Dimanche à 03:00 | Timer précédemment listé ; prochaine vérification à faire dans systemd |

Il existe un chevauchement le dimanche à 03:00 entre l’email, la rotation et la purge RGPD. Ne pas modifier les horaires sans examiner leurs durées, verrous et journaux.

## Points de suivi

- Vérifier périodiquement la dernière sauvegarde, son manifeste et la capacité disque.
- Répéter une restauration isolée depuis une copie indépendante lorsque le prochain exercice est planifié.
- Vérifier dans le serveur la configuration effective de `CACHE_URL` avant de conclure si le cache est partagé entre les trois workers.
- Maintenir une copie locale distincte de la documentation et du code ; elle ne remplace ni le dépôt Git ni les sauvegardes chiffrées.
- Les durées RGPD dans le code sont des paramètres techniques. Leur justification juridique reste à confirmer par le responsable du traitement.

## Documents historiques

Les audits, mesures de couverture, résultats pip-audit/Gitleaks, rapports VPS et plan d’action de décembre sont conservés comme traces datées. Ils ne doivent pas être lus comme l’état courant s’ils contredisent ce fichier ou le code. Voir [l’index des audits](README.MD) et [l’inventaire VPS](../docs/vps/INVENTORY.md).
