"""Toutes les constantes du projet."""

from pathlib import Path

# Modèles Claude
MODELE_BASE = "claude-opus-5-5"
MODELE_JUGE = "claude-opus-5-5"
MODELE_SONNET = "claude-sonnet-5-5"
MODELE_HAIKU = "claude-haiku-5-5"

# Modèles Voyage : identifiants à vérifier sur docs.voyageai.com
MODELE_EMBEDDING = "voyage-4"  # vérifié sur docs.voyageai.com le 26/11/2026 (génération 4, multilingue)
MODELE_RERANK = "rerank-2.5"  # à vérifier sur docs.voyageai.com

# Récupération
NB_PASSAGES = 8
NB_CANDIDATS = 30
RRF_K = 60

# Limites
TAILLE_MAX_PASSAGE = 2500
QUESTION_MAX = 1000
PLAFOND_QUESTIONS_JOUR = 100

# Prix en $ par million de tokens
PRIX = {
    "claude-opus-5-5": {"input": 4.0, "output": 20.0, "cache_read": 0.20},
    "claude-sonnet-5-5": {"input": 2.0, "output": 10.0, "cache_read": 0.10},
    "claude-haiku-5-5": {"input": 0.10, "output": 0.50, "cache_read": 0.01},
}

# Chemins des données
RACINE = Path(__file__).resolve().parents[2]
DATA_DIR = RACINE / "data"
PASSAGES_JSONL = DATA_DIR / "passages.jsonl"
INDEX_DIR = DATA_DIR / "index"

# Avertissement affiché avec chaque réponse
AVERTISSEMENT = "Information générale, pas un conseil juridique. Textes à jour au {date}."
