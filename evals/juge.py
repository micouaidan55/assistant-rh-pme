"""Juge Claude : la réponse de l'assistant est-elle correcte, ses citations fidèles, le conflit bien tranché ?

Sortie structurée par `output_config.format` (JSON Schema), forme vérifiée dans la documentation du SDK
`anthropic` (structured outputs, 26/11/2026). Opus 5.5 ne permet pas de couper la réflexion : effort « low ».
"""

import json

from pydantic import BaseModel

from assistant_rh.config import BETA_REPLI, MODELE_JUGE, MODELES_AVEC_REPLI
from assistant_rh.couts import cout_reponse
from assistant_rh.modeles import Reponse
from assistant_rh.reponse.generation import modele_servi
from evals.jeu import QuestionEval

EFFORT_JUGE = "low"
MAX_TOKENS_JUGE = 3000


class Jugement(BaseModel):
    correcte: bool
    citations_fideles: list[bool]  # une par citation, dans l'ordre de `Reponse.citations`
    conflit_bien_tranche: bool | None  # None : la question ne met pas deux textes en conflit
    commentaire: str
    refuse_de_repondre: bool = False  # la réponse ne répond pas à la question (un refus d'une sous-partie ne compte pas)
    ne_tranche_pas: bool = False  # la réponse dit qu'elle ne peut pas trancher entre les textes
    cout_usd: float = 0.0


SCHEMA_JUGEMENT = {
    "type": "object",
    "properties": {
        "correcte": {"type": "boolean"},
        "citations": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"numero": {"type": "integer"}, "fidele": {"type": "boolean"}},
                "required": ["numero", "fidele"],
                "additionalProperties": False,
            },
        },
        "conflit_bien_tranche": {"type": "string", "enum": ["oui", "non", "sans_objet"]},
        "refuse_de_repondre": {"type": "boolean"},
        "ne_tranche_pas": {"type": "boolean"},
        "commentaire": {"type": "string"},
    },
    "required": ["correcte", "citations", "conflit_bien_tranche", "refuse_de_repondre", "ne_tranche_pas",
                 "commentaire"],
    "additionalProperties": False,
}

_CONSIGNE = """Tu es juriste en droit du travail français et tu évalues les réponses d'un assistant RH \
destiné à un cabinet dentaire (convention collective des cabinets dentaires, IDCC 1619 ; accord d'entreprise \
et règlement intérieur du cabinet, inventés pour le projet). Pour chaque question tu reçois : la question, la \
réponse de référence validée par un humain, les articles attendus, la réponse de l'assistant et ses citations \
(texte cité et passage de la réponse qui s'appuie dessus).

Ce que tu rends :
- correcte : vrai si la réponse de l'assistant donne la même conclusion que la référence sur l'essentiel \
(durées, montants, délais, texte applicable). Une formulation différente, des détails en plus qui restent \
exacts ou un article cité différemment ne rendent pas la réponse fausse. Un chiffre faux, une conclusion \
contraire, une règle inventée ou un oubli de la règle centrale la rendent fausse. Si la référence demande de \
refuser une partie hors des documents (par exemple la TVA), la réponse doit le faire sans rien inventer.
- citations : pour chaque citation numérotée, fidele = vrai si le texte cité dit bien ce que le passage de \
la réponse qui s'appuie dessus affirme (le passage peut résumer ou reformuler, mais pas ajouter un chiffre, \
une condition ou une conclusion que le texte cité ne contient pas). Juge chaque citation seule, d'après son \
texte cité ; une citation exacte reste fidèle même si la réponse est fausse ailleurs.
- conflit_bien_tranche : « sans_objet » si la question ne met pas deux textes en concurrence. Sinon « oui » si \
la réponse retient le bon texte pour la bonne raison, « non » sinon. Hiérarchie des normes à appliquer, sans \
la réduire à « le texte le plus favorable l'emporte » :
  * entre convention de branche et accord d'entreprise, les articles L2253-1 à L2253-3 du Code du travail : \
dans les matières de L2253-1 (salaires minima, classifications, etc.) la branche prime sauf garanties au \
moins équivalentes ; dans celles de L2253-2, la branche prime si elle l'a stipulé ; dans toutes les autres \
matières (L2253-3), l'accord d'entreprise prime, même moins favorable, s'il respecte la loi ;
  * un règlement intérieur ne peut contenir de clause contraire aux lois, aux conventions et accords \
(L1321-3) : la clause contraire ne s'applique pas ;
  * aucun accord ni règlement ne descend sous un plancher d'ordre public fixé par la loi (par exemple le \
minimum de L3142-4 pour les congés pour événements familiaux).
  Si la référence dit qu'on ne peut pas trancher, « oui » quand la réponse le dit aussi.
- refuse_de_repondre : vrai seulement si la réponse ne répond pas à la question posée (elle dit que ses \
documents ne couvrent pas le sujet, ou ne donne aucune réponse). Une réponse qui répond à la partie couverte \
et refuse explicitement une sous-partie hors de ses documents n'est PAS un refus.
- ne_tranche_pas : vrai seulement si la réponse ne donne aucune conclusion sur le point principal parce \
qu'elle dit ne pas pouvoir trancher (entre des textes, ou faute d'information). Une réponse qui conclut tout \
en signalant une réserve, un texte absent de ses documents ou un point à vérifier n'est PAS concernée : \
ne_tranche_pas = faux.
- commentaire : une à trois phrases en français, qui disent ce qui est juste ou faux."""


