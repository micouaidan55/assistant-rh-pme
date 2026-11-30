"""Contexte d'un passage : les intitulés des parties qui le contiennent (« Livre Ier : … > Titre II : … >
Chapitre III : … »), lus dans les sources brutes (legi-data pour le Code du travail, CONTEXTE des fichiers XML de
la DILA pour un code LEGI ou une convention KALI).

Le contexte n'est pas stocké dans `passages.jsonl` : `scripts/construire_contextes.py` l'écrit à côté des index
(`index/contextes.json`, passage -> contexte), et il est ajouté au texte du passage au moment du calcul des vecteurs
et du reclassement (`CONTEXTE_PASSAGES`, config.py). Les documents d'entreprise n'en ont pas : leur titre d'article
est déjà dans leur texte.

Sources non fiables : lues avec json / xml.etree uniquement.
"""

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from assistant_rh.modeles import Passage

SEPARATEUR = " > "
# Intitulés trop généraux pour aider (« Partie législative », « Partie réglementaire nouvelle »…).
_GENERAL = re.compile(r"^partie (législative|réglementaire)( nouvelle)?$", re.IGNORECASE)
_ID_ARTICLE = re.compile(r"((?:LEGI|KALI)ARTI\d+)")


def _propre(titre: str) -> str:
    return re.sub(r"\s+", " ", titre or "").strip().rstrip(".")


def _utile(titres: list[str]) -> list[str]:
    return [t for t in (_propre(x) for x in titres) if t and not _GENERAL.match(t)]


def contextes_legi_data(code_json: Path) -> dict[str, list[str]]:
    """Identifiant LEGIARTI -> intitulés des sections qui contiennent l'article (code au format legi-data)."""
    code = json.loads(Path(code_json).read_text(encoding="utf-8"))
    sortie: dict[str, list[str]] = {}

    def parcourir(noeud: dict, chemin: list[str]) -> None:
        d = noeud.get("data", {})
        if noeud.get("type") == "article":
            if d.get("id"):
                sortie[d["id"]] = _utile(chemin)
            return
        suite = chemin + [d.get("title", "")] if noeud.get("type") == "section" else chemin
        for enfant in noeud.get("children", []):
            parcourir(enfant, suite)

    parcourir(code, [])
    return sortie


def _titre_tm(tm: ET.Element) -> str:
    """Intitulé d'un niveau : la version en cours (fin 2999-01-01), sinon la dernière."""
    titres = tm.findall("TITRE_TM")
    if not titres:
        return ""
    en_cours = [t for t in titres if (t.get("fin") or "").startswith("2999")]
    return (en_cours or titres)[-1].text or ""


def contexte_xml(fichier: Path) -> list[str]:
    """Intitulés du bloc CONTEXTE d'un article XML de la DILA (LEGI ou KALI), du plus général au plus précis."""
    racine = ET.parse(fichier).getroot()
    tm = racine.find("CONTEXTE/TEXTE/TM")
    chemin: list[str] = []
    while tm is not None:
        chemin.append(_titre_tm(tm))
        tm = tm.find("TM")
    return _utile(chemin)


def contextes_xml(dossier: Path, ids: set[str]) -> dict[str, list[str]]:
    """Identifiant d'article -> contexte, pour les `ids` cherchés dans `dossier/article/` (fichiers `<id>.xml`)."""
    sortie: dict[str, list[str]] = {}
    for fichier in Path(dossier, "article").rglob("*.xml"):
        if fichier.stem in ids:
            sortie[fichier.stem] = contexte_xml(fichier)
    return sortie


def id_article(p: Passage) -> str | None:
    """Identifiant Légifrance de l'article d'un passage, lu dans son URL (None pour un document d'entreprise)."""
    m = _ID_ARTICLE.search(p.url or "")
    return m.group(1) if m else None


def contextes_des_passages(passages: list[Passage], par_article: dict[str, list[str]]) -> dict[str, str]:
    """Passage -> contexte (« A > B > C »), pour les passages dont l'article a un contexte non vide."""
    sortie: dict[str, str] = {}
    for p in passages:
        chemin = par_article.get(id_article(p) or "")
        if chemin:
            sortie[p.id] = SEPARATEUR.join(chemin)
    return sortie


def niveaux_precis(contexte: str, niveaux: int) -> str:
    """Les `niveaux` intitulés les plus précis d'un contexte (0 : aucun)."""
    if niveaux <= 0 or not contexte:
        return ""
    return SEPARATEUR.join(contexte.split(SEPARATEUR)[-niveaux:])


def lire_contextes(chemin: Path, niveaux: int) -> dict[str, str]:
    """Contextes écrits par `scripts/construire_contextes.py`, réduits à leurs `niveaux` intitulés les plus précis ;
    vide si `niveaux` vaut 0. Fichier absent alors que des niveaux sont demandés : erreur claire."""
    if niveaux <= 0:
        return {}
    chemin = Path(chemin)
    if not chemin.exists():
        raise FileNotFoundError(f"{chemin} absent : lancer scripts/construire_contextes.py (CONTEXTE_PASSAGES > 0)")
    complets = json.loads(chemin.read_text(encoding="utf-8"))
    return {i: niveaux_precis(c, niveaux) for i, c in complets.items()}
