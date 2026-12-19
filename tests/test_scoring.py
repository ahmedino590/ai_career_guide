import pytest

from src.scoring import recommander
from src.data_loader import (
    charger_orientation_college,
    charger_orientation_lycee,
    charger_orientation_superieur
)


def test_chargement_filieres():
    assert len(charger_orientation_college()) == 3
    assert len(charger_orientation_lycee()) == 6
    assert len(charger_orientation_superieur()) == 8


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


# =================================
# TESTS DU NIVEAU SUPERIEUR
# =================================

def test_superieur_profil_scientifique():
    notes = {
        "mathematiques": 17,
        "physique": 16,
        "svt": 15
    }

    interets = {
        "sciences": 5,
        "sante": 4
    }

    resultats = recommander(
        notes, interets,
        niveau="superieur",
        nombre=3
    )

    assert len(resultats) == 3
    assert resultats[0]["score"] is not None
    assert resultats[0]["nom"] in [
        "CPGE – Filière scientifique (MPSI/PCSI)",
        "ENSA – Écoles d'ingénieurs",
        "Médecine / Pharmacie / Dentaire"
    ]


def test_superieur_profil_commerce():
    notes = {
        "mathematiques": 15,
        "francais": 16,
        "histoire_geo": 15,
        "anglais": 16
    }

    interets = {
        "commerce": 5,
        "societe": 4
    }

    resultats = recommander(
        notes, interets,
        niveau="superieur",
        nombre=3
    )

    assert len(resultats) == 3
    assert resultats[0]["id"] in ["encg", "fsjes"]


def test_superieur_profil_lettres():
    notes = {
        "francais": 17,
        "arabe": 16,
        "histoire_geo": 17,
        "anglais": 15
    }

    interets = {
        "langues": 5,
        "societe": 5
    }

    resultats = recommander(
        notes, interets,
        niveau="superieur",
        nombre=3
    )

    assert len(resultats) == 3
    assert resultats[0]["id"] in ["lettres_superieur", "fsjes"]


def test_superieur_avec_priorites():
    priorites = ["programmation", "sciences", "sante"]

    resultats = recommander(
        {},
        {},
        niveau="superieur",
        priorites=priorites,
        nombre=3
    )

    assert len(resultats) == 3
    for resultat in resultats:
        assert resultat["score_priorites"] is not None


def test_superieur_donnees_insuffisantes():
    resultats = recommander(
        {"mathematiques": 17},
        {},
        niveau="superieur",
        nombre=8
    )

    # Certaines filières n'ont pas assez de données
    filieres_sans_score = [
        r for r in resultats if r["score"] is None
    ]
    assert len(filieres_sans_score) > 0