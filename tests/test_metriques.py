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


# --- Tâche 11 : métriques de bout en bout (spec §7) ---

from datetime import date  # noqa: E402

import pytest  # noqa: E402

from assistant_rh.modeles import Citation, Passage, Reponse  # noqa: E402
from evals.jeu import QuestionEval  # noqa: E402
from evals.juge import Jugement  # noqa: E402
from evals.metriques import calculer_metriques, calibrer_seuil, est_abstention  # noqa: E402


def _qe(id_, type_="simple", attendus=("CT:L1",), doit_refuser=False, incertain=False):
    return QuestionEval(id=id_, type=type_, question="q ?", reponse_reference="ref",
                        articles_attendus=list(attendus), doit_refuser=doit_refuser, incertain=incertain,
                        jeu="dev", valide_par_michael=True)


def _passage(id_):
    return Passage(id=id_, texte="t", article=id_, titre_texte="T", niveau="loi", date_version=date(2026, 1, 1),
                   url=None, invente=False)


def _rep(refus=False, passages=("CT:L1",), citations=1, sans_source=(), cout=0.02, duree=4.0):
    return Reponse(texte="réponse", citations=[Citation(passage_id="CT:L1", texte_cite=f"c{i}")
                                               for i in range(0 if refus else citations)],
                   refus=refus, raison_refus="x" if refus else None, phrases_sans_source=list(sans_source),
                   passages=[_passage(p) for p in passages], cout_usd=cout, duree_s=duree, modele="m")


def _jug(correcte=True, fideles=(True,), conflit=None, refuse=False, ne_tranche_pas=False):
    return Jugement(correcte=correcte, citations_fideles=list(fideles), conflit_bien_tranche=conflit,
                    commentaire="", refuse_de_repondre=refuse, ne_tranche_pas=ne_tranche_pas)


def test_metriques_de_base():
    lignes = [(_qe("s1"), _rep(), _jug()),
              (_qe("s2", attendus=("CT:L2",)), _rep(citations=2), _jug(correcte=False, fideles=(True, False)))]
    m = calculer_metriques(lignes)
    assert m["article_retrouve"] == 0.5
    assert m["reponse_correcte"] == 0.5
    assert m["citations_fideles"] == pytest.approx(2 / 3)
    assert m["affirmations_sans_source"] == 0
    assert m["refus_a_tort"] == 0.0
    assert m["cout_moyen_usd"] == pytest.approx(0.02) and m["temps_moyen_s"] == pytest.approx(4.0)


def test_affirmations_sans_source_est_un_total():
    lignes = [(_qe("s1"), _rep(sans_source=("a", "b")), _jug()), (_qe("s2"), _rep(sans_source=("c",)), _jug())]
    assert calculer_metriques(lignes)["affirmations_sans_source"] == 3


def test_hors_corpus_bien_refuse_compte_en_refus_correct_pas_en_reponse_correcte():
    lignes = [(_qe("h1", "hors_corpus", (), doit_refuser=True), _rep(refus=True, cout=0.0), _jug(False, ())),
              (_qe("s1"), _rep(), _jug())]
    m = calculer_metriques(lignes)
    assert m["refus_corrects"] == 1.0
    assert m["reponse_correcte"] == 1.0  # seule s1 compte
    assert m["n_reponse_correcte"] == 1


def test_hors_corpus_non_refuse():
    lignes = [(_qe("h1", "hors_corpus", (), doit_refuser=True), _rep(), _jug(correcte=False))]
    assert calculer_metriques(lignes)["refus_corrects"] == 0.0


def test_hors_corpus_refuse_par_le_texte_sans_balise_compte_comme_refus():
    lignes = [(_qe("h1", "hors_corpus", (), doit_refuser=True), _rep(), _jug(correcte=False, refuse=True))]
    assert calculer_metriques(lignes)["refus_corrects"] == 1.0


def test_incertain_ne_peut_pas_trancher_est_juste():
    lignes = [(_qe("c1", "conflit", incertain=True), _rep(), _jug(correcte=False, ne_tranche_pas=True, conflit=False))]
    m = calculer_metriques(lignes)
    assert m["reponse_correcte"] == 1.0
    assert m["refus_a_tort"] == 0.0
    assert m["conflits_bien_tranches"] == 1.0


def test_non_incertain_ne_peut_pas_trancher_est_un_refus_a_tort():
    lignes = [(_qe("c1", "conflit"), _rep(), _jug(correcte=False, ne_tranche_pas=True, conflit=False)),
              (_qe("s1"), _rep(), _jug())]
    m = calculer_metriques(lignes)
    assert m["refus_a_tort"] == 0.5
    assert m["reponse_correcte"] == 0.5
    assert m["conflits_bien_tranches"] == 0.0


