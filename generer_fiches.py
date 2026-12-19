"""Crée data/connaissances/fiches_metiers.json à partir de data/metiers.json."""
import json
from pathlib import Path

from src.data_loader import charger_metiers, charger_orientation_lycee

DESCRIPTIONS = {
    1: "conçoit, écrit, teste et améliore des logiciels et des applications.",
    2: "protège les systèmes informatiques et les réseaux contre les attaques et met en place des protections.",
    3: "conçoit et entraîne des modèles d'intelligence artificielle qui apprennent à partir de données, par exemple pour reconnaître des images ou comprendre le langage.",
    4: "conçoit et améliore des systèmes électriques et électroniques, comme des installations d'énergie ou des équipements.",
    5: "conçoit et suit la construction de bâtiments, de routes, de ponts et d'autres ouvrages.",
    6: "étudie les êtres vivants et leur fonctionnement, en laboratoire ou sur le terrain.",
    7: "organise et dirige l'activité d'une entreprise ou d'un service : budget, équipes et organisation.",
    8: "crée des visuels comme des logos, des affiches ou des interfaces pour communiquer une idée ou une marque.",
    9: "crée des sites et des applications web, de la partie visible à la partie technique.",
    10: "surveille les systèmes, détecte les failles et les incidents de sécurité et propose des corrections.",
    11: "analyse de grandes quantités de données avec des statistiques et de la programmation pour aider à prendre des décisions.",
    12: "conçoit des systèmes qui font fonctionner des machines automatiquement, comme des robots ou des chaînes de production.",
}

noms_filieres = {f["id"]: f["nom"] for f in charger_orientation_lycee()}
fiches = []

for m in charger_metiers():
    filieres = ", ".join(
        noms_filieres.get(i, i) for i in m["filieres_associees"]
    )
    contenu = (
        f"Métier : {m['nom']}. Ce professionnel "
        f"{DESCRIPTIONS.get(m['id'], 'exerce ce métier.')} "
        f"Compétences utiles : {', '.join(m['competences'])}. "
        f"Filières du lycée associées dans notre base : {filieres}. "
        "Les études précises, les débouchés et le marché du travail au Maroc "
        "ne sont pas renseignés dans notre base et doivent être vérifiés."
    )
    fiches.append({
        "titre": f"Fiche métier : {m['nom']}",
        "contenu": contenu,
        "source": None,
        "type_source": "complementaire",
        "date_verification": None,
        "statut": "a_verifier",
    })

sortie = Path("data") / "connaissances" / "fiches_metiers.json"
sortie.write_text(
    json.dumps(fiches, ensure_ascii=False, indent=2), encoding="utf-8"
)
print(f"{len(fiches)} fiches créées dans {sortie}")