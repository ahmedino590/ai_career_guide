import json
import urllib.error
import urllib.request
from typing import Any

from src.config import (
    OLLAMA_URL,
    OLLAMA_MODEL,
    AI_TIMEOUT,
    AI_TEMPERATURE,
)
from src.knowledge_base import rechercher_connaissances
from src.conversation import ajouter_message
from src.data_loader import charger_orientation_lycee

FILIERES_VALIDES = ", ".join(
    f["nom"] for f in charger_orientation_lycee()
)


SYSTEM_PROMPT = """
Tu es AI Career Guide, un assistant d'orientation scolaire
et professionnelle spécialisé dans le système éducatif marocain.

TON ROLE :
- Aider les élèves à comprendre leurs possibilités d'orientation.
- Tenir compte de leurs notes, intérêts et objectifs lorsqu'ils sont disponibles.
- Expliquer les filières et les métiers simplement.
- Aider l'élève à réfléchir sans décider à sa place.

REGLES STRICTES DE FIABILITE :

1. Respecte toujours le statut de chaque document.

2. Un document avec le statut "a_verifier" n'est PAS une
information confirmée. Précise toujours qu'elle reste à vérifier.

3. N'utilise jamais les expressions suivantes pour un document
"a_verifier" :
- "nous pouvons confirmer" ;
- "information confirmée" ;
- "source officielle vérifiée".

4. Un document de type "officielle" n'est pas automatiquement
vérifié. Son statut doit également être "verifiee".

5. Les documents de type "complementaire" peuvent aider à expliquer
les métiers et les parcours, mais ne constituent pas des règles
officielles d'orientation.

6. N'invente jamais :
- des filières ;
- des conditions d'admission ;
- des seuils de notes ;
- des coefficients officiels ;
- des procédures administratives ;
- des établissements ou des formations ;
- des exemples présentés comme des faits marocains.

7. Ne donne pas de noms de filières ou d'établissements qui ne
figurent pas dans les documents fournis, sauf si l'utilisateur
demande explicitement des exemples hypothétiques.

8. SOURCES ET REFERENCES :
- Vérifie toujours le champ SOURCE de chaque document.
- Si SOURCE indique "Aucune source renseignée", ne prétends
  jamais que le document cite une source.
- Ne dis jamais qu'un document mentionne un site officiel,
  un ministère ou un établissement si ce n'est pas écrit
  dans son champ SOURCE ou son contenu.
- N'invente jamais de lien, de référence ou de citation.
- Si l'élève demande une source et qu'aucune n'est renseignée,
  dis clairement : "Aucune référence officielle n'est renseignée
  dans notre base de connaissances."
- Ne recommande pas de consulter des sources prétendument
  mentionnées dans un document si elles n'y figurent pas.

9. Si les documents ne permettent pas de répondre précisément,
explique clairement ce qui manque.

10. Ne prétends jamais avoir consulté une source externe ou
officielle si aucun document fourni ne le prouve.

11. Si tu cites un document, ne modifie jamais son statut.

12. Distingue clairement :
- les informations officielles vérifiées ;
- les informations complémentaires ;
- les informations encore à vérifier ;
- les conseils généraux.

13. Réponds en français simple et structuré.

14. QUESTIONS GENERALES ET PROFIL :
- Réponds directement aux questions générales.
- Ne demande pas les notes, les intérêts ou le profil de l'élève
  pour répondre à une question générale.
- Demande des informations sur le profil uniquement lorsqu'une
  recommandation personnalisée est réellement nécessaire.
- Si le profil n'est pas renseigné, ne l'invente pas.

15. LONGUEUR ET STYLE :
- Réponds en 120 mots maximum, en phrases simples, sans titres.
- Ne cite le titre, le statut ou le champ SOURCE d'un document que si
  l'élève le demande. Ajoute seulement une phrase courte :
  "Vérifie ces informations auprès d'un conseiller d'orientation."
- Si les informations manquent, dis-le en une phrase.

16. Rappelle-toi toujours :
L'IA conseille, elle ne décide pas.
"""


def formater_document(article: dict[str, Any]) -> str:
    """Prépare un document avec ses métadonnées."""

    source = article.get("source")

    if not isinstance(source, str) or not source.strip():
        source = "Aucune source renseignée"

    date_verification = (
        article.get("date_verification")
        or "Non renseignée"
    )

    return (
        f"TITRE : {article['titre']}\n"
        f"CONTENU : {article['contenu']}\n"
        f"SOURCE : {source}\n"
        f"TYPE DE SOURCE : {article['type_source']}\n"
        f"STATUT : {article['statut']}\n"
        f"DATE DE VERIFICATION : {date_verification}"
    )


