"""Doubles de test partagés."""

import hashlib
from datetime import date

import numpy as np

from assistant_rh.modeles import Passage
from assistant_rh.recherche.motscles import tokeniser

DIM = 64


class FauxVectoriseur:
    """Vecteurs déterministes : sac de mots haché, normalisé."""

    def __init__(self):
        self.types_recus = []
        self.nb_appels = 0
        self.derniere_question = None

    def vectoriser(self, textes, type_entree):
        self.types_recus.append(type_entree)
        self.nb_appels += 1
        if type_entree == "query":
            self.derniere_question = textes[0]
        sortie = np.zeros((len(textes), DIM))
        for i, t in enumerate(textes):
            for mot in tokeniser(t):
                h = int(hashlib.md5(mot.encode()).hexdigest(), 16)
                sortie[i, h % DIM] += 1
        normes = np.linalg.norm(sortie, axis=1, keepdims=True)
        return sortie / np.where(normes == 0, 1, normes)


class _FauxMessages:
    def __init__(self, client, chemin):
        self._client = client
        self._chemin = chemin

    def create(self, **kwargs):
        self._client.appels.append((self._chemin, kwargs))
        return self._client.reponse


class _FauxBeta:
    def __init__(self, client):
        self.messages = _FauxMessages(client, "beta.messages")


class FauxClientAnthropic:
    """Enregistre les appels (`messages.create` et `beta.messages.create`), renvoie une réponse préparée."""

    def __init__(self, reponse):
        self.reponse = reponse
        self.appels: list[tuple[str, dict]] = []
        self.messages = _FauxMessages(self, "messages")
        self.beta = _FauxBeta(self)

    @property
    def nb_appels(self):
        return len(self.appels)


def citation_sr(index, texte_cite, source="s", titre="t"):
    """Citation `search_result_location` construite avec le type du SDK."""
    from anthropic.types.beta import BetaCitationSearchResultLocation
    return BetaCitationSearchResultLocation(
        type="search_result_location", cited_text=texte_cite, search_result_index=index,
        source=source, title=titre, start_block_index=0, end_block_index=1)


def fausse_reponse(blocs, stop_reason="end_turn", input_tokens=1000, output_tokens=100, model="claude-opus-5-5",
                   iterations=None):
    """`blocs` : liste de (texte, [citations]) ou d'objets bloc déjà construits. Types du SDK (bêta).
    `model` : le modèle qui a répondu ; `iterations` : détail `usage.iterations` (repli côté serveur)."""
    from anthropic.types.beta import BetaMessage, BetaTextBlock, BetaUsage
    contenu = [BetaTextBlock(type="text", text=b[0], citations=b[1] or None) if isinstance(b, tuple) else b
               for b in blocs]
    return BetaMessage(id="msg_faux", type="message", role="assistant", model=model,
                       content=contenu, stop_reason=stop_reason, stop_sequence=None,
                       usage=BetaUsage(input_tokens=input_tokens, output_tokens=output_tokens, iterations=iterations))


def iterations_repli(modele_decline, modele_servi, decline=(100, 10), servi=(1000, 100)):
    """`usage.iterations` d'un repli côté serveur : le modèle demandé décline, `modele_servi` répond."""
    from anthropic.types.beta import BetaFallbackMessageIterationUsage, BetaMessageIterationUsage
    return [BetaMessageIterationUsage(type="message", model=modele_decline, input_tokens=decline[0],
                                      output_tokens=decline[1], cache_read_input_tokens=0,
                                      cache_creation_input_tokens=0),
            BetaFallbackMessageIterationUsage(type="fallback_message", model=modele_servi, input_tokens=servi[0],
                                              output_tokens=servi[1], cache_read_input_tokens=0,
                                              cache_creation_input_tokens=0)]


class FauxReclasseur:
    """Note chaque texte par le nombre d'occurrences de « mariage » ; enregistre ce qu'il reçoit."""

    def __init__(self):
        self.nb_textes_recus = 0
        self.top_k_recu = None

    def reclasser(self, question, textes, top_k):
        self.nb_textes_recus = len(textes)
        self.top_k_recu = top_k
        notes = sorted(enumerate(textes), key=lambda x: -x[1].count("mariage"))
        return [(i, 1 / (1 + r)) for r, (i, _) in enumerate(notes[:top_k])]


def _gros_corpus(n=100):
    return [Passage(id=f"CT:L{i}", texte=f"mariage congé règle numéro {i} travail", article=f"L{i}",
                    titre_texte="Code du travail", niveau="loi", date_version=date(2026, 11, 20),
                    url=None, invente=False) for i in range(n)]


SOCLE_TEST = ["CT:L2253-1", "CT:L2253-3", "CT:L1321-3"]


def corpus_niveaux(niveau_mariage="convention"):
    """Corpus de 30 passages « mariage » (loi et `niveau_mariage`) + 3 articles de hiérarchie sans « mariage »."""
    passages = []
    for i in range(30):
        niveau = "loi" if i % 2 else niveau_mariage
        passages.append(Passage(id=f"X:{i}", texte=f"mariage congé règle numéro {i}", article=str(i),
                                titre_texte="Texte", niveau=niveau, date_version=date(2026, 11, 20),
                                url=None, invente=False))
    for ident in SOCLE_TEST:
        passages.append(Passage(id=ident, texte="hiérarchie des normes primauté", article=ident.split(":")[1],
                                titre_texte="Code du travail", niveau="loi", date_version=date(2026, 11, 20),
                                url=None, invente=False))
    return passages
