import json
from datetime import date
from typing import Any

from src.config import KNOWLEDGE_DIR


TYPES_SOURCE_VALIDES = {"officielle", "complementaire"}
STATUTS_VALIDES = {"verifiee", "a_verifier"}

# Mots trop courants pour servir à la recherche d'un document
MOTS_VIDES = {
    "une", "des", "les", "que", "qui", "quoi", "est", "sont", "pour",
    "dans", "avec", "sur", "par", "pas", "mon", "ton", "son", "mes",
    "ses", "aux", "ces", "cet", "cette", "comment", "quel", "quelle",
    "fait", "faire", "plus", "mais", "donc", "aussi", "parle", "moi",
    "du", "de", "la", "le", "un", "et", "ou", "en",
}


def verifier_article(
    article: dict[str, Any],
    nom_fichier: str,
) -> None:
    """Vérifie la structure et les métadonnées d'un article."""

    if not isinstance(article.get("titre"), str) or not article["titre"].strip():
        raise ValueError(
            f"Le titre est obligatoire dans {nom_fichier}."
        )

    if not isinstance(article.get("contenu"), str) or not article["contenu"].strip():
        raise ValueError(
            f"Le contenu est obligatoire dans {nom_fichier}."
        )

    source = article.get("source")
    if source is not None and not isinstance(source, str):
        raise ValueError(
            f"La source doit être un texte ou null dans {nom_fichier}."
        )

    type_source = article.get("type_source")
    if type_source not in TYPES_SOURCE_VALIDES:
        raise ValueError(
            f"Type de source invalide dans {nom_fichier}. "
            f"Valeurs acceptées : {TYPES_SOURCE_VALIDES}."
        )

    statut = article.get("statut")
    if statut not in STATUTS_VALIDES:
        raise ValueError(
            f"Statut invalide dans {nom_fichier}. "
            f"Valeurs acceptées : {STATUTS_VALIDES}."
        )

    date_verification = article.get("date_verification")

    if date_verification is not None:
        if not isinstance(date_verification, str):
            raise ValueError(
                f"La date de vérification doit être un texte ou null "
                f"dans {nom_fichier}."
            )

        try:
            date.fromisoformat(date_verification)
        except ValueError as erreur:
            raise ValueError(
                f"Date invalide dans {nom_fichier}. "
                "Utilise le format AAAA-MM-JJ."
            ) from erreur

    if statut == "verifiee":
        if not source or not source.strip():
            raise ValueError(
                f"Un article vérifié doit avoir une source dans "
                f"{nom_fichier}."
            )

        if not date_verification:
            raise ValueError(
                f"Un article vérifié doit avoir une date de "
                f"vérification dans {nom_fichier}."
            )


def charger_connaissances() -> list[dict[str, Any]]:
    """Charge et vérifie les articles JSON du dossier de connaissances."""

    if not KNOWLEDGE_DIR.exists():
        return []

    connaissances = []

    for chemin in sorted(KNOWLEDGE_DIR.glob("*.json")):
        try:
            with chemin.open("r", encoding="utf-8-sig") as fichier:
                donnees = json.load(fichier)

            if not isinstance(donnees, list):
                raise ValueError(
                    f"{chemin.name} doit contenir une liste JSON."
                )

            for article in donnees:
                if not isinstance(article, dict):
                    raise ValueError(
                        f"Un article de {chemin.name} doit être un objet JSON."
                    )

                verifier_article(article, chemin.name)
                connaissances.append(article)

        except json.JSONDecodeError as erreur:
            raise ValueError(
                f"JSON invalide dans {chemin.name} : {erreur}"
            ) from erreur

    return connaissances


def rechercher_connaissances(
    question: str,
    limite: int = 5,
) -> list[dict[str, Any]]:
    """Recherche des articles par mots-clés."""

    if not isinstance(question, str) or not question.strip():
        return []

    if not isinstance(limite, int) or isinstance(limite, bool) or limite <= 0:
        return []

    mots_question = {
        mot.strip("?!.,;:'\"()")
        for mot in question.lower().split()
    } - MOTS_VIDES
    resultats = []

    for article in charger_connaissances():
        texte = (
            article["titre"] + " " + article["contenu"]
        ).lower()

        score = sum(
            1
            for mot in mots_question
            if len(mot) > 2 and mot in texte
        )

        if score > 0:
            resultats.append((score, article))

    resultats.sort(key=lambda resultat: resultat[0], reverse=True)

    return [
        article for score, article in resultats[:limite]
    ]