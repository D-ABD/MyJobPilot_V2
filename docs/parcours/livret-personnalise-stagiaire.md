# Livret de fin de parcours — bilan et boîte à outils

**État au 02/01/2027 :** le livret synthétique et l’accès stagiaire en fin de parcours sont sur `main` (PR #53 et #54). La branche `feat/livret-final-professionnel` ajoute une page de garde, la sélection des rubriques et des documents par progression, un tableau des compétences et un ZIP de remise avec les originaux. La CI et la relecture restent à faire ; aucun déploiement VPS.

## Finalité

Le livret est le document que le stagiaire récupère à la fin de son parcours. Il garde une trace valorisante de l’accompagnement et rassemble de quoi continuer ses démarches en autonomie. Ce n’est pas le cours complet ni un carnet à remplir pendant les étapes.

Le parcours d’apprentissage dans l’application peut contenir des explications détaillées, des exemples, des ressources PDF, des exercices et des QCM. Le livret final en restitue les acquis et les outils qui seront utiles après le parcours, sans recopier l’ensemble du cours.

## Un livret adapté à chaque parcours

- Un livret correspond à une progression et à sa version précise. Les résultats de plusieurs parcours ne sont jamais mélangés.
- Le document suit les étapes, objectifs et productions réels de la version suivie. Il ne suppose pas que tous les parcours parlent de CV, pitch, entretien ou candidatures.
- Les quatre étapes CV, pitch, entretien et candidatures sont les repères du parcours de recherche d’entreprise actuel. Un parcours vierge ou spécialisé peut avoir une structure, des compétences et des outils entièrement différents.
- Le CFA configure le contenu de sortie à partir des objectifs et étapes du parcours : ce qui mérite d’être valorisé, les outils finaux, les conseils, les check-lists et les prochaines actions.
- Le livret est disponible au stagiaire uniquement pour une progression terminée. Les accès restent limités à sa propre progression ; les exports référent sont gérés séparément.
- Les exports DOCX et PDF doivent utiliser la même structure et les mêmes données.

## Contenu cible

### 1. Mon parcours

- Nom du parcours, version, CFA, période et date de génération.
- Étapes réalisées et état global, avec une présentation simple.
- Compétences travaillées et compétences validées, en indiquant clairement la base de validation.
- Points forts, progrès et axes de vigilance uniquement lorsqu’ils sont étayés par les éléments enregistrés ou confirmés par le stagiaire/le référent. Ne pas inventer d’évaluation ni produire une note globale.
- Quelques éléments marquants du travail du stagiaire si leur inclusion a été prévue pour ce parcours.

### 2. Mes outils prêts à l’emploi

Cette partie est propre à chaque parcours et ne doit pas être codée autour des quatre étapes de la recherche d’entreprise.

Pour le parcours actuel, elle peut contenir selon les données disponibles :
- le CV finalisé ou les informations essentielles à reprendre pour le mettre à jour ;
- le pitch du stagiaire ;
- ses réponses préparées aux questions d’entretien ;
- sa méthode de recherche et de suivi des candidatures.

Pour d’autres parcours, le CFA peut définir d’autres outils : portfolio, fiche métier, procédure, support de présentation, trame ou production finale. Chaque élément n’apparaît que s’il existe et s’il est configuré pour le livret. Les documents finalisés peuvent être joints ou signalés par leur nom/lien selon les fonctionnalités disponibles.

### 3. Pour continuer seul

- Conseils essentiels adaptés aux objectifs travaillés.
- Check-lists courtes réellement réutilisables.
- Erreurs fréquentes à éviter.
- Plan d’action personnel pour les prochaines semaines : actions, échéances et interlocuteurs, à partir des prochaines actions renseignées ou complétées avec le stagiaire.
- Prochaines étapes concrètes pour poursuivre la démarche après l’accompagnement.

## Contenu à réduire dans le livret

- Ne pas recopier les explications pédagogiques et la théorie en entier.
- Écarter les répétitions d’exemples et les consignes qui ne servent plus après le parcours.
- Ne pas inclure le détail de chaque essai ou les réponses à tous les petits QCM.
- Résumer les validations par compétence/objectifs : acquis, à consolider ou non évalué, avec un résultat utile au stagiaire. Les tentatives successives restent dans le suivi interne de l’application et ne disparaissent pas de la base.
- Ne pas inclure automatiquement toutes les demandes d’aide personnelles. Ne retenir que ce qui est utile, prévu et acceptable pour le document remis ; éviter de divulguer des confidences qui n’aident pas à poursuivre le parcours.

## Adaptation par le CFA

Le staff autorisé prépare le document pour une progression précise, dans le périmètre du centre du stagiaire. Cette sélection n’altère ni le parcours publié ni les autres progressions.

L’écran de préparation permet de choisir les rubriques du livret :
- synthèse de la progression ;
- tableau des compétences, séparant autoévaluation et validation par QCM ;
- productions et outils renseignés par le stagiaire ;
- conseils, points de vigilance, check-lists et prochaines actions ;
- supports pédagogiques du CFA marqués pour le livret.

Le staff peut aussi sélectionner des documents déjà enregistrés pour ce stagiaire. La sélection est persistée avec la progression concernée. Les accès restent limités au stagiaire et au staff autorisé de son périmètre. Aucun document du stagiaire n’est joint automatiquement.

Le livret suit la version réellement suivie. Un changement de sélection pour une progression n’altère pas les résultats ni les configurations des autres parcours du stagiaire.

## Séparation des documents

- **Livret de fin de parcours** : document remis au stagiaire, bilan valorisant et boîte à outils pour poursuivre seul.
- **Bilan référent** : export de suivi interne, synthétique et soumis aux droits actuels de la fiche stagiaire.
- **Contenu de formation** : explications, supports, exercices et tentatives conservés dans l’application pendant le parcours.

Ces trois usages peuvent partager des données de progression mais ne doivent pas produire le même document.

## Confidentialité et droits

- Un stagiaire ne télécharge que le livret de sa propre progression.
- Le serveur vérifie la session, l’identité et le centre du stagiaire, ainsi que l’appartenance de la progression à son compte.
- Aucun export généré n’est conservé sur le serveur après téléchargement.
- Les réponses enregistrées servent de productions personnelles dans le livret ; les demandes d’aide détaillées et les tentatives individuelles de QCM n’y sont pas intégrées. Les réponses affichées devront être relues avec le CFA pilote avant la mise en production.
- Le stagiaire peut relire le document et demander une correction avant de le partager, si ce flux est retenu par le CFA.

## Critères d’acceptation

- Le livret valorise l’accompagnement et fournit des outils directement réutilisables après le parcours.
- Sa structure varie selon le parcours configuré ; elle ne contient pas systématiquement CV, pitch, entretien et candidatures.
- Il montre les étapes et compétences travaillées ainsi que des résultats compréhensibles, sans note globale fabriquée.
- Les conseils, check-lists, productions et actions de continuation sont propres au parcours.
- Les supports de cours complets et les tentatives détaillées de QCM ne sont pas recopiés par défaut.
- Les deux formats reposent sur les mêmes données et respectent les mêmes règles d’accès.
- Un parcours différent peut définir son propre contenu et produire un livret cohérent sans modifier le code des quatre étapes historiques.
- Les données historiques restent rattachées à la version suivie.

## État de la mise en œuvre

Sur `feat/livret-final-synthese`, le générateur est réorienté vers une synthèse qui suit les étapes, objectifs et productions de la version réellement suivie. Les états des compétences distinguent une validation QCM, un résultat à consolider, une évaluation non encore tentée et un objectif travaillé sans QCM. L’autoévaluation est restituée séparément, sans note globale.

L’administrateur du CFA peut renseigner, par étape, des conseils pour continuer et des points de vigilance. Il peut aussi choisir séparément si un PDF est téléchargeable pendant le parcours et s’il est joint au livret final. Ces choix sont conservés lorsqu’une version est dupliquée. Le téléchargement est limité aux progressions terminées et aux propres parcours du stagiaire.

Les réponses personnelles non vides et les prochaines actions sont reprises ; les cours, les exemples, les historiques détaillés de tentatives QCM et les demandes d’aide ne sont pas recopiés. Les deux formats utilisent les mêmes données. La CI et la relecture des productions incluses restent à faire avant fusion et toute mise en production.

## Suite

1. Vérifier le bouton d’impression staff pour un parcours en cours et terminé, ainsi que l’ouverture PDF dans les navigateurs utilisés.
2. Revoir le contenu DOCX/PDF avec le CFA pilote, notamment les réponses personnelles incluses et les annexes PDF.
3. Vérifier la mise en page, les permissions staff, les progressions terminées et les anciennes progressions dans la CI.
4. Compléter la prévisualisation CFA du livret et décider si la sélection de productions individuelles est nécessaire.
5. Fusionner seulement après CI verte et validation du contenu. Aucun déploiement VPS n’est prévu dans ce lot.## Formats et présentation

- Le livret final a une page de garde indiquant le nom du parcours, sa version, le CFA, le stagiaire et la date de fin.
- Le tableau des compétences indique l’étape, la compétence travaillée, l’autoévaluation et l’état de validation par QCM. Une autoévaluation ne vaut jamais validation.
- DOCX modifiable et PDF prêt à imprimer sont générés en mémoire à la demande ; aucun export n’est stocké durablement sur le serveur.
- Les PDF et images personnels sélectionnés sont intégrés dans les exports DOCX/PDF. Les supports pédagogiques PDF choisis par le CFA y sont également joints.
- Les documents bureautiques sélectionnés (DOC, DOCX, ODT) gardent leur format original et sont inclus dans le ZIP avec le DOCX et le PDF du livret. Ils ne sont pas convertis ni aplatis dans le corps du document.
- Les noms des documents sélectionnés sont indiqués dans le livret. Le document comprend une mention de confidentialité et une pagination.
- Le livret final est accessible au stagiaire uniquement après la fin de la progression. Le staff peut préparer et imprimer un point d’étape pendant un parcours.

## Séparation des documents

- **Livret de fin de parcours** : document remis au stagiaire, bilan valorisant et boîte à outils pour poursuivre seul.
- **Bilan référent** : export de suivi interne, synthétique et soumis aux droits actuels de la fiche stagiaire.
- **Contenu de formation** : explications, supports, exercices et tentatives conservés dans l’application pendant le parcours.

Ces trois usages peuvent partager des données de progression mais ne doivent pas produire le même document.

## Confidentialité et droits

- Un stagiaire ne télécharge que le livret de sa propre progression.
- Le serveur vérifie la session, l’identité et le centre du stagiaire, ainsi que l’appartenance de la progression à son compte.
- Aucun export généré n’est conservé sur le serveur après téléchargement.
- Les réponses enregistrées servent de productions personnelles dans le livret ; les demandes d’aide détaillées et les tentatives individuelles de QCM n’y sont pas intégrées. Les réponses affichées devront être relues avec le CFA pilote avant la mise en production.
- Le stagiaire peut relire le document et demander une correction avant de le partager, si ce flux est retenu par le CFA.

## Critères d’acceptation

- Le livret valorise l’accompagnement et fournit des outils directement réutilisables après le parcours.
- Sa structure varie selon le parcours configuré ; elle ne contient pas systématiquement CV, pitch, entretien et candidatures.
- Il montre les étapes et compétences travaillées ainsi que des résultats compréhensibles, sans note globale fabriquée.
- Les conseils, check-lists, productions et actions de continuation sont propres au parcours.
- Les supports de cours complets et les tentatives détaillées de QCM ne sont pas recopiés par défaut.
- Les deux formats reposent sur les mêmes données et respectent les mêmes règles d’accès.
- Un parcours différent peut définir son propre contenu et produire un livret cohérent sans modifier le code des quatre étapes historiques.
- Les données historiques restent rattachées à la version suivie.

## État de la mise en œuvre

Sur `feat/livret-final-synthese`, le générateur est réorienté vers une synthèse qui suit les étapes, objectifs et productions de la version réellement suivie. Les états des compétences distinguent une validation QCM, un résultat à consolider, une évaluation non encore tentée et un objectif travaillé sans QCM. L’autoévaluation est restituée séparément, sans note globale.

L’administrateur du CFA peut renseigner, par étape, des conseils pour continuer et des points de vigilance. Il peut aussi choisir séparément si un PDF est téléchargeable pendant le parcours et s’il est joint au livret final. Ces choix sont conservés lorsqu’une version est dupliquée. Le téléchargement est limité aux progressions terminées et aux propres parcours du stagiaire.

Les réponses personnelles non vides et les prochaines actions sont reprises ; les cours, les exemples, les historiques détaillés de tentatives QCM et les demandes d’aide ne sont pas recopiés. Les deux formats utilisent les mêmes données. La CI et la relecture des productions incluses restent à faire avant fusion et toute mise en production.

## Suite

1. Vérifier le bouton d’impression staff pour un parcours en cours et terminé, ainsi que l’ouverture PDF dans les navigateurs utilisés.
2. Revoir le contenu DOCX/PDF avec le CFA pilote, notamment les réponses personnelles incluses et les annexes PDF.
3. Vérifier la mise en page, les permissions staff, les progressions terminées et les anciennes progressions dans la CI.
4. Compléter la prévisualisation CFA du livret et décider si la sélection de productions individuelles est nécessaire.
5. Fusionner seulement après CI verte et validation du contenu. Aucun déploiement VPS n’est prévu dans ce lot.
