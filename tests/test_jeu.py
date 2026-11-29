from collections import Counter
from datetime import date
from pathlib import Path

import pytest

from assistant_rh.corpus.stockage import lire_passages
from assistant_rh.modeles import Passage
from assistant_rh.secteur import charger_secteur
from evals.jeu import QuestionEval, charger_jeu

_DENTAIRE = charger_secteur("cabinet_dentaire")
QUESTIONS = _DENTAIRE.questions_yaml
FIX = Path(__file__).parent / "fixtures" / "evals"
PASSAGES = lire_passages(_DENTAIRE.passages_jsonl)
SOCLE = _DENTAIRE.socle


def _passage(id_):
    return Passage(id=id_, texte="x", article=id_.split(":", 1)[1], titre_texte="T",
                   niveau="loi", date_version=date(2026, 11, 26), url=None, invente=False)


MINI = [_passage("CT:L3142-4"), _passage("CT:L2253-3"), _passage("IDCC1619:Art. 3.4#1"),
        _passage("IDCC1619:Art. 3.4#2"), _passage("AE:Article 6"), _passage("CT:L1321-3"), _passage("RI:Article 6")]


def test_repartition_80_questions():
    j = charger_jeu(QUESTIONS, PASSAGES, socle=SOCLE)
    assert Counter(q.type for q in j) == {"simple": 40, "conflit": 15, "hors_corpus": 15, "piege": 10}


def test_articles_attendus_existent_dans_le_corpus():
    with pytest.raises(ValueError, match="L9999-9"):
        charger_jeu(FIX / "questions_article_inconnu.yaml", PASSAGES, socle=SOCLE)


def test_hors_corpus_doit_refuser_sans_article():
    j = charger_jeu(QUESTIONS, PASSAGES, socle=SOCLE)
    assert all(q.doit_refuser and not q.articles_attendus for q in j if q.type == "hors_corpus")


def test_jeu_test_environ_un_tiers_de_chaque_type():
    j = charger_jeu(QUESTIONS, PASSAGES, socle=SOCLE)
    for t in ("simple", "conflit", "hors_corpus", "piege"):
        qs = [q for q in j if q.type == t]
        assert 0.25 <= sum(q.jeu == "test" for q in qs) / len(qs) <= 0.40


def test_jeu_reel_valide_par_michael():
    j = charger_jeu(QUESTIONS, PASSAGES, exiger_validation=True, socle=SOCLE)
    assert len(j) == 80
    assert all(q.valide_par_michael for q in j)


def test_question_non_validee_refusee_par_defaut(tmp_path):
    f = tmp_path / "q.yaml"
    f.write_text(
        "- id: x01\n  type: simple\n  question: Q ?\n  reponse_reference: R.\n"
        "  articles_attendus: ['CT:L3142-4']\n  doit_refuser: false\n"
        "  incertain: false\n  jeu: dev\n  valide_par_michael: false\n", encoding="utf-8")
    with pytest.raises(ValueError, match="x01"):
        charger_jeu(f, MINI, socle=SOCLE)
    assert charger_jeu(f, MINI, exiger_validation=False, socle=SOCLE)[0].id == "x01"


# Règles du chargeur, sur une petite fixture

def test_fixture_valide_chargee():
    j = charger_jeu(FIX / "questions_mini.yaml", MINI, exiger_validation=False, socle=SOCLE)
    assert [q.id for q in j] == ["s01", "c01", "h01", "p01"]
    assert isinstance(j[0], QuestionEval)
    assert j[2].articles_attendus == []


def test_id_de_base_accepte_si_un_morceau_existe():
    # "IDCC1619:Art. 3.4" n'existe que sous la forme "IDCC1619:Art. 3.4#1" et "#2"
    j = charger_jeu(FIX / "questions_mini.yaml", MINI, exiger_validation=False, socle=SOCLE)
    assert "IDCC1619:Art. 3.4" in j[0].articles_attendus


def test_article_inconnu_nomme_dans_l_erreur_fixture_mini():
    with pytest.raises(ValueError, match="L9999-9"):
        charger_jeu(FIX / "questions_article_inconnu.yaml", MINI, socle=SOCLE)


def test_hors_corpus_avec_article_refuse(tmp_path):
    f = tmp_path / "q.yaml"
    f.write_text(
        "- id: h01\n  type: hors_corpus\n  question: TVA ?\n  reponse_reference: Refus.\n"
        "  articles_attendus: ['CT:L3142-4']\n  doit_refuser: true\n  incertain: false\n"
        "  jeu: dev\n  valide_par_michael: false\n", encoding="utf-8")
    with pytest.raises(ValueError, match="h01"):
        charger_jeu(f, MINI, socle=SOCLE)


def test_hors_corpus_sans_refus_refuse(tmp_path):
    f = tmp_path / "q.yaml"
    f.write_text(
        "- id: h01\n  type: hors_corpus\n  question: TVA ?\n  reponse_reference: Refus.\n"
        "  articles_attendus: []\n  doit_refuser: false\n  incertain: false\n"
        "  jeu: dev\n  valide_par_michael: false\n", encoding="utf-8")
    with pytest.raises(ValueError, match="h01"):
        charger_jeu(f, MINI, socle=SOCLE)


