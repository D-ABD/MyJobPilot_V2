# Vérification du rangement VPS

Ce contrôle s'effectue sur srv781699 avec un compte autorisé. L'inventaire
historique est dans [docs/vps](../vps/INVENTORY.md). Les chemins doivent être
confirmés sur place avant de déplacer quoi que ce soit.

## Contrôles en lecture seule

```bash
hostname
whoami
pwd -P
systemctl show myjobpilot_v2 -p User -p Group -p WorkingDirectory -p FragmentPath
stat -c '%U:%G %a %n' /home/myjobpilot /home/myjobpilot/MyJobPilot_V2 /home/myjobpilot/MyJobPilot_V2/venv
sudo stat -c '%U:%G %a %n' /var/backups/myjobpilot-v2 /usr/local/sbin/myjobpilot-v2-backup
sudo systemctl list-timers 'myjobpilot*' --all --no-pager
```

Comparer les propriétaires et les permissions aux besoins du service.
Les scripts privilégiés et leurs parents doivent être protégés contre les
modifications non autorisées. Les sauvegardes et secrets restent privés.
Vérifier séparément les chemins RAP_APP, les tâches cron, les volumes Nginx,
les médias et les journaux à partir de l'inventaire. Examiner les noms et
métadonnées uniquement. Ne pas afficher les fichiers .env, clés ou crontabs
contenant des secrets dans un rapport public.

Relever les écarts et leurs dépendances avant toute réorganisation. Aucun
déplacement ou nettoyage automatique n'est prévu. Documenter les corrections
et vérifier les services après une intervention approuvée.
