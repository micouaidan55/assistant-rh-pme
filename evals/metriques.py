"""Métriques de recherche : « bon article dans les NB_PASSAGES passages + socle éventuel » (passages donnés à Claude)."""

TYPES = ("simple", "conflit", "piege")


def _base(id_: str) -> str:
    return id_.rsplit("#", 1)[0]


def _trouve(attendu: str, trouves: list[str]) -> bool:
    if "#" in attendu:  # morceau précis demandé
        return attendu in trouves
    return any(t == attendu or _base(t) == attendu for t in trouves)


def rappel_a_k(trouves: list[str], attendus: list[str]) -> bool:
    """Vrai si tous les articles attendus sont dans les passages trouvés (`X#n` compte pour `X`)."""
    return all(_trouve(a, trouves) for a in attendus)


def au_moins_un(trouves: list[str], attendus: list[str]) -> bool:
    """Indicateur secondaire : au moins un article attendu est dans les passages trouvés."""
    return any(_trouve(a, trouves) for a in attendus)


def questions_comptees(questions):
    """Exclut les questions hors corpus et celles sans article attendu."""
    return [q for q in questions if q.type != "hors_corpus" and q.articles_attendus]


def taux_par_mode_type(questions, resultats: dict[str, dict[str, list[str]]],
                       critere=rappel_a_k) -> dict[str, dict[str, tuple[int, int]]]:
    """resultats[mode][id_question] = ids trouvés. Renvoie {mode: {type|'global': (réussies, comptées)}}.

    `critere` : `rappel_a_k` (officiel, tous les attendus) ou `au_moins_un` (secondaire)."""
    comptees = questions_comptees(questions)
    sortie = {}
    for mode, par_q in resultats.items():
        compteurs = {t: [0, 0] for t in TYPES}
        compteurs["global"] = [0, 0]
        for q in comptees:
            ok = critere(par_q[q.id], q.articles_attendus)
            for cle in (q.type, "global"):
                compteurs.setdefault(cle, [0, 0])
                compteurs[cle][0] += ok
                compteurs[cle][1] += 1
        sortie[mode] = {k: (v[0], v[1]) for k, v in compteurs.items()}
    return sortie


def _cellule(ok_n: tuple[int, int]) -> str:
    ok, n = ok_n
    return f"{round(100 * ok / n)} % ({ok}/{n})" if n else "-"


def tableau_markdown(taux: dict[str, dict[str, tuple[int, int]]]) -> str:
    colonnes = [*TYPES, "global"]
    lignes = ["| Mode | " + " | ".join(colonnes) + " |", "|---|" + "---|" * len(colonnes)]
    for mode, par_type in taux.items():
        lignes.append(f"| {mode} | " + " | ".join(_cellule(par_type.get(c, (0, 0))) for c in colonnes) + " |")
    return "\n".join(lignes)


# --- Mesures de bout en bout (spec §7) ---

REFUS_A_TORT_MAX = 0.05


def est_abstention(r, j) -> bool:
    """Refus total du pipeline, réponse jugée « ne répond pas », ou « je ne peux pas trancher »."""
    return bool(r.refus or j.refuse_de_repondre or j.ne_tranche_pas)


def _taux(ok: list[bool]) -> float | None:
    return sum(ok) / len(ok) if ok else None


def _correcte(q, r, j) -> bool:
    if q.incertain and est_abstention(r, j):
        return True  # « je ne peux pas trancher » est juste sur une référence incertaine
    if r.refus or j.refuse_de_repondre or j.ne_tranche_pas:
        return False
    return j.correcte


def _conflit_tranche(q, r, j) -> bool:
    if q.incertain and est_abstention(r, j):
        return True
    if r.refus:
        return False
    return j.conflit_bien_tranche is True


