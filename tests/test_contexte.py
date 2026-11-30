from datetime import date
from pathlib import Path

import pytest

from assistant_rh.corpus.contexte import (contexte_xml, contextes_des_passages, contextes_legi_data, contextes_xml,
                                          id_article, lire_contextes, niveaux_precis)
from assistant_rh.modeles import Passage

FIXTURES = Path(__file__).parent / "fixtures"
KALI = FIXTURES / "kali_extrait"


def _p(ident, url):
    return Passage(id=ident, texte="t", article="a", titre_texte="T", niveau="loi", date_version=date(2026, 11, 20),
                   url=url, invente=url is None)


def test_contexte_xml_garde_l_intitule_en_vigueur_de_chaque_niveau():
    fichier = next(KALI.rglob("KALIARTI000005779606.xml"))
    chemin = contexte_xml(fichier)
    assert chemin[0] == "Titre III : Contrat de travail"
    assert chemin[-1] == "Période d'essai" and len(chemin) == 2  # deux versions du même niveau : une seule gardée


def test_contextes_xml_ne_lit_que_les_articles_demandes():
    assert set(contextes_xml(KALI, {"KALIARTI000005779606"})) == {"KALIARTI000005779606"}


def test_contextes_legi_data_suit_les_sections_et_ecarte_la_partie_legislative(tmp_path):
    code = tmp_path / "code.json"
    code.write_text('{"type": "code", "data": {"title": "Code du travail"}, "children": [{"type": "section", '
                    '"data": {"title": "Partie législative  "}, "children": [{"type": "section", "data": '
                    '{"title": "Chapitre II :\\r\\n Congés."}, "children": [{"type": "article", "data": '
                    '{"id": "LEGIARTI1", "num": "L1"}}]}]}]}', encoding="utf-8")
    assert contextes_legi_data(code) == {"LEGIARTI1": ["Chapitre II : Congés"]}


def test_contexte_par_passage_lu_dans_l_url():
    passages = [_p("CT:L1#1", "https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI1"),
                _p("CT:L1#2", "https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI1"),
                _p("RI:Article 1", None)]
    assert id_article(passages[2]) is None
    assert contextes_des_passages(passages, {"LEGIARTI1": ["Livre Ier", "Chapitre II"]}) == {
        "CT:L1#1": "Livre Ier > Chapitre II", "CT:L1#2": "Livre Ier > Chapitre II"}


def test_niveaux_precis_garde_les_derniers_intitules():
    assert niveaux_precis("A > B > C > D", 2) == "C > D"
    assert niveaux_precis("A > B", 5) == "A > B"
    assert niveaux_precis("A > B", 0) == ""


def test_lire_contextes(tmp_path):
    chemin = tmp_path / "contextes.json"
    assert lire_contextes(chemin, 0) == {}  # pas de contexte demandé : fichier inutile
    with pytest.raises(FileNotFoundError, match="construire_contextes"):
        lire_contextes(chemin, 3)
    chemin.write_text('{"CT:L1": "A > B > C"}', encoding="utf-8")
    assert lire_contextes(chemin, 1) == {"CT:L1": "C"}
