import json
import logging
import re
import urllib.request
import urllib.error

from src.config import OLLAMA_URL, OLLAMA_MODEL as MODEL, AI_TIMEOUT

logger = logging.getLogger(__name__)

DESCRIPTIONS_INTERETS = {
    "science": "les sciences et la découverte",
    "tech": "la technologie et les systèmes techniques",
    "langues": "les langues et la communication",
    "societe": "la société et les sciences humaines",
    "creativite": "la créativité et la conception",
    "sante": "la santé et le vivant",
    "commerce": "le commerce et la gestion",
    "programmation": "la programmation et le développement informatique",
    "cybersecurite": "la cybersécurité et la protection informatique",
    "electronique": "l'électronique et les systèmes techniques"
}


def convertir_score_100(valeur, deja_sur_100=False):
    """Convertit un score entre 0 et 1 ou déjà sur 100."""

    if valeur is None:
        return None

    try:
        valeur = float(valeur)
    except (TypeError, ValueError):
        return None

    if not deja_sur_100 and 0 <= valeur <= 1:
        return round(valeur * 100, 1)

    return round(valeur, 1)


def nom_domaine(categorie):
    """Retourne un nom lisible pour un domaine."""

    return DESCRIPTIONS_INTERETS.get(
        categorie,
        str(categorie).replace("_", " ")
    )


def preparer_faits(notes, interets, resultats, priorites=None):
    """Prépare les informations calculées par Python."""

    if priorites is None:
        priorites = []

    faits = {
        "notes": notes,
        "interets": interets,
        "priorites_classees": [
            {
                "rang": rang,
                "categorie": categorie,
                "nom": nom_domaine(categorie)
            }
            for rang, categorie in enumerate(priorites, start=1)
        ],
        "recommandations": []
    }

    for resultat in resultats:

        points = resultat.get("points_attention", []) or []

        faits["recommandations"].append({
            "id": resultat.get("id"),
            "filiere": resultat.get("nom", "Filière inconnue"),
            "score_global_sur_100": convertir_score_100(
                resultat.get("score")
            ),
            "score_notes_sur_100": convertir_score_100(
                resultat.get("score_notes")
            ),
            "score_interets_sur_100": convertir_score_100(
                resultat.get("score_interets")
            ),
            "score_priorites_sur_100": convertir_score_100(
                resultat.get("score_priorites")
            ),
            "couverture_notes": resultat.get("couverture_notes"),
            "couverture_interets": resultat.get("couverture_interets"),
            "couverture_globale": resultat.get("couverture"),
            "points_attention": [str(p) for p in points],
            "donnees_suffisantes": resultat.get(
                "donnees_suffisantes", False
            )
        })

    return faits


def analyser_niveau_notes(notes):
    """Interprète les notes selon les seuils du projet."""

    analyse = {}

    if not notes:
        return analyse

    for matiere, note in notes.items():

        if note is None:
            analyse[matiere] = {
                "note": None,
                "niveau": "Non renseigné"
            }
            continue

        try:
            note = float(note)
        except (TypeError, ValueError):
            analyse[matiere] = {
                "note": None,
                "niveau": "Non renseigné"
            }
            continue

        if note <= 5:
            niveau = "Difficulté importante"

        elif note <= 10:
            niveau = "Point à améliorer"

        elif note <= 13:
            niveau = "Niveau intermédiaire"

        elif note <= 16:
            niveau = "Bon résultat"

        else:
            niveau = "Très bon résultat"

        analyse[matiere] = {
            "note": note,
            "niveau": niveau
        }

    return analyse


def verifier_conseils(conseils):
    """Vérifie la présence des cinq sections et leur contenu."""

    if not conseils or not conseils.strip():
        return False

    titres = re.findall(
        r"(?m)^###\s*([1-5])[.)]\s+.+$",
        conseils
    )

    numeros = [int(numero) for numero in titres]

    if numeros != [1, 2, 3, 4, 5]:
        return False

    sections = re.split(
        r"(?m)^###\s*[1-5][.)]\s+.+$",
        conseils
    )

    contenus = sections[1:]

    for contenu in contenus:
        if len(contenu.strip()) < 50:
            return False

    fin = conseils.rstrip()

    if not fin.endswith((".", "!", "?", "»", ")", '"')):
        return False

    return True


