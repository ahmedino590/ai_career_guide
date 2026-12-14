
from src import ai_explainer


def test_analyser_niveau_notes():
    notes = {
        "mathematiques": 10,
        "physique": 15,
        "anglais": 18
    }

    resultat = ai_explainer.analyser_niveau_notes(notes)

    assert resultat["mathematiques"]["niveau"] == "Point à améliorer"
    assert resultat["physique"]["niveau"] == "Bon résultat"
    assert resultat["anglais"]["niveau"] == "Très bon résultat"


def test_conseils_complets():
    conseils = """
### 1. Découvrir mes domaines préférés
Voici une première partie suffisamment développée pour expliquer les activités possibles.

### 2. Réaliser un projet adapté à mes intérêts
Voici une deuxième partie suffisamment développée pour proposer un projet personnel concret.

### 3. Développer mes compétences
Voici une troisième partie suffisamment développée pour expliquer comment progresser.

### 4. Apprendre gratuitement
Voici une quatrième partie suffisamment développée pour rechercher des ressources pédagogiques.

### 5. Réfléchir à mon orientation
Voici une cinquième partie suffisamment développée pour réfléchir aux choix futurs.
"""

    assert ai_explainer.verifier_conseils(conseils) is True


def test_conseils_incomplets():
    conseils = """
### 1. Découvrir mes domaines préférés
Partie trop courte.

### 2. Réaliser un projet adapté à mes intérêts
Partie trop courte.
"""

    assert ai_explainer.verifier_conseils(conseils) is False


def test_qwen_recommence_si_reponse_invalide(monkeypatch):
    reponses = iter([
        "Réponse incorrecte.",
        """
### 1. Découvrir mes domaines préférés
Voici une première partie suffisamment développée pour expliquer les activités possibles.

### 2. Réaliser un projet adapté à mes intérêts
Voici une deuxième partie suffisamment développée pour proposer un projet personnel concret.

### 3. Développer mes compétences
Voici une troisième partie suffisamment développée pour expliquer comment progresser.

### 4. Apprendre gratuitement
Voici une quatrième partie suffisamment développée pour rechercher des ressources pédagogiques.

### 5. Réfléchir à mon orientation
Voici une cinquième partie suffisamment développée pour réfléchir aux choix futurs.
"""
    ])

    monkeypatch.setattr(
        ai_explainer,
        "appeler_ollama",
        lambda prompt: next(reponses)
    )

    resultat = ai_explainer.generer_conseils(
        {"mathematiques": 15},
        {"science": 5}
    )

    assert ai_explainer.verifier_conseils(resultat) is True


def test_qwen_echoue_apres_deux_tentatives(monkeypatch):
    monkeypatch.setattr(
        ai_explainer,
        "appeler_ollama",
        lambda prompt: "Réponse incorrecte."
    )

    try:
        ai_explainer.generer_conseils(
            {"mathematiques": 15},
            {"science": 5}
        )
        assert False, "Une erreur aurait dû être déclenchée."

    except RuntimeError:
        assert True
