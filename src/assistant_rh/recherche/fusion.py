"""Fusion de plusieurs classements par Reciprocal Rank Fusion (RRF)."""

from assistant_rh.config import RRF_K


def fusion_rrf(listes: list[list[tuple[str, float]]], k: int = RRF_K) -> list[tuple[str, float]]:
    """Chaque liste est triée du meilleur au moins bon ; la note d'origine est ignorée.

    Le passage au rang r (à partir de 1) apporte 1 / (k + r). Égalité : ordre de première apparition.
    """
    notes: dict[str, float] = {}
    for liste in listes:
        for rang, (id_, _) in enumerate(liste, start=1):
            notes[id_] = notes.get(id_, 0.0) + 1.0 / (k + rang)
    return sorted(notes.items(), key=lambda x: -x[1])
