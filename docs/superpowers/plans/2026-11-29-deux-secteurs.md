# Version 2 : un moteur RAG, deux secteurs — plan d'implémentation

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** rendre le moteur indépendant du secteur, ajouter le secteur « boutique en ligne », le volet « Sous le
capot », la page « Ce que chaque brique apporte », le kit d'adaptation, et corriger les deux objectifs manqués.

**Architecture:** tout ce qui est propre à un secteur passe dans `secteurs/<nom>/` (fiche `secteur.yaml`,
consigne, documents, questions, index, exemples, résultats) et est lu par un objet `Secteur`. Le pipeline, la
recherche, les évaluations et l'interface reçoivent un `Secteur` au lieu de lire `config.py` et `data/`. Chaque
réponse porte une `Trace` de son calcul.

**Tech Stack:** Python 3.12, uv, pytest, pydantic, anthropic 2.14.0, voyageai 0.6.0, Streamlit, PyYAML (déjà
utilisé par `evals/jeu.py`).

**Spec:** `docs/superpowers/specs/2026-11-29-deux-secteurs-design.md` (v2) ; v1 :
`docs/superpowers/specs/2026-11-26-assistant-rh-pme-design.md`.

## Global Constraints

- Tout en français : code, messages, commits, README. Commits terminés par
  `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- Ne jamais pousser (`git push`) ni redéployer sans l'accord explicite de Michael. Avant tout commit : lancer
  `uv run pytest -q` **seul**, garder son code retour, ne committer que s'il vaut 0 (pas de `| tail`).
- Aucune clé dans le dépôt ni dans la sortie ; `.env` hors git.
- Le nom du dépôt (`assistant-rh-pme`), le paquet `assistant_rh` et l'adresse https://assistant-rh-pme.onrender.com
  ne changent pas.
- Modèles : `MODELE_RETENU = claude-sonnet-5-5`, effort `low`, juge `claude-opus-5-5` ; Voyage `voyage-4`,
  `rerank-2.5`. `NB_PASSAGES = 8`, union 100 (sens) + 10 (mots-clés) restent les réglages communs.
- Budget des mesures v2 : **10 à 15 $, plafond dur 20 $**, suivi dans un nouveau fichier
  `evals/resultats/budget_v2.json` (le `budget.json` de la v1, 8,03 $ dépensés, n'est pas touché). Au-delà de
  15 $ cumulés, s'arrêter et demander à Michael.
- Seuils et réglages calibrés sur **dev** seulement ; **test** uniquement pour les mesures finales (tâche 10) et
  la page des briques (tâche 11).
- Les questions de la boutique ne servent à aucune mesure tant que `valide_par_michael` n'est pas vrai pour
  toutes (`charger_jeu(..., exiger_validation=True)`).
- Documents de la boutique marqués `invente=True` et « boutique inventée pour la démo » dans leur titre.
- Avertissement « Information générale, pas un conseil juridique. Textes à jour au {date}. » affiché pour les
  deux secteurs.
- Plafond de questions libres : `PLAFOND_QUESTIONS_JOUR = 100`, **un seul compteur pour les deux secteurs**.
- Non-régression dentaire (tâche 10) : sur test, les 7 objectifs tenus en v1 restent tenus et aucune mesure ne
  recule de plus d'une question.

## Review Focus

1. Changer de secteur en cours de visite : la réponse affichée, les sources et les exemples doivent suivre le
   secteur choisi ; un exemple du secteur B ne doit jamais être servi avec l'assistant du secteur A.
2. `exemples.json` ancien (v1, sans `trace`) : l'application ne plante pas, « Sous le capot » dit « détail non
   disponible pour cette réponse ».
3. Refus avant appel : la trace montre les étapes de recherche, dit « pas d'appel au modèle », coût 0 $.
4. Fiche secteur incohérente (identifiant du socle absent des passages, niveau inconnu, fichier manquant) :
   erreur claire au chargement, jamais un socle silencieusement vide.
5. Plafond atteint sur un secteur : la question libre est aussi bloquée sur l'autre (compteur commun).

Chaque point a son test dans la tâche qui possède le code (tâches 1, 2 et 3).

---

### Task 1: Le secteur comme dossier, le dentaire déplacé sans changer de comportement

**Files:**
- Create: `src/assistant_rh/secteur.py`, `secteurs/cabinet_dentaire/secteur.yaml`,
  `secteurs/cabinet_dentaire/consigne.md`, `secteurs/cabinet_dentaire/juge.md`, `tests/test_secteur.py`
- Move (git mv) : `data/passages.jsonl`, `data/index/`, `data/exemples.json`, `data/entreprise/` →
  `secteurs/cabinet_dentaire/{passages.jsonl,index/,exemples.json,documents/}` ; `evals/questions.yaml`,
  `evals/questions_a_valider.md`, `evals/relecture_michael.md`, `evals/RESULTATS.md`, `evals/DECISIONS.md`,
  `evals/resultats/` → `secteurs/cabinet_dentaire/` (mêmes noms, `resultats/` gardé). `data/brut/` reste où il est.
- Modify: `src/assistant_rh/config.py` (retirer `SOCLE_HIERARCHIE`, `SEUILS`, chemins `PASSAGES_JSONL`,
  `INDEX_DIR` ; ajouter `SECTEURS_DIR = RACINE / "secteurs"`, `SECTEUR_DEFAUT = "cabinet_dentaire"`),
  `src/assistant_rh/modeles.py`, `src/assistant_rh/pipeline.py`, `src/assistant_rh/reponse/consigne.py`,
  `src/assistant_rh/reponse/generation.py`, `src/assistant_rh/corpus/entreprise.py`, `evals/juge.py`,
  `evals/run_complet.py`, `evals/run_recherche.py`, `evals/exporter_pour_validation.py`, tous les `scripts/*.py`,
  `app/*.py`, `render.yaml` si un chemin y figure, tests existants.

**Interfaces:**
- Produces:
  ```python
  Niveau = Literal["loi", "convention", "accord_entreprise", "reglement_interieur", "contrat", "document_interne"]

  class Secteur(BaseModel):            # src/assistant_rh/secteur.py
      nom: str                         # nom du dossier
      titre: str                       # « Cabinet dentaire · RH »
      description: str                 # une phrase pour l'interface
      niveaux: dict[Niveau, str]       # niveau -> libellé affiché
      socle: list[str]                 # ids de passages
      seuils: dict[str, float]         # {"reclasseur": 0.5636}
      exemples: list[str]              # 5 questions
      dossier: Path
      consigne: str                    # consigne.md, {BALISE_REFUS} remplacé
      message_refus: str
      consigne_juge: str               # juge.md : règles de priorité du secteur pour le juge
      # propriétés : passages_jsonl, index_dir, exemples_json, questions_yaml, resultats_dir, resultats_md

  def charger_secteur(nom: str, racine: Path = SECTEURS_DIR) -> Secteur
  def secteurs_disponibles(racine: Path = SECTEURS_DIR) -> list[str]   # dossiers avec secteur.yaml, triés
  def verifier_secteur(s: Secteur, passages: list[Passage]) -> None     # ValueError si socle/niveau incohérent
  def charger_assistant(secteur: Secteur) -> Assistant                  # pipeline.py
  def generer(question, notes, modele, client, *, consigne: str, effort: str) -> ResultatGeneration
  def consigne_juge(secteur: Secteur) -> str                            # evals/juge.py : partie commune + secteur
  ```
- `secteur.yaml` du dentaire : `titre: "Cabinet dentaire · RH"`, `socle: [CT:L2253-1, CT:L2253-2, CT:L2253-3,
  CT:L1321-3]`, `seuils: {reclasseur: 0.5636}`, les 5 `EXEMPLES` actuels de `app/exemples.py`, `message_refus`
  = `MESSAGE_REFUS` actuel mot pour mot. `consigne.md` = `CONSIGNE` actuelle mot pour mot (avec
  `{BALISE_REFUS}`). `juge.md` = le paragraphe « Hiérarchie des normes à appliquer… » actuel de `evals/juge.py`.
- Tous les scripts et `evals/*.py` prennent `--secteur` (défaut `SECTEUR_DEFAUT`).
- `CODES_ENTREPRISE` de `entreprise.py` gagne `"contrat": "CGV"` et `"document_interne": "GUIDE"`.

- [ ] **Step 1: Write the failing tests** in `tests/test_secteur.py`:
  - `test_charge_le_dentaire` : `s = charger_secteur("cabinet_dentaire")` ; `s.seuils == {"reclasseur": 0.5636}` ;
    `s.socle[0] == "CT:L2253-1"` ; `"[REFUS]" in s.consigne and "{" not in s.consigne` ;
    `s.passages_jsonl.exists()`.
  - `test_consigne_identique_a_la_v1` : `s.consigne` égale au texte de `CONSIGNE` lu dans
    `git show c47f60b:src/assistant_rh/reponse/consigne.py` (copier ce texte dans une fixture
    `tests/fixtures/consigne_v1.txt` à cette étape).
  - `test_socle_absent_leve_une_erreur` (Review Focus 4) : fiche écrite dans `tmp_path` avec
    `socle: ["CT:INEXISTANT"]` → `verifier_secteur` lève `ValueError` dont le message contient `CT:INEXISTANT`.
  - `test_niveau_inconnu_leve_une_erreur` : `niveaux: {"decret": "Décret"}` → `ValidationError` au chargement.
  - `test_fichier_manquant` : dossier sans `consigne.md` → `FileNotFoundError` nommant le fichier.
  - `test_secteurs_disponibles` : `["cabinet_dentaire"]` (la boutique viendra à la tâche 5).
- [ ] **Step 2:** `uv run pytest tests/test_secteur.py -q` → FAIL (module absent).
- [ ] **Step 3:** écrire `secteur.py`, créer le dossier `secteurs/cabinet_dentaire/` (git mv), brancher
  pipeline, génération, juge, évaluations, scripts et application sur `Secteur`. `app/main.py` utilise
  `charger_secteur(SECTEUR_DEFAUT)` (le sélecteur vient à la tâche 3). `ASSISTANT_RH_EXEMPLES` reste prioritaire
  sur `secteur.exemples_json`.
- [ ] **Step 4:** `uv run pytest -q` → tout passe (249 tests + nouveaux).
- [ ] **Step 5: Non-régression de la recherche (gratuite, caches Voyage).**
  `uv run python evals/run_recherche.py --secteur cabinet_dentaire --jeu tous --essai deplacement` puis
  comparer, question par question, les ids retenus avec ceux de
  `secteurs/cabinet_dentaire/resultats/recherche_2026-11-26_retenu.json`. Attendu : identiques sur les 80
  questions. Si `evals/.cache` manque une entrée, l'appel Voyage coûte moins de 0,01 $.
- [ ] **Step 6: Non-régression de la réponse (gratuite, cache des réponses).**
  `uv run python evals/run_complet.py passer --secteur cabinet_dentaire --config sonnet_low --jeu test --seuil 0.5636`
  → `budget_v2.json` reste à 0 $ (tout vient du cache, car consigne et passages sont identiques) et les mesures
  égalent celles de v1. Si un appel est payé, c'est que la consigne ou les passages ont changé : corriger avant
  de continuer.
- [ ] **Step 7:** `uv run streamlit run app/main.py` en local : un exemple et l'onglet Évaluation s'affichent.
- [ ] **Step 8: Commit** `refactor: un dossier par secteur, le cabinet dentaire déplacé sans changement`.

### Task 2: La trace « Sous le capot » dans chaque réponse

**Files:**
- Modify: `src/assistant_rh/modeles.py`, `src/assistant_rh/recherche/hybride.py`, `src/assistant_rh/pipeline.py`,
  `src/assistant_rh/reponse/generation.py`
- Test: `tests/test_trace.py`

**Interfaces:**
- Produces (dans `modeles.py`) :
  ```python
  class EtapeNotee(BaseModel):
      passage_id: str
      titre: str            # titre court affichable (« Code du travail L3142-4 »)
      note: float

  class Trace(BaseModel):
      motscles: list[EtapeNotee]          # les NB_CANDIDATS_MOTSCLES meilleurs BM25
      sens: list[EtapeNotee]              # les 10 meilleurs par cosinus
      nb_candidats_reclassement: int
      reclasses: list[EtapeNotee]         # les 8 retenus
      seuil: float | None
      note_max: float | None
      refus_avant_appel: bool
      socle_ajoute: list[str]             # ids ajoutés, vide si aucun
      raison_socle: str | None            # « passages de 2 niveaux : loi, accord_entreprise »
      appel_modele: bool
      consigne: str | None                # texte exact envoyé (None si pas d'appel)
      passages_envoyes: list[str]         # titres des blocs search_result, dans l'ordre
      nb_citations: int
      phrases_sans_source: int
      cout_claude_usd: float
      duree_recherche_s: float
      duree_modele_s: float

  class Reponse(...):
      trace: Trace | None = None          # None pour les anciens exemples (v1)
  ```
- `Recherche.rechercher_detaille(question, mode, k=NB_PASSAGES) -> tuple[list[PassageNote], DetailRecherche]`
  (`DetailRecherche` = les champs de recherche de `Trace`) ; `rechercher` garde sa signature et son résultat.
- `Assistant.repondre` remplit `Reponse.trace` dans tous les cas (réponse, refus avant appel, refus après appel).

- [ ] **Step 1: Write the failing tests** (`tests/test_trace.py`, faux index et faux client de `tests/faux.py`) :
  - `test_trace_reponse` : `r.trace.appel_modele is True`, `len(r.trace.reclasses) == 8`,
    `r.trace.consigne == secteur.consigne`, `r.trace.nb_citations == len(r.citations)`.
  - `test_trace_refus_avant_appel` (Review Focus 3) : seuil 0.99 → `r.refus`,
    `r.trace.refus_avant_appel is True`, `r.trace.appel_modele is False`, `r.trace.consigne is None`,
    `r.trace.cout_claude_usd == 0.0`, `r.trace.motscles` non vide.
  - `test_trace_socle` : passages de deux niveaux → `r.trace.socle_ajoute == secteur.socle` (moins les déjà
    retenus) et `"2 niveaux" in r.trace.raison_socle`.
  - `test_rechercher_inchange` : `rechercher(q, mode)` == `rechercher_detaille(q, mode)[0]`.
  - `test_reponse_v1_sans_trace` : `Reponse.model_validate(<json v1 sans clé trace>)` → `trace is None`.
- [ ] **Step 2:** `uv run pytest tests/test_trace.py -q` → FAIL.
- [ ] **Step 3:** implémenter ; la trace ne contient jamais de variable d'environnement.
- [ ] **Step 4:** `uv run pytest -q` → PASS.
- [ ] **Step 5: Commit** `feat: chaque réponse garde la trace de son calcul (sous le capot)`.

### Task 3: Interface : sélecteur de secteur et volet « Sous le capot »

**Files:**
- Modify: `app/main.py`, `app/affichage.py`, `app/exemples.py`, `app/resultats.py`
- Create: `app/sous_le_capot.py`
- Test: `tests/test_app.py`, `tests/test_sous_le_capot.py`

**Interfaces:**
- Consumes: `secteurs_disponibles()`, `charger_secteur()`, `charger_assistant(secteur)`, `Reponse.trace`.
- Produces: `afficher_sous_le_capot(reponse: Reponse) -> None` ; `textes_etapes(trace: Trace) -> list[tuple[str, str]]`
  (titre, phrase simple + chiffres) pour les 7 étapes de la conception (section 7), testable sans Streamlit.
- Titre de la page : « Un RAG fiable, deux secteurs ». Sélecteur `st.radio` horizontal (clé `secteur`) avec
  `Secteur.titre` ; le choix change exemples, sources, avertissement (date des textes du secteur), onglet
  Évaluation. `st.cache_resource` par nom de secteur. Une réponse affichée est gardée dans `session_state`
  avec le nom du secteur qui l'a produite et effacée au changement de secteur.
- Phrases simples des étapes (exactes) :
  1. « On cherche d'abord les mots exacts de la question (numéros d'articles, termes précis). »
  2. « En parallèle, on cherche les passages qui ont le même sens, même avec d'autres mots. »
  3. « Un second modèle relit les candidats et garde les 8 plus utiles. Si même le meilleur est trop loin de la question, on refuse sans appeler Claude. »
  4. « Quand les passages viennent de textes de niveaux différents, on ajoute les articles qui disent lequel l'emporte. »
  5. « Voici exactement ce que Claude a reçu : la consigne et les passages, rien d'autre. »
  6. « Le code vérifie ensuite la réponse : chaque phrase importante doit citer un passage. »
  7. « Ce que la réponse a coûté et le temps qu'elle a pris. »

- [ ] **Step 1: Write the failing tests:**
  - `test_textes_etapes_sept_etapes` : 7 entrées, la 3e contient `f"{trace.seuil:.2f}"`.
  - `test_textes_etapes_refus` : refus avant appel → l'étape 5 dit « Pas d'appel à Claude ».
  - `test_selecteur_deux_secteurs` (AppTest, deux secteurs de test dans `tmp_path` via une variable
    `ASSISTANT_RH_SECTEURS`) : `at.radio(key="secteur").options` == les deux titres.
  - `test_changer_de_secteur_change_les_exemples` (Review Focus 1) : choisir B → les 5 boutons sont ceux de B ;
    cliquer un exemple de A puis passer à B → plus aucune réponse affichée.
  - `test_exemple_sans_trace` (Review Focus 2) : exemples v1 → pas d'exception, texte « détail non disponible
    pour cette réponse ».
  - `test_plafond_commun` (Review Focus 5) : compteur à 100 → question libre bloquée sur A **et** sur B.
- [ ] **Step 2:** `uv run pytest tests/test_app.py tests/test_sous_le_capot.py -q` → FAIL.
- [ ] **Step 3:** implémenter (`ASSISTANT_RH_SECTEURS` remplace `SECTEURS_DIR` pour les tests).
- [ ] **Step 4:** `uv run pytest -q` → PASS ; vérification dans le navigateur intégré (preview `assistant-rh`
  de `agent-emails/.claude/launch.json`) : volet replié, lisible, aucune erreur console.
- [ ] **Step 5: Commit** `feat: sélecteur de secteur et volet sous le capot`.

### Task 4: Kit d'adaptation : créer un secteur, brouillon de questions

**Files:**
- Create: `scripts/nouveau_secteur.py`, `scripts/brouillon_questions.py`, `secteurs/_modele/` (fiche, consigne,
  juge, questions commentés), `tests/test_kit.py`
- Modify: `scripts/construire_corpus.py` (lit la liste des sources dans `secteur.yaml`, clé `sources`)

**Interfaces:**
- `nouveau_secteur(nom: str, racine: Path = SECTEURS_DIR) -> Path` : copie `secteurs/_modele/` ; refuse un nom
  existant ou hors `[a-z0-9_]+`. `secteurs_disponibles()` ignore les dossiers commençant par `_`.
- `brouillon(secteur: Secteur, client, n: int, modele: str = MODELE_BASE) -> list[dict]` : un appel Claude en
  sortie structurée (`output_config.format`, comme `evals/juge.py`) qui reçoit les passages du secteur et rend
  des questions au format de `questions.yaml`, chacune avec `valide_par_michael: false` et
  `articles_attendus` limités à des ids existants (les autres sont retirés et signalés). Écrit
  `questions_brouillon.yaml`, jamais `questions.yaml`.
- Clé `sources` de `secteur.yaml` : liste de `{type: legi|kali|document, ...}` ; le dentaire décrit ses trois
  sources actuelles, et `construire_corpus.py --secteur cabinet_dentaire` redonne un `passages.jsonl` identique
  (même contenu octet pour octet).

- [ ] **Step 1: Write the failing tests:** `test_nouveau_secteur_cree_le_dossier`, `test_nouveau_secteur_refuse_existant`,
  `test_modele_ignore_par_secteurs_disponibles`, `test_brouillon_jamais_valide` (faux client : toutes les
  questions ont `valide_par_michael is False`), `test_brouillon_retire_ids_inconnus`,
  `test_mesure_refuse_brouillon` (`charger_jeu(brouillon, exiger_validation=True)` lève `ValueError`).
- [ ] **Step 2:** FAIL. **Step 3:** implémenter. **Step 4:** `uv run pytest -q` → PASS, et
  `uv run python scripts/construire_corpus.py --secteur cabinet_dentaire` puis `git diff --stat` → aucun changement
  de `passages.jsonl`.
- [ ] **Step 5: Commit** `feat: kit d'adaptation (nouveau secteur, brouillon de questions)`.

### Task 5: Le secteur boutique : textes, documents inventés, index

**Files:**
- Create (avec `scripts/nouveau_secteur.py boutique_en_ligne`) : `secteurs/boutique_en_ligne/` complet ;
  `documents/cgv.md`, `documents/guide_service_client.md`, `documents/RECOUPEMENTS.md` ;
  `src/assistant_rh/corpus/legi.py` (+ `tests/test_legi.py`)
- Modify: `src/assistant_rh/corpus/dila.py` si l'extraction LEGI le demande

**Interfaces:**
- `extraire_code(archive: Path, legitext: str, destination: Path) -> int` et
  `importer_code(source: Path, code_texte: str, titre: str, themes: dict[str, list[str]], date_version: date) -> list[Passage]`
  (même logique de thèmes et de plages que `THEMES_CODE_DU_TRAVAIL`). Code de la consommation :
  `LEGITEXT000006069565` ; il n'est pas dans SocialGouv legi-data (vérifié le 29/11) : prendre l'archive
  « Freemium_legi_global » de https://echanges.dila.gouv.fr/OPENDATA/LEGI/ (même méthode sûre que
  `dila.py` : lecture en flux, n'extraire que ce texte, rien exécuté). Si l'archive est inutilisable, s'arrêter
  et le dire (ne pas recopier les articles à la main).
- Préfixe d'id : `CC:` (Code de la consommation), `CGV:Article N`, `GUIDE:Article N`. Niveaux : `loi`,
  `contrat`, `document_interne`. 150 à 300 passages au total.
- Thèmes à couvrir (choisir les articles d'après les textes) : information précontractuelle (L221-5 et
  suivants), rétractation (L221-18 à L221-28, dont les exceptions dont biens sur mesure), livraison et retard
  (L216-1 à L216-6), transfert des risques (L216-4), garantie légale de conformité (L217-3 et suivants),
  garantie commerciale (L217-21 et suivants, numéros à vérifier), clauses abusives (L212-1, R212-1, R212-2,
  L241-1), articles d'ordre public des sections retenues.
- **Nom de la boutique** : chercher sur le web « Maison Lumen » luminaires ; si une vraie boutique ou marque le
  porte, prendre un autre nom clairement inventé et le noter dans `DECISIONS.md` du secteur.
- CGV et guide : format `## Article N : titre`, 10 à 20 articles chacun ; au moins **15 conflits voulus**
  listés dans `RECOUPEMENTS.md` (texte en jeu, ce que dit chaque texte, règle qui tranche, article de loi),
  dont : rétractation 7 jours (contre 14), remboursement « sous 30 jours » (contre 14), frais de retour à la
  charge du client non annoncés, garantie légale remplacée par une garantie commerciale d'un an, clause
  d'exclusion de responsabilité en cas de retard, luminaires sur mesure non rétractables (clause conforme).
- `secteur.yaml` : titre « Boutique en ligne · service client », socle choisi d'après les textes (articles
  d'ordre public et L241-1), seuil provisoire = celui du dentaire (recalibré tâche 10), 5 exemples (un simple,
  un conflit CGV/loi, un hors sujet, un familier, un article faux). `consigne.md` et `juge.md` adaptés :
  interdire « le plus favorable l'emporte toujours » et « les CGV s'appliquent toujours ».

- [ ] **Step 1: Write the failing tests** `tests/test_legi.py` (petit extrait XML dans `tests/fixtures/legi/`) :
  `test_importer_code_garde_les_themes`, `test_importer_code_date_et_lien` (date de version et URL Légifrance
  sur chaque passage), `test_extraire_code_ignore_chemins_dangereux` (comme `test_dila.py`).
- [ ] **Step 2:** FAIL. **Step 3:** implémenter, écrire les documents, construire :
  `uv run python scripts/construire_corpus.py --secteur boutique_en_ligne` puis
  `uv run python scripts/construire_index.py --secteur boutique_en_ligne`.
- [ ] **Step 4:** `uv run pytest -q` → PASS ; `verifier_secteur` passe ; `secteurs_disponibles()` ==
  `["boutique_en_ligne", "cabinet_dentaire"]` (mettre à jour `test_secteurs_disponibles`).
- [ ] **Step 5: Commit** `feat: secteur boutique en ligne (Code de la consommation, CGV et guide inventés)`.

### Task 6: Les 60 questions de la boutique — validation par Michael

**Files:** `secteurs/boutique_en_ligne/questions.yaml`, `questions_a_valider.md`

- [ ] **Step 1:** `uv run python scripts/brouillon_questions.py --secteur boutique_en_ligne --n 70` (≤ 1 $),
  puis relire et compléter à la main pour obtenir exactement : simple 25, conflit 15 (un par recoupement),
  hors corpus 10, pièges 10 ; environ un tiers en test, réparti par type ; références vérifiées contre les
  passages. Écrire `questions.yaml`.
- [ ] **Step 2:** `uv run python evals/exporter_pour_validation.py --secteur boutique_en_ligne` →
  `questions_a_valider.md`. Commit `eval: brouillon des 60 questions de la boutique`.
- [ ] **Step 3: ARRÊT — Michael valide les 60 questions.** Appliquer ses corrections, passer
  `valide_par_michael: true`, re-exporter, commit `eval: 60 questions de la boutique validées par Michael`.

### Task 7: Améliorer « bon article retrouvé » (dev seulement)

**Files:** `src/assistant_rh/recherche/*`, `src/assistant_rh/config.py`, `scripts/construire_index.py`,
`secteurs/*/resultats/recherche_*.json|md`, `secteurs/cabinet_dentaire/DECISIONS.md`

- [ ] **Step 1:** référence : `run_recherche.py --jeu dev --essai v2_base` sur les deux secteurs.
- [ ] **Step 2:** essais, un par ligne dans un tableau `DECISIONS.md` (essai, dev dentaire, dev boutique) :
  au minimum (a) préfixer chaque passage de son contexte (titre du texte, intitulé de la section ou du
  chapitre) avant vecteurs et reclassement ; (b) plus de candidats mots-clés (10 → 20, 30) ; (c) reformuler la
  question par Haiku avant la recherche par mots-clés. Chaque nouvelle option est un paramètre de `config.py`
  avec un test unitaire de son effet (par exemple `test_texte_a_vectoriser_avec_contexte`).
- [ ] **Step 3:** retenir l'essai qui gagne sur dev **dans les deux secteurs** sans en dégrader aucun ; une
  option qui aide l'un et dégrade l'autre n'est pas gardée. Reconstruire les index si (a) est retenu (Voyage,
  < 0,50 $).
- [ ] **Step 4:** `uv run pytest -q` → PASS. Commit `feat: recherche améliorée (…essai retenu…)`.

### Task 8: Réduire les affirmations sans source (dev seulement, ≤ 4 $)

**Files:** `secteurs/*/consigne.md`, `src/assistant_rh/reponse/controle.py`, `tests/test_controle.py`,
`secteurs/cabinet_dentaire/DECISIONS.md`

- [ ] **Step 1:** ajouter aux deux consignes la même règle : « Chaque phrase qui donne une durée, un délai, un
  montant ou une conclusion cite le passage qui la justifie, même si elle reprend une phrase précédente. »
  Passer dev dentaire avec `sonnet_low` (≈ 2,5 $ avec le juge) et compter les phrases sans source.
- [ ] **Step 2:** seulement ensuite, si des phrases restent signalées à tort (réserves, « les passages ne
  permettent pas de… »), affiner `est_factuelle` avec des tests (`test_reserve_non_factuelle`,
  `test_conclusion_chiffree_reste_factuelle`).
- [ ] **Step 3: ARRÊT — montrer à Michael** la liste des phrases que le nouveau détecteur ne signale plus
  (fichier `secteurs/cabinet_dentaire/phrases_plus_signalees.md`) ; garder le changement seulement s'il est
  d'accord.
- [ ] **Step 4:** `uv run pytest -q` → PASS. Commit `feat: moins de phrases sans source (consigne, détecteur)`.

### Task 9: Figer le moteur

- [ ] **Step 1:** noter dans `config.py` et dans les deux `DECISIONS.md` « moteur figé le JJ/MM » avec la liste
  des réglages retenus (tâches 7 et 8). Après ce point, plus aucun changement de recherche, de consigne
  commune ou de détecteur.
- [ ] **Step 2:** recalibrer le seuil de refus de chaque secteur sur dev
  (`run_complet.py passer --jeu dev` puis `calibrer`, pour la boutique ≈ 2 $) et l'écrire dans chaque
  `secteur.yaml`. Commit `config: moteur figé, seuils recalibrés sur dev`.

### Task 10: Mesures finales sur test et relecture de la boutique (≈ 3 $)

**Files:** `secteurs/*/resultats/`, `secteurs/*/RESULTATS.md`, `secteurs/boutique_en_ligne/relecture_michael.md`

- [ ] **Step 1:** `run_complet.py passer --secteur <s> --config sonnet_low --jeu test` pour les deux secteurs.
- [ ] **Step 2:** non-régression dentaire (Global Constraints) ; si elle échoue, s'arrêter et présenter les
  chiffres à Michael avant toute suite.
- [ ] **Step 3:** `run_complet.py relecture --secteur boutique_en_ligne --config sonnet_low` →
  `relecture_michael.md`. **ARRÊT — Michael relit les 10 réponses.** Noter l'accord avec le juge.
- [ ] **Step 4:** `RESULTATS.md` de chaque secteur : tableau v1 → v2 (dentaire), résultats boutique, objectifs
  tenus ou non, avec effectifs ; dire que le test dentaire a déjà servi une fois. Commit
  `eval: mesures finales v2 des deux secteurs`.

### Task 11: Page « Ce que chaque brique apporte » (≈ 4 $)

Les caches de `run_complet.py` limitent le coût : `sans_verrou` ne repaie que les questions refusées avant
appel, `sans_socle` que celles où le socle était ajouté ; seule `sans_reclassement` repaie tout le test.
Total prévu du plan : environ 14 $.

**Files:** `evals/briques.py`, `app/briques.py`, `app/main.py`, `secteurs/*/resultats/briques_*.json`,
`tests/test_briques.py`

**Interfaces:**
- Variantes de recherche (gratuites) : `motscles`, `sens`, `hybride` (sans reclassement), `sans_union`
  (source `sens`), `sans_socle` (règle `jamais`) → mesure « bon article retrouvé » sur test.
- Variantes de bout en bout (sonnet_low, test, deux secteurs) : `sans_reclassement` (mode `hybride`, seuil
  sur cosinus recalibré sur dev), `sans_socle`, `sans_verrou` (`seuils = {}`).
- `ecarts(complet: dict, variante: dict) -> list[dict]` : par mesure, valeur complète, valeur variante,
  écart, effectif (`"3 sur 5"`).

- [ ] **Step 1: Write the failing tests:** `test_ecarts_effectifs` (le texte contient « 3 sur 5 »),
  `test_brique_sans_effet_dite` (écart nul → « n'apporte rien de mesurable sur ce secteur »),
  `test_onglet_briques` (AppTest : quatrième onglet « Ce que chaque brique apporte »).
- [ ] **Step 2:** FAIL. **Step 3:** implémenter, lancer les variantes (budget vérifié avant chaque passage).
- [ ] **Step 4:** `uv run pytest -q` → PASS. Commit `feat: page ce que chaque brique apporte`.

### Task 12: Exemples, documentation, mise en ligne

**Files:** `scripts/precalculer_exemples.py`, `secteurs/*/exemples.json`, `README.md`, `docs/ADAPTER.md`,
`docs/captures/`, `docs/demo.gif`, `scripts/capturer_demo.py`, `Textes_Assistant_RH.md` (hors dépôt)

- [ ] **Step 1:** recalculer les 5 exemples de chaque secteur, avec leur trace (≈ 0,20 $).
- [ ] **Step 2:** `docs/ADAPTER.md` « Adapter l'assistant à votre entreprise en une journée » : les étapes de la
  conception (section 10), chacune avec le temps et le coût réellement mesurés pour la boutique.
- [ ] **Step 3:** README : démarche produit mise à jour, deux secteurs, sous le capot, briques, kit, tableau
  v1 → v2, limites. Nouvelles captures (dont « Sous le capot » et la boutique) et nouveau GIF.
- [ ] **Step 4:** `uv run pytest -q` → PASS ; vérification locale complète dans le navigateur intégré. Commit
  `docs: README v2, guide d'adaptation, captures`.
- [ ] **Step 5: ARRÊT — demander à Michael l'accord pour pousser** (Render redéploie). Après accord : pousser,
  vérifier le site en ligne (un exemple par secteur, une question libre, onglets).
- [ ] **Step 6:** mettre à jour `Textes_Assistant_RH.md`, CV, pitchs, Malt avec les vrais chiffres ; Michael
  publie lui-même.
