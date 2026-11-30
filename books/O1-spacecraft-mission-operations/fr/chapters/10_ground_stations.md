# Chapitre 10 — Stations sol et réseaux

> **Lectures préalables conseillées.** ECSS-E-ST-70C (Ground systems and operations), article 5.6.2 (essais de disponibilité des stations sol et essais de flux de données) ; NASA, *State-of-the-Art of Small Spacecraft Technology*, chapitre 11, §11.3–§11.4 (licences de fréquences ; réseaux sol et station sol en tant que service). Ce chapitre s'appuie sur les composants de la station sol, la géométrie des contacts et le dimensionnement du réseau du chapitre 17 de *Conception concourante d'engins spatiaux*, ainsi que sur les prédictions de passages du chapitre 9. Il ne traite la liaison radio qu'au niveau de l'exploitation : ce qu'il faut choisir, ce qu'il faut lire sur un écran et ce qu'il faut faire quand la liaison défaille. La physique de la liaison, du récepteur et de la modulation relève du volume compagnon *Signals from Space* (signaux venus de l'espace).

La station sol est le point où la radio du satellite rencontre les ordinateurs de l'équipe d'exploitation, et, dans la plupart des missions, c'est la partie du système que l'équipe maîtrise le moins. Les stations appartiennent souvent à quelqu'un d'autre, sont partagées avec d'autres missions et sont pilotées par des automatismes à l'autre bout d'un réseau. Ce chapitre explique comment les passages sont réservés, comment une station est configurée pour chaque passage, comment une équipe travaille avec plusieurs stations et avec des réseaux commerciaux et bénévoles, et comment décider, quand un passage reste muet, si le défaut est au sol ou dans l'espace.

## Objectifs d'apprentissage

À la fin de ce chapitre, vous serez capable de :

1. Décrire le réseau sol d'EOSAT-1 et expliquer comment les priorités des stations et leurs temps de préparation déterminent la réservation des passages
2. Énumérer les éléments de la configuration d'une station pour un passage et expliquer comment chacun dépend du mode du satellite et de la géométrie du passage
3. Comparer, pour une petite mission, les réseaux sol en propre, commerciaux et bénévoles, y compris leurs conditions de licence et d'utilisation des données
4. Coordonner un passage faisant intervenir plusieurs stations en conservant une autorité de commande unique
5. Appliquer un tri structuré à un passage muet ou défaillant pour décider si le défaut se trouve dans le segment sol ou dans le satellite
6. Lire les indicateurs opérationnels de la liaison (états d'accrochage, puissance du signal, Eb/N0, marge de liaison, taux d'erreur binaire) et agir en conséquence

Les produits et services commerciaux sont cités dans ce chapitre à titre d'exemples représentatifs, sans aucune recommandation.

---

## 10.1 La station vue par l'opérateur

Pour chaque passage, une station sol doit pointer son antenne le long de la trajectoire prédite, recevoir et démoduler la liaison descendante, décoder les trames et transmettre les paquets au système de contrôle de mission, et, si le passage comporte une liaison montante, moduler et émettre les télécommandes. Elle doit aussi enregistrer ce qu'elle a reçu, rendre compte de son propre état de santé et mesurer la distance et le Doppler si la mission les utilise pour la détermination d'orbite.

L'équipe d'exploitation voit la station par deux canaux : les données de télémesure et de télécommande qui la traversent, et l'état de surveillance et de commande de la station, qui indique si son antenne, ses récepteurs, ses amplificateurs et son oscillateur de référence sont en bon état. Une bonne salle de contrôle montre les deux côte à côte, car un défaut de l'un ou de l'autre a le même aspect sur un écran de télémesure : rien n'arrive.

### 10.1.1 Le réseau d'EOSAT-1

EOSAT-1 utilise cinq stations en bande S situées à haute latitude (tableau 10.1). Les cinq sont des installations réelles, citées ici par leur emplacement public ; les diamètres d'antenne et les facteurs de mérite sont les valeurs de configuration du simulateur pour EOSAT-1 et ne proviennent pas des spécifications publiées par les exploitants. La liaison de routine du satellite est en bande S, avec la liaison montante à 2025 MHz et la liaison descendante à 2200 MHz ; il porte aussi un émetteur de balise UHF distinct à 437,5 MHz.

**Tableau 10.1** — Le réseau sol d'EOSAT-1 (configuration du simulateur au commit de référence ; statistiques de contact du chapitre 8, tableau 8.1).

| Station | Latitude | Antenne (m) | G/T (dB/K) | Masque d'élévation (°) | Priorité de planification | Passages par jour |
|---|---|---|---|---|---|---|
| Svalbard | 78,2° N | 11,3 | 21,5 | 5 | 100 (la plus haute) | 13,0 |
| Troll | 72,0° S | 7,3 | 18,5 | 5 | 90 | 11,0 |
| Inuvik | 68,3° N | 13,0 | 22,0 | 5 | 80 | 10,5 |
| O'Higgins | 63,3° S | 9,0 | 20,0 | 5 | 60 | 8,0 |
| Iqaluit | 63,7° N | 9,0 | 20,0 | 5 | 50 | 9,0 |

