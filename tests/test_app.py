import json
from datetime import datetime
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from app.plafond import PARIS
from assistant_rh.config import PLAFOND_QUESTIONS_JOUR
from assistant_rh.pipeline import ServiceIndisponible
from assistant_rh.secteur import charger_secteur
from tests.reponses_faites import reponse_conflit, reponse_refus

DENTAIRE = charger_secteur("cabinet_dentaire")
EXEMPLES = DENTAIRE.exemples
APP = str(Path(__file__).resolve().parent.parent / "app" / "main.py")


class FauxAssistant:
    def __init__(self, reponse=None, erreur=None):
        self.reponse = reponse or reponse_conflit()
        self.erreur = erreur
        self.questions = []

    def repondre(self, question):
        self.questions.append(question)
        if self.erreur:
            raise self.erreur
        return self.reponse


@pytest.fixture
def env(tmp_path, monkeypatch):
    exemples = tmp_path / "exemples.json"
    reponses = [reponse_conflit(), reponse_conflit(), reponse_refus(), reponse_conflit(), reponse_conflit()]
    exemples.write_text(json.dumps({"exemples": [{"question": q, "reponse": r.model_dump(mode="json")}
                                                 for q, r in zip(EXEMPLES, reponses)]}), encoding="utf-8")
    monkeypatch.setenv("ASSISTANT_RH_EXEMPLES", str(exemples))
    monkeypatch.setenv("ASSISTANT_RH_COMPTEUR_DIR", str(tmp_path / "compteur"))
    return tmp_path


def _lancer(assistant=None) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=60)
    at.session_state["assistant"] = assistant or FauxAssistant()
    at.run()
    assert not at.exception, at.exception
    return at


def _textes(at) -> str:
    morceaux = [e.value for liste in (at.markdown, at.caption, at.warning, at.info, at.error) for e in liste]
    morceaux += [e.label for e in at.expander]
    return "\n".join(str(m) for m in morceaux)


def _plafond_atteint(tmp_path):
    jour = datetime.now(PARIS).date().isoformat()
    (tmp_path / "compteur").mkdir(exist_ok=True)
    (tmp_path / "compteur" / "compteur.json").write_text(json.dumps({jour: PLAFOND_QUESTIONS_JOUR}))


def _bouton(at, debut):
    return next(b for b in at.button if b.label.startswith(debut))


def test_quatre_onglets_et_cinq_exemples(env):
    at = _lancer()
    assert [t.label for t in at.tabs] == ["Poser une question", "Évaluation", "Coûts",
                                          "Ce que chaque brique apporte"]
    for q in EXEMPLES:
        assert any(b.label == q for b in at.button)


def test_exemples_servis_sans_appel_meme_plafond_atteint(env):
    _plafond_atteint(env)
    faux = FauxAssistant()
    at = _lancer(faux)
    for q in EXEMPLES:
        _bouton(at, q).click().run()
        assert not at.exception
    assert faux.questions == []
    assert "préparée à l'avance" in _textes(at)


def test_question_libre_appelle_l_assistant_et_compte(env):
    faux = FauxAssistant()
    at = _lancer(faux)
    at.text_area(key="question").input("Combien de jours pour un Pacs ?")
    _bouton(at, "Demander").click().run()
    assert not at.exception
    assert faux.questions == ["Combien de jours pour un Pacs ?"]
    compteur = json.loads((env / "compteur" / "compteur.json").read_text())
    assert list(compteur.values()) == [1]
    assert "0,018 $" in _textes(at)


def test_question_libre_bloquee_quand_plafond_atteint(env):
    _plafond_atteint(env)
    faux = FauxAssistant()
    at = _lancer(faux)
    at.text_area(key="question").input("Combien de jours pour un Pacs ?")
    _bouton(at, "Demander").click().run()
    assert faux.questions == []
    assert any("limite" in w.value.lower() for w in at.warning)


def test_panne_message_simple(env):
    at = _lancer(FauxAssistant(erreur=ServiceIndisponible("ANTHROPIC_API_KEY absente")))
    at.text_area(key="question").input("Combien de jours pour un Pacs ?")
    _bouton(at, "Demander").click().run()
    assert not at.exception
    assert any("ne répond pas" in e.value for e in at.error)
    assert "API_KEY" not in _textes(at)


def test_avertissement_et_date_toujours_affiches(env):
    at = _lancer()
    assert "pas un conseil juridique" in _textes(at) and "08/11/2026" in _textes(at)
    _bouton(at, EXEMPLES[0]).click().run()
    avertissements = [t for t in _textes(at).split("\n") if "pas un conseil juridique" in t]
    assert len(avertissements) >= 2  # en haut de la page et sous la réponse


def test_reponse_numerotee_et_sources_a_droite(env):
    at = _lancer()
    _bouton(at, EXEMPLES[0]).click().run()
    textes = _textes(at)
    assert "[1]" in textes and "[3]" in textes
    labels = [e.label for e in at.expander if e.label != "Sous le capot"]  # le volet est à gauche
    assert labels[0].startswith("[1]") and labels[2].startswith("[3]")
    assert any(l.startswith("Autres textes consultés") for l in labels)
    assert "<mark>" in textes
    assert "sans-source" in textes


