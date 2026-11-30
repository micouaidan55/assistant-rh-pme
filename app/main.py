"""Interface Streamlit « Un RAG fiable, deux secteurs » : `uv run streamlit run app/main.py`.

Un sélecteur de secteur (fiches de `secteurs/`, ou de `ASSISTANT_RH_SECTEURS` pour les tests), puis quatre onglets :
poser une question (5 exemples précalculés + question libre sous plafond, commun à tous les secteurs), évaluation,
coûts, ce que chaque brique apporte. Sous chaque réponse, le volet « Sous le capot ». Pour les tests, un faux assistant peut être placé dans
`st.session_state["assistant"]` : un objet (servi pour tous les secteurs) ou un dict {nom du secteur: assistant}.
"""

import html
import os
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))  # pour importer `app` et `evals`

import streamlit as st  # noqa: E402

from app import briques, resultats  # noqa: E402
from app.affichage import (autres_passages, date_des_textes, etiquette, passage_html, raison_lisible,  # noqa: E402
                           reponse_html, sources_citees, titre_court)
from app.exemples import charger_exemples, chemin_exemples  # noqa: E402
from app.plafond import Plafond, dossier_compteur, poser_question  # noqa: E402
from app.sous_le_capot import afficher_sous_le_capot  # noqa: E402
from assistant_rh.config import (AVERTISSEMENT, PLAFOND_QUESTIONS_JOUR, QUESTION_MAX,  # noqa: E402
                                 SECTEUR_DEFAUT, SECTEURS_DIR)
from assistant_rh.corpus.stockage import lire_passages  # noqa: E402
from assistant_rh.modeles import Reponse  # noqa: E402
from assistant_rh.pipeline import charger_assistant  # noqa: E402
from assistant_rh.secteur import Secteur, charger_secteur, secteurs_disponibles  # noqa: E402

st.set_page_config(page_title="Un RAG fiable, deux secteurs", page_icon="⚖️", layout="wide")

TITRE_COURT = 40  # au-delà, le niveau est nommé par son libellé (« convention collective ») plutôt que son titre


def _racine() -> str:
    """`ASSISTANT_RH_SECTEURS` (tests) remplace le dossier `secteurs/` du projet."""
    return os.environ.get("ASSISTANT_RH_SECTEURS") or str(SECTEURS_DIR)


@st.cache_resource
def _secteurs(racine: str) -> dict[str, Secteur]:
    """Titre affiché → secteur, le secteur par défaut en premier puis l'ordre alphabétique des dossiers."""
    noms = secteurs_disponibles(Path(racine))
    noms.sort(key=lambda n: n != SECTEUR_DEFAUT)
    secteurs = [charger_secteur(n, racine=Path(racine)) for n in noms]
    return {s.titre: s for s in secteurs}


@st.cache_data
def _dates(racine: str, nom: str) -> tuple[str, str, str]:
    """(date « à jour au », détail par niveau de texte officiel, libellés des documents inventés)."""
    secteur = charger_secteur(nom, racine=Path(racine))
    passages = lire_passages(secteur.passages_jsonl)
    par_niveau, titres, inventes = {}, {}, []
    for p in passages:
        if p.invente:
            libelle = secteur.niveaux.get(p.niveau, p.niveau)
            if libelle not in inventes:
                inventes.append(libelle)
            continue
        par_niveau[p.niveau] = max(par_niveau.get(p.niveau, p.date_version), p.date_version)
        titres.setdefault(p.niveau, set()).add(p.titre_texte)
    morceaux = []
    for niveau, jour in par_niveau.items():
        nom_texte = next(iter(titres[niveau])) if len(titres[niveau]) == 1 else ""
        if not nom_texte or len(nom_texte) > TITRE_COURT:
            nom_texte = secteur.niveaux.get(niveau, niveau)
        morceaux.append(f"{nom_texte} au {jour:%d/%m/%Y}")
    detail = ", ".join(morceaux)
    detail = detail[:1].upper() + detail[1:] + "." if detail else ""
    return f"{date_des_textes(passages):%d/%m/%Y}", detail, ", ".join(inventes)


@st.cache_resource(show_spinner="Chargement des textes et de l'index…")
def _assistant_reel(racine: str, nom: str):
    return charger_assistant(charger_secteur(nom, racine=Path(racine)))


def _assistant():
    faux = st.session_state.get("assistant")
    if isinstance(faux, dict):
        faux = faux.get(SECTEUR.nom)
    return faux or _assistant_reel(_racine(), SECTEUR.nom)


