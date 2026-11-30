"""Met à jour le corpus et refait les mesures : textes, index, puis les deux évaluations.

Usage : uv run python scripts/mettre_a_jour.py [--secteur cabinet_dentaire] [--a-sec]
Étapes : télécharger les textes (Légifrance, DILA) et refaire `secteurs/<nom>/passages.jsonl` ; recalculer l'index (BM25 et
vecteurs, demande VOYAGE_API_KEY) ; relancer la recherche sur le jeu dev ; relancer la réponse complète sur les
questions du secteur (`--jeu tous`, dev et test, le fichier que lit l'application) avec le modèle et l'effort retenus dans `config.py`
et le seuil de la fiche du secteur (appels Claude payants, plafonnés par le budget d'`evals/run_complet.py`).
`--a-sec` affiche les commandes dans l'ordre, sans rien télécharger ni appeler.
"""

import argparse
import shlex
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))  # pour importer `evals`

from assistant_rh.config import EFFORT_RETENU, MODELE_RETENU, SECTEUR_DEFAUT  # noqa: E402
from assistant_rh.secteur import Secteur, charger_secteur, secteurs_disponibles  # noqa: E402
from evals.run_complet import CONFIGS, NOTE_TYPE  # noqa: E402


def config_retenue() -> str:
    """Nom de configuration de `run_complet` qui correspond au modèle et à l'effort retenus dans `config.py`."""
    for nom, (modele, effort) in CONFIGS.items():
        if (modele, effort) == (MODELE_RETENU, EFFORT_RETENU):
            return nom
    sys.exit(f"Arrêt : aucune configuration de evals/run_complet.py (CONFIGS) ne correspond à "
             f"{MODELE_RETENU} / effort {EFFORT_RETENU} : l'ajouter avant de relancer.")


def seuil_retenu(secteur: Secteur) -> str:
    return str(secteur.seuils.get(NOTE_TYPE, 0))  # 0 : pas de refus avant appel


def commandes(secteur: Secteur) -> list[list[str]]:
    py, s = sys.executable, ["--secteur", secteur.nom]
    return [
        [py, "scripts/construire_corpus.py", *s],
        [py, "scripts/construire_index.py", *s],
        [py, "evals/run_recherche.py", "--jeu", "dev", *s],
        [py, "evals/run_complet.py", "passer", "--config", config_retenue(), "--jeu", "tous",
         "--seuil", seuil_retenu(secteur), *s],
    ]


def _afficher(cmd: list[str]) -> str:
    return " ".join(shlex.quote(x) for x in ["python", *cmd[1:]])


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--secteur", choices=secteurs_disponibles(), default=SECTEUR_DEFAUT)
    ap.add_argument("--a-sec", action="store_true", help="afficher les commandes sans rien lancer")
    args = ap.parse_args(argv)
    for n, cmd in enumerate(commandes(charger_secteur(args.secteur)), 1):
        print(f"{n}. {_afficher(cmd)}")
        if args.a_sec:
            continue
        code = subprocess.run(cmd, check=False, cwd=RACINE).returncode
        if code:
            print(f"Arrêt : l'étape {n} a échoué (code {code}).")
            return code
    return 0


if __name__ == "__main__":
    sys.exit(main())
