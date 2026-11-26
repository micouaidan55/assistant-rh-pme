"""Construit data/passages.jsonl : Code du travail (legi-data) + IDCC 1619 (dump KALI de la DILA)
+ documents inventés du Cabinet dentaire des Tilleuls (data/entreprise/).

Les sources sont des données non fiables : elles sont téléchargées dans data/brut/ (ignoré par git),
lues avec json / xml.etree uniquement, jamais exécutées.
"""

import logging
import sys
import urllib.request
from collections import Counter
from datetime import date
from pathlib import Path

from assistant_rh.config import DATA_DIR, PASSAGES_JSONL
from assistant_rh.corpus.dila import extraire_convention
from assistant_rh.corpus.entreprise import importer_document_entreprise
from assistant_rh.corpus.legifrance import importer_code_du_travail, importer_convention
from assistant_rh.corpus.stockage import ecrire_passages

BRUT = DATA_DIR / "brut"
URL_LEGI = "https://raw.githubusercontent.com/SocialGouv/legi-data/master/data/LEGITEXT000006072050.json"
URL_KALI = "https://echanges.dila.gouv.fr/OPENDATA/KALI/Freemium_kali_global_20261108-140000.tar.gz"
DATE_CODE = date(2026, 11, 20)  # date de mise à jour du dépôt legi-data
DATE_CONVENTION = date(2026, 11, 8)  # date du dump KALI complet (pas d'archives incrémentales)
IDCC = "1619"
ENTREPRISE = DATA_DIR / "entreprise"
DATE_DOCUMENTS_INVENTES = date(2026, 11, 26)  # date de rédaction
DOCUMENTS_INVENTES = [
    ("reglement_interieur.md", "reglement_interieur", "Règlement intérieur — Cabinet dentaire des Tilleuls"),
    ("accord_entreprise.md", "accord_entreprise", "Accord d'entreprise — Cabinet dentaire des Tilleuls"),
]


def telecharger(url: str, dest: Path) -> None:
    if dest.exists():
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    print(f"Téléchargement {url}")
    urllib.request.urlretrieve(url, dest)


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    code_json = BRUT / "legi" / "LEGITEXT000006072050.json"
    archive = BRUT / "dila" / "kali_global.tar.gz"
    extrait = BRUT / "dila" / f"extrait_{IDCC}"
    telecharger(URL_LEGI, code_json)
    telecharger(URL_KALI, archive)
    if not extrait.exists():
        print(f"{extraire_convention(archive, IDCC, extrait)} fichiers extraits pour l'IDCC {IDCC}")

    passages = importer_code_du_travail(code_json, DATE_CODE) + importer_convention(
        extrait, IDCC, DATE_CONVENTION
    )
    for fichier, niveau, titre in DOCUMENTS_INVENTES:
        passages += importer_document_entreprise(ENTREPRISE / fichier, niveau, titre, DATE_DOCUMENTS_INVENTES)
    ecrire_passages(passages, PASSAGES_JSONL)

    par_niveau = Counter(p.niveau for p in passages)
    articles = len({(p.id.split(":")[0], p.article) for p in passages})
    print(f"{len(passages)} passages ({articles} articles) -> {PASSAGES_JSONL}")
    for niveau, n in sorted(par_niveau.items()):
        print(f"  {niveau}: {n} passages")
    return 0


if __name__ == "__main__":
    sys.exit(main())
