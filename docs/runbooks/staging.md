# Staging V2 — procédure manuelle

## État et périmètre

Runbook L4.2. Ce document prépare la recette. L'installation et les essais
sur le staging réel restent à effectuer et à consigner par l'exploitant.
Aucune opération VPS automatique, aucun déploiement de production.
J4 reste bloqué tant que la recette, la restauration et les contrôles de
préproduction n'ont pas été validés par le propriétaire.

## Préparation

Responsable, accès, hébergeur, nom DNS, terminaison TLS, serveur WSGI,
chemins, service PostgreSQL, stockage et méthode de collecte des mails
À CONFIRMER — non fournis. Restreindre l'accès au staging aux personnes
autorisées. Utiliser uniquement des comptes et données synthétiques.
Ne copier aucune base de production.

Prévoir une base PostgreSQL et un rôle dédiés au staging, distincts de la
production, et un environnement Python 3.12 isolé. Utiliser un commit
identifié de main et noter son SHA. Configurer les secrets hors Git dans
l'environnement du service ou un fichier .env protégé. Ne pas publier les
valeurs dans les logs, captures ou rapports.

Variables à renseigner dans l'environnement du service

- SECRET_KEY : clé aléatoire propre au staging, conservée dans un coffre.
- DEBUG=False, ALLOWED_HOSTS : nom DNS de staging autorisé.
- SITE_URL : URL HTTPS de staging. CSRF_TRUSTED_ORIGINS : origine HTTPS
  correspondante, sans chemin.
- DATABASE_URL : DSN PostgreSQL du rôle et de la base de staging.
- DEFAULT_FROM_EMAIL, SUPPORT_EMAIL, ADMINS : adresses synthétiques sous
  example.invalid. ADMINS suit le format Nom:email, séparé par des virgules.
- EMAIL_HOST et EMAIL_PORT : serveur SMTP de capture isolé et son port.
  EMAIL_USE_TLS doit correspondre au serveur de capture. Ne pas configurer
  d'identifiants SMTP de production. Bloquer les sorties SMTP externes et
  vérifier que le serveur de capture ne relaie aucun message.
- TRUST_PROXY_SSL_HEADER=True uniquement si un proxy maîtrisé remplace
  systématiquement X-Forwarded-Proto et empêche l'accès direct à Django.
- SECURE_HSTS_INCLUDE_SUBDOMAINS et SECURE_HSTS_PRELOAD restent désactivés
  sauf validation explicite du TLS de tous les sous-domaines et des
  conditions de préchargement. Voir myjobpilot/settings.py.
- LOG_FILE et paramètres de rotation : vérifier les droits et la destination
  retenue dans settings.py. Les valeurs d'infrastructure restent à confirmer.

## Installation et contrôles manuels

Depuis une copie dédiée au staging, après validation de DATABASE_URL et
de l'environnement par l'exploitant, installer les dépendances dans un venv.
Les commandes suivantes sont à exécuter uniquement sur le staging autorisé.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py check
python manage.py check --deploy
python manage.py showmigrations
python manage.py migrate --plan
```

Examiner les avertissements et le plan de migration. Vérifier la sauvegarde
et la procédure de restauration dans backup_postgresql.md avant toute
migration. Après accord sur le staging isolé, appliquer les migrations puis
collecter les fichiers statiques selon la configuration du serveur.

```bash
python manage.py migrate --noinput
python manage.py migrate --check
python manage.py collectstatic --noinput
```

Configurer manuellement le serveur applicatif et Nginx avec TLS selon
l'infrastructure validée. Les commandes de démarrage et chemins de services
sont À CONFIRMER — non fournis. Ne pas utiliser runserver comme serveur
de production. Créer uniquement des comptes synthétiques via les parcours
autorisés, sans utiliser d'identité réelle.

## Recette fonctionnelle

Sur le navigateur de staging, consigner résultat, date, SHA et opérateur.

- Accueil accessible, CSS, icônes et fichiers statiques chargés.
- Connexion et déconnexion avec un compte synthétique. Vérifier la protection
  CSRF sur les formulaires et la redirection vers le tableau de bord attendu.
- Élève : consulter son espace, ajouter et télécharger un document de test
  autorisé, vérifier les quotas et le refus d'accès au document d'un autre.
- Superviseur : consulter un élève du périmètre et vérifier le refus hors scope.
- Administrateur : ouvrir le tableau de bord et tester les imports synthétiques.
- API : vérifier /api/entreprises/ et /api/prospections/ avec les rôles
  autorisés et vérifier l'absence de données hors périmètre.
- Déclencher un email de test vers une adresse example.invalid et vérifier
  sa présence dans le collecteur isolé, sans livraison externe.
- Vérifier une URL inconnue (404). Pour 500, utiliser un scénario contrôlé
  dans un environnement jetable isolé, sans exposer de route de panne.
  Vérifier la réponse générique avec DEBUG=False et l'absence de détails
  sensibles. Documenter tout contrôle restant à effectuer.

## Contrôle Nginx et imports CSV

Dans le bloc Nginx recevant les requêtes vers Django, configurer :

```nginx
client_max_body_size 10m;
```

10m représente 10 × 1024 × 1024 octets pour le corps HTTP complet,
enveloppe multipart comprise. Vérifier avec nginx -t sur le staging ;
faire appliquer la configuration par l'exploitant autorisé. Vérifier la
configuration effective du bon hôte et de la bonne route.

Avec une session administrateur synthétique et un jeton CSRF valide, envoyer
un CSV valide sous la limite sur les imports élèves et entreprises.
Vérifier le compte rendu et les créations attendues. Envoyer ensuite un
corps multipart dépassant 10 MiB. Attendre HTTP 413 et confirmer dans les
journaux Nginx que le rejet vient du proxy, sans import en base.
Ne conserver aucune donnée personnelle dans les preuves.

La garde Django Content-Length complète le proxy. Un en-tête absent ou
falsifié ne constitue pas une protection complète. Vérifier Nginx à chaque
revue, notamment si l'application devient directement accessible.

## Cache et limites

LocMemCache est indépendant pour chaque processus. Les invalidations ne sont
pas partagées entre workers. Ouvrir un lot P2 Redis/Memcached et valider un
cache partagé avant tout passage en multi-worker en production. Vérifier
aussi les conditions TLS avant d'activer HSTS sur les sous-domaines.

## Sortie et retour arrière

Consigner les résultats et écarts sans secrets dans un compte rendu protégé.
En cas d'échec, suspendre la recette, identifier le commit et suivre la
procédure de sauvegarde/restauration sur une base isolée. Confirmer les
résultats des migrations et de la restauration avec le DBA. Ne prononcer
aucun GO production avant validation de J4 par le propriétaire.