def appeler_ollama(prompt):
    """Envoie une demande à Ollama et récupère sa réponse."""

    donnees = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        "think": False,
        "options": {
            "num_predict": 1800,
            "temperature": 0.2
        }
    }

    requete = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(donnees).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urllib.request.urlopen(requete, timeout=AI_TIMEOUT) as reponse:
        resultat = json.loads(reponse.read().decode("utf-8"))

    if not isinstance(resultat, dict):
        return ""

    return str(resultat.get("response", "")).strip()


def generer_conseils(notes, interets, resultats=None, priorites=None):
    """
    Génère cinq conseils personnalisés avec Qwen.

    Les priorités sont facultatives pour conserver
    la compatibilité avec les anciens appels.
    """

    if resultats is None:
        resultats = []

    if priorites is None:
        priorites = []

    if not notes:
        notes = {}

    if not interets:
        interets = {}

    interets_tries = sorted(
        interets.items(),
        key=lambda element: element[1] if element[1] is not None else 0,
        reverse=True
    )

    interets_forts = [
        nom_domaine(categorie)
        for categorie, valeur in interets_tries
        if valeur is not None and valeur >= 4
    ]

    interets_faibles = [
        nom_domaine(categorie)
        for categorie, valeur in interets_tries
        if valeur is not None and valeur <= 2
    ]

    profil_interets = {
        "interets_declares": interets,
        "domaines_forts_selon_les_notes": interets_forts,
        "domaines_moins_attirants": interets_faibles
    }

    priorites_classees = [
        {
            "rang": rang,
            "categorie": categorie,
            "nom": nom_domaine(categorie)
        }
        for rang, categorie in enumerate(priorites, start=1)
    ]

    analyse_notes = analyser_niveau_notes(notes)

    faits = preparer_faits(
        notes,
        interets,
        resultats,
        priorites
    )

    prompt = f"""
Tu es une intelligence artificielle qui aide les élèves
à réfléchir à leur orientation scolaire au Maroc.

Tu es un assistant numérique.
Tu ne prétends pas être un conseiller humain,
un professionnel officiel ou un représentant d'un établissement.

PROFIL DE L'ELEVE :

NOTES :
{json.dumps(notes, ensure_ascii=False, indent=2)}

INTERPRETATION DES NOTES CALCULEE PAR PYTHON :
{json.dumps(analyse_notes, ensure_ascii=False, indent=2)}

INTERETS DECLARES DANS LE QUESTIONNAIRE :
{json.dumps(profil_interets, ensure_ascii=False, indent=2)}

PRIORITES CLASSEES PAR L'ELEVE :
{json.dumps(priorites_classees, ensure_ascii=False, indent=2)}

RECOMMANDATIONS CALCULEES PAR PYTHON :
{json.dumps(faits["recommandations"], ensure_ascii=False, indent=2)}

REGLE TRES IMPORTANTE SUR LES PRIORITES :

Les priorités classées représentent les trois domaines
que l'élève préfère réellement, dans l'ordre choisi.

Elles sont plus importantes pour personnaliser les conseils
que les simples notes du questionnaire.

Tu dois respecter cet ordre :

- Rang 1 : domaine préféré numéro 1.
- Rang 2 : domaine préféré numéro 2.
- Rang 3 : domaine préféré numéro 3.

Ne remplace jamais ces priorités par les domaines ayant
simplement obtenu une note élevée dans le questionnaire.

Si tous les intérêts ont une note de 5/5,
cela ne signifie pas que tous les domaines sont préférés
de la même manière.

Dans ce cas, utilise le classement des trois priorités
pour identifier les véritables préférences de l'élève.

EXEMPLE :
Si les priorités sont :
1. Électronique
2. Programmation
3. Commerce

Tu dois présenter l'électronique comme première préférence,
la programmation comme deuxième et le commerce comme troisième.

Tu ne dois pas remplacer ce classement par cybersécurité,
sciences ou santé simplement parce que ces domaines
ont aussi obtenu une note de 5/5.

TA MISSION :

Rédige exactement cinq conseils personnalisés,
concrets, utiles et complets.

EXPLICATION DES FILIERES :

- Explique pourquoi chaque filière apparaît dans les recommandations.
- Utilise les scores et les informations fournis par Python.
- Respecte les priorités de l'élève.
- Tiens compte des intérêts déclarés et des résultats scolaires.
- Mentionne les points d'attention lorsqu'ils existent.
- Si les données sont insuffisantes, explique cette limite.
- Ne crée aucune correspondance entre une matière et une filière
  si les données ne permettent pas de l'établir.
- Ne transforme pas un score en garantie d'admission ou de réussite.
- Respecte exactement l'ordre des recommandations Python.
- Ne propose pas de nouveau classement.
- Si aucune recommandation n'est fournie, indique que cette
  explication détaillée n'est pas disponible.

PERSONNALISATION :

- Commence par les trois priorités classées.
- Donne la priorité au rang 1, puis au rang 2 et au rang 3.
- Utilise les intérêts de niveau 4 ou 5 comme informations complémentaires.
- Propose des activités concrètes liées aux priorités.
- Ne privilégie pas les domaines notés 1 ou 2.
- Ne considère jamais un intérêt faible comme une faiblesse.
- Si aucune priorité n'est fournie, utilise les intérêts déclarés.
- Adresse-toi directement à l'élève en utilisant "tu".
- Utilise des formulations neutres qui ne supposent pas son genre.

REGLES DE FIABILITE :

1. Ne suppose jamais le genre de l'élève.
2. Ne prétends pas être un conseiller humain.
3. N'invente aucun établissement, université ou organisme.
4. Ne cite aucun site internet ou plateforme particulière.
5. Ne recommande aucun concours ou programme non vérifié.
6. Ne prétends pas qu'une formation est gratuite sans preuve.
7. Ne donne pas de conditions officielles d'admission non vérifiées.
8. Ne garantis jamais une réussite scolaire ou professionnelle.
9. N'invente pas de lieux, d'événements ou d'activités existants.
10. Si une information n'est pas connue, ne l'invente pas.

REGLES D'INTERPRETATION DES NOTES :

- Respecte obligatoirement les niveaux calculés par Python.
- Une note de 0 à 5 signifie : difficulté importante.
- Une note de 6 à 10 signifie : point à améliorer.
- Une note de 11 à 13 signifie : niveau intermédiaire.
- Une note de 14 à 16 signifie : bon résultat.
- Une note de 17 à 20 signifie : très bon résultat.
- Ne qualifie jamais une note de 10/20 de grande maîtrise.
- Ne présente jamais une difficulté comme un bon résultat.
- Ne modifie jamais les niveaux calculés par Python.
- Propose des conseils adaptés aux matières à améliorer.
- Ne transforme pas une note en jugement sur les capacités de l'élève.

REGLES TECHNIQUES :

- Python calcule les scores et classe les filières.
- Ne recalcule aucun score.
- Ne classe aucune filière.
- Ne modifie pas les recommandations.
- Ne répète pas inutilement les notes.
- Ne juge pas les capacités de l'élève.
- Les scores ne garantissent ni admission ni réussite.
- Utilise un français simple et naturel.

FORMAT OBLIGATOIRE :

### 1. Découvrir mes domaines préférés
### 2. Réaliser un projet adapté à mes intérêts
### 3. Développer mes compétences
### 4. Apprendre gratuitement
### 5. Réfléchir à mon orientation

CONSIGNES POUR LES CINQ PARTIES :

PARTIE 1 :
Présente les trois priorités dans leur ordre exact.
Propose des activités pour découvrir ces domaines.

PARTIE 2 :
Propose un petit projet personnel qui combine
si possible les trois priorités de l'élève.

PARTIE 3 :
Tiens compte des matières à améliorer et des bons résultats.
Propose des exercices et des méthodes de travail concrètes.

PARTIE 4 :
Explique comment rechercher des ressources pédagogiques
et comment vérifier leur coût et leurs conditions d'accès.
Ne cite aucun site ou organisme particulier.

PARTIE 5 :
Aide l'élève à réfléchir à ses choix futurs.
Encourage la comparaison des métiers et des domaines d'études.
Explique les filières recommandées en t'appuyant sur les données Python.
Ne prends jamais la décision à sa place.

OBLIGATIONS FINALES :

- Chaque partie doit être suffisamment développée.
- Chaque partie doit contenir au moins deux phrases utiles.
- Les cinq parties doivent être différentes.
- Termine complètement la cinquième partie.
- Ne coupe pas ta réponse.
- N'ajoute aucun commentaire après la cinquième partie.

Python calcule et recommande.
L'IA conseille, mais ne décide jamais.
"""

    for tentative in range(2):

        try:
            prompt_actuel = prompt

            if tentative == 1:
                prompt_actuel += """

ATTENTION : TA REPONSE PRECEDENTE ETAIT INCOMPLETE
OU NE RESPECTAIT PAS LE FORMAT.

Recommence entièrement.
Produis cinq sections complètes.
Respecte les cinq titres obligatoires.
Respecte exactement les trois priorités classées.
N'invente aucune information.
"""

            conseils = appeler_ollama(prompt_actuel)

            if verifier_conseils(conseils):
                return conseils

            logger.warning(
                "Réponse incomplète ou format invalide. "
                "Nouvelle tentative..."
            )

        except (
            urllib.error.URLError,
            json.JSONDecodeError,
            TimeoutError
        ) as erreur:

            if tentative == 1:
                raise RuntimeError(
                    "Impossible d'obtenir une réponse valide de Qwen."
                ) from erreur

            logger.warning(
                "Erreur pendant la génération. Nouvelle tentative..."
            )

    raise RuntimeError(
        "Qwen n'a pas produit cinq conseils complets "
        "après deux tentatives."
    )


