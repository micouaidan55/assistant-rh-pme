"""Appel à Claude avec les passages en blocs `search_result`, et relecture des citations.

Forme des blocs et des citations vérifiée sur
https://platform.claude.com/docs/en/build-with-claude/search-results (26/11/2026) et dans le SDK
`anthropic` 2.14.0 (`SearchResultBlockParam`, `CitationsSearchResultLocation`).
"""

import re
from typing import Any

from pydantic import BaseModel

from assistant_rh.config import (BETA_REPLI, EFFORT_REPONSE, MAX_TOKENS_REPONSE, MODELES_AVEC_REPLI)
from assistant_rh.modeles import Citation
from assistant_rh.recherche.hybride import PassageNote
from assistant_rh.reponse.consigne import BALISE_REFUS, CONSIGNE


class ResultatGeneration(BaseModel):
    texte: str
    citations: list[Citation]
    phrases: list[tuple[str, bool]]  # (phrase, a au moins une citation)
    usage: Any
    refus: bool = False  # balise [REFUS] ou stop_reason == "refusal"
    raison_refus: str | None = None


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


# Fin de phrase : ponctuation suivie d'un espace puis d'une majuscule (ou de la fin du texte).
# « art. 7 » ou « 1.5 » ne coupent donc pas la phrase. Volontairement simple.
_FIN_PHRASE = re.compile(r"[.!?…]+(?=\s+[A-ZÀ-ÖØ-Þ«\"(]|\s*$)")


def _phrases(morceaux: list[tuple[str, bool]]) -> list[tuple[str, bool]]:
    """Recolle les blocs texte, coupe en phrases ; une phrase a une citation si l'un des blocs
    qu'elle chevauche porte au moins une citation (Claude coupe ses blocs aux limites des citations)."""
    texte, plages, pos = "", [], 0
    for t, cite in morceaux:
        plages.append((pos, pos + len(t), cite))
        texte += t
        pos += len(t)

    coupes, debut = [], 0
    for m in _FIN_PHRASE.finditer(texte):
        coupes.append((debut, m.end()))
        debut = m.end()
    coupes.append((debut, len(texte)))

    sortie = []
    for d, f in coupes:
        segment = texte[d:f]
        phrase = segment.strip()
        if not phrase:
            continue
        d2 = d + (len(segment) - len(segment.lstrip()))
        f2 = d2 + len(phrase)
        cite = any(cite and bd < f2 and d2 < bf for bd, bf, cite in plages)
        sortie.append((phrase, cite))
    return sortie


def generer(question: str, passages: list[PassageNote], modele: str, client) -> ResultatGeneration:
    params = dict(
        model=modele,
        max_tokens=MAX_TOKENS_REPONSE,
        output_config={"effort": EFFORT_REPONSE},
        system=[{"type": "text", "text": CONSIGNE, "cache_control": {"type": "ephemeral"}}],
        messages=[{"role": "user", "content": blocs_search_result(passages) + [{"type": "text", "text": question}]}],
    )
    # Pas de `thinking` (on ne peut pas le couper sur Opus 5.5), pas de pré-remplissage.
    if modele in MODELES_AVEC_REPLI:
        reponse = client.beta.messages.create(**params, betas=[BETA_REPLI], fallbacks="default")
    else:
        reponse = client.messages.create(**params)

    if reponse.stop_reason == "refusal":  # vérifié avant de lire le contenu
        return ResultatGeneration(texte="", citations=[], phrases=[], usage=reponse.usage, refus=True,
                                  raison_refus="Le modèle a refusé de répondre (stop_reason = refusal).")

    # Seuls les blocs texte comptent : les blocs `thinking` (vides) et `fallback` sont ignorés.
    blocs_texte = [b for b in reponse.content if getattr(b, "type", None) == "text"]
    brut = "".join(b.text for b in blocs_texte)
    refus = brut.lstrip().startswith(BALISE_REFUS)

    citations, morceaux = [], []
    for b in blocs_texte:
        cits = [c for c in (b.citations or []) if getattr(c, "type", None) == "search_result_location"
                and 0 <= c.search_result_index < len(passages)]
        for c in cits:
            cit = Citation(passage_id=passages[c.search_result_index].passage.id, texte_cite=c.cited_text)
            if cit not in citations:
                citations.append(cit)
        morceaux.append((b.text.replace(BALISE_REFUS, ""), bool(cits)))

    return ResultatGeneration(
        texte="".join(t for t, _ in morceaux).strip(),
        citations=citations,
        phrases=_phrases(morceaux),
        usage=reponse.usage,
        refus=refus,
        raison_refus="Les passages ne contiennent pas la réponse (balise [REFUS])." if refus else None,
    )
