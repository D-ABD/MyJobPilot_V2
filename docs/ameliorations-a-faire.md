# Suivi des améliorations MyJobPilot

**Référence :** branche `main` après la mise à jour documentaire du 27/12/2026.  
**But :** garder une liste priorisée des améliorations à cadrer puis réaliser par lots. Les lots ne sont pas démarrés ; aucun ne constitue une demande de développement tant qu’il n’est pas choisi et précisé.

## Vue d’ensemble

| Lot | Priorité | Sujet | État |
|---|---|---|---|
| A0 | P0 | Vérifier le cache de production avec les trois workers | À vérifier |
| A1 | P1 | Personnalisation par CFA | À cadrer |
| A2 | P1 | Parcours et progression de l’élève | À cadrer |
| A3 | P1 | Accès, documents et isolation entre centres | À cadrer |
| A4 | P2 | Alertes d’exploitation utiles | À cadrer |
| A5 | P2 | Performance mesurée | À cadrer |

Ordre proposé : A0 est un contrôle ciblé avant d’ajouter des fonctions qui dépendent du cache. Les lots A1 à A3 sont les améliorations produit ; A4 et A5 viennent ensuite selon les retours des utilisateurs et les mesures.

## A0 — Vérifier le cache multi-processus

**Pourquoi :** le code accepte `CACHE_URL` pour Redis. Sans cette variable, Django utilise `LocMemCache`, dont les valeurs ne sont pas partagées entre les trois workers Gunicorn rapportés.

**Travail à faire :**
- Vérifier sur le VPS si `CACHE_URL` est configurée et si Redis est réellement utilisé.
- Ne pas afficher ni copier la valeur de cette variable : elle peut contenir un secret.
- Identifier les fonctionnalités qui utilisent le cache et le comportement attendu entre workers.
- Si le cache local est suffisant, documenter la décision. Sinon, proposer une activation Redis avec supervision, tests et retour arrière.

**Critères de fin :**
- Le backend effectif est établi sans divulguer le DSN.
- Une décision est enregistrée : cache local conservé ou Redis activé.
- Si Redis est activé, tests multi-worker et vérification du comportement après redémarrage réussis.

**État :** À vérifier. Aucun changement de production demandé.

## A1 — Personnaliser MyJobPilot pour chaque CFA

**Objectif :** permettre à chaque centre de présenter une identité cohérente sans modifier le code.

**Périmètre à cadrer :**
- Nom du centre, logo, couleurs, coordonnées et textes de contact.
- Valeurs par défaut quand aucun réglage n’est fourni.
- Où l’identité apparaît : navigation, tableaux de bord, emails et documents exportés.
- Qui peut modifier ces réglages et comment l’aperçu est affiché avant publication.

**Critères de fin :**
- Un administrateur autorisé peut créer et modifier les paramètres de son centre.
- Les autres centres ne peuvent ni lire ni modifier ces paramètres.
- L’interface et les emails retombent sur une présentation valide quand une valeur manque.
- Tests couvrant au moins deux centres, les permissions et les valeurs par défaut.

**État :** À cadrer avec un CFA pilote.

## A2 — Rendre le parcours de l’élève plus actionnable

**Objectif :** faire ressortir les prochaines actions à partir des prospections, relances, tâches et objectifs déjà présents dans l’application.

**Périmètre à cadrer :**
- Vue synthétique des actions à faire et des retards.
- Prospections en attente, relances arrivées à échéance et prochaines échéances.
- Progression dans le temps, avec des règles de calcul compréhensibles.
- Filtres par période et affichage adapté à l’élève ou au superviseur.

**Critères de fin :**
- L’élève voit clairement sa prochaine action et les éléments en retard.
- Le superviseur ne voit que les élèves de ses périmètres autorisés.
- Les compteurs sont cohérents avec les objets existants et testés aux limites de période.
- La page reste utilisable sur mobile et avec les états vides.

**État :** À cadrer avec des scénarios réels d’élèves et de superviseurs.

## A3 — Renforcer l’isolation des accès et le parcours documents

**Objectif :** vérifier qu’un utilisateur ne peut accéder qu’aux données et documents autorisés par son rôle et son centre.

**Périmètre à cadrer :**
- Tests d’accès direct par URL et API pour comptes élèves, superviseurs et administrateurs.
- Téléchargement de documents, exports, listes et actions en masse.
- Changements de centre, désactivation d’un périmètre et comptes sans centre.
- Messages d’erreur qui n’exposent pas l’existence de documents d’un autre utilisateur.

**Critères de fin :**
- Les parcours autorisés fonctionnent pour chaque rôle.
- Les parcours hors périmètre sont refusés côté serveur, pas seulement masqués dans l’interface.
- Des tests automatisés couvrent les accès croisés et les changements de périmètre.
- Aucun contenu de document ou donnée personnelle ne se retrouve dans les journaux de diagnostic.

**État :** À cadrer par revue ciblée du code et des tests existants avant d’ajouter des protections redondantes.

## A4 — Ajouter des alertes d’exploitation utiles

**Objectif :** détecter les échecs sans devoir lire manuellement chaque journal.

**Périmètre à cadrer :**
- Échec ou absence de sauvegarde, rotation, purge RGPD ou purge du journal.
- Seuil d’espace disque et indisponibilité HTTP.
- Canal d’alerte, destinataire de secours, anti-doublon et message sans données sensibles.
- Procédure de vérification et de résolution associée à chaque alerte.

**Critères de fin :**
- Un échec simulé produit une alerte unique, compréhensible et sans secret.
- Une exécution réussie n’émet pas de fausse alerte.
- Les instructions de diagnostic et le responsable de l’alerte sont documentés.

**État :** À cadrer. Les timers et journaux actuels doivent être réutilisés ; ne pas créer un second mécanisme de sauvegarde.

## A5 — Optimiser les performances à partir de mesures

**Objectif :** améliorer les pages lentes sans introduire de cache ou d’index inutiles.

**Travail à faire :**
- Définir les pages et opérations prioritaires avec l’utilisateur.
- Mesurer temps de réponse et nombre de requêtes sur des données représentatives.
- Repérer les requêtes répétées, chargements inutiles et pages de tableaux de bord coûteuses.
- Vérifier les index actuels avant d’en ajouter.

**Critères de fin :**
- Mesures avant/après reproductibles sur les mêmes scénarios.
- Pas de régression de permissions ni d’exactitude des compteurs.
- Tests et CI verts ; toute migration d’index est documentée et contrôlée.

**État :** À cadrer après choix des parcours prioritaires.

## Décisions et historique

Ajouter ici les décisions de périmètre, retours du CFA pilote, liens vers les issues/PR et dates de validation. Mettre à jour l’état d’un lot uniquement après avoir défini ses critères et réalisé la revue du résultat.

- 27/12/2026 — Création du suivi ; lots proposés à partir des priorités discutées.
