import pytest
import src.chatbot as chatbot


def test_prompt_contient_type_source_officielle():
    prompt = chatbot.construire_prompt(
        "Comment choisir une filière après le tronc commun ?"
    )

    assert "TYPE DE SOURCE : officielle" in prompt
    assert "STATUT : a_verifier" in prompt


def test_prompt_contient_source_complementaire():
    prompt = chatbot.construire_prompt(
        "Comment construire un projet professionnel ?"
    )

    assert "TYPE DE SOURCE : complementaire" in prompt


def test_prompt_contient_titre_des_documents():
    prompt = chatbot.construire_prompt(
        "Comment choisir une filière après le tronc commun ?"
    )

    assert "Orientation après le tronc commun au Maroc" in prompt
    assert "Fiche métier" in prompt


def test_prompt_contient_la_fiche_du_metier_demande():
    prompt = chatbot.construire_prompt("Que fait un data scientist ?")

    assert "Fiche métier : Data scientist" in prompt


def test_prompt_contient_profil_eleve():
    profil = {
        "niveau": "lycee",
        "notes": {"Mathematiques": 16},
        "interets": {"cybersecurite": 5},
    }

    prompt = chatbot.construire_prompt(
        "Quelle filière correspond à mon profil ?",
        profil=profil,
    )

    assert '"niveau": "lycee"' in prompt
    assert '"cybersecurite": 5' in prompt


def test_prompt_contient_historique():
    historique = [
        {"role": "user", "content": "Bonjour"},
        {"role": "assistant", "content": "Bonjour !"},
    ]

    prompt = chatbot.construire_prompt(
        "Comment peux-tu m'aider ?",
        historique=historique,
    )

    assert "Bonjour" in prompt
    assert "Bonjour !" in prompt


def test_envoyer_message_enregistre_question_et_reponse(monkeypatch):
    historique = []

    def fausse_reponse(question, profil=None, historique=None):
        return "Voici ma réponse de test."

    monkeypatch.setattr(chatbot, "repondre", fausse_reponse)

    reponse = chatbot.envoyer_message(
        "Bonjour",
        historique,
    )

    assert reponse == "Voici ma réponse de test."
    assert historique == [
        {"role": "user", "content": "Bonjour"},
        {
            "role": "assistant",
            "content": "Voici ma réponse de test.",
        },
    ]


def test_envoyer_message_transmet_profil(monkeypatch):
    historique = []
    profil = {"niveau": "lycee"}

    def fausse_reponse(question, profil=None, historique=None):
        assert profil == {"niveau": "lycee"}
        return "Réponse de test."

    monkeypatch.setattr(chatbot, "repondre", fausse_reponse)

    chatbot.envoyer_message(
        "Quelle filière choisir ?",
        historique,
        profil,
    )


def test_envoyer_message_refuse_question_vide():
    with pytest.raises(ValueError):
        chatbot.envoyer_message("   ", [])


def test_erreur_qwen_ne_laise_pas_message_incomplet(monkeypatch):
    historique = []

    def fausse_erreur(*args, **kwargs):
        raise RuntimeError("Erreur de test")

    monkeypatch.setattr(chatbot, "repondre", fausse_erreur)

    with pytest.raises(RuntimeError):
        chatbot.envoyer_message("Bonjour", historique)

    assert historique == []