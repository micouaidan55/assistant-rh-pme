"""Import des documents d'entreprise inventés (règlement intérieur, accord d'entreprise, conditions générales,
guide interne).

Format attendu : un fichier Markdown où chaque article commence par `## Article N : titre`.
Tout ce qui précède le premier article (titre, mention « Document inventé », préambule) est ignoré.
"""

import re
from datetime import date
from pathlib import Path

from assistant_rh.decoupage import decouper_article
from assistant_rh.modeles import Niveau, Passage

CODES_ENTREPRISE: dict[str, str] = {"accord_entreprise": "AE", "reglement_interieur": "RI", "contrat": "CGV",
                                    "document_interne": "GUIDE"}
_ENTETE = re.compile(r"^##\s+Article\s+(\d+)\s*:\s*(.+?)\s*$", re.MULTILINE)


def importer_document_entreprise(
    chemin: Path, niveau: Niveau, titre: str, date_version: date
) -> list[Passage]:
    """Un passage par article (`AE:Article 3`, `RI:Article 3`), marqué `invente=True`, sans URL."""
    if niveau not in CODES_ENTREPRISE:
        raise ValueError(f"Niveau {niveau!r} : seuls {sorted(CODES_ENTREPRISE)} sont des documents d'entreprise")
    contenu = Path(chemin).read_text(encoding="utf-8")
    for ligne in contenu.splitlines():
        if ligne.startswith("## ") and not _ENTETE.match(ligne):
            raise ValueError(f"Titre de niveau 2 hors du format « ## Article N : titre » dans {chemin} : {ligne!r}")
    entetes = list(_ENTETE.finditer(contenu))
    if not entetes:
        raise ValueError(f"Aucun « ## Article N : titre » dans {chemin}")
    meta = {
        "code_texte": CODES_ENTREPRISE[niveau],
        "titre_texte": titre,
        "niveau": niveau,
        "date_version": date_version,
        "url": None,
        "invente": True,
    }
    passages: list[Passage] = []
    vus: set[str] = set()
    for i, m in enumerate(entetes):
        article = f"Article {m.group(1)}"
        if article in vus:
            raise ValueError(f"{article} en double dans {chemin}")
        vus.add(article)
        fin = entetes[i + 1].start() if i + 1 < len(entetes) else len(contenu)
        corps = contenu[m.end():fin].strip()
        if not corps:
            raise ValueError(f"{article} vide dans {chemin}")
        passages.extend(decouper_article(article, f"{m.group(2)}\n{corps}", meta))
    return passages
