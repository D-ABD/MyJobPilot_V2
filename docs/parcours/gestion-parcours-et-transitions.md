# Gestion des parcours et transitions avec validation du référent

**Statut au 01/01/2027** — Les PR #40 à #42 ont livré les parcours multiples et les transitions, la PR #43 la présentation des parcours et la PR #44 la consultation du bilan référent (CI verte). L’[export du bilan par progression](consultation-bilan-referent.md) est testé localement sur `feat/parcours-bilan-export-reprise`, en attente de revue et de CI. Le livret personnalisé reste à développer séparément. Aucun déploiement VPS.

**Périmètre :** gestion CFA des parcours et de leurs versions, ajout de questions QCM, passage d’un stagiaire vers une version ou un autre parcours.

## Point de départ constaté

Chaque parcours nommé appartient à un centre et possède son propre historique de versions. Plusieurs parcours peuvent être publiés simultanément ; chaque parcours conserve une seule version courante. Les versions publiées sont figées et les progressions des stagiaires restent attachées à la version commencée. Un stagiaire en cours sur V1 peut donc rester sur V1 après la publication de V3.

L’écran d’édition d’un objectif permet déjà au CFA d’ajouter plusieurs questions QCM, puis de modifier ou supprimer les questions dans un brouillon. Une publication exige au moins une question par objectif.

## Organisation cible

Séparer les notions suivantes :

1. **Parcours du CFA** : un parcours nommé, par exemple « Recherche d’alternance », « Préparation à l’emploi » ou un parcours associé à une filière.
2. **Version du parcours** : une édition publiée ou en brouillon d’un parcours nommé.
3. **Progression du stagiaire** : son travail et son historique sur une version précise.

Chaque centre peut posséder plusieurs parcours. Les administrateurs CFA autorisés peuvent créer, adapter, publier, dupliquer et archiver les parcours de leur centre. Les autorisations continuent de s’appliquer côté serveur.

Un CFA peut créer soit un parcours prérempli à partir du socle « recherche d’alternance », soit un parcours vierge indépendant pour un autre sujet. Un parcours vierge ne reçoit pas automatiquement les étapes CV, pitch, entretien et démarches. Le CFA construit librement ses étapes et objectifs avant publication ; la publication ne doit pas imposer les quatre étapes du socle à ce parcours.

## Gestion du contenu par le CFA

Dans un brouillon, l’administrateur autorisé peut :

- modifier l’ensemble du contenu pédagogique, y compris les explications théoriques, méthodes, exemples, consignes, checklists, QCM et ressources PDF ; toute modification passe par un brouillon, une version publiée restant figée.

- adapter les étapes, objectifs, sous-étapes, méthodes, exemples, checklists et ressources ;
- ajouter, modifier et supprimer des questions QCM et leurs propositions/réponses/corrections ;
- dupliquer une version publiée ou un brouillon vers une nouvelle version brouillon, sans copier les progressions ni les tentatives des stagiaires ;
- supprimer un brouillon qui n’est pas utilisé par une progression ;
- supprimer un parcours nommé sans progression par l’action normale ;
- lancer, avec une confirmation par saisie exacte du nom, un effacement forcé même si le parcours a été suivi. Cette action supprime les progressions, réponses, tentatives QCM, validations et demandes de changement qui lui sont rattachées, puis inscrit une trace d’audit.

Une version publiée reste figée. Pour modifier son contenu, le CFA crée une version brouillon. Une version publiée est supprimée avec son parcours nommé. L’action normale reste bloquée dès qu’un historique existe. Une action d’effacement forcé, distincte et confirmée par la saisie exacte du nom, peut supprimer cet historique ainsi que les tentatives, validations et demandes liées ; elle est journalisée. La suppression d’un parcours doit supprimer ses supports privés uniquement lorsqu’ils ne sont pas partagés par une autre ressource. Toute référence de suivi bloque la suppression et produit un message compréhensible.

## Passage de V1 vers V3 ou vers un autre parcours

Le changement n’est pas automatique afin que le stagiaire et son référent puissent vérifier les conséquences.

1. Quand une nouvelle version courante est publiée alors qu’un stagiaire suit une version antérieure, l’application signale qu’une nouvelle version existe et propose une demande de changement.
2. Le stagiaire peut aussi demander à abandonner son parcours actuel et sélectionner un autre parcours publié de son centre.
3. Un référent autorisé pour le stagiaire et son centre examine la demande, puis l’accepte ou la refuse. Le stagiaire est informé de la décision.
4. Après acceptation, l’ancienne progression est conservée dans l’historique et passe à un état explicite « abandonnée/remplacée ». Une progression est ouverte sur la version choisie ; les autres parcours actifs de l’élève ne sont pas modifiés.
5. Le nouveau parcours démarre sans transfert automatique des réponses, tentatives ou compétences validées. Les acquis de l’ancien parcours restent consultables et exportables dans son historique ; le référent peut s’en servir pour l’accompagnement.
6. La demande, son auteur, le référent décisionnaire, le motif éventuel, les versions concernées et les dates sont conservés pour la traçabilité.
7. Une seule demande en attente est autorisée par stagiaire. Les actions d’approbation sont accessibles uniquement aux référents disposant du périmètre actif requis.

