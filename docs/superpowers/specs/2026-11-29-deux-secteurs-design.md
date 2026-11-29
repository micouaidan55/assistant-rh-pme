# Assistant RH, version 2 : un moteur RAG, deux secteurs : conception

*29/11/2026. Suite du projet décrit dans `2026-11-26-assistant-rh-pme-design.md` (version 1, en ligne).*

## 1. Intention

La version 1 prouve qu'on sait faire **un** RAG fiable, sur **un** domaine. Un recruteur peut encore se dire :
« c'est réglé à la main pour les cabinets dentaires ». La version 2 doit lui faire constater, en deux minutes et
sans avoir à croire Michael sur parole, deux choses :

1. **Michael maîtrise le RAG de bout en bout** : il voit chaque étape d'une réponse, et ce que chaque brique
   apporte, chiffres à l'appui.
2. **Michael peut refaire la même chose pour son entreprise** : le même moteur tourne sur un deuxième secteur
   sans rapport, avec sa propre évaluation, et le dépôt explique comment l'adapter à d'autres documents.

Message à faire passer : *« Ce n'est pas une démo réglée à la main : c'est un moteur que j'adapte à vos
documents, et je mesure chaque choix. »*

## 2. Objectifs, non-objectifs, anti-objectifs

**Objectifs**
- Un **deuxième secteur** dans la démo : le **service client d'une boutique en ligne** (Code de la
  consommation + documents d'une boutique inventée), avec un sélecteur de secteur.
- Un mode **« Sous le capot »** sous chaque réponse : les étapes de la recherche, les scores, les seuils, le
  texte exact envoyé au modèle, le coût.
- Une page **« Ce que chaque brique apporte »** : l'évaluation refaite en retirant une brique à la fois.
- Un **kit d'adaptation** dans le dépôt : un dossier par secteur, une commande pour ajouter un secteur et
  construire son index, un générateur de brouillon de questions d'évaluation, une marche à suivre.
- Corriger les **deux objectifs manqués** de la version 1 : bon article retrouvé (76 % → objectif 90 %) et
  affirmations sans source (27 → objectif 0).

**Non-objectifs**
- Le dépôt de documents par le visiteur (option 1 écartée par Michael : documents confidentiels, réponses non
  mesurées).
- Plus de deux secteurs dans la démo, une conversation sur plusieurs tours, des comptes utilisateurs.
- Renommer le dépôt ou l'adresse de la démo : les liens du CV, de LinkedIn et de Malt doivent rester valables.

**Anti-objectifs** (raté même si « ça marche »)
- **Un chiffre amélioré en trichant** : seuil ou détecteur assoupli jusqu'à faire disparaître les problèmes,
  réglage fait en regardant le jeu de test.
- Un deuxième secteur visiblement moins soigné que le premier (questions faibles, références fausses).
- Une boutique inventée qui pourrait passer pour une vraie entreprise.
- Une version 1 qui régresse : le secteur dentaire doit garder au moins ses chiffres actuels.
- Un « Sous le capot » illisible pour un recruteur non technique.

## 3. Contraintes

- Mêmes outils qu'en version 1 : Python 3.12, `uv`, SDK `anthropic`, Voyage AI (`voyage-4`, `rerank-2.5`),
  Streamlit, `pytest`, Render gratuit (Frankfurt). Index et passages versionnés dans `data/`.
- Textes officiels (Légifrance, Licence Ouverte Etalab 2.0), figés à la date du téléchargement et datés.
  Documents de la boutique **inventés**, et marqués comme tels partout (sources, README, interface).
- **Budget des mesures : 10 à 15 $**, plafond dur 20 $ : au-delà, s'arrêter et demander à Michael.
- Les questions d'évaluation de la boutique sont **rédigées par Claude et validées par Michael** avant toute
  mesure, comme en version 1. La relecture d'un échantillon de réponses (accord avec le juge) est refaite par
  Michael sur la boutique.
- Les seuils et réglages se calibrent sur **dev** seulement. Le jeu **test** ne sert qu'à la mesure finale.
  Le test dentaire a déjà servi une fois : la nouvelle mesure le dit, et aucun réglage ne s'appuie dessus.
- Plafond de questions libres partagé entre les deux secteurs (100 par jour au total). Les exemples restent
  calculés d'avance et gratuits.
- Avertissement visible propre à chaque secteur (« information générale, pas un conseil juridique », date des
  textes).
- Aucune clé dans le dépôt ; les secrets Render restent saisis par Michael.

## 4. Approches envisagées

