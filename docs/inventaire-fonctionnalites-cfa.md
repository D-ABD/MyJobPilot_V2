# A16 — Inventaire des fonctions configurables par CFA

**État au 31/12/2026**  
**Base examinée :** dépôt `main` après fusion des réglages de paramètres (PR #36), le 31/12/2026.  
**Portée :** lecture du code et de la documentation versionnée. Cet inventaire ne vérifie pas la configuration courante du VPS et ne change aucun comportement.

## Règles de classement

- **CFA** : réglage propre à un centre, administré uniquement par un administrateur autorisé de ce centre.
- **Rôle** : accès déterminé par les permissions existantes. Masquer un lien dans la navigation ne suffit pas : toute bascule devra aussi être appliquée côté serveur.
- **Plateforme** : configuration d’exploitation commune, aujourd’hui portée par les variables d’environnement ou les services.
- **Obligatoire** : protection, accès ou traitement nécessaire à l’intégrité de l’application et des données. Pas de bouton de désactivation destiné à un CFA.
- **À étudier** : fonction facultative possible, mais la portée ou les dépendances ne permettent pas une bascule sûre avec le modèle actuel.

## Fonctions métier et pédagogiques

| Fonction | État actuel et portée | Dépendances et effet d’une désactivation | Classement proposé |
|---|---|---|---|
| Parcours stagiaire | Implémenté par centre avec versions brouillon/publiées ; objectifs, sous-étapes, autoévaluations, QCM et supports PDF privés sont rattachés aux versions du centre. | Le suivi et les résultats sont attachés à la version suivie. Une pause doit masquer le parcours aux nouveaux usages sans effacer les versions, réponses, tentatives ni validations existantes. Les accès aux PDF doivent suivre les droits du parcours. | **CFA — premier candidat** |
| Supports PDF du parcours | Contrôle actuel par version et document ; téléchargement réglable par support. Il ne s’agit pas d’un réglage global du parcours. | Désactiver l’accès au parcours coupe aussi la consultation des supports. Ne pas supprimer le fichier ni casser l’accès aux versions déjà suivies. | **Inclus dans le réglage parcours**, avec permission de téléchargement séparée |
| Gamification : badges, points, niveaux | Modèles de badges/niveaux toujours communs ; activation/désactivation réglée par centre dans `ConfigurationGamificationCentre` (PR #35 livrée). L’administrateur général peut gérer tous les centres ; l’administrateur CFA est limité à ses centres affectés actifs. | Pendant la pause, les écrans XP/niveaux/badges sont masqués et aucune attribution ni notification de badge n’est créée. Les démarches continuent, les attributions existantes restent en base. À la prochaine visite de l’élève après réactivation, les compteurs cumulés permettent d’attribuer les badges atteints et d’envoyer les notifications habituelles. | **CFA — livré** |
| Prospections individuelles | Fonction centrale : une prospection relie un élève à une entreprise et porte statut, candidature, relances et historique. Les badges et rapports en dépendent. | La désactiver rendrait inopérants le suivi des candidatures, les relances, certains indicateurs et les badges. Les données appartiennent à chaque élève ; le référentiel d’entreprises est partagé. | **Socle métier commun**, ne pas proposer comme bouton CFA |
| Référentiel d’entreprises | Référentiel partagé global ; une entreprise peut être reliée aux prospections de plusieurs élèves. Les vues permettent recherche, fiche, modification et export. | Ce référentiel n’est pas isolé par centre dans le modèle actuel. Le masquer ne retire pas les entreprises déjà utilisées par les prospections. L’évolution A6 sur les métiers démarchés est distincte. | **Socle commun** ; les droits d’action restent gérés par rôle |
| Offres La Bonne Alternance | Recherche externe dans `core/external_apis.py`, cache d’une heure, clé API facultative ; les offres enregistrées sont propres à l’utilisateur. La page offres est également accessible sans connexion. | Couper l’appel API doit laisser fonctionner les prospections et le référentiel locaux. Mais la page publique et les offres enregistrées impliquent une portée actuellement globale ; les erreurs API sont transformées en absence de résultats. | **Plateforme dans l’état actuel** ; un réglage CFA nécessiterait de définir le comportement de la page publique |
| Tâches et objectifs | Les tâches sont créées/assignées entre utilisateurs et peuvent être liées à une prospection. Les objectifs de prospection/candidature alimentent le travail des élèves et les vues de suivi. | Les masquer ne doit pas supprimer tâches, échéances ou historiques. Leur lien à la prospection et aux vues superviseur doit être maintenu. | **CFA possible**, à décider séparément pour tâches et objectifs ; garder les données |
| Relances manuelles | Relances historisées et liées aux prospections ; compteur et vues élève. | Masquer les écrans ne doit ni supprimer l’historique ni empêcher de consulter le suivi existant. Les rappels par courriel constituent un réglage différent. | **CFA possible**, mais l’historique reste consultable et conservé |
| Emails automatiques de relance | Le traitement `relancer_prospections` lit `RELANCES_AUTO_EMAIL` et `RELANCES_AUTO_JOURS`, donc réglages globaux d’environnement. Il envoie au plus un rappel par prospection tant que le champ de date d’envoi est renseigné. | Un réglage par CFA exige de grouper les candidats par centre et de ne pas faire dépendre la tâche planifiée d’un seul interrupteur global. L’envoi et sa journalisation doivent rester idempotents. | **CFA possible après adaptation** ; garder les emails de compte et RGPD hors de ce réglage |
| Documents stagiaire | Téléversement, téléchargement et suppression contrôlés par les vues ; fichiers privés par utilisateur. Des vues staff donnent accès aux documents dans le périmètre prévu. | Désactiver le module ne doit pas supprimer les fichiers ; il faut décider si la consultation demeure possible. A3 doit d’abord valider l’isolation des téléchargements et vues staff. | **À étudier après A3** |
| Tableaux de bord et exports | Vues distinctes selon rôle : élève, superviseur, administrateur ; exports élèves, prospections, historiques et demandes RGPD. | Les exports peuvent contenir des données personnelles. Une bascule de visibilité ne remplace jamais les permissions ni le filtrage de centre. La confidentialité des exports RGPD est une fonction légale, pas une option de confort. | **Accès par rôle** ; certains tableaux peuvent devenir optionnels, exports RGPD restent disponibles selon droits |
| Notifications dans l’application | Notifications par utilisateur, y compris les événements de badge ; compteur affiché dans la navigation. | Cacher toutes les notifications pourrait rendre invisibles des informations importantes. Les notifications de gamification doivent pouvoir s’arrêter avec la gamification ; les avis de sécurité/compte sont séparés. | **Par type d’événement**, pas un seul bouton global de notifications |
| Espace entreprise | Non implémenté dans les routes actuelles ; A15 est encore à cadrer. | Aucun interrupteur ne doit être conçu avant l’existence et le périmètre de la fonction. | **Hors périmètre actuel** |

| Préférences personnelles | Préférences de thème et notifications in-app par utilisateur, commune aux rôles stagiaire, formateur et administrateur (page Paramètres livrée dans la PR #36 et vérifiée en local le 31/12/2026). | Le thème suit le compte ; les notifications déjà reçues restent dans l’historique. Les notifications de compte/sécurité restent obligatoires. Les préférences n’accordent pas de droits. | **Utilisateur — livré** |

## Fonctions d’administration, plateforme et protections

| Fonction | État actuel | Classement proposé |
|---|---|---|
| Comptes, connexion, validation des comptes | Rôles élève, superviseur et administrateur ; certaines actions envoient un email transactionnel. | **Obligatoire** ; pas de bascule CFA |
| Administrateurs CFA et périmètres | `AdministrationCentre` et helpers de centres administrables définissent les centres autorisés ; leur contrôle est côté serveur. | **Obligatoire** ; une fonction CFA ne peut pas étendre ces permissions |
| Demandes et exports RGPD | Parcours utilisateur et traitement admin dédiés ; purges configurées dans Django. | **Obligatoire** selon droits ; ne pas désactiver via les réglages métier |
| Journalisation | `JournalAction` enregistre notamment comptes, permissions, documents, imports/exports et opérations métier ; purge planifiée séparément. | **Obligatoire** ; politique de rétention plateforme, jamais d’effacement par un bouton de fonctionnalité |
| Sauvegardes et rétention | Script système, timers et chemins d’exploitation documentés hors du paramétrage CFA. | **Plateforme / obligatoire** ; aucun contrôle CFA |
| Cache et API externes | `CACHE_URL` sélectionne Redis ou LocMemCache ; `LBA_API_KEY` et les paramètres SMTP sont des variables d’environnement. | **Plateforme** ; pas visibles dans l’administration CFA |
| Courriel transactionnel | SMTP global ; utilisé pour validation/refus de compte et accusés/réponses RGPD, en plus des rappels de prospection. | **Plateforme** pour transport ; messages compte/RGPD obligatoires, rappel de prospection séparé |
| Purges et planifications | Purge RGPD et journal gérées par commandes ; sauvegardes et rétention via systemd côté serveur. | **Plateforme / obligatoire** ; ne pas rattacher aux interrupteurs de modules |
| Import/export d’administration | Import d’élèves/entreprises et exports disponibles sous rôle administrateur global. | **Accès par rôle** ; contrôler les données exportées et le centre avant toute extension aux admins CFA |

## Recommandation de découpage

1. **Premier lot d’interrupteurs : parcours par centre.** Le modèle et les droits sont déjà centrés sur le CFA. Le réglage doit suspendre l’usage courant et préserver les versions, les réponses, les tentatives QCM et les supports existants.
2. **Gamification par CFA :** ne pas réutiliser `Badge.est_actif` ou `Niveau.est_actif` comme interrupteurs. La pause masque les indicateurs et suspend attributions/notifications ; prospections et relances continuent. Les badges déjà obtenus restent conservés et les seuils atteints sont rattrapés à la prochaine visite après réactivation.
3. **Reporter les fonctions transverses** (documents, tâches, objectifs et relances manuelles) après A3, avec tests d’accès et règles de conservation.
4. **Laisser LBA, SMTP, cache, sauvegardes, purges, sécurité et permissions à la plateforme.** Les choix de disponibilité d’un service externe sont distincts des préférences pédagogiques d’un CFA.
5. Centraliser les options dans une page Paramètres en séparant plateforme, CFA et préférences personnelles ; un formateur/stagiaire ne modifie que son propre profil/préférences, jamais les accès ou réglages du centre sans autorisation. Pour chaque future bascule, préciser ses effets, données conservées, journalisation et réactivation.

## Limites de l’inventaire

Le code indique les fonctionnalités et leurs dépendances applicatives, mais ne permet pas de confirmer le contenu réel des crontabs ou unités systemd du VPS. Les fréquences d’exploitation sont décrites dans [Planifications](vps/SCHEDULES.md) à partir des relevés communiqués précédemment. Aucun secret ni contenu de fichier d’environnement n’a été consulté.

## Conclusion

Le réglage le plus cohérent et le moins risqué à concevoir en premier est **activer/désactiver le parcours pour un centre**, en conservant intégralement les données. Le bouton « gamification » est aussi souhaitable, mais nécessite d’abord une séparation technique par centre ; les fonctions de protection et d’exploitation ne sont pas des options CFA.


## Avancement après l’inventaire

- Les PR #32 et #35 ont livré la suspension/réactivation du parcours et de la gamification par centre, avec permissions serveur et conservation des données.
- La PR #36 a livré la page Paramètres, les préférences personnelles et l’accès aux réglages de chaque centre. L’utilisateur a confirmé le contrôle local après migration ; le VPS n’a pas été modifié.
- La PR #44 a ajouté le [bilan de parcours sur la fiche stagiaire](parcours/consultation-bilan-referent.md). La branche locale `feat/parcours-bilan-export-reprise` ajoute les téléchargements DOCX et PDF par progression, avec les mêmes droits que la fiche. Le réglage de téléchargement des supports pédagogiques concerne uniquement ces supports.
- La suite A16 porte sur les options encore à cadrer : identité CFA, réglages propres aux formateurs et éventuels paramètres pédagogiques de centre.


## Périmètre d’administration des réglages

Le code d’autorisation partagé confirme que le rôle global `admin` et le superutilisateur peuvent gérer tous les centres. Les administrateurs CFA de rôle superviseur restent limités aux centres qui leur sont affectés avec une autorisation active. Le réglage du parcours livré par la PR #32 appelle déjà ce contrôle serveur. Les prochains réglages A16 doivent conserver cette même règle et rester enregistrés séparément pour chaque centre.
