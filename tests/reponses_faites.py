"""Réponses toutes faites pour les tests de l'interface, sur de vrais passages du corpus."""

from assistant_rh.corpus.stockage import lire_passages
from assistant_rh.modeles import Citation, Reponse
from assistant_rh.secteur import charger_secteur

_DENTAIRE = charger_secteur("cabinet_dentaire")
MESSAGE_REFUS = _DENTAIRE.message_refus
_PASSAGES = {p.id: p for p in lire_passages(_DENTAIRE.passages_jsonl)}

PHRASE_ACCORD = ("L'accord d'entreprise du cabinet prévoit 4 jours pour un mariage ou un Pacs, "
                 "quelle que soit l'ancienneté.")
PHRASE_REGLE = ("Dans les matières autres que celles de L2253-1 et L2253-2, la convention d'entreprise "
                "prévaut sur la convention de branche.")
PHRASE_MINIMUM = "Ce chiffre respecte le minimum légal de quatre jours."
PHRASE_SANS_SOURCE = "Il faut donc lui accorder 4 jours ouvrables."


def passage(id_):
    return _PASSAGES[id_]


def reponse_conflit() -> Reponse:
    """Trois citations (accord inventé, L2253-3 du socle, L3142-4), une phrase sans source."""
    return Reponse(
        texte=f"{PHRASE_ACCORD} {PHRASE_REGLE}\n\n{PHRASE_MINIMUM} {PHRASE_SANS_SOURCE}",
        citations=[
            Citation(passage_id="AE:Article 6",
                     texte_cite="1. mariage ou conclusion d'un pacte civil de solidarité : 4 jours, quelle que soit l'ancienneté ;"),
            Citation(passage_id="CT:L2253-3",
                     texte_cite="Dans les matières autres que celles mentionnées aux articles L. 2253-1 et L. 2253-2 , "
                                "les stipulations de la convention d'entreprise"),
            Citation(passage_id="CT:L3142-4",
                     texte_cite="1° Quatre jours pour son mariage ou pour la conclusion d'un pacte civil de solidarité ;"),
        ],
        refus=False, raison_refus=None, phrases_sans_source=[PHRASE_SANS_SOURCE],
        passages=[passage("AE:Article 6"), passage("IDCC1619:Art. 6.4"), passage("CT:L3142-4"),
                  passage("CT:L2253-1"), passage("CT:L2253-3")],
        cout_usd=0.0181, duree_s=3.4, modele="claude-sonnet-5-5",
        appuis=[PHRASE_ACCORD, PHRASE_REGLE, PHRASE_MINIMUM],
    )


def reponse_refus() -> Reponse:
    return Reponse(texte=MESSAGE_REFUS, citations=[], refus=True,
                   raison_refus="Meilleure note 0.497 (reclasseur) sous le seuil 0.564.",
                   phrases_sans_source=[], passages=[passage("CT:L3141-3"), passage("RI:Article 7")],
                   cout_usd=0.0, duree_s=0.8, modele="claude-sonnet-5-5")
