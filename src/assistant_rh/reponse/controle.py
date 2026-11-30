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


# Réserve sur les documents (liste blanche) : la phrase parle des passages, textes ou documents, et CHAQUE négation
# verbale porte sur un verbe qui décrit ce que contiennent les documents (« les passages ne permettent pas de… »,
# « l'article 8.1 ne figure pas dans les passages », « je ne peux pas dire si… »). Toute autre négation
# (« le délai ne court pas », « la clause n'est pas valable », « il n'y a pas de conflit ») est une règle.
_DOCUMENTS = re.compile(r"(?<!\w)(?:passages?|textes?|documents?)(?!\w)")
_NE = re.compile(r"(?<!\w)(?:ne(?!\w)|n['’])\s*")
# Pronoms qui peuvent suivre « ne » avant le verbe : « ne me permettent pas », « n'en précisent pas », « ne le dit pas ».
_PRONOMS = re.compile(r"(?:(?:me|te|le|la|les|lui|leur|nous|vous|en|y|se)\s+|[mtlsj]['’])*")
_VERBES_DOCUMENTS = re.compile(
    r"(?:permet\w*|permis|contien\w*|conten\w*|précis\w*|figur\w*|mentionn\w*|fix\w*|dis|dit|dire|disent|"
    r"indiqu\w*|fourni\w*|prévoi\w*|prévoy\w*|prévu\w*|cit\w*|chiffr\w*|tranch\w*)$")
# « je ne peux (donc) pas dire / trancher / chiffrer… » : l'assistant s'abstient, si l'infinitif est de la liste.
_POUVOIR = re.compile(r"peux|pouvons|puis$")
_APRES_POUVOIR = re.compile(r"\s+(?:donc\s+|pas\s+|plus\s+|vraiment\s+)*([a-zàâçéèêëîïôûùüÿœ]+)")
_MOT = re.compile(r"[a-zàâçéèêëîïôûùüÿœ]+")
# Références d'articles retirées avant de chercher un chiffre : « L1237-13 », « D3141-32 », « article 8.1 »,
# « art. 6.2.1 », « 6.1#1 ». Un chiffre restant (heures, jours, montant, taux…) garde la phrase factuelle.
_REFERENCES = re.compile(r"(?<!\w)[lrd]\.?\s?\d+(?:-\d+)*(?!\w)"
                         r"|(?<!\w)(?:articles?|art\.)\s+\d+(?:\.\d+)*(?:#\d+)?(?!\w)")
# Nombres écrits en lettres, montants et taux : une valeur, donc pas une simple réserve.
_VALEURS = re.compile(r"(?<!\w)(?:deux|trois|quatre|cinq|six|sept|huit|neuf|dix|onze|douze|quinze|vingt|trente|"
                      r"quarante|cinquante|soixante|cent|mille|moitié|demi|demie|double|triple|euros?|smic)(?!\w)"
                      r"|[€%]|pour cent")
# Conclusion juridique : ce qui s'applique, l'emporte, s'impose, court, est dû, permis, interdit, nul, valable…
# « peux » n'y est pas : « je ne peux pas dire » est l'assistant qui s'abstient, pas une règle.
_CONCLUSION = re.compile(r"(?<!\w)(?:s['’]appliqu\w*|appliqu\w*|applicables?|inapplicables?|l['’]emporte\w*|"
                         r"prévau\w*|s['’]impos\w*|impos\w*|cour[ts]|courent|produi\w*|licites?|illicites?|"
                         r"nul|nulle|nuls|nulles|dérog\w*|valables?|"
                         r"droits?|doi[st]|doivent|devez|dû|due|dus|dues|"
                         r"peut|peuvent|pouvez|interdi\w*|autoris\w*|oblig\w*)(?!\w)")


def _negations_sur_les_documents(bas: str) -> bool:
    """Vrai s'il y a au moins une négation verbale et que toutes portent sur un verbe de `_VERBES_DOCUMENTS`."""
    negations = list(_NE.finditer(bas))
    if not negations:
        return False
    for m in negations:
        pos = _PRONOMS.match(bas, m.end()).end()
        verbe = _MOT.match(bas, pos)
        if not verbe:
            return False
        if _POUVOIR.fullmatch(verbe.group()):
            infinitif = _APRES_POUVOIR.match(bas, verbe.end())
            if not (infinitif and _VERBES_DOCUMENTS.match(infinitif.group(1))):
                return False
        elif not _VERBES_DOCUMENTS.match(verbe.group()):
            return False
    return True


# Une réserve est une phrase à proposition unique : une virgule, « ; », « : » ou un connecteur de conséquence ou
# d'opposition peuvent introduire une règle affirmée (« …, donc elle est illimitée »). Règle simple et sûre :
# toute phrase qui en contient n'est pas une réserve.
_PLUSIEURS_PROPOSITIONS = re.compile(r"[,;:]|(?<!\w)(?:donc|alors|ainsi|mais|cependant|toutefois|pourtant|"
                                     r"néanmoins|par conséquent|en revanche)(?!\w)")


def est_reserve(phrase: str) -> bool:
    """Réserve sur ce que disent les documents : elle parle des passages (textes, documents), toutes ses négations
    portent sur un verbe de contenu (permettre, contenir, préciser, figurer, mentionner, fixer, dire, indiquer,
    fournir, prévoir, citer, chiffrer, trancher), et elle ne contient ni chiffre (hors numéros d'articles), ni
    valeur, ni mot de conclusion juridique, et c'est une phrase à proposition unique (ni virgule, ni « ; », ni « : »,
    ni connecteur comme « donc » ou « mais »). Elle dit ce que les documents ne contiennent pas, sans affirmer de
    règle."""
    bas = phrase.lower()
    if _PLUSIEURS_PROPOSITIONS.search(bas):
        return False
    if not (_DOCUMENTS.search(bas) and _negations_sur_les_documents(bas)):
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
