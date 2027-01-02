# Suivi des améliorations MyJobPilot

**Référence** — Les PR #44 et #46 ont livré sur `main` la consultation référent et l’export DOCX/PDF des bilans, avec CI verte. Le présent lot place des raccourcis adaptés au rôle en haut des tableaux de bord stagiaire, superviseur et administrateur. Aucun déploiement VPS.

**But :** garder une liste des améliorations à discuter, prioriser puis réaliser par lots. Les états distinguent le travail déjà livré du reste à cadrer ; la présence d’un point dans le plan ne vaut pas décision de développement.

## Vue d’ensemble

| Lot | Priorité | Sujet | État |
|---|---|---|---|
| A0 | P0 | Vérifier le cache de production avec les trois workers | Validé — LocMemCache et recherches fonctionnels |
| A1 | P1 | Identité et personnalisation visuelle par CFA | Socle d’autorisation livré ; identité à faire |
| A2 | P1 | Parcours guidé du stagiaire vers l’alternance | PR #53 livrée : livret final synthétique configurable, CI verte. PR #54 fusionnée : impression staff des points d’étape et livrets terminés ; accès stagiaire à la fin. Bilan référent V2 cadré : couverture, rubriques choisies, tableau de compétences, documents stagiaire, mise en page professionnelle. Décisions de pièces jointes à finaliser avant code. |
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
| A16 | P1 | Inventorier et configurer les fonctionnalités par CFA | Inventaire et page Paramètres livrés (PR #36), contrôle local effectué ; extensions à cadrer |

Ordre proposé : A0 est validé. A3 doit cadrer les règles d’accès avant les fonctions A6 à A8 qui rapprochent les données des entreprises, des stagiaires et des référents. Les priorités et dépendances restent à confirmer avant chaque nouveau lot.

## A0 — Vérifier le cache multi-processus

**Pourquoi :** le code accepte `CACHE_URL` pour Redis. Sans cette variable, Django utilise `LocMemCache`, dont les valeurs ne sont pas partagées entre les trois workers Gunicorn rapportés.

**Vérifications réalisées :**
- Le backend Redis configuré pointait vers `localhost:6379`, sans service Redis actif ; la connexion était refusée.
- La valeur de `CACHE_URL` n’a pas été affichée ni copiée.
- `CACHE_URL` a été retirée de la configuration de production puis le service a été redémarré.
- Django confirme maintenant `LocMemCache`; les recherches LBA et entreprises ont été vérifiées fonctionnelles.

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

**Socle déjà livré :**
- Modèle d’autorisation explicite entre un compte superviseur et les centres qu’il peut administrer.
- Contrôles serveur via les centres administrables ; l’autorisation inactive ou un centre non affecté n’ouvre pas l’accès.
- Le rôle global `admin` conserve son périmètre global.
- Les permissions sont couvertes par des tests, notamment entre centres.

**Reste à faire : identité et personnalisation visuelle**
- Nom du centre, logo, couleurs, coordonnées et textes de contact, sans créer de seconde source de vérité pour le nom déjà porté par `Centre`.
- Valeurs par défaut quand aucun réglage n’est fourni.
- Affichage de l’identité dans les pages, courriels et documents exportés retenus.
- Aperçu avant publication et règles de validation du logo et des couleurs.
- Définir les formats et documents concernés avec un CFA pilote.

**Critères de fin :**
- Un administrateur de centre peut modifier uniquement l’identité des centres qui lui sont affectés.
- Les autres centres ne peuvent ni lire ni modifier ces paramètres.
- L’identité retenue est reprise dans les écrans, courriels et exports définis pour le lot.
- Les valeurs manquantes retombent sur une présentation MyJobPilot valide.
- Tests couvrant deux centres, les permissions, les valeurs par défaut et les exports.

**État :** socle d’autorisation livré et testé ; personnalisation de l’identité CFA à cadrer puis développer.

## A2 — Construire un parcours guidé du stagiaire vers l’alternance

**Objectif :** accompagner le stagiaire dans ses démarches à son rythme, développer ses compétences par objectifs et conserver séparément son autoévaluation et les validations par QCM, sans note globale.

**Référence pédagogique :** le livret AFPA fourni apporte une structure réutilisable pour chaque étape : objectif, méthode et bons réflexes, exemple, préparation/exercice, vérification, bilan, aide et prochaine action. MyJobPilot reprend cette logique sans imposer de calendrier par jours. Les exemples et contenus devront être contextualisables par métier et adaptables par CFA.

**Déjà livré sur `main` (parcours stagiaire, commit `02a355b`) :**
- Application `parcours` avec versions de parcours propres au centre et quatre étapes communes : CV, pitch, entretien, démarches/candidatures.
- Parcours CFA nommés, indépendants et versionnés : plusieurs parcours peuvent rester publiés en même temps ; les brouillons restent invisibles côté stagiaire et la nouvelle version courante n’archive que l’ancienne version du même parcours.
- Création d’un parcours standard ou vierge indépendant, duplication en brouillon, suppression de brouillon et choix/démarrage de plusieurs parcours publiés par le stagiaire ou attribution multiple par son formateur autorisé. Le remplacement d’un parcours en cours nécessite l’accord d’un référent.
- Chaque parcours peut avoir une présentation facultative (objectif et public concerné), modifiable par l’administrateur CFA et visible dans le choix du stagiaire et sur la fiche formateur (PR #43).
- L’administrateur autorisé du CFA peut adapter les objectifs, actions, questions/exercices, exemples, checklists et ressources des étapes communes.
- Le CFA peut ajouter une étape complémentaire, puis en adapter le contenu.
- Le CFA peut ajouter, modifier, réordonner et supprimer les sous-étapes d’un brouillon ; une sous-étape déjà suivie ne peut pas être supprimée.
- Le stagiaire dispose d’une vue d’ensemble et d’une page par étape. Ses réponses, états d’avancement, autoévaluation « seul / avec de l’aide / pas encore », demande d’aide et prochaine action sont enregistrés.
- Les sous-étapes ont leur propre état, action en cours, aide souhaitée et prochaine action.
- Le socle livré n’attribue pas de note automatique. Le score du QCM sert à valider un objectif ; il ne devient pas une note globale du stagiaire. Les droits d’administration sont contrôlés côté serveur et limités aux centres autorisés.
- L’édition d’un objectif permet d’ajouter, modifier et supprimer plusieurs questions QCM dans un brouillon ; la publication exige au moins une question par objectif.

**Décisions actées pour l’enrichissement pédagogique :**
- Organiser le parcours en trois niveaux : étape → objectif pédagogique → sous-étapes. Chaque objectif décrit une compétence concrète et compréhensible par le stagiaire.
- Pour chaque objectif, proposer une explication ou méthode, des conseils, un exemple, une activité d’entraînement et une checklist de progression. Des visuels utiles (schéma, exemple annoté, illustration) peuvent accompagner le contenu.
- Distinguer trois informations : l’état de réalisation des sous-étapes (« à faire », « en cours », « terminé », « à reprendre »), l’autoévaluation du stagiaire et la validation par QCM.
- Prévoir une autoévaluation pour chaque objectif, avec un seul choix parmi « seul(e) », « avec de l’aide » et « pas encore ». Le stagiaire peut la faire évoluer ; les changements et leurs dates sont conservés. Elle exprime son ressenti et ne valide pas, à elle seule, une compétence.
- Dans la première version, prévoir un QCM de validation par objectif, pas par petite sous-étape. Le résultat du QCM est la règle de validation initiale ; les évaluations pratiques ou validations manuelles restent hors du premier périmètre.
- Conserver en base les réponses, scores, dates et tentatives des QCM, ainsi que l’état de validation de l’objectif. Une nouvelle tentative ne remplace pas l’historique.
- Fixer le seuil de réussite à 70 %. Le stagiaire peut recommencer le QCM autant de fois qu’il le souhaite. Dès qu’une tentative atteint 70 %, l’objectif est validé ; une tentative ultérieure moins réussie ne retire pas cette validation. Afficher la correction ou une explication après chaque tentative et conserver l’historique complet pour accompagner les progrès.
- Calculer la progression de l’étape à partir de ses objectifs requis. Ne jamais confondre l’autoévaluation et le résultat du QCM.
- Dans le livret/bilan final, présenter séparément l’autoévaluation et les compétences validées par QCM. Le document peut ainsi reprendre toutes les compétences effectivement validées.
- Le bouton « J’ai besoin d’aide » reste accessible pendant le parcours ; aucune rédaction obligatoire d’un bilan ou d’une prochaine action n’est imposée pour valider un QCM.
- Les administrateurs CFA autorisés peuvent adapter les objectifs, sous-étapes, contenus, exemples, visuels et QCM dans leur centre. Les résultats restent attachés à la version suivie par le stagiaire si le CFA publie ensuite une nouvelle version.
- Le CFA peut joindre à une étape ou à un objectif des supports pédagogiques qu’il a créés ailleurs puis téléversés dans MyJobPilot, notamment des PDF de cours, fiches méthode, exercices ou exemples. Le texte pédagogique essentiel reste aussi lisible dans l’application ; le PDF le complète.
- Pour chaque PDF, le CFA renseigne au minimum un titre et peut ajouter une courte description et un ordre d’affichage. Le stagiaire peut consulter le document dans l’application ; l’autorisation de téléchargement est réglable par document.
- Les PDF sont attachés à la version du parcours. Ils sont modifiables uniquement dans un brouillon ; une version publiée conserve ses documents. Le remplacement ou le retrait passe par une nouvelle version.
- Le téléversement et la consultation sont limités côté serveur aux administrateurs et stagiaires du centre concerné. Les fichiers restent dans un stockage privé, hors dépôt Git et sans URL publique directe. Le type et la taille des fichiers sont contrôlés.

**Inspirations du livret à transformer en contenu et expérience :**
- Utiliser une trame répétée pour aider le stagiaire à comprendre où il va et quoi faire ensuite : objectif → méthode/bons réflexes → exemple → préparation et entraînement → points à vérifier → autoévaluation → QCM de validation → demande d’aide.
- Garder des exemples concrets et les relier au métier visé, au code ROME et à l’entreprise ciblée lorsque c’est utile.
- Réutiliser une trame de communication cohérente pour le pitch, l’entretien, le courriel, l’appel et la visite en entreprise ; permettre au CFA d’adapter ses questions, exemples et exercices.
- Prévoir des mises en situation, répétitions et objections à traiter comme activités d’entraînement, sans en faire des validations manuelles dans le premier périmètre.
- Faire du suivi des candidatures un apprentissage de démarches répétées auprès de plusieurs entreprises et pour plusieurs métiers, avec une prochaine action adaptée à chaque démarche.
- Relier progressivement le parcours aux fonctionnalités MyJobPilot déjà présentes : documents, offres, entreprises, prospections, statuts, relances et tâches.
- Prévoir des ressources propres au CFA (contacts, fiches formation, métiers, aides et liens), avec un contenu commun clairement distingué de ce que chaque centre personnalise.

**Gestion des parcours et transitions (cadrage validé le 31/12/2026) :**
- Distinguer un parcours CFA nommé de ses versions, afin qu’un centre puisse publier plusieurs parcours distincts.
- Permettre au CFA de dupliquer une version en brouillon et de supprimer un brouillon non courant, inutilisé et sans progression stagiaire.
- À la publication d’une nouvelle version, signaler le changement aux stagiaires encore sur une ancienne version.
- Permettre au stagiaire de demander un changement de version ou l’abandon d’un parcours au profit d’un autre parcours publié de son centre.
- Exiger l’accord ou le refus d’un référent ayant un périmètre actif sur le centre ; informer le stagiaire et journaliser la décision.
- En cas d’accord, démarrer une progression sur la version choisie et conserver l’ancienne progression comme historique « abandonnée/remplacée ».
- Ne pas transférer automatiquement réponses, tentatives ni validations de compétences au nouveau parcours ; les acquis antérieurs restent consultables pour l’historique et le bilan.
- Migrer les versions existantes vers un parcours par défaut par centre en conservant tous les identifiants, contenus et résultats.
- Le détail fonctionnel est dans [Gestion des parcours et transitions](parcours/gestion-parcours-et-transitions.md).

**Reste à cadrer et réaliser :**
- Faire valider avec le CFA pilote le contenu CV proposé dans [la fiche pédagogique CV](parcours/etape-cv-pedagogie.md) et le contenu initial du pitch, de l’entretien et des démarches décrit dans [la fiche des autres étapes](parcours/etapes-pitch-entretien-demarches.md) ; ajuster les formulations, exemples et QCM à partir des retours.
- Vérifier dans l’application le calcul du score, le seuil de 70 %, les tentatives illimitées et la conservation des résultats ; le socle est livré, mais la vérification fonctionnelle détaillée reste à confirmer.
- Vérifier avec les stagiaires la compréhension des questions, des corrections et de l’autoévaluation, puis améliorer l’ergonomie si nécessaire.
- Étudier le lien facultatif entre validation d’un objectif par QCM et badges du module Gamification ; définir des critères par CFA et afficher les badges dans la Gamification, sans récompenser chaque tentative. Ce lien n’est pas inclus dans la PR #40.
- La consultation en lecture seule du bilan sur la fiche stagiaire est livrée dans la PR #44 (CI verte). Vérifier son usage avec un CFA pilote ; voir [Consultation du bilan de parcours](parcours/consultation-bilan-referent.md).
- Vérifier manuellement les changements de version/parcours (accord et refus), la conservation de l’historique et l’absence de transfert automatique des acquis ; tester aussi l’effacement forcé sur un parcours de test.
- Vérifier les ressources PDF déjà intégrées : ajout à une étape ou un objectif, aperçu, téléchargement selon autorisation et suppression dans un brouillon ; confirmer le comportement sur une version publiée.
- Vérifier sur téléphone l’affichage du lecteur PDF et confirmer avec le CFA pilote que la limite de 5 Mo et le stockage privé en base correspondent à ses supports.
- Relier les exercices et prochaines actions aux objets existants (candidatures, entreprises, tâches, documents) sans créer de doublons.
- Finaliser la synthèse DOCX/PDF du [livret de fin de parcours](parcours/livret-personnalise-stagiaire.md) : étapes et acquis, autoévaluations distinctes, productions enregistrées, conseils et actions de suite, annexes explicitement choisies par le CFA. Les contenus de cours, détails de tentatives QCM et demandes d’aide restent dans l’application.
- Faire relire les deux formats du [bilan de parcours](parcours/consultation-bilan-referent.md) par les référents du CFA pilote, notamment les parcours longs et les versions archivées.
- Préparer la V2 de l’export bilan référent selon le [cadrage dédié](parcours/bilan-referent-v2.md) : couverture, rubriques sélectionnables, tableau des compétences, documents stagiaire choisis et mise en page soignée. La stratégie d’inclusion des différents formats de documents reste à décider avant le développement.

**Critères de fin du lot A2 complet :**
- Le stagiaire comprend l’objectif d’une étape, peut agir à son rythme, reprendre son travail et demander de l’aide.
- L’étape CV pilote dispose d’objectifs, sous-étapes, contenu pédagogique, autoévaluation et QCM validés avec un CFA ; les objectifs suivants peuvent reprendre la trame validée.
- L’autoévaluation est enregistrée séparément du QCM ; elle ne valide jamais seule une compétence.
- Les QCM conservent les tentatives, réponses, scores, dates et statuts ; une nouvelle tentative ne détruit pas l’historique.
- Une tentative de QCM à 70 % ou plus valide l’objectif ; les tentatives ultérieures moins réussies ne révoquent pas la validation. Le livret/bilan n’annonce comme validées que les compétences ayant atteint ce seuil.
- Les contenus, objectifs et QCM peuvent être adaptés par le CFA sans exposer ou modifier les données d’un autre centre.
- Un administrateur CFA peut ajouter des PDF à un brouillon de son centre ; seuls les stagiaires autorisés peuvent les consulter, et le téléchargement suit le réglage défini pour chaque document.
- Les PDF attachés à une version publiée restent disponibles pour les stagiaires de cette version ; leur remplacement ne modifie pas silencieusement les parcours existants.
- Les exports DOCX/PDF du livret et du bilan sont distincts, lisibles et respectent les permissions.
- La publication d’une nouvelle version préserve les résultats liés aux versions antérieures.
- Le parcours, la sauvegarde/reprise, les validations, les exports et les permissions sont testés ; CI verte.

**État :** le socle du parcours, les supports PDF, les QCM par objectif, la consultation référent et les exports de bilan sont présents sur `main`. Les PR #40 à #47 couvrent les parcours multiples, transitions, parcours vierges, présentation des parcours, consultation du bilan et accès rapides par rôle. Le livret final est distinct du bilan référent. Après la PR #52 et le cadrage du CFA, la PR #53 a remplacé la restitution exhaustive du cours par une synthèse générique par parcours : conseils et points de vigilance configurables par étape, choix des PDF à joindre, états lisibles des objectifs et téléchargements stagiaire en fin de progression. La branche `feat/livret-impression` place le bouton d’impression sur la fiche staff pour les progressions en cours et terminées ; les documents en cours sont titrés « point d’étape ». Le stagiaire conserve le téléchargement uniquement après la fin. La CI et la relecture de cette évolution restent à faire. Aucun déploiement VPS.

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

## A16 — Inventorier et configurer les fonctionnalités par CFA

**Objectif :** permettre à chaque CFA d’activer les fonctions utiles à son organisation, sans modifier les réglages ni les données des autres centres.

**Inventaire : livré.**
- L’inventaire des fonctions, dépendances, rôles et catégories est documenté dans [l’inventaire des fonctionnalités CFA](inventaire-fonctionnalites-cfa.md).
- Les permissions, la sécurité, le RGPD, la journalisation et les sauvegardes restent des fonctions obligatoires, non désactivables par un CFA.

**Réglages parcours et gamification : livrés sur main (PR #32 et #35).**
- Chaque réglage est stocké par centre, actif par défaut, journalisé et soumis aux permissions serveur.
- L’admin général peut choisir tous les centres ; l’admin CFA ne voit que ses affectations actives.
- La pause du parcours conserve contenus, réponses, tentatives et validations.
- La pause de gamification masque XP/niveaux/badges sans interrompre prospections ou relances. Les badges acquis sont conservés ; les seuils atteints pendant la pause sont attribués à la prochaine visite après réactivation, avec notification habituelle.

**Page Paramètres : livrée sur main (PR #36), contrôle local effectué le 31/12/2026.**
- Une page unique rassemble les préférences personnelles et les réglages de centre ; les réglages de parcours et gamification sont accessibles depuis cette page.
- Tous les comptes peuvent choisir le thème et les notifications in-app de suivi/gamification. Ces préférences personnelles ne changent pas les permissions d’accès.
- Les administrateurs CFA voient uniquement leurs centres autorisés ; l’admin général peut sélectionner tous les centres.
- Le sélecteur de centre est filtrable par nom et n’affiche les réglages que d’un centre à la fois pour faciliter l’administration d’une vingtaine de CFA.
- Les réglages globaux de sécurité, d’accès, de sauvegardes et d’intégrations restent hors des préférences CFA.
- L’utilisateur a confirmé le fonctionnement en local, a appliqué la migration et obtenu un contrôle Django sans erreur. Le VPS n’a pas été modifié.

**Pistes suivantes, à cadrer avant développement :**
- Identité CFA (logo, couleurs, coordonnées), aide/contacts visibles par les stagiaires et identité des documents exportés.
- Réglages pédagogiques de centre, dont le seuil de réussite QCM (70 % actuellement) et la reprise illimitée ; les critères de validation doivent être versionnés avec le parcours.
- Préférences propres aux formateurs pour les vues de suivi et les alertes sur leurs groupes, après inventaire des notifications réellement émises.
- Les contrôles techniques globaux demeurent dans l’administration de plateforme ; ne pas exposer secrets, paramètres serveur ou opérations de sauvegarde sur cette page.

**Règles à définir pour les fonctions retenues :**
- Donner à l’administrateur autorisé du CFA un écran simple de paramètres avec l’état, l’effet concret et les éventuelles dépendances de chaque fonction.
- L’administrateur général (rôle `admin` ou superutilisateur) peut gérer les réglages de tous les centres ; un administrateur CFA ne peut gérer que ses centres affectés actifs. Les bascules restent enregistrées centre par centre.
- Appliquer chaque état côté serveur et dans l’interface : masquer les entrées inutilisables, bloquer les routes/actions hors périmètre, et arrêter les traitements ou écritures associés.
- Désactiver une fonction sans supprimer ses contenus, historiques, résultats ni paramètres. Sa réactivation doit permettre de retrouver les données conservées.
- Garder par défaut l’état actuel des centres pour éviter une régression au déploiement ; définir explicitement les valeurs initiales d’un nouveau centre.
- Afficher une confirmation lorsque la désactivation suspend une activité en cours et préciser ce que verront les stagiaires et les référents.
- Tracer l’auteur, le centre, la fonction et la date de chaque changement, sans exposer de données personnelles inutiles.

**Critères de fin :**
- L’inventaire des fonctions et de leurs dépendances est relu avant le choix des bascules.
- Chaque fonction retenue a un comportement documenté en état actif et inactif, y compris pour les données existantes et les tâches planifiées.
- L’administrateur général peut gérer tous les centres ; un administrateur CFA ne peut modifier que ses centres affectés actifs. Un changement n’affecte pas les autres centres.
- Les permissions et traitements côté serveur correspondent à l’état affiché dans l’interface.
- Une désactivation/réactivation conserve les données et le réglage initial des CFA existants ne change pas.
- Les droits, les états actif/inactif, les dépendances et les reprises après réactivation sont testés ; CI verte.

**État :** inventaire et réglages par centre livrés ; la page Paramètres est fusionnée dans PR #36 et vérifiée en local. Les options de présentation CFA et de suivi spécifique formateur restent à cadrer. Aucun déploiement VPS.
## Décisions et historique

Ajouter ici les décisions de périmètre, retours des CFA pilotes, liens vers les issues/PR et dates de validation. Mettre à jour l’état d’un lot uniquement après avoir défini ses critères et réalisé la revue du résultat.

- 27/12/2026 — Création du suivi ; premiers lots discutés.
- 28/12/2026 — A2 : proposition d’un parcours guidé inspiré du livret AFPA fourni (CV, pitch, entretien, candidatures/suivi), adaptable au rythme et aux pratiques de chaque CFA ; les fonctions existantes doivent être réutilisées.
- 28/12/2026 — A2 : les questions, exercices, exemples et checklists doivent être adaptables par l’administrateur de chaque centre ; préserver les réponses déjà enregistrées lors des évolutions de contenu.
- 28/12/2026 — A2 : le stagiaire doit pouvoir exporter son livret personnalisé en DOCX ou PDF pour le conserver ou l’emporter.
- 30/12/2026 — A1/A2 : le socle d’autorisation d’administration de centre et ses contrôles serveur sont livrés ; le rôle global `admin` conserve son périmètre global.
- 30/12/2026 — A2 : les versions de parcours, les quatre étapes communes, l’ajout d’étapes complémentaires, la gestion des sous-étapes et la progression stagiaire avec autoévaluation, aide et prochaine action sont livrés sur `main` (commit `02a355b`).
- 30/12/2026 — A2.1 : contenu pédagogique de démarrage livré dans la PR #20, copié uniquement dans un brouillon créé sans version publiée. Le contenu est modifiable par l’administrateur du CFA ; les versions existantes et leurs progressions ne sont pas modifiées.
- 30/12/2026 — A2 : une première amélioration de présentation des pages stagiaire est proposée dans une PR séparée ; elle ne change pas les données ni les règles de progression.
- 30/12/2026 — A2 : ajout au plan de la trame pédagogique inspirée du livret AFPA, de la distinction entre livret personnalisé et bilan exportable, et des adaptations nécessaires pour préserver la progression libre du stagiaire.
- 31/12/2026 — A2 : ajout au plan des supports PDF créés par le CFA puis téléversés, rattachés aux versions du parcours, consultables dans l’application et téléchargeables selon un réglage par document ; stockage privé et isolation par centre requis.
- 31/12/2026 — A16 : inventaire des fonctionnalités et dépendances publié dans `docs/inventaire-fonctionnalites-cfa.md` (PR #31).
- 31/12/2026 — A16 : la page Paramètres (PR #36) est fusionnée et l’utilisateur a confirmé sa vérification locale après migration. Le sélecteur de centre doit rester pratique à grande échelle ; un filtrage par nom est ajouté à la page.
- 31/12/2026 — Contrôle après `manage.py migrate` : `makemigrations --dry-run` a révélé que le choix `configuration_fonction_cfa` du journal n’était pas reflété par une migration. La migration `comptes.0015` est ajoutée dans une branche de correction ; elle aligne l’état Django sans changer les données.
- 31/12/2026 — A2 : contenu pédagogique initial et QCM pour les étapes pitch, entretien et démarches ajoutés dans une branche de travail. Ils complètent les objectifs manquants d’un nouveau brouillon sans modifier les versions publiées ; validation CFA et CI restent à confirmer.
- 31/12/2026 — A16 : premier interrupteur CFA du parcours livré par la PR #32 ; la migration est appliquée localement et le contrôle Django passe. Le test manuel de pause/réactivation reste à confirmer ; aucun déploiement VPS.
- 31/12/2026 — A16 : confirmé que l’administrateur général peut gérer tous les centres grâce au périmètre commun `centres_administrables`; les administrateurs CFA restent limités à leurs affectations actives.
- 31/12/2026 — A16 : analyse de la gamification ; décision de préserver démarches et badges acquis pendant la pause, puis de rattraper à la prochaine visite les seuils atteints pendant la pause. Réglage par centre en revue dans la PR #34.
- 27/12/2026 — Ajout des besoins CFA/stagiaires et du référentiel entreprise par métier, en tenant compte des modèles existants. Aucun de ces lots n’est encore décidé pour développement.
- 27/12/2026 — Décision A6 : une même entreprise peut être prospectée par un stagiaire pour plusieurs métiers, avec une prospection distincte par métier.
- 27/12/2026 — A0 : Redis configuré sur localhost:6379 mais inaccessible ; aucune unité locale et connexion TCP refusée.
- 28/12/2026 — A0 : `CACHE_URL` retirée, service redémarré actif et `LocMemCache` confirmé ; les recherches La Bonne Alternance et entreprises fonctionnent.
- 27/12/2026 — Ajout des pistes CRM entreprise, intégrations/SSO, automatisations, aide intégrée et espace entreprise. Elles restent à cadrer.

- 31/12/2026 — A2 : le multi-parcours et les transitions approuvées par un référent sont fusionnés dans la PR #40 ; les migrations et le contrôle Django locaux passent. Décision confirmée : les tentatives et compétences de l’ancien parcours ne valident pas automatiquement le nouveau. L’effacement forcé exige une confirmation exacte et est journalisé ; les migrations ne suppriment aucune version.
- 31/12/2026 — A2/A16 : ajout au plan du lien facultatif entre objectifs validés par QCM et badges de la Gamification ; ce lien reste à développer et à cadrer.
- 31/12/2026 — A2 : demande d’un mode de création de parcours vierge et indépendant, utilisable pour un autre sujet que la recherche d’alternance. Le CFA doit pouvoir construire les étapes et modifier l’ensemble de la théorie en brouillon.
- 31/12/2026 — A2 : parcours vierge indépendant fusionné dans la PR #41 : structure distincte, brouillon sans étapes préremplies, contenu libre construit par le CFA, publication indépendante avec objectifs et QCM requis. CI verte ; aucun déploiement VPS.

- 31/12/2026 — A2 : plusieurs parcours CFA distincts, versions brouillon/publiées, parcours vierge, choix et démarrage de plusieurs parcours par le stagiaire, attribution multiple par le formateur, changement avec validation du référent et effacement forcé journalisé sont livrés dans les PR #40 à #42. Aucun déploiement VPS.
- 01/01/2027 — A2 : présentation facultative des parcours (objectif et public concerné) livrée dans la PR #43 ; visible au stagiaire et au formateur, modifiable par l’administrateur CFA. Aucun déploiement VPS.
- 01/01/2027 — A2 — La PR #44 a livré la consultation en lecture seule sur la fiche stagiaire avec les droits existants. Elle affiche la progression par étape, les validations QCM, la dernière tentative, l’autoévaluation et les demandes d’aide. CI verte.
- 01/01/2027 — A2 — Après la mise à jour documentaire de la PR #45, la branche `feat/parcours-bilan-export-reprise` reprend l’export individuel DOCX et PDF des progressions actives et historiques. Les réponses libres et les demandes d’aide sont exclues. Le livret personnalisé reste à développer séparément. Aucun déploiement VPS.
- 01/01/2027 — A2 — Les trois tests ciblés d’export, Django et Ruff passent. La [suite locale de 693 tests](parcours/consultation-bilan-referent.md#vérifications-locales) passe avec un réglage temporaire pour les comptes de test. La PR #46 est fusionnée avec CI verte ; la validation visuelle avec le CFA reste à faire.
- 01/01/2027 — A2 — Ajout d’un accès **Stagiaires** au menu admin et d’un bouton depuis la fiche admin vers la fiche de progression et les exports DOCX/PDF. Documentation du chemin actualisée ; aucun déploiement VPS.
- 01/01/2027 — Interface — Accès rapides remontés en haut des dashboards administrateur, superviseur et stagiaire ; destinations adaptées à chaque rôle. PR #47 fusionnée, aucun déploiement VPS.
- 01/01/2027 — A2 — Cadrage du livret personnalisé ajouté dans [la fiche dédiée](parcours/livret-personnalise-stagiaire.md), puis révisé à la demande du CFA pilote pour inclure tout le contenu et l’historique de progression, les QCM, les demandes d’aide et les supports PDF. Le bilan référent reste un export distinct. Aucun déploiement VPS.
- 01/01/2027 — A2 — Le générateur DOCX/PDF du livret par progression est livré par les PR #50 et #51, avec CI verte et compatibilité d’installation sur le Mac Intel du CFA pilote. À la relecture, le CFA précise que le livret doit être remis à la fin comme bilan valorisant et boîte à outils, pas comme reproduction intégrale du cours. Le cadrage est réorienté dans [la fiche livret](parcours/livret-personnalise-stagiaire.md) : synthèse des étapes/compétences, productions utiles et plan d’action de continuation, avec contenu adapté à chaque parcours. L’export exhaustif actuel doit être resynthétisé avant toute mise en production ; aucun déploiement VPS.

- 02/01/2027 — A2 — PR #53 fusionnée, CI verte : livret final synthétique, adapté aux parcours configurés, avec autoévaluation distincte du QCM, conseils de suite, points de vigilance et annexes PDF choisies par le CFA. Nouvelle demande : impression depuis la fiche staff pendant le suivi ou après la fin ; les impressions en cours sont présentées comme points d’étape. Le téléchargement stagiaire reste réservé à la fin. Branche `feat/livret-impression` en attente de CI ; aucun déploiement VPS.

- 02/01/2027 — A2 — Cadrage de la V2 du bilan référent ajouté dans [bilan-referent-v2.md](parcours/bilan-referent-v2.md) : couverture, rubriques au choix, tableau des compétences, sélection des documents du stagiaire et présentation soignée. Décision sur l’inclusion des formats joints en attente ; aucun code ni déploiement VPS.
