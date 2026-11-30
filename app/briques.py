"""Onglet « Ce que chaque brique apporte » : la version complète contre chaque variante qui retire une brique,
lues dans `secteurs/<nom>/resultats/briques_<genre>_test_<date>.json` (écrits par `evals/briques.py`).
Rien n'est recopié à la main : les phrases ci-dessous disent ce que fait chaque brique, les chiffres viennent
des fichiers."""

import json
import re
from pathlib import Path

from app.resultats import fmt
from assistant_rh.secteur import Secteur
from evals.run_complet import OBJECTIFS

# Effectif de chaque mesure en taux : clé du nombre de cas dans les mesures (`calculer_metriques`).
EFFECTIFS = {"article_retrouve": "n_article_retrouve", "reponse_correcte": "n_reponse_correcte",
             "citations_fideles": "n_citations", "refus_corrects": "n_refus_corrects",
             "refus_a_tort": "n_refus_a_tort", "conflits_bien_tranches": "n_conflits"}
# Mesures où plus bas vaut mieux.
PLUS_BAS_MIEUX = ("affirmations_sans_source", "refus_a_tort", "cout_moyen_usd", "temps_moyen_s")
# Mesures de prix et de temps : montrées, mais elles ne décident pas si une brique « apporte » quelque chose.
PRIX_TEMPS = ("cout_moyen_usd", "temps_moyen_s")

# Ce que fait chaque brique, en une phrase sans jargon.
BRIQUES = {
    "reclassement": "Un second modèle relit les textes candidats et remet en tête ceux qui répondent vraiment "
                    "à la question.",
    "hybride": "On cherche à la fois par les mots exacts et par le sens, puis on mêle les deux listes.",
    "motscles": "La recherche par les mots exacts (numéro d'article, terme précis) s'ajoute à celle par le sens.",
    "sens": "La recherche par le sens retrouve un texte même quand il n'emploie pas les mots de la question.",
    "union": "Aux candidats trouvés par le sens, on ajoute les dix meilleurs trouvés par les mots exacts "
             "(numéro d'article, terme précis).",
    "socle": "Quand les textes trouvés sont de niveaux différents (loi, convention, contrat, document interne…), "
             "on joint les articles qui disent lequel l'emporte.",
    "verrou": "Si aucun texte trouvé n'est assez proche de la question, l'assistant refuse sans appeler Claude.",
}
SANS_EFFET = "n'apporte rien de mesurable sur ce secteur"
GENRES = {"recherche": "Recherche seule : le bon article est-il parmi les textes donnés à Claude ?",
          "bout_en_bout": "De bout en bout : toutes les mesures, avec le modèle retenu et le juge"}


def _compte(cle: str, mesures: dict) -> str:
    """Effectif d'une mesure : « 3 sur 5 » pour un taux, le nombre de questions envoyées à Claude pour le prix et
    le temps, rien pour un total (phrases sans source)."""
    v = mesures.get(cle)
    if cle in EFFECTIFS:
        n = mesures.get(EFFECTIFS[cle])
        return f"{round(v * n)} sur {n}" if v is not None and n else "-"
    if cle in PRIX_TEMPS and mesures.get("n_appels") is not None:
        return f"{mesures['n_appels']} appels à Claude"
    return ""


def _ecart(cle: str, a, b) -> tuple[float, str]:
    if a is None or b is None:
        return 0.0, "-"
    d = b - a
    if cle in EFFECTIFS:
        points = round(100 * b) - round(100 * a)
        if points == 0:
            return 0, "0 point"
        return points, f"{'+' if points > 0 else '−'}{abs(points)} point{'s' if abs(points) > 1 else ''}"
    if cle == "affirmations_sans_source":
        return d, "0" if d == 0 else f"{'+' if d > 0 else '−'}{abs(d)}"
    texte = f"{abs(d):.4f} $" if cle == "cout_moyen_usd" else f"{abs(d):.1f} s"
    return d, f"{'+' if d >= 0 else '−'}{texte}".replace(".", ",")


