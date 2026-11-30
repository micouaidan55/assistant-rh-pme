from datetime import date

import numpy as np
import pytest

from assistant_rh.config import NB_PASSAGES
from assistant_rh.modeles import Passage
from assistant_rh.recherche import reclassement as mod
from assistant_rh.recherche.hybride import Recherche
from assistant_rh.recherche.motscles import IndexMotsCles
from assistant_rh.recherche.reclassement import ReclasseurVoyage
from assistant_rh.recherche.vecteurs import IndexVecteurs, texte_a_vectoriser
from tests.faux import FauxReclasseur, FauxVectoriseur, _gros_corpus, corpus_niveaux
from tests.test_motscles import PASSAGES_TEST


def _recherche(passages, reclasseur):
    fv = FauxVectoriseur()
    return Recherche(passages, IndexMotsCles.construire(passages), IndexVecteurs.construire(passages, fv),
                     fv, reclasseur)


FAUX_RECLASSEUR = FauxReclasseur()
RECHERCHE = _recherche(PASSAGES_TEST, FAUX_RECLASSEUR)


def test_mode_hybride_reclasse_renvoie_8_notes_du_reclasseur():
    r = _recherche(_gros_corpus(), FauxReclasseur()).rechercher("mariage", "hybride_reclasse")
    assert len(r) == NB_PASSAGES and all(p.note_type == "reclasseur" for p in r)


def test_source_hybride_prend_30_candidats_par_recherche():
    faux = FauxReclasseur()
    _recherche_reglee(_gros_corpus(), faux, nb_candidats_reclasseur=60,
                      source_candidats="hybride").rechercher("mariage congé règle", "hybride_reclasse")
    assert 30 <= faux.nb_textes_recus <= 60
    assert faux.top_k_recu == NB_PASSAGES


def test_candidats_sans_doublon_et_texte_complet():
    class Espion(FauxReclasseur):
        def reclasser(self, question, textes, top_k):
            self.textes = textes
            return super().reclasser(question, textes, top_k)

    e = Espion()
    _recherche(PASSAGES_TEST, e).rechercher("mariage", "hybride_reclasse")
    assert len(e.textes) == len(set(e.textes)) <= 4
    assert any(t.startswith("Code du travail L3142-4 Le salarié") for t in e.textes)


def test_mode_sans_reclasseur_note_cosinus_pour_le_seuil():
    r = RECHERCHE.rechercher("mariage", "sens")
    assert r[0].note_type == "cosinus"


def test_motscles_note_bm25():
    r = RECHERCHE.rechercher("mariage", "motscles")
    assert r[0].passage.id == "CT:L3142-4" and r[0].note_type == "bm25" and r[0].note > 0


def test_hybride_note_cosinus_meme_pour_un_passage_venu_de_bm25_seul():
    # « L3121-1 » ne sort que de BM25 (numéro d'article), mais reçoit quand même un cosinus.
    r = RECHERCHE.rechercher("L3121-1", "hybride")
    assert all(p.note_type == "cosinus" for p in r)
    p = next(x for x in r if x.passage.id == "CT:L3121-1")
    fv = FauxVectoriseur()
    attendu = dict(IndexVecteurs.construire(PASSAGES_TEST, fv).chercher("L3121-1", 4, fv))["CT:L3121-1"]
    assert p.note == pytest.approx(attendu)


def test_hybride_ordonne_par_rrf():
    r = RECHERCHE.rechercher("mariage", "hybride")
    assert r[0].passage.id == "CT:L3142-4"


def test_k_limite_les_resultats():
    assert len(RECHERCHE.rechercher("mariage", "hybride", k=2)) == 2


def test_hybride_reclasse_sans_reclasseur_leve_une_erreur_claire():
    with pytest.raises(ValueError, match="reclasseur"):
        _recherche(PASSAGES_TEST, None).rechercher("mariage", "hybride_reclasse")


def test_modes_sans_reclasseur_fonctionnent():
    r = _recherche(PASSAGES_TEST, None)
    for mode in ("motscles", "sens", "hybride"):
        assert r.rechercher("mariage", mode)


def test_reclasseur_voyage_sans_cle(monkeypatch):
    monkeypatch.delenv("VOYAGE_API_KEY", raising=False)
    monkeypatch.setattr(mod, "load_dotenv", lambda *a, **k: None)
    with pytest.raises(RuntimeError, match="VOYAGE_API_KEY"):
        ReclasseurVoyage()


