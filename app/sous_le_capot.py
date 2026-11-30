"""Volet « Sous le capot » sous chaque réponse : les 7 étapes du calcul, lues dans `Reponse.trace`.

Chaque étape commence par une phrase simple pour un lecteur non technique, puis donne les chiffres.
`textes_etapes` ne dépend pas de Streamlit (testable seul) ; `afficher_sous_le_capot` le met en page.
"""

import streamlit as st

from app.resultats import nom_modele
from assistant_rh.config import NB_PASSAGES
from assistant_rh.modeles import EtapeNotee, Reponse, Trace

TITRES = ["1. Mots-clés", "2. Sens", "3. Reclassement", "4. Règles de hiérarchie", "5. Ce que Claude a reçu",
          "6. Contrôle de la réponse", "7. Coût et temps"]
PHRASES = [
    "On cherche d'abord les mots exacts de la question (numéros d'articles, termes précis).",
    "En parallèle, on cherche les passages qui ont le même sens, même avec d'autres mots.",
    f"Un second modèle relit les candidats et garde les {NB_PASSAGES} plus utiles. Si même le meilleur est trop "
    "loin de la question, on refuse sans appeler Claude.",
    "Quand les passages viennent de textes de niveaux différents, on ajoute les articles qui disent lequel "
    "l'emporte.",
    "Voici exactement ce que Claude a reçu : la consigne et les passages, rien d'autre.",
    "Le code vérifie ensuite la réponse : chaque phrase importante doit citer un passage.",
    "Ce que la réponse a coûté et le temps qu'elle a pris.",
]
MAX_LISTE = 5  # passages montrés par étape de recherche
SANS_TRACE = "Sous le capot : détail non disponible pour cette réponse (calculée avant l'ajout de ce volet)."


def _liste(etapes: list[EtapeNotee]) -> str:
    morceaux = [f"{e.titre} ({e.note:.2f})" for e in etapes[:MAX_LISTE]]
    if len(etapes) > MAX_LISTE:
        morceaux.append(f"et {len(etapes) - MAX_LISTE} autres")
    return " ; ".join(morceaux)


def _pluriel(n: int, mot: str) -> str:
    return f"{n} {mot}{'s' if n > 1 else ''}"


def _recherche(phrase: str, etapes: list[EtapeNotee], quoi: str) -> str:
    if not etapes:
        return f"{phrase}\n\nAucun passage trouvé {quoi}."
    return f"{phrase}\n\nLes mieux classés {quoi} (score) : {_liste(etapes)}."


def _reclassement(t: Trace) -> str:
    if t.nb_candidats_reclassement == 0:
        chiffres = "Pas de reclassement pour cette réponse : les passages viennent directement de la recherche."
    else:
        chiffres = (f"{t.nb_candidats_reclassement} candidats relus, {len(t.reclasses)} gardés (note de 0 à 1) : "
                    f"{_liste(t.reclasses)}.")
    if t.seuil is None or t.note_max is None:
        verdict = "Pas de seuil de refus avant l'appel pour cette réponse."
    elif t.refus_avant_appel:
        verdict = (f"Note la plus haute {t.note_max:.2f}, sous le seuil de refus {t.seuil:.2f} : refus avant "
                   "l'appel, Claude n'est pas appelé.")
    else:
        verdict = f"Note la plus haute {t.note_max:.2f}, au-dessus du seuil de refus {t.seuil:.2f} : ✔ on continue."
    return f"{PHRASES[2]}\n\n{chiffres} {verdict}"


def _socle(t: Trace) -> str:
    if t.socle_ajoute:
        pourquoi = f" Pourquoi : {t.raison_socle}" if t.raison_socle else ""
        chiffres = f"Ajoutés : {', '.join(t.socle_ajoute)}.{pourquoi}"
    else:
        chiffres = "Rien d'ajouté : les passages retenus ne mélangent pas plusieurs niveaux de textes."
    if t.lies_ajoutes:
        chiffres += (f" Articles de loi liés aux clauses retenues, ajoutés aussi : {', '.join(t.lies_ajoutes)}"
                     f" (clause → loi qui la gouverne : {t.raison_lies}).")
    return f"{PHRASES[3]}\n\n{chiffres}"


def _envoye(t: Trace) -> str:
    if not t.appel_modele:
        raison = " (refus décidé avant l'appel)" if t.refus_avant_appel else ""
        return f"{PHRASES[4]}\n\nPas d'appel à Claude{raison} : rien n'a été envoyé."
    titres = " ; ".join(t.passages_envoyes) or "aucun"
    return f"{PHRASES[4]}\n\n{_pluriel(len(t.passages_envoyes), 'passage')} envoyés, dans l'ordre : {titres}."


def _controle(t: Trace) -> str:
    if not t.appel_modele:
        return f"{PHRASES[5]}\n\nPas de réponse de Claude à vérifier."
    return (f"{PHRASES[5]}\n\n{_pluriel(t.nb_citations, 'citation')} trouvées, "
            f"{_pluriel(t.phrases_sans_source, 'phrase')} sans source.")


def _cout(t: Trace) -> str:
    return (f"{PHRASES[6]}\n\nRecherche : {t.duree_recherche_s:.1f} s · Claude : {t.duree_modele_s:.1f} s · "
            f"coût Claude : {t.cout_claude_usd:.4f} $ (la recherche par le sens et le reclassement, chez Voyage AI, "
            "coûtent une fraction de centime et ne sont pas comptés).")


def textes_etapes(trace: Trace) -> list[tuple[str, str]]:
    """(titre, phrase simple puis chiffres) pour les 7 étapes, dans l'ordre du calcul."""
    textes = [
        _recherche(PHRASES[0], trace.motscles, "par mots-clés"),
        _recherche(PHRASES[1], trace.sens, "par le sens"),
        _reclassement(trace),
        _socle(trace),
        _envoye(trace),
        _controle(trace),
        _cout(trace),
    ]
    return list(zip(TITRES, textes))


def afficher_sous_le_capot(reponse: Reponse) -> None:
    """Volet replié sous la réponse ; message simple pour les réponses sans trace (anciens exemples)."""
    with st.expander("Sous le capot"):
        trace = reponse.trace
        if trace is None:
            st.caption(SANS_TRACE)
            return
        for i, (titre, texte) in enumerate(textes_etapes(trace)):
            phrase, chiffres = texte.split("\n\n", 1)
            st.markdown(f"**{titre}**  \n{phrase}")
            st.caption(chiffres)
            if i == 4 and trace.consigne:
                st.markdown("Consigne envoyée, telle quelle :")
                st.code(trace.consigne, language=None, wrap_lines=True)
            if i == 6 and trace.appel_modele:
                st.caption(f"Modèle qui a répondu : {nom_modele(reponse.modele)}.")
