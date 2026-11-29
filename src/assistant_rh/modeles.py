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
