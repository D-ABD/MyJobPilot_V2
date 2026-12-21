# Surveillance MyJobPilot V2

Le script `scripts/monitor-v2.sh` contrôle sans modification le service,
la réponse HTTPS, l'occupation de / et la mémoire disponible sur Ubuntu.
Il renvoie 1 en cas d'échec. Les seuils initiaux sont 85 % pour / et 90 %
pour la mémoire utilisée. Il ne collecte pas de données métier et n'envoie
aucun email. Vérifier ces seuils selon la charge réelle.

## Vérification manuelle

Depuis le dépôt sur le VPS, lancer `bash scripts/monitor-v2.sh`. Le script
nécessite bash, systemctl, df, awk et curl. Consulter le code retour avec
`echo $?` immédiatement après l'exécution.

## Planification à valider

Choisir une fréquence et un compte sans privilèges capable de lire le dépôt.
Un timer systemd peut exécuter le script et envoyer sa sortie au journal.
Configurer une alerte externe sur échec et vérifier sa réception avant de
considérer la surveillance comme active. Éviter les scripts root modifiables
par un compte applicatif. UptimeRobot reste indépendant de ces contrôles.
Suivre aussi les volumes de sauvegarde et l'expiration TLS.