def test_reclasseur_voyage_appelle_rerank_et_convertit(monkeypatch):
    appels = []

    class FauxClient:
        def __init__(self, api_key):
            pass

        def rerank(self, query, documents, model, top_k=None, truncation=True):
            appels.append((query, list(documents), model, top_k))
            res = [type("X", (), {"index": 1, "relevance_score": np.float32(0.9)})(),
                   type("X", (), {"index": 0, "relevance_score": 0.4})()]
            return type("R", (), {"results": res})()

    monkeypatch.setenv("VOYAGE_API_KEY", "cle-test")
    monkeypatch.setattr(mod.voyageai, "Client", FauxClient)
    r = ReclasseurVoyage().reclasser("q", ["a", "b"], 2)
    assert appels == [("q", ["a", "b"], "rerank-2.5", 2)]
    assert r[0][0] == 1 and r[0][1] == pytest.approx(0.9) and type(r[0][1]) is float
    assert ReclasseurVoyage().reclasser("q", [], 2) == []


# --- Réglage de la tâche 8 : candidats et socle de hiérarchie ---

from tests.faux import SOCLE_TEST, corpus_niveaux  # noqa: E402


def _recherche_reglee(passages, reclasseur=None, **reglages):
    fv = FauxVectoriseur()
    return Recherche(passages, IndexMotsCles.construire(passages), IndexVecteurs.construire(passages, fv),
                     fv, reclasseur or FauxReclasseur(), socle_ids=SOCLE_TEST, **reglages)


def test_nombre_de_candidats_du_reclasseur_reglable():
    faux = FauxReclasseur()
    _recherche_reglee(_gros_corpus(), faux, nb_candidats_reclasseur=50,
                      source_candidats="hybride").rechercher("mariage congé", "hybride_reclasse")
    assert 25 <= faux.nb_textes_recus <= 50  # 25 par source, fusion sans doublon
    faux = FauxReclasseur()
    _recherche_reglee(_gros_corpus(), faux, nb_candidats_reclasseur=50,
                      source_candidats="sens").rechercher("mariage congé", "hybride_reclasse")
    assert faux.nb_textes_recus == 50


def test_candidats_venus_du_sens_seul():
    class Espion(FauxReclasseur):
        def reclasser(self, question, textes, top_k):
            self.textes = textes
            return super().reclasser(question, textes, top_k)

    passages = _gros_corpus(40)
    fv = FauxVectoriseur()
    idx_vec = IndexVecteurs.construire(passages, fv)
    attendus = [i for i, _ in idx_vec.chercher("mariage règle", 12, fv)]
    e = Espion()
    r = Recherche(passages, IndexMotsCles.construire(passages), idx_vec, fv, e,
                  nb_candidats_reclasseur=12, source_candidats="sens", socle="jamais")
    r.rechercher("mariage règle", "hybride_reclasse")
    par_texte = {texte_a_vectoriser(p): p.id for p in passages}
    assert [par_texte[t] for t in e.textes] == attendus


def test_socle_ajoute_apres_les_8_si_niveaux_melanges():
    r = _recherche_reglee(corpus_niveaux("convention"), socle="mixte").rechercher("mariage", "hybride_reclasse")
    assert len(r) == NB_PASSAGES + len(SOCLE_TEST)
    assert [p.note_type for p in r[:NB_PASSAGES]] == ["reclasseur"] * NB_PASSAGES
    assert [p.passage.id for p in r[NB_PASSAGES:]] == SOCLE_TEST
    assert all(p.note_type == "socle" and p.note == 0.0 for p in r[NB_PASSAGES:])


def test_pas_de_socle_si_un_seul_niveau():
    r = _recherche_reglee(corpus_niveaux("loi"), socle="mixte").rechercher("mariage", "hybride_reclasse")
    assert len(r) == NB_PASSAGES and all(p.note_type == "reclasseur" for p in r)


def test_socle_toujours_et_jamais():
    toujours = _recherche_reglee(corpus_niveaux("loi"), socle="toujours").rechercher("mariage", "hybride_reclasse")
    assert [p.passage.id for p in toujours[NB_PASSAGES:]] == SOCLE_TEST
    jamais = _recherche_reglee(corpus_niveaux("convention"), socle="jamais").rechercher("mariage", "hybride_reclasse")
    assert len(jamais) == NB_PASSAGES


