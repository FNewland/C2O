# Chapitre 9 — Opérations de dynamique du vol

> **Lectures préalables conseillées.** CCSDS 502.0-B-3 (Orbit Data Messages) ; CCSDS 504.0-B-2 (Attitude Data Messages) ; CCSDS 508.0-B-1 (Conjunction Data Message) ; NASA, *Spacecraft Conjunction Assessment and Collision Avoidance Best Practices Handbook*, Rev. 2, Volume 1 (2026). Ce chapitre s'appuie sur l'analyse de l'orbite et de l'environnement du chapitre 7 de *Conception concourante d'engins spatiaux* et sur la géométrie des contacts de son chapitre 17, §17.2. Il utilise le cycle de planification du chapitre 8, qui consomme les produits décrits ici. Les mathématiques de la détermination d'orbite et de l'évaluation des conjonctions relèvent du volume compagnon *Space Situational Awareness Analysis* (analyse de la surveillance de l'espace) ; ce chapitre traite de ce que l'équipe d'exploitation fait de leurs résultats.

La dynamique du vol est la partie de l'exploitation qui sait où se trouve le satellite, où il se trouvera et vers où il pointe. Tous les autres postes en dépendent : la TT&C a besoin des heures de passage et des prédictions Doppler, Puissance et thermique des heures d'éclipse, les Opérations charge utile des occasions de prise de vue, la planification de tout cela à la fois, et le directeur de vol doit savoir quand l'orbite elle-même doit être modifiée. Ce chapitre décrit les produits de dynamique du vol qu'utilise une équipe d'exploitation, la façon dont on établit les prédictions de passages et d'éclipses et la vitesse à laquelle elles se périment, les produits d'attitude, la façon dont une manœuvre est préparée et exécutée au niveau de l'exploitation, et la réponse de l'équipe lorsqu'un service de criblage l'avertit qu'un autre objet va passer à proximité.

## Objectifs d'apprentissage

À la fin de ce chapitre, vous serez capable de :

1. Expliquer la différence entre un jeu d'éléments à deux lignes, un message d'éléments orbitaux moyens et des éphémérides, et choisir le bon produit pour un usage donné
2. Produire et interpréter une prédiction de passages et d'éclipses, et indiquer comment sa précision dépend de l'âge de la solution d'orbite
3. Décrire les données de dynamique du vol nécessaires à un plan d'attitude et à la gestion du moment cinétique
4. Préparer une manœuvre orbitale au niveau de l'exploitation : conception, bilan de santé, autorisation, envoi, exécution et détermination d'orbite après la poussée
5. Répondre à un message de données de conjonction : tri, évaluation par rapport à un seuil de décision et décision de manœuvrer ou non
6. Identifier qui détient chaque décision dans le processus de réponse aux conjonctions

Les produits et logiciels commerciaux sont cités dans ce chapitre à titre d'exemples représentatifs, sans aucune recommandation.

---

## 9.1 Le poste de dynamique du vol et ses produits

Sur EOSAT-1, la fonction de dynamique du vol est assurée à la console Dynamique du vol (SCAO), qui porte aussi le contrôle d'attitude et d'orbite (le chapitre 4 donne le tableau de référence des postes). Dans les grandes organisations, la dynamique du vol est une équipe distincte, souvent dans une salle distincte, qui livre ses produits à la salle de contrôle selon un calendrier. Dans les deux cas, le travail est le même : tenir à jour la meilleure connaissance de l'orbite et de l'attitude, les prédire et concevoir toute modification de l'une ou de l'autre.

**Tableau 9.1** — Produits de dynamique du vol et leurs utilisateurs.

| Produit | Contenu | Principaux utilisateurs | Mise à jour habituelle |
|---|---|---|---|
| Solution d'orbite | État courant et son incertitude, issus de la poursuite, du GPS de bord ou d'un catalogue public | La dynamique du vol elle-même ; services de criblage | Quotidienne, et après toute manœuvre |
| Prédiction d'orbite (éphémérides) | Positions prédites sur l'horizon de planification | Planification ; stations ; services de criblage | Quotidienne |
| Prédictions de passages | Par station : AOS, instant de plus courte distance, LOS, élévation maximale, profil d'azimut, distance et Doppler | TT&C ; permanence station sol ; planification | Quotidienne ; avant chaque passage exploité si l'orbite a changé |
| Prédictions d'éclipses | Heures d'entrée et de sortie d'ombre et de pénombre | Puissance et thermique ; planification | Quotidienne |
| Occasions de prise de vue | Heures et géométrie où les cibles sont visibles et éclairées | Opérations charge utile ; planification | Quotidienne |
| Plan d'attitude | Modes d'attitude et pointages prévus sur l'horizon ; fenêtres d'aveuglement des senseurs | SCAO ; planification | À chaque plan |
| Plan de manœuvre | Incrément de vitesse, direction, date, durée, orbite prédite après la poussée | Propulsion ; directeur de vol ; planification ; services de criblage | Au besoin |
| Évaluation des conjonctions | Rapprochements et risque associé | Directeur de vol ; responsable de mission | En continu (plusieurs criblages par jour) |

Chacun de ces produits est une prédiction, établie à partir d'un modèle et d'un état mesuré entaché d'une incertitude ; chacun doit donc porter une date de référence et une indication de sa précision.

---

## 9.2 Produits d'orbite

### 9.2.1 Jeux d'éléments et famille SGP4

La plupart des petites missions partent d'un jeu d'éléments à deux lignes (TLE), le format dans lequel le réseau de surveillance spatiale des États-Unis publie depuis longtemps les orbites des objets catalogués. Un TLE porte des **éléments moyens** : des éléments orbitaux moyennés d'une manière particulière, destinés à être propagés avec les modèles de la famille SGP4/SDP4, et avec aucun autre. Propager un TLE avec un autre modèle, ou traiter ses éléments comme les éléments osculateurs d'un propagateur numérique, donne des résultats faux. La révision du code de référence SGP4 par Vallado et ses collègues est la description publique de référence du modèle.

