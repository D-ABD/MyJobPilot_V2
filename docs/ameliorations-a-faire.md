# Suivi des améliorations MyJobPilot

**Référence :** branche `main` après la mise à jour documentaire du 27/12/2026.  
**But :** garder une liste des améliorations à discuter, prioriser puis réaliser par lots. Les lots ne sont pas démarrés ; leur présence ici ne vaut pas décision de développement.

## Vue d’ensemble

| Lot | Priorité | Sujet | État |
|---|---|---|---|
| A0 | P0 | Vérifier le cache de production avec les trois workers | Validé — LocMemCache et recherches fonctionnels |
| A1 | P1 | Personnalisation par CFA | À cadrer |
| A2 | P1 | Parcours guidé du stagiaire vers l’alternance | À cadrer |
| A3 | P1 | Accès, documents et isolation entre centres | À cadrer |
| A4 | P2 | Alertes d’exploitation utiles | À cadrer |
| A5 | P2 | Performance mesurée | À cadrer |
| A6 | P1 | Référentiel entreprises et métiers démarchés | À cadrer |
| A7 | P1 | Suivi partagé stagiaire–référent | À cadrer |
| A8 | P1 | Vue CFA par cohorte et besoins d’accompagnement | À cadrer |
| A9 | P2 | Prise en main et configuration d’un CFA | À cadrer |
| A10 | P1 | Utilisation mobile et accessibilité | À cadrer |
| A11 | P2 | Bilans, indicateurs et exports CFA | À cadrer |
| A12 | P2 | Intégrations et authentification SSO | À cadrer |
| A13 | P2 | Automatiser les rappels et tâches répétitives | À cadrer |
| A14 | P2 | Aide et accompagnement intégrés | À cadrer |
| A15 | P3 | Espace entreprise | À cadrer |

Ordre proposé : A0 est un contrôle ciblé. A3 doit cadrer les règles d’accès avant les fonctions A6 à A8 qui rapprochent les données des entreprises, des stagiaires et des référents. Les priorités et dépendances restent à confirmer avant chaque lot.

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

**Diagnostic VPS transmis par l’exploitant :**
- Backend chargé : `RedisCache` ; `CACHE_URL` est présente sans que sa valeur soit affichée.
- Destination : `localhost:6379`.
- Aucun service systemd `redis-server` n’a été trouvé et la connexion TCP locale a été refusée.
- Le test Django de lecture du cache renvoie `ConnectionError`.

Le code utilise ce cache uniquement dans `core/external_apis.py` pour géocoder des codes postaux et mettre en cache pendant une heure les résultats d’offres et de recruteurs de La Bonne Alternance. Les appels au cache ne prévoient pas de repli quand Redis est inaccessible. **Il est donc probable que les recherches dépendantes de La Bonne Alternance échouent pendant cette panne** ; les autres données métier ne sont pas stockées dans ce cache.

**Correction rapportée le 28/12/2026 :** l’exploitant a retiré `CACHE_URL` de `.env` après en avoir sauvegardé une copie protégée, puis redémarré `myjobpilot_v2.service`. Le service est actif et Django confirme `LocMemCache`; `CACHE_URL` n’est plus configurée. Aucun contenu de `.env` n’a été affiché.

**Décision :** conserver `LocMemCache` pour cette fonction, qui met en cache des résultats publics de La Bonne Alternance. Chaque worker peut refaire certains appels séparément. Redis n’est pas nécessaire tant que le fonctionnement observé est satisfaisant ; si le volume d’appels ou les limites API deviennent problématiques, installer et superviser Redis avant de reconfigurer le backend.

**Validation fonctionnelle rapportée le 28/12/2026 :** les recherches d’offres et d’entreprises fonctionnent dans MyJobPilot avec `LocMemCache`.

**État :** A0 validé ; cache local conservé.

## A1 — Personnaliser MyJobPilot pour chaque CFA

**Objectif :** permettre à chaque centre de présenter une identité cohérente sans modifier le code.

