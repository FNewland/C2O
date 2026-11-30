# Chapitre 18 — Opérations de mission et FDIR

> **Lectures préalables conseillées.** ECSS-E-ST-70-11C Rev.1 (*Space segment operability*) ; ECSS-E-ST-70-32C (*Test and operations procedure language*) ; ECSS-E-ST-70-41C (*Packet utilisation standard*) ; GSFC-STD-1000 Rev. I (*GOLD Rules*), règle 1.17 (*Safe Hold Mode*) ; voir aussi le NASA *Fault Management Handbook* (NASA-HDBK-1002, projet n° 2, jamais approuvé). Ce chapitre s'appuie sur le *concept* de ConOps (phases de la mission, segments et notion de modes opérationnels) introduit au chapitre 4, §4.8, sur l'architecture du segment sol et la chronologie des opérations du chapitre 17, sur le bilan de puissance par mode du tableau 8.5 du chapitre 8 et du chapitre 9, ainsi que sur l'AMDEC (FMECA) et l'analyse des points de défaillance unique du chapitre 15. Il apporte le détail opérationnel : le tableau complet des modes, la logique de transition entre modes, l'architecture FDIR, les procédures et le traitement des anomalies.

## Objectifs d'apprentissage

À la fin de ce chapitre, vous serez capable de :

1. Structurer un document de concept d'opérations et spécifier les modes opérationnels avec leurs conditions d'entrée et de sortie
2. Tracer la machine à états des transitions de mode d'un satellite et vérifier que le mode survie est accessible depuis chaque état
3. Concevoir une architecture FDIR (détection, isolation et reprise des défaillances) dotée d'une hiérarchie de réponses autonomes
4. Rédiger des procédures opérationnelles pour les opérations de routine et de contingence selon la structure de l'ECSS-E-ST-70-32C
5. Décrire le processus de traitement des anomalies avec ses niveaux d'escalade et documenter une anomalie

Les produits de fournisseurs cités dans ce chapitre sont des exemples représentatifs, et les citer ne vaut pas recommandation.

---

## 18.1 Le ConOps, document d'opérations

Le ConOps relie la conception technique à la manière dont le satellite sera réellement piloté : il décrit *comment* le système sera utilisé en plus de *ce qu'il* peut faire. Le chapitre 4 l'a présenté comme un livrable de définition de la mission (les phases de la mission, les trois segments et l'idée qu'un satellite possède des modes) parce que ces décisions façonnent l'architecture. Lorsque la conception atteint la PDR, le même document a acquis un second public : les personnes qui piloteront le satellite. Ce chapitre est écrit pour elles.

