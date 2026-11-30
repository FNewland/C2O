# Chapitre 4 — Le centre d'opérations : disposition, postes et autorité

> **Lectures préalables conseillées.** ECSS-E-ST-70C (*Ground systems and operations*) ; ECSS-E-ST-70-11C Rev.1 (*Space segment operability*), pour les articles d'opérabilité relatifs à la vérification des télécommandes et aux commandes critiques. Ce chapitre s'appuie sur l'exemple de vol du chapitre 2 (EOSAT-1, ses cinq stations sol et ses modes) et sur le cycle de vie d'une télécommande du chapitre 3. L'architecture du segment sol elle-même (stations, système de contrôle de mission, système de dynamique du vol, dimensionnement) est traitée du point de vue du concepteur dans le chapitre sur le segment sol de *Conception concourante d'engins spatiaux* ; ce chapitre reprend le même segment sol et demande qui s'assoit où, qui décide et qui appuie sur le bouton.

Un centre d'opérations est une organisation à laquelle on a confié un engin spatial, un ensemble de règles pour le piloter et un bâtiment pour le faire. Les écrans comptent, mais ils viennent en dernier : d'abord viennent les personnes, l'autorité que détient chacune, et les conventions qui empêchent deux personnes de commander le même engin spatial en même temps. Ce chapitre décrit les salles d'un centre d'opérations de la mission (MOC), les postes qui les occupent et les lignes d'autorité entre ces postes. Il utilise pour tout le livre un tableau des postes de référence unique, construit sur les sept consoles du système de contrôle de mission (MCS) ouvert d'EOSAT-1, et montre comment les onze rôles opérationnels de la pratique des agences se répartissent sur ces sept consoles sous forme de fonctions cumulées ou d'appui. Il présente ensuite la matrice GO/NO-GO qui décide qui peut autoriser quoi, l'évolution des effectifs du lancement à l'exploitation courante, la façon dont les sept consoles se replient sur des équipes de trois, cinq et sept personnes, et à quoi ressemblent quatre centres d'opérations documentés publiquement.

## Objectifs d'apprentissage

À la fin de ce chapitre, vous serez capable de :

1. Décrire les salles d'un centre d'opérations de la mission (salle de contrôle principale, salles d'appui, salle arrière, dynamique du vol et contrôle du réseau, centre de secours) et indiquer la fonction de chacune
2. Attribuer les onze rôles opérationnels aux sept consoles d'EOSAT-1, et justifier chaque fonction cumulée ou d'appui en fonction de ce que le rôle surveille, commande et protège
3. Utiliser la matrice GO/NO-GO pour déterminer, dans une situation opérationnelle donnée, quel poste lance la consultation, quels postes doivent répondre et ce qu'autorise le directeur de vol
4. Planifier un profil d'effectifs pour chaque phase de la mission à partir des statistiques de contact du réseau de stations sol et de l'autonomie de l'engin spatial
5. Répartir les sept consoles sur des équipes de trois, cinq et sept personnes, et identifier les cumuls de fonctions qu'une même personne ne doit pas détenir
6. Comparer des centres d'opérations documentés publiquement (l'Agence spatiale européenne, ESA ; l'agence spatiale des États-Unis, NASA ; l'Agence spatiale canadienne ; et un exploitant commercial de petits satellites) et expliquer comment leur organisation découle de leurs missions

Les centres d'opérations réels cités dans ce chapitre ne sont décrits qu'à partir des sources publiques de leurs exploitants. Les produits logiciels ne sont cités qu'à titre d'exemple, et en citer un ne revient pas à le recommander.

---

## 4.1 À quoi sert un centre d'opérations

Le chapitre sur le segment sol de *Conception concourante d'engins spatiaux* (chapitre 17) énumère les fonctions d'un segment sol : traitement de la télémesure, génération des télécommandes, programmation des passages, surveillance et commande, dynamique du vol et gestion des anomalies [14]. Un concepteur dimensionne ces fonctions. Un opérateur doit les *exécuter*, de nombreuses fois par jour, souvent sous la pression du temps, et toujours en gardant trace de qui a fait quoi. Le centre d'opérations est le lieu où se déroule cette exécution.

### 4.1.1 Quatre choses que le centre doit faire chaque jour

Tout centre d'opérations, de la salle de contrôle principale d'une agence au laboratoire universitaire équipé de trois ordinateurs portables, fait quatre choses.

1. **Il garde l'engin spatial en sécurité** : l'équipe remarque quand quelque chose ne va pas, peut placer l'engin spatial dans un état qui survit jusqu'au contact suivant, et n'envoie jamais une commande qu'elle ne peut pas vérifier (chapitres 6, 17 et 18).
2. **Il rend l'engin spatial utile**, en planifiant et en exécutant les activités qui produisent le rendement de la mission dans le respect de ses bilans de puissance, thermique, de données et d'ergols (chapitre 8).
3. **Il sait où se trouve l'engin spatial et où il se trouvera** : détermination d'orbite, prédiction des passages et planification des manœuvres (chapitre 9).
4. **Il tient un registre** de chaque commande, alarme, décision et anomalie, ce qui permet à un nouveau quart de prendre la relève, à une commission d'examen des anomalies de reconstituer un événement, et de transformer un enseignement en modification d'une procédure (chapitres 5 et 11).

### 4.1.2 Le centre d'opérations en tant que système

Le centre d'opérations est un système composé de quatre types d'éléments. Les **personnes** viennent avec leurs rôles, leur formation et leur certification (chapitre 13). Les **règles** sont les procédures (chapitre 7), la structure d'autorité (§4.4) et les conventions de la boucle vocale (chapitre 5). Les **outils** sont le MCS (chapitre 6), la planification (chapitre 8), la dynamique du vol (chapitre 9), le réseau de stations (chapitre 10) et l'archive (chapitre 11). Les **installations** sont les salles, les consoles, les affichages muraux, le système vocal, le réseau, l'alimentation électrique et un site de secours.

Les quatre interagissent. Un outil qui permet à n'importe qui d'envoyer n'importe quelle commande reporte la charge de la sécurité sur les règles et les personnes. Une règle qui dit « le directeur de vol autorise chaque changement de mode » n'est utile que si le directeur de vol peut entendre et voir la personne qui demande ; une salle qui place l'ingénieur charge utile derrière un pilier la met en échec. Les bons centres d'opérations sont conçus comme un tout, et l'ECSS-E-ST-70C traite donc l'ingénierie du segment sol et celle des opérations de la mission dans une même norme [1].

### 4.1.3 Termes employés dans ce livre

Trois mots se confondent facilement, et le livre les emploie avec précision.

- Un **rôle** est une fonction : directeur de vol, ingénieur puissance, ingénieur segment sol. Il se définit par ce que la personne protège, surveille, commande et décide.
- Une **console** (ou **poste**) est un poste de travail configuré du MCS : un ensemble de synoptiques que son titulaire peut voir et un ensemble de commandes qu'il peut envoyer. Le MCS d'EOSAT-1 en compte sept.
- Une **place** est un emplacement physique dans une salle. Une place peut accueillir une console ; une personne peut tenir une ou plusieurs consoles ; une console peut accueillir plus d'un rôle.

Lorsque ce chapitre parle de « la console Puissance et thermique », il désigne le poste de travail configuré ; lorsqu'il parle de « l'ingénieur thermique », il désigne le rôle, qui peut fort bien être assis à cette console à côté de l'ingénieur puissance.

---

## 4.2 Disposition d'un centre d'opérations

Un centre d'opérations est généralement un ensemble de salles plutôt qu'une seule. La figure 4.1 montre une disposition générique, dessinée pour une petite mission d'observation de la Terre comme EOSAT-1, mais reconnaissable dans chacun des centres d'agence décrits au §4.7.

![Figure 4.1](figures/out/fig_b2_04_1_moc_layout.png)

**Figure 4.1** — Plan générique d'un centre d'opérations de la mission : la salle de contrôle principale, avec des consoles tournées vers un affichage mural commun et la place du directeur de vol disposée de façon à voir chaque console, et les salles d'appui qui l'entourent (dynamique du vol, appui projet et ingénierie, contrôle du réseau de stations sol), une salle de simulation physiquement séparée de la salle de contrôle, et un centre de contrôle de secours situé sur un autre site et relié par le réseau.

<!-- FIG: Plan view, not to scale. Centre: Main Control Room with two curved rows of consoles facing a wall display (labels: ground track and pass countdown; spacecraft overview; alarm summary; plan timeline). FD seat at rear centre of front row arc with dashed sight lines to every console. Seven console boxes labelled with the EOSAT-1 console names (Flight Director; FDIR / Systems; Power & Thermal; Flight Dynamics (AOCS); TT&C; Payload Operations; Propulsion). Around the MCR: "Support room (backroom engineers)", "Flight dynamics room", "Project / customer room (glass wall)", "Network and station control", "Simulation room (separate, training only)". Off to one side with a network link: "Backup control centre (other site)". House style oer_style.py; label text >= 6.5 pt; greyscale-legible. Source: this chapter §4.2; ESA MCR/DCR [3]; NASA front room/back room [5]; CSA backup facility [7]. -->

<!-- PHOTO: cyber range — a wide view of the uOttawa-IBM Cyber Range room showing rows of consoles facing a shared wall display, ideally with the wall showing a ground track or overview picture; no identifiable faces needed. -->

### 4.2.1 La salle de contrôle principale

La salle de contrôle principale (MCR) est l'endroit où l'équipe qui commande l'engin spatial s'installe pendant un passage. Sa conception découle de trois exigences.

**Chaque poste de commande doit pouvoir joindre immédiatement le décideur.** Le directeur de vol (DV) autorise chaque action qui modifie l'état de l'engin spatial (§4.4). Cette autorisation est prononcée sur la boucle vocale mais, dans une salle commune, elle est aussi visuelle : un opérateur sur le point d'envoyer une commande de mise sous tension regarde le DV et reçoit un signe de tête en plus d'un « go ». Les salles sont donc disposées de façon que le DV voie chaque console : en fer à cheval ou en deux arcs peu profonds, le DV se trouvant à l'arrière du premier rang ou au sommet.

