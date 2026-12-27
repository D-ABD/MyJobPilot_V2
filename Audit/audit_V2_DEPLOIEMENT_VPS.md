> **ARCHIVE HISTORIQUE — ne pas utiliser comme inventaire ni procédure actuelle.**
> Ce compte rendu décrit l’état du 18/12/2026 et contient d’anciens chemins, crons et instructions. Depuis, MyJobPilot a été déplacé sous `/srv/apps/myjobpilot`; consulter `Audit/STATUS.md` et `docs/runbooks/migration-srv-apps.md` avant toute intervention.

# MyJobPilot V2 — Déploiement VPS : état final et inventaire complet

**Date** : 18/12/2026
**VPS** : srv781699
**Utilisateur** : abd (sudo), myjobpilot (app)
**Base V2** : `myjobpilot_v2_db` (migrations appliquées, superuser `ABD`)
**Dernier commit V2** : `d188ce6` (Groupe 2 — logs)
**Statut** : ✅ **V2 EN PRODUCTION** — J4 atteint

---

## 1. INVENTAIRE COMPLET DU VPS

### 1.1 Système

| Élément | Valeur |
|---|---|
| **Hostname** | `srv781699` |
| **OS** | Ubuntu 24.04 |
| **PostgreSQL** | 16.16 (Ubuntu 16.16-0ubuntu0.24.04.1) |
| **Nginx** | 1.24.0 (Ubuntu) |
| **Python** | 3.12 |
| **Utilisateurs** | `abd` (sudo), `myjobpilot` (app), `postgres` (DB) |

### 1.2 Applications sur le VPS

| App | Dossier | Port | Service | Statut |
|---|---|---|---|---|
| **MyJobPilot V2** | `/home/myjobpilot/MyJobPilot_V2/` | 8002 | `myjobpilot_v2.service` | ✅ Actif |
| **rap_app** | `/srv/apps/rap_app/` | 8000 | (service dédié) | ✅ Actif |
| **MyJobPilot V1** | ❌ Supprimé | — | ❌ Supprimé | ❌ Supprimé |

### 1.3 Bases de données PostgreSQL

| Base | Owner | Usage | Statut |
|---|---|---|---|
| `myjobpilot_v2_db` | `myjobpilot_user` | MyJobPilot V2 | ✅ Active |
| `rap_app_backend` | `ABD` | rap_app | ✅ Active |
| `rap_app_db` | `postgres` | rap_app | ✅ Active |
| `myjobpilot_db` | `postgres` | MyJobPilot V1 | ❌ Supprimée |
| `postgres` | `postgres` | Système | ✅ |
| `template0`, `template1` | `postgres` | Système | ✅ |

### 1.4 Services systemd

| Service | Fichier | Port | Statut |
|---|---|---|---|
| `myjobpilot_v2.service` | `/etc/systemd/system/myjobpilot_v2.service` | 8002 | ✅ `active (running)` |
| `myjobpilot.service` | ❌ Supprimé | — | ❌ Supprimé |
| `rap_app.service` | (service dédié) | 8000 | ✅ Actif |

### 1.5 Configuration Nginx

| Fichier | Statut |
|---|---|
| `/etc/nginx/sites-available/myjobpilot_v2` | ✅ Actif |
| `/etc/nginx/sites-enabled/myjobpilot_v2` | ✅ Symlink |
| `/etc/nginx/sites-available/myjobpilot` | ❌ Supprimé |
| `/etc/nginx/sites-enabled/myjobpilot` | ❌ Supprimé |
| `/etc/letsencrypt/live/myjobpilot.adserv.fr/` | ✅ Certificats SSL |
| `/etc/letsencrypt/renewal/myjobpilot.adserv.fr.conf` | ✅ Renouvellement auto |

### 1.6 Crons

