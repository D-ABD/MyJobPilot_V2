# Cadrage du livret personnalisé du stagiaire

**État au 01/01/2027 :** proposition de périmètre A2, à relire avant développement. Le bilan de progression référent est déjà disponible en DOCX et PDF (PR #46). Aucun code applicatif ni déploiement VPS dans ce cadrage.

## Objectif

Permettre au stagiaire de repartir avec un support personnel de travail correspondant à un parcours qu’il suit dans MyJobPilot. Il peut le relire, le compléter hors connexion et conserver une trace de son travail.

Le livret accompagne l’apprentissage. Le bilan de progression restitue séparément les compétences et validations enregistrées dans l’application.

## Périmètre proposé pour la V1

### Choix du parcours

- Le stagiaire lance le téléchargement depuis **Mon parcours**.
- Si plusieurs progressions sont en cours ou dans l’historique, il choisit celle qu’il veut exporter.
- Chaque fichier correspond à une seule progression et à sa version exacte. Les contenus de plusieurs parcours ne sont jamais mélangés.
- Les versions terminées ou abandonnées restent sélectionnables dans l’historique tant que la progression est conservée.

### Contenu du document

1. **Page de couverture** : titre « Mon livret de parcours », nom du stagiaire, centre, parcours, version et date de génération.
2. **Présentation** : objectif et public du parcours tels que rédigés par le CFA.
3. **Une partie par étape**, dans l’ordre de la version :
   - titre et objectif de l’étape ;
   - objectifs pédagogiques et compétences visées ;
   - explications et méthodes ;
   - actions, conseils et exemples ;
   - questions et exercices d’entraînement ;
   - checklist de l’étape ;
   - ressources pédagogiques associées, indiquées par leur titre.
4. **Personnalisation stagiaire**, à partir de sa progression :
   - réponses libres qu’il a enregistrées dans les étapes ;
   - cases de checklist et sous-étapes déjà réalisées ;
   - autoévaluation actuelle par objectif ;
   - prochaine action enregistrée.
5. Les éléments non encore renseignés apparaissent sous forme d’espace à compléter, pour que le document puisse aussi servir de support papier.

### Formats et présentation

- Téléchargement en **DOCX modifiable** et en **PDF prêt à imprimer**.
- Mise en page lisible sur écran et sur papier : titres hiérarchisés, marges confortables, tableaux adaptés à la largeur, pagination et pied de page avec le nom du parcours et sa version.
- Le texte pédagogique et les réponses sont échappés et nettoyés avant génération ; les longs contenus doivent pouvoir passer sur plusieurs pages sans être coupés.

## Séparation avec le bilan de progression

| Livret de travail stagiaire | Bilan de progression référent |
|---|---|
| Contenu pédagogique, exercices et espaces de travail | État des étapes et objectifs |
| Réponses que le stagiaire a lui-même enregistrées | Autoévaluations et validations QCM |
| Checklist, sous-étapes et prochaine action | Scores et dates utiles aux validations |
| Sert à relire et poursuivre son travail | Sert à suivre les compétences acquises |

Le livret ne présente pas les tentatives QCM, leurs scores, les bonnes réponses ou les corrections. Le détail des demandes d’aide et leurs précisions ne sont pas inclus. Les références aux PDF restent des titres ; les fichiers restent téléchargeables séparément dans l’application.

## Accès et confidentialité

- En V1, le stagiaire télécharge uniquement le livret de ses propres progressions.
- Le téléchargement exige une session active et vérifie l’appartenance de la progression au stagiaire connecté.
- Le fichier est généré à la demande en mémoire. Aucun nouveau fichier personnel n’est conservé sur le serveur.
- Les règles d’accès s’appliquent aux parcours actifs et à l’historique du stagiaire.

## Critères d’acceptation proposés

- Le stagiaire peut choisir une progression précise, même s’il en suit plusieurs.
- Le DOCX et le PDF contiennent la même version et les mêmes sections.
- Les contenus de l’étape, objectifs, exercices, checklists et titres de ressources correspondent à la version choisie.
- Les réponses, cases réalisées, autoévaluations et prochaine action correspondent uniquement à cette progression.
- Les zones non renseignées restent utilisables pour écrire après impression.
- Aucune réponse QCM, correction, demande d’aide ni donnée d’un autre parcours ou stagiaire n’apparaît.
- Les comptes superviseur, administrateur et stagiaire sont couverts par des contrôles d’accès explicites ; aucun utilisateur ne peut exporter le livret d’un autre stagiaire par modification d’URL.
- Les documents restent lisibles sur plusieurs pages, avec accents, contenus longs et absence de débordement.

## Points à confirmer avant l’implémentation

Ce sont les choix proposés pour garder une première version simple :

1. Inclure les réponses personnelles, autoévaluations et prochaines actions telles qu’elles sont enregistrées au moment du téléchargement.
2. Laisser les résultats de QCM dans le bilan de progression, sans les répéter dans le livret.
3. Laisser les demandes d’aide et leur texte hors du livret, car elles sont destinées au suivi avec le référent.
4. Afficher les ressources pédagogiques par leur titre et laisser leur téléchargement séparé dans MyJobPilot.
5. Utiliser le nom du CFA et une identité MyJobPilot par défaut ; reprendre le logo et les couleurs du CFA lorsque la personnalisation d’identité sera disponible.

## Étapes de réalisation après validation du cadrage

1. Vérifier les champs déjà disponibles dans les modèles et les versions archivées.
2. Ajouter la génération DOCX/PDF au parcours stagiaire, avec les mêmes contenus source pour les deux formats.
3. Ajouter le choix de la progression à exporter et les boutons depuis **Mon parcours**.
4. Couvrir les droits d’accès, les données croisées, les fichiers longs et les deux formats.
5. Mettre à jour le suivi A2 après implémentation et vérification.