def test_socle_sans_doublon_si_deja_retenu():
    r = _recherche_reglee(corpus_niveaux("convention"), socle="toujours").rechercher(
        "hiérarchie des normes primauté mariage", "sens")
    ids = [p.passage.id for p in r]
    assert len(ids) == len(set(ids))
    assert set(SOCLE_TEST) <= set(ids)
    assert all(p.note_type == "cosinus" for p in r if p.passage.id in ids[:8])


def test_socle_ignore_les_articles_absents_du_corpus():
    r = _recherche_reglee(_gros_corpus(), socle="toujours").rechercher("mariage", "hybride_reclasse")
    assert len(r) == NB_PASSAGES


def test_reglages_par_defaut_dans_config():
    from assistant_rh import config
    from assistant_rh.secteur import charger_secteur
    assert charger_secteur("cabinet_dentaire").socle == ["CT:L2253-1", "CT:L2253-2", "CT:L2253-3", "CT:L1321-3"]
    assert config.REGLE_SOCLE in ("jamais", "mixte", "toujours")
    assert config.SOURCE_CANDIDATS in ("hybride", "sens", "union")


def test_reclasseur_voyage_compte_les_jetons(monkeypatch):
    class FauxClient:
        def __init__(self, api_key):
            pass

        def rerank(self, query, documents, model, top_k=None, truncation=True):
            return type("R", (), {"results": [], "total_tokens": 120})()

    monkeypatch.setenv("VOYAGE_API_KEY", "cle-test")
    monkeypatch.setattr(mod.voyageai, "Client", FauxClient)
    r = ReclasseurVoyage()
    r.reclasser("q", ["a"], 1)
    r.reclasser("q", ["b"], 1)
    assert r.jetons == 240


def test_candidats_union_sens_puis_motscles_sans_doublon():
    class Espion(FauxReclasseur):
        def reclasser(self, question, textes, top_k):
            self.textes = textes
            return super().reclasser(question, textes, top_k)

    passages = _gros_corpus(40)
    fv = FauxVectoriseur()
    idx_vec, idx_mc = IndexVecteurs.construire(passages, fv), IndexMotsCles.construire(passages)
    q = "mariage numéro 37"
    sens = [i for i, _ in idx_vec.chercher(q, 5, fv)]
    mc = [i for i, _ in idx_mc.chercher(q, 3)]
    e = Espion()
    Recherche(passages, idx_mc, idx_vec, fv, e, nb_candidats_reclasseur=5, nb_candidats_motscles=3,
              source_candidats="union", socle="jamais").rechercher(q, "hybride_reclasse")
    par_texte = {texte_a_vectoriser(p): p.id for p in passages}
    assert [par_texte[t] for t in e.textes] == sens + [i for i in mc if i not in sens]
    assert "CT:L37" in [par_texte[t] for t in e.textes]  # numéro exact retrouvé par BM25


class _EspionReclasseur(FauxReclasseur):
    def reclasser(self, question, textes, top_k):
        self.question, self.textes = question, textes
        return super().reclasser(question, textes, top_k)


def test_reclasseur_recoit_le_contexte_des_passages():
    e = _EspionReclasseur()
    fv = FauxVectoriseur()
    Recherche(PASSAGES_TEST, IndexMotsCles.construire(PASSAGES_TEST), IndexVecteurs.construire(PASSAGES_TEST, fv),
              fv, e, contextes={"CT:L3142-4": "Congés pour événements familiaux"}).rechercher("mariage", "hybride_reclasse")
    assert any(t.startswith("Code du travail (Congés pour événements familiaux) L3142-4 Le salarié") for t in e.textes)


class _FauxReformulateur:
    def reformuler(self, question):
        return question + " essai"


class _EspionMotsCles(IndexMotsCles):
    def chercher(self, question, k):
        self.questions = getattr(self, "questions", []) + [question]
        return super().chercher(question, k)


@pytest.mark.parametrize("reformulation, bm25_reformule, reclasseur_reformule", [
    ("aucune", False, False), ("motscles", True, False), ("reclasseur", False, True), ("les_deux", True, True)])
