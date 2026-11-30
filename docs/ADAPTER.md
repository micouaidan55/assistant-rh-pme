# Adapter l'assistant à votre entreprise : les étapes, le temps et le coût mesurés

Le moteur ne dépend pas du secteur : la recherche, les deux verrous de refus, les citations et la mesure sont les
mêmes pour un cabinet dentaire et pour une boutique en ligne. Ce qui change tient dans un dossier
`secteurs/<nom>/` : les documents, une fiche (`secteur.yaml`), une consigne, une consigne de juge et un jeu de
questions validées par un humain.

Ce guide suit les étapes réellement faites pour le deuxième secteur, la boutique en ligne inventée « Atelier
Ombrelune » (Code de la consommation, conditions générales de vente et guide interne du service client). Elle a
été construite **avec ce kit**, et chaque étape donne le temps et le coût observés.

**Comment lire les temps.** Ce sont les heures des commits du dépôt (29 et 30/11/2026), pour un travail fait avec
Claude Code : ils mesurent le temps écoulé, pas le temps d'une personne seule. Le temps humain de validation des
questions n'a pas été chronométré ; il s'est étalé sur une soirée et une matinée. Les coûts viennent de
`evals/resultats/budget_v2.json` et des décisions datées (`secteurs/boutique_en_ligne/DECISIONS.md`).

## En bref

| Étape | Temps observé (boutique) | Coût observé | Qui fait quoi |
|---|---|---|---|
| 1. Réunir les documents | ≈ 22 min, étapes 1 et 2 ensemble (22 h 19 → 22 h 41) | 0 $ (textes publics) | vous fournissez vos documents internes |
| 2. Créer le secteur | compris dans l'étape 1, plus la relecture du socle (≈ 5 min) | 0 $ | un développeur remplit la fiche |
| 3. Construire l'index | quelques minutes | ≈ 0,004 $ (Voyage, deux fois) | un script |
| 4. Faire valider les questions | brouillon en ≈ 15 min, validation humaine sur une soirée et une matinée | 0,36 $ (brouillon) | **un humain valide chaque réponse de référence** |
| 5. Calibrer le seuil sur dev | ≈ 1 h (avec les essais de recherche communs aux deux secteurs) | 1,54 $ | un script, puis une décision |
| 6. Mesurer sur test | ≈ 10 min | 0,77 $ | un script, lancé une seule fois |
| 7. Relire le juge | ≈ 25 min | 0 $ | un humain relit 10 réponses |
| 8. Mettre en ligne | quelques minutes | 0,08 $ (5 exemples) | un script, puis un redéploiement |
| **Total** | **≈ 15 h de calendrier, une nuit comprise** | **≈ 2,75 $** | |

Hors de ce total : les mesures facultatives faites pour la démo (articles liés, 1,66 $, non retenus ; page « Ce que
chaque brique apporte », 3,23 $ pour les deux secteurs ensemble, `budget_v2.json` passé de 9,16 $ à 12,39 $).

