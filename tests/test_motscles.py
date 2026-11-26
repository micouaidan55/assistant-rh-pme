from datetime import date

from assistant_rh.modeles import Passage
from assistant_rh.recherche.motscles import IndexMotsCles, tokeniser


def _p(id, texte, article, titre="Code du travail"):
    return Passage(id=id, texte=texte, article=article, titre_texte=titre, niveau="loi",
                   date_version=date(2026, 11, 20), url=None, invente=False)


PASSAGES_TEST = [
    _p("CT:L3142-4", "Le salarié a droit à un congé pour son mariage : quatre jours.", "L3142-4"),
    _p("CT:L1221-19", "La période d'essai des cadres est de quatre mois.", "L1221-19"),
    _p("IDCC1619:Art. 6.4", "Les congés payés sont de vingt-cinq jours ouvrés.", "Art. 6.4",
       "Convention collective nationale des cabinets dentaires"),
    _p("CT:L3121-1", "La durée du travail effectif est le temps de présence.", "L3121-1"),
]


def test_tokeniser_garde_les_numeros_d_article_entiers():
    assert "l3142-4" in tokeniser("Selon l'article L3142-4 du code")


def test_tokeniser_minuscules_sans_accents_ni_mots_vides():
    assert tokeniser("Les congés du salarié") == ["conges", "salarie"]


def test_tokeniser_garde_numeros_de_convention_et_elisions():
    assert "6.4" in tokeniser("Art. 6.4")
    assert "r3121-1" in tokeniser("R3121-1") and "d1226-2" in tokeniser("d1226-2")
    assert tokeniser("l'employeur qu'il") == ["employeur"]


def test_numero_d_article_exact_classe_premier():
    idx = IndexMotsCles.construire(PASSAGES_TEST)
    assert idx.chercher("que dit L3142-4 ?", k=5)[0][0] == "CT:L3142-4"


def test_numero_de_convention_trouve_le_passage():
    idx = IndexMotsCles.construire(PASSAGES_TEST)
    assert idx.chercher("Art. 6.4", k=3)[0][0] == "IDCC1619:Art. 6.4"


def test_k_limite_et_question_vide():
    idx = IndexMotsCles.construire(PASSAGES_TEST)
    assert len(idx.chercher("mariage quatre", k=1)) == 1
    assert idx.chercher("", k=3) == []


def test_sauver_charger_memes_resultats(tmp_path):
    idx = IndexMotsCles.construire(PASSAGES_TEST)
    idx.sauver(tmp_path / "b.pkl")
    assert IndexMotsCles.charger(tmp_path / "b.pkl").chercher("mariage", 3) == idx.chercher("mariage", 3)
