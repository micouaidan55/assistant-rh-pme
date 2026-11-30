"""Mesure la recherche (bon article dans les passages donnés à Claude) pour les 4 modes.

Usage : uv run python evals/run_recherche.py [--secteur cabinet_dentaire] --jeu dev|test|tous --essai retenu
        [--candidats 60] [--source hybride|sens] [--socle jamais|mixte|toujours] [--contexte N] [--index DOSSIER]
        [--reformulation aucune|motscles|reclasseur|les_deux] [--k 12] [--diversite 0]
--contexte : intitulés de contexte ajoutés au texte donné au reclasseur ; --index : autre dossier d'index (vecteurs
construits avec un contexte, scripts/construire_index.py --sortie) ; --reformulation : question reformulée par
Haiku (payant, cache evals/.cache/reformulations.json, dépense dans evals/resultats/budget_v2.json) ; --k : passages
retenus ; --diversite : places réservées au meilleur passage de chaque niveau absent (PLACES_DIVERSITE). Sans
option, les réglages de `config.py` et le socle de la fiche du secteur. Résultats dans `secteurs/<nom>/resultats/`.
Les notes du reclasseur et les vecteurs des questions sont gardés dans `evals/.cache/` : un couple (question,
passage) n'est payé qu'une fois d'un essai à l'autre.

Critère officiel : tous les articles attendus sont dans les passages (NB_PASSAGES + socle éventuel).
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

from assistant_rh.config import (CONTEXTE_PASSAGES, MODELE_HAIKU, NB_CANDIDATS_MOTSCLES,  # noqa: E402
                                 NB_CANDIDATS_RECLASSEMENT, NB_PASSAGES, PLACES_DIVERSITE, RACINE, REFORMULATION, REGLE_SOCLE,
                                 SECTEUR_DEFAUT, SOURCE_CANDIDATS)
from assistant_rh.corpus.contexte import lire_contextes  # noqa: E402
from assistant_rh.corpus.stockage import lire_passages  # noqa: E402
from assistant_rh.recherche.hybride import Recherche  # noqa: E402
from assistant_rh.recherche.motscles import IndexMotsCles  # noqa: E402
from assistant_rh.recherche.reclassement import ReclasseurVoyage  # noqa: E402
from assistant_rh.recherche.reformulation import CONSIGNE_REFORMULATION, ReformulateurHaiku  # noqa: E402
from assistant_rh.recherche.vecteurs import IndexVecteurs, VectoriseurVoyage  # noqa: E402
from assistant_rh.secteur import charger_secteur, secteurs_disponibles, verifier_secteur  # noqa: E402
from evals.jeu import charger_jeu  # noqa: E402
from evals.cache import ReclasseurEnCache, ReformulateurEnCache, VectoriseurEnCache  # noqa: E402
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
    ap.add_argument("--contexte", type=int, default=CONTEXTE_PASSAGES, help="intitulés de contexte pour le reclasseur")
    ap.add_argument("--index", type=Path, default=None, help="dossier d'index (défaut : index/ du secteur)")
    ap.add_argument("--k", type=int, default=NB_PASSAGES, help="passages retenus (défaut NB_PASSAGES)")
    ap.add_argument("--diversite", type=int, default=PLACES_DIVERSITE, help="places réservées aux niveaux absents")
    ap.add_argument("--reformulation", choices=("aucune", "motscles", "reclasseur", "les_deux"), default=REFORMULATION,
                    help="question reformulée par Haiku (payant, compté dans evals/resultats/budget_v2.json)")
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
    index_dir = args.index or secteur.index_dir
    contextes = lire_contextes(secteur.index_dir / "contextes.json", args.contexte)
    haiku = reformulateur = None
    if args.reformulation != "aucune":
        import anthropic

        from evals.run_complet import BUDGET_USD, Budget
        budget = Budget(BUDGET_USD)
        budget.verifier()
        haiku = ReformulateurHaiku(anthropic.Anthropic())
        reformulateur = ReformulateurEnCache(haiku, CACHE / "reformulations.json", MODELE_HAIKU, CONSIGNE_REFORMULATION)
    recherche = Recherche(passages, IndexMotsCles.charger(index_dir / "bm25.pkl"), IndexVecteurs.charger(index_dir),
                          vectoriseur, reclasseur, nb_candidats_reclasseur=args.candidats,
                          nb_candidats_motscles=args.motscles,
                          source_candidats=args.source, socle=args.socle, socle_ids=secteur.socle,
                          articles_lies=secteur.articles_lies, max_articles_lies=secteur.max_articles_lies,
                          contextes=contextes, reformulateur=reformulateur, reformulation=args.reformulation,
                          places_diversite=args.diversite)

    resultats: dict[str, dict[str, list[str]]] = {m: {} for m in MODES}
    for q in questions:
        for mode in MODES:
            notes = _avec_reprise(lambda: recherche.rechercher(q.question, mode, k=args.k))
            resultats[mode][q.id] = [n.passage.id for n in notes]
        print(f"{q.id} fait", flush=True)
    reclasseur.sauver()
    vectoriseur.sauver()
    if haiku is not None:
        reformulateur.sauver()
        budget.ajouter("reformulation_recherche", haiku.cout_usd)
        print(f"Reformulation Haiku payée pendant cet essai : {haiku.cout_usd:.4f} $", flush=True)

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
                "candidats_motscles_en_plus": args.motscles if args.source == "union" else 0, "socle": args.socle,
                "contexte_reclasseur": args.contexte, "reformulation": args.reformulation,
                "places_diversite": args.diversite,
                "index": str(index_dir.relative_to(RACINE)) if index_dir.is_relative_to(RACINE) else "hors dépôt (essai)"}
    cout = reclasseur_voyage.jetons * PRIX_RERANK_PAR_MILLION / 1e6

    jour = date.today().isoformat()
    dossier = secteur.resultats_dir
    dossier.mkdir(exist_ok=True)
    nom = f"recherche_{jour}_{args.essai}"
    (dossier / f"{nom}.json").write_text(
        json.dumps({"secteur": secteur.nom, "jeu": args.jeu, "k": args.k, "reglages": reglages, "questions_par_type": nb_par_type,
                    "jetons_reclasseur_payes": reclasseur_voyage.jetons, "resultats": detail},
                   ensure_ascii=False, indent=1), encoding="utf-8")
    md = (f"# Recherche, essai « {args.essai} » ({secteur.titre}, jeu {args.jeu}, {jour})\n\n"
          f"Réglages : {reglages}.\n\n"
          f"Passages comptés = passages donnés à Claude ({args.k} retenus + socle de hiérarchie et articles liés éventuels) :\n"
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
