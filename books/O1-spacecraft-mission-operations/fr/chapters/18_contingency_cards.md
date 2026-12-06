# Chapitre 18 — Fiches de contingence

> **Prérequis recommandés.** Chapitre 7, §7.7 (la fiche d'exploitation de référence et la manière de la lire) et la clé de lecture des fiches dans les pages liminaires ; chapitre 17 (la méthode d'anomalie, l'échelle d'escalade et la frontière entre contingence et urgence). Les fiches d'urgence se trouvent au chapitre 19 ; les liens alarme-fiche du système de contrôle de mission sont au chapitre 6, §6.7.7.

Ce chapitre reproduit le jeu de contingence d'EOSAT-1 : les trente fiches de contingence (CTG), dont vingt-sept sont actives et trois sont des renvois retirés. Chaque fiche est la réponse prévue à une anomalie connue qui laisse le temps de confirmer et de diagnostiquer avant d'agir. Le chapitre explique d'abord comment le jeu est organisé et comment une équipe utilise une fiche de contingence en pratique, puis reproduit les fiches regroupées par sous-système, chaque groupe étant introduit par une brève note sur ce que ses fiches ont en commun et sur la manière dont elles s'enchaînent. Les fiches les plus importantes sont reproduites sur une double page ; les autres sont des fiches rapides d'une demi-page qui donnent les grandes lignes de la réponse.

## Objectifs d'apprentissage

À la fin de ce chapitre, vous serez capable de :

1. Trouver la fiche de contingence correspondant à un symptôme donné, à l'aide du regroupement par sous-système, des encadrés de déclenchement et du lien alarme-fiche
2. Expliquer pourquoi une fiche de contingence commence par vérifier ce que la gestion des pannes de bord a déjà fait
3. Suivre une chaîne de fiches de contingence depuis une première fiche jusqu'à sa fiche de reprise ou d'escalade
4. Décider quand une fiche rapide suffit et quand la fiche complète est nécessaire
5. Identifier, pour chaque groupe de sous-systèmes, la condition qui transforme sa contingence en urgence

---

## 18.1 Organisation du jeu de contingence

### 18.1.1 Numéros et groupes

Les numéros des fiches suivent l'ordre dans lequel les procédures du simulateur ont été écrites plutôt que le sous-système auquel elles appartiennent : les fiches de puissance sont CTG-001, CTG-005, CTG-009, CTG-012, CTG-013, CTG-023 et CTG-024. Les numéros sont conservés, car les diapositives du cours, les vidéos et le simulateur les utilisent tous, mais le livre reproduit les fiches regroupées par sous-système, dans l'ordre où un opérateur est susceptible de les chercher. Le tableau 18.1 en est l'index.

**Tableau 18.1** — Les fiches de contingence d'EOSAT-1 par groupe de sous-systèmes, avec la console responsable, le format imprimé et les autres fiches vers lesquelles chacune renvoie l'opérateur. Indicatifs des consoles tels que sur les fiches : EPS/TCS (Puissance et thermique : sous-systèmes d'alimentation électrique et de contrôle thermique), DYN (Dynamique du vol, la console d'attitude), TT&C, SYS (FDIR / Systèmes), CU (Opérations charge utile), PROP (Propulsion).