<!-- FIG: Station network map. Polar projections (north and south hemispheres side by side) showing the five EOSAT-1 stations with their 5° visibility footprints for a 513 km orbit, labelled with passes/day. Overlay one day of ground track (thin line). Mark the LEOP/commissioning pair (Iqaluit, Troll) distinctly. Data source: orbit.yaml station list and TLE; footprint radius from 5° mask at 513 km; pass counts from scripts/D3_calc.py. House style, greyscale-safe. -->

![Figure 10.1](figures/out/fig_b2_10_1_station_network.png)

**Figure 10.1** — Le réseau sol d'EOSAT-1. Zones de visibilité, pour un masque de 5°, des cinq stations, deux dans l'Arctique et le Nord canadien, une au Svalbard et deux en Antarctique, avec une journée de trace au sol. Comme l'orbite est polaire, chaque station de haute latitude voit le satellite à la plupart des révolutions.

Le réseau est situé à haute latitude par construction. Une orbite polaire traverse les deux régions polaires à chaque révolution : une station proche d'un pôle voit donc le satellite de nombreuses fois par jour, alors qu'une station équatoriale ne le voit que quelques fois. Le Svalbard, la plus septentrionale, a le plus de passages et la plus forte élévation maximale médiane, d'où sa priorité de planification la plus élevée. Les fiches de LEOP et de mise en service ne nomment que deux des cinq stations, Iqaluit et Troll, qui offrent 40 passages en 48 heures, alternativement au nord et au sud. L'exploitation courante utilise les cinq.

---

## 10.2 Réservation et programmation des stations

### 10.2.1 À qui appartient l'antenne

Une petite mission peut obtenir du temps de station de trois manières.

- **Stations en propre.** Une station d'université ou d'entreprise dédiée à la mission. Maîtrise complète et aucun conflit de réservation, mais une seule station offre peu de passages, et l'équipe doit l'exploiter et l'entretenir.
- **Réseaux d'agences ou institutionnels.** Des stations partagées dans le cadre d'accords, souvent avec des procédures de réservation formelles et des délais.
- **Réseaux commerciaux et station sol en tant que service.** Du temps d'antenne acheté au passage ou à la minute auprès d'un fournisseur disposant de stations dans le monde entier. L'état de l'art de la NASA sur les systèmes sol des petits engins spatiaux cite des réseaux commerciaux établis comme KSAT, SSC et SANSA, à côté de modèles de service comme AWS Ground Station, Leaf Space et ATLAS Space Operations, qui vendent du temps d'antenne sous forme de service géré, payé à l'usage.

La plupart des missions les combinent : une station en propre pour la commande de routine, un réseau commercial pour la liaison descendante supplémentaire et pour la LEOP, quand chaque passage compte.

