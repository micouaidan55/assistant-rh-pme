import json
from datetime import datetime

import anthropic
import httpx

from app.plafond import PARIS, Plafond, poser_question
from assistant_rh.config import QUESTION_MAX
from assistant_rh.pipeline import ServiceIndisponible


def _a_10h():
    return datetime(2026, 12, 1, 10, tzinfo=PARIS)


class FauxAssistant:
    def __init__(self, erreur=None):
        self.erreur = erreur
        self.questions = []

    def repondre(self, question):
        self.questions.append(question)
        if self.erreur:
            raise self.erreur
        return "réponse"


def test_plafond_bloque_au_dela_de_la_limite(tmp_path):
    p = Plafond(tmp_path / "c.json", 2, _a_10h)
    p.compter(); p.compter()
    assert p.peut_poser() is False


def test_plafond_laisse_poser_sous_la_limite(tmp_path):
    p = Plafond(tmp_path / "c.json", 2, _a_10h)
    p.compter()
    assert p.peut_poser() is True


def test_plafond_repart_a_zero_le_lendemain_heure_de_paris(tmp_path):
    t = [datetime(2026, 12, 1, 23, 30, tzinfo=PARIS)]
    p = Plafond(tmp_path / "c.json", 1, lambda: t[0]); p.compter()
    t[0] = datetime(2026, 12, 2, 0, 5, tzinfo=PARIS)
    assert p.peut_poser() is True


def test_plafond_suit_le_jour_de_paris_et_pas_utc(tmp_path):
    from zoneinfo import ZoneInfo
    utc = ZoneInfo("UTC")
    t = [datetime(2026, 12, 1, 22, 30, tzinfo=utc)]  # 23 h 30 à Paris, le 1er
    p = Plafond(tmp_path / "c.json", 1, lambda: t[0]); p.compter()
    t[0] = datetime(2026, 12, 1, 23, 5, tzinfo=utc)  # 0 h 05 à Paris, le 2 : nouveau jour
    assert p.peut_poser() is True


def test_compteur_garde_dans_un_fichier_entre_deux_instances(tmp_path):
    Plafond(tmp_path / "c.json", 2, _a_10h).compter()
    Plafond(tmp_path / "c.json", 2, _a_10h).compter()
    assert Plafond(tmp_path / "c.json", 2, _a_10h).peut_poser() is False
    assert json.loads((tmp_path / "c.json").read_text()) == {"2026-12-01": 2}


def test_fichier_absent_ou_abime_repart_de_zero(tmp_path):
    chemin = tmp_path / "sous" / "c.json"
    assert Plafond(chemin, 1, _a_10h).peut_poser() is True
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text("pas du json")
    p = Plafond(chemin, 1, _a_10h)
    assert p.peut_poser() is True
    p.compter()
    assert p.peut_poser() is False


def test_question_posee_est_comptee(tmp_path):
    p = Plafond(tmp_path / "c.json", 1, _a_10h)
    a = FauxAssistant()
    reponse, message = poser_question("  Combien de jours ?  ", lambda: a, p)
    assert reponse == "réponse" and message is None
    assert a.questions == ["Combien de jours ?"]
    assert p.peut_poser() is False


def test_question_en_panne_non_comptee(tmp_path):
    p = Plafond(tmp_path / "c.json", 1, _a_10h)
    reponse, message = poser_question("Combien de jours ?", lambda: FauxAssistant(ServiceIndisponible("réseau")), p)
    assert reponse is None and "ne répond pas" in message
    assert p.peut_poser() is True


def test_erreur_de_l_api_non_comptee_et_message_simple(tmp_path):
    p = Plafond(tmp_path / "c.json", 1, _a_10h)
    requete = httpx.Request("POST", "https://api.anthropic.com/v1/messages")
    erreur = anthropic.BadRequestError("mauvaise requête", response=httpx.Response(400, request=requete), body=None)
    reponse, message = poser_question("Combien de jours ?", lambda: FauxAssistant(erreur), p)
    assert reponse is None and "ne répond pas" in message
    assert "400" not in message  # pas de détail technique
    assert p.peut_poser() is True


def test_assistant_impossible_a_charger_non_compte(tmp_path):
    p = Plafond(tmp_path / "c.json", 1, _a_10h)

    def charger():
        raise ServiceIndisponible("ANTHROPIC_API_KEY absente")

    reponse, message = poser_question("Combien de jours ?", charger, p)
    assert reponse is None and "ne répond pas" in message
    assert "API_KEY" not in message
    assert p.peut_poser() is True


def test_question_vide_ou_trop_longue_non_comptee_sans_appel(tmp_path):
    p = Plafond(tmp_path / "c.json", 1, _a_10h)
    a = FauxAssistant()
    for question, attendu in (("   ", "Écrivez"), ("x" * (QUESTION_MAX + 1), "trop longue")):
        reponse, message = poser_question(question, lambda: a, p)
        assert reponse is None and attendu in message
    assert a.questions == []
    assert p.peut_poser() is True


def test_plafond_atteint_pas_d_appel(tmp_path):
    p = Plafond(tmp_path / "c.json", 1, _a_10h)
    p.compter()
    a = FauxAssistant()
    reponse, message = poser_question("Combien de jours ?", lambda: a, p)
    assert reponse is None and "limite" in message.lower() and "exemples" in message
    assert a.questions == []


def test_index_absent_au_chargement_traite_comme_une_panne(tmp_path):
    p = Plafond(tmp_path / "c.json", 1, _a_10h)

    def charger():
        raise FileNotFoundError("Index absent : secteurs/cabinet_dentaire/index/vecteurs.npy")

    reponse, message = poser_question("Combien de jours ?", charger, p)
    assert reponse is None and "ne répond pas" in message
    assert p.peut_poser() is True


def test_reponse_payee_gardee_meme_si_le_compteur_ne_s_ecrit_pas(tmp_path, monkeypatch):
    p = Plafond(tmp_path / "c.json", 1, _a_10h)

    def compter_en_panne():
        raise OSError("disque plein")

    monkeypatch.setattr(p, "compter", compter_en_panne)
    reponse, message = poser_question("Combien de jours ?", lambda: FauxAssistant(), p)
    assert reponse == "réponse" and message is None


class _VerrouEspion:
    def __init__(self):
        self.pris = 0
        self.tenu = False

    def __enter__(self):
        self.pris += 1
        self.tenu = True

    def __exit__(self, *a):
        self.tenu = False


def test_peut_poser_lit_le_compteur_sous_le_verrou(tmp_path, monkeypatch):
    from app import plafond as module
    espion = _VerrouEspion()
    monkeypatch.setattr(module, "_VERROU", espion)
    p = Plafond(tmp_path / "c.json", 2, _a_10h)
    lu_sous_verrou = []
    lire = p._lire
    monkeypatch.setattr(p, "_lire", lambda: (lu_sous_verrou.append(espion.tenu), lire())[1])
    assert p.peut_poser() is True
    assert espion.pris == 1 and lu_sous_verrou == [True]
