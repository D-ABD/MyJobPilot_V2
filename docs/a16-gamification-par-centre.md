# A16 — Cadrage du réglage gamification par CFA

**État :** analyse du code réalisée ; comportement proposé, à intégrer après validation du test manuel du réglage parcours.  
**Portée :** badges, points, XP, niveaux et notifications associées. Aucune modification de code décrite ici.

## Qui pourra gérer le réglage ?

- L’administrateur général (rôle `admin` ou superutilisateur) pourra gérer la configuration de tous les CFA.
- L’administrateur CFA pourra gérer uniquement les centres qui lui sont affectés et dont l’affectation est active.
- La règle doit réutiliser les contrôles serveur `centres_administrables` et `peut_administrer_centre`, pas une autorisation basée uniquement sur un lien ou un bouton visible.
- L’état restera enregistré centre par centre. Le réglage d’un CFA ne doit pas modifier l’affichage ou les calculs des autres.

## Ce que le code fait actuellement

| Élément | Emplacement | Comportement constaté |
|---|---|---|
| Compteurs d’activité | `core/gamification.py` | `compter_progression` lit les prospections et relances ; `calculer_xp` et `calculer_progression_utilisateur` dérivent les XP à la lecture. Les XP ne sont pas un solde indépendant stocké en base. |
| Attribution des badges | `verifier_et_attribuer_badges` | Compare les compteurs d’activité aux définitions de badges actifs, crée des lignes `BadgeObtenu` de façon idempotente et déclenche une notification lorsqu’un nouveau badge est attribué. |
| Résultats acquis | `core.models.BadgeObtenu` | L’attribution est conservée en base par utilisateur et badge ; elle n’a pas de champ centre propre. Le centre vient du compte utilisateur. |
| Points affichés | `resume_badges`, `comptes.Utilisateur.points_total` et `annoter_points_total` | Les points sont calculés à partir des badges obtenus et de leur valeur. |
| Niveaux | `calculer_niveau`, modèle `Niveau` | Les définitions et `Niveau.est_actif` sont globales. Changer ce champ retire un niveau du calcul pour toute la plateforme. |
| Pages et fiches | `core/views.py`, `entreprises/views.py`, `staff/views.py`, `admin_dashboard/eleves_services.py` et leurs templates | Les badges et/ou la progression apparaissent sur la page badges, le tableau de bord élève, des fiches de suivi et des pages d’administration. Les vérifications d’attribution sont appelées depuis plusieurs actions et pages. |

## Comportement recommandé pour le premier réglage

Le bouton doit **masquer et suspendre la gamification pour un centre**, sans toucher à la prospection ni aux résultats enregistrés.

| État | Affichage et traitements | Données |
|---|---|---|
| Actif | Les badges, points, XP et niveaux s’affichent comme aujourd’hui ; les attributions et notifications fonctionnent. | Toutes les données existantes sont conservées. |
| Suspendu | Les élèves du centre ne voient plus les badges, XP, points ou niveaux ; les fiches de suivi du centre n’affichent pas ces éléments. `verifier_et_attribuer_badges` n’attribue rien et n’émet pas de notification pour ce centre. Les routes de badge doivent aussi être bloquées côté serveur. | Les badges déjà obtenus et les prospections/relances restent en base. Aucune suppression, remise à zéro ou modification d’un autre centre. |
| Réactivé | Les surfaces de gamification redeviennent visibles. | Les XP, actuellement calculés à partir de l’activité conservée, incluent aussi les démarches faites pendant la pause. Au prochain contrôle, les seuils déjà atteints peuvent entraîner l’attribution de badges et leurs notifications. |

### Point de décision à garder visible

Aujourd’hui, une nouvelle prospection ou relance continue d’alimenter les compteurs de XP même si la gamification est masquée : l’application ne stocke pas un solde d’XP figé, elle le recalcule à partir des démarches. La proposition conserve ce comportement. Une désactivation qui « gèle » réellement l’acquisition des XP demanderait une autre règle métier et un stockage temporel dédié.

À la réactivation, les seuils de badges déjà atteints pendant la pause seront donc rattrapés par le mécanisme existant. Cela peut produire plusieurs notifications. Le réglage d’administration doit l’indiquer. Si le CFA veut éviter les notifications de rattrapage, cette règle devra être décidée et développée séparément avant le lot.

## Dépendances à protéger

- Les prospections, candidatures, tâches et relances restent pleinement utilisables, quel que soit l’état de la gamification.
- Les compteurs d’activité servent à la fois aux XP et à d’autres vues ou opérations. Ne pas désactiver ou modifier ces compteurs.
- Les définitions globales de `Badge` et `Niveau` ne doivent pas être activées/désactivées pour représenter l’état d’un seul CFA.
- Les notifs de badge s’arrêtent pour un CFA suspendu ; les notifications de compte, de sécurité, de RGPD et les autres types restent indépendantes.
- Une fiche staff ou admin sur un élève doit respecter l’état du centre de cet élève, même si la personne qui consulte est autorisée globalement.

## Découpage d’implémentation proposé

1. Ajouter un réglage `gamification` par centre, sans réutiliser les champs globaux `Badge.est_actif` ou `Niveau.est_actif`.
2. Relier le panneau de gestion des fonctions CFA à l’administration générale et à l’administration d’un centre ; le rôle global voit tous les centres, le rôle CFA uniquement ses affectations.
3. Faire respecter le réglage dans les fonctions centrales de calcul, d’attribution et d’affichage, ainsi que dans les vues et routes badges.
4. Informer l’administrateur des effets sur les élèves et des notifications de rattrapage à la réactivation.
5. Ajouter des tests d’isolation : deux centres, toutes les surfaces élève/staff/admin, historique intact, absence d’attribution/notification pendant la pause et rattrapage après réactivation.
6. Ne pas déployer sur le VPS avant revue et validation du travail complet.

## Décisions prises le 31/12/2026

- Le réglage masque la gamification pendant la pause, mais les prospections et relances continuent. Les XP restent calculés depuis ces activités, conformément au fonctionnement actuel.
- Les badges dont le seuil est atteint pendant la pause sont conservés comme acquis et rattrapés à la réactivation.
- Le comportement actuel de notification est conservé : l’attribution d’un badge rattrapé déclenche sa notification quand elle est effectuée après réactivation.
- Les futurs réglages seront organisés dans une administration qui reste accessible au rôle global `admin` pour tous les centres et aux administrateurs CFA pour leurs seuls centres affectés.
