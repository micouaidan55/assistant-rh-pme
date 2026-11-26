"""Recherche par mots-clés (BM25) sur les passages.

On indexe le texte du passage avec son libellé d'article et le titre du texte,
pour qu'une question citant « L3142-4 » ou « Art. 6.4 » retrouve le passage. Dans la question seulement
(pas dans l'index), un numéro écrit « L. 3142-4 », « L.3142-4 » ou « article L 3142-4 » est recollé en
« L3142-4 » (idem R. et D.), la forme sous laquelle les articles sont indexés.

Sécurité : l'index est sauvegardé avec pickle. On ne charge que des fichiers
produits par ce projet (script de construction de l'index), jamais un fichier
d'origine inconnue.
"""

import pickle
import re
import unicodedata
from pathlib import Path

from rank_bm25 import BM25Okapi

from assistant_rh.modeles import Passage

MOTS_VIDES = frozenset(
    "le la les un une des du de et en au aux a ou ni ne pas que qui quoi dans par pour sur "
    "avec sans est sont etre ce cet cette ces se sa son ses leur leurs il elle ils elles "
    "on y ont avoir fait plus mais donc or car si comme dit quel quelle quels quelles".split()
)

_ELISION = re.compile(r"\b(?:qu|jusqu|lorsqu|puisqu|[ldjmnstc])'(?=[a-z0-9])")
# article (l3142-4, r3121-1, d1226-2), numéro de convention (6.4, 3.15), mot simple
_JETON = re.compile(r"[a-z]\d+(?:-\d+)*|\d+(?:[.\-]\d+)+|[a-z0-9]+")


# « L. 3142-4 », « L.3142-4 », « L 3142-4 » (R. et D. aussi) : lettre seule, point et/ou espaces, numéro à tiret.
_ARTICLE_ESPACE = re.compile(r"\b([LRDlrd])(?:\s*\.\s*|\s+)(\d{3,4}(?:-\d+)+)\b")


def normaliser_question(question: str) -> str:
    """Recolle les numéros d'article écrits avec un point ou une espace (« L. 3142-4 » → « L3142-4 »)."""
    return _ARTICLE_ESPACE.sub(r"\1\2", question)


def tokeniser(texte: str) -> list[str]:
    t = unicodedata.normalize("NFKD", texte.lower().replace("’", "'"))
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = _ELISION.sub("", t)
    return [m for m in _JETON.findall(t) if m not in MOTS_VIDES]


class IndexMotsCles:
    def __init__(self, ids: list[str], corpus: list[list[str]]):
        self.ids = ids
        self.corpus = corpus
        self._bm25 = BM25Okapi(corpus) if corpus else None

    @classmethod
    def construire(cls, passages: list[Passage]) -> "IndexMotsCles":
        corpus = [tokeniser(f"{p.titre_texte} {p.article} {p.texte}") for p in passages]
        return cls([p.id for p in passages], corpus)

    def chercher(self, question: str, k: int) -> list[tuple[str, float]]:
        mots = tokeniser(normaliser_question(question))
        if not mots or self._bm25 is None:
            return []
        notes = self._bm25.get_scores(mots)
        classes = sorted(zip(self.ids, notes), key=lambda x: -x[1])
        return [(i, float(n)) for i, n in classes[:k] if n > 0]

    def sauver(self, chemin: Path) -> None:
        chemin = Path(chemin)
        chemin.parent.mkdir(parents=True, exist_ok=True)
        with chemin.open("wb") as f:
            pickle.dump({"ids": self.ids, "corpus": self.corpus}, f)

    @classmethod
    def charger(cls, chemin: Path) -> "IndexMotsCles":
        with Path(chemin).open("rb") as f:
            donnees = pickle.load(f)  # fichier produit par ce projet uniquement
        return cls(donnees["ids"], donnees["corpus"])
