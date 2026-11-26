"""Calcule une fois les réponses des 5 exemples de la démo et les écrit dans `data/exemples.json`.

Usage : `uv run python scripts/precalculer_exemples.py [--seul N]` (N de 1 à 5 : ne recalcule que cet exemple,
les autres réponses du fichier sont gardées)
Utilise l'assistant réel (`charger_assistant()` : modèle et réglages retenus, `config.py`). Coût visé : moins
de 0,20 $ en tout ; le script s'arrête avant de dépasser ce budget. Les clés sont lues dans `.env` et ne sont
jamais affichées.
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

from dotenv import load_dotenv  # noqa: E402

from app.exemples import EXEMPLES, charger_exemples, chemin_exemples  # noqa: E402
from app.plafond import PARIS  # noqa: E402
from assistant_rh.pipeline import charger_assistant  # noqa: E402

BUDGET_USD = 0.20
COUT_MAX_UNE_QUESTION = 0.05  # marge : une question coûte environ 0,02 $ avec Sonnet 5.5


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seul", type=int, choices=range(1, len(EXEMPLES) + 1))
    args = parser.parse_args()
    load_dotenv(RACINE / ".env")
    assistant = charger_assistant()
    gardes = charger_exemples() if args.seul else {}
    sortie, total = [], 0.0
    for i, q in enumerate(EXEMPLES, 1):
        if args.seul and i != args.seul and q in gardes:
            sortie.append({"question": q, "reponse": gardes[q].model_dump(mode="json")})
            continue
        if total + COUT_MAX_UNE_QUESTION > BUDGET_USD:
            print(f"arrêt : budget de {BUDGET_USD:.2f} $ presque atteint ({total:.4f} $)")
            return 1
        r = assistant.repondre(q)
        total += r.cout_usd
        etat = f"REFUS ({r.raison_refus})" if r.refus else (f"{len(r.citations)} citations, "
                                                           f"{len(r.phrases_sans_source)} sans source")
        print(f"- {q}\n  {etat} · {r.cout_usd:.4f} $ · {r.duree_s:.1f} s\n  {r.texte}\n")
        sortie.append({"question": q, "reponse": r.model_dump(mode="json")})
    chemin = chemin_exemples()
    chemin.write_text(json.dumps({"genere_le": datetime.now(PARIS).isoformat(timespec="seconds"),
                                  "exemples": sortie}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"écrit : {chemin} · coût total {total:.4f} $")
    return 0


if __name__ == "__main__":
    sys.exit(main())
