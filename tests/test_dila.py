import io
import tarfile
from pathlib import Path

from assistant_rh.corpus.dila import extraire_convention

R = "kali/global/"


def _conteneur(idcc: str, texte: str) -> bytes:
    return (
        f"<IDCC><META><META_SPEC><META_CONTENEUR><TITRE>Conv {idcc}</TITRE><NUM>{idcc}</NUM>"
        f'</META_CONTENEUR></META_SPEC></META><STRUCTURE_TXT><LIEN_TXT idtxt="{texte}" titretxt="t"/>'
        "</STRUCTURE_TXT></IDCC>"
    ).encode()


def _ajouter(tar, nom, contenu=b"<x/>", type_=tarfile.REGTYPE, lien=""):
    info = tarfile.TarInfo(nom)
    info.type = type_
    if type_ == tarfile.SYMTYPE:
        info.linkname = lien
        tar.addfile(info)
        return
    info.size = len(contenu)
    tar.addfile(info, io.BytesIO(contenu))


def _archive(chemin: Path, absolu: str) -> None:
    with tarfile.open(chemin, "w:gz") as tar:
        _ajouter(tar, R + "conteneur/KALI/CONT/KALICONT000000000001.xml", _conteneur("1619", "KALITEXT000000000001"))
        _ajouter(tar, R + "conteneur/KALI/CONT/KALICONT000000000002.xml", _conteneur("9999", "KALITEXT000000000002"))
        _ajouter(tar, R + "texte/struct/KALI/TEXT/KALITEXT000000000001.xml")
        _ajouter(tar, R + "texte/struct/KALI/TEXT/KALITEXT000000000002.xml")
        _ajouter(tar, R + "section_ta/KALI/SCTA/KALISCTA000000000001.xml",
                 b'<SECTION_TA><CONTEXTE><TEXTE cid="KALITEXT000000000001"></TEXTE></CONTEXTE></SECTION_TA>')
        _ajouter(tar, R + "section_ta/KALI/SCTA/KALISCTA000000000002.xml",
                 b'<SECTION_TA><CONTEXTE><TEXTE cid="KALITEXT000000000002"></TEXTE></CONTEXTE></SECTION_TA>')
        _ajouter(tar, R + "article/KALI/ARTI/KALIARTI000000000001.xml",
                 b'<ARTICLE><CONTEXTE><TEXTE cid="KALITEXT000000000001"></TEXTE></CONTEXTE></ARTICLE>')
        # membres hostiles
        _ajouter(tar, "kali/global/../evil.xml")
        _ajouter(tar, "kali/global/conteneur/../../../evil2.xml", _conteneur("1619", "KALITEXT000000000001"))
        _ajouter(tar, absolu)
        _ajouter(tar, R + "article/KALI/ARTI/lien.xml", type_=tarfile.SYMTYPE, lien="/etc/passwd")
        _ajouter(tar, "autre/dossier/article/KALIARTI000000000009.xml",
                 b'<ARTICLE><CONTEXTE><TEXTE cid="KALITEXT000000000001"></TEXTE></CONTEXTE></ARTICLE>')


def test_extraction_ne_garde_que_l_idcc_demande_et_rejette_les_chemins_hostiles(tmp_path):
    absolu = str(tmp_path / "absolu.xml")
    archive = tmp_path / "dump.tar.gz"
    _archive(archive, absolu)
    dest = tmp_path / "sortie" / "extrait"

    n = extraire_convention(archive, "1619", dest)

    ecrits = sorted(str(p.relative_to(dest)) for p in dest.rglob("*") if p.is_file())
    assert n == 4 == len(ecrits)  # conteneur, struct, section, article de l'IDCC 1619
    assert not any("000000000002" in x or "000000000009" in x for x in ecrits)
    # rien hors de la destination
    assert not (tmp_path / "evil.xml").exists()
    assert not (tmp_path / "sortie" / "evil.xml").exists()
    assert not (tmp_path / "evil2.xml").exists()
    assert not Path(absolu).exists()
    assert not any(p.is_symlink() for p in dest.rglob("*"))
    assert not any("lien.xml" in x or "evil" in x for x in ecrits)
    hors = [p for p in tmp_path.rglob("*") if p.is_file() and dest not in p.parents and p != archive]
    assert hors == []


def test_extraction_idcc_absent_n_ecrit_rien(tmp_path):
    archive = tmp_path / "dump.tar.gz"
    _archive(archive, str(tmp_path / "absolu.xml"))
    assert extraire_convention(archive, "1234", tmp_path / "vide") == 0
    assert not (tmp_path / "vide").exists()
