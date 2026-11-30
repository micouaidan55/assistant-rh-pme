"""Chiffres des onglets Évaluation et Coûts d'un secteur, lus dans `secteurs/<nom>/resultats/complet_*_{tous,test}_*.json`
et `secteurs/<nom>/RESULTATS.md` (rien n'est recopié à la main)."""

import re
from pathlib import Path

from assistant_rh.config import EFFORT_RETENU, MODELE_RETENU
from assistant_rh.secteur import Secteur
from evals.metriques import calculer_metriques
from evals.run_complet import CONFIGS, OBJECTIFS, _questions, lire_resultats, tient

ORDRE = ["opus_low", "sonnet_low", "haiku", "opus_medium"]
NOMS_MODELES = {"claude-opus-5-5": "Claude Opus 5.5", "claude-sonnet-5-5": "Claude Sonnet 5.5",
                "claude-haiku-5-5": "Claude Haiku 5.5"}
EFFORTS = {"low": "effort bas", "medium": "effort moyen", "high": "effort haut"}

# Ce que veut dire chaque mesure, sans jargon.
EXPLICATIONS = {
    "article_retrouve": "Parmi les textes donnés à Claude, il y a bien tous les articles qui répondent.",
    "reponse_correcte": "La réponse dit la même chose que la réponse de référence validée par Michael.",
    "citations_fideles": "Le passage cité dit bien ce que la phrase de la réponse lui fait dire.",
    "affirmations_sans_source": "Phrases avec un chiffre ou un mot de règle (jours, préavis…) sans citation.",
    "refus_corrects": "Questions hors de ses textes où l'assistant refuse au lieu d'inventer.",
    "refus_a_tort": "Questions couvertes par ses textes où l'assistant refuse quand même.",
    "conflits_bien_tranches": "Des textes de niveaux différents se contredisent (loi, convention, contrat, document "
                              "interne…) : le bon texte est désigné, pour la bonne raison.",
    "cout_moyen_usd": "Prix payé à Claude pour une question (le juge n'est pas compté).",
    "temps_moyen_s": "Temps d'attente, recherche comprise.",
}


def nom_modele(modele: str) -> str:
    return NOMS_MODELES.get(modele, modele)


def nom_config(config: str) -> str:
    modele, effort = CONFIGS[config]
    return f"{nom_modele(modele)} ({EFFORTS.get(effort, effort)})"


def fichiers(secteur: Secteur) -> dict[str, Path]:
    """Dernier fichier complet par configuration, dans l'ordre d'affichage : passage sur toutes les questions
    (`complet_<config>_tous_<date>.json`) ou sur le seul jeu test (`complet_<config>_test_<date>.json`, mesure finale
    de la version 2). Le plus récent gagne ; à date égale, celui sur toutes les questions. Les essais nommés
    (`..._dev_sans_seuil_...`) ne sont pas lus."""
    trouves: dict[str, tuple[str, int, Path]] = {}
    for f in secteur.resultats_dir.glob("complet_*_2*.json"):
        m = re.fullmatch(r"complet_(.+)_(tous|test)_(\d{4}-\d{2}-\d{2})\.json", f.name)
        if m and m.group(1) in CONFIGS:
            rang = (m.group(3), m.group(2) == "tous", f)
            if m.group(1) not in trouves or rang[:2] > trouves[m.group(1)][:2]:
                trouves[m.group(1)] = rang
    return {c: trouves[c][2] for c in sorted(trouves, key=lambda c: ORDRE.index(c) if c in ORDRE else 99)}


def nb_questions(secteur: Secteur) -> int:
    """Nombre de questions validées du secteur (dev et test), quel que soit le jeu des fichiers de résultats."""
    return len(_questions(secteur, "tous")[1])


# Date du moteur figé de la version 2 : un fichier de résultats daté de ce jour ou après mesure la version 2.
DATE_VERSION_2 = "2026-11-30"