*[Source : NASA, State-of-the-Art of Small Spacecraft Technology, édition 2026, chapitre 11, §11.4.1–§11.4.2]*
*[URL : https://www.nasa.gov/smallsat-institute/sst-soa/ground-data-systems-and-mission-operations]*

### 10.2.2 Intégration au réseau

Avant qu'une station puisse assurer un passage, le satellite doit y être intégré : la station a besoin des fréquences, de la modulation, du codage, des débits et de la polarisation du satellite ; le régulateur doit avoir autorisé la station à communiquer avec le satellite sur ces fréquences ; et la chaîne de données de bout en bout doit être testée. La documentation publique d'AWS décrit les étapes pour son service : collecte des données, validation technique, licence de spectre, puis intégration et essais. Les mêmes étapes s'appliquent, sous d'autres noms, à tout réseau. La licence de spectre est l'étape la plus lente, et elle doit commencer tôt dans le projet, bien avant le lancement.

*[Source : AWS Ground Station User Guide, « How AWS Ground Station works »]*
*[URL : https://docs.aws.amazon.com/ground-station/latest/ug/how-it-works.html]*

L'ECSS-E-ST-70C dit la même chose du point de vue de l'exploitation : la campagne de validation avant le lancement comprend des essais de disponibilité mission des stations sol et des essais de flux de données de chaque interface. Une station qui n'a jamais reçu une trame au format réel du satellite n'est pas prête, quelle que soit la qualité de son antenne.

### 10.2.3 Réservation

La réservation transforme les prédictions de passages en créneaux retenus. Les prédictions de passages de la dynamique du vol (chapitre 9) sont transmises au système de programmation de la station ou du réseau, qui attribue une antenne à chaque passage demandé. Un service commercial peut répondre en quelques minutes ; un réseau d'agence peut demander des jours ou des semaines. Dans les deux cas, la réservation reste une demande tant qu'elle n'est pas confirmée, et le plan ne doit pas dépendre d'un passage non encore confirmé.

Trois attributs de planification de chaque station déterminent la réservation.

- **Priorité.** Quand les passages de deux stations se chevauchent, le planificateur préfère la station la plus prioritaire. Le planificateur d'EOSAT-1 classe les stations selon leur nombre de passages et leur élévation maximale habituelle (tableau 10.1).
- **Temps de préparation et de libération.** Une station a besoin de temps avant l'AOS pour se configurer et pointer, et de temps après la LOS pour libérer l'antenne au profit de l'utilisateur suivant. Le planificateur d'EOSAT-1 réserve 60 s avant et 30 s après chaque passage. Deux passages consécutifs sur une même antenne pour deux satellites différents peuvent être impossibles même s'ils ne se chevauchent pas.
- **Capacités.** Bandes, capacité de liaison montante, débit maximal et élévation à partir de laquelle le haut débit peut être tenu. Le planificateur d'EOSAT-1 n'autorise les vidages à haut débit qu'au-dessus de 10° dans toutes les stations.

Une réservation a aussi un coût, en argent ou en bonne volonté. Une équipe qui réserve tous les passages et n'en utilise qu'un tiers se retrouvera en fin de file le jour où elle aura besoin d'un passage en urgence.

### 10.2.4 Après le passage

Un service commercial rend compte d'un état pour chaque contact terminé. La documentation d'AWS, par exemple, distingue un contact terminé sans erreur, un contact échoué à cause d'une erreur du service et un contact échoué à cause d'une erreur du client. L'équipe d'exploitation confronte chaque passage à ce compte rendu et à son propre rapport de passage (chapitre 11), et consigne la part de la station dans toute perte de données. Les performances d'une station sur plusieurs mois sont une tendance comme une autre.

---

## 10.3 Configurer une station pour un passage

### 10.3.1 Les éléments de configuration

**Tableau 10.2** — Éléments de la configuration d'une station pour un passage, et ce dont ils dépendent.

| Élément | Dépend de | Exemple EOSAT-1 |
|---|---|---|
| Pointage de l'antenne (poursuite sur programme à partir des prédictions, ou poursuite automatique sur le signal) | Prédiction d'orbite ; capacités de la station | Poursuite sur programme à partir d'une prédiction de moins de quelques heures |
| Fréquence descendante et correction Doppler | Fréquence du satellite ; vitesse radiale au cours du passage | 2200 MHz, Doppler jusqu'à environ ±52 kHz sur un passage haut |
| Fréquence montante et précompensation Doppler | Récepteur du satellite ; vitesse radiale | 2025 MHz, environ ±48 kHz |
| Polarisation | Antenne du satellite | Selon l'intégration |
| Modulation, codage et débit | Mode du satellite et palier de débit | Palier de survie à 1 kbit/s ; palier de routine à 16 kbit/s ; palier haut à 128 kbit/s pendant les vidages |
| Débit montant et puissance d'émission | Récepteur du satellite ; bilan de liaison | Liaison montante de télécommande à 4 kbit/s |
| Enregistrement | Politique de la mission | Enregistrer chaque passage, y compris ceux où aucune donnée n'est attendue |
| Mesure de distance (si utilisée) | Plan de détermination d'orbite | — |

La configuration est en général enregistrée sous forme de profil par mode du satellite : un profil LEOP, un profil mode survie, un profil de routine et un profil de vidage. AWS appelle son équivalent un *mission profile* et note qu'un même satellite peut en utiliser plusieurs pour différentes configurations d'exploitation. Le profil choisi pour un passage doit correspondre au mode dans lequel le satellite se trouvera, qui n'est pas toujours celui dans lequel il était au passage précédent.

### 10.3.2 Suivre l'échelle de débits

Le débit descendant d'EOSAT-1 change pendant un passage. Le satellite émet normalement au palier de routine de 16 kbit/s ; un vidage le porte à 128 kbit/s, et la fin du vidage le ramène au palier précédent. En mode survie ou sous chargeur d'amorçage, le satellite peut être au palier de 1 kbit/s. Le récepteur de la station doit suivre chaque changement, soit parce que la station détecte le nouveau débit, soit parce que le plan de passage lui demande de basculer à une heure prévue. Un changement de débit que le satellite effectue et que la station ne suit pas ressemble exactement à une panne de liaison.

Chaque palier gravi coûte de la marge de liaison, car l'énergie par bit diminue quand le débit augmente : environ 12 dB de 1 à 16 kbit/s et environ 10,5 dB de 16 à 128 kbit/s (9 dB du second palier sont dus au débit, 1,5 dB au codage plus faible du palier haut). Le palier haut est donc réservé à la partie du passage située au-dessus de 10°, où la distance est plus courte et la marge plus grande.

### 10.3.3 Le maintien de l'émetteur

L'émetteur en bande S d'EOSAT-1 reste allumé pendant 300 s après chaque télécommande acceptée par le satellite, et chaque nouvelle commande réarme ce maintien. Une première conséquence opérationnelle est qu'un passage qui commence sans signal peut n'avoir besoin que d'une commande pour réveiller l'émetteur ; la fiche d'absence de télémesure en début de passage (CTG-019) est construite autour de ce principe, de sorte que sa demande de télémesure de servitude envoyée en aveugle en début de fiche déclenche aussi l'émetteur. Une autre est qu'une longue activité dans un passage, comme un vidage de 330 s, doit continuer à envoyer des commandes à des intervalles inférieurs à 300 s. La séquence de vidage d'EOSAT-1 comprend un contrôle de liaison à mi-vidage précisément pour cette raison. Le maintien signifie aussi que l'émetteur n'est pas alimenté pendant la plus grande partie de l'orbite, ce qui économise la puissance et le spectre.

### 10.3.4 Station prête

Avant l'AOS, la personne qui tient la permanence station sol (le chapitre 4 la répartit sur les sept consoles) confirme sur la boucle que la station est configurée, pointée et en enregistrement, et que son état de surveillance et de commande n'indique aucun défaut. « Station prête » est une condition préalable de la fiche de début de passage (NOM-001), et un passage ne doit pas commencer sans elle. Si la station n'est pas prête, le directeur de vol décide d'attendre, de reporter le passage sur une autre station ou d'y renoncer.

---

## 10.4 Travailler avec plusieurs stations et réseaux

### 10.4.1 Passages simultanés et transfert

Avec cinq stations de haute latitude, les passages d'EOSAT-1 se chevauchent parfois : deux stations voient le satellite en même temps. Le chevauchement allonge le contact effectif et permet à une seconde station de vérifier si un problème vu par la première est local. Il soulève aussi deux questions auxquelles l'équipe doit répondre avant le passage.

- **Qui émet vers le satellite ?** Une seule station émet des télécommandes à un instant donné, et une seule source de commande est active dans la salle de contrôle. Le plan de passage désigne la station d'émission ; l'autre station ne fait que recevoir. Deux liaisons montantes simultanées peuvent se brouiller mutuellement, et deux sources de commande peuvent envoyer des commandes contradictoires.
- **Quand le transfert a-t-il lieu ?** Si le passage bascule d'une station à l'autre, le plan indique l'heure du transfert, normalement quand la seconde station est nettement au-dessus de son masque et accrochée, et la console TT&C confirme l'accrochage sur la nouvelle station avant que l'ancienne ne s'arrête.

### 10.4.2 Fusionner les données de plusieurs stations

Quand deux stations reçoivent la même liaison descendante, le système de contrôle reçoit deux fois les mêmes paquets ; quand un passage bascule de l'une à l'autre, des paquets proches du transfert peuvent manquer dans les deux flux. Le système sol doit fusionner les flux, éliminer les doublons d'après le compteur de séquence des paquets et l'heure, et consigner quels paquets viennent de quelle station. Le chapitre 11 explique comment l'archive traite ce point ; du côté de la station, l'identité de la station doit être conservée avec chaque paquet.

### 10.4.3 Normes de support croisé

Les agences se prêtent mutuellement assistance au moyen de normes de support croisé. Les services CCSDS Space Link Extension (SLE) permettent à un système de contrôle de mission de se connecter par réseau à la station d'une autre organisation et d'y recevoir ou d'y envoyer des données comme si la station était la sienne, sans modifier les systèmes internes de l'une ou l'autre partie. Le modèle de référence de ces services est publié sous la référence ISO 15396. Les grands réseaux commerciaux et les réseaux d'agences proposent le SLE ; beaucoup de services pour petits satellites proposent plutôt leurs propres interfaces. Une mission susceptible d'avoir besoin du soutien d'une agence en cas d'urgence doit vérifier, avant le lancement, si son système sol peut dialoguer avec les stations de cette agence.

*[Source : ISO 15396:2007, Space data and information transfer systems — Cross support reference model — Space link extension services]*

### 10.4.4 Réseaux bénévoles : SatNOGS

SatNOGS est un réseau ouvert et bénévole de stations sol, coordonné par la Libre Space Foundation. Des propriétaires de stations du monde entier exploitent de petites stations de réception, et toute personne disposant d'une station opérationnelle dans le réseau peut programmer des observations sur les autres. Les observations sont publiques, et les données sont diffusées sous licence Creative Commons Attribution – Partage dans les mêmes conditions (CC BY-SA 4.0).

Pour une petite mission, un réseau bénévole offre ce qu'aucune station isolée ne peut offrir : une réception depuis de nombreux endroits, y compris au-dessus des océans et de régions où la mission n'a pas de station, et une confirmation indépendante que le satellite émet. En LEOP, l'enregistrement de la balise par une station bénévole peut être la première preuve que le satellite est en vie.

Les conditions du réseau fixent ses limites.

- **Licences.** Le guide de SatNOGS destiné aux opérateurs de satellites indique que le réseau convient surtout aux missions éducatives, de recherche, sans but lucratif, expérimentales et amateurs. Une mission qui utilise des fréquences amateurs a besoin d'une coordination des fréquences par l'Union internationale des radioamateurs, demandée normalement par l'intermédiaire de l'association nationale de radioamateurs, ce qui, selon le guide, prend en général de six mois à un an. Une mission sur des fréquences non amateurs a besoin d'une licence de service spatial délivrée par son régulateur national et finalisée auprès de l'UIT.
- **Ouverture.** Les observations sont publiques et sous licence libre. Une mission dont la liaison descendante ne doit pas être publique ne peut pas utiliser le réseau pour cette liaison, et doit supposer que tout ce qu'elle émet sur une fréquence écoutée par le réseau sera enregistré et publié.
- **Intégration.** Pour que le réseau puisse décoder le signal d'un satellite, l'opérateur ajoute le satellite et ses émetteurs à la base de données de SatNOGS et fournit un décodeur pour son format de trame.

La liaison en bande S d'EOSAT-1 est une liaison non amateur reçue par ses cinq stations. La possibilité, pour des stations bénévoles, d'écouter utilement sa balise UHF dépend de la façon dont cette balise est autorisée et documentée. Toute mission devrait décider avant le lancement si une réception bénévole est souhaitée, et autoriser et documenter la balise en conséquence.

*[Source : SatNOGS Network, « About » ; SatNOGS Wiki, « Satellite Operator Guide »]*
*[URL : https://network.satnogs.org/about]*

**Tableau 10.3** — Comparaison des options de stations pour une petite mission.

| | Station en propre | Réseau ou service commercial | Réseau bénévole (SatNOGS) |
|---|---|---|---|
| Maîtrise de la programmation | Complète | Par réservation ; en général bonne | Partagée ; droits de programmation liés à la possession d'une station |
| Passages par jour | Peu (un seul site) | Nombreux (couverture mondiale) | Nombreux, qualité variable |
| Liaison montante | Oui | En général, si autorisée | Ne pas compter dessus ; utiliser le réseau pour la réception |
| Conditions sur les données | En propre | Contractuelles | Publiques, CC BY-SA 4.0 |
| Charge de licences pour la mission | Licences de station et de service spatial | Licence de service spatial ; le fournisseur détient les licences de station | Coordination amateur ou licence de service spatial ; documentation ouverte |
| Usage habituel | Commande et liaison descendante de routine | Liaison descendante supplémentaire, soutien LEOP, redondance | Surveillance de la balise, confirmation en LEOP, contrôle indépendant |

---

## 10.5 Le sol ou le satellite ?

Quand un passage reste muet, la première question à se poser est de savoir s'il y a seulement un problème sur le satellite. L'expérience des agences montre qu'un satellite muet relève plus souvent d'un problème au sol : mauvais pointage, mauvaise fréquence, mauvais débit, prédiction périmée, amplificateur en panne à la station. Le chapitre 18 de *Conception concourante d'engins spatiaux* énonce la règle ainsi : « écarter d'abord le sol ». Cette section transforme la règle en méthode.

### 10.5.1 Les indices

Chaque symptôme penche plus ou moins nettement d'un côté ou de l'autre (tableau 10.4). La décision repose sur l'ensemble des symptômes plutôt que sur l'un d'eux pris isolément.

**Tableau 10.4** — Symptômes d'un passage défaillant et côté qu'ils désignent.

| Symptôme | Désigne | Pourquoi |
|---|---|---|
| Pas de porteuse à l'AOS prédit dans une station, mais une autre station ou une station bénévole entend le satellite | Sol (première station) | Le satellite émet |
| Pas de porteuse nulle part à l'heure prédite ; la porteuse apparaît plus tard | Sol (prédiction d'orbite) | Une prédiction périmée ou erronée décale l'AOS |
| Porteuse visible sur le spectre mais pas d'accrochage | Configuration sol | Désaccord de fréquence, de correction Doppler ou de débit |
| Accrochage obtenu mais échec du décodage des trames | Configuration sol ou marge faible | Désaccord de codage ou de débit ; ou liaison proche de sa limite |
| Chute brutale au niveau du bruit en milieu de passage après une télémesure nominale | Équipement sol | Panne d'antenne, de récepteur ou de câblage ; les défauts du satellite interrompent rarement un signal fort instantanément |
| Évanouissement progressif sur une minute ou plus | Pointage, atmosphère ou satellite | Erreur de poursuite, météo à la station, attitude ou émetteur du satellite |
| L'état de la station indique un défaut d'équipement | Sol | La station le signale |
| La dernière télémesure reçue montrait un défaut de l'émetteur ou de sa ligne d'alimentation, une tension de bus basse ou un passage en mode survie | Satellite | Le satellite vous l'a dit avant de se taire |
| Signal présent, télémesure nominale, mais télécommandes non acquittées | Liaison montante : émetteur sol, fréquence montante ou récepteur du satellite | La liaison descendante prouve que le satellite est en vie ; la question porte sur la chaîne montante |

### 10.5.2 La méthode

<!-- FIG: Ground-versus-spacecraft triage tree for a silent or failing pass. Start: no lock at predicted AOS (or loss of signal mid-pass). Q1: station M&C healthy, pointing on current prediction (age within limit), configuration matches expected spacecraft mode? No → fix ground / switch station (CTG-020). Yes → Q2: does any other station or volunteer receiver hear the spacecraft? Yes → ground fault at first station. No → Q3: was the last telemetry nominal (bus voltage, TX line, PA, mode)? Not nominal → spacecraft contingency (CTG-019 spacecraft branch; EPS/safe mode cards). Nominal → Q4: blind command to key the transmitter (EOSAT-1 300 s hold) and connection test; response? Yes → recovered, investigate. No → continue CTG-019 walk (PA, antenna, redundant transponder); at the end of the pass, escalate (EMG-004 timeline if no contact persists). Data source: CTG-019 and CTG-020 card logic; Table 10.4. House style. -->

![Figure 10.2](figures/out/fig_b2_10_2_silent_pass_triage.png)

**Figure 10.2** — Tri sol ou satellite pour un passage muet. Le segment sol est vérifié en premier ; un second récepteur distingue un défaut de station d'un défaut du satellite ; la dernière télémesure reçue indique si le satellite était en bon état ; ce n'est qu'ensuite que des commandes sont envoyées au satellite, en commençant par la moins intrusive.

Les deux fiches d'EOSAT-1 consacrées à cette situation suivent la méthode de la figure 10.2.

La fiche d'absence de télémesure en début de passage (CTG-019) commence par le sol : la station poursuit-elle avec un pointage valide, l'émetteur montant est-il sur la bonne fréquence et la bonne polarisation, la précompensation Doppler est-elle appliquée, y a-t-il un brouillage local ou du mauvais temps ? Ses conditions préalables exigent une prédiction d'orbite propagée dans les 6 dernières heures et au moins 8 minutes de passage restantes, car un tri qui ne peut pas aboutir pendant le passage ne doit pas commencer. Ce n'est qu'une fois le sol confirmé qu'elle envoie quoi que ce soit au satellite. Elle commence par une demande de télémesure de servitude en aveugle, qui déclenche aussi l'émetteur pour 300 s, puis un test de connexion, et ce n'est qu'ensuite qu'elle remonte la chaîne radio du satellite : ligne d'alimentation de l'émetteur, amplificateur de puissance, déploiement de l'antenne et enfin basculement sur le transpondeur redondant.

La fiche de panne d'antenne de station sol (CTG-020) couvre l'autre cas : une liaison nominale qui a chuté brutalement et complètement. Sa première étape passe en revue la dernière télémesure avant la chute : puissance du signal, marge de liaison, état et température de l'amplificateur. Elle exploite la forme de la perte : une chute brutale au niveau du bruit évoque l'équipement de la station ; une baisse progressive évoque l'atmosphère, le pointage ou le satellite. Elle organise ensuite avec le directeur de vol le passage sur une station de repli et la replanification du contact perdu.

### 10.5.3 Les commandes à ne pas envoyer

La pire réponse à un passage muet est de commander au satellite une autre configuration parce que le sol ne l'entendait pas. Un basculement de redondance, un changement de débit ou une réinitialisation envoyés « pour voir si ça aide » modifient l'état du satellite sans aucune télémesure pour confirmer ce qui s'est passé, et le passage suivant part alors d'un état inconnu. Chaque commande envoyée pendant le tri doit être une commande dont l'effet pourra être constaté au contact suivant et qui ne dégrade pas la situation du satellite si la cause était au sol. L'ordre de CTG-019, la moins intrusive en premier, suit cette règle.

### 10.5.4 Quand le satellite reste muet

Si aucune station n'entend le satellite pendant plus longtemps que le tri ne peut l'expliquer, l'événement devient une urgence. La fiche de perte de communication d'EOSAT-1 (EMG-004) décrit une campagne graduée sur des heures et des jours : tentatives ciblées sur les passages polaires, commandes d'urgence en aveugle calées sur le temporisateur de perte de communication du satellite, et campagne d'écoute passive d'au moins 30 jours. Le chapitre 19 la traite. Du côté des stations sol, la campagne a besoin de tous les récepteurs que l'équipe peut mobiliser, raison de plus pour organiser le soutien commercial et bénévole avant le lancement plutôt que pendant une urgence.

---

## 10.6 La liaison radio au niveau de l'exploitation

La liaison est conçue avant le lancement ; l'opérateur la lit, choisit parmi les configurations qu'elle permet et reconnaît quand elle défaille. Le tableau 10.5 énumère ce qui est lu, dans les termes de ce livre ; *Signals from Space* explique chaque grandeur.

**Tableau 10.5** — Indicateurs de liaison lus par l'opérateur, et valeurs des fiches d'EOSAT-1.

| Indicateur | Ce qu'il indique | Valeurs des fiches d'EOSAT-1 |
|---|---|---|
| Accrochage de la porteuse | Le récepteur a trouvé la porteuse et la poursuit | Requis pour toute étape suivante |
| Synchronisation bit | Le récepteur a récupéré le rythme des symboles | Requise pour le décodage |
| Synchronisation trame | Des trames sont trouvées dans le train binaire | Une perte en milieu de passage est un point du rapport de passage |
| Puissance du signal reçu (RSSI) | Puissance à l'entrée du récepteur | Suit la géométrie du passage, environ −118 dBm au zénith, −123 dBm à 30° et −130 dBm au masque de 5° ; jugée par rapport au profil prédit plutôt qu'à un plancher fixe |
| Eb/N0 | Énergie par bit rapportée au bruit | Supérieur à 10 dB quand la liaison est active |
| Marge de liaison | De combien la liaison dépasse le minimum | Supérieure à 3 dB pour commencer une liaison descendante ; supérieure à 2 dB pour poursuivre un vidage |
| Taux d'erreur binaire (TEB) | Fraction des bits reçus erronés | Inférieur à 10⁻⁵ quand la liaison est active |
| Taux d'erreur trame à la station | Trames qui échouent à leurs contrôles | Inférieur à 10⁻⁶ pendant un vidage |

Ces valeurs dépendent de la géométrie du passage. Près de l'AOS et de la LOS, la distance est grande et l'élévation faible, et la marge est à son minimum ; près de l'instant de plus courte distance, elle est à son maximum. Une marge qui baisse régulièrement au cours d'un passage où elle devrait augmenter désigne une erreur de pointage plutôt que le satellite. Une marge qui baisse d'environ 10,5 dB à une heure connue correspond au satellite qui monte d'un palier sur l'échelle de débits, et le plan aurait dû l'annoncer.

Les choix de l'opérateur sont limités et délibérés : quel palier de débit utiliser et quand, quelle station et quel profil, faut-il basculer le satellite sur son transpondeur redondant et, sur certains satellites, quelle puissance d'émission. Chaque choix est fait à partir d'une fiche, et chacun est vérifié dans la télémesure. La fiche de liaison descendante des données (NOM-003), par exemple, suspend le vidage si la marge est de 3 dB ou moins au départ, attend 30 s qu'elle s'améliore, essaie le transpondeur redondant si ce n'est pas le cas, et reporte le vidage si ce n'est toujours pas le cas. Pendant le vidage, elle cesse de demander des données si la marge tombe sous 2 dB. Ces deux valeurs découlent du même jugement : une liaison descendante qui risque d'échouer à mi-parcours vaut moins qu'une liaison descendante reportée à un meilleur passage, car un produit à moitié vidé doit être repris plus tard et le temps de passage qui lui a été consacré est perdu.

---

## Synthèse

| Thème | À retenir |
|---|---|
| Rôle de la station | Pointer, recevoir, décoder, émettre, enregistrer, rendre compte de son état ; l'équipe voit à la fois les données et l'état de la station |
| Réseau d'EOSAT-1 | Cinq stations en bande S de haute latitude (Svalbard, Troll, Inuvik, O'Higgins, Iqaluit) ; masques de 5° ; priorités selon le nombre de passages et l'élévation ; la LEOP utilise Iqaluit et Troll |
| Réservation | Options en propre, institutionnelles et commerciales ; l'intégration comprend la licence de spectre ; priorité, préparation et libération, capacités ; une réservation est une demande tant qu'elle n'est pas confirmée |
| Configuration | Profil par mode du satellite : pointage, fréquences avec Doppler (environ ±52 kHz en descendant, ±48 kHz en montant), modulation, débit, enregistrement ; la station doit suivre l'échelle de débits |
| Maintien de l'émetteur | EOSAT-1 maintient son émetteur allumé 300 s après chaque commande acceptée ; un passage muet peut nécessiter une commande de réveil ; les longues activités continuent à envoyer des commandes |
| Plusieurs stations | Une seule station d'émission et une seule source de commande ; transfert planifié ; fusion et dédoublonnage des données ; SLE pour le support croisé |
| SatNOGS | Réseau bénévole et ouvert ; données publiques sous CC BY-SA 4.0 ; adapté aux missions éducatives et amateurs ; licences et coordination nécessaires |
| Sol ou satellite | Écarter d'abord le sol ; utiliser un second récepteur ; lire la dernière télémesure ; commandes les moins intrusives d'abord ; ne jamais reconfigurer en aveugle |
| Indicateurs de liaison | États d'accrochage, RSSI (par rapport au profil prédit), Eb/N0 (au-dessus de 10 dB), marge (3 dB pour commencer, 2 dB pour poursuivre), TEB |

---

## Exercices

1. **Valeur du réseau.** À l'aide du tableau 10.1 et des statistiques de contact du chapitre 8, estimez le nombre de passages par jour dont disposerait EOSAT-1 avec le Svalbard seul, avec le Svalbard et Troll, et avec les cinq stations. Expliquez pourquoi l'ajout d'une station australe apporte davantage que l'ajout d'une autre station boréale.

2. **Temps de préparation.** Deux passages d'EOSAT-1 au Svalbard sont séparés par le passage d'un autre satellite sur la même antenne, qui se termine 50 s avant l'AOS d'EOSAT-1. Avec les 60 s de préparation et les 30 s de libération du planificateur, l'antenne peut-elle assurer les deux ? Que peut faire le planificateur ?

3. **Profils.** Définissez les profils de configuration de station dont EOSAT-1 a besoin (au moins LEOP, mode survie, routine et vidage) et, pour chacun, le palier de débit, l'usage de la liaison montante et la politique d'enregistrement. Quel profil chargeriez-vous pour le premier passage après un passage inexpliqué en mode survie, et pourquoi ?

4. **Doppler.** À l'aide de la vitesse radiale du chapitre 9, §9.3.1, calculez le décalage Doppler descendant à l'instant de plus courte distance et au masque de 5° pour un passage haut. Expliquez pourquoi le décalage est nul à l'instant de plus courte distance et ce qui arrive à un récepteur qui ne le corrige pas.

5. **Chevauchement.** Inuvik et le Svalbard se chevauchent pendant 2 minutes au milieu d'un passage où un vidage est prévu. Rédigez les entrées du plan de passage pour la station d'émission, l'heure du transfert et la fusion des données, et indiquez ce que la console TT&C doit confirmer avant le transfert.

6. **Réseau bénévole.** Une mission universitaire 3U prévoit d'utiliser SatNOGS pour toute sa liaison descendante et une station en propre pour la commande. Énumérez les démarches de licence et de coordination qu'elle doit entreprendre, avec leurs durées habituelles, ainsi que les conséquences en matière d'ouverture des données. Le même plan fonctionnerait-il pour une mission emportant des images commercialement sensibles ?

7. **Tri.** À l'AOS prédit à Troll, aucune porteuse n'est visible. La prédiction date de 9 heures. La dernière télémesure, reçue 80 minutes plus tôt à Inuvik, était nominale. Rédigez dans l'ordre les étapes du tri à l'aide de la figure 10.2, et indiquez à quelle étape vous enverriez une première commande au satellite et laquelle.

8. **Perte brutale.** Au milieu d'un vidage au Svalbard, le signal chute de −118 dBm au niveau du bruit en moins d'une seconde. La station indique que son antenne est en bon état. Énumérez les hypothèses par ordre de vraisemblance, les indices qui permettraient de les départager, et la décision que le directeur de vol doit prendre au sujet du temps de passage restant.

9. **Décision de marge.** Au début d'un vidage prévu, la marge de liaison indique 2,6 dB et augmente lentement ; il reste 6 minutes de passage au-dessus de 10°. À l'aide des règles de la fiche de liaison descendante (§10.6), décidez de ce qu'il faut faire à 0 s, 30 s et 60 s dans le cas où la marge atteint 3,4 dB à 25 s, et dans le cas où elle reste à 2,8 dB.

---

## Références

1. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 31 July 2008, article 5.6.2. [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
2. NASA Small Spacecraft Systems Virtual Institute, *State-of-the-Art of Small Spacecraft Technology*, chapitre 11, « Ground Data Systems and Mission Operations », NASA Ames Research Center, 2026 edition, §11.3–§11.4. [https://www.nasa.gov/smallsat-institute/sst-soa/ground-data-systems-and-mission-operations](https://www.nasa.gov/smallsat-institute/sst-soa/ground-data-systems-and-mission-operations)
3. Amazon Web Services, *AWS Ground Station User Guide*, « How AWS Ground Station works » (documentation web, consultée en novembre 2026). [https://docs.aws.amazon.com/ground-station/latest/ug/how-it-works.html](https://docs.aws.amazon.com/ground-station/latest/ug/how-it-works.html)
4. ISO, *Space data and information transfer systems — Cross support reference model — Space link extension services* (ISO 15396:2007), ISO, 2007 (publiée par la BSI sous la référence BS ISO 15396:2007). [https://knowledge.bsigroup.com/products/space-data-and-information-transfer-systems-cross-support-reference-model-space-link-extension-services](https://knowledge.bsigroup.com/products/space-data-and-information-transfer-systems-cross-support-reference-model-space-link-extension-services)
5. Libre Space Foundation, *SatNOGS Network*, « About » (page web, consultée en novembre 2026). [https://network.satnogs.org/about](https://network.satnogs.org/about)
6. Libre Space Foundation, *SatNOGS Wiki*, « Satellite Operator Guide » (page web, consultée en novembre 2026). [https://wiki.satnogs.org/Satellite_Mission_Guide](https://wiki.satnogs.org/Satellite_Mission_Guide)
7. International Amateur Radio Union, « Amateur Radio Satellite Frequency Coordination » (page web, consultée en novembre 2026). [https://www.iaru.org/wp-content/uploads/2020/02/Amateur-Radio-Satellite-Frequency-Coordination.html](https://www.iaru.org/wp-content/uploads/2020/02/Amateur-Radio-Satellite-Frequency-Coordination.html)
8. Newland, F., *Concurrent Spacecraft Design*, open textbook (CC BY 4.0), 2027, chapitres 17 et 18.
