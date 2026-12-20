# Archivage des scripts et configurations VPS

Objectif : pouvoir reconstruire les tâches d'exploitation après perte du VPS.
L'inventaire et les déclencheurs figurent dans [SCRIPTS](SCRIPTS.md) et
[SCHEDULES](SCHEDULES.md). Les fichiers exécutables du VPS restent à collecter
et à valider avant leur versionnement.

## Périmètre

- Scripts d'administration MyJobPilot, monitor root et helpers d'alerte.
- Unités et timers systemd, règles sudoers limitées et exemples cron.
- Modèles Nginx et procédures de sauvegarde/restauration.
- RAP_APP : inventorier les dépendances avant retrait. Ne pas réinstaller
  automatiquement ses anciens scripts lors de la reconstruction.

## Collecte et revue

1. Confirmer l'hôte et relever chemins, propriétaires, modes, déclencheurs
   et dépendances. Ne lancer aucun script pendant la collecte.
2. Préparer des modèles expurgés hors des chemins actifs. Remplacer les
   valeurs sensibles par des paramètres explicites. Exclure les .env,
   clés privées, mots de passe, données personnelles et dumps.
3. Vérifier manuellement chaque modèle et son historique avant commit.
   Un détecteur de secrets ne garantit pas à lui seul l'absence de secrets.
4. Classer chaque fichier comme exemple à installer ou documentation.
   Documenter les droits requis et les paramètres à fournir hors Git.
5. Contrôler la syntaxe dans un environnement isolé et faire approuver
   l'installation avant toute commande sur le VPS.

## Restauration

Restaurer d'abord les accès et secrets depuis le gestionnaire de secrets,
puis installer les fichiers root-owned avec les permissions documentées.
Vérifier les unités avec systemd-analyze verify et les règles avec visudo -c.
Vérifier Nginx avec nginx -t avant tout rechargement. Comparer les crontabs
avant installation pour préserver les tâches existantes. Activer les timers
seulement après validation des services correspondants. Tester une restauration
PostgreSQL isolée selon [le runbook](../runbooks/backup_postgresql.md).

Aucune commande de ce document n'est exécutée automatiquement. Les chemins
réels, les paramètres réseau et les accès sont à confirmer sur le nouvel hôte.
