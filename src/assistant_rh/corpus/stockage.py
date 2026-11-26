"""Lecture et écriture des passages au format JSONL (un passage par ligne)."""

from pathlib import Path

from assistant_rh.modeles import Passage


def ecrire_passages(passages: list[Passage], chemin: Path) -> None:
    chemin = Path(chemin)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with chemin.open("w", encoding="utf-8") as f:
        for p in passages:
            f.write(p.model_dump_json() + "\n")


def lire_passages(chemin: Path) -> list[Passage]:
    with Path(chemin).open(encoding="utf-8") as f:
        return [Passage.model_validate_json(ligne) for ligne in f if ligne.strip()]
