# Incident et récupération VPS

## Première réaction

1. Noter l’heure UTC, le symptôme et l’application concernée.
2. Examiner systemctl status puis journalctl -u pour l’unité concernée. Masquer les données sensibles avant partage.
3. Vérifier l’espace avec df -h et les ports avec ss -lnt. Distinguer Nginx, Gunicorn et PostgreSQL.
4. Éviter les redémarrages en série, migrations et purges tant que la cause est inconnue.

## Sauvegarde V2 en échec

Vérifier myjobpilot-v2-backup.service, son journal, le stockage et l’accès à PostgreSQL. Conserver les archives existantes. Vérifier le SHA-256 depuis le répertoire de l’archive avec les droits appropriés. Le checksum ne prouve pas à lui seul la restaurabilité.

## Email en échec

Vérifier myjobpilot-v2-mail.service, l’âge de l’archive dominicale et les droits des fichiers. Contrôler l’authentification SMTP via le fournisseur. Les alertes génériques utilisent un profil distinct du mail V2. Ne pas afficher les mots de passe ni activer un débogage SMTP non expurgé.

## Restauration

Suivre [backup_postgresql.md](backup_postgresql.md). Utiliser une instance isolée et la clé privée age conservée hors VPS. Le propriétaire a rapporté une restauration isolée sur Mac réussie le 19/12/2026, avec 46 lignes de migrations. Cela ne valide pas les rôles, ACL ni toutes les données métier en production.

## Perte complète du VPS

1. Préparer un serveur de remplacement et vérifier l’accès SSH de secours.
2. Réinstaller les paquets et versions selon l’inventaire, recréer comptes et permissions après validation.
3. Récupérer le dépôt et les configurations depuis des sources sécurisées. Les secrets, clés TLS et clés privées doivent être disponibles séparément.
4. Récupérer une archive chiffrée hors serveur, vérifier le checksum puis restaurer en environnement isolé. Vérifier rôles, migrations, données et médias nécessaires.
5. Reconstituer Nginx, TLS, systemd et tâches planifiées. Contrôler en staging avant tout changement DNS ou remise en production.
6. Valider santé HTTP, accès utilisateurs, emails et sauvegardes. Documenter les résultats.

La procédure complète RAP_APP, les médias V2 à sauvegarder, les objectifs RPO/RTO et l’accès aux secrets de reprise restent à confirmer. Une sauvegarde de la seule base ne couvre pas nécessairement les fichiers du serveur.
