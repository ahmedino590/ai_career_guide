# WIJHA – IA d'orientation scolaire au Maroc

Assistant qui recommande des filières du lycée à partir des notes et des
intérêts d'un élève de tronc commun, explique les résultats et répond aux
questions sur les métiers. **L'IA conseille, l'élève décide.**

## Fonctionnement
- **Recommandation** : un calcul transparent combine les notes (coefficients
  par filière) et les intérêts. Le résultat est reproductible.
- **Explications et chat** : un modèle de langage local (Ollama, `qwen3.5:4b`)
  explique les résultats et répond à partir d'une base de connaissances
  (`data/connaissances/`), avec un statut de fiabilité pour chaque document.
- **Bulletins** : lecture des bulletins PDF contenant du texte (pas les photos).
- **Données** : le modèle tourne sur l'ordinateur ; rien n'est envoyé à un tiers.

## Installation
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
ollama pull qwen3.5:4b
```

## Configuration (fichier `.env`, jamais sur GitHub)
```
OLLAMA_MODEL=qwen3.5:4b
AI_TIMEOUT=30
```

## Lancement
```bash
uvicorn api:app --host 0.0.0.0 --port 8000
```
Documentation des routes : http://localhost:8000/docs

## Routes principales
- `POST /recommander` : notes + intérêts -> filières classées et explication
- `GET /api/v1/dashboard`, `POST /api/v1/school-reports`,
  `POST /api/v1/assistant/messages` : routes utilisées par le front-end
- `POST /api/v1/demo/profil` : remplit le profil de démonstration

## Tests
```bash
pytest
```

## Base de connaissances
Les fiches métiers sont générées avec `python -m generer_fiches`.
Elles sont au statut `a_verifier` : elles doivent être vérifiées auprès d'une
source officielle avant d'être présentées comme confirmées.

## Limites actuelles
- Version de démonstration : une seule session, sans comptes ni authentification.
- Les filières, coefficients et métiers sont des hypothèses de travail à valider.
- Seuls les bulletins PDF avec texte sont lus.