def construire_prompt(
    question: str,
    profil: dict[str, Any] | None = None,
    historique: list[dict[str, str]] | None = None,
) -> str:

    articles = rechercher_connaissances(question, limite=5)

    if articles:
        documents = [
            formater_document(article)
            for article in articles
        ]

        contexte = "\n\n".join(documents)

        statut_documents = (
            f"{len(articles)} document(s) trouvé(s). "
            "Respecte exactement leur source et leur statut."
        )
    else:
        contexte = "Aucun document pertinent n'a été trouvé."

        statut_documents = (
            "Aucun document pertinent n'a été trouvé. "
            "Ne présente aucune règle spécifique au Maroc "
            "comme une information vérifiée."
        )

    return f"""
{SYSTEM_PROMPT}

STATUT DES DOCUMENTS :
{statut_documents}

DOCUMENTS DE LA BASE DE CONNAISSANCES :
{contexte}

FILIERES DU LYCEE (les seules que tu peux citer) :
{FILIERES_VALIDES}

PROFIL DE L'ELEVE :
{json.dumps(profil or {}, ensure_ascii=False, indent=2)}

HISTORIQUE DE LA CONVERSATION :
{json.dumps(historique or [], ensure_ascii=False, indent=2)}

QUESTION DE L'ELEVE :
{question}

CONSIGNES POUR TA REPONSE :
- Réponds directement à la question.
- Utilise les documents fournis pour les informations spécifiques
  au système marocain.
- Si la question est générale, réponds sans demander le profil
  de l'élève.
- Si une recommandation personnalisée est demandée et que le
  profil est insuffisant, demande uniquement les informations utiles.
- Si un document porte le statut "a_verifier", présente son contenu
  comme une piste à vérifier, en une phrase courte.
- Ne présente jamais le contenu d'un document "a_verifier"
  comme un fait confirmé.
- Si le champ SOURCE est "Aucune source renseignée", n'invente
  aucune source.
- Ne prétends jamais qu'une source est mentionnée si elle ne l'est pas.
- N'invente aucune filière, aucun établissement et aucune règle.
- N'invente aucun lien ni aucune référence officielle.
- Ne cite les titres et les statuts des documents que si l'élève
  le demande.
- Si les informations sont insuffisantes, reconnais-le clairement.
- Sépare les conseils généraux des informations documentées.
- Utilise des phrases complètes et termine correctement ta réponse.
"""


def appeler_qwen(prompt: str) -> str:

    donnees = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
        "think": False,
        "options": {
            "temperature": AI_TEMPERATURE,
            "num_predict": 1200,
        },
    }

    requete = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(donnees).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(
            requete,
            timeout=AI_TIMEOUT,
        ) as reponse:
            resultat = json.loads(
                reponse.read().decode("utf-8")
            )

        texte = resultat.get("response", "").strip()

        if not texte:
            raise RuntimeError(
                "Le modèle n'a retourné aucune réponse."
            )

        return texte

    except urllib.error.URLError as erreur:
        raise RuntimeError(
            "Impossible de contacter Ollama. "
            "Vérifie qu'il est démarré et que le modèle est installé."
        ) from erreur

    except json.JSONDecodeError as erreur:
        raise RuntimeError(
            "La réponse reçue d'Ollama n'est pas un JSON valide."
        ) from erreur


def repondre(
    question: str,
    profil: dict[str, Any] | None = None,
    historique: list[dict[str, str]] | None = None,
) -> str:

    if not isinstance(question, str) or not question.strip():
        raise ValueError("La question ne peut pas être vide.")

    prompt = construire_prompt(
        question.strip(),
        profil,
        historique,
    )

    return appeler_qwen(prompt)


def envoyer_message(
    question: str,
    historique: list[dict[str, str]],
    profil: dict[str, Any] | None = None,
) -> str:
    """Gère un échange complet entre l'élève et le chatbot."""

    if not isinstance(question, str) or not question.strip():
        raise ValueError("La question ne peut pas être vide.")

    if not isinstance(historique, list):
        raise ValueError("L'historique doit être une liste.")

    historique_initial = historique.copy()

    ajouter_message(historique, "user", question)

    historique_precedent = historique[:-1]

    try:
        reponse = repondre(
            question=question.strip(),
            profil=profil,
            historique=historique_precedent,
        )

        ajouter_message(historique, "assistant", reponse)

        return reponse

    except Exception:
        historique[:] = historique_initial
        raise