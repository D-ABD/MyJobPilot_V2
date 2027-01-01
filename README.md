# MyJobPilot V2

MyJobPilot accompagne les élèves dans leur recherche d’alternance et permet aux équipes de CFA de suivre leurs démarches. L’application regroupe notamment les prospections, les relances, les documents et les tableaux de bord.

## Stack

- Python 3.12
- Django 5.2.20 et Django REST Framework 3.18.2
- PostgreSQL 18.1, version utilisée en développement et en CI

## Installation locale

Prérequis

- Git, Python 3.12 et PostgreSQL installé et démarré
- Un accès au dépôt GitHub et un compte PostgreSQL autorisé à créer des rôles et des bases

```bash
git clone https://github.com/D-ABD/MyJobPilot_V2.git
cd MyJobPilot_V2
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Dans `.env`, remplacez `SECRET_KEY` par une clé aléatoire locale et renseignez le mot de passe du rôle PostgreSQL dans `DATABASE_URL`. Vous pouvez générer une clé avec `python -c 'import secrets; print(secrets.token_urlsafe(64))'`. Ne partagez pas cette clé et ne versionnez pas `.env`.

L’exemple fournit ce DSN fictif à adapter localement

```text
postgresql://user:pass@localhost:5432/myjobpilot_v2_db
```

Si le mot de passe contient des caractères réservés dans une URL, encodez-les dans le DSN. Ne réutilisez pas les valeurs d’exemple en production.

## PostgreSQL et premier démarrage

Les commandes suivantes supposent un compte d’administration PostgreSQL nommé `postgres`. Adaptez ce nom à votre installation. Le droit `CREATEDB` permet au lanceur de tests Django de créer sa base de test locale.

```bash
createuser -U postgres --createdb --pwprompt myjobpilot_v2_user
createdb -U postgres --owner=myjobpilot_v2_user myjobpilot_v2_db
```

Configurez ensuite `DATABASE_URL` dans `.env` avec le rôle, son mot de passe et la base créée. En production, limitez les privilèges du rôle selon les besoins et la procédure de migration.

```bash
python manage.py check
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Ouvrez http://localhost:8000. Le superutilisateur créé reçoit le rôle métier administrateur. Le serveur `runserver` est destiné au développement.

## Configuration

Django charge le fichier `.env` à la racine. Les variables déjà présentes dans l’environnement restent prioritaires. `.env.example` fournit des valeurs fictives pour démarrer.

| Variable | Usage |
| --- | --- |
| DJANGO_SETTINGS_MODULE | Module de configuration Django, défini par manage.py par défaut |
| SECRET_KEY | Clé secrète Django, obligatoire |
| DEBUG | Mode développement, `True` en local, `False` en production |
| ALLOWED_HOSTS | Hôtes autorisés, séparés par des virgules |
| CSRF_TRUSTED_ORIGINS | Origines de confiance avec schéma, séparées par des virgules |
| SITE_URL | URL publique utilisée dans les liens des emails |
| DATABASE_URL | DSN PostgreSQL, à renseigner explicitement |
| DEFAULT_FROM_EMAIL | Expéditeur des emails |
| SUPPORT_EMAIL | Adresse de support affichée dans les emails |
| ADMINS | Contacts administrateurs au format `Nom:email,Autre nom:autre@email` |
| EMAIL_HOST | Serveur SMTP |
| EMAIL_PORT | Port SMTP |
| EMAIL_USE_TLS | Activation de TLS pour SMTP |
| EMAIL_HOST_USER | Identifiant SMTP |
| EMAIL_HOST_PASSWORD | Mot de passe SMTP |
| DEMO_PASSWORD | Mot de passe utilisé par la commande de création de données de démonstration |
| LBA_API_KEY | Clé de l’API La bonne alternance, si disponible |
| TRUST_PROXY_SSL_HEADER | Fait confiance à X-Forwarded-Proto si activé |
| SECURE_HSTS_SECONDS | Durée HSTS en secondes en production |
| SECURE_HSTS_INCLUDE_SUBDOMAINS | Inclut les sous-domaines dans HSTS |
| SECURE_HSTS_PRELOAD | Active le paramètre preload de l’en-tête HSTS |
| LOG_FILE | Chemin facultatif du fichier de journal, dans un répertoire existant et inscriptible |
| LOG_MAX_BYTES | Taille de rotation du journal fichier |
| LOG_BACKUP_COUNT | Nombre de sauvegardes du journal |

Sans `LOG_FILE`, les journaux sont envoyés sur stderr. Les options de confiance du proxy et de HSTS doivent être validées pour l’environnement de déploiement. N’activez la confiance dans X-Forwarded-Proto que si le proxy de confiance remplace cet en-tête. Validez TLS sur tous les sous-domaines concernés avant d’activer includeSubDomains ou preload.

## Utilisation

- **Élève** — suit ses démarches, ses relances et ses documents.
- **Superviseur** — consulte et accompagne les élèves de son périmètre autorisé.
- **Administrateur** — gère les comptes, les périmètres et les imports, et accède aux tableaux de bord administratifs.

Les documents acceptés sont PDF, JPG/JPEG, PNG, DOC, DOCX et ODT. La taille maximale est de 5 MiB par document et le quota de 20 MiB par élève. Le contenu est stocké dans un champ PostgreSQL BinaryField.

## Vérifications et tests

Avec l’environnement virtuel actif et PostgreSQL disponible, installez les outils de développement, dont le lecteur PDF utilisé par les tests d’export.

```bash
python -m pip install ".[dev]"
python manage.py check
python manage.py test
```

Pour mesurer la couverture

```bash
coverage run --source=admin_dashboard,comptes,core,documents,entreprises,rgpd,staff,myjobpilot manage.py test
coverage report -m
coverage html
```

Le rapport HTML local est produit dans `htmlcov/`. GitHub Actions exécute pip-audit, le contrôle Django, les tests Django, les tests de rétention et le seuil de couverture. Consulter le résultat CI du commit concerné ; les anciens nombres de tests et rapports de couverture ne sont pas des garanties actuelles.

## Cache

Le code accepte une URL Redis facultative via `CACHE_URL`. Sans cette variable, il utilise le cache local en mémoire (LocMemCache), qui n’est pas partagé entre processus Gunicorn. Le VPS est rapporté avec trois workers ; vérifier la configuration effective de `CACHE_URL` avant de supposer que les workers partagent le cache ou ses invalidations.

## Exploitation et déploiement

Le déploiement de production s’effectue depuis le Mac avec `bash deploy`, après push sur `main` et CI réussie. Le script local attend la CI puis appelle `scripts/deploy-remote.sh` par SSH. Voir [Commandes locales](docs/runbooks/commandes_locales.md) et [Déploiement](docs/runbooks/deploy.md).

Le déploiement MyJobPilot rapporté en décembre 2026 utilise `/srv/apps/myjobpilot/app`, une venv séparée et systemd/Nginx. Le statut daté et les chemins rapportés sont dans [Audit/STATUS.md](Audit/STATUS.md). Les répertoires de production, le fichier `.env`, la base et les journaux ne font pas partie des sources Git.

## Support

Les adresses de contact se configurent avec `SUPPORT_EMAIL` et `ADMINS`. Pour l’état courant, consulter [le statut MyJobPilot](Audit/STATUS.md). Le [plan d’action de décembre 2026](Audit/plan_action_myjobpilot_v2_20261214_01h21_VALIDE.txt) reste conservé comme historique.
