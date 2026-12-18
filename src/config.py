
import os
from pathlib import Path

from dotenv import load_dotenv

# Chemin principal du projet
BASE_DIR = Path(__file__).resolve().parent.parent

# Chargement du fichier .env
load_dotenv(BASE_DIR / ".env")

# Dossiers du projet
DATA_DIR = BASE_DIR / "data"
KNOWLEDGE_DIR = DATA_DIR / "connaissances"

# Configuration du modèle IA
OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://localhost:11434/api/generate"
)

OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL",
    "qwen3.5:4b"
)

# Paramètres de génération
AI_TIMEOUT = int(os.getenv("AI_TIMEOUT", "180"))
AI_TEMPERATURE = float(os.getenv("AI_TEMPERATURE", "0.2"))

# Informations de l'application
APP_NAME = "AI Career Guide"
APP_LANGUAGE = "fr"