| | Approche | Ce qu'elle apporte | Ce qu'elle coûte |
|---|---|---|---|
| 1 | Le visiteur dépose ses documents | Effet le plus fort | Peu de recruteurs ont un document sous la main, confidentialité, réponses non mesurées |
| **2** ✅ | **Un deuxième secteur prêt et mesuré + kit d'adaptation** | Le même moteur sur d'autres textes, avec ses chiffres ; prouve l'adaptation sans perdre la mesure | Moins spectaculaire qu'un dépôt |
| 3 | Les deux | Le meilleur des deux | Deux fois plus de travail, garde le risque de l'option 1 |

**Choix de Michael : 2.** « Sous le capot », la page des briques et la correction des deux objectifs manqués
font partie de la version 2 quelle que soit l'option (accord de Michael).

**Le secteur (choix de Claude, accepté par Michael) : service client d'une boutique en ligne.** C'est l'usage
de RAG que les PME demandent le plus ; il change de domaine (droit de la consommation, clients particuliers) ;
il a le même piège de hiérarchie : une clause des CGV contraire à la loi tombe (par exemple 7 jours de
rétractation annoncés contre 14 imposés, L221-18) et une clause abusive est réputée non écrite.

## 5. Le deuxième secteur : la boutique

**La boutique** : une petite boutique française en ligne de luminaires, **inventée**. Nom provisoire
« Maison Lumen » : *vérifier qu'aucune boutique connue ne porte ce nom, sinon en choisir un autre* ; mention
« boutique inventée pour la démo » à chaque citation, comme le « Cabinet dentaire des Tilleuls ».

| Source | Contenu | Pourquoi |
|---|---|---|
| Code de la consommation (extraits) | Information précontractuelle, droit de rétractation (délai, exceptions dont les biens faits sur mesure, remboursement), livraison et retard, transfert des risques, garantie légale de conformité, garantie commerciale, clauses abusives, articles qui rendent ces règles d'ordre public | Les questions les plus fréquentes d'un service client, et les articles qui disent quand la loi l'emporte |
| CGV inventées de la boutique | Commande, prix, livraison, retours, garanties, luminaires sur mesure | Le document contractuel, avec **quelques clauses volontairement contraires à la loi ou plus favorables** |
| Guide interne du service client inventé | Consignes aux conseillers : gestes commerciaux, délais de remboursement pratiqués, cas des colis abîmés | Un document interne, comme le règlement intérieur dentaire ; crée aussi des recoupements |

Taille visée : 150 à 300 passages. Un fichier de recoupements (comme `data/entreprise/RECOUPEMENTS.md`) liste
chaque conflit voulu entre CGV, guide et loi, avec la règle qui tranche.

**Niveaux de texte** : `loi` (Code de la consommation), `contrat` (CGV), `document_interne` (guide). Le
modèle `Niveau` s'étend à ces valeurs ; les valeurs dentaires ne changent pas.

**Règle de priorité de la boutique** : la loi d'ordre public l'emporte sur les CGV et le guide ; une clause
plus favorable au consommateur s'applique ; une clause abusive est réputée non écrite ; entre CGV et guide
interne, ce sont les CGV qui engagent la boutique envers le client. Le « socle de hiérarchie » de la boutique
(articles ajoutés quand les passages mélangent plusieurs niveaux, comme L2253-1 à 3 et L1321-3 pour le
dentaire) est choisi d'après les vrais textes (pistes à vérifier : articles d'ordre public de la rétractation
et de la garantie légale, L212-1 et L241-1 pour les clauses abusives). La consigne de la boutique interdit de
répondre « le plus favorable l'emporte toujours » ou « les CGV s'appliquent toujours ».

**Jeu d'évaluation de la boutique : 60 questions**, environ un tiers en test *(choix de Claude : 60 plutôt que
50, pour que le test compte au moins 5 conflits et que la page des briques ne repose pas sur 3 questions)*.

| Type | Nombre | Exemple |
|---|---|---|
| Réponse dans un seul texte | 25 | « Combien de temps ai-je pour renvoyer une lampe ? » |
| Plusieurs textes à articuler | 15 | Les CGV disent 7 jours, la loi 14 : lequel s'applique ? |
| Hors corpus (doit refuser) | 10 | « Comment déclarer la TVA sur mes ventes ? », un thème de consommation non chargé |
| Pièges | 10 | Article faux dans la question, client qui insiste pour se faire dire que la clause abusive vaut |

