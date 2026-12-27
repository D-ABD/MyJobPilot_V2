# Sauvegarde et restauration PostgreSQL

## Portée et état

Le code et le wrapper de production créent des dumps PostgreSQL chiffrés avec age et un manifeste SHA-256. Le serveur PostgreSQL de production rapporté est en version 16 ; utiliser des outils PostgreSQL compatibles avec cette version majeure. PostgreSQL 18.1 reste la version de développement et de CI.

Les contrôles communiqués par l’exploitant indiquent :
- timer de sauvegarde quotidienne à 02:00 UTC ;
- timer de rétention quotidienne à 03:00 UTC, avec 30 jours codés dans `scripts/myjobpilot_v2_retention.py` ;
- sauvegarde du 25/12 terminée avec succès, archive de 106506 octets et checksum vérifié ;
- copie du dump du 23/12 sur le Mac, SHA-256 comparé au serveur, déchiffrement age et restauration réussis dans une base temporaire locale ; la vérification a trouvé 29 tables. Cela démontre la lecture de cette archive et sa restauration dans cet environnement, pas un exercice de reprise complète sur un serveur de secours ;
- timer de rétention activé et lancement manuel réussi le 24/12, sans lot expiré à supprimer.

Ce sont des résultats rapportés, pas des contrôles exécutés par ce document. Confirmer les dernières échéances et sorties avec systemd et journald avant intervention. Le runbook de déploiement appelle également le wrapper de sauvegarde avant une release.

## Décisions et accès

- **Responsable et suppléant** : à désigner par le propriétaire du service.
- **RPO/RTO** : à fixer selon le besoin métier. La cadence quotidienne implique une perte potentielle correspondant au temps écoulé depuis la dernière sauvegarde valide.
- **Rétention** : le code conserve 30 jours et n’efface un lot qu’après validation des lots et d’une sauvegarde du jour. Le responsable du traitement/exploitant doit confirmer que cette durée convient.
- **Copie hors VPS** : conserver au moins une copie chiffrée indépendante et vérifier son checksum. Le stockage utilisé et l’accès au support de restauration doivent être documentés séparément.
- **Clé age** : le destinataire public est utilisé sur le VPS ; la clé privée de déchiffrement reste hors VPS et hors Git, dans un stockage protégé accessible au responsable et au suppléant.
- **Restauration** : les rôles PostgreSQL, extensions, règles RLS et permissions nécessaires doivent être vérifiés avec le DBA. Ne jamais inscrire un mot de passe ou DSN réel dans le dépôt ou les logs.

La sauvegarde logique couvre une base, y compris les documents stockés en BinaryField. Elle ne sauvegarde pas les rôles du cluster, la configuration serveur, les secrets ou les fichiers externes. Prévoir leur récupération par la procédure d’exploitation approuvée. Un besoin de restauration à un instant précis demanderait une stratégie distincte.

## Sauvegarde logique chiffrée

Exemple Bash à adapter et faire valider par l’exploitant. Définir
`BACKUP_SERVICE` comme nom du service libpq source approuvé,
`BACKUP_DB` comme nom de la base approuvée, `AGE_RECIPIENT` comme destinataire public age et `BACKUP_DEST` comme chemin
de fichier chiffré unique sur le stockage approuvé. Utiliser un espace
temporaire chiffré et protégé via `TMPDIR`, défini et exporté par
l’exploitant. Vérifier l’identité de la source avant de lancer
la sauvegarde. Ces variables ne doivent pas contenir de mot de passe.

```bash
(
set -euo pipefail
umask 077
: "${TMPDIR:?À confirmer, volume temporaire chiffré}"
: "${BACKUP_SERVICE:?À confirmer}"
[[ "$BACKUP_SERVICE" =~ ^[a-zA-Z0-9_-]+$ ]]
: "${BACKUP_DB:?À confirmer}"
[[ "$BACKUP_DB" =~ ^[a-z][a-z0-9_]*$ ]]
: "${AGE_RECIPIENT:?À confirmer}"
: "${BACKUP_DEST:?À confirmer}"
test ! -e "$BACKUP_DEST"
workdir=$(mktemp -d)
trap 'rm -rf -- "$workdir"' EXIT
psql -X -v ON_ERROR_STOP=1 --dbname="service=$BACKUP_SERVICE dbname=$BACKUP_DB" \
  -c 'SELECT current_database(), current_user, inet_server_addr(), inet_server_port();'
pg_dump --dbname="service=$BACKUP_SERVICE dbname=$BACKUP_DB" --format=custom --file="$workdir/backup.dump"
pg_restore --list "$workdir/backup.dump" > /dev/null
age -r "$AGE_RECIPIENT" -o "$BACKUP_DEST" "$workdir/backup.dump"
shasum -a 256 "$BACKUP_DEST"
wc -c < "$BACKUP_DEST"
)
```

