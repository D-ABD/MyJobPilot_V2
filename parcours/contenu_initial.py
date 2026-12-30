"""Contenu de départ modifiable pour la première version du parcours d’un CFA.

Ces textes sont des propositions génériques rédigées pour MyJobPilot. Ils sont
copiés dans le brouillon initial du centre, puis restent modifiables par son
administrateur autorisé.
"""

CONTENU_INITIAL = {
    "cv": {
        "objectif": (
            "Préparer un CV clair et à jour, adapté au métier recherché, "
            "que tu peux présenter ou envoyer à une entreprise."
        ),
        "actions": [
            "Choisis le métier ou le type de poste que tu veux présenter en premier.",
            "Rassemble tes formations, expériences, projets et activités utiles pour ce poste.",
            "Décris ce que tu as fait avec des verbes d’action et des éléments concrets.",
            "Adapte le titre et les informations mises en avant à l’entreprise ou à l’offre.",
            "Relis le document, vérifie sa présentation et prépare une version PDF à partager.",
        ],
        "questions": [
            "Quel métier ou poste veux-tu cibler avec ce CV ?",
            "Quelles expériences, réalisations ou compétences peuvent montrer que tu es prêt à apprendre ce métier ?",
            "Choisis une expérience et décris une action précise que tu as réalisée. Qu’est-ce que cela a apporté ?",
        ],
        "exemples": [
            "Au lieu de « aide en magasin », préciser par exemple : « mise en rayon, vérification des dates et accueil des clients ».",
            "Au lieu de « stage en atelier », décrire les tâches réellement réalisées, les outils utilisés et les consignes suivies.",
            "Un CV peut mettre en avant un projet de formation ou une activité bénévole lorsqu’ils illustrent une compétence utile au poste.",
        ],
        "checklist": [
            "Le métier ou poste visé apparaît clairement.",
            "Les coordonnées sont exactes et faciles à trouver.",
            "Les expériences et formations sont compréhensibles et datées.",
            "Les compétences annoncées sont illustrées par des faits ou des exemples.",
            "La présentation est lisible et les fautes ont été corrigées.",
            "Le fichier est enregistré dans un format adapté à l’envoi.",
        ],
        "ressources": [
            "À compléter par le CFA : modèle de CV, fiche métier, consignes de présentation et contact du référent.",
        ],
        "sous_etapes": [
            {
                "code": "choisir-poste-vise",
                "titre": "Choisir le poste visé",
                "consigne": "Note le métier ou le poste que tu veux présenter. Si tu hésites entre plusieurs pistes, tu peux préparer une version par objectif.",
            },
            {
                "code": "reunir-experiences",
                "titre": "Rassembler mes expériences et compétences",
                "consigne": "Rassemble les informations utiles, puis choisis les expériences qui montrent le mieux ce que tu sais faire ou apprendre.",
            },
            {
                "code": "rediger-adapter-cv",
                "titre": "Rédiger et adapter mon CV",
                "consigne": "Prépare le contenu, puis ajuste le titre et les éléments mis en avant selon le métier ou l’entreprise ciblée.",
            },
            {
                "code": "relire-partager-cv",
                "titre": "Relire et préparer le partage",
                "consigne": "Vérifie les informations, la lisibilité et le format du fichier. Demande une relecture si cela t’aide.",
            },
        ],
    },
    "pitch": {
        "objectif": (
            "Préparer une présentation courte et naturelle qui explique le métier recherché, "
            "ton parcours et ce que tu peux apporter à une entreprise."
        ),
        "actions": [
            "Repère en quelques mots le besoin de l’entreprise ou les caractéristiques du poste.",
            "Présente ta formation, tes expériences et ce que tu recherches.",
            "Relie une ou deux compétences à une situation concrète.",
            "Propose une suite simple : parler du poste, envoyer ton CV ou convenir d’un échange.",
            "Entraîne-toi à voix haute, puis ajuste la durée et les mots qui ne te ressemblent pas.",
        ],
        "questions": [
            "À qui vas-tu présenter ton pitch et qu’aimerais-tu obtenir à la fin de l’échange ?",
            "Quelle expérience ou compétence veux-tu citer pour illustrer ta motivation ?",
            "Comment peux-tu conclure en proposant une prochaine étape claire ?",
        ],
        "exemples": [
            "Trame possible : « Vous recherchez… / Je prépare… et j’ai déjà… / Nous pourrions échanger sur… »",
            "Garde une version courte pour une première prise de contact et ajoute des détails seulement si la personne souhaite en savoir plus.",
            "Tu peux noter quelques repères, puis parler avec tes propres mots plutôt que réciter un texte.",
        ],
        "checklist": [
            "Ma présentation correspond à l’entreprise ou au poste.",
            "Je dis clairement ce que je recherche.",
            "Je cite un exemple réel de compétence ou d’expérience.",
            "Mon pitch reste compréhensible et tient dans le temps prévu par le CFA.",
            "Je termine par une proposition de suite ou une question.",
        ],
        "ressources": [
            "À compléter par le CFA : exemples de pitch par métier, grille d’entraînement et modalités de simulation.",
        ],
        "sous_etapes": [
            {
                "code": "identifier-interlocuteur",
                "titre": "Identifier mon interlocuteur et mon objectif",
                "consigne": "Choisis une entreprise ou une situation de contact et précise ce que tu souhaites obtenir.",
            },
            {
                "code": "choisir-messages-cles",
                "titre": "Choisir mes messages clés",
                "consigne": "Prépare quelques idées sur le besoin de l’entreprise, ton profil et la suite que tu proposes.",
            },
            {
                "code": "rediger-pitch",
                "titre": "Construire mon pitch",
                "consigne": "Rédige un premier brouillon avec tes propres mots. Tu peux demander un retour au CFA.",
            },
            {
                "code": "entrainer-pitch",
                "titre": "M’entraîner et ajuster",
                "consigne": "Présente ton pitch à voix haute ou en simulation. Repère ce qui est clair et ce que tu veux améliorer.",
            },
        ],
    },
    "entretien": {
        "objectif": (
            "Te préparer à présenter ton parcours, répondre aux questions et échanger "
            "avec l’entreprise avant, pendant et après un entretien."
        ),
        "actions": [
            "Renseigne-toi sur l’entreprise, le poste et les missions proposées.",
            "Prépare les informations utiles : CV, formation, disponibilité et trajet.",
            "Choisis des expériences qui pourront illustrer tes compétences et ta façon d’agir.",
            "Prépare quelques questions à poser sur le poste, l’équipe ou la suite du recrutement.",
            "Entraîne-toi à répondre sans apprendre un texte par cœur, puis prépare le message de suivi.",
        ],
        "questions": [
            "Qu’as-tu compris du poste et qu’aimerais-tu vérifier pendant l’entretien ?",
            "Raconte une situation où tu as appris quelque chose, résolu un problème ou travaillé avec d’autres personnes.",
            "Quelle question pourrais-tu poser à l’entreprise à la fin de l’échange ?",
            "Que feras-tu après l’entretien et à quelle date souhaites-tu reprendre contact si nécessaire ?",
        ],
        "exemples": [
            "Pour illustrer une compétence, décris brièvement la situation, ce que tu as fait et le résultat ou l’apprentissage.",
            "Si une question te surprend, tu peux demander qu’elle soit reformulée ou prendre un court moment pour organiser ta réponse.",
            "Un refus ou une hésitation peut être accueilli par une question respectueuse pour comprendre le besoin et convenir de la suite.",
        ],
        "checklist": [
            "Je connais l’adresse ou le lien de l’entretien, l’horaire et le nom de mon interlocuteur.",
            "Je sais expliquer pourquoi ce poste m’intéresse.",
            "J’ai préparé des exemples vrais issus de mes expériences.",
            "J’ai au moins une question à poser.",
            "Je sais comment remercier l’interlocuteur et noter la suite convenue.",
        ],
        "ressources": [
            "À compléter par le CFA : fiche de préparation, questions de simulation, conseils pratiques et contact du référent.",
        ],
        "sous_etapes": [
            {
                "code": "comprendre-poste",
                "titre": "Comprendre l’entreprise et le poste",
                "consigne": "Note les missions, les compétences demandées et les points que tu veux vérifier.",
            },
            {
                "code": "preparer-exemples",
                "titre": "Préparer mes exemples",
                "consigne": "Choisis des situations vécues qui montrent tes compétences, ta motivation ou ta capacité à apprendre.",
            },
            {
                "code": "simuler-entretien",
                "titre": "M’entraîner à l’entretien",
                "consigne": "Répète l’échange avec une personne ou seul. Entraîne-toi aussi à poser tes questions et à demander une précision.",
            },
            {
                "code": "preparer-suite-entretien",
                "titre": "Préparer la suite de l’entretien",
                "consigne": "Prévois comment remercier l’entreprise, noter la réponse et effectuer une relance si elle a été convenue.",
            },
        ],
    },
    "demarches": {
        "objectif": (
            "Organiser des démarches auprès de plusieurs entreprises, suivre les réponses "
            "et savoir quelle action entreprendre ensuite."
        ),
        "actions": [
            "Repère plusieurs entreprises qui pourraient correspondre au métier ou à la formation recherchés.",
            "Pour chaque démarche, précise le métier ciblé et choisis un canal de contact adapté : courriel, téléphone, candidature ou visite.",
            "Prépare un message personnalisé et les documents utiles avant de contacter l’entreprise.",
            "Note la date, le contact, la réponse et la prochaine action dans ton outil de suivi.",
            "Après chaque réponse, décide si tu dois remercier, compléter ta candidature, relancer ou explorer une autre piste.",
        ],
        "questions": [
            "Quelles entreprises veux-tu contacter et pour quel métier ou poste dans chacune ?",
            "Quel canal de contact semble le plus adapté et pourquoi ?",
            "Si tu n’as pas de réponse, quelle relance serait utile et quand pourrais-tu la faire ?",
            "Quelle est la prochaine action concrète pour chacune de tes démarches en cours ?",
        ],
        "exemples": [
            "Une même entreprise peut être contactée pour des postes différents : garde une trace claire du métier visé pour chaque démarche.",
            "Un message de candidature personnalisé explique pourquoi tu contactes cette entreprise, ce que tu recherches et comment elle peut te répondre.",
            "Après un appel, note le nom de l’interlocuteur, les informations données et la suite convenue.",
        ],
        "checklist": [
            "Le métier ou poste visé est identifié pour cette démarche.",
            "Le message est adapté à l’entreprise et relu avant envoi.",
            "Les documents demandés sont joints et portent des noms de fichiers compréhensibles.",
            "La date et le canal du contact sont notés.",
            "La réponse, la relance éventuelle et la prochaine action sont suivies.",
        ],
        "ressources": [
            "À compléter par le CFA : répertoire d’entreprises, consignes de candidature, contacts et règles de relance.",
        ],
        "sous_etapes": [
            {
                "code": "reperer-entreprises",
                "titre": "Repérer plusieurs entreprises",
                "consigne": "Note plusieurs pistes et le ou les métiers que tu pourrais rechercher auprès de chacune.",
            },
            {
                "code": "preparer-contact",
                "titre": "Préparer une prise de contact",
                "consigne": "Choisis un canal, adapte ton message et prépare les documents utiles pour cette entreprise et ce métier.",
            },
            {
                "code": "noter-demarche",
                "titre": "Noter ma démarche et la réponse",
                "consigne": "Enregistre quand et comment tu as contacté l’entreprise, la réponse reçue et les éléments à retenir.",
            },
            {
                "code": "choisir-prochaine-action",
                "titre": "Choisir la prochaine action",
                "consigne": "Décide s’il faut relancer, répondre, préparer un entretien ou poursuivre une autre piste. Tu peux suivre plusieurs démarches en parallèle.",
            },
        ],
    },
}
