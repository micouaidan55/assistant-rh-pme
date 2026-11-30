"""Construit les index de recherche dans `secteurs/<nom>/index/` : mots-clés (bm25.pkl) et vecteurs (vecteurs.npy
+ ids.json).

Usage : uv run python scripts/construire_index.py [--secteur cabinet_dentaire] [--sans-vecteurs] [--contexte N]
        [--sortie DOSSIER]
Les vecteurs demandent VOYAGE_API_KEY (dans .env) ; --sans-vecteurs ne construit que BM25. --contexte : intitulés
de contexte ajoutés au texte des passages pour les vecteurs (défaut CONTEXTE_PASSAGES, lus dans
`index/contextes.json`, voir scripts/construire_contextes.py). --sortie : autre dossier (essais).
"""

import argparse

from pathlib import Path

from assistant_rh.config import CONTEXTE_PASSAGES, SECTEUR_DEFAUT
from assistant_rh.corpus.contexte import lire_contextes
from assistant_rh.corpus.stockage import lire_passages
from assistant_rh.recherche.motscles import IndexMotsCles
from assistant_rh.recherche.vecteurs import IndexVecteurs, VectoriseurVoyage
from assistant_rh.secteur import charger_secteur, secteurs_disponibles


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--secteur", choices=secteurs_disponibles(), default=SECTEUR_DEFAUT)
    parser.add_argument("--sans-vecteurs", action="store_true", help="ne construire que l'index mots-clés")
    parser.add_argument("--contexte", type=int, default=CONTEXTE_PASSAGES, help="intitulés de contexte (0 = aucun)")
    parser.add_argument("--sortie", type=Path, default=None, help="dossier des index (défaut : index/ du secteur)")
    args = parser.parse_args()

    secteur = charger_secteur(args.secteur)
    index_dir = args.sortie or secteur.index_dir
    passages = lire_passages(secteur.passages_jsonl)
    IndexMotsCles.construire(passages).sauver(index_dir / "bm25.pkl")
    print(f"BM25 : {len(passages)} passages -> {index_dir / 'bm25.pkl'}")
    if args.sans_vecteurs:
        return
    contextes = lire_contextes(secteur.index_dir / "contextes.json", args.contexte)
    IndexVecteurs.construire(passages, VectoriseurVoyage(), contextes).sauver(index_dir)
    print(f"Vecteurs : {len(passages)} passages ({len(contextes)} avec contexte, {args.contexte} intitulés) -> {index_dir}")


if __name__ == "__main__":
    main()
