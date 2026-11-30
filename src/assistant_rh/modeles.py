"""Modèles de données partagés par tout le pipeline."""

from datetime import date
from typing import Literal

from pydantic import BaseModel

Niveau = Literal["loi", "convention", "accord_entreprise", "reglement_interieur", "contrat", "document_interne"]


class Passage(BaseModel):
    id: str
    texte: str
    article: str
    titre_texte: str
    niveau: Niveau
    date_version: date
    url: str | None
    invente: bool


class Citation(BaseModel):
    passage_id: str
    texte_cite: str


def titre_etape(p: Passage) -> str:
    """Titre court d'un passage dans la trace : « Code du travail L3142-4 »."""
    return f"{p.titre_texte} {p.article}"


class EtapeNotee(BaseModel):
    passage_id: str
    titre: str  # titre court affichable (« Code du travail L3142-4 »)
    note: float


class DetailRecherche(BaseModel):
    """Ce que la recherche a vu, étape par étape (la partie « recherche » de la trace)."""
    motscles: list[EtapeNotee] = []  # les meilleurs par mots-clés (BM25)
    sens: list[EtapeNotee] = []  # les 10 meilleurs par cosinus
    nb_candidats_reclassement: int = 0
    reclasses: list[EtapeNotee] = []  # les passages retenus
    socle_ajoute: list[str] = []  # ids ajoutés, vide si aucun
    raison_socle: str | None = None
    lies_ajoutes: list[str] = []  # articles liés ajoutés (clause interne -> loi qui la gouverne), vide si aucun
    raison_lies: str | None = None  # « CGV:Article 9 → CC:L221-18, CC:L221-29 »


class Trace(DetailRecherche):
    """Tout le calcul d'une réponse (« Sous le capot »). Ne contient jamais de variable d'environnement."""
    seuil: float | None = None
    note_max: float | None = None
    refus_avant_appel: bool = False
    appel_modele: bool = False
    consigne: str | None = None  # texte exact envoyé (None si pas d'appel)
    passages_envoyes: list[str] = []  # titres des blocs search_result, dans l'ordre
    nb_citations: int = 0
    phrases_sans_source: int = 0
    cout_claude_usd: float = 0.0
    duree_recherche_s: float = 0.0
    duree_modele_s: float = 0.0


class Reponse(BaseModel):
    texte: str
    citations: list[Citation]
    refus: bool
    raison_refus: str | None
    phrases_sans_source: list[str]
    passages: list[Passage]
    cout_usd: float
    duree_s: float
    modele: str
    appuis: list[str] = []  # pour chaque citation, le texte de la réponse qui s'appuie dessus (même ordre)
    trace: Trace | None = None  # None pour les anciens exemples (v1)
