from datetime import date

from assistant_rh.decoupage import decouper_article

META_LOI = {
    "code_texte": "CT",
    "titre_texte": "Code du travail",
    "niveau": "loi",
    "date_version": date(2026, 1, 1),
    "url": None,
    "invente": False,
}


def test_article_court_donne_un_passage():
    p = decouper_article("L3142-4", "Le salarié a droit à quatre jours pour son mariage.", META_LOI)
    assert len(p) == 1 and p[0].id == "CT:L3142-4" and p[0].article == "L3142-4"


def test_article_long_coupe_par_alineas_garde_le_numero():
    texte = "\n".join(["Alinéa " + "x" * 900] * 4)  # ~3 600 caractères
    p = decouper_article("L3121-1", texte, META_LOI)
    assert len(p) >= 2
    assert all(x.article == "L3121-1" for x in p)
    assert [x.id for x in p] == [f"CT:L3121-1#{i}" for i in range(1, len(p) + 1)]
    assert all(len(x.texte) <= 2500 for x in p)


def test_alinea_unique_trop_long_coupe_a_la_phrase():
    texte = " ".join(["Une phrase de test assez longue pour remplir."] * 120)
    p = decouper_article("L1", texte, META_LOI)
    assert len(p) >= 2
    assert all(len(x.texte) <= 2500 for x in p)
    assert all(x.texte.endswith(".") for x in p)


def test_alinea_sans_ponctuation_coupe_dur():
    p = decouper_article("L2", "x" * 6000, META_LOI)
    assert all(len(x.texte) <= 2500 for x in p)
    assert "".join(x.texte for x in p) == "x" * 6000
