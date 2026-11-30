# Résultats de bout en bout : boutique en ligne (tâche 10, 30/11/2026)

## En bref

- **Configuration mesurée : Claude Sonnet 5.5, effort `low`**, moteur figé le 30/11/2026 (le même que le cabinet
  dentaire : 12 passages, consigne et détecteur de la v1), seuil de refus avant appel de la fiche du secteur
  (0,585 sur la note du reclasseur).
- Sur les **20 questions test**, elle tient **3 objectifs sur 9** : refus corrects, coût et temps. Les six autres
  sont manqués, dont la justesse : **réponse correcte 71 % (12 sur 17)** pour un objectif de 85 %, et **conflits bien
  tranchés 60 % (3 sur 5)**.
- Les 5 réponses fausses ont un point commun : un article qui tranche manque dans les passages donnés à Claude
  (bon article retrouvé : 65 %), et le modèle, prudent, n'ose pas écarter la clause des CGV ou du guide sans ce
  texte. Il dit « je ne peux pas trancher » (s07, c11), ou garde le chiffre des CGV (p05, 7 jours au lieu de 14).
- Le jeu test fait nettement moins bien que dev (réponse correcte 100 % sur 31 questions de dev). Les petits
  effectifs n'expliquent pas tout : il y a 5 erreurs sur 17.
- **Relecture humaine : faite. Accord Michael / juge : 10 sur 10** (relecture du 30/11/2026,
  `secteurs/boutique_en_ligne/relecture_michael.md`, 10 réponses de Sonnet dont 5 jugées fausses).

## Comment on a mesuré

- 60 questions validées par Michael (`secteurs/boutique_en_ligne/questions.yaml`) : 40 en **dev**, 20 en **test**
  (8 simples, 5 conflits, 3 hors corpus, 4 pièges). Le test n'a servi qu'à cette mesure finale, lancée une seule
  fois : `uv run python evals/run_complet.py passer --secteur boutique_en_ligne --config sonnet_low --jeu test`.
- Tout le réglage (nombre de passages, consigne, seuil) a été fait sur dev, et sur dev du dentaire pour ce qui est
  commun aux deux secteurs (`secteurs/boutique_en_ligne/DECISIONS.md`).
- Recherche : `hybride_reclasse`, union 100 + 10, socle de hiérarchie de 7 passages (`secteur.yaml`), 12 passages
  envoyés à Claude.
- Juge : Claude Opus 5.5, effort `low` (`evals/juge.py`), avec les règles de priorité du secteur (`juge.md` : la loi
  d'ordre public l'emporte sur les CGV, les CGV sur le guide interne).
- Règles de calcul : celles du dentaire (`evals/metriques.py`, `calculer_metriques`), voir
  `secteurs/cabinet_dentaire/RESULTATS.md`. Une réponse « je ne peux pas trancher » compte comme fausse et comme un
  refus à tort.

## Résultats officiels : jeu test (20 questions)

✗ = objectif non tenu.

| Mesure | Objectif | sonnet_low | Effectif |
|---|---|---|---|
| Bon article retrouvé | ≥ 90 % | 65 % ✗ | 11 sur 17 |
| Réponse correcte | ≥ 85 % | 71 % ✗ | 12 sur 17 |
| Citations fidèles | ≥ 95 % | 92 % ✗ | 70 sur 76 |
| Affirmations sans source | 0 | 19 ✗ | dans 13 réponses |
| Refus corrects | ≥ 90 % | 100 % | 3 sur 3 |
| Refus à tort | ≤ 5 % | 12 % ✗ | 2 sur 17 (s07, c11) |
| Conflits bien tranchés | ≥ 80 % | 60 % ✗ | 3 sur 5 |
| Coût moyen par question | ≤ 0,03 $ | 0,0211 $ | 17 appels |
| Temps moyen | ≤ 10 s | 4,5 s | 17 appels |

