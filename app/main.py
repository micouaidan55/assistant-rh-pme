"""Interface Streamlit de l'assistant RH : `uv run streamlit run app/main.py`.

Trois onglets : poser une question (5 exemples précalculés + question libre sous plafond), évaluation, coûts.
Pour les tests, un faux assistant peut être placé dans `st.session_state["assistant"]`.
"""

import html
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))  # pour importer `app` et `evals`

import streamlit as st  # noqa: E402

from app import resultats  # noqa: E402
from app.affichage import (autres_passages, date_des_textes, etiquette, passage_html, raison_lisible,  # noqa: E402
                           reponse_html, sources_citees, titre_court)
from app.exemples import charger_exemples, chemin_exemples  # noqa: E402
from app.plafond import Plafond, dossier_compteur, poser_question  # noqa: E402
from assistant_rh.config import (AVERTISSEMENT, PLAFOND_QUESTIONS_JOUR, QUESTION_MAX,  # noqa: E402
                                 SECTEUR_DEFAUT)
from assistant_rh.corpus.stockage import lire_passages  # noqa: E402
from assistant_rh.modeles import Reponse  # noqa: E402
from assistant_rh.pipeline import charger_assistant  # noqa: E402
from assistant_rh.secteur import charger_secteur  # noqa: E402

st.set_page_config(page_title="Assistant RH · cabinets dentaires", page_icon="⚖️", layout="wide")

SECTEUR = charger_secteur(SECTEUR_DEFAUT)  # le choix du secteur viendra plus tard


@st.cache_data
def _dates() -> tuple[str, str]:
    passages = lire_passages(SECTEUR.passages_jsonl)
    par_niveau = {}
    for p in passages:
        if not p.invente:
            par_niveau[p.niveau] = max(par_niveau.get(p.niveau, p.date_version), p.date_version)
    detail = (f"Code du travail au {par_niveau['loi']:%d/%m/%Y}, convention collective au "
              f"{par_niveau['convention']:%d/%m/%Y}.")
    return f"{date_des_textes(passages):%d/%m/%Y}", detail


@st.cache_resource(show_spinner="Chargement des textes et de l'index…")
def _assistant_reel():
    return charger_assistant(SECTEUR)


def _assistant():
    return st.session_state.get("assistant") or _assistant_reel()


@st.cache_data
def _exemples(chemin: str) -> dict[str, dict]:
    return {q: r.model_dump(mode="json") for q, r in charger_exemples(Path(chemin)).items()}


DATE, DETAIL_DATES = _dates()
TEXTE_AVERTISSEMENT = "⚠️ " + AVERTISSEMENT.format(date=DATE)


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
    with droite:
        st.subheader("Sources")
        sources = sources_citees(reponse)
        if sources:
            st.caption("Cliquez sur une source pour lire le passage ; le texte cité est surligné.")
        elif not reponse.refus:
            st.caption("Aucune source citée.")
        for s in sources:
            with st.expander(f"[{s.numero}] {titre_court(s.passage)}"):
                st.markdown(etiquette(s.passage))
                st.markdown(passage_html(s.passage.texte, s.extraits), unsafe_allow_html=True)
        autres = autres_passages(reponse, SECTEUR.socle)
        if autres:
            titre = (f"Textes consultés ({len(autres)})" if reponse.refus
                     else f"Autres textes consultés ({len(autres)}), lus mais pas cités")
            with st.expander(titre):
                for p, socle in autres:
                    role = (" · *règle qui dit quel texte l'emporte, toujours donnée quand plusieurs niveaux "
                            "de textes se croisent*") if socle else ""
                    st.markdown(f"**{titre_court(p)}**{role}  \n{etiquette(p)}")
                    st.markdown(passage_html(p.texte, []), unsafe_allow_html=True)
                    st.divider()


def onglet_question() -> None:
    st.markdown(
        "Posez une question de droit du travail sur un cabinet dentaire. L'assistant cherche dans le Code du "
        "travail, la convention collective des cabinets dentaires (IDCC 1619) et deux documents **inventés** "
        "du « Cabinet dentaire des Tilleuls » (règlement intérieur, accord d'entreprise), puis répond en citant "
        "ses sources. S'il ne trouve pas la réponse dans ces textes, il le dit au lieu d'inventer.")

    exemples = _exemples(str(chemin_exemples(SECTEUR)))
    st.markdown("**Exemples** (réponses préparées à l'avance, instantanées) :")
    for i, q in enumerate(SECTEUR.exemples):
        if st.button(q, key=f"exemple-{i}", disabled=q not in exemples):
            st.session_state["affiche"] = {"question": q, "reponse": exemples[q], "exemple": True}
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
                                           "exemple": False}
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
    if affiche:
        st.divider()
        _afficher_reponse(affiche["question"], Reponse.model_validate(affiche["reponse"]), affiche["exemple"])


@st.cache_data
def _evaluation():
    m = resultats.mesures(SECTEUR, "test")
    return (m, resultats.tableau_objectifs(m), resultats.pourquoi_retenu(SECTEUR, m), resultats.couts_par_config(m),
            {c: len(resultats.lignes(SECTEUR, c)) for c in m})


def onglet_evaluation() -> None:
    try:
        m, tableau, pourquoi, _, nb = _evaluation()
    except (FileNotFoundError, KeyError) as e:
        st.info(f"Résultats d'évaluation absents ({e}).")
        return
    st.markdown(
        f"Avant tout réglage, {max(nb.values())} questions ont été écrites avec leur réponse de référence, "
        "puis validées par Michael. Un tiers (les questions de **test**) n'a servi qu'à la mesure finale : "
        "ce sont les chiffres ci-dessous. Chaque réponse est notée par un juge (Claude Opus 5.5) qui la compare "
        "à la référence et vérifie chaque citation.")
    st.markdown(pourquoi)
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
    try:
        m, _, _, couts, _ = _evaluation()
    except (FileNotFoundError, KeyError) as e:
        st.info(f"Résultats d'évaluation absents ({e}).")
        return
    st.markdown("Ce que coûte une question à Claude, et le temps d'attente, sur les questions de test "
                "(les refus décidés avant d'appeler Claude ne coûtent rien et ne sont pas comptés).")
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


st.title("Assistant RH · Cabinets dentaires (IDCC 1619)")
st.warning(TEXTE_AVERTISSEMENT)
st.caption(f"{DETAIL_DATES} Le règlement intérieur et l'accord d'entreprise sont inventés pour la démo.")

onglet1, onglet2, onglet3 = st.tabs(["Poser une question", "Évaluation", "Coûts"])
with onglet1:
    onglet_question()
with onglet2:
    onglet_evaluation()
with onglet3:
    onglet_couts()

st.divider()
st.caption("Source : DILA / Légifrance, Licence Ouverte / Open Licence 2.0 (Etalab), "
           "https://www.etalab.gouv.fr/licence-ouverte-open-licence/ ; textes redécoupés par article. "
           "Le règlement intérieur et l'accord d'entreprise du cabinet sont inventés.")
