"""Plafond de questions libres par jour (heure de Paris), pour protéger le compte API de la démo.

Le compteur est un petit fichier JSON `{date_paris: n}` dans `ASSISTANT_RH_COMPTEUR_DIR` (par défaut
`data/compteur/`). Sur Render gratuit, il n'y a pas de disque durable, et le service se met en veille après
quelques minutes sans visite : chaque réveil ou redémarrage remet le compteur à zéro. Le plafond limite donc
les abus dans une même session du service, il ne borne pas la dépense du jour. Le vrai garde-fou est hors du
code : une clé Anthropic dédiée à la démo avec une limite de dépense mensuelle, et une limite côté Voyage.
"""

import json
import os
import threading
from collections.abc import Callable
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import anthropic
import voyageai.error

from assistant_rh.config import DATA_DIR, QUESTION_MAX
from assistant_rh.pipeline import ServiceIndisponible

PARIS = ZoneInfo("Europe/Paris")
_VERROU = threading.Lock()  # les sessions Streamlit tournent dans le même processus

MESSAGE_VIDE = "Écrivez votre question dans le cadre, puis cliquez sur « Demander »."
MESSAGE_TROP_LONGUE = "Votre question est trop longue ({n} caractères) : {max} caractères au plus."
MESSAGE_PLAFOND = ("La limite de {limite} questions par jour est atteinte pour cette démo (elle protège le compte "
                   "de l'auteur). Revenez demain, ou essayez les exemples ci-dessus : ils restent disponibles.")
MESSAGE_PANNE = ("Le service ne répond pas pour le moment. Réessayez dans quelques minutes ; les exemples "
                 "ci-dessus restent disponibles. Votre question n'a pas été comptée.")

# Pannes du service : clé absente ou refusée, réseau, quota, erreur de l'API (même une 400) ou de Voyage,
# index ou passages absents au chargement (`charger_assistant` lève alors FileNotFoundError).
_PANNES = (ServiceIndisponible, anthropic.APIError, voyageai.error.VoyageError, FileNotFoundError)


def dossier_compteur() -> Path:
    return Path(os.environ.get("ASSISTANT_RH_COMPTEUR_DIR") or DATA_DIR / "compteur")


class Plafond:
    def __init__(self, chemin: Path, limite: int, maintenant: Callable[[], datetime] = lambda: datetime.now(PARIS)):
        self._chemin = Path(chemin)
        self._limite = limite
        self._maintenant = maintenant

    @property
    def limite(self) -> int:
        return self._limite

    def _jour(self) -> str:
        return self._maintenant().astimezone(PARIS).date().isoformat()

    def _lire(self) -> dict[str, int]:
        try:
            donnees = json.loads(self._chemin.read_text(encoding="utf-8"))
            return donnees if isinstance(donnees, dict) else {}
        except (OSError, ValueError):
            return {}  # absent ou abîmé : on repart de zéro

    def nombre_du_jour(self) -> int:
        n = self._lire().get(self._jour(), 0)
        return n if isinstance(n, int) else 0

    def peut_poser(self) -> bool:
        with _VERROU:  # même verrou que `compter` : pas de lecture pendant une écriture
            return self.nombre_du_jour() < self._limite

    def compter(self) -> None:
        with _VERROU:
            jour = self._jour()
            n = self.nombre_du_jour()
            self._chemin.parent.mkdir(parents=True, exist_ok=True)
            tmp = self._chemin.with_suffix(".tmp")
            tmp.write_text(json.dumps({jour: n + 1}), encoding="utf-8")  # seul le jour en cours est gardé
            tmp.replace(self._chemin)


def poser_question(question: str, obtenir_assistant: Callable, plafond: Plafond):
    """(réponse, None) si l'assistant a répondu, sinon (None, message pour l'utilisateur).

    Seules les questions auxquelles l'assistant a répondu (réponse ou refus) sont comptées : une question vide,
    trop longue, bloquée par le plafond ou tombée en panne ne l'est pas.
    """
    question = question.strip()
    if not question:
        return None, MESSAGE_VIDE
    if len(question) > QUESTION_MAX:
        return None, MESSAGE_TROP_LONGUE.format(n=len(question), max=QUESTION_MAX)
    if not plafond.peut_poser():
        return None, MESSAGE_PLAFOND.format(limite=plafond.limite)
    try:
        reponse = obtenir_assistant().repondre(question)
    except _PANNES:
        return None, MESSAGE_PANNE
    try:
        plafond.compter()
    except OSError:
        pass  # la réponse est déjà payée : on la montre même si le compteur ne peut pas être écrit
    return reponse, None
