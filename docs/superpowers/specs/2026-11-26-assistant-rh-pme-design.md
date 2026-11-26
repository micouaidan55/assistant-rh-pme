# Assistant RH pour PME : conception

*26/11/2026. Projet personnel de portfolio. Nom provisoire : « assistant-rh-pme ».*

## 1. Intention

Michael se présente comme **conseiller en IA pour PME**. Son portfolio montre déjà trois agents (factures, emails, relances) qui trient, extraient et contrôlent des données, chacun évalué avec des chiffres. Aucun ne va chercher une réponse dans un ensemble de documents. Ce projet comble ce trou : un **RAG fiable**, qu'un recruteur ou un dirigeant de PME comprend en 30 secondes.

Le message à faire passer : *« Je sais construire un assistant qui répond à partir de vos documents, cite ses sources, dit quand il ne sait pas, et je le prouve par la mesure. »*

**Le cas d'usage.** Le gérant ou la personne RH d'une petite entreprise pose une question de droit du travail en français courant : « Combien de jours de congé pour un mariage ? », « Ma salariée peut-elle refuser des heures supplémentaires ? », « Quel préavis pour une démission après 3 ans ? ». L'assistant répond en citant l'article exact, indique quel texte s'applique quand plusieurs textes en parlent, et refuse de répondre quand la réponse n'est pas dans ses documents.

**Pourquoi ce domaine.** C'est une vraie question de PME. Les textes sont publics et vérifiables. Une erreur coûte cher (prud'hommes), donc la fiabilité saute aux yeux. Michael connaît le terrain : il dirige des centres dentaires et a programmé les règles d'heures et de congés de MAYDO.

## 2. Objectifs, non-objectifs, anti-objectifs

