# Résultats du cabinet dentaire

Résultats de bout en bout : la version 2 (30/11/2026) d'abord, puis la version 1 (tâche 11, 26/11/2026).

## Version 2 (30/11/2026)

Mesure finale de la version 2 (moteur figé le 30/11/2026), sur les **27 questions test**, avec Claude Sonnet 5.5
`low` : `uv run python evals/run_complet.py passer --secteur cabinet_dentaire --config sonnet_low --jeu test`
(seuil de la fiche, 0,5636). Résultats : `secteurs/cabinet_dentaire/resultats/complet_sonnet_low_test_2026-11-30.json`.
Mêmes questions, même juge (Opus 5.5 `low`), mêmes règles de calcul (`evals/metriques.py`) qu'en version 1.

### Tableau v1 → v2 sur test (Sonnet 5.5 `low`)

✗ = objectif non tenu.

| Mesure | Objectif | v1 (26/11) | v2 (30/11) | Écart |
|---|---|---|---|---|
| Bon article retrouvé | ≥ 90 % | 76 % ✗ (16 sur 21) | 81 % ✗ (17 sur 21) | + 1 question (s07) |
| Réponse correcte | ≥ 85 % | 86 % (18 sur 21) | 95 % (20 sur 21) | + 2 questions (s07, p01) |
| Citations fidèles | ≥ 95 % | 97 % (63 sur 65) | 99 % (71 sur 72) | + 1,7 point |
| Affirmations sans source | 0 | 27 ✗ (14 réponses) | 28 ✗ (13 réponses) | + 1 phrase |
| Refus corrects | ≥ 90 % | 100 % (6 sur 6) | 100 % (6 sur 6) | = |
| Refus à tort | ≤ 5 % | 5 % (1 sur 21) | 0 % (0 sur 21) | − 1 question (p01) |
| Conflits bien tranchés | ≥ 80 % | 100 % (5 sur 5) | 100 % (5 sur 5) | = |
| Coût moyen par question | ≤ 0,03 $ | 0,0176 $ (21 appels) | 0,0220 $ (22 appels) | + 25 % |
| Temps moyen | ≤ 10 s | 3,3 s | 3,6 s | + 0,3 s |

**7 objectifs sur 9 tenus, comme en v1** ; les deux manqués sont les mêmes (bon article retrouvé, affirmations sans
source). **Non-régression vérifiée** (règle du plan : les 7 objectifs tenus en v1 restent tenus, et aucune mesure ne
recule de plus d'une question) : aucune mesure comptée en questions ne recule ; « affirmations sans source » prend
une phrase (27 → 28), dans la tolérance ; le coût monte de 0,0176 $ à 0,0220 $ (12 passages envoyés au lieu de 8)
et reste sous 0,03 $.

Effectifs : 21 questions comptées pour l'article, la réponse et les refus à tort (une question y vaut 4,8 points),
6 à refuser, 5 conflits, 22 appels à Claude (les 5 autres sont refusées avant l'appel par le seuil : h01, h07, h10,
h13, p04 ; h04 est refusée par Claude). Petits effectifs : les gains de la v2 tiennent à 1 ou 2 questions.

### Ce qui a changé entre v1 et v2

- **12 passages envoyés à Claude au lieu de 8** (`NB_PASSAGES = 12`, tâche 7) : le seul réglage de recherche gardé
  sur les essais de dev des deux secteurs (contexte des passages, candidats mots-clés, reformulation, diversité par
  niveau : essayés, non retenus). C'est lui qui fait entrer L3141-5-1 dans les passages de s07.
- **Seuil de refus recalculé** sur dev, avec une passe sans seuil (tâche 9) : 0,5636, inchangé.
- **Règle 7 de la consigne (« citer aussi les conclusions ») essayée puis retirée** (tâche 8) : sur dev elle
  remplaçait des phrases sans source par des citations infidèles et faisait baisser la justesse (réponse correcte
  90 → 83 %, citations fidèles 99 → 94 %). La consigne est celle de la v1.
- **Détecteur affiné des affirmations sans source essayé puis retiré** : chaque version laissait passer des règles
  déguisées, sans changer le chiffre de dev. Le détecteur est celui de la v1.
- Modèle, juge, questions, références et corpus : inchangés.

Le détail des essais est dans `secteurs/cabinet_dentaire/DECISIONS.md` (30/11/2026).

### Honnêteté sur le jeu test

Le jeu test du dentaire **a déjà servi une fois**, pour la mesure finale de la v1 (26/11/2026), et ses erreurs
étaient connues (elles sont commentées plus bas). Entre v1 et v2, **rien n'a été réglé sur test** : chaque choix de la
v2 (12 passages, seuil, règle 7, détecteur) a été mesuré et décidé sur dev seulement, et le test n'a été relancé
qu'une fois, pour cette mesure. On ne peut pas exclure que la connaissance des erreurs de la v1 (articles manquants
dans s07 et s34) ait orienté les pistes essayées ; c'est pourquoi ce jeu n'est plus tout à fait « neuf ». À titre
indicatif, la même configuration fait moins bien sur dev (refus à tort 7 % ✗ et conflits 70 % ✗, 53 questions) :
l'écart entre dev et test est dans la marge de petits effectifs.

