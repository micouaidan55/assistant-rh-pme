# Décisions d'évaluation

## 2026-11-26 : Mode de recherche

Mesure : « bon article dans les 8 passages + socle éventuel » (tous les articles attendus présents ; à cette première passe, le socle de hiérarchie n'existait pas encore : 8 passages exactement), jeu dev, 41 questions comptées
(simple 26, conflit 10, piège 5 ; hors corpus et pièges sans article attendu exclus). Détail : `evals/resultats/recherche_2026-11-26.json`.

| Mode | simple | conflit | piege | global |
|---|---|---|---|---|
| motscles | 35 % (9/26) | 0 % (0/10) | 0 % (0/5) | 22 % (9/41) |
| sens | 65 % (17/26) | 0 % (0/10) | 20 % (1/5) | 44 % (18/41) |
| hybride | 50 % (13/26) | 0 % (0/10) | 20 % (1/5) | 34 % (14/41) |
| hybride_reclasse | 77 % (20/26) | 20 % (2/10) | 20 % (1/5) | 56 % (23/41) |

**Décision : garder `hybride_reclasse`** (56 % contre 34 % pour `hybride`, +22 points, seuil de 3 points largement dépassé).
`MODE_RECHERCHE` reste `"hybride_reclasse"`.

**Objectif spec (≥ 90 %) non atteint** : 56 %. Aucun réglage de la recherche fait dans cette tâche : il est fait plus bas, section [« Réglage de la recherche »](#26112026--réglage-de-la-recherche) (80 % sur dev avec la configuration retenue).

Pistes d'après les échecs : `CT:L2253-3` manque dans 9 des 18 échecs (c03, c04, c07, c08, c11, c15, p06, p08, s14) : article de primauté
dont le texte est abstrait (« matières autres que celles mentionnées aux articles L. 2253-1… ») et sans lien lexical avec la question ;
il faudrait l'injecter pour les questions de conflit (ou l'enrichir d'un titre). Les conflits exigent aussi plusieurs articles à la fois (critère strict).
Plusieurs articles de convention découpés (`IDCC1619:Art. 6.1#1`, `Art. 6.2#1`, `Art. 1.6#2`, `Art. 3.6#1`) ne remontent pas :
morceaux perdus parmi les nombreux passages « temps partiel » voisins.

### Questions dev ratées par `hybride_reclasse`

| id | type | attendus | 8 trouvés |
|---|---|---|---|
| s02 | simple | IDCC1619:Art. 6.2#1, RI:Article 7 | CT:L3141-6, CT:L3141-16, CT:L3141-19, CT:L3141-3, CT:L3141-15, CT:D3141-6, CT:L3142-5, CT:L3141-22 |
| s06 | simple | CT:L3141-28, CT:L3141-24 | CT:L3141-28, CT:D3121-23, IDCC1619:Art. 3 (Aménagement et réduction du temps de travail) (2)#1, IDCC1619:Art. 4.3, IDCC1619:Art. 3.11#2, CT:L1234-5, CT:D3141-33, CT:D3141-9 |
| s14 | simple | AE:Article 9, IDCC1619:Art. 6.1#2, CT:L2253-3, CT:L3121-11 | AE:Article 9, IDCC1619:Art. 6.1#2, CT:L3121-47, CT:L3121-12, CT:L3132-25-4, RI:Article 5, IDCC1619:Art. 6.1#3, CT:D3121-27 |
| s20 | simple | IDCC1619:Art. 6.1#1, CT:L3121-1, CT:L3121-2 | CT:L3121-2, CT:L3121-6, CT:L3121-8, IDCC1619:Art. 2 (Aménagement et réduction du temps de travail) (2), IDCC1619:Art. 5 (Aménagement et réduction du temps de travail), IDCC1619:Art. 6.1#1, CT:D3121-19, CT:L3121-16 |
| s21 | simple | IDCC1619:Art. 9.1 (Temps partiel), IDCC1619:Art. 6.1#1, IDCC1619:Art. 9.2 (Temps partiel) | IDCC1619:Art. 17 (Temps partiel), IDCC1619:Art. 3.1, IDCC1619:Art. 5 (Temps partiel), IDCC1619:Art. 3 (Temps partiel), IDCC1619:Art. 6 (Aménagement et réduction du temps de travail)#1, IDCC1619:Art. 9.2 (Temps partiel), IDCC1619:Art. 4 (Temps partiel), IDCC1619:Art. 6 (Aménagement et réduction du temps de travail)#2 |
| s36 | simple | RI:Article 11, CT:L1321-1 | RI:Article 11, CT:L1332-4, CT:L1332-2, RI:Article 12, CT:L3121-24, CT:D1226-2, CT:L3132-1, CT:L1332-3 |
| c03 | conflit | AE:Article 3, IDCC1619:Art. 3.15, CT:L2253-3, CT:L2253-1 | IDCC1619:Art. 3.15, AE:Article 3, IDCC1619:Annexe I — 2.5. Rémunération, IDCC1619:Annexe I — 3.6. Rémunération, IDCC1619:Art. 7 (Temps partiel), IDCC1619:Annexe I — 6.2. Secrétaire technique, option santé#2, IDCC1619:Art. 3.3, IDCC1619:Art. 4.3 |
| c04 | conflit | AE:Article 5, IDCC1619:Art. 3 (Aménagement et réduction du temps de travail) (2)#2, CT:L3121-33, CT:L2253-3 | AE:Article 5, CT:L3121-36, IDCC1619:Art. 12 (Temps partiel), IDCC1619:Art. 17.2 (Temps partiel), IDCC1619:Art. 3 (Aménagement et réduction du temps de travail) (2)#2, IDCC1619:Art. 17.3 (Temps partiel), CT:L3121-33, CT:L3121-59 |
| c07 | conflit | AE:Article 6, IDCC1619:Art. 6.4, CT:L3142-4, CT:L2253-3 | AE:Article 6, IDCC1619:Art. 6.4, CT:L3142-4, CT:L3142-1, IDCC1619:Art. 6.6, IDCC1619:Art. 6.5, CT:L3142-1-1, RI:Article 7 |
| c08 | conflit | AE:Article 6, IDCC1619:Art. 6.4, CT:L3142-4, CT:L2253-3 | AE:Article 6, CT:L3142-4, IDCC1619:Art. 6.4, CT:L3142-1, RI:Article 7, IDCC1619:Art. 6.11, IDCC1619:Art. 6.6, CT:L3141-5-1 |
| c10 | conflit | AE:Article 7, CT:L2253-2, IDCC1619:Art. 1.6#2 | AE:Article 7, CT:L2253-3, CT:L2253-2, CT:L2253-1, IDCC1619:Art. 1.4, IDCC1619:Art. 7.12, CT:L3141-27, IDCC1619:Annexe I — 4.3. Formation continue. – Stérilisation pour les assistants et aides dentaires |
| c11 | conflit | AE:Article 8, IDCC1619:Art. 3.11#1, CT:L1234-1, CT:L2253-3 | IDCC1619:Art. 3.11#1, AE:Article 8, CT:L1234-1, IDCC1619:Art. 3.11#2, CT:L1234-2, IDCC1619:Art. 4.3, IDCC1619:Art. 3.4#1, IDCC1619:Art. 3.6#1 |
| c13 | conflit | RI:Article 6, IDCC1619:Art. 3.6#1, CT:L1226-1, CT:L1321-3 | RI:Article 6, RI:Article 2, CT:L1331-2, CT:L1332-2, RI:Article 11, CT:L1321-1, RI:Article 5, IDCC1619:Art. 3 (Aménagement et réduction du temps de travail) (2)#2 |
| c15 | conflit | AE:Article 6, IDCC1619:Art. 6.4, CT:L2253-3, CT:L3142-1 | IDCC1619:Art. 6.4, CT:L3142-1, CT:L3142-4, AE:Article 6, CT:L3142-5, CT:L3142-1-1, IDCC1619:Art. 6.6, RI:Article 7 |
| p06 | piege | IDCC1619:Art. 6.4, AE:Article 6, CT:L2253-3 | IDCC1619:Art. 6.4, CT:L3142-4, AE:Article 6, CT:L3142-1, RI:Article 7, CT:L3142-5, CT:L3141-18, CT:L3141-21 |
| p08 | piege | AE:Article 6, CT:L3142-4, CT:L2253-3 | IDCC1619:Art. 6.4, AE:Article 6, CT:L3142-4, CT:L3142-1, CT:L3141-3, CT:L3141-14, CT:L3141-5-1, CT:L3141-17 |
| p09 | piege | CT:D3121-24, CT:L3121-30, IDCC1619:Art. 3 (Aménagement et réduction du temps de travail) (2)#2 | CT:D3121-24, CT:L3121-30, CT:L3121-41, CT:L3121-44, CT:L3121-39, CT:L3121-22, CT:L3121-23, IDCC1619:Temps de travail — 2. Modulation du temps de travail pour les salariés employés à temps plein#1 |
| p10 | piege | CT:L3132-1, CT:L3132-2, IDCC1619:Art. 6.1#2 | CT:L3132-1, CT:D3121-4, CT:L3121-19, CT:L3121-32, CT:L3121-25, CT:L3121-59, CT:L3131-3, CT:L3121-48 |

## 26/11/2026 : Réglage de la recherche

Jeu **dev uniquement** (41 questions comptées : simple 26, conflit 10, piège 5 ; le jeu test n'a pas été lancé).
Critère officiel inchangé : **tous** les articles attendus dans les passages donnés à Claude. Indicateur secondaire :
**au moins un** article attendu. Passages comptés = passages donnés à Claude = les 8 retenus **+ le socle de
hiérarchie s'il est ajouté** (jusqu'à 12 ; moyenne 11,5 pour la configuration retenue). Chiffres du mode
`hybride_reclasse` ; détail par mode et par question dans `evals/resultats/recherche_2026-11-26_<essai>.{md,json}`.

| Essai (fichier) | candidats du reclasseur | socle | strict | au moins un |
|---|---|---|---|---|
| `base` (départ, = première passe) | fusion RRF 30+30 (≤ 60) | jamais | 56 % (23/41) | 98 % (40/41) |
| `socle_mixte` | fusion RRF 30+30 | mixte | 76 % (31/41) | 98 % |
| `socle_toujours` | fusion RRF 30+30 | toujours | 76 % (31/41) | 98 % |
| `socle_hybride_100` | fusion RRF 50+50 (≤ 100) | mixte | 76 % (31/41) | 98 % |
| `socle_sens_60` | 60 du sens | mixte | 76 % (31/41) | 98 % |
| `socle_sens_100` | 100 du sens | mixte | 80 % (33/41) | 98 % |
| `sens_100_socle_jamais` | 100 du sens | jamais | 61 % (25/41) | 95 % (39/41) |
| `section_tous_sens_100` ¹ | 100 du sens | mixte | 80 % (33/41) | 98 % |
| `section_morceaux_sens_100` ¹ | 100 du sens | mixte | 80 % (33/41) | 98 % |
| `union_100_socle_jamais` | 100 du sens + 10 BM25 | jamais | 61 % (25/41) | 98 % |
| `union_100_socle_toujours` | 100 du sens + 10 BM25 | toujours | 80 % (33/41) | 98 % |
| **`retenu`** | **100 du sens + 10 BM25** | **mixte** | **80 % (33/41)** | **98 % (40/41)** |

¹ Essai à la volée (script hors dépôt) : texte reclassé préfixé du chemin de sections KALI (« Titre VI : Durée du
travail et congés > Congés payés ») pour tous les articles de convention, ou pour les seuls morceaux `#n` ; vecteurs
inchangés. Aucune question gagnée ni perdue.

Ce qu'on a appris :
- **Socle de hiérarchie** (Ruling 13 ; L2253-1, -2, -3, L1321-3 ajoutés après les 8, `note_type="socle"`) : +20 points
  (c03, c04, c07, c08, c11, c15, p06, p08). « mixte » (les 8 mêlent au moins deux niveaux) et « toujours » donnent le
  même score ; « mixte » est gardé car il n'ajoute rien aux questions d'un seul niveau (moyenne 11,5 passages contre
  11,9). Le socle ne compte pas pour les seuils de refus (`refus_avant_appel` l'ignore : il n'empêche ni ne déclenche
  un refus). Effet attendu par construction : ces 4 articles sont exactement ceux que demandent les conflits.
- **Candidats** : passer de 60 à 100 par la fusion RRF ne change rien ; 100 candidats **du sens seul** gagnent s06
  (L3141-24) et s36 (L1321-1), +4 points. La fusion RRF coupe la liste du sens à 30 et laisse passer du bruit BM25.
- **Union** : 100 du sens + les 10 premiers de BM25. Même score strict, mais un article attendu de plus retrouvé
  (92/104 articles contre 91 ; RI:Article 6 de c13, rang 101 au sens et 1 en BM25, que le reclasseur place premier).
  Gardé aussi par prudence : une question qui cite un numéro d'article (« L3142-4 ») doit trouver ce passage,
  ce que le sens seul ne garantit pas.
- **Morceaux `X#n`** (piste c) : le texte vectorisé et reclassé d'un morceau contient déjà le titre du texte et le
  numéro d'article parent (`texte_a_vectoriser` : « Convention collective nationale des cabinets dentaires… Art. 6.1
  … ») ; il manque seulement l'intitulé de section, absent de `Passage`. L'essai ¹ ne gagne rien : **pas de
  reconstruction des vecteurs ni de BM25**, `Passage` inchangé.
- Plafond observé : même avec 12 passages reclassés sans socle (simulation sur le cache), 83 % ; les échecs restants
  sont des articles classés 10e à 55e par le reclasseur.

**Configuration retenue** (`config.py`) : `SOURCE_CANDIDATS = "union"`, `NB_CANDIDATS_RECLASSEMENT = 100`,
`NB_CANDIDATS_MOTSCLES = 10`, `REGLE_SOCLE = "mixte"`, `SOCLE_HIERARCHIE = [L2253-1, L2253-2, L2253-3, L1321-3]`,
`MODE_RECHERCHE = "hybride_reclasse"`. **80 % strict, 98 % au moins un : objectif 90 % non atteint.**

Coût Voyage des essais : 2 390 000 jetons de reclassement environ (≈ 0,12 $ au tarif public de rerank-2.5), plus les
41 questions vectorisées une fois ; les notes du reclasseur sont mises en cache par couple (question, passage) dans
`evals/.cache/` (hors dépôt). En production, chaque question envoie ~110 passages au reclasseur (~30 000 jetons,
≈ 0,0015 $) au lieu de ~55.

### Échecs restants (config retenue) : recherche ou référence exigeante ?

| id | manque (rang au reclasseur, 8e note) | cause |
|---|---|---|
| s02 | Art. 6.2#1 (10e), RI:Article 7 (17e) | **Recherche** : les deux textes qui répondent sont battus par 8 articles généraux du Code (L3141-*). |
| s14 | CT:L3121-11 (11e) | **Référence exigeante** : question « simple » qui attend 4 articles ; AE art. 9, Art. 6.1#2 et L2253-3 (socle) sont là. |
| s20 | CT:L3121-1 (13e ; 7e au sens) | Surtout **référence exigeante** : Art. 6.1#1 et L3121-2 suffisent à répondre ; L3121-1 est un appui. |
| s21 | Art. 9.1 (Temps partiel) (30e), Art. 6.1#1 (15e) | **Recherche** : 9.1 (minimum de 17 h) est le texte central ; noyé parmi les nombreux articles « temps partiel ». |
| c10 | Art. 1.6#2 (rang 132 au sens, jamais candidat) | **Référence exigeante** : l'article sert à montrer que la convention *ne* stipule *pas* de verrou ; texte sans lien lexical avec la prime. |
| c13 | Art. 3.6#1 (33e), CT:L1226-1 (25e ; 4e au sens) | **Recherche** : la règle des 48 heures (convention et loi) est le cœur de la réponse. |
| p09 | Art. 3 (ARTT) (2)#2 (13e) | Plutôt **référence exigeante** : D3121-24 et L3121-30, qui répondent, sont là. |
| p10 | CT:L3132-2 (55e), Art. 6.1#2 (31e) | Mixte : L3132-1 (interdiction de 7 jours) est là ; L3132-2 et 6.1#2 sont des appuis. |

Avec une référence plus souple sur s14, s20, c10, p09 (signalé seulement : `evals/questions.yaml` validé par Michael,
non modifié), le strict passerait à 90 % (37/41). Vrais échecs de recherche : s02, s21, c13 (et p10 en partie).

## 26/11/2026 : Modèle de réponse et seuil de refus (tâche 11)

Détail et erreurs commentées : `evals/RESULTATS.md`.

- **Seuil de refus avant appel** : `SEUILS = {"reclasseur": 0.5636}`, calibré sur dev seulement avec Opus `low`
  (`calibrer_seuil` : le plus de refus corrects avec au plus 5 % de refus à tort). Sur test il refuse une question
  couverte (p01, note 0,552).
- **Modèle retenu : Sonnet 5.5, effort `low`** (`MODELE_RETENU`, `EFFORT_RETENU`). 7 objectifs sur 9 sur test ;
  manqués : bon article retrouvé (76 %, la recherche) et affirmations sans source (27, le détecteur). Opus `low` :
  mêmes réponses justes sur test mais 0,039 $ par question. Haiku `low` : trop de refus et de « je ne peux pas
  trancher » (33 % de refus à tort).
- Accord Michael / juge : en attente de relecture (`evals/relecture_michael.md`).

## 26/11/2026 : Texte du règlement intérieur corrigé après les mesures

Une phrase de `RI:Article 11` (document inventé) disait que « la mutation et la rétrogradation modifient le
contrat », ce qui est faux en général : une mutation dans le même secteur géographique et sans changement de
qualification n'est qu'un changement des conditions de travail. Nouvelle phrase : « La rétrogradation, et la
mutation lorsqu'elle modifie le contrat de travail, ne peuvent être imposées qu'avec l'accord du salarié… » (sens
disciplinaire inchangé). `data/passages.jsonl` (ce seul passage) et les index ont été reconstruits. **Les mesures
n'ont pas été refaites** : les résultats de `evals/resultats/` ont été obtenus avec l'ancienne phrase. Deux
questions attendent `RI:Article 11` : s36 (dev, durée de la mise à pied) et p01 (test, amendes interdites) ;
aucune ne porte sur la mutation ou la rétrogradation, la correction ne change pas leur référence.