*[Source : ECSS-E-ST-70-11C Rev.1 (*Space Segment Operability*) ; NASA SEH Rev 2, annexe S (plan annoté d'un ConOps : §3.4 modes d'exploitation, §5 environnement de soutien, §6 scénarios nominaux et non nominaux, §7.2 incidences organisationnelles). En lecture complémentaire (ouvrage non libre d'accès) : IEEE 1362, remplacée depuis par l'ISO/IEC/IEEE 29148]*

### 18.1.1 Structure du ConOps

Un document ConOps complet couvre :

1. **Vue d'ensemble de la mission** : objectifs, parties prenantes, critères de succès (chapitre 4)
2. **Description du système** : segment spatial, segment sol, segment utilisateur (chapitre 8, §8.1 ; chapitre 17)
3. **Scénarios opérationnels** : opérations nominales, opérations de contingence
4. **Modes opérationnels** : définition, transitions, contraintes (§18.2)
5. **Gestion des ressources** : bilans de puissance, de données et d'ergols dans le temps (chapitres 9, 11, 12)
6. **Plan de communication** : planning des contacts, flux de données, exigences de latence (chapitre 17, §17.2)
7. **Plan d'effectifs** : personnel, quarts, besoins de formation (chapitre 17, §17.4)
8. **Maintenance et logistique** : mises à jour logicielles, maintenance des équipements sol

Les points 3, 4 et 8 sont ceux que seuls les gens des opérations rédigent bien, et ce sont aussi ceux qui manquent le plus souvent à la PDR.

### 18.1.2 Autonomie : où placer la limite

Tout ConOps incarne une décision sur ce que le satellite fait de lui-même. Cette décision dépend du temps de contact (un CubeSat en LEO est hors de visibilité d'une station unique environ 85 % du temps, chapitre 17, §17.2.3) et du coût des effectifs. Les deux points de référence sont :

- **Pilotage par le sol :** le satellite exécute un plan de télécommandes datées envoyé chaque jour ; tout écart est traité par un passage en mode survie suivi d'une attente. Logiciel de vol simple, opérations coûteuses, reprise lente.
- **Autonomie bord :** le satellite planifie lui-même ses prises de vue à partir d'une liste de cibles envoyée depuis le sol, gère sa puissance et ses données, et se rétablit de la plupart des défauts sans le sol. Logiciel de vol complexe, opérations peu coûteuses, reprise rapide.

PROBA-2, de l'ESA (lancé en novembre 2009), est une démonstration bien documentée de ce à quoi conduit la seconde option pour un petit satellite. Il a été conçu pour démontrer l'autonomie bord : l'ESA le décrit comme capable de veiller sur lui-même au quotidien, ses calculs de navigation et de manœuvre étant effectués à bord. Au lieu d'une équipe de contrôle de vol classique, c'est une petite équipe du centre ESA de Redu, en Belgique, qui l'exploite au moyen d'un segment sol largement automatisé qui permet des passages sans surveillance ; en dix ans, il a effectué plus de 32 000 passages au-dessus des stations de Redu et du Svalbard. L'investissement dans l'autonomie bord se rembourse directement en coût d'opérations. *[Source : ESA, « Proba-2 operations », 2009 ; ESA, « A decade probing the Sun », 2019]*

---

## 18.2 Modes opérationnels

Tout satellite possède un ensemble défini de modes opérationnels. Chaque mode précise quels sous-systèmes sont actifs, la consommation électrique et les débits, ainsi que les conditions dans lesquelles le satellite y entre et en sort.

### 18.2.1 Tableau des modes du CubeSat 3U d'observation de la Terre

Le tableau 18.1 est le tableau des modes de référence de l'exemple fil rouge 3U d'observation de la Terre, **EOSat-3U**. Les quatre valeurs de puissance des modes survie, nominal, prise de vue et liaison descendante sont celles utilisées au tableau 4.1 du chapitre 4 (la version illustrative à trois lignes), au tableau 8.5 du chapitre 8 (la répartition par sous-système) et dans le dimensionnement du générateur solaire et de la batterie du chapitre 9 ; la charge en éclipse est celle de 4,5 W du chapitre 8. Le chapitre 12, §12.5.3, relève que la charge du mode liaison descendante *établie à partir des équipements*, environ 11 W, dépasse son allocation de 10 W. C'est un point de bilan resté ouvert, que le concept d'opérations doit respecter (pas de basculement pendant un passage, réchauffeurs inhibés si nécessaire) jusqu'à ce que l'allocation ou la conception soit modifiée.

**Tableau 18.1 — Modes opérationnels d'EOSat-3U (CubeSat 3U d'observation de la Terre, SSO à 500 km)**

| Mode | Description | Puissance (W) | Débit | Durée typique | Condition d'entrée |
|------|------------|-----------|-----------|-----------------|----------------|
| **Survie** | Fonctionnalités minimales ; survie uniquement ; pointage solaire par contrôle magnétique ; charge utile et roues éteintes | 4,0 | Balise uniquement | Jusqu'à l'intervention du sol | Détection autonome d'un défaut (FDIR niveau 3) ou commande sol |
| **Amortissement (detumbling)** | Réduire la vitesse angulaire après le déploiement avec les seuls magnétocoupleurs | —, magnétocoupleurs uniquement | Servitude uniquement (100 bit/s) | Minutes à heures | Après la séparation ; vitesse angulaire au-dessus du seuil |
| **Nominal (attente)** | Pointage solaire ; tous les sous-systèmes alimentés et prêts ; la désaturation des roues s'effectue dans ce mode | 5,0 | Télémesure de servitude (1 kbit/s) | Entre les activités | Après l'amortissement ; périodes d'inactivité |
| **Prise de vue (science)** | Charge utile en fonctionnement ; pointage fin sur roues et senseur stellaire | 13,5 | Données scientifiques vers la mémoire de masse | Selon la cible (≈ 1 min par passage) | Programmé ; pointage fin atteint ; état de charge de la batterie au-dessus de la limite |
| **Liaison descendante** | Transfert à haut débit en bande S vers le sol | 10,0 | 1–4 Mbit/s (chapitre 11, §11.8.1) | Pendant le contact avec le sol (≈ 6 min) | Station en visibilité ; liaison établie |
| **Éclipse** | Opérations réduites dans l'ombre ; réchauffeurs selon les besoins | 4,5 | Servitude uniquement | ≈ 36 min par orbite (chapitre 7, §7.7) | Soleil hors du champ |

EOSat-3U n'a pas de propulsion, et donc pas de mode manœuvre ; la désaturation du moment cinétique par les magnétocoupleurs (chapitre 10, §10.5) est un sous-état du mode nominal. Une mission dotée de propulsion ajoute un mode **manœuvre** (servitude uniquement, contraintes d'attitude strictes, typiquement 15–25 W pour une plateforme plus grande) avec ses propres conditions d'entrée. La ligne du mode amortissement ne donne aucune puissance ; le parcours du chapitre 19 relève cette lacune et estime la charge à environ 3,9 W, celle de l'ensemble d'équipements du mode survie (constat RF-01).

Deux vérifications s'appliquent à tout tableau des modes :

- **Le bilan de puissance du mode survie doit être positif dans le cas le plus défavorable.** Avec la charge de 4,0 W du mode survie, le générateur solaire d'EOSat-3U du chapitre 9, §9.2, charge encore la batterie en attitude de culbutage, mais avec peu de réserve ; le chapitre 9, §9.4.11, retient ces mêmes 4,0 W comme dissipation interne du cas froid.
- **L'éclipse doit pouvoir être supportée depuis n'importe quel mode.** Le dimensionnement de la batterie du chapitre 9, §9.3, utilise la charge en éclipse de 4,5 W ; si le satellite est encore en mode liaison descendante lorsqu'il entre dans l'ombre, la charge de 10 W doit être délestée dans la marge de la batterie.

### 18.2.2 Machine à états des transitions de mode

