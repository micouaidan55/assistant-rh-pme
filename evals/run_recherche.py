"""Mesure la recherche (bon article dans les passages donnés à Claude) pour les 4 modes.

Usage : uv run python evals/run_recherche.py [--secteur cabinet_dentaire] --jeu dev|test|tous --essai retenu
        [--candidats 60] [--source hybride|sens] [--socle jamais|mixte|toujours]
Sans option, les réglages de `config.py` et le socle de la fiche du secteur. Résultats dans
`secteurs/<nom>/resultats/`. Les notes du reclasseur et les vecteurs des questions sont gardés
dans `evals/.cache/` : un couple (question, passage) n'est payé qu'une fois d'un essai à l'autre.

Critère officiel : tous les articles attendus sont dans les passages (8 + socle éventuel).
Indicateur secondaire : au moins un article attendu y est.
"""

import argparse
import json
import sys
import time
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import voyageai.error  # noqa: E402
from dotenv import load_dotenv  # noqa: E402

from assistant_rh.config import (NB_CANDIDATS_MOTSCLES, NB_CANDIDATS_RECLASSEMENT, NB_PASSAGES,  # noqa: E402
                                 RACINE, REGLE_SOCLE, SECTEUR_DEFAUT, SOURCE_CANDIDATS)
from assistant_rh.corpus.stockage import lire_passages  # noqa: E402
from assistant_rh.recherche.hybride import Recherche  # noqa: E402
from assistant_rh.recherche.motscles import IndexMotsCles  # noqa: E402
from assistant_rh.recherche.reclassement import ReclasseurVoyage  # noqa: E402
from assistant_rh.recherche.vecteurs import IndexVecteurs, VectoriseurVoyage  # noqa: E402
from assistant_rh.secteur import charger_secteur, secteurs_disponibles, verifier_secteur  # noqa: E402
from evals.jeu import charger_jeu  # noqa: E402
from evals.cache import ReclasseurEnCache, VectoriseurEnCache  # noqa: E402
from evals.metriques import (au_moins_un, questions_comptees, rappel_a_k, tableau_markdown,  # noqa: E402
                             taux_par_mode_type)

CACHE = RACINE / "evals" / ".cache"
PRIX_RERANK_PAR_MILLION = 0.05  # rerank-2.5, $ par million de jetons (docs.voyageai.com/docs/pricing)

MODES = ("motscles", "sens", "hybride", "hybride_reclasse")
PAUSE_S = 30
ESSAIS = 6