def conseils_secours(interets, resultats=None, priorites=None):
    """Fournit des conseils si Qwen est indisponible."""

    if resultats is None:
        resultats = []

    if priorites is None:
        priorites = []

    if not interets:
        interets = {}

    domaines = [
        nom_domaine(categorie)
        for categorie in priorites
    ]

    if not domaines:
        domaines = [
            nom_domaine(categorie)
            for categorie, valeur in interets.items()
            if valeur is not None and valeur >= 4
        ]

    lignes = [
        "### 1. Découvrir mes domaines préférés",
        ""
    ]

    if domaines:
        lignes.append(
            "Tes domaines préférés, dans l'ordre choisi, sont : "
            + ", ".join(domaines) + "."
        )
    else:
        lignes.append(
            "Explore plusieurs domaines pour découvrir "
            "ce qui t'intéresse le plus."
        )

    lignes.extend([
        "Essaie plusieurs activités courtes pour découvrir ce qui te plaît.",
        "",
        "### 2. Réaliser un projet adapté à mes intérêts",
        "",
        "Choisis un petit projet personnel en rapport avec tes priorités.",
        "Avance étape par étape et note ce que tu apprends.",
        "",
        "### 3. Développer mes compétences",
        "",
        "Consacre régulièrement du temps aux matières que tu souhaites améliorer.",
        "Commence par de petits exercices adaptés à ton niveau.",
        "",
        "### 4. Apprendre gratuitement",
        "",
        "Recherche des ressources pédagogiques et vérifie toujours leur coût,",
        "leurs conditions d'accès et leur contenu avant de commencer.",
        "",
        "### 5. Réfléchir à mon orientation",
        ""
    ])

    if resultats:
        lignes.append("Voici les filières proposées par l'analyse Python :")

        for resultat in resultats:
            nom = resultat.get("nom", "Filière inconnue")
            score = convertir_score_100(resultat.get("score"))

            lignes.append(f"- {nom} (score : {score}/100)")

            points = resultat.get("points_attention", []) or []

            if points:
                lignes.append(
                    "  Points à prendre en compte : "
                    + ", ".join(str(p) for p in points)
                )

    else:
        lignes.append(
            "Les recommandations détaillées ne sont pas disponibles "
            "pour le moment."
        )

    lignes.extend([
        "",
        "Découvre plusieurs métiers et compare leurs activités",
        "avec tes intérêts et les matières que tu apprécies.",
        "Ces recommandations sont des pistes de réflexion,",
        "pas une décision définitive.",
        "",
        "L'IA conseille, mais ne décide jamais."
    ])

    return "\n".join(lignes)


