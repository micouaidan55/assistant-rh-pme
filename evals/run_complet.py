"""Évaluation de bout en bout : assistant + juge sur le jeu d'évaluation, sous un budget dur.

Usage (`--secteur` : dossier de `secteurs/`, par défaut le cabinet dentaire) :
  uv run python evals/run_complet.py passer [--secteur cabinet_dentaire] --config opus_low --jeu dev [--limite 5]
                                            [--seuil 0.2]
  uv run python evals/run_complet.py calibrer --config opus_low      (seuil sur dev, d'après le dernier passage)
  uv run python evals/run_complet.py rapport                         (tableaux des configurations passées)
  uv run python evals/run_complet.py relecture --config opus_low [--jeu test]  (10 réponses tirées au hasard pour Michael)

Caches (hors dépôt, `evals/.cache/`) : réponses par (modèle, effort, mode, question, empreinte des passages
envoyés et de la consigne), jugements par (juge, effort du juge, empreinte de sa consigne, question, réponse).
Relancer ne repaie que ce qui manque ; un passage ou une consigne modifiés sont repayés. Les fichiers de
`secteurs/<nom>/resultats/` ne sont pas des caches : ils gardent les mesures publiées.
Budget : `evals/resultats/budget_v2.json` cumule tout ce qui est payé à Claude (assistant + juge) depuis la
version 2, tous secteurs confondus (`budget.json` garde la dépense de la version 1) ; le passage s'arrête
proprement si le cumul ou la projection dépasse le budget (20 $ par défaut).
Le temps mesuré inclut la recherche, mais les appels Voyage sont en cache pour les questions déjà vues.
"""

import argparse
import hashlib
import json
import random
import sys
import time
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import anthropic  # noqa: E402
import voyageai.error  # noqa: E402
from dotenv import load_dotenv  # noqa: E402

from assistant_rh.config import (MODE_RECHERCHE, MODELE_BASE, MODELE_HAIKU, MODELE_JUGE,  # noqa: E402
                                 MODELE_SONNET, RACINE, REGLE_SOCLE, SECTEUR_DEFAUT)
from assistant_rh.config import CONTEXTE_PASSAGES  # noqa: E402
from assistant_rh.corpus.contexte import lire_contextes  # noqa: E402
from assistant_rh.corpus.stockage import lire_passages  # noqa: E402
from assistant_rh.modeles import Reponse  # noqa: E402
from assistant_rh.pipeline import Assistant  # noqa: E402
from assistant_rh.recherche.hybride import NOTES_AJOUTEES, PassageNote, Recherche  # noqa: E402
from assistant_rh.recherche.motscles import IndexMotsCles  # noqa: E402
from assistant_rh.recherche.reclassement import ReclasseurVoyage  # noqa: E402
from assistant_rh.recherche.vecteurs import IndexVecteurs, VectoriseurVoyage  # noqa: E402
from assistant_rh.reponse.generation import blocs_search_result  # noqa: E402
from assistant_rh.reponse.controle import refus_avant_appel  # noqa: E402
from assistant_rh.secteur import Secteur, charger_secteur, secteurs_disponibles, verifier_secteur  # noqa: E402
from evals import juge as module_juge  # noqa: E402
from evals.cache import ReclasseurEnCache, VectoriseurEnCache  # noqa: E402
from evals.jeu import charger_jeu  # noqa: E402
from evals.juge import EFFORT_JUGE, Jugement, juger, jugement_de_refus  # noqa: E402
from evals.metriques import calculer_metriques, calibrer_seuil, est_abstention  # noqa: E402

CACHE = RACINE / "evals" / ".cache"
BUDGET_JSON = RACINE / "evals" / "resultats" / "budget_v2.json"
BUDGET_USD = 20.0
NOTE_TYPE = "reclasseur"
GRAINE_RELECTURE = 20261126

CONFIGS = {
    "opus_low": (MODELE_BASE, "low"),
    "sonnet_low": (MODELE_SONNET, "low"),
    "haiku": (MODELE_HAIKU, "low"),
    "opus_medium": (MODELE_BASE, "medium"),
}


class BudgetDepasse(Exception):
    pass


def _cle(*parties) -> str:
    return hashlib.sha256("\x00".join(map(str, parties)).encode()).hexdigest()


