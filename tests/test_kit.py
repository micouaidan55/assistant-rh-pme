"""Kit d'adaptation : créer un secteur depuis le modèle, brouillon de questions, sources de la fiche."""

import json
import logging
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

from assistant_rh.corpus.stockage import ecrire_passages, lire_passages
from assistant_rh.modeles import Passage
from assistant_rh.secteur import charger_secteur, secteurs_disponibles
from evals.jeu import charger_jeu
from evals.run_complet import resoudre_seuil
from scripts.brouillon_questions import brouillon, consigne
from scripts.construire_corpus import construire
from scripts.nouveau_secteur import nouveau_secteur

RACINE = Path(__file__).parent.parent
MODELE = RACINE / "secteurs" / "_modele"


def _passage(id_, niveau="loi"):
    return Passage(id=id_, texte=f"Texte de {id_}.", article=id_.split(":")[1], titre_texte="Code du travail",
                   niveau=niveau, date_version=date(2026, 11, 20), url=None, invente=False)


def _secteur_avec_passages(tmp_path, ids=("CT:L1", "CT:L2253-3")):
    racine = tmp_path / "secteurs"
    dossier = nouveau_secteur("essai", racine)
    ecrire_passages([_passage(i) for i in ids], dossier / "passages.jsonl")
    return charger_secteur("essai", racine)


def _question(id_, articles, type_="simple", **plus):
    q = {"id": id_, "type": type_, "question": "Question ?", "reponse_reference": "Réponse.",
         "articles_attendus": list(articles), "doit_refuser": type_ == "hors_corpus", "incertain": False,
         "jeu": "dev", "valide_par_michael": True}  # le modèle ment : le code doit forcer False
    q.update(plus)
    return q


class _Client:
    """Faux client : même forme que celui du juge (sortie structurée, chemin bêta pour Opus 5.5)."""

    def __init__(self, questions):
        self.appels = []
        texte = json.dumps({"questions": questions})
        self._rep = SimpleNamespace(stop_reason="end_turn", usage=SimpleNamespace(input_tokens=1000, output_tokens=200),
                                    content=[SimpleNamespace(type="text", text=texte)])
        self.beta = SimpleNamespace(messages=SimpleNamespace(create=self._create))

    def _create(self, **kw):
        self.appels.append(kw)
        return self._rep


def test_nouveau_secteur_cree_le_dossier(tmp_path):
    chemin = nouveau_secteur("cabinet_veto", tmp_path)
    assert chemin == tmp_path / "cabinet_veto"
    for f in ("secteur.yaml", "consigne.md", "juge.md", "questions.yaml"):
        assert (chemin / f).is_file()
    assert charger_secteur("cabinet_veto", tmp_path).nom == "cabinet_veto"  # le modèle rempli par défaut se charge


def test_nouveau_secteur_refuse_existant(tmp_path):
    nouveau_secteur("veto", tmp_path)
    with pytest.raises(ValueError, match="existe déjà"):
        nouveau_secteur("veto", tmp_path)


@pytest.mark.parametrize("nom", ["Veto", "cabinet-veto", "", "a b", "_modele", "../x", "véto"])
def test_nouveau_secteur_refuse_un_nom_invalide(tmp_path, nom):
    with pytest.raises(ValueError, match="nom"):
        nouveau_secteur(nom, tmp_path)


def test_modele_ignore_par_secteurs_disponibles(tmp_path):
    nouveau_secteur("veto", tmp_path)
    (tmp_path / "_modele").mkdir()
    (tmp_path / "_modele" / "secteur.yaml").write_text("titre: x\n", encoding="utf-8")
    assert secteurs_disponibles(tmp_path) == ["veto"]
    assert "_modele" not in secteurs_disponibles()


def test_le_vrai_modele_se_charge():
    assert charger_secteur("_modele").titre