def test_document_invente_marque_dans_les_sources(env):
    at = _lancer()
    _bouton(at, EXEMPLES[0]).click().run()
    source_accord = next(e for e in at.expander if e.label.startswith("[1]"))
    assert "document inventé" in source_accord.label
    assert "Cabinet dentaire des Tilleuls" in source_accord.label


def test_refus_dans_un_encadre_avec_ce_qui_a_ete_cherche(env):
    at = _lancer()
    _bouton(at, EXEMPLES[2]).click().run()
    encadre = "\n".join(w.value for w in at.warning if "pas couvert" in w.value)
    assert "L3141-3" in encadre and "Article 7" in encadre


def test_onglets_evaluation_et_couts_lus_depuis_les_resultats(env):
    textes = _textes(_lancer())
    assert "Claude Sonnet 5.5" in textes
    # relecture humaine : l'onglet suit l'état écrit dans secteurs/cabinet_dentaire/RESULTATS.md
    from app.resultats import relecture_en_attente
    attendu = "en attente" if relecture_en_attente(DENTAIRE.resultats_md) else "faite (voir"
    assert attendu in textes
    tableaux = " ".join(df.value.to_csv() for df in _lancer().dataframe)
    assert "Bon article retrouvé" in tableaux
    # Sonnet mesuré en version 2 (30/11), Opus et Haiku en version 1 (26/11) : l'onglet le dit, colonnes comprises
    assert ("Versions mesurées : Claude Sonnet 5.5 (effort bas) : version 2, 30/11/2026 ; Claude Opus 5.5 (effort bas) "
            "et Claude Haiku 5.5 (effort bas) : version 1, 26/11/2026, non remesurés.") in textes
    assert "pas à moteur égal" in textes
    assert "Claude Sonnet 5.5 (effort bas) · version 2 (30/11/2026)" in tableaux
    assert "Claude Opus 5.5 (effort bas) · version 1 (26/11/2026)" in tableaux
    assert "puis à celle de la version 2, sans réglage dessus" in textes
    assert "n'a servi qu'à la mesure finale" not in textes


def test_pied_de_page_source_et_licence(env):
    textes = _textes(_lancer())
    assert "Source : DILA / Légifrance, Licence Ouverte / Open Licence 2.0 (Etalab)" in textes
    assert "https://www.etalab.gouv.fr/licence-ouverte-open-licence/" in textes
    assert "textes redécoupés par article" in textes


def test_onglet_couts_ne_promet_pas_un_cout_borne(env):
    textes = _textes(_lancer())
    assert "au plus environ" not in textes
    assert "tant que le service ne redémarre pas" in textes


# --- Deux secteurs de test (A et B) dans tmp_path, via ASSISTANT_RH_SECTEURS ---

QUESTIONS_A = [f"Question A numéro {i} ?" for i in range(5)]
QUESTIONS_B = [f"Question B numéro {i} ?" for i in range(5)]


def _secteur_test(racine, nom, titre, questions):
    import yaml
    from assistant_rh.corpus.stockage import ecrire_passages
    from tests.reponses_faites import passage
    d = racine / nom
    d.mkdir(parents=True)
    fiche = {"titre": titre, "description": f"Secteur d'essai {nom}.",
             "niveaux": {"loi": "loi", "accord_entreprise": "accord d'entreprise", "convention": "convention",
                         "contrat": "contrat"},
             "socle": [], "seuils": {}, "exemples": questions, "message_refus": "Je ne sais pas."}
    (d / "secteur.yaml").write_text(yaml.safe_dump(fiche, allow_unicode=True), encoding="utf-8")
    (d / "consigne.md").write_text("Réponds.\n", encoding="utf-8")
    (d / "juge.md").write_text("Règles.\n", encoding="utf-8")
    ecrire_passages([passage("CT:L3142-4"), passage("AE:Article 6")], d / "passages.jsonl")
    (d / "exemples.json").write_text(json.dumps({"exemples": [
        {"question": q, "reponse": reponse_conflit().model_dump(mode="json")} for q in questions]}), encoding="utf-8")


@pytest.fixture
def deux(tmp_path, monkeypatch):
    racine = tmp_path / "secteurs"
    _secteur_test(racine, "a_essai", "Secteur A · essai", QUESTIONS_A)
    _secteur_test(racine, "b_essai", "Secteur B · essai", QUESTIONS_B)
    monkeypatch.setenv("ASSISTANT_RH_SECTEURS", str(racine))
    monkeypatch.delenv("ASSISTANT_RH_EXEMPLES", raising=False)
    monkeypatch.setenv("ASSISTANT_RH_COMPTEUR_DIR", str(tmp_path / "compteur"))
    return tmp_path