def versions(secteur: Secteur) -> dict[str, tuple[int, str]]:
    """(numéro de version du moteur, date JJ/MM/AAAA) de la mesure affichée, par configuration."""
    sortie = {}
    for c, f in fichiers(secteur).items():
        iso = re.search(r"(\d{4}-\d{2}-\d{2})\.json$", f.name).group(1)
        a, mo, j = iso.split("-")
        sortie[c] = (2 if iso >= DATE_VERSION_2 else 1, f"{j}/{mo}/{a}")
    return sortie


def versions_melangees(secteur: Secteur) -> bool:
    return len({v for v, _ in versions(secteur).values()}) > 1


def _noms(configs: list[str]) -> str:
    noms = [nom_config(c) for c in configs]
    return noms[0] if len(noms) == 1 else ", ".join(noms[:-1]) + " et " + noms[-1]


def legende_versions(secteur: Secteur) -> str:
    """Vide si toutes les colonnes mesurent la même version du moteur ; sinon, quelle colonne mesure quoi."""
    if not versions_melangees(secteur):
        return ""
    vs = versions(secteur)
    groupes: dict[tuple[int, str], list[str]] = {}
    for c, v in vs.items():
        groupes.setdefault(v, []).append(c)
    plus_recente = max(v for v, _ in vs.values())
    morceaux = [f"{_noms(cs)} : version {v}, {d}{'' if v == plus_recente else ', non remesuré' + ('s' if len(cs) > 1 else '')}"
                for (v, d), cs in sorted(groupes.items(), reverse=True)]
    return ("Versions mesurées : " + " ; ".join(morceaux) + ". Les colonnes ne sont donc pas comparées à moteur "
            "égal (la version 2 envoie 12 passages à Claude au lieu de 8).")


def phrase_jeu_test(secteur: Secteur) -> str:
    if versions_melangees(secteur):
        return ("Un tiers (les questions de **test**) n'a servi à aucun réglage : il a servi à la mesure de la "
                "version 1 puis à celle de la version 2, sans réglage dessus ; ce sont les chiffres ci-dessous.")
    return "Un tiers (les questions de **test**) n'a servi qu'à la mesure finale : ce sont les chiffres ci-dessous."


def disponibles(secteur: Secteur) -> bool:
    """Vrai si le secteur a au moins un fichier de résultats complet (sinon : « mesures à venir »)."""
    return secteur.resultats_dir.is_dir() and bool(fichiers(secteur))


def lignes(secteur: Secteur, config: str):
    _, ls = lire_resultats(secteur, fichiers(secteur)[config])
    return ls


def mesures(secteur: Secteur, jeu: str = "test") -> dict[str, dict]:
    return {c: calculer_metriques([l[:3] for l in lignes(secteur, c) if jeu == "tous" or l[0].jeu == jeu])
            for c in fichiers(secteur)}


def fmt(cle: str, v) -> str:
    if v is None:
        return "-"
    if cle == "affirmations_sans_source":
        return str(v)
    if cle == "cout_moyen_usd":
        return f"{v:.4f} $".replace(".", ",")
    if cle == "temps_moyen_s":
        return f"{v:.1f} s".replace(".", ",")
    return f"{100 * v:.0f} %"


def _colonne(c: str, vs: dict[str, tuple[int, str]] | None) -> str:
    """Nom de colonne d'une configuration ; avec `vs` (versions mélangées), suivi de sa version et de sa date."""
    return f"{nom_config(c)} · version {vs[c][0]} ({vs[c][1]})" if vs else nom_config(c)


