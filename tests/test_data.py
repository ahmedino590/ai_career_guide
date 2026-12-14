
from src.data_loader import charger_filieres, charger_metiers

from src.recommendation import (
    calculer_score,
    calculer_score_filiere,
    recommander_filieres
)


def test_charger_filieres():
    filieres = charger_filieres()

    assert len(filieres) == 3
    assert "apres_college" in filieres
    assert "apres_tronc_commun" in filieres
    assert "options_2bac" in filieres


def test_charger_metiers():
    metiers = charger_metiers()

    assert len(metiers) == 12
    assert metiers[0]["nom"] == "Développeur informatique"


def test_calculer_score():
    notes = {
        "mathematiques": 16,
        "informatique": 18,
        "physique": 14
    }

    assert calculer_score(notes) == 16.0


def test_notes_vides():
    assert calculer_score({}) == 0


def test_calculer_score_filiere():
    notes = {
        "mathematiques": 16,
        "informatique": 18,
        "physique": 14
    }

    matieres = ["mathematiques", "informatique"]

    assert calculer_score_filiere(notes, matieres) == 17.0


def test_recommander_filieres():
    notes = {
        "mathematiques": 16,
        "informatique": 18,
        "physique": 14
    }

    resultats = recommander_filieres(notes)

    assert len(resultats) == 4
    assert resultats[0]["score"] >= resultats[1]["score"]
    assert resultats[0]["filiere"] == "Informatique"
