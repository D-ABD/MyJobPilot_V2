# Consultation et export du bilan de parcours par le référent

**État au 01/01/2027** — Consultation référent livrée par la PR #44 et export DOCX/PDF par la PR #46, tous deux fusionnés sur `main` avec CI verte. Aucun déploiement VPS.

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

## Télécharger un bilan

## Accès dans l’interface

Pour un administrateur général : ouvrir **Stagiaires** dans le menu ou les raccourcis du tableau de bord, choisir **Voir** sur le stagiaire, puis utiliser le bouton **Progression et bilans des parcours**. Ce bouton ouvre la fiche de suivi qui présente les progressions et leurs téléchargements DOCX/PDF. Pour un superviseur, ouvrir **Mes élèves** depuis le menu ou les raccourcis de son tableau de bord, puis le détail du stagiaire.


Sur la fiche stagiaire, ouvrir « Progression et compétences du parcours », déplier la progression voulue et choisir « Télécharger le bilan (DOCX) » ou « Télécharger le bilan (PDF) ». Une progression terminée ou remplacée reste exportable tant qu’elle figure dans l’historique.

Chaque fichier reprend uniquement la version sélectionnée. Il indique le nom du stagiaire (à défaut, son identifiant de connexion), la date d’édition, le parcours, la version, le statut, les dates de début et de fin si disponible, le total des compétences validées, les étapes et leur état. Pour chaque objectif, il distingue la compétence visée, l’autoévaluation et le résultat QCM selon les règles de la fiche.

Les réponses libres, demandes d’aide, prochaines actions, réponses et corrections des QCM sont exclues. Le livret personnalisé à emporter par le stagiaire reste à développer séparément.

## Accès et confidentialité

L’administrateur général et le superviseur habilité sur la fiche peuvent télécharger le bilan. Le serveur vérifie le rôle, le périmètre et l’appartenance de la progression à l’élève demandé à chaque téléchargement. Un stagiaire connecté ne peut pas utiliser cette route staff.

Le serveur génère le fichier en mémoire, sans créer de document dans le compte du stagiaire. La réponse HTTP interdit la mise en cache. Le fichier téléchargé contient des données personnelles et doit être conservé dans un espace à accès restreint.

## Vérifications locales

Le 01/01/2027, les trois tests ciblés ont réussi avec la configuration habituelle. Ils relisent les DOCX et PDF des progressions actives et terminées, vérifient l’isolation des versions, les droits d’accès, la confidentialité et la distinction entre autoévaluation et validation QCM. Les contrôles Django, Ruff et `pip check` ont réussi.

La suite complète a réussi avec 693 tests. Pour cette exécution uniquement, Django a utilisé `MD5PasswordHasher` pour accélérer la création des comptes fictifs. La configuration du projet reste inchangée. La CI de l’export est verte depuis la fusion de la PR #46. La revue visuelle avec le CFA pilote reste à faire.

## Vérification fonctionnelle avec le CFA pilote

- Ouvrir la fiche d’un stagiaire sans progression : afficher l’état vide.
- Ouvrir une fiche avec plusieurs progressions : vérifier qu’elles sont distinctes et que les parcours terminés/abandonnés restent dans l’historique.
- Vérifier un objectif validé puis une tentative ultérieure sous le seuil : la compétence reste affichée validée.
- Vérifier qu’une autoévaluation n’est jamais présentée comme une validation QCM.
- Vérifier que la demande d’aide n’est visible qu’aux personnes autorisées à consulter cette fiche.
- Télécharger les deux formats pour une ancienne version puis pour la version courante. Vérifier la séparation des résultats et l’absence de texte d’aide dans les fichiers.
- Ouvrir un bilan long dans un traitement de texte et un lecteur PDF. Vérifier les accents, les retours à la ligne et les sauts de page.
