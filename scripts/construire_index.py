"""Construit les index de recherche dans `secteurs/<nom>/index/` : mots-clés (bm25.pkl) et vecteurs (vecteurs.npy
+ ids.json).

Usage : uv run python scripts/construire_index.py [--secteur cabinet_dentaire] [--sans-vecteurs]
Les vecteurs demandent VOYAGE_API_KEY (dans .env) ; --sans-vecteurs ne construit que BM25.
"""

import argparse

from assistant_rh.config import SECTEUR_DEFAUT
from assistant_rh.corpus.stockage import lire_passages
from assistant_rh.recherche.motscles import IndexMotsCles
from assistant_rh.recherche.vecteurs import IndexVecteurs, VectoriseurVoyage
from assistant_rh.secteur import charger_secteur, secteurs_disponibles


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--secteur", choices=secteurs_disponibles(), default=SECTEUR_DEFAUT)
    parser.add_argument("--sans-vecteurs", action="store_true", help="ne construire que l'index mots-clés")
    args = parser.parse_args()

    secteur = charger_secteur(args.secteur)
    index_dir = secteur.index_dir
    passages = lire_passages(secteur.passages_jsonl)
    IndexMotsCles.construire(passages).sauver(index_dir / "bm25.pkl")
    print(f"BM25 : {len(passages)} passages -> {index_dir / 'bm25.pkl'}")
    if args.sans_vecteurs:
        return
    IndexVecteurs.construire(passages, VectoriseurVoyage()).sauver(index_dir)
    print(f"Vecteurs : {len(passages)} passages -> {index_dir}")


if __name__ == "__main__":
    main()