def _boutons_exemples(at):
    return [b.label for b in at.button if b.key and b.key.startswith("exemple-")]


def test_titre_neutre(env):
    at = _lancer()
    assert at.title[0].value == "Un RAG fiable, deux secteurs"


def test_selecteur_deux_secteurs(deux):
    at = _lancer()
    assert at.radio(key="secteur").options == ["Secteur A · essai", "Secteur B · essai"]


def test_changer_de_secteur_change_les_exemples(deux):
    at = _lancer()
    assert _boutons_exemples(at) == QUESTIONS_A
    _bouton(at, QUESTIONS_A[0]).click().run()
    assert any(s.value == "Réponse" for s in at.subheader)
    at.radio(key="secteur").set_value("Secteur B · essai").run()
    assert not at.exception
    assert _boutons_exemples(at) == QUESTIONS_B
    assert not any(s.value == "Réponse" for s in at.subheader)
    assert QUESTIONS_A[0] not in _textes(at)


def test_evaluation_sans_resultats_mesures_a_venir(deux):
    at = _lancer()
    assert "mesures à venir" in _textes(at).lower()


def test_exemple_sans_trace(env):
    at = _lancer()
    _bouton(at, EXEMPLES[0]).click().run()
    assert not at.exception
    assert any(e.label == "Sous le capot" for e in at.expander)
    assert "détail non disponible pour cette réponse" in _textes(at)


def test_reponse_avec_trace_montre_les_etapes(env):
    from assistant_rh.modeles import Trace
    r = reponse_conflit()
    r.trace = Trace(seuil=0.5636, note_max=0.7, appel_modele=True, consigne="Réponds.", nb_candidats_reclassement=20)
    at = _lancer(FauxAssistant(reponse=r))
    at.text_area(key="question").input("Combien de jours pour un Pacs ?")
    _bouton(at, "Demander").click().run()
    assert not at.exception
    textes = _textes(at)
    assert "On cherche d'abord les mots exacts" in textes and "0,56" in textes


def test_plafond_commun(deux):
    _plafond_atteint(deux)
    faux = FauxAssistant()
    at = _lancer(faux)
    for titre in ["Secteur A · essai", "Secteur B · essai"]:
        at.radio(key="secteur").set_value(titre).run()
        at.text_area(key="question").input("Combien de jours pour un Pacs ?")
        _bouton(at, "Demander").click().run()
        assert any("limite" in w.value.lower() for w in at.warning), titre
    assert faux.questions == []


def test_boutique_relecture_humaine_faite(env):
    from app.resultats import relecture_en_attente
    boutique = charger_secteur("boutique_en_ligne")
    assert not relecture_en_attente(boutique.resultats_md)
    at = _lancer()
    at.radio(key="secteur").set_value(boutique.titre).run()
    assert not at.exception
    textes = _textes(at)
    assert "faite (voir `secteurs/boutique_en_ligne/RESULTATS.md`)" in textes
    assert "**en attente**" not in textes


def _briques_essai(racine):
    """Fichier de résultats des briques pour le secteur A (complet contre une variante sans effet)."""
    mesures = {"article_retrouve": 0.5, "n_article_retrouve": 4}
    d = racine / "secteurs" / "a_essai" / "resultats"
    d.mkdir(parents=True)
    (d / "briques_recherche_test_2026-11-30.json").write_text(json.dumps({
        "secteur": "a_essai", "jeu": "test", "genre": "recherche", "complet": mesures,
        "variantes": [{"cle": "sans_socle", "brique": "socle", "nom": "Sans socle de hiérarchie",
                       "mesures": mesures}]}), encoding="utf-8")


def test_onglet_briques(deux):
    _briques_essai(deux)
    at = _lancer()
    assert at.tabs[3].label == "Ce que chaque brique apporte"
    textes = _textes(at)
    assert "n'apporte rien de mesurable sur ce secteur" in textes
    assert "2 sur 4" in " ".join(df.value.to_csv() for df in at.dataframe)
    assert "effectifs sont petits" in textes
    at.radio(key="secteur").set_value("Secteur B · essai").run()
    assert "pas encore mesuré" in _textes(at)


def test_placeholder_vient_du_secteur(env):
    at = _lancer()
    assert at.text_area(key="question").placeholder == DENTAIRE.placeholder


def test_sous_le_capot_libelles_du_secteur(env):
    from assistant_rh.modeles import Trace
    r = reponse_conflit()
    r.trace = Trace(seuil=0.5636, note_max=0.7, appel_modele=True, consigne="Réponds.", nb_candidats_reclassement=20,
                    socle_ajoute=["CT:L2253-3"], raison_socle="passages de 2 niveaux : accord_entreprise, convention")
    at = _lancer(FauxAssistant(reponse=r))
    at.text_area(key="question").input("Combien de jours pour un Pacs ?")
    _bouton(at, "Demander").click().run()
    textes = _textes(at)
    assert "passages de 2 niveaux : accord d'entreprise, convention collective" in textes
    assert "accord_entreprise" not in textes
