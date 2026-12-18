
import pytest

from src.conversation import (
    creer_conversation,
    ajouter_message,
    reinitialiser_conversation,
)


def test_creer_conversation_vide():
    historique = creer_conversation()
    assert historique == []


def test_ajouter_message_utilisateur():
    historique = creer_conversation()

    ajouter_message(historique, "user", "Bonjour")

    assert historique == [
        {"role": "user", "content": "Bonjour"}
    ]


def test_ajouter_message_assistant():
    historique = creer_conversation()

    ajouter_message(historique, "assistant", "Bonjour !")

    assert historique[0]["role"] == "assistant"


def test_refuser_role_invalide():
    with pytest.raises(ValueError):
        ajouter_message([], "admin", "Bonjour")


def test_refuser_message_vide():
    with pytest.raises(ValueError):
        ajouter_message([], "user", "   ")


def test_conserver_les_20_derniers_messages():
    historique = creer_conversation()

    for numero in range(25):
        ajouter_message(
            historique,
            "user",
            f"Message {numero}",
        )

    assert len(historique) == 20
    assert historique[0]["content"] == "Message 5"
    assert historique[-1]["content"] == "Message 24"


def test_reinitialiser_conversation():
    historique = reinitialiser_conversation()
    assert historique == []