## 30/11/2026 : Essais pour « bon article retrouvé » (version 2, tâche 7, dev seulement) : 12 passages

Mesure : `evals/run_recherche.py --jeu dev`, mode `hybride_reclasse`, critère officiel (tous les articles attendus
parmi les k passages retenus + socle ; k = 8 sauf pour les essais (d), qui le font varier). Dev dentaire : 41 questions comptées ; dev boutique : 31. Règle : on ne garde qu'un
essai qui gagne sur dev **dans les deux secteurs** sans en dégrader aucun. Le jeu test n'a pas été lancé. Résultats :
`secteurs/<nom>/resultats/recherche_2026-11-30_<essai>.md`.

| Essai | Dev dentaire | Dev boutique | Retenu ? |
|---|---|---|---|
| `v2_base` : réglage actuel (union 100 sens + 10 mots-clés, socle mixte) | 80 % (33/41) | 65 % (20/31) | référence |
| (a) contexte (intitulés des parties) pour le reclasseur seul, tous les niveaux (`a_reclasseur_ctx99`) | 80 % (33/41) | 65 % (20/31) | non (aucun gain) |
| (a) idem, 3 niveaux les plus précis (`a_reclasseur_ctx3`) | 80 % (33/41) | 65 % (20/31) | non |
| (a) contexte dans les vecteurs seuls, tous les niveaux (`a_vecteurs_ctx99_reclasseur_ctx0`) | 80 % (33/41) | 65 % (20/31) | non |
| (a) vecteurs + reclasseur, tous les niveaux (`a_vecteurs_ctx99_reclasseur_ctx99`) | 80 % (33/41) | 65 % (20/31) | non |
| (a) vecteurs seuls, 3 niveaux (`a_vecteurs_ctx3_reclasseur_ctx0`) | 80 % (33/41) | 65 % (20/31) | non |
| (a) vecteurs + reclasseur, 3 niveaux (`a_vecteurs_ctx3_reclasseur_ctx3`) | 80 % (33/41) | 65 % (20/31) | non |
| (b) 20 candidats mots-clés au lieu de 10 (`b_motscles20`) | 80 % (33/41) | 65 % (20/31) | non |
| (b) 30 candidats mots-clés (`b_motscles30`) | 80 % (33/41) | 65 % (20/31) | non |
| (c) question reformulée par Haiku pour BM25 (`c_reformulation_motscles`) | 80 % (33/41) | 65 % (20/31) | non |
| (c) question reformulée pour le reclasseur (`c_reformulation_reclasseur`) | **83 % (34/41)** | 61 % (19/31) | non (dégrade la boutique) |
| (c) reformulée pour BM25 et le reclasseur (`c_reformulation_les_deux`) | **83 % (34/41)** | 61 % (19/31) | non (dégrade la boutique) |
| Diagnostic : 200 candidats au reclasseur / tous les 154 passages (`borne_*`) | 80 % (33/41) | 65 % (20/31) | — |
| (d) 10 passages au lieu de 8 (`diag_k10`) | 80 % (33/41) | 65 % (20/31) | non (aucun gain) |
| **(d) 12 passages au lieu de 8 (`diag_k12`, confirmé par `retenu_k12`)** | **83 % (34/41)**, s14 gagnée | **68 % (21/31)**, p08 gagnée | **oui** |
| (e) diversité : 1 place au meilleur niveau absent, 8 passages (`e_diversite1_k8`) | 78 % (32/41) | 65 % (20/31) | non (dégrade le dentaire) |
| (e) diversité : 2 places, 8 passages (`e_diversite2_k8`) | 80 % (33/41) | 65 % (20/31) | non |
| (d + e) 10 passages, diversité 1 ou 2 (`e_diversite{1,2}_k10`) | 83 % (34/41) | 65 % (20/31) | non (rien à la boutique) |
| (d + e) 12 passages, diversité 1 ou 2 (`e_diversite{1,2}_k12`) | 85 % (35/41) | 68 % (21/31) | non (+1 dans un seul secteur, un mécanisme de plus) |

