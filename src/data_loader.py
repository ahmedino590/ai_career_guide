
import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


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


def charger_metiers():
    return charger_json("metiers.json")


def charger_metiers_par_filiere(id_filiere):
    metiers = charger_metiers()

    return [
        metier
        for metier in metiers
        if id_filiere in metier["filieres_associees"]
    ]
