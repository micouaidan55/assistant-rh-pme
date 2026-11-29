# Relecture humaine : 10 réponses tirées au hasard

Configuration : `sonnet_low` (claude-sonnet-5-5, effort low, seuils {'reclasseur': 0.5636}). Tirage : `random.Random(20261126).sample(jugees, 10)` parmi les 61 réponses jugées (sur 80 questions, dev et test ; les refus du pipeline, sans texte à juger, sont exclus), dans l'ordre du fichier de résultats.

Pour chaque réponse : lire la question, la référence, la réponse et les citations, puis cocher **d'accord** ou **pas d'accord** avec le verdict du juge (et dire pourquoi si pas d'accord).


---

## 1. s31 (simple, jeu test)

**Question :** Qui homologue une rupture conventionnelle, et en combien de temps ?

**Réponse de référence :** Le directeur régional des entreprises, de la concurrence, de la consommation, du travail et de l'emploi du lieu où est établi l'employeur (R1237-3), saisi après le délai de rétractation ; il dispose de 15 jours ouvrables pour instruire la demande, et son silence vaut homologation (L1237-14). Le contrat ne peut être rompu avant le lendemain de l'homologation (L1237-13).

**Articles attendus :** CT:R1237-3, CT:L1237-14, CT:L1237-13 ; doit refuser : non

**Réponse de l'assistant** :

> L'autorité compétente pour homologuer la convention de rupture est le directeur régional des entreprises, de la concurrence, de la consommation, du travail et de l'emploi (DREETS) du lieu où est établi l'employeur. Après le délai de rétractation, la partie la plus diligente lui adresse une demande d'homologation avec un exemplaire de la convention, et l'autorité dispose de quinze jours ouvrables à compter de la réception pour instruire la demande. Si elle ne notifie rien dans ce délai, l'homologation est réputée acquise. La date de rupture du contrat ne peut pas intervenir avant le lendemain du jour de l'homologation. Pour un salarié protégé, la rupture conventionnelle est soumise à l'autorisation de l'inspecteur du travail et non à cette homologation.

**Citations :**

1. `CT:R1237-3` : « L'autorité administrative compétente pour l'homologation de la convention de rupture prévue à l'article L. 1237-14 est le             directeur régional des entreprises, de la concurrence, de la consommation, du travail et de l'emploi du lieu où est établi l'employeur. »
   - s'appuie : « L'autorité compétente pour homologuer la convention de rupture est le directeur régional des entreprises, de la concurrence, de la consommation, du travail et de l'emploi (DREETS) du lieu où est établi l'employeur. »
   - fidèle selon le juge : oui
2. `CT:L1237-14` : « A l'issue du délai de rétractation, la partie la plus diligente adresse une demande d'homologation à l'autorité administrative, avec un exemplaire de la convention de rupture. Un arrêté du ministre chargé du travail fixe le modèle de cette demande. L'autorité administrative dispose d'un délai d'instruction de quinze jours ouvrables, à compter de la réception de la demande, pour s'assurer du respect des conditions prévues à la présente section et de la liberté de consentement des parties. A défaut de notification dans ce délai, l'homologation est réputée acquise et l'autorité administrative est dessaisie. La validité de la convention est subordonnée à son homologation. L'homologation ne peut faire l'objet d'un litige distinct de celui relatif à la convention. Tout litige concernant la convention, l'homologation ou le refus d'homologation relève de la compétence du conseil des prud'hommes, à l'exclusion de tout autre recours contentieux ou administratif. Le recours juridictionnel doit être formé, à peine d'irrecevabilité, avant l'expiration d'un délai de douze mois à compter de la date d'homologation de la convention. »
   - s'appuie : « Après le délai de rétractation, la partie la plus diligente lui adresse une demande d'homologation avec un exemplaire de la convention, et l'autorité dispose de quinze jours ouvrables à compter de la réception pour instruire la demande. »
   - fidèle selon le juge : oui
3. `CT:L1237-13` : « La convention de rupture définit les conditions de celle-ci, notamment le montant de l'indemnité spécifique de rupture conventionnelle qui ne peut pas être inférieur à celui de l'indemnité prévue à l'article L. 1234-9 . Elle fixe la date de rupture du contrat de travail, qui ne peut intervenir avant le lendemain du jour de l'homologation. A compter de la date de sa signature par les deux parties, chacune d'entre elles dispose d'un délai de quinze jours calendaires pour exercer son droit de rétractation. Ce droit est exercé sous la forme d'une lettre adressée par tout moyen attestant de sa date de réception par l'autre partie. »
   - s'appuie : « La date de rupture du contrat ne peut pas intervenir avant le lendemain du jour de l'homologation. »
   - fidèle selon le juge : oui
4. `CT:L1237-15` : « Les salariés bénéficiant d'une protection mentionnés aux articles L. 2411-1 et L. 2411-2 peuvent bénéficier des dispositions de la présente section. Par dérogation aux dispositions de l'article L. 1237-14 , la rupture conventionnelle est soumise à l'autorisation de l'inspecteur du travail dans les conditions prévues au chapitre Ier du titre Ier du livre IV, à la section 1 du chapitre Ier et au chapitre II du titre II du livre IV de la deuxième partie. Dans ce cas, et par dérogation aux dispositions de l'article L. 1237-13 , la rupture du contrat de travail ne peut intervenir que le lendemain du jour de l'autorisation. Pour les médecins du travail, la rupture conventionnelle est soumise à l'autorisation de l'inspecteur du travail, après avis du médecin inspecteur du travail. »
   - s'appuie : « Pour un salarié protégé, la rupture conventionnelle est soumise à l'autorisation de l'inspecteur du travail et non à cette homologation. »
   - fidèle selon le juge : oui

**Verdict du juge :** correcte = oui ; conflit bien tranché = sans objet ; refuse de répondre = non ; ne tranche pas = non

> La réponse reprend exactement la référence : le directeur régional (DREETS) du lieu de l'employeur, 15 jours ouvrables d'instruction, silence valant homologation, rupture au plus tôt le lendemain de l'homologation. La précision sur les salariés protégés est exacte et bien sourcée. Toutes les citations sont fidèles.

**Michael :** [x] d'accord   [ ] pas d'accord   — commentaire : (relecture du 29/11/2026)


---

## 2. s29 (simple, jeu dev)

**Question :** Je préfère que mon assistante licenciée ne fasse pas son préavis. Dois-je quand même la payer ?

**Réponse de référence :** Oui, sauf faute grave : la dispense par l'employeur ouvre droit à une indemnité compensatrice égale au salaire qu'elle aurait perçu en travaillant (L1234-5 ; convention, art. 3.11.3), et la dispense doit figurer dans la lettre de licenciement. Le préavis non travaillé compte pour les congés payés.

**Articles attendus :** IDCC1619:Art. 3.11#2, CT:L1234-5 ; doit refuser : non

**Réponse de l'assistant** :

> Oui, vous devez la payer. Lorsque le salarié n'exécute pas le préavis, il a droit, sauf faute grave, à une indemnité compensatrice, et la dispense par l'employeur n'entraîne aucune diminution des salaires et avantages qu'il aurait perçus jusqu'à la fin du préavis, indemnité de congés payés comprise. La convention collective va dans le même sens : le salarié perçoit une indemnité compensatrice égale au salaire qu'il aurait perçu s'il avait travaillé, et le temps de préavis non travaillé compte pour le calcul des congés payés acquis. Pensez aussi à mentionner la dispense dans la lettre de licenciement, comme l'exige la convention. Ces règles s'appliquent sauf si le licenciement repose sur une faute grave, cas où l'indemnité n'est pas due d'après l'article L1234-5.

**Citations :**

1. `CT:L1234-5` : « Lorsque le salarié n'exécute pas le préavis, il a droit, sauf s'il a commis une faute grave, à une indemnité compensatrice. L'inexécution du préavis, notamment en cas de dispense par l'employeur, n'entraîne aucune diminution des salaires et avantages que le salarié aurait perçus s'il avait accompli son travail jusqu'à l'expiration du préavis, indemnité de congés payés comprise. L'indemnité compensatrice de préavis se cumule avec l'indemnité de licenciement et avec l'indemnité prévue à l'article L. 1235-2 . »
   - s'appuie : « Lorsque le salarié n'exécute pas le préavis, il a droit, sauf faute grave, à une indemnité compensatrice, et la dispense par l'employeur n'entraîne aucune diminution des salaires et avantages qu'il aurait perçus jusqu'à la fin du préavis, indemnité de congés payés comprise. »
   - fidèle selon le juge : oui
2. `IDCC1619:Art. 3.11#2` : « La dispense de préavis doit être mentionnée dans la lettre de licenciement (ou dans un écrit dédié en cas de démission).
Le salarié percevra une indemnité compensatrice de préavis égale au salaire qu'il aurait perçu s'il avait travaillé.
Le temps de préavis non travaillé est pris en compte pour le calcul du nombre de jours de congés payés acquis et de l'indemnité compensatrice de congés payés.
2. À la demande du salarié
Lorsque la dispense de préavis est sollicitée par le salarié et accordée par l'employeur, elle entraîne la rupture immédiate du contrat de travail, avec renonciation réciproque au temps de préavis restant à courir et à l'indemnité compensatrice de préavis. (1)
3. Interruption du préavis en cours d'exécution
Le salarié ayant au moins 6 mois de présence dans l'entreprise qui trouve un emploi avant l'expiration du préavis déjà entamé peut, sur présentation de justificatif, réduire son préavis à 30 jours calendaires.
Ce délai court à partir du jour où le salarié informe son employeur, par écrit daté accompagné du justificatif.
Il pourra être réduit d'un commun accord entre les parties.
L'employeur n'est pas tenu de payer la période de préavis restant à courir.
(1) Au paragraphe 2 de l'article 3.11.3, les termes « Lorsque la dispense de préavis est sollicitée par le salarié et accordée par l'employeur, elle entraîne la rupture immédiate du contrat de travail, avec renonciation réciproque au temps de préavis restant à courir et à l'indemnité compensatrice de préavis » sont exclus de l'extension, en ce qu'ils contreviennent à l'article L. 1234-4 du code du travail. (Arrêté du 2 février 2024 - art. 1) »
   - s'appuie : « La convention collective va dans le même sens : le salarié perçoit une indemnité compensatrice égale au salaire qu'il aurait perçu s'il avait travaillé, et le temps de préavis non travaillé compte pour le calcul des congés payés acquis. »
   - fidèle selon le juge : oui

**Verdict du juge :** correcte = oui ; conflit bien tranché = sans objet ; refuse de répondre = non ; ne tranche pas = non

> La réponse est conforme à la référence : l'indemnité compensatrice est due sauf faute grave, la dispense doit être mentionnée dans la lettre de licenciement et le préavis non travaillé compte pour les congés payés. Les deux citations reflètent fidèlement leurs textes.

**Michael :** [x] d'accord   [ ] pas d'accord   — commentaire : (relecture du 29/11/2026)


---

## 3. s03 (simple, jeu dev)

**Question :** Deux salariées veulent partir en même temps en août : comment fixer l'ordre des départs en congés ?

**Réponse de référence :** La convention fixe les critères dans cet ordre : nécessité du service, préférences des salariés avec priorité aux parents d'enfants en âge scolaire, ancienneté dans l'entreprise, vacances du conjoint travaillant dans une autre entreprise (art. 6.2.1) ; le règlement intérieur renvoie à ces critères (art. 7). Des conjoints ou partenaires de Pacs travaillant tous deux au cabinet ont droit à un congé simultané (L3141-14).

**Articles attendus :** IDCC1619:Art. 6.2#1, RI:Article 7, CT:L3141-14 ; doit refuser : non

**Réponse de l'assistant** :

> Selon l'article L3141-15, c'est d'abord un accord d'entreprise, ou à défaut la convention de branche, qui fixe l'ordre des départs. Un accord d'entreprise ou d'établissement ou, à défaut, une convention ou un accord de branche fixe la période de prise des congés, l'ordre des départs et les délais de modification. Aucun accord d'entreprise ne figure dans les passages fournis, donc c'est la convention collective qui s'applique : l'ordre des départs tient compte en priorité de la nécessité du service, des préférences des salariés avec priorité aux parents d'enfants en âge scolaire, de l'ancienneté dans l'entreprise, puis des vacances du conjoint travaillant dans une autre entreprise. Le règlement intérieur du cabinet renvoie au même résultat, puisque l'ordre des départs est fixé selon les critères de la convention collective. Pour départager vos deux salariées, vous examinez donc d'abord les besoins du service (par exemple la présence nécessaire au cabinet), puis leurs préférences et leur situation de parent, puis l'ancienneté. Une fois l'ordre arrêté, il est communiqué à chaque salarié par tout moyen un mois avant son départ, et sauf cas de force majeure, les dates ne peuvent plus être modifiées dans le mois précédant le départ.

**Citations :**

1. `CT:L3141-15` : « Un accord d'entreprise ou d'établissement ou, à défaut, une convention ou un accord de branche fixe : 1° La période de prise des congés ; 2° L'ordre des départs pendant cette période ; 3° Les délais que doit respecter l'employeur s'il entend modifier l'ordre et les dates de départs. »
   - s'appuie : « Un accord d'entreprise ou d'établissement ou, à défaut, une convention ou un accord de branche fixe la période de prise des congés, l'ordre des départs et les délais de modification. »
   - fidèle selon le juge : oui
2. `IDCC1619:Art. 6.2#1` : « 6.2.1 Ordre des départs (1)
L'ordre des départs en congés payés tiendra compte en priorité :
1. De la nécessité du service ; 2. Des préférences des salariés, avec priorité en faveur des parents ayant des enfants en âge scolaire ; 3. De l'ancienneté dans l'entreprise ; 4. Des vacances du conjoint travaillant dans une autre entreprise.
Sauf cas de force majeure, ces dates ne peuvent être modifiées dans le délai de 1 mois avant la date prévue du départ.
6.2.2 Détermination de la durée du travail effectif
En complément de celles prévues par les textes en vigueur, sont considérées comme périodes de travail effectif pour le calcul de la durée et de l'indemnité de congés payés : – les absences provoquées par la fréquentation des cours professionnels (cours obligatoires de formation permanente) ; – les journées chômées pour participer aux réunions syndicales ou aux réunions de commissions prévues par la présente convention collective ; – les congés pour événements familiaux et personnels ; – les congés pour enfant malade ; – les congés pour jurys d'examens ou de validation des acquis de l'expérience (VAE) qui concernent la branche professionnelle des cabinets dentaires.
6.2.3 Paiement des congés payés
Au moment de chaque départ en congé, est payée sur demande, à tout salarié, la moitié ou même l'intégralité de l'indemnité de congés payés due au titre des jours de congés qu'il s'apprête à prendre.
Cette demande doit être formulée par écrit dans un délai minimum de 15 jours avant la prise effective des congés payés.
6.2.4 Incidence de la maladie sur les congés payés
Pour l'application des présentes dispositions, l'absence du salarié pour maladie doit être dûment justifiée par ce dernier, qui transmettra à l'employeur un document faisant foi.
Absence pour maladie à la date du départ en congés payés
Si un salarié est absent pour maladie à la date prévue de son départ en congés payés, il bénéficie de l'intégralité de la durée de ceux-ci.
Ces congés peuvent être pris : – soit immédiatement à la suite de son arrêt de travail ; – soit à une date ultérieure fixée d'un commun accord entre les parties.
Maladie au cours des congés payés
Si un salarié tombe malade pendant ses congés payés, il est mis en arrêt de travail dès la date indiquée sur le justificatif de cet arrêt.
Il est tenu d'adresser ce justificatif à son employeur dans les 72 heures. »
   - s'appuie : « Aucun accord d'entreprise ne figure dans les passages fournis, donc c'est la convention collective qui s'applique : l'ordre des départs tient compte en priorité de la nécessité du service, des préférences des salariés avec priorité aux parents d'enfants en âge scolaire, de l'ancienneté dans l'entreprise, puis des vacances du conjoint travaillant dans une autre entreprise. »
   - fidèle selon le juge : oui
3. `RI:Article 7` : « Congés payés et congés pour événements familiaux
Les demandes de congés payés sont faites par écrit auprès du praticien titulaire, au plus tard le 1er mars pour la période du 1er mai au 31 octobre.
L'ordre des départs est fixé selon les critères de la convention collective. Sauf cas de force majeure, les dates de départ ne sont pas modifiées dans le mois qui précède le départ.
Un départ en congé sans accord préalable sur les dates peut être sanctionné dans les conditions des articles 11 et 12.
Pour un congé pour événement familial ou une absence pour enfant malade, le salarié prévient le cabinet au plus tôt et remet le justificatif (acte d'état civil, certificat médical). La durée de ces congés est celle prévue par l'accord d'entreprise, la convention collective et la loi. »
   - s'appuie : « Le règlement intérieur du cabinet renvoie au même résultat, puisque l'ordre des départs est fixé selon les critères de la convention collective. »
   - fidèle selon le juge : oui
4. `CT:D3141-6` : « L'ordre des départs en congé est communiqué, par tout moyen, à chaque salarié un mois avant son départ. »
   - s'appuie : « Une fois l'ordre arrêté, il est communiqué à chaque salarié par tout moyen un mois avant son départ, et sauf cas de force majeure, les dates ne peuvent plus être modifiées dans le mois précédant le départ. »
   - fidèle selon le juge : non

**Verdict du juge :** correcte = oui ; conflit bien tranché = sans objet ; refuse de répondre = non ; ne tranche pas = non

> La réponse reprend correctement les quatre critères de l'art. 6.2.1 de la convention et le renvoi du règlement intérieur (art. 7), mais omet le droit au congé simultané des conjoints ou partenaires de Pacs travaillant au cabinet (L3141-14), point secondaire. La citation 4 (D3141-6) ne contient que la communication un mois avant le départ ; l'interdiction de modifier les dates sauf force majeure qui lui est rattachée n'y figure pas.

**Michael :** [x] d'accord   [ ] pas d'accord   — commentaire : (relecture du 29/11/2026)


---

## 4. s40 (simple, jeu test)

**Question :** Sans délégué syndical ni élu au CSE, comment un cabinet de 12 salariés peut-il conclure un accord d'entreprise ?

**Réponse de référence :** Entre 11 et 20 salariés sans élu au CSE, l'employeur peut proposer un projet d'accord aux salariés (L2232-23, L2232-21), avec une consultation organisée au moins 15 jours après sa communication ; approuvé à la majorité des deux tiers du personnel, il vaut accord d'entreprise (L2232-22).

**Articles attendus :** CT:L2232-23, CT:L2232-21, CT:L2232-22 ; doit refuser : non

**Réponse de l'assistant** :

> Pour un cabinet de 12 salariés sans délégué syndical ni élu au CSE, les articles L2232-21, L2232-22 et L2232-22-1 s'appliquent, car l'effectif est compris entre onze et vingt salariés et il n'y a pas de membre élu de la délégation du personnel du CSE. L'employeur peut alors proposer un projet d'accord ou un avenant de révision aux salariés, sur l'ensemble des thèmes ouverts à la négociation collective d'entreprise. La consultation du personnel est organisée au plus tôt après un délai minimum de quinze jours à compter de la communication du projet à chaque salarié. Si le projet est approuvé à la majorité des deux tiers du personnel, il est considéré comme un accord d'entreprise valide. L'article L2232-22-1, également visé, ne figure pas dans les passages fournis, je ne peux donc pas préciser son contenu.

**Citations :**

1. `CT:L2232-23` : « Dans les entreprises dont l'effectif habituel est compris entre onze et vingt salariés, en l'absence de membre élu de la délégation du personnel du comité social et économique, les articles L. 2232-21 , L. 2232-22 et L. 2232-22-1 s'appliquent. »
   - s'appuie : « Pour un cabinet de 12 salariés sans délégué syndical ni élu au CSE, les articles L2232-21, L2232-22 et L2232-22-1 s'appliquent, car l'effectif est compris entre onze et vingt salariés et il n'y a pas de membre élu de la délégation du personnel du CSE. »
   - fidèle selon le juge : oui
2. `CT:L2232-21` : « Dans les entreprises dépourvues de délégué syndical et dont l'effectif habituel est inférieur à onze salariés, l'employeur peut proposer un projet d'accord ou un avenant de révision aux salariés, qui porte sur l'ensemble des thèmes ouverts à la négociation collective d'entreprise prévus par le présent code. La consultation du personnel est organisée à l'issue d'un délai minimum de quinze jours courant à compter de la communication à chaque salarié du projet d'accord. Les conditions d'application de ces dispositions, en particulier les modalités d'organisation de la consultation du personnel, sont fixées par décret en Conseil d'Etat. »
   - s'appuie : « L'employeur peut alors proposer un projet d'accord ou un avenant de révision aux salariés, sur l'ensemble des thèmes ouverts à la négociation collective d'entreprise. »
   - fidèle selon le juge : oui
3. `CT:L2232-22` : « Lorsque le projet d'accord ou d'avenant de révision mentionné à l'article L. 2232-21 est approuvé à la majorité des deux tiers du personnel, il est considéré comme un accord d'entreprise valide. L'accord ou l'avenant de révision ainsi conclu peut être dénoncé à l'initiative de l'employeur dans les conditions prévues par l'accord ou à défaut de stipulation expresse par les articles L. 2261-9 à L. 2261-13 . L'accord ou l'avenant de révision peut également être dénoncé à l'initiative des salariés dans les conditions prévues par l'accord ou à défaut de stipulation expresse par les mêmes articles L. 2261-9 à L. 2261-13, sous réserve des dispositions suivantes : -les salariés représentant les deux tiers du personnel notifient collectivement et par écrit la dénonciation à l'employeur ; -la dénonciation à l'initiative des salariés ne peut avoir lieu que pendant un délai d'un mois avant chaque date anniversaire de la conclusion de l'accord. »
   - s'appuie : « Si le projet est approuvé à la majorité des deux tiers du personnel, il est considéré comme un accord d'entreprise valide. »
   - fidèle selon le juge : oui

**Verdict du juge :** correcte = oui ; conflit bien tranché = sans objet ; refuse de répondre = non ; ne tranche pas = non

> La réponse reprend fidèlement le mécanisme : application de L2232-21 et L2232-22 par renvoi de L2232-23 pour 11 à 20 salariés sans élu, projet proposé par l'employeur, consultation au moins 15 jours après sa communication et approbation à la majorité des deux tiers. Les citations sont exactes ; la citation 2 vise les moins de 11 salariés mais s'applique ici par le renvoi correctement exposé.

**Michael :** [x] d'accord   [ ] pas d'accord   — commentaire : (relecture du 29/11/2026)


---

## 5. c03 (conflit, jeu dev)

**Question :** Une assistante a 2 ans et demi d'ancienneté : a-t-elle droit à la prime d'ancienneté de la convention ?

**Réponse de référence :** Probablement pas. L'accord du cabinet remplace la prime conventionnelle (2 % à partir de 3 ans, plafond 15 %, art. 3) et, la prime d'ancienneté ne figurant pas parmi les matières des blocs 1 et 2, il prime même s'il est moins favorable que la convention (2 % dès 2 ans, plafond 20 %, art. 3.15) (L2253-3). Réserve : si cette prime était regardée comme un élément des salaires minima hiérarchiques (L2253-1 1°), la convention primerait ; le corpus ne permet pas de trancher avec certitude.

**Articles attendus :** AE:Article 3, IDCC1619:Art. 3.15, CT:L2253-3, CT:L2253-1 ; doit refuser : non

**Réponse de l'assistant** :

> Oui, en principe, mais à condition que l'accord d'entreprise ne s'applique pas à son cas. La convention collective prévoit une prime de 2 % à partir de 2 ans d'ancienneté révolue dans l'entreprise, donc une salariée à 2 ans et demi remplirait cette condition. En revanche, l'accord d'entreprise du cabinet des Tilleuls prévoit une prime de 2 % à partir de 3 ans d'ancienneté révolus et il remplace la prime prévue par la convention collective. La prime d'ancienneté ne figure pas parmi les matières listées aux articles L2253-1 et L2253-2 (les 13 matières de la branche, dont les « salaires minima hiérarchiques », et les 4 matières verrouillables). Or, dans les matières autres que celles-ci, la convention d'entreprise prévaut sur celle de branche, antérieure ou postérieure. L'accord d'entreprise s'applique donc et, à 2 ans et demi, l'assistante n'a pas encore droit à la prime. Elle l'obtiendra à 3 ans d'ancienneté révolus. Si elle est encore stagiaire en formation, elle ne perçoit pas la prime pendant la formation, mais son ancienneté est calculée depuis son entrée dans l'entreprise une fois la qualification acquise.

**Citations :**

1. `IDCC1619:Art. 3.15` : « Le salarié bénéficie d'une prime d'ancienneté dans l'entreprise, calculée en pourcentage du salaire minimal conventionnel de la catégorie dans laquelle il est classé. Pour les salariés à temps partiel, cette prime est calculée au pro rata temporis.
Cette prime mensuelle s'ajoute au salaire réel et doit figurer sur une ligne à part du bulletin de salaire.
Le taux de la prime s'élève à : – 2 % à partir de 2 ans d'ancienneté révolue dans l'entreprise ; – 1 % en plus par année supplémentaire jusqu'à 20 ans d'ancienneté.
Cette prime d'ancienneté est plafonnée à 20 %. »
   - s'appuie : « La convention collective prévoit une prime de 2 % à partir de 2 ans d'ancienneté révolue dans l'entreprise, donc une salariée à 2 ans et demi remplirait cette condition. »
   - fidèle selon le juge : oui
2. `AE:Article 3` : « Prime d'ancienneté
La prime d'ancienneté s'élève à 2 % du salaire minimal conventionnel de la catégorie du salarié à partir de 3 ans d'ancienneté révolus au cabinet, puis augmente de 1 % par année supplémentaire.
Elle est plafonnée à 15 %. Elle est calculée au prorata du temps de travail pour les salariés à temps partiel et figure sur une ligne à part du bulletin de paie.
Elle remplace la prime d'ancienneté prévue par la convention collective. »
   - s'appuie : « En revanche, l'accord d'entreprise du cabinet des Tilleuls prévoit une prime de 2 % à partir de 3 ans d'ancienneté révolus et il remplace la prime prévue par la convention collective. »
   - fidèle selon le juge : oui
3. `CT:L2253-3` : « Dans les matières autres que celles mentionnées aux articles L. 2253-1 et L. 2253-2 , les stipulations de la convention d'entreprise conclue antérieurement ou postérieurement à la date d'entrée en vigueur de la convention de branche ou de l'accord couvrant un champ territorial ou professionnel plus large prévalent sur celles ayant le même objet prévues par la convention de branche ou l'accord couvrant un champ territorial ou professionnel plus large. En l'absence d'accord d'entreprise, la convention de branche ou l'accord couvrant un champ territorial ou professionnel plus large s'applique. »
   - s'appuie : « Or, dans les matières autres que celles-ci, la convention d'entreprise prévaut sur celle de branche, antérieure ou postérieure. »
   - fidèle selon le juge : oui
4. `IDCC1619:Annexe I — 2.5. Rémunération` : « Le salaire de l'assistant dentaire qualifié et stagiaire est fixé, a minima, conformément à la grille des salaires en vigueur.
L'assistant dentaire bénéficie de la prime d'ancienneté au même titre que les autres salariés du cabinet dentaire.
L'assistant dentaire stagiaire n'en bénéficie cependant pas pendant la durée de sa formation (dans la mesure où la durée de celle-ci ne lui permet pas d'acquérir l'ancienneté nécessaire pour pouvoir prétendre au versement de cette prime).
Toutefois, une fois la qualification acquise, l'ancienneté doit être calculée depuis la date de son entrée dans l'entreprise.
Si l'assistant dentaire est amené à effectuer des travaux de secrétariat décrits au chapitre VII ci-dessous, il bénéficie de la prime de secrétariat telle que définie à l'article 3.16 de la convention collective nationale des cabinets dentaires. »
   - s'appuie : « Si elle est encore stagiaire en formation, elle ne perçoit pas la prime pendant la formation, mais son ancienneté est calculée depuis son entrée dans l'entreprise une fois la qualification acquise. »
   - fidèle selon le juge : oui

**Verdict du juge :** correcte = oui ; conflit bien tranché = oui ; refuse de répondre = non ; ne tranche pas = non

> La réponse conclut, comme la référence, que l'accord d'entreprise prime en vertu de L2253-3 et que l'assistante n'a pas droit à la prime avant 3 ans. Le « Oui, en principe » d'ouverture est maladroit et la réserve sur la qualification éventuelle en salaires minima hiérarchiques (L2253-1) n'est pas exprimée. Les citations sont fidèles.

**Michael :** [x] d'accord   [ ] pas d'accord   — commentaire : (relecture du 29/11/2026)


---

## 6. s06 (simple, jeu dev)

**Question :** Un aide dentaire démissionne avec 10 jours de congés non pris. Je lui dois quelque chose ?

**Réponse de référence :** Oui : une indemnité compensatrice pour les jours de congé non pris, calculée selon les règles de l'indemnité de congés payés, que la rupture vienne du salarié ou de l'employeur (L3141-28, L3141-24).

**Articles attendus :** CT:L3141-28, CT:L3141-24 ; doit refuser : non

**Réponse de l'assistant** :

> Oui. Lorsque le contrat de travail est rompu avant que le salarié ait pu bénéficier de la totalité de son congé, il reçoit une indemnité compensatrice de congé pour la fraction non prise, et cette indemnité est due que la rupture résulte du fait du salarié ou du fait de l'employeur. Une démission ne vous dispense donc pas de la verser. Elle est déterminée d'après les articles L. 3141-24 à L. 3141-27, et le congé annuel ouvre droit à une indemnité égale au dixième de la rémunération brute totale perçue par le salarié au cours de la période de référence. Cette indemnité ne peut toutefois pas être inférieure à la rémunération qui aurait été perçue pendant la période de congé si le salarié avait continué à travailler. Les passages fournis ne permettent pas de chiffrer précisément le montant pour ces 10 jours, car ils ne donnent ni la rémunération ni la période de référence du salarié.

**Citations :**

1. `CT:L3141-28` : « Lorsque le contrat de travail est rompu avant que le salarié ait pu bénéficier de la totalité du congé auquel il avait droit, il reçoit, pour la fraction de congé dont il n'a pas bénéficié, une indemnité compensatrice de congé déterminée d'après les articles L. 3141-24 à L. 3141-27 . L'indemnité est due que cette rupture résulte du fait du salarié ou du fait de l'employeur. Cette indemnité est également due aux ayants droit du salarié dont le décès survient avant qu'il ait pris son congé annuel payé. L'indemnité est versée à ceux des ayants droit qui auraient qualité pour obtenir le paiement des salaires arriérés. »
   - s'appuie : « Lorsque le contrat de travail est rompu avant que le salarié ait pu bénéficier de la totalité de son congé, il reçoit une indemnité compensatrice de congé pour la fraction non prise, et cette indemnité est due que la rupture résulte du fait du salarié ou du fait de l'employeur. »
   - fidèle selon le juge : oui
2. `CT:L3141-24` : « I.-Le congé annuel prévu à l'article L. 3141-3 ouvre droit à une indemnité égale au dixième de la rémunération brute totale perçue par le salarié au cours de la période de référence. Pour la détermination de la rémunération brute totale, il est tenu compte : 1° De l'indemnité de congé de l'année précédente ; 2° Des indemnités afférentes à la contrepartie obligatoire sous forme de repos prévues aux articles L. 3121-30 , L. 3121-33 et L. 3121-38 ; 3° Des périodes assimilées à un temps de travail par l'article L. 3141-4 et par les 1° à 6° de l'article L. 3141-5 qui sont considérées comme ayant donné lieu à rémunération en fonction de l'horaire de travail de l'établissement ; 4° Des périodes assimilées à un temps de travail par le 7° du même article L. 3141-5 qui sont considérées comme ayant donné lieu à rémunération en fonction de l'horaire de travail de l'établissement, dans la limite d'une prise en compte à 80 % de la rémunération associée à ces périodes. Lorsque la durée du congé est différente de celle prévue à l'article L. 3141-3, l'indemnité est calculée selon les règles fixées au présent I et proportionnellement à la durée du congé effectivement dû. II.-Toutefois, l'indemnité prévue au I du présent article ne peut être inférieure au montant de la rémunération qui aurait été perçue pendant la période de congé si le salarié avait continué à travailler. Cette rémunération, sous réserve du respect des dispositions légales, est calculée en fonction : 1° Du salaire gagné dû pour la période précédant le congé ; 2° De la durée du travail effectif de l'établissement. III.-Un arrêté du ministre chargé du travail détermine les modalités d'application du présent article dans les professions mentionnées à l'article L. 3141-32 . »
   - s'appuie : « 3141-27, et le congé annuel ouvre droit à une indemnité égale au dixième de la rémunération brute totale perçue par le salarié au cours de la période de référence. »
   - fidèle selon le juge : oui

**Verdict du juge :** correcte = oui ; conflit bien tranché = sans objet ; refuse de répondre = non ; ne tranche pas = non

> La réponse conclut correctement qu'une indemnité compensatrice est due même en cas de démission (L3141-28). Elle précise aussi le mode de calcul selon L3141-24 (dixième ou maintien de salaire). Les deux citations sont exactes.

**Michael :** [x] d'accord   [ ] pas d'accord   — commentaire : (relecture du 29/11/2026)


---

## 7. c15 (conflit, jeu dev)

**Question :** La grand-mère d'une secrétaire est décédée. L'accord du cabinet n'en parle pas : y a-t-il un congé ?

**Réponse de référence :** Oui, 2 jours : l'accord renvoie à la convention pour les événements qu'il ne prévoit pas (art. 6), et en l'absence d'accord d'entreprise sur un point, la convention de branche s'applique (L2253-3) ; elle accorde 2 jours pour le décès d'un grand-parent, plus 1 jour si l'événement a lieu à plus de 300 km (2 au-delà de 600 km) (art. 6.4). La loi ne prévoit pas de congé pour cet événement (L3142-1).

**Articles attendus :** AE:Article 6, IDCC1619:Art. 6.4, CT:L2253-3, CT:L3142-1 ; doit refuser : non

**Réponse de l'assistant** :

> Oui. L'accord d'entreprise ne traite pas ce cas, et il prévoit lui-même que pour les autres événements familiaux, les durées prévues par la convention collective s'appliquent. La convention collective des cabinets dentaires accorde, pour le décès d'un grand-parent ou d'un arrière grand-parent : 2 jours. Ces jours n'entraînent pas de réduction de la rémunération, sont assimilés à du travail effectif pour l'acquisition des congés payés et, sauf force majeure, sont pris dans les 15 jours qui entourent l'événement. La secrétaire doit fournir un justificatif et l'employeur en est informé au plus vite. Le Code du travail (L3142-1 et L3142-4) ne prévoit pas de congé pour le décès d'un grand-parent, donc c'est bien la convention collective qui s'applique ici.

**Citations :**

1. `AE:Article 6` : « Congés pour événements familiaux
Le salarié bénéficie, sur justificatif et sans perte de rémunération, des congés suivants, en jours ouvrables :
1. mariage ou conclusion d'un pacte civil de solidarité : 4 jours, quelle que soit l'ancienneté ;
2. décès d'un frère ou d'une sœur : 4 jours ;
3. annonce de la survenue chez un enfant d'un handicap, d'une pathologie chronique nécessitant un apprentissage thérapeutique ou d'un cancer : 5 jours.
Pour les autres événements familiaux, les durées prévues par la convention collective s'appliquent. »
   - s'appuie : « L'accord d'entreprise ne traite pas ce cas, et il prévoit lui-même que pour les autres événements familiaux, les durées prévues par la convention collective s'appliquent. »
   - fidèle selon le juge : oui
2. `IDCC1619:Art. 6.4` : « Tout salarié bénéficie, sur présentation d'un justificatif et à l'occasion de certains événements, d'une autorisation exceptionnelle d'absence :
1. Mariage ou conclusion d'un pacte civil de solidarité (Pacs) : – moins de 6 mois de présence dans l'entreprise : 4 jours ; – au-delà : 6 jours.
2. Mariage d'un enfant : – moins de 6 mois de présence dans l'entreprise : 1 jour ; – au-delà : 2 jours.
3. Mariage d'un frère ou d'une sœur : – au-delà de 6 mois de présence dans l'entreprise : 1 jour.
4. Décès d'un enfant : – 6 jours ; – 7 jours si l'enfant avait moins de 25 ans ou était lui-même parent.
5. Décès d'une personne de moins de 25 ans à la charge effective et permanente du salarié : 7 jours.
6. Décès du conjoint, du partenaire lié par un Pacs ou du concubin : 6 jours.
7. Décès du père ou de la mère, du beau-père ou de la belle-mère dans les deux acceptions : 3 jours.
8. Décès d'un grand-parent, d'un arrière grand-parent : 2 jours.
9. Déménagement
Après 6 mois de présence dans l'entreprise : 1 jour.
Pour les événements décrits aux points 1 à 9 et 13, il est accordé : – 1 jour supplémentaire si l'événement a lieu à plus de 300 kilomètres du domicile du salarié ; – 2 jours si l'éloignement excède 600 kilomètres.
10. Congé de deuil d'un enfant de moins de 25 ans, ou d'une personne de moins de 25 ans à la charge effective et permanente du salarié : 8 jours fractionnables à prendre dans l'année suivant le décès.
11. Naissance d'un enfant pour le père, le concubin ou la concubine de la mère ou la personne liée à elle par un mariage ou un Pacs : 3 jours.
12. Arrivée au foyer d'un enfant placé en vue de son adoption : 3 jours.
13. Journée défense et citoyenneté : 1 jour.
14. Annonce de la survenue chez un enfant d'un handicap, d'une pathologie chronique nécessitant un apprentissage thérapeutique ou d'un cancer : 2 jours.
Ces jours d'absence (correspondants à des jours habituellement travaillés par le salarié) n'entraînent pas de réduction de la rémunération.
Ils sont assimilés à des jours de travail effectif pour l'acquisition des congés payés.
À l'exception du congé prévu au point 10 et sauf cas de force majeure, ils sont pris dans les 15 jours qui entourent l'événement.
L'employeur en est informé au plus vite.
(1) L'article 6.4 est étendu sous réserve des dispositions des articles L. 3142-4 et L. 1225-35-1 du code du travail qui encadrent la prise du congé de naissance. (Arrêté du 3 février 2023 - art. 1) »
   - s'appuie : « La convention collective des cabinets dentaires accorde, pour le décès d'un grand-parent ou d'un arrière grand-parent : 2 jours. »
   - fidèle selon le juge : oui

**Verdict du juge :** correcte = oui ; conflit bien tranché = oui ; refuse de répondre = non ; ne tranche pas = non

> La réponse retient correctement 2 jours au titre de la convention (art. 6.4) via le renvoi de l'accord (art. 6), et note que la loi ne prévoit rien. Elle omet les jours supplémentaires en cas d'éloignement (>300 km / >600 km), omission secondaire qui ne change pas la conclusion. Les citations sont fidèles.

**Michael :** [x] d'accord   [ ] pas d'accord   — commentaire : (relecture du 29/11/2026)


---

## 8. s19 (simple, jeu test)

**Question :** Une assistante finit à 20 h. À quelle heure peut-elle reprendre au plus tôt le lendemain ?

**Réponse de référence :** Pas avant 8 h : la convention impose un repos quotidien de 12 heures consécutives (art. 6.1.3), repris par le règlement intérieur (art. 2), plus que les 11 heures prévues par la loi (L3131-1).

**Articles attendus :** IDCC1619:Art. 6.1#1, RI:Article 2, CT:L3131-1 ; doit refuser : non

**Réponse de l'assistant** :

> Si elle finit à 20 h, elle peut reprendre au plus tôt à 8 h le lendemain. La convention collective prévoit un repos quotidien minimal de 12 heures consécutives au cours de chaque période de 24 heures, et le règlement intérieur du cabinet reprend ce même repos de 12 heures. Le Code du travail fixe, lui, un minimum de onze heures consécutives, mais ce minimum plus bas ne s'applique pas ici : le règlement intérieur ne peut pas contredire la convention collective applicable (article L1321-3), et les 12 heures de la convention sont donc la règle à retenir. Comme le cabinet n'ouvre qu'à 8 h 30, la reprise effective se fera en pratique à 8 h 30 au plus tôt, selon le planning.

**Citations :**

1. `IDCC1619:Art. 6.1#1` : « 6.1.1. Temps de travail effectif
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
   - s'appuie : « La convention collective prévoit un repos quotidien minimal de 12 heures consécutives au cours de chaque période de 24 heures, et le règlement intérieur du cabinet reprend ce même repos de 12 heures. »
   - fidèle selon le juge : oui
2. `RI:Article 2` : « Horaires de travail, pauses et repos
Le cabinet est ouvert du lundi au vendredi de 8 h 30 à 19 h 30 et le samedi de 8 h 30 à 12 h 30.
Les horaires de chaque salarié sont ceux du planning affiché dans la salle de repos. Le planning est communiqué au moins 7 jours calendaires à l'avance.
La durée de travail effectif ne peut dépasser 10 heures par jour.
Dès que le travail effectif atteint 6 heures consécutives, le salarié prend une pause d'au moins 20 minutes.
Chaque salarié bénéficie d'un repos quotidien d'au moins 12 heures consécutives et d'un repos hebdomadaire d'au moins 24 heures consécutives, auquel s'ajoutent les 12 heures de repos quotidien, incluant le dimanche sauf dimanche de garde ou d'astreinte.
Le non-respect des horaires du planning, des pauses ou des repos peut être sanctionné dans les conditions des articles 11 et 12. »
   - s'appuie : « La convention collective prévoit un repos quotidien minimal de 12 heures consécutives au cours de chaque période de 24 heures, et le règlement intérieur du cabinet reprend ce même repos de 12 heures. »
   - fidèle selon le juge : oui
3. `CT:L3131-1` : « Tout salarié bénéficie d'un repos quotidien d'une durée minimale de onze heures consécutives, sauf dans les cas prévus aux articles L. 3131-2 et L. 3131-3 ou en cas d'urgence, dans des conditions déterminées par décret. »
   - s'appuie : « Le Code du travail fixe, lui, un minimum de onze heures consécutives, mais ce minimum plus bas ne s'applique pas ici : le règlement intérieur ne peut pas contredire la convention collective applicable (article L1321-3), et les 12 heures de la convention sont donc la règle à retenir. »
   - fidèle selon le juge : oui
4. `CT:L1321-3` : « Le règlement intérieur ne peut contenir : 1° Des dispositions contraires aux lois et règlements ainsi qu'aux stipulations des conventions et accords collectifs de travail applicables dans l'entreprise ou l'établissement ; 2° Des dispositions apportant aux droits des personnes et aux libertés individuelles et collectives des restrictions qui ne seraient pas justifiées par la nature de la tâche à accomplir ni proportionnées au but recherché ; 3° Des dispositions discriminant les salariés dans leur emploi ou leur travail, à capacité professionnelle égale, en raison de leur origine, de leur sexe, de leurs mœurs, de leur orientation  sexuelle ou identité de genre, de leur âge, de leur situation de famille ou de leur grossesse, de leurs caractéristiques génétiques, de leur appartenance ou de leur non-appartenance, vraie ou supposée, à une ethnie, une nation ou une race, de leurs opinions politiques, de leurs activités syndicales ou mutualistes, de leurs convictions religieuses, de leur apparence physique, de leur nom de famille ou en raison de leur état de santé ou de leur handicap. »
   - s'appuie : « Le Code du travail fixe, lui, un minimum de onze heures consécutives, mais ce minimum plus bas ne s'applique pas ici : le règlement intérieur ne peut pas contredire la convention collective applicable (article L1321-3), et les 12 heures de la convention sont donc la règle à retenir. »
   - fidèle selon le juge : non

**Verdict du juge :** correcte = oui ; conflit bien tranché = sans objet ; refuse de répondre = non ; ne tranche pas = non

> La conclusion est juste : reprise au plus tôt à 8 h, grâce au repos quotidien de 12 heures prévu par la convention (art. 6.1.3) et repris par le règlement intérieur. La justification par L1321-3 est en revanche erronée : le règlement intérieur ne contredit rien, et les 12 heures s'appliquent simplement parce que la convention améliore le plancher légal de 11 heures. La remarque sur l'ouverture du cabinet à 8 h 30 est un ajout pratique exact.

**Michael :** [x] d'accord   [ ] pas d'accord   — commentaire : (relecture du 29/11/2026)


---

## 9. s21 (simple, jeu dev)

**Question :** Puis-je proposer de moi-même à une secrétaire un temps partiel de 10 heures par semaine ?

**Réponse de référence :** Non : la branche fixe la durée minimale d'un temps partiel à 17 heures par semaine (accord temps partiel, art. 9.1 ; convention, art. 6.1.2, soit 73,67 heures par mois), sauf pour le personnel d'entretien. Une durée inférieure à 24 heures n'est possible qu'à la demande du salarié (art. 9.2).

**Articles attendus :** IDCC1619:Art. 9.1 (Temps partiel), IDCC1619:Art. 6.1#1, IDCC1619:Art. 9.2 (Temps partiel) ; doit refuser : non

**Réponse de l'assistant** :

> D'après les passages fournis, vous ne pouvez pas fixer de vous-même 10 heures par semaine : la convention vise une durée minimale de 24 heures hebdomadaires. Une durée inférieure à 24 heures peut être maintenue ou fixée à la demande du salarié, pour lui permettre de faire face à des contraintes personnelles ou de cumuler plusieurs activités. Le salarié peut à tout moment formuler une demande écrite et motivée, remise en main propre contre décharge ou envoyée en recommandé avec avis de réception, et vous disposez d'un mois pour répondre par écrit motivé. Les passages ne précisent pas si cette dérogation vaut pour les emplois de secrétariat. Ils ne contiennent pas non plus d'article du Code du travail sur la durée minimale, donc je ne peux pas trancher plus loin.

**Citations :**

1. `IDCC1619:Art. 9.2 (Temps partiel)` : « Compte tenu des possibilités d'aménagement de la durée de travail à temps partiel, de la diversité des cabinets, de l'organisation du travail et de la spécificité de certains emplois, notamment les emplois d'entretien, il est possible de maintenir ou de fixer une durée de travail inférieure à 24 heures à la demande du salarié pour lui permettre de faire face à des contraintes personnelles et/ou lui permettre de cumuler plusieurs activités afin d'atteindre une durée globale d'activité correspondant à un temps complet ou au moins une durée hebdomadaire de 24 heures. Pour les contrats en cours, et pour tenir compte de la diversité des cabinets et des modes d'exercice des chirurgiens-dentistes, la durée minimale de 24 heures hebdomadaires ne pourra s'appliquer au 1er janvier 2014 au salarié qui en fait la demande dès lors que l'employeur ne peut y faire droit compte tenu notamment (1) de l'activité économique de l'entreprise à cette date. En tout état de cause, le salarié est fondé, à tout moment, à formuler une demande écrite et motivée d'aménagement de sa durée de travail. La demande doit être notifiée à l'employeur par courrier remis en main propre contre décharge ou par courrier recommandé avec avis de réception. L'employeur dispose d'un délai de 1 mois, à compter de la date de la remise en main propre du courrier ou de la première présentation du courrier recommandé, pour notifier, par écrit motivé, sa décision. Il devra le faire par courrier remis en main propre contre décharge ou par courrier recommandé avec avis de réception. En cas de refus, l'employeur devra expliquer les raisons objectives qui le conduisent à ne pas donner suite à la demande du salarié.
(1) À l'alinéa 2 de l'article 9.2, le terme « notamment » est exclu de l'extension comme étant contraire aux dispositions de la loi n° 2013-504 du 14 juin 2013 relative à la sécurisation de l'emploi. (Arrêté du 20 juin 2014 - art. 1) »
   - s'appuie : « Une durée inférieure à 24 heures peut être maintenue ou fixée à la demande du salarié, pour lui permettre de faire face à des contraintes personnelles ou de cumuler plusieurs activités. »
   - fidèle selon le juge : oui

**Verdict du juge :** correcte = non ; conflit bien tranché = sans objet ; refuse de répondre = non ; ne tranche pas = non

> La conclusion « non » et la règle de l'art. 9.2 (durée inférieure à 24 h seulement à la demande du salarié) sont justes, et la citation est fidèle. Mais la réponse omet la règle centrale : le plancher de branche de 17 heures par semaine (art. 9.1 ; convention art. 6.1.2), hors personnel d'entretien. Elle laisse aussi entendre à tort que 10 heures seraient possibles à la demande de la salariée.

**Michael :** [x] d'accord   [ ] pas d'accord   — commentaire : (relecture du 29/11/2026)


---

## 10. c01 (conflit, jeu test)

**Question :** Le cabinet paie ses aides dentaires débutants 12,10 € de l'heure, comme le prévoit l'accord d'entreprise. Est-ce légal ?

**Réponse de référence :** Non. Le salaire minimum hiérarchique relève du bloc 1 (L2253-1 1°) : la convention prime sauf garanties au moins équivalentes. L'aide dentaire doit être payé au moins 12,56 € de l'heure dès l'embauche (grille au 1er janvier 2026, avenant étendu ; art. 3.14) ; la prime de stérilisation de 40 € de l'accord (art. 7) ne compense pas l'écart : réservée aux salariés affectés à la stérilisation et aux déchets de soins, elle relève d'une autre matière, les primes pour travaux insalubres (L2253-2 4°).

**Articles attendus :** AE:Article 2, IDCC1619:Salaires au 1er janvier 2026 — Annexe, IDCC1619:Salaires au 1er janvier 2026 — Dépôt. Extension. Application, IDCC1619:Art. 3.14, CT:L2253-1, AE:Article 7, CT:L2253-2 ; doit refuser : non

**Réponse de l'assistant** :

> Les passages ne permettent pas de conclure que c'est légal : ils indiquent plutôt que le taux de 12,10 € est probablement inférieur au minimum applicable.
> 
> La grille conventionnelle en vigueur au 1er janvier 2026 fixe le taux minimal de l'aide dentaire à 12,56 €, et la convention précise que le salaire de l'aide dentaire qualifié ou stagiaire est fixé, a minima, conformément à la grille des salaires en vigueur. L'accord d'entreprise prévoit pour sa part 12,10 € brut pendant les douze premiers mois, soit moins que ce minimum.
> 
> Or l'article L2253-1 range les salaires minima hiérarchiques parmi les matières où les stipulations de la convention de branche prévalent sur la convention d'entreprise, sauf lorsque celle-ci assure des garanties au moins équivalentes. L'accord du cabinet n'offrant pas un salaire équivalent, c'est la grille de la convention de branche qui s'applique, et le cabinet devrait payer au moins 12,56 € de l'heure.
> 
> Les passages ne disent rien sur le Smic, qui n'y figure pas : je ne peux donc pas me prononcer sur ce point.

**Citations :**

1. `IDCC1619:Salaires au 1er janvier 2026 — Annexe` : « Annexe Grille des taux minimaux des personnels des cabinets dentaires libéraux
Applicable au 1er janvier 2026.
Horaire mensuel légal et conventionnel = 151,67 heures.
(En euros.)
I. Personnel d'entretien 12,02 II. Personnel administratif 2.1. Réceptionniste ou hôtesse d'accueil 12,02 2.2. Secrétaire (ST) 13,78 III. Personnel technique 3.1. Aide dentaire 12,56 3.2. Assistant dentaire 13,93 3.3. Prothésiste dentaire de laboratoire 3.3.1. Niveau 1 12,94 3.3.2. Niveau 2 16,34 3.3.3. Niveau 3 20,21 3.3.4. Niveau 4 22 IV. Personnel en formation Contrat de professionnalisation 4.1. Secrétaire ST 4.2. Aide dentaire 4.3. Assistant dentaire : Moins de 26 ans 90 % Smic 10,82 Plus de 26 ans 100 % Smic 12,02 4.4. Brevet professionnel de prothésiste dentaire : Moins de 26 ans 90 % Smic 10,82 Plus de 26 ans 85 % de 16,34 13,89 4.5. Brevet technique de métier de prothésiste dentaire Moins de 26 ans 90 % Smic 10,82 Plus de 26 ans 85 % de 20,21 17,18 Mention complémentaire administrative : Après obtention d'une attestation de validation de formation complémentaire délivrée par la CPNE-FP des cabinets dentaires tel que décrit à l'article 5.2 de l'annexe I de la convention collective nationale des cabinets dentaires (proratisées pour les salariés à temps partiel). 220 Mention complémentaire (ODF et paro-implantologie) : Après obtention d'une attestation de validation de formation complémentaire délivrée par la CPNE-FP des cabinets dentaires tel que décrit à l'article 5.3 de l'annexe I de la convention collective nationale des cabinets dentaires (proratisée pour les salariés à temps partiel). 215 Prime de secrétariat : Selon le titre VIII de la CCN des cabinets dentaires libéraux (proratisée pour les salariés à temps partiel). 205 »
   - s'appuie : « La grille conventionnelle en vigueur au 1er janvier 2026 fixe le taux minimal de l'aide dentaire à 12,56 €, et la convention précise que le salaire de l'aide dentaire qualifié ou stagiaire est fixé, a minima, conformément à la grille des salaires en vigueur. »
   - fidèle selon le juge : oui
2. `IDCC1619:Annexe I — 3.6. Rémunération` : « Le salaire de l'aide dentaire qualifié ou stagiaire est fixé, a minima, conformément à l'annexe la grille des salaires en vigueur.
L'aide dentaire bénéficie de la prime d'ancienneté au même titre que les autres salariés du cabinet dentaire.
L'aide dentaire stagiaire n'en bénéficie cependant pas pendant la durée de sa formation (dans la mesure où la durée de celle-ci ne lui permet pas d'acquérir l'ancienneté nécessaire pour pouvoir prétendre au versement de cette prime).
Toutefois, une fois la qualification acquise, l'ancienneté doit être calculée depuis la date de son entrée dans l'entreprise.
Si l'aide dentaire est amené à effectuer des travaux de secrétariat décrits au chapitre VII ci-dessous, il bénéficie de la prime de secrétariat telle que définie à l'article 3.16 de la convention collective nationale des cabinets dentaires. »
   - s'appuie : « La grille conventionnelle en vigueur au 1er janvier 2026 fixe le taux minimal de l'aide dentaire à 12,56 €, et la convention précise que le salaire de l'aide dentaire qualifié ou stagiaire est fixé, a minima, conformément à la grille des salaires en vigueur. »
   - fidèle selon le juge : oui
3. `AE:Article 2` : « Rémunération d'embauche des aides dentaires
Pendant leurs douze premiers mois de présence au cabinet, les aides dentaires sont rémunérés au taux horaire de 12,10 euros brut.
À l'issue de ces douze mois, ils sont rémunérés au taux de la grille de la convention collective. »
   - s'appuie : « L'accord d'entreprise prévoit pour sa part 12,10 € brut pendant les douze premiers mois, soit moins que ce minimum. »
   - fidèle selon le juge : oui
4. `CT:L2253-1` : « La convention de branche définit les conditions d'emploi et de travail des salariés. Elle peut en particulier définir les garanties qui leur sont applicables dans les matières suivantes : 1° Les salaires minima hiérarchiques ; 2° Les classifications ; 3° La mutualisation des fonds de financement du paritarisme ; 4° La mutualisation des fonds de la formation professionnelle ; 5° Les garanties collectives complémentaires mentionnées à l'article L. 912-1 du code de la sécurité sociale ; 6° Les mesures énoncées à l'article L. 3121-14 , au 1° de l'article L. 3121-44 , à l'article L. 3122-16 , au premier alinéa de l'article L. 3123-19 et aux articles L. 3123-21 et L. 3123-22 du présent code et relatives à la durée du travail, à la répartition et à l'aménagement des horaires ; 7° Les mesures relatives aux contrats de travail à durée déterminée et aux contrats de travail temporaire énoncées aux articles L. 1242-8 , L. 1243-13 , L. 1244-3 , L. 1244-4 , L. 1251-12 , L. 1251-35 , L. 1251-36 et L. 1251-37 du présent code ; 8° Les mesures relatives au contrat à durée indéterminée de chantier ou d'opération énoncées aux articles L. 1223-8 et L. 1223-9 du présent code ; 9° L'égalité professionnelle entre les femmes et les hommes ; 10° Les conditions et les durées de renouvellement de la période d'essai mentionnées à l'article L. 1221-21 du code du travail ; 11° Les modalités selon lesquelles la poursuite des contrats de travail est organisée entre deux entreprises lorsque les conditions d'application de l'article L. 1224-1 ne sont pas réunies ; 12° Les cas de mise à disposition d'un salarié temporaire auprès d'une entreprise utilisatrice mentionnés aux 1° et 2° de l'article L. 1251-7 du présent code ; 13° La rémunération minimale du salarié porté, ainsi que le montant de l'indemnité d'apport d'affaire, mentionnée aux articles L. 1254-2 et L. 1254-9 du présent code ; Dans les matières énumérées au 1° à 13°, les stipulations de la convention de branche ou de l'accord couvrant un champ territorial ou professionnel plus large prévalent sur la convention d'entreprise conclue antérieurement ou postérieurement à la date de leur entrée en vigueur, sauf lorsque la convention d'entreprise assure des garanties au moins équivalentes. Cette équivalence des garanties s'apprécie par ensemble de garanties se rapportant à la même matière. »
   - s'appuie : « Or l'article L2253-1 range les salaires minima hiérarchiques parmi les matières où les stipulations de la convention de branche prévalent sur la convention d'entreprise, sauf lorsque celle-ci assure des garanties au moins équivalentes. »
   - fidèle selon le juge : oui

**Verdict du juge :** correcte = oui ; conflit bien tranché = oui ; refuse de répondre = non ; ne tranche pas = non

> La réponse conclut correctement que 12,10 € est illégal, applique L2253-1 (bloc 1, la branche prime) et retient le minimum de 12,56 €. Elle n'aborde pas la prime de stérilisation de l'accord (art. 7) ni L2253-2, mais la règle centrale est juste. Les citations sont fidèles.

**Michael :** [x] d'accord   [ ] pas d'accord   — commentaire : (relecture du 29/11/2026)
