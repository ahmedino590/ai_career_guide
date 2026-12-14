
from src.data_loader import (
    charger_orientation_college,
    charger_orientation_lycee,
    charger_options_2bac
)

SEUIL_ATTENTION = 11
COUVERTURE_MINIMALE = 0.50


# Intérêts détaillés attendus dans le questionnaire
INTERETS_DETAILS = {
    "programmation",
    "cybersecurite",
    "sciences",
    "sante",
    "electronique",
    "commerce",
    "langues",
    "creativite",
    "societe"
}


def verifier_donnees(notes, interets):
    """Vérifie que les notes et les intérêts sont valides."""

    for matiere, note in notes.items():
        if isinstance(note, bool) or not isinstance(note, (int, float)):
            raise ValueError(f"Note invalide pour {matiere}.")

        if not 0 <= note <= 20:
            raise ValueError(
                f"La note de {matiere} doit être entre 0 et 20."
            )

    for categorie, valeur in interets.items():
        if isinstance(valeur, bool) or not isinstance(valeur, (int, float)):
            raise ValueError(f"Intérêt invalide pour {categorie}.")

        if not 1 <= valeur <= 5:
            raise ValueError(
                f"L'intérêt {categorie} doit être entre 1 et 5."
            )


def convertir_interets(interets):
    """
    Convertit les intérêts détaillés en anciennes catégories
    utilisées dans filieres.json.
    """

    # Compatibilité avec les anciennes catégories
    if not INTERETS_DETAILS.intersection(interets):
        return interets

    interets_convertis = {}

    # Science
    if "sciences" in interets:
        interets_convertis["science"] = interets["sciences"]

    # Technologie : moyenne des trois intérêts techniques disponibles
    valeurs_tech = [
        interets[categorie]
        for categorie in (
            "programmation",
            "cybersecurite",
            "electronique"
        )
        if categorie in interets
    ]

    if valeurs_tech:
        interets_convertis["tech"] = (
            sum(valeurs_tech) / len(valeurs_tech)
        )

    # Catégories conservées directement
    correspondances = {
        "sante": "sante",
        "commerce": "commerce",
        "langues": "langues",
        "creativite": "creativite",
        "societe": "societe"
    }

    for ancienne_categorie, nouvelle_categorie in correspondances.items():
        if nouvelle_categorie in interets:
            interets_convertis[ancienne_categorie] = (
                interets[nouvelle_categorie]
            )

    return interets_convertis


def moyenne_ponderee(poids, valeurs, conversion):
    """Calcule une moyenne pondérée avec les données disponibles."""

    total = 0
    poids_utilises = 0

    for cle, poids_cle in poids.items():
        valeur = valeurs.get(cle)

        if valeur is not None:
            total += poids_cle * conversion(valeur)
            poids_utilises += poids_cle

    if poids_utilises == 0:
        return None, 0

    return total / poids_utilises, poids_utilises


def calculer_score(filiere, notes, interets):
    """Calcule le score d'adéquation d'une filière."""

    score_notes, couverture_notes = moyenne_ponderee(
        filiere["poids"],
        notes,
        lambda note: note / 20
    )

    score_interets, couverture_interets = moyenne_ponderee(
        filiere["interets"],
        interets,
        lambda valeur: (valeur - 1) / 4
    )

    scores_disponibles = [
        score
        for score in (score_notes, score_interets)
        if score is not None
    ]

    couverture = (
        couverture_notes + couverture_interets
    ) / 2

    donnees_suffisantes = (
        couverture >= COUVERTURE_MINIMALE
        and len(scores_disponibles) > 0
    )

    if donnees_suffisantes:
        score_final = round(
            100 * sum(scores_disponibles) / len(scores_disponibles)
        )
    else:
        score_final = None

    points_attention = [
        matiere
        for matiere, poids in filiere["poids"].items()
        if poids >= 0.30
        and notes.get(matiere) is not None
        and notes[matiere] < SEUIL_ATTENTION
    ]

    return {
        "id": filiere["id"],
        "nom": filiere["nom"],
        "score": score_final,
        "score_notes": score_notes,
        "score_interets": score_interets,
        "couverture_notes": round(couverture_notes * 100),
        "couverture_interets": round(couverture_interets * 100),
        "couverture": round(couverture * 100),
        "points_attention": points_attention,
        "donnees_suffisantes": donnees_suffisantes
    }


def recommander(notes, interets, niveau="lycee", nombre=3):
    """Classe les filières selon le profil de l'élève."""

    notes = notes or {}
    interets = interets or {}

    verifier_donnees(notes, interets)

    if (
        not isinstance(nombre, int)
        or isinstance(nombre, bool)
        or nombre < 1
    ):
        raise ValueError(
            "Le nombre de recommandations doit être positif."
        )

    # Conversion des nouveaux intérêts détaillés
    interets = convertir_interets(interets)

    if niveau == "college":
        filieres = charger_orientation_college()

    elif niveau == "lycee":
        filieres = charger_orientation_lycee()

    elif niveau == "2bac":
        filieres = charger_options_2bac()

        raise NotImplementedError(
            "Le calcul des options 2BAC sera ajouté ultérieurement."
        )

    else:
        raise ValueError(
            "Niveau inconnu : college, lycee ou 2bac."
        )

    resultats = [
        calculer_score(filiere, notes, interets)
        for filiere in filieres
    ]

    resultats.sort(
        key=lambda resultat: (
            resultat["score"] is not None,
            resultat["score"]
            if resultat["score"] is not None
            else -1
        ),
        reverse=True
    )

    return resultats[:nombre]
