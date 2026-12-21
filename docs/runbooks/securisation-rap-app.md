# Sécurisation des données RAP_APP

Cette procédure concerne les sauvegardes et médias de RAP_APP. Le rapport
du 21/12/2026 est une photographie historique. Confirmer l'état actuel avant
toute modification. Préserver les données et le fonctionnement des tâches.

## Inventaire sur le VPS

1. Confirmer hostname, whoami et pwd. Arrêter si l'hôte est inattendu.
2. Relever les propriétaires, modes et permissions des parents de
   /srv/backups/rap_app et /srv/apps/rap_app/shared/media/cerfa_remplis.
   Examiner aussi les ACL si getfacl est disponible.
3. Identifier les comptes qui produisent, lisent, restaurent ou envoient les
   sauvegardes, ainsi que les tâches planifiées et leurs chemins. Ne pas
   afficher les commandes cron contenant des identifiants.
4. Vérifier la configuration Nginx et les contrôles d'accès de l'application
   pour déterminer si un document peut être servi sans authentification.
   Utiliser un fichier de test non sensible pour les contrôles HTTP.
5. Vérifier la dernière sauvegarde et la possibilité de restauration isolée.
   Identifier une copie chiffrée hors VPS et la rétention effective.

## Ajustements ciblés

Avant toute modification, conserver les métadonnées des seuls chemins
concernés dans un emplacement protégé root pour permettre leur restauration.
Ne pas copier les secrets ou les données personnelles dans Git.

Après identification des consommateurs, choisir les droits minimaux.
Un dump accessible uniquement à son propriétaire peut être en 600, et son
répertoire en 700 si aucun autre compte ne doit y accéder. Si un groupe
doit lire, définir un groupe dédié et des permissions adaptées. Vérifier les
nouveaux fichiers créés par les tâches, leur umask et la rotation.

Pour les médias, vérifier les besoins de Gunicorn et de Nginx ainsi que les
permissions des parents. Les permissions Unix seules ne protègent pas un
document servi par HTTP. Traiter une exposition confirmée avec une règle
d'accès appropriée, testée avant rechargement Nginx.

Éviter tout chmod récursif global, suppression, déplacement ou changement
de propriétaire sans inventaire des dépendances. Ne pas modifier les
sauvegardes historiques avant d'avoir confirmé leur usage.

## Vérification et retour

Contrôler la lecture par les comptes autorisés et le refus pour un compte
non autorisé, puis vérifier les services et le prochain cycle de sauvegarde.
En cas de régression, restaurer uniquement les métadonnées des chemins modifiés
à partir du relevé protégé. Toute modification Nginx exige nginx -t et un
rechargement approuvé. Documenter les résultats dans Audit/STATUS.md.
