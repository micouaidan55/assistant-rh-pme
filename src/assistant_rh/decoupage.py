"""Découpage des articles en passages de taille bornée."""

import re

from assistant_rh.config import TAILLE_MAX_PASSAGE
from assistant_rh.modeles import Passage


def _couper_alinea(alinea: str, max_car: int) -> list[str]:
    """Coupe un alinéa trop long à la dernière phrase avant la limite."""
    morceaux = []
    reste = alinea
    while len(reste) > max_car:
        fenetre = reste[:max_car]
        fins = [m.end() for m in re.finditer(r"[.!?;:](?=\s|$)", fenetre)]
        coupe = fins[-1] if fins else max_car
        morceaux.append(reste[:coupe].rstrip())
        reste = reste[coupe:].lstrip() if fins else reste[coupe:]
    if reste:
        morceaux.append(reste)
    return morceaux


def _regrouper(texte: str, max_car: int) -> list[str]:
    alineas = []
    for a in texte.split("\n"):
        if not a.strip():
            continue
        alineas.extend(_couper_alinea(a, max_car) if len(a) > max_car else [a])
    groupes: list[str] = []
    courant = ""
    for a in alineas:
        if courant and len(courant) + 1 + len(a) > max_car:
            groupes.append(courant)
            courant = a
        else:
            courant = f"{courant}\n{a}" if courant else a
    if courant:
        groupes.append(courant)
    return groupes


def decouper_article(article: str, texte: str, meta: dict) -> list[Passage]:
    """Découpe un article en passages ; ids `CODE:art` ou `CODE:art#n`."""
    morceaux = _regrouper(texte, TAILLE_MAX_PASSAGE) or [texte]
    base = f"{meta['code_texte']}:{article}"
    commun = {
        "article": article,
        "titre_texte": meta["titre_texte"],
        "niveau": meta["niveau"],
        "date_version": meta["date_version"],
        "url": meta.get("url"),
        "invente": meta.get("invente", False),
    }
    if len(morceaux) == 1:
        return [Passage(id=base, texte=morceaux[0], **commun)]
    return [
        Passage(id=f"{base}#{i}", texte=m, **commun)
        for i, m in enumerate(morceaux, 1)
    ]
