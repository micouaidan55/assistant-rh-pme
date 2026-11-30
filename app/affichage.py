"""Mise en forme d'une `Reponse` pour l'interface : numéros [1], [2]… après les phrases, sources, surlignage.

La réponse de Claude arrive en morceaux (`generation.py`) : certains citent une source, d'autres non. Plutôt que
d'afficher les morceaux tels quels, on recoupe le texte en phrases (même découpage que le contrôle) et on place
le numéro de la source après la phrase qui s'appuie dessus (`Reponse.appuis`, même ordre que les citations).
Rien n'est changé à la logique de contrôle : refus et phrases sans source viennent tels quels de la `Reponse`.
"""

import html
import re
from dataclasses import dataclass, field
from datetime import date

from assistant_rh.modeles import Passage, Reponse
from assistant_rh.reponse.generation import _decouper

INFOBULLE_SANS_SOURCE = ("Phrase sans source : aucune citation ne l'appuie directement. C'est souvent une "
                         "conclusion tirée de la phrase précédente ; vérifiez-la dans les textes.")


@dataclass
class SourceCitee:
    numero: int
    passage: Passage
    extraits: list[str] = field(default_factory=list)


def _par_id(reponse: Reponse) -> dict[str, Passage]:
    return {p.id: p for p in reponse.passages}


def sources_citees(reponse: Reponse) -> list[SourceCitee]:
    """Un numéro par passage cité, dans l'ordre de la première citation ; les extraits cités de ce passage."""
    passages, sources = _par_id(reponse), {}
    for c in reponse.citations:
        if c.passage_id not in passages:
            continue
        if c.passage_id not in sources:
            sources[c.passage_id] = SourceCitee(len(sources) + 1, passages[c.passage_id])
        if c.texte_cite not in sources[c.passage_id].extraits:
            sources[c.passage_id].extraits.append(c.texte_cite)
    return list(sources.values())


def autres_passages(reponse: Reponse, socle: list[str]) -> list[tuple[Passage, bool]]:
    """Passages lus mais pas cités, avec un drapeau « socle de hiérarchie » (règle qui dit quel texte l'emporte) ;
    `socle` : ids du socle du secteur (`Secteur.socle`)."""
    cites = {c.passage_id for c in reponse.citations}
    return [(p, p.id in socle) for p in reponse.passages if p.id not in cites]


def _phrases_d_un_appui(appui: str) -> set[str]:
    return {appui[d:f].strip() for d, f in _decouper(appui)} | {appui.strip()}


def _numeros_par_phrase(reponse: Reponse) -> list[tuple[str, set[int]]]:
    """Pour chaque citation, (phrases qui s'appuient dessus, numéro de sa source)."""
    numero = {s.passage.id: s.numero for s in sources_citees(reponse)}
    sortie = []
    for c, appui in zip(reponse.citations, reponse.appuis):
        if c.passage_id in numero and appui.strip():
            sortie.append((appui, _phrases_d_un_appui(appui), numero[c.passage_id]))
    return sortie


def _numeros(phrase: str, appuis) -> list[int]:
    nums = set()
    for appui, phrases, n in appuis:
        if phrase in phrases or (len(phrase) >= 30 and phrase in appui):
            nums.add(n)
    return sorted(nums)


def _echapper(texte: str) -> str:
    return html.escape(texte).replace("\n", "<br>")


def reponse_html(reponse: Reponse) -> str:
    """Texte de la réponse en HTML : numéros en exposant, phrases sans source soulignées en orange."""
    texte = reponse.texte
    appuis = _numeros_par_phrase(reponse)
    sans_source = set(reponse.phrases_sans_source)
    sortie, pos = [], 0
    for d, f in _decouper(texte):
        segment = texte[d:f]
        phrase = segment.strip()
        if not phrase:
            continue
        d2 = d + len(segment) - len(segment.lstrip())
        sortie.append(_echapper(texte[pos:d2]))
        corps = _echapper(phrase)
        if phrase in sans_source:
            corps = (f'<span class="sans-source" title="{html.escape(INFOBULLE_SANS_SOURCE)}" '
                     f'style="border-bottom: 2px solid #e8590c; cursor: help;">{corps}</span>')
        nums = "".join(f"[{n}]" for n in _numeros(phrase, appuis))
        sortie.append(corps + (f"<sup>{nums}</sup>" if nums else ""))
        pos = d2 + len(phrase)
    sortie.append(_echapper(texte[pos:]))
    return "".join(sortie)