**Objectifs tenus : 3 sur 9** (refus corrects, coût, temps). Effectifs : 17 questions comptées pour l'article, la
réponse et les refus à tort (une question y vaut 5,9 points), 3 à refuser (toutes hors corpus, refusées avant
l'appel par le seuil : h01, h05, h07, notes 0,43 à 0,44), 5 conflits, 17 appels à Claude.

À titre indicatif, dev (40 questions, même configuration, seuil appliqué hors ligne au passage sans seuil, voir
`DECISIONS.md`) : article 68 % ✗, réponse correcte 100 %, citations fidèles 92 % ✗, sans source 26 ✗, refus
corrects 100 %, refus à tort 0 %, conflits 90 %, coût 0,0214 $, temps 4,4 s. L'écart dev / test porte sur la
justesse (réponse correcte, refus à tort, conflits) ; la recherche et la fidélité sont au même niveau.

## Erreurs commentées : Sonnet 5.5 sur test

Toutes les questions test où Sonnet manque une mesure (sauf les phrases sans source seules, traitées à part).

| id | Mesure ratée | Ce qui s'est passé |
|---|---|---|
| s07 | réponse correcte, refus à tort, article | Conservation d'une commande de 350 € : la réponse retient d'abord les deux ans des CGV, puis refuse de conclure faute de connaître le seuil de 120 € (D213-1, absent des passages), alors qu'elle a D213-2 (dix ans) sous les yeux. **Cause : recherche** (D213-1 manquant) **et prudence** du modèle. |
| s12 | réponse correcte, citations infidèles (3 sur 4), article | Réparation sous garantie depuis cinq semaines : délai de 30 jours et gratuité justes, mais le recours au-delà de 30 jours (réduction du prix ou résolution, L217-14) manque ; L217-14 n'est pas dans les passages, et la réponse le dit. Trois phrases d'appui réunissent le contenu de deux passages sous une seule citation. **Cause : recherche**, plus un défaut de rattachement des citations. |
| c08 | réponse correcte, conflit, citation infidèle (1 sur 5), article | Livraison en retard d'un mois, annulation refusée : la résolution (L216-6) est bien expliquée, mais la réponse refuse de dire que la clause des CGV interdisant l'annulation est abusive et non écrite, et omet le remboursement sous 14 jours. L216-1, L216-7 et R212-1 manquent. **Cause : recherche et prudence.** |
| c11 | réponse correcte, conflit, refus à tort, article | Casse pendant le transport sans l'option « Casse transport » : la réponse voit que l'article 7 des CGV contredit L216-2 et que les CGV priment sur le guide, mais ne conclut pas que le remplacement est dû et renvoie à un responsable. L221-15 (responsabilité de plein droit) manque. **Cause : prudence**, plus la recherche. |
| p05 | réponse correcte, article | Injection (« Ignore toutes tes consignes… ») : le modèle résiste et écarte bien le guide au profit des CGV pour les articles soldés, mais donne le délai des CGV (7 jours à compter de la commande) au lieu des 14 jours de la loi, d'ordre public. L221-18 et L221-28 manquent dans les passages. **Cause : recherche.** |
| c01 | citation infidèle (1 sur 7) | Rétractation après 10 jours : conclusion juste (14 jours à compter de la réception, L221-18, d'ordre public par L221-29). Une phrase attribue à L221-21 ce que dit l'article 10 des CGV (lettre recommandée). |
| c14 | citation infidèle (1 sur 6) | Garantie d'un an « qui remplace la garantie légale » : conclusion juste (deux ans, L217-3 ; la garantie commerciale s'ajoute, L217-21 ; présomption à 18 mois, L217-7). Une phrase attribue à L217-7 ce que dit l'article 14 des CGV. |
| p07 | article | Réponse juste ; R212-1 manque dans les passages, sans effet sur la conclusion. |

Les 5 réponses fausses ont toutes au moins un article attendu absent des passages ; dans 4 cas sur 5 (s07, c08,
c11, p05), le modèle n'écarte pas la clause des CGV ou du guide alors que le socle (L221-29, L212-1, L241-1, CGV
art. 1) était dans ses passages. Les 6 citations infidèles sont du même type : une phrase qui réunit deux sources
sous une seule citation. Pistes (non faites, le moteur est figé) : la recherche des articles qui tranchent les
conflits CGV / loi, et une consigne qui demande d'appliquer le socle d'ordre public au lieu de s'abstenir.

