from datetime import date

from anthropic.types.beta import BetaThinkingBlock

from assistant_rh.modeles import Citation, Passage
from assistant_rh.recherche.hybride import PassageNote
from assistant_rh.reponse.controle import controle_apres_appel
from assistant_rh.reponse.generation import blocs_search_result
from assistant_rh.reponse.generation import generer as _generer
from assistant_rh.secteur import charger_secteur
from tests.faux import FauxClientAnthropic, citation_sr, fausse_reponse

CONSIGNE = charger_secteur("cabinet_dentaire").consigne


def generer(*args, consigne=CONSIGNE, effort="low", **kw):
    """`generer` avec la consigne du dentaire et l'effort bas, sauf mention contraire."""
    return _generer(*args, consigne=consigne, effort=effort, **kw)


def PN(note=0.5, note_type="reclasseur", id="CT:L3142-4", article="L3142-4", titre="Code du travail",
       niveau="loi", url="https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000033020474",
       invente=False, texte="Le salarié a droit à quatre jours pour son mariage."):
    return PassageNote(passage=Passage(id=id, texte=texte, article=article, titre_texte=titre, niveau=niveau,
                                       date_version=date(2026, 1, 1), url=url, invente=invente),
                       note=note, note_type=note_type)


PN_L3142_4 = PN()
PN_IDCC = PN(id="IDCC1619:art-7", article="art. 7", titre="Convention des cabinets dentaires",
             niveau="convention", url=None, texte="Congé de mariage : cinq jours ouvrables.")
PN_ACCORD = PN(id="ENT:accord-1", article="art. 2", titre="Accord d'entreprise du cabinet",
               niveau="accord_entreprise", url=None, invente=True, texte="Prime de 100 euros.")

REPONSE_2_CITATIONS = fausse_reponse([
    BetaThinkingBlock(type="thinking", thinking="", signature="sig"),
    ("Le Code du travail prévoit quatre jours pour un mariage.", [citation_sr(0, PN_L3142_4.passage.texte)]),
    (" La convention des cabinets dentaires en prévoit cinq.", [citation_sr(1, PN_IDCC.passage.texte)]),
    (" Elle s'applique car elle est plus favorable.", []),
])
REPONSE_REFUS = fausse_reponse([
    ("[REFUS] Mes documents ne parlent pas de la TVA.", [citation_sr(0, PN_L3142_4.passage.texte)]),
])


def test_bloc_contient_titre_article_niveau_et_date():
    b = blocs_search_result([PN_L3142_4])[0]
    assert b["type"] == "search_result" and b["citations"] == {"enabled": True}
    assert "L3142-4" in b["title"] and "version du" in b["title"]
    assert b["title"] == "Code du travail — L3142-4 (loi, version du 01/01/2026)"
    assert b["source"] == PN_L3142_4.passage.url
    assert b["content"] == [{"type": "text", "text": PN_L3142_4.passage.texte}]


def test_document_invente_a_une_source_reconnaissable():
    assert blocs_search_result([PN_ACCORD])[0]["source"].startswith("document-inventé:")
    assert blocs_search_result([PN_ACCORD])[0]["source"] == "document-inventé:ENT:accord-1"


def test_blocs_dans_l_ordre_des_passages():
    assert [b["title"].split(" — ")[1] for b in blocs_search_result([PN_IDCC, PN_L3142_4])] == \
        ["art. 7 (convention, version du 01/01/2026)", "L3142-4 (loi, version du 01/01/2026)"]


def test_citations_relues_vers_les_bons_passages():
    r = generer("mariage ?", [PN_L3142_4, PN_IDCC], "claude-opus-5-5", FauxClientAnthropic(REPONSE_2_CITATIONS))
    assert {c.passage_id for c in r.citations} == {"CT:L3142-4", "IDCC1619:art-7"}
    assert Citation(passage_id="CT:L3142-4", texte_cite=PN_L3142_4.passage.texte) in r.citations


