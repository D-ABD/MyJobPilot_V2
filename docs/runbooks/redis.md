# Cache partagé Redis

La configuration utilise LocMemCache tant que CACHE_URL est vide. Redis est
optionnel et n'est pas installé ou activé par un push. Django utilise son backend
Redis natif avec redis-py. Les données de cache doivent rester reconstructibles.

## Préparation sur le VPS

1. Vérifier la mémoire disponible et les applications partageant le serveur.
2. Installer Redis depuis les dépôts Ubuntu approuvés. Vérifier sa version et
   son état avec `redis-server --version` et `systemctl status redis-server`.
3. Limiter l'écoute à loopback ou à un socket local. Ne pas exposer 6379 sur
   Internet. Configurer une authentification adaptée et une limite mémoire avec
   une politique d'éviction adaptée au cache. Vérifier la configuration effective.
4. Installer les dépendances Python de la nouvelle release. Configurer CACHE_URL
   dans l'environnement privé de MyJobPilot, par exemple une URL redis:// locale.
   Utiliser rediss:// avec validation TLS si une connexion distante est nécessaire.
   Ne jamais inscrire un mot de passe dans Git ou les journaux.

## Activation et contrôle

Après sauvegarde de la configuration et validation de la fenêtre, définir
CACHE_URL pour le service, puis redémarrer myjobpilot_v2. Vérifier les journaux,
HTTPS et une écriture/lecture du cache depuis deux processus Django distincts.
Vérifier les parcours métier et l'absence de fuite entre utilisateurs. Les
sessions Django ne changent pas de backend dans cette configuration.

## Retour

Retirer CACHE_URL de l'environnement du service et redémarrer le service dans
une fenêtre approuvée. Vérifier HTTPS et les parcours métier. Les entrées Redis
peuvent rester présentes jusqu'à expiration. Ne pas purger une instance partagée.
