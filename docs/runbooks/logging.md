# Journaux MyJobPilot V2

Par défaut, les journaux sont envoyés sur stderr. Aucun répertoire de logs
n'est requis. Configurer la collecte, les accès et la rétention du flux dans
l'infrastructure de production.

## Fichier facultatif

LOG_FILE active un fichier de journal dans un répertoire existant et protégé.
Le processus doit pouvoir écrire dans ce répertoire et y renommer les fichiers
pour la rotation. Sous POSIX, les nouveaux fichiers sont créés en 0600 et les
fichiers existants trop ouverts sont refusés. Vérifier également les droits des
archives et du répertoire lors du déploiement.

LOG_MAX_BYTES vaut 5242880 et LOG_BACKUP_COUNT vaut 3 par défaut. Les deux
valeurs doivent être positives. La rotation conserve au plus le fichier courant
et le nombre configuré d'archives. Elle ne fixe pas de durée en jours.
Définir et vérifier la durée de conservation avec l'exploitant. Pour plusieurs
processus, privilégier la collecte de stderr, car la rotation locale standard
n'est pas coordonnée entre processus.

## Vérification en staging

- Confirmer l'identité du processus et les droits du répertoire et des fichiers.
- Vérifier que la console fonctionne sur un système de fichiers en lecture seule
  avec LOG_FILE vide.
- Si le fichier est activé, vérifier la rotation sur des événements synthétiques,
  les permissions des archives et la politique de rétention de l'infrastructure.
- Vérifier que les messages ne contiennent ni paramètres de requête, ni contenu
  de pièces jointes, ni adresses e-mail, ni texte d'exception sensible.
- Confirmer les accès réservés aux opérateurs et documenter les résultats
  avant toute mise en production.