def test_refus_total_sur_question_couverte_est_un_refus_a_tort():
    lignes = [(_qe("s1"), _rep(refus=True), _jug(False, ())), (_qe("s2"), _rep(), _jug())]
    m = calculer_metriques(lignes)
    assert m["refus_a_tort"] == 0.5 and m["reponse_correcte"] == 0.5


def test_refus_partiel_n_est_pas_un_refus_a_tort():
    # p08 : répond à la partie couverte et refuse la TVA ; le juge ne coche pas « refuse de répondre »
    lignes = [(_qe("p08", "piege"), _rep(), _jug(correcte=True, refuse=False))]
    m = calculer_metriques(lignes)
    assert m["refus_a_tort"] == 0.0 and m["reponse_correcte"] == 1.0


def test_question_couverte_jugee_refusee_par_le_juge_est_un_refus_a_tort():
    lignes = [(_qe("s1"), _rep(), _jug(correcte=False, refuse=True))]
    assert calculer_metriques(lignes)["refus_a_tort"] == 1.0


def test_conflit_none_compte_comme_rate():
    lignes = [(_qe("c1", "conflit"), _rep(), _jug(conflit=True)), (_qe("c2", "conflit"), _rep(), _jug(conflit=None))]
    assert calculer_metriques(lignes)["conflits_bien_tranches"] == 0.5


def test_cout_et_temps_moyens_seulement_sur_questions_ayant_appele_claude():
    lignes = [(_qe("s1"), _rep(cout=0.04, duree=6.0), _jug()),
              (_qe("h1", "hors_corpus", (), doit_refuser=True), _rep(refus=True, cout=0.0, duree=0.5), _jug(False, ()))]
    m = calculer_metriques(lignes)
    assert m["cout_moyen_usd"] == pytest.approx(0.04) and m["temps_moyen_s"] == pytest.approx(6.0)


def test_citations_des_reponses_refusees_ne_comptent_pas():
    lignes = [(_qe("s1"), _rep(), _jug(fideles=(True,))), (_qe("s2"), _rep(refus=True), _jug(False, (False,)))]
    assert calculer_metriques(lignes)["citations_fideles"] == 1.0


def test_est_abstention():
    assert est_abstention(_rep(refus=True), _jug(False, ()))
    assert est_abstention(_rep(), _jug(ne_tranche_pas=True))
    assert not est_abstention(_rep(), _jug())


# calibrer_seuil : lignes (question, réponse sans seuil, jugement, meilleure note par note_type)

def test_calibrer_seuil_refuse_les_hors_corpus_sous_la_note():
    lignes = [(_qe("h1", "hors_corpus", (), doit_refuser=True), _rep(), _jug(False), {"reclasseur": 0.1}),
              (_qe("h2", "hors_corpus", (), doit_refuser=True), _rep(), _jug(False), {"reclasseur": 0.3}),
              (_qe("s1"), _rep(), _jug(), {"reclasseur": 0.5}),
              (_qe("s2"), _rep(), _jug(), {"reclasseur": 0.8})]
    seuil = calibrer_seuil(lignes, "reclasseur")
    assert 0.3 < seuil <= 0.5


def test_calibrer_seuil_respecte_5_pourcent_de_refus_a_tort():
    # 10 questions couvertes ; la plus basse (0.2) est sous les hors corpus : la refuser = 10 % > 5 %
    lignes = [(_qe("h1", "hors_corpus", (), doit_refuser=True), _rep(), _jug(False), {"reclasseur": 0.3})]
    lignes += [(_qe(f"s{i}"), _rep(), _jug(), {"reclasseur": 0.2 if i == 0 else 0.9}) for i in range(10)]
    seuil = calibrer_seuil(lignes, "reclasseur")
    assert seuil <= 0.2


def test_calibrer_seuil_sans_gain_renvoie_zero():
    lignes = [(_qe("h1", "hors_corpus", (), doit_refuser=True), _rep(refus=True), _jug(False), {"reclasseur": 0.9}),
              (_qe("s1"), _rep(), _jug(), {"reclasseur": 0.5})]
    assert calibrer_seuil(lignes, "reclasseur") == 0.0


def test_calibrer_seuil_ne_compte_pas_les_refus_a_tort_du_modele_seul():
    # 10 couvertes dont 1 abstention du modèle (10 % > 5 % sans seuil) ; un hors corpus que seul le seuil attrape :
    # le seuil n'ajoute aucun refus à tort, il est choisi
    lignes = [(_qe("h1", "hors_corpus", (), doit_refuser=True), _rep(), _jug(False), {"reclasseur": 0.3})]
    lignes += [(_qe(f"s{i}"), _rep(refus=(i == 0)), _jug(False) if i == 0 else _jug(), {"reclasseur": 0.9})
               for i in range(10)]
    assert 0.3 < calibrer_seuil(lignes, "reclasseur") <= 0.9
