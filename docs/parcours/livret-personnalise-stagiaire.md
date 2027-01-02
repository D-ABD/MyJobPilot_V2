# Livret-bilan du parcours — document remis au stagiaire

**Décision au 02/01/2027 :** le bilan de parcours et le livret sont un seul document. Le livret-bilan reflète l’état réel d’une progression au moment de sa génération : en cours, terminée ou abandonnée. Il ne faut pas attendre que le stagiaire termine toutes les étapes pour lui fournir une trace utile de ses acquis et de la suite.

**État du développement :** le premier livret final avec sélection de rubriques et pièces jointes est fusionné dans `main`. La branche `feat/livret-bilan-tous-statuts` aligne les exports staff et stagiaire sur un livret-bilan unique, disponible pour tous les états de progression. CI et relecture restent à faire ; aucun déploiement VPS.

## Finalité et principe

Le livret-bilan est le document que le stagiaire peut emporter à la fin de son accompagnement, ou lorsqu’il interrompt un parcours. Il valorise ce qui a réellement été travaillé et validé, indique honnêtement ce qui reste à faire et rassemble des outils réutilisables.

La fiche staff conserve les informations détaillées de suivi et les demandes d’aide. Les exports DOCX/PDF du « bilan » et du « livret » ne doivent plus produire deux documents différents : ils génèrent le même livret-bilan, selon la composition choisie pour cette progression.

Le document est un instantané généré à la demande. Les modifications ultérieures du parcours ou de la progression ne changent pas un fichier déjà téléchargé.

## Disponible pour tous les états

Le staff et le stagiaire peuvent obtenir le livret-bilan d’une progression en cours, terminée ou abandonnée. Le statut et la date de mise à jour figurent sur la page de garde. Quand le parcours est terminé, le document indique aussi sa date de fin.

Une progression abandonnée garde son historique et ses validations. Un livret de parcours en cours montre les acquis à ce jour sans présenter le document comme une attestation de fin.

## Contenu

Le staff choisit les rubriques pour chaque progression, dans le périmètre auquel il est autorisé :

- page de garde et synthèse ;
- tableau des objectifs/compétences, avec autoévaluation et validation QCM séparées ;
- productions et outils enregistrés par le stagiaire ;
- conseils, points de vigilance, check-lists et prochaines actions ;
- supports pédagogiques du CFA marqués pour le livret.

Le tableau ne valide une compétence que si une tentative de QCM a atteint le seuil prévu de 70 %. L’autoévaluation exprime le ressenti du stagiaire et ne remplace jamais cette validation. Les validations acquises restent conservées après une tentative ultérieure moins réussie.

Le livret n’invente ni résultat, ni compétence, ni appréciation. Les réponses aux QCM, leurs corrections et les détails des demandes d’aide ne sont pas inclus. Les productions personnelles apparaissent seulement si la rubrique correspondante est choisie.

## Documents du stagiaire et formats

Le staff peut choisir des documents déjà enregistrés pour le stagiaire concerné. Aucun document n’est joint automatiquement.

- Les fichiers PDF et images sélectionnés sont intégrés aux versions PDF et DOCX du livret.
- Les documents bureautiques sélectionnés sont fournis dans leur format original dans le ZIP, avec les exports PDF et DOCX du livret.
- Le livret liste les documents joints afin que le stagiaire puisse les repérer.
- Les PDF pédagogiques du CFA ne sont inclus que s’ils ont été marqués comme destinés au livret.

Le DOCX est modifiable. Le PDF est prêt à lire ou imprimer. Les exports sont générés en mémoire et ne sont pas conservés comme fichiers sur le serveur.

## Adaptation et accès

La composition est enregistrée par progression : deux stagiaires suivant le même parcours peuvent recevoir des livrets différents. Le staff autorisé peut préparer, modifier, télécharger ou imprimer le livret pour une progression en cours, terminée ou abandonnée.

Le stagiaire ne peut télécharger que les livrets de ses propres progressions. Les documents joints sont filtrés sur son compte. Les droits staff restent contrôlés selon le rôle et le périmètre CFA.

## Vérification fonctionnelle à faire

- Générer DOCX, PDF et ZIP pour une progression en cours, une progression terminée et une progression abandonnée.
- Vérifier que la couverture indique le bon état et la bonne date.
- Choisir différentes rubriques et vérifier que le fichier reflète la sélection.
- Joindre un PDF, une image et un document bureautique : PDF/image apparaissent dans le livret et le document bureautique est présent dans le ZIP.
- Vérifier la séparation autoévaluation/validation QCM, le maintien d’un acquis après une nouvelle tentative plus faible, et l’absence de détails de demande d’aide.
- Vérifier les permissions staff entre centres et les téléchargements stagiaire.