def ecarts(complet: dict, variante: dict) -> list[dict]:
    """Par mesure présente des deux côtés (dans l'ordre des objectifs) : valeur complète, valeur de la variante,
    écart (variante − complet, en points pour un taux) et effectifs (« 3 sur 5 »)."""
    sortie = []
    for cle, nom, _ in OBJECTIFS:
        if cle not in complet or cle not in variante:
            continue
        a, b = complet[cle], variante[cle]
        delta, ecart = _ecart(cle, a, b)
        mieux = None if not delta else (delta < 0) == (cle in PLUS_BAS_MIEUX)
        sortie.append({"cle": cle, "mesure": nom, "complet": fmt(cle, a), "variante": fmt(cle, b), "ecart": ecart,
                       "delta": delta, "mieux_sans": mieux, "effectif_complet": _compte(cle, complet),
                       "effectif_variante": _compte(cle, variante)})
    return sortie


def _valeur(l: dict, cote: str) -> str:
    eff = l[f"effectif_{cote}"]
    return f"{l[cote]} ({eff})" if eff else l[cote]


def phrase_brique(brique: str, lignes: list[dict], appels: tuple[int, int] | None = None) -> str:
    """Ce que fait la brique, puis ce que coûte de la retirer (mesures de qualité qui bougent), ou qu'elle
    n'apporte rien de mesurable. Le prix et le temps sont dits à part : ils bougent toujours un peu.
    `appels` : (questions envoyées à Claude avec la version complète, avec la variante)."""
    debut = BRIQUES.get(brique, "")
    qualite = [l for l in lignes if l["cle"] not in PRIX_TEMPS and l["delta"]]
    if not qualite:
        suite = f"Sans elle, rien ne change sur ces questions : elle {SANS_EFFET}."
    else:
        morceaux = [f"{l['mesure'].lower()} {_valeur(l, 'complet')} → {_valeur(l, 'variante')}"
                    f" ({'mieux' if l['mieux_sans'] else 'pire'} sans elle)" for l in qualite]
        suite = "Sans elle : " + " ; ".join(morceaux) + "."
    prix = [l for l in lignes if l["cle"] == "cout_moyen_usd" and l["delta"]]
    if prix:
        suite += f" Coût moyen par question envoyée à Claude : {prix[0]['complet']} → {prix[0]['variante']}."
    if appels and appels[0] != appels[1]:
        suite += f" Questions envoyées à Claude : {appels[0]} → {appels[1]}."
    return f"{debut} {suite}".strip()


def appels(complet: dict, variante: dict) -> tuple[int, int] | None:
    if "n_appels" in complet and "n_appels" in variante:
        return complet["n_appels"], variante["n_appels"]
    return None


def tableau(complet: dict, variantes: list[dict]) -> list[dict]:
    """Une ligne par mesure : la version complète, puis chaque variante avec son écart."""
    rangs: dict[str, dict] = {}
    for v in variantes:
        for l in ecarts(complet, v["mesures"]):
            rang = rangs.setdefault(l["cle"], {"Mesure": l["mesure"], "Version complète": _valeur(l, "complet")})
            rang[v["nom"]] = f"{_valeur(l, 'variante')} · écart {l['ecart']}"
    return list(rangs.values())


def fichiers(secteur: Secteur) -> dict[str, Path]:
    """Dernier fichier par genre (« recherche », « bout_en_bout »)."""
    trouves: dict[str, Path] = {}
    if not secteur.resultats_dir.is_dir():
        return trouves
    for f in sorted(secteur.resultats_dir.glob("briques_*.json")):
        m = re.fullmatch(r"briques_(recherche|bout_en_bout)_test_\d{4}-\d{2}-\d{2}\.json", f.name)
        if m:
            trouves[m.group(1)] = f
    return {g: trouves[g] for g in GENRES if g in trouves}


def lire(secteur: Secteur) -> dict[str, dict]:
    return {g: json.loads(f.read_text(encoding="utf-8")) for g, f in fichiers(secteur).items()}
