"""Fiche d'un secteur (`secteurs/<nom>/`) : chargement, contrôles, et le dentaire identique à la version 1."""

from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from assistant_rh.corpus.stockage import lire_passages
from assistant_rh.secteur import charger_secteur, secteurs_disponibles, verifier_secteur

FIX = Path(__file__).parent / "fixtures"


def _fiche(dossier: Path, **changements) -> Path:
    """Un secteur minimal valide dans `dossier`, avec les champs de `changements` remplacés."""
    dossier.mkdir(parents=True, exist_ok=True)
    fiche = {"titre": "Essai · RH", "description": "Un secteur d'essai.",
             "niveaux": {"loi": "loi", "convention": "convention collective"},
             "socle": ["CT:L2253-1"], "seuils": {"reclasseur": 0.5}, "exemples": ["Une question ?"],
             "message_refus": "Je ne sais pas."}
    fiche.update(changements)
    (dossier / "secteur.yaml").write_text(yaml.safe_dump(fiche, allow_unicode=True), encoding="utf-8")
    (dossier / "consigne.md").write_text("Réponds. Sinon {BALISE_REFUS}.\n", encoding="utf-8")
    (dossier / "juge.md").write_text("Règles de priorité.\n", encoding="utf-8")
    return dossier


def test_charge_le_dentaire():
    s = charger_secteur("cabinet_dentaire")
    assert s.nom == "cabinet_dentaire"
    assert s.seuils == {"reclasseur": 0.5636}
    assert s.socle[0] == "CT:L2253-1"
    assert "[REFUS]" in s.consigne and "{" not in s.consigne
    assert s.passages_jsonl.exists()


def test_consigne_identique_a_la_v1():
    # Texte de CONSIGNE lu dans `git show c47f60b:src/assistant_rh/reponse/consigne.py` : même consigne,
    # donc mêmes clés de cache pour les réponses déjà payées. Une règle 7 (« citer aussi les conclusions ») a été
    # essayée puis retirée le 30/11/2026 : elle faisait reculer les réponses (voir DECISIONS.md, tâche 8).
    assert charger_secteur("cabinet_dentaire").consigne == (FIX / "consigne_v1.txt").read_text(encoding="utf-8")


@pytest.mark.parametrize("nom", ["cabinet_dentaire", "boutique_en_ligne"])
def test_aucune_consigne_n_a_la_regle_7_retiree(nom):
    consigne = charger_secteur(nom).consigne
    assert not any(ligne.startswith("7.") for ligne in consigne.splitlines())
    assert "même si elle reprend une phrase précédente" not in consigne


def test_message_refus_identique_a_la_v1():
    assert charger_secteur("cabinet_dentaire").message_refus == (
        "Ce point n'est pas couvert par mes documents (Code du travail, convention des cabinets dentaires, "
        "documents du cabinet). Je préfère ne pas répondre plutôt que risquer une erreur.")


def test_dentaire_coherent_avec_ses_passages():
    s = charger_secteur("cabinet_dentaire")
    verifier_secteur(s, lire_passages(s.passages_jsonl))  # ne lève rien


def test_socle_absent_leve_une_erreur(tmp_path):
    s = charger_secteur("essai", racine=_fiche(tmp_path / "essai", socle=["CT:INEXISTANT"]).parent)
    passages = lire_passages(charger_secteur("cabinet_dentaire").passages_jsonl)
    with pytest.raises(ValueError, match="CT:INEXISTANT"):
        verifier_secteur(s, passages)


def test_niveau_d_un_passage_absent_de_la_fiche_leve_une_erreur(tmp_path):
    s = charger_secteur("essai", racine=_fiche(tmp_path / "essai").parent)
    passages = lire_passages(charger_secteur("cabinet_dentaire").passages_jsonl)  # contient accord_entreprise
    with pytest.raises(ValueError, match="accord_entreprise"):
        verifier_secteur(s, passages)


def test_niveau_inconnu_leve_une_erreur(tmp_path):
    _fiche(tmp_path / "essai", niveaux={"decret": "Décret"})
    with pytest.raises(ValidationError):
        charger_secteur("essai", racine=tmp_path)


def test_fichier_manquant(tmp_path):
    (_fiche(tmp_path / "essai") / "consigne.md").unlink()
    with pytest.raises(FileNotFoundError, match="consigne.md"):
        charger_secteur("essai", racine=tmp_path)


def test_secteur_absent(tmp_path):
    with pytest.raises(FileNotFoundError, match="secteur.yaml"):
        charger_secteur("inconnu", racine=tmp_path)


def test_secteurs_disponibles():
    assert secteurs_disponibles() == ["boutique_en_ligne", "cabinet_dentaire"]


