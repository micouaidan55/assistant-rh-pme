# Décisions du secteur « boutique en ligne »

## 2026-11-29 : Nom de la boutique

Nom provisoire de la conception : « Maison Lumen ». Recherche web du 29/11 (« Maison Lumen » luminaires, puis « Maison Lumen » seul) : pas de boutique de luminaires de ce nom, mais des noms trop proches dans la même famille de produits, dont **Lumen, maison de parfums d'intérieur** (marque française de bougies et diffuseurs, présente sur le salon Maison&Objet) et **Lumen Center Italia** (fabricant de luminaires). Pour ne pas imiter une vraie marque, la boutique s'appelle **« Atelier Ombrelune »**, nom inventé : la recherche « Atelier Ombrelune » luminaires ne renvoie aucun résultat (les noms voisins trouvés, « Atelier Jour de Lune », « Ombelles », sont nettement différents). Chaque document porte la mention « boutique inventée pour la démo ».

## 2026-11-29 : Source du Code de la consommation

Le Code de la consommation (`LEGITEXT000006069565`) n'est pas dans SocialGouv legi-data. Il vient de l'archive LEGI de la DILA, `Freemium_legi_global_20261108-140000.tar.gz` (1 260 809 118 octets, environ 1,2 Go), lue en flux par `src/assistant_rh/corpus/legi.py` : seuls les 8 061 fichiers XML du code sont extraits (dans `data/brut/`, ignoré par git), puis seuls les articles à l'état `VIGUEUR` des thèmes de `secteur.yaml` sont gardés. Date de version de chaque passage : celle de l'archive (08/11/2026) ; lien Légifrance par article (`codes/article_lc/LEGIARTI…`).

## 2026-11-29 : Thèmes et numéros vérifiés dans le texte

Les numéros d'articles ont été relus dans le texte en vigueur, et deux pistes de la conception ont été corrigées :
- le **transfert des risques** est à `L216-2` (et `L216-3` quand le client choisit son propre transporteur), pas à `L216-4` (notice d'emploi) ;
- il n'y a **plus d'article qui répute « non écrite » une clause écartant la garantie légale** : l'ancien `L241-5` (et avant lui `L211-17`) a été remplacé le 01/10/2021 ; le `L241-5` en vigueur est une amende civile. La primauté de la garantie légale repose sur `L217-21` (« en sus des obligations légales ») et sur les clauses abusives (`L212-1`, `L241-1`).

Thèmes retenus : information précontractuelle et prix, conditions générales, contrats à distance, rétractation (sauf les articles propres au contenu numérique), livraison et transfert des risques, garantie légale de conformité et mises à jour des biens connectés, garantie commerciale, clauses abusives, quelques pratiques commerciales (option cochée par défaut, numéro surtaxé, refus de vente), conservation du contrat, pièces détachées, médiation, sanctions. Résultat : 154 passages (118 de loi, 19 des CGV, 17 du guide).

## 2026-11-29 : Socle de hiérarchie

`CC:L221-29` (le chapitre des contrats à distance est d'ordre public), `CC:L242-3` (nullité de l'abandon du droit de rétractation), `CC:L212-1` (clause abusive), `CC:L241-1` (clause abusive réputée non écrite, article d'ordre public) et `CC:L217-21` (la garantie commerciale s'ajoute à la garantie légale). Ce sont les articles qui disent pourquoi la loi l'emporte sur une clause des CGV ou du guide dans les conflits de `documents/RECOUPEMENTS.md`. `CC:R212-1` (liste noire) n'est pas dans le socle : il est long et ne sert qu'à certains conflits, où la recherche doit le trouver. Les livraisons n'ont pas d'article d'ordre public propre (`L216-8` étend seulement le chapitre aux non-professionnels) : leurs conflits se tranchent par `L216-1`, `L216-2`, `L216-6` et les clauses abusives.

## 2026-11-29 : Seuil de refus

Seuil provisoire du reclasseur : celui du dentaire (0,5636), à recalibrer sur le jeu de dev de la boutique (tâche 10).
