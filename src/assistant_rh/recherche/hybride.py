"""Recherche des passages : mots-clés, sens, hybride (RRF) et hybride + reclassement.

Après les passages retenus, le socle de hiérarchie des normes (`socle_ids`, fiche du secteur) peut être ajouté
(note_type « socle », sans note de pertinence) selon `REGLE_SOCLE`. Puis les articles liés (`articles_lies`,
fiche du secteur) : quand une clause interne (CGV, guide…) est retenue, les articles de loi qui la gouvernent
sont ajoutés (note_type « lie », sans note de pertinence). Fiche sans articles liés : aucun effet.
"""

from typing import Literal

from pydantic import BaseModel

from assistant_rh.config import (FENETRE_DIVERSITE, NB_CANDIDATS, NB_CANDIDATS_MOTSCLES, NB_CANDIDATS_RECLASSEMENT,
                                 NB_PASSAGES, PLACES_DIVERSITE, REFORMULATION, REGLE_SOCLE, RRF_K, SOURCE_CANDIDATS)
from assistant_rh.modeles import DetailRecherche, EtapeNotee, Passage, titre_etape
from assistant_rh.recherche.fusion import fusion_rrf
from assistant_rh.recherche.motscles import IndexMotsCles
from assistant_rh.recherche.reclassement import Reclasseur
from assistant_rh.recherche.reformulation import Reformulateur
from assistant_rh.recherche.vecteurs import IndexVecteurs, Vectoriseur, texte_a_vectoriser

Mode = Literal["motscles", "sens", "hybride", "hybride_reclasse"]
SourceCandidats = Literal["hybride", "sens", "union"]
RegleSocle = Literal["jamais", "mixte", "toujours"]
# Passages ajoutés après les retenus, sans note de pertinence : ignorés par les seuils de refus.
NOTES_AJOUTEES = ("socle", "lie")
Reformulation = Literal["aucune", "motscles", "reclasseur", "les_deux"]


class PassageNote(BaseModel):
    passage: Passage
    note: float
    note_type: Literal["bm25", "cosinus", "rrf", "reclasseur", "socle", "lie"]


