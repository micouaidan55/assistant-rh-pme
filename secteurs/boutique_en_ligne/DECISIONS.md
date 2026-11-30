# Décisions du secteur « boutique en ligne »

## 2026-11-29 : Nom de la boutique

Nom provisoire de la conception : « Maison Lumen ». Recherche web du 29/11 (« Maison Lumen » luminaires, puis « Maison Lumen » seul) : pas de boutique de luminaires de ce nom, mais des noms trop proches dans la même famille de produits, dont **Lumen, maison de parfums d'intérieur** (marque française de bougies et diffuseurs, présente sur le salon Maison&Objet) et **Lumen Center Italia** (fabricant de luminaires). Pour ne pas imiter une vraie marque, la boutique s'appelle **« Atelier Ombrelune »**, nom inventé : la recherche « Atelier Ombrelune » luminaires ne renvoie aucun résultat (les noms voisins trouvés, « Atelier Jour de Lune », « Ombelles », sont nettement différents). Chaque document porte la mention « boutique inventée pour la démo ».

## 2026-11-29 : Source du Code de la consommation

Le Code de la consommation (`LEGITEXT000006069565`) n'est pas dans SocialGouv legi-data. Il vient de l'archive LEGI de la DILA, `Freemium_legi_global_20261108-140000.tar.gz` (1 260 809 118 octets, environ 1,2 Go), lue en flux par `src/assistant_rh/corpus/legi.py` : seuls les 8 061 fichiers XML du code sont extraits (dans `data/brut/`, ignoré par git), puis seuls les articles à l'état `VIGUEUR` des thèmes de `secteur.yaml` sont gardés. Date de version de chaque passage : celle de l'archive (08/11/2026) ; lien Légifrance par article (`codes/article_lc/LEGIARTI…`).

## 2026-11-29 : Thèmes et numéros vérifiés dans le texte

