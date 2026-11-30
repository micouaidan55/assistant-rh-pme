import anthropic
import httpx
import pytest
import voyageai.error

from assistant_rh.config import NB_PASSAGES
from assistant_rh import pipeline
from assistant_rh.pipeline import Assistant, ServiceIndisponible
from assistant_rh.recherche.hybride import Recherche
from assistant_rh.recherche.motscles import IndexMotsCles
from assistant_rh.recherche.vecteurs import IndexVecteurs
from assistant_rh.secteur import charger_secteur
from tests.faux import (FauxClientAnthropic, FauxReclasseur, FauxVectoriseur, _gros_corpus, citation_sr,
                        fausse_reponse)

PASSAGES = _gros_corpus()
DENTAIRE = charger_secteur("cabinet_dentaire")
MESSAGE_REFUS = DENTAIRE.message_refus
TEXTES = dict(consigne=DENTAIRE.consigne, message_refus=MESSAGE_REFUS)


def _assistant(reponse=None, seuils=None, client=None, vectoriseur=None):
    fv = vectoriseur or FauxVectoriseur()
    recherche = Recherche(PASSAGES, IndexMotsCles.construire(PASSAGES), IndexVecteurs.construire(PASSAGES, fv),
                          fv, FauxReclasseur())
    if client is None:
        reponse = reponse or fausse_reponse([("Le congé dure 4 jours.", [citation_sr(0, "mariage")])])
        client = FauxClientAnthropic(reponse)
    return Assistant(recherche, client, "claude-opus-5-5", "hybride_reclasse", seuils or {}, **TEXTES), client, fv


def test_question_vide_pas_d_appel():
    a, client, fv = _assistant()
    nb = fv.nb_appels  # appels de la construction de l'index
    r = a.repondre("   ")
    assert r.refus and r.raison_refus == "question vide" and r.cout_usd == 0
    assert "droit du travail" not in r.texte  # message commun à tous les secteurs
    assert client.nb_appels == 0 and fv.nb_appels == nb


def test_question_trop_longue_coupee_a_1000():
    a, _, fv = _assistant()
    a.repondre("x" * 5000)
    assert len(fv.derniere_question) == 1000


def test_refus_avant_appel_ne_paie_pas_claude():
    a, client, _ = _assistant(seuils={"reclasseur": 99.0})
    r = a.repondre("TVA ?")
    assert r.refus and client.nb_appels == 0 and r.texte == MESSAGE_REFUS
    assert r.citations == [] and len(r.passages) == NB_PASSAGES and r.cout_usd == 0


def test_refus_apres_appel_garde_passages_et_cout():
    a, client, _ = _assistant(reponse=fausse_reponse([("Je ne sais pas.", [])]))
    r = a.repondre("mariage ?")
    assert r.refus and r.texte == MESSAGE_REFUS and r.citations == [] and len(r.passages) == NB_PASSAGES and r.cout_usd > 0


def _requete():
    return httpx.Request("POST", "https://api.anthropic.com/v1/messages")


class _ClientEnPanne:
    nb_appels = 0

    def __init__(self, erreur):
        self.erreur = erreur
        self.beta = self
        self.messages = self

    def create(self, **kw):
        raise self.erreur


def test_panne_anthropic_leve_service_indisponible():
    err = anthropic.APIConnectionError(request=_requete())
    a, _, _ = _assistant(client=_ClientEnPanne(err))
    with pytest.raises(ServiceIndisponible) as e:
        a.repondre("mariage ?")
    assert e.value.__cause__ is err


def test_erreur_serveur_500_leve_service_indisponible():
    err = anthropic.InternalServerError("boom", response=httpx.Response(500, request=_requete()), body=None)
    a, _, _ = _assistant(client=_ClientEnPanne(err))
    with pytest.raises(ServiceIndisponible):
        a.repondre("mariage ?")


def test_erreur_400_ne_est_pas_avalee():
    err = anthropic.BadRequestError("mauvaise requête", response=httpx.Response(400, request=_requete()), body=None)
    a, _, _ = _assistant(client=_ClientEnPanne(err))
    with pytest.raises(anthropic.BadRequestError):
        a.repondre("mariage ?")


def test_panne_voyage_leve_service_indisponible():
    class VoyagePanne(FauxVectoriseur):
        panne = False

        def vectoriser(self, textes, type_entree):
            if self.panne:
                raise voyageai.error.RateLimitError("trop de requêtes")
            return super().vectoriser(textes, type_entree)

    fv = VoyagePanne()
    a, _, _ = _assistant(vectoriseur=fv)
    fv.panne = True
    with pytest.raises(ServiceIndisponible):
        a.repondre("mariage ?")


