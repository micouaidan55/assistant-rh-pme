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
