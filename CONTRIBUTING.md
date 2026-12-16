# Contribuer à MyJobPilot V2

## Préparer une modification

Créer une branche depuis main à jour. Utiliser Python 3.12 et une base
PostgreSQL locale dédiée. Suivre la configuration de README.md et ne jamais
versionner .env, des identifiants, des données personnelles ou des dumps.

```bash
git switch main
git pull --ff-only
git switch -c ma-modification
python -m pip install -r requirements.txt
python -m pip install ".[dev]"
```

Activer le venv avant les installations. Configurer .env et la base locale
selon README.md. Les tests Django créent une base de test PostgreSQL distincte ;
le rôle local doit disposer des droits nécessaires.

## Vérifier

```bash
python -m ruff check .
python manage.py check
python manage.py test
```

Ruff est épinglé dans pyproject.toml. Le contrôle CI bloque sur les règles
E9, F63, F7 et F82. Les règles de style et de tri des imports pourront être
ajoutées après mesure des violations existantes. Éviter les reformatages
massifs dans une modification fonctionnelle. Le formatage global n'est pas
bloquant actuellement.

## Soumettre une modification

Ajouter les tests adaptés, examiner git diff et ouvrir une pull request
vers main. Décrire le changement, les vérifications et les risques. Attendre
la revue et la CI avant fusion. Ne pas inclure de secrets dans les commits,
les logs ou les captures.
