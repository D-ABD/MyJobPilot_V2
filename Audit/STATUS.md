# MyJobPilot V2 — État d'avancement

**Dernière mise à jour** : 21/12/2026  
**Référence précédente** : 1e43bb062cb450cb0be5c4e2eb6bd08866590384 (blob de STATUS avant mise à jour)  
**CI** : déploiement 8d15040 confirmé, CI de la préparation Redis signalée verte par le propriétaire
**Branche** : main

La CI du Groupe 1 reste une référence historique. Les ajustements des journaux
du Groupe 2 sont à vérifier dans GitHub Actions.

---

## Vue d'ensemble

| Phase | Statut | Jalon |
|---|---|---|
| Phase 0 — Mesures | ✅ Terminée | J0 |
| Phase 1 — P0 | ✅ Terminée | J1 |
| Phase 2 — Documentation | ✅ Terminée | J2 |
| Phase 3 P1 — Durcissement | ✅ Terminée | J3 |
| Phase 3 P2 — Nice-to-have | ✅ Traitée ou différée | — |
| Phase 4 — Répétition préproduction | ✅ Terminée selon le rapport VPS | J4 |
| **J4 — Hard gate production** | ✅ **Atteint le 18/12/2026** | — |

---

## Historique des lots

### Phase 0 — Mesures

| Lot | Description | Commit | Statut |
|---|---|---|---|
| L0.1 | Couverture historique 95 %, 559 tests | d462e99 | ✅ FAIT |
| L0.2 | pip-audit, 5 entrées, 4 identifiants distincts, 2 HIGH à impact retenu | d462e99 | ✅ FAIT |
| L0.3 | Gitleaks, 0 alerte sur 6 commits à la date du scan | d462e99 | ✅ FAIT |
| L0.4 | check --deploy, 0 avertissement à la date de mesure | 2069cc3 | ✅ FAIT |

Les mesures sont historiques. Le rapport de couverture initial inclut
les tests et migrations. La configuration CI actuelle exclut ces éléments
et applique un seuil de 88 %. Les avis identifiés ont conduit à L1.8 et
à l'ajout du contrôle pip-audit en CI. Gitleaks ne garantit pas l'absence
de tout secret dans les versions ultérieures.

### Phase 1 — P0

| Lot | Description | Commit | Statut |
|---|---|---|---|
| L1.1 | Emails V2 configurables | 7cd0d0c | ✅ FAIT |
| L1.2 | Neutralisation CSV | 9fa59f3 | ✅ FAIT |
| L1.3 | CI GitHub Actions | 477be98 | ✅ FAIT |
| L1.4 | Upload documents | 855be7b | ✅ FAIT |
| L1.5 | Paramètres production | a5cb46a | ✅ FAIT |
| L1.6 | Retrait de `safe` sur help_text | 504ae07 | ✅ FAIT |
| L1.7 | Imports CSV, garde Content-Length et procédure Nginx | a9e1274 | ✅ FAIT |
| L1.8 | DRF 3.18.2 + python-dotenv 1.2.2 | c172536 | ✅ FAIT |

Écart de traçabilité : la ligne L1.8 du tableau §9 du plan est encore
« À VALIDER » malgré le commit de mise à jour c172536. À réconcilier lors
d'une prochaine mise à jour du plan.

### Phase 2 — Documentation

| Lot | Description | Commit | Statut |
|---|---|---|---|
| L2.1 | README V2 | 9fc6145 | ✅ FAIT |
| L2.2 | projet.txt V2 | a65fdf2 | ✅ FAIT |
| L2.3 | documents_app_old balisé | 52f5a09 | ✅ FAIT |
| L2.4 | Documentation des audits | 29c5780 | ✅ FAIT |

### Phase 3 — P1

| Lot | Description | Commit | Statut |
|---|---|---|---|
| L3.1 | Tests IDOR et correction de caractérisation du scope | 1b9458b + a0834d4 | ✅ FAIT |
| L3.2 | pip-audit en CI | 36db9b5 | ✅ FAIT |
| L3.3 | Seuil de couverture 88 % | 445d844 | ✅ FAIT |
| L3.7 | clean() hors ModelForm | 58e9049 | ✅ FAIT |
| L3.8 | RGPD rétention et purge | 2fe93da | ✅ FAIT |

### Phase 3 — P2

| Lot | Description | Commit | Statut |
|---|---|---|---|
| L3.4 | Agrégations, dashboards et imports CSV | f5a7a57 + 7fab717 | ✅ FAIT |
| L3.5 | Découpage des vues et tests de caractérisation | 8f6adaa + 27d6f22 + 458f610 + a3ff3ab + 120459a + ab93c5e | ✅ FAIT |
| L3.6 | Ruff et contribution | e10e5d7 + adc0d7d | ✅ FAIT |
| L3.9 | SRI CDN, décision D6 | 770554c + 9e74d62 | ✅ FAIT (différé) |

Pour L3.4, la réduction des requêtes est déduite du code et des tests
ajoutés. Les temps avant/après sur des volumes représentatifs restent
à mesurer en environnement autorisé.

### Phase 4 — Documentation

| Lot | Description | Commit | Statut |
|---|---|---|---|
| L4.1 | Runbook backup/restauration PostgreSQL | 2636d44 | ✅ FAIT (documentaire) |
| L4.2 | Runbook staging V2 manuel | a82899c | ✅ FAIT (documentaire) |
| L4.3 | Runbook release/rollback | d1def88 | ✅ FAIT (documentaire) |

Les procédures sont rédigées. Le rapport VPS du 18/12/2026 indique J4 atteint
et V2 en production. Les détails des contrôles réalisés figurent dans ce rapport.

---

## Dettes techniques restantes

| Dette | Priorité | Effort estimé | Statut |
|---|---|---|---|
| Cache partagé Redis | Haute, 3 workers en production | M | ⏳ Configuration préparée, activation VPS à valider |
| HSTS includeSubDomains/preload | Conditionnel au TLS | S | ⏳ Décision après validation des sous-domaines |
| Licence | Décision propriétaire | S | ⏳ Non choisie |
| CDN SRI ou hébergement local | P2, D6 | S/M | ⏸️ Différé |
| Mesure après tests Groupe 1 | P2 | S | ⏳ Vérifier le rapport CI |
| Journaux en exploitation | Exploitation | S/M | ⏳ Contrôles staging dans docs/runbooks/logging.md |

LocMemCache est indépendant par processus. Le rapport VPS indique déjà trois
workers en production. Évaluer le besoin de partage et d'invalidation avant
la prochaine évolution concernée. Les efforts sont des estimations indicatives.

---

## Commandes locales