**Crontab de `myjobpilot`** (2 lignes, V2 seulement) :
0 3 * * * cd /home/myjobpilot/MyJobPilot_V2 && /home/myjobpilot/MyJobPilot_V2/venv/bin/python manage.py purge_rgpd >> /home/myjobpilot/MyJobPilot_V2/logs/cron_rgpd.log 2>&1
0 4 * * * cd /home/myjobpilot/MyJobPilot_V2 && /home/myjobpilot/MyJobPilot_V2/venv/bin/python manage.py purge_journal >> /home/myjobpilot/MyJobPilot_V2/logs/cron_journal.log 2>&1

text

**Crontab de `abd`** (6 lignes, rap_app + backup myjobpilot) :
15 2 * * * /srv/apps/rap_app/app/deploy/backup_rap_app.sh >> /srv/apps/rap_app/logs/backup.log 2>&1
*/30 * * * * /srv/apps/rap_app/app/deploy/monitor_http_user.sh >> /srv/apps/rap_app/logs/monitor_http_user.log 2>&1
*/30 * * * * /srv/apps/rap_app/app/deploy/monitor_services_user.sh >> /srv/apps/rap_app/logs/monitor_services_user.log 2>&1
0 7 * * * /srv/apps/rap_app/app/deploy/send_daily_report.sh >> /srv/apps/rap_app/logs/daily_report.log 2>&1
30 7 * * * /srv/apps/rap_app/app/deploy/send_db_backup_email.sh >> /srv/apps/rap_app/logs/db_email_backup.log 2>&1
0 2 * * * /home/abd/backup_myjobpilot.sh

text

**Crons système** (`/etc/cron.d/`, `/etc/crontab`, cron.daily/etc.) : aucun lié à MyJobPilot.

**Systemd timers** : aucun lié à MyJobPilot.

### 1.7 Sudoers

| Fichier | Contenu | Statut |
|---|---|---|
| `/etc/sudoers.d/myjobpilot-deploy` | `abd ALL=(ALL) NOPASSWD: ALL` | ✅ Gardé (accès admin) |
| `/etc/sudoers.d/myjobpilot-v2-restart` | `myjobpilot ALL=(ALL) NOPASSWD: myjobpilot_v2` (start/stop/restart/status) | ✅ Créé |
| `/etc/sudoers.d/myjobpilot-restart` | `myjobpilot ALL=(ALL) NOPASSWD: /bin/systemctl restart myjobpilot` | ❌ Supprimé |
| `/etc/sudoers.d/myjobpilot-deploy.tmpx` | (résidu V1) | ❌ Supprimé |

### 1.8 Backups

| Élément | Valeur |
|---|---|
| **Script** | `/home/abd/backup_myjobpilot.sh` |
| **Base sauvegardée** | `myjobpilot_v2_db` (modifié depuis V1) |
| **Dossier** | `/home/abd/backups/` |
| **Format** | `myjobpilot_YYYYMMDD_HHMMSS.sql.gz` |
| **Rétention** | 7 jours (suppression automatique) |
| **Cron** | `0 2 * * *` (tous les jours à 2h) |

**Derniers backups** : `myjobpilot_20261211_020001.sql.gz` à `myjobpilot_20261218_180445.sql.gz`.

### 1.9 Monitoring

| Élément | Valeur |
|---|---|
| **UptimeRobot** | `https://myjobpilot.adserv.fr/` (HTTP/S, toutes les 5 min) |
| **Statut** | ✅ Up (8j 23h) |
| **Dernier incident** | 9 déc. 2026 (5 min) |

### 1.10 Dossiers `/home/myjobpilot/`
/home/myjobpilot/
├── .bash_history
├── .bash_logout
├── .bashrc
├── .cache/
├── .gitconfig
├── .gunicorn/
├── .lesshst
├── .local/
├── .profile
├── .python_history
├── .selected_editor
├── .ssh/
├── MyJobPilot/ ❌ Supprimé (V1)
└── MyJobPilot_V2/ ✅ Actif (V2)

text

