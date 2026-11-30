"""Construit `secteurs/<nom>/passages.jsonl` d'après la clé `sources` de `secteur.yaml` : Code du travail
(legi-data), un code de l'archive LEGI de la DILA (Code de la consommation), convention collective (dump KALI de
la DILA) et documents du secteur (`documents/`).

Usage : uv run python scripts/construire_corpus.py [--secteur cabinet_dentaire]

Les sources sont des données non fiables : elles sont téléchargées dans data/brut/ (ignoré par git),
lues avec json / xml.etree uniquement, jamais exécutées. Chaque archive garde le nom de son URL
(« Freemium_kali_global_20261108-140000.tar.gz ») et chaque extrait porte le nom de son archive : une nouvelle URL
dans la fiche donne un nouveau téléchargement et un nouvel extrait, jamais l'ancien relu par erreur. Téléchargement
et extraction passent par un nom provisoire « .part », renommé une fois fini : une coupure ne laisse pas un
fichier incomplet sous le nom final.
"""

import argparse
import logging
import shutil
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


PARTIEL = ".part"  # suffixe des fichiers et dossiers en cours d'écriture


def nom_archive(url: str) -> str:
    """Le dernier morceau de l'URL : « …/Freemium_kali_global_20261108-140000.tar.gz » -> ce nom de fichier."""
    nom = url.split("?", 1)[0].rstrip("/").rsplit("/", 1)[-1]
    if not nom or nom in (".", ".."):
        raise ValueError(f"URL sans nom de fichier : {url}")
    return nom


def _sans_extension(nom: str) -> str:
    for ext in (".tar.gz", ".tgz", ".tar", ".json"):
        if nom.endswith(ext):
            return nom[: -len(ext)]
    return nom


def chemins_source(source: dict, brut: Path = BRUT) -> tuple[Path, Path | None]:
    """(fichier téléchargé, dossier d'extrait ou None) d'une source legi, legi_dila ou kali. Le nom de l'extrait
    contient celui de l'archive : changer d'URL change d'extrait. Partagé avec scripts/construire_contextes.py."""
    type_ = source.get("type")
    nom = nom_archive(source["url"])
    if type_ == "legi":
        return brut / "legi" / nom, None
    if type_ == "legi_dila":
        dossier, cle = brut / "dila_legi", source["legitext"]
    elif type_ == "kali":
        dossier, cle = brut / "dila", source["idcc"]
    else:
        raise ValueError(f"pas de fichier téléchargé pour une source {type_!r}")
    return dossier / nom, dossier / f"extrait_{cle}_{_sans_extension(nom)}"


def telecharger(url: str, dest: Path, recuperer=urllib.request.urlretrieve) -> None:
    """Télécharge `url` dans `dest` s'il n'y est pas déjà, en passant par `dest.part` (renommé à la fin)."""
    if dest.exists():
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    partiel = dest.with_name(dest.name + PARTIEL)
    partiel.unlink(missing_ok=True)
    print(f"Téléchargement {url}")
    try:
        recuperer(url, partiel)
    except BaseException:
        partiel.unlink(missing_ok=True)
        raise
    partiel.replace(dest)


def extraire(extraction, archive: Path, cle: str, destination: Path) -> None:
    """`extraction(archive, cle, dossier)` dans `destination.part`, renommé `destination` une fois fini. Rien à
    faire si `destination` existe déjà."""
    if destination.exists():
        return
    partiel = destination.with_name(destination.name + PARTIEL)
    if partiel.exists():
        shutil.rmtree(partiel)
    n = extraction(archive, cle, partiel)
    partiel.mkdir(parents=True, exist_ok=True)  # aucun fichier trouvé : dossier vide, mais extraction finie
    partiel.rename(destination)
    print(f"{n} fichiers extraits pour {cle} ({archive.name})")


def _champs(source: dict, type_: str, *cles: str) -> list:
    manquants = [c for c in cles if c not in source]
    if manquants:
        raise ValueError(f"source {type_} : champ(s) manquant(s) : {', '.join(manquants)}")
    return [source[c] for c in cles]


def construire(secteur: Secteur, brut: Path = BRUT, recuperer=urllib.request.urlretrieve) -> list[Passage]:
    """Passages du secteur, dans l'ordre de ses `sources` ; télécharge dans `brut` ce qui n'y est pas déjà
    (`recuperer(url, chemin)` : urlretrieve, remplacé dans les tests)."""
    if not secteur.sources:
        raise ValueError(f"Secteur {secteur.nom} : la fiche n'a pas de `sources` (voir secteurs/_modele/secteur.yaml)")
    passages: list[Passage] = []
    for source in secteur.sources:
        type_ = source.get("type")
        if type_ == "legi":
            url, jour = _champs(source, "legi", "url", "date")
            code_json, _ = chemins_source(source, brut)
            telecharger(url, code_json, recuperer)
            passages += importer_code_du_travail(code_json, jour)
        elif type_ == "legi_dila":
            url, legitext, code, titre, themes, jour = _champs(
                source, "legi_dila", "url", "legitext", "code", "titre", "themes", "date")
            archive, extrait = chemins_source(source, brut)
            if not extrait.exists():
                telecharger(url, archive, recuperer)
                extraire(extraire_code, archive, legitext, extrait)
            passages += importer_code(extrait, code, titre, themes, jour)
        elif type_ == "kali":
            url, idcc, jour = _champs(source, "kali", "url", "idcc", "date")
            archive, extrait = chemins_source(source, brut)
            if not extrait.exists():
                telecharger(url, archive, recuperer)
                extraire(extraire_convention, archive, idcc, extrait)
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