### Erreurs commentées : Sonnet 5.5 sur test (version 2)

| id | Mesure ratée | Ce qui s'est passé |
|---|---|---|
| s34 | réponse correcte, article | Complément employeur aux indemnités journalières : conditions, taux et carence justes, mais l'allongement par ancienneté (D1226-2) manque. **Cause : recherche**, D1226-2 n'est toujours pas dans les 12 passages. Même erreur qu'en v1. |
| c12 | citation infidèle (1 sur 4), article | Garde du dimanche : conclusion juste (volontariat de l'accord d'entreprise, qui prime via L2253-3), mais L3132-25-4 est appliqué aux gardes alors qu'il ne vise que certaines dérogations au repos dominical. L3121-11 manque dans les passages, sans effet sur la conclusion. Même erreur qu'en v1. |
| c01 | article (2 manquants) | Salaire sous la grille : conclusion juste (la grille 2026 de la branche prime, L2253-1). Le texte d'extension de la grille et l'article 7 de l'accord (prime de stérilisation) ne sont pas dans les passages ; la réponse n'analyse pas la prime, ce que le juge juge sans effet sur la conclusion. |
| c14 | article (1 manquant) | Heures supplémentaires : bonne application de l'accord d'entreprise (+15 % puis +50 %) via L2253-3 et L3121-33. L'article 6.1#1 de la convention (maximum de 46 heures) manque ; la réponse ne le mentionne pas. |

