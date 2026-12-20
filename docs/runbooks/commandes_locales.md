# Commandes locales MyJobPilot V2

Depuis le dépôt sur le Mac, `./check` lance Ruff, Django check et les tests Django.
Il utilise `.venv` et la configuration locale Django. Configurez PostgreSQL et
une base de développement adaptée aux tests Django avant de le lancer.

```bash
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip install '.[dev]'
./check
```

Après modification, faites votre commit et votre push sur main. Puis
`./deploy` attend la CI du SHA poussé et
demande le déploiement via GitHub Actions. Il ne fait aucun commit ni push.
Pour lancer aussi les vérifications locales, utilisez `./check` séparément.
Le workflow vérifie le SHA demandé et les autorisations de production.
Il faut Git, GitHub CLI (`gh auth login`) et les prérequis de
[deploy.md](deploy.md). Consultez Actions pour le résultat du déploiement.

Pour utiliser simplement `check` et `deploy` dans zsh, depuis la racine du
dépôt, affichez `pwd -P` puis ajoutez à votre `~/.zshrc` les alias avec le
chemin absolu obtenu, par exemple

```zsh
alias check='/chemin/absolu/du/depot/check'
alias deploy='/chemin/absolu/du/depot/deploy'
```

Rechargez avec `source ~/.zshrc`. Les alias fonctionnent depuis tout dossier.
Le lancement reste soumis à la configuration et aux approbations GitHub
production. Un envoi de demande réussi ne garantit pas la réussite du VPS.
