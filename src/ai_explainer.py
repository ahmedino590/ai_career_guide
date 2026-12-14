
import json
import re
import urllib.request
import urllib.error


OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "qwen3.5:4b"


def preparer_faits(notes, interets, resultats):
    """Prépare les informations calculées par Python."""

    faits = {
        "notes": notes,
        "interets": interets,
        "recommandations": []
    }

    for resultat in resultats:
        faits["recommandations"].append({
            "filiere": resultat["nom"],
            "score_global_sur_100": resultat["score"],
            "score_notes_sur_100": (
                round(resultat["score_notes"] * 100, 1)
                if resultat["score_notes"] is not None
                else None
            ),
            "score_interets_sur_100": (
                round(resultat["score_interets"] * 100, 1)
                if resultat["score_interets"] is not None
                else None
            ),
            "couverture_notes": resultat["couverture_notes"],
            "couverture_interets": resultat["couverture_interets"],
            "couverture_globale": resultat["couverture"],
            "points_attention": resultat["points_attention"],
            "donnees_suffisantes": resultat["donnees_suffisantes"]
        })

    return faits


def analyser_niveau_notes(notes):
    """Interprète les notes selon les seuils du projet."""

    analyse = {}

    for matiere, note in notes.items():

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
    """
    Vérifie la présence des cinq sections,
    leur contenu et la fin de la réponse.
    """

    if not conseils or not conseils.strip():
        return False

    sections = re.split(
        r"(?m)^###\s*[1-5][.)]\s+.+$",
        conseils
    )

    titres = re.findall(
        r"(?m)^###\s*([1-5])[.)]\s+.+$",
        conseils
    )

    numeros = [int(numero) for numero in titres]

    if numeros != [1, 2, 3, 4, 5]:
        return False

    # Vérifie que chaque partie contient suffisamment de texte.
    contenus = sections[1:]

    for contenu in contenus:
        if len(contenu.strip()) < 50:
            return False

    # Vérifie que la réponse se termine correctement.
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
            "num_predict": 1100,
            "temperature": 0.2
        }
    }

    requete = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(donnees).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urllib.request.urlopen(requete, timeout=300) as reponse:
        resultat = json.loads(
            reponse.read().decode("utf-8")
        )

    return resultat.get("response", "").strip()


def generer_conseils(notes, interets):
    """Génère cinq conseils personnalisés avec Qwen."""

    descriptions_interets = {
        "science": "les sciences et la découverte",
        "tech": "la technologie et les systèmes techniques",
        "langues": "les langues et la communication",
        "societe": "la société et les sciences humaines",
        "creativite": "la créativité et la conception",
        "sante": "la santé et le vivant",
        "commerce": "le commerce et la gestion"
    }

    interets_tries = sorted(
        interets.items(),
        key=lambda element: element[1],
        reverse=True
    )

    interets_forts = [
        descriptions_interets.get(categorie, categorie)
        for categorie, valeur in interets_tries
        if valeur >= 4
    ]

    interets_faibles = [
        descriptions_interets.get(categorie, categorie)
        for categorie, valeur in interets_tries
        if valeur <= 2
    ]

    profil_interets = {
        "interets_declares": interets,
        "domaines_forts": interets_forts,
        "domaines_moins_attirants": interets_faibles
    }

    analyse_notes = analyser_niveau_notes(notes)

    prompt = f"""
Tu es une intelligence artificielle qui aide les élèves
à réfléchir à leur orientation scolaire au Maroc.

Tu es un assistant numérique.
Tu ne prétends pas être un conseiller humain,
un professionnel officiel ou un représentant d'un établissement.

PROFIL DE L'ELEVE :

Notes saisies :
{json.dumps(notes, ensure_ascii=False, indent=2)}

INTERPRETATION DES NOTES CALCULEE PAR PYTHON :
{json.dumps(analyse_notes, ensure_ascii=False, indent=2)}

INTERETS DECLARES :
{json.dumps(profil_interets, ensure_ascii=False, indent=2)}

TA MISSION :

Rédige exactement cinq conseils personnalisés,
concrets, utiles et complets.

PERSONNALISATION :

- Donne la priorité aux intérêts de niveau 4 ou 5.
- Propose des activités concrètes liées aux intérêts forts.
- Ne privilégie pas les domaines notés 1 ou 2.
- Ne considère jamais un intérêt faible comme une faiblesse.
- Si aucun intérêt n'est fort, propose des activités de découverte.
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
- Ne répète pas les notes.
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
Propose des activités pour découvrir les domaines préférés.

PARTIE 2 :
Propose un petit projet personnel adapté aux intérêts déclarés.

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

    # Deux tentatives maximum.
    for tentative in range(2):

        try:
            prompt_actuel = prompt

            if tentative == 1:
                prompt_actuel += """

ATTENTION : TA REPONSE PRECEDENTE ETAIT INCOMPLETE
OU NE RESPECTAIT PAS LE FORMAT.

Recommence entièrement.
Produis cinq sections complètes.
Respecte tous les titres obligatoires.
Vérifie que la cinquième section est terminée.
N'invente aucune information.
"""

            conseils = appeler_ollama(prompt_actuel)

            if verifier_conseils(conseils):
                return conseils

            print(
                "\nRéponse incomplète ou format invalide. "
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

            print(
                "\nErreur pendant la génération. "
                "Nouvelle tentative..."
            )

    raise RuntimeError(
        "Qwen n'a pas produit cinq conseils complets "
        "après deux tentatives."
    )


def conseils_secours(interets):
    """Fournit cinq conseils si Qwen échoue."""

    domaines = [
        categorie
        for categorie, valeur in interets.items()
        if valeur >= 4
    ]

    if domaines:
        domaines_texte = ", ".join(domaines)
    else:
        domaines_texte = "plusieurs domaines à découvrir"

    return f"""
### 1. Découvrir mes domaines préférés

Explore les domaines qui t'intéressent :
{domaines_texte}. Essaie plusieurs activités courtes
pour identifier celles qui te plaisent le plus.

### 2. Réaliser un petit projet

Choisis un petit projet personnel en rapport avec tes intérêts.
Avance étape par étape et note ce que tu apprends.

### 3. Développer mes compétences

Consacre régulièrement du temps aux matières
et compétences que tu souhaites améliorer.
Commence par de petits exercices adaptés à ton niveau.

### 4. Apprendre gratuitement

Recherche des ressources pédagogiques et vérifie toujours
leur coût, leurs conditions d'accès et leur contenu
avant de commencer.

### 5. Réfléchir à mon orientation

Découvre plusieurs métiers et compare leurs activités
avec tes intérêts et les matières que tu apprécies.
Prends le temps de réfléchir avant de faire un choix.

Ces conseils sont des suggestions générales de secours.
Ils ne remplacent pas une analyse personnalisée.

L'IA conseille, mais ne décide jamais.
"""


def expliquer_recommandations(notes, interets, resultats):
    """Affiche les résultats Python puis les conseils de Qwen."""

    if not resultats:
        return (
            "Aucune recommandation disponible. "
            "Veuillez renseigner davantage de notes et d'intérêts."
        )

    faits = preparer_faits(notes, interets, resultats)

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
        conseils = generer_conseils(notes, interets)
        lignes.append("\n" + conseils)

    except RuntimeError as erreur:
        lignes.append(
            "\nQwen est indisponible ou sa réponse est invalide."
        )
        lignes.append(str(erreur))
        lignes.append("\nCONSEILS DE SECOURS")
        lignes.append("=" * 45)
        lignes.append(conseils_secours(interets))

    return "\n".join(lignes)
