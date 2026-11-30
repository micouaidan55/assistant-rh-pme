"""Ce que chaque brique apporte : la version complète (moteur figé) contre des variantes qui retirent une brique,
sur le jeu **test** des deux secteurs. Mesures descriptives : aucun réglage n'est fait d'après elles.

Usage :
  uv run python evals/briques.py seuil_cosinus --secteur S    seuil sur le cosinus pour « sans reclassement »,
                                                             calibré sur dev sans appel à Claude (notes + étiquettes)
  uv run python evals/briques.py estimer --secteur S --variante sans_socle [--seuil 0.4]
                                                             questions qui seraient payées (cache des réponses)
  uv run python evals/briques.py recherche --secteur S        variantes de recherche (Voyage seulement), écrit
                                                             resultats/briques_recherche_test_<date>.json
  uv run python evals/briques.py bout_en_bout --secteur S --seuil-cosinus 0.4
                                                             lit les passages de bout en bout déjà faits
                                                             (`run_complet.py passer --jeu test --essai <variante>`) et
                                                             écrit resultats/briques_bout_en_bout_test_<date>.json

Variantes de bout en bout (Sonnet `low`, comme le moteur) :
  sans_reclassement : `passer --mode hybride --seuil <seuil cosinus>`, sans_socle : `passer --socle jamais`,
  sans_verrou : `passer --seuil 0`.
"""

import argparse
import json
import sys
from datetime import date
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dotenv import load_dotenv  # noqa: E402

from assistant_rh.config import CONTEXTE_PASSAGES, MODE_RECHERCHE, NB_PASSAGES, RACINE, SECTEUR_DEFAUT  # noqa: E402
from assistant_rh.corpus.contexte import lire_contextes  # noqa: E402
from assistant_rh.recherche.hybride import Recherche  # noqa: E402
from assistant_rh.recherche.motscles import IndexMotsCles  # noqa: E402
from assistant_rh.recherche.reclassement import ReclasseurVoyage  # noqa: E402
from assistant_rh.recherche.vecteurs import IndexVecteurs, VectoriseurVoyage  # noqa: E402
from assistant_rh.reponse.controle import refus_avant_appel  # noqa: E402
from assistant_rh.secteur import Secteur, charger_secteur, secteurs_disponibles, verifier_secteur  # noqa: E402
from evals.cache import ReclasseurEnCache, VectoriseurEnCache  # noqa: E402
from evals.metriques import calculer_metriques, calibrer_seuil, questions_comptees, rappel_a_k  # noqa: E402
from evals.run_complet import (CACHE, CONFIGS, _dernier, _lire, _meilleures_notes, _questions,  # noqa: E402
                               cle_reponse, lire_resultats, resoudre_seuil, type_de_note)

CONFIG = "sonnet_low"
COUT_ESTIME_PAR_QUESTION = 0.05  # assistant + juge, $ (prudent)
NOTE_DESCRIPTIVE = ("Variantes mesurées sur le jeu test pour décrire le moteur figé le 30/11/2026 ; aucun réglage "
                    "n'a été fait d'après elles.")

# (clé, brique, nom affiché, réglages de la recherche) ; la version complète : hybride_reclasse, union, socle mixte.
VARIANTES_RECHERCHE = [
    ("motscles", "sens", "Mots-clés seuls", {"mode": "motscles"}),
    ("sens", "motscles", "Sens seul", {"mode": "sens"}),
    ("hybride", "reclassement", "Hybride sans reclassement", {"mode": "hybride"}),
    ("sans_union", "union", "Sans union des candidats", {"source_candidats": "sens"}),
    ("sans_socle", "socle", "Sans socle de hiérarchie", {"socle": "jamais"}),
]
PRECISIONS_RECHERCHE = {
    "motscles": "Les 12 meilleurs textes par les mots exacts, sans recherche par le sens ni reclassement.",
    "sens": "Les 12 meilleurs textes par le sens, sans mots exacts ni reclassement.",
    "hybride": "Les deux recherches mêlées, sans reclassement.",
    "sans_union": "Le reclasseur ne reçoit que les candidats trouvés par le sens.",
    "sans_socle": "Les articles qui disent quel texte l'emporte ne sont jamais ajoutés.",
}
VARIANTES_BOUT = [("sans_reclassement", "reclassement", "Sans reclassement"),
                  ("sans_socle", "socle", "Sans socle de hiérarchie"),
                  ("sans_verrou", "verrou", "Sans verrou de refus avant l'appel")]


