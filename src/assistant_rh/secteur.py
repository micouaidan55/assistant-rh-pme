"""Un secteur = un dossier `secteurs/<nom>/` : fiche `secteur.yaml`, consigne de l'assistant, règles du juge,
documents, passages, index, jeu d'évaluation et résultats. Le moteur est commun ; la fiche ne règle que ce
qu'elle prévoit (titre, niveaux, socle de hiérarchie, articles liés, seuils, exemples, textes).
"""

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict

from assistant_rh.config import SECTEURS_DIR
from assistant_rh.modeles import Niveau, Passage
from assistant_rh.reponse.consigne import BALISE_REFUS

FICHE = "secteur.yaml"
CONSIGNE_MD = "consigne.md"
JUGE_MD = "juge.md"
# Dans juge.md, une ligne « --- » sépare le rôle du juge (début de sa consigne) des règles de priorité.
SEPARATEUR_JUGE = "---"
PLACEHOLDER_DEFAUT = "Votre question, en une phrase."
PRESENTATION_JUGE_DEFAUT = ("Tu es juriste et tu évalues les réponses d'un assistant qui répond d'après les "
                            "documents de son secteur.")


class Secteur(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    nom: str  # nom du dossier
    titre: str  # « Cabinet dentaire · RH »
    description: str  # une phrase pour l'interface
    niveaux: dict[Niveau, str]  # niveau -> libellé affiché
    socle: list[str]  # ids des passages du socle de hiérarchie
    # Articles liés : id de base d'une clause interne (« CGV:Article 9 ») -> ids (de base) des articles de loi qui
    # la gouvernent, ajoutés quand la clause est retenue. Vide : aucun effet.
    articles_lies: dict[str, list[str]] = {}
    max_articles_lies: int = 0  # passages liés ajoutés au plus par question (0 : pas de plafond)
    seuils: dict[str, float]  # seuils de refus avant appel, par type de note ({"reclasseur": 0.5636})
    exemples: list[str]  # les questions d'exemple de la démo
    placeholder: str = PLACEHOLDER_DEFAUT  # texte grisé du champ de question libre
    dossier: Path
    sources: list[dict[str, Any]] = []  # d'où viennent les passages : {type: legi|legi_dila|kali|document, ...}
    consigne: str  # consigne.md, {BALISE_REFUS} remplacé
    message_refus: str
    consigne_juge: str  # juge.md, après « --- » : règles de priorité du secteur pour le juge
    presentation_juge: str = PRESENTATION_JUGE_DEFAUT  # juge.md, avant « --- » : rôle du juge et textes du secteur

    @property
    def passages_jsonl(self) -> Path:
        return self.dossier / "passages.jsonl"

    @property
    def index_dir(self) -> Path:
        return self.dossier / "index"

    @property
    def documents_dir(self) -> Path:
        return self.dossier / "documents"

    @property
    def questions_brouillon_yaml(self) -> Path:
        return self.dossier / "questions_brouillon.yaml"

    @property
    def exemples_json(self) -> Path:
        return self.dossier / "exemples.json"

    @property
    def questions_yaml(self) -> Path:
        return self.dossier / "questions.yaml"

    @property
    def resultats_dir(self) -> Path:
        return self.dossier / "resultats"

    @property
    def resultats_md(self) -> Path:
        return self.dossier / "RESULTATS.md"


def _lire(chemin: Path) -> str:
    if not chemin.is_file():
        raise FileNotFoundError(f"Fichier du secteur absent : {chemin}")
    return chemin.read_text(encoding="utf-8").rstrip("\n")


def charger_secteur(nom: str, racine: Path = SECTEURS_DIR) -> Secteur:
    """Lit `racine/nom/` : `secteur.yaml`, `consigne.md`, `juge.md`. Lève FileNotFoundError (fichier nommé) si
    l'un manque, ValidationError si la fiche est mal formée (niveau inconnu, champ manquant ou en trop)."""
    dossier = Path(racine) / nom
    fiche = yaml.safe_load(_lire(dossier / FICHE)) or {}
    interdits = sorted({"nom", "dossier"} & set(fiche))
    if interdits:
        raise ValueError(f"{dossier / FICHE} : {', '.join(interdits)} ne se met pas dans la fiche "
                         "(le nom est celui du dossier)")
    consigne = _lire(dossier / CONSIGNE_MD).replace("{BALISE_REFUS}", BALISE_REFUS)
    return Secteur(nom=nom, dossier=dossier, consigne=consigne, **_lire_juge(dossier / JUGE_MD), **fiche)


def _lire_juge(chemin: Path) -> dict[str, str]:
    """juge.md : « rôle du juge », une ligne « --- », puis les règles de priorité. Sans ligne « --- », tout le
    fichier est fait des règles et le rôle est PRESENTATION_JUGE_DEFAUT."""
    lignes = _lire(chemin).split("\n")
    if SEPARATEUR_JUGE not in lignes:
        return {"consigne_juge": "\n".join(lignes)}
    i = lignes.index(SEPARATEUR_JUGE)
    return {"presentation_juge": "\n".join(lignes[:i]).strip(),
            "consigne_juge": "\n".join(lignes[i + 1:]).strip("\n")}


def secteurs_disponibles(racine: Path = SECTEURS_DIR) -> list[str]:
    """Noms des dossiers de `racine` qui ont une fiche `secteur.yaml`, triés. Les dossiers commençant par « _ »
    (le modèle `_modele`) sont ignorés."""
    racine = Path(racine)
    if not racine.is_dir():
        return []
    return sorted(d.name for d in racine.iterdir() if not d.name.startswith("_") and (d / FICHE).is_file())


def verifier_secteur(s: Secteur, passages: list[Passage]) -> None:
    """ValueError si un id du socle ou des articles liés manque dans les passages, ou si un passage a un niveau
    absent de la fiche. Un article lié peut être un id de base (« CC:L221-28 » pour « CC:L221-28#1 », « #2 »)."""
    ids = {p.id for p in passages}
    absents = [i for i in s.socle if i not in ids]
    if absents:
        raise ValueError(f"Secteur {s.nom} : socle absent des passages : {', '.join(absents)}")
    bases = ids | {i.rsplit("#", 1)[0] for i in ids}
    lies = list(s.articles_lies) + [i for liste in s.articles_lies.values() for i in liste]
    absents = list(dict.fromkeys(i for i in lies if i not in bases))
    if absents:
        raise ValueError(f"Secteur {s.nom} : articles liés absents des passages : {', '.join(absents)}")
    inconnus = sorted({p.niveau for p in passages} - set(s.niveaux))
    if inconnus:
        raise ValueError(f"Secteur {s.nom} : niveaux des passages absents de la fiche : {', '.join(inconnus)}")
