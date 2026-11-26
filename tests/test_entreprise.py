from datetime import date
from pathlib import Path

import pytest

from assistant_rh.corpus.entreprise import importer_document_entreprise

FIX = Path(__file__).parent / "fixtures"
D = date(2026, 11, 27)


def test_document_entreprise_marque_invente():
    p = importer_document_entreprise(FIX / "accord_mini.md", "accord_entreprise", "Accord d'entreprise", D)
    assert [x.article for x in p] == ["Article 1", "Article 2"]
    assert all(x.invente and x.url is None for x in p)


def test_texte_avant_le_premier_article_ignore():
    p = importer_document_entreprise(FIX / "accord_mini.md", "accord_entreprise", "Accord d'entreprise", D)
    assert all("Document inventé" not in x.texte for x in p)
    assert all("Préambule" not in x.texte for x in p)


def test_ids_niveau_titre_et_texte_de_l_article():
    p = importer_document_entreprise(FIX / "accord_mini.md", "accord_entreprise", "Accord d'entreprise", D)
    assert [x.id for x in p] == ["AE:Article 1", "AE:Article 2"]
    assert all(x.niveau == "accord_entreprise" and x.titre_texte == "Accord d'entreprise" for x in p)
    assert all(x.date_version == D for x in p)
    assert p[1].texte == (
        "Heures supplémentaires\nLes heures supplémentaires sont majorées de 15 %.\n"
        "Elles sont payées le mois suivant."
    )


def test_reglement_interieur_prefixe_ri():
    p = importer_document_entreprise(FIX / "accord_mini.md", "reglement_interieur", "Règlement intérieur", D)
    assert p[0].id == "RI:Article 1" and p[0].niveau == "reglement_interieur"


def test_niveau_non_entreprise_refuse():
    with pytest.raises(ValueError):
        importer_document_entreprise(FIX / "accord_mini.md", "loi", "Code", D)


def test_document_sans_article_refuse(tmp_path):
    f = tmp_path / "vide.md"
    f.write_text("Document inventé pour la démonstration.\n\nAucun article.\n", encoding="utf-8")
    with pytest.raises(ValueError):
        importer_document_entreprise(f, "accord_entreprise", "Accord", D)
