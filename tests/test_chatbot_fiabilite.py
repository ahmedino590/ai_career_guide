
from src.chatbot import (
    SYSTEM_PROMPT,
    construire_prompt,
    formater_document,
)


def test_prompt_interdit_de_confirmer_un_document_a_verifier():
    assert '"a_verifier"' in SYSTEM_PROMPT
    assert "n'est PAS une" in SYSTEM_PROMPT
    assert "information confirmée" in SYSTEM_PROMPT


def test_prompt_interdit_invention_de_filieres():
    assert "N'invente jamais" in SYSTEM_PROMPT
    assert "des filières" in SYSTEM_PROMPT


def test_prompt_rappelle_que_ia_ne_decide_pas():
    assert "L'IA conseille, elle ne décide pas." in SYSTEM_PROMPT


def test_construire_prompt_rappelle_le_statut_a_verifier():
    prompt = construire_prompt(
        "Quelles sont les possibilités d'orientation après le tronc commun au Maroc ?"
    )

    assert "a_verifier" in prompt
    assert "ne présente jamais" in prompt.lower()


def test_document_sans_source_est_signale():
    article = {
        "titre": "Document de test",
        "contenu": "Contenu de test.",
        "source": None,
        "type_source": "officielle",
        "statut": "a_verifier",
        "date_verification": None,
    }

    document = formater_document(article)

    assert "SOURCE : Aucune source renseignée" in document


def test_prompt_interdit_d_inventer_une_source():
    assert (
        "N'invente jamais de lien, de référence ou de citation."
        in SYSTEM_PROMPT
    )
    assert (
        "Aucune référence officielle n'est renseignée"
        in SYSTEM_PROMPT
    )