def empreinte(texte: str) -> str:
    """Hash court (12 caractères) d'un texte envoyé au modèle."""
    return hashlib.sha256(texte.encode()).hexdigest()[:12]


def empreinte_passages(notes: list[PassageNote]) -> str:
    """Empreinte de ce que Claude reçoit pour chaque passage, dans l'ordre : id, titre du bloc et texte."""
    blocs = blocs_search_result(notes)
    return empreinte(json.dumps([[pn.passage.id, b["title"], pn.passage.texte] for pn, b in zip(notes, blocs)],
                                ensure_ascii=False))


def cle_reponse(modele: str, effort: str, mode: str, question: str, notes: list[PassageNote], consigne: str) -> str:
    """`consigne` : celle du secteur. Le secteur n'entre pas autrement dans la clé : pour le cabinet dentaire,
    la clé est la même qu'avant le passage aux dossiers de secteur."""
    return _cle(modele, effort, mode, question, empreinte_passages(notes), empreinte(consigne))


def cle_jugement(q, r: Reponse, consigne_juge: str) -> str:
    return _cle(MODELE_JUGE, EFFORT_JUGE, empreinte(consigne_juge), q.id, q.reponse_reference, r.texte,
                json.dumps([c.model_dump() for c in r.citations], ensure_ascii=False), r.appuis)


def _lire(chemin: Path, defaut):
    return json.loads(chemin.read_text(encoding="utf-8")) if chemin.exists() else defaut


