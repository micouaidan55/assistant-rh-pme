"""Import du Code du travail (legi-data) et d'une convention collective (dump KALI de la DILA)."""

import json
import logging
import re
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

from assistant_rh.decoupage import decouper_article
from assistant_rh.modeles import Passage

logger = logging.getLogger(__name__)

# Thème -> préfixes d'articles ("L3141-") ou plages inclusives ("L1237-11:L1237-16")
THEMES_CODE_DU_TRAVAIL: dict[str, list[str]] = {
    "conges_payes": ["L3141-", "D3141-"],
    "conges_evenements_familiaux": ["L3142-1:L3142-5"],
    "duree_du_travail_heures_supplementaires": ["L3121-", "D3121-", "L3131-", "L3132-1:L3132-2"],
    "periode_essai": ["L1221-19:L1221-26"],
    "preavis": ["L1234-1:L1234-8", "R1234-1:R1234-2"],
    "rupture_conventionnelle": ["L1237-11:L1237-16", "R1237-3:R1237-6"],
    "arret_maladie": ["L1226-1", "D1226-1:D1226-8"],
    "travail_du_dimanche": ["L3132-3:L3132-3", "L3132-20:L3132-25-6"],
    "accords_de_branche": ["L2253-1:L2253-3"],
    "reglement_interieur_et_discipline": ["L1311-2", "L1321-1:L1321-6", "L1331-1:L1331-2", "L1332-1:L1332-5"],
    "accords_petites_entreprises": ["L2232-21:L2232-23"],
    "entretien_prealable": ["L1232-4"],
}

# Textes attachés d'une convention retenus (mots du titre, en minuscules). Le texte de base est
# toujours pris ; les avenants de révision, arrêtés d'extension, prévoyance, santé, formation et
# anciennes grilles de salaires sont écartés (bruit pour des questions RH courantes).
MOTS_TEXTES_ATTACHES = (
    "temps partiel", "temps de travail", "durée du travail", "journée de solidarité",
    "congés", "absences", "période d'essai", "annexe i", "emplois d'", "salaires au 1er janvier 2026",
)

# Articles d'avenants qui ne font que réécrire un article déjà consolidé dans le texte de base
# (« Modification de l'article 6.5… », « L'article 6.2 est annulé et remplacé… ») : doublons périmés.
_REECRITURE_DEBUT = re.compile(
    r"^\s*(modification de l'article|(la\s+)?nouvelle rédaction|«\s*(article|annexe)\b)", re.IGNORECASE
)
_REECRITURE = re.compile(
    r"\b(est|sont)\s+(annulée?s?|supprimée?s?)\s+et\s+remplacée?s?\b"
    r"|\b(l'article|l'annexe)\b[^.]{0,120}?\b(est|sont)\s+modifiée?s?\b",
    re.IGNORECASE,
)


def reecrit_un_article(texte: str) -> bool:
    """Vrai si un article de texte attaché ne fait que réécrire un autre article (début du texte)."""
    return bool(_REECRITURE_DEBUT.match(texte) or _REECRITURE.search(texte[:500]))


URL_LEGI = "https://www.legifrance.gouv.fr/codes/article_lc/{id}"
URL_KALI = "https://www.legifrance.gouv.fr/conv_coll/article/{id}"
_NUM = re.compile(r"^([LRD])(\d+)-(\d+)(?:-(\d+))?")


def _cle(num: str) -> tuple | None:
    m = _NUM.match(num)
    if not m:
        return None
    return (m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4) or 0))


def article_dans_themes(num: str, themes: dict[str, list[str]] = THEMES_CODE_DU_TRAVAIL) -> bool:
    cle = _cle(num)
    for motifs in themes.values():
        for motif in motifs:
            if ":" in motif:
                debut, fin = (_cle(x) for x in motif.split(":"))
                # la borne haute couvre aussi ses variantes (L1237-16-1 pour L1237-16)
                if cle and debut <= cle and cle[:3] <= fin[:3]:
                    return True
            elif motif.endswith("-"):
                if num.startswith(motif):
                    return True
            elif num == motif or num.startswith(motif + "-"):
                return True
    return False