### 1.11 Dossiers `/home/abd/`
/home/abd/
├── backup_myjobpilot.sh ✅ Script de backup (V2)
└── backups/ ✅ Backups SQL (V2)

text

### 1.12 Fichiers `/etc/` liés à MyJobPilot
/etc/nginx/sites-available/myjobpilot_v2
/etc/nginx/sites-enabled/myjobpilot_v2
/etc/systemd/system/myjobpilot_v2.service
/etc/systemd/system/multi-user.target.wants/myjobpilot_v2.service
/etc/letsencrypt/live/myjobpilot.adserv.fr
/etc/letsencrypt/archive/myjobpilot.adserv.fr
/etc/letsencrypt/renewal/myjobpilot.adserv.fr.conf
/etc/sudoers.d/myjobpilot-deploy
/etc/sudoers.d/myjobpilot-v2-restart

text

### 1.13 Processus en cours

| Processus | Utilisateur | Port | Rôle |
|---|---|---|---|
| `gunicorn` (3 workers) | `myjobpilot` | 8002 | MyJobPilot V2 |
| `gunicorn` (2 workers) | `abd` | 8000 | rap_app |
| `postgres` | `postgres` | 5432 | PostgreSQL |
| `nginx` | `www-data` | 80/443 | Reverse proxy |

---

## 2. CE QUI EST FAIT ✅

### 2.1 Sauvegardes V1 (dans `/tmp/`)

| Fichier | Contenu |
|---|---|
| `/tmp/myjobpilot_env_*.env` | `.env` V1 (secrets compromis, ne pas réutiliser) |
| `/tmp/myjobpilot_nginx_*.conf` | Config Nginx V1 |
| `/tmp/myjobpilot_service_*.service` | Service systemd V1 |

### 2.2 Dossier V2

- `/home/myjobpilot/MyJobPilot_V2/` créé
- Code V2 cloné depuis GitHub (`d188ce6`)
- `.git/` présent
- `staticfiles/` : 163 fichiers copiés (`collectstatic`)
- `logs/` : dossier créé

### 2.3 Base V2

- `myjobpilot_v2_db` créée
- Migrations appliquées (`manage.py migrate`)
- Superuser `ABD` / `adserv.fr@gmail.com` créé

### 2.4 Environnement V2

- `.env` V2 créé (14 variables, avec nouvelles valeurs)
- `venv` V2 créé
- Dépendances installées (Django 5.2.20, DRF 3.18.2, gunicorn 27.0.1, etc.)
- `manage.py check` → `System check identified no issues`

### 2.5 Service systemd V2

- `/etc/systemd/system/myjobpilot_v2.service` créé
- `Active: active (running)`
- 3 workers Gunicorn sur `127.0.0.1:8002`
- `enabled` (démarrage automatique)

### 2.6 Config Nginx V2

- `/etc/nginx/sites-available/myjobpilot_v2` créé
- `/etc/nginx/sites-enabled/myjobpilot_v2` (symlink)
- `proxy_pass http://127.0.0.1:8002`
- `alias /static/` → `/home/myjobpilot/MyJobPilot_V2/staticfiles/`
- `server_name myjobpilot.adserv.fr`
- Certificats Let's Encrypt (mêmes que V1)
- `nginx -t` → OK

### 2.7 Crons V2

Dans la crontab de `myjobpilot` :
0 3 * * * cd /home/myjobpilot/MyJobPilot_V2 && /home/myjobpilot/MyJobPilot_V2/venv/bin/python manage.py purge_rgpd >> /home/myjobpilot/MyJobPilot_V2/logs/cron_rgpd.log 2>&1
0 4 * * * cd /home/myjobpilot/MyJobPilot_V2 && /home/myjobpilot/MyJobPilot_V2/venv/bin/python manage.py purge_journal >> /home/myjobpilot/MyJobPilot_V2/logs/cron_journal.log 2>&1

text

- Crons V1 supprimés (gardé seulement V2)
- Testés manuellement : `purge_rgpd` (0 compte), `purge_journal` (0 entrée)