**Chaque poste doit voir l'image commune sans se retourner.** Un affichage mural à l'avant de la salle présente ce dont tout le monde a besoin : la trace au sol et le compte à rebours jusqu'à la prochaine acquisition du signal (AOS) ou perte du signal (LOS), une vue d'ensemble de l'engin spatial lisible d'un coup d'œil, le résumé des alarmes non acquittées et le plan du passage en cours. Le chapitre 6, §6.5, décrit la conception de ces synoptiques d'ensemble : gris quand tout est nominal, de la couleur uniquement pour ce qui demande de l'attention.

**Chaque console doit donner à son titulaire le détail que le mur ne peut pas donner.** La console individuelle porte les synoptiques du sous-système, la pile de commandes et la procédure en cours d'exécution. Une console typique compte deux ou trois écrans : un pour l'image du sous-système et son tableau de paramètres, un pour la procédure et la pile de commandes, et un pour la liste des alarmes, les courbes ou le journal.

Le nombre de consoles de la salle découle du nombre de postes à pourvoir pendant la phase la plus exigeante, généralement la phase de lancement et de début d'orbite (LEOP). Le Johnson Space Center de la NASA indique quatorze postes de console dans la salle de contrôle de vol utilisée pour le vol inhabité Artemis I [6] ; la salle de contrôle de vol de la navette spatiale, lorsqu'elle était en service, accueillait une vingtaine de contrôleurs de vol, et celle de la Station spatiale internationale une douzaine [5]. Une salle de contrôle de petit satellite en demande moins : celle d'EOSAT-1 compte sept consoles (§4.3).

Deux règles relatives à la salle elle-même s'appliquent partout.

- **La salle est silencieuse.** Les conversations qui ne portent pas sur l'engin spatial ont lieu dehors. Les personnes présentes dans la salle mais pas sur la boucle (visiteurs, responsables, étudiants observateurs) s'assoient derrière une paroi vitrée ou au fond, et ne parlent pas sur la boucle. Le chapitre 5, §5.4, traite de la discipline de boucle vocale correspondante.
- **La salle n'a qu'une horloge.** Tous les affichages, journaux et annonces vocales utilisent la même référence de temps, normalement le temps universel coordonné (UTC), accompagné du temps écoulé depuis le début de la mission pour les événements relatifs au lancement. Le chapitre 3 explique comment le temps bord est corrélé avec le temps sol ; la salle ne doit jamais mélanger l'heure locale et l'UTC sur le mur.

### 4.2.2 Les salles d'appui et la salle arrière

Derrière les personnes de la salle de contrôle principale se tient un groupe plus large de spécialistes qui travaillent eux aussi sur le passage : ils analysent, conseillent et préparent, sans commander l'engin spatial.

La terminologie de la NASA est utile ici. Les contrôleurs de la salle de contrôle principale forment la **salle avant** (*front room*). Chaque contrôleur de la salle avant est appuyé par des spécialistes installés dans des **salles arrière** (*back rooms*) disposées autour de la salle de contrôle principale, « des dizaines d'autres experts » selon la fiche d'information de la NASA elle-même [5]. Le contrôleur de la salle avant parle au DV sur la boucle du DV et à sa propre salle arrière sur une boucle avant-arrière distincte [8] (chapitre 5, §5.2). Pendant le vol Artemis I, des équipes d'appui technique installées dans des salles d'évaluation de mission ont été présentes jour et nuit [6]. Une présentation sur la formation publiée sur le serveur de rapports techniques de la NASA décrit des stagiaires qui obtiennent d'abord leur certification à un poste de salle arrière avant de devenir contrôleurs de salle avant, et indique, dans son exemple, environ 18 mois jusqu'à la première certification [9].

Le Centre européen d'opérations spatiales (ESOC) de l'ESA, à Darmstadt, trace une autre frontière. Pendant la LEOP, l'équipe d'une mission travaille dans la grande salle de contrôle principale (*Main Control Room*) ; pour l'exploitation courante, chaque mission est contrôlée depuis une salle de contrôle dédiée (*Dedicated Control Room*) plus petite [3][4]. Autour de l'équipe de contrôle du vol, l'ESA énumère des fonctions d'appui qui ne se trouvent pas du tout dans la salle de contrôle : des spécialistes de dynamique du vol dirigés par un coordinateur de la dynamique du vol, des ingénieurs logiciel de bord, des analystes de l'engin spatial qui tiennent à jour la base de données de télémesure et de télécommande, et des services d'assistance technique pour les ordinateurs, les salles de contrôle, les réseaux et les stations sol [2].

Pour une petite mission, la salle arrière est souvent un ensemble de personnes d'astreinte plutôt qu'une salle distincte : les ingénieurs du constructeur du satellite, le fournisseur de la charge utile, l'équipe du logiciel de vol. Qu'une cloison les sépare ou non de la salle de contrôle, trois conventions s'appliquent :

1. **La salle arrière conseille ; la salle avant commande.** Un ingénieur de salle arrière qui voit un problème en informe le contrôleur de salle avant chargé de ce sous-système, qui décide s'il faut le soulever sur la boucle du DV.
2. **La salle arrière écoute.** Les ingénieurs de salle arrière écoutent les boucles pertinentes, de façon à suivre le passage sans avoir à être informés ; selon l'étude du contrôle de mission de la navette citée plus haut, la valeur principale des boucles vocales est la possibilité d'écouter [8].
3. **La salle arrière dispose des données.** Les ingénieurs d'appui voient la même télémesure et la même archive que la salle de contrôle, avec des outils d'analyse qui encombreraient une console (outils de tendances, simulateurs, données de conception).

### 4.2.3 Dynamique du vol, planification et contrôle du réseau

Trois fonctions sont généralement installées hors de la salle de contrôle principale, parce que leur travail suit un autre rythme que celui du passage.

- La **dynamique du vol** travaille sur la détermination d'orbite, la prédiction et la planification des manœuvres. Ses produits (la solution d'orbite, les prédictions de passages et d'éclipses, le plan de manœuvre) sont livrés à la salle de contrôle avant d'en avoir besoin. La dynamique du vol rejoint la salle de contrôle pour les manœuvres et pour la LEOP, lorsque la première solution d'orbite après la séparation est le produit le plus urgent de la mission (chapitre 9).
- La **planification de la mission** établit le plan de chaque passage et de chaque journée (chapitre 8). Elle a besoin du retour de la salle de contrôle (ce qui a été fait, ce qui a échoué) et des demandes des utilisateurs, mais elle n'a pas besoin d'être assise face au mur pendant un passage.
- Le **contrôle du réseau** programme les stations sol, les configure pour chaque passage et les surveille pendant celui-ci (chapitre 10). À l'ESOC, le centre de contrôle ESTRACK, qui contrôle les stations de poursuite de l'agence dans le monde entier, est une installation à part entière [4]. Une petite mission qui achète des passages à un réseau commercial traite avec le bureau des opérations d'un fournisseur plutôt qu'avec son propre contrôleur du réseau.

### 4.2.4 La salle projet et le client

Toute mission a des parties prenantes qui doivent savoir ce qui se passe mais ne doivent pas diriger l'équipe dans la salle : le chef de projet, le constructeur du satellite, le client des données, la presse. Les agences leur donnent une salle avec vue sur la salle de contrôle et une retransmission de l'affichage mural et de la boucle du DV. L'organisation de contrôle du vol de l'ESA comprend un représentant du projet, qui travaille avec le directeur des opérations de vol et représente le propriétaire du satellite [2].

Dans ce livre, cette fonction est assurée par le rôle de **responsable de mission** (§4.3.2). Le responsable de mission parle au nom de la mission auprès du monde extérieur et au nom du monde extérieur dans la salle, et détient les décisions de niveau mission, par exemple savoir si une activité vaut le risque qu'elle comporte. Le responsable de mission n'est pas sur la boucle d'exploitation et ne dirige pas le quart.

### 4.2.5 Le centre de contrôle de secours

Un centre d'opérations unique est un point de défaillance unique. Une alarme incendie, une coupure de courant ou une panne de réseau au mauvais moment laisserait l'engin spatial sans sol. Les missions plus importantes disposent donc d'un centre de contrôle de secours sur un autre site, relié aux mêmes stations sol et détenant une copie synchronisée de la base de données et de l'archive de la mission. L'Agence spatiale canadienne (ASC) exploite la Mission de la Constellation RADARSAT depuis une installation de contrôle principale à son siège de Longueuil, au Québec, et a construit une installation de contrôle de secours à Ottawa [7].

Une petite mission construit rarement une seconde salle, mais elle peut quand même se préparer à perdre la première. Le minimum est un moyen documenté de piloter l'engin spatial depuis un autre endroit : le MCS installable sur un ordinateur portable, les coordonnées du fournisseur de stations sol, une copie des procédures et de la dernière solution d'orbite conservée hors site, et une procédure pour déclarer le centre principal indisponible. Un MCS hébergé sur le web déplace le problème plutôt qu'il ne le supprime : la salle peut être n'importe où, mais le serveur, le réseau et le système d'identité deviennent les points de défaillance uniques.

### 4.2.6 La salle de simulation

Les équipes des opérations s'entraînent sur des simulateurs qui reproduisent la télémesure de l'engin spatial et sa réponse aux commandes (chapitre 13). Pendant une simulation, les stagiaires s'assoient dans la salle de contrôle à leurs consoles habituelles, tandis que le responsable de la simulation (la personne qui conduit le scénario et injecte les pannes) travaille depuis une salle distincte ou un poste masqué. La séparation compte, car le responsable de la simulation voit la vérité (quelle panne a été injectée, ce que fait réellement l'engin spatial) et les stagiaires ne doivent voir que la télémesure. Pour SMART-1, l'ESA décrivait le responsable de la simulation comme habituellement choisi au sein de l'équipe « pour sa malice et sa ruse », une personne dont le travail est d'injecter des pannes qui mettent à l'épreuve l'équipe des opérations de vol [10]. La règle équivalente en salle de cours est que les affichages de l'instructeur et la boucle vocale de l'instructeur n'atteignent jamais la console d'un stagiaire. Le chapitre 13 décrit les campagnes de simulations ; la manière d'en conduire une reste hors du champ de ce livre.

### 4.2.7 Ergonomie de la salle