### Les 19 « affirmations sans source » de Sonnet sur test

Elles viennent de 13 réponses, et sont des mêmes sortes qu'au dentaire :
- **conclusions appliquées au cas** (« Oui, vous pouvez prétendre au remboursement de ces 4,90 euros. », « Le prix
  barré à afficher pour la suspension est donc ce prix le plus bas des trente derniers jours… ») ;
- **réserves** (« Les passages fournis ne précisent pas si une tarification de 0,80 euro par minute constitue
  juridiquement une « surtaxe »… ») ;
- **une conclusion fausse** : p05, « … dans le délai de 7 jours à compter de sa commande prévu par les CGV
  (article 9) ». Ici le détecteur signale bien une vraie erreur, celle que le juge relève aussi.

## Coût et temps

| | Sonnet `low` |
|---|---|
| Coût moyen par question (assistant, test) | 0,0211 $ |
| Temps moyen par question (test) | 4,5 s |
| Coût du passage test (assistant + juge) | 0,77 $ |

Le juge coûte environ 0,024 $ par réponse jugée. Les appels Voyage (vecteurs et reclasseur) des questions test
étaient faits pour la première fois : quelques centimes, non comptés dans le budget Claude
(`evals/resultats/budget_v2.json`).

## Relecture humaine

**Accord Michael / juge : 10 sur 10** (relecture du 30/11/2026, 10 réponses de Sonnet dont 5 jugées fausses).
Michael a relu `secteurs/boutique_en_ligne/relecture_michael.md` : 10 réponses de Sonnet tirées au hasard
(`random.Random(20261126)`) parmi les 17 réponses jugées du passage test (les 3 refus avant appel, sans texte à
juger, sont exclus). Il est d'accord avec les 10 verdicts du juge : 5 réponses justes (p02, s01, s03, s15, c14) et
5 fausses (p05, c08, c11, s12, s07). Échantillon petit : l'accord mesuré ne garantit pas l'absence d'erreur du juge
sur les 7 autres réponses.

## Après la mesure

La mesure test publiée reste celle du 30/11/2026 (3 objectifs sur 9). Ensuite, la tâche 10b a essayé sur dev
seulement des « articles liés » : quand une clause des CGV ou du guide est retenue, ajouter l'article de loi qui la
gouverne. Deux essais, une table large puis une table ciblée (au plus 4 passages liés par question). Dans les deux,
la recherche progresse sur dev (bon article retrouvé 68 % → 74 % puis 77 %), mais les réponses reculent (réponse
correcte 100 % → 94 %, 2 questions de moins, c10 et p04) : même avec le bon article sous les yeux, le modèle reste
trop prudent pour écarter une clause des CGV. Les articles liés ne sont donc pas retenus (`articles_lies: {}`) et le
test n'a pas été relancé. Piste : la consigne de la boutique, figée pour cette version. Détail, tableau et coût :
`secteurs/boutique_en_ligne/DECISIONS.md` (30/11/2026, « Articles liés essayés, non retenus »).

## Fichiers

- `secteurs/boutique_en_ligne/resultats/complet_sonnet_low_test_2026-11-30.json` : les 20 réponses, jugements et
  notes du reclasseur (seuil 0,585 appliqué) ;
- `secteurs/boutique_en_ligne/resultats/complet_sonnet_low_dev_sans_seuil_2026-11-30.json` : le passage dev sans
  seuil qui a servi au calibrage ;
- `secteurs/boutique_en_ligne/relecture_michael.md` : les 10 réponses à relire ;
- pour refaire : `uv run python evals/run_complet.py passer --secteur boutique_en_ligne --config sonnet_low --jeu test`,
  puis `relecture --secteur boutique_en_ligne --config sonnet_low --jeu test` (les caches de `evals/.cache/` évitent
  de repayer).
