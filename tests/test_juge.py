import json
from types import SimpleNamespace

from assistant_rh.config import MODELE_JUGE
from assistant_rh.modeles import Citation, Reponse
from evals.jeu import QuestionEval
from pathlib import Path

from assistant_rh.secteur import charger_secteur
from evals.juge import Jugement, SCHEMA_JUGEMENT, consigne_juge, juger, message_juge

DENTAIRE = charger_secteur("cabinet_dentaire")
CONSIGNE_JUGE = consigne_juge(DENTAIRE)


def _q(type_="conflit", incertain=False):
    return QuestionEval(id="c07", type=type_, question="Combien de jours pour un mariage ?",
                        reponse_reference="5 jours selon l'accord (L2253-3).", articles_attendus=["AE:Article 6"],
                        doit_refuser=False, incertain=incertain, jeu="dev", valide_par_michael=True)


def _r(n=2):
    return Reponse(texte="L'accord prévoit 5 jours.", refus=False, raison_refus=None, phrases_sans_source=[],
                   citations=[Citation(passage_id=f"P{i}", texte_cite=f"texte cité {i}") for i in range(n)],
                   appuis=[f"phrase {i}" for i in range(n)], passages=[], cout_usd=0.04, duree_s=5.0, modele="m")


class _Client:
    def __init__(self, donnees, stop_reason="end_turn"):
        self.appels = []
        texte = json.dumps(donnees)
        self._rep = SimpleNamespace(stop_reason=stop_reason, usage=SimpleNamespace(input_tokens=1000, output_tokens=200),
                                    content=[SimpleNamespace(type="thinking", thinking=""),
                                             SimpleNamespace(type="text", text=texte)])
        self.beta = SimpleNamespace(messages=SimpleNamespace(create=self._create))

    def _create(self, **kw):
        self.appels.append(kw)
        return self._rep


SORTIE = {"correcte": True, "citations": [{"numero": 1, "fidele": True}, {"numero": 2, "fidele": False}],
          "conflit_bien_tranche": "oui", "refuse_de_repondre": False, "ne_tranche_pas": False,
          "commentaire": "Bonne réponse."}


def test_juger_lit_la_sortie_structuree():
    client = _Client(SORTIE)
    j = juger(_q(), _r(), client, consigne=CONSIGNE_JUGE)
    assert isinstance(j, Jugement)
    assert j.correcte is True and j.citations_fideles == [True, False] and j.conflit_bien_tranche is True
    assert j.commentaire == "Bonne réponse." and j.cout_usd > 0


def test_appel_du_juge():
    client = _Client(SORTIE)
    juger(_q(), _r(), client, consigne=CONSIGNE_JUGE)
    kw = client.appels[0]
    assert kw["model"] == MODELE_JUGE
    assert kw["output_config"]["format"] == {"type": "json_schema", "schema": SCHEMA_JUGEMENT}
    assert kw["output_config"]["effort"] == "low"
    assert "thinking" not in kw
    assert kw["system"] == CONSIGNE_JUGE


def test_message_contient_tout_ce_qu_il_faut():
    m = message_juge(_q(), _r())
    for morceau in ("Combien de jours pour un mariage ?", "5 jours selon l'accord (L2253-3).", "AE:Article 6",
                    "L'accord prévoit 5 jours.", "texte cité 0", "phrase 1", "P1", "conflit"):
        assert morceau in m


def test_consigne_parle_de_hierarchie_des_normes():
    c = CONSIGNE_JUGE
    for morceau in ("L2253-1", "L2253-3", "L1321-3", "ordre public", "plus favorable"):
        assert morceau in c


def test_citation_absente_de_la_sortie_comptee_infidele():
    sortie = dict(SORTIE, citations=[{"numero": 1, "fidele": True}])
    assert juger(_q(), _r(), _Client(sortie), consigne=CONSIGNE_JUGE).citations_fideles == [True, False]


def test_conflit_sans_objet_donne_none():
    sortie = dict(SORTIE, conflit_bien_tranche="sans_objet")
    assert juger(_q("simple"), _r(), _Client(sortie), consigne=CONSIGNE_JUGE).conflit_bien_tranche is None


def test_juge_qui_refuse_leve_une_erreur():
    import pytest
    with pytest.raises(RuntimeError):
        juger(_q(), _r(), _Client(SORTIE, stop_reason="refusal"), consigne=CONSIGNE_JUGE)


def test_schema_strict():
    assert SCHEMA_JUGEMENT["additionalProperties"] is False
    assert set(SCHEMA_JUGEMENT["required"]) == set(SCHEMA_JUGEMENT["properties"])


def test_consigne_juge_du_dentaire_identique_a_la_v1():
    # Même consigne qu'en version 1 (evals/juge.py à c47f60b) : les jugements en cache restent valables.
    v1 = (Path(__file__).parent / "fixtures" / "consigne_juge_v1.txt").read_text(encoding="utf-8")
    assert CONSIGNE_JUGE == v1


def test_consigne_juge_contient_les_regles_du_secteur():
    autre = DENTAIRE.model_copy(update={"consigne_juge": "Règle d'essai du secteur."})
    c = consigne_juge(autre)
    assert "Règle d'essai du secteur." in c and "L2253-1" not in c


def test_partie_commune_du_juge_sans_rien_du_dentaire():
    # Le rôle du juge (« juriste en droit du travail… cabinet dentaire… IDCC 1619 ») vient du secteur.
    autre = DENTAIRE.model_copy(update={"presentation_juge": "Tu es juriste d'essai.",
                                        "consigne_juge": "Règle d'essai du secteur."})
    c = consigne_juge(autre)
    assert c.startswith("Tu es juriste d'essai. Pour chaque question tu reçois")
    for mot in ("dentaire", "IDCC", "droit du travail", "cabinet"):
        assert mot not in c


def test_consigne_juge_de_la_boutique():
    from assistant_rh.secteur import charger_secteur
    c = consigne_juge(charger_secteur("boutique_en_ligne"))
    assert "Code de la consommation" in c and "dentaire" not in c and "L241-1" in c
