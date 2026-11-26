"""Recherche des passages : mots-clés, sens, hybride (RRF) et hybride + reclassement."""

from typing import Literal

from pydantic import BaseModel

from assistant_rh.config import NB_CANDIDATS, NB_PASSAGES, RRF_K
from assistant_rh.modeles import Passage
from assistant_rh.recherche.fusion import fusion_rrf
from assistant_rh.recherche.motscles import IndexMotsCles
from assistant_rh.recherche.reclassement import Reclasseur
from assistant_rh.recherche.vecteurs import IndexVecteurs, Vectoriseur, texte_a_vectoriser

Mode = Literal["motscles", "sens", "hybride", "hybride_reclasse"]


class PassageNote(BaseModel):
    passage: Passage
    note: float
    note_type: Literal["bm25", "cosinus", "rrf", "reclasseur"]


class Recherche:
    def __init__(self, passages: list[Passage], index_mc: IndexMotsCles, index_vec: IndexVecteurs,
                 vectoriseur: Vectoriseur, reclasseur: Reclasseur | None):
        self._passages = {p.id: p for p in passages}
        self._index_mc = index_mc
        self._index_vec = index_vec
        self._vectoriseur = vectoriseur
        self._reclasseur = reclasseur

    def _noter(self, resultats: list[tuple[str, float]], note_type: Literal["bm25", "cosinus"],
               k: int) -> list[PassageNote]:
        sortie = [PassageNote(passage=self._passages[i], note=n, note_type=note_type)
                  for i, n in resultats if i in self._passages]
        return sortie[:k]

    def rechercher(self, question: str, mode: Mode, k: int = NB_PASSAGES) -> list[PassageNote]:
        if mode == "hybride_reclasse" and self._reclasseur is None:
            raise ValueError("Le mode hybride_reclasse demande un reclasseur : aucun n'a été fourni.")
        if mode == "motscles":
            return self._noter(self._index_mc.chercher(question, k), "bm25", k)
        if mode == "sens":
            return self._noter(self._index_vec.chercher(question, k, self._vectoriseur), "cosinus", k)
        if mode not in ("hybride", "hybride_reclasse"):
            raise ValueError(f"Mode de recherche inconnu : {mode!r}")

        mc = self._index_mc.chercher(question, NB_CANDIDATS)
        # Un seul passage de la question dans le vectoriseur : on garde tous les cosinus,
        # pour donner une note cosinus même aux passages venus seulement de BM25.
        cosinus = dict(self._index_vec.chercher(question, len(self._index_vec.ids), self._vectoriseur))
        vec = sorted(cosinus.items(), key=lambda x: -x[1])[:NB_CANDIDATS]
        fusion = [(i, n) for i, n in fusion_rrf([mc, vec], RRF_K) if i in self._passages]

        if mode == "hybride":
            return [PassageNote(passage=self._passages[i], note=cosinus.get(i, 0.0), note_type="cosinus")
                    for i, _ in fusion[:k]]

        ids = [i for i, _ in fusion][: 2 * NB_CANDIDATS]  # déjà sans doublon (fusion par identifiant)
        textes = [texte_a_vectoriser(self._passages[i]) for i in ids]
        classes = self._reclasseur.reclasser(question, textes, k)
        return [PassageNote(passage=self._passages[ids[j]], note=n, note_type="reclasseur")
                for j, n in classes[:k]]
