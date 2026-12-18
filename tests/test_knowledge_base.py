
import pytest

from src.knowledge_base import verifier_article


def creer_article(**modifications):
    article = {
        "titre": "Article test",
        "contenu": "Contenu de test",
        "source": None,
        "type_source": "complementaire",
        "date_verification": None,
        "statut": "a_verifier",
    }
    article.update(modifications)
    return article


def test_article_a_verifier_valide():
    article = creer_article()
    verifier_article(article, "test.json")


def test_article_verifie_sans_source_refuse():
    article = creer_article(statut="verifiee")
    with pytest.raises(ValueError, match="source"):
        verifier_article(article, "test.json")


def test_type_source_invalide_refuse():
    article = creer_article(type_source="inconnue")
    with pytest.raises(ValueError, match="Type de source invalide"):
        verifier_article(article, "test.json")


def test_date_invalide_refuse():
    article = creer_article(date_verification="15/12/2026")
    with pytest.raises(ValueError, match="Date invalide"):
        verifier_article(article, "test.json")


def test_article_verifie_complet_accepte():
    article = creer_article(
        source="https://exemple.ma/document",
        type_source="officielle",
        date_verification="2026-12-15",
        statut="verifiee",
    )
    verifier_article(article, "test.json")
