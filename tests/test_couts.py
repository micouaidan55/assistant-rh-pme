import pytest
from anthropic.types import Usage

from assistant_rh.couts import cout_usd


def test_cout_opus():
    assert cout_usd(Usage(input_tokens=5000, output_tokens=500, cache_read_input_tokens=0),
                    "claude-opus-5-5") == pytest.approx(0.03)


def test_cout_lecture_cache_et_ecriture_cache():
    u = Usage(input_tokens=0, output_tokens=0, cache_read_input_tokens=1_000_000,
              cache_creation_input_tokens=1_000_000)
    assert cout_usd(u, "claude-sonnet-5-5") == pytest.approx(0.10 + 2.0 * 1.25)


def test_cout_cache_absent():
    assert cout_usd(Usage(input_tokens=1_000_000, output_tokens=1_000_000), "claude-haiku-5-5") == \
        pytest.approx(0.60)


def test_modele_inconnu():
    with pytest.raises(ValueError):
        cout_usd(Usage(input_tokens=1, output_tokens=1), "claude-inconnu")


def test_identifiant_date_pris_au_tarif_du_modele():
    assert cout_usd(Usage(input_tokens=1_000_000, output_tokens=0), "claude-sonnet-5-5-20261001") == \
        pytest.approx(2.0)


def test_cout_reponse_sans_repli_au_tarif_du_modele_qui_a_repondu():
    from assistant_rh.couts import cout_reponse
    u = Usage(input_tokens=1_000_000, output_tokens=0)
    assert cout_reponse(u, "claude-sonnet-5-5") == pytest.approx(2.0)


def test_cout_reponse_avec_repli_chaque_essai_au_tarif_de_son_modele():
    from anthropic.types.beta import BetaUsage

    from assistant_rh.couts import cout_reponse
    from tests.faux import iterations_repli
    u = BetaUsage(input_tokens=1100, output_tokens=110,
                  iterations=iterations_repli("claude-opus-5-5", "claude-sonnet-5-5"))
    attendu = (100 * 4.0 + 10 * 20.0 + 1000 * 2.0 + 100 * 10.0) / 1e6
    assert cout_reponse(u, "claude-sonnet-5-5") == pytest.approx(attendu)


def test_cout_reponse_modele_de_repli_sans_tarif_compte_au_plus_cher():
    from anthropic.types.beta import BetaUsage

    from assistant_rh.couts import cout_reponse
    from tests.faux import iterations_repli
    u = BetaUsage(input_tokens=1100, output_tokens=110,
                  iterations=iterations_repli("claude-sonnet-5-5", "claude-futur-6", decline=(0, 0)))
    assert cout_reponse(u, "claude-futur-6") == pytest.approx((1000 * 4.0 + 100 * 20.0) / 1e6)