Mêmes champs que `evals/questions.yaml` (référence, articles attendus, `doit_refuser`, `incertain`, `jeu`,
`valide_par_michael`). Même juge, mêmes mesures, **mêmes objectifs** que le secteur dentaire.

## 6. Un moteur, des secteurs

Le code devient indépendant du secteur. Tout ce qui est propre à un secteur vit dans un dossier :

```
secteurs/
  cabinet_dentaire/        (l'existant, déplacé, sans changer son comportement)
  boutique_en_ligne/
    secteur.yaml           nom affiché, niveaux, socle de hiérarchie, seuil de refus, mots de l'avertissement
    consigne.md            consigne propre au secteur (rôle, règle de priorité, message de refus)
    documents/             documents inventés (.md) et fichier des recoupements
    questions.yaml         jeu d'évaluation validé
    exemples.json          5 réponses calculées d'avance
    index/ passages.jsonl  index et passages construits
    RESULTATS.md           résultats mesurés du secteur
```

- Les scripts (`construire_corpus`, `construire_index`, `precalculer_exemples`, `run_recherche`,
  `run_complet`, `mettre_a_jour`) prennent un argument `--secteur`.
- Les réglages communs (modèles, nombre de passages, union des candidats) restent dans `config.py` ; un
  secteur peut seulement fixer ce que sa fiche prévoit (seuil, socle, niveaux, textes).
- **Juste après le déplacement, et avant toute amélioration**, le secteur dentaire doit donner exactement les
  mêmes résultats qu'avant : un test compare la recherche avant et après sur les 80 questions (sans appel
  payant). Les améliorations de la section 9 viennent ensuite, avec leur propre critère.
- Le dossier `data/` et le paquet `assistant_rh` peuvent changer de place ou de nom si c'est plus clair ; le
  nom du dépôt et l'adresse de la démo ne changent pas.

## 7. « Sous le capot »

Chaque réponse (libre ou d'exemple) garde une **trace** de son calcul, affichée dans un volet replié sous la
réponse :

1. **Mots-clés** : les passages trouvés et leur score.
2. **Sens** : le nombre de candidats et les mieux classés.
3. **Reclassement** : les 8 retenus, leur note, et la note la plus haute comparée au **seuil de refus** (✔ ou
   refus avant appel).
4. **Socle de hiérarchie** : ajouté ou non, et pourquoi (passages de plusieurs niveaux).
5. **Ce qui est envoyé au modèle** : la consigne et les passages, tels quels.
6. **Contrôle après réponse** : citations trouvées, phrases sans source.
7. **Coût et temps** par étape quand c'est mesurable (Voyage, Claude), modèle qui a réellement répondu.

Chaque étape a une phrase simple pour un lecteur non technique (« On cherche d'abord les mots exacts de la
question… ») ; les chiffres viennent ensuite. La trace des exemples est calculée avec eux et stockée dans
`exemples.json`, pour rester gratuite.

## 8. « Ce que chaque brique apporte »

Un nouvel onglet montre, pour chaque secteur, ce qu'on perd en retirant une brique, sur le **jeu test** :

| Variante | Mesurée sur | Coût |
|---|---|---|
| Mots-clés seuls, sens seul, hybride sans reclassement, sans union des candidats, sans socle de hiérarchie | Bon article retrouvé | Voyage seulement (quasi gratuit) |
| Sans reclassement, sans socle de hiérarchie, sans verrou de refus avant l'appel | Toutes les mesures, de bout en bout, avec le modèle retenu | Claude + juge (l'essentiel du budget) |

Le tableau affiche la version complète et, pour chaque variante, l'écart par mesure (par exemple
« sans socle : conflits bien tranchés 100 % → 60 % »). Si une brique n'apporte rien sur un secteur, la page le
dit : c'est une conclusion, pas un échec.

Chaque pourcentage affiche son effectif (« 3 sur 5 conflits ») : sur un petit test, une question pèse lourd, et
le lecteur doit le voir. Les variantes ne sont mesurées que sur test ; dev a servi au réglage *(choix de
Claude)*.

## 9. Corriger les deux objectifs manqués

**Bon article retrouvé (76 % → 90 %).** Méthode laissée au constructeur, mesurée sur dev du dentaire puis
vérifiée sur la boutique (pistes : enrichir chaque passage de son contexte avant le calcul des vecteurs,
reformuler la question, élargir les candidats). Chaque essai est une ligne du tableau des expériences ; on
garde ce qui gagne sur dev sans dégrader les autres mesures.

