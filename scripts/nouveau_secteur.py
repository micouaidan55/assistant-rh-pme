"""Crée un secteur à partir du modèle `secteurs/_modele/`.

Usage : uv run python scripts/nouveau_secteur.py <nom>      (nom : minuscules, chiffres et « _ »)
Puis : remplir `secteurs/<nom>/` (fiche, consigne, juge, documents), construire le corpus et l'index, générer un
brouillon de questions (scripts/brouillon_questions.py), le relire et le valider à la main.
"""

import re
import shutil
import sys
from pathlib import Path

from assistant_rh.config import SECTEURS_DIR

MODELE = "_modele"
NOM_VALIDE = re.compile(r"[a-z0-9_]+")


def nouveau_secteur(nom: str, racine: Path = SECTEURS_DIR) -> Path:
    """Copie `secteurs/_modele/` vers `racine/<nom>/` et rend le nouveau dossier. ValueError si le nom est hors
    `[a-z0-9_]+`, commence par « _ » ou existe déjà."""
    if not NOM_VALIDE.fullmatch(nom) or nom.startswith("_"):
        raise ValueError(f"nom de secteur invalide : {nom!r} (minuscules, chiffres et « _ », sans « _ » au début)")
    modele, cible = SECTEURS_DIR / MODELE, Path(racine) / nom  # le modèle est toujours celui du dépôt
    if cible.exists():
        raise ValueError(f"Le secteur {nom} existe déjà : {cible}")
    if not modele.is_dir():
        raise FileNotFoundError(f"Modèle de secteur absent : {modele}")
    shutil.copytree(modele, cible)
    return cible


def main(argv: list[str] | None = None) -> int:
    args = (sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print(__doc__)
        return 2
    try:
        cible = nouveau_secteur(args[0])
    except ValueError as e:
        print(f"Arrêt : {e}")
        return 1
    print(f"Secteur créé : {cible}\nÀ remplir : secteur.yaml, consigne.md, juge.md, documents/, questions.yaml")
    return 0


if __name__ == "__main__":
    sys.exit(main())