def _motif(extrait: str) -> re.Pattern | None:
    mots = extrait.split()
    if not mots:
        return None
    return re.compile(r"\s+".join(re.escape(m) for m in mots))


def passage_html(texte: str, extraits: list[str]) -> str:
    """Texte du passage en HTML, extraits cités surlignés (espaces et retours à la ligne tolérés)."""
    plages, introuvables = [], []
    for e in extraits:
        motif = _motif(e)
        m = motif.search(texte) if motif else None
        if m:
            plages.append((m.start(), m.end()))
        elif e.strip():
            introuvables.append(e)
    plages.sort()
    sortie, pos = [], 0
    for d, f in plages:
        d = max(d, pos)
        if d >= f:
            continue
        sortie.append(_echapper(texte[pos:d]) + "<mark>" + _echapper(texte[d:f]) + "</mark>")
        pos = f
    sortie.append(_echapper(texte[pos:]))
    rendu = "".join(sortie)
    for e in introuvables:
        rendu += f"<br><br><em>Extrait cité :</em> <mark>{_echapper(e)}</mark>"
    return rendu


def etiquette(p: Passage, niveaux: dict[str, str]) -> str:
    """« Code du travail · L3141-3 · loi, version du 20/11/2026 · Légifrance » (Markdown, avec lien), ou
    « document inventé » pour les documents de l'entreprise fictive. `niveaux` : `Secteur.niveaux` (libellés)."""
    debut = f"{p.titre_texte} · {p.article}"
    if p.invente:
        return f"{debut} · document inventé pour la démo"
    lien = f" · [Légifrance]({p.url})" if p.url else ""
    return f"{debut} · {niveaux.get(p.niveau, p.niveau)}, version du {p.date_version:%d/%m/%Y}{lien}"


_DATE_FIN = re.compile(r" du \d{1,2}(?:er)? \w+ \d{4}$")


def nom_court(titre_texte: str) -> str:
    """Titre d'un texte sans ses compléments : « Convention collective nationale des cabinets dentaires du 17 janvier
    1992 - Étendue par arrêté… » -> « Convention collective des cabinets dentaires ». Les titres courts restent tels
    quels."""
    nom = titre_texte.split(" - ", 1)[0]
    nom = _DATE_FIN.sub("", nom)
    return nom.replace("Convention collective nationale", "Convention collective", 1)


def titre_court(p: Passage) -> str:
    """Pour les libellés de repli (pas de lien possible dans un libellé)."""
    nom = nom_court(p.titre_texte)
    suite = " (document inventé)" if p.invente else ""
    return f"{nom} · {p.article}{suite}"


_NOTE = re.compile(r"Meilleure note (\d+(?:\.\d+)?) \((\w+)\) sous le seuil (\d+(?:\.\d+)?)")


def raison_lisible(raison: str | None) -> str:
    """Raison du refus en français simple."""
    if not raison:
        return ""
    m = _NOTE.match(raison)
    if m:
        note, seuil = (f"{float(x):.2f}".replace(".", ",") for x in (m.group(1), m.group(3)))
        return (f"Aucun texte assez proche de la question n'a été trouvé : le meilleur obtient {note} sur 1 "
                f"en pertinence, il faut au moins {seuil}. Claude n'a donc même pas été appelé.")
    if "[REFUS]" in raison:
        return "Les textes trouvés ne contiennent pas la réponse : Claude l'a dit plutôt que d'inventer."
    if "Aucune citation" in raison:
        return "La réponse de Claude ne citait aucun texte : elle a été écartée par le contrôle."
    if "incomplète" in raison:
        return "La réponse a été coupée avant la fin : elle n'est pas montrée."
    return raison


def date_des_textes(passages: list[Passage]) -> date:
    """Date de mise à jour la plus ancienne parmi les textes officiels (« à jour au » vaut pour tous)."""
    return min(p.date_version for p in passages if not p.invente)