Le tableau des modes dit ce qu'est chaque mode ; la machine à états de la figure 18.1 dit comment le satellite passe de l'un à l'autre. Trois propriétés sont exigées : chaque état doit disposer d'un chemin vers le mode survie ; le mode survie doit disposer d'un chemin de retour vers le mode nominal qui *exige une commande sol* ; et aucune transition ne peut dépendre d'une ressource (puissance, connaissance d'attitude) que le mode de destination n'entretient pas lui-même.

![Machine à états des transitions de mode d'EOSat-3U](../assets/figures/fig_mode_state_machine.png)

**Figure 18.1** — Machine à états des transitions de mode d'EOSat-3U. Le mode amortissement est activé à la séparation et passe la main au mode nominal dès que la vitesse angulaire est sous le seuil ; les modes prise de vue et liaison descendante sont des excursions depuis le mode nominal, déclenchées par le planning ou par le contact avec une station, et y reviennent à leur achèvement ; le mode éclipse est activé depuis les modes nominal, prise de vue ou liaison descendante lorsque le Soleil quitte le champ de vue, et revient au mode nominal lorsqu'il réapparaît. Un défaut dans n'importe quel état conduit au mode survie, que l'on ne quitte que sur commande sol (ou, si la limite de vitesse angulaire est dépassée, en repassant en mode amortissement).

Lecture de la figure 18.1 : le mode amortissement est activé une fois à la séparation, puis de nouveau depuis le mode survie si la limite de vitesse angulaire est dépassée ; le mode nominal est le pivot ; les modes prise de vue et liaison descendante sont des excursions depuis le mode nominal, qui y reviennent à leur achèvement ou à la perte de leur condition d'entrée ; le mode survie est accessible depuis chaque état sur défaut et n'est quitté que sur commande sol. Un défaut pendant la liaison descendante conduit directement au mode survie sans repasser par le mode nominal, car la transition intermédiaire pourrait être précisément ce qui est en panne. Le passage direct du mode amortissement au mode nominal est éprouvé par le parcours du chapitre 19 et ne tient pas en LEOP, car le mode nominal exige le senseur stellaire et les roues, qui ne sont pas encore recettés (constat RF-06).

---

## 18.3 Architecture FDIR

La FDIR (détection, isolation et reprise des défaillances) est la capacité autonome du satellite à détecter des défaillances, à déterminer quel composant est défaillant et à prendre des mesures correctives, le tout sans intervention du sol.

*[Source : ECSS-E-ST-70-11C Rev.1, §5.7.5 (gestion des pannes à bord) ; GSFC-STD-1000 Rev. I, règle 1.17 (*Safe Hold Mode*) ; voir aussi NASA-HDBK-1002 (projet n° 2, non approuvé)]*
*[URL : https://standards.nasa.gov/standard/GSFC/GSFC-STD-1000]*

### 18.3.1 Pourquoi la FDIR est essentielle pour les CubeSats

- **Contacts sol limités :** les CubeSats en LEO sont hors de visibilité ≈ 85 % du temps
- **Aucune intervention humaine à bord :** contrairement à l'ISS, personne à bord ne peut réparer quoi que ce soit
- **Contraintes thermiques :** un mode survie doit maintenir les limites thermiques en quelques minutes (chapitre 9, §9.4.11 : le cas froid d'EOSat-3U perd 6,9 °C en une seule éclipse de 36 minutes)
- **Contraintes de puissance :** sans délestage, la batterie peut se décharger complètement en une seule éclipse

### 18.3.2 Hiérarchie FDIR

La FDIR est organisée en couches (figure 18.2). Chaque niveau détecte une classe de défauts, répond avec une latence caractéristique et transmet le problème au niveau supérieur si sa réponse n'élimine pas le défaut. Le sol constitue le niveau le plus élevé ; toute action autonome doit donc être visible dans la télémesure et réversible par commande.

| Niveau | Détection | Réponse | Latence | Exemple |
|-------|-----------|----------|---------|---------|
| **0 — Matériel** | Chien de garde intégré | Réinitialisation du composant | Millisecondes | Temporisateur chien de garde du processeur |
| **1 — Équipement** | Surveillance au niveau de l'équipement | Reconfiguration de l'équipement | Secondes | Disjonction sur surintensité de l'EPS |
| **2 — Sous-système** | Bilan de santé du sous-système | Mode de repli du sous-système | Secondes à minutes | Basculement sur le senseur stellaire de secours |
| **3 — Système** | Détection d'anomalie au niveau système | Changement de mode (passage en survie) | Minutes | Transition en mode survie |
| **4 — Sol** | Diagnostic avec intervention humaine | Reprise par commande sol | Heures à jours | Investigation d'anomalie et correctif |

![Hiérarchie FDIR, du chien de garde matériel au sol](../assets/figures/fig_fdir_hierarchy.png)

**Figure 18.2** — La hiérarchie FDIR sous forme de pyramide en couches. Chaque couche, du chien de garde matériel de niveau 0 à la base jusqu'au sol de niveau 4 au sommet, a ses propres moyens de détection, sa réponse et sa latence caractéristique ; un défaut qu'une couche ne peut éliminer remonte vers le haut, et le sol peut forcer toute action autonome, car chacune est visible dans la télémesure et réversible par commande.

### 18.3.3 Logigramme de décision FDIR

La figure 18.3 montre ce que fait le satellite une fois une panne détectée. La branche de gauche correspond à *rester opérationnel* : la panne est isolée sur un équipement, qui est coupé ou remplacé par son secours ou par un mode dégradé, et la mission continue. La branche de droite correspond à *se mettre en sécurité* : si la panne ne peut pas être isolée, ou si la reconfiguration ne la fait pas disparaître, le satellite passe en mode survie et attend le sol.

![Logigramme de décision FDIR, de la détection de la panne au retour au mode nominal](../assets/figures/fig_fdir_flow.png)

**Figure 18.3** — Logigramme de décision FDIR. Une panne détectée par la surveillance de bord est soit isolée et traitée à bord (niveaux 1–2), soit, si elle ne peut pas être isolée ou si la reprise échoue, elle fait passer le satellite en mode survie (niveau 3). Le retour du mode survie au mode nominal se fait uniquement sur télécommande sol, après que le sol a lu le journal FDIR et éliminé ou inhibé la cause (niveau 4 ; fiche de contingence CTG-12 du chapitre 19, §19.4.5).

La branche « *cannot isolate* » (isolation impossible) demande le plus de soin. Un satellite incapable de déterminer *quel* équipement est défaillant ne doit pas deviner ; il passe en mode survie et laisse le sol établir le diagnostic avec tout l'historique de télémesure. La perte d'Hitomi, au chapitre 15, §15.4.7, est l'exemple type d'un système autonome qui agit sur une isolation erronée.

### 18.3.4 Règles FDIR courantes sur les CubeSats

| Défaut | Méthode de détection | Seuil | Réponse |
|-------|-----------------|-----------|----------|
| Blocage du processeur | Temporisateur chien de garde | Aucun signal de vie pendant 60 s | Réinitialisation matérielle (niveau 0) |
| Sous-tension batterie | Surveillance de tension de l'EPS | $V_{\text{bat}} <$ 6,0 V | Délestage ; passage en mode survie |
| Surchauffe de la batterie | Capteur de température | $T_{\text{bat}} >$ 45 °C | Désactiver la charge ; réduire les charges électriques |
| Perte d'attitude | Aucune solution d'attitude pendant 5 min | Expiration de l'indicateur de santé du SCAO | Passage en mode amortissement |
| Perte de communication | Aucune liaison montante pendant 48 h | Sur temporisation | Réinitialiser le TT&C ; revenir en mode balise |
| Corruption mémoire | Compteur d'erreurs EDAC | > 10 erreurs non corrigibles/h | Nettoyage mémoire ; redémarrage sur l'image de secours |
| Anomalie de courant du générateur solaire | Capteur de courant | $I_{\text{SA}} <$ valeur attendue − 30 % | Vérifier l'attitude ; passage en mode nominal (attente) |
| Survitesse d'une roue de réaction | Surveillance de la vitesse des roues | $\omega >$ 6000 tr/min | Réduire le moment cinétique ; désaturer (chapitre 10, §10.5) |

Chaque règle devrait être tracée vers une ligne de l'AMDEC (chapitre 15, §15.4) : l'AMDEC dit ce qui peut tomber en panne et comment on le détecterait ; la règle FDIR dit ce que le satellite fait en conséquence. Le risque R-03 du registre d'UniSat-1 (OBC développé sur mesure dans l'environnement radiatif) est réduit par la première et la sixième ligne de ce tableau.

### 18.3.5 Principes de conception essentiels

1. **Le mode survie doit toujours fonctionner.** C'est le dernier recours ; il doit être testé de manière exhaustive, y compris depuis chacun des autres modes et en éclipse.
2. **D'abord rester opérationnel, puis se mettre en sécurité.** Tenter de poursuivre la mission avant d'abandonner.
3. **Aucun défaut unique ne doit entraîner la perte de la mission.** Recouper avec la liste des points de défaillance unique du chapitre 15, §15.4.4.
4. **Forçage depuis le sol.** Toute action autonome doit pouvoir être commandée, et *inhibée*, depuis le sol.
5. **Journalisation.** Enregistrer chaque événement de défaut en mémoire non volatile pour analyse ultérieure ; une action FDIR qui ne laisse aucune trace ne peut pas être diagnostiquée.

---

## 18.4 Procédures opérationnelles

*[Source : ECSS-E-ST-70-32C (*Test and Operations Procedure Language*) ; ECSS-E-ST-70-01C (*On-board control procedures*)]*

### 18.4.1 Types de procédures

| Type | Objet | Exécution | Exemple |
|------|---------|-----------|---------|
| **Nominale** | Opérations programmées de routine | Automatisée (chronologie) ou manuelle | Séquence d'observation scientifique |
| **Contingence** | Réponse à des types d'anomalies connus | Semi-automatisée ; décision de l'opérateur | Reprise après passage en mode survie |
| **Urgence** | Réponse à des événements inattendus critiques | Manuelle ; décision en temps réel | Reprise après perte de communication |
| **Maintenance** | Étalonnage ou mises à jour périodiques | Manuelle programmée | Étalonnage du magnétomètre |

### 18.4.2 Structure d'une procédure (mise en correspondance avec l'ECSS-E-ST-70-32C)

L'ECSS-E-ST-70-32C (§5.1 et annexe A) construit une procédure à partir d'un corps de préconditions facultatif, d'un corps principal d'étapes, d'un corps de surveillance (*watchdog*) facultatif qui traite les contingences et d'un corps de confirmation facultatif qui vérifie que l'objectif est atteint. Une procédure d'exploitation rédigée les développe en sept parties :

1. **Identifiant** : numéro de procédure unique (p. ex. NOM-02)
2. **Objet** : ce que la procédure accomplit
3. **Préconditions** : état du système requis avant le démarrage
4. **Étapes** : liste ordonnée d'actions, de vérifications et de décisions
5. **Résultats attendus** : ce qui doit se produire à chaque étape
6. **Actions de reprise** : que faire si les résultats attendus ne sont pas observés
7. **Postconditions** : état du système après un déroulement réussi

La rigueur repose sur les points 5 et 6 : chaque étape indique ce que l'on *devrait* observer et ce qu'il faut faire dans le cas contraire, et une procédure sans résultats attendus ne donne à l'opérateur rien à quoi se comparer.

### 18.4.3 Exemple : procédure d'observation scientifique d'EOSat-3U

Le tableau 18.2 rédige les sept parties du §18.4.2 sous la forme d'une fiche de référence d'opérations, au format de fiche du chapitre 19 (§19.4.1). Les télécommandes sont désignées dans la notation des requêtes du standard d'utilisation des paquets, TC[service, sous-type] (ECSS-E-ST-70-41C ; les services utilisés sont listés au chapitre 19, §19.4.1). En exploitation de routine, les étapes 2 à 8 ne sont pas envoyées en direct : elles sont chargées au passage précédent sous forme de commandes datées (TC[11,4]), et la fiche spécifie alors ce que fait le programme de bord et ce que l'opérateur vérifie au passage suivant. Ses limites numériques (état de charge, erreur de pointage, durées) sont des valeurs illustratives d'EOSat-3U, tirées des bilans de ce manuel ; ce ne sont pas des valeurs de vol.

**Tableau 18.2** — Fiche de référence d'opérations NOM-02, « Session de prise de vue (acquisition d'une cible d'observation de la Terre) », pour EOSat-3U.

| Champ | Contenu |
|-------|---------|
| **Fiche** | NOM-02 — Session de prise de vue (acquisition d'une cible d'observation de la Terre) |
| **Phase / catégorie** | Opérations nominales — procédure nominale |
| **Postes** | Responsable : opérateur charge utile (PAY). Appui : SCAO (AOCS), énergie et thermique (EPS), directeur de vol (FD) pour le GO |
| **Objectif** | Acquérir la bande de cible programmée avec l'imageur et la stocker en mémoire de masse |
| **Préconditions (GO)** | Mode = nominal ; basculement vers l'attitude de la cible effectué en mode nominal avant la fenêtre (chapitre 12, §12.5.3) ; état de charge (SoC) de la batterie > 60 % ; ouverture de la fenêtre de la cible dans les 10 min ; espace libre de stockage scientifique ≥ volume d'image prévu ; aucun passage sol pendant la fenêtre |
| **Télémesure requise** | Mode SCAO et erreur de pointage (< 0,1°) ; SoC de la batterie (> 60 %) et tension du bus (7,0–8,4 V) ; état d'alimentation, température (dans la plage de fonctionnement) et compteur de trames de la charge utile ; remplissage de la mémoire de masse |
| **Abandon / NO-GO** | Pointage fin non atteint après un nouvel essai ; charge utile qui ne s'allume pas après trois tentatives ; SoC inférieur à 50 % pendant la session ; tout événement FDIR — alors charge utile en attente puis OFF, maintien en mode nominal, ouverture d'un rapport d'anomalie (§18.5.3) |
| **État final / fiche suivante** | Mode = nominal, charge utile OFF, images stockées et cataloguées pour la prochaine liaison descendante — fiche suivante NOM-03 (liaison descendante des données) |

| Étape | Action | Télécommande | Vérification (télémesure attendue) / sinon |
|------|--------|-------------|-----------------------------------------------|
| 1 | Confirmer que le SCAO est en pointage fin | — (servitude SCAO périodique, ST[3]) | Mode SCAO = FINE, erreur de pointage < 0,1°. Sinon : attendre 60 s et revérifier ; si toujours non atteint, abandonner et rester en mode nominal |
| 2 | Allumer la charge utile | TC[8,1] charge utile ON | TM[1,7] d'exécution ; alimentation charge utile = ON sous 5 s. Sinon : renvoyer une fois ; après trois échecs, abandonner et consigner une anomalie |
| 3 | Attendre la stabilisation thermique de la charge utile (90 s) | — | Température de la charge utile dans sa plage de fonctionnement |
| 4 | Mettre la charge utile en mode prise de vue | TC[8,1] mode charge utile IMAGING | État charge utile = IMAGING ; compteur de trames en progression |
| 5 | Attendre la cible (heure de début prédite par le sol) | — | La prise de vue commence à l'heure prédite ± 5 s |
| 6 | Acquérir les images pendant la durée programmée (≈ 1 min) | — | Compteur de trames et remplissage de la mémoire de masse en hausse au rythme prévu |
| 7 | Mettre la charge utile en attente | TC[8,1] mode charge utile STANDBY | État charge utile = STANDBY |
| 8 | Éteindre la charge utile (s'il n'y a plus de cible sur cette orbite) | TC[8,1] charge utile OFF | Alimentation charge utile = OFF ; charge du bus revenue à la valeur du mode nominal (≈ 5 W) |

Une procédure de contingence, comme la reprise après passage en mode survie (fiche CTG-12 du chapitre 19, §19.4.5), a la même forme, mais ses préconditions sont le *diagnostic* : « journal FDIR relu et cause identifiée ; cause éliminée ou inhibée ; SoC de la batterie > 80 % ». Reprendre sans diagnostic est la cause la plus fréquente d'un second passage en mode survie.

---

## 18.5 Processus de traitement des anomalies

*[Source : ECSS-E-ST-70C, §5.8.2.3 (commission d'examen des anomalies) et annexe H (rapport d'anomalie d'exploitation) ; voir aussi NASA-HDBK-1002 (projet n° 2, non approuvé)]*

### 18.5.1 Niveaux d'escalade des anomalies

| Niveau | Gravité | Délai de réponse | Autorité | Exemple |
|-------|----------|--------------|-----------|---------|
| **Vert** | Information | Jour ouvré suivant | Ingénieur d'opérations | Paramètre mineur hors de la plage attendue |
| **Jaune** | Avertissement | Sous 4 heures | Opérateur principal | Performances d'un sous-système dégradées |
| **Orange** | Grave | Sous 1 heure | Directeur de vol | Changement de mode nécessaire ; impact sur la mission |
| **Rouge** | Critique | Immédiat | Chef de projet + directeur de vol | Menace pour la mission ; passage en mode survie |

### 18.5.2 Déroulement du traitement des anomalies

Le traitement d'une anomalie suit cinq étapes, quelle que soit sa gravité ; le niveau de gravité du §18.5.1 fixe seulement la rapidité de chaque étape et qui doit l'autoriser. La pratique complète du traitement des anomalies, avec le catalogue des fiches de contingence, fait l'objet du volume compagnon consacré aux opérations ; le chapitre 19, §19.6, utilise ces étapes pour éprouver la conception au moyen d'anomalies injectées.

1. **Détecter** : alarme de télémesure, rapport d'événement de bord ou observation d'un opérateur. Évaluer aussitôt : s'agit-il d'un type d'anomalie connu, doté d'une fiche de contingence ou d'urgence (le chapitre 19, §19.4, en donne deux pour EOSat-3U ; le catalogue complet figure dans le volume compagnon consacré aux opérations) ? Attribuer un niveau de gravité (§18.5.1).
2. **Mettre en sécurité** : placer et maintenir le satellite dans un état qui tienne jusqu'au passage suivant : exécuter la fiche correspondante s'il en existe une, ou confirmer que la FDIR l'a déjà fait (délestage, mode survie) ; n'envoyer rien qui ne puisse être vérifié.
3. **Diagnostiquer** : recueillir de la télémesure complémentaire (journal FDIR, historique des événements, tendances), corréler les événements avec la position sur l'orbite et les commandes récentes, éliminer l'hypothèse du sol et formuler une hypothèse ; pour une anomalie inconnue, planifier la réponse, si nécessaire au sein d'un comité de revue d'anomalie.
4. **Rétablir** : exécuter les commandes de reprise une étape à la fois, en vérifiant chacune en télémesure avant la suivante, et confirmer que le satellite est revenu dans l'état attendu.
5. **Clore** : consigner l'anomalie, la cause première, la réponse et le retour d'expérience dans le rapport d'anomalie (§18.5.3), et transformer chaque enseignement en une modification suivie d'une procédure, d'une règle FDIR, du ConOps ou d'une exigence (tableau 19.15 du chapitre 19).

La pratique des agences y ajoute des règles empiriques : *éliminer d'abord l'hypothèse du sol* (un satellite silencieux est plus souvent dû à une antenne mal pointée ou à une mauvaise fréquence qu'à un émetteur hors service), et *ne pas envoyer de commande que l'on ne peut pas vérifier* (chaque envoi de l'étape 4 est suivi d'une vérification en télémesure avant le suivant).

### 18.5.3 Champs du rapport d'anomalie

| Champ | Description |
|-------|------------|
| **Identifiant de l'anomalie** | Identifiant unique (p. ex. ANO-2026-042) |
| **Date/heure (UTC)** | Moment de la détection de l'anomalie |
| **Gravité** | Vert / jaune / orange / rouge |
| **Sous-système concerné** | EPS, AOCS, TT&C, charge utile, … |
| **Observation** | Ce qui a été observé (valeurs de télémesure, tendances) |
| **Diagnostic** | Analyse des causes profondes |
| **Mesure prise** | Commandes envoyées, procédures exécutées |
| **Résultat** | État du système après la réponse |
| **Statut** | Ouverte / résolue / en cours d'investigation |
| **Retour d'expérience** | Mesures préventives pour l'avenir |

### 18.5.4 Exemple de mission réelle : défaillance des roues de réaction de Kepler

Le télescope spatial Kepler de la NASA a perdu sa roue de réaction 2 en juillet 2012, puis sa roue 4 en mai 2013. Le traitement de l'anomalie :

1. **Détection :** couple de frottement élevé dans la télémesure de servitude de la roue 2
2. **Évaluation :** signature de dégradation connue ; surveillance renforcée
3. **Défaillance :** la roue 2 a cessé de fonctionner ; la mission s'est poursuivie sur trois roues
4. **Seconde défaillance :** la roue 4 est tombée en panne dix mois plus tard ; il ne restait que deux roues, ce qui est insuffisant pour le pointage fin
5. **Reprise :** l'équipe d'ingénierie a élaboré le concept de mission « K2 », qui utilise la pression de radiation solaire comme « troisième roue virtuelle »
6. **Résultat :** K2 a observé de 2014 jusqu'à l'épuisement du carburant du véhicule, le 30 octobre 2018 ; Kepler et K2 réunis sont crédités de plus de 2 600 découvertes d'exoplanètes confirmées

Des solutions de contournement opérationnelles créatives peuvent sauver des missions. La FDIR doit être conçue pour une dégradation progressive plutôt que pour un choix entre le mode survie et rien ; c'est la contrepartie opérationnelle de l'argument de fiabilité « 3 roues sur 4 » du chapitre 15, §15.4.6.

*[Source : Howell et al., « The K2 Mission : Characterization and Early Results », PASP, 2014 ; NASA, retrait de la mission Kepler, 2018]*

---

## 18.6 Retour sur UniSat-1 : modes et FDIR d'un démonstrateur 1U

UniSat-1 dispose d'un contrôle d'attitude magnétique passif, sans roues ni senseur stellaire, d'une balise UHF et d'une charge utile unique ; la majeure partie du tableau 18.1 ne s'applique donc pas. Son ensemble de modes se limite à trois états :

| Mode | Description | Puissance | Condition d'entrée |
|------|------------|-------|----------------|
| **Survie (balise)** | OBC et balise uniquement ; charge utile éteinte | Minimale, bilan positif dans toute attitude (chapitre 9, §9.5) | Tout déclenchement FDIR ; c'est aussi l'état après chaque réinitialisation |
| **Nominal** | Charge utile échantillonnant à la cadence scientifique ; données de servitude stockées | Charge nominale du chapitre 9, §9.5 | Commande sol, après confirmation de la santé par la balise |
| **Liaison descendante** | Émetteur UHF à plein débit pendant un passage | Charge en émission | Station en visibilité ; programmée par la liste de passages envoyée depuis le sol |

Il n'y a ni mode amortissement (l'aimant permanent et les barreaux d'hystérésis l'assurent passivement en quelques jours) ni mode prise de vue (le magnétomètre fonctionne en continu en mode nominal). Les règles FDIR se réduisent à quatre : la réinitialisation par chien de garde, le passage en mode survie sur sous-tension de la batterie, la temporisation de 48 heures sans liaison montante, et le nettoyage EDAC sur l'OBC développé sur mesure ; la réinitialisation par chien de garde et le nettoyage EDAC sont les mesures de réduction consignées pour le risque R-03 au chapitre 15, §15.5. La procédure de reprise après passage en mode survie tient sur une page et, comme le mode survie a un bilan de puissance positif et un comportement thermique sans danger, le satellite peut y rester plusieurs semaines : UniSat-1 peut se permettre une équipe d'opérations étudiante parce que sa FDIR ne laisse rien qui doive être fait dans l'urgence.

---

## Synthèse

| Thème | Point clé |
|-------|-------------|
| ConOps | Définit *comment* le système est exploité : modes, transitions, plannings, effectifs ; le concept est au chapitre 4, le détail opérationnel ici |
| Modes opérationnels | EOSat-3U (tableau 18.1) : survie 4 W, nominal 5 W, prise de vue 13,5 W, liaison descendante 10 W, éclipse 4,5 W ; le bilan du mode survie doit être positif, l'éclipse supportable depuis n'importe quel mode |
| Transitions de mode | Définies par des conditions d'entrée et de sortie ; mode survie accessible depuis chaque mode et quitté uniquement sur commande sol |
| FDIR | Cinq niveaux : matériel → équipement → sous-système → système → sol ; le mode survie est le dernier recours ; « isolation impossible » mène au mode survie, jamais à une supposition (figure 18.3) |
| Procédures | Nominale, contingence, urgence, maintenance ; rédigées sous forme de fiches de référence d'opérations (tableau 18.2 ; chapitre 19, §19.4) ; chaque étape a un résultat attendu et une action de reprise |
| Traitement des anomalies | Détecter → mettre en sécurité → diagnostiquer → rétablir → clore (éprouvé sur la conception au chapitre 19, §19.6) ; éliminer d'abord l'hypothèse du sol |
| Principes de conception | Le mode survie doit toujours fonctionner ; rester opérationnel avant de se mettre en sécurité ; forçage sol toujours possible ; tout journaliser |

---

## Exercices

1. **Tableau des modes.** Construisez le tableau des modes opérationnels d'un CubeSat 6U doté d'un système de propulsion à gaz froid et d'une liaison descendante en bande X : au moins six modes avec puissance, débit, durée typique et condition d'entrée. Identifiez le mode le plus gourmand en puissance et vérifiez, avec la méthode de dimensionnement de la batterie du chapitre 9, §9.3, si le satellite pourrait survivre à une entrée en éclipse dans ce mode.

2. **Machine à états.** Tracez la machine à états des transitions de mode du satellite de l'exercice 1. Vérifiez les trois propriétés du §18.2.2 (mode survie accessible depuis chaque état, sortie du mode survie uniquement sur commande sol, aucune transition dépendant d'une ressource que la destination n'entretient pas) et identifiez une transition de la figure 18.1 (§18.2.2) qui violerait la troisième propriété si le mode éclipse était implémenté comme un mode à part entière doté de son propre contrôle d'attitude.

3. **Bouclage du bilan de puissance en mode survie.** EOSat-3U passe en mode survie en attitude de culbutage. À partir de la surface du générateur solaire du chapitre 9, §9.2, et en supposant que la surface projetée moyenne sur l'orbite d'un 3U en culbutage vaut 40 % de son maximum, calculez la puissance produite moyenne sur l'orbite en fin de vie et comparez-la à la charge de 4,0 W du mode survie augmentée de la charge en éclipse de 4,5 W pendant 36 minutes par orbite. Le bilan du mode survie est-il positif ? Sinon, quelle charge du mode survie supprimeriez-vous en premier ?

4. **Jeu de règles FDIR.** Rédigez cinq règles FDIR pour la mission UniSat-1 (défaut, méthode de détection, seuil, réponse) au format du §18.3.4, en affectant chacune à un niveau de la hiérarchie du §18.3.2. Pour chaque règle, citez la ligne de l'AMDEC ou l'entrée du registre des risques du chapitre 15 à laquelle elle répond, et indiquez comment le sol peut l'inhiber.

5. **Isolation ou mode survie.** Un satellite 3U emporte deux magnétomètres redondants dont les mesures divergent de 30 %. Concevez la logique d'isolation de niveau 2 qui décide auquel se fier, indiquez de quelle troisième source d'information elle a besoin, et spécifiez la condition dans laquelle elle doit renoncer et passer en mode survie. Reliez votre réponse à la séquence d'Hitomi du chapitre 15, §15.4.7.

6. **Procédure de contingence.** Rédigez une procédure de reprise après passage en mode survie pour EOSat-3U selon la structure en sept parties du §18.4.2, avec au moins huit étapes, chacune avec un résultat attendu et une action de reprise. Les préconditions doivent inclure une étape de diagnostic ; les postconditions doivent laisser le satellite en mode nominal, le défaut étant inhibé ou éliminé.

7. **Rapport d'anomalie.** Le compteur de redémarrages de l'OBC d'EOSat-3U s'incrémente trois fois en dix minutes alors que le satellite survole l'Atlantique Sud, après quoi la FDIR passe en mode survie. Remplissez le rapport d'anomalie du §18.5.3 pour cet événement, attribuez-lui un niveau de gravité du §18.5.1 en le justifiant, et proposez les deux canaux de télémesure qui permettraient le plus rapidement de distinguer un aléa logique (SEU) d'un défaut logiciel.

8. **Compromis d'autonomie.** Estimez le coût des opérations sur trois ans pour la mission 3U dans les options de pilotage par le sol et d'autonomie bord du §18.1.2 (prenez 95 kCAD par ETP-année et les profils d'effectifs du chapitre 17, §17.4.1), et estimez le surcoût de logiciel de vol de l'option autonome à l'aide de la ligne logiciel du chapitre 16, §16.2.1. À partir de quelle durée de mission l'autonomie est-elle rentabilisée ?

9. **Mode survie pendant le week-end.** Le satellite passe en mode survie un vendredi soir ; le prochain contact avec du personnel a lieu le lundi matin (≈ 60 heures, ≈ 38 orbites). À l'aide du tableau 18.1 et de la batterie du chapitre 9, §9.3, déterminez si EOSat-3U survit sans intervention, puis refaites l'analyse dans le cas où le mode survie ne parvient pas à délester le réchauffeur de la charge utile (1,5 W supplémentaires). Indiquez ce que la FDIR doit garantir pour qu'une mission sans personnel le week-end soit acceptable.

---

## Références

1. ECSS, *Space engineering — Space segment operability* (ECSS-E-ST-70-11C Rev.1), ECSS Secretariat, ESA-ESTEC, 2025. [https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/](https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/)
2. ECSS, *Space engineering — Test and operations procedure language* (ECSS-E-ST-70-32C), ECSS Secretariat, ESA-ESTEC, 2008. [https://ecss.nl/standard/ecss-e-st-70-32c-test-and-operations-procedure-language/](https://ecss.nl/standard/ecss-e-st-70-32c-test-and-operations-procedure-language/)
3. ECSS, *Space engineering — Spacecraft on-board control procedures* (ECSS-E-ST-70-01C), ECSS Secretariat, ESA-ESTEC, 2010. [https://ecss.nl/standard/ecss-e-st-70-01c-on-board-control-procedures/](https://ecss.nl/standard/ecss-e-st-70-01c-on-board-control-procedures/)
4. ECSS, *Space engineering — Telemetry and telecommand packet utilization* (ECSS-E-ST-70-41C), ECSS Secretariat, ESA-ESTEC, 2016. [https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/](https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/)
5. NASA Goddard Space Flight Center, *Rules for the Design, Development, Verification, and Operation of Flight Systems* (GSFC-STD-1000 Rev. I, « GOLD Rules »), NASA GSFC, approuvée le 19 août 2025, règle 1.17. [https://standards.nasa.gov/standard/GSFC/GSFC-STD-1000](https://standards.nasa.gov/standard/GSFC/GSFC-STD-1000) Voir aussi (projet, non approuvé) : NASA, *NASA Fault Management Handbook* (NASA-HDBK-1002, projet n° 2), 2012. [https://www.nasa.gov/wp-content/uploads/2015/04/636372main_NASA-HDBK-1002_Draft.pdf](https://www.nasa.gov/wp-content/uploads/2015/04/636372main_NASA-HDBK-1002_Draft.pdf)
6. IEEE, *IEEE Guide for Information Technology — System Definition — Concept of Operations (ConOps) Document* (IEEE Std 1362-1998 ; remplacée par l'ISO/IEC/IEEE 29148), IEEE, 1998. Lecture complémentaire (ouvrage non libre d'accès).
7. ESA, « Proba-2 operations » (article web), Agence spatiale européenne, 2009. [https://www.esa.int/Enabling_Support/Operations/Proba-2_operations2](https://www.esa.int/Enabling_Support/Operations/Proba-2_operations2)
8. Howell, S. B. et al., « The K2 Mission : Characterization and Early Results », *Publications of the Astronomical Society of the Pacific*, 126(938), p. 398–408, 2014. [https://doi.org/10.1086/676406](https://doi.org/10.1086/676406)
9. ESA, « A decade probing the Sun » (article web), Agence spatiale européenne, 2019. [https://www.esa.int/Space_Safety/A_decade_probing_the_Sun](https://www.esa.int/Space_Safety/A_decade_probing_the_Sun)
10. NASA, « NASA Retires Kepler Space Telescope, Passes Planet-Hunting Torch » (communiqué de presse), NASA, 2018. [https://www.nasa.gov/news-release/nasa-retires-kepler-space-telescope-passes-planet-hunting-torch](https://www.nasa.gov/news-release/nasa-retires-kepler-space-telescope-passes-planet-hunting-torch)
11. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 2008, §5.8.2.3 et annexe H. [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
12. ISO/IEC/IEEE, *Systems and software engineering — Life cycle processes — Requirements engineering* (ISO/IEC/IEEE 29148:2018), ISO, 2018. Lecture complémentaire (ouvrage non libre d'accès).
13. NASA, *NASA Systems Engineering Handbook* (NASA/SP-2016-6105 Rev 2), NASA, 2016, annexe S (*Concept of Operations Annotated Outline*). [https://www.nasa.gov/reference/appendix-s-concept-of-operations-annotated-outline/](https://www.nasa.gov/reference/appendix-s-concept-of-operations-annotated-outline/)
