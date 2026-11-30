"""Recherche par le sens : vecteurs (embeddings) Voyage et similarité cosinus."""

import json
import os
from pathlib import Path
from typing import Literal, Protocol

import numpy as np
import voyageai
from dotenv import load_dotenv

from assistant_rh.config import MODELE_EMBEDDING
from assistant_rh.modeles import Passage

TAILLE_LOT = 128


class Vectoriseur(Protocol):
    def vectoriser(self, textes: list[str], type_entree: Literal["document", "query"]) -> np.ndarray:
        """Vecteurs normalisés (norme 1), un par texte."""
        ...


def _normaliser(m: np.ndarray) -> np.ndarray:
    normes = np.linalg.norm(m, axis=1, keepdims=True)
    return m / np.where(normes == 0, 1, normes)


class VectoriseurVoyage:
    def __init__(self, modele: str = MODELE_EMBEDDING):
        load_dotenv()
        cle = os.environ.get("VOYAGE_API_KEY")
        if not cle:
            raise RuntimeError("VOYAGE_API_KEY absente : la mettre dans .env ou dans l'environnement.")
        self._client = voyageai.Client(api_key=cle)
        self._modele = modele

    def vectoriser(self, textes: list[str], type_entree: Literal["document", "query"]) -> np.ndarray:
        if not textes:
            return np.zeros((0, 0))
        blocs: list[list[float]] = []
        for i in range(0, len(textes), TAILLE_LOT):
            r = self._client.embed(textes[i : i + TAILLE_LOT], model=self._modele, input_type=type_entree)
            blocs.extend(r.embeddings)
        return _normaliser(np.array(blocs, dtype=np.float32))


def texte_a_vectoriser(p: Passage, contexte: str = "") -> str:
    """Titre du texte + article + texte (le texte de l'index mots-clés), avec le contexte éventuel du passage
    (intitulés des parties qui le contiennent) entre parenthèses après le titre du texte."""
    if contexte:
        return f"{p.titre_texte} ({contexte}) {p.article} {p.texte}"
    return f"{p.titre_texte} {p.article} {p.texte}"


class IndexVecteurs:
    def __init__(self, ids: list[str], vecteurs: np.ndarray):
        self.ids = ids
        self.vecteurs = vecteurs

    @classmethod
    def construire(cls, passages: list[Passage], vectoriseur: Vectoriseur,
                   contextes: dict[str, str] | None = None) -> "IndexVecteurs":
        """`contextes` : passage -> contexte ajouté à son texte (voir `texte_a_vectoriser`)."""
        contextes = contextes or {}
        v = vectoriseur.vectoriser([texte_a_vectoriser(p, contextes.get(p.id, "")) for p in passages], "document")
        return cls([p.id for p in passages], v)

    def chercher(self, question: str, k: int, vectoriseur: Vectoriseur) -> list[tuple[str, float]]:
        if not self.ids:
            return []
        q = vectoriseur.vectoriser([question], "query")[0]
        notes = self.vecteurs @ q  # vecteurs normalisés : produit scalaire = cosinus
        ordre = np.argsort(-notes, kind="stable")[:k]
        return [(self.ids[i], float(notes[i])) for i in ordre]

    def sauver(self, dossier: Path) -> None:
        dossier = Path(dossier)
        dossier.mkdir(parents=True, exist_ok=True)
        np.save(dossier / "vecteurs.npy", self.vecteurs)
        (dossier / "ids.json").write_text(json.dumps(self.ids, ensure_ascii=False), encoding="utf-8")

    @classmethod
    def charger(cls, dossier: Path) -> "IndexVecteurs":
        dossier = Path(dossier)
        ids = json.loads((dossier / "ids.json").read_text(encoding="utf-8"))
        return cls(ids, np.load(dossier / "vecteurs.npy", allow_pickle=False))
