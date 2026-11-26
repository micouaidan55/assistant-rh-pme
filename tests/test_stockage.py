from datetime import date

from assistant_rh.corpus.stockage import ecrire_passages, lire_passages
from assistant_rh.modeles import Passage

PASSAGES = [
    Passage(id="CT:L3142-4", texte="Congé « mariage »\nSecond alinéa", article="L3142-4",
            titre_texte="Code du travail", niveau="loi", date_version=date(2026, 11, 20),
            url="https://www.legifrance.gouv.fr/x", invente=False),
    Passage(id="IDCC1619:Art. 3.4", texte="Texte", article="Art. 3.4",
            titre_texte="Convention collective nationale des cabinets dentaires",
            niveau="convention", date_version=date(2026, 11, 8), url=None, invente=False),
]


def test_aller_retour_jsonl(tmp_path):
    ecrire_passages(PASSAGES, tmp_path / "p.jsonl")
    assert lire_passages(tmp_path / "p.jsonl") == PASSAGES


def test_ecrire_cree_le_dossier(tmp_path):
    ecrire_passages(PASSAGES, tmp_path / "sous" / "p.jsonl")
    assert (tmp_path / "sous" / "p.jsonl").exists()
