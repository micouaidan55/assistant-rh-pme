import pytest

from assistant_rh.recherche.fusion import fusion_rrf


def test_rrf_favorise_le_passage_present_dans_les_deux_listes():
    r = fusion_rrf([[("a", 9), ("b", 5)], [("c", .9), ("a", .8)]])
    assert r[0][0] == "a"


def test_rrf_valeur_exacte():
    assert fusion_rrf([[("a", 1)]])[0][1] == pytest.approx(1 / 61)


def test_rrf_ignore_les_notes_d_origine_et_additionne_les_rangs():
    r = dict(fusion_rrf([[("a", 100), ("b", 1)], [("b", .5), ("a", .4)]]))
    assert r["a"] == pytest.approx(1 / 61 + 1 / 62) == pytest.approx(r["b"])


def test_rrf_sans_liste():
    assert fusion_rrf([]) == []