**Périmètre à cadrer :**
- Nom du centre, logo, couleurs, coordonnées et textes de contact.
- Valeurs par défaut quand aucun réglage n’est fourni.
- Affichage de l’identité dans la navigation, les tableaux de bord, les courriels et les documents exportés.
- Aperçu avant publication et règles de validation du logo et des couleurs.
- Droits de modification limités à un administrateur du centre concerné.

**Décisions prises le 28/12/2026 :**
- L’identité du CFA doit aussi apparaître sur les documents exportés.
- Seul un administrateur du centre concerné peut modifier l’identité de ce centre.
- Le code actuel ne définit pas de rôle « administrateur de centre » dédié. Pour A1 et A2, prévoir une autorisation explicite rattachée à un ou plusieurs centres, distincte du rôle global `admin` existant ; ce dernier conserve son périmètre actuel. Un administrateur de centre ne peut modifier que les paramètres des centres qui lui sont affectés.

**Critères de fin :**
- Un administrateur du centre peut créer et modifier les paramètres de son centre.
- Les autres centres ne peuvent ni lire ni modifier ces paramètres.
- L’identité est reprise dans les écrans, courriels et documents exportés retenus pour le lot.
- Les valeurs manquantes retombent sur une présentation MyJobPilot valide.
- Tests couvrant au moins deux centres, les permissions, les valeurs par défaut et les exports.

**À cadrer avec le CFA pilote :** préciser les types de documents exportés concernés, ainsi que les informations et formats à afficher dans chaque type. Le nom de centre existe déjà dans le modèle Centre ; l’ajout devra éviter de créer une seconde source de vérité.

**État :** décisions de périmètre prises ; règles du rôle, formats d’export et détails de présentation à cadrer avant développement.

## A2 — Construire un parcours guidé du stagiaire vers l’alternance

**Objectif :** accompagner le stagiaire depuis la préparation de ses outils jusqu’au suivi de ses candidatures, en lui donnant une prochaine action claire et un accès à l’aide du CFA.

**Référence de conception :** le livret AFPA fourni présente une progression en quatre étapes : CV, pitch, entretien, puis candidatures et relances. MyJobPilot peut s’inspirer de ce fil pédagogique en l’adaptant aux formations et aux pratiques de chaque CFA ; les étapes ne doivent pas être imposées sur quatre jours fixes.

**Périmètre à cadrer :**
- Parcours souple par étapes, que le stagiaire peut avancer à son rythme : préparer son CV, construire et s’entraîner à présenter son pitch, préparer un entretien, puis candidater et suivre les réponses.
- Pour chaque étape : objectif, petites actions, checklist, ressources ou exemples, bilan « seul / avec de l’aide / pas encore », besoin d’aide et prochaine action.
- Relier les étapes aux fonctions existantes : documents, offres enregistrées, entreprises/prospections, statuts, relances, tâches et objectifs.
- Permettre l’export du bilan individuel de parcours du stagiaire, avec étapes réalisées, prochaines actions et besoins d’aide, selon les permissions du demandeur. Les bilans et indicateurs agrégés du CFA restent traités dans A11.
- Permettre au stagiaire de télécharger son livret de parcours personnalisé en Word (DOCX) ou PDF, afin de le conserver ou de l’emporter. Le document reprend ses éléments de parcours et ses bilans, dans le respect des permissions et de la confidentialité.
- Permettre au référent de comprendre la progression et de proposer un accompagnement dans son périmètre.
- Permettre à un utilisateur explicitement autorisé comme administrateur d’un centre d’adapter les questions, exercices, exemples et checklists de chaque étape, notamment pour le pitch et l’entretien, uniquement pour les centres qui lui sont affectés. Cette autorisation est distincte du rôle global `admin` existant ; aucun accès à un autre centre n’est accordé par défaut.
- Définir comment publier une nouvelle version d’un exercice sans écraser les réponses ou bilans déjà enregistrés.
- Prévoir l’adaptation des contenus au métier visé et aux supports choisis par le CFA.
- Garder le parcours utilisable sur mobile et avec des états vides, sans transformer les bilans en notation automatique du stagiaire.