La commande de contrôle affiche la source pour vérification humaine.
Transférer ou vérifier la copie hors serveur avec le mécanisme approuvé.
Déposer aussi une copie de ce runbook dans un espace accessible à l’équipe
hors du serveur source et vérifier son accès depuis un poste de secours.
Consigner date, taille, empreinte du fichier chiffré, résultat et responsable
dans le registre sécurisé. En cas d’échec, alerter l’exploitant et conserver
la dernière sauvegarde valide. Appliquer la politique de rétention seulement
après validation de la copie et de son échéance.


## Rotation locale des sauvegardes

L’implémentation de la rétention locale conserve les lots chiffrés pendant
30 jours. Le nettoyage est exécuté chaque jour à 03:00 UTC, après le timer
de sauvegarde de 02:00 UTC. Il réutilise le verrou
`/var/lib/myjobpilot-v2-backup/backup.lock`.

Le programme ne supprime un lot que si une sauvegarde valide datée du jour
existe, si le nom du lot correspond au format attendu, si le dossier et ses
deux fichiers ont le propriétaire et les permissions attendus, et si la
somme SHA-256 est correcte. Un dossier anormal, un lien symbolique ou une
somme incorrecte arrête le nettoyage sans supprimer de lot. Les dossiers
temporaires et les copies hors serveur ne sont pas gérés par cette rotation.

Tester la logique avec des fichiers temporaires depuis la racine du dépôt :

```bash
python -m unittest discover -s scripts/tests -p "test_*.py" -v
```

Après revue du commit et validation de la politique de conservation, installer
les fichiers depuis le clone approuvé sur le VPS :

```bash
sudo install -o root -g root -m 750 scripts/myjobpilot_v2_retention.py /usr/local/sbin/myjobpilot-v2-retention
sudo install -o root -g root -m 644 systemd/myjobpilot-v2-retention.service /etc/systemd/system/myjobpilot-v2-retention.service
sudo install -o root -g root -m 644 systemd/myjobpilot-v2-retention.timer /etc/systemd/system/myjobpilot-v2-retention.timer
sudo systemd-analyze verify /etc/systemd/system/myjobpilot-v2-retention.service /etc/systemd/system/myjobpilot-v2-retention.timer
sudo systemctl daemon-reload
sudo /usr/local/sbin/myjobpilot-v2-retention --dry-run
```

Le mode `--dry-run` n’efface rien. Si aucune sauvegarde valide du jour
n’existe, le programme indique qu’il saute la rotation. Après vérification
du résultat et approbation de l’activation :

```bash
sudo systemctl enable --now myjobpilot-v2-retention.timer
sudo systemctl list-timers myjobpilot-v2-retention.timer --all --no-pager
```

Contrôler le premier passage avec `systemctl status` et les journaux
`journalctl -u myjobpilot-v2-retention.service`. Cette tâche ne modifie pas
le service de sauvegarde existant et ne supprime pas les copies hors serveur.

## Exercice sur données synthétiques

Exécuter les blocs dans une même session Bash dédiée. Prévoir un `TMPDIR`
exporté sur un volume chiffré et protégé. Préparer deux environnements isolés et vérifier leurs hôtes, ports et rôles
avec le DBA. Ne jamais utiliser la base de production comme source de
l’exercice. Préparer une base synthétique avec les migrations Django du commit
à vérifier et uniquement des données fictives. Configurer hors Git
`SYNTH_SOURCE_SERVICE`, `SYNTH_SOURCE_DB`, `RESTORE_SERVICE`,
`RESTORE_MAINT_DB`, `RESTORE_DB`, `RESTORE_OWNER` et
`AGE_IDENTITY_FILE`. Les noms de bases synthétique et de restauration
doivent commencer respectivement par `myjobpilot_synth_` et
`myjobpilot_restore_`. Le service de restauration doit viser un serveur isolé,
avec le droit de créer une base et de prendre le rôle propriétaire.

Dans la base synthétique uniquement, créer un témoin avant la sauvegarde.
Vérifier au préalable le serveur et le nom de base affichés.

```bash
set -euo pipefail
: "${SYNTH_SOURCE_SERVICE:?À confirmer}"
: "${SYNTH_SOURCE_DB:?À confirmer}"
[[ "$SYNTH_SOURCE_SERVICE" =~ ^[a-zA-Z0-9_-]+$ ]]
[[ "$SYNTH_SOURCE_DB" =~ ^myjobpilot_synth_[a-z0-9_]+$ ]]
source_conn="service=$SYNTH_SOURCE_SERVICE dbname=$SYNTH_SOURCE_DB"
test "$(psql -X -v ON_ERROR_STOP=1 --dbname="$source_conn" -At -c 'SELECT current_database()')" = "$SYNTH_SOURCE_DB"
psql -X -v ON_ERROR_STOP=1 --dbname="$source_conn" \
  -c 'SELECT current_database(), current_user, inet_server_addr(), inet_server_port();'
```

Après validation de l’identité de la source synthétique, créer le témoin
une seule fois sur cette base dédiée.

```bash
psql -X -v ON_ERROR_STOP=1 --dbname="$source_conn" -c \
  "CREATE TABLE backup_restore_probe (id integer PRIMARY KEY, marker text NOT NULL);
   INSERT INTO backup_restore_probe VALUES (1, 'synthetic-control');"
```