## Migration des parcours existants

La migration crée pour chaque centre un parcours nommé par défaut (« Parcours vers l’alternance ») et rattache à ce parcours toutes ses versions déjà existantes. Les identifiants, contenus publiés, progressions, réponses, tentatives et validations sont conservés. Une vérification après migration doit confirmer qu’aucune progression n’a perdu sa version ou ses réponses.

## Critères d’acceptation

- Un administrateur CFA peut gérer uniquement les parcours de ses centres autorisés ; l’administrateur général garde son périmètre global.
- Plusieurs parcours nommés peuvent être publiés pour un même centre, chacun avec ses propres versions. Un stagiaire peut en suivre plusieurs simultanément, chacun avec une progression indépendante.
- Les QCM restent ajoutables par objectif et modifiables uniquement dans un brouillon.
- Un parcours vierge et indépendant peut être construit sans dépendre des quatre étapes du parcours vers l’alternance ; son CFA peut en définir la structure et la théorie.
- La duplication copie le contenu pédagogique, les questions QCM et les références aux supports, sans résultat de stagiaire.
- La suppression normale d’un parcours est bloquée s’il possède une progression ; l’effacement forcé exige une confirmation explicite, respecte le stockage partagé des PDF et journalise l’opération.
- Une demande de changement exige une décision d’un référent autorisé ; le refus laisse la progression actuelle inchangée.
- Après accord, le stagiaire commence la version choisie et l’ancienne progression source reste accessible à l’historique, sans transfert automatique des validations ; ses autres parcours actifs sont conservés.
- La publication d’une nouvelle version rend la transition visible pour les stagiaires concernés et leurs référents.
- Les droits croisés, demandes concurrentes, refus/acceptation, migration des données et conservation des résultats sont couverts par des tests automatisés avant fusion.
- Aucun déploiement VPS n’est inclus dans ce lot.

## Décisions

- Le contenu pédagogique et les QCM sont configurables par le CFA dans ses brouillons.
- Le stagiaire demande le changement ; un référent autorisé du même centre le valide.
- L’effacement forcé est réservé à un administrateur autorisé sur le centre ; il supprime les données de parcours liées en base et conserve une trace d’audit. Il n’efface pas immédiatement les sauvegardes techniques antérieures.
- Les compétences validées et tentatives antérieures sont conservées en historique mais ne valident pas automatiquement les objectifs du nouveau parcours.
- La V1 existante est une version de l’actuel parcours ; elle doit devenir accessible depuis une nouvelle version courante après validation du changement par le référent.


## Parcours vierge indépendant — livré

Une création CFA propose deux structures :

- **Socle recherche d’alternance** : conserve les quatre étapes et le contenu initial existants.
- **Parcours vierge indépendant** : ne reprend aucune étape, objectif, théorie ni QCM. Le CFA construit ensuite son parcours de zéro dans un brouillon, avec les éditeurs d’étapes, d’objectifs, de théorie, de questions et de supports PDF déjà disponibles.

Une version libre doit avoir au moins une étape et un objectif par étape. Comme pour les autres parcours, chaque objectif doit avoir un QCM avant publication. Les versions publiées restent figées ; toute adaptation se fait dans un nouveau brouillon. Une copie de parcours ne copie pas les résultats des stagiaires.

Le sélecteur **Changer de parcours ou de version** reste lié à une progression active : après l’effacement d’une ancienne progression, l’élève commence d’abord une version publiée disponible. Une fois qu’il suit un parcours et qu’une autre version ou un autre parcours du centre est publié, il peut demander le changement ; le référent décide.

**État au 01/01/2027 :** modèle, migration, choix de création, démarrage vierge et gestion multi-parcours sont fusionnés dans les PR #41 et #42 ; CI verte. Aucun déploiement VPS.


## Choix et attribution de plusieurs parcours

- Dans son espace, le stagiaire voit uniquement les versions publiées et courantes de son centre. Il peut commencer un parcours supplémentaire sans interrompre ceux déjà en cours.
- Chaque parcours peut recevoir une présentation facultative précisant son objectif et son public ; la présentation est visible dans l’espace stagiaire et sur la fiche formateur pour guider le choix (PR #43).
- Le formateur autorisé peut cocher un ou plusieurs parcours publiés sur la fiche du stagiaire et les attribuer en une opération. Les parcours déjà actifs sont indiqués ; les parcours terminés ne sont pas réinitialisés.
- Un parcours en brouillon reste privé au CFA. Il n’apparaît ni dans le choix du stagiaire ni dans la liste d’attribution avant publication. Le CFA peut conserver plusieurs brouillons et ne publier que les parcours adaptés.
- « Ajouter un parcours en parallèle » crée une progression indépendante. « Changer de parcours ou de version » reste une demande de remplacement examinée par un référent ; l’accord ne ferme que la progression source sélectionnée et conserve les autres.
- Aucune limite fixe n’est imposée au nombre de progressions actives. Les résultats d’un parcours ne valident pas les objectifs d’un autre.