**Critères de fin :**
- Le stagiaire sait où il en est, ce qu’il peut faire ensuite et comment demander de l’aide.
- La progression est sauvegardée et peut être reprise ; les tâches et candidatures déjà enregistrées ne sont pas dupliquées.
- Le référent ne voit que les élèves de ses périmètres autorisés.
- Les règles de progression, les états vides et les droits sont testés.
- Les étapes sont utilisables au rythme du stagiaire et configurables pour éviter de figer le parcours d’un CFA dans le code.
- Les contenus du parcours peuvent être adaptés par centre, et les modifications ne détruisent pas les réponses déjà saisies.
- Un administrateur de centre ne peut consulter, modifier ni publier les contenus que pour les centres qui lui sont affectés ; ces contrôles sont faits côté serveur.
- L’administration globale existante conserve son rôle et ses accès ; les tests couvrent deux centres, l’administrateur global, les administrateurs de centre, les superviseurs et les élèves.
- Le stagiaire peut télécharger le livret personnalisé en DOCX ou PDF et le document n’inclut que les informations auxquelles il a droit.

**État :** proposition prioritaire à cadrer avec des stagiaires et un CFA pilote.

## A3 — Renforcer l’isolation des accès et le parcours documents

**Objectif :** vérifier qu’un utilisateur ne peut accéder qu’aux données et documents autorisés par son rôle et son centre.

**Périmètre à cadrer :**
- Tests d’accès direct par URL et API pour comptes élèves, superviseurs et administrateurs.
- Téléchargement de documents, exports, listes et actions en masse.
- Changements de centre, désactivation d’un périmètre et comptes sans centre.
- Messages d’erreur qui n’exposent pas l’existence de documents d’un autre utilisateur.
- Règles d’accès au référentiel partagé des entreprises et aux données agrégées de prospection.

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

## A6 — Gérer les entreprises par métier démarché

**Objectif :** permettre aux CFA de trouver des entreprises selon les métiers ciblés et de voir les métiers pour lesquels elles ont déjà été démarchées.

**État du code constaté :** le référentiel `Entreprise` existe déjà avec un champ texte `secteur`, et la prospection est liée à une entreprise et à un stagiaire. Les utilisateurs ont des codes ROME. En revanche, le modèle actuel ne relie pas une entreprise ni une prospection à un métier ciblé.

**Périmètre à cadrer :**
- Définir un référentiel métier : codes ROME, libellés, synonymes et éventuelle évolution des codes.
- Associer un ou plusieurs métiers aux entreprises, en distinguant les métiers réellement proposés de ceux seulement recherchés par des stagiaires.
- Étendre la fiche entreprise en CRM CFA : plusieurs contacts, historique des échanges, opportunités/offres, conventions ou partenariats.
- Distinguer les données de référence partagées (nom, site, métiers déclarés) des relations, commentaires et notes internes propres à chaque CFA.
- Détecter les doublons, coordonnées manifestement invalides et fiches incomplètes ; proposer une correction explicite sans effacer automatiquement l’historique.
- Enregistrer le métier visé sur chaque prospection.
- Permettre au CFA de chercher et filtrer les entreprises par métier/code ROME, ville, secteur et type de contrat.
- Afficher, sur la fiche entreprise, les métiers démarchés et leurs statuts, avec les droits de visibilité décidés au lot A3.
- **Décision prise :** un même stagiaire peut prospecter la même entreprise pour plusieurs métiers. Chaque prospection correspond à un métier ciblé ; l’unicité devient stagiaire + entreprise + métier. Prévoir un métier « non renseigné » ou une stratégie explicite pour les prospections existantes, sans perdre leur historique.
- Décider si le référentiel entreprise est commun à tous les CFA ou cloisonné par centre. Ne pas exposer les notes, coordonnées personnelles ou identités de stagiaires d’un autre centre par défaut.
- Prévoir la reprise des entreprises et prospections existantes sans perte d’information.

