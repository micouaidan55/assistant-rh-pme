"""Calcule une fois les réponses des 5 exemples d'un secteur et les écrit dans `secteurs/<nom>/exemples.json`.

Usage : `uv run python scripts/precalculer_exemples.py [--secteur cabinet_dentaire] [--seul N]` (N de 1 à 5 : ne
recalcule que cet exemple, les autres réponses du fichier sont gardées)
La dépense est ajoutée au poste « exemples » de `evals/resultats/budget_v2.json`.
Utilise l'assistant réel (`charger_assistant(secteur)` : modèle et réglages retenus, `config.py` et fiche du secteur). Coût visé : moins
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

from app.exemples import charger_exemples, chemin_exemples  # noqa: E402
from app.plafond import PARIS  # noqa: E402
from assistant_rh.config import SECTEUR_DEFAUT  # noqa: E402
from assistant_rh.pipeline import charger_assistant  # noqa: E402
from assistant_rh.secteur import charger_secteur, secteurs_disponibles  # noqa: E402
from evals.run_complet import BUDGET_USD as PLAFOND_MESURES  # noqa: E402
from evals.run_complet import Budget  # noqa: E402

BUDGET_USD = 0.20
COUT_MAX_UNE_QUESTION = 0.05  # marge : une question coûte environ 0,02 $ avec Sonnet 5.5


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--secteur", choices=secteurs_disponibles(), default=SECTEUR_DEFAUT)
    parser.add_argument("--seul", type=int)
    args = parser.parse_args()
    secteur = charger_secteur(args.secteur)
    exemples = secteur.exemples
    if args.seul is not None and not 1 <= args.seul <= len(exemples):
        parser.error(f"--seul : de 1 à {len(exemples)}")
    load_dotenv(RACINE / ".env")
    assistant = charger_assistant(secteur)
    chemin = chemin_exemples(secteur)
    gardes = charger_exemples(chemin) if args.seul else {}
    sortie, total = [], 0.0
    budget = Budget(PLAFOND_MESURES)
    for i, q in enumerate(exemples, 1):
        if args.seul and i != args.seul and q in gardes:
            sortie.append({"question": q, "reponse": gardes[q].model_dump(mode="json")})
            continue
        if total + COUT_MAX_UNE_QUESTION > BUDGET_USD:
            print(f"arrêt : budget de {BUDGET_USD:.2f} $ presque atteint ({total:.4f} $)")
            return 1
        r = assistant.repondre(q)
        total += r.cout_usd
        budget.ajouter("exemples", r.cout_usd)
        etat = f"REFUS ({r.raison_refus})" if r.refus else (f"{len(r.citations)} citations, "
                                                           f"{len(r.phrases_sans_source)} sans source")
        print(f"- {q}\n  {etat} · {r.cout_usd:.4f} $ · {r.duree_s:.1f} s\n  {r.texte}\n")
        sortie.append({"question": q, "reponse": r.model_dump(mode="json")})
    chemin.write_text(json.dumps({"genere_le": datetime.now(PARIS).isoformat(timespec="seconds"),
                                  "exemples": sortie}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"écrit : {chemin} · coût total {total:.4f} $")
    return 0


if __name__ == "__main__":
    sys.exit(main())