def _avec_reprise(f):
    for essai in range(ESSAIS):
        try:
            return f()
        except voyageai.error.RateLimitError:
            if essai == ESSAIS - 1:
                raise
            print(f"  limite Voyage atteinte, pause de {PAUSE_S} s", flush=True)
            time.sleep(PAUSE_S)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--secteur", choices=secteurs_disponibles(), default=SECTEUR_DEFAUT)
    ap.add_argument("--jeu", choices=("dev", "test", "tous"), default="dev")
    ap.add_argument("--essai", default="retenu", help="nom de l'essai (suffixe des fichiers de résultats)")
    ap.add_argument("--candidats", type=int, default=NB_CANDIDATS_RECLASSEMENT)
    ap.add_argument("--motscles", type=int, default=NB_CANDIDATS_MOTSCLES, help="BM25 en plus (source union)")
    ap.add_argument("--source", choices=("hybride", "sens", "union"), default=SOURCE_CANDIDATS)
    ap.add_argument("--socle", choices=("jamais", "mixte", "toujours"), default=REGLE_SOCLE)
    args = ap.parse_args()

    load_dotenv(RACINE / ".env")
    secteur = charger_secteur(args.secteur)
    passages = lire_passages(secteur.passages_jsonl)
    verifier_secteur(secteur, passages)
    questions = [q for q in charger_jeu(secteur.questions_yaml, passages, socle=secteur.socle)
                 if args.jeu in ("tous", q.jeu)]
    reclasseur_voyage = ReclasseurVoyage()
    reclasseur = ReclasseurEnCache(reclasseur_voyage, CACHE / "reclasseur.json")
    vectoriseur = VectoriseurEnCache(VectoriseurVoyage(), CACHE / "questions.json")
    index_dir = secteur.index_dir
    recherche = Recherche(passages, IndexMotsCles.charger(index_dir / "bm25.pkl"), IndexVecteurs.charger(index_dir),
                          vectoriseur, reclasseur, nb_candidats_reclasseur=args.candidats,
                          nb_candidats_motscles=args.motscles,
                          source_candidats=args.source, socle=args.socle, socle_ids=secteur.socle)

    resultats: dict[str, dict[str, list[str]]] = {m: {} for m in MODES}
    for q in questions:
        for mode in MODES:
            notes = _avec_reprise(lambda: recherche.rechercher(q.question, mode, k=NB_PASSAGES))
            resultats[mode][q.id] = [n.passage.id for n in notes]
        print(f"{q.id} fait", flush=True)
    reclasseur.sauver()
    vectoriseur.sauver()

    comptees = questions_comptees(questions)
    strict = taux_par_mode_type(questions, resultats)
    secondaire = taux_par_mode_type(questions, resultats, critere=au_moins_un)
    detail = [{"id": q.id, "type": q.type, "mode": mode, "attendus": q.articles_attendus,
               "trouves": resultats[mode][q.id],
               "reussite": rappel_a_k(resultats[mode][q.id], q.articles_attendus),
               "au_moins_un": au_moins_un(resultats[mode][q.id], q.articles_attendus)}
              for q in comptees for mode in MODES]
    nb_par_type = {t: sum(1 for q in comptees if q.type == t) for t in ("simple", "conflit", "piege")}
    nb_passages = {m: [len(resultats[m][q.id]) for q in comptees] for m in MODES}
    taille = "\n".join(f"- {m} : {min(v)} à {max(v)} passages, moyenne {sum(v) / len(v):.1f}"
                        for m, v in nb_passages.items())
    reglages = {"candidats_reclasseur": args.candidats, "source_candidats": args.source,
                "candidats_motscles_en_plus": args.motscles if args.source == "union" else 0, "socle": args.socle}
    cout = reclasseur_voyage.jetons * PRIX_RERANK_PAR_MILLION / 1e6

    jour = date.today().isoformat()
    dossier = secteur.resultats_dir
    dossier.mkdir(exist_ok=True)
    nom = f"recherche_{jour}_{args.essai}"
    (dossier / f"{nom}.json").write_text(
        json.dumps({"secteur": secteur.nom, "jeu": args.jeu, "k": NB_PASSAGES, "reglages": reglages, "questions_par_type": nb_par_type,
                    "jetons_reclasseur_payes": reclasseur_voyage.jetons, "resultats": detail},
                   ensure_ascii=False, indent=1), encoding="utf-8")
    md = (f"# Recherche, essai « {args.essai} » ({secteur.titre}, jeu {args.jeu}, {jour})\n\n"
          f"Réglages : {reglages}.\n\n"
          f"Passages comptés = passages donnés à Claude ({NB_PASSAGES} retenus + socle de hiérarchie éventuel) :\n"
          f"{taille}\n\n"
          f"Questions comptées : {len(comptees)} ({', '.join(f'{t} {n}' for t, n in nb_par_type.items())}) ; "
          f"hors corpus et questions sans article attendu exclues.\n\n"
          f"## Critère officiel : tous les articles attendus présents\n\n{tableau_markdown(strict)}\n\n"
          f"## Indicateur secondaire : au moins un article attendu présent\n\n{tableau_markdown(secondaire)}\n\n"
          f"Jetons du reclasseur payés pendant cet essai (hors cache) : {reclasseur_voyage.jetons} "
          f"(≈ {cout:.4f} $ au tarif public).\n")
    (dossier / f"{nom}.md").write_text(md, encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
