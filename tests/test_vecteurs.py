import numpy as np
import pytest

from assistant_rh.recherche import vecteurs as mod
from assistant_rh.recherche.vecteurs import IndexVecteurs, VectoriseurVoyage
from tests.faux import FauxVectoriseur
from tests.test_motscles import PASSAGES_TEST


def test_document_et_question_envoyes_avec_le_bon_type():
    fv = FauxVectoriseur()
    IndexVecteurs.construire(PASSAGES_TEST, fv).chercher("mariage", 3, fv)
    assert fv.types_recus == ["document", "query"]


def test_resultats_tries_par_similarite_decroissante():
    fv = FauxVectoriseur()
    r = IndexVecteurs.construire(PASSAGES_TEST, fv).chercher("mariage", 4, fv)
    notes = [s for _, s in r]
    assert notes == sorted(notes, reverse=True)
    assert r[0][0] == "CT:L3142-4"


def test_k_limite_le_nombre_de_resultats():
    fv = FauxVectoriseur()
    assert len(IndexVecteurs.construire(PASSAGES_TEST, fv).chercher("mariage", 2, fv)) == 2


def test_sauver_charger(tmp_path):
    fv = FauxVectoriseur()
    index = IndexVecteurs.construire(PASSAGES_TEST, fv)
    index.sauver(tmp_path)
    assert (tmp_path / "vecteurs.npy").exists() and (tmp_path / "ids.json").exists()
    recharge = IndexVecteurs.charger(tmp_path)
    assert recharge.chercher("conges payes", 4, fv) == index.chercher("conges payes", 4, fv)


def test_voyage_sans_cle_leve_une_erreur_claire(monkeypatch):
    monkeypatch.delenv("VOYAGE_API_KEY", raising=False)
    monkeypatch.setattr(mod, "load_dotenv", lambda *a, **k: None)
    with pytest.raises(RuntimeError, match="VOYAGE_API_KEY"):
        VectoriseurVoyage()


def test_voyage_lots_de_128_et_normalisation(monkeypatch):
    appels = []

    class FauxClient:
        def __init__(self, api_key):
            pass

        def embed(self, texts, model, input_type):
            appels.append((len(texts), model, input_type))
            return type("R", (), {"embeddings": [[3.0, 4.0]] * len(texts)})()

    monkeypatch.setenv("VOYAGE_API_KEY", "cle-test")
    monkeypatch.setattr(mod.voyageai, "Client", FauxClient)
    v = VectoriseurVoyage().vectoriser(["x"] * 300, "document")
    assert [a[0] for a in appels] == [128, 128, 44]
    assert all(a[2] == "document" for a in appels)
    assert v.shape == (300, 2)
    assert np.allclose(np.linalg.norm(v, axis=1), 1.0)


def test_texte_a_vectoriser_avec_contexte():
    from assistant_rh.recherche.vecteurs import texte_a_vectoriser
    p = PASSAGES_TEST[0]
    assert texte_a_vectoriser(p) == "Code du travail L3142-4 " + p.texte
    assert texte_a_vectoriser(p, "Chapitre II : Congés") == "Code du travail (Chapitre II : Congés) L3142-4 " + p.texte


def test_index_vecteurs_construit_avec_les_contextes():
    class Espion(FauxVectoriseur):
        def vectoriser(self, textes, type_entree):
            self.textes = textes
            return super().vectoriser(textes, type_entree)

    e = Espion()
    IndexVecteurs.construire(PASSAGES_TEST, e, {"CT:L1221-19": "Période d'essai"})
    assert e.textes[1].startswith("Code du travail (Période d'essai) L1221-19")
    assert e.textes[0].startswith("Code du travail L3142-4")  # sans contexte : texte inchangé