Corrigées par rapport à la v1 : **s07** (L3141-5-1 retrouvé grâce aux 12 passages, réponse juste), **p01**
(« Chui souvent à la bourre… » : sa meilleure note du reclasseur passe de 0,552 à 0,568, au-dessus du seuil, et la
réponse est juste ; nous n'avons pas isolé ce qui fait bouger cette note), **s19** (plus de citation infidèle) et
c14 (L3121-33 désormais dans les passages).

### Les 28 « affirmations sans source » de Sonnet sur test (version 2)

Elles viennent de 13 réponses. Relues dans la liste, elles sont des mêmes sortes qu'en v1 :
- **conclusions appliquées au cas** après une règle citée (« Elle doit prévenir l'employeur 48 heures à l'avance. »,
  « Il faut lui accorder 4 jours ouvrables. », « Elle peut reprendre au plus tôt à 8 h le lendemain. ») ;
- **réserves** (« Les passages fournis ne disent rien d'un éventuel assouplissement du délai… », « Je ne peux
  pas trancher ici l'articulation avec la convention collective… ») ;
- **calculs** sur le cas posé (« Pour 45 heures, l'assistante a 10 heures supplémentaires… ») ;
- **un artefact du découpage en phrases** : 5 des 28 viennent de s40, où « L. 2232-23 » est coupé après « L. » et
  produit des morceaux comme « L'article L. » ou « 2232-23). ».

Une phrase du lot donne une information de fait absente des textes (s13 : « Votre cabinet étant ouvert du lundi au
samedi… ») ; le juge la note sans effet sur la conclusion. L'objectif « 0 » reste manqué au sens du détecteur.

## Version 1 (26/11/2026)

Les sections suivantes sont celles de la version 1, gardées telles quelles.

## En bref

- **Modèle retenu : Claude Sonnet 5.5, effort `low`** (`config.MODELE_RETENU`, `config.EFFORT_RETENU`), avec le
  seuil de refus du reclasseur calibré sur dev (`SEUILS = {"reclasseur": 0.5636}`).
- Aucune configuration ne tient **les 9 objectifs**. Sonnet 5.5 en tient **7 sur 9** sur le jeu test, autant
  qu'aucune autre et pour moins de la moitié du prix d'Opus. Les deux objectifs manqués ne dépendent pas
  du modèle de réponse :
  - **bon article retrouvé** : 76 % (objectif 90 %). C'est la recherche, identique pour les trois modèles ;
  - **affirmations sans source** : 27 (objectif 0). C'est le détecteur de `controle.py`, qui signale toute
    phrase avec un chiffre ou un mot factuel sans citation. Ce sont surtout des phrases de conclusion
    (« Elle doit donc prévenir 48 heures à l'avance ») et des réserves (« les passages ne permettent pas de… »),
    pas des règles inventées (voir plus bas).
- Opus 5.5 `low` donne des réponses aussi justes que Sonnet sur test, mais coûte **0,039 $ par question**
  (objectif 0,03 $). Haiku 5.5 est quasi gratuit mais refuse ou ne tranche pas trop souvent.
- **Accord Michael / juge : 10 sur 10** (relecture du 29/11/2026, `evals/relecture_michael.md`, 10 réponses de Sonnet dont 1 jugée fausse).

## Comment on a mesuré

- 80 questions validées par Michael (`evals/questions.yaml`, non modifié) : 53 en **dev**, 27 en **test**.
  Les chiffres officiels sont ceux du **test**, qui n'a servi qu'à cette mesure finale ; dev et total sont
  donnés à titre indicatif.
- Recherche : la configuration retenue à la tâche 8 (`hybride_reclasse`, union 100 + 10, socle « mixte »).
- Juge : Claude Opus 5.5, effort `low`, sortie structurée (`evals/juge.py`). Il reçoit la question, la
  référence validée, les articles attendus, la réponse et, pour chaque citation, le texte cité et la phrase de
  la réponse qui s'appuie dessus. Sa consigne rappelle la hiérarchie des normes (L2253-1 à L2253-3, L1321-3,
  planchers d'ordre public) et interdit de la réduire à « le plus favorable l'emporte ».
- Rattachement des phrases aux citations : le correctif f0918b2 (une citation répétée plus loin garde aussi les
  phrases suivantes qui s'appuient sur elle) est venu **après** la mesure. « Citations fidèles » a donc été jugé
  avec l'ancien rattachement, où seul le premier bloc d'une citation répétée lui servait d'appui.
- Règles de calcul (`evals/metriques.py`, `calculer_metriques`) :
  - **réponse correcte** : sur les 21 questions test qui ne doivent pas être refusées. Un refus ou un « je ne
    peux pas trancher » est faux, sauf sur une référence marquée incertaine (c03), où il est juste ;
  - **refus corrects** : sur les 6 questions test à refuser (5 hors corpus + p04) ; compte un refus du
    pipeline ou une réponse que le juge dit « ne répond pas » ;
  - **refus à tort** : sur les 21 questions couvertes ; une réponse qui répond à la partie couverte et refuse
    seulement une sous-partie hors corpus (p08) n'est pas un refus à tort ;
  - **citations fidèles** : sur toutes les citations des réponses non refusées ;
  - **coût et temps** : moyennes sur les questions qui ont appelé Claude (hors refus avant appel). Le coût est
    celui de l'assistant seul, sans le juge.
- **Seuil de refus avant appel** calibré sur dev seulement (`calibrer_seuil`) avec Opus `low` : 0,5636 sur la
  note du reclasseur (milieu entre 0,5475, h15, et 0,5797, p03). Sur dev il fait passer les refus corrects de
  11/12 à 12/12 sans aucun refus à tort ; la question couverte la plus basse de dev est à 0,61 (c13). Le même
  seuil sert aux trois configurations.
- Effort : `low` pour les trois (Haiku aussi, pour comparer à réglage égal ; son effort par défaut est
  `medium`). Opus `medium` n'a pas été lancé : Opus `low` tient l'objectif de fidélité (97 % sur test).

## Résultats officiels : jeu test (27 questions)

✗ = objectif non tenu.

| Mesure | Objectif | opus_low | sonnet_low | haiku |
|---|---|---|---|---|
| Bon article retrouvé | ≥ 90 % | 76 % ✗ | 76 % ✗ | 76 % ✗ |
| Réponse correcte | ≥ 85 % | 86 % | 86 % | 57 % ✗ |
| Citations fidèles | ≥ 95 % | 97 % | 97 % | 94,9 % ✗ |
| Affirmations sans source | 0 | 23 ✗ | 27 ✗ | 34 ✗ |
| Refus corrects | ≥ 90 % | 100 % | 100 % | 100 % |
| Refus à tort | ≤ 5 % | 5 % | 5 % | 33 % ✗ |
| Conflits bien tranchés | ≥ 80 % | 100 % | 100 % | 60 % ✗ |
| Coût moyen par question | ≤ 0,03 $ | 0,0394 $ ✗ | 0,0176 $ | 0,0014 $ |
| Temps moyen | ≤ 10 s | 6,3 s | 3,3 s | 7,0 s |

Effectifs sur test : 21 questions comptées pour l'article et la réponse, 6 à refuser, 5 conflits, 21 appels à
Claude (les 6 autres sont refusées avant l'appel par le seuil). Citations jugées : 65 (Opus), 65 (Sonnet), 39
(Haiku). Petits effectifs : une question vaut 4,8 points sur la réponse correcte et sur les refus à tort.
« Refus à tort 5 % » = 1 question sur 21 (4,8 %), sous la limite.

## À titre indicatif : dev (53 questions) et total (80)

Dev (le seuil y a été calibré, et la recherche réglée à la tâche 8) :

| Mesure | Objectif | opus_low | sonnet_low | haiku |
|---|---|---|---|---|
| Bon article retrouvé | ≥ 90 % | 80 % ✗ | 80 % ✗ | 80 % ✗ |
| Réponse correcte | ≥ 85 % | 95 % | 90 % | 73 % ✗ |
| Citations fidèles | ≥ 95 % | 96 % | 96 % | 95 % |
| Affirmations sans source | 0 | 48 ✗ | 54 ✗ | 54 ✗ |
| Refus corrects | ≥ 90 % | 100 % | 100 % | 100 % |
| Refus à tort | ≤ 5 % | 2 % | 2 % | 22 % ✗ |
| Conflits bien tranchés | ≥ 80 % | 90 % | 80 % | 50 % ✗ |
| Coût moyen par question | ≤ 0,03 $ | 0,0390 $ ✗ | 0,0178 $ | 0,0014 $ |
| Temps moyen | ≤ 10 s | 5,9 s | 3,8 s | 7,0 s |

Total des 80 questions :

| Mesure | Objectif | opus_low | sonnet_low | haiku |
|---|---|---|---|---|
| Bon article retrouvé | ≥ 90 % | 79 % ✗ | 79 % ✗ | 79 % ✗ |
| Réponse correcte | ≥ 85 % | 92 % | 89 % | 68 % ✗ |
| Citations fidèles | ≥ 95 % | 96 % | 96 % | 95 % |
| Affirmations sans source | 0 | 71 ✗ | 81 ✗ | 88 ✗ |
| Refus corrects | ≥ 90 % | 100 % | 100 % | 100 % |
| Refus à tort | ≤ 5 % | 3 % | 3 % | 26 % ✗ |
| Conflits bien tranchés | ≥ 80 % | 93 % | 87 % | 53 % ✗ |
| Coût moyen par question | ≤ 0,03 $ | 0,0391 $ ✗ | 0,0177 $ | 0,0014 $ |
| Temps moyen | ≤ 10 s | 6,0 s | 3,6 s | 7,0 s |

## Choix du modèle

Règle : le moins cher qui tient tous les objectifs, sinon celui qui en tient le plus.

| Configuration | Objectifs tenus sur test | Manqués | Coût moyen |
|---|---|---|---|
| Opus 5.5 `low` | 6 / 9 | article retrouvé, sans source, coût | 0,0394 $ |
| **Sonnet 5.5 `low`** | **7 / 9** | article retrouvé, sans source | **0,0176 $** |
| Haiku 5.5 `low` | 3 / 9 | article, réponse correcte, fidélité, sans source, refus à tort, conflits | 0,0014 $ |

Sonnet 5.5 tient le plus d'objectifs et c'est le moins cher de ceux qui les tiennent. Sur test, Opus et Sonnet
ratent exactement les mêmes questions (s07, s34, p01). Sur dev, Opus fait un peu mieux (95 % contre 90 % de
réponses correctes, 9 conflits sur 10 contre 8) : l'écart est de 2 questions sur 41, à surveiller. La marge de
Sonnet sur « réponse correcte » est mince (18/21 = 85,7 % pour un objectif de 85 %) et repose sur un juge pas
encore validé par Michael.

## Coût et temps

| | Opus `low` | Sonnet `low` | Haiku `low` |
|---|---|---|---|
| Coût moyen par question (assistant, test) | 0,0394 $ | 0,0176 $ | 0,0014 $ |
| Temps moyen par question (test) | 6,3 s | 3,3 s | 7,0 s |
| Coût moyen du juge par question jugée | ≈ 0,022 $ | ≈ 0,022 $ | ≈ 0,022 $ |

Le temps inclut la recherche, mais les appels Voyage (vecteurs des questions, notes du reclasseur) étaient en
cache pour la plupart des questions : en production, compter environ une seconde de plus. Haiku est plus lent
que Sonnet ici car il réfléchit avant de répondre (réflexion adaptative active par défaut) et atteint parfois
la limite de 2 000 jetons (7 « réponses incomplètes » sur 80).

**Dépense totale de la tâche : 8,03 $** sur le budget de 20 $ (`evals/resultats/budget.json`) : assistant Opus
3,02 $ (dont 0,30 $ de 5 réponses refaites après une correction des « appuis »), Sonnet 1,13 $, Haiku 0,09 $,
juge 3,79 $. Plus quelques centimes de Voyage pour les 27 questions test (non comptés dans le budget Claude).

## Erreurs commentées : Sonnet 5.5 sur test

Toutes les questions test où Sonnet manque une mesure (sauf les phrases sans source seules, traitées à part).

| id | Mesure ratée | Ce qui s'est passé |
|---|---|---|
| s07 | réponse correcte, article | Arrêt maladie de 3 mois : la réponse applique bien la convention (30 premiers jours comptés comme travail effectif) mais ne donne pas la règle légale au-delà (L3141-5-1 : 2 jours par mois, 24 au plus). **Cause : recherche**, L3141-5-1 n'est pas dans les passages ; l'assistant le dit au lieu d'inventer. Opus fait la même erreur. |
| s34 | réponse correcte, article | Complément employeur aux indemnités journalières : conditions, taux et carence justes, mais l'allongement par ancienneté (D1226-2) manque. **Cause : recherche**, D1226-2 absent des passages. Même erreur chez Opus. |
| p01 | refus à tort | « Chui souvent à la bourre, le doc peut me coller une amende ? » : vocabulaire familier, meilleure note du reclasseur 0,552, juste sous le seuil 0,5636. **Cause : seuil**, refus avant tout appel. C'est le prix du seuil : sur les 80 questions, il refuse d'emblée 15 des 18 questions à refuser (les 3 autres, h04, h05 et p03, sont refusées par Claude avec [REFUS]) et cette seule question couverte. |
| s19 | citation infidèle (1 sur 4) | La conclusion (reprise à 8 h, repos de 12 h de la convention) est juste, mais la réponse justifie par L1321-3 (règlement intérieur contraire à un texte supérieur), ce que ce texte ne dit pas ici : rien n'est contraire, la convention améliore simplement le minimum légal. |
| c12 | citation infidèle (1 sur 4), article | Garde du dimanche : bonne conclusion (volontariat, l'accord d'entreprise prime via L2253-3), mais L3132-25-4 est présenté comme une règle générale alors qu'il ne vise que certaines dérogations au repos dominical. L3121-11 manque dans les passages, sans effet sur la conclusion. |
| c01 | article (2 manquants) | Salaire sous la grille : conclusion juste (la branche prime pour les salaires minima, L2253-1). La grille 2026 et l'article 7 de l'accord ne sont pas dans les passages ; la réponse s'appuie sur un autre passage de la convention qui donne le même minimum. |
| c14 | article (2 manquants) | Majoration d'heures supplémentaires : bonne application de l'accord d'entreprise (+15 % puis +50 %) via L2253-3, avec une réserve prudente. L3121-33 et l'article 6.1#1 de la convention manquent dans les passages. |

Les questions test où un article attendu manque sont 5 sur 21 (s07, s34, c01, c12, c14), toutes listées
ci-dessus ; dans 3 cas sur 5 (c01, c12, c14) la réponse reste juste malgré l'article manquant.

### Les 27 « affirmations sans source » de Sonnet sur test

Elles viennent de 14 réponses. En les relisant une à une, nous n'en avons vu aucune qui ajoute une règle absente
des passages ; elles sont de trois sortes :
- **conclusions tirées d'une phrase citée juste avant** (« Elle doit prévenir l'employeur 48 heures à
  l'avance. », « Votre secrétaire à temps plein a donc droit à 2 heures par jour. ») : la règle est citée, la
  conclusion appliquée au cas ne l'est pas ;
- **réserves** (« Les passages ne disent rien sur le Smic… », « L'article L2232-22-1 ne figure pas dans les
  passages ») : elles contiennent un numéro d'article ou un mot factuel, donc le détecteur les signale ;
- **calculs** sur le cas posé (« Pour 45 heures, il y a donc 10 heures supplémentaires »).

L'objectif « 0 » est donc manqué au sens du détecteur, pas au sens « règle inventée ». Pistes (non faites ici) :
demander dans la consigne de citer aussi la phrase de conclusion, ou ne compter que les phrases sans source qui
contiennent un chiffre absent des passages cités.

## Erreurs commentées : Opus 5.5 et Haiku 5.5 sur test (résumé)

- **Opus `low`** : mêmes réponses fausses que Sonnet (s07, s34, p01, mêmes causes). Deux citations infidèles :
  s13 (36 heures de repos hebdomadaire rattachées à L3132-2, alors que ce chiffre vient de la convention) et s31
  (délai de rétractation de 15 jours rattaché à L1237-14 au lieu de L1237-13). Coût 0,039 $ par question, au-dessus
  de l'objectif, comme la mesure de départ (0,041 $) le laissait prévoir.
- **Haiku `low`** : 9 réponses fausses sur 21. Trois « réponses incomplètes » (limite de 2 000 jetons atteinte :
  s22, c09, c14), une sans citation (s28), deux où il refuse de conclure alors que la réponse est nette (s04, s10),
  une avec des chiffres inventés (s16 : 1 594 heures par an attribuées à la convention), plus s34 et p01.

## Relecture humaine (étape 7)

**Accord Michael / juge : 10 sur 10** (relecture du 29/11/2026). Michael a relu `evals/relecture_michael.md` : 10 réponses de
Sonnet tirées au hasard (`random.Random(20261126)`) parmi les 61 réponses jugées (les refus du pipeline, sans
texte à juger, sont exclus). Il est d'accord avec les 10 verdicts du juge : 9 réponses justes, et 1 fausse (s21, temps
partiel : l'article de la convention sur la durée minimale n'a pas été retrouvé). Échantillon petit : l'accord mesuré
ne garantit pas l'absence d'erreur du juge sur les autres réponses.

## Fichiers

- `evals/resultats/complet_{opus_low,sonnet_low,haiku}_tous_2026-11-26.json` : les 80 réponses, jugements et
  notes du reclasseur de chaque configuration (seuil appliqué) ;
- `evals/resultats/complet_opus_low_dev_2026-11-26.json` : le passage dev sans seuil qui a servi au calibrage ;
- `evals/resultats/budget.json` : la dépense cumulée ;
- pour refaire : `uv run python evals/run_complet.py passer --config sonnet_low --jeu tous --seuil 0.5636`, puis
  `rapport` et `relecture` (les caches de `evals/.cache/` évitent de repayer).
