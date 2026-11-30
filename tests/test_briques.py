from app.briques import ecarts, phrase_brique


def _mesures(conflits: float, correcte: float = 0.8) -> dict:
    return {"article_retrouve": 0.75, "n_article_retrouve": 20, "reponse_correcte": correcte,
            "n_reponse_correcte": 20, "citations_fideles": 1.0, "n_citations": 40, "affirmations_sans_source": 3,
            "refus_corrects": 1.0, "n_refus_corrects": 4, "refus_a_tort": 0.05, "n_refus_a_tort": 20,
            "conflits_bien_tranches": conflits, "n_conflits": 5, "cout_moyen_usd": 0.02, "temps_moyen_s": 4.0,
            "n_appels": 20, "n_questions": 25}


def test_ecarts_effectifs():
    lignes = ecarts(_mesures(1.0), _mesures(0.6))
    conflits = next(l for l in lignes if l["cle"] == "conflits_bien_tranches")
    assert conflits["effectif_complet"] == "5 sur 5"
    assert conflits["effectif_variante"] == "3 sur 5"
    assert conflits["ecart"] == "−40 points"
    assert conflits["complet"] == "100 %" and conflits["variante"] == "60 %"
    # une mesure de recherche seule : seules les mesures présentes des deux côtés sont comparées
    seule = ecarts({"article_retrouve": 0.75, "n_article_retrouve": 20},
                   {"article_retrouve": 0.5, "n_article_retrouve": 20})
    assert [l["cle"] for l in seule] == ["article_retrouve"]
    assert seule[0]["effectif_variante"] == "10 sur 20"


def test_brique_sans_effet_dite():
    m = _mesures(1.0)
    phrase = phrase_brique("socle", ecarts(m, m))
    assert "n'apporte rien de mesurable sur ce secteur" in phrase
    phrase = phrase_brique("socle", ecarts(m, _mesures(0.6)))
    assert "n'apporte rien de mesurable" not in phrase
    assert "100 % (5 sur 5) → 60 % (3 sur 5)" in phrase


def test_un_point_au_singulier_et_appels_dits():
    m = _mesures(1.0)
    v = dict(m, citations_fideles=0.99, n_appels=25)
    assert next(l for l in ecarts(m, v) if l["cle"] == "citations_fideles")["ecart"] == "−1 point"
    assert "Questions envoyées à Claude : 20 → 25." in phrase_brique("verrou", ecarts(m, v), (20, 25))


def test_textes_d_explication_sans_vocabulaire_d_un_secteur():
    from app.briques import BRIQUES
    from app.resultats import EXPLICATIONS
    for texte in (EXPLICATIONS["conflits_bien_tranches"], BRIQUES["socle"]):
        assert "niveaux différents" in texte and "contrat" in texte and "document interne" in texte