Les numéros d'articles ont été relus dans le texte en vigueur, et deux pistes de la conception ont été corrigées :
- le **transfert des risques** est à `L216-2` (et `L216-3` quand le client choisit son propre transporteur), pas à `L216-4` (notice d'emploi) ;
- il n'y a **plus d'article qui répute « non écrite » une clause écartant la garantie légale** : l'ancien `L241-5` (et avant lui `L211-17`) a été remplacé le 01/10/2021 ; le `L241-5` en vigueur est une amende civile. La primauté de la garantie légale repose sur `L217-21` (« en sus des obligations légales ») et sur les clauses abusives (`L212-1`, `L241-1`).

Thèmes retenus : information précontractuelle et prix, conditions générales, contrats à distance, rétractation (sauf les articles propres au contenu numérique), livraison et transfert des risques, garantie légale de conformité et mises à jour des biens connectés, garantie commerciale, clauses abusives, quelques pratiques commerciales (option cochée par défaut, numéro surtaxé, refus de vente), conservation du contrat, pièces détachées, médiation, sanctions. Résultat : 154 passages (118 de loi, 19 des CGV, 17 du guide).

## 2026-11-29 : Socle de hiérarchie (complété plus bas, voir « Correctifs »)

`CC:L221-29` (le chapitre des contrats à distance est d'ordre public), `CC:L242-3` (nullité de l'abandon du droit de rétractation), `CC:L212-1` (clause abusive), `CC:L241-1` (clause abusive réputée non écrite, article d'ordre public) et `CC:L217-21` (la garantie commerciale s'ajoute à la garantie légale). Ce sont les articles qui disent pourquoi la loi l'emporte sur une clause des CGV ou du guide dans les conflits de `documents/RECOUPEMENTS.md`. `CC:R212-1` (liste noire) n'est pas dans le socle : il est long et ne sert qu'à certains conflits, où la recherche doit le trouver. Les livraisons n'ont pas d'article d'ordre public propre (`L216-8` étend seulement le chapitre aux non-professionnels) : leurs conflits se tranchent par `L216-1`, `L216-2`, `L216-6` et les clauses abusives.

## 2026-11-29 : Correctifs après relecture (socle, titres, L111-8)

- **Socle complété** : `CGV:Article 1` (« Elles prévalent sur tout autre document de la boutique, notamment […] les consignes internes du service client ») porte la règle « les CGV engagent la boutique avant le guide », comme `L1321-3` pour le règlement intérieur dentaire ; il tranche les lignes 10 et 24 de `documents/RECOUPEMENTS.md` (la ligne 18 se tranche par la loi, `L216-2` et `L221-15`, et par la clause abusive de l'article 7 des CGV, `L212-1` et `L241-1`). `CC:L121-18` (section du paiement supplémentaire sans consentement exprès d'ordre public) tranche la ligne 19 (option cochée par défaut, `L121-17`). Socle : 7 passages.
- **Pas de socle pour les lignes 25, 26 et 27** (`L121-16` numéro surtaxé, `L612-4` médiation obligatoire, `L213-1` conservation) : chacun ne sert qu'à une question ; ils sont marqués « à poser en question simple (plusieurs textes), pas en conflit au sens du jeu » plutôt que d'alourdir chaque recherche.
- **Titres des documents** : « Conditions générales de vente — Atelier Ombrelune (boutique inventée pour la démo) » et « Guide interne du service client — Atelier Ombrelune (boutique inventée pour la démo) ». Le titre entre dans le texte vectorisé : passages et index (BM25 et vecteurs) reconstruits, coût Voyage négligeable (≈ 0,002 $).
- **`CC:L111-8` hors socle** : il rend d'ordre public le chapitre de l'obligation générale d'information (`L111-1` à `L111-7`). Pour une vente en ligne, la même information précontractuelle est due par `L221-5`, dont le chapitre est déjà d'ordre public par `CC:L221-29` (dans le socle) ; et le seul conflit d'information du tableau (délais « indicatifs », ligne 13) se tranche par `L216-1` et la clause présumée abusive `R212-2` 7°, réputée non écrite par `CC:L241-1` (dans le socle). `L111-8` ferait doublon ; il reste dans le corpus, trouvable par la recherche.

## 2026-11-29 : Seuil de refus

Seuil provisoire du reclasseur : celui du dentaire (0,5636), à recalibrer sur le jeu de dev de la boutique (tâche 10).

## 30/11/2026 : Essais pour « bon article retrouvé » (tâche 7, dev seulement) : 12 passages

Tableau complet et analyse : `secteurs/cabinet_dentaire/DECISIONS.md` (même date). Dev boutique, mode
`hybride_reclasse`, critère officiel, 31 questions comptées :

| Essai | Dev boutique | Dev dentaire | Retenu ? |
|---|---|---|---|
| `v2_base` | 65 % (20/31) | 80 % (33/41) | référence |
| (a) contexte des passages (6 variantes : vecteurs, reclasseur, 3 ou tous les niveaux) | 65 % (20/31) | 80 % (33/41) | non |
| (b) 20 ou 30 candidats mots-clés | 65 % (20/31) | 80 % (33/41) | non |
| (c) reformulation Haiku pour BM25 | 65 % (20/31) | 80 % (33/41) | non |
| (c) reformulation pour le reclasseur (seul ou avec BM25) | 61 % (19/31) | 83 % (34/41) | non (dégrade la boutique) |
| Diagnostic : les 154 passages donnés au reclasseur | 65 % (20/31) | — | — |
| (d) 10 passages au lieu de 8 | 65 % (20/31) | 80 % (33/41) | non |
| **(d) 12 passages au lieu de 8** | **68 % (21/31)** | **83 % (34/41)** | **oui** (`NB_PASSAGES = 12`) |
| (e) diversité par niveau (1 ou 2 places), avec 8, 10 ou 12 passages | 65 %, 65 %, 68 % | 78-80 %, 83 %, 85 % | non |

Retenu : 12 passages (p08 retrouvée), coût estimé ≈ 0,020 $ par question avec Sonnet `low` (0,017 $ avec 8) :
le changement le plus simple qui gagne dans les deux secteurs. Gain d'une question sur 31, sensible au hasard, à
confirmer sur test (tâche 10). La diversité n'apporte rien ici. Le code des essais non retenus est gardé, désactivé,
pour pouvoir relancer chaque ligne du tableau. À la boutique, les ratés sont surtout des conflits (5/10 trouvés) : il manque l'article de loi
qui tranche (`L221-18`, `L221-29`, `L217-1`…) ou la clause des CGV / du guide visée par la question ; le reclasseur
les place entre la 9e et la 30e place alors que tous les passages lui sont donnés.

## 30/11/2026 : Règle 7 « citer aussi les conclusions » essayée puis retirée (tâche 8)

La règle « Chaque phrase qui donne une durée, un délai, un montant ou une conclusion cite le passage qui la
justifie, même si elle reprend une phrase précédente. » a été ajoutée aux deux consignes, mesurée sur le dev du
**dentaire seulement** (la boutique n'a pas été passée, pour le budget), puis retirée des deux. Sur le dentaire, à
12 passages : réponse correcte 90 → 83 %, citations fidèles 99 → 94 %, refus à tort 7 → 10 %, conflits 70 → 60 %,
pour 55 → 36 phrases sans source, en partie remplacées par des citations infidèles (1 → 8). Détail et tableau des
trois passages : `secteurs/cabinet_dentaire/DECISIONS.md`. La consigne de la boutique est revenue à son texte
d'avant la tâche 8 ; un détecteur affiné (réserves sur les documents non signalées) a aussi été essayé
puis retiré : chaque version laissait passer des règles déguisées, sans changer le chiffre du dentaire (55 sur
dev) ; le détecteur des deux secteurs est celui de la v1. L'objectif « 0 affirmation sans source » n'est pas mesuré ici sur la boutique.

## Moteur figé et seuil calibré (30/11/2026, tâche 9)

- **Moteur figé le 30/11/2026.** Réglages retenus (détail : bloc de commentaires en tête de `src/assistant_rh/config.py`) : Sonnet 5.5 `low` ; `NB_PASSAGES = 12` ; union 100 + 10 ; socle « mixte » ; `CONTEXTE_PASSAGES = 0`, `REFORMULATION = "aucune"`, `PLACES_DIVERSITE = 0` (options gardées, désactivées) ; consignes de la v1 (règle 7 retirée) ; détecteur de la v1. Après ce point, plus aucun changement de recherche, de consigne commune ni de détecteur.
- **Méthode du recalibrage.** Le passage dev doit être fait sans seuil (`passer --seuil 0 --essai sans_seuil`) : avec un seuil, les questions refusées avant appel n’ont pas de réponse du modèle et masquent ses propres abstentions (le fichier dentaire `..._k12_sans_regle7` en avait 10). `calibrer --essai sans_seuil` lit ce passage. Règle de `calibrer_seuil` ajustée : la limite de refus à tort est 5 %, ou le taux que le modèle atteint déjà seul s’il est plus haut (le seuil ne peut pas réparer ses refus à tort, il ne doit pas en ajouter).
- **Premier passage dev complet de la boutique** (40 questions, Sonnet `low`, sans seuil, 1,54 $ avec le juge) : article retrouvé 68 % ✗, réponse correcte 100 %, citations fidèles 92 % ✗, phrases sans source 26 ✗, refus corrects 100 %, refus à tort 0 %, conflits 90 %, coût 0,0202 $, temps 3,8 s.
- **Seuil de la boutique : 0,5636 (provisoire, repris du dentaire) → 0 (pas de refus avant appel).** Sur dev, le modèle refuse seul les 9 questions à refuser (9/9) : aucun seuil ne gagne quoi que ce soit, et `calibrer_seuil` rend 0. Les deux questions qui bornent la zone : **h04** (à refuser, note 0,5697, refusée par le modèle) et **s14** (couverte, note la plus basse 0,6002). Un seuil au milieu (0,585) serait neutre sur dev (0 refus à tort ajouté) mais sans gain mesuré ; il n’a pas été gardé. **À revoir sur test si un hors-corpus passe** : c’est le filet de sécurité qui manque.
- **Effet sur dev** : refus corrects 9/9 avant et après ; refus à tort 0/31 avant et après ; l’ancien seuil provisoire 0,5636 aurait donné le même résultat.
- **Décision du contrôleur (30/11/2026) : seuil 0 → 0,585, gardé comme filet de sécurité**, sans gain mesuré sur dev, par cohérence avec les deux verrous de refus de chaque secteur ; la règle « plus bas seuil à gain égal » donnait 0. Vérifié hors ligne sur le passage dev sans seuil : aucune question répondue n'a une note sous 0,585, donc aucun verdict ne change (refus corrects 9/9, refus à tort 0/31) ; seuls le coût et le temps moyens bougent (0,0202 → 0,0214 $, 3,8 → 4,4 s) parce que les questions refusées avant appel sortent de la moyenne.

## 30/11/2026 : Articles liés essayés, non retenus (tâche 10b)

**Pourquoi.** La première mesure test (3 objectifs sur 9) a 5 réponses fausses : s07, s12, c08, c11 et p05. Dans
chacune, il manque un article attendu dans les passages donnés à Claude. Dans 4 cas, le modèle applique alors la
clause des CGV au lieu de la loi : p05 donne par exemple « 7 jours à compter de la commande » (CGV art. 9), alors que
L221-18 impose 14 jours à compter de la réception. L'idée testée : quand une clause des CGV ou du guide est retenue,
ajouter l'article de loi qui la gouverne, comme on ajoute le socle.

**Mécanisme (gardé dans le code, testé).** La fiche du secteur a deux champs : `articles_lies` (clause interne →
articles de loi) et `max_articles_lies` (plafond par question, 0 = pas de plafond). Les passages ajoutés ont
note_type « lie ». Ils viennent après le socle, sans doublon, ne comptent pas pour le seuil de refus et sont
montrés à l'étape 4 de « Sous le capot ». Le kit (`secteurs/_modele/secteur.yaml`) les présente comme une option.
Fiche vide : aucun effet. Sur le dentaire, recherche et clés de cache sont identiques sur les 80 questions
(vérifié hors ligne).

**Essai 1, table large.** 30 clauses, reliées à tous les articles du thème cités dans `documents/RECOUPEMENTS.md`
(1 à 4 par clause), sans plafond. Une question reçoit jusqu'à 18 passages liés.

**Essai 2, table ciblée** (décision du contrôleur). Pour chaque clause, on ne garde que l'article qui tranche le
conflit (deux au plus), R212-1 ou R212-2 pour les clauses abusives, et au plus 4 passages liés par question, en
partant des clauses les mieux classées. Liens de l'essai 2 :
- CGV : 2 → L121-16 ; 3 → L121-17, L216-2 ; 4 → R212-1 ; 6 → L216-1, R212-2 ; 7 → L216-2 ; 8 → L216-5, R212-1 ;
  9 → L221-18 ; 10 → L221-21, L221-23 ; 11 → L221-24 ; 12 → L221-28 ; 13 → L217-3 ; 14 → L217-7, L217-9 ;
  16 → L217-19 ; 17 → L221-15, R212-1 ; 18 → L612-4 ; 19 → L213-1.
- Guide : 3 → L221-18 ; 4 → L221-23 ; 5 → L221-24 ; 6 → L216-5 ; 7 → L216-6 ; 8 → L217-7 ; 9 → L217-9, L217-12 ;
  11 → L217-1 ; 12 → L221-18 ; 13 → L221-21 ; 16 → L612-4 ; 17 → L216-2, L221-15.

**Mesures sur dev seulement.** Sonnet `low`, seuil 0,585. Point de départ : le passage dev sans articles liés.

| Mesure | Sans articles liés | Essai 1 (large) | Essai 2 (ciblé, plafond 4) |
|---|---|---|---|
| Bon article retrouvé | 68 % (21/31) | 74 % (23/31) | 77 % (24/31) |
| Réponse correcte | 100 % (31/31) | 94 % (29/31) | 94 % (29/31) |
| Citations fidèles | 92 % (125/136) | 93 % (123/132) | 93 % (115/124) |
| Affirmations sans source | 26 | 33 | 33 |
| Refus corrects | 100 % (9/9) | 100 % (9/9) | 100 % (9/9) |
| Refus à tort | 0 % (0/31) | 3 % (1/31) | 3 % (1/31) |
| Conflits bien tranchés | 90 % (9/10) | 90 % (9/10) | 90 % (9/10) |
| Coût moyen | 0,0214 $ | 0,0230 $ | 0,0221 $ |
| Temps moyen | 4,4 s | 4,2 s | 4,1 s |

**Pourquoi ce n'est pas retenu.** La règle fixée avant l'essai était : la recherche doit progresser, et aucune
mesure ne doit reculer de plus d'une question. Dans les deux essais, la recherche progresse, mais la justesse recule
de 2 questions, les mêmes les deux fois :
- **c10** (colis abîmé sans réserves) : les articles qui tranchent sont maintenant dans les passages (R212-1 et
  L221-15 dans l'essai 2), mais le modèle refuse toujours de dire que la clause des CGV art. 8 est abusive. Le juge
  le compte cette fois comme un conflit mal tranché.
- **p04** (CGV art. 17, exclusion de responsabilité) : l'article attendu est trouvé, mais le modèle répond [REFUS].
  Les passages liés de p04 sont les mêmes dans les deux essais, donc sa réponse est la même (reprise du cache).
Avoir le bon article ne suffit pas : le modèle reste prudent devant une clause qu'il devrait écarter. Le défaut vient
de la consigne commune, qui est figée (voir « Moteur figé »), plus que de la recherche. Deux questions de recul sur
31 peuvent venir du hasard, mais la règle avait été fixée d'avance. Le jeu test n'a donc pas été relancé : il n'a
servi qu'une fois (mesure 1, 3 objectifs sur 9). La fiche de la boutique a `articles_lies: {}` : le moteur est celui
de la mesure test.

**Coût des deux essais :** 1,66 $ (essai 1 : 1,06 $ ; essai 2 : 0,60 $, une partie des réponses venant du cache).
Résultats : `resultats/recherche_2026-11-30_articles_lies{,_cibles}.{json,md}` et
`resultats/complet_sonnet_low_dev_articles_lies{,_cibles}_2026-11-30.json`.

## Ce que chaque brique apporte (30/11/2026, tâche 11)

Mesures **descriptives**, sur le jeu test, du moteur figé : **aucun réglage n'a été fait d'après elles** (le moteur
reste celui de la tâche 9). Fichiers : `resultats/briques_recherche_test_2026-11-30.json`,
`resultats/briques_bout_en_bout_test_2026-11-30.json` (écrits par `evals/briques.py`), et les passages
`resultats/complet_sonnet_low_test_{sans_reclassement,sans_socle,sans_verrou}_2026-11-30.json`. Effectifs petits :
17 questions comptées pour l'article et la correction, 5 conflits, 3 questions à refuser.

- **Seuil cosinus de la variante « sans reclassement » : 0,5016** (0,501621663570404), calibré sur les 40 questions
  de dev avec la règle de `calibrer_seuil`, **sans appel à Claude** : seules comptent la meilleure note cosinus
  (mode `hybride`) et l'étiquette `doit_refuser`. Décision C du contrôleur.
- Recherche seule (bon article retrouvé, 11 sur 17 en complet) : mots-clés seuls 3/17, sens seul 8/17, hybride sans
  reclassement 7/17, sans union 11/17 (aucun effet), sans socle 7/17 (le socle contient des articles attendus).
- De bout en bout (Sonnet `low`) : **sans reclassement**, réponse correcte 12/17 → 9/17, refus à tort 2 → 5,
  phrases sans source 19 → 23 ; **sans socle**, l'article retrouvé baisse (11 → 7/17) mais la réponse correcte
  **monte** (12/17 → 14/17), citations fidèles 92 → 98 %, refus à tort 2 → 1, phrases sans source 19 → 26,
  conflits inchangés (3/5) : sur ce secteur, le socle aide la mesure d'article et nuit un peu aux réponses (deux
  questions d'écart, à lire avec prudence) ; **sans verrou**, rien ne change hors coût (3 questions de plus
  envoyées à Claude, qui les refuse seul).
- Constat seulement : le socle n'est pas retiré (moteur figé, et le test ne sert pas au réglage).
- Coût de ces mesures (tâche 11, les deux secteurs ensemble) : 3,23 $ d'assistant et de juge, `evals/resultats/budget_v2.json`
  passé de 9,16 $ à 12,39 $. La répartition par secteur n'a pas été enregistrée (une partie des réponses venait du cache).