Exécuter la procédure de sauvegarde ci-dessus avec
`BACKUP_SERVICE=$SYNTH_SOURCE_SERVICE`, `BACKUP_DB=$SYNTH_SOURCE_DB` et une
destination réservée à l’exercice. Vérifier la connexion affichée avant de
poursuivre.
Définir `SYNTH_BACKUP_FILE` sur ce fichier chiffré. Vérifier son empreinte
avec celle enregistrée. Conserver la sauvegarde chiffrée intacte.

La restauration crée une base neuve. Elle échoue si le nom existe déjà.
Vérifier l’identité du serveur de destination avant création. Ne pas utiliser
`--clean` sur une base existante.

```bash
set -euo pipefail
umask 077
: "${TMPDIR:?À confirmer, volume temporaire chiffré}"
export TMPDIR
: "${RESTORE_SERVICE:?À confirmer}"
: "${RESTORE_MAINT_DB:?À confirmer}"
: "${RESTORE_DB:?À confirmer}"
: "${RESTORE_OWNER:?À confirmer}"
: "${SYNTH_BACKUP_FILE:?À confirmer}"
: "${AGE_IDENTITY_FILE:?À confirmer}"
[[ "$RESTORE_SERVICE" =~ ^[a-zA-Z0-9_-]+$ ]]
[[ "$RESTORE_MAINT_DB" =~ ^[a-z][a-z0-9_]*$ ]]
[[ "$RESTORE_DB" =~ ^myjobpilot_restore_[a-z0-9_]+$ ]]
maintenance_conn="service=$RESTORE_SERVICE dbname=$RESTORE_MAINT_DB"
restore_conn="service=$RESTORE_SERVICE dbname=$RESTORE_DB"
psql -X -v ON_ERROR_STOP=1 --dbname="$maintenance_conn" \
  -c 'SELECT current_database(), current_user, inet_server_addr(), inet_server_port();'
```

Après validation humaine de la destination isolée, déchiffrer et restaurer.

```bash
restore_workdir=$(mktemp -d)
trap 'rm -rf -- "$restore_workdir"' EXIT
age -d -i "$AGE_IDENTITY_FILE" -o "$restore_workdir/restore.dump" "$SYNTH_BACKUP_FILE"
pg_restore --list "$restore_workdir/restore.dump" > /dev/null
createdb --maintenance-db="$maintenance_conn" --owner="$RESTORE_OWNER" "$RESTORE_DB"
started=$SECONDS
pg_restore --dbname="$restore_conn" --role="$RESTORE_OWNER" --no-owner --no-acl \
  --exit-on-error --single-transaction "$restore_workdir/restore.dump"
printf 'Durée restauration en secondes : %s\n' "$((SECONDS - started))"
wc -c < "$restore_workdir/restore.dump"
```

## Contrôles de restauration

Dans la même session, comparer les tables publiques, l’historique des
migrations et la donnée témoin. Une différence fait échouer le contrôle.

```bash
set -euo pipefail
test "$(psql -X -v ON_ERROR_STOP=1 --dbname="$restore_conn" -At -c 'SELECT current_database()')" = "$RESTORE_DB"
for query in \
  "SELECT schemaname || '.' || tablename FROM pg_tables WHERE schemaname = 'public' ORDER BY 1" \
  "SELECT app || ':' || name FROM django_migrations ORDER BY 1" \
  "SELECT id::text || ':' || marker FROM backup_restore_probe ORDER BY id"
do
  psql -X -v ON_ERROR_STOP=1 --dbname="$source_conn" -At -c "$query" > "$restore_workdir/source.txt"
  psql -X -v ON_ERROR_STOP=1 --dbname="$restore_conn" -At -c "$query" > "$restore_workdir/restored.txt"
  diff -u "$restore_workdir/source.txt" "$restore_workdir/restored.txt"
done
test "$(psql -X -v ON_ERROR_STOP=1 --dbname="$restore_conn" -At \
  -c "SELECT marker FROM backup_restore_probe WHERE id = 1")" = "synthetic-control"
psql -X -v ON_ERROR_STOP=1 --dbname="$restore_conn" -c 'SELECT current_user, 1;'
rm -rf -- "$restore_workdir"
trap - EXIT
```

Vérifier ensuite `python manage.py check`, `python manage.py showmigrations`
et les tests PostgreSQL sur une configuration pointant explicitement vers
la base isolée. Confirmer la connexion avant toute commande Django.
Les tests Django utilisent normalement une base de test distincte.
Consigner commit, versions, durée, taille, résultats des contrôles et décision
GO/NO-GO dans un registre hors Git sans données personnelles.

En cas d’échec, arrêter l’exercice, conserver la source chiffrée et informer
le responsable. Après vérification des noms et de l’isolation, l’exploitant
peut supprimer uniquement la base de restauration synthétique et les
fichiers temporaires. Ne jamais supprimer la source ou une sauvegarde valide.
Toute utilisation de données réelles d’élèves exige une procédure approuvée
et des accès adaptés.
