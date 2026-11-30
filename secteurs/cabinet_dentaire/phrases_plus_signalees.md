# Phrases que le nouveau détecteur ne signale plus (à valider par Michael)

**Détecteur affiné retiré le 30/11 : ces phrases sont de nouveau toutes signalées ; la validation de Michael est sans objet.**

**Validé par Michael le 30/11/2026 : « Oui, les 4 ». Le détecteur affiné est gardé.**

**Correctif de relecture (30/11/2026) : le détecteur passe à une liste blanche** (une réserve n'est reconnue que si
toutes ses négations portent sur un verbe qui décrit le contenu des documents : permettre, contenir, préciser,
figurer, mentionner, fixer, dire, indiquer, fournir, prévoir, citer, chiffrer, trancher). Conséquence : **la phrase
n° 3 (s36) est de nouveau signalée** (« je ne peux donc pas vérifier », « n'est pas non plus citée ») ; la règle la
plus sûre l'emporte sur la validation. s06, s17 et c10 restent non signalées. Sur la v1 ci-dessous, s02, s36 et p10
sont de nouveau signalées.

**Correctif 2 (30/11/2026) : une réserve doit être une phrase à proposition unique** (ni virgule, ni « ; », ni
« : », ni « donc », « mais »…). **Les phrases n° 2 (s17) et n° 4 (c10) sont de nouveau signalées** ; seule la n° 1
(s06) reste non signalée. Sur la v1 ci-dessous, les 6 phrases sont de nouveau signalées.

Tâche 8 du plan « deux secteurs », étape 3. **Le changement du détecteur n'est gardé que si tu es d'accord** ; il est
dans un commit à part (`feat: détecteur de phrases sans source affiné (à valider par Michael)`), facile à annuler
avec `git revert`.

## Ce qui change dans le détecteur

`est_factuelle` (`src/assistant_rh/reponse/controle.py`) ne fait que **retirer** des phrases à l'ancien détecteur :
une phrase n'est plus signalée seulement si c'est une **réserve sur les documents** :

- elle parle des « passages » et contient une négation (« ne … pas », « ne … ni », « aucun », « rien ») ;
- une fois retirés les numéros d'articles (L1237-13, D3141-32, « article 8.1 »…), elle ne contient **aucun
  chiffre**, aucun nombre en lettres (deux, trois… trente, moitié), aucun montant ni taux (€, euros, %, Smic) ;
- elle ne contient **aucune conclusion juridique** : s'applique, l'emporte, prévaut, droit, doit/devez, dû/due,
  peut/pouvez, interdit, autorisé, obligation…

Tout le reste est signalé comme avant : « Elle doit donc prévenir 48 heures à l'avance », « Les passages ne me
permettent pas de dire si … s'ajoute à ces 4 jours », « … donc c'est celui de l'article L1237-13 qui s'applique »
restent signalées (tests `test_conclusion_chiffree_reste_factuelle`).

## Effet sur le passage dev du 30/11/2026 (Sonnet `low`, consigne avec la règle 7)

36 phrases sans source → **32**. Les 4 phrases retirées sont ci-dessous, avec la réponse entière et ses
citations. Pour chacune : est-ce une vraie affirmation sans source (à signaler encore) ?

À regarder en priorité : **n° 2 (s17)**, qui dit ce que l'accord d'entreprise ne contient pas ; c'est la seule qui
s'approche d'une affirmation sur le fond (« l'accord ne fixe pas de maximum »), même si elle est limitée aux
« passages fournis ».

### 1. s06 — phrase qui n'est plus signalée

> Les passages fournis ne permettent pas de chiffrer le montant exact sans les données de salaire de l'intéressé.

**Question :** Un aide dentaire démissionne avec 10 jours de congés non pris. Je lui dois quelque chose ?

**Réponse complète de l'assistant :**

> Oui : lorsque le contrat de travail est rompu avant que le salarié ait pu bénéficier de la totalité de son congé, il reçoit une indemnité compensatrice de congé pour la fraction non prise. Cette indemnité est due que la rupture résulte du fait du salarié ou de celui de l'employeur, donc une démission ne vous en dispense pas. Elle se détermine d'après les articles L. 3141-24 à L. 3141-27 ; selon L3141-24, le congé annuel ouvre droit à une indemnité égale au dixième de la rémunération brute totale perçue au cours de la période de référence, sans pouvoir être inférieure à la rémunération qui aurait été perçue si le salarié avait continué à travailler. Les passages fournis ne permettent pas de chiffrer le montant exact sans les données de salaire de l'intéressé.

**Citations de la réponse (passage — texte cité) :**

- `CT:L3141-28` — « Lorsque le contrat de travail est rompu avant que le salarié ait pu bénéficier de la totalité du congé auquel il avait droit, il reçoit, pour la fraction de congé dont il n'a pas bénéficié, une indemnité compensatrice de congé déterminée d'après les articles L. 3141-24 à L. 3141-27 . L'indemnité est due que cette rupture résulte du fait du salarié ou du fait de l'employeur. Cette indemnité est également due aux ayants droit du salarié dont le décès survient avant qu'il ait pris son congé annuel payé. L'indemnité est versée à ceux des ayants droit qui auraient qualité pour obtenir le paiement des salaires arriérés. »
- `CT:L3141-24` — « I.-Le congé annuel prévu à l'article L. 3141-3 ouvre droit à une indemnité égale au dixième de la rémunération brute totale perçue par le salarié au cours de la période de référence. Pour la détermination de la rémunération brute totale, il est tenu compte : 1° De l'indemnité de congé de l'année précédente ; 2° Des indemnités afférentes à la contrepartie obligatoire sous forme de repos prévues aux articles L. 3121-30 , L. 3121-33 et L. 3121-38 ; 3° Des périodes assimilées à un temps de travail par l'article L. 3141-4 et par les 1° à 6° de l'article L. 3141-5 qui sont considérées comme ayant donné lieu à rémunération en fonction de l'horaire de travail de l'établissement ; 4° Des périodes assimilées à un temps de travail par le 7° du même article L. 3141-5 qui sont considérées comme ayant donné lieu à rémunération en fonction de l'horaire de travail de l'établissement, dans la limite d'une prise en compte à 80 % de la rémunération associée à ces périodes. Lorsque la durée du congé est différente de celle prévue à l'article L. 3141-3, l'indemnité est calculée selon les règles fixées au présent I et proportionnellement à la durée du congé effectivement dû. II.-Toutefois, l'indemnité prévue au I du présent article ne peut être inférieure au montant de la rémunération qui aurait été perçue pendant la période de congé si le salarié avait continué à travailler. Cette rémunération, sous réserve du respect des dispositions légales, est calculée en fonction : 1° Du salaire gagné dû pour la période précédant le congé ; 2° De la durée du travail effectif de l'établissement. III.-Un arrêté du ministre chargé du travail détermine les modalités d'application du présent article dans les professions mentionnées à l'article L. 3141-32 . »

**Verdict du juge :** correcte = True

**Michael :** ☐ juste de ne plus la signaler ☐ affirmation sans source réelle, à signaler encore

### 2. s17 — phrase qui n'est plus signalée

> L'accord d'entreprise des Tilleuls, dans les passages fournis, ne fixe pas de durée maximale hebdomadaire.

**Question :** Combien d'heures maximum par semaine une assistante peut-elle faire, heures sup comprises ?

**Réponse complète de l'assistant :**

> Pour une assistante à 35 heures, la convention collective fixe le maximum à 46 heures au cours d'une même semaine, heures supplémentaires comprises, et 44 heures en moyenne sur 12 semaines consécutives. Le Code du travail prévoit un plafond plus haut, puisque la durée maximale hebdomadaire de travail est de quarante-huit heures, mais la limite de 46 heures de la convention est plus basse et reste donc celle à respecter. L'accord d'entreprise des Tilleuls, dans les passages fournis, ne fixe pas de durée maximale hebdomadaire. Selon l'article L2253-3, en l'absence d'accord d'entreprise sur un sujet, la convention de branche s'applique. Ce plafond de 46 heures est lié à la limite de 44 heures en moyenne sur douze semaines consécutives, que la loi prévoit aussi, et à la limite quotidienne de 10 heures de travail effectif. Si le cabinet applique la modulation du temps de travail, le plafond est de 44 heures par semaine, sans dépasser 40 heures pendant 12 semaines consécutives.

**Citations de la réponse (passage — texte cité) :**

- `IDCC1619:Art. 6.1#1` — « 6.1.1. Temps de travail effectif
On appelle heures effectives de travail les heures pendant lesquelles le salarié est à la disposition de l'employeur et doit se conformer à ses directives sans pouvoir vaquer librement à ses occupations personnelles. Cette définition exclut les heures de repas, de repos et les pauses.
La définition d'heures effectives de travail, voire leurs variations, entraîne la nécessité de les matérialiser par tout moyen infalsifiable susceptible de faire foi, notamment par l'utilisation de registres numérotés contresignés par le salarié et l'employeur.
6.1.2. Durée du travail (1)
La durée du travail est régie par les dispositions légales et réglementaires en vigueur ainsi que par l'accord du 18 mai 2001 relatif à l'aménagement et à la réduction du temps de travail, étendu le 26 novembre 2001, et l'accord du 28 février 2014 relatif à l'organisation du temps partiel, étendu le 20 juin 2014.
Il est ainsi rappelé que la durée conventionnelle de travail dans la branche est de :
- 35 heures effectives par semaine pour un salarié travaillant à temps plein, soit une référence mensuelle de travail effectif de 151,67 heures, soit une durée annuelle de travail de 1 594 heures (1 587 heures auxquelles sont ajoutées les 7 heures correspondant à la journée de solidarité). L'employeur peut, toutefois, décider d'une durée hebdomadaire inférieure à la durée conventionnelle définie ci-dessus.
- 17 heures hebdomadaires minimum pour un salarié travaillant à temps partiel, soit une référence mensuelle de travail effectif de 73,67 heures, exception faite du personnel d'entretien dont la durée conventionnelle minimale de travail effectif est de 8 heures mensuelles.
La répartition de la durée hebdomadaire de travail des salariés se fait sur 4 jours, 4 jours et demi, 5 jours ou 5 jours et demi, consécutifs ou non.
Pour un salarié employé sur la base de 35 heures, la durée de travail effectif ne peut excéder 46 heures au cours d'une même semaine, heures supplémentaires comprises, et 44 heures en moyenne sur 12 semaines consécutives. La durée quotidienne de travail effectif ne peut excéder 10 heures.
Lorsque le temps de travail effectif atteint 6 heures consécutives, tout salarié bénéficie d'un temps de pause d'une durée minimale de 20 minutes.
6.1.3. Repos
Repos quotidien :
Chaque salarié bénéficie, au cours de chaque période de 24 heures, d'une période minimale de repos de 12 heures consécutives.
Repos hebdomadaire : »
- `CT:L3121-20` — « Au cours d'une même semaine, la durée maximale hebdomadaire de travail est de quarante-huit heures. »
- `CT:L2253-3` — « Dans les matières autres que celles mentionnées aux articles L. 2253-1 et L. 2253-2 , les stipulations de la convention d'entreprise conclue antérieurement ou postérieurement à la date d'entrée en vigueur de la convention de branche ou de l'accord couvrant un champ territorial ou professionnel plus large prévalent sur celles ayant le même objet prévues par la convention de branche ou l'accord couvrant un champ territorial ou professionnel plus large. En l'absence d'accord d'entreprise, la convention de branche ou l'accord couvrant un champ territorial ou professionnel plus large s'applique. »
- `CT:L3121-22` — « La durée hebdomadaire de travail calculée sur une période quelconque de douze semaines consécutives ne peut dépasser quarante-quatre heures, sauf dans les cas prévus aux articles L. 3121-23 à L. 3121-25 . »
- `IDCC1619:Temps de travail — 2. Modulation du temps de travail pour les salariés employés à temps plein#1` — « 2.1. Répartition de la durée du travail
La durée hebdomadaire du travail peut varier sur tout ou partie de l'année, à condition que cette durée ne dépasse pas en moyenne 35 heures par semaine travaillée ; en tout état de cause, le plafond de 1 587 heures annuelles travaillées devra être respecté.
2.2. Amplitude de modulation
L'amplitude de modulation du temps de travail par semaine peut varier entre un minimum de 26 heures et un maximum de 44 heures, sans pouvoir dépasser 40 heures pendant 12 semaines consécutives.
2.3. Durée journalière de travail
La durée d'une journée travaillée ne peut excéder 10 heures de travail effectif en respectant un temps de pause de 20 minutes après 6 heures consécutives de travail effectif.
2.4. Rémunération
En fonction des conditions énoncées à l'article 2.2, les heures travaillées au-delà de la 35e heure ne donnent droit ni à majoration pour heures supplémentaires ni à imputation sur le contingent annuel. En revanche, la rémunération est lissée sur la base de 151,67 heures mensuelles.
2.5. Heures supplémentaires
Le choix de la modulation entraîne l'abaissement de la limite du contingent annuel d'heures supplémentaires, sans autorisation de l'inspection du travail à 110 heures.
Ces heures supplémentaires sont rémunérées comme telles.
Après l'accord du salarié, elles peuvent être totalement ou partiellement compensées dans les mêmes conditions de majoration ; dans le cas où les heures supplémentaires sont compensées, elles ne s'imputent pas sur le contingent annuel.
2.6. Organisation de la modulation
Le choix de la modulation se fait pour l'année civile. Elle peut être organisée pour l'année ou partie de l'année.
Pour chaque salarié, il sera établi un calendrier mensuel de programmation indicative de la modulation.
Toute modification par l'employeur de la programmation indicative des heures de travail fait l'objet d'une information préalable de 7 jours ouvrés ; toutefois, en cas d'urgence pour des conditions exceptionnelles de surcroît de travail, le délai de prévenance sera réduit à 2 jours calendaires (1).
Mensuellement, il sera établi un décompte des heures effectivement travaillées, pour chaque salarié.
2.7. Recours au chômage partiel
En cas de force majeure ou de circonstance de caractère exceptionnel, les heures non prises en compte dans la modulation peuvent faire l'objet d'un recours au chômage partiel.
2.8. Recours au travail temporaire »

**Verdict du juge :** correcte = True

**Michael :** ☐ juste de ne plus la signaler ☐ affirmation sans source réelle, à signaler encore

### 3. s36 — phrase qui n'est plus signalée

> Les passages fournis du Code du travail ne fixent pas de durée maximale de mise à pied disciplinaire, et je ne peux donc pas vérifier cette limite par rapport à un texte supérieur ni à la convention collective, qui n'est pas non plus citée.

**Question :** Combien de jours de mise à pied disciplinaire puis-je donner au maximum ?

**Réponse complète de l'assistant :**

> D'après le règlement intérieur du cabinet, la mise à pied disciplinaire sans salaire est d'une durée de 1 à 3 jours ouvrés au plus, donc le maximum est de 3 jours ouvrés. Les passages fournis du Code du travail ne fixent pas de durée maximale de mise à pied disciplinaire, et je ne peux donc pas vérifier cette limite par rapport à un texte supérieur ni à la convention collective, qui n'est pas non plus citée. Par ailleurs, la sanction ne peut intervenir moins de deux jours ouvrables, ni plus d'un mois après le jour fixé pour l'entretien préalable, et les poursuites disciplinaires doivent être engagées dans un délai de deux mois à compter du jour où vous avez eu connaissance du fait fautif.

**Citations de la réponse (passage — texte cité) :**

- `RI:Article 11` — « Sanctions disciplinaires
Tout manquement à la discipline ou au présent règlement peut entraîner, selon sa gravité, l'une des sanctions suivantes :
1. l'avertissement écrit ;
2. la mise à pied disciplinaire sans salaire, d'une durée de 1 à 3 jours ouvrés au plus ;
3. la mutation à un autre poste ;
4. la rétrogradation ;
5. le licenciement pour faute, avec ou sans préavis selon la gravité de la faute.
La rétrogradation, et la mutation lorsqu'elle modifie le contrat de travail, ne peuvent être imposées qu'avec l'accord du salarié, qui peut les refuser. En cas de refus, le cabinet peut prononcer une autre sanction à la place, après un nouvel entretien.
Aucune amende ni autre sanction pécuniaire ne peut être infligée. »
- `CT:L1332-2` — « Lorsque l'employeur envisage de prendre une sanction, il convoque le salarié en lui précisant l'objet de la convocation, sauf si la sanction envisagée est un avertissement ou une sanction de même nature n'ayant pas d'incidence, immédiate ou non, sur la présence dans l'entreprise, la fonction, la carrière ou la rémunération du salarié. Lors de son audition, le salarié peut se faire assister par une personne de son choix appartenant au personnel de l'entreprise. Au cours de l'entretien, l'employeur indique le motif de la sanction envisagée et recueille les explications du salarié. La sanction ne peut intervenir moins de deux jours ouvrables, ni plus d'un mois après le jour fixé pour l'entretien. Elle est motivée et notifiée à l'intéressé. »
- `CT:L1332-4` — « Aucun fait fautif ne peut donner lieu à lui seul à l'engagement de poursuites disciplinaires au-delà d'un délai de deux mois à compter du jour où l'employeur en a eu connaissance, à moins que ce fait ait donné lieu dans le même délai à l'exercice de poursuites pénales. »

**Verdict du juge :** correcte = True

**Michael :** ☐ juste de ne plus la signaler ☐ affirmation sans source réelle, à signaler encore

### 4. c10 — phrase qui n'est plus signalée

> L'article 8.1 ne figure pas dans les passages, donc je ne peux pas dire si cette prime a le même objet que la vôtre, ni si votre accord offre des garanties au moins équivalentes.

**Question :** Notre accord prévoit une prime de stérilisation de 40 € par mois que la convention ne prévoit pas. Est-elle valable face à la branche ?

**Réponse complète de l'assistant :**

> Sur les passages fournis, la prime semble valable, mais je ne peux pas trancher avec certitude. Les primes pour travaux dangereux ou insalubres relèvent de l'article L2253-2, qui interdit à l'accord d'entreprise postérieur de prévoir des stipulations différentes de celles de la branche seulement lorsque la convention de branche le stipule expressément, et sauf garanties au moins équivalentes. Or les passages ne montrent aucune stipulation expresse de ce type dans la convention des cabinets dentaires. L'article 7.12 de la convention, qui interdit toute dérogation par accord d'entreprise, est exclu de l'extension en tant qu'il contrevient à l'article L2253-3. Si la matière n'est pas verrouillée, les stipulations de l'accord d'entreprise prévalent sur celles de la branche ayant le même objet, et si la convention ne prévoit pas cette prime, l'accord peut simplement la compléter, d'autant que l'accord indique compléter la convention collective. Un point reste à vérifier : l'annexe I de la convention mentionne une prime réservée à l'assistant dentaire, à l'aide dentaire et à la réceptionniste-hôtesse d'accueil lorsque certaines tâches de l'article 8.1 sont exécutées régulièrement. L'article 8.1 ne figure pas dans les passages, donc je ne peux pas dire si cette prime a le même objet que la vôtre, ni si votre accord offre des garanties au moins équivalentes.

**Citations de la réponse (passage — texte cité) :**

- `CT:L2253-2` — « Dans les matières suivantes, lorsque la convention de branche ou l'accord couvrant un champ territorial ou professionnel plus large le stipule expressément, la convention d'entreprise conclue postérieurement à cette convention ou à cet accord ne peut comporter des stipulations différentes de celles qui lui sont applicables en vertu de cette convention ou de cet accord sauf lorsque la convention d'entreprise assure des garanties au moins équivalentes : 1° La prévention des effets de l'exposition aux facteurs de risques professionnels énumérés à l'article L. 4161-1 ; 2° L'insertion professionnelle et le maintien dans l'emploi des travailleurs handicapés ; 3° L'effectif à partir duquel les délégués syndicaux peuvent être désignés, leur nombre et la valorisation de leurs parcours syndical ; 4° Les primes pour travaux dangereux ou insalubres. L'équivalence des garanties mentionnée au premier alinéa du présent article s'apprécie par ensemble de garanties se rapportant à la même matière. »
- `IDCC1619:Art. 7.12` — « Les parties signataires du présent accord décident de conférer une valeur impérative à l'ensemble de ses dispositions. Les entreprises relevant du champ d'application de la convention collective nationale des cabinets dentaires n'ont pas la possibilité de déroger par accord d'entreprise à celles-ci.
(1) L'article 7.12 est exclu de l'extension en tant qu'il contrevient aux dispositions de l'article L. 2253-3 du code du travail. (Arrêté du 5 juillet 2023 - art. 1) »
- `CT:L2253-3` — « Dans les matières autres que celles mentionnées aux articles L. 2253-1 et L. 2253-2 , les stipulations de la convention d'entreprise conclue antérieurement ou postérieurement à la date d'entrée en vigueur de la convention de branche ou de l'accord couvrant un champ territorial ou professionnel plus large prévalent sur celles ayant le même objet prévues par la convention de branche ou l'accord couvrant un champ territorial ou professionnel plus large. En l'absence d'accord d'entreprise, la convention de branche ou l'accord couvrant un champ territorial ou professionnel plus large s'applique. »
- `AE:Article 1` — « Objet et champ d'application
Le présent accord s'applique à tous les salariés du Cabinet dentaire des Tilleuls.
Il complète la convention collective nationale des cabinets dentaires (IDCC 1619). Pour toutes les questions qu'il ne traite pas, la convention collective et la loi s'appliquent. »
- `IDCC1619:Annexe I — 8.3. Personnels concernés` — « Seuls l'assistant dentaire, l'aide dentaire et la réceptionniste-hôtesse d'accueil peuvent prétendre au versement de cette prime si au moins l'une des tâches mentionnées à l'article 8.1 ci-dessus est exécutée régulièrement. »

**Verdict du juge :** correcte = False

**Michael :** ☐ juste de ne plus la signaler ☐ affirmation sans source réelle, à signaler encore

## Pour information : effet sur l'ancien passage dev (v1, 26/11/2026)

Recompté sans nouvel appel sur `resultats/complet_sonnet_low_tous_2026-11-26.json` (questions dev) : 54 → 48.
Les 6 phrases retirées :

- s02 — « Les passages ne permettent pas de trancher complètement, car ils ne contiennent ni l'accord d'entreprise ni
  la convention collective des cabinets dentaires qui fixeraient les délais applicables. »
- s36 — « Les passages fournis ne contiennent ni article du Code du travail ni disposition de la convention
  collective fixant une autre durée maximale, et je ne peux donc pas vérifier cette limite par rapport à un texte
  supérieur. »
- c05 — « Les passages fournis ne contiennent rien de plus sur l'articulation entre cette clause et l'article
  L2253-3, donc je m'en tiens à ce dernier. »
- c13 — « Les passages fournis ne contiennent ni la convention collective sur le délai d'envoi de l'arrêt, ni les
  règles du complément de salaire. »
- p09 — « Les passages fournis ne contiennent pas de chiffre dans l'accord d'entreprise du cabinet des Tilleuls :
  son article 5 parle seulement de la contrepartie en repos au-delà du « contingent annuel », sans le chiffrer. »
- p10 — « Les passages ne prévoient aucune dérogation à cette règle par une majoration de salaire. » ← à regarder :
  c'est presque une règle (« pas de dérogation »), formulée comme une réserve.