**La leçon honnête.** La boutique a été montée avec le kit en une quinzaine d'heures de calendrier, nuit comprise,
validation humaine en plus, mais **elle ne tient que 3 objectifs sur 9** sur ses
questions de test (réponse correcte 71 %, 12 sur 17), alors qu'elle faisait 100 % sur ses questions de réglage. Un
nouveau secteur ne se juge pas à ses premières réponses : il se mesure, sur des questions qui n'ont pas servi à le
régler, et il peut demander son propre travail sur la consigne (voir l'étape 6). Le kit fait gagner du temps sur
la plomberie ; il ne garantit pas la qualité.

## 1. Réunir les documents

Il faut trois sortes de textes :
- **les textes officiels** du domaine. Code du travail : export public `SocialGouv/legi-data`. Autres codes (Code
  de la consommation pour la boutique) : archive LEGI de la DILA (`Freemium_legi_global_…tar.gz`, environ 1,2 Go,
  lue en flux : seuls les fichiers du code sont extraits). Conventions collectives : dump KALI de la DILA ;
- **vos documents internes**, en Markdown, un article par titre (`## Article 4`) : règlement intérieur, accord
  d'entreprise, CGV, guide interne… Pour la démo, ils sont inventés et le disent dans leur titre ;
- **la liste des recoupements** entre textes (`documents/RECOUPEMENTS.md` à la boutique) : où une clause interne
  contredit la loi, et quel texte l'emporte. Elle sert à écrire le socle, les questions de conflit et la consigne
  du juge.

Boutique : 118 articles du Code de la consommation (thèmes choisis : contrats à distance, rétractation, livraison,
garantie légale, clauses abusives…), 19 articles de CGV et 17 du guide, soit 154 passages. Les numéros d'articles
ont été relus dans le texte en vigueur : deux pistes de la conception étaient fausses (le transfert des risques est
à L216-2, pas à L216-4 ; l'ancien article qui réputait « non écrite » une clause écartant la garantie n'existe
plus).

## 2. Créer le secteur

```bash
uv run python scripts/nouveau_secteur.py boutique_en_ligne
```

Le script copie `secteurs/_modele/` : une fiche commentée (`secteur.yaml`), une consigne, une consigne de juge et
un jeu de questions vide. À remplir :
- `sources` : d'où viennent les passages (quatre types : `legi`, `legi_dila`, `kali`, `document`) ;
- `niveaux` : les niveaux de textes et leur libellé (loi, CGV, document interne…) ;
- `socle` : les articles qui disent quel texte l'emporte, ajoutés quand les passages trouvés mêlent plusieurs
  niveaux. Boutique : 7 passages (contrats à distance d'ordre public L221-29, clauses abusives L212-1 et L241-1,
  garantie commerciale qui s'ajoute L217-21, L242-3, L121-18, et l'article 1 des CGV qui les fait primer sur le
  guide) ;
- `consigne.md` et `juge.md` : la règle de priorité du domaine (à la boutique : la loi d'ordre public l'emporte sur
  les CGV, les CGV sur le guide) ;
- `exemples`, `message_refus` et, facultatif, `placeholder` (texte grisé du champ de question) pour la démo.

Boutique : kit prêt à 22 h 19, secteur créé à 22 h 41 (documents inventés compris), socle relu et complété à
22 h 46.

## 3. Construire le corpus et l'index

```bash
uv run python scripts/construire_corpus.py --secteur boutique_en_ligne
uv run python scripts/construire_index.py --secteur boutique_en_ligne
```

Le premier script télécharge les textes dans `data/brut/` (ignoré par git), garde les articles en vigueur des
thèmes choisis et écrit `passages.jsonl` ; le second construit l'index par mots-clés (BM25) et les vecteurs
(Voyage `voyage-4`). Boutique : environ 0,002 $ de vecteurs, payé deux fois (l'index a été refait après le
changement des titres des documents).

## 4. Faire écrire, puis valider les questions

```bash
uv run python scripts/brouillon_questions.py --secteur boutique_en_ligne --n 70
```

Claude lit les passages et propose des questions avec leur réponse de référence et les articles attendus, dans
`questions_brouillon.yaml`, toutes marquées `valide_par_michael: false`. **La mesure refuse de tourner tant
qu'une question n'est pas validée** : un humain relit chaque référence, corrige, puis la copie dans
`questions.yaml`.

Boutique : 70 questions proposées (0,36 $, un appel à Claude Opus 5.5, 22 h 58), 60 gardées et corrigées après
relecture (23 h 05), validées par Michael le lendemain (11 h 47). Répartition : 25 simples, 15 conflits, 10 hors
sujet, 10 pièges ; **40 de réglage (dev), 20 de test**. Le test ne sert qu'à la mesure finale.

C'est l'étape qui demande le plus de temps humain, et celle qui rend la mesure crédible : sans réponses de
référence validées, le juge n'a rien à quoi comparer.

## 5. Calibrer le seuil de refus sur dev

```bash
uv run python evals/run_complet.py passer --secteur boutique_en_ligne --config sonnet_low --jeu dev --seuil 0 --essai sans_seuil
uv run python evals/run_complet.py calibrer --secteur boutique_en_ligne --config sonnet_low --essai sans_seuil
```

Le passage sans seuil montre ce que le modèle refuse seul ; `calibrer` cherche le seuil le plus bas qui refuse les
questions hors sujet sans dépasser, en refus à tort, la plus haute des deux limites : 5 %, ou le taux de refus à
tort que le modèle atteint déjà seul sans seuil (`evals/metriques.py`) ; le seuil ne fait jamais pire que sans seuil.
Boutique : 1,54 $ (40 questions, assistant et juge). Le modèle
refusait déjà seul les 9 questions à refuser : le calcul rendait 0, et le seuil a été fixé à 0,585 comme filet de
sécurité, sans effet sur dev (aucune question couverte n'a une note plus basse). Sur dev : réponse correcte 100 %,
refus à tort 0 %, conflits 90 %.

## 6. Mesurer sur test, une seule fois

```bash
uv run python evals/run_complet.py passer --secteur boutique_en_ligne --config sonnet_low --jeu test
```

Boutique : 0,77 $ (20 questions, assistant et juge), environ 10 minutes entre le calibrage (12 h 44) et la mesure
test (12 h 54). Résultat : **3 objectifs sur 9**.

| Mesure | Objectif | Boutique, test | Effectif |
|---|---|---|---|
| Bon article retrouvé | ≥ 90 % | 65 % ✗ | 11 sur 17 |
| Réponse correcte | ≥ 85 % | 71 % ✗ | 12 sur 17 |
| Citations fidèles | ≥ 95 % | 92 % ✗ | 70 sur 76 |
| Affirmations sans source | 0 | 19 ✗ | dans 13 réponses |
| Refus corrects | ≥ 90 % | 100 % | 3 sur 3 |
| Refus à tort | ≤ 5 % | 12 % ✗ | 2 sur 17 |
| Conflits bien tranchés | ≥ 80 % | 60 % ✗ | 3 sur 5 |
| Coût moyen par question | ≤ 0,03 $ | 0,0211 $ | 17 appels |
| Temps moyen | ≤ 10 s | 4,5 s | 17 appels |

**Ce que la mesure a appris.** Les 5 réponses fausses ont un point commun : l'article de loi qui tranche manque
dans les passages, et le modèle, prudent, applique alors la clause des CGV au lieu de la loi (« 7 jours à compter
de la commande » au lieu des 14 jours de L221-18), ou dit qu'il ne peut pas trancher. Une piste a été essayée sur
dev seulement : ajouter, quand une clause des CGV est retenue, l'article de loi qui la gouverne (« articles liés »,
1,66 $, deux essais). La recherche progresse (bon article retrouvé 68 % → 77 % sur dev), mais les réponses
reculent (100 % → 94 %) : même avec le bon article sous les yeux, le modèle n'ose pas écarter la clause. Ce n'est
pas retenu, et le test n'a pas été relancé. **La piste suivante est la consigne propre à la boutique**, qui doit
dire plus nettement qu'une clause contraire à une loi d'ordre public ne s'applique pas. Le mécanisme des articles
liés reste disponible dans la fiche (`articles_lies`, facultatif).

En pratique : prévoyez, après la première mesure, du temps pour lire les erreurs une à une et travailler la
consigne du secteur, puis une nouvelle série de questions de test si vous changez le moteur après avoir vu
celles-ci.

## 7. Relire le juge

```bash
uv run python evals/run_complet.py relecture --secteur boutique_en_ligne --config sonnet_low --jeu test
```

Le script tire 10 réponses au hasard et les écrit avec la référence, les citations et le verdict du juge ; un
humain les lit une à une et dit s'il est d'accord avec ce verdict.
Boutique : **10 accords sur 10** (dont 5 réponses jugées fausses), relecture finie à 13 h 20.

## 8. Mettre en ligne

```bash
uv run python scripts/precalculer_exemples.py --secteur boutique_en_ligne
```

Les 5 exemples de la démo sont calculés une fois, avec leur trace « Sous le capot », et servis sans appel payant.
Boutique : 0,08 $. Le secteur apparaît alors dans le sélecteur de l'interface ; ses onglets Évaluation, Coûts et
« Ce que chaque brique apporte » lisent les fichiers de `secteurs/<nom>/resultats/`. Le dépôt se redéploie sur
Render (`render.yaml`).

## Ce qu'il faut pour un vrai client

- **Des documents réels** : plus longs et moins nets que des documents inventés.
- **Une personne du métier** pour valider les réponses de référence (pour la démo, c'est moi, pas un juriste).
- **Des clés API dédiées** avec une limite de dépense mensuelle (Anthropic et Voyage AI).
- **Un budget de mesure** : environ 3 $ pour un secteur de 60 questions, plus les essais de réglage.
- **Du temps après la première mesure** : c'est là que se voient les vrais défauts du secteur.
