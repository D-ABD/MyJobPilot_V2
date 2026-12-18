# Déploiement V2 via GitHub Actions et SSH

## État

Le workflow deploy.yml est déclenché manuellement depuis main. Il est désactivé
par défaut. Aucune clé ni permission VPS n'est créée par ce dépôt.
Le premier déploiement exige une validation humaine et un exercice en staging.

## Prérequis à valider

- Configurer un environnement GitHub `production` avec approbateurs requis et
  restriction à main, avant d'autoriser le déploiement.
- Créer une clé SSH dédiée hors Git et limiter son accès au compte de
  déploiement autorisé. Vérifier les droits réels du compte sur le dépôt,
  l'environnement virtuel et le service. Ne pas utiliser une clé personnelle.
- Définir les variables d'environnement GitHub `DEPLOY_HOST`, `DEPLOY_USER`
  et, seulement après validation des prérequis, `DEPLOY_ENABLED=true`.
- Définir les secrets `VPS_SSH_PRIVATE_KEY` et `VPS_SSH_KNOWN_HOSTS` dans
  l'environnement production. Vérifier l'empreinte de la clé hôte par un
  canal indépendant avant d'enregistrer l'entrée known_hosts.
- Prévoir sur le VPS un wrapper de sauvegarde
  `/usr/local/sbin/myjobpilot-v2-backup`, propriété root et non modifiable
  par le compte de déploiement. Il doit sauvegarder la seule base V2,
  contrôler le résultat et échouer si la sauvegarde est invalide.
  Faire valider son code, son stockage et son accès sudo limité par
  l'administrateur. Le script historique /home/abd/backup_myjobpilot.sh
  ne constitue pas à lui seul ce prérequis.
- Vérifier les règles sudo limitées au wrapper et au redémarrage/contrôle de
  myjobpilot_v2, sans accès root général. Confirmer les chemins réels des
  exécutables avec l'administrateur. Le workflow attend /usr/bin/systemctl.
- Confirmer Python, Git, curl, le venv du VPS et l'accès en lecture au remote
  origin. Vérifier que le compte peut utiliser les réglages V2 sans divulguer
  les secrets. Conserver .env hors Git et contrôler ses permissions.

## Exécution

Vérifier la CI du dernier commit de main, le dernier backup restaurable,
la fenêtre de maintenance et le plan de retour. Dans Actions, sélectionner
Déploiement V2 sur main. Le workflow contrôle la CI réussie du SHA,
sérialise les releases et refuse un SHA devenu obsolète. Il sauvegarde,
met à jour le code et les dépendances, vérifie Django et le plan de migration,
applique les migrations, collecte les statiques, redémarre le service puis
contrôle HTTPS. Le contrôle HTTP 200 ne remplace pas les smoke tests métiers.

## Échec et retour

Consulter l'étape en échec et le SHA précédent affiché. Une erreur pendant
une migration peut laisser un schéma partiellement modifié. Suspendre les
écritures selon la procédure approuvée et consulter release.md et
backup_postgresql.md. Le workflow ne restaure jamais automatiquement une base.

L'option rollback_compatible doit rester à false sauf si la compatibilité
du code précédent avec le schéma après migration a été vérifiée. Si elle est
activée, un échec après une migration réussie tente de remettre le code et ses
dépendances, de collecter les statiques et de redémarrer. Vérifier ensuite
manuellement la santé du site. En cas d'échec ou de schéma incompatible,
faire intervenir l'exploitant et le DBA. Une restauration peut perdre les
écritures depuis le backup et exige une décision explicite.

## Validation

Répéter sur staging isolé avec une sauvegarde vérifiée et des données
synthétiques. Tester le refus sans autorisation, le contrôle CI, une release
réussie et le retour compatible. Consigner le SHA et les résultats avant de
valider la première release de production.
