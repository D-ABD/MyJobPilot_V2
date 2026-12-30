"""Contenu pédagogique initial et QCM du pilote CV.

Ces données sont copiées dans un brouillon CFA neuf. Les contenus publiés
restent figés et ne sont jamais modifiés par cette configuration.
"""

OBJECTIFS_CV_INITIAUX = [
    {
        "code": "rassembler-informations",
        "titre": "Rassembler les informations utiles à mon CV",
        "competence": "Je peux sélectionner des informations exactes et utiles à ma recherche, y compris des expériences, projets ou activités hors emploi.",
        "contenu": "Un CV ne se limite pas aux emplois rémunérés. Une formation, un stage, un projet ou une activité peuvent montrer ce que tu as appris ou réalisé. Garde des éléments que tu peux expliquer et relier à une situation réelle.",
        "exemple": "Pour une expérience de bénévolat, précise l’activité réellement réalisée et ce qu’elle t’a appris, si cela est utile au poste visé.",
        "sous_etapes": [
            "Rassembler mes coordonnées, formations et dates.",
            "Recenser mes expériences, stages, projets et activités pertinentes.",
            "Repérer les tâches réellement réalisées et les compétences qu’elles montrent.",
            "Vérifier que les informations retenues sont exactes et que je peux les expliquer.",
        ],
        "questions": [
            {"texte": "Je n’ai pas encore eu d’emploi. Que puis-je présenter si cela est pertinent et exact ?", "choix": ["Rien, un CV ne contient que des emplois rémunérés.", "Ma formation, un stage, un projet ou une activité que j’ai réellement réalisé(e).", "Des missions que je pourrais probablement apprendre."], "bonne_reponse": 2, "explication": "Un CV peut présenter des expériences variées, à condition de rester fidèle à ce qui a été fait."},
            {"texte": "Quelle information aide à comprendre une expérience ?", "choix": ["Le rôle ou la tâche réalisée et les dates correspondantes.", "Une liste de qualités sans exemple.", "Une mission copiée depuis une offre."], "bonne_reponse": 1, "explication": "Le rôle, les tâches et les dates rendent l’expérience compréhensible."},
            {"texte": "Je veux indiquer une compétence. Quel élément la rend plus crédible ?", "choix": ["Un exemple réel où je l’ai mobilisée.", "Le fait qu’elle figure dans une fiche métier.", "Le fait qu’un modèle de CV la recommande."], "bonne_reponse": 1, "explication": "Une compétence doit pouvoir être reliée à une situation réelle."},
            {"texte": "Si une information est incertaine ou que je ne peux pas la justifier, que faire ?", "choix": ["L’ajouter quand même pour remplir le CV.", "La vérifier ou ne pas l’affirmer comme un fait.", "La présenter comme une expérience confirmée."], "bonne_reponse": 2, "explication": "Le CV doit rester honnête et vérifiable."},
        ],
    },
    {
        "code": "decrire-experiences",
        "titre": "Décrire mes expériences et compétences avec précision",
        "competence": "Je peux transformer une formulation vague en description concrète et fidèle.",
        "contenu": "Commence par un verbe d’action. Précise ce que tu as fait et ajoute un outil, un but ou un résultat seulement si cela correspond à ton expérience. MétierScope peut aider à repérer des savoir-faire associés au métier ; la fiche ne prouve pas que tu as réalisé ces missions.",
        "exemple": "Au lieu de « Gestion des dossiers », tu peux écrire : « Mettre à jour le tableau de suivi des dossiers clients dans Excel et signaler les pièces manquantes à l’équipe », si cela correspond à ce que tu as réellement fait.",
        "sous_etapes": [
            "Choisir une tâche réellement réalisée.",
            "Commencer la description par un verbe d’action.",
            "Préciser le contexte ou l’outil utilisé, s’il est pertinent.",
            "Relier une compétence à un exemple que je peux expliquer.",
        ],
        "questions": [
            {"texte": "Quelle formulation est la plus concrète ?", "choix": ["Gestion des dossiers.", "Mettre à jour le tableau de suivi des dossiers clients dans Excel et signaler les pièces manquantes à l’équipe.", "Très bonne gestion des dossiers."], "bonne_reponse": 2, "explication": "La formulation précise l’action, l’outil, l’objet et la suite donnée."},
            {"texte": "À quoi MétierScope peut-il servir pour préparer mon CV ?", "choix": ["À copier toutes les missions comme si je les avais faites.", "À repérer des savoir-faire puis les comparer à mes expériences réelles.", "À remplacer mes expériences par une description de métier."], "bonne_reponse": 2, "explication": "La fiche aide à repérer des mots-clés ; elle ne prouve pas que tu as réalisé une mission."},
            {"texte": "Je ne connais pas le résultat chiffré d’une mission. Que puis-je faire ?", "choix": ["Inventer un chiffre approximatif.", "Décrire précisément l’action réelle sans inventer de résultat.", "Supprimer toute expérience."], "bonne_reponse": 2, "explication": "Une action concrète reste utile même sans chiffre."},
            {"texte": "Une compétence est transférable si…", "choix": ["elle a été utilisée dans une autre activité et peut être utile au poste visé.", "elle est écrite dans l’offre même si je ne l’ai jamais mobilisée.", "elle correspond à une qualité que je souhaite avoir."], "bonne_reponse": 1, "explication": "Une compétence transférable vient d’une expérience réelle et peut servir dans un autre contexte."},
        ],
    },
    {
        "code": "construire-cv-lisible",
        "titre": "Construire un CV clair et cohérent avec ma recherche",
        "competence": "Je peux organiser un CV lisible qui aide le recruteur à comprendre mon profil et ce que je recherche.",
        "contenu": "Le titre indique le métier ou la formation visés et le type de recherche. Une courte présentation résume ton projet. Choisis des compétences utiles et justifiables, puis organise formations et expériences avec des dates faciles à comprendre.",
        "exemple": "Pour une recherche en assistanat de direction, le titre « Assistante de direction en alternance » est plus précis que « CV ».",
        "sous_etapes": [
            "Choisir un titre lié au métier ou à la formation visés.",
            "Présenter brièvement mon projet, mes atouts et ma recherche.",
            "Sélectionner des compétences utiles et illustrées par des expériences.",
            "Organiser les expériences et formations avec leurs dates.",
            "Vérifier que les rubriques et la mise en page sont faciles à parcourir.",
        ],
        "questions": [
            {"texte": "Je cherche une alternance en assistanat de direction. Quel titre est le plus utile ?", "choix": ["CV.", "Assistante de direction en alternance.", "Recherche urgente."], "bonne_reponse": 2, "explication": "Le titre permet de comprendre rapidement le métier visé et le type de recherche."},
            {"texte": "Comment choisir les compétences à afficher ?", "choix": ["En recopiant toute la liste d’une offre.", "En sélectionnant celles qui sont utiles au poste et que je peux illustrer.", "En choisissant seulement les compétences les plus impressionnantes."], "bonne_reponse": 2, "explication": "Les compétences doivent être pertinentes et défendables par des exemples."},
            {"texte": "Quel ordre aide le plus souvent à lire les expériences ?", "choix": ["De la plus récente à la plus ancienne, avec les dates.", "Dans un ordre aléatoire.", "Uniquement selon la durée."], "bonne_reponse": 1, "explication": "L’ordre antéchronologique rend le parcours récent facile à repérer."},
            {"texte": "À quoi sert une accroche courte en haut du CV ?", "choix": ["À répéter toutes les rubriques.", "À résumer mon projet et quelques éléments utiles au poste.", "À garantir que je serai recruté(e)."], "bonne_reponse": 2, "explication": "Elle donne un aperçu rapide du projet et du profil, sans promettre un résultat."},
        ],
    },
    {
        "code": "adapter-exporter-cv",
        "titre": "Adapter, vérifier et enregistrer mon CV",
        "competence": "Je peux préparer une version adaptée à une démarche sans perdre mon CV de base, puis vérifier le fichier transmis.",
        "contenu": "Pour chaque offre ou entreprise, mets en avant les expériences et compétences réelles les plus utiles. Conserve une version modifiable de base. Avant l’envoi, exporte en PDF et ouvre le fichier pour contrôler la mise en page.",
        "exemple": "Tu peux conserver « CV_Prenom_NOM » comme version de base et nommer une copie « CV_Prenom_NOM_Metier.pdf » après l’avoir adaptée et vérifiée.",
        "sous_etapes": [
            "Comparer les missions de l’offre ou le besoin de l’entreprise à mes expériences.",
            "Mettre en avant les éléments pertinents sans inventer ni déformer mon parcours.",
            "Conserver un CV de base et créer une version adaptée si nécessaire.",
            "Relire les coordonnées, les dates, l’orthographe et la lisibilité.",
            "Exporter en PDF, ouvrir le fichier et lui donner un nom clair.",
        ],
        "questions": [
            {"texte": "Pour adapter mon CV à une offre, je dois…", "choix": ["mettre en évidence les expériences et compétences réelles les plus liées aux missions.", "ajouter les compétences demandées même si je ne les possède pas.", "modifier mes dates pour correspondre au profil recherché."], "bonne_reponse": 1, "explication": "Une adaptation sélectionne et met en avant des informations vraies."},
            {"texte": "Pourquoi conserver un CV de base modifiable ?", "choix": ["Pour repartir de zéro à chaque candidature.", "Pour garder une référence et créer des variantes sans perdre l’original.", "Pour envoyer le même fichier sans le relire."], "bonne_reponse": 2, "explication": "Le CV de base facilite les adaptations et préserve le contenu de référence."},
            {"texte": "Après l’export PDF, que vérifier ?", "choix": ["Que le fichier s’ouvre et que la mise en page reste lisible.", "Seulement que le nom de fichier est joli.", "Rien, l’export garantit toujours le rendu."], "bonne_reponse": 1, "explication": "Le contrôle du PDF permet de repérer une mise en page cassée ou un contenu manquant."},
            {"texte": "Quel nom de fichier aide le plus à retrouver le document ?", "choix": ["final_final2.", "CV_Prenom_NOM_Metier.pdf.", "document1."], "bonne_reponse": 2, "explication": "Le nom indique le type de document, la personne et la cible."},
        ],
    },
]
