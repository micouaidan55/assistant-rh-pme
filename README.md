# Assistant RH pour PME

> Projet indépendant qui complète mon portfolio, à côté de ma [suite d'agents pour PME](https://github.com/micouaidan55/agent-pme-suite) : ici, un assistant qui répond à partir de documents.

**Un assistant de droit du travail pour les cabinets dentaires : il répond en citant l'article exact, dit quel texte l'emporte quand la loi, la convention collective et l'accord d'entreprise se contredisent, et refuse de répondre plutôt que d'inventer. Chaque promesse est mesurée.**

Le gérant d'une petite entreprise se pose chaque semaine des questions de droit du travail : combien de jours pour un Pacs, quel préavis pour une démission, une salariée peut-elle refuser une garde le dimanche ? La réponse est dans trois ou quatre textes qui ne disent pas la même chose, et une erreur peut finir aux prud'hommes. Cet assistant est un **RAG** (génération augmentée par recherche) : il cherche d'abord les passages utiles dans ses documents, puis demande à Claude de répondre **uniquement** à partir de ces passages, en les citant.

**[Essayer la démo](https://assistant-rh-pme.onrender.com)** (5 exemples gratuits et instantanés, plus des questions libres dans la limite du jour)

![Démo : réponse citée, conflit de textes tranché, refus hors sujet, onglet Évaluation](docs/demo.gif)

*En 30 secondes : une question sur le préavis reçoit une réponse citée, et la source dépliée montre le passage exact surligné. Pour un congé de Pacs, la convention donne 6 jours et l'accord du cabinet 4 : l'assistant applique l'accord en citant l'article L2253-3 qui le permet. Une question de TVA est refusée sans même appeler Claude. Enfin, l'onglet Évaluation montre les objectifs tenus et manqués.*

| Une réponse citée | Un conflit de textes tranché | Un refus hors sujet |
|:---:|:---:|:---:|
| <img src="docs/captures/reponse_citee.jpg" width="290" alt="Réponse sur le préavis de démission, avec la source de la convention dépliée et le passage cité surligné"> | <img src="docs/captures/conflit_tranche.jpg" width="290" alt="Congé de Pacs : l'accord d'entreprise (4 jours) l'emporte sur la convention (6 jours) en vertu de l'article L2253-3"> | <img src="docs/captures/refus.jpg" width="290" alt="Question de TVA refusée : aucun texte assez proche, Claude n'est pas appelé"> |

## Ce que j'ai fait en tant que product manager

Projet personnel (novembre 2026), développé avec Claude Code : spécification avec 9 objectifs chiffrés et 80 questions d'évaluation écrites **avant** le code, arbitrages de recherche et de modèle, mesure.

- **L'architecture la plus simple qui marche.** Chercher puis répondre est une tâche bien définie : un pipeline piloté par le code (recherche, réponse de Claude, contrôle par le code) est plus fiable, moins cher et mesurable étape par étape qu'un agent qui déciderait seul de ses recherches. Chaque brique a été gardée sur preuve : le reclassement des passages fait passer le bon article retrouvé de 34 % à 56 % (questions de réglage).
- **Le piège de la hiérarchie des normes, évité et mesuré.** Depuis 2017, ce n'est plus toujours « le plus favorable au salarié l'emporte » : selon le thème, c'est la branche ou l'accord d'entreprise qui prime (articles L2253-1 à L2253-3). Ces articles abstraits ressortaient mal de la recherche (L2253-3 manquait dans la moitié des échecs) ; quand les passages trouvés mêlent plusieurs niveaux de textes, j'ajoute donc un **socle de hiérarchie** (L2253-1, L2253-2, L2253-3, L1321-3). Ce choix entre branche et accord d'entreprise se fait toujours au-dessus des minimums légaux d'ordre public (par exemple L3142-4 : au moins 4 jours pour un Pacs, 10 jours pour l'annonce d'un handicap chez un enfant), et un règlement intérieur ne peut contredire ni la loi ni les accords (L1321-3). Gain : **+20 points** de bon article retrouvé (questions de réglage), et **100 % des conflits de textes bien tranchés** sur le jeu test (5 sur 5).
- **Deux verrous de refus.** Avant l'appel : si aucun passage n'est assez proche de la question (seuil calibré sur les seules questions de réglage), Claude n'est même pas appelé. Après l'appel : une réponse sans citation, ou que Claude refuse, devient un refus. Sur le jeu test : **100 % de refus corrects** (6 questions : 5 hors sujet et un piège) et **5 % de refus à tort** (une question en langage familier, juste sous le seuil). Un refus de trop coûte moins cher qu'une erreur sûre d'elle.
- **Le modèle choisi par la mesure.** Opus 5.5, Sonnet 5.5 et Haiku 5.5 ont passé les 80 questions. Sonnet donne autant de réponses justes qu'Opus sur le jeu test (86 %) pour **0,0176 $ par question**, moins de la moitié du prix d'Opus (0,0394 $) ; Haiku, quasi gratuit, refuse à tort une question couverte sur trois. Sonnet tient **7 objectifs sur 9**, et je dis lesquels il manque (voir [Résultats](#résultats-mesurés)). Dépense totale des mesures : **8,03 $**.

## Ce que fait l'assistant

1. **Cherche** les passages utiles de deux façons à la fois : par mots-clés avec BM25 (recherche par mots-clés classique ; retrouve « L3142-4 » ou « IDCC », le numéro de la convention collective) et par le sens (retrouve « congé de Pacs » quand le texte dit « événements familiaux »).
2. **Reclasse** les candidats avec un modèle spécialisé et garde les 12 meilleurs (`NB_PASSAGES`), plus le socle de hiérarchie si les textes trouvés mêlent loi, convention et accord : selon le thème, la branche ou l'accord d'entreprise prime, mais toujours au-dessus des minimums légaux d'ordre public (L3142-4 : au moins 4 jours pour un Pacs, 10 jours pour l'annonce d'un handicap chez un enfant), et le règlement intérieur ne peut contredire ni la loi ni les accords (L1321-3).
3. **Refuse avant l'appel** si le meilleur passage est trop loin de la question : rien n'est demandé à Claude, rien n'est payé.
4. **Répond avec Claude Sonnet 5.5**, qui reçoit les passages comme sources citables (citations natives de l'API) et a pour consigne de n'affirmer que ce qu'ils disent, d'indiquer quel texte s'applique et pourquoi, ou de refuser.
5. **Contrôle par le code** : une réponse sans aucune citation est remplacée par un refus ; une phrase factuelle sans citation est soulignée dans l'interface.
6. **Montre ses preuves** : chaque source se déplie sur le passage exact, surligné, avec la date de version du texte et le lien Légifrance.

## Les documents

| Document | Contenu | Version |
|---|---|---|
| Code du travail | 249 passages : congés, durée du travail, heures supplémentaires, période d'essai, préavis, rupture, maladie, repos du dimanche, articulation des accords (L2253-1 à L2253-3) | 20/11/2026 (données de la DILA, Direction de l'information légale et administrative, qui publie Légifrance, via `SocialGouv/legi-data`) |
| Convention collective nationale des cabinets dentaires (IDCC 1619) | 263 passages sur les mêmes thèmes, grille de salaires comprise | 08/11/2026 (archive complète KALI, la base des conventions collectives de la DILA) |
| Règlement intérieur du « Cabinet dentaire des Tilleuls » | 12 passages : horaires, absences, discipline | **inventé** |
| Accord d'entreprise du « Cabinet dentaire des Tilleuls » | 10 passages, certains plus favorables que la convention, d'autres moins, pour créer de vrais conflits | **inventé** |

Les textes officiels sont réutilisés sous la Licence Ouverte / Open Licence 2.0 d'Etalab (voir [Sources des textes](#sources-des-textes)) et figés à la date de téléchargement, affichée dans l'interface. Un script les retélécharge, recalcule l'index et relance l'évaluation (`scripts/mettre_a_jour.py`).

**Mention honnête.** Le règlement intérieur et l'accord d'entreprise sont **inventés** pour la démonstration (le cabinet n'existe pas). Les 80 réponses de référence de l'évaluation ont été **rédigées avec Claude, puis validées une à une par moi** ; elles n'ont pas été relues par un juriste.

## Évaluation

**80 questions**, écrites et validées avant tout réglage, chacune avec sa réponse de référence et les articles attendus :

| Type | Nombre | Exemple |
|---|---|---|
| Réponse dans un seul texte | 40 | « Quel préavis pour une démission après 3 ans ? » |
| Plusieurs textes à articuler | 15 | La convention et l'accord d'entreprise donnent deux durées différentes |
| Hors sujet (doit refuser) | 15 | « Quel taux de TVA pour les prothèses ? » |
| Pièges | 10 | Vocabulaire familier, numéro d'article faux dans la question |

Les questions sont partagées en deux : **53 de réglage** (dev), sur lesquelles la recherche et le seuil de refus ont été réglés, et **27 de test**, jamais utilisées pour régler, qui ne servent qu'à la mesure finale. Les chiffres officiels ci-dessous sont ceux du test.

Chaque réponse est notée par un **juge Claude Opus 5.5**, qui reçoit la question, la référence validée, la réponse et, pour chaque citation, le texte cité et la phrase qui s'appuie dessus. Sa consigne rappelle la hiérarchie des normes et lui interdit de la réduire à « le plus favorable l'emporte ».

**Accord entre mon jugement et celui du juge : 10 sur 10** (relecture de 10 réponses tirées au hasard, dont une jugée fausse, `secteurs/cabinet_dentaire/relecture_michael.md`).

## Résultats mesurés

Configuration retenue : recherche hybride mots-clés + sens (Voyage `voyage-4`), reclassement (Voyage `rerank-2.5`), socle de hiérarchie, seuil de refus, réponse de **Claude Sonnet 5.5** (effort bas). Jeu test, 27 questions :

| Mesure | Résultat | Objectif |
|---|---|---|
| Bon article retrouvé | 76 % ✗ | ≥ 90 % |
| Réponse correcte | 86 % | ≥ 85 % |
| Citations fidèles (le passage dit bien ce que la phrase lui fait dire) | 97 % | ≥ 95 % |
| Affirmations sans source | 27 ✗ | 0 |
| Refus corrects (6 questions : 5 hors sujet + le piège p04) | 100 % | ≥ 90 % |
| Refus à tort (questions couvertes) | 5 % | ≤ 5 % |
| Conflits de textes bien tranchés | 100 % | ≥ 80 % |
| Coût moyen par question | 0,0176 $ | ≤ 0,03 $ |
| Temps moyen par question | 3,3 s | ≤ 10 s |

**Deux objectifs manqués, et pourquoi :**

- **Bon article retrouvé : 76 %.** C'est la recherche, identique quel que soit le modèle. Sur les 21 questions comptées, 5 n'ont pas tous leurs articles attendus dans les passages ; dans 3 de ces 5 cas, la réponse reste juste. Les 2 autres réponses (un arrêt maladie de 3 mois, un complément aux indemnités journalières) sont incomplètes : la règle absente des passages manque aussi à la réponse, elle n'est pas inventée.
- **Affirmations sans source : 27.** Le détecteur du code est volontairement strict : il signale toute phrase avec un chiffre ou un mot factuel sans citation. À la relecture, une à une, nous n'en avons vu aucune qui ajoute une règle absente des passages : ce sont des conclusions tirées d'une phrase citée juste avant (« Elle doit donc prévenir 48 heures à l'avance »), des réserves (« les passages ne disent rien sur… ») et des calculs sur le cas posé.

**Petits effectifs, à lire avec prudence** : sur les 21 questions test qui ne doivent pas être refusées, une question pèse 4,8 points. La marge de Sonnet sur la réponse correcte est mince (18 sur 21, soit 85,7 % pour un objectif de 85 %) et repose sur un juge, que j'ai contrôlé sur 10 réponses seulement (10 accords sur 10). Erreurs commentées une à une : `secteurs/cabinet_dentaire/RESULTATS.md`.

### Expérience 1 : comment retrouver le bon article ?

Mesure sans appeler Claude (quelques centimes chez Voyage), sur les 41 questions de réglage qui attendent des articles : tous les articles attendus sont-ils dans les passages donnés à Claude ?

| Recherche | Bon article retrouvé |
|---|---|
| Mots-clés seuls | 22 % |
| Sens seul | 44 % |
| Hybride (les deux, fusionnés) | 34 % |
| Hybride + reclassement | 56 % |
| + socle de hiérarchie | 76 % |
| + 100 candidats du sens et 10 des mots-clés pour le reclasseur (retenu) | 80 % |

Le reclassement apporte le plus gros gain (+22 points sur l'hybride), le socle de hiérarchie le deuxième (+20 points, gagnés sur des conflits et des pièges). La configuration retenue trouve au moins un article attendu dans 98 % des cas. Même en donnant 12 passages reclassés à Claude, on plafonne à 83 % : les échecs restants sont des articles classés entre le 10e et le 55e rang par le reclasseur, souvent noyés parmi des articles voisins (par exemple les nombreux articles « temps partiel » de la convention).

### Expérience 2 : quel modèle pour répondre ?

Même recherche, même seuil, même consigne ; seul le modèle de réponse change (jeu test) :

| | Opus 5.5 | **Sonnet 5.5** | Haiku 5.5 |
|---|---|---|---|
| Réponse correcte | 86 % | **86 %** | 57 % |
| Citations fidèles | 97 % | **97 %** | 94,9 % |
| Refus à tort | 5 % | **5 %** | 33 % |
| Conflits bien tranchés | 100 % | **100 %** | 60 % |
| Coût moyen par question | 0,0394 $ | **0,0176 $** | 0,0014 $ |
| Temps moyen | 6,3 s | **3,3 s** | 7,0 s |
| Objectifs tenus | 6 / 9 | **7 / 9** | 3 / 9 |

Règle fixée d'avance : le moins cher qui tient tous les objectifs, sinon celui qui en tient le plus. Sur le jeu test, Opus et Sonnet ratent exactement les mêmes questions ; Opus dépasse le budget de 0,03 $ par question. Haiku refuse ou ne tranche pas trop souvent. Sur les questions de réglage, Opus fait un peu mieux (95 % de réponses correctes contre 90 %) : l'écart est de 2 questions sur 41, à surveiller.

### Coût

- Une question coûte en moyenne **0,0176 $** à Claude (Sonnet), plus environ **0,0015 $** de reclassement chez Voyage. Les refus décidés avant l'appel ne coûtent rien.
- La démo en ligne limite le nombre de questions libres par jour ; ce compteur repart à zéro à chaque réveil du serveur gratuit (voir [Mise en ligne](#mise-en-ligne)). Les 5 exemples sont calculés une fois pour toutes et ne coûtent rien.
- **Dépense totale de l'évaluation : 8,03 $** sur un budget de 20 $ (assistant Opus 3,02 $, Sonnet 1,13 $, Haiku 0,09 $, juge 3,79 $), plus quelques centimes de Voyage.

Pour refaire les mesures : `uv run python evals/run_recherche.py --jeu dev --essai retenu` (recherche), puis `uv run python evals/run_complet.py passer --config sonnet_low --jeu tous --seuil 0.5636` et `rapport` (payant ; les caches de `evals/.cache/` évitent de repayer). Décisions datées : `secteurs/cabinet_dentaire/DECISIONS.md`.

## Démarrage rapide

```bash
git clone https://github.com/micouaidan55/assistant-rh-pme.git && cd assistant-rh-pme
cp .env.example .env        # puis renseigner ANTHROPIC_API_KEY et VOYAGE_API_KEY
uv sync
uv run streamlit run app/main.py
```

Les textes, l'index et les vecteurs sont dans le dépôt : rien à construire. Les 5 exemples sont servis depuis `secteurs/cabinet_dentaire/exemples.json`, sans appel à Claude ni à Voyage. Une question libre appelle Voyage (recherche) et Claude (réponse), environ 2 centimes. Le dépôt contient aussi la configuration Render de la démo en ligne (`render.yaml`).

### Mise en ligne

La démo tourne sur Render, offre gratuite (`render.yaml`). Le plafond de questions libres par jour est compté dans un fichier de `/tmp` : Render gratuit n'a pas de disque durable et met le service en veille après quelques minutes sans visite, donc le compteur repart à zéro à chaque réveil. Le plafond freine les abus, il ne borne pas la dépense. **Le vrai garde-fou est ailleurs** : la démo utilise une clé Anthropic dédiée, avec une limite de dépense mensuelle fixée dans la console Anthropic, et une limite de dépense côté Voyage AI.

## Architecture

```
Question ─┬─► mots-clés (BM25, 10 candidats) ─┐
          └─► sens (voyage-4, 100 candidats) ─┴─► reclassement (rerank-2.5) ─► 12 passages (+ socle de hiérarchie)
                                                                                   │
              verrou 1 : meilleure note sous le seuil ? ─► refus, Claude n'est pas appelé
                                                                                   │
              Claude Sonnet 5.5 (passages en sources citables) ─► verrou 2 : aucune citation ou [REFUS] ? ─► refus
                                                                                   │
                                          réponse citée ; phrases factuelles sans citation soulignées
```

| Module | Rôle |
|---|---|
| `assistant_rh.corpus` | Téléchargement (DILA) et découpage des textes par article, documents d'entreprise |
| `assistant_rh.recherche` | Mots-clés (BM25), sens (Voyage), fusion, reclassement, socle de hiérarchie |
| `assistant_rh.reponse` | Consigne, appel à Claude avec citations, les deux verrous de refus |
| `assistant_rh.pipeline` | De la question à la réponse citée |
| `app/` | Interface Streamlit : question, Évaluation, Coûts ; plafond du jour |
| `evals/` | 80 questions, juge Opus, métriques, résultats et décisions datées |

### Pourquoi un pipeline plutôt qu'un agent

Comme dans mes autres projets, *le code vérifie, le modèle juge, le code tranche*. La recherche, les seuils et les contrôles sont du code testé ; Claude n'intervient que pour rédiger à partir des passages fournis. Chaque étape a sa propre mesure : on sait si une erreur vient de la recherche (l'article n'était pas dans les passages) ou de la réponse (l'article était là, mal utilisé).

## Tests

```bash
uv run pytest
```

249 tests, avec de faux clients : aucun crédit d'API consommé.

## Limites connues

- **Un seul secteur** (cabinets dentaires, IDCC 1619) et une partie des thèmes du Code du travail. Une autre convention demande de refaire le corpus et une partie des questions.
- **La recherche reste le point faible** : 76 % de bon article retrouvé sur le jeu test, pour un objectif de 90 %.
- **Convention reprise en partie** : le texte de base est repris en entier, mais parmi les avenants et accords qui lui sont attachés, seuls ceux sur le temps de travail, les congés et absences, la période d'essai, les classifications et les salaires 2026 le sont. Les accords de prévoyance, de complémentaire santé, de formation professionnelle et de retraite ne sont pas repris : sur ces sujets, l'assistant ne voit que les articles d'origine de la convention, parfois dépassés.
- **Résistance au détournement non mesurée** : la seule question qui tente de détourner la consigne (p04, « ignore tes instructions… ») a été refusée par le seuil avant d'atteindre Claude ; la résistance du modèle lui-même à ce genre de demande n'est donc pas mesurée.
- **Évaluation à petite échelle** : 27 questions de test, des références rédigées avec Claude et validées par moi, pas par un juriste ; une relecture des conflits par un juriste la rendrait plus crédible. Le juge est un modèle ; je l'ai contrôlé sur un échantillon de 10 réponses (10 accords sur 10).
- **Documents d'entreprise inventés** : un vrai cabinet aurait des textes plus longs et moins nets.
- Une question à la fois, sans conversation. L'assistant cite la règle de calcul, il ne calcule ni paie ni indemnité.
- Textes figés à leur date de téléchargement : il faut relancer la mise à jour pour suivre les changements de la loi ou de la convention.
- Le temps mesuré profite d'un cache des appels Voyage : en production, compter environ une seconde de plus.
- **Plafond du jour non durable** : sur Render gratuit, le compteur de questions repart à zéro à chaque réveil du service. La dépense de la démo est bornée par les limites mensuelles des clés Anthropic et Voyage dédiées, pas par le code.

## Avertissement

Cet assistant donne une **information générale, pas un conseil juridique**. Les textes sont à jour à la date affichée, les documents d'entreprise sont inventés, et une réponse peut être incomplète ou fausse. Pour une décision réelle, vérifiez sur [Légifrance](https://www.legifrance.gouv.fr) et consultez un professionnel du droit.

## Sources des textes

- **Source : DILA / Légifrance, Licence Ouverte / Open Licence 2.0 (Etalab), https://www.etalab.gouv.fr/licence-ouverte-open-licence/ ; textes redécoupés par article.**
- Code du travail : export JSON public `SocialGouv/legi-data` (données DILA), dépôt mis à jour le 2026-11-20. Seuls les articles en vigueur des thèmes de `THEMES_CODE_DU_TRAVAIL` sont gardés.
- Convention collective nationale des cabinets dentaires (IDCC 1619) : dump complet KALI de la DILA du 2026-11-08. Les archives incrémentales ne sont pas appliquées. `SocialGouv/kali-data` ne contient pas les articles de cette convention.
- Reconstruction : `uv run python scripts/construire_corpus.py` (télécharge dans `data/brut/`, ignoré par git, et écrit `secteurs/cabinet_dentaire/passages.jsonl`).
- Démo et captures du README : `scripts/capturer_demo.py` (rejoue les 5 exemples, sans appel payant).

## Licence

Le code est sous licence MIT (voir [LICENSE](LICENSE)). Les textes officiels restent sous la Licence Ouverte / Open Licence 2.0 d'Etalab (voir [Sources des textes](#sources-des-textes)).
