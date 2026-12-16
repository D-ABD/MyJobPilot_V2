# Politique pip-audit

La CI exécute pip-audit sur `requirements.txt` à chaque push sur main et
à chaque pull request vers main. Tout avis signalé fait échouer le contrôle,
quelle que soit sa sévérité. Une erreur de collecte ou d’audit bloque aussi
la CI avec `--strict`.

Le scanner est installé dans un environnement séparé. Un contrôle préalable
interroge les avis pour `python-dotenv==1.0.1`, signalé dans la mesure L0.2,
sans installer cette version. Il vérifie le code de sortie et la présence
d’un avis dans le résultat JSON. Si cet avis est retiré des bases publiques,
réexaminer la version témoin et documenter le changement.

Pour traiter un avis, identifier le paquet et la version corrective, examiner
l’impact, puis soumettre une mise à jour avec les tests. Toute exception
doit être approuvée, datée et documentée avec sa justification et sa date
de réexamen. Aucun avis n’est ignoré automatiquement.

Les mesures historiques et les règles de confidentialité se trouvent dans
[Audit/README.MD](../../Audit/README.MD).
