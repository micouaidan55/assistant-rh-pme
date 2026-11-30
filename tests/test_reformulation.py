from assistant_rh.recherche.reformulation import CONSIGNE_REFORMULATION, ReformulateurHaiku
from tests.faux import FauxClientAnthropic, fausse_reponse


def test_reformulateur_haiku_ajoute_les_termes_et_compte_le_cout():
    client = FauxClientAnthropic(fausse_reponse([("droit de rétractation, ordre public", None)],
                                                input_tokens=1000, output_tokens=100, model="claude-haiku-5-5"))
    r = ReformulateurHaiku(client)
    assert r.reformuler("Je peux renvoyer ma lampe ?") == "Je peux renvoyer ma lampe ?\ndroit de rétractation, ordre public"
    chemin, params = client.appels[0]
    assert chemin == "messages" and params["model"] == "claude-haiku-5-5"
    assert params["system"] == CONSIGNE_REFORMULATION
    assert abs(r.cout_usd - (1000 * 0.10 + 100 * 0.50) / 1e6) < 1e-12


def test_reformulateur_haiku_sans_termes_rend_la_question():
    client = FauxClientAnthropic(fausse_reponse([("  ", None)], model="claude-haiku-5-5"))
    assert ReformulateurHaiku(client).reformuler("q ?") == "q ?"
