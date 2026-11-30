"""Les deux verrous de refus : avant l'appel (notes trop basses) et après (aucune citation ou [REFUS])."""

import re

from assistant_rh.config import MOTS_FACTUELS
from assistant_rh.recherche.hybride import PassageNote
from assistant_rh.reponse.generation import ResultatGeneration


def refus_avant_appel(passages: list[PassageNote], seuils: dict[str, float]) -> str | None:
    """Raison du refus si aucun passage n'atteint le seuil de son `note_type`, sinon None.

    Un `note_type` absent de `seuils` n'a pas de seuil : il ne déclenche pas de refus.
    (Avec un seul type de note, c'est « la meilleure note est sous le seuil ».)
    Les passages « socle » (hiérarchie des normes, ajoutés sans note de pertinence) sont ignorés :
    ils n'empêchent ni ne déclenchent un refus.
    """
    passages = [pn for pn in passages if pn.note_type != "socle"]
    if not passages:
        return "Aucun passage trouvé."
    for pn in passages:
        if pn.note_type not in seuils or pn.note >= seuils[pn.note_type]:
            return None
    meilleur = max(passages, key=lambda pn: pn.note)
    return (f"Meilleure note {meilleur.note:.3f} ({meilleur.note_type}) sous le seuil "
            f"{seuils[meilleur.note_type]:.3f}.")


_MOTS = [re.compile(rf"(?<!\w){re.escape(m)}(?!\w)") for m in MOTS_FACTUELS + ("article", "articles")]


# Réserve sur les documents : la phrase parle des passages fournis et contient une négation
# (« les passages ne permettent pas de… », « l'article 8.1 ne figure pas dans les passages »).
_PASSAGES = re.compile(r"(?<!\w)passages?(?!\w)")
_NEGATION = re.compile(r"(?<!\w)(?:ne|n['’])(?!\w).*(?<!\w)(?:pas|rien|aucun|aucune|ni)(?!\w)")
# Références d'articles retirées avant de chercher un chiffre : « L1237-13 », « D3141-32 », « article 8.1 »,
# « art. 6.2.1 », « 6.1#1 ». Un chiffre restant (heures, jours, montant, taux…) garde la phrase factuelle.
_REFERENCES = re.compile(r"(?<!\w)[lrd]\.?\s?\d+(?:-\d+)*(?!\w)"
                         r"|(?<!\w)(?:articles?|art\.)\s+\d+(?:\.\d+)*(?:#\d+)?(?!\w)")
# Nombres écrits en lettres, montants et taux : une valeur, donc pas une simple réserve.
_VALEURS = re.compile(r"(?<!\w)(?:deux|trois|quatre|cinq|six|sept|huit|neuf|dix|onze|douze|quinze|vingt|trente|"
                      r"quarante|cinquante|soixante|cent|mille|moitié|demi|demie|double|triple|euros?|smic)(?!\w)"
                      r"|[€%]|pour cent")
# Conclusion juridique : ce qui s'applique, l'emporte, est dû, permis ou interdit, un droit. « peux » n'y est pas :
# « je ne peux pas dire » est l'assistant qui s'abstient, pas une règle.
_CONCLUSION = re.compile(r"(?<!\w)(?:s['’]appliqu\w*|appliqu\w*|l['’]emporte\w*|prévau\w*|"
                         r"droits?|doi[st]|doivent|devez|dû|due|dus|dues|"
                         r"peut|peuvent|pouvez|interdi\w*|autoris\w*|oblig\w*)(?!\w)")


def est_reserve(phrase: str) -> bool:
    """Réserve sur les passages fournis, sans chiffre (hors numéros d'articles), sans valeur ni conclusion
    juridique : elle dit ce que les documents ne contiennent pas, elle n'affirme aucune règle."""
    bas = phrase.lower()
    if not (_PASSAGES.search(bas) and _NEGATION.search(bas)):
        return False
    sans_references = _REFERENCES.sub(" ", bas)
    return not (any(ch.isdigit() for ch in sans_references) or _VALEURS.search(sans_references)
                or _CONCLUSION.search(sans_references))


def est_factuelle(phrase: str) -> bool:
    """Contient un chiffre, « article » ou un mot de `MOTS_FACTUELS` (durées, montants, délais…), et n'est pas une
    simple réserve sur les passages fournis (`est_reserve`). Ne fait que retirer des phrases au détecteur de la v1 :
    toute phrase factuelle ici l'était déjà avant."""
    bas = phrase.lower()
    ancien = any(ch.isdigit() for ch in bas) or any(m.search(bas) for m in _MOTS)
    return ancien and not est_reserve(phrase)


def controle_apres_appel(r: ResultatGeneration) -> tuple[bool, list[str]]:
    """(refus forcé, phrases factuelles sans source).

    Refus forcé si le modèle a refusé ([REFUS] ou stop_reason refusal) ou si la réponse n'a aucune
    citation. En cas de refus, la liste est vide : la réponse sera remplacée par le message de refus du secteur (`Secteur.message_refus`).
    """
    if r.refus or not r.citations:
        return True, []
    return False, [p for p, cite in r.phrases if not cite and est_factuelle(p)]