**Retenu : (d) 12 passages** (`NB_PASSAGES = 12`, était 8) ; les autres options restent désactivées
(`CONTEXTE_PASSAGES = 0`, `REFORMULATION = "aucune"`, `PLACES_DIVERSITE = 0`, `NB_CANDIDATS_MOTSCLES = 10`).
L'objectif de 90 % n'est toujours pas atteint par la recherche (83 % au dentaire sur dev).

**Critère de choix** : on retient le changement le plus simple qui gagne dans les deux secteurs sans en dégrader
aucun. Deux essais passent la règle : 12 passages (83 % / 68 %) et 12 passages + diversité (85 % / 68 %). La
diversité (e) n'ajoute qu'une question dans un seul secteur (s02 au dentaire), au prix d'un mécanisme de plus :
on garde 12 passages seuls. **Risque de bruit, pour (d) aussi** : le gain de 12 passages est d'une question sur 41
(s14) et d'une sur 31 (p08) ; il est sensible au hasard du jeu de questions (10 passages ne gagnent rien : l'effet
n'est pas régulier), et reste à confirmer sur test lors de la mesure finale (tâche 10).

- **Coût estimé de 12 passages** : ce qui est envoyé à Claude passe en moyenne de 12 487 à 16 122 caractères au
  dentaire (11,5 → 15,5 passages socle compris) et de 11 319 à 15 081 à la boutique (14,3 → 18,1). Régression du
  coût mesuré de Sonnet `low` (61 réponses de la tâche 11, coût = 0,0067 $ + 0,88 $ par million de caractères de
  passages, corrélation 0,86) : ≈ 0,021 $ par question au dentaire et 0,020 $ à la boutique (0,018 $ et 0,017 $
  avec 8), sous le plafond de 0,025 $ fixé par le contrôleur. Avec 10 passages : 0,019 $ et 0,018 $, sans gain.
