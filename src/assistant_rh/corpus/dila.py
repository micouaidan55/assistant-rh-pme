"""Extraction sûre des fichiers d'une convention depuis le dump KALI de la DILA.

L'archive est une donnée non fiable : on ne la décompresse jamais en entier, on lit
les membres en flux et on n'écrit que les fichiers de la convention demandée.
"""

import re
import tarfile
from pathlib import Path, PurePosixPath

_RACINE_DUMP = "kali/global/"
_TEXTE_CID = re.compile(rb'<TEXTE cid="(KALITEXT\d+)"')
_DOSSIERS = ("conteneur/", "section_ta/", "texte/struct/", "article/")


def _chemin_sur(nom: str) -> PurePosixPath | None:
    """Chemin relatif sous kali/global/, ou None s'il est absolu, remonte (..) ou sort du dump."""
    chemin = PurePosixPath(nom)
    if chemin.is_absolute() or ".." in chemin.parts or not nom.startswith(_RACINE_DUMP):
        return None
    return PurePosixPath(nom[len(_RACINE_DUMP):])


def extraire_convention(archive: Path, idcc: str, destination: Path) -> int:
    """Copie dans `destination` les fichiers XML (conteneur, textes, sections, articles) de l'IDCC.

    Retourne le nombre de fichiers écrits.
    """
    textes: set[str] = set()
    ecrits = 0
    # le NUM du conteneur : celui de <META_CONTENEUR>, pas un autre <NUM> du fichier
    cible = re.compile(rb"<META_CONTENEUR>.*?<NUM>" + re.escape(idcc.encode()) + rb"</NUM>", re.S)
    with tarfile.open(archive, "r|gz") as tar:
        for membre in tar:
            if not membre.isfile():
                continue
            rel = _chemin_sur(membre.name)
            if rel is None or not str(rel).startswith(_DOSSIERS) or rel.suffix != ".xml":
                continue
            contenu = tar.extractfile(membre).read()
            garde = False
            if str(rel).startswith("conteneur/"):
                garde = bool(cible.search(contenu))
                if garde:
                    textes |= {t.decode() for t in re.findall(rb'idtxt="(KALITEXT\d+)"', contenu)}
            elif str(rel).startswith("texte/struct/"):
                garde = rel.stem in textes
            else:
                m = _TEXTE_CID.search(contenu)
                garde = bool(m) and m.group(1).decode() in textes
            if garde:
                sortie = destination / rel
                sortie.parent.mkdir(parents=True, exist_ok=True)
                sortie.write_bytes(contenu)
                ecrits += 1
    return ecrits
