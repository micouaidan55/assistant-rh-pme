"""Reclassement des candidats par un modèle dédié (Voyage rerank)."""

import os
from typing import Protocol

import voyageai
from dotenv import load_dotenv

from assistant_rh.config import MODELE_RERANK


class Reclasseur(Protocol):
    def reclasser(self, question: str, textes: list[str], top_k: int) -> list[tuple[int, float]]:
        """(indice dans `textes`, note entre 0 et 1), du plus pertinent au moins pertinent."""
        ...


class ReclasseurVoyage:
    def __init__(self, modele: str = MODELE_RERANK):
        load_dotenv()
        cle = os.environ.get("VOYAGE_API_KEY")
        if not cle:
            raise RuntimeError("VOYAGE_API_KEY absente : la mettre dans .env ou dans l'environnement.")
        self._client = voyageai.Client(api_key=cle)
        self._modele = modele
        self.jetons = 0  # jetons facturés depuis la création (suivi du coût)

    def reclasser(self, question: str, textes: list[str], top_k: int) -> list[tuple[int, float]]:
        if not textes:
            return []
        r = self._client.rerank(question, textes, model=self._modele, top_k=top_k)
        self.jetons += getattr(r, "total_tokens", 0) or 0
        return [(x.index, float(x.relevance_score)) for x in r.results]