def _parcourir(noeud: dict):
    if noeud.get("type") == "article":
        yield noeud
    for enfant in noeud.get("children", []):
        yield from _parcourir(enfant)


def importer_code_du_travail(
    source: Path, date_version: date, themes: dict[str, list[str]] | None = None
) -> list[Passage]:
    """Passages des articles en vigueur du Code du travail couverts par THEMES_CODE_DU_TRAVAIL."""
    code = json.loads(Path(source).read_text(encoding="utf-8"))
    titre = code["data"].get("title", "Code du travail")
    passages: list[Passage] = []
    vus: set[str] = set()
    for noeud in _parcourir(code):
        d = noeud["data"]
        num = (d.get("num") or "").strip()
        texte = (d.get("texte") or "").strip()
        if d.get("etat") != "VIGUEUR" or not num or not texte or num in vus:
            continue
        if not article_dans_themes(num, themes or THEMES_CODE_DU_TRAVAIL):
            continue
        vus.add(num)
        meta = {
            "code_texte": "CT",
            "titre_texte": titre,
            "niveau": "loi",
            "date_version": date_version,
            "url": URL_LEGI.format(id=d["id"]),
            "invente": False,
        }
        passages.extend(decouper_article(num, texte, meta))
    return passages


def _texte_xml(element: ET.Element | None) -> str:
    if element is None:
        return ""
    lignes = []
    # un alinéa = un <p> ou un texte séparé par <br/>
    morceaux: list[str] = []
    courant = [element.text or ""]
    for enfant in element:
        if enfant.tag == "br":
            morceaux.append("".join(courant))
            courant = [enfant.tail or ""]
        else:
            courant.append("".join(enfant.itertext()))
            courant.append(enfant.tail or "")
            if enfant.tag == "p":
                morceaux.append("".join(courant))
                courant = []
    morceaux.append("".join(courant))
    for m in morceaux:
        m = re.sub(r"\s+", " ", m).strip()
        if m:
            lignes.append(m)
    return "\n".join(lignes)


def _fichier(source: Path, dossier: str, identifiant: str) -> Path | None:
    trouves = list((source / dossier).rglob(f"{identifiant}.xml"))
    return trouves[0] if trouves else None


def _liens_vigueur(racine: ET.Element, balise: str):
    return [e for e in racine.iter(balise) if (e.get("etat") or "").startswith("VIGUEUR")]


