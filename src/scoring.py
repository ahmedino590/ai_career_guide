from src.data_loader import (
    charger_orientation_college,
    charger_orientation_lycee,
    charger_options_2bac,
    charger_orientation_superieur
)


# ==============================
# CONSTANTES
# ==============================

SEUIL_ATTENTION = 11
COUVERTURE_MINIMALE = 0.50

SEUIL_NOTES_EXPLORATION = 0.75
SEUIL_INTERETS_FAIBLES = 0.25

POIDS_INTERETS_CLASSIQUES = 0.80
POIDS_PRIORITES = 0.20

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

CORRESPONDANCES_INTERETS = {
    "programmation": "tech",
    "cybersecurite": "tech",
    "electronique": "tech",
    "sciences": "science",
    "sante": "sante",
    "commerce": "commerce",
    "langues": "langues",
    "creativite": "creativite",
    "societe": "societe"
}

# Correspondances détaillées pour les filières après le collège.
INTERETS_PAR_FILIERE_COLLEGE = {
    "tronc_commun_scientifique": {
        "sciences",
        "sante"
    },
    "tronc_commun_technologique": {
        "programmation",
        "cybersecurite",
        "electronique",
        "creativite"
    },
    "tronc_commun_lettres": {
        "langues",
        "societe"
    }
}

# Correspondances pour les filières après le bac.
INTERETS_PAR_FILIERE_SUPERIEUR = {
    "cpge_scientifique": {
        "sciences",
        "programmation",
        "electronique"
    },
    "medecine": {
        "sante",
        "sciences"
    },
    "ensa": {
        "sciences",
        "electronique",
        "programmation"
    },
    "encg": {
        "commerce",
        "societe",
        "langues"
    },
    "fsjes": {
        "societe",
        "commerce",
        "langues"
    },
    "informatique_superieur": {
        "programmation",
        "cybersecurite",
        "sciences"
    },
    "lettres_superieur": {
        "langues",
        "societe",
        "creativite"
    },
    "architecture": {
        "creativite",
        "electronique",
        "sciences"
    }
}


# ==============================
# VERIFICATION DES DONNEES
# ==============================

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


def verifier_priorites(priorites):
    """Vérifie la liste des domaines préférés."""

    if priorites is None:
        return

    if not isinstance(priorites, (list, tuple)):
        raise ValueError("Les priorités doivent être une liste.")

    if len(priorites) > len(INTERETS_DETAILS):
        raise ValueError("Trop de priorités fournies.")

    if len(set(priorites)) != len(priorites):
        raise ValueError("Les priorités ne doivent pas être répétées.")

    for categorie in priorites:
        if categorie not in INTERETS_DETAILS:
            raise ValueError(
                f"Priorité inconnue : {categorie}."
            )


# ==============================
# CONVERSION DES INTERETS
# ==============================

def convertir_interets(interets):
    """
    Convertit les intérêts détaillés en catégories
    utilisées dans filieres.json.
    """

    if not INTERETS_DETAILS.intersection(interets):
        return interets

    interets_convertis = {}

    if "sciences" in interets:
        interets_convertis["science"] = interets["sciences"]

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

    correspondances = {
        "sante": "sante",
        "commerce": "commerce",
        "langues": "langues",
        "creativite": "creativite",
        "societe": "societe"
    }

    for ancienne_categorie, nouvelle_categorie in correspondances.items():
        if ancienne_categorie in interets:
            interets_convertis[nouvelle_categorie] = (
                interets[ancienne_categorie]
            )

    return interets_convertis


# ==============================
# CALCUL DES PRIORITES
# ==============================

def calculer_score_priorites(filiere, priorites):
    """
    Calcule la correspondance entre les priorités de l'élève
    et les intérêts d'une filière.
    """

    if not priorites:
        return None

    valeurs_priorites = {
        categorie: 1 - rang / 4
        for rang, categorie in enumerate(priorites)
    }

    # Calcul spécifique aux filières après le collège.
    categories_college = INTERETS_PAR_FILIERE_COLLEGE.get(
        filiere["id"]
    )

    if categories_college is not None:
        valeurs = [
            valeurs_priorites[categorie]
            for categorie in categories_college
            if categorie in valeurs_priorites
        ]

        if not valeurs:
            return 0

        return sum(valeurs) / len(valeurs)

    # Calcul spécifique aux filières après le bac.
    categories_superieur = INTERETS_PAR_FILIERE_SUPERIEUR.get(
        filiere["id"]
    )

    if categories_superieur is not None:
        valeurs = [
            valeurs_priorites[categorie]
            for categorie in categories_superieur
            if categorie in valeurs_priorites
        ]

        if not valeurs:
            return 0

        return sum(valeurs) / len(valeurs)

    # Ancien calcul conservé pour les filières du lycée.
    score = 0
    poids_total = 0

    for categorie_filiere, poids in filiere["interets"].items():
        valeur = 0

        for categorie_eleve, valeur_priorite in valeurs_priorites.items():
            categorie_convertie = CORRESPONDANCES_INTERETS[
                categorie_eleve
            ]

            if categorie_convertie == categorie_filiere:
                valeur = max(valeur, valeur_priorite)

        score += poids * valeur
        poids_total += poids

    if poids_total == 0:
        return None

    return score / poids_total


