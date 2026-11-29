"""Jeu d'évaluation : modèle d'une question et chargement validé du fichier YAML."""

from collections.abc import Sequence
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ValidationError

from assistant_rh.modeles import Passage


class QuestionEval(BaseModel):
    id: str
    type: Literal["simple", "conflit", "hors_corpus", "piege"]
    question: str
    reponse_reference: str
    articles_attendus: list[str]
    doit_refuser: bool
    incertain: bool
    jeu: Literal["dev", "test"]
    valide_par_michael: bool


def _ids_connus(passages: list[Passage]) -> set[str]:
    """Ids exacts des passages, plus l'id de base (sans « #n ») des articles découpés."""
    ids = {p.id for p in passages}
    ids |= {p.id.rsplit("#", 1)[0] for p in passages if "#" in p.id}
    return ids


def _verifier(q: QuestionEval, connus: set[str], socle: Sequence[str]) -> None:
    inconnus = [a for a in q.articles_attendus if a not in connus]
    if inconnus:
        raise ValueError(f"{q.id} : article(s) absent(s) du corpus : {', '.join(inconnus)}")
    if q.type == "hors_corpus" and (q.articles_attendus or not q.doit_refuser):
        raise ValueError(f"{q.id} : une question hors corpus doit être refusée et ne citer aucun article")
    if q.type in ("simple", "conflit") and not q.articles_attendus:
        raise ValueError(f"{q.id} : une question {q.type} doit citer au moins un article")
    # Un conflit se tranche par un article du socle de hiérarchie du secteur (dentaire : L2253-1 à 3, L1321-3).
    if q.type == "conflit" and not any(a in socle for a in q.articles_attendus):
        raise ValueError(f"{q.id} : une question de conflit doit citer un article du socle du secteur "
                         f"({', '.join(socle) or 'socle vide'})")


def charger_jeu(chemin: Path, passages: list[Passage], exiger_validation: bool = True, *,
                socle: Sequence[str]) -> list[QuestionEval]:
    """Lit le jeu d'évaluation et lève ValueError si une règle est violée. `socle` : `Secteur.socle`, les articles
    dont une question de conflit doit citer au moins un.

    Par défaut, toute question non validée par Michael est refusée."""
    donnees = yaml.safe_load(Path(chemin).read_text(encoding="utf-8"))
    if not isinstance(donnees, list):
        raise ValueError(f"{chemin} : le fichier doit contenir une liste de questions")
    connus = _ids_connus(passages)
    questions: list[QuestionEval] = []
    vus: set[str] = set()
    for i, brut in enumerate(donnees, start=1):
        try:
            q = QuestionEval.model_validate(brut)
        except ValidationError as e:
            ident = brut.get("id", f"n° {i}") if isinstance(brut, dict) else f"n° {i}"
            raise ValueError(f"question {ident} invalide : {e}") from e
        if q.id in vus:
            raise ValueError(f"{q.id} : identifiant en double")
        vus.add(q.id)
        _verifier(q, connus, socle)
        questions.append(q)
    if exiger_validation:
        non_valides = [q.id for q in questions if not q.valide_par_michael]
        if non_valides:
            raise ValueError(f"question(s) non validée(s) par Michael : {', '.join(non_valides)}")
    return questions
