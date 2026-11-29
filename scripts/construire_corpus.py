"""Construit `secteurs/<nom>/passages.jsonl` d'après la clé `sources` de `secteur.yaml` : Code du travail
(legi-data), un code de l'archive LEGI de la DILA (Code de la consommation), convention collective (dump KALI de
la DILA) et documents du secteur (`documents/`).

Usage : uv run python scripts/construire_corpus.py [--secteur cabinet_dentaire]

Les sources sont des données non fiables : elles sont téléchargées dans data/brut/ (ignoré par git),
lues avec json / xml.etree uniquement, jamais exécutées.
"""

import argparse
import logging
import sys
import urllib.request
from collections import Counter
from pathlib import Path

from assistant_rh.config import DATA_DIR, SECTEUR_DEFAUT
from assistant_rh.corpus.dila import extraire_convention
from assistant_rh.corpus.entreprise import importer_document_entreprise
from assistant_rh.corpus.legi import extraire_code, importer_code
from assistant_rh.corpus.legifrance import importer_code_du_travail, importer_convention
from assistant_rh.corpus.stockage import ecrire_passages
from assistant_rh.modeles import Passage
from assistant_rh.secteur import Secteur, charger_secteur, secteurs_disponibles, verifier_secteur

BRUT = DATA_DIR / "brut"


def telecharger(url: str, dest: Path) -> None:
    if dest.exists():
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    print(f"Téléchargement {url}")
    urllib.request.urlretrieve(url, dest)


def _champs(source: dict, type_: str, *cles: str) -> list:
    manquants = [c for c in cles if c not in source]
    if manquants:
        raise ValueError(f"source {type_} : champ(s) manquant(s) : {', '.join(manquants)}")
    return [source[c] for c in cles]


def construire(secteur: Secteur, brut: Path = BRUT) -> list[Passage]:
    """Passages du secteur, dans l'ordre de ses `sources` ; télécharge dans `brut` ce qui n'y est pas déjà."""
    if not secteur.sources:
        raise ValueError(f"Secteur {secteur.nom} : la fiche n'a pas de `sources` (voir secteurs/_modele/secteur.yaml)")
    passages: list[Passage] = []
    for source in secteur.sources:
        type_ = source.get("type")
        if type_ == "legi":
            url, jour = _champs(source, "legi", "url", "date")
            code_json = brut / "legi" / url.rsplit("/", 1)[-1]
            telecharger(url, code_json)
            passages += importer_code_du_travail(code_json, jour)
        elif type_ == "legi_dila":
            url, legitext, code, titre, themes, jour = _champs(
                source, "legi_dila", "url", "legitext", "code", "titre", "themes", "date")
            extrait = brut / "dila_legi" / f"extrait_{legitext}"
            if not extrait.exists():
                archive = brut / "dila_legi" / "legi_global.tar.gz"
                telecharger(url, archive)
                print(f"{extraire_code(archive, legitext, extrait)} fichiers extraits pour {legitext}")
            passages += importer_code(extrait, code, titre, themes, jour)
        elif type_ == "kali":
            url, idcc, jour = _champs(source, "kali", "url", "idcc", "date")
            archive = brut / "dila" / "kali_global.tar.gz"
            extrait = brut / "dila" / f"extrait_{idcc}"
            telecharger(url, archive)
            if not extrait.exists():
                print(f"{extraire_convention(archive, idcc, extrait)} fichiers extraits pour l'IDCC {idcc}")
            passages += importer_convention(extrait, idcc, jour)
        elif type_ == "document":
            fichier, niveau, titre, jour = _champs(source, "document", "fichier", "niveau", "titre", "date")
            passages += importer_document_entreprise(secteur.documents_dir / fichier, niveau, titre, jour)
        else:
            raise ValueError(f"Secteur {secteur.nom} : type de source inconnu : {type_!r} "
                             "(legi, legi_dila, kali ou document)")
    return passages


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--secteur", choices=secteurs_disponibles(), default=SECTEUR_DEFAUT)
    args = ap.parse_args()
    secteur = charger_secteur(args.secteur)
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    passages = construire(secteur)
    verifier_secteur(secteur, passages)
    ecrire_passages(passages, secteur.passages_jsonl)

    par_niveau = Counter(p.niveau for p in passages)
    articles = len({(p.id.split(":")[0], p.article) for p in passages})
    print(f"{len(passages)} passages ({articles} articles) -> {secteur.passages_jsonl}")
    for niveau, n in sorted(par_niveau.items()):
        print(f"  {niveau}: {n} passages")
    return 0


if __name__ == "__main__":
    sys.exit(main())
