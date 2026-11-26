"""Construit les index de recherche dans data/index/ : mots-clés (bm25.pkl) et vecteurs (vecteurs.npy + ids.json).

Usage : uv run python scripts/construire_index.py [--sans-vecteurs]
Les vecteurs demandent VOYAGE_API_KEY (dans .env) ; --sans-vecteurs ne construit que BM25.
"""

import argparse

from assistant_rh.config import INDEX_DIR, PASSAGES_JSONL
from assistant_rh.corpus.stockage import lire_passages
from assistant_rh.recherche.motscles import IndexMotsCles
from assistant_rh.recherche.vecteurs import IndexVecteurs, VectoriseurVoyage


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sans-vecteurs", action="store_true", help="ne construire que l'index mots-clés")
    args = parser.parse_args()

    passages = lire_passages(PASSAGES_JSONL)
    IndexMotsCles.construire(passages).sauver(INDEX_DIR / "bm25.pkl")
    print(f"BM25 : {len(passages)} passages -> {INDEX_DIR / 'bm25.pkl'}")
    if args.sans_vecteurs:
        return
    IndexVecteurs.construire(passages, VectoriseurVoyage()).sauver(INDEX_DIR)
    print(f"Vecteurs : {len(passages)} passages -> {INDEX_DIR}")


if __name__ == "__main__":
    main()
