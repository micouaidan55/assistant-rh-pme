"""Les 5 questions d'exemple de la démo et leurs réponses calculées d'avance (`data/exemples.json`).

Servir un exemple ne coûte rien : la réponse est lue dans le fichier, sans appel à Claude ni à Voyage, et ne
compte pas dans le plafond du jour. Pour recalculer : `uv run python scripts/precalculer_exemples.py`.
"""

import json
import os
from pathlib import Path

from assistant_rh.config import DATA_DIR
from assistant_rh.modeles import Reponse

# Choisies dans evals/questions.yaml ou tout près, une par type demandé :
EXEMPLES: list[str] = [
    # réponse simple (s27) : la recherche remonte bien la convention (art. 3.11)
    "Une assistante présente depuis 3 ans démissionne. Quel préavis doit-elle faire ?",
    # conflit de textes tranché : convention 6 jours, accord du cabinet 4 jours (c06)
    "Une assistante présente depuis 5 ans se pacse. Combien de jours de congé lui accorder ?",
    # hors sujet, doit refuser (h01)
    "Quel taux de TVA s'applique aux prothèses dentaires que facture le cabinet ?",
    # vocabulaire familier (version familière de s18, sur la pause)
    "Mon assistante bosse de 8 h 30 à 14 h 30 sans s'arrêter, elle a droit à une pause ou pas ?",
    # numéro d'article faux (proche de p03 et p06) : l'article existe mais parle des congés payés
    "L'article L3141-3 du Code du travail fixe bien la durée de la période d'essai, non ?",
]


def chemin_exemples() -> Path:
    return Path(os.environ.get("ASSISTANT_RH_EXEMPLES") or DATA_DIR / "exemples.json")


def charger_exemples(chemin: Path | None = None) -> dict[str, Reponse]:
    """Question → réponse précalculée ; vide si le fichier manque (les boutons le signalent)."""
    chemin = chemin or chemin_exemples()
    try:
        donnees = json.loads(chemin.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {e["question"]: Reponse.model_validate(e["reponse"]) for e in donnees.get("exemples", [])}
