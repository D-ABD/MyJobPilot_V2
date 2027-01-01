# Consultation du bilan de parcours par le référent

**État :** proposition implémentée dans la PR `feat/parcours-bilan-referent`, CI à vérifier avant fusion. Aucun déploiement VPS.

## Périmètre

La fiche stagiaire du staff présente les progressions de parcours déjà enregistrées. C’est une consultation en lecture seule : elle ne modifie ni les réponses du stagiaire, ni ses autoévaluations, ni ses tentatives QCM.

## Informations affichées

Pour chaque progression, active ou historique :

- le nom du parcours, sa version, son statut et le nombre d’objectifs validés sur le total ;
- les étapes et leur état d’avancement ;
- les objectifs et compétences visées ;
- l’autoévaluation actuelle lorsqu’elle a été renseignée ;
- l’état de validation QCM (seuil de 70 %), la date de première validation et le score correspondant ;
- à défaut de validation, le score de la dernière tentative ou l’absence de tentative ;
- les demandes d’aide formulées sur une étape et le texte de précision saisi par le stagiaire.

L’autoévaluation reste distincte de la validation de compétence par QCM. Une tentative ultérieure moins réussie ne retire pas une validation précédemment acquise.

## Accès et limites

La section réutilise la fiche stagiaire existante. Les contrôles d’accès de cette fiche restent applicables : administrateur général selon son rôle, formateur/superviseur uniquement pour les élèves de son périmètre. Aucun endpoint public ou accès direct par identifiant de progression n’est ajouté.

Le bilan consulté sur la fiche n’est pas un export. Les exports séparés du livret personnalisé et du bilan final DOCX/PDF restent au plan A2.

## Vérification fonctionnelle à faire après fusion locale

- Ouvrir la fiche d’un stagiaire sans progression : afficher l’état vide.
- Ouvrir une fiche avec plusieurs progressions : vérifier qu’elles sont distinctes et que les parcours terminés/abandonnés restent dans l’historique.
- Vérifier un objectif validé puis une tentative ultérieure sous le seuil : la compétence reste affichée validée.
- Vérifier qu’une autoévaluation n’est jamais présentée comme une validation QCM.
- Vérifier que la demande d’aide n’est visible qu’aux personnes autorisées à consulter cette fiche.