@st.cache_data
def _exemples(chemin: str) -> dict[str, dict]:
    return {q: r.model_dump(mode="json") for q, r in charger_exemples(Path(chemin)).items()}


SECTEURS = _secteurs(_racine())
if not SECTEURS:
    st.error("Aucun secteur trouvé (dossier `secteurs/`).")
    st.stop()

st.title("Un RAG fiable, deux secteurs")
_titre = st.radio("Secteur", list(SECTEURS), key="secteur", horizontal=True, label_visibility="collapsed")
SECTEUR = SECTEURS[_titre]
if st.session_state.get("secteur_affiche") != SECTEUR.nom:
    # changement de secteur : la réponse affichée et le message venaient de l'autre secteur
    st.session_state["secteur_affiche"] = SECTEUR.nom
    st.session_state.pop("affiche", None)
    st.session_state.pop("message", None)

DATE, DETAIL_DATES, INVENTES = _dates(_racine(), SECTEUR.nom)
TEXTE_AVERTISSEMENT = "⚠️ " + AVERTISSEMENT.format(date=DATE)
NOTE_INVENTES = f"Inventés pour la démo : {INVENTES}." if INVENTES else ""


def _afficher_reponse(question: str, reponse: Reponse, exemple: bool) -> None:
    st.markdown(f"**Question :** {html.escape(question)}")
    gauche, droite = st.columns([3, 2], gap="large")
    with gauche:
        st.subheader("Réponse")
        if reponse.refus:
            cherche = ", ".join(titre_court(p) for p in reponse.passages) or "aucun texte trouvé"
            st.warning(f"{reponse.texte}\n\n**Pourquoi :** {raison_lisible(reponse.raison_refus)}\n\n"
                       f"**Ce qui a été cherché :** {cherche}")
        else:
            st.markdown(reponse_html(reponse), unsafe_allow_html=True)
            if reponse.phrases_sans_source:
                st.caption("Souligné en orange : phrase sans source. Passez la souris dessus pour en savoir plus.")
        if exemple:
            st.caption("Réponse préparée à l'avance (exemple) : gratuite, elle ne compte pas dans la limite du jour.")
        else:
            st.caption(f"Coût de cette question : {reponse.cout_usd:.3f} $ · {reponse.duree_s:.1f} s · "
                       f"{resultats.nom_modele(reponse.modele)}".replace(".", ",", 2))
        st.caption(TEXTE_AVERTISSEMENT)
        afficher_sous_le_capot(reponse)
    with droite:
        st.subheader("Sources")
        sources = sources_citees(reponse)
        if sources:
            st.caption("Cliquez sur une source pour lire le passage ; le texte cité est surligné.")
        elif not reponse.refus:
            st.caption("Aucune source citée.")
        for s in sources:
            with st.expander(f"[{s.numero}] {titre_court(s.passage)}"):
                st.markdown(etiquette(s.passage, SECTEUR.niveaux))
                st.markdown(passage_html(s.passage.texte, s.extraits), unsafe_allow_html=True)
        autres = autres_passages(reponse, SECTEUR.socle)
        if autres:
            titre = (f"Textes consultés ({len(autres)})" if reponse.refus
                     else f"Autres textes consultés ({len(autres)}), lus mais pas cités")
            with st.expander(titre):
                for p, socle in autres:
                    role = (" · *règle qui dit quel texte l'emporte, toujours donnée quand plusieurs niveaux "
                            "de textes se croisent*") if socle else ""
                    st.markdown(f"**{titre_court(p)}**{role}  \n{etiquette(p, SECTEUR.niveaux)}")
                    st.markdown(passage_html(p.texte, []), unsafe_allow_html=True)
                    st.divider()