**Critères de fin :**
- Un CFA peut rechercher une entreprise par métier ou code ROME et consulter les métiers démarchés selon ses droits.
- Un stagiaire peut choisir le métier ciblé lors d’une prospection.
- Les recherches, filtres, doublons et changements de statut sont testés.
- Les règles de partage inter-centres sont explicites, documentées et testées.
- Un même stagiaire peut enregistrer plusieurs prospections pour une entreprise, à raison d’une par métier ciblé ; un doublon sur le même métier est refusé.
- La migration conserve toutes les prospections existantes et la CI reste verte.

**État :** À cadrer. Lot central pour la recherche d’entreprises par les CFA.

## A7 — Organiser le suivi partagé stagiaire–référent

**Objectif :** rendre visible qui fait quoi, pour quand, et ce qui s’est passé dans une démarche.

**Périmètre à cadrer :**
- Relier les actions et échéances du stagiaire aux prospections concernées.
- Donner au référent un moyen de proposer ou suivre une action, sans écraser les informations du stagiaire.
- Historique lisible des changements, commentaires et relances.
- Notifications réglables et limitées aux événements utiles.
- Automatisations facultatives : proposer une tâche à échéance ou rappeler une candidature en attente après un délai choisi.
- Contrôle par le CFA des règles, délais, destinataires et désactivation des automatisations.
- Distinguer les notes visibles par le stagiaire des notes internes CFA.

**Critères de fin :**
- Le stagiaire et son référent comprennent les responsabilités et échéances.
- Les notes internes restent invisibles au stagiaire et aux autres centres.
- Les actions et notifications respectent les périmètres de superviseur.
- Les automatisations n’envoient pas de doublons et peuvent être désactivées ; les événements déclencheurs sont journalisés sans contenu sensible.
- Tests couvrant visibilité, modification concurrente, historique et règles d’automatisation.

**État :** À cadrer avec des exemples concrets d’accompagnement.

## A8 — Donner au CFA une vue par cohorte et par besoin d’accompagnement

**Objectif :** aider le CFA à repérer les situations nécessitant un contact, sans attribuer automatiquement une étiquette ou un jugement au stagiaire.

**Périmètre à cadrer :**
- Vue par cohorte, formation, centre et référent.
- Signaux explicables : absence d’activité récente, échéance dépassée, entretien à préparer ou réponse attendue.
- Accès à la liste des actions qui justifient un signal.
- Règles de période et possibilité de filtrer les indicateurs.

**Critères de fin :**
- Les signaux reposent sur des règles documentées et vérifiables.
- Le superviseur ne voit que ses périmètres.
- Les données affichées sont cohérentes avec les dossiers individuels.
- Les indicateurs ne remplacent pas le jugement du référent et n’infèrent pas de caractéristiques sensibles.

**État :** À cadrer avec les équipes CFA.

## A9 — Simplifier la prise en main d’un CFA

**Objectif :** réduire le travail initial de configuration et faciliter l’arrivée d’une nouvelle cohorte.

**Périmètre à cadrer :**
- Parcours de configuration du centre, des formations et des référents.
- Import guidé de stagiaires, prévisualisation, validation et rapport d’erreurs.
- Détection des doublons et possibilité de corriger les lignes rejetées.
- Aide à l’attribution des périmètres de supervision et contrôle avant activation.

**Critères de fin :**
- Un administrateur peut préparer une cohorte sans intervention technique.
- Les imports partiels indiquent précisément les lignes acceptées ou rejetées.
- Le lot vérifie également les possibilités d’export et de synchronisation avec les outils déjà utilisés par les CFA.
- Aucun compte n’est créé à partir d’une ligne ambiguë ou invalide.
- L’attribution des rôles et centres est vérifiée par des tests de permissions.

**État :** À cadrer à partir des imports existants et du processus réel d’un CFA pilote.

## A10 — Améliorer le mobile et l’accessibilité

