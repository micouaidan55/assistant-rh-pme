# Version 2 : décisions prises pendant la réalisation

*30/11/2026. Décisions prises par Claude, chef d'orchestre de la réalisation, au nom de Michael, dans l'ordre où elles ont été prises. Pour chacune : ce que ça coûte si c'était le mauvais choix.*

1. **Travail sur une branche `v2-deux-secteurs`** dans le dépôt lui-même, pas dans une copie à part. Les caches de mesure et les textes bruts (317 Mo) n'existent que là. Si c'était faux : aucun coût, `main` est resté intact.
2. **Un nouveau fichier de dépenses `budget_v2.json`**, plafonné à 20 $, et le fichier de la version 1 laissé intact. Si c'était faux : une ligne à changer.
3. **Contrôle de non-régression sans appel payant après le déplacement du dentaire** : on vérifie que les clés de cache sont identiques au lieu de payer un passage complet. Si c'était faux : une différence n'aurait été vue qu'aux mesures finales.
4. **Généralisation reportée de deux tâches** : le texte commun du juge en tâche 5 et les libellés de niveaux en tâche 3. Les changer en tâche 1 aurait modifié le juge de la version 1. Si c'était faux : aucun coût, ces deux reports ont été faits.
5. **Une question « conflit » doit citer un article du socle de son secteur**, au lieu des articles L2253 et L1321-3 du droit du travail. Si c'était faux : une règle de validation à ajuster.
6. **Socle de la boutique : ajout de `CGV:Article 1` et `CC:L121-18`.** Trois recoupements (lignes 25 à 27) sont posés en questions simples, pas en conflits. Si c'était faux : 3 conflits de moins dans le jeu.
7. **Exemples de démo de la boutique reformulés** pour ne pas recopier des questions de test. Si c'était faux : aucun coût, cela ne touche que la démo.
8. **NB_PASSAGES passé de 8 à 12.** La contrainte du plan (8) a été levée parce que le changement gagne dans les deux secteurs pour un coût de 0,021 $ par question. Si c'était faux : des réponses un peu plus chères. Le gain mesuré est d'une question par secteur sur dev, puis sur test le dentaire passe de 76 à 81 % pour le bon article.
9. **Seul le passage à 12 est retenu**, et pas la « diversité par niveau ». Critère : le changement le plus simple qui gagne dans les deux secteurs. Si c'était faux : une question dentaire de moins sur dev.
10. **Le code des essais non retenus (contexte, reformulation, diversité) est gardé, désactivé**, pour pouvoir relancer chaque essai. Si c'était faux : environ 300 lignes à retirer.
11. **Mesure de séparation (1,8 $) avant de garder la règle 7 ou les 12 passages.** Si c'était faux : 1,8 $.
12. **Règle 7 retirée des consignes**, parce qu'elle faisait reculer les réponses justes de 90 à 83 %. L'objectif « 0 phrase sans source » est déclaré manqué. Si c'était faux : environ 20 phrases sans source de plus dans les chiffres publiés.
13. **Détecteur affiné de phrases sans source essayé, puis retiré** : retour exact au détecteur v1. Chaque version laissait passer des règles déguisées, sans gain sur la configuration retenue. La validation des 4 phrases par Michael devient sans objet. Si c'était faux : une phrase (s06) signalée à tort.
14. **Seuil de refus de la boutique fixé à 0,585 plutôt qu'à 0.** Ce seuil ne change rien sur dev et garde les deux verrous promis par la conception. Si c'était faux : un refus à tort avant l'appel au modèle, à voir au test. Il n'en est apparu aucun.
15. **Boutique : deux essais d'« articles liés », puis arrêt.** La recherche progresse, mais les réponses reculent. Le mécanisme est gardé désactivé, le test n'a pas été relancé, et la boutique est publiée à 3 objectifs sur 9 avec l'analyse. Si c'était faux : une boutique faible en démo.
16. **Seuil cosinus de la variante « sans reclassement » calibré sur dev**, sans appel à Claude. Si c'était faux : un écart affiché un peu plus fort.
17. **Virgule décimale partout dans « Sous le capot »**, alors que le test du plan imposait le point. Si c'était faux : un test à remettre.
18. **Coût du brouillon de questions affiché à 0,36 $**, avec une note d'arrondi, plutôt qu'un arrondi faussé. Si c'était faux : aucun coût.

## Points mineurs laissés en l'état, triés par la relecture finale

- Un extrait vide (identifiant de texte erroné) serait gardé en cache (`scripts/construire_corpus.py`).
- La source `legi` garde un nom de fichier fixe : changer seulement la date dans la fiche ne retéléchargerait pas le texte.
- Le sélecteur de secteur est indexé par le titre du secteur.
- Les imports privés (`_ids_connus`, `_cle`, `_texte_xml`) et le module `Budget` ne sont pas partagés.