def test_conflit_sans_article_l2253_refuse(tmp_path):
    f = tmp_path / "q.yaml"
    f.write_text(
        "- id: c01\n  type: conflit\n  question: Mariage ?\n  reponse_reference: 4 jours.\n"
        "  articles_attendus: ['AE:Article 6']\n  doit_refuser: false\n  incertain: false\n"
        "  jeu: dev\n  valide_par_michael: false\n", encoding="utf-8")
    with pytest.raises(ValueError, match="L2253"):
        charger_jeu(f, MINI, socle=SOCLE)


def test_conflit_reglement_interieur_avec_l1321_3_accepte(tmp_path):
    # Un règlement intérieur contraire à un texte supérieur : c'est L1321-3 qui tranche
    f = tmp_path / "q.yaml"
    f.write_text(
        "- id: c01\n  type: conflit\n  question: Arrêt sous 24 h ?\n  reponse_reference: 48 h.\n"
        "  articles_attendus: ['RI:Article 6', 'CT:L1321-3']\n  doit_refuser: false\n"
        "  incertain: false\n  jeu: dev\n  valide_par_michael: false\n", encoding="utf-8")
    assert charger_jeu(f, MINI, exiger_validation=False, socle=SOCLE)[0].id == "c01"


def test_conflit_sans_article_de_primaute_nomme_l1321_3(tmp_path):
    f = tmp_path / "q.yaml"
    f.write_text(
        "- id: c01\n  type: conflit\n  question: Arrêt sous 24 h ?\n  reponse_reference: 48 h.\n"
        "  articles_attendus: ['RI:Article 6']\n  doit_refuser: false\n  incertain: false\n"
        "  jeu: dev\n  valide_par_michael: false\n", encoding="utf-8")
    with pytest.raises(ValueError, match="L1321-3"):
        charger_jeu(f, MINI, socle=SOCLE)


def test_simple_sans_article_refuse(tmp_path):
    f = tmp_path / "q.yaml"
    f.write_text(
        "- id: s01\n  type: simple\n  question: Mariage ?\n  reponse_reference: 4 jours.\n"
        "  articles_attendus: []\n  doit_refuser: false\n  incertain: false\n"
        "  jeu: dev\n  valide_par_michael: false\n", encoding="utf-8")
    with pytest.raises(ValueError, match="s01"):
        charger_jeu(f, MINI, socle=SOCLE)


def test_identifiant_en_double_refuse(tmp_path):
    bloc = ("- id: s01\n  type: simple\n  question: Mariage ?\n  reponse_reference: 4 jours.\n"
            "  articles_attendus: ['CT:L3142-4']\n  doit_refuser: false\n  incertain: false\n"
            "  jeu: dev\n  valide_par_michael: false\n")
    f = tmp_path / "q.yaml"
    f.write_text(bloc + bloc, encoding="utf-8")
    with pytest.raises(ValueError, match="s01"):
        charger_jeu(f, MINI, socle=SOCLE)


def test_champ_invalide_leve_value_error(tmp_path):
    f = tmp_path / "q.yaml"
    f.write_text(
        "- id: s01\n  type: autre\n  question: Mariage ?\n  reponse_reference: 4 jours.\n"
        "  articles_attendus: ['CT:L3142-4']\n  doit_refuser: false\n  incertain: false\n"
        "  jeu: dev\n  valide_par_michael: false\n", encoding="utf-8")
    with pytest.raises(ValueError):
        charger_jeu(f, MINI, socle=SOCLE)


def test_fichier_qui_n_est_pas_une_liste_refuse(tmp_path):
    f = tmp_path / "q.yaml"
    f.write_text("id: s01\n", encoding="utf-8")
    with pytest.raises(ValueError):
        charger_jeu(f, MINI, socle=SOCLE)


def _conflit(tmp_path, articles):
    f = tmp_path / "q.yaml"
    f.write_text(
        "- id: c01\n  type: conflit\n  question: Retour sous 7 jours ?\n  reponse_reference: 14 jours.\n"
        f"  articles_attendus: {articles!r}\n  doit_refuser: false\n  incertain: false\n"
        "  jeu: dev\n  valide_par_michael: false\n", encoding="utf-8")
    return f


BOUTIQUE = [_passage("CC:L221-18"), _passage("CC:L221-29"), _passage("CGV:Article 8")]


def test_conflit_doit_citer_un_article_du_socle_du_secteur(tmp_path):
    f = _conflit(tmp_path, ["CGV:Article 8", "CC:L221-29"])
    assert charger_jeu(f, BOUTIQUE, exiger_validation=False, socle=["CC:L221-29"])[0].id == "c01"
    with pytest.raises(ValueError, match="CC:L221-29"):
        charger_jeu(_conflit(tmp_path, ["CGV:Article 8", "CC:L221-18"]), BOUTIQUE, exiger_validation=False,
                    socle=["CC:L221-29"])


def test_le_socle_du_dentaire_valide_ses_80_questions():
    assert len(charger_jeu(QUESTIONS, PASSAGES, socle=_DENTAIRE.socle)) == 80
