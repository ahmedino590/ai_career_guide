
def calculer_score(notes):
    """Calcule la moyenne des notes."""

    if not notes:
        return 0

    moyenne = sum(notes.values()) / len(notes)
    return round(moyenne, 2)


def calculer_score_filiere(notes, matieres):
    """Calcule la moyenne des matières importantes."""

    notes_filtrees = {
        matiere: notes[matiere]
        for matiere in matieres
        if matiere in notes
    }

    return calculer_score(notes_filtrees)


def calculer_score_interets(interets, criteres):
    """Calcule le score des intérêts en reconnaissant les synonymes."""

    if not interets:
        return 0

    synonymes = {
        "coder": "programmation",
        "code": "programmation",
        "programmer": "programmation",
        "developper": "developpement",
        "développer": "developpement",
        "développement": "developpement",
        "réseaux": "reseaux",
        "réseau": "reseaux",
        "cybersecurite": "securite informatique",
        "cybersécurité": "securite informatique"
    }

    interets_normalises = set()

    for interet in interets:
        mot = interet.strip().lower()
        mot = synonymes.get(mot, mot)
        interets_normalises.add(mot)

    correspondances = sum(
        1 for interet in interets_normalises
        if interet in criteres
    )

    return round((correspondances / len(criteres)) * 20, 2)


def recommander_filieres(notes, interets=None):
    """Recommande les filières selon les notes et les intérêts."""

    criteres_notes = {
        "Informatique": ["mathematiques", "informatique"],
        "Cybersécurité": ["mathematiques", "informatique"],
        "Intelligence artificielle": ["mathematiques", "informatique"],
        "Génie électrique": ["mathematiques", "physique"]
    }

    criteres_interets = {
        "Informatique": [
            "programmation",
            "developpement",
            "logiciels"
        ],

        "Cybersécurité": [
            "reseaux",
            "securite informatique",
            "linux"
        ],

        "Intelligence artificielle": [
            "intelligence artificielle",
            "machine learning",
            "mathematiques"
        ],

        "Génie électrique": [
            "electronique",
            "electricite",
            "automatisation"
        ]
    }

    resultats = []

    for filiere, matieres in criteres_notes.items():

        score_notes = calculer_score_filiere(notes, matieres)

        score_interets = calculer_score_interets(
            interets,
            criteres_interets[filiere]
        )

        if interets:
            score_final = (
                score_notes * 0.7
                + score_interets * 0.3
            )
        else:
            score_final = score_notes

        resultats.append({
            "filiere": filiere,
            "score": round(score_final, 2)
        })

    resultats.sort(
        key=lambda element: element["score"],
        reverse=True
    )

    return resultats