# ==============================
# MOYENNE PONDEREE
# ==============================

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


# ==============================
# CALCUL DU SCORE
# ==============================

def calculer_score(filiere, notes, interets, priorites=None):
    """Calcule le score d'adéquation d'une filière."""

    score_notes, couverture_notes = moyenne_ponderee(
        filiere["poids"],
        notes,
        lambda note: note / 20
    )

    score_interets_classiques, couverture_interets = moyenne_ponderee(
        filiere["interets"],
        interets,
        lambda valeur: (valeur - 1) / 4
    )

    score_priorites = calculer_score_priorites(
        filiere,
        priorites
    )

    # Combinaison des intérêts classiques et des priorités.
    if (
        score_interets_classiques is not None
        and score_priorites is not None
    ):
        score_interets = (
            POIDS_INTERETS_CLASSIQUES * score_interets_classiques
            + POIDS_PRIORITES * score_priorites
        )

    elif score_interets_classiques is not None:
        score_interets = score_interets_classiques

    else:
        score_interets = score_priorites

    scores_disponibles = [
        score
        for score in (score_notes, score_interets)
        if score is not None
    ]

    if score_priorites is not None and score_interets_classiques is None:
        couverture_interets = 1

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
        "score_interets_classiques": score_interets_classiques,
        "score_priorites": score_priorites,
        "couverture_notes": round(couverture_notes * 100),
        "couverture_interets": round(couverture_interets * 100),
        "couverture": round(couverture * 100),
        "points_attention": points_attention,
        "donnees_suffisantes": donnees_suffisantes
    }


# ==============================
# DETECTION DES PROFILS A EXPLORER
# ==============================

def detecter_profils_a_explorer(
    notes,
    interets,
    niveau="lycee",
    priorites=None
):
    """
    Détecte les filières où les notes sont bonnes
    mais les intérêts déclarés sont faibles.
    """

    notes = notes or {}
    interets = interets or {}

    verifier_donnees(notes, interets)
    verifier_priorites(priorites)

    interets = convertir_interets(interets)

    if niveau == "college":
        filieres = charger_orientation_college()

    elif niveau == "lycee":
        filieres = charger_orientation_lycee()

    elif niveau == "superieur":
        filieres = charger_orientation_superieur()

    else:
        raise ValueError("Niveau inconnu : college, lycee ou superieur.")

    profils = []

    for filiere in filieres:

        resultat = calculer_score(
            filiere,
            notes,
            interets,
            priorites
        )

        notes_fortes = (
            resultat["score_notes"] is not None
            and resultat["score_notes"] >= SEUIL_NOTES_EXPLORATION
        )

        interets_faibles = (
            resultat["score_interets"] is not None
            and resultat["score_interets"] <= SEUIL_INTERETS_FAIBLES
        )

        if notes_fortes and interets_faibles:

            resultat["message_exploration"] = (
                "Tes résultats scolaires sont bons dans ce domaine, "
                "mais ton intérêt déclaré est faible. "
                "Découvre ce domaine avant de l'écarter."
            )

            profils.append(resultat)

    return profils


# ==============================
# RECOMMANDATION DES FILIERES
# ==============================

def recommander(
    notes,
    interets,
    niveau="lycee",
    nombre=3,
    priorites=None
):
    """Classe les filières selon le profil de l'élève."""

    notes = notes or {}
    interets = interets or {}

    verifier_donnees(notes, interets)
    verifier_priorites(priorites)

    if (
        not isinstance(nombre, int)
        or isinstance(nombre, bool)
        or nombre < 1
    ):
        raise ValueError(
            "Le nombre de recommandations doit être positif."
        )

    interets = convertir_interets(interets)

    if niveau == "college":
        filieres = charger_orientation_college()

    elif niveau == "lycee":
        filieres = charger_orientation_lycee()

    elif niveau == "2bac":
        charger_options_2bac()

        raise NotImplementedError(
            "Le calcul des options 2BAC sera ajouté ultérieurement."
        )

    elif niveau == "superieur":
        filieres = charger_orientation_superieur()

    else:
        raise ValueError(
            "Niveau inconnu : college, lycee, 2bac ou superieur."
        )

    resultats = [
        calculer_score(
            filiere,
            notes,
            interets,
            priorites
        )
        for filiere in filieres
    ]

    resultats.sort(
        key=lambda resultat: (
            resultat["score"] is not None,
            resultat["score"] if resultat["score"] is not None else -1
        ),
        reverse=True
    )

    return resultats[:nombre]