"""Routes compatibles avec le front-end WIJHA (web Next.js et mobile Expo).

Le front attend :
  GET  /api/v1/dashboard
  POST /api/v1/school-reports        (champ de fichier : "file")
  POST /api/v1/assistant/messages    ({"message": "..."} -> {"reply": "..."})

ATTENTION : version de DÉMO. Il n'y a ni comptes ni authentification :
une seule session en mémoire, partagée par tous les appareils connectés.
"""
import os
import tempfile
import unicodedata

from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel, Field

from src.ai_explainer import analyser_niveau_notes, appeler_ollama
from src.bulletin_analyzer import analyser_bulletin_pdf
from src.chatbot import envoyer_message
from src.data_loader import charger_metiers_par_filiere
from src.scoring import recommander

router = APIRouter(prefix="/api/v1")

SESSION = {
    "prenom": "Élève",
    "age": 14,
    "niveau": "lycee",
    "notes": {},
    "interets": {},
    "priorites": [],
    "historique": []
}

CLES_MATIERES = {
    "math": "mathematiques", "mathematique": "mathematiques",
    "mathematiques": "mathematiques",
    "physique": "physique", "physique chimie": "physique",
    "physique-chimie": "physique",
    "svt": "svt", "sciences de la vie et de la terre": "svt",
    "francais": "francais", "arabe": "arabe", "anglais": "anglais",
    "histoire": "histoire_geo", "geographie": "histoire_geo",
    "histoire geographie": "histoire_geo", "histoire-geographie": "histoire_geo",
    "histoire-geo": "histoire_geo", "histoire_geo": "histoire_geo",
    "informatique": "informatique", "technologie": "technologie",
}
NOMS_MATIERES = {
    "mathematiques": "Mathématiques", "physique": "Physique-chimie",
    "svt": "SVT", "francais": "Français", "arabe": "Arabe",
    "anglais": "Anglais", "histoire_geo": "Histoire-géo",
    "informatique": "Informatique", "technologie": "Technologie",
}
NOMS_INTERETS = {
    "programmation": "Programmation", "cybersecurite": "Cybersécurité",
    "sciences": "Sciences", "sante": "Santé", "electronique": "Électronique",
    "commerce": "Commerce", "langues": "Langues",
    "creativite": "Créativité", "societe": "Droit et société",
}
MESSAGE_SECOURS = ("Je suis momentanément indisponible. Réessaie dans un "
                   "instant. Je donne des pistes, c'est toi qui décides.")


def _normaliser(texte):
    t = unicodedata.normalize("NFD", str(texte).strip().lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


def cles_notes(notes):
    """Convertit {'Mathématiques': 17} en {'mathematiques': 17}. Ignore l'inconnu."""
    out = {}
    for nom, val in notes.items():
        cle = CLES_MATIERES.get(_normaliser(nom))
        try:
            v = float(val)
        except (TypeError, ValueError):
            continue
        if cle and 0 <= v <= 20:
            out[cle] = v
    return out


class Profil(BaseModel):
    prenom: str = "Élève"
    age: int = 14
    niveau: str = "lycee"
    notes: dict[str, float] = Field(default_factory=dict)
    interets: dict[str, float] = Field(default_factory=dict)
    priorites: list[str] = Field(default_factory=list)


class Message(BaseModel):
    message: str


@router.post("/demo/profil")
def definir_profil(p: Profil):
    """Remplit la session de démo (notes + intérêts saisis hors du front)."""
    SESSION.update(
        prenom=p.prenom,
        age=p.age,
        niveau=p.niveau,
        notes=cles_notes(p.notes),
        interets=p.interets,
        priorites=p.priorites,
        historique=[]
    )
    return {"ok": True, "notes_reconnues": sorted(SESSION["notes"])}


@router.post("/assistant/messages")
def assistant(m: Message):
    profil = {
        "age": SESSION["age"],
        "niveau": SESSION["niveau"],
        "notes_sur_20": SESSION["notes"],
        "interets_sur_5": SESSION["interets"]
    }
    try:
        reponse = envoyer_message(m.message, SESSION["historique"], profil)
        return {"reply": reponse}
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception:
        return {"reply": MESSAGE_SECOURS}


@router.post("/school-reports")
async def rapport(file: UploadFile = File(...)):
    if not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(status_code=422,
                            detail="Seuls les bulletins PDF avec texte sont lus.")
    contenu = await file.read()
    if len(contenu) > 5 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="PDF trop volumineux.")
    chemin = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            tmp.write(contenu)
            chemin = tmp.name
        res = analyser_bulletin_pdf(chemin)
    except Exception:
        raise HTTPException(status_code=422, detail="Bulletin illisible.")
    finally:
        if chemin and os.path.exists(chemin):
            os.remove(chemin)
    notes = cles_notes(res.get("notes", {}))
    if not notes:
        raise HTTPException(status_code=422, detail="Aucune note reconnue.")
    SESSION["notes"].update(notes)
    return {"jobId": "session-demo"}


