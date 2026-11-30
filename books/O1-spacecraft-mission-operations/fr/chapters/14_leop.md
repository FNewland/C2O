# Chapitre 14 — Phase de lancement et de début d'orbite (LEOP)

> **Lectures préalables conseillées.** CubeSat Design Specification Rev. 14.1, exigences 2.4.4 et 2.4.5 (délais de déploiement et d'émission) ; ECSS-E-ST-70C, article 5.8.2 (opérations critiques et leurs rapports). Ce chapitre applique le tableau des phases et la chaîne de fiches du chapitre 12 aux premiers jours d'EOSAT-1 en orbite. Il s'appuie sur les produits d'orbite et la détermination d'orbite initiale du chapitre 9, sur l'exploitation des stations et le tri sol ou satellite du chapitre 10, sur le temps et la vérification du chapitre 3, et sur la discipline de la boucle vocale du chapitre 5. Le chapitre 17, §17.4, de *Conception concourante d'engins spatiaux* donne la chronologie de LEOP d'EOSat-3U du point de vue de la conception ; ce chapitre en est la version de l'opérateur pour EOSAT-1, et il imprime les sept fiches de LEOP.

La LEOP ne se joue qu'une fois. Elle commence quand le satellite quitte le lanceur, en culbutant, panneaux solaires repliés, horloge non réglée et ordinateur exécutant seulement un chargeur d'amorçage, et elle se termine quand le satellite se maintient face au Soleil, produit plus de puissance qu'il n'en consomme, garde l'heure, sait où il se trouve et dialogue avec le sol à son débit de routine. Entre les deux s'étend une suite de premières fois : la première commande, la première mise sous tension de chaque équipement, le premier déploiement irréversible. Chaque étape est planifiée, chaque étape a été répétée, et aucune n'a encore été faite avec ce satellite. Ce chapitre explique pourquoi la LEOP d'EOSAT-1 se déroule dans cet ordre, ce que l'équipe surveille et quand elle s'arrête, comment elle trouve un satellite dont l'orbite n'est connue que par la prédiction du lanceur, et pourquoi le premier passage est censé rester muet. Les sept fiches portent les étapes ; le texte en explique les raisons.

## Objectifs d'apprentissage

À la fin de ce chapitre, vous serez capable de :

1. Énoncer les objectifs et l'état de sortie de la LEOP d'EOSAT-1 et expliquer pourquoi le satellite n'a aucun état de repli viable tant qu'ils ne sont pas atteints
2. Expliquer pourquoi le premier passage en bande S reste muet jusqu'à l'acceptation de la première télécommande, et planifier le premier contact en conséquence
3. Justifier l'ordre de vol des sept fiches de LEOP par les dépendances entre puissance, attitude, temps et orbite
4. Distinguer les étapes de LEOP que le sol commande de celles qu'il se contente d'observer, et expliquer pourquoi une séquence automatique se vérifie au lieu de se commander
5. Appliquer les lignes rouges de la LEOP et choisir la fiche de contingence adaptée aux principales défaillances de LEOP

---

## 14.1 Ce que la LEOP doit accomplir

### 14.1.1 L'état de sortie

La LEOP est terminée quand cinq conditions sont réunies et que l'équipe en a fait le tour de table (chapitre 12, tableau 12.2) :

- **Contact.** Une liaison bidirectionnelle en bande S sur le palier de routine de l'échelle de débits, avec le logiciel applicatif en fonctionnement et les rapports de servitude de la plateforme activés.
- **Puissance.** Les deux panneaux solaires déployés et produisant ; un bilan de puissance positif en maintien de pointage Soleil.
- **Attitude.** La culbute de séparation amortie et le contrôle d'attitude maintenant le pointage Soleil, automatiquement, avec les magnétocoupleurs.
- **Temps.** L'horloge de bord réglée depuis le sol et asservie par le récepteur GPS.
- **Orbite.** Une position et une vitesse GPS cohérentes avec l'orbite prédite par le lanceur, distribuées à la dynamique du vol et aux stations.

La fiche LEOP-003 se termine par un tour de table sur ces points et, si tous donnent le GO, déclare la phase de mission 5, la mise en service.

### 14.1.2 Pourquoi la LEOP est la phase la plus risquée

La LEOP se distingue de toutes les phases ultérieures sur trois points.

**Il n'existe aucun état de repli viable.** En exploitation courante, un défaut fait passer le satellite dans un mode survie où il peut attendre, avec un bilan de puissance positif et pointé vers le Soleil, que le sol pose un diagnostic. À la séparation, cet état n'existe pas encore : les panneaux sont repliés, l'attitude n'est pas contrôlée, l'horloge n'est pas réglée. Tant que la LEOP n'est pas achevée, un problème ne peut pas être mis de côté et doit être résolu sur-le-champ ; la LEOP est donc tenue jour et nuit avec toutes les consoles occupées (chapitre 4, §4.5).

**Tout est une première.** Chaque équipement mis sous tension en LEOP l'est pour la première fois en orbite. L'équipe ne sait pas à quoi ressemble la normale pour ce satellite : une valeur qui s'écarte de la prédiction peut donc être un défaut, ou tout simplement la réalité. Le bilan de santé initial existe pour établir cette référence avant que quoi que ce soit ne soit modifié.

**L'orbite est incertaine.** Tant que le récepteur GPS du satellite n'a pas fourni de position, l'équipe ne connaît son orbite que par la prédiction du lanceur, et le satellite peut partager cette orbite avec des dizaines d'autres objets largués par le même lancement.

---

## 14.2 De la séparation au premier contact

### 14.2.1 Ce que le satellite fait de lui-même

Rien n'est commandé depuis le sol avant le premier contact. La première partie de la LEOP est la séquence propre du satellite, fixée par les règles du lanceur et par la conception.

La CubeSat Design Specification exige que les éléments déployables (mâts, antennes, panneaux solaires) attendent au moins 30 minutes après l'activation des contacts de déploiement, et qu'aucun signal ne soit produit ni émis moins de 45 minutes après le largage depuis le déployeur ; le satellite peut être alimenté immédiatement. Les lanceurs imposent leurs propres versions de ces règles, et le plan de LEOP consigne celles qui s'appliquent et vérifie la séquence du satellite par rapport à chacune. La séquence de bord d'EOSAT-1, telle qu'elle est configurée dans le simulateur, comporte une minuterie de séparation de 30 minutes pendant laquelle tout reste éteint. Quand la minuterie expire, les lignes non commutables alimentent l'ordinateur de bord et le récepteur en bande S, l'ordinateur démarre son chargeur d'amorçage, et le compteur de phase de mission passe par la mise sous tension initiale jusqu'au fonctionnement sous chargeur d'amorçage (chapitre 12, tableau 12.1). La balise UHF commence à émettre à ce moment, environ 31 minutes après la séparation. C'est un écart par rapport à la CubeSat Design Specification Rev. 14.1, qui n'autorise aucune émission RF avant 45 minutes après le déploiement : une mission réelle devrait respecter la règle, avec une inhibition plus longue de l'émetteur, ou obtenir une dérogation de son lanceur. Cette vérification est exactement celle que doit faire le plan de LEOP, et LEOP-001 mentionne l'écart dans son état d'entrée.

*[Source : CubeSat Design Specification Rev. 14.1, req. 2.4.4 et 2.4.5 ; sim/configs/eosat1/simulation.yaml phases.separation_timer_s = 1800 s]*

À la fin de la séquence, le satellite est un auditeur à sens unique :

- le chargeur d'amorçage est en fonctionnement et n'accepte qu'une courte liste de commandes : le test de connexion, la commande d'amorçage et quelques fonctions de maintenance ;
- le récepteur en bande S est allumé et l'émetteur en bande S est éteint ;
- la radio de balise UHF distincte, qui ne partage aucun élément de la chaîne en bande S, transmet à 1 kbit/s un petit rapport de servitude de balise qu'une station UHF simple peut entendre ;
- toutes les lignes commutables sont éteintes : ni réchauffeurs, ni contrôle d'attitude, ni charge utile, ni propulsion ;
- l'horloge n'a jamais été réglée et compte depuis l'origine de la mission, de sorte que chaque horodatage indique l'an 2000 ;
- le satellite culbute aux vitesses que lui a imprimées la séparation.

La batterie est la seule réserve d'énergie jusqu'au déploiement des panneaux. Le simulateur d'EOSAT-1 commence la LEOP avec une batterie à 90 % d'état de charge, une batterie fraîchement chargée, et la configuration minimale peut tenir longtemps sur cette charge. Mais les cellules montées sur la structure d'un satellite qui culbute ne voient le Soleil qu'une partie du temps, si bien que ce « longtemps » a une fin, et le plan de LEOP traite la batterie comme l'horloge qui tourne depuis la séparation.

*[Source : simulation.yaml eps.initial.soc_pct ; état d'entrée de la procédure LEOP-001 ; subsystems/ttc.yaml, bloc beacon]*

### 14.2.2 Trouver le satellite

Avant le premier passage, la dynamique du vol transforme l'orbite prédite par le lanceur en prédictions de passages pour Iqaluit et Troll, les deux stations utilisées pour la LEOP. La prédiction est bonne, mais elle comporte une erreur, et cette erreur croît avec le temps. L'erreur dominante est le long de la trace : un satellite largué un peu plus vite ou un peu plus lentement que prévu a une période légèrement différente, et arrive à chaque station un peu plus tôt ou un peu plus tard à chaque orbite. Le calcul du chapitre 16, §16.3.4, en donne l'ordre de grandeur : une erreur de vitesse de 1 m/s le long de la trace modifie la période d'EOSAT-1 d'environ 2,2 s, de sorte qu'au bout d'un jour le satellite arrive à environ 34 s de la prédiction. Pour une antenne de station à grand gain qui suit une trajectoire programmée, une demi-minute peut faire la différence entre acquérir le passage et le manquer.

*[Source : scripts/D4_calc.py §D]*

Les opérateurs utilisent quatre techniques pour trouver un satellite dont l'orbite est incertaine.

- **Une fenêtre d'acquisition large.** La station ouvre son récepteur sur une large plage de fréquences autour du décalage Doppler prédit, de sorte qu'une erreur de timing, qui décale aussi la courbe Doppler, ne place pas la porteuse hors de la plage de recherche du récepteur. LEOP-001 prépare ce réglage avant le passage.
- **L'écoute à large faisceau.** Une balise UHF peut être entendue par une petite antenne à large faisceau qui n'exige aucun pointage précis. Quand le CubeSat OPS-SAT de l'ESA s'est séparé en décembre 2019, son premier signal vérifié a été reçu par un radioamateur en Finlande environ 24 minutes plus tard, et des radioamateurs du monde entier ont signalé la balise dans les heures qui ont suivi.
- **Les décalages temporels.** Si un passage est manqué, la station tente le suivant en décalant la trajectoire programmée plus tôt et plus tard, de façon à encadrer l'erreur probable.
- **L'identification par le Doppler.** Un lancement groupé largue de nombreux objets sur des orbites semblables, et les premiers jeux d'éléments publiés ne permettent pas de savoir lequel est lequel. La courbe Doppler enregistrée pendant un passage fixe l'instant de plus courte distance, et sa comparaison avec les prédictions de chaque objet candidat permet d'identifier le bon.

*[Source : ESA, « OPS-SAT in orbit, a stepping stone to smarter space operations », 20 December 2019]*

Pour EOSAT-1, l'incertitude prend fin tôt, car le satellite porte un récepteur GPS. Dès que LEOP-007 l'a alimenté et que LEOP-006 a activé son rapport de navigation, le satellite fournit sa propre position et sa propre vitesse, et LEOP-003 les compare à la prédiction (§14.3.7). Un satellite dépourvu de GPS doit s'en remettre pendant des jours à la poursuite au sol ou aux jeux d'éléments publiés (chapitre 9, §9.2.3).

### 14.2.3 Le passage muet

Le premier passage en bande S programmé après la séparation d'EOSAT-1 est muet, et c'est voulu.

À la fin de sa séquence de bord, l'émetteur en bande S est éteint. Aucune minuterie ne l'allume ; c'est une règle autonome qui s'en charge : chaque fois que le satellite accepte une télécommande, la plateforme alimente l'émetteur pendant les 300 secondes suivantes, et chaque nouvelle commande acceptée relance les 300 secondes. La liaison descendante en bande S n'existe donc que pendant que le sol envoie des commandes. À l'AOS du premier passage, il n'y a aucune porteuse à acquérir. Le sol envoie en aveugle, dans la fenêtre prédite, sa première commande, un test de connexion que le chargeur d'amorçage accepte, et la liaison descendante apparaît en réponse.

*[Source : simulation.yaml ttc.auto_tx_hold_s = 300 s ; procédure LEOP-001, étapes 1–2]*

Cette conception a un coût et un avantage. Le coût est que l'équipe ne peut pas confirmer que le satellite est en vie avant de lui envoyer une commande, sauf par la balise UHF. L'avantage est qu'un satellite qui n'entend pas le sol ne gaspille pas de puissance à émettre pour personne, et qu'un émetteur en bande S que le sol n'utilise pas s'éteint de lui-même.

La conséquence opérationnelle est une règle pour le plan de LEOP : **chaque passage censé être muet est inscrit comme muet, avec la raison, avant le lancement.** Un passage qui précède l'expiration de la minuterie de séparation est muet. Un passage en bande S antérieur à la première commande acceptée est muet jusqu'à l'envoi de la commande. Une équipe qui ne l'a pas écrit passera son premier passage à diagnostiquer un défaut qui n'existe pas, et l'erreur est facile à commettre à trois heures du matin sous les yeux du chef de projet.

Un passage qui n'était *pas* censé être muet, où le test de connexion est envoyé sans que rien ne revienne, appelle le tri du chapitre 10 : le sol d'abord, puis le satellite. La fiche LEOP-001 renvoie une fois le test de connexion, puis vérifie la géométrie du passage et le pointage de la station, et si rien n'est entendu, la tentative suivante a lieu au prochain passage programmé à Troll. Aucune fiche du déroulement de LEOP ne demande à l'opérateur de forcer le contact en dehors d'un passage prédit ; le contact n'est attendu que là où la prédiction situe le satellite.

---

## 14.3 L'ordre de passage

### 14.3.1 Sept fiches dans l'ordre des dépendances

Le tableau 14.1 énumère les fiches de LEOP dans l'ordre où elles sont exécutées. Cet ordre découle des dépendances du chapitre 12, §12.4.2, et diffère de l'ordre numérique.

**Tableau 14.1** — Fiches de LEOP d'EOSAT-1 dans l'ordre de vol. Indicatifs tels qu'imprimés sur les fiches : DV (directeur de vol), SYS (FDIR / Systèmes), EPS/TCS (Puissance et thermique), DYN (Dynamique du vol, SCAO), TT&C.

| Ordre | Fiche | Objectif | Responsable (soutien) | Commande ou observe | Laisse le satellite avec |
|---|---|---|---|---|---|
| 1 | LEOP-001 | Première acquisition et amorçage | TT&C (SYS) | Commande | Logiciel applicatif en fonctionnement ; palier de routine ; servitude plateforme activée ; horloge non réglée |
| 2 | LEOP-002 | Bilan de santé initial | EPS/TCS (SYS) | Observe | Aucun changement ; référence enregistrée |
| 3 | LEOP-004 | Déploiement et vérification des panneaux solaires | EPS/TCS | Commande | Les deux panneaux déployés et produisant |
| 4 | LEOP-007 | Mise sous tension séquentielle des charges de LEOP | EPS/TCS (DYN, TT&C, SYS) | Commande | Électronique d'attitude allumée ; senseurs et actionneurs activés ; amortissement en cours |
| 5 | LEOP-005 | Acquisition du Soleil | DYN | Observe | Maintien automatique face au Soleil ; bilan de puissance positif |
| 6 | LEOP-006 | Synchronisation temporelle | DV | Commande | Horloge réglée depuis le sol, puis asservie au GPS ; rapport de navigation activé |
| 7 | LEOP-003 | Détermination d'orbite et fin de LEOP | DYN (TT&C) | Commande la déclaration de phase | Orbite GPS confirmée ; phase 5 |

*[Source : procedures/procedure_index.yaml ; états d'entrée et de sortie des fiches]*

En lisant la dernière colonne de haut en bas, on voit apparaître la logique de l'ordre. On fait parler le satellite ; on enregistre son état avant de toucher à quoi que ce soit ; on lui donne de la puissance ; on lui donne les moyens de contrôler son attitude ; il contrôle son attitude ; on lui donne l'heure ; on lui dit où il est. Chaque fiche a besoin de la précédente. Le bilan de santé a besoin du logiciel applicatif, que démarre la première fiche. Le déploiement précède toute mise sous tension de charge, de sorte que chaque charge ultérieure fonctionne sur la puissance du générateur plutôt que sur la batterie. Le contrôle d'attitude ne peut pas amortir les vitesses angulaires sans que ses senseurs et ses actionneurs soient alimentés. Le réglage de l'horloge depuis le sol a besoin du logiciel applicatif, car la commande de réglage de l'heure ne figure pas sur la liste du chargeur d'amorçage, et l'asservissement au GPS a besoin du récepteur allumé par la fiche de mise sous tension. La fiche d'orbite a besoin du rapport de navigation GPS activé par la fiche de temps.

La suite de cette section reprend les fiches dans l'ordre.

### 14.3.2 Première acquisition et amorçage (LEOP-001)

La première fiche transforme un auditeur à sens unique en un satellite bidirectionnel qui exécute son logiciel applicatif. Elle comporte trois parties.

**Établir le contact.** La station est configurée pour le passage prédit, avec son démodulateur réglé sur le palier de survie de l'échelle en bande S, 1 kbit/s, le seul débit auquel émet le chargeur d'amorçage. À 1 kbit/s, la liaison se ferme avec une très grande marge même en limite de couverture de la station la moins performante, si bien que le premier contact ne dépend pas d'un bon passage. Le test de connexion est envoyé en aveugle, l'acceptation du satellite et le rapport de test de connexion reviennent, et le rapport de balise commence à arriver en bande S.

**Démarrer le logiciel applicatif.** La fiche confirme d'après le rapport de balise que l'ordinateur est sous chargeur d'amorçage, puis envoie la commande d'amorçage. Le chargeur d'amorçage vérifie l'image applicative pendant une courte fenêtre avant de lui passer la main, et pendant cette fenêtre il refuse encore tout ce qui ne figure pas sur sa propre liste. La fiche attend donc le rapport d'achèvement de la commande d'amorçage, qui n'arrive qu'une fois la vérification réussie, avant d'envoyer quoi que ce soit d'autre. Quand le logiciel applicatif fonctionne, la phase de mission passe d'elle-même à LEOP.

**Activer la servitude et le palier de routine.** Le logiciel applicatif démarre avec seulement deux rapports de servitude activés, puissance et balise, pour que l'opérateur puisse juger si le satellite est sûr du point de vue de la puissance avant que quoi que ce soit d'autre ne soit allumé ; la fiche active les rapports thermique, plateforme et radio. Elle lève ensuite le mode balise, le verrou qui maintient la chaîne en bande S sur le palier de survie, et fait passer la liaison descendante au palier de routine, 16 kbit/s. La raison est arithmétique : le flux complet de servitude a besoin d'environ 1,6 kbit/s de canal, plus que ce que transporte le palier de survie, de sorte que la servitude prendrait davantage de retard à chaque passage. À 16 kbit/s, elle occupe moins d'un dixième du canal. Le démodulateur sol doit être réaccordé en même temps, faute de quoi il ne s'accrochera pas au nouveau débit.

*[Source : subsystems/ttc.yaml tm_rate_tiers et beacon_tier ; simulation.yaml housekeeping.default_enabled_sids et commentaire sur l'occupation du canal (1588 bit/s) ; scripts/D4_calc.py §G]*

La fiche ne règle délibérément pas l'horloge : elle note que l'horloge indique l'an 2000 et passe à la suite, car ce réglage revient à LEOP-006 et n'est écrit qu'une fois. Elle ne suppose pas non plus que la liaison descendante restera établie : le maintien de 300 secondes de l'émetteur signifie que si l'équipe cesse d'envoyer des commandes pendant cinq minutes, la liaison descendante tombe. Les fiches de LEOP suivantes la rétablissent quand elles en ont besoin au lieu de la supposer acquise.

{{card LEOP-001}}

### 14.3.3 Bilan de santé initial (LEOP-002)

Le bilan de santé ne commande rien. Il demande la télémesure de servitude de puissance, de thermique, de l'ordinateur et de la radio, compare chaque valeur à sa prédiction, et confirme positivement que tout ce qui doit être éteint l'est : contrôle d'attitude, charge utile, refroidisseur, propulsion.

L'équipe observe avant d'agir, car la première télémesure de servitude après la séparation est le seul enregistrement de l'état du satellite avant que l'équipe n'ait rien modifié. Si une valeur est fausse, l'équipe doit savoir si elle l'était déjà à la séparation ou si elle l'est devenue après une commande, et seule la référence permet de le dire. Les valeurs sont archivées comme référence de la mission, et les fiches de mise en service les remplacent plus tard par de meilleures (chapitre 15).

Les deux règles d'abandon de la fiche montrent ce qui préoccupe la LEOP. Si l'état de charge est inférieur à 50 %, les activités non essentielles sont différées et le déploiement des panneaux et l'acquisition du Soleil sont avancés, car la puissance est la première ressource à s'épuiser. Si la batterie est à moins de 0 °C, l'équipe passe directement à l'étape des réchauffeurs de la fiche de mise sous tension, car une batterie froide ne doit être ni chargée fortement ni déchargée profondément.

{{card LEOP-002}}

### 14.3.4 Déploiement des panneaux solaires (LEOP-004)

Les panneaux sont déployés ensuite, avant que quoi que ce soit d'autre ne consomme de la puissance. EOSAT-1 a des cellules montées sur la structure et deux panneaux déployables sur ses faces ±Y ; une fois déployés, les panneaux portent l'essentiel de la surface de production.

Le déploiement est irréversible, et la fiche est construite pour le confirmer par plusieurs indices : l'état de déploiement de chaque panneau, le courant des chaînes de cellules de chaque panneau, la production totale comparée à la prédiction pour l'angle solaire du moment, et la symétrie entre les deux panneaux. Un panneau qui se déclare déployé mais ne produit rien, ou qui produit beaucoup moins que son jumeau, fait l'objet d'une investigation avant que quoi que ce soit d'autre ne soit allumé. Le moment privilégié pour la fiche est en éclairement, pour que le contrôle de la production ait un sens ; le satellite culbute encore, la production fluctue donc avec la culbute, et la fiche compare à la prédiction plutôt qu'à une valeur fixe.

La fiche se termine par une estimation de la marge de puissance pour le reste de la LEOP. Cette estimation est la preuve dont dispose le directeur de vol pour autoriser la fiche de mise sous tension.

{{card LEOP-004}}

### 14.3.5 Mise sous tension séquentielle (LEOP-007)

Cette fiche alimente les charges dont le reste de la LEOP a besoin, et aucune autre. Son objectif énonce la règle : alimenter ce dont la LEOP a besoin, dans l'ordre des dépendances, et vérifier chaque étape avant la suivante.

- **Les réchauffeurs, seulement si nécessaire.** Les lignes de réchauffage de la batterie et de l'ordinateur ne sont alimentées que si leurs zones ont besoin de chaleur, et la fiche consigne lesquelles l'ont été.
- **L'électronique du contrôle d'attitude,** avec son rapport de servitude, pour que les étapes suivantes puissent être vérifiées.
- **Les senseurs et actionneurs d'amortissement** (magnétomètre et magnétocoupleurs) ainsi que le récepteur GPS, activés *avant* que le mode d'amortissement ne soit commandé. Un mode commandé avant que ses senseurs soient allumés est accepté et ne fait rien d'utile, ce qui est pire qu'un refus, car cela ressemble à un succès.
- **Le mode d'amortissement,** vérifié sur la télémesure du magnétomètre comme sur le mode indiqué.

Tout le reste demeure éteint et relève de la fiche de mise en service qui l'utilise : les roues de réaction restent désactivées jusqu'à COM-004, les senseurs stellaires et les gyromètres éteints jusqu'à COM-003, la ligne de la charge utile jusqu'à COM-009, le refroidisseur jusqu'à COM-010, la ligne de propulsion jusqu'à la préparation des manœuvres. Allumer les charges une à une, en vérifiant chacune, permet d'attribuer à une étape un défaut qui y apparaît. Allumer en un seul passage tout ce dont le satellite aura jamais besoin rendrait la LEOP plus rapide et chaque anomalie ambiguë.

Les conditions préalables de la fiche comprennent un état de charge supérieur à 60 % et une tension de bus dans sa plage ; sa règle d'abandon est un délestage immédiat si la tension du bus baisse, en éteignant d'abord la dernière ligne activée. Les six étapes principales tiennent dans un seul contact de huit minutes.

{{card LEOP-007}}

### 14.3.6 Acquisition du Soleil (LEOP-005)

LEOP-005 est une fiche qui ne commande rien. Elle observe le contrôle d'attitude faire ce pour quoi il a été conçu : amortir la culbute avec une loi magnétique d'amortissement des vitesses, passer automatiquement au mode de pointage Soleil grossier quand la vitesse angulaire est restée inférieure à 0,5 °/s pendant 30 secondes, puis se stabiliser dans un maintien face au Soleil avec un bilan de puissance positif.

La fiche est rédigée comme une observation pour trois raisons. D'abord, la séquence est automatique, et commander à l'intérieur d'une séquence automatique revient à la contrarier : une commande de mode envoyée pendant la transition peut être acceptée et laisser le satellite dans un état que ni la conception ni la fiche n'avaient prévu. Ensuite, elle est lente : les notes de conception prévoient environ trois quarts d'orbite pour amortir une culbute de séparation de 14 °/s, et la fiche peut s'étendre sur plusieurs passages, pendant lesquels le satellite continue sans le sol. Enfin, ce qu'il faut vérifier est la transition plutôt que le mode. La règle appliquée dans toutes les fiches d'attitude d'EOSAT-1 est de commander ce qui se commande, d'attendre et de vérifier ce qui est automatique, et de ne jamais vérifier le mode que l'on vient de quitter.

*[Source : subsystems/aocs.yaml control.transitions (0,5 °/s tenus 30 s ; erreur Soleil de 15° tenue 60 s) et notes de conception sur les magnétocoupleurs]*

Sans senseur stellaire alimenté, le contrôle d'attitude ne peut pas passer de lui-même au-delà du mode Soleil grossier, car ce passage exige une solution valide du senseur stellaire. Le maintien face au Soleil est l'état où la LEOP s'arrête légitimement, et c'est l'état dont part la mise en service. Le test de sortie de la fiche porte sur la puissance : production supérieure à 40 W, avec un état de charge stable ou croissant. Si les vitesses ne diminuent pas au bout de 15 minutes, la première vérification consiste à s'assurer que le magnétomètre et les magnétocoupleurs sont effectivement activés, car la cause la plus probable est une étape de la fiche de mise sous tension qui n'a pas pris.

{{card LEOP-005}}

### 14.3.7 Synchronisation temporelle (LEOP-006)

Tant que cette fiche n'a pas été exécutée, l'horloge de bord n'a pas simplement dérivé : elle n'a jamais été réglée. Elle compte depuis l'origine de la mission, le 1er janvier 2000, et la référence de temps indique « aucune ». Chaque paquet de servitude, chaque événement et chaque enregistrement stocké produits jusque-là portent un horodatage de l'an 2000. Le satellite se comporte correctement, mais cette situation doit cesser avant que quoi que ce soit ne dépende du temps : télécommandes datées, récupération de la télémesure enregistrée par date, géolocalisation des images et ordre de l'archive.

La fiche règle l'horloge en deux temps, et leur ordre en est le point principal.

**Le sol d'abord.** L'opérateur lit l'horloge de bord, calcule l'écart avec l'UTC sol et envoie une commande de réglage de l'heure. Le temps de propagation aller est pris en compte par habitude, bien qu'il soit faible pour EOSAT-1 : quelques millisecondes même en limite de passage, soit deux ordres de grandeur sous le seuil de précision de 1 s de la fiche. Le réglage amène l'horloge à moins d'une seconde de l'UTC, et la référence de temps indique « sol ».

**Le GPS ensuite.** Dès que le récepteur a un point tridimensionnel (un démarrage à froid peut prendre jusqu'à 15 minutes après la mise sous tension), la fiche active le rapport de navigation GPS et envoie la synchronisation sur le temps GPS, après quoi la référence indique « GPS » et l'horloge est asservie en permanence.

*[Source : procédure LEOP-006, étapes 2–6a ; scripts/D4_calc.py §C (distance oblique au masque de 5° : 2111 km ; temps de propagation : 7 ms)]*

L'ordre compte en raison d'une protection du contrôle d'attitude : un saut de temps supérieur à 5 secondes par la voie GPS renvoie le contrôle d'attitude dans son mode de démarrage sûr. Exécutée en premier sur une horloge jamais réglée, la synchronisation GPS ferait sauter l'horloge de plus de vingt-six ans et réinitialiserait le contrôle d'attitude au milieu de la LEOP, annulant LEOP-005. Exécutée après le réglage depuis le sol, le saut GPS est de quelques millisecondes. Inscrire cet ordre dans la fiche est plus sûr que de compter sur la mémoire d'un opérateur.

Une condition préalable de plus protège l'horloge : aucune télécommande datée ne peut être chargée avant son réglage. Une commande datée pour s'exécuter à une date réelle et envoyée alors que l'horloge indique l'an 2000 ne s'exécutera pas au moment voulu.

{{card LEOP-006}}

### 14.3.8 Détermination d'orbite et fin de la LEOP (LEOP-003)

La dernière fiche de LEOP confirme où se trouve le satellite et déclare la fin de la LEOP.

Elle lit le rapport de navigation GPS et le vérifie avec une profondeur croissante : un point tridimensionnel sur au moins quatre satellites ; une position dont l'altitude se situe dans la plage attendue d'après l'orbite prédite ; un vecteur d'état dont les normes de la position et de la vitesse sont cohérentes avec une orbite circulaire à cette altitude ; et, de la part de la dynamique du vol, une orbite ajustée sur les données GPS qui concorde avec la prédiction du lanceur en inclinaison, en excentricité et en heure locale du nœud ascendant. Un second point, quelques minutes plus tard, doit concorder avec le premier. L'orbite affinée est distribuée à la dynamique du vol et aux stations ; rien n'est envoyé au satellite, dont le récepteur sait déjà où il se trouve.

*[Source : procédure LEOP-003, étapes 1–6 (plage de contrôle d'altitude 495–540 km ; inclinaison à 0,2° près de 97,39° ; LTAN à 15 min près)]*

La fiche fait ensuite le tour de table de tous les postes. Chacun répond pour sa part de l'état de sortie du §14.1.1. Si tous donnent le GO, le directeur de vol autorise la déclaration, et la dernière commande de la fiche fait passer la phase de mission à la mise en service. Le satellite est laissé en maintien face au Soleil, roues désactivées, charge utile éteinte, récepteur GPS allumé, soit exactement l'état d'entrée de la première fiche de mise en service. Le chapitre 9, §9.2.3, traite du côté dynamique du vol de la première solution d'orbite.

{{card LEOP-003}}

---

## 14.4 Lignes rouges

Chaque fiche de LEOP a ses propres règles d'abandon et d'attente. Quelques règles s'appliquent à toute la phase, et l'équipe les lit lors de la présentation précédant le premier passage. Le tableau 14.2 les donne avec leurs raisons.

**Tableau 14.2** — Lignes rouges de la LEOP d'EOSAT-1.

| Règle | Raison |
|---|---|
| Aucune commande sans le GO du directeur de vol | En LEOP, chaque commande est une première ; le tour de table permet à l'équipe de vérifier que tout le monde s'accorde sur l'état avant qu'il ne change |
| Contact uniquement pendant les passages prédits ; ne jamais forcer le contact | Une commande envoyée hors passage n'atteint personne, et une équipe qui croit avoir le contact alors qu'elle ne l'a pas prend des décisions sur des données périmées |
| Continuer à commander tant que la liaison descendante est nécessaire | L'émetteur s'éteint 300 s après la dernière commande acceptée ; une équipe qui se tait perd sa télémesure |
| Une modification à la fois, vérifiée avant la suivante | Un défaut qui apparaît après deux modifications simultanées ne peut être attribué à aucune des deux |
| Déployer en éclairement si possible | Le déploiement est confirmé en partie par la production, qui a besoin du Soleil |
| L'heure sol avant l'heure GPS | Un saut GPS de plus de 5 s envoie le contrôle d'attitude dans son mode de démarrage sûr |
| Aucune télécommande datée avant le réglage de l'horloge | Leurs dates sont interprétées par rapport à une horloge qui indique l'an 2000 |
| Respecter les seuils de puissance | État de charge supérieur à 60 % pour commencer la mise sous tension ; supérieur à 40 % pour observer l'acquisition du Soleil ; inférieur à 50 % au bilan de santé, il fait avancer les actions de puissance |
| La phase n'est déclarée que par LEOP-003, après le tour de table | La déclaration modifie les autorisations de bord (chapitre 12, §12.1.2) et doit correspondre à la décision du sol |

*[Source : procédures LEOP-001 à LEOP-007 (conditions préalables et traitement des situations non nominales) ; simulation.yaml ttc.auto_tx_hold_s]*

---

## 14.5 Quand la LEOP tourne mal

Les défaillances de LEOP sont traitées avec les mêmes fiches de contingence et d'urgence que les défaillances ultérieures, imprimées aux chapitres 18 et 19. Ce qui diffère, c'est l'état dont elles partent : sans maintien face au Soleil, l'équipe dispose de moins de temps et de moins d'options. Le tableau 14.3 énumère les défaillances auxquelles le plan de LEOP d'EOSAT-1 se prépare.

**Tableau 14.3** — Principales défaillances de LEOP et fiche qui y répond.

| Défaillance | Premier indice | Fiche |
|---|---|---|
| Aucune réponse au test de connexion lors d'un passage censé répondre | Pas de rapport d'acceptation ; pas de porteuse en bande S après la commande | CTG-019, le sol d'abord ; nouvel essai au passage de la station suivante |
| Le logiciel applicatif échoue à sa vérification d'amorçage | Commande d'amorçage suivie d'un rapport d'échec ; l'ordinateur reste sous chargeur d'amorçage | CTG-021 |
| L'ordinateur se réinitialise plus tard pendant la LEOP | Seul le rapport de balise sur la liaison descendante ; phase revenue au fonctionnement sous chargeur d'amorçage | CTG-021 ; EMG-003 si cela se répète ; puis de nouveau LEOP-001 |
| Batterie en baisse pendant l'amortissement ou la mise sous tension | État de charge et tension de bus en baisse ; début du délestage | CTG-001 ; la règle d'abandon de LEOP-007 déleste d'abord la dernière charge |
| Vitesses qui ne diminuent pas après la commande d'amortissement | Vitesses angulaires stables ou croissantes au bout de 15 minutes | Abandon de LEOP-005 : vérifier que senseurs et actionneurs sont activés ; EMG-005 si l'attitude est perdue |
| Un panneau ne se déploie pas ou ne produit pas | Échec du contrôle de l'état de déploiement, des courants de chaîne ou de la symétrie | Traitement non nominal de LEOP-004 ; CTG-024 |
| Liaison perdue après avoir été établie | Perte de la porteuse en milieu de passage | CTG-003 |

*[Source : procedure_index.yaml ; procédures LEOP-001 à LEOP-007, traitement des situations non nominales]*

Une réinitialisation pendant la LEOP mérite qu'on s'y arrête. Elle ramène le satellite sous chargeur d'amorçage et le compteur de phase de mission au fonctionnement sous chargeur d'amorçage (chapitre 12, §12.1.2). Chaque fiche de LEOP déjà achevée doit être revérifiée : le logiciel applicatif doit être démarré, la servitude réactivée et l'horloge de nouveau réglée, car la réinitialisation fait aussi repartir l'horloge de son origine. Les charges alimentées par LEOP-007 peuvent avoir survécu ou non à la réinitialisation, et l'équipe doit lire leur état au lieu de le supposer.

---

## 14.6 Le rythme d'une LEOP

Sur le réseau à deux stations, EOSAT-1 a environ 20 passages par jour, avec un intervalle médian de 84 minutes entre deux contacts et un intervalle maximal de 147 minutes. Un quart de huit heures voit environ sept contacts. Cette arithmétique façonne le travail.

- **Chaque passage est planifié.** Avant chaque contact, le directeur de vol présente la fiche, les étapes et ce qui sera décidé. Un passage de sept ou huit minutes ne laisse pas le temps de décider de la suite une fois qu'il a commencé.
- **Entre les passages, on analyse.** La télémesure du dernier passage est lue intégralement, la référence mise à jour, la fiche suivante préparée. Les ingénieurs du constructeur, en salle d'appui, répondent aux questions sur les valeurs qui paraissent étranges.
- **Certaines fiches s'étendent sur plusieurs passages.** L'acquisition du Soleil peut prendre l'essentiel d'une orbite ; le point GPS peut ne pas arriver avant la LOS. Les fiches sont rédigées pour que le satellite continue en sécurité entre les passages et que le sol reprenne là où il s'était arrêté.
- **Les changements de quart évitent les étapes critiques.** La passation de consignes (NOM-012) est placée entre deux fiches, jamais au milieu du déploiement ou de l'amorçage, et le directeur de vol sortant conserve l'autorité tant qu'une anomalie est ouverte (chapitre 5, §5.8).

À la fin de la LEOP, l'équipe rédige le rapport de LEOP : ce qui a été fait, les heures des jalons, les valeurs de référence, les anomalies et leur état, et la configuration transmise à la mise en service. L'ECSS-E-ST-70C demande un rapport d'évaluation technique après la LEOP et les autres opérations critiques ; pour une petite équipe, il tient en quelques pages, et c'est le premier document que lit l'équipe de mise en service.

*[Source : scripts/D4_calc.py §B ; ECSS-E-ST-70C article 5.8.2.4 b]*

---

## Synthèse

| Thème | À retenir |
|---|---|
| État de sortie | Liaison bidirectionnelle sur le palier de routine, panneaux déployés et bilan de puissance positif, maintien automatique face au Soleil, horloge réglée et asservie au GPS, orbite confirmée ; LEOP-003 déclare la phase 5 après le tour de table |
| Risque | Aucun état de repli viable avant d'atteindre l'état de sortie ; chaque étape est une première ; l'orbite est incertaine |
| De la séparation au contact | Minuterie de 30 minutes ; ordinateur sous chargeur d'amorçage ; récepteur allumé, émetteur en bande S éteint ; balise UHF ; horloge non réglée ; culbute |
| Trouver le satellite | Fenêtre d'acquisition large, écoute à large faisceau, décalages temporels, identification par le Doppler ; le GPS met fin à l'incertitude |
| Passage muet | L'émetteur en bande S ne s'allume que pendant 300 s après chaque commande acceptée ; la première commande est envoyée en aveugle ; les passages muets attendus sont inscrits dans le plan |
| Ordre de passage | 001 → 002 → 004 → 007 → 005 → 006 → 003 : parler, observer, alimenter, activer le contrôle d'attitude, tenir le Soleil, régler l'heure, confirmer l'orbite |
| Commander ou observer | LEOP-002 et LEOP-005 ne commandent rien ; le sol attend les séquences automatiques et les vérifie |
| Temps | Réglage sol d'abord, asservissement GPS ensuite, car un saut GPS de plus de 5 s réinitialise le contrôle d'attitude |
| Lignes rouges | GO du DV pour chaque commande ; contact uniquement pendant les passages prédits ; continuer à commander ; une modification à la fois ; seuils de puissance |

---

## Exercices

1. **Passages muets.** La séparation a lieu 20 minutes avant le début d'un passage prédit à Iqaluit, et le passage suivant à Troll commence 95 minutes après la séparation. Pour chaque passage, indiquez s'il sera muet, pourquoi, et ce que le plan de LEOP doit demander à l'équipe d'y faire.

2. **Maintien de l'émetteur.** Pendant LEOP-002, l'équipe passe quatre minutes à discuter d'une température de batterie sans envoyer de commande, puis demande le rapport thermique. Qu'arrive-t-il à la liaison descendante, et que voit l'opérateur ? Réécrivez la ligne correspondante de la présentation de LEOP pour que cela n'arrive pas.

3. **Erreur de prédiction.** Les éléments du lanceur impliquent une incertitude de vitesse de 0,5 m/s le long de la trace. À l'aide du résultat du chapitre 16, §16.3.4, estimez l'erreur de timing d'une prédiction de passage 12 heures et 36 heures après la séparation. À partir de quel âge demanderiez-vous à la dynamique du vol de refaire la prédiction à partir des premières mesures de distance ou des premières données GPS, et pourquoi ?

4. **Ordre des fiches.** Une équipe propose d'exécuter LEOP-007 avant LEOP-004 « pour que le contrôle d'attitude puisse orienter le générateur vers le Soleil avant le déploiement des panneaux ». Donnez deux arguments contre cette proposition, à l'aide de l'état de puissance et de la règle des dépendances du chapitre 12, §12.4.2.

5. **Fiches d'observation.** Expliquez, en vous référant à la condition de transition du mode Soleil grossier, pourquoi commander le mode nominal du contrôle d'attitude pendant LEOP-005 serait une erreur. Que ferait le satellite, et que montrerait la vérification de la fiche ?

6. **Temps.** Le récepteur GPS obtient un point deux minutes après le début du premier passage de LEOP-006, avant que le réglage depuis le sol n'ait été envoyé. Un opérateur propose de gagner du temps en envoyant d'abord la synchronisation GPS. Calculez l'ampleur du saut de temps et indiquez sa conséquence. Que doit dire le directeur de vol ?

7. **Une réinitialisation.** Douze heures après le début de la LEOP, une fois LEOP-005 achevée, la liaison descendante ne montre plus que le rapport de balise. Énumérez dans l'ordre les fiches et les étapes que l'équipe doit répéter avant de pouvoir reprendre à LEOP-006, ainsi que l'état qu'elle doit lire au lieu de le supposer.

8. **Rythme.** À l'aide des chiffres de contact à deux stations du §14.6, établissez pour les 24 premières heures après la séparation un plan qui affecte chaque fiche de LEOP à un passage. Supposez que LEOP-005 prend une orbite, que le point GPS arrive 15 minutes après LEOP-007 et que chacune des autres fiches a besoin d'un passage. Indiquez les changements de quart, et dites où vous accepteriez un intervalle plus long et où vous ne l'accepteriez pas.

---

## Références

1. The CubeSat Program, *CubeSat Design Specification (1U–12U)*, Rev. 14.1 (CP-CDS-R14.1), California Polytechnic State University, February 2022, exigences 2.4.4 et 2.4.5. [https://www.nasa.gov/wp-content/uploads/2018/01/cubesatdesignspecificationrev14_12022-02-09.pdf](https://www.nasa.gov/wp-content/uploads/2018/01/cubesatdesignspecificationrev14_12022-02-09.pdf)
2. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 31 July 2008, article 5.8.2. [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
3. ESA, « OPS-SAT in orbit, a stepping stone to smarter space operations » (article web), European Space Agency, 20 December 2019. [https://www.esa.int/Enabling_Support/Operations/OPS-SAT_in_orbit_a_stepping_stone_to_smarter_space_operations](https://www.esa.int/Enabling_Support/Operations/OPS-SAT_in_orbit_a_stepping_stone_to_smarter_space_operations)
4. Newland, F., *Concurrent Spacecraft Design*, open textbook (CC BY 4.0), 2027, chapitre 17, §17.4.