def test_reformulation_selon_l_etape(reformulation, bm25_reformule, reclasseur_reformule):
    e, fv = _EspionReclasseur(), FauxVectoriseur()
    mc = _EspionMotsCles.construire(PASSAGES_TEST)
    Recherche(PASSAGES_TEST, mc, IndexVecteurs.construire(PASSAGES_TEST, fv), fv, e,
              reformulateur=_FauxReformulateur(), reformulation=reformulation).rechercher("mariage", "hybride_reclasse")
    assert all(q == ("mariage essai" if bm25_reformule else "mariage") for q in mc.questions)
    assert e.question == ("mariage essai" if reclasseur_reformule else "mariage")
    assert fv.derniere_question == "mariage"  # les vecteurs gardent la question d'origine


def test_reformulation_sans_reformulateur_refusee():
    fv = FauxVectoriseur()
    with pytest.raises(ValueError, match="reformulateur"):
        Recherche(PASSAGES_TEST, IndexMotsCles.construire(PASSAGES_TEST), IndexVecteurs.construire(PASSAGES_TEST, fv),
                  fv, FauxReclasseur(), reformulation="motscles")


def test_diversifier_reserve_une_place_au_meilleur_niveau_absent():
    from assistant_rh.recherche.hybride import diversifier
    classes = [(0, .9), (1, .8), (2, .7), (3, .6), (4, .5)]
    niveaux = ["loi", "loi", "loi", "convention", "accord"]
    assert diversifier(classes, niveaux, 3, 0, 30) == classes[:3]  # désactivé : les k premiers
    assert diversifier(classes, niveaux, 3, 1, 30) == [(0, .9), (1, .8), (3, .6)]
    assert diversifier(classes, niveaux, 3, 2, 30) == [(0, .9), (3, .6), (4, .5)]
    assert diversifier(classes, niveaux, 3, 1, 3) == classes[:3]  # hors fenêtre : rien n'est ajouté


def test_diversifier_ne_retire_pas_le_seul_passage_d_un_niveau():
    from assistant_rh.recherche.hybride import diversifier
    classes = [(0, .9), (1, .8), (2, .7)]
    assert diversifier(classes, ["loi", "convention", "accord"], 2, 1, 30) == [(0, .9), (1, .8)]


def test_recherche_avec_diversite_demande_le_classement_complet():
    faux = FauxReclasseur()
    corpus = corpus_niveaux()
    fv = FauxVectoriseur()
    r = Recherche(corpus, IndexMotsCles.construire(corpus), IndexVecteurs.construire(corpus, fv), fv, faux,
                  places_diversite=1).rechercher("mariage", "hybride_reclasse", k=8)
    assert faux.top_k_recu == faux.nb_textes_recus
    assert len([p for p in r if p.note_type == "reclasseur"]) == 8


class _ReformulateurCompteur:
    def __init__(self):
        self.appels = 0

    def reformuler(self, question):
        self.appels += 1
        return question + " essai"


@pytest.mark.parametrize("reformulation, mode, appels", [
    ("reclasseur", "hybride", 0), ("reclasseur", "motscles", 0), ("reclasseur", "sens", 0),
    ("motscles", "sens", 0), ("les_deux", "sens", 0),
    ("reclasseur", "hybride_reclasse", 1), ("motscles", "hybride", 1), ("motscles", "motscles", 1)])
def test_haiku_appele_seulement_si_le_mode_sert_de_la_reformulation(reformulation, mode, appels):
    compteur, fv = _ReformulateurCompteur(), FauxVectoriseur()
    Recherche(PASSAGES_TEST, IndexMotsCles.construire(PASSAGES_TEST), IndexVecteurs.construire(PASSAGES_TEST, fv), fv,
              FauxReclasseur(), reformulateur=compteur, reformulation=reformulation).rechercher("mariage", mode)
    assert compteur.appels == appels


# --- Articles liés (tâche 10b) : clause interne -> article de loi qui la gouverne ---

from assistant_rh.recherche.hybride import NOTES_AJOUTEES  # noqa: E402


def _corpus_lies():
    """corpus_niveaux + deux articles de loi sans « mariage » (jamais retenus), dont un découpé en deux morceaux."""
    loi = [Passage(id=i, texte="ordre public délai", article=i.split(":")[1], titre_texte="Code",
                   niveau="loi", date_version=date(2026, 11, 20), url=None, invente=False)
           for i in ("LOI:A", "LOI:B#1", "LOI:B#2")]
    return corpus_niveaux("convention") + loi


def _lies(lies, socle="jamais"):
    return _recherche_reglee(_corpus_lies(), socle=socle, articles_lies=lies)


