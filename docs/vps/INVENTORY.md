# Inventaire du VPS

Photographie du 20/12/2026 à 10:04 UTC, selon le rapport d’audit fourni par l’exploitant. Les états sont historiques. Vérifier de nouveau sur le VPS avant toute intervention.

- Ubuntu 24.04.3 LTS, noyau 6.8, 1 vCPU, 3,8 GiB de RAM, 2 GiB de swap, racine ext4 48 GiB dont environ 39 GiB disponibles.
- Fuseau UTC. Python système 3.12.3, PostgreSQL 16.16, Nginx 1.24, Git 2.43, age 1.1.1, msmtp 1.8.24.
- Nginx, PostgreSQL, UFW, Fail2Ban, AppArmor, mises à jour automatiques et Certbot rapportés actifs.
- Applications : voir [Architecture](ARCHITECTURE.md).
- Scripts et déclencheurs : [Scripts](SCRIPTS.md) et [Planifications](SCHEDULES.md).
- Pannes et récupération : [Incident](../runbooks/incident.md).

## Sécurité et limites

Le rapport signale des permissions trop ouvertes sur certains fichiers de configuration et sauvegardes, ainsi qu’une chaîne de scripts exécutée par root dont une partie est modifiable par un compte non root. Traiter ces points avant de nouveaux automatismes. L’application RAP s’exécute sous le compte utilisé pour administrer le serveur selon le rapport. Une compromission applicative pourrait donc exposer ses droits.

SSH autorise encore les mots de passe et X11 selon le relevé. Vérifier l’accès par clé et un accès de secours avant toute modification. Les alertes email génériques ont connu des échecs. Vérifier le profil réellement utilisé par leur helper.

Les accès GitHub Actions et les approbations de production ne sont pas attestés par cet inventaire. Voir [Déploiement](../runbooks/deploy.md). RAP_APP est destinée à être remplacée à terme, sans date validée. Ne rien supprimer avant inventaire des données, dépendances et utilisateurs.

Ce document ne contient ni secrets ni configurations brutes. Les chemins exacts sont des repères d’exploitation. Les valeurs d’accès et clés privées restent dans un stockage sécurisé séparé.