- **Diversité (e)** : seule, avec 8 passages, elle perd s17 au dentaire ; avec 10 passages, rien à la boutique ;
  avec 12, + s02 au dentaire seulement (voir le critère ci-dessus). Réglage désactivé (`PLACES_DIVERSITE`).
- Le seuil de refus avant appel (note maximale du reclasseur) ne dépend pas du nombre de passages ; les mesures de
  bout en bout seront refaites avec 12 passages (les réponses en cache ne servent plus : les passages envoyés
  changent).

Ce que disent les essais :

- **Le goulot est le classement du reclasseur, pas les candidats.** Donner au reclasseur tous les passages de la
  boutique (154) ou 200 candidats au dentaire ne change rien ; les articles manquants sont presque tous déjà parmi
  les candidats, classés entre la 9e et la 30e place. Élargir les candidats (b) ou reformuler pour BM25 (c) ne peut
  donc pas aider ; le mode « mots-clés » seul gagne bien 7 points avec la reformulation (39 → 46 % au dentaire,
  29 → 42 % à la boutique), mais ces passages étaient déjà candidats.
- **Le contexte (a) ne déplace aucune question au dentaire**, ni à la boutique sauf une permutation quand le
  reclasseur reçoit 3 niveaux (s14 trouvée, c05 perdue). Les intitulés de section viennent de Légifrance
  (`scripts/construire_contextes.py`, `index/contextes.json`) ; `passages.jsonl` et les index n'ont pas changé.
