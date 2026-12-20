# Commandes locales MyJobPilot V2

Depuis le dépôt sur le Mac, `check` lance Ruff, Django check et les tests Django
à la demande. Il utilise `.venv` et la configuration locale Django. Configurez
PostgreSQL et une base de développement adaptée aux tests Django.

```bash
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip install '.[dev]'
./check
```

Après votre commit et votre push sur main, `deploy` attend la CI du SHA poussé,
vérifie que main est toujours à ce SHA puis se connecte au VPS depuis le Mac.
Il lance `scripts/deploy-remote.sh` via SSH. Ce script sauvegarde PostgreSQL,
met à jour le code et les dépendances, applique les migrations, collecte les
statiques, redémarre le service et vérifie HTTPS. Il ne fait aucun commit ni push.

## Prérequis de la commande deploy

- Git et GitHub CLI connecté (`gh auth login`), avec accès aux variables de
  l'environnement `production` du dépôt.
- Variables `DEPLOY_ENABLED=true`, `DEPLOY_HOST` et `DEPLOY_USER` dans cet
  environnement. Le drapeau autorise aussi le lancement local.
- Clé dédiée dans `~/.ssh/myjobpilot_v2_deploy` ou chemin indiqué par
  `MYJOBPILOT_SSH_KEY`. SSH doit fonctionner en mode non interactif.
- Clé hôte du VPS vérifiée indépendamment et présente dans les hôtes connus
  du Mac. La vérification SSH stricte est activée.
- Sur le VPS, Git, Python dans le venv, curl, flock et les droits sudo limités
  du compte de déploiement sont nécessaires. Voir [deploy.md](deploy.md).

La commande locale ne passe pas par un job GitHub Actions et les approbations
de l'environnement GitHub ne s'appliquent pas à cette connexion. Lancez-la
après votre décision de mise en production. Le workflow manuel GitHub reste
disponible avec ses protections. Les deux chemins utilisent le même script
sur le VPS et un verrou commun.

Pour utiliser simplement `check` et `deploy` dans zsh, affichez `pwd -P` depuis
la racine du dépôt puis ajoutez à `~/.zshrc` les alias avec le chemin absolu :

```zsh
alias check='/chemin/absolu/du/depot/check'
alias deploy='/chemin/absolu/du/depot/deploy'
```

Rechargez avec `source ~/.zshrc`. Les alias fonctionnent depuis tout dossier.
