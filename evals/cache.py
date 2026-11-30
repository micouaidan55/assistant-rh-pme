"""Caches de l'évaluation : chaque couple (question, passage) n'est noté qu'une fois par le reclasseur,
chaque question n'est vectorisée qu'une fois. Sert à comparer plusieurs réglages sans repayer Voyage.

La note du reclasseur d'un couple ne dépend pas des autres candidats (modèle croisé question-passage),
d'où le cache par couple. Les fichiers restent hors du dépôt (dossier `evals/.cache/`).
"""

import hashlib
import json
from pathlib import Path

import numpy as np


def _cle(*parties: str) -> str:
    return hashlib.sha256("\x00".join(parties).encode()).hexdigest()


def _lire(chemin: Path) -> dict:
    return json.loads(chemin.read_text(encoding="utf-8")) if chemin.exists() else {}


def _ecrire(chemin: Path, donnees: dict) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(json.dumps(donnees), encoding="utf-8")


class ReclasseurEnCache:
    def __init__(self, reclasseur, chemin: Path):
        self._reclasseur = reclasseur
        self._chemin = Path(chemin)
        self._notes: dict[str, float] = _lire(self._chemin)

    def reclasser(self, question: str, textes: list[str], top_k: int) -> list[tuple[int, float]]:
        cles = [_cle(question, t) for t in textes]
        nouveaux = sorted({j for j, c in enumerate(cles) if c not in self._notes})
        if nouveaux:
            notes = self._reclasseur.reclasser(question, [textes[j] for j in nouveaux], len(nouveaux))
            for j, n in notes:
                self._notes[cles[nouveaux[j]]] = n
        classes = sorted(((j, self._notes[c]) for j, c in enumerate(cles)), key=lambda x: -x[1])
        return classes[:top_k]

    def sauver(self) -> None:
        _ecrire(self._chemin, self._notes)


class VectoriseurEnCache:
    def __init__(self, vectoriseur, chemin: Path):
        self._vectoriseur = vectoriseur
        self._chemin = Path(chemin)
        self._vecteurs: dict[str, list[float]] = _lire(self._chemin)

    def vectoriser(self, textes: list[str], type_entree):
        if type_entree != "query":
            return self._vectoriseur.vectoriser(textes, type_entree)
        manquants = [t for t in textes if _cle(t) not in self._vecteurs]
        if manquants:
            for t, v in zip(manquants, self._vectoriseur.vectoriser(manquants, "query")):
                self._vecteurs[_cle(t)] = [float(x) for x in v]
        return np.array([self._vecteurs[_cle(t)] for t in textes], dtype=np.float32)

    def sauver(self) -> None:
        _ecrire(self._chemin, self._vecteurs)


class ReformulateurEnCache:
    """Chaque question n'est reformulée (et payée) qu'une fois, pour un modèle et une consigne donnés."""

    def __init__(self, reformulateur, chemin: Path, *empreinte: str):
        self._reformulateur = reformulateur
        self._chemin = Path(chemin)
        self._empreinte = empreinte
        self._textes: dict[str, str] = _lire(self._chemin)

    def reformuler(self, question: str) -> str:
        cle = _cle(*self._empreinte, question)
        if cle not in self._textes:
            self._textes[cle] = self._reformulateur.reformuler(question)
        return self._textes[cle]

    def sauver(self) -> None:
        _ecrire(self._chemin, self._textes)
