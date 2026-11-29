"""Réponses calculées d'avance pour les questions d'exemple d'un secteur (`secteurs/<nom>/exemples.json`).

Les questions sont dans la fiche du secteur (`Secteur.exemples`). Servir un exemple ne coûte rien : la réponse est
lue dans le fichier, sans appel à Claude ni à Voyage, et ne compte pas dans le plafond du jour. Pour recalculer :
`uv run python scripts/precalculer_exemples.py [--secteur cabinet_dentaire]`.
"""

import json
import os
from pathlib import Path

from assistant_rh.modeles import Reponse
from assistant_rh.secteur import Secteur


def chemin_exemples(secteur: Secteur) -> Path:
    """`ASSISTANT_RH_EXEMPLES` (tests, un seul fichier pour tous les secteurs) reste prioritaire sur le fichier
    du secteur ; sans elle, chaque secteur a ses propres exemples."""
    return Path(os.environ.get("ASSISTANT_RH_EXEMPLES") or secteur.exemples_json)


def charger_exemples(chemin: Path) -> dict[str, Reponse]:
    """Question → réponse précalculée ; vide si le fichier manque (les boutons le signalent)."""
    try:
        donnees = json.loads(chemin.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {e["question"]: Reponse.model_validate(e["reponse"]) for e in donnees.get("exemples", [])}
