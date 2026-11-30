"""Toutes les constantes du projet."""

# ============================================================================================================
# MOTEUR FIGÉ LE 30/11/2026 (tâche 9 de la version 2). Réglages retenus aux tâches 7 et 8
# (secteurs/*/DECISIONS.md) ; plus aucun changement de recherche, de consigne commune ni de détecteur après ce point :
#   - Sonnet 5.5, effort `low` (MODELE_RETENU, EFFORT_RETENU) ;
#   - NB_PASSAGES = 12 ; union 100 + 10 ; socle « mixte » ;
#   - CONTEXTE_PASSAGES = 0, REFORMULATION = "aucune", PLACES_DIVERSITE = 0 (options gardées, désactivées,
#     pour pouvoir refaire les essais) ;
#   - consignes identiques à la v1 (règle 7 retirée) ; détecteur de phrases sans source identique à la v1 ;
#   - seuil de refus avant appel : dans la fiche de chaque secteur, recalibré sur dev le 30/11.
# ============================================================================================================

from pathlib import Path

# Modèles Claude
MODELE_BASE = "claude-opus-5-5"
MODELE_JUGE = "claude-opus-5-5"
MODELE_SONNET = "claude-sonnet-5-5"
MODELE_HAIKU = "claude-haiku-5-5"
# Modèle retenu à la tâche 11 (secteurs/cabinet_dentaire/RESULTATS.md) : le moins cher qui tient le plus d'objectifs sur le jeu test
MODELE_RETENU = MODELE_SONNET
EFFORT_RETENU = "low"

# Modèles Voyage : identifiants à vérifier sur docs.voyageai.com
MODELE_EMBEDDING = "voyage-4"  # vérifié sur docs.voyageai.com le 26/11/2026 (génération 4, multilingue)
MODELE_RERANK = "rerank-2.5"  # à vérifier sur docs.voyageai.com

# Récupération
# Passages retenus après reclassement (avant le socle). 8 en version 1 ; 12 depuis la tâche 7 de la version 2
# (secteurs/cabinet_dentaire/DECISIONS.md, 30/11/2026) : sur dev, 80 → 83 % au dentaire et 65 → 68 % à la
# boutique, coût estimé ≈ 0,021 $ par question avec Sonnet `low` (0,018 $ avec 8).
NB_PASSAGES = 12
NB_CANDIDATS = 30  # par source (BM25, sens) avant la fusion RRF
RRF_K = 60
# Candidats donnés au reclasseur, et leur origine : fusion RRF (« hybride »), recherche par le sens seule
# (« sens » : NB_CANDIDATS_RECLASSEMENT) ou « union » (ces candidats du sens + NB_CANDIDATS_MOTSCLES de BM25).
# Réglage du 26/11/2026 (secteurs/cabinet_dentaire/DECISIONS.md) : union 100 + 10, socle « mixte » : 80 % sur dev (56 % avant).
NB_CANDIDATS_RECLASSEMENT = 100
NB_CANDIDATS_MOTSCLES = 10
SOURCE_CANDIDATS = "union"
# Contexte d'un passage (intitulés des parties qui le contiennent, `index/contextes.json`) ajouté à son texte pour
# les vecteurs (à la construction de l'index) et pour le reclasseur : nombre d'intitulés gardés, du plus précis
# (« Section 6 : Droit de rétractation… ») au plus général ; 0 = pas de contexte. Essais de la tâche 7 de la
# version 2 : secteurs/cabinet_dentaire/DECISIONS.md.
CONTEXTE_PASSAGES = 0
# Question reformulée par Haiku (question + termes juridiques, recherche/reformulation.py) : étapes où elle sert,
# « aucune », « motscles » (BM25), « reclasseur » ou « les_deux ». Essai (c) de la tâche 7 de la version 2.
REFORMULATION = "aucune"
# Diversité par niveau de texte (essai (e) de la tâche 7 de la version 2) : après reclassement, jusqu'à
# PLACES_DIVERSITE places des NB_PASSAGES retenus vont au meilleur passage de chaque niveau (loi, convention…)
# absent des retenus mais présent dans les FENETRE_DIVERSITE premiers ; 0 = les NB_PASSAGES premiers, strictement.
PLACES_DIVERSITE = 0
FENETRE_DIVERSITE = 30

# Socle de hiérarchie des normes : ses ids sont dans la fiche du secteur (`secteurs/<nom>/secteur.yaml`).
# Ajouté après les NB_PASSAGES passages, note_type « socle » (hors seuils de refus), selon REGLE_SOCLE :
# « jamais », « mixte » (les passages retenus mêlent au moins deux niveaux) ou « toujours ».
REGLE_SOCLE = "mixte"

# Mode de recherche. Les seuils de refus avant appel sont dans la fiche du secteur.
MODE_RECHERCHE = "hybride_reclasse"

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

# Chemins : `data/` garde les téléchargements bruts (ignorés par git) et le compteur ; tout ce qui est propre à un
# secteur (passages, index, documents, évaluation) est dans `secteurs/<nom>/`.
RACINE = Path(__file__).resolve().parents[2]
DATA_DIR = RACINE / "data"
SECTEURS_DIR = RACINE / "secteurs"
SECTEUR_DEFAUT = "cabinet_dentaire"

# Avertissement affiché avec chaque réponse
AVERTISSEMENT = "Information générale, pas un conseil juridique. Textes à jour au {date}."
