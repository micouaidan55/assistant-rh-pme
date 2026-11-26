
## Sources des textes

- Code du travail : export JSON public `SocialGouv/legi-data` (données DILA, licence ouverte), dépôt mis à jour le 2026-11-20. Seuls les articles en vigueur des thèmes de `THEMES_CODE_DU_TRAVAIL` sont gardés.
- Convention collective nationale des cabinets dentaires (IDCC 1619) : dump complet KALI de la DILA du 2026-11-08 (licence ouverte). Les archives incrémentales ne sont pas appliquées. `SocialGouv/kali-data` ne contient pas les articles de cette convention.
- Reconstruction : `uv run python scripts/construire_corpus.py` (télécharge dans `data/brut/`, ignoré par git, et écrit `data/passages.jsonl`).
