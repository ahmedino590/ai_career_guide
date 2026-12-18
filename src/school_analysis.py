
def analyser_resultats(bulletin: dict) -> dict:
    """
    Analyse les résultats scolaires en trois catégories :
    points forts, matières à consolider et difficultés.
    """

    matieres = bulletin.get("matieres", {})

    if not matieres:
        return {
            "analyse_possible": False,
            "message": "Aucune note disponible pour effectuer l'analyse.",
            "points_forts": [],
            "matieres_a_consolider": [],
            "points_a_travailler": [],
            "conseils": []
        }

    points_forts = []
    matieres_a_consolider = []
    points_a_travailler = []
    conseils = []

    for nom, details in matieres.items():
        note = details.get("note")

        if not isinstance(note, (int, float)) or not 0 <= note <= 20:
            continue

        resultat = {
            "matiere": nom,
            "note": note
        }

        if note >= 15:
            resultat["explication"] = "Résultat solide à entretenir."
            points_forts.append(resultat)

        elif note >= 12:
            resultat["explication"] = "Les acquis sont présents, mais peuvent être renforcés."
            matieres_a_consolider.append(resultat)

            conseils.append(
                f"Consolider les acquis en {nom} avec des révisions "
                "et des exercices réguliers."
            )

        else:
            resultat["explication"] = "Cette matière mérite un accompagnement supplémentaire."
            points_a_travailler.append(resultat)

            conseils.append(
                f"Revoir progressivement les notions difficiles en {nom} "
                "et demander de l'aide si nécessaire."
            )

    moyenne = bulletin.get("moyenne_generale")

    if moyenne is not None:
        if moyenne >= 16:
            appreciation = "Les résultats généraux sont très solides."
        elif moyenne >= 14:
            appreciation = "Les résultats généraux sont satisfaisants."
        elif moyenne >= 10:
            appreciation = "Les acquis sont présents et certaines matières sont à consolider."
        else:
            appreciation = "Un accompagnement et un plan de progression seraient utiles."
    else:
        appreciation = "La moyenne générale n'est pas disponible."

    return {
        "analyse_possible": True,
        "moyenne_generale": moyenne,
        "appreciation": appreciation,
        "points_forts": points_forts,
        "matieres_a_consolider": matieres_a_consolider,
        "points_a_travailler": points_a_travailler,
        "conseils": conseils,
        "message": (
            "Analyse indicative : les résultats doivent être interprétés "
            "avec l'élève et son contexte scolaire."
        )
    }
