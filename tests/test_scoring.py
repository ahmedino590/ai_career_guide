
import pytest

from src.scoring import recommander
from src.data_loader import (
    charger_orientation_college,
    charger_orientation_lycee
)


def test_chargement_filieres():
    assert len(charger_orientation_college()) == 3
    assert len(charger_orientation_lycee()) == 6


def test_profil_scientifique():
    notes = {
        "mathematiques": 18,
        "physique": 17,
        "informatique": 18
    }

    interets = {
        "science": 5,
        "tech": 5
    }

    resultats = recommander(notes, interets, niveau="lycee")

    assert len(resultats) == 3
    assert resultats[0]["score"] is not None
    assert resultats[0]["nom"] in [
        "Sciences mathématiques",
        "Sciences et technologies électriques",
        "Sciences et technologies mécaniques"
    ]


def test_profil_litteraire():
    notes = {
        "francais": 18,
        "arabe": 17,
        "histoire_geo": 18,
        "anglais": 16
    }

    interets = {
        "langues": 5,
        "societe": 5
    }

    resultats = recommander(notes, interets, niveau="lycee")

    assert resultats[0]["id"] == "lettres_sciences_humaines"


def test_note_invalide():
    with pytest.raises(ValueError):
        recommander(
            {"mathematiques": 25},
            {"science": 4},
            niveau="lycee"
        )


def test_interet_invalide():
    with pytest.raises(ValueError):
        recommander(
            {"mathematiques": 15},
            {"science": 8},
            niveau="lycee"
        )


def test_niveau_inconnu():
    with pytest.raises(ValueError):
        recommander({}, {}, niveau="inconnu")


def test_donnees_insuffisantes():
    resultats = recommander(
        {"mathematiques": 17},
        {},
        niveau="lycee",
        nombre=6
    )

    sciences_economiques = next(
        r for r in resultats
        if r["id"] == "sciences_economiques_gestion"
    )

    assert sciences_economiques["score"] is None
    assert sciences_economiques["donnees_suffisantes"] is False


# =================================
# TESTS DES PRIORITES
# =================================

def test_une_priorite_valide():
    resultats = recommander(
        {},
        {},
        niveau="college",
        priorites=["programmation"]
    )

    assert len(resultats) == 3

    for resultat in resultats:
        assert resultat["score_priorites"] is not None


def test_trois_priorites_valides():
    priorites = [
        "programmation",
        "cybersecurite",
        "sciences"
    ]

    resultats = recommander(
        {},
        {},
        niveau="college",
        priorites=priorites
    )

    assert len(resultats) == 3
    assert resultats[0]["score"] is not None


def test_priorite_invalide():
    with pytest.raises(ValueError):
        recommander(
            {},
            {},
            niveau="college",
            priorites=["football"]
        )


def test_priorite_repetee():
    with pytest.raises(ValueError):
        recommander(
            {},
            {},
            niveau="college",
            priorites=[
                "programmation",
                "programmation"
            ]
        )
