from types import SimpleNamespace

from evals.metriques import questions_comptees, rappel_a_k, tableau_markdown, taux_par_mode_type


def _q(id_, type_, attendus):
    return SimpleNamespace(id=id_, type=type_, articles_attendus=attendus)


def test_morceau_compte_pour_son_article():
    assert rappel_a_k(["CT:L3142-4#2"], ["CT:L3142-4"]) is True


def test_id_exact_de_base():
    assert rappel_a_k(["CT:L1"], ["CT:L1"]) is True


def test_attendu_manquant():
    assert rappel_a_k(["a"], ["a", "b"]) is False


def test_morceau_exact_attendu_ne_vaut_que_pour_ce_morceau():
    assert rappel_a_k(["X#1"], ["X#2"]) is False
    assert rappel_a_k(["X#2"], ["X#2"]) is True
    assert rappel_a_k(["X"], ["X#2"]) is False


def test_pas_de_confusion_de_prefixe():
    assert rappel_a_k(["CT:L31#1"], ["CT:L3"]) is False
    assert rappel_a_k(["CT:L31"], ["CT:L3"]) is False


def test_hors_corpus_et_sans_attendus_exclus():
    qs = [_q("a", "simple", ["x"]), _q("b", "hors_corpus", []), _q("c", "piege", []), _q("d", "piege", ["y"])]
    assert [q.id for q in questions_comptees(qs)] == ["a", "d"]


def test_taux_par_mode_type():
    qs = [_q("a", "simple", ["x"]), _q("b", "simple", ["y"]), _q("c", "conflit", ["z"])]
    res = {"hybride": {"a": ["x"], "b": ["autre"], "c": ["z#1"]}}
    t = taux_par_mode_type(qs, res)
    assert t["hybride"]["simple"] == (1, 2)
    assert t["hybride"]["conflit"] == (1, 1)
    assert t["hybride"]["global"] == (2, 3)
    md = tableau_markdown(t)
    assert "50 % (1/2)" in md and "67 % (2/3)" in md


def test_au_moins_un_article_attendu():
    from evals.metriques import au_moins_un
    assert au_moins_un(["a", "CT:L3142-4#2"], ["CT:L3142-4", "b"]) is True
    assert au_moins_un(["a"], ["b", "c"]) is False


def test_taux_avec_critere_secondaire():
    from evals.metriques import au_moins_un
    qs = [_q("a", "simple", ["x", "y"]), _q("b", "simple", ["z"])]
    res = {"m": {"a": ["x"], "b": ["autre"]}}
    assert taux_par_mode_type(qs, res)["m"]["global"] == (0, 2)
    assert taux_par_mode_type(qs, res, critere=au_moins_un)["m"]["global"] == (1, 2)