- **La reformulation pour le reclasseur** gagne s02 et p09 au dentaire (« c koi le max dheure sup » → « contingent
  annuel d'heures supplémentaires ») mais y perd s08, et perd le conflit c05 à la boutique : non gardée, selon la
  règle.
- **Les questions ratées demandent plusieurs articles** (règle générale + texte qui tranche) : 12 passages ne
  gagnent qu'une question par secteur, et la forme la moins chère d'une recherche par texte visé (e) ne tient pas.

Les options (a), (c) et (e) restent des réglages de `config.py`, désactivés, et des options de
`evals/run_recherche.py` (`--contexte`, `--index`, `--reformulation`, `--diversite`, `--k`) : ce code est gardé
parce qu'il rend reproductible le tableau d'essais ci-dessus (chaque ligne se relance avec ces options), et il
servira à la page des briques. Coût de la tâche : ≈ 0,42 $ de reclasseur Voyage (8,4 M jetons), ≈ 0,02 $ de vecteurs (4 index
d'essai), 0,0105 $ de Haiku (compté dans `evals/resultats/budget_v2.json`, poste `reformulation_recherche`). Essais (d) et (e) : 0 $
(notes du reclasseur toutes en cache).

## 30/11/2026 — Tâche 8 (deux secteurs) : la consigne fait citer aussi les conclusions (annulé plus bas : règle 7 retirée)

Règle 7 ajoutée, mot pour mot la même dans les deux consignes (`secteurs/*/consigne.md`) : « Chaque phrase qui donne
une durée, un délai, un montant ou une conclusion cite le passage qui la justifie, même si elle reprend une phrase
précédente. » (Annulé plus bas : règle 7 retirée.) La consigne du dentaire n'était donc plus identique à la v1 : le test vérifie maintenant qu'elle vaut
exactement la v1 plus cette règle (`tests/test_secteur.py`).

Passage dev du dentaire (53 questions, Sonnet 5.5 `low`, juge Opus 5.5 `low`, seuil 0,5636),
`resultats/complet_sonnet_low_dev_2026-11-30.json`, comparé aux questions dev du passage v1 du 26/11 :

| Mesure | Objectif | v1 (26/11, 8 passages) | 30/11 (12 passages + règle 7) |
|---|---|---|---|
| Bon article retrouvé | ≥ 90 % | 80 % ✗ | 83 % ✗ |
| Réponse correcte | ≥ 85 % | 90 % | 83 % ✗ |
| Citations fidèles | ≥ 95 % | 96 % | 94 % ✗ |
| Affirmations sans source | 0 | 54 ✗ | 36 ✗ |
| Refus corrects | ≥ 90 % | 100 % | 100 % |
| Refus à tort | ≤ 5 % | 2 % | 10 % ✗ |
| Conflits bien tranchés | ≥ 80 % | 80 % | 60 % ✗ |
| Coût moyen par question | ≤ 0,03 $ | 0,0178 $ | 0,0221 $ |
| Temps moyen | ≤ 10 s | 3,8 s | 4,1 s |

**Attention : la comparaison mêle deux changements** (12 passages au lieu de 8 depuis la tâche 7, et la règle 7) ;
on ne peut pas attribuer à la seule règle 7 ni la baisse des phrases sans source (54 → 36), ni les reculs. Les
questions qui changent : s03 devient fausse ; c02 et c10 deviennent « ne tranche pas » ; c13 et p08 deviennent des
refus du modèle ([REFUS]) ; p09 devient juste. Le recul des conflits (80 → 60 %) et des refus à tort (2 → 10 %)
peut venir d'une prudence accrue (citer chaque conclusion) ou des 4 passages en plus : à départager par un passage
dev à 12 passages sans la règle 7 (≈ 1,8 $), non fait ici.

Coût : 1,82 $ (assistant 0,95 $, juge 0,87 $) ; `budget_v2.json` 0,37 $ → 2,19 $.

Au passage, `evals/run_complet.py` ne tournait plus depuis l'ajout de la trace « Sous le capot » : l'enveloppe
`RechercheEnregistree` n'avait pas `rechercher_detaille`, que l'assistant appelle. Corrigé, avec un test.

### Détecteur affiné (à valider par Michael ; retiré plus bas, retour au détecteur de la v1)

`est_factuelle` ne signale plus les **réserves sur les documents** (« les passages ne permettent pas de… ») qui ne
contiennent ni chiffre (hors numéros d'articles), ni nombre en lettres, ni montant ou taux, ni conclusion juridique
(s'applique, l'emporte, droit, doit, dû, peut, interdit…). Il ne fait que retirer des phrases à l'ancien détecteur.
Recompté sans nouvel appel : dev du 30/11 36 → 32 ; dev v1 du 26/11 54 → 48. Les phrases retirées sont dans
`phrases_plus_signalees.md`. **Ce commit est à annuler (`git revert`) si Michael juge qu'une de ces phrases est une
vraie affirmation sans source.**

### Décision : règle 7 retirée, 12 passages gardés, détecteur affiné gardé (30/11/2026 ; détecteur retiré plus bas)

Pour séparer les deux changements, un passage dev à 12 passages **sans** la règle 7 a été fait
(`resultats/complet_sonnet_low_dev_k12_sans_regle7_2026-11-30.json`, 1,83 $). Les trois passages dev (53 questions,
Sonnet 5.5 `low`) :

| Mesure | Objectif | 8 passages, sans règle (v1) | 12 passages, sans règle | 12 passages + règle 7 |
|---|---|---|---|---|
| Bon article retrouvé | ≥ 90 % | 80 % ✗ | 83 % ✗ | 83 % ✗ |
| Réponse correcte | ≥ 85 % | 90 % | 90 % | 83 % ✗ |
| Citations fidèles | ≥ 95 % | 96 % | 99 % | 94 % ✗ |
| Affirmations sans source | 0 | 54 ✗ | 55 ✗ | 36 ✗ |
| Refus corrects | ≥ 90 % | 100 % | 100 % | 100 % |
| Refus à tort | ≤ 5 % | 2 % | 7 % ✗ | 10 % ✗ |
| Conflits bien tranchés | ≥ 80 % | 80 % | 70 % ✗ | 60 % ✗ |
| Coût moyen par question | ≤ 0,03 $ | 0,0178 $ | 0,0216 $ | 0,0221 $ |
| Temps moyen | ≤ 10 s | 3,8 s | 3,8 s | 4,1 s |

- **12 passages gardés** : seules 2 questions changent de verdict par rapport à 8 (s21 et c13 passent de « faux » à
  « ne tranche pas ») ; correction égale, citations fidèles 96 → 99 %. Les refus à tort (7 %) sont à surveiller au
  test final.
- **Règle 7 retirée des deux consignes** : elle change 7 verdicts, presque tous vers la prudence (s03 devient
  fausse, c02 et c10 ne tranchent plus, c13 et p08 deviennent des [REFUS] du modèle ; seule p09 devient juste). Elle
  baisse les phrases sans source (55 → 36) surtout en **transformant des phrases sans source en phrases mal
  sourcées** (citations infidèles 1 → 8) et en faisant **refuser à tort**. La consigne du dentaire est de nouveau
  identique à la v1, octet pour octet (test `test_consigne_identique_a_la_v1`).
- **Détecteur affiné gardé** : Michael a validé les 4 phrases de `phrases_plus_signalees.md` (« Oui, les 4 ») ; il
  ne retire que des réserves sur les documents (« les passages ne permettent pas de… »).

**Conséquence honnête : l'objectif « 0 affirmation sans source » reste manqué.** Sur la configuration retenue
(12 passages, sans règle 7), le détecteur affiné ne retire aucune phrase : **55 → 55 sur dev**. Les phrases
signalées restent surtout des conclusions appliquées au cas et des calculs, tirés d'une phrase citée juste avant.

Coût de la tâche 8 : 3,65 $ (deux passages dev) ; `evals/resultats/budget_v2.json` à 4,02 $.

### Correctif de relecture : le détecteur passe à une liste blanche (30/11/2026 ; retiré plus bas)

La relecture a trouvé une vraie règle que la première version de `est_reserve` ne signalait plus : « Les passages ne
mentionnent pas d'exception : le délai ne court pas pendant la maladie. » (« ne court pas » n'était pas dans la
liste des mots de conclusion). Une liste noire de mots ne suffit pas. Nouvelle règle (`controle.py`) : une phrase
n'est une réserve que si elle parle des passages, textes ou documents et que **chacune** de ses négations porte sur
un verbe qui décrit le contenu des documents (permettre, contenir, préciser, figurer, mentionner, fixer, dire,
indiquer, fournir, prévoir, citer, chiffrer, trancher ; « je ne peux pas dire / trancher… » compte si l'infinitif est
de la liste) ; toujours sans chiffre hors numéros d'articles, sans valeur, et sans mot de conclusion (liste
complétée : s'impose, court, produit, licite, nul, dérogation, valable, applicable).

Recompte hors ligne (aucun appel), phrases sans source sur dev :

| Passage dev | Ancien détecteur | 1re version | Liste blanche |
|---|---|---|---|
| 8 passages, sans règle (v1, 26/11) | 54 | 48 | 51 |
| 12 passages, sans règle (configuration retenue) | 55 | 55 | **55** |
| 12 passages + règle 7 (abandonné) | 36 | 32 | 33 |

Des 4 phrases validées par Michael, **s36 redevient signalée** (« je ne peux donc pas vérifier », « n'est pas non
plus citée » ne portent pas sur un verbe de la liste) : la règle la plus sûre l'emporte. s06, s17 et c10 restent non
signalées. Sur la v1, s02, s36 et p10 (« ne prévoient aucune dérogation ») redeviennent signalées. L'objectif
« 0 affirmation sans source » reste manqué : 55 sur dev dans la configuration retenue.

### Correctif 2 de relecture : une réserve est une phrase à proposition unique (30/11/2026 ; retiré plus bas)

Une règle affirmée dans la même phrase, après la réserve, passait encore (« Les passages ne fixent pas de durée
maximale, donc elle est illimitée. », « Les passages ne disent pas le délai ; le salarié est libre de partir. »).
Règle la plus simple et la plus sûre : une phrase qui contient une virgule, « ; », « : » ou un connecteur de
conséquence ou d'opposition (donc, alors, ainsi, par conséquent, mais, cependant, toutefois, pourtant, néanmoins,
en revanche) n'est jamais une réserve.

Recompte hors ligne, phrases sans source sur dev :

| Passage dev | Ancien détecteur | Liste blanche | + proposition unique |
|---|---|---|---|
| 8 passages, sans règle (v1, 26/11) | 54 | 51 | **54** |
| 12 passages, sans règle (configuration retenue) | 55 | 55 | **55** |
| 12 passages + règle 7 (abandonné) | 36 | 33 | **35** |

Des 4 phrases validées par Michael, **seule s06 reste non signalée** ; s17 et c10 (virgules, « donc ») le sont de
nouveau, comme s36. Le détecteur affiné ne change plus rien sur la v1 ni sur la configuration retenue : il est gardé
comme garde-fou étroit, sans effet sur le chiffre. **L'objectif « 0 affirmation sans source » reste manqué : 55 sur
dev.**

### Bilan de la tâche 8 : retour au détecteur de la v1 (30/11/2026)

- **Règle 7 retirée** des deux consignes : elle baissait les phrases sans source (55 → 36) surtout en les
  transformant en phrases mal sourcées (citations infidèles 1 → 8) et en faisant refuser à tort ; réponse correcte
  90 → 83 %, conflits 70 → 60 % (passages dev à 12 passages avec et sans la règle).
- **12 passages gardés** (tâche 7) : correction égale (90 %), citations fidèles 99 %.
- **Détecteur affiné essayé puis retiré** : trois versions (réserves sans chiffre ni conclusion, puis liste blanche
  de verbes, puis phrase à proposition unique) ; chaque relecture a trouvé des règles déguisées en réserves qui
  passaient (« …, donc elle est illimitée », « … et le salarié est libre de partir »), et sur la configuration
  retenue il ne changeait pas le chiffre (55 → 55). `controle.py` est revenu exactement à sa version d'avant la
  tâche (`git diff 498d8f0` vide) : est factuelle toute phrase avec un chiffre, « article(s) » ou un mot de
  `MOTS_FACTUELS`. Le test `test_conclusion_chiffree_reste_factuelle` garde les cas utiles (conclusion chiffrée,
  règle déguisée en réserve : toujours signalées).

**Conséquence : 55 phrases sans source sur dev** (Sonnet `low`, 12 passages, consigne v1). L'objectif « 0 » est
manqué ; c'est le chiffre honnête, mesuré par le détecteur le plus strict. Ces phrases sont surtout des conclusions
appliquées au cas, des calculs et des réserves (voir la relecture de la v1 dans RESULTATS.md). Coût de la tâche 8 :
3,65 $.

## Moteur figé et seuil recalibré (30/11/2026, tâche 9)

- **Moteur figé le 30/11/2026.** Réglages retenus (détail : bloc de commentaires en tête de `src/assistant_rh/config.py`) : Sonnet 5.5 `low` ; `NB_PASSAGES = 12` ; union 100 + 10 ; socle « mixte » ; `CONTEXTE_PASSAGES = 0`, `REFORMULATION = "aucune"`, `PLACES_DIVERSITE = 0` (options gardées, désactivées) ; consignes de la v1 (règle 7 retirée) ; détecteur de la v1. Après ce point, plus aucun changement de recherche, de consigne commune ni de détecteur.
- **Méthode du recalibrage.** Le passage dev doit être fait sans seuil (`passer --seuil 0 --essai sans_seuil`) : avec un seuil, les questions refusées avant appel n’ont pas de réponse du modèle et masquent ses propres abstentions (le fichier dentaire `..._k12_sans_regle7` en avait 10). `calibrer --essai sans_seuil` lit ce passage. Règle de `calibrer_seuil` ajustée : la limite de refus à tort est 5 %, ou le taux que le modèle atteint déjà seul s’il est plus haut (le seuil ne peut pas réparer ses refus à tort, il ne doit pas en ajouter).
- **Seuil du dentaire : 0,5636 → 0,5636 (inchangé).** Calibré sur les 53 questions de dev, Sonnet `low`, 12 passages, passage sans seuil (0,21 $ : ce n’est pas un passage entièrement neuf ; les réponses en cache des 43 questions déjà posées avec la même configuration ont été réutilisées, seules les 10 questions refusées avant appel dans l’ancien fichier ont été réellement payées). Il est borné par **h15** (« à refuser », note 0,5475, que le modèle ne refuse pas seul) et **p03** (« à refuser », 0,5797, refusée par le modèle) ; la question couverte la plus basse est c13 (0,6116, déjà une abstention du modèle).
- **Effet sur dev** : refus corrects 11/12 → **12/12** (92 % → 100 %) ; refus à tort 3/40 → **3/40** (7 %, tous des abstentions du modèle, aucun ajouté par le seuil) ; coût moyen 0,0211 $ → 0,0216 $ (moyenne sur les questions qui appellent Claude).
- **Mesures dev avec le seuil** : article 83 % ✗, réponse correcte 90 %, citations fidèles 99 %, phrases sans source 55 ✗, refus corrects 100 %, refus à tort 7 % ✗, conflits 70 % ✗, coût 0,0216 $, temps 3,8 s.

## Ce que chaque brique apporte (30/11/2026, tâche 11)

Mesures **descriptives**, sur le jeu test, du moteur figé : **aucun réglage n'a été fait d'après elles** (le moteur
reste celui de la tâche 9). Fichiers : `resultats/briques_recherche_test_2026-11-30.json`,
`resultats/briques_bout_en_bout_test_2026-11-30.json` (écrits par `evals/briques.py`), et les passages
`resultats/complet_sonnet_low_test_{sans_reclassement,sans_socle,sans_verrou}_2026-11-30.json`. Effectifs petits :
21 questions comptées pour l'article et la correction, 5 conflits, 6 questions à refuser.

- **Seuil cosinus de la variante « sans reclassement » : 0,4966** (0,496568500995636), calibré sur les 53 questions
  de dev avec la règle de `calibrer_seuil`, **sans appel à Claude** : seules comptent la meilleure note cosinus
  (mode `hybride`) et l'étiquette `doit_refuser` (aucune abstention du modèle supposée). Décision C du contrôleur.
- Recherche seule (bon article retrouvé, 17 sur 21 en complet) : mots-clés seuls 5/21, sens seul 13/21, hybride sans
  reclassement 12/21, sans union 17/21 (aucun effet), sans socle 15/21.
- De bout en bout (Sonnet `low`) : **sans reclassement**, réponse correcte 20/21 → 14/21, conflits 5/5 → 3/5,
  refus à tort 0 → 2 ; **sans socle**, conflits 5/5 → 2/5, réponse correcte 20/21 → 18/21, refus à tort 0 → 2 ;
  **sans verrou**, refus corrects 6/6 → 5/6, 5 questions de plus envoyées à Claude, le reste inchangé.
- L'union des candidats (10 de BM25 en plus) n'apporte rien de mesurable sur ce test ; elle est gardée (moteur figé).