def tableau_objectifs(m: dict[str, dict], vs: dict[str, tuple[int, str]] | None = None) -> list[dict]:
    """Une ligne par mesure : objectif, puis le résultat de chaque configuration (✓ tenu, ✗ manqué).
    `vs` : à donner quand les colonnes ne mesurent pas la même version du moteur."""
    rangs = []
    for cle, nom, objectif in OBJECTIFS:
        rang = {"Mesure": nom, "Objectif": objectif}
        for c, mc in m.items():
            rang[_colonne(c, vs)] = f"{fmt(cle, mc[cle])} {'✓' if tient(cle, mc[cle]) else '✗'}"
        rang["Ce que ça veut dire"] = EXPLICATIONS[cle]
        rangs.append(rang)
    return rangs


def objectifs_tenus(mc: dict) -> int:
    return sum(tient(cle, mc[cle]) for cle, _, _ in OBJECTIFS)


def config_retenue(secteur: Secteur) -> str | None:
    return next((c for c, (mod, eff) in CONFIGS.items() if (mod, eff) == (MODELE_RETENU, EFFORT_RETENU)
                 and c in fichiers(secteur)), None)


def pourquoi_retenu(secteur: Secteur, m: dict[str, dict]) -> str:
    c = config_retenue(secteur)
    if c is None or c not in m:
        return f"Modèle retenu : {nom_modele(MODELE_RETENU)}."
    tenus = {k: objectifs_tenus(v) for k, v in m.items()}
    vs = versions(secteur)
    autres = ", ".join(f"{nom_config(k)} : {n}" for k, n in tenus.items() if k != c)
    if autres and any(vs[k][0] != vs[c][0] for k in tenus if k != c):
        autres = (f"les autres, mesurés avec la version {min(v for v, _ in vs.values())} du moteur et non remesurés, "
                  f"donc pas à moteur égal : {autres}")
    elif autres:
        autres = f"les autres : {autres}"
    return (f"**Modèle retenu : {nom_config(c)}.** Règle : le moins cher qui tient tous les objectifs, sinon "
            f"celui qui en tient le plus. Il en tient **{tenus[c]} sur {len(OBJECTIFS)}** sur les questions de test"
            f"{f' ({autres})' if autres else ''}, pour "
            f"**{fmt('cout_moyen_usd', m[c]['cout_moyen_usd'])}** par question"
            f"{f' (version {vs[c][0]} du moteur, mesure du {vs[c][1]})' if len({v for v, _ in vs.values()}) > 1 else ''}.")


def relecture_en_attente(chemin: Path) -> bool:
    """`chemin` : `Secteur.resultats_md`."""
    try:
        return "en attente de relecture" in chemin.read_text(encoding="utf-8")
    except OSError:
        return True


def section(motif_titre: str, chemin: Path) -> str:
    """Texte sous le premier titre de RESULTATS.md qui commence par `motif_titre` (expression régulière),
    jusqu'au titre suivant, quel que soit son niveau (une sous-section n'est donc pas reprise)."""
    try:
        texte = chemin.read_text(encoding="utf-8")
    except OSError:
        return ""
    m = re.search(rf"^#+ {motif_titre}.*?$", texte, re.M)
    if not m:
        return ""
    suite = texte[m.end():]
    fin = re.search(r"^#+ ", suite, re.M)
    return suite[:fin.start() if fin else None].strip()


def couts_par_config(m: dict[str, dict], vs: dict[str, tuple[int, str]] | None = None) -> list[dict]:
    return [{"Configuration": _colonne(c, vs), "Coût moyen par question": fmt("cout_moyen_usd", mc["cout_moyen_usd"]),
             "Temps moyen": fmt("temps_moyen_s", mc["temps_moyen_s"]), "Questions envoyées à Claude": mc["n_appels"]}
            for c, mc in m.items()]


def couts_par_question(secteur: Secteur, config: str) -> list[dict]:
    return [{"Question": q.id, "Type": q.type, "Coût ($)": round(r.cout_usd, 4), "Temps (s)": round(r.duree_s, 1),
             "Refus avant Claude": r.cout_usd == 0}
            for q, r, _, _ in lignes(secteur, config) if q.jeu == "test"]
