"""La trace « Sous le capot » : chaque réponse garde le détail de son calcul."""

import json

from assistant_rh.config import NB_PASSAGES
from assistant_rh.modeles import Reponse
from assistant_rh.pipeline import Assistant
from assistant_rh.recherche.hybride import Recherche
from assistant_rh.recherche.motscles import IndexMotsCles
from assistant_rh.recherche.vecteurs import IndexVecteurs
from assistant_rh.secteur import charger_secteur
from tests.faux import (SOCLE_TEST, FauxClientAnthropic, FauxReclasseur, FauxVectoriseur, _gros_corpus,
                        citation_sr, corpus_niveaux, fausse_reponse)

SECTEUR = charger_secteur("cabinet_dentaire")


def _assistant(passages, seuils=None, socle_ids=()):
    fv = FauxVectoriseur()
    recherche = Recherche(passages, IndexMotsCles.construire(passages), IndexVecteurs.construire(passages, fv),
                          fv, FauxReclasseur(), socle_ids=socle_ids)
    client = FauxClientAnthropic(fausse_reponse([("Le congé dure 4 jours.", [citation_sr(0, "mariage")])]))
    return Assistant(recherche, client, "claude-opus-5-5", "hybride_reclasse", seuils or {},
                     consigne=SECTEUR.consigne, message_refus=SECTEUR.message_refus), recherche, client


def test_trace_reponse():
    a, _, _ = _assistant(_gros_corpus())
    r = a.repondre("mariage ?")
    assert r.trace.appel_modele is True and len(r.trace.reclasses) == NB_PASSAGES
    assert r.trace.consigne == SECTEUR.consigne
    assert r.trace.nb_citations == len(r.citations)
    assert len(r.trace.passages_envoyes) == NB_PASSAGES and r.trace.cout_claude_usd == r.cout_usd
    assert 0 < len(r.trace.motscles) <= 10 and len(r.trace.sens) == 10


def test_trace_refus_avant_appel():
    a, _, client = _assistant(_gros_corpus(), seuils={"reclasseur": 1.5})
    r = a.repondre("mariage ?")
    assert r.refus and client.nb_appels == 0
    assert r.trace.refus_avant_appel is True and r.trace.appel_modele is False
    assert r.trace.consigne is None and r.trace.cout_claude_usd == 0.0
    assert r.trace.motscles and r.trace.seuil == 1.5 and r.trace.note_max is not None


def test_trace_socle():
    a, _, _ = _assistant(corpus_niveaux("convention"), socle_ids=SOCLE_TEST)
    r = a.repondre("mariage ?")
    assert r.trace.socle_ajoute == SOCLE_TEST and "2 niveaux" in r.trace.raison_socle
    assert len(r.trace.passages_envoyes) == NB_PASSAGES + len(SOCLE_TEST)


def test_trace_sans_socle_quand_un_seul_niveau():
    a, _, _ = _assistant(_gros_corpus())
    r = a.repondre("mariage ?")
    assert r.trace.socle_ajoute == [] and r.trace.raison_socle is None


def test_rechercher_inchange():
    _, rech, _ = _assistant(corpus_niveaux("convention"), socle_ids=SOCLE_TEST)
    q = "mariage congé"
    assert rech.rechercher(q, "hybride_reclasse") == rech.rechercher_detaille(q, "hybride_reclasse")[0]


def test_question_vide_a_une_trace():
    a, _, _ = _assistant(_gros_corpus())
    assert a.repondre("  ").trace.appel_modele is False


def test_reponse_v1_sans_trace():
    a, _, _ = _assistant(_gros_corpus())
    v1 = json.loads(a.repondre("mariage ?").model_dump_json(exclude={"trace"}))
    assert "trace" not in v1 and Reponse.model_validate(v1).trace is None


def test_trace_articles_lies():
    passages = corpus_niveaux("convention")
    fv = FauxVectoriseur()
    sans = Recherche(passages, IndexMotsCles.construire(passages), IndexVecteurs.construire(passages, fv), fv,
                     FauxReclasseur(), socle="jamais")
    cle = sans.rechercher("mariage ?", "hybride_reclasse")[0].passage.id
    recherche = Recherche(passages, IndexMotsCles.construire(passages), IndexVecteurs.construire(passages, fv), fv,
                          FauxReclasseur(), socle="jamais", articles_lies={cle: [SOCLE_TEST[0]]})
    client = FauxClientAnthropic(fausse_reponse([("Le congé dure 4 jours.", [citation_sr(0, "mariage")])]))
    a = Assistant(recherche, client, "claude-opus-5-5", "hybride_reclasse", {"reclasseur": 0.0},
                  consigne=SECTEUR.consigne, message_refus=SECTEUR.message_refus)
    r = a.repondre("mariage ?")
    assert r.trace.lies_ajoutes == [SOCLE_TEST[0]] and cle in r.trace.raison_lies
    assert len(r.trace.passages_envoyes) == NB_PASSAGES + 1
    assert r.trace.note_max > 0  # la note la plus haute vient des retenus, pas de l'article lié
