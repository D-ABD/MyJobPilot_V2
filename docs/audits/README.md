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

## Couverture en CI

La configuration `.coveragerc` mesure les huit applications du projet et
exclut les migrations, les tests et les fichiers `__init__.py`. La CI lance
la suite avec coverage puis `coverage report`, qui échoue sous 88 %.

L0.1 annonçait 95 % sur 8 508 instructions, en incluant les tests et les
migrations. La somme des lignes du rapport historique donne environ 90,32 %
sur 3 927 instructions après les exclusions ci-dessus. Le total des lignes
non couvertes du rapport historique (380) diffère de son total annoncé (397).
Cette estimation sert de point de départ, avec une marge de deux points
environ. La première exécution CI mesurera la référence actuelle avec cette
configuration. Réexaminer le seuil après cette mesure et augmenter la
couverture des chemins sensibles avant de le relever.

## CDN et intégrité des ressources — L3.9 / D6

Décision D6 maintenue. Le traitement SRI ou l'hébergement local est différé,
en P2 non bloquant. Les versions sont fixées dans les URL, sans attribut
integrity sur les ressources concernées.

- templates/base.html charge Bootstrap CSS et le bundle JavaScript 5.3.3,
  ainsi que Bootstrap Icons 1.11.3 depuis jsDelivr.
- templates/partials/_chart_scripts.html charge Chart.js 4.4.1 depuis
  jsDelivr.

Une compromission du CDN ou de la chaîne de publication peut modifier le
code exécuté par le navigateur. Une indisponibilité du CDN peut aussi
affecter l'affichage ou les graphiques. Le verrouillage des versions dans
les URL ne garantit pas l'intégrité des octets reçus.

Lors de la reprise, vérifier les empreintes des fichiers exacts auprès des
sources officielles et ajouter integrity et crossorigin pour les ressources
compatibles, ou héberger les fichiers localement avec leurs licences et une
procédure de mise à jour. Pour les polices chargées par CSS, examiner aussi
les dépendances secondaires. Tester les pages, les graphiques et la
navigation après changement. Aucun hash n'a été ajouté ni vérifié dans ce
lot.