def calculer_metriques(lignes) -> dict[str, float]:
    """Les 9 mesures de la spec §7 à partir de lignes (question, réponse, jugement).

    - article retrouvé : tous les articles attendus dans les passages donnés à Claude (questions comptées) ;
    - réponse correcte : questions qui ne doivent pas être refusées ; un refus ou « je ne peux pas trancher »
      est faux, sauf sur une référence incertaine où il est juste ;
    - citations fidèles : sur toutes les citations des réponses non refusées ;
    - affirmations sans source : total des phrases factuelles sans citation ;
    - refus corrects : questions à refuser (hors corpus et pièges à refuser) qui sont refusées ;
    - refus à tort : questions couvertes, non incertaines, refusées ou « je ne peux pas trancher »
      (un refus explicite d'une seule sous-partie ne compte pas : c'est le juge qui le dit) ;
    - conflits bien tranchés : questions de type conflit ;
    - coût et temps : moyennes sur les questions qui ont appelé Claude (coût > 0).
    """
    comptees = [(q, r) for q, r, _ in lignes if q.type != "hors_corpus" and q.articles_attendus]
    couvertes = [(q, r, j) for q, r, j in lignes if not q.doit_refuser]
    a_refuser = [(q, r, j) for q, r, j in lignes if q.doit_refuser]
    conflits = [(q, r, j) for q, r, j in lignes if q.type == "conflit"]
    fideles = [f for _, r, j in lignes if not r.refus for f in j.citations_fideles]
    appels = [r for _, r, _ in lignes if r.cout_usd > 0]

    m = {
        "article_retrouve": _taux([rappel_a_k([p.id for p in r.passages], q.articles_attendus) for q, r in comptees]),
        "reponse_correcte": _taux([_correcte(q, r, j) for q, r, j in couvertes]),
        "citations_fideles": _taux(fideles),
        "affirmations_sans_source": sum(len(r.phrases_sans_source) for _, r, _ in lignes),
        "refus_corrects": _taux([est_abstention(r, j) for _, r, j in a_refuser]),
        "refus_a_tort": _taux([not q.incertain and est_abstention(r, j) for q, r, j in couvertes]),
        "conflits_bien_tranches": _taux([_conflit_tranche(q, r, j) for q, r, j in conflits]),
        "cout_moyen_usd": sum(r.cout_usd for r in appels) / len(appels) if appels else None,
        "temps_moyen_s": sum(r.duree_s for r in appels) / len(appels) if appels else None,
    }
    m.update({"n_article_retrouve": len(comptees), "n_reponse_correcte": len(couvertes),
              "n_citations": len(fideles), "n_refus_corrects": len(a_refuser), "n_refus_a_tort": len(couvertes),
              "n_conflits": len(conflits), "n_appels": len(appels), "n_questions": len(lignes)})
    return m


def calibrer_seuil(lignes_dev, note_type: str) -> float:
    """Seuil de `note_type` qui maximise les refus corrects avec au plus 5 % de refus à tort.

    `lignes_dev` : (question, réponse obtenue sans seuil, jugement, meilleure note par note_type hors socle).
    Avec le seuil t, une question est refusée avant l'appel si sa meilleure note est < t (comme
    `refus_avant_appel` avec un seul type de note) ; sinon on garde la réponse obtenue. À gain égal, le seuil
    le plus bas ; le seuil rendu est le milieu entre la note choisie et la note juste en dessous.
    0.0 = pas de seuil (aucun gain possible sans dépasser la limite : 5 % de refus à tort, ou le taux sans seuil
    s'il est plus haut).
    """
    lignes = [l for l in lignes_dev if note_type in l[3]]
    notes = sorted({l[3][note_type] for l in lignes})
    couvertes = [l for l in lignes if not l[0].doit_refuser]

    def scores(t):
        refuse = lambda l: l[3][note_type] < t or est_abstention(l[1], l[2])  # noqa: E731
        corrects = sum(refuse(l) for l in lignes if l[0].doit_refuser)
        a_tort = sum(refuse(l) for l in couvertes if not l[0].incertain)
        return corrects, (a_tort / len(couvertes) if couvertes else 0.0)

    base, a_tort_base = scores(float("-inf"))
    # Limite : 5 %, ou le taux que le modèle atteint déjà seul (ses propres abstentions) s'il est plus haut : le
    # seuil ne doit pas faire pire que sans seuil, mais il ne peut pas réparer les refus à tort du modèle.
    limite = max(REFUS_A_TORT_MAX, a_tort_base)
    meilleur, choisi = base, None
    for k, t in enumerate(notes):
        corrects, a_tort = scores(t)
        if a_tort <= limite and corrects > meilleur:
            meilleur, choisi = corrects, k
    if choisi is None:
        return 0.0
    bas = notes[choisi - 1] if choisi > 0 else notes[choisi]
    return (bas + notes[choisi]) / 2