### 2.8 Backup V2

- `/home/abd/backup_myjobpilot.sh` modifié : `pg_dump myjobpilot_v2_db`
- Testé manuellement : backup créé dans `/home/abd/backups/`
- Rotation : suppression des backups > 7 jours

### 2.9 Sudoers V2

- `/etc/sudoers.d/myjobpilot-v2-restart` créé
- Permet à `myjobpilot` de `start/stop/restart/status myjobpilot_v2` sans mot de passe
- Sudoers V1 supprimés (`myjobpilot-restart`, `myjobpilot-deploy.tmpx`)
- `myjobpilot-deploy` gardé (`abd ALL=(ALL) NOPASSWD: ALL`)

### 2.10 Smoke tests (J4)

| Test | Résultat |
|---|---|
| Accueil `https://myjobpilot.adserv.fr/` | HTTP 200 + headers sécurité |
| Login `/comptes/connexion/` | HTTP 200 + cookie CSRF |
| Admin `/admin/` | HTTP 302 → login, puis OK connecté |
| API `/api/entreprises/` (non auth) | HTTP 403 (normal) |
| API `/api/entreprises/` (auth) | HTTP 200 + `[]` |
| Emails (Brevo) | `send_mail` → `1`, reçu dans Gmail |
| Crons `purge_rgpd` / `purge_journal` | OK (0 compte, 0 entrée) |
| UptimeRobot | Up (domaine inchangé) |

### 2.11 Suppression V1

| Élément | Statut |
|---|---|
| Service `myjobpilot.service` | ✅ Supprimé |
| Dossier `/home/myjobpilot/MyJobPilot/` | ✅ Supprimé |
| Config Nginx `sites-available/myjobpilot` | ✅ Supprimé |
| Symlink `sites-enabled/myjobpilot` | ✅ Supprimé |
| Base `myjobpilot_db` | ✅ Supprimée (`dropdb`) |
| Crons V1 | ✅ Supprimés (gardé V2) |
| Sudoers V1 | ✅ Supprimés |

### 2.12 Vérifications finales

- `myjobpilot_v2` : `active (running)`
- `https://myjobpilot.adserv.fr/` : `HTTP/2 200`
- Gunicorn : 3 workers V2 sur 8002 (plus de V1 sur 8001)
- `rap_app` : 2 workers sur 8000 (intacte)
- PostgreSQL : `myjobpilot_v2_db` seulement
- Nginx : `sites-available/myjobpilot_v2` seulement
- `myjobpilot.service` : `Unit myjobpilot.service could not be found`
- `/home/myjobpilot/MyJobPilot/` : `No such file or directory`

---

## 3. CE QUI RESTE À FAIRE (optionnel, après J4)

### 3.1 Mettre à jour `Audit/STATUS.md`

- J4 atteint (18/12/2026)
- V2 en production sur `myjobpilot.adserv.fr`
- V1 supprimée
- Détails du déploiement

### 3.2 Déploiement automatique V2 (optionnel, après J4)

Le plan dit : *"Réouverture après J4 seulement, avec secrets dédiés, health check, procédure manuelle de secours et validation séparée d'un lot de déploiement."*

**Prérequis** :
- Clé SSH dédiée (pas la clé perso)
- Utilisateur `deploy` (ou `myjobpilot`)
- Secrets GitHub (`DEPLOY_HOST`, `DEPLOY_USER`, `DEPLOY_KEY`)
- Health check post-déploiement
- Rollback documenté
- Sauvegarde BDD avant migrate

**Workflow type** : GitHub Actions + SSH → `git pull` + `migrate` + `collectstatic` + `restart myjobpilot_v2`

### 3.3 Nouvelles fonctionnalités

Sur la V2 déployée, avec tests, CI, etc.

### 3.4 Monitoring avancé

- Alertes UptimeRobot
- Métriques (CPU, RAM, requêtes)
- Logs centralisés

