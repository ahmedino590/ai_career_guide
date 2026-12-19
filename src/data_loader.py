import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


# Correspondance indicative entre les troncs communs
# du collège et les filières accessibles après le tronc commun.
CORRESPONDANCE_COLLEGE_METIERS = {
    "tronc_commun_scientifique": [
        "sciences_maths",
        "sciences_experimentales",
    ],
    "tronc_commun_technologique": [
        "sciences_maths",
        "sciences_technologies_electriques",
        "sciences_technologies_mecaniques",
    ],
    "tronc_commun_lettres": [
        "lettres_sciences_humaines",
        "sciences_economiques_gestion",
    ],
}


def charger_json(nom_fichier):
    chemin = DATA_DIR / nom_fichier

    with open(chemin, "r", encoding="utf-8") as fichier:
        return json.load(fichier)


def charger_filieres():
    return charger_json("filieres.json")


def charger_orientation_college():
    donnees = charger_filieres()
    return donnees["apres_college"]


def charger_orientation_lycee():
    donnees = charger_filieres()
    return donnees["apres_tronc_commun"]


def charger_options_2bac():
    donnees = charger_filieres()
    return donnees["options_2bac"]


def charger_orientation_superieur():
    """Charge les filières accessibles après le bac."""
    donnees = charger_filieres()
    return donnees["apres_bac"]


def charger_metiers():
    return charger_json("metiers.json")


def charger_metiers_par_filiere(id_filiere):
    metiers = charger_metiers()

    # Si c'est un tronc commun du collège,
    # récupérer les filières correspondantes du lycée.
    filieres_associees = CORRESPONDANCE_COLLEGE_METIERS.get(
        id_filiere,
        [id_filiere]
    )

    return [
        metier
        for metier in metiers
        if any(
            filiere in metier["filieres_associees"]
            for filiere in filieres_associees
        )
    ]