La plupart des règles d'ergonomie des salles de contrôle relèvent du bon sens, et la plupart sont enfreintes dans les salles qui n'ont pas été conçues pour l'exploitation. Le DV voit chaque console de commande et chaque console voit le mur ; un pilier ou un projecteur entre eux est un défaut de conception. Les postes qui se coordonnent sont assis ensemble : la puissance à côté de la thermique (elles partagent une console sur EOSAT-1), l'attitude à côté de la propulsion, la charge utile à côté de l'attitude. Chacun porte un casque avec alternat, de sorte que personne ne parle à voix haute sauf en cas d'urgence. L'éclairage est faible et uniforme, sans éblouissement. Et comme un quart de LEOP dure huit heures ou plus, faites de passages courts et denses et de longs intervalles, les sièges, la place sur le bureau pour les procédures papier, l'eau et une salle de pause à moins d'une minute à pied font partie de la conception de l'exploitation.

Le tableau 4.1 résume les salles d'un centre d'opérations et leur correspondance pour EOSAT-1.

**Tableau 4.1** — Salles d'un centre d'opérations de la mission et rôle de chacune.

| Salle | Qui s'y trouve | Ce qu'on y fait | Nécessaire pour EOSAT-1 ? |
|---|---|---|---|
| Salle de contrôle principale | Le quart : le directeur de vol et les titulaires des consoles | Surveiller et commander l'engin spatial pendant les passages ; exécuter les procédures ; répondre aux alarmes | Oui : sept consoles et un affichage mural |
| Salle d'appui (salle arrière) | Spécialistes des sous-systèmes, ingénieurs du constructeur et de la charge utile | Analyser les tendances et les anomalies ; conseiller le contrôleur de salle avant chargé de leur sous-système | Sous forme de personnes d'astreinte, avec le même accès aux données |
| Salle de dynamique du vol | Analystes d'orbite | Détermination d'orbite, prédiction des passages et des éclipses, plans de manœuvre, criblage des conjonctions | Regroupée avec la console Dynamique du vol (SCAO) du système de contrôle d'attitude et d'orbite (SCAO) et un poste de travail |
| Planification de la mission | Planificateurs | Établir et valider les plans de passage et les plans quotidiens | Assurée entre les passages par le quart |
| Contrôle du réseau | Ingénieur segment sol ou bureau du fournisseur | Réserver, configurer et surveiller les stations sol | Une fonction d'appui (§4.3.4) |
| Salle projet / client | Responsable de mission, projet, client, visiteurs | Suivre la mission ; prendre les décisions de niveau mission ; rendre compte à l'extérieur | Fonction du responsable de mission ; pas besoin de salle distincte |
| Salle de simulation | Responsable de la simulation | Conduire les scénarios d'entraînement et injecter les pannes | Pendant l'entraînement uniquement (chapitre 13) |
| Centre de contrôle de secours | Une équipe en réserve ou la même équipe après relocalisation | Prendre la relève si le centre principal est perdu | Un repli documenté, pas une seconde salle |

---

## 4.3 Postes : un tableau de référence unique

Les supports du cours ORBIT NORTH, la documentation du simulateur et les fiches de procédure décrivent les postes de la salle de contrôle de plusieurs façons qui se recoupent : neuf postes, dix rôles, onze rôles, sept consoles. Ce livre adopte une seule mise en cohérence, exposée dans cette section et employée dans tous les chapitres suivants et sur chaque fiche.

- **Les sept consoles du MCS d'EOSAT-1 font référence.** Ce sont les postes qui détiennent une autorité de commande, et chaque fiche désigne son responsable et son appui en fonction d'elles.
- **Les autres rôles sont des fonctions cumulées ou des fonctions d'appui** réparties sur ces sept consoles. Une fonction cumulée est tenue à une console par un second rôle qui la partage (l'ingénieur thermique à la console Puissance et thermique). Une fonction d'appui est tenue hors console, ou depuis une console qui donne de la visibilité mais aucune autorité de commande pour elle (l'ingénieur segment sol).

### 4.3.1 Les sept consoles

Le tableau 4.2 est le tableau des postes de référence. Pour chaque console, il donne le nom de console employé dans le MCS, les rôles qui y siègent, ce dont la console a la charge, ce qu'elle commande, les consultations GO/NO-GO qu'elle lance (§4.4) et la seule chose qu'elle ne fait jamais. Le périmètre de commande est imposé par le MCS : chaque console dispose d'une liste des services de la norme d'utilisation des paquets (PUS) et des fonctions de bord que son titulaire peut envoyer (le chapitre 3 présente les services). La colonne « Ne fait jamais » est imposée par l'équipe.

**Tableau 4.2** — Le tableau des postes de référence : les sept consoles du centre d'opérations d'EOSAT-1. Les sous-systèmes dont chaque console a la charge et les périmètres de services sont ceux de la configuration du simulateur ; il en va de même des noms de console, à ceci près que la configuration désigne la console d'attitude par Flight Dynamics (FDYN).

