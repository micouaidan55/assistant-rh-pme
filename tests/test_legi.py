"""Import d'un code depuis l'archive LEGI de la DILA (Code de la consommation pour la boutique)."""

import io
import tarfile
from datetime import date
from pathlib import Path

from assistant_rh.corpus.legi import extraire_code, importer_code

FIX = Path(__file__).parent / "fixtures" / "legi"
D = date(2026, 11, 8)
CONSO = "LEGITEXT000006069565"
THEMES = {"retractation": ["L221-18:L221-29"], "clauses_abusives": ["R212-1"]}


def _importer(themes=THEMES):
    return importer_code(FIX, "CC", "Code de la consommation", themes, D)


def test_importer_code_garde_les_themes():
    p = _importer()
    # L111-1 hors thèmes, L221-30 abrogé, ancienne version de L221-18 écartée
    assert [x.article for x in p] == ["L221-18", "L221-29", "R212-1"]
    l = p[0]
    assert l.id == "CC:L221-18" and l.niveau == "loi" and l.invente is False
    assert "quatorze jours" in l.texte and "sept jours" not in l.texte
    assert "\n" in l.texte  # un alinéa par <p>
    assert "6° Supprimer" in p[2].texte.split("\n")[1]  # <br/> sépare les alinéas


def test_importer_code_date_et_lien():
    for x in _importer():
        assert x.date_version == D
        assert x.titre_texte == "Code de la consommation"
        assert x.url.startswith("https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI")
    assert _importer()[0].url.endswith("LEGIARTI000000000001")


def _ajouter(tar, nom, contenu=b"<ARTICLE/>", type_=tarfile.REGTYPE, lien=""):
    info = tarfile.TarInfo(nom)
    info.type = type_
    if type_ == tarfile.SYMTYPE:
        info.linkname = lien
        tar.addfile(info)
        return
    info.size = len(contenu)
    tar.addfile(info, io.BytesIO(contenu))


R = f"legi/global/code_et_TNC_en_vigueur/code_en_vigueur/LEGI/TEXT/00/00/06/06/95/{CONSO}/"
AUTRE = "legi/global/code_et_TNC_en_vigueur/code_en_vigueur/LEGI/TEXT/00/00/06/07/20/LEGITEXT000006072050/"


def test_extraire_code_ignore_chemins_dangereux(tmp_path):
    archive = tmp_path / "legi.tar.gz"
    absolu = tmp_path / "absolu.xml"
    with tarfile.open(archive, "w:gz") as tar:
        _ajouter(tar, R + "texte/struct/" + CONSO + ".xml")
        _ajouter(tar, R + "section_ta/LEGI/SCTA/00/LEGISCTA000000000001.xml")
        _ajouter(tar, R + "article/LEGI/ARTI/00/LEGIARTI000000000001.xml")
        _ajouter(tar, R + "article/LEGI/ARTI/00/notes.txt")  # pas du XML
        _ajouter(tar, AUTRE + "article/LEGI/ARTI/00/LEGIARTI000000000009.xml")  # autre code
        # membres hostiles
        _ajouter(tar, R + "article/../../../../evil.xml")
        _ajouter(tar, "legi/global/../" + CONSO + "/article/evil2.xml")
        _ajouter(tar, str(absolu))
        _ajouter(tar, "/" + CONSO + "/article/evil3.xml")
        _ajouter(tar, R + "article/LEGI/ARTI/00/lien.xml", type_=tarfile.SYMTYPE, lien="/etc/passwd")
        _ajouter(tar, "ailleurs/" + CONSO + "/article/LEGIARTI000000000008.xml")
    dest = tmp_path / "sortie" / "conso"

    n = extraire_code(archive, CONSO, dest)

    ecrits = sorted(str(p.relative_to(dest)) for p in dest.rglob("*") if p.is_file())
    assert n == 3 == len(ecrits)
    assert ecrits == ["article/LEGI/ARTI/00/LEGIARTI000000000001.xml",
                      "section_ta/LEGI/SCTA/00/LEGISCTA000000000001.xml", f"texte/struct/{CONSO}.xml"]
    assert not absolu.exists() and not any(p.is_symlink() for p in dest.rglob("*"))
    hors = [p for p in tmp_path.rglob("*") if p.is_file() and dest not in p.parents and p != archive]
    assert hors == []


def test_extraire_code_absent_n_ecrit_rien(tmp_path):
    archive = tmp_path / "legi.tar.gz"
    with tarfile.open(archive, "w:gz") as tar:
        _ajouter(tar, AUTRE + "article/LEGI/ARTI/00/LEGIARTI000000000009.xml")
    assert extraire_code(archive, CONSO, tmp_path / "vide") == 0
    assert not (tmp_path / "vide").exists()
