"""Métriques de recherche : « bon article dans les 8 passages »."""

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
