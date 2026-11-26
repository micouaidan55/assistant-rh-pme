"""Coût d'un appel à Claude en dollars."""

from assistant_rh.config import FACTEUR_ECRITURE_CACHE, PRIX


def cout_usd(usage, modele: str) -> float:
    """Entrée, sortie, lecture en cache et écriture en cache (entrée × 1,25), tarifs par million de jetons."""
    if modele not in PRIX:
        raise ValueError(f"Pas de tarif pour le modèle {modele!r} dans config.PRIX.")
    prix = PRIX[modele]

    def n(champ):
        return getattr(usage, champ, None) or 0

    return (n("input_tokens") * prix["input"]
            + n("output_tokens") * prix["output"]
            + n("cache_read_input_tokens") * prix["cache_read"]
            + n("cache_creation_input_tokens") * prix["input"] * FACTEUR_ECRITURE_CACHE) / 1_000_000
