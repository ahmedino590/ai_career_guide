"""API WIJHA : expose le moteur d'orientation au front-end.

Lancement :  uvicorn api:app --reload --port 8000
Documentation interactive : http://localhost:8000/docs
"""
import os
import tempfile

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from src.ai_explainer import conseils_secours, generer_conseils
from src.bulletin_analyzer import analyser_bulletin_pdf
from src.chatbot import envoyer_message
from src.data_loader import charger_metiers_par_filiere
from src.scoring import recommander
from frontend_routes import router as front_router

app = FastAPI(title="WIJHA – IA d'orientation", version="0.1")

app.include_router(front_router)

# Démo uniquement : à restreindre à l'adresse du front-end en production.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

MESSAGE_SECOURS_CHAT = (
    "Je suis momentanément indisponible. Tu peux relire tes recommandations "
    "ou réessayer dans un instant. Rappel : je donne des pistes, "
    "c'est toi qui décides."
)


class DemandeRecommandation(BaseModel):
    notes: dict[str, float] = Field(default_factory=dict)
    interets: dict[str, float] = Field(default_factory=dict)
    niveau: str = "lycee"                    # "college" ou "lycee"
    priorites: list[str] = Field(default_factory=list)
    nombre: int = 3
    avec_explication: bool = True


class DemandeChat(BaseModel):
    question: str
    historique: list[dict[str, str]] = Field(default_factory=list)
    profil: dict | None = None


def section_filieres(resultats):
    """Section 5 écrite par Python : noms et scores exacts, sans invention."""
    lignes = [
        "### 5. Réfléchir à mon orientation",
        "",
        "Voici les filières proposées par le calcul, à partir de tes notes "
        "et de tes intérêts :",
        "",
    ]
    for rang, r in enumerate(resultats, start=1):
        lignes.append(f"{rang}. {r['nom']} : {r['score']}/100")
    lignes += [
        "",
        "Ce sont des pistes à explorer avec ta famille et tes professeurs. "
        "C'est toi qui décides.",
    ]
    return "\n".join(lignes)


def remplacer_section_5(texte, resultats):
    """Remplace la section 5 du modèle par la version calculée par Python."""
    debut = texte.find("### 5.")
    if debut == -1:
        return texte
    return texte[:debut].rstrip() + "\n\n" + section_filieres(resultats)


@app.get("/sante")
def sante():
    return {"statut": "ok"}


@app.post("/recommander")
def api_recommander(d: DemandeRecommandation):
    try:
        resultats = recommander(
            d.notes, d.interets, niveau=d.niveau,
            nombre=d.nombre, priorites=d.priorites or None,
        )
    except NotImplementedError as e:
        raise HTTPException(status_code=501, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

    for r in resultats:
        r["metiers"] = [
            {"nom": m["nom"], "competences": m.get("competences", [])}
            for m in charger_metiers_par_filiere(r["id"])
        ]

    explication, source = None, None
    if d.avec_explication:
        try:
            explication = generer_conseils(
                d.notes, d.interets, resultats, d.priorites
            )
            explication = remplacer_section_5(explication, resultats)
            source = "ia"
        except Exception:
            explication = conseils_secours(d.interets, resultats, d.priorites)
            source = "secours"

    return {"recommandations": resultats,
            "explication": explication,
            "source_explication": source}


@app.post("/chat")
def api_chat(d: DemandeChat):
    historique = list(d.historique)
    try:
        reponse = envoyer_message(d.question, historique, d.profil)
        return {"reponse": reponse, "historique": historique, "secours": False}
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception:
        return {"reponse": MESSAGE_SECOURS_CHAT,
                "historique": d.historique, "secours": True}


@app.post("/bulletin")
async def api_bulletin(fichier: UploadFile = File(...)):
    if not (fichier.filename or "").lower().endswith(".pdf"):
        raise HTTPException(status_code=422, detail="Le fichier doit être un PDF.")
    contenu = await fichier.read()
    if len(contenu) > 5 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="PDF trop volumineux (5 Mo max).")

    chemin = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            tmp.write(contenu)
            chemin = tmp.name
        resultat = analyser_bulletin_pdf(chemin)
    except Exception:
        raise HTTPException(status_code=422, detail="Bulletin illisible.")
    finally:
        if chemin and os.path.exists(chemin):
            os.remove(chemin)

    # Le texte brut du bulletin n'est pas renvoyé (données personnelles).
    resultat.pop("texte_extrait", None)
    resultat["a_verifier_par_eleve_et_parent"] = True
    return resultat