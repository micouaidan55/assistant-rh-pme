"""Mesure la recherche (bon article dans les 8 passages) pour les 4 modes.

Usage : uv run python evals/run_recherche.py --jeu dev
"""

import argparse
import json
import sys
import time
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import voyageai.error  # noqa: E402
from dotenv import load_dotenv  # noqa: E402

from assistant_rh.config import INDEX_DIR, NB_PASSAGES, PASSAGES_JSONL, RACINE  # noqa: E402
from assistant_rh.corpus.stockage import lire_passages  # noqa: E402
from assistant_rh.recherche.hybride import Recherche  # noqa: E402
from assistant_rh.recherche.motscles import IndexMotsCles  # noqa: E402
from assistant_rh.recherche.reclassement import ReclasseurVoyage  # noqa: E402
from assistant_rh.recherche.vecteurs import IndexVecteurs, VectoriseurVoyage  # noqa: E402
from evals.jeu import charger_jeu  # noqa: E402
from evals.metriques import questions_comptees, rappel_a_k, tableau_markdown, taux_par_mode_type  # noqa: E402

MODES = ("motscles", "sens", "hybride", "hybride_reclasse")
PAUSE_S = 30
ESSAIS = 6


def _avec_reprise(f):
    for essai in range(ESSAIS):
        try:
            return f()
        except voyageai.error.RateLimitError:
            if essai == ESSAIS - 1:
                raise
            print(f"  limite Voyage atteinte, pause de {PAUSE_S} s", flush=True)
            time.sleep(PAUSE_S)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--jeu", choices=("dev", "test"), default="dev")
    args = ap.parse_args()

    load_dotenv(RACINE / ".env")
    passages = lire_passages(PASSAGES_JSONL)
    questions = [q for q in charger_jeu(RACINE / "evals" / "questions.yaml", passages) if q.jeu == args.jeu]
    recherche = Recherche(passages, IndexMotsCles.charger(INDEX_DIR / "bm25.pkl"), IndexVecteurs.charger(INDEX_DIR),
                          VectoriseurVoyage(), ReclasseurVoyage())

    resultats: dict[str, dict[str, list[str]]] = {m: {} for m in MODES}
    for q in questions:
        for mode in MODES:
            notes = _avec_reprise(lambda: recherche.rechercher(q.question, mode, k=NB_PASSAGES))
            resultats[mode][q.id] = [n.passage.id for n in notes]
        print(f"{q.id} fait", flush=True)

    comptees = questions_comptees(questions)
    taux = taux_par_mode_type(questions, resultats)
    detail = [{"id": q.id, "type": q.type, "mode": mode, "attendus": q.articles_attendus,
               "trouves": resultats[mode][q.id],
               "reussite": rappel_a_k(resultats[mode][q.id], q.articles_attendus)}
              for q in comptees for mode in MODES]
    nb_par_type = {t: sum(1 for q in comptees if q.type == t) for t in ("simple", "conflit", "piege")}

    jour = date.today().isoformat()
    dossier = RACINE / "evals" / "resultats"
    dossier.mkdir(exist_ok=True)
    (dossier / f"recherche_{jour}.json").write_text(
        json.dumps({"jeu": args.jeu, "k": NB_PASSAGES, "questions_par_type": nb_par_type, "resultats": detail},
                   ensure_ascii=False, indent=1), encoding="utf-8")
    md = (f"# Recherche : bon article dans les {NB_PASSAGES} passages (jeu {args.jeu}, {jour})\n\n"
          f"Questions comptées : {len(comptees)} ({', '.join(f'{t} {n}' for t, n in nb_par_type.items())}) ; "
          f"hors corpus et questions sans article attendu exclues.\n\n{tableau_markdown(taux)}\n")
    (dossier / f"recherche_{jour}.md").write_text(md, encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