def test_brouillon_jamais_valide(tmp_path):
    s = _secteur_avec_passages(tmp_path)
    client = _Client([_question("b01", ["CT:L1"]), _question("b02", ["CT:L2253-3"], "conflit")])
    qs = brouillon(s, client, 2)
    assert len(qs) == 2 and all(q["valide_par_michael"] is False for q in qs)
    ecrit = yaml.safe_load((s.dossier / "questions_brouillon.yaml").read_text(encoding="utf-8"))
    assert ecrit == qs
    assert not s.questions_yaml.read_text(encoding="utf-8").strip() or yaml.safe_load(
        s.questions_yaml.read_text(encoding="utf-8")) in (None, [])  # questions.yaml du modèle intact
    (appel,) = client.appels
    assert "output_config" in appel and appel["output_config"]["format"]["type"] == "json_schema"
    assert "CT:L2253-3" in appel["messages"][0]["content"]


def test_brouillon_retire_ids_inconnus(tmp_path, caplog):
    s = _secteur_avec_passages(tmp_path)
    client = _Client([_question("b01", ["CT:L1", "CT:INVENTE"]), _question("b02", ["CT:AUSSI_FAUX"], "hors_corpus")])
    with caplog.at_level(logging.WARNING):
        qs = brouillon(s, client, 2)
    assert qs[0]["articles_attendus"] == ["CT:L1"]
    assert qs[1]["articles_attendus"] == []
    assert "CT:INVENTE" in caplog.text and "CT:AUSSI_FAUX" in caplog.text


def test_brouillon_accepte_l_id_de_base_d_un_article_decoupe(tmp_path):
    s = _secteur_avec_passages(tmp_path, ids=("IDCC1619:Art. 6.2#1", "IDCC1619:Art. 6.2#2"))
    qs = brouillon(s, _Client([_question("b01", ["IDCC1619:Art. 6.2"])]), 1)
    assert qs[0]["articles_attendus"] == ["IDCC1619:Art. 6.2"]


def test_mesure_refuse_brouillon(tmp_path):
    ids = ("CT:L1", "CT:L2253-3")
    s = _secteur_avec_passages(tmp_path, ids)
    brouillon(s, _Client([_question("b01", ["CT:L1"])]), 1)
    passages = lire_passages(s.passages_jsonl)
    with pytest.raises(ValueError, match="non validée"):
        charger_jeu(s.dossier / "questions_brouillon.yaml", passages, exiger_validation=True, socle=s.socle)


def test_secteur_sans_passages_refuse_le_brouillon(tmp_path):
    racine = tmp_path / "secteurs"
    nouveau_secteur("vide", racine)
    with pytest.raises(FileNotFoundError):
        brouillon(charger_secteur("vide", racine), _Client([]), 1)


def test_charger_secteur_refuse_nom_ou_dossier_dans_la_fiche(tmp_path):
    nouveau_secteur("x", tmp_path)
    fiche = tmp_path / "x" / "secteur.yaml"
    fiche.write_text(fiche.read_text(encoding="utf-8") + "nom: autre\n", encoding="utf-8")
    with pytest.raises(ValueError, match="nom"):
        charger_secteur("x", tmp_path)


def test_resoudre_seuil_par_defaut_celui_du_secteur():
    s = charger_secteur("cabinet_dentaire")
    assert resoudre_seuil(s, None) == s.seuils["reclasseur"] == 0.5636
    assert resoudre_seuil(s, 0.2) == 0.2
    assert resoudre_seuil(s, 0.0) == 0.0  # explicite : pas de refus avant appel


def test_construire_depuis_les_sources_de_la_fiche(tmp_path):
    racine = tmp_path / "secteurs"
    dossier = nouveau_secteur("doc", racine)
    (dossier / "documents").mkdir()
    (dossier / "documents" / "ri.md").write_text("# Règlement\n\n## Article 1 : Début\nTexte un.\n", encoding="utf-8")
    fiche = yaml.safe_load((dossier / "secteur.yaml").read_text(encoding="utf-8"))
    fiche["niveaux"] = {"reglement_interieur": "règlement intérieur"}
    fiche["socle"] = []
    fiche["sources"] = [{"type": "document", "fichier": "ri.md", "niveau": "reglement_interieur",
                         "titre": "Règlement", "date": date(2026, 11, 26)}]
    (dossier / "secteur.yaml").write_text(yaml.safe_dump(fiche, allow_unicode=True), encoding="utf-8")
    passages = construire(charger_secteur("doc", racine), tmp_path / "brut")
    assert [p.id for p in passages] == ["RI:Article 1"]


