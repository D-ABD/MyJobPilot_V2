"""Contenu pédagogique initial et QCM pour le pitch, l’entretien et les démarches.

Ces données servent à compléter les objectifs absents lors de la création d’un
nouveau brouillon. Une version publiée et ses résultats ne sont jamais modifiés
par cette configuration.
"""

OBJECTIFS_AUTRES_ETAPES_INITIAUX = {
    "pitch": [
        {
            "code": "pitch-choisir-situation",
            "titre": "Comprendre à qui je m’adresse et ce que je recherche",
            "competence": "Je peux nommer mon interlocuteur, le métier ou le poste visé et le but de ma prise de contact.",
            "contenu": "Un pitch sert à ouvrir un échange, pas à raconter toute ta vie. Avant de le préparer, repère la situation : appel, visite, forum, entretien ou échange avec un contact. Clarifie ce que tu recherches (stage, alternance, découverte d’un métier) et ce que tu aimerais obtenir à la fin : un renseignement, le bon interlocuteur ou un rendez-vous. Tu peux viser plusieurs métiers ; prépare alors une version adaptée à chaque contexte.",
            "exemple": "Pour appeler une entreprise qui recrute en maintenance, mon but peut être de présenter ma formation et de demander à qui adresser ma candidature en alternance.",
            "sous_etapes": [
                "Nommer l’entreprise ou le type d’interlocuteur.",
                "Préciser le métier, le poste ou la formation qui m’intéresse.",
                "Dire si je cherche un stage, une alternance ou un échange d’information.",
                "Choisir une suite réaliste que je peux proposer à la fin de l’échange.",
            ],
            "questions": [
                {"texte": "Avant de préparer mon pitch, quelle information dois-je clarifier en premier ?", "choix": ["Le but de l’échange et la personne à qui je m’adresse.", "Un texte complet à réciter mot pour mot.", "Une liste de toutes mes qualités."], "bonne_reponse": 1, "explication": "Le contexte, l’interlocuteur et le but aident à choisir les informations utiles."},
                {"texte": "Je cherche une alternance et j’appelle une entreprise. Quel objectif est le plus clair ?", "choix": ["Obtenir immédiatement une promesse d’embauche.", "Présenter brièvement ma recherche et demander le bon interlocuteur pour la candidature.", "Raconter tout mon parcours avant de poser une question."], "bonne_reponse": 2, "explication": "Une première prise de contact vise une prochaine étape réaliste, pas une embauche garantie."},
                {"texte": "Si je cible deux métiers différents, comment préparer mon pitch ?", "choix": ["Garder exactement les mêmes exemples et le même objectif dans les deux cas.", "Préparer des versions adaptées aux besoins et missions de chaque métier.", "Ne parler d’aucun métier pour rester général."], "bonne_reponse": 2, "explication": "Adapter le pitch rend la recherche compréhensible sans inventer d’expérience."},
                {"texte": "À la fin d’un premier échange, quelle suite puis-je proposer ?", "choix": ["Une action précise, comme envoyer mon CV ou convenir d’un autre échange.", "La signature immédiate d’un contrat.", "Aucune suite, même si l’interlocuteur me le demande."], "bonne_reponse": 1, "explication": "Une prochaine action simple permet de poursuivre la démarche."},
            ],
        },
        {
            "code": "pitch-structurer-message",
            "titre": "Organiser les idées essentielles de mon pitch",
            "competence": "Je peux présenter mon projet, un élément concret de mon parcours et une demande claire dans un ordre compréhensible.",
            "contenu": "Une trame courte aide à ne rien oublier : 1) qui je suis et quelle formation je prépare ; 2) ce que je recherche ; 3) un exemple réel ou un intérêt lié au poste ; 4) la suite que je propose. Choisis une seule idée forte à illustrer. Une expérience de formation, un projet ou une activité peuvent convenir si tu expliques ce que tu as réellement fait.",
            "exemple": "« Bonjour, je prépare un titre en cuisine et je recherche une alternance pour la prochaine rentrée. Pendant mon stage, j’ai participé à la préparation des postes et au respect des consignes d’hygiène. Est-ce que je peux vous envoyer mon CV ou échanger avec la personne qui recrute ? » À adapter à une expérience réelle.",
            "sous_etapes": [
                "Présenter ma formation ou ma situation en une phrase.",
                "Nommer clairement le stage, l’alternance ou le métier recherché.",
                "Choisir un exemple réel qui montre un intérêt ou une compétence utile.",
                "Formuler une demande ou une proposition de prochaine étape.",
            ],
            "questions": [
                {"texte": "Quelle trame rend généralement un pitch facile à suivre ?", "choix": ["Projet, recherche, exemple concret, prochaine étape.", "Toutes mes expériences, puis mon prénom à la fin.", "Une liste de qualités sans expliquer ma recherche."], "bonne_reponse": 1, "explication": "Cet ordre présente le projet et donne à l’interlocuteur un exemple puis une suite possible."},
                {"texte": "Quel exemple puis-je utiliser pour illustrer une compétence ?", "choix": ["Une tâche que j’ai réellement réalisée en formation, en stage ou dans une activité.", "Une mission inventée parce qu’elle apparaît dans l’offre.", "Une compétence que je n’ai jamais utilisée, présentée comme acquise."], "bonne_reponse": 1, "explication": "Un pitch reste crédible lorsqu’il s’appuie sur des faits que tu peux expliquer."},
                {"texte": "Que vaut-il mieux faire si mon pitch devient trop long ?", "choix": ["Garder toutes les informations au cas où.", "Retenir les idées les plus utiles à l’interlocuteur et proposer d’en dire davantage ensuite.", "Parler plus vite sans supprimer d’information."], "bonne_reponse": 2, "explication": "Un pitch ouvre la conversation ; les détails peuvent venir si l’interlocuteur les demande."},
                {"texte": "Quelle demande finale est la plus facile à comprendre ?", "choix": ["« Vous pouvez m’aider ? » sans préciser comment.", "« À qui puis-je adresser mon CV pour le poste en alternance ? »", "« Je veux une réponse définitive tout de suite. »"], "bonne_reponse": 2, "explication": "Une question concrète permet à l’interlocuteur de proposer une suite adaptée."},
            ],
        },
        {
            "code": "pitch-adapter-langage",
            "titre": "Adapter mon pitch sans réciter un texte",
            "competence": "Je peux choisir des mots et des exemples adaptés à la situation tout en restant fidèle à mon parcours.",
            "contenu": "Le fond reste vrai, mais la longueur et le vocabulaire changent selon le contexte. Pour un appel, prépare une entrée en matière et une question. Lors d’un forum, garde une version courte que tu peux approfondir. Face à un recruteur, relie ton projet aux missions connues. Note quelques mots-repères plutôt qu’un texte à apprendre : cela aide à garder un ton naturel et à écouter la réponse.",
            "exemple": "Repères sur une fiche : « formation — alternance dès septembre — stage en accueil — envoyer CV ». Ils rappellent les idées sans imposer chaque phrase.",
            "sous_etapes": [
                "Choisir les informations utiles au contexte.",
                "Remplacer les termes trop techniques ou vagues par des mots compréhensibles.",
                "Préparer quelques mots-repères plutôt qu’un texte à réciter.",
                "Vérifier que chaque phrase correspond à une expérience ou une recherche réelle.",
            ],
            "questions": [
                {"texte": "Comment adapter mon pitch à un appel téléphonique ?", "choix": ["Dire rapidement qui je cherche à joindre et pourquoi j’appelle.", "Lire tout mon CV sans laisser parler l’interlocuteur.", "Employer un vocabulaire compliqué pour paraître plus expérimenté."], "bonne_reponse": 1, "explication": "À l’appel, une présentation brève et le motif de contact permettent de diriger l’échange."},
                {"texte": "Pourquoi préparer des mots-repères plutôt qu’un discours appris par cœur ?", "choix": ["Pour pouvoir écouter et reformuler selon la réponse reçue.", "Pour ne plus avoir à expliquer ma recherche.", "Pour éviter toute question de l’entreprise."], "bonne_reponse": 1, "explication": "Les repères soutiennent la prise de parole tout en laissant l’échange naturel."},
                {"texte": "Je ne connais pas une mission citée par l’entreprise. Que dois-je dire ?", "choix": ["Que je l’ai déjà maîtrisée.", "Que je souhaite comprendre la mission et que je suis prêt(e) à apprendre si cela correspond à la formation.", "Que l’entreprise se trompe sur son besoin."], "bonne_reponse": 2, "explication": "Il est préférable d’être honnête et de poser une question plutôt que de revendiquer une compétence non acquise."},
                {"texte": "Quel vocabulaire choisir pour un interlocuteur qui ne connaît pas ma formation ?", "choix": ["Des termes compréhensibles, avec une courte explication de la formation.", "Uniquement des sigles sans explication.", "Des mots copiés d’une annonce sans savoir les expliquer."], "bonne_reponse": 1, "explication": "Une explication simple permet à l’interlocuteur de comprendre le projet."},
            ],
        },
        {
            "code": "pitch-entrainer-echange",
            "titre": "M’entraîner et faire vivre l’échange",
            "competence": "Je peux présenter mon pitch à l’oral, écouter une réponse et ajuster la suite de l’échange.",
            "contenu": "Entraîne-toi à voix haute, seul(e), avec un pair ou avec ton référent. L’objectif n’est pas d’avoir une prestation parfaite : vérifie que l’on comprend ton projet et que tu peux répondre à une question. Parle à un rythme confortable, laisse une place à l’interlocuteur et accepte de demander une reformulation. Après l’exercice, choisis un point à garder et un point à ajuster.",
            "exemple": "Simulation : une personne joue le recruteur et demande « Qu’est-ce qui vous intéresse dans ce métier ? ». Réponds avec un motif réel, puis donne un exemple ou pose une question sur les missions.",
            "sous_etapes": [
                "Dire mon pitch à voix haute et chronométrer si le contexte le demande.",
                "Écouter le retour d’une autre personne ou m’enregistrer pour me réécouter.",
                "Repérer une idée claire et un point à améliorer.",
                "M’entraîner à écouter une question, répondre puis proposer une suite.",
            ],
            "questions": [
                {"texte": "Quel est le but principal d’un entraînement au pitch ?", "choix": ["Vérifier que mon projet est compréhensible et m’exercer à l’échange.", "Mémoriser chaque mot pour ne jamais changer de phrase.", "Éviter de laisser l’interlocuteur poser une question."], "bonne_reponse": 1, "explication": "L’entraînement sert à clarifier le message et à gagner en aisance, pas à réciter mécaniquement."},
                {"texte": "Si je ne comprends pas une question pendant un échange, que puis-je faire ?", "choix": ["Répondre au hasard.", "Demander poliment une reformulation.", "Changer de sujet sans prévenir."], "bonne_reponse": 2, "explication": "Demander une précision aide à répondre de façon pertinente."},
                {"texte": "Quel retour est le plus utile après une simulation ?", "choix": ["« C’était nul ».", "Un point précis qui était clair et un point concret à essayer autrement.", "Une note sans explication."], "bonne_reponse": 2, "explication": "Un retour précis donne une piste d’amélioration réalisable."},
                {"texte": "Pendant le pitch, l’interlocuteur pose une question. Quelle attitude convient ?", "choix": ["L’écouter jusqu’au bout, répondre et vérifier si un complément est utile.", "Continuer mon texte sans l’écouter.", "Arrêter l’échange immédiatement."], "bonne_reponse": 1, "explication": "Un pitch est un échange : écouter permet d’adapter sa réponse."},
            ],
        },
    ],
    "entretien": [
        {
            "code": "entretien-comprendre-poste",
            "titre": "Comprendre l’entreprise et préparer les informations pratiques",
            "competence": "Je peux repérer les missions du poste, préparer les informations utiles et organiser mon arrivée à l’entretien.",
            "contenu": "Avant l’entretien, relis l’offre ou les informations reçues et repère les missions, le lieu, l’horaire, le format et le nom de l’interlocuteur. Prépare une copie de ton CV et les informations que l’entreprise a demandées. Vérifie le trajet ou la connexion, prévois une marge raisonnable et contacte ton référent si les dates de formation ou le rythme d’alternance doivent être confirmés. Tu n’as pas à connaître toute l’entreprise : prépare aussi les points que tu veux éclaircir.",
            "exemple": "Sur ma fiche de préparation : « poste : vendeur en alternance ; entretien : mardi 10 h ; adresse vérifiée ; CV prêt ; question : quels horaires pendant la formation ? »",
            "sous_etapes": [
                "Relire l’offre, le message ou les informations sur le poste.",
                "Noter les missions et les informations que je veux vérifier.",
                "Confirmer le lieu, l’horaire, le format et l’interlocuteur.",
                "Préparer les documents demandés et organiser le trajet ou la connexion.",
            ],
            "questions": [
                {"texte": "Que faut-il vérifier avant un entretien ?", "choix": ["Le lieu ou le lien, l’heure, le format et les documents demandés.", "Seulement la tenue, même si je ne connais pas l’heure.", "Les réponses exactes à toutes les questions possibles."], "bonne_reponse": 1, "explication": "Ces informations pratiques évitent un contretemps et permettent de se concentrer sur l’échange."},
                {"texte": "À quoi sert de relire l’offre ou les renseignements sur le poste ?", "choix": ["À repérer les missions et préparer des questions utiles.", "À apprendre toute l’annonce par cœur.", "À inventer une expérience correspondant à chaque mission."], "bonne_reponse": 1, "explication": "Relire les informations aide à comprendre le poste et à préparer un échange honnête."},
                {"texte": "Le rythme de formation demandé n’est pas clair. Que puis-je faire ?", "choix": ["Inventer une réponse.", "Vérifier auprès de mon CFA avant ou après l’entretien et dire que je vais confirmer.", "Ignorer la question."], "bonne_reponse": 2, "explication": "Une information à confirmer doit être vérifiée auprès de la bonne personne."},
                {"texte": "Si l’entretien se déroule en visioconférence, quelle préparation est utile ?", "choix": ["Vérifier le lien, le son, la caméra et l’endroit où je vais me connecter.", "Attendre l’heure sans ouvrir le lien.", "Utiliser un appareil sans tester le micro."], "bonne_reponse": 1, "explication": "Un contrôle simple du matériel limite les problèmes techniques au début de l’échange."},
            ],
        },
        {
            "code": "entretien-presenter-exemples",
            "titre": "Répondre avec des exemples réels",
            "competence": "Je peux répondre à une question en reliant une expérience réelle à une compétence ou à un apprentissage.",
            "contenu": "Pour répondre à une question sur une compétence, raconte brièvement une situation : le contexte, ce que tu as fait et ce qui s’est passé ou ce que tu as appris. Un exemple peut venir d’un stage, d’une formation, d’un emploi, d’un projet ou d’une activité. N’invente pas de résultat. Si tu n’as pas encore rencontré une situation, dis-le puis explique comment tu pourrais apprendre ou demande quelles consignes sont prévues.",
            "exemple": "« Pendant un projet de groupe, nous avions peu de temps. J’ai réparti les tâches avec les autres et vérifié les éléments avant la présentation. J’ai appris à signaler plus tôt quand une information manque. » À reprendre seulement si cela correspond à une situation vécue.",
            "sous_etapes": [
                "Repérer une question qui demande un exemple ou une explication.",
                "Choisir une situation réellement vécue et utile pour la question.",
                "Présenter le contexte, mon action et le résultat ou l’apprentissage.",
                "Dire clairement ce que je ne sais pas encore faire et comment je peux l’apprendre.",
            ],
            "questions": [
                {"texte": "Comment rendre une réponse sur une compétence plus concrète ?", "choix": ["Donner une situation réelle, mon action et ce qui en a résulté ou ce que j’ai appris.", "Répéter que je suis très motivé(e).", "Décrire une situation inventée."], "bonne_reponse": 1, "explication": "Un exemple réel permet à l’interlocuteur de comprendre comment la compétence s’est manifestée."},
                {"texte": "Je n’ai jamais réalisé une mission demandée. Quelle réponse est la plus honnête ?", "choix": ["Prétendre que je l’ai déjà faite.", "Le dire, puis expliquer ce que je connais et comment je pourrais apprendre.", "Répondre que la mission est inutile."], "bonne_reponse": 2, "explication": "Présenter honnêtement son niveau et sa capacité d’apprentissage est plus fiable qu’une expérience inventée."},
                {"texte": "Quel exemple peut être pertinent si je n’ai pas encore eu d’emploi ?", "choix": ["Un projet de formation ou une activité réellement réalisée.", "Une expérience fictive présentée comme un emploi.", "Une compétence copiée depuis un CV trouvé en ligne."], "bonne_reponse": 1, "explication": "Des situations de formation ou d’activité peuvent illustrer des compétences, à condition d’être exactes."},
                {"texte": "Que faire si je ne connais pas un chiffre précis sur le résultat d’une action ?", "choix": ["En inventer un pour rendre la réponse plus forte.", "Décrire l’action et l’apprentissage sans ajouter de chiffre incertain.", "Éviter toute réponse."], "bonne_reponse": 2, "explication": "Il vaut mieux décrire des faits vérifiables que fabriquer une mesure."},
            ],
        },
        {
            "code": "entretien-ecouter-questionner",
            "titre": "Écouter, répondre et poser mes questions",
            "competence": "Je peux écouter une question, demander une précision si nécessaire et poser à mon tour des questions utiles sur le poste.",
            "contenu": "Écoute la question jusqu’au bout avant de répondre. Tu peux prendre quelques secondes pour organiser tes idées ou demander une reformulation. Prépare deux ou trois questions qui t’aident à comprendre les missions, l’équipe, l’accompagnement ou les étapes suivantes. L’entretien est un échange : tu évalues aussi si les conditions correspondent à ta formation et à ta recherche.",
            "exemple": "« Pourriez-vous me préciser les missions confiées au début de l’alternance ? » ou « Comment se déroule l’accompagnement entre le tuteur et le CFA ? »",
            "sous_etapes": [
                "Écouter la question complète avant de commencer ma réponse.",
                "Demander une précision si un mot ou une consigne n’est pas clair.",
                "Préparer des questions liées aux missions, à l’équipe ou au rythme de formation.",
                "Vérifier que j’ai compris les informations et la suite du recrutement.",
            ],
            "questions": [
                {"texte": "Je n’ai pas compris une question. Quelle réaction est adaptée ?", "choix": ["Demander calmement de la reformuler ou de préciser un terme.", "Répondre au hasard pour ne pas montrer que je n’ai pas compris.", "Faire comme si je n’avais rien entendu."], "bonne_reponse": 1, "explication": "Une demande de précision aide à répondre correctement et montre que tu suis l’échange."},
                {"texte": "Quelle question aide à comprendre le travail proposé ?", "choix": ["« Quelles missions seront confiées au début ? »", "« Pouvez-vous m’embaucher sans entretien ? »", "« Est-ce que je peux ne pas connaître les horaires ? »"], "bonne_reponse": 1, "explication": "Une question précise sur les missions clarifie le poste et les attentes."},
                {"texte": "Pourquoi préparer une question sur l’accompagnement en alternance ?", "choix": ["Pour comprendre le rôle du tuteur et le lien avec le CFA.", "Pour éviter de parler des missions.", "Pour demander à l’entreprise de décider de mon diplôme."], "bonne_reponse": 1, "explication": "Le tutorat et le lien CFA-entreprise font partie des éléments utiles à comprendre."},
                {"texte": "À la fin de l’entretien, que puis-je vérifier ?", "choix": ["La suite prévue et le délai de réponse, si l’entreprise peut le préciser.", "La décision définitive, même si le recrutement continue.", "Aucune information, pour partir le plus vite possible."], "bonne_reponse": 1, "explication": "Connaître les prochaines étapes aide à organiser son suivi."},
            ],
        },
        {
            "code": "entretien-conclure-suivre",
            "titre": "Conclure l’entretien et suivre la suite",
            "competence": "Je peux remercier l’interlocuteur, noter les informations importantes et effectuer un suivi adapté à ce qui a été convenu.",
            "contenu": "À la fin, remercie l’interlocuteur et reformule si besoin la prochaine étape et le délai annoncé. Après l’entretien, note les missions discutées, les questions restant ouvertes, la date de réponse prévue et la personne à recontacter. Si une relance est nécessaire, respecte le délai convenu et choisis un message bref et courtois. Une réponse négative peut aussi apporter une information pour la suite de la recherche.",
            "exemple": "« Merci pour cet échange. Si je n’ai pas de nouvelles d’ici vendredi prochain, est-ce que je peux vous recontacter par courriel ? » Note ensuite cette date dans ton suivi.",
            "sous_etapes": [
                "Remercier l’interlocuteur avant de terminer l’échange.",
                "Noter les informations, décisions et délais communiqués.",
                "Créer une prochaine action ou une relance si elle est utile et convenue.",
                "Utiliser les retours pour ajuster mes prochaines démarches.",
            ],
            "questions": [
                {"texte": "Après l’entretien, quelle information est utile à noter ?", "choix": ["La suite convenue, le délai de réponse et les points à retenir.", "Uniquement mon impression générale, sans date ni action.", "Des informations personnelles sans lien avec le recrutement."], "bonne_reponse": 1, "explication": "Ces éléments permettent de suivre la démarche et de respecter ce qui a été convenu."},
                {"texte": "Quand est-il préférable de relancer une entreprise ?", "choix": ["Au délai convenu ou après un temps raisonnable si aucun délai n’a été annoncé.", "Plusieurs fois le même jour.", "Immédiatement après être sorti(e), quelle que soit la situation."], "bonne_reponse": 1, "explication": "Une relance espacée et conforme au délai annoncé reste professionnelle."},
                {"texte": "Quel ton adopter dans un message de suivi ?", "choix": ["Bref, poli et lié à l’entretien ou à la candidature.", "Pressant et accusateur.", "Sans rappeler l’objet de mon message."], "bonne_reponse": 1, "explication": "Un message clair rappelle le contexte et facilite la réponse."},
                {"texte": "Si l’entreprise refuse ma candidature, que puis-je faire ?", "choix": ["Remercier pour la réponse et, si cela convient, demander un conseil ou poursuivre une autre piste.", "Supprimer toutes mes démarches.", "Envoyer immédiatement le même message à répétition."], "bonne_reponse": 1, "explication": "Un refus clôt une piste mais n’empêche pas de poursuivre les autres démarches ni de tirer un enseignement."},
            ],
        },
    ],
    "demarches": [
        {
            "code": "demarches-cibler-pistes",
            "titre": "Choisir des entreprises et métiers à explorer",
            "competence": "Je peux sélectionner plusieurs entreprises et préciser le métier ou le type de missions visé pour chacune.",
            "contenu": "Une recherche peut avancer sur plusieurs pistes à la fois. Compare les missions avec ta formation, tes dates et ta mobilité. Une entreprise peut correspondre à plusieurs métiers : crée une démarche distincte pour chaque métier ciblé afin de garder des messages et un suivi adaptés. Élargir à un métier proche est possible si les missions restent cohérentes avec ton projet et les exigences du CFA.",
            "exemple": "Je peux contacter la même enseigne pour un poste d’employé commercial et pour un poste de préparateur de commandes, mais je note séparément le métier et les missions de chaque candidature.",
            "sous_etapes": [
                "Lister plusieurs entreprises ou sources de pistes.",
                "Associer à chaque piste un métier ou des missions précises.",
                "Comparer les dates, le lieu, la mobilité et le rythme avec ma formation.",
                "Choisir une première entreprise à contacter sans abandonner les autres pistes.",
            ],
            "questions": [
                {"texte": "Que faut-il préciser pour suivre une candidature ?", "choix": ["L’entreprise et le métier ou les missions visés.", "Seulement le nom de l’entreprise.", "Un métier choisi après la réponse, sans lien avec le message envoyé."], "bonne_reponse": 1, "explication": "Le métier ciblé permet d’adapter et de comprendre chaque démarche."},
                {"texte": "Je contacte la même entreprise pour deux métiers. Comment organiser mon suivi ?", "choix": ["Créer une démarche par métier visé.", "Mélanger toutes les réponses dans une seule ligne sans précision.", "Choisir un métier au hasard pour les deux candidatures."], "bonne_reponse": 1, "explication": "Une démarche par métier garde des informations et des suites distinctes."},
                {"texte": "Comment vérifier qu’une piste correspond à ma formation ?", "choix": ["Comparer les missions, les dates, le rythme et les exigences avec mon projet et demander confirmation au CFA si besoin.", "Choisir uniquement l’entreprise la plus proche.", "Supposer que toutes les offres conviennent à toutes les formations."], "bonne_reponse": 1, "explication": "La correspondance dépend des missions et des contraintes de formation, pas seulement du nom de l’entreprise."},
                {"texte": "Si peu d’offres correspondent à mon premier métier, quelle piste puis-je explorer ?", "choix": ["Un métier proche dont les missions restent compatibles avec ma formation, après vérification si besoin.", "N’importe quelle offre, sans regarder les missions.", "Une entreprise qui ne recrute pas, sans chercher d’information."], "bonne_reponse": 1, "explication": "Élargir la recherche peut être pertinent si les missions correspondent au projet."},
            ],
        },
        {
            "code": "demarches-preparer-candidature",
            "titre": "Préparer une candidature adaptée et complète",
            "competence": "Je peux adapter mon message et mes documents à une entreprise et à un métier sans inventer d’information.",
            "contenu": "Avant d’envoyer une candidature, relis les missions et repère le nom du contact ou du service si tu le connais. Dans le message, indique pourquoi tu écris, ce que tu recherches, ce qui relie ton profil au poste et comment te joindre. Joins uniquement les documents demandés et vérifie leur version, leur format et leur nom. Un message personnalisé reste simple et fidèle à ton parcours.",
            "exemple": "Objet : « Candidature en alternance — préparateur de commandes — Prénom Nom ». Le message présente la formation, la période recherchée, un intérêt lié aux missions et la pièce jointe réellement fournie.",
            "sous_etapes": [
                "Relire les missions et relever les attentes utiles.",
                "Choisir une expérience ou une compétence réelle à mettre en avant.",
                "Rédiger un message avec un objet clair, ma recherche et une demande de suite.",
                "Vérifier les pièces jointes, le format, le nom de fichier et les coordonnées.",
            ],
            "questions": [
                {"texte": "Que doit contenir un message de candidature personnalisé ?", "choix": ["Le motif du contact, ma recherche, un lien réel avec le poste et une façon de me joindre.", "Un texte identique envoyé sans vérifier l’entreprise.", "Des compétences inventées pour reprendre toute l’annonce."], "bonne_reponse": 1, "explication": "Le message doit aider l’entreprise à comprendre la démarche et le lien réel avec le poste."},
                {"texte": "Quel objet de courriel est le plus explicite ?", "choix": ["« Bonjour ».", "« Candidature en alternance — métier visé — Prénom Nom ».", "« Important !!! »."], "bonne_reponse": 2, "explication": "Un objet précis aide le destinataire à identifier rapidement la candidature."},
                {"texte": "Avant d’envoyer une pièce jointe, que dois-je vérifier ?", "choix": ["Qu’il s’agit de la bonne version, qu’elle s’ouvre et que son nom est compréhensible.", "Qu’elle porte n’importe quel nom.", "Qu’elle contient plus d’informations que demandé."], "bonne_reponse": 1, "explication": "Une vérification évite d’envoyer le mauvais fichier ou un document difficile à ouvrir."},
                {"texte": "Une offre demande une compétence que je ne possède pas encore. Comment adapter ma candidature ?", "choix": ["La présenter comme acquise.", "Mettre en avant une compétence réelle liée et expliquer que je souhaite apprendre.", "Copier la phrase de l’offre dans mon CV."], "bonne_reponse": 2, "explication": "La candidature peut montrer une capacité d’apprentissage sans transformer une compétence à acquérir en expérience acquise."},
            ],
        },
        {
            "code": "demarches-contacter-entreprise",
            "titre": "Contacter l’entreprise avec un canal adapté",
            "competence": "Je peux choisir un canal de contact, me présenter clairement et respecter les consignes données par l’entreprise.",
            "contenu": "Le canal dépend des consignes de l’entreprise et du type de démarche : formulaire, courriel, téléphone ou visite. Si une offre demande de candidater en ligne, utilise d’abord ce canal. Au téléphone ou en personne, prépare une phrase d’introduction et vérifie que ton interlocuteur est disponible. Si ce n’est pas le bon contact, demande à qui adresser ta demande. Ne transmets pas de documents personnels à une adresse dont tu n’as pas vérifié la fiabilité.",
            "exemple": "Au téléphone : « Bonjour, je m’appelle …, je prépare … et je recherche … Pourriez-vous m’indiquer la personne ou l’adresse à laquelle envoyer ma candidature ? »",
            "sous_etapes": [
                "Repérer le canal indiqué par l’entreprise ou l’offre.",
                "Préparer une courte présentation et le motif de mon contact.",
                "Vérifier le destinataire avant de transmettre mes documents.",
                "Noter la réponse ou le bon contact à utiliser ensuite.",
            ],
            "questions": [
                {"texte": "L’offre indique un formulaire de candidature en ligne. Que faire en premier ?", "choix": ["Utiliser le formulaire indiqué et préparer les documents demandés.", "Envoyer le CV à une adresse trouvée au hasard.", "Appeler plusieurs fois avant de lire les consignes."], "bonne_reponse": 1, "explication": "Suivre le canal demandé aide l’entreprise à recevoir la candidature au bon endroit."},
                {"texte": "Je me présente à l’accueil sans connaître le nom du recruteur. Quelle demande est adaptée ?", "choix": ["Demander poliment à qui adresser ma candidature ou si la personne est disponible.", "Exiger de parler immédiatement au dirigeant.", "Laisser des documents personnels sans vérifier le destinataire."], "bonne_reponse": 1, "explication": "Une demande respectueuse permet d’identifier le bon interlocuteur."},
                {"texte": "Pourquoi vérifier le destinataire avant d’envoyer un document personnel ?", "choix": ["Pour protéger mes informations et éviter une erreur d’envoi.", "Parce que les documents ne doivent jamais être envoyés.", "Pour pouvoir envoyer plusieurs versions à différentes adresses."], "bonne_reponse": 1, "explication": "Vérifier l’adresse protège les données et s’assure que la candidature arrive au bon contact."},
                {"texte": "L’interlocuteur n’est pas disponible. Quelle suite est raisonnable ?", "choix": ["Demander quand ou comment le recontacter, puis noter cette information.", "Rappeler sans arrêt le même jour.", "Considérer automatiquement que l’entreprise refuse ma candidature."], "bonne_reponse": 1, "explication": "Une prochaine étape convenue évite les appels répétés et l’interprétation hâtive."},
            ],
        },
        {
            "code": "demarches-suivre-relancer",
            "titre": "Suivre mes démarches et choisir la prochaine action",
            "competence": "Je peux enregistrer la réponse de chaque entreprise et organiser une relance ou une autre action adaptée.",
            "contenu": "Après chaque contact, note la date, le canal, le métier visé, la réponse et la prochaine action. Une démarche peut être en attente, refusée, acceptée ou nécessiter un complément : utilise les statuts disponibles dans MyJobPilot. Si une date de relance a été convenue, respecte-la. Sans date annoncée, laisse un délai raisonnable et envoie un seul message courtois avant de poursuivre tes autres pistes. Le suivi porte sur plusieurs entreprises et métiers en parallèle.",
            "exemple": "Après un courriel envoyé lundi pour un poste en vente, je note « candidature envoyée ». Si l’entreprise annonce une réponse sous une semaine, je crée une tâche de suivi après ce délai ; entre-temps, je poursuis d’autres contacts.",
            "sous_etapes": [
                "Enregistrer la date, le canal, l’entreprise et le métier ciblé.",
                "Mettre à jour le statut après une réponse ou une nouvelle étape.",
                "Noter le délai et créer une relance si elle est utile.",
                "Choisir la prochaine action pour chaque démarche en cours.",
            ],
            "questions": [
                {"texte": "Quelles informations aident à retrouver une démarche plusieurs jours plus tard ?", "choix": ["L’entreprise, le métier, la date, le canal, la réponse et la prochaine action.", "Seulement le prénom de la personne.", "Une note générale qui mélange plusieurs entreprises."], "bonne_reponse": 1, "explication": "Des informations distinctes permettent de comprendre l’historique et la suite de chaque candidature."},
                {"texte": "L’entreprise annonce qu’elle répondra dans une semaine. Quand prévoir le suivi ?", "choix": ["Après le délai annoncé, si aucune réponse n’est arrivée.", "Plusieurs fois avant la fin de la semaine.", "Tout de suite, sans tenir compte de l’information."], "bonne_reponse": 1, "explication": "Respecter le délai convenu montre que tu as écouté et limite les relances inutiles."},
                {"texte": "Une candidature est en attente. Que puis-je faire pendant ce temps ?", "choix": ["Poursuivre d’autres pistes et noter la date à laquelle je vérifierai la réponse.", "Arrêter toutes mes recherches jusqu’à une réponse.", "Envoyer le même message chaque jour."], "bonne_reponse": 1, "explication": "Plusieurs démarches peuvent avancer en parallèle avec des suivis distincts."},
                {"texte": "Après un refus, quelle action peut aider à poursuivre mon parcours ?", "choix": ["Mettre à jour le statut, retenir un éventuel conseil et choisir une autre piste.", "Effacer l’historique de la démarche.", "Relancer immédiatement pour forcer une réponse différente."], "bonne_reponse": 1, "explication": "Garder l’historique aide à comprendre les démarches et à continuer sa recherche."},
            ],
        },
    ],
}