Le TLE de référence d'EOSAT-1 a un moyen mouvement de 15,24 révolutions par jour, soit une période de 94,5 minutes, et une inclinaison de 97,39°, valeur héliosynchrone pour ce moyen mouvement. Sa date de référence est le 20 août 2026 à 12:00 UTC, et l'ascension droite de son nœud ascendant place l'heure locale du nœud ascendant vers 10:00. Propagée sur une orbite, l'altitude géodésique varie entre 503 et 530 km, avec une moyenne de 513 km. La date de début de mission du simulateur est volontairement égale à la date du TLE, car la précision de SGP4 se dégrade à mesure que la prédiction s'éloigne de la date des éléments.

*[Source : Vallado, D. A., Crawford, P., Hujsak, R. and Kelso, T. S., « Revisiting Spacetrack Report #3 », AIAA 2006-6753]*
*[URL : https://celestrak.org/publications/AIAA/2006-6753/]*

### 9.2.2 Au-delà du format à deux lignes

Le format à deux lignes manque de place. Son champ de numéro de catalogue compte cinq chiffres, et son année sur deux chiffres a déjà causé des problèmes. CelesTrak, distributeur public de jeux d'éléments très utilisé, propose depuis 2020 les mêmes données de perturbations générales au format CCSDS Orbit Mean-Elements Message (OMM) et recommande aux opérateurs de l'adopter. L'OMM porte les mêmes éléments moyens, avec des dates complètes et la place pour des numéros de catalogue plus grands, en XML ou en texte clé-valeur.

L'OMM est l'un des quatre messages définis dans la norme CCSDS 502.0-B-3, *Orbit Data Messages* (Issue 3, avril 2023). Le tableau 9.2 les résume dans les termes de ce livre.

**Tableau 9.2** — Les quatre messages de données d'orbite du CCSDS et leur usage opérationnel.

| Message | Contenu | Usage habituel en exploitation |
|---|---|---|
| Message de paramètres d'orbite (OPM) | Un seul vecteur d'état à une date, éventuellement avec covariance et manœuvres prévues | Transmettre un état à une autre agence ou à un lanceur ; décrire une poussée prévue |
| Message d'éléments orbitaux moyens (OMM) | Éléments moyens pour un modèle nommé (par exemple SGP4) | Diffuser et recevoir des orbites de type catalogue ; le remplaçant moderne des TLE |
| Message d'éphémérides d'orbite (OEM) | Une série temporelle d'états, éventuellement avec covariance | Partager les éphémérides prédites avec les services de criblage et les stations |
| Message orbital complet (OCM) | Une combinaison souple d'états, de covariance, de manœuvres et de propriétés physiques | Échanges détaillés entre opérateurs et services de trafic spatial |

*[Source : CCSDS 502.0-B-3, Orbit Data Messages, Issue 3, April 2023 ; CelesTrak, « A New Way to Obtain GP Data (aka TLEs) », T. S. Kelso, 2020, mis à jour en 2025]*
*[URL : https://celestrak.org/NORAD/documentation/gp-data-formats.php]*

### 9.2.3 D'où vient l'orbite

Une équipe d'exploitation dispose de trois sources de connaissance de l'orbite, qu'elle utilise ensemble.

- **Le catalogue public.** Peu après le lancement, le réseau de surveillance spatiale catalogue le satellite et publie des jeux d'éléments. Ils sont gratuits et ne demandent aucun effort à l'opérateur, mais ils arrivent avec retard, peuvent être confondus pendant les premiers jours avec d'autres objets du même lancement, et ne disent rien des manœuvres avant qu'elles aient eu lieu.
- **La poursuite au sol.** Mesures de distance et de Doppler des stations de l'opérateur, ajustées par un processus de détermination d'orbite. Précise et sous le contrôle de l'opérateur, elle exige toutefois des passages de poursuite et une capacité de détermination d'orbite.
- **La navigation à bord.** Un récepteur GPS fournit directement la position et la vitesse. EOSAT-1 en porte un, et sa fiche de détermination d'orbite initiale (LEOP-003) est la dernière fiche de la LEOP : elle vérifie que la solution de navigation GPS est transmise au sol avec un point tridimensionnel, compare l'orbite mesurée à la prédiction du lanceur, distribue les éléments affinés à la dynamique du vol et aux stations sol, puis déclare la fin de la LEOP.

Pendant les premiers passages après la séparation, les éléments prédits par le lanceur sont tout ce dont dispose l'équipe. Le chapitre 14 décrit comment une équipe acquiert un satellite dont l'orbite est incertaine ; pour la dynamique du vol, la première solution d'orbite issue de mesures réelles est un jalon, après lequel chaque prédiction s'améliore.

### 9.2.4 La détermination d'orbite au niveau de l'exploitation

La détermination d'orbite ajuste une orbite modèle à des mesures et fournit à la fois la meilleure estimation et son incertitude, en général sous la forme d'une covariance. L'analyse sous-jacente est le sujet de *Space Situational Awareness Analysis*. À la console, l'équipe doit vérifier quatre points pour toute solution d'orbite qu'on lui remet :

1. **Date et âge.** À quelle date la solution était-elle valide, et jusqu'où l'utilise-t-on dans le futur ?
2. **Résidus.** L'ajustement concorde-t-il avec les mesures, ou certaines mesures s'en écartent-elles de plus que leur bruit ?
3. **Covariance.** Quelle est l'incertitude sur la position, en particulier le long de la trace, où elle croît le plus vite ?
4. **Manœuvres.** La solution inclut-elle toutes les poussées effectuées depuis la précédente, et la prédiction inclut-elle toutes les poussées prévues ?

Une solution qui échoue à l'un de ces contrôles ne doit pas servir à caler un vidage, une poussée ou une décision de conjonction.

---

## 9.3 Prédiction des passages et des éclipses

### 9.3.1 Passages

Une prédiction de passages propage l'orbite, calcule à petits pas de temps l'élévation du satellite au-dessus de l'horizon de chaque station, et indique quand il franchit le masque d'élévation de la station. Pour chaque passage, le produit donne l'AOS, l'instant de plus courte distance, la LOS, l'élévation maximale, le profil d'azimut pour le pointage de l'antenne, ainsi que la distance et la vitesse radiale, à partir desquelles la station calcule sa correction Doppler.

Les cinq stations d'EOSAT-1 utilisent toutes un masque de 5°. Sur 48 heures à partir de la date de mission, le propagateur donne 103 passages, soit 51,5 par jour, d'une durée moyenne de 7,5 minutes, le plus long durant 9,5 minutes (chapitre 8, tableau 8.1). Sur le passage le plus haut de cette fenêtre, au-dessus du Svalbard avec une élévation maximale de 85°, la distance oblique va de 514 km au zénith à environ 2100 km au masque, et la vitesse radiale culmine à environ 7,1 km/s. Sur la liaison descendante d'EOSAT-1 à 2200 MHz, cela représente un décalage Doppler allant jusqu'à environ ±52 kHz, et environ ±48 kHz sur la liaison montante à 2025 MHz. La station doit le suivre ; le chapitre 10 traite ce point au niveau de l'exploitation et *Signals from Orbit* (signaux venus de l’orbite) en explique la physique.

### 9.3.2 Comment les prédictions se périment

L'erreur sur l'heure prédite d'un passage croît avec l'âge de la solution d'orbite, surtout le long de la trace, car une petite erreur sur la période de l'orbite s'accumule à chaque révolution. La traînée atmosphérique à 513 km, qui varie avec l'activité solaire, est le principal effet non modélisé pour EOSAT-1. Une manœuvre en est la version délibérée.

La règle opérationnelle consiste à fixer un âge maximal de la prédiction pour chaque usage et à l'inscrire dans les procédures. Les fiches d'EOSAT-1 le font : la fiche de début de passage (NOM-001) exige une prédiction de trajectoire de moins de 4 heures, et la fiche d'absence de télémesure en début de passage (CTG-019) exige que la prédiction d'orbite ait été propagée dans les 6 dernières heures, car une prédiction périmée est l'une des premières causes, côté sol, d'un passage muet.

Une manœuvre montre à quelle vitesse les passages se déplacent. Un incrément de vitesse prograde de 1 m/s relève le demi-grand axe d'EOSAT-1 d'environ 1,8 km. La période plus longue fait arriver le satellite environ 2,2 s plus tard à chaque révolution, de sorte qu'au bout de 24 heures il atteint un point donné environ 34 s après l'heure annoncée par l'ancienne prédiction. Pour un passage de 7 minutes avec un vidage à haut débit daté d'après l'ancienne prédiction, 34 s comptent, et au bout de plusieurs jours elles comptent énormément. Après chaque poussée, la dynamique du vol doit livrer une nouvelle orbite, et la planification doit recaler tout ce qui en dépend.

### 9.3.3 Éclipses

Les prédictions d'éclipses utilisent la même propagation d'orbite et un modèle de l'ombre de la Terre. Le segment sol d'EOSAT-1 utilise partout un seul modèle d'ombre, une ombre et une pénombre coniques avec une Terre sphérique et un disque solaire de taille finie, afin que le simulateur, le planificateur et le système de contrôle ne puissent pas être en désaccord sur l'instant d'entrée en éclipse.

Le jour de la date de référence, EOSAT-1 connaît 15 éclipses d'environ 33,6 minutes chacune, soit une fraction d'éclipse de 0,355. Sur une année, l'analyse de puissance du simulateur trouve un angle bêta (l'angle entre le plan de l'orbite et la direction du Soleil) compris entre 20,8° et 31,2° en valeur absolue et une fraction d'éclipse comprise entre 0,351 et 0,372. Une orbite aube-crépuscule aurait de longues saisons sans éclipse, mais l'orbite de milieu de matinée d'EOSAT-1 a des éclipses à chaque orbite, toute l'année ; la fiche de transition d'éclipse (NOM-010) est donc une fiche nominale, exécutée en routine, et Puissance et thermique veut les heures d'éclipse dans chaque produit quotidien.

<!-- FIG: Pass and eclipse geometry over one EOSAT-1 orbit. Polar ground-track map (north polar view) showing one revolution, the five stations with their 5° visibility circles, the sunlit and eclipse portions of the track (eclipse shaded), and annotations for AOS/LOS at Svalbard and Inuvik. Inset: elevation vs time for the Svalbard pass with the 5° mask and 10° high-rate gate. Data source: scripts/D3_calc.py propagation of orbit.yaml TLE at the t0 epoch; stations from orbit.yaml. House style. -->

![Figure 9.1](figures/out/fig_b2_09_1_pass_eclipse_polar.png)

**Figure 9.1** — Géométrie des passages et des éclipses sur une révolution d'EOSAT-1, vue au-dessus du pôle Nord (à gauche) et du pôle Sud (à droite). Les cercles de visibilité des stations, pour un masque de 5°, se chevauchent aux hautes latitudes, ce qui explique que le réseau de cinq stations offre 51 passages par jour. L'arc d'éclipse traverse l'hémisphère sud du côté nuit ; l'encadré montre le profil d'élévation d'un passage au Svalbard avec le masque de 5° et le seuil haut débit de 10°.

---

## 9.4 Produits d'attitude

La dynamique du vol prédit aussi vers où pointera le satellite et ce qu'il verra depuis cette attitude. Sur un petit satellite, une grande partie de ce travail est faite à bord par le logiciel de contrôle d'attitude ; le rôle du sol est de planifier, de prédire et de vérifier.

Les produits d'attitude qu'utilise une équipe d'exploitation sont les suivants :

- **Le plan d'attitude** : la suite des modes d'attitude et des cibles de pointage qu'exige le plan (pointage Terre nominal, pointage fin pour la prise de vue, maintien inertiel pour une poussée rétrograde, pointage Soleil en mode survie), avec les basculements entre eux.
- **Les prédictions d'exclusion des senseurs** : les instants où le Soleil, la Lune ou le limbe terrestre entreront dans le champ de vue d'un senseur stellaire. Un senseur stellaire aveuglé dégrade la solution d'attitude, et une acquisition d'image ou un étalonnage des gyromètres programmé pendant une fenêtre d'aveuglement sera refusé ou dégradé. EOSAT-1 porte deux senseurs stellaires, tous deux sur la face zénith, l'un incliné de 45° pour qu'au moins un soit en général dégagé.
- **Les prédictions de moment cinétique** : la vitesse à laquelle les roues de réaction accumulent du moment cinétique sous l'effet des couples d'environnement dans l'attitude prévue, et donc le moment où une désaturation est nécessaire. EOSAT-1 se désature avec ses magnétocoupleurs ; l'activité est réservée pour 30 minutes avec une temporisation bord de 60 minutes, et elle ne peut pas s'exécuter en pointage fin ni pendant une prise de vue (chapitre 8).
- **La restitution d'attitude** : après coup, l'historique d'attitude reconstitué à partir de la télémesure, qui sert à vérifier la précision de pointage et à géolocaliser les images.

La norme CCSDS 504.0-B-2, *Attitude Data Messages* (Issue 2, janvier 2024), définit des formats normalisés pour échanger l'attitude : un message de paramètres pour un état d'attitude unique, un message d'éphémérides pour une série temporelle et un message complet pour des échanges plus riches. Une petite mission échange rarement des données d'attitude hors de sa propre équipe, mais une mission qui partage des images pour la géolocalisation, ou qui se coordonne avec un autre satellite, le fera.

---

## 9.5 Les manœuvres au niveau de l'exploitation

### 9.5.1 La propulsion d'EOSAT-1

EOSAT-1 porte un propulseur ionique à grilles à iode de la classe NPT30-I2 : 0,378 kg d'iode stocké à l'état solide, une poussée de 0,80 mN à 60 W et une impulsion spécifique de conception de 1165 s. Pour un satellite de 12,0 kg à sec, l'équation de Tsiolkovski donne

$$\Delta v = I_{\text{sp}}\, g_0 \ln\frac{m_\text{dry} + m_\text{prop}}{m_\text{dry}}$$

soit environ 354 m/s sur la pleine charge, contre les 65,8 m/s dont la mission a besoin. Les limites sont ailleurs : la durée de poussée (environ 283 h sur 1500 h nominales), le nombre d'allumages (environ 848) et la puissance de jour, car chaque arc tire 60 W. Le chapitre 2 décrit le propulseur du point de vue de l'opérateur.

L'ergol est consommé par trois types de manœuvres :

- **Le maintien de l'orbite** : de petites poussées progrades pour compenser l'altitude perdue par traînée ;
- **L'évitement de collision** : de petites poussées pour modifier l'heure d'arrivée à un rapprochement prédit (§9.6) ;
- **Le retrait de service** : les arcs de fin de vie qui abaissent l'orbite pour qu'elle décroisse dans les délais (chapitre 19).

Le retrait de service est obligatoire, et son incrément de vitesse, ses heures de poussée et ses allumages sont réservés dès le premier jour. La fiche de préparation des manœuvres d'EOSAT-1 (NOM-004) traite l'incrément de vitesse restant comme un bilan de sécurité plutôt que comme une jauge de carburant : chaque poussée de routine consomme une marge dont l'évitement de collision et le retrait de service pourraient avoir besoin plus tard, et la fiche fixe un plancher en dessous duquel les poussées de routine sont refusées. Seule une menace de conjonction crédible peut être autorisée à entamer la réserve, et seulement sur décision du directeur de vol.

### 9.5.2 Du besoin à la poussée

Une manœuvre est une chaîne de fiches dont chaque maillon a un responsable clairement désigné.

1. **Conception (Dynamique du vol).** Calculer l'incrément de vitesse, la direction et la date de la poussée, la durée de poussée prédite, ainsi que l'orbite et les heures de passage prédites après la poussée. Pour compenser la traînée, le demi-grand axe perdu depuis la dernière poussée est rétabli à raison d'environ 1,8 km par m/s. À 0,80 mN, 1 m/s demande environ 4,3 h de poussée sur EOSAT-1 ; une manœuvre est donc une suite d'arcs de 20 minutes de 0,078 m/s, un par orbite. Une poussée opposée au sens du déplacement exige un lacet de 180°, car le propulseur pointe selon un seul axe du satellite.
2. **Bilan de santé (Propulsion).** Température du réservoir, masse d'iode, états des neutraliseurs, état des inhibitions et incrément de vitesse restant. Tout défaut arrête la chaîne et appelle la fiche d'anomalie de propulsion (CTG-028).
3. **Autorisation (directeur de vol).** Le vecteur de manœuvre et le passage d'exécution sont approuvés ; les activités incompatibles sont retirées du plan ; la puissance est vérifiée.
4. **Envoi.** Les paramètres de la poussée et les commandes d'armement et d'exécution sont chargés sous forme de télécommandes datées, ou exécutés en direct pendant un passage. La séquence d'armement d'EOSAT-1 a une fenêtre de 300 s : la commande d'armement doit suivre la préparation de la poussée dans ce délai.
5. **Exécution (NOM-013).** Le réservoir d'iode est chauffé pendant environ 12 minutes jusqu'à au moins 80 °C, puis confié à son thermostat ; le contrôle d'attitude est placé dans un mode compatible avec la poussée ; l'arc s'allume (60 s) et pousse ; le satellite se désarme et le réchauffeur du réservoir est coupé, car un réservoir chaud perd de la vapeur d'iode.
6. **Détermination d'orbite après la poussée.** Nouvelles données de poursuite ou GPS, nouvelle solution d'orbite, nouvelles prédictions de passages et d'éclipses, et comparaison de l'incrément de vitesse obtenu avec le plan. Cette étape est obligatoire même si la poussée a été abandonnée, car une poussée partielle a tout de même modifié l'orbite.

### 9.5.3 Verrouillages et abandons

Un satellite capable de modifier sa propre orbite se protège contre une modification erronée. La propulsion d'EOSAT-1 ne s'arme que si toutes les conditions suivantes sont réunies : réservoir d'iode entre 80 et 110 °C ; au moins 19 g d'iode ; un neutraliseur sain sélectionné ; contrôle d'attitude en mode nominal, pointage fin ou inertiel avec une erreur d'attitude d'au plus 2° ; état de charge de la batterie d'au moins 45 % ; phase de mission nominale ou ultérieure ; et satellite au soleil. Pendant l'arc, elle est abandonnée si l'erreur d'attitude dépasse 2°, si le réservoir tombe sous 75 °C ou dépasse 110 °C, si le satellite entre en éclipse, si le neutraliseur sélectionné tombe en panne ou si l'arc dépasse 1800 s.

Pour le planificateur, ces verrouillages deviennent des contraintes : l'arc entier doit avoir lieu de jour, tout comme le début de l'activité, car environ 12 minutes de chauffe, une minute d'allumage et un arc de 20 minutes occupent 33 minutes d'une période éclairée d'environ 61 minutes. La configuration de planification d'EOSAT-1 consigne précisément cette défaillance : une manœuvre dont l'activité commençait de jour mais dont la poussée tombait en éclipse a été refusée à l'armement.

---

## 9.6 Criblage des conjonctions et réponse

Une conjonction est un rapprochement prédit entre le satellite de l'opérateur et un autre objet catalogué. L'orbite basse est encombrée de satellites actifs, d'étages usagés et de débris, et l'opérateur d'un satellite en orbite basse doit s'attendre à recevoir régulièrement des alertes. Cette section traite de la réponse de l'opérateur. Le calcul du risque est le sujet de *Space Situational Awareness Analysis*.

### 9.6.1 Qui effectue le criblage

Peu d'opérateurs criblent eux-mêmes leur satellite par rapport à l'ensemble du catalogue. Le criblage est effectué par un service qui détient le catalogue, compare la trajectoire prédite de chaque objet avec celle de l'opérateur, et émet une alerte lorsque deux objets doivent passer à l'intérieur d'un volume de criblage.

Pour la plupart des opérateurs, ce service a été la United States Space Force : le 18th Space Defense Squadron tient le catalogue et le 19th Space Defense Squadron effectue l'évaluation des conjonctions, en publiant des messages de données de conjonction à l'intention des opérateurs qui ont un compte sur space-track.org. Le manuel de la NASA sur l'évaluation des conjonctions décrit ce dispositif et en souligne une limite importante : le service de criblage notifie les rapprochements prédits ; l'évaluation du risque et la décision d'agir restent au propriétaire ou à l'opérateur, ou à un tiers que l'opérateur mandate.

Au moment de la rédaction (fin 2026), l'Office of Space Commerce des États-Unis met en place un service civil, le Traffic Coordination System for Space (TraCSS), destiné à reprendre les services de sécurité de base pour les opérateurs civils et commerciaux. L'enregistrement des opérateurs a ouvert en mai 2026, et l'Office indique que space-track.org ne sera pas arrêté. Il existe aussi des services de criblage commerciaux. Une nouvelle mission doit vérifier quel service la couvre, s'enregistrer tôt et fournir ses éphémérides.

*[Source : NASA, Spacecraft Conjunction Assessment and Collision Avoidance Best Practices Handbook, NASA/SP-20205011318/REV2-VOL1, August 2026, §2–§4 ; Office of Space Commerce, « TraCSS Frequently Asked Questions »]*
*[URL : https://ntrs.nasa.gov/citations/20260000453]*

### 9.6.2 Contenu d'un message de données de conjonction

Le message de données de conjonction (CDM) est normalisé par la norme CCSDS 508.0-B-1 (juin 2013, avec des rectificatifs techniques jusqu'en octobre 2021). Dans les termes de ce livre, un CDM contient :

- l'instant de plus courte distance (TCA) ;
- la distance de passage prédite, ainsi que la position et la vitesse relatives des deux objets au TCA ;
- pour chaque objet : son identité, la manière dont son orbite a été déterminée, son état au TCA et la covariance de cet état ;
- éventuellement, une probabilité de collision et la méthode utilisée pour la calculer.

Un CDM est une prédiction établie à partir de deux solutions d'orbite, chacune avec sa propre incertitude, et il sera mis à jour à mesure que de nouvelles données de poursuite arrivent. Une suite de CDM pour le même événement est plus informative que n'importe lequel d'entre eux pris isolément.

*[Source : CCSDS 508.0-B-1, Conjunction Data Message, June 2013, with Technical Corrigendum 2, October 2021]*
*[URL : https://ccsds.org/publications/bluebooks/entry/3064/]*

### 9.6.3 Le processus de réponse

<!-- FIG: Conjunction response decision flow. Start: CDM received (screening service). Triage: is the event credible and inside the review horizon? (secondary object, TCA, miss distance, data quality). Track: subscribe to updates; Pc and miss distance trend across successive CDMs. Assess: Pc vs threshold (1E-4 shown as an example), covariance realism, own-orbit freshness, planned manoeuvres included? Decision box at the manoeuvre commitment point: below threshold → monitor to TCA; above threshold → design avoidance options → screen each option (no new conjunction) → Flight Director decision (with mission manager) → coordinate with the other operator if active → upload and execute (NOM-004/NOM-013) → post-burn OD → share new ephemeris → close the event. Side note "lead time < 1 orbit: a CAM is no longer effective for EOSAT-1". Data source: NASA CA Handbook Rev. 2 Vol. 1 §6.3–6.4; EOSAT-1 NOM-004 deviations. House style. -->

![Figure 9.2](figures/out/fig_b2_09_2_conjunction_flow.png)

**Figure 9.2** — Processus de réponse à une conjonction. Un message de données de conjonction est trié, suivi au fil de ses mises à jour et évalué par rapport à un seuil de décision. Au point d'engagement de la manœuvre, l'équipe soit poursuit la surveillance, soit conçoit des options d'évitement, les fait cribler, décide, se coordonne, exécute et partage les nouvelles éphémérides.

La figure 9.2 présente la réponse sous forme de logigramme. Ses étapes sont les suivantes :

1. **Tri.** L'événement est-il crédible, et à quelle échéance se situe le TCA ? Un événement à une semaine avec une grande distance de passage est consigné et surveillé ; un événement à un jour avec une faible distance de passage et un objet secondaire bien déterminé demande une attention immédiate.
2. **Suivi.** Suivre les mises à jour. La distance de passage diminue-t-elle ou augmente-t-elle ? La probabilité de collision augmente-t-elle à mesure que la covariance se resserre avec les nouvelles données de poursuite, ou diminue-t-elle ?
3. **Évaluation.** Comparer le risque au seuil de la mission. Vérifier la qualité des données d'entrée : l'orbite de l'opérateur est-elle à jour, et les éphémérides du satellite détenues par le service de criblage incluent-elles les manœuvres prévues ? La covariance de l'objet secondaire est-elle réaliste ?
4. **Décision.** Au **point d'engagement de la manœuvre**, dernier instant auquel une décision laisse encore le temps de préparer, faire cribler, envoyer et exécuter une manœuvre d'évitement, l'équipe s'engage soit à manœuvrer, soit à accepter le risque.
5. **Préparation et criblage.** Concevoir une ou plusieurs options d'évitement et faire cribler chacune, car une manœuvre d'évitement ne doit pas créer un nouveau rapprochement avec un troisième objet.
6. **Coordination.** Si l'autre objet est un satellite actif et manœuvrant, contacter son opérateur, afin que les deux ne manœuvrent pas, ou ne restent pas immobiles tous les deux, sur la même hypothèse.
7. **Exécution et vérification.** Exécuter la manœuvre, déterminer la nouvelle orbite, la transmettre au service de criblage et clore l'événement lorsque le nouveau criblage confirme que le risque a disparu.

### 9.6.4 Seuils de décision dans la pratique publique

Les opérateurs fixent leurs propres seuils. Deux exemples publics montrent le point de référence commun.

Le manuel de la NASA recommande d'engager une atténuation lorsque la probabilité de collision dépasse 1 sur 10 000 (1 × 10⁻⁴), note que certains opérateurs choisissent une valeur plus prudente comme 1 × 10⁻⁵, et recommande qu'une manœuvre d'atténuation réduise la probabilité d'au moins 1,5 ordre de grandeur, soit à environ 3 × 10⁻⁶ ou moins pour un seuil de 10⁻⁴. Il recommande aussi que les opérateurs partagent leurs éphémérides prédites, manœuvres prévues comprises, avec le service de criblage, et qu'ils fassent cribler une manœuvre prévue avant de l'exécuter.

L'ESA a décrit publiquement sa pratique en 2019, lorsque son satellite d'observation de la Terre Aeolus a effectué une manœuvre d'évitement en raison d'un rapprochement prédit avec un satellite Starlink nouvellement lancé. Le seuil de l'ESA était une probabilité de collision supérieure à 1 sur 10 000. La probabilité l'a franchi plusieurs jours avant l'événement, puis est montée à environ 1 sur 1000. L'ESA a décidé environ un jour avant le rapprochement prédit et a relevé l'orbite d'Aeolus d'environ 350 m par des poussées effectuées une demi-orbite avant l'instant de plus courte distance. L'ESA avait contacté l'autre opérateur plusieurs jours plus tôt ; son responsable de la sécurité spatiale a qualifié cette coordination par courriel de processus archaïque et a appelé à des décisions automatisées et coordonnées.

*[Source : NASA CA Handbook Rev. 2 Vol. 1 (2026) §6.3–§6.4 ; ESA, « ESA spacecraft dodges large constellation », 2019]*
*[URL : https://www.esa.int/Space_Safety/ESA_spacecraft_dodges_large_constellation]*

**Tableau 9.3** — Décisions et détenteurs des décisions dans la réponse aux conjonctions pour une petite mission comme EOSAT-1 (répartition recommandée par ce livre ; le chapitre 4 donne la matrice des autorités).

| Décision | Détenteur | Conseillé par |
|---|---|---|
| Cet événement est-il crédible et mérite-t-il un suivi ? | Dynamique du vol | Données du service de criblage |
| Le risque dépasse-t-il le seuil de la mission ? | Dynamique du vol | Analyste SSA ou service externe, s'il est mandaté |
| S'engager à manœuvrer, ou accepter le risque | Directeur de vol | Dynamique du vol, Propulsion ; responsable de mission pour l'impact sur la mission |
| Quelle option d'évitement retenir | Directeur de vol | Dynamique du vol (géométrie, résultat du criblage), Propulsion (santé, réserve), Planification (impact) |
| Consommer l'ergol de réserve sous le plancher de routine | Directeur de vol, le responsable de mission étant informé | Propulsion |
| Contacter l'autre opérateur | Responsable de mission ou directeur de vol | Dynamique du vol |

Le seuil lui-même est une décision de niveau mission, fixée avant le lancement et consignée dans le plan d'exploitation, afin que personne n'ait à le choisir pendant un événement.

### 9.6.5 Dimensionner une manœuvre d'évitement pour EOSAT-1

Pour un petit satellite doté d'un propulseur faible, l'évitement le plus efficace est en général une petite modification le long de la trace effectuée plusieurs orbites à l'avance. Un petit incrément de vitesse prograde ou rétrograde modifie la période orbitale, et le déplacement le long de la trace qu'il produit croît à peu près linéairement avec le temps, à environ trois fois l'incrément de vitesse multiplié par le temps écoulé. Pour EOSAT-1 :

- une séparation de 500 m le long de la trace au TCA exige environ 29 mm/s une orbite à l'avance, 15 mm/s deux orbites à l'avance et 10 mm/s trois orbites à l'avance ;
- un arc de 0,05 m/s, soit environ 13 minutes de poussée, donne environ 0,85 km une orbite à l'avance et 2,5 km trois orbites à l'avance.

Ces incréments de vitesse sont infimes au regard du bilan d'iode. La contrainte déterminante est le temps. Avant l'arc, EOSAT-1 a besoin d'environ 12 minutes de chauffe du réservoir, puis d'environ 26 minutes de poussée pour 0,1 m/s, le tout au soleil, d'une attitude compatible avec la poussée et, en pratique, d'un passage pour envoyer et vérifier ; la fiche de préparation des manœuvres indique donc qu'un préavis de moins d'une orbite rend une manœuvre d'évitement inefficace, et que l'équipe doit alors chercher une meilleure solution avec le service de criblage plutôt que tenter un arc tardif. La décision doit être prise assez tôt pour être utile, ce qui signifie que les alertes de conjonction sont lues tous les jours, week-ends compris.

### 9.6.6 Satellites non manœuvrants

Beaucoup de CubeSats ne peuvent pas manœuvrer. Leurs opérateurs ont tout de même des obligations : tenir à jour auprès du service de criblage leur orbite et leurs coordonnées, signaler le satellite comme non manœuvrant pour que l'autre partie sache à qui il revient d'agir, et se coordonner avec l'autre opérateur lorsqu'une alerte arrive. Le manuel de la NASA note aussi que les objets en orbite basse doivent être assez grands, ou porter assez d'aides, pour être suivis de façon fiable. Certaines missions modifient leur attitude pour faire varier la traînée sur plusieurs jours, mais c'est un outil lent et incertain, qui ne peut pas remplacer la propulsion.

---

## Synthèse

| Thème | À retenir |
|---|---|
| Produits | Orbite, éphémérides, passages, éclipses, occasions de prise de vue, plan d'attitude, plans de manœuvre, évaluations de conjonction ; chaque produit a une date de référence et une précision |
| Formats d'orbite | Les éléments moyens d'un TLE n'appartiennent qu'à SGP4 ; l'ODM du CCSDS (502.0-B-3) définit l'OPM, l'OMM, l'OEM et l'OCM ; l'OMM remplace les TLE |
| Orbite d'EOSAT-1 | 15,24 rév./jour, 94,5 min, 97,39°, LTAN vers 10:00, 503–530 km (moyenne 513 km) |
| Péremption | Les erreurs croissent le long de la trace ; les procédures fixent l'âge maximal des prédictions (4 h pour le début de passage, 6 h dans CTG-019) ; +1 m/s décale les passages de 34 s au bout de 24 h |
| Éclipses | Un seul modèle d'ombre partout ; 15 éclipses par jour d'environ 34 min ; fraction de 0,351 à 0,372 sur l'année |
| Attitude | Plan, fenêtres d'aveuglement des senseurs, prédictions de moment cinétique, restitution ; ADM 504.0-B-2 |
| Manœuvres | Environ 354 m/s sur la pleine charge d'iode contre 65,8 m/s nécessaires ; heures de poussée, allumages et puissance de jour sont limitants ; réserve de retrait de service protégée ; conception → santé → autorisation → envoi → exécution → OD après la poussée ; les verrouillages deviennent des contraintes de planification |
| Conjonctions | Le service de criblage notifie ; l'opérateur évalue et décide ; la NASA et l'ESA utilisent 1 × 10⁻⁴ comme seuil d'atténuation ; décider au point d'engagement ; faire cribler la manœuvre ; se coordonner |
| CAM d'EOSAT-1 | 10 à 30 mm/s suffisent pour 500 m d'une à trois orbites à l'avance ; le temps limite davantage que l'iode, et 0,05 m/s représente un arc de 13 minutes ; moins d'une orbite, c'est trop tard |

---

## Exercices

1. **Choix du format.** Pour chacun des cas suivants, choisissez TLE/OMM, OEM, OPM ou OCM et justifiez : (a) le service de criblage a besoin de la trajectoire prédite d'EOSAT-1 pour les sept prochains jours, poussée prévue comprise ; (b) une station sol a besoin des données de pointage pour les passages de demain ; (c) le lanceur livre l'état d'injection ; (d) un amateur veut suivre EOSAT-1.

2. **Mauvais propagateur.** Un étudiant propage le TLE d'EOSAT-1 avec un propagateur numérique, en traitant ses éléments comme osculateurs, et trouve un jour plus tard un AOS prédit au Svalbard décalé de 40 s par rapport à la prédiction de la station. Expliquez la cause probable et comment la mettre en évidence.

3. **Décalage des passages.** À l'aide du résultat du §9.3.2, estimez de combien un vidage prévu, daté d'après la prédiction antérieure à la poussée, est décalé (a) 12 heures et (b) trois jours après une poussée prograde de 0,3 m/s. À partir de quand sort-il d'une activité de vidage de 360 s centrée dans un arc à forte élévation de 410 s ?

4. **Produit d'éclipses.** La console Puissance et thermique demande « les éclipses de demain ». Énumérez les champs que vous livreriez, indiquez le modèle d'ombre et ses hypothèses, et expliquez pourquoi ne livrer que les heures d'ombre pourrait induire en erreur la planification des réchauffeurs de la batterie.

5. **Bilan de vitesse.** À l'aide de l'équation de Tsiolkovski et des valeurs du §9.5.1, calculez l'incrément de vitesse d'EOSAT-1 pour une charge d'iode de 0,30 kg au lieu de 0,378 kg. L'incrément de vitesse limite-t-il encore la mission ? Quelles ressources la limitent, et comment le plan d'exploitation doit-il les suivre ?

6. **Chaîne de manœuvre.** Écrivez la suite des fiches, des responsables et des points d'attente pour une poussée de compensation de traînée de 0,5 m/s sur EOSAT-1, en partant de la tendance de dynamique du vol qui montre que le demi-grand axe a diminué de 0,9 km. Incluez les étapes postérieures à la poussée et les produits qui doivent être réémis.

7. **Tri des CDM.** Vous recevez en deux jours trois CDM pour le même événement, avec un TCA le jour 3 à 14:20 UTC : (1) distance de passage 1,2 km, probabilité 2 × 10⁻⁶ ; (2) 0,6 km, 3 × 10⁻⁵ ; (3) 0,35 km, 1,5 × 10⁻⁴. Décrivez ce que vous faites après chaque message, déterminez votre point d'engagement de la manœuvre compte tenu des contraintes d'EOSAT-1, et indiquez la décision et qui la prend.

8. **Options d'évitement.** Pour le CDM (3) de l'exercice 7, proposez deux options d'évitement pour EOSAT-1 (direction, amplitude, date) à l'aide du §9.6.5, et énumérez les contrôles que chacune doit réussir avant exécution. Laquelle préféreriez-vous si la poussée de la seconde option tombe en éclipse ?

9. **Cas non manœuvrant.** Un CubeSat 3U sans propulsion reçoit un CDM avec une probabilité de 5 × 10⁻⁴ face à un satellite actif et manœuvrant. Décrivez les obligations et les actions de l'opérateur, et les informations qu'il doit fournir à l'autre opérateur.

10. **Fixation du seuil.** Argumentez en faveur d'un seuil de probabilité de collision pour la mission EOSAT-1, en tenant compte de la référence publique de 10⁻⁴, de la réserve d'ergol, du temps nécessaire pour agir et du coût d'une fausse alerte. Consignez votre décision telle qu'elle figurerait dans le plan d'exploitation.

---

## Références

1. CCSDS, *Orbit Data Messages* (CCSDS 502.0-B-3), Recommended Standard (Blue Book), Issue 3, April 2023. [https://ccsds.org/publications/bluebooks/](https://ccsds.org/publications/bluebooks/)
2. CCSDS, *Attitude Data Messages* (CCSDS 504.0-B-2), Recommended Standard (Blue Book), Issue 2, January 2024. [https://ccsds.org/publications/bluebooks/](https://ccsds.org/publications/bluebooks/)
3. CCSDS, *Conjunction Data Message* (CCSDS 508.0-B-1), Recommended Standard (Blue Book), Issue 1, June 2013, including Technical Corrigendum 2 (October 2021). [https://ccsds.org/publications/bluebooks/entry/3064/](https://ccsds.org/publications/bluebooks/entry/3064/)
4. Krage, F. J. (ed.), *NASA Spacecraft Conjunction Assessment and Collision Avoidance Best Practices Handbook*, Volume 1 (NASA/SP-20205011318/REV2-VOL1), NASA, August 2026. [https://ntrs.nasa.gov/citations/20260000453](https://ntrs.nasa.gov/citations/20260000453)
5. ESA, « ESA spacecraft dodges large constellation » (article web), European Space Agency, September 2019. [https://www.esa.int/Space_Safety/ESA_spacecraft_dodges_large_constellation](https://www.esa.int/Space_Safety/ESA_spacecraft_dodges_large_constellation)
6. Vallado, D. A., Crawford, P., Hujsak, R. and Kelso, T. S., « Revisiting Spacetrack Report #3 », AIAA 2006-6753, AIAA/AAS Astrodynamics Specialist Conference, 2006. [https://celestrak.org/publications/AIAA/2006-6753/](https://celestrak.org/publications/AIAA/2006-6753/)
7. Kelso, T. S., « A New Way to Obtain GP Data (aka TLEs) », CelesTrak, 27 May 2020, updated 3 September 2025. [https://celestrak.org/NORAD/documentation/gp-data-formats.php](https://celestrak.org/NORAD/documentation/gp-data-formats.php)
8. Office of Space Commerce, « TraCSS Frequently Asked Questions », U.S. Department of Commerce (page web, consultée en novembre 2026). [https://space.commerce.gov/traffic-coordination-system-for-space-tracss/tracss-frequently-asked-questions/](https://space.commerce.gov/traffic-coordination-system-for-space-tracss/tracss-frequently-asked-questions/)
9. Newland, F., *Concurrent Spacecraft Design*, open textbook (CC BY 4.0), 2027, chapitres 7 et 17.