### 3.5 Sauvegardes hors-site

- Copier les backups sur un stockage externe (S3, etc.)

---

## 4. INFORMATIONS DE RÉFÉRENCE

### 4.1 Chemins V2

| Élément | Chemin |
|---|---|
| **Dossier** | `/home/myjobpilot/MyJobPilot_V2/` |
| **`.env`** | `/home/myjobpilot/MyJobPilot_V2/.env` |
| **`venv`** | `/home/myjobpilot/MyJobPilot_V2/venv/` |
| **`staticfiles`** | `/home/myjobpilot/MyJobPilot_V2/staticfiles/` |
| **`logs`** | `/home/myjobpilot/MyJobPilot_V2/logs/` |
| **Service systemd** | `/etc/systemd/system/myjobpilot_v2.service` |
| **Config Nginx** | `/etc/nginx/sites-available/myjobpilot_v2` |
| **Sudoers** | `/etc/sudoers.d/myjobpilot-v2-restart` |
| **Backup script** | `/home/abd/backup_myjobpilot.sh` |
| **Backups** | `/home/abd/backups/` |
| **Base** | `myjobpilot_v2_db` |
| **User PostgreSQL** | `myjobpilot_user` |

### 4.2 Commandes utiles

```bash
# Statut du service V2
sudo systemctl status myjobpilot_v2

# Logs du service V2
sudo journalctl -u myjobpilot_v2 -n 50

# Logs applicatifs V2
sudo tail -f /home/myjobpilot/MyJobPilot_V2/logs/app.log

# Tester le site
curl -I https://myjobpilot.adserv.fr/

# Voir les processus Gunicorn
ps aux | grep gunicorn

# Voir les bases PostgreSQL
sudo -u postgres psql -l

# Voir les crons de myjobpilot
sudo -u myjobpilot crontab -l

# Voir les sudoers
sudo ls -la /etc/sudoers.d/ | grep -i jobpilot

# Redémarrer le service V2 (en tant que myjobpilot)
sudo -u myjobpilot sudo systemctl restart myjobpilot_v2

# Redémarrer le service V2 (en tant que abd)
sudo systemctl restart myjobpilot_v2

# Voir les backups
ls -la /home/abd/backups/

# Tester le backup manuellement
sudo bash /home/abd/backup_myjobpilot.sh
4.3 Accès
Élément	Valeur
Domaine	https://myjobpilot.adserv.fr/
Admin	https://myjobpilot.adserv.fr/admin/
Superuser	ABD / adserv.fr@gmail.com
Port Gunicorn	127.0.0.1:8002
Base	myjobpilot_v2_db
5. JALONS
Jalon	Date	Condition
J0	14/12/2026	Phase 0 terminée (4 mesures archivées)
J1	15/12/2026	Phase 1 terminée (tous les P0 FAIT)
J2	16/12/2026	Phase 2 terminée (documentation V2)
J3	16/12/2026	Phase 3 P1 terminée (durcissement)
J4	18/12/2026	Répétition préproduction terminée — HARD GATE
CHECKLIST FINALE
☑ V2 installée sur le VPS
☑ Base myjobpilot_v2_db créée + migrations
☑ Superuser ABD créé
☑ .env V2 créé (nouvelles valeurs)
☑ venv V2 + dépendances (dont gunicorn)
☑ staticfiles V2 (163 fichiers)
☑ logs/ V2 créé
☑ Service systemd V2 (3 workers, port 8002)
☑ Config Nginx V2 (domaine myjobpilot.adserv.fr)
☑ Crons V2 (purge_rgpd, purge_journal)
☑ Backup V2 (myjobpilot_v2_db)
☑ Sudoers V2 (myjobpilot-v2-restart)
☑ Smoke tests (accueil, login, admin, API, emails)
☑ UptimeRobot vérifié
☑ V1 supprimée (service, dossier, Nginx, base, crons, sudoers)
☑ J4 atteint — V2 en production