def test_texte_et_phrases_sans_bloc_de_reflexion():
    r = generer("mariage ?", [PN_L3142_4, PN_IDCC], "claude-opus-5-5", FauxClientAnthropic(REPONSE_2_CITATIONS))
    assert r.texte.startswith("Le Code du travail")
    assert r.phrases == [("Le Code du travail prévoit quatre jours pour un mariage.", True),
                         ("La convention des cabinets dentaires en prévoit cinq.", True),
                         ("Elle s'applique car elle est plus favorable.", False)]
    assert r.usage.input_tokens == 1000 and r.refus is False


def test_phrase_coupee_en_deux_blocs_dont_un_cite_a_une_citation():
    rep = fausse_reponse([("Le délai est de ", []), ("quinze jours", [citation_sr(0, "x")]), (". Merci.", [])])
    r = generer("q", [PN_L3142_4], "claude-opus-5-5", FauxClientAnthropic(rep))
    assert r.phrases == [("Le délai est de quinze jours.", True), ("Merci.", False)]


def test_citation_hors_liste_ignoree():
    rep = fausse_reponse([("Quatre jours.", [citation_sr(0, "a"), citation_sr(5, "b")])])
    r = generer("q", [PN_L3142_4], "claude-opus-5-5", FauxClientAnthropic(rep))
    assert [c.passage_id for c in r.citations] == ["CT:L3142-4"]


def test_balise_refus_donne_un_refus():
    r = generer("TVA ?", [PN_L3142_4], "claude-opus-5-5", FauxClientAnthropic(REPONSE_REFUS))
    assert controle_apres_appel(r)[0] is True


def test_balise_refus_retiree_du_texte():
    r = generer("TVA ?", [PN_L3142_4], "claude-opus-5-5", FauxClientAnthropic(REPONSE_REFUS))
    assert r.refus is True and "[REFUS]" not in r.texte
    assert all("[REFUS]" not in p for p, _ in r.phrases)


def test_stop_reason_refusal_donne_un_refus():
    rep = fausse_reponse([("Texte partiel", [citation_sr(0, "x")])], stop_reason="refusal")
    r = generer("q", [PN_L3142_4], "claude-opus-5-5", FauxClientAnthropic(rep))
    assert r.refus is True and r.citations == [] and controle_apres_appel(r)[0] is True


def test_appel_opus_passe_par_beta_avec_repli():
    client = FauxClientAnthropic(REPONSE_2_CITATIONS)
    generer("Combien de jours ?", [PN_L3142_4, PN_IDCC], "claude-opus-5-5", client)
    chemin, kw = client.appels[0]
    assert chemin == "beta.messages"
    assert kw["betas"] == ["server-side-fallback-2026-07-01"] and kw["fallbacks"] == "default"
    assert kw["model"] == "claude-opus-5-5" and kw["max_tokens"] == 2000
    assert kw["output_config"] == {"effort": "low"}
    assert kw["system"] == [{"type": "text", "text": CONSIGNE, "cache_control": {"type": "ephemeral"}}]
    assert "thinking" not in kw
    contenu = kw["messages"][0]["content"]
    assert kw["messages"][0]["role"] == "user" and len(kw["messages"]) == 1
    assert contenu[:2] == blocs_search_result([PN_L3142_4, PN_IDCC])
    assert contenu[2] == {"type": "text", "text": "Combien de jours ?"}


def test_appel_sonnet_passe_aussi_par_beta():
    client = FauxClientAnthropic(REPONSE_2_CITATIONS)
    generer("q", [PN_L3142_4], "claude-sonnet-5-5", client)
    assert client.appels[0][0] == "beta.messages" and client.appels[0][1]["fallbacks"] == "default"


def test_appel_haiku_sans_repli():
    client = FauxClientAnthropic(REPONSE_2_CITATIONS)
    generer("q", [PN_L3142_4], "claude-haiku-5-5", client)
    chemin, kw = client.appels[0]
    assert chemin == "messages" and "betas" not in kw and "fallbacks" not in kw
    assert kw["output_config"] == {"effort": "low"}


# --- Correctifs, tour 1 ---