def test_boutique_coherente_avec_ses_passages():
    s = charger_secteur("boutique_en_ligne")
    passages = lire_passages(s.passages_jsonl)
    verifier_secteur(s, passages)  # ne lève rien
    assert 150 <= len(passages) <= 300
    assert {p.niveau for p in passages} == {"loi", "contrat", "document_interne"}
    assert all(p.id.split(":")[0] in ("CC", "CGV", "GUIDE") for p in passages)
    lois = [p for p in passages if p.niveau == "loi"]
    assert all(p.url and p.url.startswith("https://www.legifrance.gouv.fr/") for p in lois)
    assert all(p.invente for p in passages if p.niveau != "loi")
    assert all(p.titre_texte.endswith("(boutique inventée pour la démo)") for p in passages if p.invente)
    # « les CGV engagent la boutique avant le guide » et l'ordre public de L121-17 sont aussi dans le socle
    assert {"CGV:Article 1", "CC:L121-18"} <= set(s.socle)
    cgv1 = next(p for p in passages if p.id == "CGV:Article 1")
    assert "prévalent" in cgv1.texte and "consignes internes du service client" in cgv1.texte
    assert "consommation" in s.presentation_juge and "boutique inventée" in s.consigne


def test_la_boutique_interdit_les_raccourcis_de_priorite():
    s = charger_secteur("boutique_en_ligne")
    for texte in (s.consigne, s.consigne_juge):
        assert "le plus favorable l'emporte toujours" in texte and "les CGV s'appliquent toujours" in texte


def test_secteurs_disponibles_ignore_les_dossiers_sans_fiche(tmp_path):
    _fiche(tmp_path / "b")
    _fiche(tmp_path / "a")
    (tmp_path / "vide").mkdir()
    assert secteurs_disponibles(tmp_path) == ["a", "b"]


def test_chemins_du_secteur():
    s = charger_secteur("cabinet_dentaire")
    assert s.index_dir == s.dossier / "index" and s.exemples_json == s.dossier / "exemples.json"
    assert s.questions_yaml.exists() and s.resultats_md.exists() and s.resultats_dir.is_dir()


def test_articles_lies_vides_par_defaut_pour_le_dentaire():
    assert charger_secteur("cabinet_dentaire").articles_lies == {}


def test_articles_lies_essayes_puis_retires_de_la_boutique():
    # Essayés le 30/11/2026 puis non retenus (DECISIONS.md de la boutique) : la fiche n'en a plus.
    s = charger_secteur("boutique_en_ligne")
    assert s.articles_lies == {} and s.max_articles_lies == 0
    verifier_secteur(s, lire_passages(s.passages_jsonl))  # ne lève rien


def test_table_ciblee_de_la_boutique_reste_valide(tmp_path):
    # La table essayée (DECISIONS.md) passe le contrôle des ids sur les passages de la boutique.
    boutique = charger_secteur("boutique_en_ligne")
    table = {"CGV:Article 9": ["CC:L221-18"], "CGV:Article 8": ["CC:L216-5", "CC:R212-1"],
             "GUIDE:Article 12": ["CC:L221-28"]}
    s = boutique.model_copy(update={"articles_lies": table, "max_articles_lies": 4})
    verifier_secteur(s, lire_passages(boutique.passages_jsonl))


def test_article_lie_inconnu_leve_une_erreur(tmp_path):
    dentaire = charger_secteur("cabinet_dentaire")
    niveaux = {"loi": "loi", "convention": "convention", "accord_entreprise": "accord",
               "reglement_interieur": "règlement"}
    passages = lire_passages(dentaire.passages_jsonl)
    s = charger_secteur("essai", racine=_fiche(tmp_path / "essai", niveaux=niveaux,
                                               articles_lies={"RI:Article 1": ["CT:L1321-3", "CT:INCONNU"]}).parent)
    with pytest.raises(ValueError, match="CT:INCONNU"):
        verifier_secteur(s, passages)
    s = charger_secteur("essai", racine=_fiche(tmp_path / "essai", niveaux=niveaux,
                                               articles_lies={"RI:PASLA": ["CT:L1321-3"]}).parent)
    with pytest.raises(ValueError, match="RI:PASLA"):
        verifier_secteur(s, passages)


def test_plafond_d_articles_lies_dans_la_fiche():
    assert charger_secteur("cabinet_dentaire").max_articles_lies == 0  # 0 = pas de plafond (et pas de liens)
    s = charger_secteur("boutique_en_ligne").model_copy(update={"max_articles_lies": 4})
    assert s.max_articles_lies == 4


def test_placeholder_de_la_fiche_ou_neutre_par_defaut(tmp_path):
    from assistant_rh.secteur import PLACEHOLDER_DEFAUT
    assert charger_secteur("cabinet_dentaire").placeholder == "Combien de jours de congé pour un mariage ?"
    assert "mariage" not in charger_secteur("boutique_en_ligne").placeholder
    _fiche(tmp_path / "sans")
    assert charger_secteur("sans", tmp_path).placeholder == PLACEHOLDER_DEFAUT
    _fiche(tmp_path / "avec", placeholder="Une question de vétérinaire ?")
    assert charger_secteur("avec", tmp_path).placeholder == "Une question de vétérinaire ?"