| Groupe (section) | Fiche | Titre | Resp. | Format | Renvoie vers |
|---|---|---|---|---|---|
| Puissance et thermique (§18.3) | CTG-001 | Délestage sur sous-tension | EPS/TCS | Double page | — |
| | CTG-005 | Mode survie EPS | EPS/TCS | Double page | CTG-009, EMG-002 |
| | CTG-009 | Dégradation du générateur solaire | EPS/TCS | Double page | CTG-002, CTG-005 |
| | CTG-004 | Dépassement thermique | EPS/TCS | Rapide | CTG-002, CTG-023, EMG-001, EMG-006 |
| | CTG-012 | Traitement d'une surintensité | EPS/TCS | Rapide | — |
| | CTG-013 | Défaillance d'un élément de batterie | EPS/TCS | Rapide | CTG-001, EMG-006 |
| | CTG-023 | Délestage progressif | EPS/TCS | Rapide | CTG-001, CTG-009 |
| | CTG-024 | Traitement de la perte d'un panneau solaire | EPS/TCS | Rapide | CTG-001, CTG-002, CTG-023 |
| Attitude (§18.4) | CTG-002 | Reprise après anomalie SCAO | DYN | Double page | CTG-005, CTG-007, EMG-001 |
| | CTG-007 | Anomalie de roue de réaction | DYN | Double page | CTG-002, EMG-005 |
| | CTG-008 | Panne du senseur stellaire | DYN | Double page | CTG-002 |
| | CTG-027 | Synchronisation temporelle GPS et reprise SCAO | DYN | Double page | EMG-005 |
| | CTG-025 | Reprise après perte de capteur SCAO | DYN | Rapide | CTG-002, CTG-008 |
| | CTG-029 | Reprise après défaillance d'un gyromètre | DYN | Rapide | CTG-002, CTG-008, EMG-005 |
| Communications (§18.5) | CTG-019 | Absence de télémesure en début de passage | TT&C | Double page | CTG-010, CTG-011, EMG-004 |
| | CTG-003 | Reprise après perte de liaison TTC | TT&C | Double page | CTG-010, EMG-004 |
| | CTG-014 | Anomalie de TEB | TT&C | Rapide | CTG-003 |
| | CTG-020 | Panne d'antenne de station sol | TT&C | Rapide | CTG-003, CTG-019 |
| Gestion de bord (§18.6) | CTG-010 | Reprise après chien de garde OBDH | SYS | Double page | CTG-002, CTG-021, EMG-003 |
| | CTG-021 | Reprise par le chargeur d'amorçage de l'OBC | SYS | Double page | CTG-002, EMG-003 |
| | CTG-011 | Basculement sur l'OBC redondant | SYS | Double page | CTG-017, CTG-021 |
| | CTG-016 | Défaillance d'un segment mémoire | CU | Rapide | — |
| | CTG-017 | Basculement sur panne de bus | SYS | Rapide | CTG-011 |
| | CTG-030 | Rejet de télécommande et échec de vérification | SYS | Rapide | CTG-003, CTG-019, CTG-021, CTG-028, CTG-029, EMG-003 |
| Charge utile et propulsion (§18.7) | CTG-006 | Anomalie charge utile | CU | Rapide | CTG-004, CTG-005 |
| | CTG-015 | Reprise après image corrompue | CU | Rapide | CTG-016 |
| | CTG-028 | Anomalie de propulsion | PROP | Rapide | CTG-004, CTG-006, EMG-001 |
| Renvois retirés (§18.8) | CTG-018 | Reprise par le chargeur d'amorçage (retirée) | SYS | Renvoi | CTG-021 |
| | CTG-022 | Isolation d'une panne de bus CAN (retirée ; fusionnée dans CTG-017) | SYS | Renvoi | CTG-017 |
| | CTG-026 | Reprise après blocage d'un actionneur SCAO (retirée ; fusionnée dans CTG-007) | DYN | Renvoi | CTG-007 |

*[Source : procedure_index.yaml (identifiants, titres) ; cards/CTG-*.yaml (responsable, format) ; renvois extraits des fichiers de procédures du simulateur dans la configuration de référence du livre ; fiches retirées comme au §18.8. Indicatifs comme au tableau 4.2a du chapitre 4.]*

### 18.1.2 Doubles pages et fiches rapides

Une double page coûte deux pages, et souvent une page blanche avant elle, car une double page s'ouvre toujours sur une page de gauche. Le livre reproduit douze fiches de contingence sur double page et les autres sous forme de fiches rapides. Les douze ont été choisies selon la fréquence à laquelle d'autres fiches y renvoient l'opérateur, plus trois que les supports de cours et les vidéos déroulent pas à pas : CTG-001, CTG-003 et CTG-019.

