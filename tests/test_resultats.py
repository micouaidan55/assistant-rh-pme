from app.resultats import section

MD = """# Titre

## Erreurs commentées : Sonnet 5.5 sur test

Le tableau des erreurs.

### Les 27 « affirmations sans source » de Sonnet sur test

Les trois sortes.

## Erreurs commentées : Opus

Autre chose.
"""


def test_section_s_arrete_a_la_sous_section_suivante(tmp_path):
    chemin = tmp_path / "R.md"
    chemin.write_text(MD, encoding="utf-8")
    assert section(r"Erreurs commentées : Sonnet", chemin) == "Le tableau des erreurs."
    assert section(r"Les \d+ « affirmations sans source »", chemin) == "Les trois sortes."
    assert section(r"Absente", chemin) == ""


def test_fichiers_prend_la_mesure_test_la_plus_recente(tmp_path):
    from app.resultats import fichiers

    class _S:
        resultats_dir = tmp_path
    for nom in ("complet_sonnet_low_tous_2026-11-26.json", "complet_opus_low_tous_2026-11-26.json",
                "complet_sonnet_low_test_2026-11-30.json", "complet_sonnet_low_dev_sans_seuil_2026-11-30.json",
                "complet_haiku_test_2026-11-26.json", "complet_haiku_tous_2026-11-26.json"):
        (tmp_path / nom).write_text("{}", encoding="utf-8")
    trouves = {c: f.name for c, f in fichiers(_S).items()}
    assert trouves == {"opus_low": "complet_opus_low_tous_2026-11-26.json",
                       "sonnet_low": "complet_sonnet_low_test_2026-11-30.json",  # v2 plus récente que v1
                       "haiku": "complet_haiku_tous_2026-11-26.json"}  # même date : toutes les questions
    assert list(trouves) == ["opus_low", "sonnet_low", "haiku"]


def test_fichiers_lit_un_secteur_qui_n_a_que_le_jeu_test(tmp_path):
    from app.resultats import fichiers

    class _S:
        resultats_dir = tmp_path
    (tmp_path / "complet_sonnet_low_test_2026-11-30.json").write_text("{}", encoding="utf-8")
    (tmp_path / "complet_sonnet_low_dev_sans_seuil_2026-11-30.json").write_text("{}", encoding="utf-8")
    assert [f.name for f in fichiers(_S).values()] == ["complet_sonnet_low_test_2026-11-30.json"]


def test_legende_des_versions_seulement_si_melangees(tmp_path):
    from app.resultats import legende_versions, phrase_jeu_test, versions

    class _S:
        resultats_dir = tmp_path
    (tmp_path / "complet_sonnet_low_test_2026-11-30.json").write_text("{}", encoding="utf-8")
    assert legende_versions(_S) == ""  # un seul secteur mesuré en version 2 (la boutique)
    assert "n'a servi qu'à la mesure finale" in phrase_jeu_test(_S)
    for nom in ("complet_opus_low_tous_2026-11-26.json", "complet_haiku_tous_2026-11-26.json"):
        (tmp_path / nom).write_text("{}", encoding="utf-8")
    assert versions(_S)["sonnet_low"] == (2, "30/11/2026") and versions(_S)["opus_low"] == (1, "26/11/2026")
    assert legende_versions(_S).startswith(
        "Versions mesurées : Claude Sonnet 5.5 (effort bas) : version 2, 30/11/2026 ; Claude Opus 5.5 (effort bas) "
        "et Claude Haiku 5.5 (effort bas) : version 1, 26/11/2026, non remesurés.")
    assert "puis à celle de la version 2" in phrase_jeu_test(_S)
