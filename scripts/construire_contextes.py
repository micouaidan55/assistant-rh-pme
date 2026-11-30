"""Écrit `secteurs/<nom>/index/contextes.json` : pour chaque passage d'un code ou d'une convention, les intitulés des
parties qui le contiennent (« Livre Ier : … > Titre II : … > Chapitre III : … »).

Usage : uv run python scripts/construire_contextes.py [--secteur cabinet_dentaire]

Lit les sources brutes déjà téléchargées par `scripts/construire_corpus.py` dans data/brut/ (mêmes chemins) ;
`passages.jsonl` n'est pas modifié. À lancer avant `scripts/construire_index.py` quand CONTEXTE_PASSAGES est vrai.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # `scripts` à la racine du dépôt

from assistant_rh.config import DATA_DIR, SECTEUR_DEFAUT  # noqa: E402
from assistant_rh.corpus.contexte import (contextes_des_passages, contextes_legi_data, contextes_xml,  # noqa: E402
                                          id_article)
from assistant_rh.corpus.stockage import lire_passages  # noqa: E402
from assistant_rh.secteur import charger_secteur, secteurs_disponibles  # noqa: E402
from scripts.construire_corpus import chemins_source  # noqa: E402

BRUT = DATA_DIR / "brut"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--secteur", choices=secteurs_disponibles(), default=SECTEUR_DEFAUT)
    args = ap.parse_args()
    secteur = charger_secteur(args.secteur)
    passages = lire_passages(secteur.passages_jsonl)
    ids = {i for i in (id_article(p) for p in passages) if i}

    par_article: dict[str, list[str]] = {}
    for source in secteur.sources:
        type_ = source.get("type")
        if type_ == "legi":
            par_article |= contextes_legi_data(chemins_source(source, BRUT)[0])
        elif type_ in ("legi_dila", "kali"):
            par_article |= contextes_xml(chemins_source(source, BRUT)[1], ids)

    contextes = contextes_des_passages(passages, par_article)
    sortie = secteur.index_dir / "contextes.json"
    sortie.parent.mkdir(parents=True, exist_ok=True)
    sortie.write_text(json.dumps(contextes, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(contextes)} passages sur {len(passages)} avec un contexte -> {sortie}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