**Objectif :** rendre les tâches fréquentes faciles à réaliser sur téléphone et utilisables avec différentes capacités.

**Parcours à vérifier :**
- Créer une prospection, enregistrer une relance et mettre à jour un statut.
- Consulter les tâches, notifications et échéances.
- Ajouter ou télécharger un document.
- Naviguer au clavier, lire les libellés avec un lecteur d’écran et comprendre les erreurs de formulaire.

**Critères de fin :**
- Les parcours prioritaires fonctionnent sur petit écran sans défilement horizontal injustifié.
- Contrastes, libellés, focus, ordre de tabulation et messages d’erreur sont vérifiés.
- Les tests couvrent les états vides et les formulaires en erreur, en plus du parcours réussi.

**État :** À cadrer après inventaire des pages et appareils utilisés par les stagiaires.

## A11 — Construire des bilans et exports utiles aux CFA

**Objectif :** suivre les démarches et résultats par période, centre ou formation, avec des définitions compréhensibles.

**Périmètre à cadrer :**
- Indicateurs de prospection, de relance et de résultat avec dénominateurs et périodes explicites.
- Filtres par centre, formation, cohorte et métier.
- Exports adaptés au rôle et au besoin, avec minimisation des données personnelles.
- Distinguer les statistiques agrégées des dossiers individuels.

**Critères de fin :**
- Chaque indicateur possède une définition documentée et correspond aux données affichées.
- Les exports respectent les permissions et ne contiennent pas de colonnes inutiles.
- Tests couvrant les rôles, filtres, périodes et accès hors périmètre.
- Le CFA peut exploiter le bilan sans tableur de correction manuelle des données.

**État :** À cadrer avec les besoins de reporting des CFA pilotes.

## A12 — Connecter MyJobPilot aux outils des CFA

**Objectif :** éviter la double saisie et simplifier la gestion des comptes quand un CFA utilise déjà un SI ou un outil de suivi.

**État du code constaté :** des points d’entrée REST et des imports/exports existent. Leur couverture, stabilité et compatibilité avec les outils des CFA doivent être évaluées avant de créer de nouvelles interfaces.

**Périmètre à cadrer :**
- Identifier les outils et formats utilisés par un CFA pilote.
- Documenter les API existantes et définir versionnement, authentification, quotas et erreurs.
- Définir les échanges nécessaires : stagiaires, formations, centres et résultats de suivi.
- Étudier le SSO avec les fournisseurs réellement utilisés par les CFA (OIDC/SAML selon compatibilité) et le cycle de vie des comptes.
- Garder un mode de secours d’administration et une procédure de révocation des accès.

**Critères de fin :**
- Un scénario d’échange réel est spécifié avec un CFA pilote.
- Les données importées sont validées, les doublons détectés et les erreurs récupérables.
- L’authentification SSO, si retenue, respecte les rôles et périmètres MyJobPilot.
- Tests couvrant les droits, révocations, erreurs et échanges répétés sans duplication.

**État :** À cadrer après inventaire des systèmes des CFA pilotes.

## A13 — Automatiser les rappels et tâches répétitives

**Objectif :** réduire les oublis sans retirer au stagiaire ou au référent la maîtrise de leur suivi.

**Périmètre à cadrer :**
- Proposer ou créer des tâches à partir d’un événement explicite, par exemple une date de relance ou une candidature sans réponse.
- Choisir quels rappels sont visibles par le stagiaire, le référent ou les deux.
- Définir fréquences, heures silencieuses, préférences et limites pour éviter les notifications répétées.
- Permettre au CFA de désactiver chaque règle et d’expliquer pourquoi une tâche a été créée.

**Critères de fin :**
- Chaque tâche automatique indique son origine et peut être clôturée ou annulée.
- Une même situation ne crée pas de tâches ou notifications en doublon.
- Les règles respectent les préférences et les périmètres d’accès.
- Tests couvrant les dates, retards, changements de statut et désactivation.

**État :** À cadrer avec A7 ; éviter de construire deux fois le même mécanisme.

