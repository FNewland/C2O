# Chapitre 12 — Phases d'exploitation et aptitude opérationnelle

> **Lectures préalables conseillées.** ECSS-M-ST-10C Rev.1 (Project planning and implementation), §4.4 (phases et revues du projet) ; ECSS-E-ST-70C (Ground systems and operations), articles 5.5–5.9 et 7.5–7.7 ; NASA Systems Engineering Handbook, §3.8 (phase E). Ce chapitre s'appuie sur le tableau général des phases du chapitre 1 (tableau 1.1), sur le profil d'effectifs du chapitre 4 (tableau 4.5), sur les familles de procédures et le format des fiches du chapitre 7, ainsi que sur les revues, l'AMDEC et la conception de la FDIR de *Conception concourante d'engins spatiaux* (chapitres 15, 16 et 18). Il ouvre la partie III, dont les chapitres font voler EOSAT-1 phase par phase.

Le chapitre 1 a décrit les phases d'exploitation en termes généraux. Ce chapitre les précise pour un satellite donné. Pour EOSAT-1, une phase est à la fois une période du calendrier, une valeur conservée dans l'ordinateur de bord, qui modifie ce que le satellite protège et ce qu'il autorise, et un état de l'équipe, qui modifie qui est en console et quelles fiches sont ouvertes. Le chapitre présente le tableau des phases d'EOSAT-1, avec les objectifs, les critères d'entrée et de sortie, les effectifs et la durée de chaque phase ; décrit les revues d'aptitude qui ouvrent et ferment les phases, de la revue d'aptitude opérationnelle avant le lancement à la revue de fin de vie ; et montre comment les 73 fiches imprimées dans les parties III et IV ont été dérivées des phases, des modes et des équipements du satellite, ainsi que de son analyse des défaillances et de sa protection contre les pannes.

## Objectifs d'apprentissage

À la fin de ce chapitre, vous serez capable de :

1. Énoncer les objectifs, les critères d'entrée et de sortie, les effectifs et la durée de planification de chaque phase d'exploitation d'EOSAT-1, et identifier la fiche dont l'état final clôt chaque phase
2. Expliquer pourquoi certaines protections et autorisations de bord dépendent de la phase de mission déclarée, et prévoir l'effet d'une déclaration de phase prématurée
3. Distinguer les revues d'aptitude des cycles de vie de l'ECSS et de la NASA, et énumérer les preuves qu'une revue d'aptitude opérationnelle doit examiner
4. Dériver le jeu de fiches d'une phase à partir de ses objectifs, en appliquant la règle selon laquelle l'état final d'une fiche est la condition préalable de la suivante
5. Suivre un mode de défaillance depuis l'AMDEC, à travers la protection contre les pannes de bord, jusqu'à la fiche de contingence qui permet la reprise, et repérer les lacunes d'un jeu de fiches

---

## 12.1 Les phases comme états

### 12.1.1 Deux visions d'une même phase

Le sol et le satellite ont chacun leur propre notion de la phase.

La phase du sol est une décision. Le projet déclare que la LEOP est terminée, ou que la mise en service est achevée, lors d'une revue ou d'un tour de table, sur la base de preuves. Elle est consignée dans le journal d'exploitation et dans le compte rendu de revue, et son effet porte sur les personnes : quelles consoles sont tenues, quelles fiches sont utilisées, combien de temps dure un quart, quels risques sont acceptés.

La phase du satellite est un nombre. L'ordinateur de bord d'EOSAT-1 contient un compteur de phase de mission à sept valeurs (tableau 12.1). Les cinq premières sont franchies par le satellite lui-même lorsqu'il se sépare du lanceur et démarre. Les deux dernières ne sont fixées que par le sol, au moyen d'une seule télécommande, la déclaration de phase de mission, que la base de commandes d'EOSAT-1 classe comme critique. Rien à bord ne fait avancer de lui-même le compteur au-delà de la LEOP.

**Tableau 12.1** — Le compteur de phase de mission d'EOSAT-1 : valeurs, manière d'atteindre chacune et fiche concernée.

| Valeur | Nom | Atteinte par | Fiche |
|---|---|---|---|
| 0 | Avant séparation | Alimentation appliquée dans le déployeur ; seul le circuit de la minuterie de séparation est actif | — |
| 1 | Minuterie de séparation | Ouverture du contact de séparation ; la minuterie de 30 minutes démarre | — |
| 2 | Mise sous tension initiale | Expiration de la minuterie ; les lignes non commutables (ordinateur de bord et récepteur) sont alimentées | — |
| 3 | Fonctionnement sous chargeur d'amorçage | L'ordinateur de bord exécute le chargeur d'amorçage ; seul le rapport de servitude de la balise est produit | LEOP-001 (entrée) |
| 4 | LEOP | Automatique, au démarrage du logiciel applicatif | LEOP-001 |
| 5 | Mise en service | Déclaration du sol, après le tour de table de tous les postes | LEOP-003 (dernière fiche de LEOP) |
| 6 | Nominale | Déclaration du sol, après le tour de table de clôture de la mise en service | COM-013 (dernière fiche de mise en service) |

*[Source : sim/configs/eosat1/subsystems/fdir.yaml (liste des phases) ; simulation.yaml phases.separation_timer_s = 1800 s ; procédures LEOP-001, LEOP-003, COM-013]*

Les deux visions doivent concorder, et ce sont les fiches qui les font concorder. La fiche LEOP-003 se termine par un tour de table de tous les postes et, si tous donnent le GO, envoie la déclaration de la phase 5 ; la fiche COM-013 fait de même pour la phase 6. La déclaration est la dernière étape de la dernière fiche de la phase, de sorte que le compteur du satellite change au même moment que la décision du sol, et le journal consigne les deux.

### 12.1.2 Pourquoi le satellite doit savoir

Un compteur que le sol règle à la main pourrait passer pour une simple écriture comptable, mais sur EOSAT-1 la phase modifie le comportement du satellite.

**Certaines protections ne sont armées qu'en phase nominale.** La table de protection d'EOSAT-1 contient 17 règles, réparties sur trois niveaux de gravité. Quinze sont des protections matérielles (état de charge de la batterie et tension du bus, températures de la batterie, de l'ordinateur, des roues et de l'amplificateur, nombre de redémarrages, bus interne) et sont armées dès la séparation, car c'est précisément pendant la LEOP qu'un satellite mal géré vide sa batterie. Deux ne sont armées qu'à partir de la phase 6 :