def _ecrire(chemin: Path, donnees) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    tmp = chemin.with_suffix(".tmp")
    tmp.write_text(json.dumps(donnees, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(chemin)


class Budget:
    def __init__(self, plafond: float):
        self.plafond = plafond
        self.etat = _lire(BUDGET_JSON, {"plafond_usd": plafond, "depense_usd": 0.0, "postes": {}})

    @property
    def depense(self) -> float:
        return self.etat["depense_usd"]

    def ajouter(self, poste: str, montant: float) -> None:
        self.etat["depense_usd"] = round(self.etat["depense_usd"] + montant, 6)
        self.etat["postes"][poste] = round(self.etat["postes"].get(poste, 0.0) + montant, 6)
        _ecrire(BUDGET_JSON, self.etat)

    def verifier(self, projection: float | None = None) -> None:
        if self.depense >= self.plafond:
            raise BudgetDepasse(f"dépense cumulée {self.depense:.2f} $ ≥ budget {self.plafond:.2f} $")
        if projection is not None and projection > self.plafond:
            raise BudgetDepasse(f"projection {projection:.2f} $ > budget {self.plafond:.2f} $ "
                                f"(dépensé {self.depense:.2f} $)")


class RechercheEnregistree:
    """Laisse passer la recherche et garde les passages notés de la dernière question."""

    def __init__(self, recherche):
        self._recherche = recherche
        self.dernieres: list[PassageNote] = []

    def rechercher(self, question, mode, k=None):
        return self.rechercher_detaille(question, mode, k)[0]

    def rechercher_detaille(self, question, mode, k=None):
        """Celle qu'appelle l'assistant (trace « Sous le capot ») ; réessaie si Voyage limite le débit."""
        for essai in range(6):
            try:
                notes, detail = (self._recherche.rechercher_detaille(question, mode) if k is None
                                 else self._recherche.rechercher_detaille(question, mode, k=k))
                self.dernieres = notes
                return notes, detail
            except voyageai.error.RateLimitError:
                if essai == 5:
                    raise
                print("  limite Voyage atteinte, pause de 30 s", flush=True)
                time.sleep(30)


def _meilleures_notes(notes: list[PassageNote]) -> dict[str, float]:
    sortie: dict[str, float] = {}
    for pn in notes:
        if pn.note_type not in NOTES_AJOUTEES:
            sortie[pn.note_type] = max(sortie.get(pn.note_type, float("-inf")), pn.note)
    return sortie


def _refus_seuil(r: Reponse, raison: str, message_refus: str) -> Reponse:
    return Reponse(texte=message_refus, citations=[], refus=True, raison_refus=raison, phrases_sans_source=[],
                   passages=r.passages, cout_usd=0.0, duree_s=0.0, modele=r.modele)


def _questions(secteur: Secteur, jeu: str):
    passages = lire_passages(secteur.passages_jsonl)
    qs = charger_jeu(secteur.questions_yaml, passages, socle=secteur.socle)
    return passages, [q for q in qs if jeu == "tous" or q.jeu == jeu]


def resoudre_seuil(secteur: Secteur, seuil: float | None) -> float:
    """Seuil de refus de la passe : celui demandé, sinon celui de la fiche du secteur (0 = pas de refus)."""
    return secteur.seuils.get(NOTE_TYPE, 0.0) if seuil is None else seuil


def type_de_note(mode: str) -> str:
    """Note sur laquelle porte le seuil de refus avant appel : celle du reclasseur, ou le cosinus sans reclassement
    (`hybride`, variante « sans reclassement » de l'onglet des briques)."""
    return NOTE_TYPE if mode == "hybride_reclasse" else "cosinus"


def passer(secteur: Secteur, config: str, jeu: str, limite: int | None, seuil: float | None,
           budget_usd: float, essai: str | None = None, mode: str = MODE_RECHERCHE,
           socle: str = REGLE_SOCLE) -> Path:
    """`mode` et `socle` : autres que ceux du moteur pour les variantes de l'onglet des briques (evals/briques.py) ;
    hors du mode du moteur, le seuil de la fiche (note du reclasseur) ne vaut pas : `seuil` est obligatoire."""
    if mode != MODE_RECHERCHE and seuil is None:
        raise ValueError(f"mode {mode!r} : donner le seuil (--seuil), celui de la fiche porte sur le reclasseur")
    load_dotenv(RACINE / ".env")
    modele, effort = CONFIGS[config]
    passages, questions = _questions(secteur, jeu)
    verifier_secteur(secteur, passages)
    consigne_juge = module_juge.consigne_juge(secteur)
    if limite:
        questions = questions[:limite]

    vectoriseur = VectoriseurEnCache(VectoriseurVoyage(), CACHE / "questions.json")
    reclasseur = ReclasseurEnCache(ReclasseurVoyage(), CACHE / "reclasseur.json")
    index_dir = secteur.index_dir
    recherche = RechercheEnregistree(Recherche(passages, IndexMotsCles.charger(index_dir / "bm25.pkl"),
                                               IndexVecteurs.charger(index_dir), vectoriseur, reclasseur,
                                               socle=socle, socle_ids=secteur.socle, articles_lies=secteur.articles_lies,
                                               max_articles_lies=secteur.max_articles_lies,
                                               contextes=lire_contextes(index_dir / "contextes.json",
                                                                        CONTEXTE_PASSAGES)))
    client = anthropic.Anthropic()
    seuil = resoudre_seuil(secteur, seuil)
    seuils = {type_de_note(mode): seuil} if seuil > 0 else {}
    assistant = Assistant(recherche, client, modele, mode, seuils, effort=effort,
                          consigne=secteur.consigne, message_refus=secteur.message_refus)

    cache_rep_chemin, cache_jug_chemin = CACHE / "reponses.json", CACHE / "jugements.json"
    cache_rep, cache_jug = _lire(cache_rep_chemin, {}), _lire(cache_jug_chemin, {})
    budget = Budget(budget_usd)
    lignes, payees, paye_ce_passage = [], 0, 0.0

    try:
        for n, q in enumerate(questions, start=1):
            budget.verifier()
            # Recherche d'abord (Voyage en cache) : la clé dépend des passages qui seraient envoyés à Claude.
            notes = recherche.rechercher(q.question.strip(), mode)
            cle_r = cle_reponse(modele, effort, mode, q.question, notes, secteur.consigne)
            if cle_r in cache_rep:
                brut = cache_rep[cle_r]
                r = Reponse.model_validate(brut["reponse"])
                raison = refus_avant_appel(notes, seuils)
                if raison:
                    r = _refus_seuil(r, raison, secteur.message_refus)
                source = "cache"
            else:
                r = assistant.repondre(q.question)
                notes = recherche.dernieres
                source = "appel"
                if r.cout_usd > 0:  # réponse payée : on la garde (un refus avant appel se recalcule gratuitement)
                    cache_rep[cle_r] = {"reponse": r.model_dump(mode="json"),
                                        "notes": [pn.model_dump(mode="json") for pn in notes]}
                    _ecrire(cache_rep_chemin, cache_rep)
                    budget.ajouter(f"assistant_{config}", r.cout_usd)
                    paye_ce_passage += r.cout_usd

            if r.refus:
                j = jugement_de_refus()
            else:
                cle_j = cle_jugement(q, r, consigne_juge)
                if cle_j in cache_jug:
                    j = Jugement.model_validate(cache_jug[cle_j])
                else:
                    budget.verifier()
                    j = juger(q, r, client, consigne=consigne_juge)
                    cache_jug[cle_j] = j.model_dump(mode="json")
                    _ecrire(cache_jug_chemin, cache_jug)
                    budget.ajouter("juge", j.cout_usd)
                    paye_ce_passage += j.cout_usd
                    source += "+juge"

            if source != "cache":
                payees += 1
                if payees >= 5:  # projection : moyenne payée × questions restantes
                    restantes = len(questions) - n
                    budget.verifier(budget.depense + paye_ce_passage / payees * restantes)

            lignes.append({"id": q.id, "jeu": q.jeu, "type": q.type, "notes_max": _meilleures_notes(notes),
                           "reponse": r.model_dump(mode="json"), "jugement": j.model_dump(mode="json")})
            print(f"{n:>2}/{len(questions)} {q.id:<4} {source:<11} refus={r.refus!s:<5} correcte={j.correcte!s:<5} "
                  f"cout={r.cout_usd:.4f} juge={j.cout_usd:.4f} t={r.duree_s:.1f}s cumul={budget.depense:.2f} $",
                  flush=True)
    except BudgetDepasse as e:
        print(f"ARRÊT : {e}", flush=True)
    finally:
        vectoriseur.sauver()
        reclasseur.sauver()

    secteur.resultats_dir.mkdir(exist_ok=True)
    nom = f"complet_{config}_{jeu}{'_' + str(limite) if limite else ''}{'_' + essai if essai else ''}_{date.today().isoformat()}.json"
    sortie = secteur.resultats_dir / nom
    _ecrire(sortie, {"secteur": secteur.nom, "config": config, "modele": modele, "effort": effort, "mode": mode, "socle": socle, "jeu": jeu,
                     "seuils": seuils, "juge": MODELE_JUGE, "effort_juge": EFFORT_JUGE,
                     "complet": len(lignes) == len(questions), "lignes": lignes})
    print(f"écrit : {sortie} ; payé pendant ce passage {paye_ce_passage:.2f} $ ; cumul {budget.depense:.2f} $")
    return sortie


def lire_resultats(secteur: Secteur, chemin: Path):
    """(données, lignes (question, réponse, jugement, notes_max))."""
    donnees = _lire(chemin, None)
    _, questions = _questions(secteur, "tous")
    par_id = {q.id: q for q in questions}
    lignes = [(par_id[l["id"]], Reponse.model_validate(l["reponse"]), Jugement.model_validate(l["jugement"]),
               l["notes_max"]) for l in donnees["lignes"]]
    return donnees, lignes


def _dernier(secteur: Secteur, config: str, jeu: str, essai: str | None = None) -> Path:
    """Dernier résultat complet ; `essai` nomme un passage particulier (complet_<config>_<jeu>_<essai>_<date>.json)."""
    motif = f"complet_{config}_{jeu}_{essai}_2*.json" if essai else f"complet_{config}_{jeu}_2*.json"
    fichiers = sorted(secteur.resultats_dir.glob(motif))
    if not fichiers:
        raise FileNotFoundError(f"aucun résultat {motif}")
    return fichiers[-1]


def calibrer(secteur: Secteur, config: str, essai: str | None = None) -> None:
    """Le passage lu doit avoir été fait avec `--seuil 0` : un refus avant appel y masquerait la réponse du modèle."""
    _, lignes = lire_resultats(secteur, _dernier(secteur, config, "dev", essai))
    lignes = [l for l in lignes if l[0].jeu == "dev"]
    seuil = calibrer_seuil(lignes, NOTE_TYPE)
    print(f"seuil {NOTE_TYPE} calibré sur dev ({len(lignes)} questions) : {seuil:.4f}")
    for q, r, j, notes in sorted(lignes, key=lambda l: l[3].get(NOTE_TYPE, 0)):
        print(f"  {q.id:<4} {q.type:<11} doit_refuser={q.doit_refuser!s:<5} note={notes.get(NOTE_TYPE, 0):.4f} "
              f"abstention={est_abstention(r, j)}")


def _fmt(cle, v):
    if v is None:
        return "-"
    if cle == "affirmations_sans_source":
        return str(v)
    if cle == "cout_moyen_usd":
        return f"{v:.4f} $".replace(".", ",")
    if cle == "temps_moyen_s":
        return f"{v:.1f} s".replace(".", ",")
    return f"{100 * v:.0f} %"


OBJECTIFS = [("article_retrouve", "Bon article retrouvé", "≥ 90 %"), ("reponse_correcte", "Réponse correcte", "≥ 85 %"),
             ("citations_fideles", "Citations fidèles", "≥ 95 %"),
             ("affirmations_sans_source", "Affirmations sans source", "0"),
             ("refus_corrects", "Refus corrects", "≥ 90 %"), ("refus_a_tort", "Refus à tort", "≤ 5 %"),
             ("conflits_bien_tranches", "Conflits bien tranchés", "≥ 80 %"),
             ("cout_moyen_usd", "Coût moyen par question", "≤ 0,03 $"), ("temps_moyen_s", "Temps moyen", "≤ 10 s")]


def tient(cle, v) -> bool:
    if v is None:
        return False
    return {"article_retrouve": v >= 0.90, "reponse_correcte": v >= 0.85, "citations_fideles": v >= 0.95,
            "affirmations_sans_source": v == 0, "refus_corrects": v >= 0.90, "refus_a_tort": v <= 0.05,
            "conflits_bien_tranches": v >= 0.80, "cout_moyen_usd": v <= 0.03, "temps_moyen_s": v <= 10}[cle]


def rapport(secteur: Secteur, configs: list[str]) -> None:
    for jeu in ("test", "dev", "tous"):
        print(f"\n### Jeu {jeu}\n")
        mesures = {}
        for c in configs:
            _, lignes = lire_resultats(secteur, _dernier(secteur, c, "tous"))
            mesures[c] = calculer_metriques([l[:3] for l in lignes if jeu == "tous" or l[0].jeu == jeu])
        print("| Mesure | Objectif | " + " | ".join(configs) + " |")
        print("|---|---|" + "---|" * len(configs))
        for cle, nom, obj in OBJECTIFS:
            cells = [f"{_fmt(cle, mesures[c][cle])}{'' if tient(cle, mesures[c][cle]) else ' ✗'}" for c in configs]
            print(f"| {nom} | {obj} | " + " | ".join(cells) + " |")
        print("\nEffectifs : " + "; ".join(f"{c} : " + ", ".join(f"{k[2:]} {v}" for k, v in mesures[c].items()
                                                                  if k.startswith("n_")) for c in configs))


def relecture(secteur: Secteur, config: str, n: int = 10, jeu: str = "tous") -> Path:
    """`jeu` : le passage dans lequel tirer (« tous » pour la v1 du dentaire, « test » pour la mesure finale v2)."""
    donnees, lignes = lire_resultats(secteur, _dernier(secteur, config, jeu))
    jugees = [l for l in lignes if not l[1].refus]  # un refus du pipeline n'a pas de verdict du juge à relire
    tirage = random.Random(GRAINE_RELECTURE).sample(jugees, n)
    morceaux = [f"# Relecture humaine : {n} réponses tirées au hasard\n",
                f"Configuration : `{config}` ({donnees['modele']}, effort {donnees['effort']}, seuils "
                f"{donnees['seuils'] or 'aucun'}). Tirage : `random.Random({GRAINE_RELECTURE}).sample(jugees, {n})` "
                f"parmi les {len(jugees)} réponses jugées (sur {len(lignes)} questions, "
                f"{'dev et test' if jeu == 'tous' else 'jeu ' + jeu} ; les refus du pipeline, "
                f"sans texte à juger, sont exclus), dans l'ordre du fichier de résultats "
                f"(`{_dernier(secteur, config, jeu).name}`).\n",
                "Pour chaque réponse : lire la question, la référence, la réponse et les citations, puis cocher "
                "**d'accord** ou **pas d'accord** avec le verdict du juge (et dire pourquoi si pas d'accord).\n"]
    for k, (q, r, j, _) in enumerate(tirage, start=1):
        cits = "\n".join(f"{i}. `{c.passage_id}` : « {c.texte_cite.strip()} »\n   - s'appuie : « "
                         f"{r.appuis[i - 1] if i - 1 < len(r.appuis) else ''} »\n   - fidèle selon le juge : "
                         f"{'oui' if i - 1 < len(j.citations_fideles) and j.citations_fideles[i - 1] else 'non'}"
                         for i, c in enumerate(r.citations, start=1)) or "aucune"
        conflit = {True: "oui", False: "non", None: "sans objet"}[j.conflit_bien_tranche]
        morceaux.append(
            f"\n---\n\n## {k}. {q.id} ({q.type}, jeu {q.jeu})\n\n**Question :** {q.question}\n\n"
            f"**Réponse de référence :** {q.reponse_reference}\n\n"
            f"**Articles attendus :** {', '.join(q.articles_attendus) or 'aucun'} ; doit refuser : "
            f"{'oui' if q.doit_refuser else 'non'}\n\n"
            f"**Réponse de l'assistant**{' (refus du pipeline : ' + (r.raison_refus or '') + ')' if r.refus else ''} :"
            f"\n\n> " + r.texte.replace("\n", "\n> ") + f"\n\n**Citations :**\n\n{cits}\n\n"
            f"**Verdict du juge :** correcte = {'oui' if j.correcte else 'non'} ; conflit bien tranché = {conflit} ; "
            f"refuse de répondre = {'oui' if j.refuse_de_repondre else 'non'} ; ne tranche pas = "
            f"{'oui' if j.ne_tranche_pas else 'non'}\n\n> {j.commentaire}\n\n"
            f"**Michael :** [ ] d'accord   [ ] pas d'accord   — commentaire : \n")
    chemin = secteur.dossier / "relecture_michael.md"
    chemin.write_text("\n".join(morceaux), encoding="utf-8")
    print(f"écrit : {chemin}")
    return chemin


def main() -> None:
    ap = argparse.ArgumentParser()
    commun = argparse.ArgumentParser(add_help=False)
    commun.add_argument("--secteur", choices=secteurs_disponibles(), default=SECTEUR_DEFAUT)
    sous = ap.add_subparsers(dest="action", required=True)
    p = sous.add_parser("passer", parents=[commun])
    p.add_argument("--config", choices=CONFIGS, required=True)
    p.add_argument("--jeu", choices=("dev", "test", "tous"), default="dev")
    p.add_argument("--limite", type=int)
    p.add_argument("--seuil", type=float, default=None,
                   help="seuil de refus avant appel ; par défaut celui de la fiche du secteur (0 = aucun)")
    p.add_argument("--budget", type=float, default=BUDGET_USD)
    p.add_argument("--essai", help="nom ajouté au fichier de résultats (ex. sans_seuil)")
    p.add_argument("--mode", choices=("hybride", "hybride_reclasse"), default=MODE_RECHERCHE,
                   help="hybride : sans reclassement (seuil sur le cosinus, --seuil obligatoire)")
    p.add_argument("--socle", choices=("jamais", "mixte", "toujours"), default=REGLE_SOCLE)
    c = sous.add_parser("calibrer", parents=[commun])
    c.add_argument("--config", choices=CONFIGS, default="opus_low")
    c.add_argument("--essai", help="lire complet_<config>_dev_<essai>_<date>.json")
    r = sous.add_parser("rapport", parents=[commun])
    r.add_argument("--configs", nargs="+", default=["opus_low", "sonnet_low", "haiku"])
    rl = sous.add_parser("relecture", parents=[commun])
    rl.add_argument("--config", choices=CONFIGS, required=True)
    rl.add_argument("--jeu", choices=("tous", "test"), default="tous",
                    help="passage dans lequel tirer les réponses (test : mesure finale de la version 2)")
    args = ap.parse_args()
    secteur = charger_secteur(args.secteur)
    if args.action == "passer":
        passer(secteur, args.config, args.jeu, args.limite, args.seuil, args.budget, args.essai, args.mode, args.socle)
    elif args.action == "calibrer":
        calibrer(secteur, args.config, args.essai)
    elif args.action == "rapport":
        rapport(secteur, args.configs)
    else:
        relecture(secteur, args.config, jeu=args.jeu)


if __name__ == "__main__":
    main()