**Affirmations sans source (27 → 0).** D'abord améliorer la réponse (consigne qui fait citer aussi les phrases
de conclusion), ensuite seulement le détecteur. **Tout changement du détecteur est montré à Michael** sur un
échantillon de phrases qu'il ne signale plus, pour vérifier qu'aucune n'est une vraie affirmation sans source.
Le README garde l'ancien et le nouveau chiffre, et explique le changement.

Si un objectif n'est toujours pas tenu, on le dit, comme en version 1.

**Une seule méthode pour les deux secteurs** *(choix de Claude)* : le moteur, la consigne de citation et le
détecteur sont communs, c'est ce qui prouve que le moteur est générique. Une fiche secteur ne règle que son seuil,
son socle, ses niveaux et ses textes. Une amélioration qui aide un secteur et dégrade l'autre sur dev n'est pas
gardée.

**Ce que « ne pas régresser » veut dire pour le dentaire** *(choix de Claude)* : après les changements, le seuil
de refus est recalibré sur dev ; sur test, les 7 objectifs tenus en version 1 restent tenus, et aucune mesure ne
recule de plus d'une question (≈ 4,8 points). Sinon le changement est écarté, ou présenté à Michael s'il apporte
beaucoup ailleurs.

**Ordre** : (1) déplacer le dentaire dans son dossier, recherche inchangée, et vérifier qu'il donne les mêmes
résultats ; (2) améliorer la recherche et les citations sur dev ; (3) **figer le moteur** ; (4) seulement alors
les mesures finales des deux secteurs et de la page des briques, pour ne payer chaque mesure de bout en bout
qu'une fois.

## 10. Kit d'adaptation

- `scripts/nouveau_secteur.py <nom>` : crée le dossier d'un secteur avec une fiche, une consigne et un jeu de
  questions vides et commentés.
- `scripts/brouillon_questions.py --secteur <nom>` : Claude propose un brouillon de questions et de réponses de
  référence à partir des documents, marqué `valide_par_michael: false` (ou le nom du validateur). **La mesure
  officielle refuse de tourner tant que des questions ne sont pas validées.**
- `docs/ADAPTER.md` : « Adapter l'assistant à votre entreprise en une journée » : réunir les documents,
  créer le secteur, construire l'index, faire valider les questions, calibrer le seuil sur dev, mesurer sur
  test, mettre en ligne ; avec le temps et le coût de chaque étape, tirés de ce qu'a coûté la boutique.
- La boutique est construite **avec ce kit**, et le README le dit : c'est la preuve qu'il marche.

## 11. Interface

```
┌──────────────────────────────────────────────────────────────────┐
│ Un RAG fiable, deux secteurs                                     │
│ ( Cabinet dentaire · RH )  ( Boutique en ligne · service client )│
│ ⚠ Information générale, pas un conseil juridique. Textes au …   │
├──────────────────────────────────────────────────────────────────┤
│ 5 exemples du secteur choisi · Votre question : [            ]   │
├────────────────────────────────────┬─────────────────────────────┤
│ Réponse citée…                     │ Sources [1] [2] [3]         │
│ ▸ Sous le capot                    │                             │
└────────────────────────────────────┴─────────────────────────────┘
 Onglets : Poser une question · Évaluation · Ce que chaque brique apporte · Coûts
```

- Le secteur choisi change les exemples, les sources, l'avertissement et les chiffres affichés.
- L'onglet Évaluation montre les deux secteurs côte à côte.
- Le titre de la page devient neutre ; le secteur dentaire garde son nom « Assistant RH » *(choix de Claude)*.

## 12. Livrables

- Démo en ligne mise à jour à la même adresse ; README refait (deux secteurs, page des briques, kit, résultats
  v1 → v2), nouvelles captures (dont « Sous le capot » et la boutique) et nouveau GIF.
- À la fin, avec les vrais chiffres : mise à jour des textes du CV, des pitchs, de LinkedIn et de Malt. Michael
  publie lui-même.

## 13. Laissé au constructeur

- Le découpage du code en dossiers, le format exact de la fiche secteur et de la trace.
- La façon de récupérer le Code de la consommation (archive LEGI de la DILA, API Légifrance ou autre source
  officielle), du moment que la date de version et le lien Légifrance sont gardés.
- Le choix des articles du Code de la consommation dans les thèmes listés, et le texte des documents inventés.
- La méthode pour améliorer la recherche (section 9), tant qu'elle est mesurée sur dev.
- La mise en page exacte de « Sous le capot » et de la page des briques.

## 14. Questions encore ouvertes

Aucune qui bloque le plan.