def onglet_question() -> None:
    st.markdown(
        f"**{SECTEUR.titre}.** {SECTEUR.description} L'assistant cherche dans ces textes, puis répond en citant "
        "ses sources. S'il ne trouve pas la réponse dans ces textes, il le dit au lieu d'inventer.")

    exemples = _exemples(str(chemin_exemples(SECTEUR)))
    st.markdown("**Exemples** (réponses préparées à l'avance, instantanées) :")
    for i, q in enumerate(SECTEUR.exemples):
        if st.button(q, key=f"exemple-{i}", disabled=q not in exemples):
            st.session_state["affiche"] = {"question": q, "reponse": exemples[q], "exemple": True,
                                           "secteur": SECTEUR.nom}
            st.session_state.pop("message", None)
    if len(exemples) < len(SECTEUR.exemples):
        st.caption("Exemples indisponibles : lancer `uv run python scripts/precalculer_exemples.py`.")

    plafond = Plafond(dossier_compteur() / "compteur.json", PLAFOND_QUESTIONS_JOUR)
    question = st.text_area("Votre question", key="question", max_chars=QUESTION_MAX + 200, height=90,
                            placeholder="Combien de jours de congé pour un mariage ?")
    if st.button("Demander", type="primary"):
        with st.spinner("Recherche dans les textes, puis réponse de Claude…"):
            reponse, message = poser_question(question, _assistant, plafond)
        if reponse is not None:
            st.session_state["affiche"] = {"question": question.strip(), "reponse": reponse.model_dump(mode="json"),
                                           "exemple": False, "secteur": SECTEUR.nom}
            st.session_state.pop("message", None)
        else:
            st.session_state["message"] = message
            st.session_state.pop("affiche", None)
    st.caption(f"Questions libres posées aujourd'hui : {plafond.nombre_du_jour()} sur {plafond.limite} "
               "(limite de la démo, remise à zéro à minuit, heure de Paris).")

    message = st.session_state.get("message")
    if message:
        if "ne répond pas" in message:
            st.error(message)
        else:
            st.warning(message)
    affiche = st.session_state.get("affiche")
    if affiche and affiche.get("secteur") == SECTEUR.nom:
        st.divider()
        _afficher_reponse(affiche["question"], Reponse.model_validate(affiche["reponse"]), affiche["exemple"])


MESURES_A_VENIR = ("Mesures à venir pour ce secteur : le jeu de questions et l'évaluation complète ne sont pas "
                   "encore faits.")


@st.cache_data
def _evaluation(racine: str, nom: str):
    secteur = charger_secteur(nom, racine=Path(racine))
    m = resultats.mesures(secteur, "test")
    vs = resultats.versions(secteur) if resultats.versions_melangees(secteur) else None
    return (m, resultats.tableau_objectifs(m, vs), resultats.pourquoi_retenu(secteur, m),
            resultats.couts_par_config(m, vs), resultats.nb_questions(secteur), resultats.legende_versions(secteur),
            resultats.phrase_jeu_test(secteur))


def onglet_evaluation() -> None:
    if not resultats.disponibles(SECTEUR):
        st.info(MESURES_A_VENIR)
        return
    try:
        m, tableau, pourquoi, _, nb, legende, phrase_test = _evaluation(_racine(), SECTEUR.nom)
    except (FileNotFoundError, KeyError) as e:
        st.info(f"Résultats d'évaluation absents ({e}).")
        return
    st.markdown(
        f"Avant tout réglage, {nb} questions ont été écrites avec leur réponse de référence, "
        f"puis validées par Michael. {phrase_test} Chaque réponse est notée par un juge (Claude Opus 5.5) qui la "
        "compare à la référence et vérifie chaque citation.")
    st.markdown(pourquoi)
    if legende:
        st.info(legende)
    st.dataframe(tableau, hide_index=True)
    retenue = resultats.config_retenue(SECTEUR) or next(iter(m))
    n_test, n_comptees = m[retenue]["n_questions"], m[retenue]["n_reponse_correcte"]
    st.caption(f"✓ objectif tenu · ✗ objectif manqué. {n_test} questions de test ; sur les {n_comptees} qui ne "
               f"doivent pas être refusées, une question pèse {f'{100 / n_comptees:.1f}'.replace('.', ',')} points."
               if n_comptees else "✓ objectif tenu · ✗ objectif manqué.")
    etat = ("**en attente**" if resultats.relecture_en_attente(SECTEUR.resultats_md)
            else f"faite (voir `secteurs/{SECTEUR.nom}/RESULTATS.md`)")
    st.markdown(f"**Relecture humaine** d'un échantillon de 10 réponses par Michael, pour vérifier le juge : {etat}.")
    erreurs = resultats.section("Erreurs commentées : Sonnet", SECTEUR.resultats_md)
    if erreurs:
        with st.expander("Les erreurs, une par une (modèle retenu, questions de test)"):
            st.markdown(erreurs)
    sans_source = resultats.section(r"Les \d+ « affirmations sans source »", SECTEUR.resultats_md)
    if sans_source:
        with st.expander("Pourquoi des « affirmations sans source » ?"):
            st.markdown(sans_source)