**Objectifs**
- Répondre juste à une question de droit du travail courante, en citant chaque affirmation.
- Indiquer quel texte s'applique quand loi, convention collective et accord d'entreprise se recoupent, en citant la règle qui permet de trancher.
- Refuser proprement (« ce point n'est pas couvert par mes documents ») plutôt que d'inventer.
- Montrer des chiffres : qualité de la recherche, fidélité aux sources, taux de refus correct, coût et temps par question.
- Montrer des arbitrages mesurés : modes de recherche, modèles, avec et sans reclassement.

**Non-objectifs**
- Couvrir tout le droit du travail ou toutes les conventions collectives.
- Gérer des comptes utilisateurs ou une mise en production réelle.
- Calculer une paie ou des indemnités au centime. On cite la règle de calcul, on ne fait pas le calcul.
- Une conversation sur plusieurs tours. Chaque question est traitée seule (V1).

**Anti-objectifs** (le projet est raté même s'il « marche » si…)
- Une réponse fausse présentée avec assurance. Un refus de trop coûte moins cher qu'une erreur sûre d'elle.
- Une citation qui ne dit pas ce que la réponse lui fait dire.
- Une démo qui ressemble au « chat avec vos PDF » de tout le monde, sans chiffres.
- Un texte périmé cité sans sa date de mise à jour.

## 3. Contraintes

- Même façon de faire que les trois agents : Python 3.12, `uv`, SDK `anthropic`, Streamlit, `pytest`, dossier `evals/`, README avec la démarche produit en haut, un GIF et trois captures.
- Les textes viennent de sources officielles (Légifrance, licence ouverte Etalab 2.0). Les documents d'entreprise (règlement intérieur, accord d'entreprise) sont **inventés** et le README le dit.
- Un avertissement visible dans l'interface et le README : information générale, pas un conseil juridique.
- Coût faible : la démo doit tourner sur le compte API personnel de Michael.
- Dépôt GitHub public, comme les trois agents.
- **Démo en ligne, ouverte aux recruteurs** (décision de Michael) : hébergée sur Render comme Voyagile. Conséquences : recherche par sens et reclassement par un service payant léger (Voyage AI), car un modèle local de 2 à 3 Go ne tient pas sur Render gratuit ; plafond de questions par jour pour protéger le compte API ; réponses des 5 questions d'exemple calculées d'avance (gratuites et instantanées). Render gratuit perd ses fichiers au redémarrage : l'index et les vecteurs sont donc versionnés dans le dépôt et chargés au démarrage *(choix de Claude)*.

## 4. Approches envisagées

| | Approche | Ce qu'elle apporte | Ce qu'elle coûte |
|---|---|---|---|
| **A** ✅ | **Assistant RH et droit du travail** (Code du travail + convention collective + documents d'entreprise inventés) | Vraie question de PME, textes vérifiables, enjeu de fiabilité évident, lien avec le vécu de Michael | Avertissement juridique, textes à dater, réponses de référence à vérifier |
| B | « Parlez à vos documents » pour une PME inventée | Ce que les PME achètent | Corpus et questions inventés par l'auteur : évaluation peu crédible, projet très répandu |
| C | Brique RAG dans agent-emails | La suite existante grandit | Le RAG se noie dans un projet déjà riche, peu lisible en entretien |

**Choix de Michael : A.**

**Technique (choix de Claude, à corriger si besoin) :** un pipeline piloté par le code, pas un agent autonome, comme agent-emails. La tâche est bien définie (chercher puis répondre), un pipeline est plus fiable, moins cher et mesurable étape par étape. Un agent qui déciderait seul de ses recherches serait une expérience possible plus tard, pas la base.

## 5. Les documents (corpus)

| Source | Contenu | Pourquoi |
|---|---|---|
| Code du travail (extraits) | Congés payés et congés pour événements familiaux, durée du travail et heures supplémentaires, période d'essai, préavis, rupture conventionnelle, arrêt maladie, travail du dimanche, **articles L2253-1 à L2253-3** (articulation des accords) | Les questions les plus fréquentes en PME, et la règle qui dit quel texte l'emporte |
| Convention collective nationale des cabinets dentaires (IDCC 1619) | Les mêmes thèmes | Terrain connu de Michael, crée de vrais recoupements avec la loi |
| Règlement intérieur inventé | Horaires, absences, procédure disciplinaire | Montre qu'on mélange texte public et document interne |
| Accord d'entreprise inventé | Quelques règles plus ou moins favorables que la convention | Crée volontairement des cas où il faut trancher |

Taille visée : de 300 à 600 articles. Assez pour que la recherche soit un vrai problème, assez peu pour vérifier les réponses à la main.

**Chaque passage garde :** le texte d'origine, le numéro d'article, le titre du texte, le niveau du texte (loi, convention, accord d'entreprise, règlement intérieur), la date de version et le lien Légifrance.

**Point de fiabilité important.** Depuis 2017, la règle n'est pas toujours « le plus favorable au salarié l'emporte ». Selon le thème, c'est la branche, l'accord d'entreprise ou le plus favorable qui prime (articles L2253-1 à L2253-3). L'assistant ne doit pas appliquer une règle simplifiée : il cite ces articles quand il tranche, et dit s'il ne peut pas trancher. C'est un bon argument en entretien : *« le piège classique, je l'ai évité et je le mesure. »*

## 6. Fonctionnement

```
Question ──► Recherche par mots-clés (BM25) ──┐
         └─► Recherche par sens (vecteurs) ───┴─► Fusion ──► Reclassement ──► 8 meilleurs passages
                                                                                     │
                     Réponse + citations ◄── Claude (passages fournis comme sources) ◄┘
                            │
                            └─► Contrôle par le code : chaque phrase a une citation ? sinon refus ou signalement
```

1. **Préparation des documents** (une fois, script) : découpage **par article** (un article = un passage ; un article très long est coupé par alinéas en gardant son numéro). Calcul des vecteurs et de l'index par mots-clés. Stockage local dans un fichier (pas de serveur de base de données).
2. **Recherche hybride** : les deux recherches retournent chacune 30 passages, fusionnés (méthode RRF). Les mots-clés trouvent « L3141-1 » ou « IDCC », le sens trouve « congé mariage » quand le texte dit « événements familiaux ».
3. **Reclassement** : un modèle de reclassement garde les 8 meilleurs. À mesurer : on le garde seulement s'il améliore les résultats.
4. **Réponse** : les passages sont donnés à Claude sous forme de **blocs `search_result` avec citations activées**. L'API renvoie alors des citations attachées au texte de la réponse, qui pointent vers un passage précis. La consigne impose : n'affirmer que ce que disent les passages, indiquer le texte qui s'applique et pourquoi, sinon refuser.
5. **Contrôle par le code** (dans l'esprit d'agent-emails : *le code vérifie, le modèle juge, le code tranche*) : une réponse sans aucune citation est remplacée par un refus. Une phrase factuelle sans citation est signalée dans l'interface.
6. **Refus, deux verrous** : (a) si la meilleure note de recherche est sous un seuil, on ne demande même pas au modèle de répondre ; c'est la note du reclasseur s'il est gardé, sinon la similarité de la recherche par sens. Le seuil est réglé sur le jeu d'évaluation. (b) Sinon, la consigne impose au modèle de refuser quand les passages ne contiennent pas la réponse. *(Choix de Claude.)*

## 7. Évaluation

**Jeu de questions : 80 questions**, écrites avant de régler quoi que ce soit, chacune avec sa réponse de référence et les articles attendus. **Claude rédige un brouillon, Michael valide chaque réponse** (décision de Michael) ; le README le dit honnêtement. Le jeu est validé **avant** d'écrire le pipeline. La relecture humaine d'un échantillon des réponses de l'assistant est aussi faite par Michael.

| Type | Nombre | Exemple |
|---|---|---|
| Réponse dans un seul texte | 40 | « Durée de la période d'essai d'un employé ? » |
| Plusieurs textes à articuler | 15 | La convention et l'accord d'entreprise donnent deux durées différentes |
| Hors corpus (doit refuser) | 15 | « Comment déclarer la TVA ? », un thème de droit du travail non chargé |
| Pièges | 10 | Question mal posée, vocabulaire familier, numéro d'article faux dans la question, tentative de faire dire autre chose aux documents |

Chaque réponse de référence indique si une réponse nette existe. Un « je ne peux pas trancher » compte comme juste seulement si la référence est marquée « incertain » ; sinon il compte comme un refus à tort. *(Choix de Claude.)*

Une partie des questions est réservée (jeu de test) et ne sert qu'à la mesure finale, pour ne pas régler le système sur les réponses.

**Mesures et objectifs**

| Mesure | Objectif |
|---|---|
| Bon article retrouvé dans les 8 passages | ≥ 90 % |
| Réponse correcte (juge Claude + relecture humaine d'un échantillon) | ≥ 85 % |
| Citations qui disent bien ce que la réponse affirme | ≥ 95 % |
| Affirmations sans source | 0 |
| Refus corrects sur les questions hors corpus | ≥ 90 % |
| Refus à tort sur des questions couvertes | ≤ 5 % |
| Conflits de textes bien tranchés | ≥ 80 % |
| Coût moyen par question, avec le modèle retenu à la fin | ≤ 0,03 $ |
| Temps moyen par question | ≤ 10 s |

**Budget des mesures** *(choix de Claude)* : environ 20 $ au total. Les comparaisons de recherche (mots-clés, sens, hybride, reclassement) se mesurent sans appeler Claude, donc gratuitement, sur le seul critère « bon article retrouvé ». Seules 3 configurations complètes passent les 80 questions de bout en bout, avec la consigne mise en cache. Ordre de grandeur avec Opus 5.5 (4 $ / 20 $ par million de jetons) : environ 5 000 jetons d'entrée et 500 de sortie, soit près de 0,03 $ par question, à vérifier à la mesure.

**Expériences à mener et à raconter dans le README**
1. Mots-clés seuls, sens seul, les deux : lequel retrouve le bon article ?
2. Avec ou sans reclassement : le gain vaut-il le coût et le temps ?
3. Modèle de réponse : Claude Opus 5.5 (base), comparé à Claude Sonnet 5.5 et Claude Haiku 5.5. On garde le moins cher qui tient les objectifs de fidélité et de refus. C'est le même type d'arbitrage que « Haiku ou Sonnet pour trier » dans agent-emails.

## 8. Interface (Streamlit)

```
┌─────────────────────────────────────────────────────────────┐
│ Assistant RH · Cabinets dentaires (IDCC 1619)               │
│ ⚠ Information générale, pas un conseil juridique. Textes à  │
│   jour au JJ/MM/AAAA (date du téléchargement).              │
├─────────────────────────────────────────────────────────────┤
│ Votre question : [ Combien de jours pour un mariage ?     ] │
├──────────────────────────────────┬──────────────────────────┤
│ Réponse                          │ Sources                  │
│ 4 jours ouvrables pour le        │ [1] Code du travail      │
│ mariage du salarié [1]. La       │     L3142-4 · version du │
│ convention ne prévoit pas plus   │     … · lien Légifrance  │
│ [2] ; l'accord d'entreprise      │ [2] IDCC 1619 art. …     │
│ accorde 5 jours [3], c'est lui   │ [3] Accord d'entreprise  │
│ qui s'applique car … [4].        │     (document inventé)   │
│                                  │ [4] Code du travail …    │
└──────────────────────────────────┴──────────────────────────┘
 Onglets : Poser une question · Évaluation · Coûts
```

- Cliquer sur une citation montre le passage exact surligné.
- Un refus est affiché clairement, avec ce qui a été cherché.
- Onglet **Évaluation** : les chiffres du tableau ci-dessus et les erreurs commentées.
- Onglet **Coûts** : coût et temps par question.
- 5 questions d'exemple cliquables pour la démo.

## 9. Livrables pour le portfolio

- Dépôt GitHub public, README au format des trois agents : démarche produit en haut (« ce que j'ai fait en tant que product manager »), GIF de 30 secondes, trois captures (une réponse citée, un conflit de textes tranché, un refus), tableau des résultats, expériences.
- La démo du GIF montre dans l'ordre : une réponse simple citée, un conflit de textes tranché, une question hors sujet refusée, l'onglet Évaluation.
- Une ligne pour le CV, un paragraphe pour le document de pitchs, un texte pour LinkedIn et Malt (rédigés à la fin, avec les vrais chiffres).

## 10. Pile technique

- Python 3.12, `uv`, `pytest`, Streamlit : comme les agents existants.
- SDK `anthropic` : blocs `search_result` avec citations pour la réponse ; modèle de base `claude-opus-5-5`.
- Recherche par mots-clés : une bibliothèque BM25 en Python.
- Vecteurs et reclassement : Voyage AI (modèle multilingue et reclasseur), imposé par la démo en ligne. Un modèle local gratuit peut servir de point de comparaison dans les mesures, pas en production.
- Stockage : fichiers locaux (index et vecteurs), pas de base de données à héberger.

## 11. Laissé au constructeur

- La bibliothèque BM25, le format de stockage des vecteurs, le détail de la fusion.
- Le découpage précis des articles très longs.
- Le texte exact de la consigne donnée à Claude.
- La façon de récupérer les textes Légifrance (API officielle ou fichiers téléchargés), du moment que la date de version est gardée. Les textes sont figés à la date du téléchargement *(choix de Claude)*. Un script de mise à jour retélécharge les textes, recalcule l'index et relance l'évaluation.
- L'organisation des dossiers, sur le modèle d'agent-emails.

## 12. Questions encore ouvertes

Aucune qui bloque le plan. Plus tard, une relecture des 15 conflits de textes par un juriste rendrait l'évaluation plus crédible.