def test_erreur_de_programmation_remonte():
    a, _, _ = _assistant(client=_ClientEnPanne(KeyError("bug")))
    with pytest.raises(KeyError):
        a.repondre("mariage ?")


def test_reponse_complete_porte_cout_duree_modele_et_passages():
    a, _, _ = _assistant()
    r = a.repondre("mariage ?")
    assert not r.refus and len(r.citations) == 1
    assert r.cout_usd > 0 and r.duree_s >= 0 and r.modele == "claude-opus-5-5" and len(r.passages) == NB_PASSAGES


def test_charger_assistant_sans_index_leve_une_erreur_claire(tmp_path):
    secteur = DENTAIRE.model_copy(update={"dossier": tmp_path})
    with pytest.raises(FileNotFoundError, match="vecteurs.npy"):
        pipeline.charger_assistant(secteur)


# --- Tâche 11 ---

def test_effort_par_defaut_low_et_reglable():
    a, client, _ = _assistant()
    a.repondre("mariage ?")
    assert client.appels[-1][1]["output_config"] == {"effort": "low"}
    fv = FauxVectoriseur()
    recherche = Recherche(PASSAGES, IndexMotsCles.construire(PASSAGES), IndexVecteurs.construire(PASSAGES, fv),
                          fv, FauxReclasseur())
    client2 = FauxClientAnthropic(fausse_reponse([("Le congé dure 4 jours.", [citation_sr(0, "mariage")])]))
    Assistant(recherche, client2, "claude-opus-5-5", "hybride_reclasse", {}, effort="medium",
              **TEXTES).repondre("mariage ?")
    assert client2.appels[-1][1]["output_config"] == {"effort": "medium"}


def test_reponse_garde_les_appuis():
    a, _, _ = _assistant()
    r = a.repondre("mariage ?")
    assert r.appuis == ["Le congé dure 4 jours."]


def test_charger_assistant_prend_le_modele_retenu(monkeypatch):
    from assistant_rh import config
    monkeypatch.setenv("VOYAGE_API_KEY", "x")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "x")
    monkeypatch.setattr(pipeline, "load_dotenv", lambda *a, **k: None)
    monkeypatch.setattr(pipeline, "VectoriseurVoyage", lambda: FauxVectoriseur())
    monkeypatch.setattr(pipeline, "ReclasseurVoyage", lambda: FauxReclasseur())
    if not (DENTAIRE.index_dir / "vecteurs.npy").exists():
        pytest.skip("index absent")
    a = pipeline.charger_assistant(DENTAIRE)
    assert a._modele == config.MODELE_RETENU and a._effort == config.EFFORT_RETENU and a._seuils == DENTAIRE.seuils
    assert a._consigne == DENTAIRE.consigne and a._message_refus == DENTAIRE.message_refus
    assert a._recherche._socle_ids == DENTAIRE.socle


def test_repli_cout_et_modele_d_apres_le_modele_qui_a_repondu():
    from tests.faux import iterations_repli
    rep = fausse_reponse([("Le congé dure 4 jours.", [citation_sr(0, "mariage")])], model="claude-sonnet-5-5",
                         input_tokens=1100, output_tokens=110,
                         iterations=iterations_repli("claude-opus-5-5", "claude-sonnet-5-5"))
    a, _, _ = _assistant(reponse=rep)  # Opus demandé, Sonnet a répondu par le repli côté serveur
    r = a.repondre("mariage ?")
    assert r.modele == "claude-sonnet-5-5"
    assert r.cout_usd == pytest.approx((100 * 4.0 + 10 * 20.0 + 1000 * 2.0 + 100 * 10.0) / 1e6)


def test_sans_repli_le_modele_affiche_est_celui_de_la_reponse_api():
    rep = fausse_reponse([("Le congé dure 4 jours.", [citation_sr(0, "mariage")])], model="claude-sonnet-5-5",
                         input_tokens=1_000_000, output_tokens=0)
    a, _, _ = _assistant(reponse=rep)
    r = a.repondre("mariage ?")
    assert r.modele == "claude-sonnet-5-5" and r.cout_usd == pytest.approx(2.0)


def test_identifiant_date_renvoye_par_l_api_affiche_sous_le_nom_demande():
    rep = fausse_reponse([("Le congé dure 4 jours.", [citation_sr(0, "mariage")])], model="claude-opus-5-5-20261001")
    a, _, _ = _assistant(reponse=rep)
    assert a.repondre("mariage ?").modele == "claude-opus-5-5"


def test_refus_apres_appel_porte_le_modele_qui_a_repondu():
    rep = fausse_reponse([("[REFUS] Hors sujet.", [])], model="claude-sonnet-5-5")
    a, _, _ = _assistant(reponse=rep)
    r = a.repondre("mariage ?")
    assert r.refus and r.modele == "claude-sonnet-5-5"
