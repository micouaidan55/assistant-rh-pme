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
