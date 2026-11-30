"""Le pipeline complet : question → recherche → verrou → Claude → contrôle → réponse citée."""

import os
import time

import anthropic
import voyageai.error
from dotenv import load_dotenv

from assistant_rh.config import (CONTEXTE_PASSAGES, EFFORT_REPONSE, EFFORT_RETENU, MODE_RECHERCHE, MODELE_RETENU,
                                 QUESTION_MAX)
from assistant_rh.corpus.contexte import lire_contextes
from assistant_rh.corpus.stockage import lire_passages
from assistant_rh.couts import cout_reponse
from assistant_rh.modeles import Reponse, Trace
from assistant_rh.recherche.hybride import NOTES_AJOUTEES, Mode, Recherche
from assistant_rh.recherche.motscles import IndexMotsCles
from assistant_rh.recherche.reclassement import ReclasseurVoyage
from assistant_rh.recherche.vecteurs import IndexVecteurs, VectoriseurVoyage
from assistant_rh.reponse.controle import controle_apres_appel, refus_avant_appel
from assistant_rh.reponse.generation import blocs_search_result, generer
from assistant_rh.secteur import Secteur, verifier_secteur

MESSAGE_QUESTION_VIDE = "Posez une question sur le droit du travail (congés, préavis, durée du travail…)."

# Pannes du service (réseau, quota, clé refusée, erreur serveur, erreur Voyage) : jamais les erreurs de programmation.
_PANNES = (anthropic.APIConnectionError, anthropic.RateLimitError, anthropic.AuthenticationError,
           voyageai.error.VoyageError)


class ServiceIndisponible(Exception):
    """Claude ou Voyage ne répond pas (ou la clé manque) ; l'erreur d'origine est dans `__cause__`."""


class Assistant:
    """`consigne` et `message_refus` viennent du secteur (`Secteur.consigne`, `Secteur.message_refus`)."""

    def __init__(self, recherche: Recherche, client, modele: str, mode: Mode, seuils: dict[str, float],
                 effort: str = EFFORT_REPONSE, *, consigne: str, message_refus: str):
        self._recherche = recherche
        self._consigne = consigne
        self._message_refus = message_refus
        self._effort = effort
        self._client = client
        self._modele = modele
        self._mode = mode
        self._seuils = seuils

    def repondre(self, question: str) -> Reponse:
        debut = time.perf_counter()
        question = question.strip()[:QUESTION_MAX]
        if not question:
            return Reponse(texte=MESSAGE_QUESTION_VIDE, citations=[], refus=True, raison_refus="question vide",
                           phrases_sans_source=[], passages=[], cout_usd=0.0,
                           duree_s=time.perf_counter() - debut, modele=self._modele, trace=Trace())
        try:
            notes, detail = self._recherche.rechercher_detaille(question, self._mode)
            passages = [pn.passage for pn in notes]
            fin_recherche = time.perf_counter()
            seuil, note_max = self._seuil_et_note_max(notes)

            raison = refus_avant_appel(notes, self._seuils)
            if raison:
                trace = Trace(**detail.model_dump(), seuil=seuil, note_max=note_max, refus_avant_appel=True,
                              duree_recherche_s=fin_recherche - debut)
                return self._refus(raison, passages, 0.0, debut, trace=trace)

            resultat = generer(question, notes, self._modele, self._client, consigne=self._consigne,
                               effort=self._effort)
            fin_modele = time.perf_counter()
        except _PANNES as e:
            raise ServiceIndisponible(str(e) or type(e).__name__) from e
        except anthropic.APIStatusError as e:
            if e.status_code >= 500:
                raise ServiceIndisponible(str(e)) from e
            raise

        # Coût et modèle d'après le modèle qui a réellement répondu (repli côté serveur possible).
        modele = resultat.modele or self._modele
        cout = cout_reponse(resultat.usage, modele)
        refus, sans_source = controle_apres_appel(resultat)
        trace = Trace(**detail.model_dump(), seuil=seuil, note_max=note_max, appel_modele=True,
                      consigne=self._consigne, passages_envoyes=[b["title"] for b in blocs_search_result(notes)],
                      nb_citations=len(resultat.citations), phrases_sans_source=len(sans_source),
                      cout_claude_usd=cout, duree_recherche_s=fin_recherche - debut,
                      duree_modele_s=fin_modele - fin_recherche)
        if refus:
            return self._refus(resultat.raison_refus or "Aucune citation dans la réponse.", passages, cout, debut,
                               modele, trace=trace)
        return Reponse(texte=resultat.texte, citations=resultat.citations, refus=False, raison_refus=None,
                       phrases_sans_source=sans_source, passages=passages, cout_usd=cout,
                       duree_s=time.perf_counter() - debut, modele=modele, appuis=resultat.appuis, trace=trace)

    def _seuil_et_note_max(self, notes) -> tuple[float | None, float | None]:
        """Meilleure note de pertinence (socle et articles liés exclus) et seuil de son type de note (None s'il n'y en a pas)."""
        notees = [pn for pn in notes if pn.note_type not in NOTES_AJOUTEES]
        if not notees:
            return None, None
        meilleur = max(notees, key=lambda pn: pn.note)
        return self._seuils.get(meilleur.note_type), meilleur.note

    def _refus(self, raison: str, passages, cout: float, debut: float, modele: str | None = None, *,
               trace: Trace) -> Reponse:
        return Reponse(texte=self._message_refus, citations=[], refus=True, raison_refus=raison,
                       phrases_sans_source=[], passages=passages, cout_usd=cout,
                       duree_s=time.perf_counter() - debut, modele=modele or self._modele, trace=trace)


def charger_assistant(secteur: Secteur) -> Assistant:
    """Assistant réel du secteur : lit ses passages et son index (`secteurs/<nom>/`), sa fiche (socle, articles liés, seuils,
    consigne) et `config.py` (modèle, effort, mode), crée les clients Voyage et Anthropic."""
    index_dir, passages_jsonl = secteur.index_dir, secteur.passages_jsonl
    for nom in ("vecteurs.npy", "ids.json", "bm25.pkl"):
        if not (index_dir / nom).exists():
            raise FileNotFoundError(f"Index absent : {index_dir / nom}. Construire les index avant de lancer l'assistant.")
    if not passages_jsonl.exists():
        raise FileNotFoundError(f"Passages absents : {passages_jsonl}. Lancer la collecte du corpus d'abord.")

    load_dotenv()
    for cle in ("VOYAGE_API_KEY", "ANTHROPIC_API_KEY"):
        if not os.environ.get(cle):
            raise ServiceIndisponible(f"{cle} absente : la mettre dans .env ou dans l'environnement.")

    passages = lire_passages(passages_jsonl)
    verifier_secteur(secteur, passages)
    recherche = Recherche(passages, IndexMotsCles.charger(index_dir / "bm25.pkl"), IndexVecteurs.charger(index_dir),
                          VectoriseurVoyage(), ReclasseurVoyage(), socle_ids=secteur.socle,
                          articles_lies=secteur.articles_lies, max_articles_lies=secteur.max_articles_lies,
                          contextes=lire_contextes(index_dir / "contextes.json", CONTEXTE_PASSAGES))
    return Assistant(recherche, anthropic.Anthropic(), MODELE_RETENU, MODE_RECHERCHE, dict(secteur.seuils),
                     effort=EFFORT_RETENU, consigne=secteur.consigne, message_refus=secteur.message_refus)