def _phrases_de(blocs, passages=None):
    passages = passages or [PN_L3142_4]
    return generer("q", passages, "claude-opus-5-5", FauxClientAnthropic(fausse_reponse(blocs)))


def test_liste_a_puces_un_seul_element_cite():
    r = _phrases_de([("Vos droits :\n- ", []), ("Quatre jours pour un mariage.", [citation_sr(0, "x")]),
                     ("\n- Trois jours pour un décès.\n• Un jour pour un déménagement.", [])])
    assert r.phrases == [("Vos droits :", False), ("Quatre jours pour un mariage.", True),
                         ("Trois jours pour un décès.", False), ("Un jour pour un déménagement.", False)]
    assert controle_apres_appel(r) == (False, ["Trois jours pour un décès.", "Un jour pour un déménagement."])


def test_liste_numerotee():
    r = _phrases_de([("1. Quatre jours de congé.\n2. Cinq jours selon la convention.", [citation_sr(0, "x")])])
    assert [p for p, _ in r.phrases] == ["Quatre jours de congé.", "Cinq jours selon la convention."]


def test_point_suivi_d_un_chiffre_coupe_la_phrase():
    r = _phrases_de([("Le congé est de 15 jours. 2 jours en plus.", [citation_sr(0, "x")])])
    assert [p for p, _ in r.phrases] == ["Le congé est de 15 jours.", "2 jours en plus."]


def test_abreviations_ne_coupent_pas():
    r = _phrases_de([("Selon l'art. L3142-4 du Code du travail, le salarié a droit à quatre jours. "
                      "Voir aussi l'al. 2, cf. M. Dupont et le n° 3.", [citation_sr(0, "x")])])
    assert [p for p, _ in r.phrases] == [
        "Selon l'art. L3142-4 du Code du travail, le salarié a droit à quatre jours.",
        "Voir aussi l'al. 2, cf. M. Dupont et le n° 3."]


def test_texte_apres_le_dernier_bloc_de_repli_seulement():
    from anthropic.types.beta import BetaFallbackBlock
    repli = BetaFallbackBlock(**{"type": "fallback", "from": {"model": "claude-opus-5-5"},
                                 "to": {"model": "claude-opus-5"}, "trigger": {"type": "refusal"}})
    r = _phrases_de([("Début abandonné sans source.", []), repli,
                     ("Quatre jours pour un mariage.", [citation_sr(0, "x")])])
    assert r.texte == "Quatre jours pour un mariage."
    assert r.phrases == [("Quatre jours pour un mariage.", True)]


def test_max_tokens_donne_un_refus_reponse_incomplete():
    rep = fausse_reponse([("Le congé est de", [citation_sr(0, "x")])], stop_reason="max_tokens")
    r = generer("q", [PN_L3142_4], "claude-opus-5-5", FauxClientAnthropic(rep))
    assert r.refus is True and r.raison_refus == "réponse incomplète"
    assert controle_apres_appel(r)[0] is True


def test_haiku_avec_les_types_non_beta_du_sdk():
    from anthropic.types import CitationsSearchResultLocation, Message, TextBlock, Usage
    cit = CitationsSearchResultLocation(type="search_result_location", cited_text=PN_IDCC.passage.texte,
                                        search_result_index=1, source="document:IDCC1619:art-7", title="t",
                                        start_block_index=0, end_block_index=1)
    rep = Message(id="msg", type="message", role="assistant", model="claude-haiku-5-5", stop_reason="end_turn",
                  stop_sequence=None, usage=Usage(input_tokens=10, output_tokens=5),
                  content=[TextBlock(type="text", text="Cinq jours ouvrables.", citations=[cit]),
                           TextBlock(type="text", text=" Le délai court dès le mariage.", citations=None)])
    client = FauxClientAnthropic(rep)
    r = generer("q", [PN_L3142_4, PN_IDCC], "claude-haiku-5-5", client)
    assert client.appels[0][0] == "messages"
    assert [c.passage_id for c in r.citations] == ["IDCC1619:art-7"]
    assert r.phrases == [("Cinq jours ouvrables.", True), ("Le délai court dès le mariage.", False)]
    assert controle_apres_appel(r) == (False, ["Le délai court dès le mariage."])


