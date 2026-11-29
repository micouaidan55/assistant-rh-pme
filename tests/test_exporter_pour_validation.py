import yaml

from assistant_rh.secteur import charger_secteur
from evals.exporter_pour_validation import exporter


def test_exporte_des_questions_pas_encore_validees(tmp_path):
    # L'export sert à faire relire le brouillon : il ne doit pas exiger valide_par_michael.
    questions = tmp_path / "questions.yaml"
    questions.write_text(yaml.safe_dump([{
        "id": "s01", "type": "simple", "question": "Combien de jours pour se rétracter ?",
        "reponse_reference": "14 jours (L221-18).", "articles_attendus": ["CC:L221-18"], "doit_refuser": False,
        "incertain": False, "jeu": "dev", "valide_par_michael": False}], allow_unicode=True), encoding="utf-8")
    sortie = exporter(charger_secteur("boutique_en_ligne"), questions, tmp_path / "a_valider.md")
    texte = sortie.read_text(encoding="utf-8")
    assert "### s01 — Combien de jours pour se rétracter ?" in texte
    assert "`CC:L221-18`" in texte
