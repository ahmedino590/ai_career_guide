
QUESTIONS_INTERETS = {
    "programmation": "Aimes-tu programmer et créer des logiciels ?",
    "cybersecurite": "Aimes-tu protéger les ordinateurs et les réseaux ?",
    "sciences": "Aimes-tu les mathématiques et les expériences scientifiques ?",
    "sante": "T'intéresses-tu à la médecine et à la biologie ?",
    "electronique": "Aimes-tu construire des circuits et des robots ?",
    "commerce": "Aimes-tu le commerce et l'entrepreneuriat ?",
    "langues": "Aimes-tu apprendre et utiliser les langues ?",
    "creativite": "Aimes-tu dessiner, concevoir et créer ?",
    "societe": "T'intéresses-tu à l'histoire, à la géographie et aux questions de société ?"
}


def saisir_interets_details():
    """Demande à l'élève d'évaluer ses intérêts détaillés."""

    interets = {}

    print("\n===== EVALUATION DETAILLEE DES INTERETS =====")
    print("1 = Pas du tout intéressé")
    print("2 = Peu intéressé")
    print("3 = Moyennement intéressé")
    print("4 = Intéressé")
    print("5 = Très intéressé")

    for categorie, question in QUESTIONS_INTERETS.items():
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