def _recherche(secteur: Secteur, passages, **reglages) -> Recherche:
    index_dir = secteur.index_dir
    return Recherche(passages, IndexMotsCles.charger(index_dir / "bm25.pkl"), IndexVecteurs.charger(index_dir),
                     VectoriseurEnCache(VectoriseurVoyage(), CACHE / "questions.json"),
                     ReclasseurEnCache(ReclasseurVoyage(), CACHE / "reclasseur.json"),
                     socle_ids=secteur.socle, articles_lies=secteur.articles_lies,
                     max_articles_lies=secteur.max_articles_lies,
                     contextes=lire_contextes(index_dir / "contextes.json", CONTEXTE_PASSAGES), **reglages)


def _sauver(recherche: Recherche) -> None:
    recherche._vectoriseur.sauver()
    recherche._reclasseur.sauver()


def seuil_cosinus(secteur: Secteur) -> float:
    """Seuil sur la meilleure note cosinus (mode `hybride`), calibré sur dev avec la règle de `calibrer_seuil`,
    sans appel à Claude : seules comptent la note et l'étiquette `doit_refuser` (aucune abstention du modèle)."""
    passages, questions = _questions(secteur, "dev")
    recherche = _recherche(secteur, passages)
    sans_abstention = SimpleNamespace(refus=False, refuse_de_repondre=False, ne_tranche_pas=False)
    lignes = [(q, sans_abstention, sans_abstention,
               _meilleures_notes(recherche.rechercher(q.question.strip(), "hybride"))) for q in questions]
    _sauver(recherche)
    seuil = calibrer_seuil(lignes, "cosinus")
    print(f"{secteur.nom} : seuil cosinus calibré sur dev ({len(lignes)} questions) : {seuil!r}")
    for q, _, _, notes in sorted(lignes, key=lambda l: l[3].get("cosinus", 0)):
        print(f"  {q.id:<4} {q.type:<11} doit_refuser={q.doit_refuser!s:<5} cosinus={notes.get('cosinus', 0):.4f}")
    return seuil


def _reglages_bout(secteur: Secteur, variante: str, seuil: float | None) -> tuple[str, str, dict]:
    """(mode, socle, seuils) d'une variante de bout en bout."""
    if variante == "sans_reclassement":
        return "hybride", "mixte", {type_de_note("hybride"): seuil}
    s = resoudre_seuil(secteur, None)
    if variante == "sans_socle":
        return MODE_RECHERCHE, "jamais", {type_de_note(MODE_RECHERCHE): s}
    if variante == "sans_verrou":
        return MODE_RECHERCHE, "mixte", {}
    raise ValueError(variante)


def estimer(secteur: Secteur, variante: str, seuil: float | None) -> tuple[int, int]:
    """(questions test qui seraient payées, questions test) : ni en cache, ni refusées avant l'appel."""
    load_dotenv(RACINE / ".env")
    modele, effort = CONFIGS[CONFIG]
    mode, socle, seuils = _reglages_bout(secteur, variante, seuil)
    passages, questions = _questions(secteur, "test")
    recherche = _recherche(secteur, passages, socle=socle)
    cache = _lire(CACHE / "reponses.json", {})
    payees = 0
    for q in questions:
        notes = recherche.rechercher(q.question.strip(), mode)
        if refus_avant_appel(notes, seuils):
            continue
        payees += cle_reponse(modele, effort, mode, q.question, notes, secteur.consigne) not in cache
    _sauver(recherche)
    print(f"{secteur.nom} / {variante} : {payees} questions payées sur {len(questions)}, "
          f"≈ {payees * COUT_ESTIME_PAR_QUESTION:.2f} $")
    return payees, len(questions)


def _taux_article(questions, trouves: dict[str, list[str]]) -> dict:
    comptees = questions_comptees(questions)
    ok = [rappel_a_k(trouves[q.id], q.articles_attendus) for q in comptees]
    return {"article_retrouve": sum(ok) / len(ok) if ok else None, "n_article_retrouve": len(ok)}


