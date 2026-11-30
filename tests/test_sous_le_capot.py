"""Le volet « Sous le capot » : 7 étapes, une phrase simple puis les chiffres, testable sans Streamlit."""

import re

from app.sous_le_capot import PHRASES, textes_etapes
from assistant_rh.modeles import EtapeNotee, Trace


def _trace(**changements) -> Trace:
    valeurs = dict(
        motscles=[EtapeNotee(passage_id="CT:L3142-4", titre="Code du travail L3142-4", note=12.3)],
        sens=[EtapeNotee(passage_id="AE:Article 6", titre="Accord d'entreprise Article 6", note=0.81)],
        nb_candidats_reclassement=20,
        reclasses=[EtapeNotee(passage_id="AE:Article 6", titre="Accord d'entreprise Article 6", note=0.72)],
        seuil=0.5636, note_max=0.72, appel_modele=True, consigne="Réponds en citant.",
        passages_envoyes=["Accord d'entreprise Article 6", "Code du travail L2253-3"],
        socle_ajoute=["CT:L2253-3"], raison_socle="Passages de 2 niveaux de textes.",
        nb_citations=3, phrases_sans_source=1, cout_claude_usd=0.0181, duree_recherche_s=0.6, duree_modele_s=2.8)
    valeurs.update(changements)
    return Trace(**valeurs)


def test_textes_etapes_sept_etapes():
    trace = _trace()
    etapes = textes_etapes(trace)
    assert len(etapes) == 7
    assert "0,56" in etapes[2][1] and "0,72" in etapes[2][1]  # virgule décimale
    for (titre, texte), phrase in zip(etapes, PHRASES):
        assert titre and texte.startswith(phrase)
    assert "Code du travail L3142-4" in etapes[0][1]
    assert "20 candidats" in etapes[2][1]
    assert "CT:L2253-3" in etapes[3][1] and "2 niveaux" in etapes[3][1]
    assert "2 passages" in etapes[4][1]
    assert "3 citations" in etapes[5][1] and "1 phrase" in etapes[5][1]
    assert "0,0181 $" in etapes[6][1] and "0,6 s" in etapes[6][1] and "2,8 s" in etapes[6][1]
    assert "(12,30)" in etapes[0][1] and "(0,81)" in etapes[1][1]
    assert not any(re.search(r"\d\.\d", texte) for _, texte in etapes)  # aucun point décimal


def test_textes_etapes_refus():
    trace = _trace(refus_avant_appel=True, appel_modele=False, consigne=None, passages_envoyes=[], note_max=0.41,
                   nb_citations=0, phrases_sans_source=0, cout_claude_usd=0.0, duree_modele_s=0.0)
    etapes = textes_etapes(trace)
    assert "Pas d'appel à Claude" in etapes[4][1]
    assert "refus" in etapes[2][1].lower() and "0,41" in etapes[2][1]


def test_sans_reclassement_le_dit():
    etapes = textes_etapes(_trace(nb_candidats_reclassement=0, reclasses=[], seuil=None, note_max=None))
    assert "pas de reclassement" in etapes[2][1].lower()


def test_phrases_exactes():
    assert PHRASES[0] == "On cherche d'abord les mots exacts de la question (numéros d'articles, termes précis)."
    assert PHRASES[6] == "Ce que la réponse a coûté et le temps qu'elle a pris."
    assert len(PHRASES) == 7


def test_phrase_du_reclassement_donne_le_nombre_de_passages_retenus():
    from assistant_rh.config import NB_PASSAGES
    assert PHRASES[2] == (f"Un second modèle relit les candidats et garde les {NB_PASSAGES} plus utiles. Si même le "
                          "meilleur est trop loin de la question, on refuse sans appeler Claude.")


def test_articles_lies_montres_a_l_etape_4():
    etapes = textes_etapes(_trace(lies_ajoutes=["CC:L221-18", "CC:L221-29"],
                                  raison_lies="CGV:Article 9 → CC:L221-18, CC:L221-29"))
    assert "CC:L221-18" in etapes[3][1] and "CGV:Article 9 →" in etapes[3][1]
    assert "CT:L2253-3" in etapes[3][1]  # le socle reste montré


def test_sans_article_lie_rien_de_plus_a_l_etape_4():
    assert "liés" not in textes_etapes(_trace())[3][1]


def test_etape_4_au_conditionnel_quand_refus_avant_appel():
    trace = _trace(refus_avant_appel=True, appel_modele=False, consigne=None, passages_envoyes=[], note_max=0.41)
    texte = textes_etapes(trace)[3][1]
    assert "Auraient été ajoutés : CT:L2253-3" in texte and "rien n'a été envoyé" in texte
    assert "Ajoutés :" not in texte
    assert texte.startswith(PHRASES[3])


def test_etape_4_affirmative_quand_claude_est_appele():
    texte = textes_etapes(_trace())[3][1]
    assert "Ajoutés : CT:L2253-3" in texte and "auraient" not in texte.lower()


def test_etape_4_libelles_des_niveaux_du_secteur():
    trace = _trace(raison_socle="passages de 2 niveaux : loi, document_interne")
    niveaux = {"loi": "loi", "contrat": "conditions générales de vente", "document_interne": "guide interne"}
    texte = textes_etapes(trace, niveaux)[3][1]
    assert "passages de 2 niveaux : loi, guide interne" in texte and "document_interne" not in texte
    # sans libellés (ou clé inconnue), la clé reste affichée telle quelle
    assert "loi, document_interne" in textes_etapes(trace)[3][1]
    assert trace.raison_socle == "passages de 2 niveaux : loi, document_interne"  # trace inchangée