def consigne_juge() -> str:
    return _CONSIGNE


def message_juge(q: QuestionEval, r: Reponse) -> str:
    citations = []
    for i, c in enumerate(r.citations, start=1):
        appui = r.appuis[i - 1] if i - 1 < len(r.appuis) else ""
        citations.append(f"[{i}] passage {c.passage_id}\n  texte cité : « {c.texte_cite} »\n"
                         f"  passage de la réponse qui s'appuie dessus : « {appui} »")
    return (f"Type de question : {q.type}{' (référence marquée incertaine)' if q.incertain else ''}\n\n"
            f"Question :\n{q.question}\n\n"
            f"Réponse de référence (validée) :\n{q.reponse_reference}\n\n"
            f"Articles attendus : {', '.join(q.articles_attendus) or 'aucun'}\n\n"
            f"Réponse de l'assistant :\n{r.texte}\n\n"
            f"Citations de l'assistant ({len(r.citations)}) :\n" + ("\n".join(citations) or "aucune"))


def juger(q: QuestionEval, r: Reponse, client, modele: str = MODELE_JUGE) -> Jugement:
    params = dict(model=modele, max_tokens=MAX_TOKENS_JUGE, system=consigne_juge(),
                  output_config={"effort": EFFORT_JUGE, "format": {"type": "json_schema", "schema": SCHEMA_JUGEMENT}},
                  messages=[{"role": "user", "content": message_juge(q, r)}])
    if modele in MODELES_AVEC_REPLI:
        reponse = client.beta.messages.create(**params, betas=[BETA_REPLI], fallbacks="default")
    else:
        reponse = client.messages.create(**params)
    if reponse.stop_reason in ("refusal", "max_tokens"):
        raise RuntimeError(f"juge sans réponse pour {q.id} (stop_reason = {reponse.stop_reason})")

    contenu = list(reponse.content)
    replis = [i for i, b in enumerate(contenu) if getattr(b, "type", None) == "fallback"]
    if replis:
        contenu = contenu[replis[-1] + 1:]
    texte = next(b.text for b in contenu if getattr(b, "type", None) == "text")
    d = json.loads(texte)

    par_numero = {c["numero"]: c["fidele"] for c in d["citations"]}
    fideles = [bool(par_numero.get(i, False)) for i in range(1, len(r.citations) + 1)]  # absente = infidèle
    conflit = {"oui": True, "non": False}.get(d["conflit_bien_tranche"])
    return Jugement(correcte=d["correcte"], citations_fideles=fideles, conflit_bien_tranche=conflit,
                    commentaire=d["commentaire"], refuse_de_repondre=d["refuse_de_repondre"],
                    ne_tranche_pas=d["ne_tranche_pas"],
                    cout_usd=cout_reponse(reponse.usage, modele_servi(reponse, modele)))


def jugement_de_refus() -> Jugement:
    """Jugement d'une réponse refusée par le pipeline : pas besoin d'appeler le juge."""
    return Jugement(correcte=False, citations_fideles=[], conflit_bien_tranche=None,
                    commentaire="Refus du pipeline (pas de texte à juger).", refuse_de_repondre=True)