def construire_dashboard():
    notes, interets = SESSION["notes"], SESSION["interets"]
    niveau = SESSION.get("niveau", "lycee")
    moyenne = round(sum(notes.values()) / len(notes), 1) if notes else 0
    completion = round(50 * min(len(notes), 8) / 8 + 50 * min(len(interets), 9) / 9)

    careers = []
    if notes or interets:
        try:
            top = recommander(
                notes, interets,
                niveau=niveau,
                nombre=3,
                priorites=SESSION["priorites"] or None
            )
        except Exception:
            top = []
        vus = set()
        for f in top:
            score_affiche = f["score"] if f["score"] is not None else 0
            for m in charger_metiers_par_filiere(f["id"]):
                if m["id"] in vus:
                    continue
                vus.add(m["id"])
                comp = ", ".join(m.get("competences", []))
                careers.append({
                    "id": f"career_{m['id']}",
                    "title": m["nom"],
                    "category": f["nom"],
                    "description": f"Compétences : {comp}" if comp else "",
                    "match": score_affiche,
                    "studyYears": m.get("annees_etudes", 0),
                })
    return {
        "user": {
            "id": "session-demo",
            "firstName": SESSION["prenom"],
            "age": SESSION["age"]
        },
        "profileCompletion": completion,
        "average": moyenne,
        "discoveredCareers": len(careers),
        "interests": [
            {"name": NOMS_INTERETS.get(k, k), "score": round(v / 5 * 100)}
            for k, v in interets.items()
        ],
        "subjects": [
            {"name": NOMS_MATIERES.get(k, k), "score": v, "trend": 0}
            for k, v in notes.items()
        ],
        "careers": careers,
    }


@router.get("/dashboard")
def dashboard():
    return construire_dashboard()


def points_du_bulletin(notes):
    """Points forts et matières à renforcer, calculés par Python."""
    forts = sorted([m for m, v in notes.items() if v >= 14],
                   key=lambda m: -notes[m])[:3]
    a_renforcer = sorted([m for m, v in notes.items() if v <= 13],
                         key=lambda m: notes[m])[:3]
    return forts, a_renforcer


def texte_secours_bulletin(notes, moyenne, forts, a_renforcer):
    noms = lambda cles: ", ".join(NOMS_MATIERES.get(c, c) for c in cles)
    lignes = [f"Ta moyenne sur les matières lues est de {moyenne}/20."]
    if forts:
        lignes.append(f"Tes points forts : {noms(forts)}.")
    if a_renforcer:
        lignes.append(f"Matières à renforcer : {noms(a_renforcer)}. "
                      "Révise-les un peu chaque semaine, par petites séances.")
    lignes.append("Ces résultats sont des repères, pas un jugement sur toi.")
    return " ".join(lignes)


def prompt_bulletin(notes, moyenne, forts, a_renforcer):
    niveaux = analyser_niveau_notes(notes)
    lignes_notes = "\n".join(
        f"- {NOMS_MATIERES.get(m, m)} : {v}/20 ({niveaux[m]['niveau']})"
        for m, v in notes.items())
    noms = lambda cles: ", ".join(NOMS_MATIERES.get(c, c) for c in cles) or "aucune"
    plus_faible = min(notes, key=notes.get)
    nom_faible = NOMS_MATIERES.get(plus_faible, plus_faible)
    return f"""Tu aides un élève marocain à comprendre son bulletin.
Tu es un assistant numérique, pas un conseiller humain.

NOTES ET NIVEAUX CALCULES PAR PYTHON :
{lignes_notes}

Moyenne : {moyenne}/20
Points forts : {noms(forts)}
Matières à renforcer : {noms(a_renforcer)}
Matière la moins forte : {nom_faible} ({notes[plus_faible]}/20)

CONSIGNES :
- Réponds en 100 mots maximum, en phrases simples, sans titres ni listes.
- Utilise "tu". Ne suppose pas le genre de l'élève.
- Reprends exactement le niveau indiqué pour chaque matière :
  écris "très bon résultat" seulement pour le niveau "Très bon résultat",
  et "bon résultat" pour le niveau "Bon résultat".
- Commence par les points forts, puis donne une méthode concrète
  pour chaque matière à renforcer.
- Si aucune matière n'est à renforcer, propose une façon concrète de
  progresser encore en {nom_faible}, sans la présenter comme un problème.
- N'écris jamais les mots "capacités", "talent" ni "doué".
- N'invente aucune note. Ne parle d'aucune filière, d'aucun établissement
  ni d'aucun site.
- Termine par une phrase positive.
"""


@router.post("/school-reports/analyse")
def analyser_bulletin_avec_ia():
    notes = SESSION["notes"]
    if not notes:
        raise HTTPException(status_code=422,
                            detail="Envoie d'abord un bulletin.")
    moyenne = round(sum(notes.values()) / len(notes), 1)
    forts, a_renforcer = points_du_bulletin(notes)
    try:
        texte = appeler_ollama(prompt_bulletin(notes, moyenne, forts, a_renforcer))
        if len(texte.strip()) < 40:
            raise RuntimeError("Réponse vide")
        source = "ia"
    except Exception:
        texte = texte_secours_bulletin(notes, moyenne, forts, a_renforcer)
        source = "secours"
    return {
        "moyenne": moyenne,
        "points_forts": [NOMS_MATIERES.get(m, m) for m in forts],
        "a_renforcer": [NOMS_MATIERES.get(m, m) for m in a_renforcer],
        "analyse": texte,
        "source": source,
    }