- une erreur d'attitude supérieure à 5° pendant sept minutes, qui fait passer le contrôle d'attitude dans son mode survie au Soleil ;
- moins de deux roues de réaction activées, qui produit le même effet.

Ces deux conditions sont l'état *attendu* d'un satellite non mis en service. Pendant la LEOP, le satellite culbute, puis se maintient face au Soleil avec ses seuls magnétocoupleurs, roues désactivées ; pendant la mise en service, on le fait basculer délibérément. Si ces deux règles étaient armées dès le départ, elles se déclencheraient dans les minutes suivant chaque démarrage, ramèneraient le contrôle d'attitude au pointage Soleil sous les yeux de l'opérateur, et se déclencheraient de nouveau dès qu'elles seraient levées. En règle de conception, un verrou de phase ne se place que sur une règle dont la condition de déclenchement *est* l'état normal d'un satellite non mis en service ; toutes les autres règles protègent dès la première seconde.

**Certaines autorisations ne sont accordées qu'en phase nominale.** Le système de propulsion refuse de s'armer avant la phase 6, quelles que soient les autres conditions. Une poussée pendant la mise en service, avant que le contrôle d'attitude, la santé de la propulsion et les procédures des opérateurs aient été vérifiés, est un risque qu'aucun concept d'exploitation ne devrait prendre par accident.

