"""Met à jour le corpus et refait les mesures : textes, index, puis les deux évaluations.

Usage : uv run python scripts/mettre_a_jour.py [--a-sec]
Étapes : télécharger les textes (Légifrance, DILA) et refaire data/passages.jsonl ; recalculer l'index (BM25 et
vecteurs, demande VOYAGE_API_KEY) ; relancer la recherche sur le jeu dev ; relancer la réponse complète sur le jeu
test avec la configuration retenue (appels Claude payants, plafonnés par le budget d'`evals/run_complet.py`).
`--a-sec` affiche les commandes dans l'ordre, sans rien télécharger ni appeler.
"""

import argparse
import shlex
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
CONFIG_RETENUE = "sonnet_low"  # voir evals/RESULTATS.md
SEUIL_RETENU = "0.5636"  # seuil de refus calibré sur le jeu dev


def commandes() -> list[list[str]]:
    py = sys.executable
    return [
        [py, "scripts/construire_corpus.py"],
        [py, "scripts/construire_index.py"],
        [py, "evals/run_recherche.py", "--jeu", "dev"],
        [py, "evals/run_complet.py", "passer", "--config", CONFIG_RETENUE, "--jeu", "test", "--seuil", SEUIL_RETENU],
    ]


def _afficher(cmd: list[str]) -> str:
    return " ".join(shlex.quote(x) for x in ["python", *cmd[1:]])


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--a-sec", action="store_true", help="afficher les commandes sans rien lancer")
    args = ap.parse_args(argv)
    for n, cmd in enumerate(commandes(), 1):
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
