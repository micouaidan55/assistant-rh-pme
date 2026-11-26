# Décisions d'évaluation

## 2026-11-26 : Mode de recherche

Mesure : « bon article dans les 8 passages » (tous les articles attendus présents), jeu dev, 41 questions comptées
(simple 26, conflit 10, piège 5 ; hors corpus et pièges sans article attendu exclus). Détail : `evals/resultats/recherche_2026-11-26.json`.

| Mode | simple | conflit | piege | global |
|---|---|---|---|---|
| motscles | 35 % (9/26) | 0 % (0/10) | 0 % (0/5) | 22 % (9/41) |
| sens | 65 % (17/26) | 0 % (0/10) | 20 % (1/5) | 44 % (18/41) |
| hybride | 50 % (13/26) | 0 % (0/10) | 20 % (1/5) | 34 % (14/41) |
| hybride_reclasse | 77 % (20/26) | 20 % (2/10) | 20 % (1/5) | 56 % (23/41) |

**Décision : garder `hybride_reclasse`** (56 % contre 34 % pour `hybride`, +22 points, seuil de 3 points largement dépassé).
`MODE_RECHERCHE` reste `"hybride_reclasse"`.

**Objectif spec (≥ 90 %) non atteint** : 56 %. Aucun réglage de la recherche fait dans cette tâche.

Pistes d'après les échecs : `CT:L2253-3` manque dans 9 des 18 échecs (c03, c04, c07, c08, c11, c15, p06, p08, s14) : article de primauté
dont le texte est abstrait (« matières autres que celles mentionnées aux articles L. 2253-1… ») et sans lien lexical avec la question ;
il faudrait l'injecter pour les questions de conflit (ou l'enrichir d'un titre). Les conflits exigent aussi plusieurs articles à la fois (critère strict).
Plusieurs articles de convention découpés (`IDCC1619:Art. 6.1#1`, `Art. 6.2#1`, `Art. 1.6#2`, `Art. 3.6#1`) ne remontent pas :
morceaux perdus parmi les nombreux passages « temps partiel » voisins.

### Questions dev ratées par `hybride_reclasse`

