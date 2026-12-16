# Release et retour arrière — répétition sur staging

## Portée

L4.3 fournit la procédure manuelle. Aucune release, migration ou restauration
n'est exécutée par la rédaction de ce document. Le staging et les accès
d'exploitation restent à confirmer. J4 bloque toute release de production
tant que les preuves de restauration, migrations et recette ne sont pas
validées par le propriétaire. Aucun déploiement VPS automatique.

## Responsabilités et prérequis

Le propriétaire décide GO/NO-GO. L'exploitant exécute et consigne les
opérations avec le DBA pour PostgreSQL. Noms, suppléants, accès, fenêtre,
services, commandes de démarrage et emplacement des preuves
À CONFIRMER — non fournis. Prévoir un canal d'alerte et un accès au runbook
hors du serveur. Voir backup_postgresql.md pour la sauvegarde et la
restauration et staging.md pour l'isolation et la recette.

Identifier les SHA du candidat et de la version stable précédente, les
versions Python/PostgreSQL et les migrations prévues. Préparer deux copies
du code et des environnements distincts. En staging, utiliser exclusivement
une base synthétique dédiée. Vérifier l'hôte et le nom de la base sans
afficher DATABASE_URL ni les secrets. Bloquer les mails externes. Prévoir
une sauvegarde chiffrée vérifiée et une copie de restauration indépendante.
Confirmer la compatibilité des versions de code et de schéma avant le GO.

## Répétition sur staging isolé

1. Préparer un état synthétique de la version stable avec des données
   témoins. Relever les tables, les migrations appliquées et les témoins.
2. Prendre un snapshot PostgreSQL de cet état avec la procédure approuvée
   de backup_postgresql.md. Consigner empreinte, taille, durée et accès.
   Restaurer le snapshot dans une nouvelle base isolée pour répéter la
   mise à niveau. Vérifier les témoins et la connexion de cette copie.
3. Pointer explicitement le candidat vers cette copie. Vérifier les réglages
   et le plan de migration avant toute écriture. Les commandes ci-dessous
   sont destinées à l'exploitant sur cette copie seulement.

```bash
python manage.py check
python manage.py check --deploy
python manage.py showmigrations
python manage.py migrate --plan
```

4. Après revue du plan et confirmation du snapshot, répéter dans cet ordre.
   Arrêter à la première erreur. Les commandes supposent que le service
   utilise le bon environnement et que les chemins de fichiers statiques
   sont configurés pour le staging.

```bash
python manage.py migrate --noinput
python manage.py migrate --check
python manage.py collectstatic --noinput
python manage.py showmigrations
```

5. Redémarrer ou recharger le service applicatif de staging selon la
   procédure d'exploitation approuvée. Vérifier HTTPS, accueil, login et
   logout, espaces élève/superviseur/admin, API et périmètres, documents,
   fichiers statiques et capture des emails selon staging.md. Vérifier
   les erreurs applicatives, les tables et les témoins synthétiques.
   Exécuter les tests ciblés et la suite complète sur une base de test
   isolée autorisée.

```bash
python manage.py test comptes.tests.test_models core.tests.test_settings entreprises.tests.test_models documents.tests.test_models rgpd.tests.test_models staff.tests.test_models admin_dashboard.tests.test_views
python manage.py test
```

Consigner le SHA, les durées, résultats, écarts et décision dans un registre
protégé hors Git, sans données personnelles ni secrets.

## Arrêt et retour arrière

Arrêter en cas de sauvegarde non restaurable, migration en erreur,
incompatibilité de schéma, témoin manquant, échec des tests ou de la
recette, fuite de données, ou erreurs de service. Suspendre les écritures
sur l'environnement concerné selon la procédure approuvée et alerter
le propriétaire et le DBA.

Simuler d'abord en staging le retour au code stable uniquement si ce code
est compatible avec le schéma après migration. Utiliser son environnement
de dépendances, recharger le service et répéter les contrôles de santé.
Si la compatibilité manque, arrêter le service de staging et restaurer
le snapshot dans une nouvelle base isolée selon backup_postgresql.md.
Vérifier migrations, intégrité, témoins et connexion avant de basculer le
service vers la copie validée. Conserver la base en échec pour diagnostic.

Ne jamais tester une migration SQL destructive sur l'unique copie.
Une restauration peut perdre les écritures postérieures au snapshot.
Pour la production, toute décision de restauration, de perte de données
ou de reprise des écritures exige l'accord du propriétaire et du DBA.
Ne pas supprimer ni réécrire les migrations déjà appliquées.

## Décision de release

GO uniquement après sauvegarde restaurée et vérifiée, répétition réussie,
contrôles de santé et de sécurité concluants et validation explicite de
J4. Le propriétaire autorise séparément la release de production. Si une
preuve manque, NO-GO. Les modalités de bascule et de supervision réelles
restent À CONFIRMER — non fournies.
