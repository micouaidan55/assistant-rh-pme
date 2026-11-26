import numpy as np

from evals.cache import ReclasseurEnCache, VectoriseurEnCache
from tests.faux import FauxReclasseur, FauxVectoriseur


def test_reclasseur_en_cache_ne_note_chaque_couple_qu_une_fois(tmp_path):
    faux = FauxReclasseur()
    c = ReclasseurEnCache(faux, tmp_path / "r.json")
    r1 = c.reclasser("q", ["mariage mariage", "rien", "mariage"], 2)
    assert faux.nb_textes_recus == 3 and [i for i, _ in r1] == [0, 2]
    faux.nb_textes_recus = 0
    r2 = c.reclasser("q", ["rien", "mariage", "autre mariage mariage mariage"], 3)
    assert faux.nb_textes_recus == 1  # seul le texte nouveau est envoyé
    assert [i for i, _ in r2] == [2, 1, 0]
    c.sauver()
    faux2 = FauxReclasseur()
    ReclasseurEnCache(faux2, tmp_path / "r.json").reclasser("q", ["rien"], 1)
    assert faux2.nb_textes_recus == 0  # relu depuis le fichier


def test_vectoriseur_en_cache_pour_les_questions(tmp_path):
    fv = FauxVectoriseur()
    c = VectoriseurEnCache(fv, tmp_path / "v.json")
    a = c.vectoriser(["congé mariage"], "query")
    b = c.vectoriser(["congé mariage"], "query")
    assert fv.nb_appels == 1 and np.allclose(a, b)
    c.vectoriser(["x"], "document")
    c.vectoriser(["x"], "document")
    assert fv.nb_appels == 3  # documents jamais mis en cache
