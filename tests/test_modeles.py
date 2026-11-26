from datetime import date

import pytest
from pydantic import ValidationError

from assistant_rh.modeles import Citation, Passage, Reponse

PASSAGE_OK = {
    "id": "CT:L3142-4",
    "texte": "Le salarié a droit à quatre jours pour son mariage.",
    "article": "L3142-4",
    "titre_texte": "Code du travail",
    "niveau": "loi",
    "date_version": date(2026, 1, 1),
    "url": None,
    "invente": False,
}


def test_passage_valide():
    assert Passage(**PASSAGE_OK).niveau == "loi"


def test_passage_refuse_un_niveau_inconnu():
    with pytest.raises(ValidationError):
        Passage(**{**PASSAGE_OK, "niveau": "decret"})


def test_reponse_complete():
    p = Passage(**PASSAGE_OK)
    r = Reponse(
        texte="Quatre jours.",
        citations=[Citation(passage_id=p.id, texte_cite="quatre jours")],
        refus=False,
        raison_refus=None,
        phrases_sans_source=[],
        passages=[p],
        cout_usd=0.01,
        duree_s=1.2,
        modele="claude-opus-5-5",
    )
    assert r.citations[0].passage_id == "CT:L3142-4"
