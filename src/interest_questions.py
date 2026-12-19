QUESTIONS_INTERETS = {
    "college": {
        "programmation": "Aimerais-tu créer un petit jeu vidéo ou une application ?",
        "cybersecurite": "Aimerais-tu découvrir comment identifier les dangers sur Internet et protéger un ordinateur ?",
        "sciences": "Aimerais-tu résoudre des énigmes scientifiques et réaliser des expériences ?",
        "sante": "Aimerais-tu comprendre comment fonctionne le corps humain et aider les personnes malades ?",
        "electronique": "Aimerais-tu construire un robot ou fabriquer un circuit électrique ?",
        "commerce": "Aimerais-tu imaginer un produit et organiser sa vente ?",
        "langues": "Aimerais-tu apprendre une langue pour communiquer avec des personnes d'autres pays ?",
        "creativite": "Aimerais-tu créer une affiche, dessiner ou concevoir un objet original ?",
        "societe": "Aimerais-tu comprendre les problèmes de société, l'histoire et les différentes cultures ?"
    },
    "lycee": {
        "programmation": "Aimerais-tu concevoir une application, un logiciel ou un site web ?",
        "cybersecurite": "Aimerais-tu analyser les failles d'un système et apprendre à sécuriser les réseaux ?",
        "sciences": "Aimerais-tu résoudre des problèmes complexes en mathématiques, physique ou sciences ?",
        "sante": "Aimerais-tu étudier la biologie, le fonctionnement du corps humain ou les métiers médicaux ?",
        "electronique": "Aimerais-tu concevoir des circuits électroniques, des robots ou des systèmes automatisés ?",
        "commerce": "Aimerais-tu gérer un projet, étudier un marché ou créer une entreprise ?",
        "langues": "Aimerais-tu travailler dans la communication ou les relations internationales ?",
        "creativite": "Aimerais-tu concevoir des produits, des interfaces ou des projets créatifs ?",
        "societe": "Aimerais-tu analyser les questions économiques, politiques, historiques et sociales ?"
    },
    "superieur": {
        "programmation": "Aimerais-tu concevoir des logiciels, des applications ou des systèmes complexes ?",
        "cybersecurite": "Aimerais-tu te spécialiser dans la protection des systèmes et des réseaux ?",
        "sciences": "Aimerais-tu approfondir la recherche scientifique ou l'ingénierie de pointe ?",
        "sante": "Aimerais-tu étudier la médecine, la pharmacie ou les sciences biomédicales ?",
        "electronique": "Aimerais-tu concevoir des systèmes embarqués, des robots ou des objets connectés ?",
        "commerce": "Aimerais-tu te former au management, à la finance ou à l'entrepreneuriat ?",
        "langues": "Aimerais-tu travailler dans la traduction, le tourisme ou les relations internationales ?",
        "creativite": "Aimerais-tu concevoir des projets artistiques, du design ou de l'architecture ?",
        "societe": "Aimerais-tu étudier le droit, la sociologie, l'histoire ou les sciences politiques ?"
    }
}


def saisir_interets_details(niveau="lycee"):
    """Demande à l'élève d'évaluer ses intérêts de 1 à 5."""

    niveau = niveau.lower().strip()

    if niveau not in QUESTIONS_INTERETS:
        raise ValueError(
            "Niveau invalide. Utilisez 'college', 'lycee' ou 'superieur'."
        )

    questions = QUESTIONS_INTERETS[niveau]
    interets = {}

    print("\n===== ÉVALUATION DES INTÉRÊTS =====")
    print(f"Niveau : {niveau.upper()}")
    print("1 = Pas du tout intéressé")
    print("2 = Peu intéressé")
    print("3 = Moyennement intéressé")
    print("4 = Intéressé")
    print("5 = Très intéressé")

    for categorie, question in questions.items():
        while True:
            try:
                valeur = int(input(f"\n{question} (1 à 5) : "))

                if 1 <= valeur <= 5:
                    interets[categorie] = valeur
                    break

                print("Entrez une valeur entre 1 et 5.")

            except ValueError:
                print("Veuillez entrer un nombre entier.")

    return interets


def saisir_priorites_interets(niveau="lycee", nombre=3):
    """Demande à l'élève de classer ses domaines préférés."""

    niveau = niveau.lower().strip()

    if niveau not in QUESTIONS_INTERETS:
        raise ValueError(
            "Niveau invalide. Utilisez 'college', 'lycee' ou 'superieur'."
        )

    categories = list(QUESTIONS_INTERETS[niveau].keys())

    if not 1 <= nombre <= len(categories):
        raise ValueError("Le nombre de priorités demandé est invalide.")

    priorites = []

    print("\n===== TES DOMAINES PRÉFÉRÉS =====")
    print("Choisis les 3 domaines qui t'intéressent le plus, dans l'ordre.")

    for rang in range(1, nombre + 1):
        print(f"\nChoix numéro {rang} :")

        for numero, categorie in enumerate(categories, start=1):
            print(f"{numero}. {categorie.replace('_', ' ').capitalize()}")

        while True:
            try:
                choix = int(input("Ton choix : "))

                if 1 <= choix <= len(categories):
                    categorie = categories[choix - 1]

                    if categorie not in priorites:
                        priorites.append(categorie)
                        break

                    print("Tu as déjà choisi ce domaine. Choisis-en un autre.")
                else:
                    print(f"Entre un nombre entre 1 et {len(categories)}.")

            except ValueError:
                print("Entre un nombre entier.")

    return priorites