class Recherche:
    def __init__(self, passages: list[Passage], index_mc: IndexMotsCles, index_vec: IndexVecteurs,
                 vectoriseur: Vectoriseur, reclasseur: Reclasseur | None, *,
                 nb_candidats_reclasseur: int = NB_CANDIDATS_RECLASSEMENT,
                 nb_candidats_motscles: int = NB_CANDIDATS_MOTSCLES,
                 source_candidats: SourceCandidats = SOURCE_CANDIDATS,
                 socle: RegleSocle = REGLE_SOCLE, socle_ids: tuple[str, ...] | list[str] = (),
                 contextes: dict[str, str] | None = None, reformulateur: Reformulateur | None = None,
                 reformulation: Reformulation = REFORMULATION, places_diversite: int = PLACES_DIVERSITE,
                 fenetre_diversite: int = FENETRE_DIVERSITE, articles_lies: dict[str, list[str]] | None = None,
                 max_articles_lies: int = 0):
        if reformulation != "aucune" and reformulateur is None:
            raise ValueError(f"Reformulation {reformulation!r} demandée sans reformulateur.")
        self._passages = {p.id: p for p in passages}
        self._index_mc = index_mc
        self._index_vec = index_vec
        self._vectoriseur = vectoriseur
        self._reclasseur = reclasseur
        self._nb_candidats_reclasseur = nb_candidats_reclasseur
        self._nb_candidats_motscles = nb_candidats_motscles
        self._source_candidats = source_candidats
        self._socle = socle
        self._socle_ids = [i for i in socle_ids if i in self._passages]
        self._contextes = contextes or {}  # passage -> contexte ajouté au texte donné au reclasseur
        self._reformulateur = reformulateur
        self._reformulation = reformulation
        self._places_diversite = places_diversite
        self._fenetre_diversite = fenetre_diversite
        # id de base d'une clause -> ids des passages liés (un id de base « L221-28 » donne tous ses morceaux « #n »)
        self._lies = {cle: [i for lie in lies for i in self._morceaux(lie)]
                      for cle, lies in (articles_lies or {}).items()}
        self._max_lies = max_articles_lies  # passages liés ajoutés au plus par question (0 : pas de plafond)

    def rechercher(self, question: str, mode: Mode, k: int = NB_PASSAGES) -> list[PassageNote]:
        """Les `k` meilleurs passages, puis le socle de hiérarchie et les articles liés éventuels."""
        return self.rechercher_detaille(question, mode, k)[0]

    def rechercher_detaille(self, question: str, mode: Mode,
                            k: int = NB_PASSAGES) -> tuple[list[PassageNote], DetailRecherche]:
        """Comme `rechercher`, plus le détail des étapes (pour la trace « Sous le capot »)."""
        etapes: dict = {}
        retenus = self._retenus(question, mode, k, etapes)
        avec_socle, socle_ajoute, raison = self._ajouter_socle(retenus)
        avec_lies, lies_ajoutes, raison_lies = self._ajouter_lies(retenus, avec_socle)
        detail = DetailRecherche(
            motscles=etapes.get("motscles", []), sens=etapes.get("sens", []),
            nb_candidats_reclassement=etapes.get("nb_candidats", 0),
            reclasses=[self._etape(pn.passage.id, pn.note) for pn in retenus],
            socle_ajoute=socle_ajoute, raison_socle=raison, lies_ajoutes=lies_ajoutes, raison_lies=raison_lies)
        return avec_lies, detail

    def _morceaux(self, ident: str) -> list[str]:
        """L'id lui-même s'il est dans le corpus, sinon les morceaux « ident#n » d'un article découpé."""
        if ident in self._passages:
            return [ident]
        return [i for i in self._passages if i.rsplit("#", 1)[0] == ident]

    def _ajouter_lies(self, retenus: list[PassageNote],
                      avant: list[PassageNote]) -> tuple[list[PassageNote], list[str], str | None]:
        """Ajoute, après `avant`, les articles liés aux clauses retenues (la mieux classée d'abord), sans doublon,
        au plus `max_articles_lies` passages."""
        if not self._lies:
            return avant, [], None
        deja = {pn.passage.id for pn in avant}
        ajoutes: list[str] = []
        raisons: list[str] = []
        for pn in retenus:
            cle = pn.passage.id.rsplit("#", 1)[0]
            nouveaux = list(dict.fromkeys(i for i in self._lies.get(cle, []) if i not in deja))
            if self._max_lies:
                nouveaux = nouveaux[:max(0, self._max_lies - len(ajoutes))]
            if nouveaux:
                deja.update(nouveaux)
                ajoutes += nouveaux
                raisons.append(f"{cle} → {', '.join(nouveaux)}")
        if not ajoutes:
            return avant, [], None
        lies = [PassageNote(passage=self._passages[i], note=0.0, note_type="lie") for i in ajoutes]
        return avant + lies, ajoutes, " ; ".join(raisons)

    def _etape(self, ident: str, note: float) -> EtapeNotee:
        return EtapeNotee(passage_id=ident, titre=titre_etape(self._passages[ident]), note=float(note))

    def _etapes(self, resultats: list[tuple[str, float]], n: int) -> list[EtapeNotee]:
        return [self._etape(i, s) for i, s in resultats if i in self._passages][:n]

    def _ajouter_socle(self, retenus: list[PassageNote]) -> tuple[list[PassageNote], list[str], str | None]:
        if self._socle == "jamais" or not retenus:
            return retenus, [], None
        niveaux = list(dict.fromkeys(pn.passage.niveau for pn in retenus))
        if self._socle == "mixte" and len(niveaux) < 2:
            return retenus, [], None
        deja = {pn.passage.id for pn in retenus}
        ajoutes = [PassageNote(passage=self._passages[i], note=0.0, note_type="socle")
                   for i in self._socle_ids if i not in deja]
        if not ajoutes:
            return retenus, [], None
        raison = (f"passages de {len(niveaux)} niveaux : {', '.join(niveaux)}" if self._socle == "mixte"
                  else "socle toujours ajouté")
        return retenus + ajoutes, [pn.passage.id for pn in ajoutes], raison

    def _noter(self, resultats: list[tuple[str, float]], note_type: Literal["bm25", "cosinus"],
               k: int) -> list[PassageNote]:
        sortie = [PassageNote(passage=self._passages[i], note=n, note_type=note_type)
                  for i, n in resultats if i in self._passages]
        return sortie[:k]

    def _questions(self, question: str, mode: Mode) -> tuple[str, str]:
        """Question donnée à BM25 et question donnée au reclasseur (reformulée ou non selon `reformulation`).
        Haiku (payant) n'est appelé que si le mode se sert de la question reformulée."""
        pour_bm25 = self._reformulation in ("motscles", "les_deux") and mode != "sens"
        pour_reclasseur = self._reformulation in ("reclasseur", "les_deux") and mode == "hybride_reclasse"
        if not (pour_bm25 or pour_reclasseur):
            return question, question
        reformulee = self._reformulateur.reformuler(question)
        return (reformulee if pour_bm25 else question), (reformulee if pour_reclasseur else question)

    def _retenus(self, question: str, mode: Mode, k: int, etapes: dict) -> list[PassageNote]:
        if mode == "hybride_reclasse" and self._reclasseur is None:
            raise ValueError("Le mode hybride_reclasse demande un reclasseur : aucun n'a été fourni.")
        q_mc, q_rk = self._questions(question, mode)
        if mode == "motscles":
            resultat = self._index_mc.chercher(q_mc, k)
            etapes["motscles"] = self._etapes(resultat, self._nb_candidats_motscles)
            return self._noter(resultat, "bm25", k)
        if mode == "sens":
            resultat = self._index_vec.chercher(question, k, self._vectoriseur)
            etapes["sens"] = self._etapes(resultat, 10)
            return self._noter(resultat, "cosinus", k)
        if mode not in ("hybride", "hybride_reclasse"):
            raise ValueError(f"Mode de recherche inconnu : {mode!r}")

        # Un seul passage de la question dans le vectoriseur : on garde tous les cosinus,
        # pour donner une note cosinus même aux passages venus seulement de BM25.
        cosinus = dict(self._index_vec.chercher(question, len(self._index_vec.ids), self._vectoriseur))
        par_sens = [i for i, _ in sorted(cosinus.items(), key=lambda x: -x[1]) if i in self._passages]
        etapes["sens"] = self._etapes([(i, cosinus[i]) for i in par_sens], 10)
        etapes["motscles"] = self._etapes(self._index_mc.chercher(q_mc, self._nb_candidats_motscles),
                                          self._nb_candidats_motscles)

        if mode == "hybride_reclasse" and self._source_candidats in ("sens", "union"):
            ids = par_sens[: self._nb_candidats_reclasseur]
            if self._source_candidats == "union":
                # Les meilleurs de BM25 en plus (numéro d'article, mot exact), sans doublon.
                vus = set(ids)
                ids += [i for i, _ in self._index_mc.chercher(q_mc, self._nb_candidats_motscles)
                        if i in self._passages and i not in vus]
        else:
            # Hybride seul : NB_CANDIDATS par source. Avant reclassement : moitié des candidats par source,
            # la fusion en donne au plus `nb_candidats_reclasseur` sans doublon.
            n = NB_CANDIDATS if mode == "hybride" else -(-self._nb_candidats_reclasseur // 2)
            mc = self._index_mc.chercher(q_mc, n)
            vec = [(i, cosinus[i]) for i in par_sens[:n]]
            fusion = [(i, s) for i, s in fusion_rrf([mc, vec], RRF_K) if i in self._passages]
            if mode == "hybride":
                return [PassageNote(passage=self._passages[i], note=cosinus.get(i, 0.0), note_type="cosinus")
                        for i, _ in fusion[:k]]
            ids = [i for i, _ in fusion][: self._nb_candidats_reclasseur]  # déjà sans doublon

        etapes["nb_candidats"] = len(ids)
        textes = [texte_a_vectoriser(self._passages[i], self._contextes.get(i, "")) for i in ids]
        if self._places_diversite > 0:
            # Classement complet (même prix chez Voyage : on paie les jetons envoyés, pas ceux rendus).
            classes = self._reclasseur.reclasser(q_rk, textes, len(textes))
            classes = diversifier(classes, [self._passages[i].niveau for i in ids], k, self._places_diversite,
                                  self._fenetre_diversite)
        else:
            classes = self._reclasseur.reclasser(q_rk, textes, k)
        return [PassageNote(passage=self._passages[ids[j]], note=n, note_type="reclasseur")
                for j, n in classes[:k]]


def diversifier(classes: list[tuple[int, float]], niveaux: list[str], k: int, places: int,
                fenetre: int) -> list[tuple[int, float]]:
    """Les `k` premiers de `classes` (indice, note), où jusqu'à `places` places vont au meilleur passage de chaque
    niveau absent des `k` premiers mais présent dans les `fenetre` premiers (par ordre de note). Les places sont
    prises aux derniers retenus, sans retirer le seul passage d'un niveau. Résultat trié par note décroissante."""
    retenus = list(classes[:k])
    presents = {niveaux[j] for j, _ in retenus}
    ajouts: list[tuple[int, float]] = []
    for j, n in classes[k:fenetre]:
        if len(ajouts) == places:
            break
        if niveaux[j] not in presents:
            ajouts.append((j, n))
            presents.add(niveaux[j])
    for ajout in ajouts:
        compte: dict[str, int] = {}
        for j, _ in retenus:
            compte[niveaux[j]] = compte.get(niveaux[j], 0) + 1
        retirable = next((r for r in range(len(retenus) - 1, -1, -1) if compte[niveaux[retenus[r][0]]] > 1), None)
        if retirable is None:
            break
        retenus.pop(retirable)
        retenus.append(ajout)
    return sorted(retenus, key=lambda x: -x[1])