def importer_convention(source: Path, idcc: str, date_version: date) -> list[Passage]:
    """Passages des articles en vigueur d'une convention collective.

    `source` est le dossier extrait du dump KALI (contient conteneur/, texte/, section_ta/, article/).
    """
    source = Path(source)
    conteneur = next(
        (f for f in (source / "conteneur").rglob("KALICONT*.xml")
         if (ET.parse(f).getroot().findtext(".//NUM") or "").strip() == idcc),
        None,
    )
    if conteneur is None:
        raise ValueError(f"IDCC {idcc} introuvable dans {source}")
    racine_cont = ET.parse(conteneur).getroot()
    titre = (racine_cont.findtext(".//TITRE") or "").strip()
    if not titre.startswith("Convention collective"):
        titre = f"Convention collective {titre}"
    code = f"IDCC{idcc}"
    passages: list[Passage] = []
    ids_articles: set[str] = set()
    ids_passages: set[str] = set()

    sans_libelle = 0
    reecritures: list[str] = []

    def parcourir_section(identifiant: str, base: bool, court: str, chemin: tuple) -> None:
        fichier = _fichier(source, "section_ta", identifiant)
        if fichier is None:
            return
        racine = ET.parse(fichier).getroot()
        titre_section = re.sub(r"\s+", " ", racine.findtext("TITRE_TA") or "").strip()
        if titre_section:
            chemin = chemin + (titre_section,)
        structure = racine.find("STRUCTURE_TA")
        if structure is None:
            return
        for lien in structure:
            if not (lien.get("etat") or "").startswith("VIGUEUR"):
                continue
            if lien.tag == "LIEN_SECTION_TA":
                parcourir_section(lien.get("id"), base, court, chemin)
            elif lien.tag == "LIEN_ART":
                ajouter_article(lien.get("id"), base, court, chemin)

    def libelle(num: str, rubrique: str, base: bool, court: str, chemin: tuple) -> str | None:
        """Libellé de citation : numéro d'article, sinon rubrique ou titre de section."""
        if num:
            etiquette = f"Art. {num}"
            return etiquette if base else f"{etiquette} ({court})"
        titres = [t for t in (rubrique, chemin[-1] if chemin else "") if t]
        if not titres:
            return None
        etiquette = " — ".join(([] if base else [court]) + titres[:1] + ([titres[1]] if len(titres) > 1 and titres[1] != titres[0] else []))
        return etiquette[:150]

    def ajouter_article(identifiant: str, base: bool, court: str, chemin: tuple) -> None:
        nonlocal sans_libelle
        if identifiant in ids_articles:
            return
        fichier = _fichier(source, "article", identifiant)
        if fichier is None:
            return
        racine = ET.parse(fichier).getroot()
        if not (racine.findtext(".//META_ARTICLE/ETAT") or "").startswith("VIGUEUR"):
            return
        texte = _texte_xml(racine.find("BLOC_TEXTUEL/CONTENU"))
        if not texte:
            return
        num = (racine.findtext(".//META_ARTICLE/NUM") or "").strip()
        if not base and reecrit_un_article(texte):
            reecritures.append(f"{identifiant} ({court}) : {texte[:60]!r}")
            return
        rubrique = (racine.findtext(".//META_ARTICLE/TITRE") or "").strip()
        etiquette = libelle(num, rubrique, base, court, chemin)
        if etiquette is None:
            sans_libelle += 1  # ni numéro ni titre : inutilisable comme citation
            return
        ids_articles.add(identifiant)
        pris = {i.split("#")[0] for i in ids_passages}
        if f"{code}:{etiquette}" in pris:
            n = 2
            while f"{code}:{etiquette} ({n})" in pris:
                n += 1
            etiquette = f"{etiquette} ({n})"
        meta = {
            "code_texte": code,
            "titre_texte": titre,
            "niveau": "convention",
            "date_version": date_version,
            "url": URL_KALI.format(id=identifiant),
            "invente": False,
        }
        nouveaux = decouper_article(etiquette, texte, meta)
        ids_passages.update(p.id for p in nouveaux)
        passages.extend(nouveaux)

    textes = [(e.get("idtxt"), e.get("titretxt") or "") for e in racine_cont.iter("LIEN_TXT")]
    for i, (idtxt, titre_txt) in enumerate(textes):
        struct = _fichier(source, "texte/struct", idtxt)
        if struct is None:
            continue
        racine = ET.parse(struct).getroot()
        if not any((v.get("etat") or "").startswith("VIGUEUR") for v in racine.iter("VERSION")):
            continue
        base = i == 0
        if not base and not any(m in titre_txt.lower() for m in MOTS_TEXTES_ATTACHES):
            continue
        court = re.sub(r"\s+", " ", titre_txt).strip()
        for lien in racine.find("STRUCT") if racine.find("STRUCT") is not None else []:
            if not (lien.get("etat") or "").startswith("VIGUEUR"):
                continue
            if lien.tag == "LIEN_SECTION_TA":
                parcourir_section(lien.get("id"), base, court or idtxt, ())
            elif lien.tag == "LIEN_ART":
                ajouter_article(lien.get("id"), base, court or idtxt, ())
    if reecritures:
        logger.info(
            "IDCC %s : %d articles d'avenant écartés (réécriture d'un article consolidé) :\n  %s",
            idcc, len(reecritures), "\n  ".join(reecritures),
        )
    if sans_libelle:
        logger.info("IDCC %s : %d articles sans numéro ni titre écartés", idcc, sans_libelle)
    return passages