def test_construire_refuse_une_source_inconnue_ou_absente(tmp_path):
    racine = tmp_path / "secteurs"
    dossier = nouveau_secteur("zz", racine)
    with pytest.raises(ValueError, match="sources"):
        construire(charger_secteur("zz", racine), tmp_path)  # le modèle n'a pas de sources
    fiche = yaml.safe_load((dossier / "secteur.yaml").read_text(encoding="utf-8"))
    fiche["sources"] = [{"type": "pigeon"}]
    (dossier / "secteur.yaml").write_text(yaml.safe_dump(fiche, allow_unicode=True), encoding="utf-8")
    with pytest.raises(ValueError, match="pigeon"):
        construire(charger_secteur("zz", racine), tmp_path)


def test_le_dentaire_decrit_ses_trois_sources():
    types = [s["type"] for s in charger_secteur("cabinet_dentaire").sources]
    assert types == ["legi", "kali", "document", "document"]


def test_construire_un_code_de_l_archive_legi(tmp_path):
    # Source « legi_dila » : un code pris dans l'archive LEGI de la DILA ; déjà extrait, rien n'est téléchargé.
    import shutil
    racine = tmp_path / "secteurs"
    dossier = nouveau_secteur("conso", racine)
    brut = tmp_path / "brut"
    shutil.copytree(Path(__file__).parent / "fixtures" / "legi",
                    brut / "dila_legi" / "extrait_LEGITEXT000006069565_legi")
    fiche = yaml.safe_load((dossier / "secteur.yaml").read_text(encoding="utf-8"))
    fiche["niveaux"] = {"loi": "loi"}
    fiche["socle"] = []
    fiche["sources"] = [{"type": "legi_dila", "url": "https://exemple.invalid/legi.tar.gz",
                         "legitext": "LEGITEXT000006069565", "code": "CC", "titre": "Code de la consommation",
                         "themes": {"retractation": ["L221-18:L221-29"]}, "date": date(2026, 11, 8)}]
    (dossier / "secteur.yaml").write_text(yaml.safe_dump(fiche, allow_unicode=True), encoding="utf-8")
    passages = construire(charger_secteur("conso", racine), brut, recuperer=_jamais)
    assert [p.id for p in passages] == ["CC:L221-18", "CC:L221-29"]
    assert passages[0].date_version == date(2026, 11, 8)


def _jamais(url, chemin):
    raise AssertionError(f"téléchargement inattendu : {url}")


LEGITEXT = "LEGITEXT000006069565"


def _archive_legi(chemin: Path) -> None:
    """Petite archive LEGI faite des fichiers de tests/fixtures/legi, rangés comme dans le vrai dump."""
    import tarfile
    source = Path(__file__).parent / "fixtures" / "legi"
    with tarfile.open(chemin, "w:gz") as tar:
        for f in sorted(source.rglob("*.xml")):
            tar.add(f, arcname=f"legi/global/code_en_vigueur/{LEGITEXT}/{f.relative_to(source).as_posix()}")


class _FauxTelechargeur:
    """Remplace urlretrieve : écrit une petite archive au chemin demandé et note les appels."""

    def __init__(self):
        self.appels = []

    def __call__(self, url, chemin):
        chemin = Path(chemin)
        assert chemin.name.endswith(".part") and not chemin.with_name(chemin.name[:-5]).exists()
        self.appels.append((url, chemin.name))
        _archive_legi(chemin)


def _secteur_conso(tmp_path, url):
    racine = tmp_path / "secteurs"
    dossier = racine / "conso"
    if not dossier.exists():
        nouveau_secteur("conso", racine)
    fiche = yaml.safe_load((dossier / "secteur.yaml").read_text(encoding="utf-8"))
    fiche.update(niveaux={"loi": "loi"}, socle=[], sources=[
        {"type": "legi_dila", "url": url, "legitext": LEGITEXT, "code": "CC", "titre": "Code de la consommation",
         "themes": {"retractation": ["L221-18:L221-29"]}, "date": date(2026, 11, 8)}])
    (dossier / "secteur.yaml").write_text(yaml.safe_dump(fiche, allow_unicode=True), encoding="utf-8")
    return charger_secteur("conso", racine)