def onglet_couts() -> None:
    if not resultats.disponibles(SECTEUR):
        st.info(MESURES_A_VENIR)
        return
    try:
        m, _, _, couts, _, legende, _ = _evaluation(_racine(), SECTEUR.nom)
    except (FileNotFoundError, KeyError) as e:
        st.info(f"Résultats d'évaluation absents ({e}).")
        return
    st.markdown("Ce que coûte une question à Claude, et le temps d'attente, sur les questions de test "
                "(les refus décidés avant d'appeler Claude ne coûtent rien et ne sont pas comptés).")
    if legende:
        st.info(legende)
    st.dataframe(couts, hide_index=True)
    retenue = resultats.config_retenue(SECTEUR)
    if retenue:
        cout = m[retenue]["cout_moyen_usd"]
        st.markdown(f"Avec le modèle retenu ({resultats.nom_config(retenue)}) et la limite de "
                    f"{PLAFOND_QUESTIONS_JOUR} questions libres par jour, la démo coûte environ "
                    f"**{PLAFOND_QUESTIONS_JOUR * cout:.2f} $ par jour**".replace(".", ",") +
                    ", tant que le service ne redémarre pas (le compteur repart à zéro à chaque réveil du "
                    "serveur gratuit ; la dépense est bornée par la limite mensuelle de la clé API de la démo). "
                    "Les 5 exemples ne coûtent rien : leurs réponses sont calculées une fois pour toutes.")
        st.markdown("**Question par question (modèle retenu, jeu de test)**")
        detail = resultats.couts_par_question(SECTEUR, retenue)
        st.bar_chart({d["Question"]: d["Coût ($)"] for d in detail}, x_label="question", y_label="coût ($)")
        st.dataframe(detail, hide_index=True)
    st.caption("Non comptés : la recherche par le sens et le reclassement (Voyage AI), quelques centimes pour "
               "toute l'évaluation, et le juge (environ 0,02 $ par réponse jugée), qui ne sert qu'à la mesure.")


@st.cache_data
def _briques(racine: str, nom: str) -> dict[str, dict]:
    return briques.lire(charger_secteur(nom, racine=Path(racine)))


def onglet_briques() -> None:
    try:
        donnees = _briques(_racine(), SECTEUR.nom)
    except (OSError, ValueError, KeyError) as e:
        st.info(f"Résultats des briques illisibles ({e}).")
        return
    if not donnees:
        st.info("Ce que chaque brique apporte n'est pas encore mesuré pour ce secteur.")
        return
    st.markdown(
        "L'assistant est fait de plusieurs briques. Pour savoir ce que chacune apporte, on la retire et on "
        "remesure sur les questions de **test**, en gardant tout le reste. Ces mesures décrivent le moteur figé : "
        "aucun réglage n'a été fait d'après elles.")
    st.caption("Les effectifs sont petits (« 3 sur 5 » : 3 questions réussies sur 5) : une seule question peut "
               "faire bouger un pourcentage de 5 à 20 points. Un écart d'une ou deux questions n'est pas une "
               "preuve.")
    for genre, d in donnees.items():
        st.subheader(briques.GENRES[genre])
        if d.get("note"):
            st.caption(d["note"])
        for v in d["variantes"]:
            phrase = briques.phrase_brique(v["brique"], briques.ecarts(d["complet"], v["mesures"]),
                                           briques.appels(d["complet"], v["mesures"]))
            st.markdown(f"**{v['nom']}.** {phrase}")
            if v.get("precision"):
                st.caption(v["precision"])
        st.dataframe(briques.tableau(d["complet"], d["variantes"]), hide_index=True)


st.warning(TEXTE_AVERTISSEMENT)
st.caption(f"{DETAIL_DATES} {NOTE_INVENTES}".strip())

onglet1, onglet2, onglet3, onglet4 = st.tabs(["Poser une question", "Évaluation", "Coûts",
                                              "Ce que chaque brique apporte"])
with onglet1:
    onglet_question()
with onglet2:
    onglet_evaluation()
with onglet3:
    onglet_couts()
with onglet4:
    onglet_briques()

st.divider()
st.caption("Source : DILA / Légifrance, Licence Ouverte / Open Licence 2.0 (Etalab), "
           "https://www.etalab.gouv.fr/licence-ouverte-open-licence/ ; textes redécoupés par article. "
           "Les documents d'entreprise de chaque secteur sont inventés pour la démo.")
