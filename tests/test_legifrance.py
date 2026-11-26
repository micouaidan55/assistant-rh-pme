from datetime import date
from pathlib import Path

from assistant_rh.corpus.legifrance import (
    article_dans_themes,
    importer_code_du_travail,
    importer_convention,
)

FIX = Path(__file__).parent / "fixtures"
ARTICLE_ABROGE_DE_LA_FIXTURE = "L1524-2"
D = date(2026, 11, 20)


def test_import_code_garde_numero_niveau_url_et_date():
    p = importer_code_du_travail(FIX / "legi_extrait.json", D)
    l = next(x for x in p if x.article == "L3142-4")
    assert l.niveau == "loi" and l.invente is False
    assert l.url.startswith("https://www.legifrance.gouv.fr/")
    assert l.date_version == D
    assert l.id == "CT:L3142-4"


def test_import_ne_garde_que_les_articles_en_vigueur():
    themes = {"tout": ["L1524-2", "L1221-19", "L3141-", "L3142-"]}
    p = importer_code_du_travail(FIX / "legi_extrait.json", D, themes=themes)
    assert all(x.article != ARTICLE_ABROGE_DE_LA_FIXTURE for x in p)
    assert {x.article for x in p} == {"L1221-19", "L3141-3", "L3142-4"}


def test_themes_filtrent_les_articles():
    assert article_dans_themes("L3141-3")
    assert article_dans_themes("L2253-2")
    assert article_dans_themes("L1237-16-1")  # variante de la borne haute L1237-16
    assert not article_dans_themes("L1237-17")
    assert not article_dans_themes("L1524-2")


def test_import_convention_niveau_convention():
    p = importer_convention(FIX / "kali_extrait", "1619", D)
    assert p and all(
        x.niveau == "convention" and x.titre_texte.startswith("Convention collective") for x in p
    )
    assert all(x.id.startswith("IDCC1619:") for x in p)
    assert all(x.url.startswith("https://www.legifrance.gouv.fr/conv_coll/article/KALIARTI") for x in p)


def test_import_convention_ignore_les_articles_remplaces():
    p = importer_convention(FIX / "kali_extrait", "1619", D)
    assert {x.article for x in p} == {"Art. 3.4"}  # article long : 2 passages
    assert all(x.url.endswith("KALIARTI000021949171") for x in p)


def test_import_convention_idcc_inconnu():
    import pytest

    with pytest.raises(ValueError):
        importer_convention(FIX / "kali_extrait", "9999", D)