Les commandes `check` et `deploy` sont documentées dans
[commandes locales](../docs/runbooks/commandes_locales.md). `deploy` attend la CI
puis utilise SSH depuis le Mac. Les tests locaux restent à la demande.

## Déploiement VPS

Selon le [rapport de déploiement VPS](audit_V2_DEPLOIEMENT_VPS.md), J4 est
atteint le 18/12/2026. V2 est en production sur
[myjobpilot.adserv.fr](https://myjobpilot.adserv.fr/).

| Élément | État rapporté |
|---|---|
| Application | myjobpilot_v2.service actif, Gunicorn 3 workers sur 127.0.0.1:8002 |
| Nginx | myjobpilot.adserv.fr vers 127.0.0.1:8002, TLS Let's Encrypt |
| PostgreSQL | myjobpilot_v2_db, migrations appliquées, superuser ABD créé |
| Purges | purge_rgpd à 3 h, purge_journal à 4 h |
| Sauvegarde au 18/12 | Ancien cron backup_myjobpilot.sh, retiré le 20/12 selon le rapport ci-dessous |
| Sudoers | myjobpilot-v2-restart pour le service V2 |
| Recette | Smoke tests accueil, login, admin, API, emails et crons OK selon le rapport |
| Monitoring | UptimeRobot Up au moment du rapport |
| V1 | Service, dossier, configuration Nginx, base, crons et sudoers V1 supprimés |

Ces éléments proviennent du rapport de l'exploitant. Les contrôles de
restauration et la stratégie de retour arrière restent à maintenir dans les
runbooks. V1 supprimée, elle ne constitue plus une cible de retour immédiat.

---

## Inventaire VPS du 20/12/2026

Documentation issue du rapport de lecture seule fourni par l’exploitant :
[inventaire](../docs/vps/INVENTORY.md), [architecture](../docs/vps/ARCHITECTURE.md),
[scripts](../docs/vps/SCRIPTS.md), [planifications](../docs/vps/SCHEDULES.md),
[procédure incident](../docs/runbooks/incident.md).

RAP_APP reste en service et pourrait être remplacée ultérieurement.
Priorité restante : vérifier les permissions des secrets et traiter les
sauvegardes historiques et les alertes.
Aucune correction du VPS n’a été effectuée dans ce lot.
Les contrôles de déploiement GitHub et la reprise complète restent à valider.

### Sécurisation du monitor root — 20/12/2026

Selon le compte rendu Codex sur srv781699, le monitor root ne charge plus
le code ni le venv RAP_APP. Le helper SMTP est root-owned (750), sa
configuration est protégée (600) et le journal msmtp est neutralisé.
La redirection du cron vers RAP_APP a été retirée, avec une fréquence
inchangée de dix minutes. Les autres lignes cron sont identiques.
Les copies de retour sont sous /root/monitor-root-hardening-20261220
(répertoire 700, fichiers 600).

Syntaxes Bash/Python et permissions vérifiées statiquement. Services
applicatifs et cron signalés actifs. Le monitor n’a pas été exécuté
manuellement et aucun email de test n’a été envoyé. Vérifier la prochaine
exécution planifiée et, si nécessaire, valider le canal d’alerte par un test
autorisé. Le retour aux copies anciennes réintroduirait le risque.

### Audit des permissions des secrets — 20/12/2026

Selon les rapports VPS, RAP_APP utilise un .env abd:abd en 600 et le
.env.production frontend est passé de 640 à 600. Le compte abd peut le
lire, www-data ne le peut pas. Le script de déploiement ne change pas
explicitement de compte et les artefacts appartiennent à abd ; le compte
de chaque exécution future dépendra de l'appelant. Aucun build testé.
Le .env.example à la racine de RAP_APP est suivi par Git, en 660 selon
le rapport VPS. Correction du diagnostic précédent : A et B désignent
les durées numériques des jetons d'accès et de renouvellement, sans
caractère secret. Les cinq commits locaux signalés contiennent ces durées.
Le rapport indique que SECRET_KEY est un placeholder dans le modèle
et ne correspond pas à la clé active. Aucune exposition de la clé de
signature n'est établie par ce contrôle.

Aucune rotation urgente de A ou B n'est nécessaire. Prévoir une nouvelle
clé Django lors de la reconstruction, avec sauvegarde protégée, validation
des jetons et reconnexion éventuelle. Le rôle exact du backend et les
autres sources de secrets restent à contrôler si un incident est suspecté.
Aucune modification de RAP_APP effectuée selon le rapport.

Le contrôle ciblé confirme /home/myjobpilot/MyJobPilot_V2/.env,
myjobpilot:myjobpilot, initialement en 664. Selon le rapport suivant,
le mode 600 a été appliqué ; myjobpilot conserve la lecture et nobody
ne peut pas lire le fichier. Aucun redémarrage.
L'unité systemd contient une directive Environment= et est en 644 ;
le second contrôle des noms sensibles dans Environment= rapporte 0
correspondance. Ce filtre reste heuristique et ne garantit pas l'absence
de secrets sous d'autres noms. Aucune modification effectuée.
Les ACL étendues n'ont pas été vérifiées faute de getfacl.
Aucun contenu secret lu, aucune permission modifiée selon le rapport.

### Archivage des scripts VPS

Le propriétaire souhaite conserver des modèles réutilisables dans Git.
La [procédure d'archivage](../docs/vps/RESTORE_CONFIG.md) décrit le périmètre,
la revue des secrets et la restauration. Les scripts exécutables et unités
restent à collecter, expurger et valider avant leur ajout au dépôt.
Aucun fichier de production n'a été modifié dans ce lot.

### Inventaire de reconstruction préparé — 20/12/2026

Selon le rapport Codex, six documents expurgés ont été préparés dans
/home/abd/reconstruction-inventory-srv781699-2026-12-20 (dossier 700,
fichiers 600). Ils couvrent l'index, les services et données, les logiciels,
l'ordre de reconstruction, les dépendances externes et les modèles.
Le rapport seul ne constitue pas une validation des documents ni un test
de reconstruction. Collecte et revue des six documents avant import Git
encore nécessaires. Aucun changement de production rapporté.

Limites : versions détaillées des 79 paquets manuels sur 927 installés,
ACL non vérifiées, deux tâches cron MyJobPilot avec code inline à récupérer
sous forme expurgée. Accès hébergeur, DNS, coffre, GitHub, Brevo et UptimeRobot
à conserver séparément. La clé privée age doit rester hors VPS et hors Git ;
une restauration isolée avait été rapportée depuis le Mac.

Risques rapportés : dumps et médias RAP_APP en 664, sauvegardes locales
sur le disque du VPS, sudo sans mot de passe étendu et paramètres SSH à
examiner. Prioriser les permissions des sauvegardes et une copie hors site
chiffrée, puis tester la restauration. Les changements de SSH/sudo demandent
une procédure d'accès de secours.

### Catalogue d’exécution VPS — 20/12/2026

Selon le rapport Codex, sept documents privés sont préparés sur le VPS,
dont 06-execution-catalog.md. Le catalogue décrit scripts, services,
cron et timers, comptes, fréquences, dépendances, résultats et recréation.
Il signale les purges actives et leurs critères de sélection.
Les fichiers restent à récupérer et à relire avant publication dans Git.
Le rapport seul ne confirme pas l'exhaustivité du catalogue.

Les limites rapportées restent les ACL non vérifiées, les versions détaillées
des seuls 79 paquets manuels sur 927 et les accès externes à conserver hors VPS.
Les risques des sauvegardes RAP_APP et de SSH/sudo restent à traiter séparément.

### Archive de l’inventaire VPS

Selon Codex, l’archive privée reconstruction-inventory-srv781699-2026-12-20.tar.gz
a été créée sur le VPS, mode 600. Elle contient sept Markdown comparés
aux sources. Le scan heuristique ne signale aucun secret évident ; une
revue humaine et une validation indépendante restent nécessaires.
L’archive n’a pas encore été reçue ici ni importée dans Git.

### Publication de l’inventaire

Le dépôt est actuellement public selon le connecteur GitHub. Les documents
d'infrastructure détaillés ne sont pas publiés. Choisir un dépôt privé
distinct pour l'inventaire et contrôler les droits d'accès avant transfert.
Le contrôle des motifs de secrets reste indicatif. Une revue des informations
déjà publiées dans ce dépôt est également recommandée.

## Du commit à la production

- `git commit` enregistre les changements dans le dépôt où il est exécuté.
- `git push` les envoie sur GitHub. Les modifications faites directement
  sur GitHub y sont déjà enregistrées.
- La CI vérifie les changements selon `ci.yml`. Un push seul ne déploie pas.
- `deploy` sur le Mac attend la CI du SHA ciblé et utilise la clé SSH dédiée.
  Le drapeau DEPLOY_ENABLED et les variables de production sont vérifiés.
- Le workflow manuel `deploy.yml` reste disponible avec les protections GitHub.
  Les approbations GitHub ne s'appliquent pas à la commande locale.
- Les deux chemins utilisent `scripts/deploy-remote.sh`, avec sauvegarde,
  verrou, migrations, statiques, redémarrage et contrôle HTTP. Voir
  [la procédure](../docs/runbooks/deploy.md).
- Les timers de sauvegarde sont indépendants du déploiement. Selon le
  rapport du 20/12, ils sont activés à 02:00 UTC chaque jour et 03:00 UTC
  le dimanche pour l'email. Vérifier les premières exécutions planifiées.

### Contrôle de l’organisation VPS — 21/12/2026

Selon le rapport de lecture seule de Codex sur srv781699, les services
MyJobPilot et RAP_APP sont actifs derrière Nginx. Les sauvegardes et emails
V2 sont planifiés par timers. Aucun changement sur le VPS pendant ce contrôle.
Le runbook organisation-vps.md était absent sur le VPS lors du contrôle.
Il est disponible dans le dépôt GitHub après le commit d5a9329 ; vérifier
la version déployée avant de le chercher sur le serveur.

- RAP_APP : dumps et archives média signalés en 664, dossiers en 755 et
  db_email en 775. Examiner les comptes qui les utilisent avant de restreindre
  les droits. Vérifier également l’accès aux médias cerfa_remplis et aux logs.
- Rétention RAP_APP : 9 générations signalées pour certains types de sauvegarde.
  Vérifier la politique réelle et prévoir une copie chiffrée hors VPS.
- MyJobPilot : sources et scripts en partie en 664/775. Le mode 775 autorise
  l’écriture au propriétaire et au groupe, et la lecture/exécution aux autres.
  Vérifier les membres et besoins du groupe avant de modifier les permissions.
- Le script legacy de sauvegarde MyJobPilot subsiste, sans cron identifié.
  Confirmer ses usages avant archivage. Les purges RGPD à 03 h et 04 h sont
  planifiées ; vérifier le chevauchement de 03 h avec l’envoi du dimanche.
- Redis absent au moment du contrôle. La configuration facultative est préparée
  sur GitHub ; installation et activation sur VPS restent à valider.
  Le monitoring externe reste à confirmer dans le compte du fournisseur.
- PostgreSQL de production rapporté en 16.16, à distinguer de la version de
  développement/CI. La chaîne d’alerte root est rapportée root-owned en 750 ;
  les permissions des fichiers cités ne suffisent pas à vérifier tous leurs parents.

Les conclusions sont issues du rapport fourni. Les sorties détaillées des
commandes et l’état externe des moniteurs n’ont pas été vérifiés ici.
Aucun déplacement, nettoyage ou changement de permissions n’est validé.

### Contrôle après déploiement 11cec0e — 21/12/2026

Le déploiement depuis le Mac a installé 11cec0e sur le VPS. La sauvegarde,
les vérifications Django, les migrations sans opération et collectstatic ont
réussi selon la sortie fournie. Le contrôle HTTP final a échoué avec curl 23,
laissant le déploiement en échec. Aucun retour SQL automatique.
Le propriétaire a ensuite confirmé le service actif, HEAD 11cec0e,
/dev/null en 666 et HTTP 200. Un GET manuel via curl vers /dev/null a retourné
200 et le code 0. La cause du code 23 pendant le déploiement reste inconnue.
Le contrôle exact avec les options de reprise a ensuite retourné HTTP 200
et curl 0. Le script de déploiement utilise désormais quatre tentatives
indépendantes, avec trois secondes entre elles. Le code 23 initial reste
sans cause confirmée. Aucun changement VPS supplémentaire rapporté.
Le marqueur de release n’a pas été écrit par le déploiement en échec.
Vérifier la prochaine release après CI et déploiement explicite.

### Déploiement vérifié — 21/12/2026

Selon la sortie fournie par le propriétaire, le commit 5744268 a été déployé
avec succès depuis le Mac après une CI verte. Sauvegarde chiffrée et SHA-256
validés, aucun changement de migration, collectstatic réussi. Le contrôle HTTP
a reçu 502 à la première tentative puis 200 à la deuxième. Le marqueur de
release a été écrit et le script a confirmé le déploiement.
Redis reste désactivé tant que CACHE_URL n’est pas renseigné sur le VPS.

### Déploiement vérifié — 463849c

Selon la sortie du propriétaire, 463849c a été déployé avec succès le
21/12/2026. La sauvegarde chiffrée et son SHA-256 sont validés, Django ne
signale aucun problème et aucune migration n’était nécessaire. Le contrôle
HTTP a obtenu 502 puis 200 à la deuxième tentative. Le script a confirmé
la release. Ce commit de suivi documentaire ne nécessite pas de redéploiement
immédiat. Redis reste désactivé sans CACHE_URL.

### Sécurisation RAP_APP — préparation

Procédure [sécurisation des données RAP_APP](../docs/runbooks/securisation-rap-app.md)
préparée. Le rapport du 21/12 signale des dumps et archives média en 664,
des dossiers de sauvegarde en 755/775 et des médias cerfa en 644. Vérifier
les consommateurs et la desserte HTTP avant de resserrer les droits.
Aucun changement sur le VPS n’a été exécuté depuis cette session.

### Sécurisation RAP_APP — bilan du 21/12/2026

Selon le rapport Codex, les 26 fichiers de sauvegarde existants sont passés
à 600 et les quatre répertoires à 700, propriétaires conservés. Le compte
producteur garde ses accès ; les deux comptes applicatifs testés ne peuvent
plus parcourir ces dossiers. Les services contrôlés restent actifs.
Vérifier le prochain cycle de sauvegarde et l’umask des nouveaux fichiers.

Les contrôles d’accès aux médias nécessitent une intervention prioritaire.
Le rapport détaillé reste privé. Les permissions des médias et les règles
Nginx sont inchangées. Les logs, la rétention effective et la copie chiffrée
hors VPS restent à traiter. Le fichier de test temporaire a été retiré selon
le rapport. Aucun redémarrage rapporté.

### Contrôle complémentaire RAP_APP — 21/12/2026

Le rapport privé confirme le parcours de téléchargement authentifié dans
l’API. La correction Nginx proposée n’a pas persisté. Aucun rechargement
n’a été effectué et l’accès direct reste à sécuriser. Une copie préalable
de la configuration a été vérifiée. Après correction, tester un accès
anonyme refusé et un téléchargement autorisé. Le test authentifié reste
à réaliser. Les détails opérationnels restent hors du dépôt public.

### Protection des documents RAP_APP — contrôle local

Selon la sortie fournie par le propriétaire, la configuration Nginx a été
validée et rechargée. Le test anonyme local sur un fichier temporaire non
sensible a retourné HTTP 404. La protection de ce chemin est confirmée
pour ce test. Le propriétaire confirme que le téléchargement authentifié
fonctionne dans l’interface. Les autres médias restent à évaluer.

### Organisation des dossiers — relevé du propriétaire

Le relevé confirme les deux racines applicatives existantes. Aucun déplacement
n’est réalisé. L’organisation actuelle reste utilisable ; une migration vers
une racine commune demanderait de revoir les services et le déploiement.
Des fichiers de sauvegarde historiques dans l’espace personnel ont des droits
à resserrer selon les métadonnées fournies. Vérifier leurs consommateurs et
les droits de création des prochains fichiers. Ne pas publier les dumps.

## Prochaine étape

- [ ] Vérifier régulièrement les sauvegardes et exercer la restauration.
- [ ] Confirmer les permissions et la rétention des journaux en exploitation.
- [ ] Prioriser les [lots optionnels après J4](#après-j4--lots-optionnels).
- [ ] Prioriser les dettes restantes et les nouvelles fonctionnalités.
- [ ] Vérifier le rangement et les permissions des dossiers VPS avec [la procédure](../docs/runbooks/organisation-vps.md).

---

## APRÈS J4 — LOTS OPTIONNELS

### 1. Alerte email sur crash (systemd OnFailure=)

- **Effort** : 15 min
- **Priorité** : Haute
- **Description** : Script systemd-email.sh, service template et OnFailure= sur myjobpilot_v2.service
- **Fichiers** : /usr/local/bin/systemd-email.sh, /etc/systemd/system/status_email_user@.service
- **Statut** : ✅ FAIT
- **Date** : 18/12/2026
- **Utilisateur** : abd
- **SMTP** : Brevo via msmtp, configuration /home/abd/.msmtprc
- **Vérifications** : envoi de test réussi, service chargé (LoadState=loaded),
  User=abd et OnFailure lié à status_email_user@myjobpilot_v2.service.service.
- **Déclenchement réel** : configuration vérifiée sans interrompre le site.
  Le parcours lors d'une panne réelle reste à observer.

### 2. Déploiement automatique V2 (GitHub Actions + SSH)

- **Effort** : 1-2 h
- **Priorité** : Haute
- **Description** : Workflow deploy.yml déclenché manuellement, contrôle CI,
  sauvegarde, migrations, collectstatic, redémarrage, health check et retour
  du code conditionnel à la compatibilité du schéma.
- **Fichiers** : .github/workflows/deploy.yml, docs/runbooks/deploy.md
- **Statut** : ⏳ Restauration technique isolée réussie sur Mac selon la sortie
  fournie ; transfert récurrent, configuration GitHub et staging à valider
- **Sécurité** : workflow désactivé par défaut. Clé dédiée, empreinte hôte et
  approbateurs restent à confirmer. Aucun déploiement exécuté pour ce lot.
- **Installation rapportée** : wrapper /usr/local/sbin/myjobpilot-v2-backup
  root:root 750 ; configuration age root:root 600 ; répertoires privés 700 ;
  verrou stable root:root 600. age 1.1.1 installé depuis Ubuntu.
- **Contrôles rapportés** : bash -n et visudo -c réussis ; autorisation sudo
  limitée au wrapper sans argument pour myjobpilot. Wrapper ensuite testé une fois.
- **Premier test rapporté le 19/12/2026** : archive chiffrée de 106506 octets
  dans /var/backups/myjobpilot-v2/myjobpilot-v2_20261219T165344Z/.
  Contrôles SHA-256 avant et après publication : OK. Copie sur le Mac réussie,
  SHA-256 également OK sur le Mac selon la sortie fournie.
- **Restauration rapportée le 19/12/2026** : instance temporaire PostgreSQL 18.1
  sur Mac, socket privé sans écoute réseau, restauration sans propriétaires ni ACL.
  Lecture de django_migrations : 46 lignes. Instance arrêtée et supprimée.
  Avertissement age sur le risque quantique futur de la clé classique ; test réussi.
- **À valider** : transfert récurrent hors serveur, rétention, contrôles métier,
  rôles/ACL et répétition du déploiement. Le test ne valide pas toute la recette.
  Sauvegardes historiques et droits de abd conservés selon le rapport.
- **Vérifications VPS rapportées le 19/12** : dépôt propre, HEAD d188ce6,
  service sous myjobpilot, sudo systemctl limité au service V2. Wrapper de
  sauvegarde alors absent. Script existant détenu par abd, mode 755.
- **Contrôle rapporté** : PostgreSQL 16.16, compression du dump du 18/12 à
  18h04 valide. Répertoire backups en 775, parent en 755.
- **Droits corrigés selon l'exploitant** : fichiers myjobpilot_*.sql.gz existants
  en 600. Le fichier manuel appartient à root, les autres à abd.
- **Configuration rapportée** : umask 077 présent à la ligne 2 du script.
- **À vérifier** : droits du prochain fichier créé par le cron, identité de la
  base des anciens dumps et restauration avec les rôles/ACL réels. Aucun wrapper root
  ne doit exécuter un script modifiable par un compte non privilégié.

**Planification des sauvegardes chiffrées, 19/12/2026** : helper mail et
unités systemd installés selon le rapport VPS. Syntaxe Python et unités
validées. Test manuel de myjobpilot-v2-backup.service réussi :
archive de 106506 octets, permissions 600, SHA-256 OK.
Les timers restent désactivés et inactifs ; le cron historique de 02 h
reste en place. Aucun email envoyé lors de ce test. Envoi hebdomadaire,
bascule et transfert hors serveur à valider. Le cron historique produit
encore des dumps non chiffrés avec purge après sept jours.

**Test SMTP du 19/12/2026** : échec rapporté de msmtp (code 77).
Un test de diagnostic ultérieur a reçu SMTP 535, authentification rejetée.
Selon le rapport VPS du 20/12, les directives user et password du compte
msmtp par défaut ont été alignées sur Django. Copie préalable root:root 600
conservée. Expéditeur inchangé. Le test texte msmtp a ensuite retourné
0, avec un code SMTP 250 rapporté. Réception du diagnostic confirmée
par le propriétaire dans Gmail. Le 20/12, sauvegarde dominicale et service
mail réussis selon le rapport VPS (08:32 UTC, 106506 octets, SHA-256 OK,
services en succès). Réception des deux pièces jointes confirmée par le
propriétaire dans Gmail.

**Planification activée le 20/12/2026 selon le rapport VPS** :
- myjobpilot-v2-backup.timer : active et enabled, tous les jours à 02:00 UTC.
  Prochaine échéance rapportée : lundi 21/12 à 02:00 UTC.
- myjobpilot-v2-mail.timer : active et enabled, dimanche à 03:00 UTC.
  Prochaine échéance rapportée : dimanche 27/12 à 03:00 UTC.
- Seule la ligne cron legacy de sauvegarde MyJobPilot a été retirée.
  Les 29 lignes restantes sont identiques au snapshot root-only (mode 600).
  Le script legacy reste présent.
- Aucun envoi ni backup supplémentaire pendant la bascule. Vérifier les
  premières exécutions planifiées, la réception Gmail et la restauration.
  Rétention sans purge automatique : surveiller l'espace disque.

### 3. Cache partagé Redis (Groupe 4)

- **Effort** : 1-2 h
- **Priorité** : Haute
- **Description** : Installer Redis, django-redis, section CACHES configurable, CACHE_URL
- **Fichiers** : myjobpilot/settings.py, requirements.txt, .env.example, docs/runbooks/redis.md
- **Statut** : ⏳ Configuration préparée, serveur Redis et activation VPS à valider. Voir [Redis](../docs/runbooks/redis.md).

### 4. Monitoring avancé

- **Effort** : 2-3 h
- **Priorité** : Moyenne
- **Description** : Script bash + cron (CPU/RAM/disque/service), ou django-o11y (Prometheus)
- **Fichiers** : /home/abd/monitor_myjobpilot.sh, crontab
- **Statut** : ⏳ Script de contrôle et procédure préparés, planification et alertes à valider sur VPS. Voir [surveillance](../docs/runbooks/monitoring-v2.md).

### 5. HSTS sous-domaines (conditionnel TLS)

- **Effort** : 30 min
- **Priorité** : Basse
- **Description** : Audit DNS et TLS des sous-domaines, activer SECURE_HSTS_INCLUDE_SUBDOMAINS si sûr
- **Fichiers** : myjobpilot/settings.py
- **Statut** : ⏳ Conditionnel (après audit DNS et validation TLS)

### 6. Personnalisation complète par centre

- **Statut** : ⏳ À cadrer
- **Objectif** : permettre à chaque centre de personnaliser son identité, son nom, son logo, ses couleurs et les éléments de présentation.
- **À définir** : droits de gestion, isolation entre centres, aperçu et valeurs par défaut, formats et taille des logos, affichage dans les pages et emails.
- **Validation** : tester les permissions, les logos et les valeurs par défaut pour plusieurs centres.

### 7. Organisation des dossiers VPS

- **Statut** : ⏳ Vérification sur VPS à effectuer
- **Procédure** : [contrôle en lecture seule](../docs/runbooks/organisation-vps.md). Comparer les propriétaires, permissions et chemins à l'inventaire avant tout déplacement.

---

## Jalons

| Jalon | Date | Condition |
|---|---|---|
| J0 | 14/12/2026 | Quatre mesures archivées |
| J1 | 15/12/2026 | P0 réalisés, recette Nginx réelle à confirmer |
| J2 | 16/12/2026 | Documentation V2 rédigée |
| J3 | 16/12/2026 | P1 de durcissement terminés |
| J4 | 18/12/2026 | Déploiement V2 et smoke tests rapportés dans le rapport VPS |

Les dates de jalons reflètent le suivi du plan. Les contrôles de production
rapportés sont détaillés dans le rapport VPS.

---

## Liens utiles

- [Plan d'action](plan_action_myjobpilot_v2_20261214_01h21_VALIDE.txt)
- [Audit initial](audit_myjobpilot_v2_13dec_23H20.txt)
- [Rapport de vérification](rapport_verification_plan_myjobpilot_v2_20261214_00h21.txt)
- Mesures Phase 0 : `Audit/mesures_20261214_*.txt`
- [README audit](README.MD)
- [Backup PostgreSQL](../docs/runbooks/backup_postgresql.md)
- [Staging](../docs/runbooks/staging.md)
- [Release et rollback](../docs/runbooks/release.md)
- [README V2](../README.md) et [projet.txt](../projet.txt)
- [Rapport de déploiement VPS](audit_V2_DEPLOIEMENT_VPS.md)

---

## Historique des mises à jour

Historique Git observé avant la création de ce fichier, dates Europe/Rome.
Les liens pointent vers les commits de référence.

| Date | Commit | Événement |
|---|---|---|
| 21/12/2026 | — | Téléchargement authentifié RAP_APP confirmé par le propriétaire |
| 21/12/2026 | — | Accès direct au fichier de test refusé (404) après modification Nginx ; parcours authentifié à vérifier |
| 21/12/2026 | — | Correction d’accès médias non appliquée selon le rapport privé ; intervention requise |
| 21/12/2026 | — | Permissions des sauvegardes RAP_APP resserrées selon le rapport privé ; contrôle des accès médias prioritaire |
| 21/12/2026 | — | Procédure de sécurisation RAP_APP préparée, application sur VPS à vérifier |
| 21/12/2026 | 463849c | Déploiement confirmé, HTTP 502 puis 200 |
| 21/12/2026 | 5744268 | Déploiement confirmé, HTTP 502 puis 200, sauvegarde vérifiée |
| 21/12/2026 | — | Reprises HTTP indépendantes et test simulé du code curl 23 |
| 21/12/2026 | 11cec0e | Déploiement arrivé au SHA attendu, service actif et HTTP 200 au contrôle manuel ; erreur curl 23 à diagnostiquer |
| 21/12/2026 | — | Contrôle d’organisation VPS rapporté, anomalies et vérifications à poursuivre consignées |
| 21/12/2026 | — | Configuration Redis et contrôle monitoring préparés, personnalisation par centre inscrite au suivi. Déploiement 8d15040 confirmé, service actif et HTTPS 200 selon le propriétaire. |
| 20/12/2026 | — | Diagnostic manuel SSH depuis un runner GitHub, sans déploiement |
| 20/12/2026 | — | Déploiement 6ed0d09 : service actif et HTTP 200 vérifiés sur VPS ; workflow en échec au contrôle final, diagnostic à confirmer. Contrôle HTTP amélioré |
| 20/12/2026 | — | `deploy` attend la CI sans relancer les tests locaux ; `check` reste disponible séparément |
| 20/12/2026 | — | Contrôle de santé systemd sans sudo, conforme aux droits du compte de déploiement. CI à vérifier |
| 20/12/2026 | — | Correction du script check et contrôle Python 3.12, CI à vérifier |
| 20/12/2026 | — | Commandes locales check et deploy, CI à vérifier |
| 20/12/2026 | — | Archive examinée ; publication suspendue, dépôt de destination public |
| 20/12/2026 | — | Archive privée de sept documents VPS préparée selon Codex ; transfert et revue en attente |
| 20/12/2026 | — | Catalogue d’exécution VPS enrichi selon Codex ; sept documents privés à relire et publier |
| 20/12/2026 | — | Inventaire de reconstruction : six documents privés préparés selon Codex, revue et import en attente |
| 20/12/2026 | [08f4cf4](https://github.com/D-ABD/MyJobPilot_V2/commit/08f4cf41574a5297917bf96ad17664c7262273ee) | Procédure d’archivage VPS ; collecte des modèles à valider |
| 20/12/2026 | — | Correction RAP_APP : A et B sont des durées JWT publiques ; aucune exposition de la clé active établie |
| 20/12/2026 | — | RAP_APP : deux clés JWT actives présentes dans cinq commits locaux selon le rapport ; rotation à planifier |
| 20/12/2026 | — | RAP_APP : cinq SHA locaux introuvables dans le dépôt GitHub indiqué ; exposition ailleurs non exclue, rotation à préparer |
| 20/12/2026 | — | RAP_APP : dépôt GitHub indiqué accessible ; modèle absent à la racine sur main et les 10 derniers commits examinés, historique local à comparer |
| 20/12/2026 | — | RAP_APP : 2 valeurs du modèle correspondent à la configuration active selon le rapport VPS ; renouvellement à préparer |
| 20/12/2026 | — | RAP_APP : 2 candidats sensibles et 2 indéterminés ; accès distant refusé ou dépôt introuvable, publication à vérifier |
| 20/12/2026 | — | RAP_APP : reclassement du modèle env, 4 valeurs actuelles indéterminées ; distant non joignable |
| 20/12/2026 | — | Scan heuristique du modèle RAP_APP et de cinq révisions ; 4 et 17 correspondances potentiellement sensibles à examiner |
| 20/12/2026 | — | RAP_APP : .env.production frontend passé à 600 selon le rapport VPS ; modèle Git inchangé |
| 20/12/2026 | — | Contrôle complémentaire Environment= : 0 nom sensible détecté selon le rapport VPS |
| 20/12/2026 | — | .env MyJobPilot passé à 600 selon le rapport VPS ; lecture propriétaire confirmée, contrôle Environment= à compléter |
| 20/12/2026 | — | Audit des permissions des secrets ; ACL à compléter | 
| 20/12/2026 | — | MyJobPilot : .env en 664 confirmé, correction proposée ; directive Environment= à examiner sans exposer de valeurs |
| 20/12/2026 | — | Monitor root découplé de RAP_APP, redirection cron retirée ; contrôles statiques réussis selon le rapport VPS | 
| 20/12/2026 | — | Inventaire VPS, architecture, scripts, planifications et procédure incident documentés |
| 20/12/2026 | — | Distinction commit, push, CI, déploiement manuel et sauvegardes planifiées |
| 20/12/2026 | — | Bascule vers les timers backup et mail selon le rapport VPS ; cron legacy retiré, autres tâches préservées |
| 20/12/2026 | — | Test dominical backup et mail réussi selon le rapport VPS ; réception des pièces jointes et bascule en attente |
| 20/12/2026 | — | Test SMTP texte : succès rapporté (sortie 0, SMTP 250) ; réception et bascule à confirmer |
| 20/12/2026 | — | Identifiants msmtp alignés sur Django selon le rapport VPS ; test SMTP en attente |
| 19/12/2026 | — | Test SMTP échoué (77) selon le rapport VPS ; bascule suspendue |
| 19/12/2026 | — | Lot 2 : unités de sauvegarde et mail installées ; test manuel de sauvegarde chiffrée et SHA-256 réussis selon le rapport VPS ; timers désactivés |
| 19/12/2026 | — | Lot 2 : restauration isolée sur Mac réussie selon le terminal, 46 migrations lues, instance supprimée |
| 19/12/2026 | — | Lot 2 : copie chiffrée sur Mac, SHA-256 OK selon le terminal ; restauration à tester |
| 19/12/2026 | — | Lot 2 : premier dump chiffré rapporté, SHA-256 OK ; restauration isolée à tester |
| 19/12/2026 | — | Lot 2 : wrapper age installé selon le rapport VPS, syntaxe et sudoers validés ; restauration et activation en attente |
| 19/12/2026 | — | Lot 2 : umask 077 confirmé dans le script de sauvegarde |
| 19/12/2026 | — | Lot 2 : droits 600 rapportés pour les sauvegardes MyJobPilot existantes |
| 19/12/2026 | — | Lot 2 : compression du dump vérifiée, droits de sauvegarde à resserrer |
| 19/12/2026 | — | Lot 2 : inventaire VPS de la sauvegarde et des permissions, configuration en attente |
| 18/12/2026 | — | Lot 2 après J4 : workflow et procédure préparés, validation exploitation en attente |
| 18/12/2026 | — | Lot 1 après J4 : alerte email systemd configurée et test manuel réussi |
| 18/12/2026 | cbbe5ad | J4 atteint, V2 en production |
| 18/12/2026 | [8c67686](https://github.com/D-ABD/MyJobPilot_V2/commit/8c67686b1850a8580a2d5c78ccf75be1cfed4a2d) | Rapport VPS : J4 atteint, V2 en production, V1 supprimée |
| 17/12/2026 | [9acdf71](https://github.com/D-ABD/MyJobPilot_V2/commit/9acdf711d58efee9e949dc9d18ee070c4d080a8d) | Groupe 2 : journaux expurgés, fichier privé optionnel, tests et procédure ; CI à vérifier |
| 17/12/2026 | [d3df58c](https://github.com/D-ABD/MyJobPilot_V2/commit/d3df58cff33b54e605fd0d5ceb80f2003455ac54) | Tests Groupe 1 : commande démo, seed badges, formulaires admin et RGPD ; CI à vérifier |
| 17/12/2026 00:19 | [9e74d62](https://github.com/D-ABD/MyJobPilot_V2/commit/9e74d62024dad66d73e6ccc8c781ed00ad6da3ce) | docs(plan): L3.9 — report D6 documenté |
| 17/12/2026 00:19 | [770554c](https://github.com/D-ABD/MyJobPilot_V2/commit/770554c896e586067de9792007836aaee8ad1485) | docs(audit): L3.9 — risque CDN et report D6 |
| 17/12/2026 00:10 | [ab93c5e](https://github.com/D-ABD/MyJobPilot_V2/commit/ab93c5e7d4f88bf46b8a35d9e01764eb1b263d14) | docs(plan): L3.5 — découpage des vues à FAIT |
| 17/12/2026 00:10 | [120459a](https://github.com/D-ABD/MyJobPilot_V2/commit/120459aaa9358b75120200a72098b50f43a89df2) | refactor(staff): L3.5 — extraction des helpers de vues |
| 17/12/2026 00:10 | [a3ff3ab](https://github.com/D-ABD/MyJobPilot_V2/commit/a3ff3abca3d89515443e9b07f6846aad89db9c2a) | refactor(admin): L3.5 — extraction des helpers de vues |
| 17/12/2026 00:09 | [458f610](https://github.com/D-ABD/MyJobPilot_V2/commit/458f61010765e8797f6817355a6bf04a258400b1) | refactor(core): L3.5 — extraction des helpers de vues |
| 17/12/2026 00:09 | [27d6f22](https://github.com/D-ABD/MyJobPilot_V2/commit/27d6f22ffd035e24f0a83f925b45647ada378e64) | refactor(entreprises): L3.5 — extraction des helpers de vues |
| 17/12/2026 00:08 | [8f6adaa](https://github.com/D-ABD/MyJobPilot_V2/commit/8f6adaae834b2fc80a998d9aee411468f7f02313) | test(views): L3.5 — caractériser les helpers avant extraction |
| 16/12/2026 23:57 | [7fab717](https://github.com/D-ABD/MyJobPilot_V2/commit/7fab717e7f302e72dbc4108816eac09829f839b3) | docs(plan): L3.4 — optimisations à FAIT |
| 16/12/2026 23:56 | [f5a7a57](https://github.com/D-ABD/MyJobPilot_V2/commit/f5a7a57dc9ede3475462c6952eaa5d8ca7466e05) | perf(dashboard): L3.4 — agrégations et imports CSV |
| 16/12/2026 23:50 | [adc0d7d](https://github.com/D-ABD/MyJobPilot_V2/commit/adc0d7d4616ea5f4e265af2f31c7d21267cc8028) | docs(plan): L3.6 — passage à FAIT dans le tableau §9 |
| 16/12/2026 23:37 | [e10e5d7](https://github.com/D-ABD/MyJobPilot_V2/commit/e10e5d7ee6868a18c602829eb18dcb0179aad68b) | chore(lint): L3.6 — Ruff, configuration Python et contribution |
| 16/12/2026 23:26 | [d1def88](https://github.com/D-ABD/MyJobPilot_V2/commit/d1def885424e40a8d3fd5460245fffd43cb42ca9) | docs(runbook): L4.3 — répétition migrations et release/rollback |
| 16/12/2026 22:56 | [a82899c](https://github.com/D-ABD/MyJobPilot_V2/commit/a82899c2f5ef1fe84967615e4ded009fb95ed941) | docs(runbook): L4.2 — staging V2 manuel |
| 16/12/2026 22:22 | [779ac36](https://github.com/D-ABD/MyJobPilot_V2/commit/779ac3663ade517da4b3eaeafefc987eebbd0c03) | ci: utiliser le miroir GCR pour PostgreSQL 18.1 |
| 16/12/2026 22:07 | [2636d44](https://github.com/D-ABD/MyJobPilot_V2/commit/2636d44c967e1d8322380d08c07be2b83bb89abe) | docs(runbook): L4.1 — sauvegarde et restauration PostgreSQL |
| 16/12/2026 21:11 | [2fe93da](https://github.com/D-ABD/MyJobPilot_V2/commit/2fe93da125dd6968c372e80b072c7cec83e6a435) | test(rgpd): L3.8 — rétention et purges RGPD |
| 16/12/2026 21:01 | [58e9049](https://github.com/D-ABD/MyJobPilot_V2/commit/58e9049eadda6e3a76b5243748375f652ed9b55a) | fix(validation): L3.7 — validation des comptes hors ModelForm |
| 16/12/2026 20:22 | [445d844](https://github.com/D-ABD/MyJobPilot_V2/commit/445d844bdfdd54088d373482e4d5c76f27e20304) | ci(coverage): L3.3 — seuil de couverture en CI |
| 16/12/2026 20:12 | [36db9b5](https://github.com/D-ABD/MyJobPilot_V2/commit/36db9b5151c133480300153ebf98656cb8c54015) | ci(security): L3.2 — pip-audit en CI |
| 16/12/2026 19:46 | [a0834d4](https://github.com/D-ABD/MyJobPilot_V2/commit/a0834d4580790ffe6a4275097900ea7b28086afc) | test(security): corrige le périmètre attendu du superviseur |
| 16/12/2026 01:50 | [1b9458b](https://github.com/D-ABD/MyJobPilot_V2/commit/1b9458bb11ef2ec2f630ec8e4596cb8dd73fada3) | test(security): L3.1 — tests IDOR et correction des écarts |
| 16/12/2026 01:32 | [29c5780](https://github.com/D-ABD/MyJobPilot_V2/commit/29c5780d01ed6286e86051b96dd7373e701fda08) | docs(audit): L2.4 — README d'audit et confidentialité |
| 15/12/2026 23:26 | [52f5a09](https://github.com/D-ABD/MyJobPilot_V2/commit/52f5a09b7802d023b6b6e13198a002e947d2e096) | docs(archive): L2.3 — documents_app_old balisé comme archive V1 |
| 15/12/2026 23:13 | [a65fdf2](https://github.com/D-ABD/MyJobPilot_V2/commit/a65fdf29109b55039688b38dfa0067a05f79d252) | docs(projet): L2.2 — projet.txt réécrit pour V2 |
| 15/12/2026 23:03 | [9fc6145](https://github.com/D-ABD/MyJobPilot_V2/commit/9fc61450af3bb6b847e51c348e46cbca2f884ce0) | docs(readme): L2.1 — README.md de prise en main V2 |
| 15/12/2026 22:45 | [a9e1274](https://github.com/D-ABD/MyJobPilot_V2/commit/a9e127435ebcda6546918fb8ffcb5e02a83db6e4) | fix(imports): L1.7 — garde Content-Length et runbook Nginx |
| 15/12/2026 22:13 | [a5cb46a](https://github.com/D-ABD/MyJobPilot_V2/commit/a5cb46ab9d6f91c4b96556b66d10ef4c0683a2ae) | fix(settings): L1.5 — paramètres production explicites |
| 15/12/2026 20:53 | [504ae07](https://github.com/D-ABD/MyJobPilot_V2/commit/504ae07ab89cc434a264f65c7603bf55544a87c6) | fix(templates): L1.6 — retrait du filtre safe sur help_text |
| 15/12/2026 20:45 | [855be7b](https://github.com/D-ABD/MyJobPilot_V2/commit/855be7b9bb4e891004c0b876288e3ceb17ad5373) | fix(documents): L1.4 — durcissement des téléversements |
| 15/12/2026 20:22 | [9fa59f3](https://github.com/D-ABD/MyJobPilot_V2/commit/9fa59f3e1e4d6c3c3523b4c3a84546a106b5878d) | fix(export): L1.2 — neutralisation des formules CSV |
| 15/12/2026 01:35 | [7cd0d0c](https://github.com/D-ABD/MyJobPilot_V2/commit/7cd0d0c87a73ba2fb2f2a8bee59acea497c18ba4) | feat(emails): L1.1 — domaine, expéditeur et contacts email V2 |
| 15/12/2026 01:15 | [477be98](https://github.com/D-ABD/MyJobPilot_V2/commit/477be98a0721675fcce20efbe555158242792768) | ci: L1.3 — CI GitHub Actions minimale (check + tests PostgreSQL) |
| 15/12/2026 01:09 | [c172536](https://github.com/D-ABD/MyJobPilot_V2/commit/c1725365fa64099904d9cc0b14e7e31282f40996) | feat(deps): L1.8 — mise à jour DRF 3.18.2 + python-dotenv 1.2.2 |
| 15/12/2026 00:41 | [b05e9bc](https://github.com/D-ABD/MyJobPilot_V2/commit/b05e9bcce99516433c7c32896a079f74c8122ce0) | docs(plan): valide L1.8 (mise à jour DRF 3.18.2 + python-dotenv 1.2.2) |
| 14/12/2026 23:29 | [e0cbcdb](https://github.com/D-ABD/MyJobPilot_V2/commit/e0cbcdb47758f1c2e3a8279e93f54ebb93887893) | docs(plan): Phase 0 terminée — L0.1-L0.4 FAIT, ajout L1.8 |
| 14/12/2026 20:53 | [2069cc3](https://github.com/D-ABD/MyJobPilot_V2/commit/2069cc3f87018b2727ad7c34cfeedb210e933d78) | docs(audit): Phase 0 — mesure L0.4 check --deploy archivée |
| 14/12/2026 20:50 | [d089803](https://github.com/D-ABD/MyJobPilot_V2/commit/d089803c1984a8d9d3b03c8b598a2b213def2da4) | docs(audit): corrige métadonnées des résumés Phase 0 |
| 14/12/2026 20:01 | [d462e99](https://github.com/D-ABD/MyJobPilot_V2/commit/d462e9933b6838c4d9fe1467cf18ee0ba0174351) | docs(audit): Phase 0 — mesures L0.1, L0.2, L0.3 archivées |
| 14/12/2026 19:07 | [f5d7e47](https://github.com/D-ABD/MyJobPilot_V2/commit/f5d7e475285634556d9bcb53f7af342d343699db) | docs(plan): valide L0.1 à L0.4 (Phase 0 — mesures préalables) |
| 14/12/2026 13:55 | [fc1fddd](https://github.com/D-ABD/MyJobPilot_V2/commit/fc1fddda798d4d08f436357c8b7c7bc73614de3c) | docs(audit): ajoute le plan corrigé et sa vérification |
| 13/12/2026 23:31 | [9d0aac3](https://github.com/D-ABD/MyJobPilot_V2/commit/9d0aac30a67f428496789a68059a4e04d083832a) | Add technical audit report |
| 13/12/2026 21:56 | [ea9089f](https://github.com/D-ABD/MyJobPilot_V2/commit/ea9089f0661caa9f0689ef6b7cfccf97eef5039f) | Merge pull request #1 from D-ABD/upgrade-django-5-2 |
| 13/12/2026 21:49 | [d023cb8](https://github.com/D-ABD/MyJobPilot_V2/commit/d023cb8e2664c4c53a1f15bafd67b4b529c739f0) | Upgrade Django to 5.2.20 |
| 13/12/2026 14:38 | [d4f88ce](https://github.com/D-ABD/MyJobPilot_V2/commit/d4f88ce427488f365df08711a7bfcdf619a16d9f) | Import de la base MyJobPilot pour la V2 |
| 13/12/2026 11:59 | [0467720](https://github.com/D-ABD/MyJobPilot_V2/commit/0467720fc204c758d73d94a89115f5d252b82bd7) | first commit |

---

**Note** : mettre ce fichier à jour après chaque lot. Le plan conserve les
conditions de validation détaillées. Une CI verte ne constitue pas une
preuve de recette sur le VPS.
