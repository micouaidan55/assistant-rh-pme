"""Clés des caches de l'évaluation complète : une réponse ou un jugement en cache n'est réutilisé que si ce qui
a été envoyé au modèle est identique (passages, consigne)."""

from datetime import date

from assistant_rh.modeles import Passage, Reponse
from assistant_rh.recherche.hybride import PassageNote
from assistant_rh.secteur import charger_secteur
from evals import juge, run_complet

DENTAIRE = charger_secteur("cabinet_dentaire")


def _pn(id="CT:L3142-4", texte="Quatre jours pour un mariage.", note=0.9):
    return PassageNote(passage=Passage(id=id, texte=texte, article=id.split(":")[1], titre_texte="Code du travail",
                                       niveau="loi", date_version=date(2026, 11, 20), url=None, invente=False),
                       note=note, note_type="reclasseur")


def _cle(notes, consigne=DENTAIRE.consigne):
    return run_complet.cle_reponse("claude-sonnet-5-5", "low", "hybride_reclasse", "Pacs ?", notes, consigne)


def test_cle_reponse_stable_pour_les_memes_passages():
    assert _cle([_pn(), _pn("CT:L2253-3", "Primauté.")]) == _cle([_pn(), _pn("CT:L2253-3", "Primauté.")])


def test_cle_reponse_change_si_le_texte_d_un_passage_change():
    assert _cle([_pn()]) != _cle([_pn(texte="Cinq jours pour un mariage.")])


def test_cle_reponse_change_si_les_passages_ou_leur_ordre_changent():
    a, b = _pn(), _pn("CT:L2253-3", "Primauté.")
    assert _cle([a]) != _cle([a, b])
    assert _cle([a, b]) != _cle([b, a])  # l'ordre sert aux numéros de citation


def test_cle_reponse_ignore_la_note_du_reclasseur():
    assert _cle([_pn(note=0.9)]) == _cle([_pn(note=0.7)])  # seuls l'id et le texte sont envoyés à Claude


def test_cle_reponse_change_si_la_consigne_change():
    assert _cle([_pn()], DENTAIRE.consigne + " Sois bref.") != _cle([_pn()])


def _reponse():
    return Reponse(texte="Quatre jours.", citations=[], refus=False, raison_refus=None, phrases_sans_source=[],
                   passages=[], cout_usd=0.01, duree_s=1.0, modele="claude-sonnet-5-5", appuis=[])


class _Q:
    id, reponse_reference = "s01", "Quatre jours."


def test_cle_jugement_change_si_la_consigne_du_juge_change():
    consigne = juge.consigne_juge(DENTAIRE)
    avant = run_complet.cle_jugement(_Q(), _reponse(), consigne)
    assert run_complet.cle_jugement(_Q(), _reponse(), consigne) == avant
    assert run_complet.cle_jugement(_Q(), _reponse(), consigne + " Sois sévère.") != avant


def test_budget_de_la_version_2():
    # La version 2 compte sa dépense à part ; budget.json garde la dépense de la version 1.
    assert run_complet.BUDGET_JSON.name == "budget_v2.json"
    assert run_complet.BUDGET_JSON.parent.name == "resultats" and run_complet.BUDGET_JSON.parent.parent.name == "evals"


def test_rapport_virgule_decimale():
    assert run_complet._fmt("cout_moyen_usd", 0.0176) == "0,0176 $"
    assert run_complet._fmt("temps_moyen_s", 3.25) == "3,2 s" or run_complet._fmt("temps_moyen_s", 3.25) == "3,3 s"


def test_budget_arrondi_a_6_decimales(tmp_path, monkeypatch):
    import json
    monkeypatch.setattr(run_complet, "BUDGET_JSON", tmp_path / "budget_v2.json")
    b = run_complet.Budget(20.0)
    b.ajouter("essai", 0.1)
    b.ajouter("essai", 0.2)
    b.ajouter("autre", 0.0000001234)
    etat = json.loads((tmp_path / "budget_v2.json").read_text(encoding="utf-8"))
    assert etat["depense_usd"] == 0.3 and etat["postes"] == {"essai": 0.3, "autre": 0.0}


def test_recherche_enregistree_sert_aussi_le_detail_et_garde_les_passages():
    # L'assistant appelle `rechercher_detaille` (trace « Sous le capot ») : l'enveloppe de l'évaluation doit la
    # fournir et garder les passages de la dernière question.
    class Fausse:
        def rechercher_detaille(self, question, mode, k=12):
            return [_pn()], "détail"

        def rechercher(self, question, mode, k=12):
            return self.rechercher_detaille(question, mode, k)[0]

    r = run_complet.RechercheEnregistree(Fausse())
    notes, detail = r.rechercher_detaille("q", "hybride_reclasse")
    assert detail == "détail" and r.dernieres == notes == [_pn()]
    assert r.rechercher("q", "hybride_reclasse") == [_pn()]


def test_dernier_lit_un_essai_nomme(tmp_path):
    class _S:
        resultats_dir = tmp_path
    for nom in ("complet_sonnet_low_dev_2026-11-29.json", "complet_sonnet_low_dev_sans_seuil_2026-11-30.json"):
        (tmp_path / nom).write_text("{}", encoding="utf-8")
    assert run_complet._dernier(_S, "sonnet_low", "dev").name == "complet_sonnet_low_dev_2026-11-29.json"
    assert run_complet._dernier(_S, "sonnet_low", "dev", "sans_seuil").name.startswith("complet_sonnet_low_dev_sans_seuil")


def test_dernier_distingue_le_jeu_test_de_tous(tmp_path):
    class _S:
        resultats_dir = tmp_path
    for nom in ("complet_sonnet_low_tous_2026-11-26.json", "complet_sonnet_low_test_2026-11-30.json"):
        (tmp_path / nom).write_text("{}", encoding="utf-8")
    assert run_complet._dernier(_S, "sonnet_low", "test").name == "complet_sonnet_low_test_2026-11-30.json"
    assert run_complet._dernier(_S, "sonnet_low", "tous").name == "complet_sonnet_low_tous_2026-11-26.json"


def test_meilleures_notes_ignorent_socle_et_articles_lies():
    lie = _pn("CC:L221-18", note=0.0).model_copy(update={"note_type": "lie"})
    socle = _pn("CT:L2253-3", note=0.0).model_copy(update={"note_type": "socle"})
    assert run_complet._meilleures_notes([_pn(note=0.4), lie, socle]) == {"reclasseur": 0.4}