def _ecrire(secteur: Secteur, genre: str, donnees: dict) -> Path:
    chemin = secteur.resultats_dir / f"briques_{genre}_test_{date.today().isoformat()}.json"
    chemin.write_text(json.dumps(donnees, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"écrit : {chemin}")
    return chemin


def recherche(secteur: Secteur) -> Path:
    load_dotenv(RACINE / ".env")
    passages, questions = _questions(secteur, "test")
    verifier_secteur(secteur, passages)

    def trouves(reglages: dict) -> dict[str, list[str]]:
        mode = reglages.pop("mode", MODE_RECHERCHE)
        r = _recherche(secteur, passages, **reglages)
        sortie = {q.id: [n.passage.id for n in r.rechercher(q.question.strip(), mode, k=NB_PASSAGES)]
                  for q in questions}
        _sauver(r)
        return sortie

    complet = _taux_article(questions, trouves({}))
    variantes = [{"cle": cle, "brique": brique, "nom": nom, "reglages": dict(reglages),
                  "precision": PRECISIONS_RECHERCHE[cle],
                  "mesures": _taux_article(questions, trouves(dict(reglages)))}
                 for cle, brique, nom, reglages in VARIANTES_RECHERCHE]
    return _ecrire(secteur, "recherche", {
        "secteur": secteur.nom, "jeu": "test", "genre": "recherche", "note": NOTE_DESCRIPTIVE + (
            " Mesure : tous les articles attendus sont parmi les passages donnés à Claude (12 passages + socle "
            "éventuel), questions qui attendent un article."),
        "complet": complet, "variantes": variantes})


def _mesures_test(secteur: Secteur, chemin: Path) -> tuple[dict, dict]:
    donnees, lignes = lire_resultats(secteur, chemin)
    if not donnees.get("complet"):
        raise ValueError(f"{chemin.name} : passage incomplet")
    return donnees, calculer_metriques([l[:3] for l in lignes if l[0].jeu == "test"])


def bout_en_bout(secteur: Secteur, seuil_cos: float) -> Path:
    reference = _dernier(secteur, CONFIG, "test")
    _, complet = _mesures_test(secteur, reference)
    variantes = []
    for cle, brique, nom in VARIANTES_BOUT:
        chemin = _dernier(secteur, CONFIG, "test", cle)
        donnees, mesures = _mesures_test(secteur, chemin)
        precision = {"sans_reclassement": f"Sans reclassement, le seuil de refus avant l'appel porte sur la note de "
                                          f"sens (cosinus) : {seuil_cos:.4f}".replace(".", ",") +
                                          ", calibré sur les questions de dev avec la même règle que le seuil du "
                                          "moteur, sans appel à Claude.",
                     "sans_verrou": "Aucun refus avant l'appel : toutes les questions sont envoyées à Claude.",
                     "sans_socle": "Le socle n'est jamais ajouté ; le reste (seuil compris) est inchangé."}[cle]
        variantes.append({"cle": cle, "brique": brique, "nom": nom, "fichier": chemin.name,
                          "mode": donnees["mode"], "socle": donnees.get("socle"), "seuils": donnees["seuils"],
                          "precision": precision, "mesures": mesures})
    return _ecrire(secteur, "bout_en_bout", {
        "secteur": secteur.nom, "jeu": "test", "genre": "bout_en_bout", "config": CONFIG,
        "reference": reference.name, "seuil_cosinus_dev": seuil_cos,
        "note": NOTE_DESCRIPTIVE + " Claude Sonnet 5.5 (effort bas), notes du juge Claude Opus 5.5.",
        "complet": complet, "variantes": variantes})


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=("seuil_cosinus", "estimer", "recherche", "bout_en_bout"))
    ap.add_argument("--secteur", choices=secteurs_disponibles(), default=SECTEUR_DEFAUT)
    ap.add_argument("--variante", choices=[v[0] for v in VARIANTES_BOUT])
    ap.add_argument("--seuil", type=float, help="seuil cosinus (variante sans_reclassement)")
    ap.add_argument("--seuil-cosinus", type=float, help="seuil cosinus utilisé, noté dans le fichier")
    args = ap.parse_args()
    secteur = charger_secteur(args.secteur)
    if args.action == "seuil_cosinus":
        load_dotenv(RACINE / ".env")
        seuil_cosinus(secteur)
    elif args.action == "estimer":
        estimer(secteur, args.variante, args.seuil)
    elif args.action == "recherche":
        recherche(secteur)
    else:
        bout_en_bout(secteur, args.seuil_cosinus)


if __name__ == "__main__":
    main()
