"""Écrit `secteurs/<nom>/questions_a_valider.md` : le jeu d'évaluation en clair, pour relecture par Michael.

Usage : uv run python evals/exporter_pour_validation.py [--secteur cabinet_dentaire]
"""

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from assistant_rh.config import SECTEUR_DEFAUT  # noqa: E402
from assistant_rh.corpus.stockage import lire_passages  # noqa: E402
from assistant_rh.modeles import Passage  # noqa: E402
from assistant_rh.secteur import Secteur, charger_secteur, secteurs_disponibles  # noqa: E402
from evals.jeu import QuestionEval, charger_jeu  # noqa: E402

SORTIE = "questions_a_valider.md"  # dans le dossier du secteur
LONGUEUR_EXTRAIT = 300

TITRES = {
    "simple": "Questions simples",
    "conflit": "Conflits entre textes",
    "hors_corpus": "Hors corpus (refus attendu)",
    "piege": "Pièges",
}


def _passages_de(id_: str, par_id: dict[str, Passage]) -> list[Passage]:
    if id_ in par_id:
        return [par_id[id_]]
    return [p for k, p in par_id.items() if k.rsplit("#", 1)[0] == id_]


def _mots(texte: str) -> set[str]:
    return {m.lower() for m in re.findall(r"\d+(?:,\d+)?|\w{5,}", texte)}


def extrait(texte: str, reference: str, longueur: int = LONGUEUR_EXTRAIT) -> str:
    """Passage de `longueur` caractères au plus, commençant à la phrase la plus proche de la réponse."""
    phrases = [p for p in re.split(r"(?<=[.;:])\s+|\n+", texte) if p.strip()]
    if not phrases:
        return ""
    cibles = _mots(reference)
    debut = max(range(len(phrases)), key=lambda i: len(_mots(phrases[i]) & cibles))
    morceau = " ".join(phrases[debut:])
    prefixe = "… " if debut > 0 else ""
    if len(morceau) > longueur:
        morceau = morceau[:longueur].rsplit(" ", 1)[0] + " …"
    return prefixe + morceau


def _bloc(q: QuestionEval, par_id: dict[str, Passage]) -> str:
    drapeaux = [f"jeu {q.jeu}", "doit refuser" if q.doit_refuser else "doit répondre"]
    if q.incertain:
        drapeaux.append("**incertain**")
    lignes = [
        f"### {q.id} — {q.question}",
        "",
        f"*{' · '.join(drapeaux)}*",
        "",
        f"**Réponse de référence :** {q.reponse_reference}",
        "",
    ]
    if q.articles_attendus:
        lignes.append("**Passages attendus :**")
        lignes.append("")
        for id_ in q.articles_attendus:
            morceaux = _passages_de(id_, par_id)
            p = morceaux[0]
            texte = "\n".join(m.texte for m in morceaux)
            lignes.append(f"- `{id_}` — **{p.article}**, {p.titre_texte}")
            lignes.append(f"  > {extrait(texte, q.reponse_reference)}")
        lignes.append("")
    else:
        lignes += ["**Passages attendus :** aucun", ""]
    lignes += ["Validation : ☐ OK  ☐ À corriger : …", "", "---", ""]
    return "\n".join(lignes)


def exporter(secteur: Secteur, chemin_questions: Path | None = None, sortie: Path | None = None) -> Path:
    chemin_questions = chemin_questions or secteur.questions_yaml
    sortie = sortie or secteur.dossier / SORTIE
    passages = lire_passages(secteur.passages_jsonl)
    par_id = {p.id: p for p in passages}
    jeu = charger_jeu(chemin_questions, passages, exiger_validation=False, socle=secteur.socle)  # à relire : pas encore validé
    parties = [
        "# Jeu d'évaluation à valider",
        "",
        f"Fichier généré par `evals/exporter_pour_validation.py` à partir de `secteurs/{secteur.nom}/questions.yaml` "
        "(ne pas modifier à la main). Pour chaque question : la réponse de référence, les passages "
        "attendus avec leur libellé et un extrait du texte (300 caractères au plus) pour vérifier sans ouvrir le corpus.",
        "",
    ]
    for t, titre in TITRES.items():
        qs = [q for q in jeu if q.type == t]
        n_test = sum(q.jeu == "test" for q in qs)
        parties += [f"## {titre} ({len(qs)} questions, dont {n_test} en test)", ""]
        parties += [_bloc(q, par_id) for q in qs]
    sortie.write_text("\n".join(parties), encoding="utf-8")
    return sortie


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--secteur", choices=secteurs_disponibles(), default=SECTEUR_DEFAUT)
    print(exporter(charger_secteur(ap.parse_args().secteur)))
