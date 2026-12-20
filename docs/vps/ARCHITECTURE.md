# Architecture VPS

État rapporté le 20/12/2026. Vérifier avant intervention.

- Nginx reçoit HTTP/HTTPS sur 80/443 et transmet aux processus Gunicorn sur loopback.
- MyJobPilot V2 : /home/myjobpilot/MyJobPilot_V2, service myjobpilot_v2, compte myjobpilot, port local 8002, base myjobpilot_v2_db.
- RAP_APP : /srv/apps/rap_app/app, service gunicorn_rapapp, port local 8000, base rap_app_backend. Le rapport indique un processus sous abd. Une autre base rap_app_db existe, usage à confirmer.
- PostgreSQL 16/main écoute localement sur 5432 et socket Unix. Les deux applications partagent l’instance, avec des bases distinctes.
- Certbot renouvelle les certificats. Vérifier les échéances et le timer lors des revues.
- Les sauvegardes V2 et les emails sont planifiés par systemd, indépendamment du déploiement GitHub.
- Le déploiement GitHub est manuel et conditionné par les paramètres de production et une CI réussie. Configuration effective des secrets et approbations à confirmer côté GitHub.

RAP_APP reste en service jusqu’à décision explicite de remplacement. Avant retrait, recenser ses médias, données, domaines, tâches et dépendances partagées avec V2.