def test_articles_lies_ajoutes_quand_la_clause_est_retenue():
    retenus = [p.passage.id for p in _lies({}).rechercher("mariage", "hybride_reclasse")]
    cle = retenus[0]
    r = _lies({cle: ["LOI:A", "LOI:B"]}).rechercher("mariage", "hybride_reclasse")
    assert [p.passage.id for p in r[:NB_PASSAGES]] == retenus  # les retenus ne bougent pas
    # LOI:B est un article découpé : ses deux morceaux viennent, dans l'ordre du corpus
    assert [p.passage.id for p in r[NB_PASSAGES:]] == ["LOI:A", "LOI:B#1", "LOI:B#2"]
    assert all(p.note_type == "lie" and p.note == 0.0 for p in r[NB_PASSAGES:])
    assert "lie" in NOTES_AJOUTEES and "socle" in NOTES_AJOUTEES


def test_articles_lies_rien_si_la_clause_n_est_pas_retenue():
    retenus = {p.passage.id for p in _lies({}).rechercher("mariage", "hybride_reclasse")}
    absent = next(f"X:{i}" for i in range(30) if f"X:{i}" not in retenus)
    r = _lies({absent: ["LOI:A"]}).rechercher("mariage", "hybride_reclasse")
    assert len(r) == NB_PASSAGES


def test_articles_lies_sans_doublon():
    retenus = [p.passage.id for p in _lies({}).rechercher("mariage", "hybride_reclasse")]
    # deux clauses retenues liées au même article, et un lien vers un passage déjà retenu
    r = _lies({retenus[0]: ["LOI:A", retenus[1]], retenus[2]: ["LOI:A"]}).rechercher("mariage", "hybride_reclasse")
    ids = [p.passage.id for p in r]
    assert len(ids) == len(set(ids)) and ids[NB_PASSAGES:] == ["LOI:A"]


def test_articles_lies_pas_de_doublon_avec_le_socle():
    retenus = [p.passage.id for p in _lies({}, socle="toujours").rechercher("mariage", "hybride_reclasse")
               if not p.passage.id.startswith("CT:")]
    r = _lies({retenus[0]: [SOCLE_TEST[0], "LOI:A"]}, socle="toujours").rechercher("mariage", "hybride_reclasse")
    ids = [p.passage.id for p in r]
    assert len(ids) == len(set(ids))
    assert [p.passage.id for p in r if p.note_type == "lie"] == ["LOI:A"]
    assert [p.passage.id for p in r if p.note_type == "socle"] == SOCLE_TEST


def test_articles_lies_vides_ne_changent_rien():
    q = "mariage congé"
    sans = _recherche_reglee(_corpus_lies(), socle="mixte").rechercher_detaille(q, "hybride_reclasse")
    vide = _recherche_reglee(_corpus_lies(), socle="mixte", articles_lies={}).rechercher_detaille(q, "hybride_reclasse")
    assert sans == vide and sans[1].lies_ajoutes == [] and sans[1].raison_lies is None


def test_articles_lies_dans_le_detail_avec_la_raison():
    retenus = [p.passage.id for p in _lies({}).rechercher("mariage", "hybride_reclasse")]
    _, detail = _lies({retenus[0]: ["LOI:A"]}).rechercher_detaille("mariage", "hybride_reclasse")
    assert detail.lies_ajoutes == ["LOI:A"]
    assert retenus[0] in detail.raison_lies and "LOI:A" in detail.raison_lies


def test_plafond_d_articles_lies_par_question():
    retenus = [p.passage.id for p in _lies({}).rechercher("mariage", "hybride_reclasse")]
    lies = {retenus[0]: ["LOI:A"], retenus[1]: ["LOI:B"]}  # LOI:B = 2 morceaux
    r = _recherche_reglee(_corpus_lies(), socle="jamais", articles_lies=lies, max_articles_lies=2)
    notes, detail = r.rechercher_detaille("mariage", "hybride_reclasse")
    # la clause la mieux classée d'abord, puis on coupe au plafond (en passages ajoutés)
    assert [p.passage.id for p in notes[NB_PASSAGES:]] == ["LOI:A", "LOI:B#1"] == detail.lies_ajoutes
    sans_plafond = _recherche_reglee(_corpus_lies(), socle="jamais", articles_lies=lies, max_articles_lies=0)
    assert len(sans_plafond.rechercher("mariage", "hybride_reclasse")) == NB_PASSAGES + 3