## A14 — Intégrer de l’aide dans l’application

**Objectif :** aider les stagiaires, référents et administrateurs à utiliser l’outil sans formation lourde ni support permanent.

**Périmètre à cadrer :**
- Aide contextuelle courte pour les actions fréquentes et les erreurs d’import.
- Parcours de prise en main adapté au rôle, que l’utilisateur peut ignorer ou reprendre.
- Glossaire des statuts, métiers/ROME, échéances et indicateurs.
- Lien vers un contact ou canal de support configuré par CFA.

**Critères de fin :**
- Chaque rôle voit une aide adaptée à ses fonctions.
- Les textes sont compréhensibles et testés avec des utilisateurs pilotes.
- Les parcours restent accessibles au clavier, sur mobile et avec lecteur d’écran.
- L’aide n’affiche pas de données personnelles d’exemples en production.

**État :** À cadrer avec les CFA et les stagiaires pilotes.

## A15 — Étudier un espace entreprise

**Objectif :** permettre à une entreprise partenaire de communiquer ses métiers recherchés ou ses opportunités directement au CFA.

**Périmètre à cadrer :**
- Confirmer le besoin auprès d’entreprises partenaires avant tout développement.
- Définir qui peut inviter et valider une entreprise, et comment l’accès est révoqué.
- Définir les informations visibles par l’entreprise et celles réservées au CFA ou au stagiaire.
- Étudier la publication d’offres, la mise à jour des métiers recherchés et les demandes de contact.
- Prévoir modération, validation, traçabilité, sécurité des comptes et protection des données des stagiaires.

**Critères de fin :**
- Les entreprises ne voient aucun dossier stagiaire sans autorisation explicite.
- Les offres et métiers publiés sont associés à une entreprise vérifiée et peuvent être retirés.
- Les invitations, modifications et révocations sont journalisées.
- Tests d’accès croisés entre entreprises, CFA et stagiaires.

**État :** Piste à long terme ; valider le besoin et les règles de partage avant estimation.

## Décisions et historique

Ajouter ici les décisions de périmètre, retours des CFA pilotes, liens vers les issues/PR et dates de validation. Mettre à jour l’état d’un lot uniquement après avoir défini ses critères et réalisé la revue du résultat.

- 27/12/2026 — Création du suivi ; premiers lots discutés.
- 28/12/2026 — A2 : proposition d’un parcours guidé inspiré du livret AFPA fourni (CV, pitch, entretien, candidatures/suivi), adaptable au rythme et aux pratiques de chaque CFA ; les fonctions existantes doivent être réutilisées.
- 28/12/2026 — A2 : les questions, exercices, exemples et checklists doivent être adaptables par l’administrateur de chaque centre ; préserver les réponses déjà enregistrées lors des évolutions de contenu.
- 28/12/2026 — A2 : le stagiaire doit pouvoir exporter son livret personnalisé en DOCX ou PDF pour le conserver ou l’emporter.
- 30/12/2026 — A1/A2 : décision de séparer l’autorisation d’administrer un centre du rôle global `admin`. Les contenus et paramètres CFA seront limités côté serveur aux centres affectés au compte ; l’administration globale existante reste inchangée.
- 27/12/2026 — Ajout des besoins CFA/stagiaires et du référentiel entreprise par métier, en tenant compte des modèles existants. Aucun de ces lots n’est encore décidé pour développement.
- 27/12/2026 — Décision A6 : une même entreprise peut être prospectée par un stagiaire pour plusieurs métiers, avec une prospection distincte par métier.
- 27/12/2026 — A0 : Redis configuré sur localhost:6379 mais inaccessible ; aucune unité locale et connexion TCP refusée.
- 28/12/2026 — A0 : `CACHE_URL` retirée, service redémarré actif et `LocMemCache` confirmé ; recherche La Bonne Alternance à valider.
- 27/12/2026 — Ajout des pistes CRM entreprise, intégrations/SSO, automatisations, aide intégrée et espace entreprise. Elles restent à cadrer.
