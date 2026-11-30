# Assistant RH pour PME

> Projet indépendant qui complète mon portfolio, à côté de ma [suite d'agents pour PME](https://github.com/micouaidan55/agent-pme-suite) : ici, un assistant qui répond à partir de documents.

**Un assistant qui répond à partir de vos documents, en citant l'article exact, dit quel texte l'emporte quand la loi et vos documents internes se contredisent, et refuse de répondre plutôt que d'inventer. Le même moteur tourne sur deux secteurs sans rapport (le droit du travail d'un cabinet dentaire, le service client d'une boutique en ligne), et chaque promesse est mesurée, y compris quand elle n'est pas tenue.**

Le gérant d'une petite entreprise se pose chaque semaine des questions dont la réponse est dans trois ou quatre textes qui ne disent pas la même chose : combien de jours pour un Pacs, quand la convention collective dit 6 et l'accord du cabinet 4 ? Une boutique peut-elle imposer un avoir parce que ses CGV le prévoient ? Cet assistant est un **RAG** (génération augmentée par recherche) : il cherche d'abord les passages utiles dans ses documents, puis demande à Claude de répondre **uniquement** à partir de ces passages, en les citant.

**[Essayer la démo](https://assistant-rh-pme.onrender.com)** (5 exemples gratuits et instantanés par secteur, plus des questions libres dans la limite du jour)

![Démo : conflit de textes tranché, volet Sous le capot, page des briques, boutique en ligne, refus, onglet Évaluation](docs/demo.gif)

*En 45 secondes : pour un congé de Pacs, l'assistant applique l'accord du cabinet (4 jours) plutôt que la convention (6 jours), en citant l'article qui le permet. Le volet « Sous le capot » montre les 7 étapes du calcul de cette réponse, et la page « Ce que chaque brique apporte » ce que l'on perd en retirant chaque brique. Puis on passe à la boutique en ligne : la loi (L221-24) écarte la clause des CGV qui impose un avoir. Une question hors sujet est refusée sans appeler Claude. Enfin, l'onglet Évaluation de la boutique montre ses objectifs manqués.*

| Une réponse citée | Un conflit de textes tranché | Sous le capot |
|:---:|:---:|:---:|
| <img src="docs/captures/reponse_citee.jpg" width="290" alt="Réponse sur le préavis de démission, avec la source de la convention dépliée et le passage cité surligné"> | <img src="docs/captures/conflit_tranche.jpg" width="290" alt="Congé de Pacs : l'accord d'entreprise (4 jours) l'emporte sur la convention (6 jours) en vertu de l'article L2253-3"> | <img src="docs/captures/sous_le_capot.jpg" width="290" alt="Volet Sous le capot : mots-clés, sens, reclassement, règles de hiérarchie, ce que Claude a reçu"> |
| **Deuxième secteur : la boutique** | **Un refus hors sujet** | **Ce que chaque brique apporte** |
| <img src="docs/captures/boutique.jpg" width="290" alt="Boutique en ligne : la clause des CGV qui impose un avoir est écartée par l'article L221-24 du Code de la consommation, surligné"> | <img src="docs/captures/refus.jpg" width="290" alt="Question sur les cotisations sociales refusée : aucun texte assez proche, Claude n'est pas appelé"> | <img src="docs/captures/briques.jpg" width="290" alt="Page des briques : bon article retrouvé avec et sans chaque brique de la recherche"> |

## Ce que j'ai fait en tant que product manager

Projet personnel (novembre 2026), développé avec Claude Code : spécification avec 9 objectifs chiffrés et des questions d'évaluation écrites **avant** le code, arbitrages de recherche et de modèle, mesure de chaque choix, puis un deuxième secteur pour prouver que le moteur n'est pas réglé à la main.

- **L'architecture la plus simple qui marche.** Chercher puis répondre est une tâche bien définie : un pipeline piloté par le code (recherche, réponse de Claude, contrôle par le code) est plus fiable, moins cher et mesurable étape par étape qu'un agent qui déciderait seul de ses recherches. Chaque brique a été gardée sur preuve, et la page **« Ce que chaque brique apporte »** le montre : sans reclassement, le cabinet dentaire passe de 20 à 14 bonnes réponses sur 21 ; sans les règles de hiérarchie, de 5 à 2 conflits bien tranchés sur 5.
- **Le piège de la hiérarchie des normes, évité et mesuré.** Depuis 2017, ce n'est plus toujours « le plus favorable au salarié l'emporte » : selon le thème, c'est la branche ou l'accord d'entreprise qui prime (articles L2253-1 à L2253-3), au-dessus des minimums légaux d'ordre public. Quand les passages trouvés mêlent plusieurs niveaux de textes, j'ajoute un **socle de hiérarchie** : les articles qui disent lequel l'emporte. Résultat : **100 % des conflits bien tranchés** sur le jeu test du cabinet dentaire (5 sur 5).
- **Deux verrous de refus.** Avant l'appel : si aucun passage n'est assez proche de la question, Claude n'est même pas appelé. Après l'appel : une réponse sans citation devient un refus. Sur les deux jeux test : **100 % de refus corrects** (6 sur 6 et 3 sur 3).
- **Le modèle choisi par la mesure.** Opus 5.5, Sonnet 5.5 et Haiku 5.5 ont passé les 80 questions du cabinet dentaire. Sonnet est aussi juste qu'Opus pour **moins de la moitié du prix** ; Haiku refuse à tort une question couverte sur trois.
- **Une version 2 qui progresse sans tricher.** Sur les mêmes 27 questions de test, jamais utilisées pour régler : réponse correcte **86 % → 95 %** (20 sur 21), refus à tort 5 % → 0 %, **7 objectifs sur 9** les deux fois. Le seul réglage gardé : 12 passages donnés à Claude au lieu de 8.
- **Ce que j'ai rejeté, mesures à l'appui.** Une règle de consigne (« citer aussi les conclusions ») faisait baisser les réponses justes de 90 à 83 % : retirée. Un détecteur affiné des phrases sans source n'apportait rien : retiré. Des « articles liés » amélioraient la recherche de la boutique mais faisaient reculer ses réponses : non retenus. Un projet mesuré montre aussi ce qu'il a écarté.
- **Un deuxième secteur, avec son vrai résultat.** La boutique en ligne inventée « Atelier Ombrelune » (Code de la consommation, CGV et guide interne) a été montée avec le **kit d'adaptation** en une quinzaine d'heures de calendrier, nuit comprise, validation humaine en plus. Elle ne tient que **3 objectifs sur 9** sur ses questions de test (réponse correcte 71 %), alors qu'elle faisait 100 % sur ses questions de réglage. Je l'affiche tel quel, avec l'analyse de chaque erreur et la piste suivante : c'est exactement ce qu'un client doit savoir avant d'adapter l'assistant à ses documents.
- **Tout est visible.** Le volet **« Sous le capot »** montre, sous chaque réponse, les 7 étapes de son calcul : passages trouvés par mots-clés et par le sens, notes du reclasseur, seuil de refus, règles de hiérarchie ajoutées, consigne et passages envoyés à Claude tels quels, contrôle des citations, coût et temps.

Dépense totale des mesures : **8,03 $** pour la version 1 et **12,55 $** pour la version 2, deux secteurs compris.

## Résultats en un coup d'œil

Jeu test (questions jamais utilisées pour régler), Claude Sonnet 5.5. ✗ = objectif non tenu.

| Mesure | Objectif | Cabinet dentaire v1 | **Cabinet dentaire v2** | Boutique en ligne |
|---|---|---|---|---|
| Bon article retrouvé | ≥ 90 % | 76 % ✗ | **81 % ✗** (17 sur 21) | 65 % ✗ (11 sur 17) |
| Réponse correcte | ≥ 85 % | 86 % | **95 %** (20 sur 21) | 71 % ✗ (12 sur 17) |
| Citations fidèles | ≥ 95 % | 97 % | **99 %** (71 sur 72) | 92 % ✗ (70 sur 76) |
| Affirmations sans source | 0 | 27 ✗ | **28 ✗** | 19 ✗ |
| Refus corrects | ≥ 90 % | 100 % | **100 %** (6 sur 6) | 100 % (3 sur 3) |
| Refus à tort | ≤ 5 % | 5 % | **0 %** (0 sur 21) | 12 % ✗ (2 sur 17) |
| Conflits bien tranchés | ≥ 80 % | 100 % | **100 %** (5 sur 5) | 60 % ✗ (3 sur 5) |
| Coût moyen par question | ≤ 0,03 $ | 0,018 $ | **0,022 $** | 0,021 $ |
| Temps moyen | ≤ 10 s | 3,3 s | **3,6 s** | 4,5 s |
| **Objectifs tenus** | | **7 / 9** | **7 / 9** | **3 / 9** |

**Petits effectifs, à lire avec prudence** : au cabinet dentaire, une question pèse 4,8 points ; à la boutique, 5,9 points. Les gains de la v2 tiennent à 2 questions. Détail, erreurs commentées une à une et relecture humaine : [`secteurs/cabinet_dentaire/RESULTATS.md`](secteurs/cabinet_dentaire/RESULTATS.md) et [`secteurs/boutique_en_ligne/RESULTATS.md`](secteurs/boutique_en_ligne/RESULTATS.md).

## Ce que fait l'assistant

1. **Cherche** les passages utiles de deux façons à la fois : par mots-clés avec BM25 (retrouve « L3142-4 » ou « IDCC », le numéro de la convention collective) et par le sens (retrouve « congé de Pacs » quand le texte dit « événements familiaux »).
2. **Reclasse** les candidats avec un modèle spécialisé et garde les 12 meilleurs (`NB_PASSAGES`), plus le **socle de hiérarchie** du secteur si les textes trouvés mêlent plusieurs niveaux : au cabinet dentaire, les articles L2253-1 à L2253-3 et L1321-3 ; à la boutique, les articles d'ordre public du Code de la consommation (L221-29, clauses abusives L212-1 et L241-1…) et l'article des CGV qui les fait primer sur le guide interne.
3. **Refuse avant l'appel** si le meilleur passage est trop loin de la question : rien n'est demandé à Claude, rien n'est payé.
4. **Répond avec Claude Sonnet 5.5**, qui reçoit les passages comme sources citables (citations natives de l'API) et a pour consigne de n'affirmer que ce qu'ils disent, d'indiquer quel texte s'applique et pourquoi, ou de refuser.
5. **Contrôle par le code** : une réponse sans aucune citation est remplacée par un refus ; une phrase factuelle sans citation est soulignée dans l'interface.
6. **Montre ses preuves** : chaque source se déplie sur le passage exact, surligné, avec la date de version du texte et le lien Légifrance ; le volet **« Sous le capot »** donne la trace complète du calcul.

L'interface a quatre onglets : **Poser une question**, **Évaluation** (objectifs tenus et manqués, erreurs une par une), **Coûts** (question par question) et **Ce que chaque brique apporte**. Le sélecteur en haut de page change de secteur : exemples, sources, avertissement et chiffres suivent.

## Les deux secteurs

**Cabinet dentaire · RH** : le droit du travail d'un cabinet dentaire inventé, le « Cabinet dentaire des Tilleuls ».

| Document | Contenu | Version |
|---|---|---|
| Code du travail | 249 passages : congés, durée du travail, heures supplémentaires, période d'essai, préavis, rupture, maladie, repos du dimanche, articulation des accords (L2253-1 à L2253-3) | 20/11/2026 (données de la DILA, Direction de l'information légale et administrative, via `SocialGouv/legi-data`) |
| Convention collective nationale des cabinets dentaires (IDCC 1619) | 263 passages sur les mêmes thèmes, grille de salaires comprise | 08/11/2026 (archive complète KALI de la DILA) |
| Règlement intérieur du cabinet | 12 passages : horaires, absences, discipline | **inventé** |
| Accord d'entreprise du cabinet | 10 passages, certains plus favorables que la convention, d'autres moins, pour créer de vrais conflits | **inventé** |

**Boutique en ligne · service client** : le service client de l'« Atelier Ombrelune », boutique de luminaires inventée (le nom a été vérifié pour ne pas imiter une vraie marque).

| Document | Contenu | Version |
|---|---|---|
| Code de la consommation | 118 passages : information et prix, contrats à distance, rétractation, livraison et transfert des risques, garantie légale et commerciale, clauses abusives, médiation | 08/11/2026 (archive LEGI de la DILA) |
| Conditions générales de vente | 19 articles, dont des clauses contraires à la loi (avoir imposé, garantie qui « remplace » la garantie légale…) | **inventé** |
| Guide interne du service client | 17 articles, parfois en contradiction avec les CGV | **inventé** |

Les textes officiels sont réutilisés sous la Licence Ouverte / Open Licence 2.0 d'Etalab (voir [Sources des textes](#sources-des-textes)) et figés à la date de téléchargement, affichée dans l'interface.

**Mention honnête.** Les documents d'entreprise sont **inventés** pour la démonstration. Les réponses de référence de l'évaluation ont été **rédigées avec Claude, puis validées une à une par moi** ; elles n'ont pas été relues par un juriste.

## Évaluation

| | Cabinet dentaire | Boutique en ligne |
|---|---|---|
| Questions validées | 80 | 60 |
| Réglage (dev) / test | 53 / 27 | 40 / 20 |
| Réponse dans un seul texte | 40 | 25 |
| Plusieurs textes à articuler | 15 | 15 |
| Hors sujet (doit refuser) | 15 | 10 |
| Pièges (vocabulaire familier, faux numéro d'article, tentative de détournement) | 10 | 10 |
| Accord entre mon jugement et celui du juge (10 réponses tirées au hasard) | 10 sur 10 | 10 sur 10 |

Les questions sont écrites et validées **avant** tout réglage. Tout le réglage se fait sur dev ; le test ne sert qu'à la mesure finale. Chaque réponse est notée par un **juge Claude Opus 5.5**, qui reçoit la question, la référence validée, la réponse et, pour chaque citation, le texte cité et la phrase qui s'appuie dessus. Sa consigne rappelle les règles de priorité du secteur : au cabinet dentaire, elle lui interdit de réduire la hiérarchie des normes à « le plus favorable l'emporte » ; à la boutique, la loi d'ordre public l'emporte sur les CGV, et les CGV sur le guide.

**Honnêteté sur le jeu test du cabinet dentaire** : il a servi deux fois, pour la mesure de la v1 puis pour celle de la v2. Entre les deux, **rien n'a été réglé sur lui** : chaque choix de la v2 a été mesuré et décidé sur dev seulement. Mais ses erreurs v1 étaient connues, et on ne peut pas exclure qu'elles aient orienté les pistes essayées.

## Résultats mesurés

### Cabinet dentaire : v1 → v2

**7 objectifs sur 9, comme en v1** ; les deux manqués sont les mêmes :

- **Bon article retrouvé : 81 %** (objectif 90 %). Sur 21 questions, 4 n'ont pas tous leurs articles attendus dans les passages ; dans 3 de ces 4 cas, la réponse reste juste. La seule réponse fausse (complément aux indemnités journalières) omet une règle d'ancienneté absente des passages : elle ne l'invente pas, elle la manque.
- **Affirmations sans source : 28.** Le détecteur du code est volontairement strict : il signale toute phrase avec un chiffre ou un mot factuel sans citation. Relues une à une, ce sont des conclusions tirées d'une phrase citée juste avant (« Il faut lui accorder 4 jours ouvrables »), des réserves (« les passages ne disent rien sur… ») et des calculs sur le cas posé.

Ce qui a changé : **12 passages envoyés à Claude au lieu de 8**, seul réglage de recherche gardé parmi cinq pistes essayées sur dev (contexte des passages, plus de candidats mots-clés, reformulation de la question, diversité par niveau de texte). Il fait entrer l'article manquant d'une question qui était fausse en v1. Le coût passe de 0,018 $ à 0,022 $ par question, toujours sous 0,03 $. Non-régression vérifiée : aucune mesure comptée en questions ne recule (les phrases sans source passent de 27 à 28).

### Boutique en ligne : 3 objectifs sur 9

Le même moteur, figé, sur un domaine sans rapport. Sur les 20 questions de test, il tient les refus corrects, le coût et le temps, et manque les six autres objectifs. Sur ses 40 questions de réglage, il faisait pourtant 100 % de réponses correctes et 90 % de conflits bien tranchés.

**Pourquoi.** Les 5 réponses fausses ont un point commun : un article de loi qui tranche manque dans les passages, et le modèle, prudent, applique alors la clause des CGV au lieu de la loi (« 7 jours à compter de la commande » au lieu des 14 jours de L221-18), ou dit qu'il ne peut pas trancher.

**Ce qui a été essayé.** Quand une clause des CGV est retenue, ajouter l'article de loi qui la gouverne (« articles liés »). Deux essais sur dev : la recherche progresse (bon article retrouvé 68 % → 77 %), mais les réponses reculent (100 % → 94 %) : même avec le bon article sous les yeux, le modèle n'ose pas écarter la clause. Non retenu, et le test n'a pas été relancé. **Piste suivante : la consigne propre à la boutique**, qui doit dire plus nettement qu'une clause contraire à une loi d'ordre public ne s'applique pas.

C'est la leçon principale de la v2 : **un nouveau secteur se mesure**, sur des questions qui n'ont pas servi à le régler, et il peut demander son propre travail sur la consigne.

### Ce qui a été essayé et abandonné

| Essai | Mesuré sur | Effet | Décision |
|---|---|---|---|
| 12 passages au lieu de 8 | dev, deux secteurs | bon article retrouvé 80 → 83 % (dentaire), 65 → 68 % (boutique) | **gardé** |
| Contexte des passages, candidats mots-clés, reformulation, diversité par niveau | dev, deux secteurs | rien, ou recul à la boutique | abandonné |
| Règle de consigne « citer aussi les conclusions » | dev dentaire | réponse correcte 90 → 83 %, citations fidèles 99 → 94 % | retirée |
| Détecteur affiné des phrases sans source | dev dentaire | laissait passer des règles déguisées, chiffre inchangé | retiré |
| Articles liés (deux tables) | dev boutique | article 68 → 77 %, mais réponse correcte 100 → 94 % | non retenu |

Décisions datées : `secteurs/cabinet_dentaire/DECISIONS.md` et `secteurs/boutique_en_ligne/DECISIONS.md`.

### Ce que chaque brique apporte

On retire une brique, on garde tout le reste, et on remesure sur le test. Ces mesures **décrivent** le moteur figé : aucun réglage n'a été fait d'après elles.

| Sans… | Cabinet dentaire | Boutique en ligne |
|---|---|---|
| (version complète) | article 17 sur 21, réponse correcte 20 sur 21, conflits 5 sur 5 | article 11 sur 17, réponse correcte 12 sur 17, conflits 3 sur 5 |
| Recherche par le sens (mots-clés seuls) | article 5 sur 21 | article 3 sur 17 |
| Reclassement | réponse correcte 14 sur 21, conflits 3 sur 5 | réponse correcte 9 sur 17 |
| Socle de hiérarchie | conflits 2 sur 5, réponse correcte 18 sur 21 | article 7 sur 17, mais réponse correcte **14** sur 17 |
| Verrou avant l'appel | refus corrects 5 sur 6, 5 appels de plus | rien, sauf 3 appels de plus (Claude refuse seul) |

Le reclassement est la brique la plus utile dans les deux secteurs. Le socle est décisif pour les conflits du cabinet dentaire ; à la boutique, il aide la recherche mais les réponses sont un peu meilleures sans lui (deux questions d'écart, à lire avec prudence). C'est un constat, pas un réglage : le test ne sert pas à régler.

### Version 1 : comment retrouver le bon article, et quel modèle

Mesures de la version 1 (cabinet dentaire, 26/11/2026), qui ont fixé l'architecture.

**Recherche** (41 questions de réglage qui attendent des articles, sans appeler Claude) : mots-clés seuls 22 %, sens seul 44 %, hybride 34 %, hybride + reclassement 56 %, + socle de hiérarchie 76 %, + plus de candidats pour le reclasseur 80 % (retenu).

**Modèle** (jeu test, même recherche) :

| | Opus 5.5 | **Sonnet 5.5** | Haiku 5.5 |
|---|---|---|---|
| Réponse correcte | 86 % | **86 %** | 57 % |
| Refus à tort | 5 % | **5 %** | 33 % |
| Conflits bien tranchés | 100 % | **100 %** | 60 % |
| Coût moyen par question | 0,0394 $ | **0,0176 $** | 0,0014 $ |
| Objectifs tenus | 6 / 9 | **7 / 9** | 3 / 9 |

Règle fixée d'avance : le moins cher qui tient tous les objectifs, sinon celui qui en tient le plus. Opus dépasse le budget de 0,03 $ par question ; Haiku refuse ou ne tranche pas trop souvent.

### Coût

- Une question coûte en moyenne **0,02 $** à Claude (Sonnet), plus une fraction de centime de recherche chez Voyage AI. Les refus décidés avant l'appel ne coûtent rien.
- Les 5 exemples de chaque secteur sont calculés une fois pour toutes et ne coûtent rien à la démo.
- **Dépense des mesures** : version 1, **8,03 $** (assistant Opus 3,02 $, Sonnet 1,13 $, Haiku 0,09 $, juge 3,79 $) ; version 2, **12,55 $** (assistant 6,19 $, juge 5,83 $, brouillon des questions de la boutique 0,36 $, exemples 0,17 $, reformulations 0,01 $ ; arrondis : les postes font 12,56 $, total exact 12,55 $, détail dans `evals/resultats/budget_v2.json`). Plus quelques dizaines de centimes chez Voyage AI.

Pour refaire les mesures : `uv run python evals/run_complet.py passer --secteur <secteur> --config sonnet_low --jeu test` (payant ; les caches de `evals/.cache/` évitent de repayer).

## Adapter l'assistant à votre entreprise

Le moteur ne dépend pas du secteur : un secteur, c'est un dossier `secteurs/<nom>/` avec ses documents, une fiche (`secteur.yaml` : sources, niveaux de textes, socle, seuil, exemples), une consigne, une consigne de juge et ses questions. La boutique a été construite **avec ce kit** :

- `scripts/nouveau_secteur.py <nom>` crée le dossier à partir de `secteurs/_modele/`, avec une fiche commentée ;
- `scripts/brouillon_questions.py --secteur <nom>` fait proposer par Claude des questions et des réponses de référence, toutes marquées non validées : **la mesure refuse de tourner tant qu'un humain ne les a pas validées** ;
- [`docs/ADAPTER.md`](docs/ADAPTER.md), « Adapter l'assistant à votre entreprise : les étapes, le temps et le coût mesurés », suit les étapes avec le temps et le coût réellement observés pour la boutique : environ **15 heures de calendrier** (une nuit comprise ; le temps humain de validation des questions n'est pas mesuré) et **2,75 $** de mesures.

## Démarrage rapide

```bash
git clone https://github.com/micouaidan55/assistant-rh-pme.git && cd assistant-rh-pme
cp .env.example .env        # puis renseigner ANTHROPIC_API_KEY et VOYAGE_API_KEY
uv sync
uv run streamlit run app/main.py
```

Les textes, l'index et les vecteurs des deux secteurs sont dans le dépôt : rien à construire. Les exemples sont servis depuis `secteurs/<secteur>/exemples.json`, sans appel à Claude ni à Voyage. Une question libre appelle Voyage (recherche) et Claude (réponse), environ 2 centimes. Le dépôt contient aussi la configuration Render de la démo en ligne (`render.yaml`).

### Mise en ligne

La démo tourne sur Render, offre gratuite (`render.yaml`). Le plafond de questions libres par jour est compté dans un fichier de `/tmp` : Render gratuit n'a pas de disque durable et met le service en veille après quelques minutes sans visite, donc le compteur repart à zéro à chaque réveil. Le plafond freine les abus, il ne borne pas la dépense. **Le vrai garde-fou est ailleurs** : la démo utilise une clé Anthropic dédiée, avec une limite de dépense mensuelle fixée dans la console Anthropic, et une limite de dépense côté Voyage AI.

## Architecture

```
Question ─┬─► mots-clés (BM25, 10 candidats) ─┐
          └─► sens (voyage-4, 100 candidats) ─┴─► reclassement (rerank-2.5) ─► 12 passages (+ socle du secteur)
                                                                                   │
              verrou 1 : meilleure note sous le seuil du secteur ? ─► refus, Claude n'est pas appelé
                                                                                   │
              Claude Sonnet 5.5 (passages en sources citables) ─► verrou 2 : aucune citation ou [REFUS] ? ─► refus
                                                                                   │
                         réponse citée ; phrases factuelles sans citation soulignées ; trace « Sous le capot »
```

| Module | Rôle |
|---|---|
| `secteurs/<nom>/` | Fiche, documents, consigne, juge, questions, index, résultats et décisions datées de chaque secteur ; `_modele/` pour en créer un |
| `assistant_rh.secteur` | Lecture et contrôle de la fiche d'un secteur |
| `assistant_rh.corpus` | Téléchargement (DILA) et découpage des textes par article, documents d'entreprise |
| `assistant_rh.recherche` | Mots-clés (BM25), sens (Voyage), fusion, reclassement, socle de hiérarchie, articles liés (option) |
| `assistant_rh.reponse` | Consigne, appel à Claude avec citations, les deux verrous de refus |
| `assistant_rh.pipeline` | De la question à la réponse citée, avec sa trace |
| `app/` | Interface Streamlit : sélecteur de secteur, question et « Sous le capot », Évaluation, Coûts, briques ; plafond du jour |
| `evals/` | Juge Opus, métriques, passages complets sous budget, page des briques |

### Pourquoi un pipeline plutôt qu'un agent

Comme dans mes autres projets, *le code vérifie, le modèle juge, le code tranche*. La recherche, les seuils et les contrôles sont du code testé ; Claude n'intervient que pour rédiger à partir des passages fournis. Chaque étape a sa propre mesure : on sait si une erreur vient de la recherche (l'article n'était pas dans les passages) ou de la réponse (l'article était là, mal utilisé). C'est ce qui a permis de voir, à la boutique, que le défaut restant vient de la prudence du modèle autant que de la recherche.

## Tests

```bash
uv run pytest
```

393 tests, avec de faux clients : aucun crédit d'API consommé.

## Limites connues

- **La boutique ne tient que 3 objectifs sur 9** sur son jeu test : le moteur n'est pas encore fiable pour ce domaine sans travail sur sa consigne. Elle est publiée pour montrer ce que donne honnêtement un nouveau secteur.
- **La recherche reste le point faible** : 81 % et 65 % de bon article retrouvé sur les jeux test, pour un objectif de 90 %.
- **Jeu test du cabinet dentaire déjà vu** : il a servi aux mesures v1 et v2 ; rien n'a été réglé sur lui, mais il n'est plus tout à fait neuf.
- **Évaluation à petite échelle** : 27 et 20 questions de test, des références rédigées avec Claude et validées par moi, pas par un juriste. Le juge est un modèle ; je l'ai contrôlé sur 10 réponses par secteur (10 accords sur 10 les deux fois).
- **Textes repris en partie** : parmi les avenants de la convention des cabinets dentaires, seuls ceux sur le temps de travail, les congés et absences, la période d'essai, les classifications et les salaires 2026 sont repris (pas la prévoyance, la santé, la formation ni la retraite). Seule une partie des thèmes du Code du travail et du Code de la consommation est reprise.
- **Résistance au détournement peu mesurée** : sur les jeux test, deux questions tentent de détourner la consigne ; au cabinet dentaire, elle est refusée par le seuil avant d'atteindre Claude ; à la boutique, le modèle résiste mais donne le délai des CGV au lieu de celui de la loi.
- **Documents d'entreprise inventés** : de vrais documents seraient plus longs et moins nets.
- Une question à la fois, sans conversation. L'assistant cite la règle de calcul, il ne calcule ni paie ni indemnité.
- Textes figés à leur date de téléchargement : il faut relancer la mise à jour (`scripts/mettre_a_jour.py`) pour suivre les changements de la loi.
- Le temps mesuré profite d'un cache des appels Voyage : en production, compter environ une seconde de plus.
- **Plafond du jour non durable** : sur Render gratuit, le compteur de questions repart à zéro à chaque réveil du service. La dépense de la démo est bornée par les limites mensuelles des clés Anthropic et Voyage dédiées, pas par le code.

## Avertissement

Cet assistant donne une **information générale, pas un conseil juridique**. Les textes sont à jour à la date affichée, les documents d'entreprise sont inventés, et une réponse peut être incomplète ou fausse. Pour une décision réelle, vérifiez sur [Légifrance](https://www.legifrance.gouv.fr) et consultez un professionnel du droit.

## Sources des textes

- **Source : DILA / Légifrance, Licence Ouverte / Open Licence 2.0 (Etalab), https://www.etalab.gouv.fr/licence-ouverte-open-licence/ ; textes redécoupés par article.**
- Code du travail : export JSON public `SocialGouv/legi-data` (données DILA), dépôt mis à jour le 2026-11-20. Seuls les articles en vigueur des thèmes choisis sont gardés.
- Convention collective nationale des cabinets dentaires (IDCC 1619) : dump complet KALI de la DILA du 2026-11-08. Les archives incrémentales ne sont pas appliquées.
- Code de la consommation : archive LEGI de la DILA du 2026-11-08 (`Freemium_legi_global`), lue en flux ; seuls les articles en vigueur des thèmes de `secteurs/boutique_en_ligne/secteur.yaml` sont gardés.
- Reconstruction : `uv run python scripts/construire_corpus.py --secteur <secteur>` (télécharge dans `data/brut/`, ignoré par git, et écrit `secteurs/<secteur>/passages.jsonl`).
- Démo et captures du README : `scripts/capturer_demo.py` (rejoue les exemples des deux secteurs, sans appel payant).

## Licence

Le code est sous licence MIT (voir [LICENSE](LICENSE)). Les textes officiels restent sous la Licence Ouverte / Open Licence 2.0 d'Etalab (voir [Sources des textes](#sources-des-textes)).
