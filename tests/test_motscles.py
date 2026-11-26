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


def test_normaliser_question_recolle_les_numeros_d_article():
    from assistant_rh.recherche.motscles import normaliser_question
    for ecrit in ("L. 3142-4", "L.3142-4", "article L 3142-4", "l. 3142-4", "L3142-4"):
        assert "l3142-4" in tokeniser(normaliser_question(f"Que dit {ecrit} ?")), ecrit
    assert "r3121-1" in tokeniser(normaliser_question("l'article R. 3121-1"))
    assert "d1226-2" in tokeniser(normaliser_question("art. D 1226-2"))
    assert "l3132-25-4" in tokeniser(normaliser_question("L. 3132-25-4"))


def test_normaliser_question_ne_touche_pas_au_reste():
    from assistant_rh.recherche.motscles import normaliser_question
    for q in ("Art. 6.4 de la convention", "35 heures par semaine", "le D 2 de la grille", "l'employeur paie 1000 euros",
              "Pacs : 4 jours"):
        assert normaliser_question(q) == q


def test_question_avec_article_espace_trouve_le_passage():
    idx = IndexMotsCles.construire(PASSAGES_TEST)
    for q in ("que dit l'article L. 3142-4 ?", "que dit L.3142-4 ?", "article L 3142-4"):
        assert idx.chercher(q, k=5)[0][0] == "CT:L3142-4", q


def test_l_index_n_est_pas_normalise():
    # seul le texte de la question est recollé : le texte des passages est indexé tel quel
    p = _p("CT:X", "voir L. 3142-4", "X")
    assert "l3142-4" not in IndexMotsCles.construire([p]).corpus[0]
