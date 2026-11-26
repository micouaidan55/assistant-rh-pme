from datetime import date

import numpy as np
import pytest

from assistant_rh.modeles import Passage
from assistant_rh.recherche import reclassement as mod
from assistant_rh.recherche.hybride import Recherche
from assistant_rh.recherche.motscles import IndexMotsCles
from assistant_rh.recherche.reclassement import ReclasseurVoyage
from assistant_rh.recherche.vecteurs import IndexVecteurs
from tests.faux import FauxVectoriseur
from tests.test_motscles import PASSAGES_TEST


class FauxReclasseur:
    """Note chaque texte par le nombre d'occurrences de « mariage » ; enregistre ce qu'il reçoit."""

    def __init__(self):
        self.nb_textes_recus = 0
        self.top_k_recu = None

    def reclasser(self, question, textes, top_k):
        self.nb_textes_recus = len(textes)
        self.top_k_recu = top_k
        notes = sorted(enumerate(textes), key=lambda x: -x[1].count("mariage"))
        return [(i, 1 / (1 + r)) for r, (i, _) in enumerate(notes[:top_k])]


def _recherche(passages, reclasseur):
    fv = FauxVectoriseur()
    return Recherche(passages, IndexMotsCles.construire(passages), IndexVecteurs.construire(passages, fv),
                     fv, reclasseur)


FAUX_RECLASSEUR = FauxReclasseur()
RECHERCHE = _recherche(PASSAGES_TEST, FAUX_RECLASSEUR)


def _gros_corpus(n=100):
    return [Passage(id=f"CT:L{i}", texte=f"mariage congé règle numéro {i} travail", article=f"L{i}",
                    titre_texte="Code du travail", niveau="loi", date_version=date(2026, 11, 20),
                    url=None, invente=False) for i in range(n)]


def test_mode_hybride_reclasse_renvoie_8_notes_du_reclasseur():
    r = _recherche(_gros_corpus(), FauxReclasseur()).rechercher("mariage", "hybride_reclasse")
    assert len(r) == 8 and all(p.note_type == "reclasseur" for p in r)


def test_chaque_mode_prend_30_candidats_par_recherche():
    faux = FauxReclasseur()
    _recherche(_gros_corpus(), faux).rechercher("mariage congé règle", "hybride_reclasse")
    assert 30 <= faux.nb_textes_recus <= 60
    assert faux.top_k_recu == 8


def test_candidats_sans_doublon_et_texte_complet():
    class Espion(FauxReclasseur):
        def reclasser(self, question, textes, top_k):
            self.textes = textes
            return super().reclasser(question, textes, top_k)

    e = Espion()
    _recherche(PASSAGES_TEST, e).rechercher("mariage", "hybride_reclasse")
    assert len(e.textes) == len(set(e.textes)) <= 4
    assert any(t.startswith("Code du travail L3142-4 Le salarié") for t in e.textes)


def test_mode_sans_reclasseur_note_cosinus_pour_le_seuil():
    r = RECHERCHE.rechercher("mariage", "sens")
    assert r[0].note_type == "cosinus"


def test_motscles_note_bm25():
    r = RECHERCHE.rechercher("mariage", "motscles")
    assert r[0].passage.id == "CT:L3142-4" and r[0].note_type == "bm25" and r[0].note > 0


def test_hybride_note_cosinus_meme_pour_un_passage_venu_de_bm25_seul():
    # « L3121-1 » ne sort que de BM25 (numéro d'article), mais reçoit quand même un cosinus.
    r = RECHERCHE.rechercher("L3121-1", "hybride")
    assert all(p.note_type == "cosinus" for p in r)
    p = next(x for x in r if x.passage.id == "CT:L3121-1")
    fv = FauxVectoriseur()
    attendu = dict(IndexVecteurs.construire(PASSAGES_TEST, fv).chercher("L3121-1", 4, fv))["CT:L3121-1"]
    assert p.note == pytest.approx(attendu)


def test_hybride_ordonne_par_rrf():
    r = RECHERCHE.rechercher("mariage", "hybride")
    assert r[0].passage.id == "CT:L3142-4"


def test_k_limite_les_resultats():
    assert len(RECHERCHE.rechercher("mariage", "hybride", k=2)) == 2


def test_hybride_reclasse_sans_reclasseur_leve_une_erreur_claire():
    with pytest.raises(ValueError, match="reclasseur"):
        _recherche(PASSAGES_TEST, None).rechercher("mariage", "hybride_reclasse")


def test_modes_sans_reclasseur_fonctionnent():
    r = _recherche(PASSAGES_TEST, None)
    for mode in ("motscles", "sens", "hybride"):
        assert r.rechercher("mariage", mode)


def test_reclasseur_voyage_sans_cle(monkeypatch):
    monkeypatch.delenv("VOYAGE_API_KEY", raising=False)
    monkeypatch.setattr(mod, "load_dotenv", lambda *a, **k: None)
    with pytest.raises(RuntimeError, match="VOYAGE_API_KEY"):
        ReclasseurVoyage()


def test_reclasseur_voyage_appelle_rerank_et_convertit(monkeypatch):
    appels = []

    class FauxClient:
        def __init__(self, api_key):
            pass

        def rerank(self, query, documents, model, top_k=None, truncation=True):
            appels.append((query, list(documents), model, top_k))
            res = [type("X", (), {"index": 1, "relevance_score": np.float32(0.9)})(),
                   type("X", (), {"index": 0, "relevance_score": 0.4})()]
            return type("R", (), {"results": res})()

    monkeypatch.setenv("VOYAGE_API_KEY", "cle-test")
    monkeypatch.setattr(mod.voyageai, "Client", FauxClient)
    r = ReclasseurVoyage().reclasser("q", ["a", "b"], 2)
    assert appels == [("q", ["a", "b"], "rerank-2.5", 2)]
    assert r[0][0] == 1 and r[0][1] == pytest.approx(0.9) and type(r[0][1]) is float
    assert ReclasseurVoyage().reclasser("q", [], 2) == []