def expliquer_recommandations(
    notes,
    interets,
    resultats,
    priorites=None
):
    """Affiche les résultats Python puis les conseils de Qwen."""

    if priorites is None:
        priorites = []

    if not notes:
        notes = {}

    if not interets:
        interets = {}

    if not resultats:
        return (
            "Aucune recommandation disponible. "
            "Veuillez renseigner davantage de notes et d'intérêts."
        )

    faits = preparer_faits(
        notes,
        interets,
        resultats,
        priorites
    )

    lignes = []

    lignes.append("ANALYSE CALCULEE PAR PYTHON")
    lignes.append("=" * 45)

    lignes.append("\nNotes de l'élève :")

    for matiere, note in notes.items():
        lignes.append(f"- {matiere} : {note}/20")

    lignes.append("\nInterprétation des notes :")

    analyse_notes = analyser_niveau_notes(notes)

    for matiere, information in analyse_notes.items():
        lignes.append(
            f"- {matiere} : {information['niveau']}"
        )

    lignes.append("\nIntérêts déclarés :")

    for categorie, valeur in interets.items():
        lignes.append(f"- {categorie} : {valeur}/5")

    lignes.append("\nTrois priorités classées par l'élève :")

    if priorites:
        for rang, categorie in enumerate(priorites, start=1):
            lignes.append(
                f"{rang}. {nom_domaine(categorie)}"
            )
    else:
        lignes.append("Aucune priorité classée.")

    lignes.append("\nCLASSEMENT DES FILIERES")

    for numero, resultat in enumerate(
        faits["recommandations"], start=1
    ):
        lignes.append(f"\n{numero}. {resultat['filiere']}")

        lignes.append(
            f"Score global : {resultat['score_global_sur_100']}/100"
        )

        lignes.append(
            f"Score des notes : {resultat['score_notes_sur_100']}"
        )

        lignes.append(
            f"Score des intérêts : {resultat['score_interets_sur_100']}"
        )

        if resultat["score_priorites_sur_100"] is not None:
            lignes.append(
                "Score des priorités : "
                f"{resultat['score_priorites_sur_100']}"
            )

        lignes.append(
            f"Couverture des notes : {resultat['couverture_notes']}%"
        )

        lignes.append(
            f"Couverture des intérêts : {resultat['couverture_interets']}%"
        )

        lignes.append(
            f"Couverture globale : {resultat['couverture_globale']}%"
        )

        if resultat["points_attention"]:
            lignes.append(
                "Points d'attention : "
                + ", ".join(resultat["points_attention"])
            )
        else:
            lignes.append("Points d'attention : Aucun détecté")

        lignes.append(
            "Données suffisantes : "
            + ("Oui" if resultat["donnees_suffisantes"] else "Non")
        )

    lignes.append("\n\nCONSEILS GENERES PAR QWEN")
    lignes.append("=" * 45)
    lignes.append("Génération des conseils en cours...")

    try:
        conseils = generer_conseils(
            notes,
            interets,
            resultats,
            priorites
        )
        lignes.append("\n" + conseils)

    except (
        RuntimeError,
        urllib.error.URLError,
        json.JSONDecodeError,
        TimeoutError
    ) as erreur:
        lignes.append(
            "\nQwen est indisponible ou sa réponse est invalide."
        )
        lignes.append(str(erreur))
        lignes.append("\nCONSEILS DE SECOURS")
        lignes.append("=" * 45)
        lignes.append(
            conseils_secours(interets, resultats, priorites)
        )

    return "\n".join(lignes)