Une fiche rapide est un canevas à part entière plutôt qu'une procédure tronquée. Elle donne le déclencheur, l'action de mise en sécurité, ce qu'il faut diagnostiquer, comment rétablir et l'état final, en une demi-page. Elle suffit à un contrôleur formé pour reconnaître la situation, mettre le satellite en sécurité et appeler les bonnes personnes. La fiche rapide est complète telle qu'imprimée ; la procédure complète pas à pas qui se trouve derrière chacune est conservée dans le jeu de procédures du simulateur, et une équipe qui a le temps travaille à partir de celle-ci. Une équipe qui dispose de deux minutes avant la perte du signal travaille à partir de la fiche rapide.

*[Source : ECSS-E-ST-70C, clause 5.3.2 (procédures d'exploitation et conditions de leur exécution)]*

### 18.1.3 Déclencheurs et gravités

Chaque fiche de contingence s'ouvre sur une case **déclencheur** : les observations dont une seule suffit pour que la fiche s'applique. De bons déclencheurs décrivent le problème tel que l'opérateur le voit en premier, plutôt que la panne telle que le concepteur la décrit. « Vitesse de la roue 2 bloquée à zéro alors que son courant reste élevé » est un déclencheur ; « grippage du roulement de la roue 2 » est un diagnostic. Les fiches aide-mémoire de l'instructeur du cours ORBIT NORTH consignent le premier indicateur de chaque défaillance injectée, et elles sont la meilleure source de déclencheurs correspondant à ce qu'une console affiche réellement.

Chaque fiche porte aussi une **gravité** en toutes lettres. La gravité indiquée sur une fiche est la valeur de départ ; le directeur de vol (DV) fixe la gravité réelle de chaque anomalie lorsqu'elle est déclarée (chapitre 17, tableau 17.1).

---

## 18.2 Utiliser une fiche de contingence

Le chapitre 7, §7.7, explique la mise en page d'une fiche. Cette section ajoute la manière dont une fiche de contingence s'utilise sous pression.

**Entrer dans la fiche.** L'alarme, l'annonce d'anomalie et le lien du système de contrôle de mission désignent généralement une fiche en quelques secondes (chapitre 6, §6.7.7). Le responsable lit à voix haute l'encadré de déclenchement sur la boucle et confirme qu'au moins un déclencheur est rempli. Si aucun ne l'est, la fiche ne s'applique pas, aussi proche qu'elle paraisse ; l'équipe applique la méthode d'anomalie sans fiche (chapitre 17, §17.2), et le DV décide si une fiche voisine peut être empruntée pour ses étapes de mise en sécurité.

**Lire l'encadré d'abandon avant l'étape 1.** Les conditions ABORT et HOLD s'appliquent à chaque étape. Sur une fiche de contingence, elles nomment généralement la fiche d'urgence qui prend le relais si la situation s'aggrave. L'encadré d'abandon est la forme que prend, sur la fiche, la partie surveillance (watchdog) d'une procédure dans le langage de procédures de l'ECSS (chapitre 7, §7.2.1).

*[Source : ECSS-E-ST-70-32C, clause 5.1 et annexe A (structure d'une procédure : conditions préalables, corps principal, surveillance, confirmation)]*

**Les premières étapes vérifient ce qu'a fait le satellite.** Presque toutes les fiches de contingence d'EOSAT-1 commencent par lire l'état bord : quelles lignes sont délestées, quelle règle s'est déclenchée, dans quel mode se trouve le sous-système d'attitude. Le sol complète, confirme ou annule ensuite la réponse de bord sans la répéter.

**Les branches sont des décisions fondées sur la télémesure.** Une ligne de branche nomme le paramètre et la valeur qui décident du chemin. La fiche de sous-tension, CTG-001, en est l'exemple le plus clair : toute sa structure est une échelle de lignes de branche portant sur un seul paramètre, la tension du bus, aux mêmes niveaux que ceux auxquels le satellite déleste (chapitre 17, tableau 17.6).

**La fiche suivante est celle de la reprise ou de l'escalade.** Les fiches de contingence se terminent de l'une de trois façons : le satellite est revenu au nominal et la fiche suivante est une fiche de routine ; le satellite est dans un état dégradé accepté et la fiche suivante est celle qui restaurera le reste plus tard ; ou la situation s'est aggravée et la fiche suivante est une fiche d'urgence. Le tableau 18.1 montre vers quelles fiches chaque fiche peut renvoyer. La figure 18.1 trace les chaînes principales.

<!-- FIG: Directed graph of the contingency set. Nodes are cards, grouped in five coloured clusters (Power and thermal; Attitude; Communications; Data handling; Payload and propulsion); spread cards drawn as larger boxes, quick cards smaller, the three retired pointers (CTG-018, CTG-022, CTG-026) dashed with arrows to CTG-021, CTG-017 and CTG-007. Edges from Table 18.1 ("sends you to"). The six EMG cards drawn as octagons along the right edge, with every edge into them highlighted. Three chains emphasised with thicker edges: CTG-020 → CTG-003 → EMG-004; CTG-010 → CTG-021 → EMG-003; CTG-002 → CTG-007 → EMG-005. Source: Table 18.1. House style. -->

![Figure 18.1](figures/out/fig_b2_18_1_contingency_graph.png)

**Figure 18.1** — Le jeu de contingence sous forme de graphe. Chaque flèche est un renvoi d'une fiche vers une autre ; les flèches qui sortent du jeu aboutissent aux fiches d'urgence du chapitre 19.

**Sortir de la fiche.** L'état final est validé par le responsable et le DV, avec le numéro d'anomalie. Une fiche de contingence qui se termine avec le satellite dans un état dégradé accepté ouvre aussi le travail qui suit : nouvelles limites, plan révisé, tendance à surveiller (chapitre 11, §11.3).

---

## 18.3 Puissance et thermique

Les fiches de puissance protègent la seule ressource que le satellite ne peut pas emprunter : l'énergie de sa batterie de 100 Wh. Elles partagent une structure. D'abord, lire jusqu'où le satellite est déjà descendu dans l'échelle d'escalade (chapitre 17, tableau 17.6). Ensuite, s'assurer que les générateurs solaires font face au Soleil, car seule la charge relève le bus. Enfin, restaurer les charges une à une, dans l'ordre inverse du délestage, chacune sur une éclipse complète.

Les trois doubles pages couvrent les trois façons dont le bilan énergétique peut se dégrader. **CTG-001** répond à une sous-tension du bus en achevant, depuis le sol et dans un ordre maîtrisé, le délestage que le satellite n'a pas encore fait ; ses lignes de branche sont placées aux niveaux de délestage par ligne du satellite lui-même, si bien que la console Puissance et thermique peut délester avec un niveau d'avance. **CTG-005** fait sortir le sous-système d'alimentation de son mode survie, déclenché à 27,7 V sur le bus ou sur un état de charge bas, et ne restaure les charges qu'une fois la batterie rétablie. **CTG-009** répond quand les surveillances de bord signalent une chaîne de cellules solaires fournissant moins de 70 % de sa production attendue en éclairement. Le satellite se contente de signaler cette condition ; il ne prend aucune mesure, car l'importance d'une chaîne affaiblie dépend de la saison et du plan, et c'est une décision du sol.

Parmi les fiches rapides, **CTG-023** est le pendant de CTG-001 pour l'état de charge, dans le cas d'une longue décharge où la batterie baisse régulièrement plutôt que le bus ne franchit un niveau de tension. **CTG-012** traite une ligne d'alimentation disjonctée sur surintensité ; la disjonction est justifiée, la ligne reste donc coupée tant que la cause n'est pas connue, et la réactiver exige d'abord de réarmer l'indicateur de disjonction. **CTG-013** et **CTG-024** traitent la perte d'un élément de batterie et la perte d'un panneau de structure, qui laissent toutes deux un budget énergétique réduit pour la planification. **CTG-004** traite une zone au-dessus de sa limite thermique ; elle est reproduite ici parce que les réchauffeurs et les charges sont les outils de la console Puissance et thermique.

Une batterie qui continue de baisser au soleil alors que tout a été délesté, ou un état de charge inférieur à 10 %, franchit la frontière d'urgence du groupe et relève d'EMG-002 ; un réchauffeur bloqué allumé avec une température qui monte sans contrôle relève d'EMG-006.

*[Source : simulation.yaml eps.bus_protection, eps.load_shed ; monitoring/s12_definitions.yaml (surveillances de production des générateurs à 70 %, signalement seulement) ; procedures/contingency/undervoltage_loadshed.md, eps_safe_mode.md, solar_array_degradation.md, progressive_load_shed.md, overcurrent_response.md]*

{{card CTG-001}}

{{card CTG-005}}

{{card CTG-009}}

{{card CTG-004 quick}}
{{card CTG-012 quick}}
{{card CTG-013 quick}}
{{card CTG-023 quick}}
{{card CTG-024 quick}}

---

## 18.4 Attitude

Le système de contrôle d'attitude et d'orbite (SCAO) d'EOSAT-1 comprend quatre roues de réaction en pyramide, deux senseurs stellaires, six têtes de senseurs solaires grossiers, un magnétomètre unique, trois gyromètres monoaxes, trois magnétocoupleurs et un récepteur GPS (Global Positioning System). La redondance diffère d'un équipement à l'autre, et les fiches d'attitude la suivent : là où il existe un équipement de rechange, la fiche bascule dessus ; là où il n'y en a pas, la fiche reconfigure l'estimateur pour voler avec ce qui reste ; et là où le résultat ne suffit pas au pointage fin, la fiche accepte un mode dégradé.

Les quatre doubles pages couvrent les cas les plus fréquents. **CTG-002** est la fiche d'attitude générale ; on y entre sur une forte erreur d'attitude, une roue chaude ou un senseur aveuglé, et elle vise à rétablir un pointage nadir stable. **CTG-007** isole une roue au comportement anormal ou grippée et continue sur trois ; une pyramide à trois roues sur quatre contrôle encore les trois axes, au prix d'une gestion du moment cinétique plus fréquente. **CTG-008** bascule du senseur stellaire 1 au senseur stellaire 2 et ne se replie sur le pointage solaire que si les deux sont perdus ; la règle de bord fait généralement le basculement en premier (chapitre 17, §17.8.2). **CTG-027** traite un problème de synchronisation temporelle : un saut du temps de bord de plus de 5 s fait passer le sous-système d'attitude dans son mode de démarrage de sécurité, et la fiche rétablit le temps GPS, puis remet en service les modes d'attitude dans l'ordre.

Les fiches rapides couvrent les défaillances plus rares : un capteur perdu sans rechange (**CTG-025**) et un gyromètre dont le biais ne s'élimine pas par étalonnage (**CTG-029**). Une roue grippée, plutôt que dégradée, avait autrefois sa propre fiche, CTG-026 ; ses étapes étant les mêmes que celles de CTG-007, elle a été fusionnée dans CTG-007, qui porte désormais le déclencheur de roue bloquée.

Des vitesses angulaires supérieures à 2°/s sur un axe quelconque signifient que le satellite est en culbutage, ce qui constitue la frontière d'urgence du groupe et le déclencheur d'EMG-005.

*[Source : subsystems/aocs.yaml (quatre roues ; codes de modes) ; procedures/contingency/aocs_anomaly.md, reaction_wheel_anomaly.md, star_tracker_failure.md, gps_time_sync_recovery.md, aocs_sensor_loss_recovery.md, gyro_failure.md ; procedures/emergency/loss_of_attitude.md (2°/s)]*

{{card CTG-002}}

{{card CTG-007}}

{{card CTG-008}}

{{card CTG-027}}

{{card CTG-025 quick}}
{{card CTG-029 quick}}

---

## 18.5 Communications

Les fiches de communications commencent au sol. Un passage muet ou défaillant relève plus souvent d'une panne au sol que d'une panne du satellite, et le sol peut être vérifié sans rien envoyer au satellite (chapitre 10, §10.5 ; chapitre 17, §17.5).

**CTG-019**, pour l'absence de télémesure en début de passage, est le modèle. Elle confirme d'abord la station, son pointage, sa prévision et sa configuration ; elle exige une prévision d'orbite récente et assez de passage restant pour achever le tri. Ce n'est qu'ensuite qu'elle envoie quoi que ce soit. Sa première commande est une demande de télémesure de servitude à l'aveugle, car sur EOSAT-1 toute télécommande acceptée met l'émetteur en marche pour 300 s : l'absence de télémesure avant la première commande d'un passage est normale, l'absence de télémesure après celle-ci est la contingence. La fiche parcourt ensuite la chaîne radio du satellite : un basculement à l'aveugle sur le transpondeur redondant, qui n'est entendu que si le récepteur de l'équipement sélectionné est vivant ; l'amplificateur de puissance, mis en marche et si nécessaire redémarré ; puis l'antenne. Chaque étape est la moins intrusive qui permette de discriminer l'hypothèse suivante. La fiche lit aussi la balise en ultra-haute fréquence (UHF), qui rend compte de l'état de l'amplificateur de puissance : une balise montrant l'amplificateur éteint envoie directement l'opérateur à l'étape de l'amplificateur. La mesure de batterie de la balise mérite la même attention, car une bande S muette peut être le satellite qui protège sa batterie, auquel cas la bonne fiche est une fiche de puissance (chapitre 17, §17.8.1).

**CTG-003** traite une liaison perdue après l'acquisition ou qui tombe en cours de passage. Après le même contrôle du sol, elle tente une réacquisition à l'aveugle sur le transpondeur principal, puis sur le redondant, puis de nouveau sur le principal, et vérifie la qualité de la liaison ainsi que la santé des sous-systèmes d'alimentation et de l'ordinateur une fois la liaison revenue ; une liaison qui revient faible est ramenée au débit bas. Si aucune liaison ne revient après deux passages consécutifs, elle passe la main à la fiche d'urgence.

Les fiches rapides couvrent un taux d'erreur binaire en hausse (**CTG-014**), traité comme une liaison qui se dégrade plutôt qu'une liaison perdue, et une panne d'antenne de station sol (**CTG-020**). CTG-020 est une fiche consultative : elle ne contient aucune télécommande satellite, car la solution est au sol et dans le plan.

L'absence de télémesure pendant deux fenêtres de passage consécutives ou plus constitue la frontière d'urgence du groupe, EMG-004. Avant ce point, la minuterie de perte de commande du satellite n'a pas encore expiré : EOSAT-1 ne bascule sur son autre transpondeur qu'après 24 heures sans télécommande acceptée.

*[Source : procedures/contingency/no_telemetry_at_pass.md, ttc_link_loss.md, ber_anomaly.md, gs_antenna_failure.md ; procedure_index.yaml (CTG-020 consultative) ; subsystems/ttc.yaml cmd_loss_switch_timeout_s ; procedures/emergency/loss_of_communication.md]*

{{card CTG-019}}

{{card CTG-003}}

{{card CTG-014 quick}}
{{card CTG-020 quick}}

---

## 18.6 Gestion de bord et logiciel de bord

Les fiches de gestion de bord traitent de l'ordinateur, de son logiciel, de sa mémoire et de son bus de données interne. Ce sont les fiches où l'ordre des étapes compte le plus, car un redémarrage ou un basculement réinitialise un état dont dépend le reste du satellite.

**CTG-010** répond à un redémarrage que le sol n'a pas commandé. Elle confirme que l'ordinateur a redémarré correctement, restaure ce qu'un démarrage réinitialise, et décide si la cause était ponctuelle ou systémique (chapitre 17, §17.8.3). **CTG-021** récupère un ordinateur resté dans son chargeur d'amorçage : le satellite est réduit à la balise UHF et n'a ni mémoires, ni plan bord, ni charge utile, et la fiche ramène l'application avec précaution, sans aggraver la situation. **CTG-011** bascule de l'ordinateur A à l'ordinateur B quand l'ordinateur A continue de défaillir ; c'est le dernier recours avant la fiche d'urgence de redémarrage commandé depuis le sol, EMG-003.

Les fiches rapides traitent un segment défaillant de la mémoire de masse de la charge utile (**CTG-016**), un bus de données interne défaillant (**CTG-017**) et une télécommande refusée ou non vérifiée (**CTG-030**). CTG-030 mérite un mot : une commande refusée est généralement le satellite qui se protège, et le code d'échec dit pourquoi. La fiche décode la raison et renvoie l'opérateur vers la fiche qui la traite, plutôt que de renvoyer la commande.

*[Source : procedures/contingency/obdh_watchdog_recovery.md, obc_bootloader_recovery.md, obc_redundancy_switchover.md, memory_segment_failure.md, bus_failure_switchover.md, tc_rejection.md ; procedure_index.yaml]*

{{card CTG-010}}

{{card CTG-021}}

{{card CTG-011}}

{{card CTG-016 quick}}
{{card CTG-017 quick}}
{{card CTG-030 quick}}

---

## 18.7 Charge utile et propulsion

Les fiches de charge utile partagent une règle : la charge utile est critique pour la mission, mais pas pour la survie. L'action de mise en sécurité par défaut consiste à mettre l'instrument en attente ou hors tension et à protéger la plateforme, puis à enquêter. **CTG-006** traite une température du plan focal hors limites ou qui monte trop vite alors que le refroidisseur fonctionne ; **CTG-015** traite les images dont la somme de contrôle échoue, et tranche entre une cause thermique, un segment mémoire (transmis à CTG-016) et un incident ponctuel.

**CTG-028** traite une anomalie de propulsion : poussée faible, neutraliseur défaillant, court-circuit de grille ou allumage manqué, perte d'iode ou réservoir hors bande. Son objectif de reprise est de mettre le propulseur en sécurité et de savoir exactement quels incrément de vitesse et durée de poussée il reste, plutôt que de réparer le propulseur. Sur EOSAT-1, le propulseur a trois usages : l'évitement de collision, une compensation de traînée limitée et les arcs de retrait de fin de vie, pour lesquels au moins 40 m/s, 170 h de durée de poussée et 500 allumages sont réservés à partir du milieu de la mission (chapitre 19). Une anomalie de propulsion est donc aussi une question de retrait.

*[Source : procedures/contingency/payload_anomaly.md, corrupted_image.md, propulsion_anomaly.md ; subsystems/prop.yaml (usages du propulseur ; politique de réserve)]*

{{card CTG-006 quick}}
{{card CTG-015 quick}}
{{card CTG-028 quick}}

---

## 18.8 Fiches retirées

Trois fiches de contingence sont retirées. Chacune est reproduite sous forme de renvoi, pour qu'un opérateur qui tient une ancienne référence, une diapositive de cours ou une vidéo citant l'ancien numéro soit dirigé vers la fiche qui l'a remplacée. Une fiche retirée ne commande rien.

- **CTG-018**, Reprise par le chargeur d'amorçage, faisait double emploi avec la fiche de reprise par le chargeur d'amorçage et s'en était écartée. Utiliser **CTG-021**.
- **CTG-022**, Isolation d'une panne de bus CAN, était un quasi-doublon de la fiche de basculement de bus : même déclencheur, même basculement et mêmes contrôles. Ses quelques contrôles supplémentaires (l'image applicative en cours d'exécution, la température de l'ordinateur, la tension du bus après le basculement, et ne jamais revenir sur un bus qui se rétablit de lui-même) ont été transférés dans **CTG-017**.
- **CTG-026**, Reprise après blocage d'un actionneur SCAO, répétait l'essentiel de la fiche des roues de réaction. Son déclencheur de roue bloquée, ses deux échantillons de télémesure de servitude à 30 s d'intervalle et sa coupure de dernier recours de la ligne d'alimentation des roues ont été transférés dans **CTG-007**.

Retirer une fiche plutôt que la supprimer applique la règle de gestion de configuration du chapitre 7, §7.6 : un identifiant, une fois attribué, n'est jamais réutilisé pour autre chose.

*[Source : fiches CTG-017, CTG-007, CTG-018, CTG-022, CTG-026 (notes de révision) ; procedure_index.yaml]*

{{card CTG-018 quick}}
{{card CTG-022 quick}}
{{card CTG-026 quick}}

---

## Synthèse

| Thème | Point clé |
|---|---|
| Le jeu | 30 fiches de contingence, dont 27 actives ; CTG-018, CTG-022 et CTG-026 retirées et reproduites sous forme de renvois vers CTG-021, CTG-017 et CTG-007 |
| Organisation | Numéros conservés du simulateur ; fiches reproduites par groupe de sous-systèmes, dans l'ordre où un opérateur les cherche |
| Formats | 12 doubles pages, choisies selon la fréquence des renvois depuis d'autres fiches, plus CTG-001, CTG-003 et CTG-019 ; les autres en fiches rapides |
| Déclencheurs | Rédigés tels que la console montre le problème en premier, dans les termes de l'opérateur plutôt que sous le nom que le concepteur donne à la panne |
| Utilisation | Lire le déclencheur à voix haute ; lire d'abord l'encadré d'abandon ; vérifier ce qu'a fait le satellite avant d'agir ; les branches décident sur la télémesure ; la fiche suivante est celle de la reprise ou de l'escalade |
| Frontières d'urgence | Puissance : batterie en baisse au soleil après délestage complet, ou SoC sous 10 % (EMG-002). Attitude : vitesses angulaires supérieures à 2°/s (EMG-005). Communications : aucune télémesure pendant deux fenêtres de passage (EMG-004). Ordinateur : redémarrage commandé nécessaire (EMG-003). Thermique : emballement d'un réchauffeur (EMG-006) |

---

## Exercices

1. **Trouver la fiche.** Pour chaque premier indicateur, nommez la fiche et la section de ce chapitre : (a) la vitesse d'une roue bloquée à zéro alors que son courant reste élevé ; (b) la balise entendue avec l'image du chargeur d'amorçage et le nombre de redémarrages augmenté d'une unité ; (c) une chaîne de cellules solaires à 60 % de sa production attendue en éclairement ; (d) une commande refusée à l'acceptation avec un code d'échec ; (e) pas de porteuse à l'acquisition, station en bon état.

2. **Double page ou fiche rapide.** Choisissez une fiche rapide du tableau 18.1 et argumentez sur l'opportunité de la promouvoir en double page. Utilisez les critères du §18.1.2, le nombre de fiches qui y renvoient l'opérateur, et la pression du temps sous laquelle elle est utilisée.

3. **Chaîne.** En partant de CTG-019, suivez chaque chemin du tableau 18.1 jusqu'à son terme. Quels chemins aboutissent à une fiche d'urgence, lesquels à une fiche de routine, et lesquels n'ont pas de fiche suivante ? Proposez une fiche suivante pour chaque chemin qui n'en a pas.

4. **Qu'a fait le satellite ?** CTG-001 s'ouvre alors que le satellite a déjà délesté les lignes de sa charge utile et de son refroidisseur. Rédigez les deux premières étapes de la fiche telles qu'elles devraient se lire, de sorte qu'elles confirment la réponse de bord sans la répéter.

5. **Rédaction de déclencheurs.** Réécrivez le déclencheur de CTG-029, Reprise après défaillance d'un gyromètre, sous forme de trois observations qu'une console d'attitude verrait en premier. Utilisez les noms de paramètres du tableau de télémesure de la fiche.

6. **Frontière d'urgence.** Pour le groupe communications, la frontière avec EMG-004 est de deux fenêtres de passage sans télémesure. À l'aide des statistiques de contact d'EOSAT-1 (chapitre 8 ou chapitre 10), estimez le temps écoulé que cela représente au pire, et comparez-le à la minuterie de perte de commande de 24 heures. Que doit faire l'équipe dans l'intervalle entre les deux ?

---

## Références

1. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 31 July 2008, clauses 5.3.2 (procédures d'exploitation) et 5.8.2.3 (examen des anomalies). [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
2. ECSS, *Space engineering — Test and operations procedure language* (ECSS-E-ST-70-32C), ECSS Secretariat, ESA-ESTEC, 31 July 2008. [https://ecss.nl/standard/ecss-e-st-70-32c-test-and-operations-procedure-language/](https://ecss.nl/standard/ecss-e-st-70-32c-test-and-operations-procedure-language/)
