"""Import d'un code depuis l'archive LEGI de la DILA (« Freemium_legi_global »), pour les codes absents de
legi-data (le Code de la consommation de la boutique).

L'archive est une donnée non fiable : on la lit en flux, on n'écrit que les fichiers XML du code demandé (sous
son dossier `LEGITEXT…`), en refusant les chemins absolus, les remontées (..) et tout ce qui n'est pas un
fichier ordinaire ; les fichiers sont lus avec xml.etree, rien n'est exécuté.
"""

import logging
import tarfile
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path, PurePosixPath

from assistant_rh.corpus.legifrance import URL_LEGI, _cle, _texte_xml, article_dans_themes
from assistant_rh.decoupage import decouper_article
from assistant_rh.modeles import Passage

logger = logging.getLogger(__name__)

_RACINE_DUMP = "legi/global/"
_DOSSIERS = ("article/", "section_ta/", "texte/")

def _chemin_sur(nom: str, legitext: str) -> PurePosixPath | None:
    """Chemin relatif sous le dossier du texte (`…/LEGITEXT…/article/…`), ou None si le membre est hors de
    legi/global/, absolu, remonte (..), n'est pas sous le dossier du texte ou hors article/, section_ta/, texte/."""
    chemin = PurePosixPath(nom)
    if chemin.is_absolute() or ".." in chemin.parts or not nom.startswith(_RACINE_DUMP):
        return None
    if legitext not in chemin.parts:
        return None
    rel = PurePosixPath(*chemin.parts[chemin.parts.index(legitext) + 1:])
    if not str(rel).startswith(_DOSSIERS) or rel.suffix != ".xml":
        return None
    return rel


def extraire_code(archive: Path, legitext: str, destination: Path) -> int:
    """Copie dans `destination` les fichiers XML (articles, sections, structure) du texte `legitext`.

    Retourne le nombre de fichiers écrits."""
    ecrits = 0
    with tarfile.open(archive, "r|gz") as tar:
        for membre in tar:
            if not membre.isfile():
                continue
            rel = _chemin_sur(membre.name, legitext)
            if rel is None:
                continue
            sortie = Path(destination) / rel
            sortie.parent.mkdir(parents=True, exist_ok=True)
            sortie.write_bytes(tar.extractfile(membre).read())
            ecrits += 1
    return ecrits


def importer_code(
    source: Path, code_texte: str, titre: str, themes: dict[str, list[str]], date_version: date
) -> list[Passage]:
    """Passages des articles en vigueur (`ETAT` VIGUEUR) du code extrait dans `source` (dossier `article/`),
    couverts par `themes`, triés par numéro. `date_version` : date de l'archive ; URL Légifrance par article."""
    articles: dict[str, tuple[str, str]] = {}  # num -> (id LEGIARTI, texte)
    for fichier in sorted((Path(source) / "article").rglob("*.xml")):
        racine = ET.parse(fichier).getroot()
        meta = racine.find(".//META_ARTICLE")
        if meta is None or (meta.findtext("ETAT") or "").strip() != "VIGUEUR":
            continue
        num = (meta.findtext("NUM") or "").strip()
        identifiant = (racine.findtext(".//META_COMMUN/ID") or "").strip()
        if not num or not identifiant or _cle(num) is None or not article_dans_themes(num, themes):
            continue
        texte = _texte_xml(racine.find("BLOC_TEXTUEL/CONTENU"))
        if not texte:
            continue
        if num in articles:
            logger.warning("%s %s : deux versions en vigueur (%s, %s), la première est gardée",
                           code_texte, num, articles[num][0], identifiant)
            continue
        articles[num] = (identifiant, texte)
    passages: list[Passage] = []
    for num in sorted(articles, key=_cle):
        identifiant, texte = articles[num]
        meta = {
            "code_texte": code_texte,
            "titre_texte": titre,
            "niveau": "loi",
            "date_version": date_version,
            "url": URL_LEGI.format(id=identifiant),
            "invente": False,
        }
        passages.extend(decouper_article(num, texte, meta))
    return passages