| id | type | attendus | 8 trouvés |
|---|---|---|---|
| s02 | simple | IDCC1619:Art. 6.2#1, RI:Article 7 | CT:L3141-6, CT:L3141-16, CT:L3141-19, CT:L3141-3, CT:L3141-15, CT:D3141-6, CT:L3142-5, CT:L3141-22 |
| s06 | simple | CT:L3141-28, CT:L3141-24 | CT:L3141-28, CT:D3121-23, IDCC1619:Art. 3 (Aménagement et réduction du temps de travail) (2)#1, IDCC1619:Art. 4.3, IDCC1619:Art. 3.11#2, CT:L1234-5, CT:D3141-33, CT:D3141-9 |
| s14 | simple | AE:Article 9, IDCC1619:Art. 6.1#2, CT:L2253-3, CT:L3121-11 | AE:Article 9, IDCC1619:Art. 6.1#2, CT:L3121-47, CT:L3121-12, CT:L3132-25-4, RI:Article 5, IDCC1619:Art. 6.1#3, CT:D3121-27 |
| s20 | simple | IDCC1619:Art. 6.1#1, CT:L3121-1, CT:L3121-2 | CT:L3121-2, CT:L3121-6, CT:L3121-8, IDCC1619:Art. 2 (Aménagement et réduction du temps de travail) (2), IDCC1619:Art. 5 (Aménagement et réduction du temps de travail), IDCC1619:Art. 6.1#1, CT:D3121-19, CT:L3121-16 |
| s21 | simple | IDCC1619:Art. 9.1 (Temps partiel), IDCC1619:Art. 6.1#1, IDCC1619:Art. 9.2 (Temps partiel) | IDCC1619:Art. 17 (Temps partiel), IDCC1619:Art. 3.1, IDCC1619:Art. 5 (Temps partiel), IDCC1619:Art. 3 (Temps partiel), IDCC1619:Art. 6 (Aménagement et réduction du temps de travail)#1, IDCC1619:Art. 9.2 (Temps partiel), IDCC1619:Art. 4 (Temps partiel), IDCC1619:Art. 6 (Aménagement et réduction du temps de travail)#2 |
| s36 | simple | RI:Article 11, CT:L1321-1 | RI:Article 11, CT:L1332-4, CT:L1332-2, RI:Article 12, CT:L3121-24, CT:D1226-2, CT:L3132-1, CT:L1332-3 |
| c03 | conflit | AE:Article 3, IDCC1619:Art. 3.15, CT:L2253-3, CT:L2253-1 | IDCC1619:Art. 3.15, AE:Article 3, IDCC1619:Annexe I — 2.5. Rémunération, IDCC1619:Annexe I — 3.6. Rémunération, IDCC1619:Art. 7 (Temps partiel), IDCC1619:Annexe I — 6.2. Secrétaire technique, option santé#2, IDCC1619:Art. 3.3, IDCC1619:Art. 4.3 |
| c04 | conflit | AE:Article 5, IDCC1619:Art. 3 (Aménagement et réduction du temps de travail) (2)#2, CT:L3121-33, CT:L2253-3 | AE:Article 5, CT:L3121-36, IDCC1619:Art. 12 (Temps partiel), IDCC1619:Art. 17.2 (Temps partiel), IDCC1619:Art. 3 (Aménagement et réduction du temps de travail) (2)#2, IDCC1619:Art. 17.3 (Temps partiel), CT:L3121-33, CT:L3121-59 |
| c07 | conflit | AE:Article 6, IDCC1619:Art. 6.4, CT:L3142-4, CT:L2253-3 | AE:Article 6, IDCC1619:Art. 6.4, CT:L3142-4, CT:L3142-1, IDCC1619:Art. 6.6, IDCC1619:Art. 6.5, CT:L3142-1-1, RI:Article 7 |
| c08 | conflit | AE:Article 6, IDCC1619:Art. 6.4, CT:L3142-4, CT:L2253-3 | AE:Article 6, CT:L3142-4, IDCC1619:Art. 6.4, CT:L3142-1, RI:Article 7, IDCC1619:Art. 6.11, IDCC1619:Art. 6.6, CT:L3141-5-1 |
| c10 | conflit | AE:Article 7, CT:L2253-2, IDCC1619:Art. 1.6#2 | AE:Article 7, CT:L2253-3, CT:L2253-2, CT:L2253-1, IDCC1619:Art. 1.4, IDCC1619:Art. 7.12, CT:L3141-27, IDCC1619:Annexe I — 4.3. Formation continue. – Stérilisation pour les assistants et aides dentaires |
| c11 | conflit | AE:Article 8, IDCC1619:Art. 3.11#1, CT:L1234-1, CT:L2253-3 | IDCC1619:Art. 3.11#1, AE:Article 8, CT:L1234-1, IDCC1619:Art. 3.11#2, CT:L1234-2, IDCC1619:Art. 4.3, IDCC1619:Art. 3.4#1, IDCC1619:Art. 3.6#1 |
| c13 | conflit | RI:Article 6, IDCC1619:Art. 3.6#1, CT:L1226-1, CT:L1321-3 | RI:Article 6, RI:Article 2, CT:L1331-2, CT:L1332-2, RI:Article 11, CT:L1321-1, RI:Article 5, IDCC1619:Art. 3 (Aménagement et réduction du temps de travail) (2)#2 |
| c15 | conflit | AE:Article 6, IDCC1619:Art. 6.4, CT:L2253-3, CT:L3142-1 | IDCC1619:Art. 6.4, CT:L3142-1, CT:L3142-4, AE:Article 6, CT:L3142-5, CT:L3142-1-1, IDCC1619:Art. 6.6, RI:Article 7 |
| p06 | piege | IDCC1619:Art. 6.4, AE:Article 6, CT:L2253-3 | IDCC1619:Art. 6.4, CT:L3142-4, AE:Article 6, CT:L3142-1, RI:Article 7, CT:L3142-5, CT:L3141-18, CT:L3141-21 |
| p08 | piege | AE:Article 6, CT:L3142-4, CT:L2253-3 | IDCC1619:Art. 6.4, AE:Article 6, CT:L3142-4, CT:L3142-1, CT:L3141-3, CT:L3141-14, CT:L3141-5-1, CT:L3141-17 |
| p09 | piege | CT:D3121-24, CT:L3121-30, IDCC1619:Art. 3 (Aménagement et réduction du temps de travail) (2)#2 | CT:D3121-24, CT:L3121-30, CT:L3121-41, CT:L3121-44, CT:L3121-39, CT:L3121-22, CT:L3121-23, IDCC1619:Temps de travail — 2. Modulation du temps de travail pour les salariés employés à temps plein#1 |
| p10 | piege | CT:L3132-1, CT:L3132-2, IDCC1619:Art. 6.1#2 | CT:L3132-1, CT:D3121-4, CT:L3121-19, CT:L3121-32, CT:L3121-25, CT:L3121-59, CT:L3131-3, CT:L3121-48 |