*[Source : sim/configs/eosat1/subsystems/fdir.yaml (règles et notes min_phase) ; subsystems/prop.yaml (verrouillages d'armement) ; chapitre 9, §9.5.3]*

**Un redémarrage fait reculer le compteur.** Si l'ordinateur de bord se réinitialise, il redémarre sous chargeur d'amorçage et le compteur revient à 3 ; quand le logiciel applicatif redémarre, il indique 4, même s'il indiquait 6 avant la réinitialisation. L'horloge repart elle aussi de son origine. Un satellite qui a redémarré en exploitation courante est donc, du point de vue de ses propres protections et autorisations, revenu en LEOP : les deux règles d'attitude verrouillées par la phase sont désarmées et la propulsion ne s'armera pas. La reprise n'est pas terminée tant que le sol n'a pas réactivé les rapports de servitude, remis l'horloge à l'heure et redéclaré la phase 6 ; la fiche de chargement de logiciel (NOM-006), dont la dernière étape redémarre délibérément l'ordinateur, se termine donc précisément par ces étapes.

*[Source : machine à états des phases du moteur smo_simulator (redémarrage → fonctionnement sous chargeur d'amorçage) ; procédure NOM-006, note de l'étape 7]*

La conséquence pour l'exploitation est que la déclaration d'une phase est une modification de configuration qui a des effets sur la sécurité. Déclarer la phase 6 trop tôt arme des protections que le satellite ne peut pas encore satisfaire, et le contrôle d'attitude risque d'être renvoyé au pointage Soleil par sa propre protection contre les pannes. La déclarer trop tard laisse les protections d'attitude désarmées pendant les premiers jours de prises de vue de routine et maintient la propulsion verrouillée alors qu'une conjonction pourrait l'exiger. Pour ces deux raisons, la déclaration est une étape de fiche placée derrière un tour de table, et la fiche de clôture de la mise en service relit l'état complet du satellite avant de l'envoyer (chapitre 15).

### 12.1.3 La phase de l'équipe

Au sol, un changement de phase déplace des personnes. La LEOP est tenue jour et nuit avec toutes les consoles occupées ; la mise en service se déroule en journées prolongées avec les consoles des équipements en cours de mise en service ; l'exploitation courante se déroule sur une journée de travail, avec des postes regroupés et une astreinte en dehors. Le chapitre 4, §4.5, présente le profil d'effectifs et ses justifications. Ce chapitre y ajoute la règle qui lie les effectifs à la phase : **les effectifs de la phase suivante sont approuvés lors de la revue qui clôt la phase en cours**, en même temps que les fiches, le plan et les points ouverts. Une équipe passe des effectifs de LEOP à ceux de mise en service sur instruction donnée à un point de décision, au lieu de glisser de l'un à l'autre.

---

## 12.2 Le tableau des phases d'EOSAT-1

### 12.2.1 Le tableau

Le tableau 12.2 est le tableau des phases d'EOSAT-1. Il affine le tableau 1.1 pour un satellite donné : chaque critère d'entrée et de sortie est une chose que l'équipe peut voir dans la télémesure ou dans un enregistrement, et chaque phase se termine par une fiche désignée.

**Tableau 12.2** — Phases d'exploitation d'EOSAT-1 : objectifs, critères d'entrée et de sortie, effectifs et durée de planification. Les consoles sont désignées par les indicatifs imprimés sur les fiches : DV (directeur de vol), SYS (FDIR / Systèmes), EPS/TCS (Puissance et thermique), DYN (Dynamique du vol, SCAO), TT&C, CU (Opérations charge utile), PROP (Propulsion). Les durées sont des valeurs de planification, non des valeurs de configuration.

| Phase | Objectifs | Critères d'entrée | Critères de sortie et fiche de clôture | Effectifs | Durée de planification |
|---|---|---|---|---|---|
| **Préparation** | Produits d'exploitation élaborés et validés ; équipe formée et certifiée ; segment sol réceptionné | Base de données de mission, procédures et simulateur livrés (chapitre 1, §1.5) | Toutes les fiches validées ; campagne de simulations achevée ; revue d'aptitude opérationnelle franchie ; revues d'aptitude au vol et au lancement franchies | Équipe de base, montant à l'effectif complet pour la campagne de simulations | 6 à 18 mois avant le lancement |
| **LEOP** | Premier contact ; logiciel applicatif en fonctionnement ; panneaux solaires déployés ; vitesses angulaires amorties et maintien face au Soleil ; horloge réglée ; orbite confirmée | Séparation confirmée par le lanceur ; passages prédits à partir des éléments du lancement chargés | Liaison bidirectionnelle au palier de routine ; image applicative en fonctionnement ; maintien face au Soleil avec bilan de puissance positif ; horloge référencée ; orbite GPS cohérente avec la prédiction ; GO de tous les postes — **LEOP-003** déclare la phase 5 | Jour et nuit, les sept consoles, spécialiste de dynamique du vol en salle, soutien du constructeur | 1 à 3 jours |
| **Mise en service** | Chaque équipement vérifié et sa référence établie ; contrôle d'attitude amené au pointage fin ; liaison et protection contre les pannes vérifiées ; charge utile refroidie, première lumière, étalonnage | Phase 5 déclarée ; satellite en maintien face au Soleil, roues désactivées et charge utile éteinte | État de sortie de chaque fiche vérifié ; relecture consolidée ; rapport de mise en service ; GO de tous les postes — **COM-013** déclare la phase 6 | Journées prolongées ; DV, SYS et EPS/TCS plus la console de l'équipement en essai | 2 à 4 semaines |
| **Exploitation courante** | Livrer les images au rythme prévu avec un satellite en bonne santé ; maintenir l'orbite ; suivre les tendances | Phase 6 déclarée ; revue de mise en service franchie | Décision de fin de mission lors de la revue de fin de vie | Journée de travail ; postes regroupés ; passages automatisés ou sans surveillance hors des heures ouvrées ; ingénieur d'astreinte | Durée de vie de la mission |
| **Campagnes de manœuvres** (en routine) | Compensation de traînée ou évitement de collision en protégeant le bilan de vitesse restant | Besoin identifié par la dynamique du vol ; propulsion en bon état ; poussée autorisée (NOM-004) | Orbite après poussée déterminée et passages reprédits (NOM-013) | DV, DYN, PROP, EPS/TCS, TT&C | Quelques heures à quelques jours |
| **Contingence et urgence** (en superposition) | Mettre en sécurité, diagnostiquer, rétablir | Une anomalie dans n'importe quelle phase | Satellite revenu dans l'état qu'il avait quitté, ou dans un état dégradé accepté ; fiche d'anomalie ouverte (chapitre 17) | Rappel du personnel ; DV plus les consoles concernées | Quelques minutes à quelques semaines |
| **Fin de vie et retrait de service** | Abaisser l'orbite, passiver, cesser les émissions | Revue de fin de vie franchie | Orbite de retrait confirmée ; propulsion en sécurité et inhibée ; charge de la batterie désactivée ; émetteurs éteints (NOM-014 ; chapitre 19) | DV, PROP, DYN, EPS/TCS, TT&C, SYS | Quelques semaines |

*[Source : états d'entrée et de sortie des procédures (LEOP-001…COM-013, NOM-004, NOM-013, NOM-014) ; chapitre 4, tableau 4.5 ; durées tirées de sim/configs/eosat1/manual/09_leop.md §2 (LEOP) et du §12.2.3 de ce chapitre]*

### 12.2.2 Lire le tableau

Les propriétés suivantes du tableau 12.2 sont délibérées.

**Chaque critère d'entrée est le critère de sortie précédent.** La phase de mise en service commence exactement dans l'état où la LEOP laisse le satellite : maintien face au Soleil, roues désactivées, charge utile éteinte, horloge réglée, phase 5. La même règle s'applique un niveau plus bas, aux fiches (§12.4). Un écart entre la sortie d'une phase et l'entrée de la suivante est une lacune dans les procédures, et il sera découvert au premier passage de la nouvelle phase.

**Chaque critère de sortie est observable.** « L'attitude est stable » ne peut pas se vérifier ; « le contrôle d'attitude est passé automatiquement de l'amortissement des vitesses angulaires au maintien face au Soleil, les vitesses angulaires sont inférieures à 0,5 °/s et la production dépasse 40 W » le peut. Le test d'un critère est de savoir si deux opérateurs lisant la même télémesure donneraient la même réponse.

**Chaque phase se clôt par une étape de fiche.** La décision de quitter la LEOP est prise lors d'un tour de table sur la boucle, consignée dans le journal et exécutée par l'étape qui envoie la déclaration de phase. Une réunion de revue peut suivre pour approuver le plan et les effectifs de la phase suivante, mais l'état du satellite change à une étape de fiche, avec tous les postes sur la boucle.

### 12.2.3 Ce qui détermine les durées

Les durées du tableau 12.2 sont des valeurs de planification. Elles dépendent de quatre facteurs, et une équipe qui planifie sa propre LEOP ou sa propre mise en service doit estimer chacun d'eux.

**Les contacts.** La LEOP et la mise en service d'EOSAT-1 sont menées sur deux stations, Iqaluit et Troll. Sur 48 heures à partir de la date de mission, elles offrent 40 passages, soit 20 par jour, avec un intervalle médian de 84 minutes entre deux contacts et un intervalle maximal de 147 minutes. Un quart de huit heures voit environ 7 contacts. L'exploitation courante sur le réseau de cinq stations en voit environ 17 par quart.

**L'autonomie et la physique.** Certaines étapes durent le temps que met le satellite. La minuterie de séparation maintient le satellite silencieux pendant 30 minutes. Les notes de conception du contrôle d'attitude prévoient environ trois quarts d'orbite pour amortir avec les magnétocoupleurs une culbute de séparation de 14 °/s. Un démarrage à froid du GPS peut prendre jusqu'à 15 minutes. Le refroidisseur du plan focal a besoin d'une dizaine de minutes pour atteindre sa consigne. Le sol ne peut accélérer aucune de ces étapes.

**Les fenêtres d'observation.** Plusieurs vérifications de mise en service exigent une orbite complète de données : la vérification thermique a besoin d'un cycle complet jour-éclipse, la mise en service de la puissance a besoin de deux orbites de télémesure continue après la LEOP, et la vérification de la liaison a besoin de passages sur plus d'une station. L'étalonnage de la charge utile exige le survol d'un site d'étalonnage.

**Les décisions.** Chaque frontière de phase et de nombreuses étapes de fiche attendent un tour de table, et les résultats de la mise en service attendent une analyse entre deux passages. Dans une petite équipe, l'analyse est souvent la partie la plus lente.

*[Source : scripts/D4_calc.py §B (statistiques de contact) ; simulation.yaml phases.separation_timer_s ; subsystems/aocs.yaml, notes sur les magnétocoupleurs ; procédures LEOP-006, COM-001, COM-002, COM-006, COM-010, COM-011]*

À titre de comparaison, l'ESA indique que la LEOP dans son centre d'opérations dure en général de trois à quatorze jours pour une mission d'agence, avec une présence jour et nuit. La mission de la Constellation RADARSAT du Canada a été lancée le 12 juin 2019 et déclarée opérationnelle en novembre 2019, environ cinq mois plus tard, pour trois gros satellites. Un CubeSat a beaucoup moins d'équipements à mettre en service, mais il ne saute aucune des étapes.

*[Source : ESA, « Liftoff ! » ; Doyon et al., SpaceOps 2023, communication 420]*

---

## 12.3 Revues d'aptitude

### 12.3.1 La chaîne des revues

Une revue est une décision, prise sur preuves par des personnes qui n'ont pas produit ces preuves, que le projet peut continuer. Les revues de conception du chapitre 16 de *Conception concourante d'engins spatiaux* décident si une conception peut être réalisée. Les revues de ce chapitre décident si une équipe peut voler.

L'ECSS décrit cette chaîne deux fois, une fois du point de vue du projet et une fois du point de vue du segment sol et de l'exploitation. L'ECSS-M-ST-10C place la revue d'aptitude opérationnelle (ORR) à la fin de la phase D, puis la revue d'aptitude au vol (FRR) avant le lancement et la revue d'aptitude au lancement (LRR) juste avant celui-ci, la revue des résultats de mise en service (CRR) à la fin de la mise en service, la revue de fin de vie (ELR) à l'achèvement de la mission et la revue de clôture de la mission à la fin du retrait de service. L'ECSS-E-ST-70C ajoute les revues qui préparent le sol : une revue de qualification du segment sol à la fin de l'intégration et de la vérification du segment sol, et une revue des opérations critiques qui confirme que les données d'exploitation de la mission sont validées et que la documentation est prête pour la formation et la validation opérationnelle. Elle clôt la phase de mise en service par une revue de qualification en vol et tient, pendant l'utilisation, des revues des opérations en orbite à intervalles réguliers, par exemple chaque année. Le cycle de vie de la NASA utilise d'autres noms pour des jalons semblables : une revue d'évaluation après lancement à l'issue des premières vérifications, et une revue d'aptitude aux événements critiques avant des événements tels qu'un déploiement ou une mise en orbite.

*[Source : ECSS-M-ST-10C Rev.1 §4.4 ; ECSS-E-ST-70C articles 7.5.3, 7.6.3, 7.7.3 ; NASA SEH §3.8]*

Le tableau 12.3 présente la chaîne dans l'ordre où une mission la rencontre, avec la question à laquelle répond chaque revue et la fiche ou l'enregistrement d'EOSAT-1 qui en porte le résultat.

**Tableau 12.3** — Revues d'aptitude du cycle de vie de l'exploitation, dans les termes de ce livre, avec leurs équivalents pour EOSAT-1.

| Revue | Quand | Question à laquelle elle répond | Preuves nécessaires | Équivalent EOSAT-1 |
|---|---|---|---|---|
| Qualification du segment sol | Fin de l'intégration et de la vérification du segment sol | Le segment sol satisfait-il ses exigences, de sorte que la validation opérationnelle puisse commencer ? | Résultats de vérification ; non-conformités | Réception du simulateur et du MCS par rapport à la base de données du satellite |
| Revue des opérations critiques | Avant la formation et la validation opérationnelle | Les données d'exploitation (base de données, procédures, synoptiques) sont-elles assez validées et documentées pour servir à la formation ? | Enregistrements de validation des procédures ; contrôles de la base de données | Les contrôles automatiques des fiches et les déroulements de bout en bout des fiches (chapitre 7, §7.5.3) |
| **Aptitude opérationnelle (ORR)** | Fin de la phase D | Les procédures sont-elles validées, l'équipe est-elle prête et le segment sol est-il libéré pour l'exploitation ? | Résultats de la campagne de simulations ; dossiers de formation ; points ouverts avec responsables (§12.3.2) | Liste de contrôle de l'ORR, tableau 12.4 |
| Aptitude au vol (FRR) | Avant le lancement | Les segments spatial et sol, avec le soutien de poursuite et de communications, sont-ils prêts pour le lancement ? | Résultats de l'ORR ; état du satellite ; réservations réseau | Plan de LEOP gelé, passages prédits à partir des éléments du lancement |
| Aptitude au lancement (LRR) | Juste avant le lancement | Le lancement peut-il avoir lieu ? | État final de chaque élément | Dernier tour de table GO de l'équipe d'exploitation |
| Fin de LEOP | Dernier passage de la LEOP | Le satellite est-il stable, avec un bilan de puissance positif, en contact et sur une orbite connue ? | États de sortie des fiches de LEOP ; première solution d'orbite | Tour de table de LEOP-003 et déclaration de la phase 5 ; rapport de LEOP |
| Résultats de mise en service (CRR) / qualification en vol | Fin de la mise en service | Chaque équipement est-il mis en service et la charge utile performante, de sorte que l'exploitation courante puisse commencer ? | Rapport de mise en service ; références ; anomalies résiduelles | Tour de table de COM-013 et déclaration de la phase 6 ; rapport de mise en service |
| Revues des opérations en orbite | Périodiquement en exploitation courante | Les segments spatial et sol sont-ils toujours performants ? | Tendances, statistiques d'anomalies, retour de données | Revues trimestrielles ou annuelles (chapitre 11) |
| Fin de vie (ELR) | Achèvement de la mission | La mission utile est-elle terminée, et les procédures de retrait de service sont-elles prêtes ? | Ergol restant et santé de la batterie ; plan de retrait de service | GO pour NOM-014 (chapitre 19) |
| Clôture de la mission | Fin du retrait de service | Toutes les activités de retrait de service ont-elles été menées à bien ? | Rapport de retrait de service ; confirmation de perte du signal | Rapport de retrait de service déposé |

### 12.3.2 La revue d'aptitude opérationnelle

L'ORR est la revue la plus importante de l'exploitation, car c'est le dernier moment où une lacune peut être comblée sans que le satellite l'attende. L'ECSS-E-ST-70C la place à la fin de la validation opérationnelle et lui demande de confirmer que les simulations et les répétitions sont achevées, que les procédures sont validées, que les équipes sont prêtes et que le segment sol peut être utilisé pour l'exploitation en orbite ; elle vaut normalement aussi réception définitive du segment sol. L'ECSS-M-ST-10C ajoute que la revue vérifie que les procédures d'exploitation correspondent au système de vol. Le chapitre 13 décrit comment les preuves sont produites : campagnes de validation, de formation et de simulations.

*[Source : ECSS-E-ST-70C articles 5.6.2 et 7.5.3 g–h ; ECSS-M-ST-10C Rev.1 §4.4]*

Le tableau 12.4 transforme ces exigences en liste de contrôle pour une petite mission. Chaque ligne doit recevoir pour réponse un enregistrement plutôt qu'une opinion.

**Tableau 12.4** — Liste de contrôle de l'ORR pour une petite mission, avec l'enregistrement qui répond à chaque ligne.

| N° | Question | Enregistrement qui y répond |
|---|---|---|
| 1 | Chaque fiche est-elle validée par rapport à la base de données et au simulateur actuels du satellite, et son état de validation est-il rattaché à une configuration ? | Enregistrement de validation par fiche (chapitre 7, §7.5.4) |
| 2 | Chaque fiche de LEOP et de mise en service a-t-elle été exécutée de bout en bout, dans l'ordre, sur le simulateur avec le segment sol réel ? | Journaux de simulation |
| 3 | Chaque fiche de contingence et d'urgence a-t-elle été exercée au moins une fois, et chaque opération critique au moins une fois dans une simulation de LEOP ? | Matrice de la campagne de simulations (chapitre 13, §13.4) |
| 4 | Chaque poste de console est-il couvert par au moins deux personnes certifiées pour le tableau de service de la LEOP, et les dossiers de formation sont-ils complets ? | Dossiers de formation ; tableau de service de la LEOP |
| 5 | Un flux de données de bout en bout a-t-il été démontré depuis le satellite (ou son modèle représentatif du vol) jusqu'à l'archive, en passant par les stations ? | Rapport d'essai de bout en bout |
| 6 | Les réservations de stations pour la LEOP sont-elles confirmées, avec des stations de secours, et les premiers passages sont-ils prédits à partir des éléments du lancement ? | Programme du réseau ; prédictions de passages |
| 7 | La configuration de la protection contre les pannes de bord et les limites du système de contrôle de mission sont-elles celles qui voleront ? | Configuration de référence |
| 8 | Chaque point ouvert issu des simulations, des essais et des revues antérieures est-il soit clos, soit accepté avec un responsable et une date ? | Liste des points ouverts |
| 9 | La matrice des autorités, les boucles vocales et la chaîne d'escalade de la LEOP sont-elles documentées et répétées ? | Matrice GO/NO-GO (chapitre 4, §4.4) ; journaux de simulation |
| 10 | Existe-t-il un plan écrit pour le premier passage, qui indique notamment ce que signifie un passage muet et quand il est attendu ? | Plan de LEOP (chapitre 14) |

La ligne 10 est celle que les petites équipes oublient le plus souvent, et le chapitre 14 explique pourquoi elle compte pour EOSAT-1 : l'émetteur en bande S est éteint à la séparation, de sorte que le premier passage programmé reste muet jusqu'à ce que la première télécommande soit acceptée. Une équipe qui ne l'a pas écrit passera son premier passage à diagnostiquer un défaut qui n'existe pas.

### 12.3.3 Aptitude au vol et au lancement du point de vue de l'exploitation

À la FRR, les produits d'exploitation sont gelés. Les modifications ultérieures passent par le processus de modification urgente du chapitre 7, §7.6.4. L'équipe d'exploitation apporte trois éléments à la FRR : les résultats de l'ORR avec leurs points ouverts clos ; le plan de LEOP, avec les prédictions de passages tirées des éléments du lanceur et l'heure prévue du premier contact ; et les réservations réseau avec leurs solutions de secours.

La LRR est brève. Son contenu pour l'exploitation est un tour de table sur l'état de préparation de l'équipe d'exploitation, mené par le directeur de vol sous la même forme que tout autre tour de table GO/NO-GO (chapitre 5, §5.5).

### 12.3.4 Revues en orbite

Après le lancement, les revues quittent les salles de réunion pour la boucle vocale. La fin de la LEOP et la fin de la mise en service sont chacune décidées lors d'un tour de table qui constitue l'avant-dernière étape d'une fiche, et exécutées par sa dernière étape. Un bref rapport écrit suit chacune : l'ECSS-E-ST-70C demande un rapport d'évaluation technique après la LEOP et les autres opérations critiques, et un rapport de mise en service à la fin de la mise en service en orbite. Le rapport consigne ce qui a été fait, ce qui a été constaté, ce qui a été modifié et ce qui reste ouvert.

*[Source : ECSS-E-ST-70C articles 5.8.2.4 b et c]*

La revue de mise en service, quel que soit le nom que lui donne un projet, est le dernier jalon formel avant l'exploitation courante, et c'est lors de cette revue que les références de mise en service (chapitre 15) deviennent la référence de toutes les tendances ultérieures (chapitre 11). Les revues périodiques en orbite examinent ensuite la mission dans son ensemble : performances par rapport au plan, anomalies ouvertes, tendances, et adéquation du concept d'exploitation au satellite. La revue de fin de vie décide que la mission utile est terminée et que le retrait de service peut commencer ; elle est traitée au chapitre 19.

### 12.3.5 Les revues pour une petite équipe

Une équipe universitaire de CubeSat ne peut pas réunir des commissions indépendantes pour dix revues, mais elle ne doit pas non plus les sauter. Les adaptations suivantes en préservent la substance :

- **Regrouper, ne pas omettre.** La qualification du segment sol, la revue des opérations critiques et l'ORR peuvent faire l'objet d'une seule réunion avec trois points à l'ordre du jour. La FRR et la LRR peuvent se réduire à un seul tour de table.
- **Faire venir une personne extérieure.** Un relecteur d'une autre équipe, un enseignant ou un mentor industriel qui n'a pas écrit les procédures trouvera ce que les auteurs ne voient pas.
- **Répondre par des enregistrements.** La liste de contrôle du tableau 12.4 est la même pour une équipe de trois personnes que pour une agence. Seule la taille de chaque enregistrement change ; chaque enregistrement doit toujours exister.

Les enseignements de la phase précédente sont passés en revue à chacun de ces jalons (chapitre 11, §11.7.3), de sorte qu'un constat de la LEOP figure dans le plan de mise en service avant que celle-ci ne commence.

---

## 12.4 Dériver le jeu de fiches

### 12.4.1 Trois sources

Un jeu de fiches se dérive de trois sources, dont chacune produit une famille différente, plutôt que de s'écrire en énumérant tout ce que le satellite sait faire.

- **Les phases** produisent les fiches de LEOP et de mise en service : chaque objectif de phase est décomposé en changements d'état qui le réalisent, et chaque changement d'état devient une fiche.
- **Les modes, les équipements et les activités de routine de la conception** produisent les fiches nominales : chaque activité que le concept d'exploitation répète devient une fiche, et chaque équipement et chaque transition de mode commandée sont exercés au moins une fois pendant la mise en service.
- **L'analyse des défaillances et la protection contre les pannes de bord** produisent les fiches de contingence et d'urgence : chaque défaillance crédible qui appelle une réponse du sol devient une fiche, de même que chaque action de protection de bord, car le satellite se met lui-même en sécurité mais a besoin du sol pour la reprise.

Le tableau 12.5 montre le résultat pour EOSAT-1.

**Tableau 12.5** — Le jeu de fiches d'EOSAT-1 par famille, la source dont chaque famille est dérivée et le chapitre qui l'imprime.

| Famille | Fiches | Dérivée de | Imprimée au |
|---|---|---|---|
| LEOP | 7 | Les objectifs de la LEOP, sous forme de changements d'état de la séparation à une phase de mise en service déclarée | Chapitre 14 |
| COM | 13 | Une fiche par équipement ou fonction à mettre en service, dans l'ordre des dépendances, jusqu'à la déclaration de la phase 6 | Chapitre 15 |
| NOM | 14 | Les activités de routine du concept d'exploitation, plus les manœuvres et les poussées de retrait de service | Chapitre 16 (NOM-014 au chapitre 19) |
| CTG | 30 (27 actives) | L'AMDEC et les actions de protection contre les pannes de bord ; les défaillances propres au segment sol | Chapitre 18 |
| EMG | 6 | Les défaillances pour lesquelles attendre constitue en soi un risque | Chapitre 19 |
| EOL | 3 | Écrites pour ce livre et ajoutées au jeu du simulateur : passivation, fin des émissions et clôture après les poussées de retrait de service | Chapitre 19 |

*[Source : sim/configs/eosat1/procedures/procedure_index.yaml ; fiches CTG-018, CTG-022, CTG-026 (retirées) et EOL-001…EOL-003]*

### 12.4.2 Des phases aux fiches

La méthode pour une phase comporte quatre étapes.

1. **Écrire les états d'entrée et de sortie de la phase** en termes observables (tableau 12.2).
2. **Énumérer les changements d'état** qui font passer le satellite de l'un à l'autre : chaque ligne alimentée, chaque mode atteint, chaque référence fixée, chaque mesure qui doit être faite avant qu'autre chose puisse l'être.
3. **Les ordonner selon leurs dépendances.** Un changement qui a besoin du résultat d'un autre vient après lui. Quand deux changements sont indépendants, placer en premier celui qui supprime le plus grand risque.
4. **Découper la liste en fiches**, de sorte que chaque fiche ait un seul objectif, tienne dans les contacts disponibles et laisse le satellite dans un état où l'on peut s'arrêter sans danger. L'état final de chaque fiche est écrit comme l'état d'entrée de la suivante.

Appliquée à la LEOP d'EOSAT-1, la méthode donne les sept fiches et l'ordre dans lequel elles sont exécutées (figure 12.1). L'ordre de vol diffère de l'ordre numérique. Les fiches ont été numérotées lors de leur première rédaction ; l'ordre de vol a été fixé ensuite, par la règle des dépendances : chaque fiche n'alimente que ce dont le reste de la phase a besoin, les panneaux solaires sont déployés avant que quoi que ce soit d'autre ne consomme de la puissance, et l'horloge est réglée dans une seule fiche. Les numéros ont été conservés, car les supports de cours, les vidéos et les fichiers du simulateur les citent, et chaque fiche indique désormais son état d'entrée et nomme la fiche qui lui succède.

<!-- FIG: Card chain diagram for LEOP and commissioning. Two rows of boxes connected by arrows labelled with the hand-over state. Row 1 (LEOP): LEOP-001 First acquisition and boot -> LEOP-002 Initial health check -> LEOP-004 Solar array deployment -> LEOP-007 Sequential power-on -> LEOP-005 Sun acquisition -> LEOP-006 Time synchronisation -> LEOP-003 Orbit determination [diamond: poll, phase 5]. Row 2 (commissioning): COM-001 EPS -> COM-002 TCS -> COM-004 Wheels -> COM-003 Sensor calibration -> COM-005 Mode transitions -> COM-006 Link -> COM-007 OBDH -> COM-008 FDIR -> COM-009 Payload on -> COM-010 Cooler -> COM-012 First light -> COM-011 Calibration -> COM-013 Closure [diamond: poll, phase 6] -> NOM-001. Arrow labels give the key state carried forward (e.g. "application image, LOW rung", "wings deployed", "DETUMBLE", "Sun hold", "clock set", "phase 5"). Cards whose number is out of sequence are drawn with a heavier border. Source: next_card fields of cards/*.yaml; procedure_index.yaml. House style. -->

![Figure 12.1](figures/out/fig_b2_12_1_card_chains.png)

**Figure 12.1** — Les chaînes de fiches de LEOP et de mise en service d'EOSAT-1, dans l'ordre de vol. Chaque flèche porte l'état qu'une fiche transmet à la suivante ; les losanges sont les tours de table lors desquels le sol déclare la phase de mission suivante.

La chaîne de LEOP montre la règle des dépendances à l'œuvre. Le bilan de santé observe avant que quoi que ce soit ne soit allumé. Les panneaux solaires sont déployés ensuite, avant que quoi que ce soit d'autre ne consomme de la puissance. Ce n'est qu'alors que sont alimentées les charges dont le reste de la LEOP a besoin (les réchauffeurs si leurs zones ont besoin de chaleur, l'électronique du contrôle d'attitude, le magnétomètre, les magnétocoupleurs et le récepteur GPS) et que l'amortissement des vitesses angulaires est commandé. La fiche d'acquisition du Soleil ne commande rien : elle observe la transition automatique. L'horloge n'est réglée depuis le sol qu'une fois le logiciel applicatif en fonctionnement, puis asservie au GPS dès que le récepteur a un point. L'orbite est confirmée en dernier, à partir de la solution GPS, et la phase est déclarée. Le chapitre 14 explique chaque maillon.

### 12.4.3 Chaque équipement, chaque mode, chaque activité

La mise en service a sa propre règle de complétude : **chaque équipement est allumé, et chaque transition de mode commandée est commandée, au moins une fois avant que la charge utile ne vole avec**. Les fiches de mise en service d'EOSAT-1 mettent en service la puissance, le contrôle thermique, les roues de réaction, les senseurs d'attitude, les transitions de mode, la liaison (les deux transpondeurs et chaque palier de l'échelle de débits), l'ordinateur de bord, la protection contre les pannes, la charge utile, le refroidisseur, la première lumière et l'étalonnage. La fiche des transitions de mode (COM-005) est la vérification explicite de la table des modes : elle commande chaque transition qu'utilise le concept d'exploitation et observe chaque transition automatique.

L'exploitation courante a une autre règle : **chaque activité que le concept d'exploitation répète a sa fiche**, pour que la millième exécution soit identique à la première. Pour EOSAT-1, cela signifie le début de passage, la prise de vue, la liaison descendante, le changement de débit, la configuration de la télémesure de servitude, les bilans de santé, les transitions d'éclipse, la synchronisation de l'horloge, la gestion du moment cinétique, le chargement de logiciel, la passation de consignes, les deux moitiés d'une manœuvre et le retrait de service (chapitre 16).

### 12.4.4 De l'AMDEC et de la protection contre les pannes aux fiches de contingence

L'analyse des défaillances de la conception (chapitre 15 de *Conception concourante d'engins spatiaux*) énumère les modes de défaillance avec leurs effets et leur criticité. La conception de la protection contre les pannes (chapitre 18, §18.3, de *Conception concourante d'engins spatiaux*) décide lesquels le satellite traite à bord, et comment. L'exploitation reprend les deux et pose, pour chaque mode de défaillance, les questions suivantes :

1. **Le satellite le détecte-t-il à bord ?** Si oui, que fait-il, et dans quel état se laisse-t-il ? Cet état est le déclencheur d'une fiche de reprise.
2. **Sinon, comment le sol le détecte-t-il ?** Une limite dans le système de contrôle de mission, une tendance, un rapport manquant, une commande refusée. Ce symptôme est le déclencheur d'une fiche de contingence.
3. **Le sol peut-il attendre pour diagnostiquer ?** Si oui, la fiche est une fiche de contingence. Si attendre constitue en soi un risque, la fiche est une fiche d'urgence et le directeur de vol peut agir sans le tour de table habituel (chapitre 7, §7.1.2).

Le tableau 12.6 fait passer quelques modes de défaillance d'EOSAT-1 par cette logique. La correspondance complète entre règles de bord et fiches figure à l'annexe B.

**Tableau 12.6** — Du mode de défaillance à la fiche : exemples pour EOSAT-1.

| Mode de défaillance | Détecté par | Réponse de bord | État laissé | Fiche |
|---|---|---|---|---|
| Batterie qui se décharge plus vite que prévu | La tension du bus tombe à 28,4 V | Début du délestage, charge utile en premier | Charge utile éteinte ; charges délestées dans un ordre fixe | CTG-001, CTG-023 |
| Décharge profonde | La tension du bus tombe à 27,7 V | Mode survie de l'EPS | EPS en survie ; charges non essentielles éteintes | CTG-005 |
| Roue en surchauffe ou en panne | Température de roue supérieure à 65 °C ; moins de deux roues activées (phase 6) | Roue désactivée ; contrôle d'attitude en survie au Soleil | Maintien face au Soleil sur les actionneurs restants | CTG-007, CTG-002 |
| Aucune télécommande acceptée pendant 24 heures | Temporisateur de perte de commande de bord | Basculement sur l'autre transpondeur | Transpondeur redondant sélectionné | CTG-003, EMG-004 |
| Réinitialisation de l'ordinateur de bord | Redémarrage | Chargeur d'amorçage ; rapport de balise seul | État analogue à la phase 3, logiciel applicatif arrêté | CTG-021, EMG-003 |
| Passage muet | Sol : pas d'accrochage à l'acquisition prédite | Aucune (le satellite peut être en bonne santé) | Inconnu | CTG-019 (le sol d'abord, puis le satellite) |

*[Source : sim/configs/eosat1/subsystems/fdir.yaml ; simulation.yaml eps.bus_protection ; subsystems/ttc.yaml cmd_loss_switch_timeout_s ; procedure_index.yaml]*

Deux caractéristiques du tableau se retrouvent dans tout le jeu de contingence. D'abord, la réponse du satellite et la reprise par le sol sont des fiches différentes, sur des échelles de temps différentes : le satellite agit en quelques secondes et le sol rétablit au passage suivant, après diagnostic. Ensuite, la dernière ligne n'a aucune réponse de bord. Certaines des anomalies les plus fréquentes se situent au sol, comme une station qui n'a pas poursuivi ou une prédiction périmée, et le jeu de fiches doit couvrir les modes de défaillance du segment sol aussi bien que ceux du satellite.

### 12.4.5 Vérifier le jeu

Un jeu de fiches dérivé est vérifié de quatre manières avant l'ORR.

- **Vérification de la chaîne.** Chaque fiche nomme celle qui lui succède, et l'état d'entrée de chaque fiche correspond à l'état final de sa devancière. Une fiche de contingence nomme la fiche qui ramène le satellite à l'exploitation courante.
- **Vérification de la couverture.** Chaque action de protection de bord a une fiche de reprise ; chaque transition de mode commandée apparaît dans la mise en service ; chaque activité de routine du concept d'exploitation a une fiche nominale.
- **Vérification des phases.** Chaque fiche indique les phases dans lesquelles elle peut être utilisée. Une fiche qui a besoin de la propulsion armée ne peut pas être utilisée avant la phase 6 ; une fiche qui suppose les roues activées ne peut pas être utilisée en LEOP.
- **Vérification de la validation.** Chaque fiche a été exécutée sur le simulateur et le segment sol réel, et son enregistrement de validation est rattaché à la configuration en vigueur (chapitre 7, §7.5).

La vérification des successeurs est celle qui échoue le plus souvent. Une procédure rédigée comme une entrée de manuel, qui décrit comment faire une chose, dit rarement ce qui vient ensuite, et un jeu construit à partir de telles entrées présente des chaînes lacunaires qui n'apparaissent que lorsqu'on parcourt la phase de bout en bout. La fin de vie est une lacune typique : une procédure de retrait de service existe, mais pas la passivation ni les vérifications qui la suivent. Le jeu d'EOSAT-1 la comble avec les fiches de fin de vie du chapitre 19, qui suivent les poussées de retrait de service (NOM-014).

---

## Synthèse

| Thème | À retenir |
|---|---|
| Deux visions d'une phase | Le sol déclare les phases lors de tours de table et de revues ; EOSAT-1 tient un compteur de phase qui n'avance de lui-même que jusqu'à la LEOP ; les phases 5 et 6 sont déclarées par une seule télécommande critique à la fin de LEOP-003 et de COM-013 |
| Comportement lié à la phase | Les protections matérielles sont armées dès la séparation ; deux règles d'attitude et l'autorisation d'armement de la propulsion attendent la phase 6, car leurs déclencheurs sont l'état normal d'un satellite non mis en service |
| Tableau des phases | Les critères d'entrée égalent les critères de sortie précédents ; les critères de sortie sont observables ; chaque phase se clôt par une étape de fiche derrière un tour de table |
| Durées | Fixées par les contacts (20 par jour sur deux stations, environ 51 sur cinq), la physique de bord, les fenêtres d'observation et les décisions ; valeurs de planification seulement |
| Revues | ORR, FRR, LRR avant le lancement ; fin de LEOP, résultats de mise en service, revues périodiques en orbite, fin de vie et clôture ensuite ; l'ORR est la dernière occasion peu coûteuse de combler une lacune |
| Dérivation des fiches | Les phases donnent les fiches LEOP et COM ; les modes, équipements et activités de routine donnent les fiches COM et NOM ; l'AMDEC et la protection contre les pannes donnent les fiches CTG et EMG |
| Vérification | Vérifications de la chaîne, de la couverture, des phases et de la validation avant l'ORR |

---

## Exercices

1. **Verrous de phase.** EOSAT-1 n'arme sa règle « erreur d'attitude supérieure à 5° pendant sept minutes » qu'en phase 6. (a) Décrivez ce qui se passerait pendant LEOP-005 si la règle était armée dès la séparation. (b) Proposez une autre règle de la liste du §12.1.2 qui pourrait raisonnablement être verrouillée par la phase, ou soutenez qu'aucune ne devrait l'être.

2. **Déclaration prématurée.** Pendant la mise en service, une équipe déclare la phase 6 immédiatement après COM-005, avec l'intention de terminer les fiches restantes « en exploitation courante ». Énumérez trois conséquences de cette décision, à bord et au sol, et indiquez quelle ligne du tableau 12.4 ou quelle vérification du §12.4.5 aurait dû l'empêcher.

3. **Critères de sortie.** Réécrivez chacune des formulations suivantes sous la forme d'un critère de sortie observable, avec un paramètre et un seuil : (a) « le satellite a un bilan de puissance positif » ; (b) « l'horloge est réglée » ; (c) « la charge utile fonctionne » ; (d) « la liaison est vérifiée ».

4. **Arithmétique des contacts.** À l'aide des chiffres à deux stations du §12.2.3, estimez le nombre de contacts disponibles pendant les 24 premières heures de la LEOP et la plus longue durée pendant laquelle le satellite sera hors contact. Si chacune des fiches LEOP-001 à LEOP-007 a besoin d'un contact et que LEOP-005 en nécessite deux de plus pour observer l'amortissement, quand la déclaration de la phase 5 peut-elle être envoyée au plus tôt ? Indiquez vos hypothèses.

5. **Preuves pour l'ORR.** Vous êtes le relecteur extérieur à l'ORR d'une équipe CubeSat. L'équipe déclare : « Toutes nos procédures ont été relues par toute l'équipe. » À l'aide du tableau 12.4 et du chapitre 7, §7.5, rédigez trois questions qui permettent de vérifier si cette affirmation équivaut à une validation.

6. **Chaîne de fiches.** Un satellite partenaire n'a pas de récepteur GPS et détermine son orbite à partir des éléments à deux lignes publiés après le lancement. Réécrivez les deux derniers maillons de la chaîne de LEOP de la figure 12.1 pour ce satellite, en donnant pour chaque fiche son objectif, son état d'entrée et son état final.

7. **De l'AMDEC à la fiche.** Un mode de défaillance de l'AMDEC est libellé ainsi : « Réchauffeur de batterie bloqué allumé ; la température de la batterie augmente sur plusieurs orbites ; effet : dégradation accélérée. » À l'aide des trois questions du §12.4.4 et des règles de température de batterie de la table de protection d'EOSAT-1 (réchauffeur en automatique en dessous de 1 °C, réchauffeur éteint au-dessus de 42 °C, charge utile éteinte au-dessus de 50 °C), décidez s'il faut une fiche de contingence ou une fiche d'urgence, rédigez son déclencheur et nommez l'état dans lequel se trouve le satellite quand la fiche commence.

8. **Exercice de dérivation.** EOSat-3U (*Conception concourante d'engins spatiaux*) n'a ni propulsion, ni récepteur GPS, ni détecteur refroidi, ni transpondeur ou ordinateur redondant. En partant du tableau 12.5 et des listes de fiches de l'annexe A, dérivez le jeu de fiches d'EOSat-3U : énumérez chaque fiche d'EOSAT-1 que vous supprimez, chaque fiche que vous conservez et chaque fiche que vous devez ajouter ou réécrire, avec une justification d'une ligne pour chaque décision.

---

## Références

1. ECSS, *Space project management — Project planning and implementation* (ECSS-M-ST-10C Rev.1), ECSS Secretariat, ESA-ESTEC, 6 March 2009, §4.4 (phases et revues du projet). [https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/](https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/)
2. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 31 July 2008, articles 5.6.2, 5.8.2.4 et 7.5–7.7. [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
3. NASA, *NASA Systems Engineering Handbook* (NASA/SP-2016-6105 Rev 2), NASA, 2016, §3.8 (Project Phase E: Operations and Sustainment). Œuvre du gouvernement des États-Unis. [https://www.nasa.gov/reference/3-8-project-phase-e-operations-and-sustainment/](https://www.nasa.gov/reference/3-8-project-phase-e-operations-and-sustainment/)
4. ESA, « Liftoff ! » (page web sur la phase de lancement et de début d'orbite à l'ESOC), European Space Agency. [https://www.esa.int/About_Us/ESOC/Liftoff](https://www.esa.int/About_Us/ESOC/Liftoff)
5. Doyon, M., Abbasi, V., Saad, K. and Côté, S., « Operational Highlights from Canada's Flagship RADARSAT Constellation Mission (RCM) », *SpaceOps 2023*, Dubai, paper ID 420, 2023. [https://publications.spaceops.org/2023/download_by_id.php?id=0420](https://publications.spaceops.org/2023/download_by_id.php?id=0420)
6. Newland, F., *Concurrent Spacecraft Design*, open textbook (CC BY 4.0), 2027, chapitres 15, 16 et 18.
