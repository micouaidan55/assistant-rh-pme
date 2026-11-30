"""Les deux verrous de refus : avant l'appel (notes trop basses) et après (aucune citation ou [REFUS])."""

import re

from assistant_rh.config import MOTS_FACTUELS
from assistant_rh.recherche.hybride import NOTES_AJOUTEES, PassageNote
from assistant_rh.reponse.generation import ResultatGeneration


def refus_avant_appel(passages: list[PassageNote], seuils: dict[str, float]) -> str | None:
    """Raison du refus si aucun passage n'atteint le seuil de son `note_type`, sinon None.

    Un `note_type` absent de `seuils` n'a pas de seuil : il ne déclenche pas de refus.
    (Avec un seul type de note, c'est « la meilleure note est sous le seuil ».)
    Les passages « socle » et « lie » (hiérarchie des normes, articles liés : ajoutés sans note de pertinence)
    sont ignorés : ils n'empêchent ni ne déclenchent un refus.
    """
    passages = [pn for pn in passages if pn.note_type not in NOTES_AJOUTEES]
    if not passages:
        return "Aucun passage trouvé."
    for pn in passages:
        if pn.note_type not in seuils or pn.note >= seuils[pn.note_type]:
            return None
    meilleur = max(passages, key=lambda pn: pn.note)
    return (f"Meilleure note {meilleur.note:.3f} ({meilleur.note_type}) sous le seuil "
            f"{seuils[meilleur.note_type]:.3f}.")


_MOTS = [re.compile(rf"(?<!\w){re.escape(m)}(?!\w)") for m in MOTS_FACTUELS + ("article", "articles")]


def est_factuelle(phrase: str) -> bool:
    """Contient un chiffre, « article » ou un mot de `MOTS_FACTUELS` (durées, montants, délais…)."""
    bas = phrase.lower()
    return any(ch.isdigit() for ch in bas) or any(m.search(bas) for m in _MOTS)


def controle_apres_appel(r: ResultatGeneration) -> tuple[bool, list[str]]:
    """(refus forcé, phrases factuelles sans source).

    Refus forcé si le modèle a refusé ([REFUS] ou stop_reason refusal) ou si la réponse n'a aucune
    citation. En cas de refus, la liste est vide : la réponse sera remplacée par le message de refus du secteur (`Secteur.message_refus`).
    """
    if r.refus or not r.citations:
        return True, []
    return False, [p for p, cite in r.phrases if not cite and est_factuelle(p)]