| Console | Rôles qui y siègent | À la charge de | Commande | Lance la consultation GO/NO-GO pour | Ne fait jamais |
|---|---|---|---|---|---|
| **Direction de vol** | Directeur de vol | Le processus de décision : GO/NO-GO, déclaration de contingence, jalons de phase, arbitrage entre les postes | L'outil autorise toute commande ; par discipline, le DV n'envoie que la déclaration de phase de mission et la mise en sécurité d'urgence | Ouverture de passage ; transitions de phase ; réponse d'urgence | Commander des activités de routine dont une console de sous-système a la charge |
| **FDIR / Systèmes** | Contrôleur satellite (SPACON), qui assure les fonctions d'ingénierie de la gestion de bord (OBDH) et de la détection, de l'isolation et de la reprise des pannes (FDIR) | Ordinateur de bord (OBC), gestion de bord, configuration de la surveillance bord et des règles événement-action (FDIR), temps bord, émetteur balise ultra-haute fréquence (UHF) ; exécution des procédures et journal d'exploitation | Services PUS 1, 3, 5, 6, 8, 9, 12, 17, 19, 20 : fonctions de l'OBC, gestion de la mémoire, surveillance bord et règles événement-action, synchronisation temporelle | Basculement d'OBC ; modification d'un seuil FDIR ; reprise après mode survie | Modifier un seuil de surveillance bord hors d'un essai convenu avec le DV |
| **Puissance et thermique** | Ingénieur puissance ; ingénieur thermique (fonction cumulée) | Sous-système d'alimentation électrique (EPS) : batterie, générateurs, lignes d'alimentation, échelle de délestage, mode EPS. Sous-système de contrôle thermique (TCS) : réchauffeurs, zones thermiques, limites thermiques du refroidisseur de la charge utile | Services PUS 1, 3, 5, 8, 17, 20 : fonctions EPS et TCS, y compris le mode EPS qui déleste | Relèvement du niveau de délestage ; suspension de la charge utile pour des raisons de puissance ou thermiques | Délester une charge qu'un autre poste utilise sans que ce poste soit sur la boucle |
| **Dynamique du vol (SCAO)** | Ingénieur SCAO ; spécialiste de dynamique du vol (fonction d'appui) | Détermination et contrôle d'attitude : modes, pointage, roues et moment cinétique, capteurs, y compris le récepteur GPS (Global Positioning System) ; le vecteur de manœuvre | Services PUS 1, 2, 3, 5, 8, 11, 17, 20 : fonctions SCAO, accès aux équipements SCAO, activités SCAO datées. La propulsion est une vue en lecture seule | Mode de repli SCAO | Mettre à feu le propulseur (c'est la propulsion qui exécute la poussée) |
| **TT&C** | Ingénieur télémesure, poursuite et télécommande (TT&C) | La liaison radio côté engin spatial : transpondeurs, amplificateur de puissance, échelle de débits de télémesure (TM), mode liaison descendante, déploiement des antennes ; vidages des magasins de bord | Services PUS 1, 3, 5, 8, 9, 11, 15, 17, 20 : fonctions de transpondeur et de débit, stockage et restitution, rapports de temps | Envoi de commande en aveugle ; basculement de transpondeur ; déploiement des antennes | Changer de palier de débit pendant l'étape critique d'un autre poste sans prévenir |
| **Opérations charge utile** | Ingénieur charge utile | L'imageur : alimentation, modes, consigne du plan focal (FPA) et du refroidisseur, capture d'images, magasin d'images, compression, lampe d'étalonnage, obturateur | Services PUS 1, 2, 3, 5, 8, 11, 13, 15, 17, 20 : fonctions de la charge utile, accès aux équipements de la charge utile, transfert de gros volumes de données, stockage | Suspension ou reprise de la charge utile pour des raisons propres à la charge utile | Capturer sans confirmation du pointage fin par la console d'attitude |
| **Propulsion** | Ingénieur propulsion | Le module de propulsion : pression du réservoir, ergols, vannes, réchauffeur du lit catalytique, armement et exécution des poussées ; le bilan d'incrément de vitesse et la réserve de retrait de service | Services PUS 1, 3, 5, 8, 11, 17, 20 : fonctions de propulsion et réchauffeur du propulseur | Sa propre séquence de poussée, par l'intermédiaire du DV | Exécuter une poussée que la dynamique du vol n'a pas calculée et que le DV n'a pas autorisée |

Chaque console porte trois noms, employés à trois endroits, et le livre les distingue. Le texte courant emploie le nom de console. Les fiches et les tableaux emploient l'indicatif de fiche court, qui tient dans une colonne étroite et est imprimé sur chaque fiche. Les boucles vocales emploient l'indicatif vocal du chapitre 5, choisi pour être clair sur une boucle bruyante. Le tableau 4.2a est la correspondance unique entre eux.

**Tableau 4.2a** — Les trois noms de chaque poste d'EOSAT-1 : nom de console (texte courant), indicatif de fiche (fiches et tableaux, éditions anglaise et française) et indicatif vocal (boucles, chapitre 5, tableau 5.2).

| Nom de console (texte courant) | Indicatif de fiche (édition anglaise) | Indicatif de fiche (édition française) | Indicatif vocal |
|---|---|---|---|
| Direction de vol | FD | DV | « Flight » |
| FDIR / Systèmes | SYS | SYS | « Systems » |
| Puissance et thermique | EPS/TCS | EPS/TCS | « Power » ou « Thermal » |
| Dynamique du vol (SCAO) | FDYN | DYN | « AOCS » |
| TT&C | TT&C | TT&C | « T-T-and-C » |
| Opérations charge utile | PAY | CU | « Payload » |
| Propulsion | PROP | PROP | « Prop » |

*[Source : mcs/positions.yaml (clés des consoles) ; build_ops.py POSITIONS (indicatifs de fiche) ; chapitre 5, tableau 5.2]*

Sur une fiche, DV désigne toujours le directeur de vol. La console d'attitude n'est jamais abrégée en DV : sur les fiches, c'est DYN, dans le texte courant la console Dynamique du vol (SCAO), et sur la boucle « AOCS ».

Trois particularités du tableau 4.2 méritent un commentaire.

**La console du directeur de vol peut tout envoyer, et n'envoie normalement rien.** Le MCS donne à la console Direction de vol l'autorité d'envoyer toute commande, car en cas d'urgence le DV peut être la seule personne en mesure d'agir, et l'outil ne doit pas faire obstacle. En exploitation courante, le DV autorise et les titulaires des consoles commandent. Cette séparation est une règle de la salle que l'outil n'impose pas, et c'est la première chose que perd une petite équipe lorsqu'une même personne tient plusieurs consoles (§4.6).

**Certaines autorités sont délibérément doublées, d'autres délibérément pas.** Les consoles TT&C et FDIR / Systèmes peuvent toutes deux envoyer des commandes de gestion du temps : la console FDIR / Systèmes décide quand synchroniser l'horloge de bord, et la console TT&C conserve les rapports de temps dont elle a besoin pour les passages et les vidages. En revanche, la commande qui éteint l'émetteur balise UHF appartient à FDIR / Systèmes et non à TT&C, bien que la balise soit une radio. La balise est la dernière liaison descendante indépendante du satellite, la voie qui indique au sol si l'ordinateur de bord est vivant : l'éteindre relève donc de la survie de la plateforme plutôt que de la configuration de la liaison. Chaque attribution de ce type dans la configuration répond à la question « à qui revient-il de protéger ceci ? ».

**La console d'attitude voit la propulsion mais ne peut pas la commander.** La dynamique du vol calcule la manœuvre et l'attitude nécessaire, et doit surveiller la poussée pour confirmer l'incrément de vitesse obtenu ; l'ingénieur propulsion arme le système et exécute la poussée. Donner à la console d'attitude une vue en lecture seule de la propulsion est la façon dont l'outil soutient ce partage. Le même schéma, avec une visibilité plus large que l'autorité, se retrouve dans toute la configuration (§4.3.4).

![Figure 4.2](figures/out/fig_b2_04_2_consoles_roles.png)

**Figure 4.2** — Les sept consoles d'EOSAT-1 et les onze rôles : chaque console est représentée par un cadre portant son périmètre de commande et les rôles qui y siègent (traits pleins pour les rôles principaux, tiretés pour les fonctions cumulées), et les fonctions d'appui (spécialiste de dynamique du vol, ingénieur segment sol, responsable de mission) sont dessinées hors de la frontière de commande.

<!-- FIG: Block diagram. Inner boundary labelled "Commanding authority (MCS consoles)". Seven boxes inside: Flight Director (top centre), FDIR / Systems, Power & Thermal, Flight Dynamics (AOCS), TT&C, Payload Operations, Propulsion. Role labels: SPACON at FDIR / Systems; Power engineer + Thermal engineer (dashed) at Power & Thermal; AOCS engineer + Flight dynamics specialist (dashed) at Flight Dynamics (AOCS). Outside the boundary: "Flight dynamics workstation (orbit products)" linked to Flight Dynamics (AOCS); "Ground segment engineer (station side)" linked to TT&C and FD; "Mission Manager (project room, off loop)" linked to FD only. Read-only arrow from Flight Dynamics (AOCS) to Propulsion labelled "view only". Source: mcs/positions.yaml; Table 4.2 and 4.3. -->

### 4.3.2 Onze rôles sur sept consoles

La pratique des agences et les supports du cours nomment plus de rôles qu'il n'y a de consoles. Le tableau 4.3 répartit les onze rôles sur les sept consoles du tableau 4.2.

**Tableau 4.3** — Répartition des onze rôles opérationnels sur les sept consoles d'EOSAT-1.

| N° | Rôle | Console | Type de fonction | Pourquoi il siège là |
|---|---|---|---|---|
| 1 | Directeur de vol (DV) | Direction de vol | Principale | L'autorité unique sur la boucle |
| 2 | Contrôleur satellite (SPACON) | FDIR / Systèmes | Principale | Exécute les procédures et tient le journal ; dans une petite équipe, ce rôle assure aussi l'ingénierie OBDH et FDIR, c'est pourquoi la console a la charge de ces sous-systèmes |
| 3 | Ingénieur SCAO | Dynamique du vol (SCAO) | Principale | À la charge des modes d'attitude, du pointage et du moment cinétique |
| 4 | Ingénieur puissance | Puissance et thermique | Principale | À la charge du bilan énergétique et de l'échelle de délestage |
| 5 | Ingénieur thermique | Puissance et thermique | Cumulée | La commande des réchauffeurs et les limites thermiques sont indissociables du bilan de puissance sur un petit engin spatial ; les deux rôles siègent côte à côte et se passent la console |
| 6 | Ingénieur TT&C | TT&C | Principale | À la charge de la partie engin spatial de la liaison radio |
| 7 | Ingénieur charge utile | Opérations charge utile | Principale | À la charge de l'imageur et de ses données |
| 8 | Spécialiste de dynamique du vol (analyste d'orbite) | Dynamique du vol (SCAO), plus un poste de travail de produits d'orbite | Appui | Produit les produits d'orbite et de manœuvre entre les passages ; utilise la vue de la console d'attitude pendant les manœuvres et la LEOP ; ne commande rien directement |
| 9 | Ingénieur propulsion | Propulsion | Principale | À la charge de l'armement, de l'exécution des poussées et du bilan d'ergols |
| 10 | Ingénieur segment sol (contrôleur du réseau) | Aucune ; travaille côté station et dispose d'une vue des synoptiques TT&C et DV | Appui | À la charge de la moitié sol de la liaison : antenne, bande de base, réseau ; déclare la station prête avant l'AOS |
| 11 | Responsable de mission | Aucune ; salle projet | Appui | À la charge des décisions de niveau mission et de la communication externe ; n'est pas sur la boucle d'exploitation |

Deux des fonctions d'appui demandent une explication.

**Le spécialiste de dynamique du vol** fait la plus grande partie de son travail avant le passage. Ses produits (la solution d'orbite et son âge, les prédictions de passages et d'éclipses, le plan de manœuvre) sont ce sur quoi tous les autres postes s'appuient pour piloter. Pendant une manœuvre ou les premiers passages après la séparation, le spécialiste rejoint l'ingénieur attitude à la console Dynamique du vol (SCAO). La console d'attitude s'appelle Dynamique du vol parce que l'attitude et l'orbite y sont traitées, et sa forme courte est DYN, jamais DV, parce que « DV » désigne toujours le directeur de vol. Dans le texte courant, le livre l'écrit en entier : la console Dynamique du vol (SCAO).

**L'ingénieur segment sol** ne détient aucune autorité de commande sur l'engin spatial. L'antenne, la bande de base et le réseau de la station sont commandés depuis le propre système de contrôle de la station, et le travail de l'ingénieur est de dire à la salle si la moitié sol de la liaison est prête et en bon état. Sur la boucle, l'ingénieur segment sol est la voix du réseau : « station prête », « station non prête », « porteuse perdue côté sol ». Lorsqu'un passage commence dans le silence, la première question est de savoir si la panne est au sol ou à bord (chapitre 10 et chapitre 17), et c'est ce rôle qui répond pour le sol.

### 4.3.3 Poste par poste

Le tableau 4.2 dit ce dont chaque console a la charge. Il ne peut pas montrer ce que chaque poste *protège*, c'est-à-dire ce qui tourne mal si la place est vide, ni comment le poste se comporte pendant le quart. Les limites ci-dessous sont celles d'EOSAT-1 ; elles diffèrent sur d'autres missions, mais la discipline d'un rôle, d'un mandat, d'un ensemble de télémesures et d'un ensemble de commandes est universelle.

**Le directeur de vol** protège le processus de décision. Le DV n'a la charge d'aucun sous-système, mais il détient les consultations, la déclaration d'une contingence, les jalons de phase et l'arbitrage entre les postes dont les besoins s'opposent : puissance contre charge utile, décharge du moment cinétique contre prise de vue, coupure de l'émetteur contre vidage de données. Le DV surveille des *états* plutôt que des paramètres (phase de mission, modes de l'engin spatial et des sous-systèmes, niveau d'alerte de la FDIR de bord, alarmes non acquittées, temps de passage restant au regard du plan restant) et demande aux ingénieurs de sous-système leur interprétation plutôt que d'interpréter lui-même la télémesure. Les défaillances caractéristiques du poste sont le pilotage excessif (dire aux opérateurs ce qu'ils doivent commander au lieu de leur demander leur évaluation), le silence à un moment tendu et l'octroi d'un GO sans consultation. Le DV conduit la passation de consignes (fiche NOM-012, chapitre 5, §5.8).

**La console FDIR / Systèmes** protège l'intégrité de l'exécution. À l'ESA, les contrôleurs satellite sont les « pilotes » qui commandent l'engin spatial au moyen de procédures rédigées par les ingénieurs, et l'un d'eux est toujours de service lorsque l'engin spatial est en utilisation [2]. Sur EOSAT-1, la même place détient aussi l'ordinateur de bord, la gestion de bord et la configuration de la FDIR. Elle surveille l'étape de procédure en cours, la vérification de chaque commande, les rapports de surveillance bord et les déclenchements de règles événement-action, le mode de l'ordinateur, son compteur de redémarrages et sa mémoire, ainsi que l'âge de la dernière synchronisation temporelle. Elle annonce « FDIR active » sur la boucle, identifie la fiche applicable et tient le journal d'exploitation.

**La console Puissance et thermique** protège le bilan énergétique et les limites de température. Elle sollicite le DV pour chaque relèvement sur l'échelle de délestage, car chaque niveau de délestage retire quelque chose qu'un autre poste utilise peut-être.

**La console Dynamique du vol (SCAO)** protège le pointage et le moment cinétique. Elle confirme le pointage fin à Opérations charge utile avant toute capture et fournit l'attitude et le vecteur de manœuvre à Propulsion avant toute poussée.

**La console TT&C** protège la liaison. Ses consultations sont celles qui interrompent la télémesure (un basculement de transpondeur) ou qui agissent sans elle (une commande en aveugle).

**La console Opérations charge utile** protège la charge utile et le rendement de la mission. Elle ne capture jamais sans pointage fin confirmé par la console d'attitude et sans marge de puissance confirmée par Puissance et thermique.

**La console Propulsion** protège les ergols et la poussée. Elle arme selon une séquence en deux temps assortie de verrouillages (chapitre 6, §6.8) et préserve la réserve conservée pour la poussée de retrait de service en fin de vie (chapitre 19).

### 4.3.4 Voir ou commander

Chaque console de la configuration d'EOSAT-1 voit plus qu'elle ne peut commander. La console d'attitude voit la propulsion ; la console propulsion voit la thermique (le réchauffeur du lit catalytique est un circuit thermique) ; le DV voit tout. Ce recouvrement est délibéré. Une étude des boucles vocales du contrôle de mission de la navette a constaté que les contrôleurs entretenaient leur image de la mission en grande partie en entendant le trafic des autres postes, et que la fonction la plus importante des boucles était la possibilité d'écouter sans interrompre [8]. Les synoptiques fonctionnent de la même façon. L'ingénieur charge utile qui peut voir l'état de pointage fin de la console d'attitude n'a pas besoin de le demander ; l'ingénieur propulsion qui peut voir la température du lit catalytique sait quand l'armement sera possible.

L'erreur inverse, donner à chaque console autorité sur tout, est courante dans les opérations étudiantes et dans les outils à un stade précoce. Elle paraît efficace, mais elle supprime la protection qu'apporte un périmètre de commande : un opérateur installé à la mauvaise console, ou qui a sélectionné la mauvaise console, ne peut pas envoyer une commande qui ne lui appartient pas. Le chapitre 6, §6.8, montre à quel endroit de la chaîne de commande le MCS applique ce contrôle.

---
## 4.4 Autorité

L'autorité dans un centre d'opérations répond à une seule question : qui peut décider que l'état de l'engin spatial va changer ? La réponse doit être la même à trois heures du matin au milieu d'une anomalie que pendant un passage de routine calme, et elle doit être connue de tous dans la salle avant le début du passage.

### 4.4.1 Lignes d'autorité

Dans la salle, pendant le quart, c'est le directeur de vol qui détient l'autorité. Chaque action qui modifie l'état de l'engin spatial est autorisée par le DV, et chaque titulaire de console agit sur le GO explicite du DV. Hors de la salle, deux autres lignes d'autorité existent, et la frontière entre elles doit être nette.

- L'**autorité de niveau mission** appartient au responsable de mission (ou, dans une agence, au directeur de mission et au projet). Les décisions de niveau mission sont celles qui arbitrent entre rendement de la mission et risque : tenter la première lumière avec un senseur stellaire dégradé, accepter un plan de prises de vue réduit pour ménager la batterie pendant une saison, dépenser des ergols pour une conjonction qui n'en demande peut-être pas. Le DV recommande ; le responsable de mission décide ; le DV exécute ensuite la décision dans la salle.
- L'**autorité technique** appartient aux responsables des sous-systèmes et au constructeur. Le DV ne passe pas outre l'évaluation d'un ingénieur sur ce qu'un sous-système peut supporter ; le DV décide de ce qu'il faut faire compte tenu de cette évaluation.

L'organisation de contrôle du vol de l'ESA présente les mêmes trois lignes. Le directeur des opérations de vol dirige et coordonne les opérations critiques pour la mission et encadre l'équipe de contrôle du vol ; le responsable des opérations de l'engin spatial est chargé de la définition, de la mise en œuvre et de l'exécution des opérations de la mission ; le représentant du projet représente le propriétaire du satellite [2]. Pour SMART-1, l'ESA décrit des pannes simulées difficiles résolues lors d'une réunion de concertation, la décision étant approuvée conjointement par le directeur des opérations de vol et le directeur de mission [10]. La description d'Artemis I par la NASA confie au directeur de vol la direction de l'équipe de contrôleurs de vol, d'experts techniques et de personnel d'appui, ainsi que la responsabilité des décisions en temps réel [6].

La figure 4.3 résume la structure pour EOSAT-1.

![Figure 4.3](figures/out/fig_b2_04_3_authority.png)

**Figure 4.3** — Lignes d'autorité dans le centre d'opérations d'EOSAT-1. Le directeur de vol détient l'autorité du quart sur les six consoles de commande ; le responsable de mission détient l'autorité de niveau mission et n'atteint la salle que par l'intermédiaire du directeur de vol ; l'appui technique conseille la console qui a la charge de chaque sous-système ; l'autonomie de bord (FDIR) agit sans le sol et rend compte à la console FDIR / Systèmes.

<!-- FIG: Hierarchy diagram. Top-left box "Mission Manager (mission-level decisions)" with a single line to "Flight Director (shift authority, GO/NO-GO)". FD box connects downward to six boxes: FDIR / Systems; Power & Thermal; Flight Dynamics (AOCS); TT&C; Payload Operations; Propulsion. Dashed advisory lines from a side box "Engineering support / backroom" to each of the six. Separate box at right "On-board FDIR (S12 monitors, S19 event-actions)" with an arrow "acts autonomously" to the spacecraft and a reporting arrow to FDIR / Systems. Note text: "FD may command directly in an emergency (EMG cards)". Source: §4.4; mcs/gonogo_matrix.yaml. -->

### 4.4.2 La matrice GO/NO-GO

Dire que le DV autorise chaque action qui modifie l'état ne dit pas à la salle *comment*. Qui formule la demande ? Qui d'autre doit être consulté avant que le DV ne réponde ? Quelles actions sont assez critiques pour que chaque poste doive répondre ? La configuration d'EOSAT-1 répond à ces questions dans une matrice GO/NO-GO, reproduite au tableau 4.4. Le même tableau est imprimé dans le manuel d'opérations et fourni au MCS, de sorte que, lorsqu'une consultation s'ouvre, les consoles peuvent indiquer qui doit répondre.

**Tableau 4.4** — La matrice GO/NO-GO d'EOSAT-1 : pour chaque situation, la console qui lance la consultation, les consoles qui doivent répondre et la décision du directeur de vol. Les situations critiques sont celles où chaque poste répond, ou dans lesquelles l'action interrompt la télémesure ou ne peut pas être annulée.

| Situation | Qui lance | Qui doit répondre | Décision du directeur de vol | Critique |
|---|---|---|---|---|
| Relèvement du niveau de délestage | Puissance et thermique | Les consoles dont les charges sont touchées | Autorise chaque niveau | Non |
| Changement de mode d'un sous-système | La console qui a la charge du sous-système | Directeur de vol | Autorise | Non |
| Envoi de commande en aveugle | TT&C | Directeur de vol | Autorise chaque télécommande en aveugle | Non |
| Basculement d'OBC | FDIR / Systèmes | Toutes les consoles | Autorise | **Oui** |
| Mode de repli SCAO | Dynamique du vol (SCAO) | Opérations charge utile, directeur de vol | Autorise le changement de mode | Non |
| Suspension ou reprise de la charge utile | Opérations charge utile ou Puissance et thermique | Directeur de vol | Autorise | Non |
| Basculement de transpondeur | TT&C | Directeur de vol | Autorise (la télémesure sera interrompue) | **Oui** |
| Modification d'un seuil FDIR | FDIR / Systèmes | Toutes les consoles | Autorise, pour essai uniquement | Non |
| Déploiement des antennes | TT&C | Directeur de vol | Autorise (irréversible) | **Oui** |
| Reprise après mode survie | FDIR / Systèmes | Toutes les consoles | Autorise chaque étape de reprise | **Oui** |
| Jalon de phase de mise en service | La console qui conduit la phase | Directeur de vol | Déclare le GO pour la phase suivante | Non |

Chaque passage commence aussi par une consultation qui ne figure pas dans la matrice parce qu'elle ne répond pas à une situation : la consultation d'aptitude au passage de la fiche NOM-001, dans laquelle le DV demande à chaque console son GO sur une courte liste de critères avant le début de toute activité de passage. Le chapitre 5, §5.5, donne les critères et la forme de la consultation.

### 4.4.3 Lire la matrice

Quatre schémas du tableau 4.4 se retrouvent sur chaque mission, quelle que soit la forme de sa matrice.

1. **Le responsable lance.** La consultation est lancée par la console qui a la charge du sous-système et qui enverra la commande. Le DV répond à des demandes et n'invente pas d'actions à faire exécuter par d'autres, ce qui laisse à la personne qui connaît le sous-système le soin de proposer ce qu'il faut en faire.
2. **Les personnes concernées répondent.** Un niveau de délestage est une décision de puissance, mais ses conséquences retombent sur le poste qui avait la charge de la charge électrique. L'ingénieur charge utile doit entendre que la ligne de la charge utile est sur le point d'être coupée, et il a le droit de dire « hold, capture en cours, trente secondes ». Un repli SCAO dégrade le pointage ; Opérations charge utile doit donc répondre avant que le DV ne décide.
3. **Les actions irréversibles et celles qui interrompent la télémesure sont critiques.** Le déploiement d'une antenne ne peut pas être annulé. Le basculement des transpondeurs ou de l'ordinateur de bord interrompt la télémesure : pendant quelques secondes ou quelques minutes, la salle ne verra pas du tout l'engin spatial. Ces actions exigent que toute la salle y soit prête, y compris les postes qui ne sont pas directement concernés.
4. **La reprise se fait étape par étape.** La reprise après mode survie est autorisée une étape de reprise à la fois, car chaque étape réactive quelque chose que l'engin spatial ou le sol avait une raison de couper. Une reprise autorisée d'un seul bloc est la façon la plus courante d'entrer deux fois en mode survie (chapitre 17).

### 4.4.4 Ce qu'imposent les outils et ce qu'impose l'équipe

L'autorité est imposée à deux endroits. Le MCS en impose une partie ; l'équipe impose le reste. Savoir ce qui relève de chacun compte, car une équipe qui croit que l'outil la protège relâchera une règle que l'outil ne contrôle pas en réalité.

**Imposé par l'outil sur EOSAT-1 :**

- **Périmètre de commande.** Chaque console ne peut envoyer que ses propres services et fonctions de bord (tableau 4.2). Une demande émanant de la mauvaise console est refusée avant d'être construite.
- **Identité des places.** Lorsque les places sont activées, chaque console n'a qu'un titulaire à la fois, chaque commande part au nom d'une console que détient cette personne, et le journal nomme la personne, la console et l'écran. Une console ne peut pas être retirée à son titulaire sans une demande à laquelle celui-ci répond, ou sans l'expiration d'un délai.
- **Commandes critiques en deux temps.** Les commandes marquées critiques dans la base de données des commandes (redémarrage et basculement de l'ordinateur de bord, chargement et armement d'une poussée, déclaration de phase de mission) exigent deux actions distinctes de l'opérateur, armer puis exécuter. Cela suit l'exigence d'opérabilité de l'ECSS selon laquelle les fonctions critiques pour la mission et pour la sécurité demandent au moins deux actions de commande distinctes [11]. Le chapitre 6, §6.8, décrit le mécanisme.
- **Vérification.** Les rapports d'acceptation et d'exécution de chaque commande sont suivis et affichés (chapitre 6, §6.8).

**Imposé par l'équipe :**

- **Le GO du DV.** Le mécanisme « armer puis exécuter » oblige l'opérateur à agir deux fois ; il n'insère pas le DV entre les deux actions. La règle selon laquelle rien de ce qui est marqué « à précaution » ou « critique » ne quitte la console sans un GO prononcé par le DV, et relu par son nom, est une convention de la salle.
- **Le DV ne commande pas.** L'outil permet à la console du DV d'envoyer n'importe quoi.
- **Qui doit répondre.** La matrice énumère qui doit répondre ; c'est au DV de s'assurer que ces postes l'ont fait.
- **Ce qui passe sur la boucle.** L'outil enregistre qui avait accès à chaque boucle vocale, mais rien de ce qui a été dit. La discipline du chapitre 5 relève de l'équipe.

### 4.4.5 Quand le sol n'est pas dans la boucle

Deux types d'actions se produisent sans GO du DV.

**L'autonomie de bord.** EOSAT-1 embarque 41 définitions de surveillance bord et 30 règles événement-action (29 activées au référentiel), qui surveillent paramètres et événements et déclenchent des fonctions de bord sans aucun opérateur : coupure de la charge utile sur sous-tension du bus, mode survie sur surchauffe de l'ordinateur de bord, etc. L'engin spatial agit d'abord et rend compte ensuite. Le centre d'opérations exerce son autorité sur l'autonomie de bord à deux moments : à l'avance, en convenant des règles, de leurs seuils et de celles qui sont activées, et après coup, en examinant ce qui s'est déclenché. L'ECSS exige que le segment sol puisse passer outre toute fonction autonome de bord [11] ; sur EOSAT-1, cette possibilité appartient à la console FDIR / Systèmes, et la modification d'un seuil est une situation de la matrice à part entière (tableau 4.4).

**Les urgences.** Une fiche d'urgence (EMG) est la réponse à une situation dans laquelle attendre une consultation coûterait l'engin spatial. Sur EOSAT-1, le DV est le seul poste autorisé à commander directement le mode survie d'urgence (fiche EMG-001). Les fiches d'urgence désignent quand même qui exécute chaque étape, mais la consultation est remplacée par l'ordre direct du DV, et l'ordre est consigné avec son motif. Le chapitre 19 traite des urgences ; le chapitre 17 traite de l'escalade d'une contingence vers une urgence.

---

## 4.5 Effectifs par phase

Le nombre de personnes nécessaires, et le moment où elles le sont, dépendent de quatre choses : la fréquence des contacts avec l'engin spatial, la durée pendant laquelle il peut se débrouiller seul, le risque de la phase en cours et la durée pendant laquelle les personnes peuvent bien travailler.

### 4.5.1 Ce qui détermine les effectifs

**Le profil des contacts.** Une équipe qui commande l'engin spatial doit être à la console pendant les contacts. Les cinq stations sol polaires d'EOSAT-1 offrent 103 passages en 48 heures, environ 51 par jour, avec un intervalle médian de 33 minutes entre contacts et un intervalle maximal de 79 minutes. Les passages durent 7,5 minutes en moyenne et jusqu'à 9,5 minutes. Avec les deux seules stations utilisées pendant la LEOP et la mise en service, Iqaluit et Troll, le nombre tombe à 40 passages en 48 heures, avec un intervalle médian de 84 minutes et un intervalle maximal de 147 minutes. Un quart de huit heures voit donc environ 17 contacts sur le réseau complet et environ 7 sur le réseau à deux stations : de courtes fenêtres d'activité dense, séparées par de la préparation et de l'analyse.

**L'autonomie.** Un engin spatial capable de maintenir indéfiniment un état sûr, à bilan de puissance positif et thermiquement stable n'a besoin du sol qu'au jour ouvré suivant ; un engin spatial qui en est incapable exige un roulement qui couvre chaque contact. La FDIR d'EOSAT-1 est conçue pour placer le satellite dans un état de survie à bord, de sorte que l'exploitation courante peut laisser de nombreux contacts sans personnel. Pas la LEOP : tant que les générateurs ne sont pas déployés, que l'attitude n'est pas stable et que le temps n'est pas synchronisé, il n'existe aucun état de survie sur lequel se replier.

**Le risque de la phase.** Les actions irréversibles effectuées pour la première fois (séparation, déploiement, première mise sous tension de chaque équipement, première manœuvre) demandent le plus de personnes, car c'est là que se trouvent les inconnues. L'exploitation courante répète des activités connues et en demande moins.

**L'endurance humaine.** L'attention baisse au fil d'un long quart et la nuit. Un quart doit être assez court pour que son dernier passage soit piloté avec autant de soin que le premier, et la passation entre quarts doit être planifiée comme une opération à part entière (chapitre 5, §5.8).

### 4.5.2 Profil d'effectifs d'EOSAT-1

Le tableau 4.5 présente un profil d'effectifs donné à titre d'illustration. Les nombres sont illustratifs et ne proviennent pas de la configuration : chaque mission choisit les siens, et ce choix est examiné à la revue d'aptitude opérationnelle (chapitre 12).

**Tableau 4.5** — Profil d'effectifs d'EOSAT-1 par phase de mission, à titre d'illustration. Les nombres de passages proviennent de la configuration d'orbite et de stations du simulateur ; la couverture et les nombres de consoles sont des exemples.

| Phase | Couverture | Consoles tenues pendant le quart | Appui | Pourquoi |
|---|---|---|---|---|
| Préparation (validation, simulations) | Heures ouvrées, plus journées de simulation | Les sept pendant les simulations | Constructeur, équipe du logiciel de vol | Former et certifier chaque poste avant le lancement (chapitre 13) |
| LEOP (de la séparation au pointage solaire, au temps et à l'orbite) | Continue, jour et nuit, par quarts | Les sept ; spécialiste de dynamique du vol dans la salle ; ingénieur segment sol sur la boucle | Ingénieurs du constructeur en salle arrière | Aucun état de survie tant que générateurs, attitude et temps ne sont pas établis ; environ 7 contacts par quart de huit heures sur Iqaluit et Troll |
| Mise en service (équipement par équipement) | Journées prolongées, deux quarts | DV, FDIR / Systèmes, Puissance et thermique, plus la console de l'équipement en cours de mise en service | Experts de l'équipement concerné par l'activité du jour | Chaque première mise sous tension est planifiée pendant un passage avec personnel ; entre les activités, le satellite maintient un état connu |
| Exploitation courante | Heures ouvrées pour les activités planifiées ; autres passages automatisés ou sans surveillance ; astreinte en dehors des heures ouvrées | DV et les consoles nécessaires au plan du jour, souvent cumulées (§4.6) | Ingénieur d'astreinte | Environ 17 contacts par période de huit heures sur le réseau à cinq stations ; la plupart sont de la servitude et des vidages |
| Contingence | Rappel du personnel, puis continue jusqu'à stabilisation | DV plus les consoles des sous-systèmes touchés | Salle arrière du sous-système touché | Mettre en sécurité, diagnostiquer, rétablir (chapitre 17) |
| Manœuvres et fin de vie | Campagne planifiée | DV, Dynamique du vol (SCAO), Propulsion, Puissance et thermique, TT&C | Spécialiste de dynamique du vol | Actions irréversibles avec un plan convenu (chapitre 19) |

### 4.5.3 Quarts et fatigue

Les opérations continues s'organisent couramment en trois quarts de huit heures, ou en deux quarts de douze heures avec un chevauchement. Quelle que soit l'organisation, quatre règles s'appliquent.

- **La fin du quart tombe loin des activités critiques.** Une passation au milieu d'une séquence de déploiement est un danger ; le plan place l'activité critique au milieu d'un quart, et la procédure de passation précise que le DV sortant conserve l'autorité tant qu'une anomalie en cours n'est pas stabilisée (fiche NOM-012 ; chapitre 5, §5.8).
- **Les mêmes personnes ne doivent pas enchaîner longtemps les nuits.** Les quarts de nuit dégradent davantage les performances que les quarts de jour de même durée. L'équipe des opérations de Planet indique avoir remplacé les quarts de nuit de sa flotte SkySat par un horaire régulier de journée [13].
- **L'intervalle entre les passages est du travail.** Débriefer le passage précédent, préparer le suivant et lire à l'avance la procédure suivante font partie du quart, tout comme se reposer, manger et boire.
- **Quelqu'un doit pouvoir dire « je suis trop fatigué ».** La gestion des ressources de l'équipage (chapitre 5, §5.7) demande aux membres de l'équipe de s'exprimer lorsqu'ils reconnaissent une surcharge chez eux-mêmes ou chez les autres.

### 4.5.4 Opérations sans présence et astreinte

Une fois la mission en routine, le centre d'opérations le moins coûteux est celui qui est habituellement vide. Les passages sont programmés, commandés et archivés automatiquement ; un logiciel compare la télémesure descendue au comportement attendu et n'appelle une personne que lorsque quelque chose ne correspond pas. L'exploitant commercial Planet décrit ses opérations nominales comme entièrement automatisées (commande des passages, programmation des contacts, comptes rendus sur la flotte et livraison à la chaîne de traitement des images), avec des astreintes hebdomadaires tournantes et un court point quotidien pour sa flotte d'environ 200 petits satellites d'imagerie [13].

Dans l'exploitation sans présence, les postes du tableau 4.2 existent toujours, mais leurs fonctions s'exercent à d'autres moments. L'autorité du DV s'exerce lors de l'approbation du plan automatisé ; les fonctions des consoles s'exercent lors de la rédaction et de l'examen des règles et des alertes de l'automatisation ; l'ingénieur d'astreinte devient DV lorsqu'il est appelé. Les règles qui fixent ce que l'automatisation peut faire seule (quels passages elle peut commander, quelles alarmes réveillent une personne, quelles actions attendent toujours un humain) sont des règles d'exploitation comme les autres, et doivent être validées aussi soigneusement qu'une procédure (chapitre 7).

---

## 4.6 Petites équipes

La plupart des missions de petits satellites, et toutes les missions universitaires, volent avec moins de personnes que de consoles. Les sept consoles d'EOSAT-1 sont des postes, et une même personne peut en tenir plusieurs : une équipe de trois peut les tenir toutes les sept, à condition de savoir quels cumuls sont sûrs.

### 4.6.1 Règles de cumul des postes

Cinq règles guident le cumul des postes sur un plus petit nombre de personnes.

1. **Tenir le DV à l'écart de la commande de routine le plus longtemps possible.** La valeur du DV tient à son rôle de contrôle indépendant : la personne qui n'a pas eu le nez dans le sous-système et peut demander « en est-on sûr ? ». Dès que le DV tient aussi une console de commande, chaque commande perd son second regard.
2. **Cumuler les postes qui travaillent sur les mêmes ressources.** Puissance et thermique partagent réchauffeurs et charges ; TT&C et gestion de bord partagent le stockage de bord et le temps ; attitude et charge utile partagent le pointage. Les cumuler place l'arbitrage dans une seule tête au lieu de le porter sur la boucle.
3. **Ne pas cumuler la personne qui propose une action critique et celle qui la vérifie.** La personne qui calcule une manœuvre ne doit pas être la seule à la contrôler avant l'exécution ; la personne qui envoie une commande critique ne doit pas être celle qui l'autorise.
4. **Cumuler les postes dont les périodes de pointe ne se chevauchent pas.** La propulsion n'est occupée que pendant les manœuvres planifiées, lorsque la charge utile est au repos ; cumuler les deux ne surcharge ni l'un ni l'autre.
5. **Faire tourner.** Dans une équipe où chacun porte plusieurs casquettes, tout le monde devrait apprendre chaque console. La rotation diffuse les connaissances, et la passation entre rotations est le moment où les procédures montrent si elles transmettent le savoir ou se contentent de le décrire.

### 4.6.2 Répartitions pour trois, cinq et sept personnes

Le tableau 4.6 donne une répartition pour chaque taille d'équipe. D'autres répartitions sont possibles ; chacune doit être justifiée au regard des règles du §4.6.1.

**Tableau 4.6** — Répartition des sept consoles d'EOSAT-1 sur des équipes de trois, cinq et sept personnes.

| Personne | Sept personnes | Cinq personnes | Trois personnes |
|---|---|---|---|
| 1 | Direction de vol | Direction de vol (assure aussi la liaison avec le segment sol) | Direction de vol (assure aussi la liaison avec le segment sol et la relecture du journal) ; ne tient aucune console de commande |
| 2 | FDIR / Systèmes (SPACON) | FDIR / Systèmes et TT&C | Opérateur plateforme : FDIR / Systèmes, TT&C, Puissance et thermique |
| 3 | Puissance et thermique | Puissance et thermique | Opérateur mission : Dynamique du vol (SCAO), Opérations charge utile, Propulsion |
| 4 | Dynamique du vol (SCAO) | Dynamique du vol (SCAO) | — |
| 5 | TT&C | Opérations charge utile et Propulsion | — |
| 6 | Opérations charge utile | — | — |
| 7 | Propulsion | — | — |
| Appui | Spécialiste de dynamique du vol, ingénieur segment sol, responsable de mission, chacun tenu par une personne distincte | Produits de dynamique du vol préparés par la personne 4 entre les passages | Produits de dynamique du vol préparés par la personne 3 entre les passages ; responsable de mission hors de l'équipe |

Dans l'équipe de cinq personnes, TT&C rejoint FDIR / Systèmes parce que les deux gèrent le stockage de bord, les vidages et le temps ; Propulsion rejoint Opérations charge utile parce que les deux ne sont jamais occupées en même temps, et parce que cela sépare la personne qui exécute une poussée de la personne qui la calcule à la console d'attitude. Dans l'équipe de trois personnes, l'opérateur plateforme tient tous les sous-systèmes de la plateforme et l'opérateur mission tout ce qui pointe le satellite ou utilise son pointage, tandis que le DV reste libre de toute commande, de sorte que chaque commande critique passe toujours par deux personnes.

### 4.6.3 Cumuls à éviter

Certains cumuls sont dangereux quelle que soit la taille de l'équipe.

- **Le DV et l'unique opérateur.** Si une seule personne décide et exécute, il n'y a aucun contrôle. Un passage à une seule personne est parfois inévitable en exploitation courante ; il doit alors être limité aux fiches qui ne contiennent aucune commande critique, et le journal doit être relu par une seconde personne après le passage.
- **Le DV et le diagnostic d'une anomalie.** Pendant une anomalie, le DV doit garder la vue d'ensemble, suivre le temps restant jusqu'à la LOS et décider ; un DV absorbé par le diagnostic d'une panne a cessé d'être DV. Dans une petite équipe, le DV confie le diagnostic à un opérateur et reste sur la boucle.
- **Calculer et exécuter une manœuvre.** Le vecteur de manœuvre doit être vérifié par une autre personne que celle qui arme et met à feu le propulseur.
- **Responsable de la simulation et stagiaire.** Pendant l'entraînement, la personne qui connaît la panne injectée ne doit pas tenir une console d'exploitation (§4.2.6).

### 4.6.4 Un quart à trois personnes en pratique

Considérons une équipe de trois personnes qui pilote un passage de routine d'EOSAT-1 avec vidage d'image. Avant l'AOS, le DV revoit le plan et la prédiction du passage ; l'opérateur plateforme revoit les tendances de puissance et thermiques depuis le passage précédent et le remplissage des magasins de bord ; l'opérateur mission vérifie que l'attitude est nominale et que l'image à vider se trouve dans le magasin. À l'AOS, le DV conduit la consultation d'aptitude de NOM-001, et les deux opérateurs répondent pour toutes les consoles qu'ils tiennent, console par console (« Power and thermal, go. TT&C, go. FDIR, go. »), une habitude qui garde explicite l'état de chaque console même lorsqu'une seule personne en tient trois. Pendant le passage, l'opérateur plateforme commande le changement de débit pour le vidage et l'opérateur mission surveille la vidange du magasin de la charge utile. Après la LOS, le DV rédige la synthèse du passage dans le journal et l'équipe prépare le passage suivant. La procédure est la même que pour sept personnes ; ce qui change, c'est que chaque personne parle pour plusieurs consoles et doit dire pour laquelle elle parle.

---

## 4.7 Centres d'opérations réels d'après des sources publiques

Les organisations décrites ci-dessus ne sont pas propres à EOSAT-1. Le tableau 4.7 compare quatre centres d'opérations décrits dans les sources publiques de leurs exploitants. Chacun présente un équilibre différent entre les facteurs du §4.5.

**Tableau 4.7** — Quatre centres d'opérations décrits dans des sources publiques.

| Centre | Missions | Salles et organisation | Effectifs | Source |
|---|---|---|---|---|
| ESA, ESOC (Darmstadt) | Missions robotiques de l'ESA | Une salle de contrôle principale utilisée pendant la LEOP, et des salles de contrôle dédiées plus petites depuis lesquelles chaque mission est contrôlée en exploitation courante ; le centre de contrôle ESTRACK pour les stations sol. Directeur des opérations de vol, responsable des opérations de l'engin spatial, ingénieurs d'exploitation de l'engin spatial et contrôleurs satellite, avec appui de dynamique du vol, de logiciel et technique | L'équipe de contrôle de mission travaille jour et nuit pendant la LEOP | [2][3][4] |
| NASA, Johnson Space Center (Houston) | Vols habités ; Artemis I | Salles de contrôle de vol (salle avant) appuyées par des experts installés dans des salles arrière disposées autour ; salles d'évaluation de mission pour l'appui technique | La salle de contrôle de vol de la navette accueillait une vingtaine de contrôleurs, celle de la station une douzaine ; quatorze postes de console pour Artemis I ; consoles tenues 24/7 pendant une mission | [5][6] |
| Agence spatiale canadienne (Longueuil) | Mission de la Constellation RADARSAT : trois satellites radar identiques | Installation de contrôle principale au siège de l'ASC à Longueuil, installation de contrôle de secours à Ottawa ; planification et opérations de la mission menées par l'ASC avec des partenaires industriels | Opérations menées 24/7 depuis le centre de contrôle de l'ASC | [7][12] |
| Planet (commercial) | Environ 200 petits satellites d'imagerie et 21 plus grands (2022) | Opérations de mission fortement automatisées, avec alertes au niveau de la flotte | Opérations nominales décrites comme entièrement automatisées ; astreintes hebdomadaires tournantes ; quarts de nuit supprimés pour une flotte | [13] |

La comparaison fait ressortir les points suivants.

**L'organisation suit le risque.** La NASA dote une grande salle avant et des salles arrière plus grandes encore, parce qu'un véhicule habité peut être perdu en quelques secondes. L'ESA concentre son personnel dans une grande salle pour la LEOP et répartit ensuite ses missions entre des salles plus petites. Planet, qui exploite des centaines de satellites semblables dont la perte individuelle est un risque commercial plutôt que la perte d'une mission, a automatisé ses opérations nominales et dote ses équipes pour les exceptions.

**Les fonctions sont partout les mêmes.** Chaque centre sépare l'autorité de décider de l'autorité de commander, maintient la dynamique du vol et le contrôle des stations sol comme des fonctions distinctes, et dispose d'ingénieurs qui appuient la salle de contrôle sans commander depuis elle.

**Même la routine d'une constellation radar est dominée par les exceptions.** L'ASC indique qu'au cours de sa mission, la Constellation RADARSAT a reçu plus de 30 000 messages de données de conjonction, qui ont donné lieu à environ 65 événements appelant une action et à moins de dix manœuvres d'évitement [12]. La plus grande partie de l'attention du centre d'opérations va à décider laquelle des nombreuses alertes mérite une action, et c'est ce problème que traitent la conception des alarmes du chapitre 6 et la méthode de traitement des anomalies du chapitre 17.

---

## Synthèse

| Sujet | Point clé |
|---|---|
| Finalité | Un centre d'opérations garde l'engin spatial en sécurité, le rend utile, sait où il se trouve et tient un registre ; salles, postes et règles servent ces quatre fonctions |
| Salles | Salle de contrôle principale avec affichage mural et lignes de vue du DV ; salles d'appui et salle arrière ; dynamique du vol, planification et contrôle du réseau ; salle projet ; salle de simulation ; centre de secours |
| Postes | Les sept consoles d'EOSAT-1 font référence (tableau 4.2) ; les onze rôles s'y répartissent en fonctions principales, cumulées ou d'appui (tableau 4.3) |
| Voir et commander | Chaque console voit plus qu'elle ne commande ; les périmètres de commande sont imposés par le MCS |
| Autorité | Le DV autorise chaque changement d'état dans la salle ; le responsable de mission détient les décisions de niveau mission ; la matrice GO/NO-GO (tableau 4.4) dit qui lance, qui répond et quelles situations sont critiques |
| Outils et équipe | Le MCS impose le périmètre de commande, l'identité des places, les commandes critiques en deux temps et la vérification ; le GO du DV, la retenue du DV et la discipline de boucle sont imposés par l'équipe |
| Effectifs | Déterminés par les contacts (environ 51 passages par jour sur cinq stations, 20 sur deux), l'autonomie, le risque de la phase et l'endurance ; la LEOP est continue, l'exploitation courante peut se dérouler en grande partie sans présence |
| Petites équipes | Tenir le DV à l'écart de la commande ; cumuler les postes qui partagent des ressources ou dont les périodes de pointe ne se chevauchent pas ; ne jamais laisser une même personne proposer et vérifier une action critique |
| Centres réels | L'ESA, la NASA, l'ASC et Planet diffèrent par la taille et l'automatisation, mais partagent la même séparation entre décision, commande, dynamique du vol et contrôle des stations sol |

---

## Exercices

1. **Plan de salle.** Dessinez le plan d'une salle de contrôle d'EOSAT-1 dans un espace d'enseignement de 8 m sur 10 m, avec une porte et une paroi vitrée. Placez sept consoles, un affichage mural et un espace d'observation derrière une paroi vitrée. Montrez les lignes de vue du DV, justifiez l'emplacement de chaque paire de postes qui se coordonnent (§4.2.7) et identifiez un compromis que vous avez dû faire.

2. **Répartition des rôles.** Une mission partenaire ajoute une seconde charge utile, un moniteur de spectre radiofréquence doté de son propre opérateur, et supprime la propulsion. Révisez les tableaux 4.2 et 4.3 pour cette mission : à quelle console appartient la nouvelle charge utile, que deviennent la console Propulsion et ses fonctions, et quelles situations GO/NO-GO du tableau 4.4 changent ?

3. **Qui lance ?** Pour chacune des situations suivantes, utilisez le tableau 4.4 pour indiquer qui lance la consultation, qui doit répondre et si la situation est critique : (a) l'état de charge de la batterie baisse et l'ingénieur puissance veut délester le refroidisseur de la charge utile ; (b) le senseur stellaire est ébloui et l'ingénieur SCAO veut passer dans un mode de repli à pointage solaire pendant une capture planifiée ; (c) aucune télémesure n'a été reçue deux minutes après l'AOS et l'ingénieur TT&C propose une commande en aveugle pour basculer de transpondeur. Expliquez en quoi (c) fait intervenir deux lignes de la matrice.

4. **Outil ou équipe ?** Énumérez trois règles de ce chapitre que le MCS d'EOSAT-1 impose et trois que seule l'équipe impose. Pour chaque règle imposée par l'équipe, décrivez l'erreur qui surviendrait si une équipe croyait que l'outil l'imposait, et proposez soit une modification de l'outil, soit une protection procédurale.

5. **Arithmétique des effectifs.** À l'aide des statistiques de contact du §4.5.1, estimez combien de contacts voit un seul quart de huit heures sur le réseau de LEOP à deux stations et sur le réseau de routine à cinq stations. Si un passage avec personnel demande dix minutes de préparation avant l'AOS et cinq minutes de clôture après la LOS, quelle fraction d'un quart de huit heures est consacrée aux activités liées aux passages dans chaque cas ? Que reste-t-il pour l'analyse, la planification et le repos ?

6. **Dangers des petites équipes.** Une équipe universitaire de quatre personnes propose cette répartition : la personne 1 est DV et TT&C ; la personne 2 tient FDIR / Systèmes et Puissance et thermique ; la personne 3 tient Dynamique du vol (SCAO) et Propulsion ; la personne 4 tient Opérations charge utile. Évaluez cette répartition au regard des règles du §4.6.1 et des cumuls à éviter du §4.6.3, et proposez une meilleure répartition à quatre personnes.

7. **Règles d'exploitation sans présence.** EOSAT-1 doit passer en exploitation sans surveillance pour tous les passages en dehors des heures ouvrées. Rédigez cinq règles qui définissent ce que l'automatisation peut faire sans personne (par exemple, quelles commandes elle peut envoyer, quelles alarmes appellent l'ingénieur d'astreinte, quelles actions attendent un humain) et, pour chaque règle, indiquez quelle console du tableau 4.2 aurait normalement exercé cette autorité.

8. **Comparer des centres.** Choisissez deux des centres d'opérations du tableau 4.7. En n'utilisant que les sources publiques citées, décrivez comment l'organisation des salles et les effectifs de chaque centre découlent du risque de ses missions et du nombre de ses engins spatiaux. Quelles caractéristiques adopteriez-vous pour un CubeSat universitaire, et lesquelles rejetteriez-vous ?

9. **Centre de secours.** Rédigez un plan d'une page pour poursuivre l'exploitation d'EOSAT-1 si la salle de contrôle principale devient indisponible pendant 48 heures en exploitation courante. Énumérez ce qui doit déjà exister hors site, qui décide de la relocalisation et quels passages peuvent être manqués sans risque pour le satellite, en vous appuyant sur l'argument d'autonomie du §4.5.1.

---

## Références

1. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 31 juillet 2008. [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
2. ESA, « Who does what at ESA Mission Control? » (article web), European Space Agency. [https://www.esa.int/Enabling_Support/Operations/Who_does_what_in_the_OCC](https://www.esa.int/Enabling_Support/Operations/Who_does_what_in_the_OCC)
3. ESA, « ESOC Main Control Room diagramme » (image et légende), European Space Agency, 2009. [https://www.esa.int/ESA_Multimedia/Images/2009/08/ESOC_Main_Control_Room_diagramme](https://www.esa.int/ESA_Multimedia/Images/2009/08/ESOC_Main_Control_Room_diagramme)
4. ESA, « ESA Mission Control FAQ » (page web), European Space Agency. [https://www.esa.int/Enabling_Support/Operations/ESA_Mission_Control_FAQ](https://www.esa.int/Enabling_Support/Operations/ESA_Mission_Control_FAQ)
5. NASA Johnson Space Center, *Mission Control, Houston* (fiche d'information FS-2006-03-009-JSC), NASA. [https://www.nasa.gov/wp-content/uploads/2015/05/160406main_mission_control_fact_sheet.pdf](https://www.nasa.gov/wp-content/uploads/2015/05/160406main_mission_control_fact_sheet.pdf)
6. Kraft, R. H., « Artemis I Mission Control at a Glance » (article web), NASA, 4 août 2022, mis à jour le 29 septembre 2023. [https://www.nasa.gov/missions/artemis/orion/artemis-i-mission-control-at-a-glance](https://www.nasa.gov/missions/artemis/orion/artemis-i-mission-control-at-a-glance)
7. Canadian Space Agency, « RADARSAT Constellation Mission — Components and specifications » (page web), Government of Canada. [https://asc-csa.gc.ca/eng/satellites/radarsat/components.asp](https://asc-csa.gc.ca/eng/satellites/radarsat/components.asp)
8. Patterson, E. S., Watts-Perotti, J. et Woods, D. D., « Voice Loops as Coordination Aids in Space Shuttle Mission Control », *Computer Supported Cooperative Work*, 8(4), p. 353–371, 1999. [https://doi.org/10.1023/A:1008722214282](https://doi.org/10.1023/A:1008722214282)
9. Forest, G., Apyan, A. et Hillin, A., « Flight Operations » (présentation), SGT Technology Day, Greenbelt, MD, 24 octobre 2016, NASA NTRS 20160012370. [https://ntrs.nasa.gov/citations/20160012370](https://ntrs.nasa.gov/citations/20160012370)
10. ESA, « SMART-1 simulation campaign » (article web), European Space Agency, 13 août 2003. [https://www.esa.int/Science_Exploration/Space_Science/SMART-1/SMART-1_simulation_campaign](https://www.esa.int/Science_Exploration/Space_Science/SMART-1/SMART-1_simulation_campaign)
11. ECSS, *Space engineering — Space segment operability* (ECSS-E-ST-70-11C Rev.1), ECSS Secretariat, ESA-ESTEC, 15 octobre 2025, articles 5.5.2 (télécommandes critiques) et 5.5.4 (vérification des télécommandes), et article 5.7 (autonomie de bord). [https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/](https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/)
12. Doyon, M., Abbasi, V., Saad, K. et Côté, S., « Operational Highlights from Canada's Flagship RADARSAT Constellation Mission (RCM) », *SpaceOps 2023*, Dubaï, article n° 420, 2023. [https://publications.spaceops.org/2023/download_by_id.php?id=0420](https://publications.spaceops.org/2023/download_by_id.php?id=0420)
13. McGill, L., « How to Effectively Operate 100's of Satellites: Lessons Learned from Planet Mission Operations » (présentation), Planet, juin 2022, hébergée par la NASA. [https://www.nasa.gov/sites/default/files/atoms/files/how_to_effectively_operate_100s_of_satellites_-_lessons_learned_from_planet_mission_operations.pdf](https://www.nasa.gov/sites/default/files/atoms/files/how_to_effectively_operate_100s_of_satellites_-_lessons_learned_from_planet_mission_operations.pdf)
14. Newland, F., *Concurrent Spacecraft Design*, manuel ouvert (CC BY 4.0), 2027, chapitre 17.
