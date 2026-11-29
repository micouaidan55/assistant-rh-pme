import subprocess

import yaml

from assistant_rh.secteur import charger_secteur
from scripts import mettre_a_jour

DENTAIRE = charger_secteur("cabinet_dentaire")


def test_a_sec_affiche_les_etapes_sans_rien_lancer(monkeypatch, capsys):
    def interdit(*a, **k):
        raise AssertionError("aucun sous-processus attendu")

    monkeypatch.setattr(subprocess, "run", interdit)
    assert mettre_a_jour.main(["--a-sec"]) == 0
    sortie = capsys.readouterr().out
    for attendu in ("construire_corpus.py --secteur cabinet_dentaire", "construire_index.py --secteur cabinet_dentaire",
                    "run_recherche.py --jeu dev --secteur cabinet_dentaire",
                    "run_complet.py passer --config sonnet_low --jeu tous --seuil 0.5636 --secteur cabinet_dentaire"):
        assert attendu in sortie
    assert sortie.index("construire_corpus") < sortie.index("construire_index") < sortie.index("run_recherche") \
        < sortie.index("run_complet")


def test_commandes_dans_l_ordre():
    noms = [c[1].rsplit("/", 1)[-1] for c in mettre_a_jour.commandes(DENTAIRE)]
    assert noms == ["construire_corpus.py", "construire_index.py", "run_recherche.py", "run_complet.py"]


def test_sans_a_sec_lance_chaque_commande_et_s_arrete_a_la_premiere_erreur(monkeypatch):
    lancees = []

    def faux_run(cmd, check, cwd):
        lancees.append(cmd)
        return subprocess.CompletedProcess(cmd, 1 if len(lancees) == 2 else 0)

    monkeypatch.setattr(subprocess, "run", faux_run)
    assert mettre_a_jour.main([]) == 1
    assert len(lancees) == 2


def test_config_retenue_existe_dans_run_complet():
    from evals.run_complet import CONFIGS
    assert mettre_a_jour.config_retenue() in CONFIGS


def test_config_et_seuil_lus_dans_config_py(monkeypatch):
    from assistant_rh import config
    monkeypatch.setattr(mettre_a_jour, "MODELE_RETENU", config.MODELE_BASE)
    monkeypatch.setattr(mettre_a_jour, "EFFORT_RETENU", "medium")
    cmd = mettre_a_jour.commandes(DENTAIRE.model_copy(update={"seuils": {"reclasseur": 0.42}}))[-1]
    assert cmd[cmd.index("--config") + 1] == "opus_medium"
    assert cmd[cmd.index("--seuil") + 1] == "0.42"
    assert cmd[cmd.index("--jeu") + 1] == "tous"  # l'application lit complet_*_tous_*.json


def test_config_retenue_absente_de_run_complet_arrete_avec_un_message_clair(monkeypatch):
    import pytest
    monkeypatch.setattr(mettre_a_jour, "EFFORT_RETENU", "max")
    with pytest.raises(SystemExit, match="aucune configuration"):
        mettre_a_jour.commandes(DENTAIRE)


def test_sans_seuil_retenu_passe_zero(monkeypatch):
    cmd = mettre_a_jour.commandes(DENTAIRE.model_copy(update={"seuils": {}}))[-1]
    assert cmd[cmd.index("--seuil") + 1] == "0"


def test_render_yaml_declare_les_cles_sans_valeur():
    from pathlib import Path
    conf = yaml.safe_load((Path(__file__).resolve().parents[1] / "render.yaml").read_text(encoding="utf-8"))
    service = conf["services"][0]
    assert service["plan"] == "free"
    env = {e["key"]: e for e in service["envVars"]}
    for cle in ("ANTHROPIC_API_KEY", "VOYAGE_API_KEY"):
        assert env[cle] == {"key": cle, "sync": False}
    assert env["ASSISTANT_RH_COMPTEUR_DIR"]["value"].startswith("/tmp/")
    assert "$PORT" in service["startCommand"] and "0.0.0.0" in service["startCommand"]


def test_render_installe_sans_les_outils_de_dev_et_streamlit_est_une_dependance_principale():
    import tomllib
    from pathlib import Path
    racine = Path(__file__).resolve().parents[1]
    service = yaml.safe_load((racine / "render.yaml").read_text(encoding="utf-8"))["services"][0]
    assert "uv sync --frozen --no-dev" in service["buildCommand"]
    assert service["startCommand"].startswith("uv run --frozen --no-dev streamlit run app/main.py")
    projet = tomllib.loads((racine / "pyproject.toml").read_text(encoding="utf-8"))
    assert any(d.startswith("streamlit") for d in projet["project"]["dependencies"])


def test_streamlit_masque_le_detail_des_erreurs():
    import tomllib
    from pathlib import Path
    conf = tomllib.loads((Path(__file__).resolve().parents[1] / ".streamlit" / "config.toml").read_text("utf-8"))
    assert conf["client"]["showErrorDetails"] == "none"
