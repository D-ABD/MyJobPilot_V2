# Bilan de parcours référent — amélioration

**État au 02/01/2027 : cadrage demandé par le CFA pilote.** Ce bilan est l’export du staff depuis la fiche stagiaire. Il reste distinct du livret personnel remis au stagiaire en fin de parcours. Aucun changement de code ni déploiement VPS dans cette étape de cadrage.

## Objectif

Produire un document professionnel, lisible et préparé pour un échange de suivi. Le référent choisit les rubriques et les documents à inclure au moment de l’export. Le rapport est propre à une progression et à sa version du parcours.

## Page de garde

La couverture présente clairement :

- le titre « Bilan de parcours » ;
- le nom du stagiaire et, si disponibles, sa formation et son centre ;
- le parcours, sa version, son statut et ses dates de début/fin ;
- le nom du référent qui génère le document, si l’identité est disponible de façon fiable ;
- la date de génération et une mention de confidentialité ;
- une synthèse visuelle des compétences validées, si la rubrique correspondante est sélectionnée.

La couverture ne contient pas de données de prospection ni de texte d’aide détaillé par défaut.

## Choix des rubriques

Au moment de générer le DOCX ou le PDF, le staff peut cocher les rubriques à inclure. Le choix n’est pas enregistré pour les prochaines générations.

Rubriques proposées :

1. Synthèse de la progression : statut, étapes terminées et aperçu global.
2. Tableau des compétences : une ligne par objectif, regroupée ou identifiée par étape.
3. Autoévaluation : valeur actuelle distincte du résultat QCM.
4. Validation QCM : état, date de première validation et score correspondant ; pour un objectif non validé, dernier résultat disponible ou « non tenté ».
5. Détail des étapes : statut et éléments nécessaires à la lecture du tableau.
6. Éléments de suivi : demande d’aide, précision et prochaine action, uniquement si le référent coche cette rubrique.
7. Documents du stagiaire : sélection manuelle de documents existants, jamais tous les documents par défaut.

La page de garde et les informations nécessaires à l’identification de la progression restent toujours présentes. Si le staff décoche une rubrique, son contenu n’apparaît pas dans le fichier.

## Tableau des compétences

Le tableau fournit un aperçu scannable, adapté aux parcours de toute structure :

| Étape | Objectif / compétence | Autoévaluation | Résultat de validation |
|---|---|---|---|
| Étape issue du parcours | Objectif ou compétence configurée par le CFA | Valeur enregistrée ou « non renseignée » | Validée / à valider / QCM non tenté, avec date et score si disponible |

Le seuil actuel de 70 % et la conservation d’une validation acquise sont respectés. Une autoévaluation ne remplace jamais une validation QCM. Le tableau doit rester lisible dans Word et dans les PDF longs, avec répétition de l’en-tête sur les pages suivantes.

## Documents du stagiaire

Le référent sélectionne dans l’interface les fichiers déjà déposés dans le compte du stagiaire. La sélection respecte le périmètre d’accès existant de l’administrateur ou du superviseur.

Les formats actuellement autorisés pour les documents stagiaire sont PDF, JPG, PNG, DOC, DOCX et ODT. La stratégie d’inclusion du contenu original dans les exports doit être décidée avant l’implémentation : l’intégration PDF/images, la conversion des fichiers Office et la conservation exacte du format original n’ont pas les mêmes contraintes. Aucun document ne sera incorporé sans sélection explicite.

## Présentation et formats

- Mise en page cohérente et soignée dans les deux exports : palette MyJobPilot, hiérarchie visuelle, marges, espaces, tableaux et pages aérées.
- En-tête/pied de page discret, numéro de page, titre du bilan et repère de confidentialité.
- DOCX modifiable, PDF prêt à imprimer.
- Les documents joints, si autorisés, sont clairement annoncés et séparés du bilan.
- Un bilan long doit préserver les tableaux et éviter les lignes coupées illisiblement.

## Confidentialité et droits

- Les exports restent accessibles uniquement au staff autorisé pour le stagiaire demandé.
- Chaque génération et chaque sélection de document sont limitées à l’élève et au centre/périmètre autorisés.
- Aucun document du stagiaire n’est joint automatiquement.
- La génération reste temporaire en mémoire ; aucun fichier d’export n’est stocké dans le compte.
- Les demandes d’aide et précisions restent exclues sauf sélection explicite.
- L’export du bilan de staff n’élargit pas les droits de téléchargement du stagiaire ; le livret stagiaire reste soumis à sa règle de fin de parcours.

## Critères d’acceptation

- Le staff peut choisir les rubriques, sans que la sélection ne modifie les données du parcours.
- La page de garde identifie le stagiaire et la progression sans ambiguïté.
- Les objectifs et leurs états sont présentés sous forme de tableau en DOCX et PDF.
- L’autoévaluation et le QCM sont distincts et fidèles aux données.
- Les documents à joindre sont choisis un par un et proviennent uniquement du compte du stagiaire autorisé.
- La mise en page reste lisible sur une progression courte comme longue.
- Les rôles hors périmètre ne peuvent ni générer le bilan ni joindre un document.
- Les exports existants et la consultation en ligne continuent de fonctionner.
- CI verte et relecture visuelle avec le CFA pilote avant toute fusion.
- Aucun déploiement VPS dans ce lot.

## Décisions à finaliser avant code

1. Choisir la stratégie de remise des documents de différents formats.
2. Confirmer si les éléments de suivi (aide et prochaine action) sont une rubrique optionnelle dans le document.
3. Confirmer l’identité du référent à imprimer ; si elle n’est pas fiable, ne pas inventer de nom et afficher le centre uniquement.
