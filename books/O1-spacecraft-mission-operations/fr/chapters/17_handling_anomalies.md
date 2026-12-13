# Chapitre 17 — Traitement des anomalies

> **Prérequis recommandés.** ECSS-E-ST-70C (Ground systems and operations), clause 5.8.2.3 (commission d'examen des anomalies) et annexe H (rapport d'anomalie d'exploitation) ; ECSS-E-ST-70-41C (Telemetry and telecommand packet utilization), services 5, 12 et 19. Ce chapitre s'appuie sur la conception de la gestion des pannes présentée au chapitre 18 de *Conception concourante d'engins spatiaux* (§18.3, « Architecture FDIR », et §18.5, « Processus de traitement des anomalies »), qu'il ne répète pas. Dans ce livre, il utilise le mode survie et les niveaux de gestion des pannes d'EOSAT-1 (chapitre 2, §2.9), les services de surveillance bord et événement-action (chapitre 3), l'annonce d'anomalie (chapitre 5, §5.6), les limites, les alarmes et le lien alarme-fiche (chapitre 6, §6.6–6.7), le tri sol-ou-satellite d'un passage muet (chapitre 10, §10.5) ainsi que la fiche d'anomalie et la commission d'examen (chapitre 11, §11.6).

Tôt ou tard, le satellite fait quelque chose que personne n'avait prévu. Une tension baisse plus vite que la prévision, un passage commence muet, une roue s'arrête, une commande est refusée. La façon dont l'équipe réagit dans les premières minutes décide si l'événement deviendra une ligne du journal des anomalies ou la fin de la mission. Ce chapitre expose la méthode avec laquelle toute anomalie est traitée, quelle que soit son ampleur : détecter, mettre en sécurité, diagnostiquer, rétablir, clore. Il examine ensuite la détection, l'isolation et la reprise des pannes (FDIR) du côté opérateur de la console, la frontière entre contingence et urgence, la question de savoir si la panne est au sol ou en orbite, les défaillances en cascade et la manière dont les personnes décident sous la pression du temps. Il se termine par trois cas d'illustration sur EOSAT-1 et quatre cas réels tirés de rapports d'enquête publics. Les fiches de contingence elles-mêmes sont reproduites au chapitre 18 et les fiches d'urgence au chapitre 19.

## Objectifs d'apprentissage

À la fin de ce chapitre, vous serez capable de :

1. Appliquer la méthode d'anomalie en cinq étapes à une anomalie de télémesure d'EOSAT-1 et énoncer le produit de chaque étape
2. Expliquer ce que fait chaque niveau de la gestion des pannes d'EOSAT-1, et déterminer à partir de la télémesure et des événements ce que l'autonomie de bord a déjà fait
3. Distinguer une contingence d'une urgence à l'aide du délai jusqu'au prochain contact et du délai avant dommage
4. Distinguer une panne du segment sol d'une panne du satellite à l'aide d'éléments de preuve indépendants, dont la balise en ultra-haute fréquence (UHF)
5. Remonter une défaillance en cascade jusqu'à son premier événement et séparer la panne primaire de ses conséquences
6. Reconnaître les pièges décisionnels de la pression du temps et appliquer les pratiques d'équipe qui les contrent

---

## 17.1 Qu'est-ce qu'une anomalie ?

Une **anomalie** est tout écart par rapport au comportement attendu, du satellite ou du segment sol. La définition est volontairement large. Une température de batterie de deux degrés au-dessus de sa tendance, une station qui n'accroche pas, une télécommande refusée avec un code d'échec et un satellite qui passe de lui-même en mode survie sont tous des anomalies. Ce qu'ils ont en commun, c'est la surprise : l'équipe n'est plus là où son plan disait qu'elle serait.

Une **défaillance** est plus étroite : un équipement ou une fonction qui ne remplit plus son rôle. La plupart des anomalies ne sont pas des défaillances. Beaucoup se révèlent être une limite erronée, une prévision périmée, un écran qui affiche une ancienne valeur, ou le satellite qui fait exactement ce que ses concepteurs avaient voulu dans une situation que l'équipe d'exploitation n'avait pas prévue. Traiter chaque anomalie comme une défaillance conduit à envoyer des commandes dont le satellite n'avait pas besoin ; traiter une défaillance comme « juste une anomalie » conduit à l'erreur inverse.

### 17.1.1 Contingence et urgence

Les deux termes décrivent la réponse plutôt que l'événement.

- Une **contingence** est une anomalie dotée d'une réponse prévue qui suppose que le satellite est en sécurité pour le moment. On a le temps de confirmer, de diagnostiquer et de faire le tour de table de la salle avant d'agir. Les fiches de contingence (CTG) portent ces réponses.
- Une **urgence** est une anomalie dans laquelle attendre est en soi un risque : si l'équipe ne fait rien pendant ce passage, le satellite risque de ne plus être en sécurité au suivant. Le directeur de vol (DV) prend la conduite directe, la fiche d'urgence (EMG) est exécutée sur-le-champ, et le tour de table GO/NO-GO habituel est remplacé par l'ordre direct du DV, consigné avec sa raison (chapitre 4, §4.4.5).

Le même événement peut relever de l'une ou de l'autre, selon l'état du satellite et le temps disponible. La section 17.4 donne le critère.

### 17.1.2 Trois lieux où peut se trouver une panne

Une anomalie a l'une de trois origines, et la méthode les traite toutes trois de la même manière.

1. **Le satellite.** Un équipement tombe en panne, se dégrade ou sort de son modèle : un roulement de roue s'use, une chaîne de cellules solaires s'ouvre, une cellule mémoire bascule.
2. **Le segment sol.** Une antenne de station cesse de poursuivre, une prévision est périmée, un étalonnage de la base de données est faux, une liaison réseau tombe. Le satellite est en bonne santé, mais le sol voit une panne.
3. **L'exploitation.** L'équipe envoie une commande qu'elle ne voulait pas envoyer, charge une valeur fausse, suit une procédure qui ne correspond plus au logiciel de bord, ou lit mal un écran. Les rapports d'enquête publics reviennent sans cesse à cette catégorie ; deux des quatre cas réels du §17.9 en relèvent.

La troisième catégorie est inconfortable, et c'est pour elle que la méthode insiste pour revoir les dernières commandes envoyées avant de supposer quoi que ce soit d'autre.

### 17.1.3 Gravité

Chaque anomalie reçoit une gravité dès qu'elle est confirmée. Ce livre utilise l'échelle à quatre couleurs du chapitre 18 de *Conception concourante d'engins spatiaux*, §18.5.1, pour que l'équipe de conception et l'équipe d'exploitation parlent le même langage. Le tableau 17.1 présente l'échelle telle que l'équipe d'EOSAT-1 l'utilise ; sa dernière colonne indique la famille de fiches qui accompagne chaque niveau. Les fiches de contingence et d'urgence impriment leur gravité en toutes lettres dans le bandeau de la fiche.

**Tableau 17.1** — Gravité des anomalies sur EOSAT-1 : ce que signifie chaque niveau, qui le déclare et ce que fait l'équipe.

| Gravité | Signification pour EOSAT-1 | Délai de réponse | Déclarée par | Réponse type |
|---|---|---|---|---|
| **Vert** | Information : un paramètre hors de sa plage attendue mais dans ses limites ; aucune action du satellite | Jour ouvré suivant | Titulaire de la console, consigné | Fiche d'anomalie ; revue des tendances (chapitre 11) |
| **Jaune** | Une fonction dégradée ou une limite jaune ; le satellite a pu agir localement (délestage, équipement basculé) | Pendant le passage en cours ou le suivant | DV | Fiche de contingence au niveau jaune ; aucune nouvelle activité tant que ce n'est pas compris |
| **Orange** | Un changement de mode par le satellite (mode survie) ou une perte de redondance ; impact sur la mission | Maintenant, pendant le passage | DV | Fiche de contingence au niveau orange ; responsable de mission informé |
| **Rouge** | La survie du satellite est en jeu avant le prochain contact | Immédiat | DV | Fiche d'urgence, conduite directe par le DV ; rappel de l'équipe d'urgence |

*[Source : *Conception concourante d'engins spatiaux*, chapitre 18, §18.5.1 (échelle et autorités), adapté à EOSAT-1 ; champ de gravité des fiches : cards/SCHEMA.md]*

La gravité mesure les conséquences plutôt que l'ampleur de l'écart de télémesure. Une température de roue supérieure de 3 °C à sa limite jaune, sur un satellite à qui il reste trois roues saines, est jaune ; une baisse inexpliquée de 0,3 V de la tension du bus au milieu d'une éclipse, avec une batterie déjà au tiers de sa charge, peut être orange.

---

## 17.2 La méthode

Toute anomalie est traitée avec les cinq mêmes étapes (tableau 17.2). Les étapes ne changent pas avec la gravité ; seuls le rythme et l'autorité changent. L'ordre compte plus que tout le reste dans la méthode : le satellite est mis en sécurité *avant* que la cause soit connue, et il n'est rétabli *qu'après* qu'elle l'a été.

**Tableau 17.2** — La méthode d'anomalie en cinq étapes.

| Étape | Question | Ce que fait l'équipe | Qui | Produit |
|---|---|---|---|---|
| **1. Détecter** | Quelque chose ne va-t-il pas, et à quel point ? | Confirmer que l'indication est réelle ; l'associer à une fiche ; l'annoncer ; lui donner une gravité | N'importe quelle console ; le DV déclare la gravité | Anomalie ouverte dans le journal d'exploitation |
| **2. Mettre en sécurité** | Le satellite survivra-t-il jusqu'au prochain contact ? | Établir ce que l'autonomie de bord a déjà fait ; exécuter la fiche correspondante, ou placer le satellite dans son état le plus prudent | Responsable de la fiche ; le DV donne le GO | Un état stable ; du temps gagné |
| **3. Diagnostiquer** | Que s'est-il passé, et pourquoi ? | Reconstituer la chronologie ; écarter le sol ; tester une hypothèse à la fois | Consoles concernées ; équipe d'appui ; DV | Cause première, ou candidates classées avec éléments de preuve |
| **4. Rétablir** | Comment revenir sans aggraver les choses ? | Supprimer ou inhiber la cause ; restaurer pas à pas, chaque pas vérifié | Responsable de la fiche ; le DV donne le GO à chaque pas | État d'avant l'anomalie, ou état dégradé accepté |
| **5. Clore** | Que change-t-on pour que cela ne se reproduise pas ? | Compléter le rapport d'anomalie ; transformer chaque enseignement en modification suivie | DV ; responsables des modifications | Fiche close ; modifications suivies |

*[Source : *Conception concourante d'engins spatiaux*, chapitre 18, §18.5.2 (les cinq étapes) ; ECSS-E-ST-70C, clause 5.8.2.3 et annexe H (rapport et examen des anomalies)]*

<!-- FIG: Flow diagram of the five-step method as a horizontal chain of five boxes (Detect → Make safe → Diagnose → Recover → Close out). Under each box, its question in italics. A feedback arrow from Diagnose back to Make safe labelled "new evidence: the state is not safe". A feedback arrow from Recover back to Diagnose labelled "recurrence or unexpected result". A bracket over Detect + Make safe labelled "minutes: in the pass"; over Diagnose + Recover "hours to days: between passes, with the backroom"; over Close out "days to weeks: review board (Chapter 11)". A side box under Make safe: "On-board autonomy may already have done this — find out first". House style. Source: Table 17.2. -->

![Figure 17.1](figures/out/fig_b2_17_1_anomaly_method.png)

**Figure 17.1** — La méthode d'anomalie. La détection et la mise en sécurité ont lieu pendant le passage ; le diagnostic et la reprise ont généralement lieu entre les passages ; la clôture a lieu après l'événement. De nouveaux éléments peuvent à tout moment ramener l'équipe une étape en arrière.

### 17.2.1 Détecter

La détection commence par une alarme, un rapport d'événement, une forme sur une courbe, ou le sentiment d'un opérateur que quelque chose ne va pas. La première tâche est de **confirmer** l'indication avant d'y réagir.

- **La valeur est-elle réelle ?** Un paramètre peut être périmé (le rapport qui le porte s'est arrêté), invalide (sa condition de validité est fausse), mal étalonné, ou décodé à partir d'une trame corrompue. Le chapitre 6, §6.6, explique comment le système de contrôle de mission (MCS) signale la péremption et la validité. Un échantillon isolé hors limites, alors que tous les paramètres associés sont normaux, relève plus souvent d'un problème de télémesure que d'un problème du satellite.
- **Les paramètres associés concordent-ils ?** Une vraie sous-tension apparaît à la fois dans la tension du bus, la tension de la batterie, le courant de la batterie et l'état de charge (SoC). Une vraie hausse de température apparaît dans les capteurs voisins et dans le rapport cyclique des réchauffeurs.
- **Que dit la tendance ?** La tendance donne l'urgence. Une valeur qui a franchi une limite et reste stable pose un autre problème qu'une valeur qui l'a franchie et continue d'évoluer.

Une fois l'indication confirmée, l'opérateur fait l'annonce d'anomalie sur la boucle du directeur de vol, sous la forme fixe du chapitre 5, §5.6 : poste, paramètre, valeur et unité, limite, tendance. Le MCS propose la fiche la plus probablement applicable (chapitre 6, §6.7.7), mais ce lien n'est qu'un point de départ pour le diagnostic, et l'opérateur vérifie que l'encadré de déclenchement de la fiche est rempli avant de la nommer. Le DV attribue une gravité (tableau 17.1), et l'anomalie est ouverte dans le journal avec son heure de détection. L'entrée du journal est écrite sur le moment plutôt que reconstituée après le passage.

### 17.2.2 Mettre en sécurité

La seule question de l'étape 2 est de savoir si le satellite sera encore là, en bonne santé et commandable, au prochain contact. Le diagnostic peut attendre un jour ; une batterie à plat, non.

**Établir ce que le satellite a déjà fait.** Sur EOSAT-1, comme sur la plupart des satellites modernes, la gestion des pannes de bord agit généralement avant même que le sol ait vu l'alarme (§17.3). La console FDIR / Systèmes rend compte d'abord de l'état bord : quelles surveillances se sont déclenchées, quelles règles événement-action ont été exécutées, quelles lignes ont été délestées, si le mode a changé. La première mesure de mise en sécurité consiste souvent à confirmer que l'autonomie a fait ce qu'il fallait et à la laisser faire. Une fiche qui saute ce contrôle commande la coupure de charges que le satellite a déjà délestées, et les commandes sont refusées parce que les lignes d'alimentation sont déjà ouvertes. Les fiches d'EOSAT-1 contrôlent avant d'agir.

**Connaître le budget de temps.** Le réseau de cinq stations d'EOSAT-1 donne un intervalle médian entre contacts d'environ 33 minutes et un intervalle maximal d'environ 79 minutes ; chaque éclipse dure de 33 à 35 minutes, sans saison sans éclipse. Ces deux nombres fixent l'horizon de toute décision de mise en sécurité. Une batterie de 100 Wh portant la charge nominale moyenne sur l'orbite de 22,9 W consomme environ 13 Wh, soit 13 % de sa capacité, pendant une éclipse de 35 minutes ; un satellite qui a perdu ses générateurs solaires, ou qui se trouve dans une attitude où ils ne voient pas le Soleil, consomme autant toutes les 35 minutes tant que la situation dure.

*[Source : journal des valeurs (Contacts : intervalle médian et maximal ; Orbit : durée d'éclipse ; Battery : capacité ; Power profiles : charge nominale au bêta le plus défavorable). Les 13 Wh sont dérivés : 22,9 W × 35 min.]*

**Choisir l'état sûr le plus prudent.** Si une fiche correspond, elle définit l'état sûr. Si aucune ne correspond, l'équipe se replie sur l'état que choisirait le propre mode survie du satellite (chapitre 2, §2.9.4) : contrôle d'attitude en COARSE_SUN pour que les générateurs solaires fassent face au Soleil, charge utile et refroidisseur éteints, charges non essentielles délestées, réchauffeurs essentiels sous thermostat, télémesure au débit bas de routine. Un satellite dans cet état a un bilan de puissance positif et est thermiquement sûr en toute saison, ce qui donne à l'équipe le temps dont elle a besoin pour l'étape 3.

**N'envoyer rien qui ne puisse être vérifié.** Chaque commande de mise en sécurité est suivie d'un contrôle de télémesure avant la suivante. Une commande envoyée à l'aveugle, « pour voir si ça aide », modifie l'état d'un satellite que l'équipe ne comprend pas encore.

### 17.2.3 Diagnostiquer

Le satellite étant en sécurité, l'équipe établit ce qui s'est passé. Le diagnostic se fait généralement entre les passages, par la console concernée et ses ingénieurs d'appui, et il suit quatre habitudes.

**Reconstituer la chronologie.** Placer chaque événement sur un même axe de temps : les commandes envoyées, les événements et les actions événementielles de bord, les changements de mode, les événements d'orbite (entrée et sortie d'éclipse, acquisition et perte de station) et les écarts de télémesure. EOSAT-1 conserve son journal d'événements de bord à travers un redémarrage, et ses mémoires de paquets contiennent la télémesure de servitude enregistrée entre les contacts (chapitre 11, §11.2). La question de diagnostic la plus utile en exploitation est : *quelle est la dernière chose que nous avons faite, et quelle est la dernière chose que le satellite a faite de lui-même ?*

**Écarter le sol.** Une panne au sol peut ressembler à une panne du satellite, et elle peut être vérifiée sans rien envoyer au satellite. La section 17.5 donne les critères de discrimination.

**Séparer la première panne de ses conséquences.** Une sous-tension qui a délesté la ligne de l'émetteur, ce qui a rendu muet le passage suivant, est une seule panne avec trois symptômes. La première alarme vue par l'équipe n'est pas forcément le premier événement (§17.6).

**Tester une hypothèse à la fois.** Établir une liste classée des causes candidates, chacune avec les éléments pour et contre. Tester la candidate en tête avec l'action la moins intrusive qui permette de la discriminer, de préférence une demande de télémesure plutôt qu'une reconfiguration. Deux modifications faites ensemble produisent un résultat impossible à interpréter.

Pour une anomalie qu'aucune fiche ne décrit, le diagnostic et le plan de reprise vont devant une commission d'examen des anomalies (chapitre 11, §11.6.4), et toute nouvelle procédure écrite pour la reprise est validée avant d'être exécutée, aussi court que soit le circuit (chapitre 7, §7.6.4).

### 17.2.4 Rétablir

La reprise ramène le satellite là où il était avant l'anomalie, ou dans un état dégradé que le projet a accepté. Il suit trois règles.

1. **La reprise exige un diagnostic.** Sortir du mode survie sans savoir pourquoi le satellite y est entré est la façon la plus courante d'y entrer deux fois. Sur EOSAT-1, la gestion des pannes n'agit que pour mettre le satellite en sécurité ; le retour aux opérations nominales est toujours une décision du sol (chapitre 2, §2.9.4).
2. **Une modification à la fois, chacune vérifiée.** Les charges sont restaurées dans l'ordre inverse de celui de leur délestage, une par étape, avec contrôle de la télémesure avant la suivante. La reprise après un mode survie est autorisée une étape de restauration à la fois (chapitre 4, §4.4.3).
3. **Guetter la récidive.** La première orbite après une reprise, et surtout la première éclipse, font partie de la reprise. L'état final de la fiche inclut la période de surveillance.

Rétablir peut aussi signifier vivre avec la défaillance. Un satellite qui a perdu l'une de ses quatre roues vole sur trois (CTG-007) ; un satellite qui a perdu un senseur stellaire vole sur l'autre (CTG-008) ; une batterie dont un élément est défaillant vole avec un budget énergétique réduit (CTG-013). L'état dégradé accepté devient la nouvelle référence pour les limites, les plans et les tendances.

### 17.2.5 Clore

Une anomalie est close quand son rapport est complet et que chaque enseignement est devenu une modification suivie, avec un responsable et une date (tableau 17.3). La fiche d'anomalie, son cycle de vie et la commission d'examen font l'objet du chapitre 11, §11.6 ; la clôture est traitée ici comme une étape à part entière de la méthode plutôt que comme de la paperasse qui vient après.

**Tableau 17.3** — De l'enseignement d'une anomalie à la modification suivie.

| Enseignement | Devient | Responsable |
|---|---|---|
| Une fiche était fausse, manquante ou peu claire | Une révision de fiche, validée avant diffusion (chapitre 7, §7.5–7.6) | Exploitation |
| Un seuil ou une règle de bord était faux, ou manquant | Une modification de la configuration de surveillance ou événement-action | Logiciel de vol et analyse des défaillances de la conception |
| Une limite, un étalonnage ou un écran était faux | Une modification de la base de données (chapitre 6, §6.3) | Responsable de la base de données d'exploitation |
| Un rôle ou une autorité n'était pas clair | Une modification du tableau des postes ou de la matrice GO/NO-GO (chapitre 4) | Directeur de vol |
| Une faiblesse de conception a été trouvée | Une modification d'exigence ou une dérogation, ou une modification pour le satellite suivant | Projet ; l'équipe de conception de la mission suivante |

### 17.2.6 Six principes

La méthode s'accompagne de principes, chacun appris à ses dépens par une mission ou une autre.

- **Survivre d'abord.** À l'étape 2, la seule question est de savoir si le satellite sera encore là au prochain contact.
- **Écarter d'abord le sol.** C'est moins cher à vérifier, cela n'exige aucune commande, et une panne au sol diagnostiquée comme une panne du satellite conduit à des commandes dont le satellite n'avait pas besoin.
- **Ne jamais commander ce qu'on ne peut pas vérifier.** Chaque télécommande est suivie d'un contrôle de télémesure avant la suivante.
- **La reprise exige un diagnostic.** Ne sortir du mode survie que lorsqu'on sait pourquoi on y est entré.
- **Une modification à la fois.** Sinon, le résultat est illisible.
- **Respecter les verrouillages.** Une condition préalable de bord qui refuse une commande a généralement raison. On ne passe outre que sur l'autorité du DV, avec la raison consignée.

---

## 17.3 La gestion des pannes vue par l'opérateur

Le chapitre 18 de *Conception concourante d'engins spatiaux*, §18.3, décrit la FDIR telle que la voit le concepteur : une hiérarchie de détection et de réponse, du chien de garde matériel jusqu'au sol. L'opérateur voit la même hiérarchie par l'autre bout. À la console, la question est : « qu'est-ce que le satellite vient de faire, pourquoi, et qu'attend-il que je fasse ensuite ? ».

### 17.3.1 Quatre niveaux, vus du sol

La gestion des pannes d'EOSAT-1 fonctionne à quatre niveaux, de portée croissante et de rapidité décroissante (chapitre 2, §2.9.5). Le tableau 17.4 montre ce que l'opérateur voit de chacun.

**Tableau 17.4** — Les niveaux de gestion des pannes d'EOSAT-1 tels que les voit l'opérateur.

| Niveau | Portée et rapidité | Exemple sur EOSAT-1 | Ce que voit le sol | Ce que fait le sol |
|---|---|---|---|---|
| 0 — Équipement | Matériel, moins d'une seconde | Une ligne d'alimentation disjoncte sur surintensité en 50 ms | L'indicateur de disjonction de la ligne et son état dans la télémesure de servitude de puissance ; un événement | Confirme la disjonction, laisse la ligne coupée, exécute CTG-012 |
| 1 — Sous-système | Logiciel du sous-système, secondes | Un thermostat de réchauffeur ; la transition propre au sous-système d'attitude de l'amortissement des vitesses au pointage solaire | Les états de mode et de réchauffeurs changent dans la télémesure de servitude | En général rien : c'est la conception qui fonctionne |
| 2 — Système | Application de gestion des pannes de l'ordinateur, dizaines de secondes | Déclenchement de la surveillance bord ; exécution d'une règle événement-action ; délestage ; entrée en mode survie | Rapports de surveillance, événements, mot de mode, niveau de délestage, niveau d'alerte FDIR | Lit ce qui s'est déclenché, le confirme, exécute la fiche associée |
| 3 — Sol | L'équipe de contrôle du vol, minutes à heures | Toutes les fiches de ce livre | — | Diagnostique, rétablit, modifie les règles si elles étaient fausses |

*[Source : sim/configs/eosat1/manual/08_fdir.md §2.1 (niveaux et temps de réponse) ; simulation.yaml eps.overcurrent.trip_time_s (50 ms)]*

Deux conséquences en découlent. D'abord, quand le sol voit une alarme de niveau 2, le satellite a généralement déjà agi, souvent pendant un intervalle sans contact. Ensuite, ce que le sol sait de ce qui s'est passé provient presque entièrement de ce que le satellite a choisi d'enregistrer et de transmettre. Une action autonome qui ne laisse aucune trace dans les événements ou dans la télémesure de servitude enregistrée ne peut pas être diagnostiquée (*Conception concourante d'engins spatiaux*, chapitre 18, §18.3.5).

### 17.3.2 Surveillance bord

Le service de surveillance bord (service 12 de la norme d'utilisation des paquets, PUS) contrôle les paramètres par rapport à des limites à chaque cycle de traitement, entre les contacts comme pendant ceux-ci. EOSAT-1 embarque 38 définitions de surveillance. La plupart sont des bandes absolues avec un niveau d'avertissement et un niveau d'alarme : état de charge de la batterie, tension du bus, température de la batterie, vitesses des roues, erreur d'attitude, état des senseurs stellaires, biais gyrométrique, températures de la charge utile et du plan focal, température de l'amplificateur de puissance, charge de l'ordinateur, nombre de redémarrages, erreurs mémoire, remplissage de la mémoire de masse. Le propulseur montre comment deux niveaux sur un même paramètre se partagent le travail. La température du réservoir d'iode a une bande d'avertissement de −20 à 105 °C et une limite d'alarme à 110 °C, quelques kelvins sous les 113,7 °C où l'iode fond, et une règle événement-action surveille les deux et abandonne l'arc. Les autres surveillances de la propulsion portent sur l'iode restant (avertissement sous 40 g), l'impulsion spécifique estimée (sous 900 s, signe d'une poussée trop faible) et l'incrément de vitesse restant (sous 40 m/s, la réserve de retrait de service). Une perte d'iode n'a pas de surveillance propre. Le sol la détecte en comparant la tendance de l'iode au journal des poussées.

Quand un paramètre surveillé franchit une limite, le satellite envoie un rapport de surveillance et un rapport d'événement. Les limites propres du sol sur le même paramètre peuvent être réglées à la même valeur ou volontairement en avance sur elle (chapitre 6, §6.6.2).

Deux aspects de la surveillance bord comptent à la console.

- **Une surveillance peut déclencher une action.** Une règle événement-action peut être armée par une surveillance plutôt que par un événement. Désactiver une surveillance, pour un essai ou parce qu'elle est bruyante, désactive donc sans avertissement toute autonomie qui en dépend. Sur EOSAT-1, les règles de survitesse des roues, d'éblouissement des senseurs stellaires, de saturation du moment cinétique, de surchauffe de la batterie, de l'ordinateur, de l'amplificateur de puissance et du plan focal, de redémarrages répétés, d'erreurs mémoire, de surcharge de l'ordinateur, de mémoire charge utile pleine, d'erreurs de somme de contrôle d'image, ainsi que les abandons d'arc sur erreur d'attitude et sur réservoir hors bande, dépendent toutes de surveillances.
- **La persistance filtre les transitoires.** Une définition peut exiger que la condition persiste pendant un certain nombre de contrôles avant d'être signalée. Un paramètre qui franchit sa limite moins longtemps que cela ne déclenche pas de réponse, ce qui explique qu'un bref écart vu au sol puisse n'avoir aucun événement de bord correspondant.

*[Source : sim/configs/eosat1/monitoring/s12_definitions.yaml (38 définitions ; types de contrôle ; propulsion : bande et surchauffe du réservoir sur 0x0B04, iode, impulsion spécifique, incrément de vitesse) ; en-tête de monitoring/s19_rules.yaml (types de déclencheurs) et règles 8001–8002 ; manual/08_fdir.md §11]*

### 17.3.3 Règles événement-action

Le service événement-action (service 19 de la PUS) associe une condition de bord, un événement ou une violation de surveillance, à une fonction de bord que le satellite exécute sans opérateur dans la boucle. EOSAT-1 définit 30 règles, dont 29 sont activées dans la configuration de référence du livre. Le tableau 17.5 les regroupe selon ce qu'elles protègent.

**Tableau 17.5** — Les règles événement-action d'EOSAT-1 par fonction (configuration de référence du livre).

| Protège | Déclencheur, en clair | Action autonome |
|---|---|---|
| Énergie de la batterie | État de charge critique (sous 10 %) (trois règles) | Ligne de la charge utile coupée ; mode d'alimentation de la charge utile sur arrêt ; refroidisseur du plan focal éteint |
| Attitude | Enveloppe de moment cinétique saturée | Lancer une désaturation des roues |
| Attitude | Senseur stellaire 1 ou 2 aveuglé | Basculer sur l'autre senseur |
| Attitude | Survitesse d'une roue (quatre règles) | Désactiver cette roue |
| Attitude | Erreur d'attitude élevée | Mode survie — **règle désactivée** dans la configuration de référence |
| Thermique | Surchauffe du plan focal | Ligne de la charge utile coupée ; charge utile en attente |
| Thermique | Surchauffe de la batterie | Amplificateur de puissance bande S éteint |
| Thermique | Surchauffe de l'ordinateur | Ordinateur en mode survie |
| Radio | Accrochage montant perdu et retrouvé en moins de 60 s | Augmenter la puissance de l'émetteur |
| Radio | Aucune télécommande acceptée depuis 24 h | Basculer sur l'autre transpondeur (et de nouveau toutes les 24 h) |
| Radio | Surchauffe de l'amplificateur de puissance | Amplificateur de puissance éteint |
| Ordinateur | Redémarrage ; redémarrages répétés ; erreurs mémoire ; surcharge de l'ordinateur | Rapport de diagnostic de l'ordinateur ; basculement sur le bus de données redondant ; nettoyage de la mémoire ; ordinateur en mode survie |
| Données charge utile | Mémoire pleine ; erreurs de somme de contrôle | Ligne de la charge utile coupée, ce qui arrête la prise de vue ; rapport du catalogue d'images pour que les produits puissent être vérifiés |
| Propulsion | Erreur d'attitude ou température du réservoir hors limites pendant un arc ; batterie critique | Interrompre l'arc |
| Propulsion | Réservoir au-delà de 110 °C | Couper le réchauffeur du réservoir |
| Propulsion | Perte d'iode détectée | Positionner l'inhibition de la propulsion |
| Propulsion | Entrée en mode survie | Désarmer la propulsion |

*[Source : sim/configs/eosat1/monitoring/s19_rules.yaml (30 règles, indicateurs d'activation, déclencheurs, fonctions d'action) ; subsystems/ttc.yaml (minuterie de perte de commande 24 h ; fenêtre de coupure de la liaison montante 60 s)]*

Une règle qui signale « exécutée » ne prouve pas que l'action voulue a eu lieu. Une erreur de configuration peut associer une règle à une fonction qui ne correspond pas à sa description, sans que rien à bord ne s'en aperçoive ; l'opérateur confirme donc l'effet dans la télémesure plutôt que dans le journal d'événements.

Trois règles d'exploitation les accompagnent.

**Savoir quelles règles existent et lesquelles sont activées.** L'unique règle désactivée en est un bon exemple. Une forte erreur d'attitude ne fait pas, à elle seule, passer EOSAT-1 en mode survie par une règle événement-action. Les règles de seuil propres au satellite commandent bien le mode survie d'attitude si l'erreur reste supérieure à 5° pendant 420 s, mais seulement une fois que le satellite a été déclaré en exploitation courante. Une équipe qui planifie un passage en supposant que « la FDIR s'en chargera » doit savoir quelle FDIR, et à quel moment.

**Ne pas lutter contre l'autonomie.** Si une règle événement-action a éteint un équipement, le rallumer avant d'avoir compris la cause invite la règle à se déclencher de nouveau ou, pire, met la protection en échec. Les scénarios d'instructeur d'EOSAT-1 l'illustrent avec une disjonction sur surintensité : la bonne réponse est de laisser la ligne coupée pendant ce passage et d'enquêter.

**Ne désactiver une règle qu'avec l'accord du DV, pour une durée déterminée.** Le manuel d'EOSAT-1 permet de désactiver des règles individuelles pour des essais ou pour la mise en service, avec une autorisation explicite du sol, et exige que les règles restent activées en exploitation courante sauf approbation formelle et évaluation des risques. Chaque règle désactivée est consignée avec l'heure à laquelle elle doit être réactivée et la personne qui le fera. La fin de vie est la seule phase dans laquelle certaines règles sont désactivées définitivement (chapitre 19).

### 17.3.4 L'échelle d'escalade d'EOSAT-1

La gestion des pannes fonctionne comme une échelle de seuils : à mesure qu'une situation s'aggrave, la réponse du satellite s'élargit. L'échelle de puissance d'EOSAT-1 en est l'exemple le plus clair, car une seule grandeur physique, l'énergie restant dans la batterie, commande chaque échelon. Le tableau 17.6 liste les échelons dans l'ordre où le satellite les rencontre à mesure que la batterie se décharge. L'EPS est le sous-système d'alimentation électrique.

**Tableau 17.6** — L'échelle d'escalade de puissance d'EOSAT-1, dans l'ordre rencontré à mesure que la batterie se décharge.

| Échelon | Seuil | Équivalent SoC approx. | Réponse de bord |
|---|---|---|---|
| 1 | Tension du bus 28,4 V | 46 % | Indicateur de sous-tension ; avertissement de bord ; MCS jaune ; ligne de la charge utile délestée |
| 2 | Tension du bus 27,8 V | 40 % | Ligne du refroidisseur du plan focal délestée |
| 3 | Tension du bus 27,7 V | 39 % | Mode survie EPS ; alarme de bord ; MCS rouge |
| 4 | Tension du bus 27,2 V | 33 % | Ligne de l'émetteur bande S délestée |
| 5 | SoC 30 % | 30 % | Niveau de délestage 1 : charge utile en attente, refroidisseur éteint, rapport cyclique des réchauffeurs divisé par deux |
| 6 | Tension du bus 26,5 V | 26 % | Ligne des roues délestée |
| 7 | Tension du bus 26,1 V | 22 % | Mode survie d'attitude (COARSE_SUN) ; ligne de la propulsion délestée |
| 8 | SoC 20 % | 20 % | Charge utile mise hors tension ; niveau 2 : attitude en COARSE_SUN, réchauffeurs éteints |
| 9 | Tension du bus 25,9 V | 20 % | Cascade de sous-tension : mode survie d'attitude, charge utile éteinte, réchauffeurs en attente |
| 10 | SoC 15 % | 15 % | Mode survie EPS (second déclencheur) |
| 11 | SoC 10 % | 10 % | Événement SoC critique : ligne de la charge utile coupée par règle événement-action ; niveau 3, survie : lignes de la charge utile, du refroidisseur et de la propulsion coupées, puissance de l'émetteur minimale ; restent l'ordinateur, le récepteur, le réchauffeur de batterie et le mode survie d'attitude |

*[Source : simulation.yaml eps.bus_protection (28,4, 27,7, 26,1, 25,9 V), eps.load_shed.levels_v (28,4, 27,8, 27,2, 26,5, 26,1 V), eps.load_shed.soc_stage_thresholds_pct (30, 20, 10 %) ; subsystems/fdir.yaml (règles SoC 20 % et 15 %) ; fdir/fault_propagation.yaml (cascade à 25,9 V ; contenu des niveaux) ; monitoring/s19_rules.yaml (règles SoC critique). Les équivalents SoC sont dérivés de la courbe à vide linéaire 24,0–33,6 V (journal des valeurs, Battery and bus) ; en charge, le bus se situe plus bas que la valeur à vide, si bien que les échelons de tension arrivent plus tôt que ne le suggère le tableau.]*

<!-- FIG: Vertical ladder diagram. Left axis: battery state of charge, 100 % at top to 0 % at bottom; right axis: the corresponding open-circuit bus voltage, 33.6 V to 24.0 V (linear). Eleven horizontal rungs at the positions of Table 17.6, each labelled with its threshold and on-board response, grouped by colour band: yellow band (rungs 1–2, "loads shed one by one"), orange band (rungs 3–7, "safe modes"), red band (rungs 8–11, "survival"). A dashed line at 28.9 V labelled "shed lines restored, one per tick, above here". A marker on rung 4 labelled "S-band goes quiet here; the UHF beacon does not". Source: Table 17.6. House style. -->

![Figure 17.2](figures/out/fig_b2_17_2_power_ladder.png)

**Figure 17.2** — L'échelle d'escalade de puissance d'EOSAT-1. Chaque échelon élargit la réponse ; l'émetteur bande S est délesté vers un tiers de la charge, tandis que la balise UHF, sur la ligne non commutable du récepteur, continue d'émettre.

Quatre caractéristiques de l'échelle comptent pour l'opérateur.

- **Le sol peut agir un échelon en avance.** La fiche de sous-tension CTG-001 contrôle les mêmes niveaux par ligne que le satellite ; la console Puissance et thermique peut donc délester la charge suivante avant le satellite, au moment de son choix.
- **Le délestage ne fait que ralentir la chute.** Le bus suit la batterie. Seule la charge, c'est-à-dire du Soleil sur les générateurs, fait remonter la tension.
- **La restauration est en partie automatique.** Le satellite restaure les lignes qu'il a délestées sur tension du bus, une à la fois et dans l'ordre inverse, dès que le bus remonte au-dessus de 28,9 V. Les charges coupées par un mode survie ou par le mode du sous-système d'alimentation ne sont restaurées que par le sol.
- **L'émetteur est sur l'échelle.** À l'échelon 4, la ligne de l'émetteur bande S est délestée. À partir de là, un passage peut commencer muet alors que la radio est saine, parce que le satellite protège sa batterie. La balise UHF est un émetteur distinct, sur la ligne du récepteur, qu'aucune commande de ligne d'alimentation ne peut couper ; elle continue donc d'émettre la tension et l'état de charge de la batterie. La section 17.8 bâtit un cas sur ce point.

*[Source : simulation.yaml eps.load_shed (auto_restore, restore_hysteresis_v 0,5 V au-dessus de 28,4 V) ; subsystems/ttc.yaml beacon.eps_line (ttc_rx, non commutable) ; telemetry/hk_structures.yaml (contenu du rapport de balise)]*

Les autres sous-systèmes ont leurs propres échelles. Chacune des règles de seuil d'EOSAT-1 au niveau du satellite porte un niveau : le niveau 1 agit sur un équipement (charge utile éteinte, un réchauffeur, une roue désactivée) ; le niveau 2 commande un mode survie du sous-système d'alimentation, du sous-système d'attitude ou de l'ordinateur ; le niveau 3 déclare une urgence satellite, ce qui se produit sur EOSAT-1 au-delà de quatre redémarrages ou en cas de perte du bus de données interne. Les cascades de pannes modélisées escaladent aussi leur reprise : une réponse de premier niveau, puis, si la panne persiste, une deuxième au bout de 30 s et une troisième et dernière au bout de 60 s supplémentaires. Pour la radio, la séquence est : réduire la puissance de l'émetteur, changer d'antenne, couper l'émetteur ; pour l'attitude : mode survie, réinitialisation de l'attitude, arrêt d'urgence.

*[Source : subsystems/fdir.yaml (niveaux des règles ; nombre de redémarrages > 4 et perte du bus de données au niveau 3) ; fdir/fault_propagation.yaml recovery_escalation (trois niveaux ; délais de 30 s et 60 s ; actions de reprise)]*

### 17.3.5 Dire de quel nombre on parle

Un opérateur rencontre plusieurs petits entiers qui sonnent tous comme « niveau », et les confondre est l'une des erreurs les plus tenaces à la console :

- le **niveau de gestion des pannes** du tableau 17.4 (de 0 équipement à 3 sol), qui dit *qui* agit ;
- le **niveau de règle de seuil** (1 action sur un équipement, 2 mode survie, 3 urgence), qui dit *quelle est l'ampleur* de la réponse de bord ;
- le **niveau d'alerte FDIR** de la télémesure de servitude d'EOSAT-1 (0 nominal, 1 attention, 2 avertissement, 3 critique), qui résume *à quel point* le satellite estime que les choses vont mal ;
- la **gravité de l'anomalie** du tableau 17.1 (du vert au rouge), qui est le jugement du sol sur les conséquences.

Sur la boucle, dites le nom avec le nombre : « niveau d'alerte FDIR deux », « gravité orange ». Un « niveau deux » tout court est une invitation au malentendu au pire moment.

*[Source : telemetry/parameters.yaml (niveau d'alerte FDIR, 0–3) ; subsystems/fdir.yaml ; manual/08_fdir.md §2.1]*

---

## 17.4 Contingence ou urgence ?

Le critère qui sépare une contingence d'une urgence est la question de mise en sécurité posée avec une horloge : *si rien de plus n'est fait pendant ce passage, le satellite sera-t-il encore en sécurité au suivant ?*

- Si la réponse est **oui**, c'est une contingence. L'équipe travaille au rythme de la gravité, généralement avec une fiche dont la gestion des pannes de bord a déjà en partie exécuté les premières étapes.
- Si la réponse est **non**, c'est une urgence. Le DV prend la conduite directe, l'équipe exécute la fiche d'urgence pendant le passage en cours, et la gravité passe au rouge.

Deux délais décident de la réponse. Le **délai jusqu'au prochain contact** est connu par le plan de passage ; pour EOSAT-1, il est généralement d'environ une demi-heure et jamais supérieur à 80 minutes environ avec les cinq stations. Le **délai avant dommage** doit être estimé par la console concernée : combien de temps avant que la batterie atteigne son niveau de survie, qu'une température atteigne sa ligne rouge, que le moment cinétique sature. Si le délai avant dommage est plus long que le délai jusqu'au prochain contact, avec de la marge, l'équipe peut se permettre de diagnostiquer d'abord.

Les fiches d'EOSAT-1 montrent cette frontière en pratique (tableau 17.7).

**Tableau 17.7** — Contingence ou urgence : exemples appariés sur EOSAT-1.

| Situation | Contingence (CTG) | Urgence (EMG) |
|---|---|---|
| Alimentation | Sous-tension du bus que le satellite a détectée et délestée, avec la batterie en charge au soleil : CTG-001 | Batterie qui continue de baisser au soleil alors que tout a été délesté, ou SoC sous 10 % : EMG-002 |
| Communication | Un passage muet, balise entendue, ou sol en cause : CTG-019, CTG-003 | Aucune télémesure pendant deux fenêtres de passage ou plus : EMG-004 |
| Attitude | Erreur d'attitude au-dessus de sa limite, vitesses angulaires faibles : CTG-002 | Vitesses angulaires supérieures à 2°/s sur un axe quelconque (culbutage) : EMG-005 |
| Ordinateur | Un redémarrage inattendu, l'ordinateur revenu dans son chargeur d'amorçage : CTG-010, CTG-021 | L'ordinateur ne répond plus ou est dégradé au point qu'un redémarrage commandé est nécessaire : EMG-003 |
| Thermique | Une zone au-dessus de sa limite jaune, tendance comprise : CTG-004 | Un réchauffeur bloqué allumé et une température qui monte sans contrôle : EMG-006 |
| Plusieurs à la fois | — | Deux indicateurs d'urgence ou plus simultanés, ou le satellite dans son mode d'urgence : EMG-001 |

*[Source : procedure_index.yaml ; déclencheurs des fiches d'urgence dans procedures/emergency/*.md (EMG-002 SoC sous 10 % ; EMG-004 deux fenêtres de passage ; EMG-005 vitesses supérieures à 2°/s ; EMG-001 deux indicateurs ou plus)]*

**Escalade et désescalade.** Une anomalie peut passer de l'une à l'autre. Une contingence devient une urgence quand l'estimation du délai avant dommage tombe sous le délai jusqu'au prochain contact, ou quand une seconde anomalie, sans lien avec la première, survient pendant celle-ci. Une urgence redevient une contingence dès que le satellite est stable, en bilan de puissance positif et commandable : le DV rend la conduite aux responsables de console, refait le tour de table de la salle et l'annonce sur la boucle. La restitution est aussi délibérée que la prise de conduite, et elle est consignée.

**En cas de doute, pencher vers la sécurité.** Si l'équipe ne peut pas dire si le satellite survivra jusqu'au prochain contact, elle traite l'anomalie comme une urgence. Une entrée inutile en mode survie coûte des heures de reprise ; une entrée tardive peut coûter la mission.

---

## 17.5 Segment sol ou satellite ?

Le chapitre 10, §10.5, donne la méthode pour le cas qui compte le plus, le passage muet : contrôler la station, trouver un second récepteur, lire la dernière télémesure reçue, et seulement ensuite commander le satellite, en commençant par le moins intrusif. Cette section étend la même discipline aux autres anomalies qu'une panne au sol peut imiter.

**La balise UHF est un témoin indépendant.** EOSAT-1 embarque un second émetteur, physiquement distinct : une balise UHF, sur sa propre antenne et dans sa propre bande, alimentée par la ligne du récepteur qu'aucune commande de ligne d'alimentation ne peut ouvrir. Toutes les 30 s, elle envoie un bref rapport avec la tension et l'état de charge de la batterie, le mode de l'ordinateur, son nombre de redémarrages, l'image logicielle en cours d'exécution, l'ordinateur actif et l'état de l'amplificateur de puissance bande S. Une station universitaire ou de radioamateur peut l'entendre (chapitre 10, §10.4.4). Si la balise est entendue et la bande S ne l'est pas, la panne est circonscrite en une seule étape à la chaîne bande S, au sol ou à bord. Si la balise n'est pas entendue non plus, le constat est bien plus grave. En mode chargeur d'amorçage, la balise est la seule liaison descendante qui existe, et c'est pourquoi une balise montrant l'image du chargeur d'amorçage est le premier indicateur d'un redémarrage inattendu.

*[Source : subsystems/ttc.yaml beacon (radio distincte ; ligne ttc_rx ; rapport HK seulement) ; telemetry/hk_structures.yaml (rapport de balise toutes les 30 s : tension de la batterie, SoC, mode de l'ordinateur, nombre de redémarrages, image logicielle, ordinateur actif, état de l'amplificateur de puissance)]*

**La base de données fait partie du sol.** Une courbe d'étalonnage ou une limite erronée fait paraître hors limites un paramètre sain ; une définition de commande erronée fait échouer une commande correcte. Le chapitre 6, §6.3.4, traite les erreurs de base de données comme des dangers opérationnels. Avant de déclarer une anomalie de télémesure panne du satellite, on compare la valeur brute à l'étalonnage et la limite à sa source.

**L'équipe d'exploitation fait partie du sol.** Les dernières commandes envoyées, et les dernières révisions de procédures, sont revues avant de supposer quoi que ce soit d'autre. Parmi les quatre cas réels du §17.9, l'un est celui d'un satellite en bonne santé dont le logiciel sol était faux, et un autre celui d'une valeur chargée par le sol qui a fait agir l'autonomie du satellite contre lui-même.

Le tableau 17.8 liste des critères de discrimination pour les anomalies autres que le passage muet.

**Tableau 17.8** — Distinguer une panne au sol d'une panne du satellite, pour les anomalies autres qu'un passage muet.

| Observation | Oriente vers le sol | Oriente vers le satellite |
|---|---|---|
| Une valeur de télémesure hors limites | La valeur brute est plausible, mais l'étalonnage ou la limite a été modifié récemment ; les paramètres associés sont normaux ; la valeur est périmée ou marquée invalide | La valeur est confirmée dans la télémesure brute et concorde avec les paramètres associés et avec la balise |
| Une commande non exécutée | Aucun rapport d'acceptation, et la liaison montante n'a pas été émise, ou l'a été sur la mauvaise fréquence ou avec le mauvais codage | Refusée avec un code d'échec à l'acceptation ou à l'exécution ; le code donne la raison (CTG-030) |
| Une commande exécutée, résultat faux | La définition de la commande ou le codage de ses arguments dans la base de données diffère du logiciel de bord | L'état de bord ou un verrouillage diffère de ce que supposait la procédure |
| La télémesure de servitude d'un sous-système s'arrête | Filtre d'affichage ou de traitement ; un rapport non réactivé après un redémarrage | Défaillance du bus de données interne ou d'un équipement (CTG-017) |
| Les prévisions d'orbite ou de passage ne concordent pas avec l'acquisition observée | Produit d'orbite périmé ou faux | Incrément de vitesse imprévu : fuite d'un propulseur, allumage imprévu |

*[Source : procedures/contingency/tc_rejection.md (codes d'échec et étapes) ; procedures/contingency/bus_failure_switchover.md ; chapitre 6, §6.3 ; chapitre 10, §10.5]*

---

## 17.6 Défaillances en cascade

Une **cascade** est une suite dans laquelle une panne en provoque d'autres, directement ou par l'intermédiaire des réponses du satellite lui-même. Les cascades sont les anomalies les plus difficiles à diagnostiquer, parce que les symptômes que l'équipe voit en premier sont les derniers maillons de la chaîne, et parce que l'autonomie du satellite, conçue pour contenir une défaillance, peut en porter les effets dans un autre sous-système.

La configuration d'EOSAT-1 modélise ses cascades explicitement. Une sous-tension du bus sous 25,9 V fait passer le sous-système d'attitude en mode survie, éteint la charge utile et met en attente les réchauffeurs non essentiels. Une disjonction sur surintensité de la ligne d'alimentation de l'attitude fait passer le sous-système d'attitude en mode survie et arrête la prise de vue. Une double défaillance de roues fait passer le sous-système d'attitude en mode survie et met la charge utile hors tension. Une surchauffe de la batterie réduit le courant de charge, éteint les réchauffeurs et réduit le rapport cyclique de la charge utile. Une perte du bus de données interne fait passer l'attitude et l'alimentation en mode survie, éteint la charge utile et met la radio en attente. Chaque maillon est une décision de conception raisonnable ; ensemble, ils font qu'une seule panne primaire peut produire des alarmes dans quatre sous-systèmes en quelques secondes.

*[Source : sim/configs/eosat1/fdir/fault_propagation.yaml (cascades de pannes, actions et délais)]*

Les cascades illustrent aussi une leçon que toute équipe d'exploitation apprend tôt ou tard : une réponse autonome peut aggraver une panne. Prenons une réponse à une double défaillance de roues qui couperait toute la ligne d'alimentation des roues. Si cette ligne alimente aussi les magnétocoupleurs et les capteurs d'attitude, la réponse transforme un problème de roue récupérable en un satellite éteint et en culbutage, et elle ne peut pas être annulée, car la panne ne peut pas disparaître avec des capteurs non alimentés. La cascade de double défaillance de roues d'EOSAT-1 met donc la charge utile hors tension et laisse la ligne tranquille. Le pendant pour l'opérateur est de se demander, pour chaque action autonome signalée, si elle peut être annulée par commande, et de traiter une action qui ne le peut pas comme un constat à part entière.

**Traiter une cascade.** Trois pratiques aident.

1. **Trouver le premier événement, qui n'est pas forcément la première alarme.** Trier chaque événement selon son heure de bord plutôt que selon son heure d'arrivée au sol ; la télémesure enregistrée pendant un intervalle sans contact arrive après la télémesure temps réel du passage.
2. **S'attendre à ce que la réponse fasse partie de la chaîne.** Une entrée en mode survie, un délestage ou un basculement d'équipement modifie l'état du satellite et produit ses propres alarmes. Marquer chaque action autonome sur la chronologie et se demander ce qu'elle a provoqué.
3. **Chercher la seconde panne dans la transition.** Une panne qui survient pendant une reconfiguration, comme une entrée en mode survie ou un basculement d'équipement, peut laisser le satellite dans un état que personne n'a conçu. L'ESA a cité précisément ce cas parmi les scénarios possibles de la perte d'Envisat en 2012 : un court-circuit ayant déclenché le mode survie, une seconde anomalie pendant la transition laissant le satellite dans un état inconnu.

*[Source : ESA, « ESA declares end of mission for Envisat », communiqué de presse 15-2012, 9 mai 2012]*

<!-- FIG: Timeline of the illustrative cascade of §17.8.1, on one horizontal time axis (hours, not to scale) with three tracks. Track 1 "Cause": solar string open (t0), unnoticed in a gap. Track 2 "Spacecraft response": SoC falling across two eclipses; payload shed at 28.4 V; cooler shed at 27.8 V; EPS safe mode at 27.7 V; S-band transmitter line shed at 27.2 V; beacon continues (drawn as a dotted line through to the end). Track 3 "What the ground sees": AOS at the next station with no S-band carrier; CTG-019 started; beacon heard by a second station with SoC 32 % and boot image normal; FD reclassifies as a power contingency; CTG-024 / CTG-001 path. Arrows from each Track-2 event to the Track-3 symptom it causes. Values from Table 17.6. House style. -->

![Figure 17.3](figures/out/fig_b2_17_3_cascade.png)

**Figure 17.3** — Une cascade d'illustration sur EOSAT-1 : une panne de puissance survenue pendant un intervalle sans contact apparaît au sol comme un passage muet. La première alarme que voit l'équipe est le dernier maillon de la chaîne.

---

## 17.7 Décider sous pression

Les anomalies arrivent au mauvais moment : dans les deux dernières minutes d'un passage, au milieu de la nuit, pendant une manœuvre. Sous cette pression, les personnes commettent des erreurs prévisibles. L'aviation les étudie depuis des décennies, et la salle d'opérations lui emprunte ses réponses : les pratiques de gestion des ressources de l'équipage (CRM) de la circulaire consultative AC 120-51E de l'Administration fédérale de l'aviation des États-Unis couvrent la communication et la prise de décision, la constitution de l'équipe, ainsi que la gestion de la charge de travail et la conscience de la situation (le chapitre 5, §5.7, les présente pour la boucle vocale).

*[Source : FAA, Advisory Circular AC 120-51E, *Crew Resource Management Training*, 22 janvier 2004, ¶12 et Appendix 1]*

### 17.7.1 Quatre pièges

- **Agir pour faire quelque chose.** Le compte à rebours de la perte du signal pousse l'équipe à envoyer *quelque chose* avant la fin du passage. Une commande envoyée sans hypothèse à tester est un pari, et un pari modifie l'état dans lequel commencera le passage suivant.
- **Voir ce qu'on s'attend à voir.** Une fois qu'une hypothèse est nommée, les éléments qui la confortent sont remarqués et ceux qui la contredisent sont expliqués. Le DV s'en protège en demandant, pour l'hypothèse en tête : « que devrions-nous voir si elle était fausse ? ».
- **S'obstiner dans le plan.** Un passage prévu pour un vidage ou une manœuvre tend à se poursuivre après le premier signe de difficulté, parce qu'arrêter coûte quelque chose de visible et que continuer coûte quelque chose qui n'est pas encore visible.
- **Se taire.** Un opérateur junior qui remarque quelque chose d'étrange et suppose qu'un plus ancien l'a déjà vu est la défaillance silencieuse la plus courante de toute équipe. L'AC 120-51E demande aux membres d'équipage de prendre la parole et d'exposer leurs informations avec l'insistance qui convient ; dans une salle de contrôle, c'est l'annonce d'anomalie du chapitre 5, §5.6, faite même quand celui qui l'annonce n'est pas sûr.

### 17.7.2 Les pratiques qui les contrent

**Le DV ralentit la salle.** La tâche la plus difficile du DV lors d'une anomalie est de résister à la pression de réparer vite et de maintenir l'équipe dans l'ordre de la méthode. « Attente » est une décision, et souvent la meilleure qui soit.

**Une voix, une action à la fois.** Le DV donne ou refuse le GO pour chaque étape commandée ; le responsable de la fiche exécute ; tous les autres surveillent et rendent compte. Deux consoles qui commandent en parallèle pendant une anomalie produisent exactement le résultat ininterprétable contre lequel met en garde le §17.2.3.

**Choisir explicitement entre rétablir maintenant, reporter et escalader.** Rétablir maintenant si la cause est comprise, la réponse figure sur une fiche, le satellite est stable et il reste le temps de vérifier le résultat avant la perte du signal. Reporter si le satellite est stable et que la reprise gagne à être faite avec une analyse, les bonnes personnes ou un meilleur passage ; on ne gagne rien à réparer pendant ce passage ce qui peut attendre le suivant. Escalader, vers le mode survie ou une fiche d'urgence, quand le satellite n'est pas stable, que la cause n'est pas comprise et que le temps manque.

**Préférer l'action réversible.** Attendre et observer avant de commander ; demander de la télémesure avant de reconfigurer ; ne jamais envoyer, tant que la cause est inconnue, une commande dont l'effet ne peut pas être annulé.

**Utiliser le canal formel.** Une inquiétude exprimée par courriel ou dans un couloir est une inquiétude qui peut se perdre. Toute anomalie, y compris une anomalie seulement soupçonnée, entre dans le journal et dans le système de suivi des anomalies. La perte de Mars Climate Orbiter (§17.9.4) en est l'exemple classique.

**Surveiller la fatigue.** Une équipe qui a traité une anomalie pendant tout un quart de nuit prend le matin de moins bonnes décisions qu'une équipe reposée. Le DV passe les consignes (chapitre 5, §5.8) avant que la fatigue ne décide pour l'équipe, et les effectifs pour une longue anomalie se planifient comme ceux d'une phase (chapitre 4, §4.5.3).

---

## 17.8 Trois cas d'illustration sur EOSAT-1

Les trois cas ci-dessous sont des illustrations : ils sont construits à partir de la configuration d'EOSAT-1 et de ses fiches plutôt qu'à partir d'enregistrements de vol. Chacun suit les cinq étapes.

### 17.8.1 Le passage muet qui était un problème de puissance

**Détecter.** À l'acquisition au-dessus de Svalbard, il n'y a pas de porteuse en bande S. L'ingénieur du segment sol signale que la station est en bon état et poursuit sur une prévision fraîche. La console télémesure, poursuite et télécommande (TT&C) lance la fiche d'absence de télémesure, CTG-019, dont les premières étapes vérifient le sol avant que quoi que ce soit soit envoyé au satellite. Le DV déclare la gravité jaune.

**Mettre en sécurité.** Le sol étant hors de cause, la console TT&C demande la balise UHF au réseau. Une station bénévole l'a entendue vingt minutes plus tôt et une seconde station universitaire l'entend maintenant : l'ordinateur exécute son logiciel applicatif, le nombre de redémarrages est inchangé, l'amplificateur de puissance bande S est signalé allumé, et la batterie est à 32 % d'état de charge. C'est en dessous de l'échelon 4 du tableau 17.6 : le satellite a délesté lui-même la ligne de son émetteur bande S. Le DV reclasse l'anomalie en contingence de puissance au niveau orange et arrête le parcours de la chaîne radio de CTG-019 : il est inutile de commander la chaîne radio d'un satellite qui a éteint son émetteur volontairement. Le satellite est dans la partie éclairée de son orbite et la balise montre un état de charge qui remonte lentement. Le DV juge que le satellite sera en sécurité au prochain contact ; l'anomalie reste donc une contingence, et la console Puissance et thermique prépare CTG-001.

**Diagnostiquer.** Dès que le bus remonte au-dessus de 28,9 V, le satellite restaure lui-même la ligne de l'émetteur, et au passage suivant la porteuse bande S revient avec la télémesure de servitude enregistrée pendant l'intervalle. La chronologie montre le courant d'une aile du générateur solaire tombant à environ la moitié de sa valeur prévue lors d'une sortie d'éclipse trois orbites plus tôt, suivi de deux éclipses à décharge plus profonde que d'habitude et des charges délestées une à une. Le premier événement était la perte d'une chaîne de cellules solaires, et le passage muet en était la quatrième conséquence.

**Rétablir.** La console Puissance et thermique exécute la fiche de dégradation du générateur solaire, CTG-009, et le budget énergétique est recalculé pour le générateur réduit. Le plan de prise de vue est ramené à ce que le nouveau budget permet. Les charges sont restaurées dans l'ordre inverse du délestage, une par passage, chacune confirmée sur une éclipse complète.

**Clore.** Le rapport d'anomalie consigne la cause première et deux enseignements. La balise avait montré un état de charge en baisse pendant une heure avant le passage muet, mais personne ne la surveillait entre les contacts : une alarme sur la mesure de batterie de la balise est ajoutée au service du réseau. Et CTG-019, qui lit déjà l'état de l'amplificateur de puissance dans la balise, gagne un contrôle de la mesure de batterie de la balise avant le parcours de la chaîne radio.

### 17.8.2 Un senseur stellaire aveuglé pendant une prise de vue

**Détecter.** Pendant un passage de prise de vue en pointage fin, la console d'attitude voit le senseur stellaire 1 passer de l'état poursuite à l'état aveuglé, l'erreur d'attitude commencer à monter et l'estimateur commencer à rejeter des mesures. Un événement de bord signale le senseur aveuglé.

**Mettre en sécurité.** La console FDIR / Systèmes signale que la règle événement-action a déjà basculé sur le senseur stellaire 2. La console d'attitude confirme que le second senseur poursuit et que l'erreur d'attitude se stabilise. Le DV arrête l'acquisition en cours, car les images prises pendant la transition ne satisferont pas l'exigence de pointage, et suspend l'acquisition suivante. Le satellite est stable ; gravité jaune.

**Diagnostiquer.** La géométrie d'orbite montre que le champ de vue du senseur 1 est passé près du Soleil au moment où il s'est aveuglé. Un senseur aveuglé se rétablit quand le Soleil quitte son champ ; un senseur en panne, non. La console d'attitude voit le senseur 1 revenir en poursuite quelques minutes plus tard.

**Rétablir.** L'équipe reste sur le senseur 2 pour le reste de la journée et planifie les attitudes des prochaines prises de vue avec un contrôle d'exclusion solaire pour le senseur 1. La fiche des senseurs stellaires, CTG-008, est close à sa première branche ; son repli sur le pointage solaire, utilisé seulement si les deux senseurs sont perdus, n'a pas été nécessaire.

**Clore.** Le contrôle d'attitude de l'outil de planification gagne une contrainte d'exclusion solaire pour chaque senseur ; la fiche n'a pas changé. Le cas illustre l'issue d'anomalie la plus courante : le satellite l'a gérée, l'équipe l'a confirmé et a modifié un plan.

### 17.8.3 Un redémarrage inattendu

**Détecter.** Au milieu d'un passage, toute la télémesure bande S s'arrête. Une quinzaine de secondes plus tard, la balise UHF est entendue avec l'image du chargeur d'amorçage en cours d'exécution, le nombre de redémarrages augmenté d'une unité et la cause du redémarrage enregistrée comme le chien de garde. La console FDIR / Systèmes l'annonce ; le DV déclare la gravité orange.

**Mettre en sécurité.** En mode chargeur d'amorçage, le satellite n'a ni charge utile, ni plan bord, ni contrôle d'attitude au-delà de ce que fournit sa séquence de démarrage ; sa seule liaison descendante est la balise. L'équipe ne commande pas tant que l'ordinateur démarre encore. La console FDIR / Systèmes exécute la fiche de reprise après chien de garde, CTG-010 : confirmer que le chargeur d'amorçage est stable, puis démarrer le logiciel applicatif et confirmer qu'il s'exécute.

**Diagnostiquer.** L'application démarre normalement, et l'équipe vérifie ce qu'un démarrage modifie. L'application démarre avec seulement les rapports de télémesure de servitude de puissance et de balise activés ; tous les autres rapports doivent donc être réactivés par commande, et une équipe qui attend la télémesure de servitude d'attitude ou thermique sans l'avoir réactivée a affaire à une étape oubliée plutôt qu'à une nouvelle panne. L'heure est resynchronisée, le palier de débit resélectionné, et le journal d'événements de bord est vidé. Il montre une charge de l'ordinateur proche de sa limite dans les minutes précédant la réinitialisation, pendant un gros vidage de télémesure enregistrée qui chevauchait une séquence de prise de vue.

**Rétablir.** La télémesure de servitude, l'heure et le débit sont restaurés pas à pas. Les règles de planification sont modifiées pour que les gros vidages et la prise de vue ne se chevauchent plus. Le compteur de redémarrages n'est pas remis à zéro tant que la commission d'examen n'a pas vu l'événement.

**Clore.** L'enseignement va aux règles de planification et à la fiche de chien de garde, qui gagne une liste explicite de ce qu'un démarrage réinitialise. Si les redémarrages s'étaient répétés, l'escalade serait passée par la fiche de reprise par le chargeur d'amorçage, CTG-021, puis par le basculement sur l'ordinateur redondant, CTG-011 ; sur EOSAT-1, au-delà de quatre redémarrages, le satellite déclare de lui-même une urgence.

*[Source pour le §17.8 : tableau 17.6 ; subsystems/ttc.yaml et telemetry/hk_structures.yaml (balise) ; simulation.yaml default_enabled_sids (rapports de puissance et de balise au démarrage) ; subsystems/fdir.yaml (nombre de redémarrages > 4) ; fiches aide-mémoire de l'instructeur dans design/docs/course/instructor_book.md, chap. 18 (premiers indicateurs de l'éblouissement d'un senseur stellaire et d'une réinitialisation par chien de garde), racontées à nouveau. Les événements et les valeurs des récits sont inventés.]*

---

## 17.9 Quatre cas tirés de rapports publics

### 17.9.1 Télescope spatial Hubble, 2021 : un diagnostic méthodique

Le 13 juin 2021, l'ordinateur de charge utile du télescope spatial Hubble s'est arrêté, et l'ordinateur principal du satellite, ne recevant plus son signal de vie, a placé les instruments scientifiques dans une configuration sûre. La science s'est arrêtée. Au cours du mois suivant, l'équipe a passé en revue les causes candidates une à une, en commençant par la moins risquée : un redémarrage de l'ordinateur de charge utile ; un basculement sur un module mémoire de secours, sur le soupçon d'une mémoire en dégradation ; des essais d'autres modules de l'ordinateur, dont la première mise sous tension en vol de l'ordinateur de charge utile de secours, qui a montré les mêmes erreurs ; puis d'autres équipements de la chaîne. Le 14 juillet, l'équipe a conclu que la cause probable était une unité de contrôle de l'alimentation dont le régulateur était hors plage ou dont le circuit de protection s'était dégradé et bloqué. Les commandes sol ne pouvant pas la réinitialiser, l'équipe a basculé sur le côté de secours de toute l'unité de commande et de gestion des données des instruments scientifiques. La procédure de basculement avait d'abord été testée pendant plusieurs jours et revue formellement avant d'être exécutée le 15 juillet. Les instruments ont repris leur fonctionnement le 17 juillet.

**Pour l'exploitation :** le satellite s'est mis lui-même en sécurité, ce qui a donné à l'équipe un mois pour diagnostiquer sans risque ; les hypothèses ont été testées par ordre de risque croissant ; l'étape irréversible a été répétée et revue avant d'être exécutée.

*[Source : NASA, « NASA Returns Hubble Space Telescope to Science Operations », 19 juillet 2021]*

### 17.9.2 Hitomi, 2016 : un chargement non vérifié et une autonomie qui a agi en conséquence

L'observatoire en rayons X Hitomi de la JAXA a été perdu le 26 mars 2016. Le chapitre 15 de *Conception concourante d'engins spatiaux*, §15.4.7, raconte l'histoire du point de vue de la conception ; l'enquête de la JAXA a aussi trouvé des causes liées à l'exploitation. Après une manœuvre d'attitude achevée hors contact sol, l'estimateur d'attitude portait une forte erreur sur son biais gyrométrique, et les données des senseurs stellaires qui l'auraient corrigée ont été rejetées parce qu'elles ne concordaient pas avec l'estimation. Le satellite s'est mis à tourner alors que son contrôleur le croyait immobile. La télémesure de deux passages montrait une puissance faible, l'absence de présence solaire et une répartition anormale des températures, mais l'anomalie n'a pas été reconnue. Quand le moment cinétique des roues a atteint sa limite, le contrôleur est passé à un maintien de sécurité par propulseurs, et les propulseurs ont tiré dans des directions non voulues parce que leurs paramètres de contrôle étaient faux. La rotation s'est accélérée et des éléments du satellite se sont détachés.

Les paramètres avaient été modifiés un mois plus tôt, après qu'un déploiement de mât eut changé les propriétés de masse. La modification ne figurait pas dans les documents d'exploitation d'avant le lancement ; les valeurs avaient été générées avec un outil de développement par un opérateur d'un sous-traitant, qui avait omis une conversion de signe ; elles avaient été chargées sans être vérifiées sur le simulateur, et l'agence n'avait fait aucun contrôle final d'aptitude avant d'ordonner l'opération. Le rapport intermédiaire de la JAXA cite aussi des anomalies de senseurs stellaires non signalées, des manœuvres effectuées en fin de visibilité sans confirmation par la télémesure, et une sous-estimation du risque dans la phase initiale.

**Pour l'exploitation :** une valeur envoyée au satellite est sous gestion de configuration, comme une procédure (chapitre 7, §7.6) ; une télémesure qui montre une puissance faible et pas de Soleil est une anomalie, qu'une alarme retentisse ou non ; et l'autonomie censée sauver le satellite agit sur ce que le sol lui a donné, quoi que ce soit.

*[Source : JAXA, *Hitomi Experience Report: Investigation of Anomalies Affecting the X-ray Astronomy Satellite « Hitomi » (ASTRO-H)*, 24 mai 2016]*

### 17.9.3 STEREO-B, 2014–2016 : perdre le contact pendant un essai planifié

Le 1er octobre 2014, la NASA a perdu le contact avec STEREO Behind, l'un des deux observatoires solaires, pendant un essai planifié du mode survie qu'il devait utiliser pendant la conjonction solaire. L'une des étapes de l'essai consistait à laisser expirer la minuterie matérielle de perte de commande du satellite, qui le réinitialise au bout de trois jours sans commande. La réinitialisation s'est produite comme prévu. Les quelques paquets récupérés ensuite montraient la centrale inertielle sous tension, ce qui signifiait que le senseur stellaire ne s'était pas verrouillé à temps, et un gyromètre laser fournissant des données erronées : deux défaillances du contrôle d'attitude à la fois. L'équipe a diffusé des commandes pour remettre en route le senseur stellaire, réactiver l'émetteur et désactiver l'équipement défaillant, sans succès. Les tentatives de récupération se sont poursuivies pendant des mois. Le 21 août 2016, lors d'une opération de récupération mensuelle, le Deep Space Network a accroché la porteuse de STEREO-B ; l'équipe a alors coupé la haute tension de l'émetteur pour économiser la batterie pendant qu'elle évaluait l'état du satellite.

**Pour l'exploitation :** un essai planifié d'un mécanisme de reprise est en soi une activité risquée et exige son propre plan de contingence ; une perte de contact ne met pas forcément fin à une mission, et une longue et patiente campagne d'écoute fait partie de la réponse d'urgence (EMG-004 en prévoit une) ; la minuterie de perte de commande d'un satellite est un outil de reprise que le sol doit connaître aussi bien que ses propres procédures. L'équivalent sur EOSAT-1 bascule de transpondeur au bout de 24 heures sans télécommande acceptée.

*[Source : STEREO Science Center, « Loss of Contact with STEREO Behind » (page d'état, révisée le 25 octobre 2016) ; NASA, « NASA Establishes Contact With STEREO Mission », 22 août 2016 ; subsystems/ttc.yaml cmd_loss_switch_timeout_s]*

### 17.9.4 Mars Climate Orbiter, 1999 : une panne au sol et une inquiétude qui n'est pas remontée

Mars Climate Orbiter a été perdu lors de l'insertion en orbite martienne, le 23 septembre 1999. La commission d'enquête de la NASA a trouvé la cause première au sol : un fichier de logiciel sol servant à modéliser les petits incréments de vitesse dus aux désaturations des roues fournissait ses résultats en unités anglo-saxonnes au lieu des unités métriques exigées, si bien que l'effet de chaque désaturation sur la trajectoire était sous-estimé d'un facteur 4,45. Le logiciel du satellite lui-même était correct. La commission a constaté que des personnels de terrain avaient remarqué des écarts entre les solutions de navigation pendant la croisière, mais que les inquiétudes de l'équipe de navigation n'avaient pas été communiquées efficacement à l'exploitation et à la direction du projet : elles avaient été exprimées par courriel plutôt que par le processus formel de signalement des problèmes du projet, et certains membres de l'équipe ne comprenaient pas à quoi servait ce processus. Une correction de trajectoire de contingence avait été discutée peu avant l'insertion en orbite, mais pas effectuée ; son analyse, ses procédures et ses critères GO/NO-GO n'avaient pas été préparés.

**Pour l'exploitation :** le segment sol, logiciel compris, est le premier suspect ; une inquiétude qui ne figure pas dans le système formel de suivi des anomalies n'existe pas pour ceux qui décident ; et une contingence sans procédure préparée ni critères de décision n'est pas une option le jour venu.

*[Source : NASA, *Mars Climate Orbiter Mishap Investigation Board Phase I Report*, 10 novembre 1999]*

---

## Synthèse

| Thème | Point clé |
|---|---|
| Anomalie | Tout écart par rapport au comportement attendu, du satellite, du segment sol ou de l'équipe d'exploitation ; la plupart ne sont pas des défaillances |
| Contingence et urgence | Définies par le temps : le satellite sera-t-il en sécurité au prochain contact si rien de plus n'est fait ? Sinon, le DV prend la conduite directe |
| Gravité | Vert, jaune, orange, rouge, comme dans *Conception concourante d'engins spatiaux* ; porte sur les conséquences, déclarée par le DV |
| Méthode | Détecter, mettre en sécurité, diagnostiquer, rétablir, clore ; en sécurité avant que la cause soit connue, rétabli seulement après |
| Gestion des pannes | Quatre niveaux ; quand le sol voit une alarme, le satellite a généralement déjà agi. EOSAT-1 : 38 surveillances, 30 règles événement-action (29 activées), une échelle de puissance de 11 échelons, des règles de seuil à trois niveaux, un basculement sur perte de commande à 24 h |
| Niveaux | Niveau de gestion des pannes, niveau de règle, niveau d'alerte FDIR et gravité de l'anomalie sont des nombres différents : dites lequel |
| Sol ou satellite | Écarter d'abord le sol ; la balise UHF d'EOSAT-1 est un témoin indépendant ; la base de données et les commandes de l'équipe font partie du sol |
| Cascades | Trouver le premier événement, qui peut précéder la première alarme ; les réponses du satellite sont des maillons de la chaîne ; chercher une seconde panne dans la transition |
| Sous pression | « Attente » est une décision ; une action à la fois ; rétablir maintenant, reporter ou escalader explicitement ; préférer le réversible ; utiliser le canal formel |
| Cas | Hubble (diagnostiquer en sécurité, tester avant de basculer), Hitomi (chargement non vérifié, indications ignorées), STEREO-B (essai risqué, récupération patiente), Mars Climate Orbiter (panne au sol, inquiétude non remontée) |

---

## Exercices

1. **Méthode.** La température de la batterie d'EOSAT-1 monte de 4 °C au-dessus de sa tendance en deux orbites tout en restant sous sa limite jaune. Déroulez les cinq étapes du tableau 17.2 et rédigez le produit de chaque étape tel qu'il apparaîtrait dans le journal d'exploitation. Quelle gravité attribuez-vous, et pourquoi ?

2. **Qu'a fait le satellite ?** Un passage commence avec la liste d'événements suivante : avertissement de sous-tension du bus ; ligne de la charge utile coupée ; ligne du refroidisseur du plan focal coupée ; entrée en mode survie EPS. Listez ce qu'a fait la gestion des pannes de bord, quels échelons du tableau 17.6 elle a franchis, et les trois premières choses que la console Puissance et thermique doit contrôler avant d'envoyer la moindre commande.

3. **Budget de temps.** Toutes les charges étant délestées sauf l'ordinateur (6 W), le récepteur (1,5 W), le sous-système d'attitude en COARSE_SUN (4 W) et le réchauffeur de batterie (8 W, sous thermostat, avec un rapport cyclique supposé de 50 %), estimez combien de temps la batterie de 100 Wh d'EOSAT-1 peut porter le satellite de 25 % à 10 % d'état de charge sans apport des générateurs solaires. Comparez votre réponse au plus long intervalle entre contacts. S'agit-il d'une contingence ou d'une urgence ?

4. **Contingence ou urgence.** Pour chacun des cas suivants, décidez de quoi il s'agit et nommez la fiche : (a) la vitesse d'une roue oscille de ±600 tr/min, l'erreur d'attitude restant dans les limites ; (b) des vitesses angulaires de 3°/s sur deux axes après une entrée en mode survie ; (c) aucune télémesure à une station, balise entendue par une autre ; (d) état de charge de 8 % et en baisse au soleil. Justifiez chaque réponse à l'aide des deux délais du §17.4.

5. **Surveillance désactivée.** Pendant la mise en service, une équipe désactive la surveillance de bord sur l'état du senseur stellaire 1 parce qu'elle se déclenche pendant un étalonnage. À l'aide du tableau 17.5, indiquez quelle réponse autonome est perdue tant que la surveillance est désactivée, ce que l'équipe doit faire pour couvrir ce manque, et ce que doit contenir l'entrée du journal.

6. **Sol ou satellite.** La tension du bus affichée dans le MCS baisse de 2,1 V d'un échantillon à l'autre et y reste, tandis que la tension de la batterie, le courant de la batterie et la mesure de batterie de la balise sont inchangés. Listez les hypothèses côté sol et côté satellite, les éléments en faveur de chacune, et l'ordre dans lequel vous les testeriez.

7. **Cascade.** À l'aide des cascades de pannes du §17.6, rédigez la chaîne d'événements qui suit une disjonction sur surintensité de la ligne d'alimentation de l'attitude d'EOSAT-1 pendant un passage de prise de vue, avec les alarmes que verrait l'équipe dans leur ordre d'arrivée. Quelle alarme correspond au premier événement ?

8. **Dire de quel nombre on parle.** Après un événement de bord, un opérateur annonce « niveau deux » sur la boucle. Donnez quatre significations différentes que cela pourrait avoir sur EOSAT-1, et reformulez l'annonce pour qu'elle ne puisse pas être mal comprise.

9. **Hitomi.** Lisez le rapport intermédiaire de la JAXA (référence 4). Listez trois constats liés à l'exploitation et, pour chacun, la pratique de ce chapitre ou du chapitre 7 qui l'aurait détecté.

10. **Mars Climate Orbiter.** Les inquiétudes de l'équipe de navigation ont circulé par courriel. Concevez la règle minimale de signalement des anomalies, pour une équipe CubeSat de trois personnes, qui aurait obligé à transformer cette inquiétude en décision. Que doit dire la règle sur qui décide et dans quel délai ?

---

## Références

1. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 31 July 2008, clause 5.8.2.3 et annexe H. [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
2. ECSS, *Space engineering — Telemetry and telecommand packet utilization* (ECSS-E-ST-70-41C), ECSS Secretariat, ESA-ESTEC, 15 April 2016, services 5, 12 et 19. [https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/](https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/)
3. NASA, « NASA Returns Hubble Space Telescope to Science Operations », NASA Science, 19 July 2021. [https://science.nasa.gov/missions/hubble/nasa-returns-hubble-space-telescope-to-science-operations/](https://science.nasa.gov/missions/hubble/nasa-returns-hubble-space-telescope-to-science-operations/)
4. JAXA, *Hitomi Experience Report: Investigation of Anomalies Affecting the X-ray Astronomy Satellite « Hitomi » (ASTRO-H)*, Japan Aerospace Exploration Agency, 24 May 2016 (rapport intermédiaire). [https://global.jaxa.jp/projects/sat/astro_h/files/topics_20160524.pdf](https://global.jaxa.jp/projects/sat/astro_h/files/topics_20160524.pdf)
5. STEREO Science Center, « Loss of Contact with STEREO Behind », NASA Goddard Space Flight Center, page d'état révisée le 25 October 2016. [https://stereo-ssc.nascom.nasa.gov/behind_status_orig.shtml](https://stereo-ssc.nascom.nasa.gov/behind_status_orig.shtml)
6. NASA, « NASA Establishes Contact With STEREO Mission », NASA Goddard Space Flight Center, 22 August 2016. [https://www.nasa.gov/feature/goddard/2016/nasa-establishes-contact-with-stereo-mission](https://www.nasa.gov/feature/goddard/2016/nasa-establishes-contact-with-stereo-mission)
7. NASA, *Mars Climate Orbiter Mishap Investigation Board Phase I Report*, 10 November 1999. Œuvre du gouvernement des États-Unis. [https://llis.nasa.gov/llis_lib/pdf/1009464main1_0641-mr.pdf](https://llis.nasa.gov/llis_lib/pdf/1009464main1_0641-mr.pdf)
8. ESA, « ESA declares end of mission for Envisat », press release N° 15-2012, 9 May 2012. [https://www.esa.int/Newsroom/Press_Releases/ESA_declares_end_of_mission_for_Envisat](https://www.esa.int/Newsroom/Press_Releases/ESA_declares_end_of_mission_for_Envisat)
9. Federal Aviation Administration, *Crew Resource Management Training* (Advisory Circular AC 120-51E), FAA, 22 January 2004. Œuvre du gouvernement des États-Unis. [https://www.faa.gov/regulations_policies/advisory_circulars/index.cfm/go/document.information/documentID/22879](https://www.faa.gov/regulations_policies/advisory_circulars/index.cfm/go/document.information/documentID/22879)
10. Newland, F., *Concurrent Spacecraft Design*, manuel ouvert (CC BY 4.0), 2027, chapitres 15 et 18.
