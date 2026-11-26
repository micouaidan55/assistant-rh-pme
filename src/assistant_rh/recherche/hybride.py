"""Recherche des passages : mots-clés, sens, hybride (RRF) et hybride + reclassement.

Après les passages retenus, le socle de hiérarchie des normes (`SOCLE_HIERARCHIE`) peut être ajouté
(note_type « socle », sans note de pertinence) selon `REGLE_SOCLE`.
"""

from typing import Literal

from pydantic import BaseModel

from assistant_rh.config import (NB_CANDIDATS, NB_CANDIDATS_MOTSCLES, NB_CANDIDATS_RECLASSEMENT, NB_PASSAGES, REGLE_SOCLE, RRF_K,
                                 SOCLE_HIERARCHIE, SOURCE_CANDIDATS)
from assistant_rh.modeles import Passage
from assistant_rh.recherche.fusion import fusion_rrf
from assistant_rh.recherche.motscles import IndexMotsCles
from assistant_rh.recherche.reclassement import Reclasseur
from assistant_rh.recherche.vecteurs import IndexVecteurs, Vectoriseur, texte_a_vectoriser

Mode = Literal["motscles", "sens", "hybride", "hybride_reclasse"]
SourceCandidats = Literal["hybride", "sens", "union"]
RegleSocle = Literal["jamais", "mixte", "toujours"]


class PassageNote(BaseModel):
    passage: Passage
    note: float
    note_type: Literal["bm25", "cosinus", "rrf", "reclasseur", "socle"]


class Recherche:
    def __init__(self, passages: list[Passage], index_mc: IndexMotsCles, index_vec: IndexVecteurs,
                 vectoriseur: Vectoriseur, reclasseur: Reclasseur | None, *,
                 nb_candidats_reclasseur: int = NB_CANDIDATS_RECLASSEMENT,
                 nb_candidats_motscles: int = NB_CANDIDATS_MOTSCLES,
                 source_candidats: SourceCandidats = SOURCE_CANDIDATS,
                 socle: RegleSocle = REGLE_SOCLE, socle_ids: list[str] = SOCLE_HIERARCHIE):
        self._passages = {p.id: p for p in passages}
        self._index_mc = index_mc
        self._index_vec = index_vec
        self._vectoriseur = vectoriseur
        self._reclasseur = reclasseur
        self._nb_candidats_reclasseur = nb_candidats_reclasseur
        self._nb_candidats_motscles = nb_candidats_motscles
        self._source_candidats = source_candidats
        self._socle = socle
        self._socle_ids = [i for i in socle_ids if i in self._passages]

    def rechercher(self, question: str, mode: Mode, k: int = NB_PASSAGES) -> list[PassageNote]:
        """Les `k` meilleurs passages, puis le socle de hiérarchie éventuel."""
        return self._ajouter_socle(self._retenus(question, mode, k))

    def _ajouter_socle(self, retenus: list[PassageNote]) -> list[PassageNote]:
        if self._socle == "jamais" or not retenus:
            return retenus
        if self._socle == "mixte" and len({pn.passage.niveau for pn in retenus}) < 2:
            return retenus
        deja = {pn.passage.id for pn in retenus}
        return retenus + [PassageNote(passage=self._passages[i], note=0.0, note_type="socle")
                          for i in self._socle_ids if i not in deja]

    def _noter(self, resultats: list[tuple[str, float]], note_type: Literal["bm25", "cosinus"],
               k: int) -> list[PassageNote]:
        sortie = [PassageNote(passage=self._passages[i], note=n, note_type=note_type)
                  for i, n in resultats if i in self._passages]
        return sortie[:k]

    def _retenus(self, question: str, mode: Mode, k: int) -> list[PassageNote]:
        if mode == "hybride_reclasse" and self._reclasseur is None:
            raise ValueError("Le mode hybride_reclasse demande un reclasseur : aucun n'a été fourni.")
        if mode == "motscles":
            return self._noter(self._index_mc.chercher(question, k), "bm25", k)
        if mode == "sens":
            return self._noter(self._index_vec.chercher(question, k, self._vectoriseur), "cosinus", k)
        if mode not in ("hybride", "hybride_reclasse"):
            raise ValueError(f"Mode de recherche inconnu : {mode!r}")

        # Un seul passage de la question dans le vectoriseur : on garde tous les cosinus,
        # pour donner une note cosinus même aux passages venus seulement de BM25.
        cosinus = dict(self._index_vec.chercher(question, len(self._index_vec.ids), self._vectoriseur))
        par_sens = [i for i, _ in sorted(cosinus.items(), key=lambda x: -x[1]) if i in self._passages]

        if mode == "hybride_reclasse" and self._source_candidats in ("sens", "union"):
            ids = par_sens[: self._nb_candidats_reclasseur]
            if self._source_candidats == "union":
                # Les meilleurs de BM25 en plus (numéro d'article, mot exact), sans doublon.
                vus = set(ids)
                ids += [i for i, _ in self._index_mc.chercher(question, self._nb_candidats_motscles)
                        if i in self._passages and i not in vus]
        else:
            # Hybride seul : NB_CANDIDATS par source. Avant reclassement : moitié des candidats par source,
            # la fusion en donne au plus `nb_candidats_reclasseur` sans doublon.
            n = NB_CANDIDATS if mode == "hybride" else -(-self._nb_candidats_reclasseur // 2)
            mc = self._index_mc.chercher(question, n)
            vec = [(i, cosinus[i]) for i in par_sens[:n]]
            fusion = [(i, s) for i, s in fusion_rrf([mc, vec], RRF_K) if i in self._passages]
            if mode == "hybride":
                return [PassageNote(passage=self._passages[i], note=cosinus.get(i, 0.0), note_type="cosinus")
                        for i, _ in fusion[:k]]
            ids = [i for i, _ in fusion][: self._nb_candidats_reclasseur]  # déjà sans doublon

        textes = [texte_a_vectoriser(self._passages[i]) for i in ids]
        classes = self._reclasseur.reclasser(question, textes, k)
        return [PassageNote(passage=self._passages[ids[j]], note=n, note_type="reclasseur")
                for j, n in classes[:k]]