# --- Tâche 11 : effort réglable, phrase d'appui de chaque citation ---

def test_effort_reglable():
    client = FauxClientAnthropic(REPONSE_2_CITATIONS)
    generer("q", [PN_L3142_4], "claude-opus-5-5", client, effort="medium")
    assert client.appels[0][1]["output_config"] == {"effort": "medium"}


def test_effort_reglable_aussi_sur_haiku():
    client = FauxClientAnthropic(REPONSE_2_CITATIONS)
    generer("q", [PN_L3142_4], "claude-haiku-5-5", client, effort="medium")
    assert client.appels[0][1]["output_config"] == {"effort": "medium"}


def test_appui_est_la_phrase_entiere():
    rep = fausse_reponse([("Le salarié a droit à ", []), ("quatre jours", [citation_sr(0, PN_L3142_4.passage.texte)]),
                          (" pour son mariage. Autre phrase.", [])])
    r = generer("q", [PN_L3142_4], "claude-opus-5-5", FauxClientAnthropic(rep))
    assert r.appuis == ["Le salarié a droit à quatre jours pour son mariage."]


def test_appui_de_chaque_citation():
    r = generer("q", [PN_L3142_4, PN_IDCC], "claude-opus-5-5", FauxClientAnthropic(REPONSE_2_CITATIONS))
    assert r.appuis == ["Le Code du travail prévoit quatre jours pour un mariage.",
                        "La convention des cabinets dentaires en prévoit cinq."]
    assert len(r.appuis) == len(r.citations)


def test_meme_citation_dans_deux_blocs_garde_les_deux_appuis():
    # Claude recite le même passage plus loin : une seule citation, mais les deux phrases s'appuient dessus.
    cite = PN_L3142_4.passage.texte
    rep = fausse_reponse([("Quatre jours pour un mariage.", [citation_sr(0, cite)]), (" Phrase sans source.", []),
                          (" Un jour pour le mariage d'un enfant.", [citation_sr(0, cite)])])
    r = generer("q", [PN_L3142_4], "claude-opus-5-5", FauxClientAnthropic(rep))
    assert len(r.citations) == 1
    assert r.appuis == ["Quatre jours pour un mariage. Un jour pour le mariage d'un enfant."]


def test_generation_rend_le_modele_qui_a_repondu():
    from tests.faux import iterations_repli
    client = FauxClientAnthropic(fausse_reponse([("Quatre jours.", [citation_sr(0, PN_L3142_4.passage.texte)])],
                                                model="claude-sonnet-5-5"))
    assert generer("q", [PN_L3142_4], "claude-opus-5-5", client).modele == "claude-sonnet-5-5"
    repli = fausse_reponse([("Quatre jours.", [citation_sr(0, PN_L3142_4.passage.texte)])], model="claude-opus-5-5",
                           iterations=iterations_repli("claude-opus-5-5", "claude-sonnet-5-5"))
    # le signal du repli est l'entrée `fallback_message` de usage.iterations, quel que soit `model`
    assert generer("q", [PN_L3142_4], "claude-opus-5-5", FauxClientAnthropic(repli)).modele == "claude-sonnet-5-5"


def test_generation_modele_absent_de_la_reponse_garde_le_modele_demande():
    rep = fausse_reponse([("Quatre jours.", [])])
    object.__setattr__(rep, "model", None)
    assert generer("q", [PN_L3142_4], "claude-haiku-5-5", FauxClientAnthropic(rep)).modele == "claude-haiku-5-5"


def test_consigne_du_secteur_envoyee_telle_quelle():
    client = FauxClientAnthropic(REPONSE_2_CITATIONS)
    _generer("q", [PN_L3142_4], "claude-opus-5-5", client, consigne="Consigne d'essai.", effort="low")
    assert client.appels[0][1]["system"][0]["text"] == "Consigne d'essai."
