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

# Mode de recherche et seuils de refus avant appel (calibrés aux tâches 8 et 11 ; vides = pas de refus avant appel)
MODE_RECHERCHE = "hybride_reclasse"
SEUILS: dict[str, float] = {}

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
# Écriture en cache : tarif d'entrée × 1,25 (cache de 5 minutes)
FACTEUR_ECRITURE_CACHE = 1.25

# Réponse : modèles qui passent par le repli côté serveur (Haiku 5.5 n'en a pas)
MODELES_AVEC_REPLI = ("claude-opus-5-5", "claude-sonnet-5-5")
BETA_REPLI = "server-side-fallback-2026-07-01"
EFFORT_REPONSE = "low"  # point de départ ; la tâche 11 compare low et medium sur Opus
MAX_TOKENS_REPONSE = 2000

# Une phrase contenant l'un de ces mots (ou un chiffre, ou « article ») est « factuelle » :
# sans citation, elle est signalée comme phrase sans source.
MOTS_FACTUELS = (
    "jour", "jours", "semaine", "semaines", "mois", "an", "ans", "année", "années", "heure", "heures",
    "euro", "euros", "€", "%", "pour cent", "délai", "délais", "préavis", "durée", "indemnité", "indemnités",
    "majoration", "majorations", "minimum", "maximum", "ancienneté", "salaire", "smic",
)

# Chemins des données
RACINE = Path(__file__).resolve().parents[2]
DATA_DIR = RACINE / "data"
PASSAGES_JSONL = DATA_DIR / "passages.jsonl"
INDEX_DIR = DATA_DIR / "index"

# Avertissement affiché avec chaque réponse
AVERTISSEMENT = "Information générale, pas un conseil juridique. Textes à jour au {date}."