def test_archive_nommee_d_apres_l_url_et_rafraichie_quand_l_url_change(tmp_path):
    brut = tmp_path / "brut"
    faux = _FauxTelechargeur()
    url1 = "https://exemple.invalid/LEGI/Freemium_legi_global_20261108-140000.tar.gz"
    passages = construire(_secteur_conso(tmp_path, url1), brut, recuperer=faux)
    assert [p.id for p in passages] == ["CC:L221-18", "CC:L221-29"]
    assert faux.appels == [(url1, "Freemium_legi_global_20261108-140000.tar.gz.part")]
    assert sorted(f.name for f in (brut / "dila_legi").iterdir()) == [
        "Freemium_legi_global_20261108-140000.tar.gz", f"extrait_{LEGITEXT}_Freemium_legi_global_20261108-140000"]
    construire(_secteur_conso(tmp_path, url1), brut, recuperer=faux)  # même URL : rien de retéléchargé
    assert len(faux.appels) == 1
    url2 = "https://exemple.invalid/LEGI/Freemium_legi_global_20261215-140000.tar.gz"
    construire(_secteur_conso(tmp_path, url2), brut, recuperer=faux)  # nouvelle URL : nouvelle archive et extrait
    assert faux.appels[1] == (url2, "Freemium_legi_global_20261215-140000.tar.gz.part")
    assert (brut / "dila_legi" / f"extrait_{LEGITEXT}_Freemium_legi_global_20261215-140000").is_dir()
    assert not list(brut.rglob("*.part"))


def test_telechargement_coupe_ne_laisse_rien_sous_le_nom_final(tmp_path):
    from scripts.construire_corpus import telecharger

    def coupe(url, chemin):
        Path(chemin).write_bytes(b"debut")
        raise OSError("connexion perdue")

    dest = tmp_path / "a.tar.gz"
    with pytest.raises(OSError):
        telecharger("https://exemple.invalid/a.tar.gz", dest, coupe)
    assert not dest.exists() and not (tmp_path / "a.tar.gz.part").exists()


def test_extraction_interrompue_reprise_proprement(tmp_path):
    from scripts.construire_corpus import extraire
    archive = tmp_path / "legi.tar.gz"
    _archive_legi(archive)
    dest = tmp_path / "extrait"

    def plante(archive, cle, dossier):
        (dossier / "article").mkdir(parents=True)
        raise OSError("disque plein")

    with pytest.raises(OSError):
        extraire(plante, archive, LEGITEXT, dest)
    assert not dest.exists()  # l'extrait incomplet reste sous « extrait.part »
    from assistant_rh.corpus.legi import extraire_code
    extraire(extraire_code, archive, LEGITEXT, dest)
    assert dest.is_dir() and list(dest.rglob("*.xml")) and not (tmp_path / "extrait.part").exists()


def test_chemins_source_kali_et_legi(tmp_path):
    from scripts.construire_corpus import chemins_source
    kali = {"type": "kali", "idcc": "1619",
            "url": "https://echanges.dila.gouv.fr/OPENDATA/KALI/Freemium_kali_global_20261108-140000.tar.gz"}
    assert chemins_source(kali, tmp_path) == (
        tmp_path / "dila" / "Freemium_kali_global_20261108-140000.tar.gz",
        tmp_path / "dila" / "extrait_1619_Freemium_kali_global_20261108-140000")
    legi = {"type": "legi", "url": "https://exemple.invalid/data/LEGITEXT000006072050.json"}
    assert chemins_source(legi, tmp_path) == (tmp_path / "legi" / "LEGITEXT000006072050.json", None)


def test_consigne_du_brouillon_tiree_du_secteur():
    dentaire = consigne(charger_secteur("cabinet_dentaire"), 40)
    assert "« Cabinet dentaire · RH »" in dentaire and "CT:L1321-3" in dentaire and "assistant RH" not in dentaire
    boutique = consigne(charger_secteur("boutique_en_ligne"), 40)
    assert "CC:L221-29" in boutique and "L2253-3" not in boutique and "L1321-3" not in boutique


def test_consigne_du_brouillon_sans_socle(tmp_path):
    s = _secteur_avec_passages(tmp_path).model_copy(update={"socle": []})
    texte = consigne(s, 2)
    assert "le passage qui tranche doit figurer" in texte and "socle" not in texte
