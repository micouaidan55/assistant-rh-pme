"""Appel à Claude avec les passages en blocs `search_result`, et relecture des citations.

Forme des blocs et des citations vérifiée sur
https://platform.claude.com/docs/en/build-with-claude/search-results (26/11/2026) et dans le SDK
`anthropic` 2.14.0 (`SearchResultBlockParam`, `CitationsSearchResultLocation`).
"""

import re
from typing import Any

from pydantic import BaseModel

from assistant_rh.config import BETA_REPLI, MAX_TOKENS_REPONSE, MODELES_AVEC_REPLI
from assistant_rh.couts import repli_servi
from assistant_rh.modeles import Citation
from assistant_rh.recherche.hybride import PassageNote
from assistant_rh.reponse.consigne import BALISE_REFUS


class ResultatGeneration(BaseModel):
    texte: str
    citations: list[Citation]
    phrases: list[tuple[str, bool]]  # (phrase, a au moins une citation)
    usage: Any
    appuis: list[str] = []  # pour chaque citation, le texte de la réponse qui s'appuie dessus (même ordre)
    refus: bool = False  # balise [REFUS] ou stop_reason == "refusal"
    raison_refus: str | None = None
    modele: str | None = None  # modèle qui a réellement répondu (le repli côté serveur peut en changer)


def modele_servi(reponse, demande: str) -> str:
    """Le modèle qui a répondu : celui du repli s'il y en a eu un (`usage.iterations`), sinon `reponse.model`.
    Un identifiant daté du modèle demandé (« claude-opus-5-5-20261001 ») est ramené au nom demandé."""
    modele = repli_servi(getattr(reponse, "usage", None)) or getattr(reponse, "model", None)
    if not isinstance(modele, str) or not modele or modele == demande or modele.startswith(demande + "-"):
        return demande
    return modele


def _source(pn: PassageNote) -> str:
    p = pn.passage
    if p.invente:
        return f"document-inventé:{p.id}"
    return p.url or f"document:{p.id}"


def blocs_search_result(passages: list[PassageNote]) -> list[dict]:
    """Un bloc `search_result` par passage, dans l'ordre (l'ordre sert à relire `search_result_index`)."""
    blocs = []
    for pn in passages:
        p = pn.passage
        blocs.append({
            "type": "search_result",
            "source": _source(pn),
            "title": f"{p.titre_texte} — {p.article} ({p.niveau}, version du {p.date_version:%d/%m/%Y})",
            "content": [{"type": "text", "text": p.texte}],
            "citations": {"enabled": True},  # tous les blocs pareil : la doc interdit le mélange
        })
    return blocs


# Fin de phrase : « . ! ? … » suivi d'un espace puis d'une majuscule ou d'un chiffre (ou de la fin
# du texte). « 1.5 » ne coupe pas (pas d'espace) ; les abréviations ci-dessous non plus. Volontairement simple.
_FIN_PHRASE = re.compile(r"[.!?…]+(?=\s+[A-ZÀ-ÖØ-Þ0-9«\"(]|\s*$)")
_ABREVIATIONS = {"art", "al", "cf", "n°", "no"}  # comparées en minuscules ; « M. » à part (majuscule)
# Puce ou numéro de liste en début de ligne : « - », « • », « * », « 1. », « 1) ».
# Sans « ^ » : `match(texte, pos)` ancre déjà à `pos` (« ^ » ne marcherait qu'au début du texte).
_PUCE = re.compile(r"[ \t]*(?:[-•*]|\d+[.)])[ \t]+")


def _apres_abreviation(texte: str, fin: int) -> bool:
    """Vrai si le point en position `fin` termine une abréviation (« art. », « M. »…)."""
    mot = re.search(r"(\S+)$", texte[:fin])
    if not mot:
        return False
    mot = re.split(r"['’]", mot.group(1).lstrip("(«\""))[-1]  # « l'art » → « art »
    return mot.lower() in _ABREVIATIONS or mot == "M"


def _decouper(texte: str) -> list[tuple[int, int]]:
    """Plages (début, fin) des phrases : coupe aux retours à la ligne, retire les puces de liste,
    puis coupe aux fins de phrase."""
    plages = []
    for ligne in re.finditer(r"[^\n]+", texte):
        debut, fin = ligne.start(), ligne.end()
        puce = _PUCE.match(texte, debut, fin)
        if puce:
            debut = puce.end()
        for m in _FIN_PHRASE.finditer(texte, debut, fin):
            if m.group().startswith(".") and len(m.group()) == 1 and _apres_abreviation(texte, m.start()):
                continue
            plages.append((debut, m.end()))
            debut = m.end()
        plages.append((debut, fin))
    return plages


