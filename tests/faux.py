"""Doubles de test partagés."""

import hashlib

import numpy as np

from assistant_rh.recherche.motscles import tokeniser

DIM = 64


class FauxVectoriseur:
    """Vecteurs déterministes : sac de mots haché, normalisé."""

    def __init__(self):
        self.types_recus = []

    def vectoriser(self, textes, type_entree):
        self.types_recus.append(type_entree)
        sortie = np.zeros((len(textes), DIM))
        for i, t in enumerate(textes):
            for mot in tokeniser(t):
                h = int(hashlib.md5(mot.encode()).hexdigest(), 16)
                sortie[i, h % DIM] += 1
        normes = np.linalg.norm(sortie, axis=1, keepdims=True)
        return sortie / np.where(normes == 0, 1, normes)
