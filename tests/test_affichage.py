from datetime import date

from app.affichage import (autres_passages, date_des_textes, etiquette, passage_html, raison_lisible, reponse_html,
                           sources_citees)
from assistant_rh.modeles import Passage
from assistant_rh.secteur import charger_secteur
from tests.reponses_faites import (PHRASE_ACCORD, PHRASE_MINIMUM, PHRASE_REGLE, PHRASE_SANS_SOURCE, passage,
                                   reponse_conflit, reponse_refus)

NIVEAUX = charger_secteur("cabinet_dentaire").niveaux


def test_etiquette_niveaux_du_secteur_contrat_et_document_interne():
    p = passage("CT:L3141-3").model_copy(update={"niveau": "contrat", "titre_texte": "CGV"})
    assert "conditions générales" in etiquette(p, {"contrat": "conditions générales de vente"})
    p2 = Passage.model_validate({**p.model_dump(), "niveau": "document_interne"})
    assert "document_interne" in etiquette(p2, NIVEAUX)  # libellé absent : pas d'erreur


def test_sources_citees_numerotees_dans_l_ordre_des_citations():
    sources = sources_citees(reponse_conflit())
    assert [(s.numero, s.passage.id) for s in sources] == [(1, "AE:Article 6"), (2, "CT:L2253-3"), (3, "CT:L3142-4")]
    assert sources[0].extraits[0].startswith("1. mariage")


def test_deux_extraits_du_meme_passage_gardent_un_seul_numero():
    r = reponse_conflit()
    r.citations.append(r.citations[0].model_copy(update={"texte_cite": "2. décès d'un frère ou d'une sœur : 4 jours ;"}))
    r.appuis.append(PHRASE_MINIMUM)
    sources = sources_citees(r)
    assert len(sources) == 3 and len(sources[0].extraits) == 2
    assert f"{PHRASE_MINIMUM}" in reponse_html(r) and "[1]" in reponse_html(r).split("minimum légal")[1]


def test_numero_apres_la_phrase_qui_s_appuie_sur_la_source():
    html = reponse_html(reponse_conflit())
    assert html.index("ancienneté.") < html.index("[1]") < html.index("Dans les matières")
    assert html.index("branche.") < html.index("[2]")
    assert html.index("quatre jours.") < html.index("[3]")
    assert "<br>" in html  # le paragraphe est gardé


def test_phrase_sans_source_soulignee_avec_infobulle():
    html = reponse_html(reponse_conflit())
    debut = html.index('<span class="sans-source"')
    assert PHRASE_SANS_SOURCE in html[debut:]
    assert 'title="' in html[debut:html.index(PHRASE_SANS_SOURCE)]
    assert PHRASE_ACCORD not in html[debut:]


def test_texte_echappe():
    r = reponse_conflit()
    r.texte = "<script>x</script> " + r.texte
    assert "<script>" not in reponse_html(r)


def test_passage_cite_surligne_malgre_les_espaces():
    texte = "Le salarié a droit à un congé de deux jours\net demi ouvrables. La suite."
    html = passage_html(texte, ["deux jours et demi  ouvrables."])
    assert "<mark>deux jours<br>et demi ouvrables.</mark>" in html
    assert "La suite." in html


def test_extrait_introuvable_montre_a_part():
    html = passage_html("Texte du passage.", ["autre chose"])
    assert html.startswith("Texte du passage.<br><br>")  # le passage n'est pas surligné
    assert "<mark>autre chose</mark>" in html


def test_autres_passages_hors_citations_et_socle_marque():
    autres = autres_passages(reponse_conflit(), ["CT:L2253-1", "CT:L2253-2", "CT:L2253-3", "CT:L1321-3"])
    assert [(p.id, socle) for p, socle in autres] == [("IDCC1619:Art. 6.4", False), ("CT:L2253-1", True)]


def test_etiquette_document_invente_et_lien_legifrance():
    assert "document inventé" in etiquette(passage("AE:Article 6"), NIVEAUX)
    assert "legifrance.gouv.fr" not in etiquette(passage("AE:Article 6"), NIVEAUX)
    e = etiquette(passage("CT:L3141-3"), NIVEAUX)
    assert "Code du travail" in e and "L3141-3" in e and "20/11/2026" in e and "legifrance.gouv.fr" in e


def test_raison_du_refus_en_francais_simple():
    assert "0,50" in raison_lisible(reponse_refus().raison_refus) and "0,56" in raison_lisible(reponse_refus().raison_refus)
    assert raison_lisible("Les passages ne contiennent pas la réponse (balise [REFUS]).").startswith("Les textes trouvés")
    assert raison_lisible(None) == ""


def test_date_des_textes_la_plus_ancienne_des_textes_officiels():
    passages = [passage("CT:L3141-3"), passage("IDCC1619:Art. 6.4"), passage("AE:Article 6")]
    assert date_des_textes(passages) == date(2026, 11, 8)


def test_titre_court_tire_du_titre_du_texte():
    from app.affichage import nom_court, titre_court
    long = ("Convention collective nationale des cabinets dentaires du 17 janvier 1992 - Étendue par arrêté du "
            "2 avril 1992 JORF 9 avril 1992")
    assert nom_court(long) == "Convention collective des cabinets dentaires"  # affichage dentaire inchangé
    for court in ("Code du travail", "Code de la consommation", "Accord d'entreprise — Cabinet dentaire des Tilleuls",
                  "Conditions générales de vente — Atelier Ombrelune (boutique inventée pour la démo)"):
        assert nom_court(court) == court
    p = passage("CT:L3141-3").model_copy(update={"niveau": "convention", "titre_texte": "Convention collective "
                                                 "nationale des pharmacies d'officine du 3 décembre 1997"})
    assert titre_court(p).startswith("Convention collective des pharmacies d'officine · ")
    assert "dentaires" not in titre_court(p)