def _phrases(morceaux: list[tuple[str, bool]]) -> list[tuple[str, bool]]:
    """Recolle les blocs texte, coupe en phrases ; une phrase a une citation si l'un des blocs
    qu'elle chevauche porte au moins une citation (Claude coupe ses blocs aux limites des citations)."""
    texte, plages, pos = "", [], 0
    for t, cite in morceaux:
        plages.append((pos, pos + len(t), cite))
        texte += t
        pos += len(t)

    sortie = []
    for d, f in _decouper(texte):
        segment = texte[d:f]
        phrase = segment.strip()
        if not phrase:
            continue
        d2 = d + (len(segment) - len(segment.lstrip()))
        f2 = d2 + len(phrase)
        cite = any(cite and bd < f2 and d2 < bf for bd, bf, cite in plages)
        sortie.append((phrase, cite))
    return sortie


def generer(question: str, passages: list[PassageNote], modele: str, client, *, consigne: str,
            effort: str) -> ResultatGeneration:
    """`consigne` : celle du secteur (`Secteur.consigne`), envoyée en bloc système mis en cache."""
    params = dict(
        model=modele,
        max_tokens=MAX_TOKENS_REPONSE,
        output_config={"effort": effort},  # Haiku 5.5 accepte aussi l'effort (low à max)
        system=[{"type": "text", "text": consigne, "cache_control": {"type": "ephemeral"}}],
        messages=[{"role": "user", "content": blocs_search_result(passages) + [{"type": "text", "text": question}]}],
    )
    # Pas de `thinking` (on ne peut pas le couper sur Opus 5.5), pas de pré-remplissage.
    if modele in MODELES_AVEC_REPLI:
        reponse = client.beta.messages.create(**params, betas=[BETA_REPLI], fallbacks="default")
    else:
        reponse = client.messages.create(**params)

    servi = modele_servi(reponse, modele)
    if reponse.stop_reason == "refusal":  # vérifié avant de lire le contenu
        return ResultatGeneration(texte="", citations=[], phrases=[], usage=reponse.usage, refus=True,
                                  raison_refus="Le modèle a refusé de répondre (stop_reason = refusal).",
                                  modele=servi)
    if reponse.stop_reason == "max_tokens":  # réponse coupée : on ne la montre pas
        return ResultatGeneration(texte="", citations=[], phrases=[], usage=reponse.usage, refus=True,
                                  raison_refus="réponse incomplète", modele=servi)

    # Avec le repli côté serveur, seul le texte après le dernier bloc `fallback` vient du modèle
    # qui a répondu ; ce qui précède est la sortie abandonnée du modèle qui a décliné.
    contenu = list(reponse.content)
    replis = [i for i, b in enumerate(contenu) if getattr(b, "type", None) == "fallback"]
    if replis:
        contenu = contenu[replis[-1] + 1:]
    # Seuls les blocs texte comptent : les blocs `thinking` (vides) sont ignorés.
    blocs_texte = [b for b in contenu if getattr(b, "type", None) == "text"]
    brut = "".join(b.text for b in blocs_texte)
    refus = brut.lstrip().startswith(BALISE_REFUS)

    citations, plages_cit, morceaux, pos = [], [], [], 0
    for b in blocs_texte:
        t = b.text.replace(BALISE_REFUS, "")
        cits = [c for c in (b.citations or []) if getattr(c, "type", None) == "search_result_location"
                and 0 <= c.search_result_index < len(passages)]
        for c in cits:
            cit = Citation(passage_id=passages[c.search_result_index].passage.id, texte_cite=c.cited_text)
            if cit not in citations:
                citations.append(cit)
                plages_cit.append([])
            # Une citation répétée plus loin garde aussi les phrases suivantes qui s'appuient dessus.
            plages = plages_cit[citations.index(cit)]
            if (pos, pos + len(t)) not in plages:
                plages.append((pos, pos + len(t)))
        morceaux.append((t, bool(cits)))
        pos += len(t)

    # Phrase(s) entière(s) qui contiennent le bloc cité : ce que la réponse affirme avec cette citation.
    complet = "".join(t for t, _ in morceaux)
    phrases_pos = _decouper(complet)
    appuis = [" ".join(complet[d:f].strip() for d, f in phrases_pos
                       if complet[d:f].strip() and any(d < bf and bd < f for bd, bf in plages))
              for plages in plages_cit]

    return ResultatGeneration(
        texte="".join(t for t, _ in morceaux).strip(),
        citations=citations,
        phrases=_phrases(morceaux),
        usage=reponse.usage,
        appuis=appuis,
        refus=refus,
        raison_refus="Les passages ne contiennent pas la réponse (balise [REFUS])." if refus else None,
        modele=servi,
    )
