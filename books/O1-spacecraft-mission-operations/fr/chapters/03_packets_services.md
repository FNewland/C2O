# Chapitre 3 — Paquets, services et vie d'une télécommande

> **Lectures préalables conseillées.** ECSS-E-ST-70-41C (*Telemetry and telecommand packet utilization*), articles 5 et 6 ; ECSS-E-ST-70-11C Rev.1 (*Space segment operability*), articles 5.4, 5.5 et 5.7 ; CCSDS 133.0-B-2 (*Space Packet Protocol*) ; CCSDS 301.0-B-4 (*Time Code Formats*). Ce chapitre s'appuie sur la pile de protocoles de la liaison spatiale présentée dans le chapitre sur le segment sol de *Conception concourante d'engins spatiaux*, ainsi que sur les sous-systèmes et l'échelle de débits d'EOSAT-1 du chapitre 2. Les couches radiofréquence, de modulation et de codage de canal situées sous les paquets font l'objet de *Signals from Orbit* (« Les signaux venus de l’orbite ») ; ce chapitre ne descend que jusqu'aux trames de transfert qu'un opérateur doit savoir reconnaître. Le système de contrôle de mission qui construit, envoie et vérifie les télécommandes est décrit au chapitre 6.

Tout échange entre le sol et EOSAT-1 est un paquet. Une télécommande est un paquet que le sol envoie pour demander au satellite de faire quelque chose ; un rapport de télémesure est un paquet que le satellite envoie pour dire ce qu'il a fait, ce qu'il a vu ou dans quel état il se trouve. La norme d'utilisation des paquets (PUS) de l'ECSS organise ces paquets en services, de sorte qu'une demande de commutation d'un réchauffeur, un rapport de tension de batterie et un refus d'exécuter une commande ont chacun une forme définie et une signification définie. C'est le système de contrôle de mission qui écrit les paquets ; l'opérateur en lit les conséquences à chaque passage : un rapport de vérification, un événement, un code d'échec, une lacune dans un compteur de séquence, une datation qui semble fausse. Ce chapitre donne le point de vue de l'opérateur sur cette machinerie. Il explique les paquets spatiaux et, brièvement, les trames qui les transportent ; décrit les services PUS qu'EOSAT-1 met en œuvre et l'usage qu'en fait un opérateur ; suit une télécommande depuis l'étape de procédure jusqu'à la confirmation en télémesure ; explique le temps bord et la façon dont le sol le corrèle avec l'UTC ; et compare les trois façons dont EOSAT-1 peut agir sans le sol.

## Objectifs d'apprentissage

À la fin de ce chapitre, vous serez capable de :

1. Identifier les champs d'un paquet spatial et des en-têtes secondaires PUS qu'utilise un opérateur, et interpréter une lacune dans un compteur de séquence de paquets
2. Choisir le service et le sous-type PUS correspondant à une tâche opérationnelle donnée sur EOSAT-1, et reconnaître les sous-types propres à la mission qu'EOSAT-1 ajoute à l'ECSS-E-ST-70-41C
3. Suivre une télécommande à travers ses étapes au sol et à bord, et interpréter chaque rapport de vérification et chaque code d'échec qu'elle peut produire
4. Calculer l'écart entre le temps bord et le temps sol à partir d'un rapport de temps, le juger par rapport à la dérive attendue, et décider s'il faut le corriger
5. Comparer les procédures sol, les télécommandes datées, les procédures de contrôle bord et les règles événement-action, et choisir la bonne pour une tâche

---

## 3.1 Les couches, et la place de l'opérateur

Les données échangées entre le sol et un engin spatial traversent une pile de couches, dont chacune remplit une fonction. La figure 3.1 montre la pile d'EOSAT-1.

<!-- FIG: Vertical protocol stack for EOSAT-1, top to bottom, with the operator's focus shaded: (1) Applications and PUS services (telecommands as requests, telemetry as reports: services 1, 2, 3, 5, 6, 8, 9, 11, 12, 13, 15, 17, 18, 19, 20); (2) Space packets (CCSDS 133.0-B-2: primary header with APID and sequence count; PUS secondary header with service, subtype and on-board time); (3) Transfer frames (TM: CCSDS 132.0-B-3 frames of 1115 octets on virtual channels 0 real-time, 1 playback, 7 idle; TC: CCSDS 232.0-B-4 frames carried in CLTUs); (4) Synchronisation and channel coding (TM: attached sync marker, Reed-Solomon and convolutional coding, CCSDS 131.0-B-5; TC: BCH code blocks, CCSDS 231.0-B-4); (5) RF and modulation (S-band, BPSK/QPSK). A bracket on the right: layers 1-2 "this chapter", layer 3 "this chapter, briefly", layers 4-5 "Signals from Orbit". Data source: sim/configs/eosat1/manual/11_rf_simulation.md §4, subsystems/ttc.yaml, CCSDS documents named. House style. -->

![Figure 3.1](figures/out/fig_b2_03_1_link_layers.png)

**Figure 3.1** — Les couches de la liaison spatiale d'EOSAT-1. Les opérateurs travaillent surtout dans les deux couches supérieures, paquets et services ; ils doivent savoir reconnaître les trames de transfert et leurs canaux virtuels ; les couches de synchronisation, de codage et radio situées en dessous relèvent de *Signals from Orbit*.

Les étapes de procédure sont rédigées en termes de services, et chaque contrôle porte sur le contenu des paquets. La couche trame devient visible surtout lorsqu'elle pose problème : trames qui échouent à leurs contrôles, relecture qui ressemble à du temps réel, commande émise mais jamais reçue. Les couches inférieures apparaissent à l'opérateur sous la forme de quelques valeurs sur l'affichage de la station (accrochage, puissance du signal, taux d'erreur binaire).

*[Source : CCSDS 133.0-B-2 §2 ; CCSDS 132.0-B-3 ; CCSDS 232.0-B-4 ; *Conception concourante d'engins spatiaux*, chapitre 17 §17.3]*

---

## 3.2 Paquets spatiaux

### 3.2.1 L'en-tête primaire

Chaque rapport de télémesure et chaque télécommande d'EOSAT-1 est un paquet spatial CCSDS. Le protocole de paquets spatiaux définit un en-tête primaire de six octets suivi d'un champ de données de 1 à 65 536 octets ; un paquet compte donc entre 7 et 65 542 octets. Quatre champs de l'en-tête primaire importent aux opérateurs.

- Le **type de paquet** indique si le paquet est de la télémesure (provenant du satellite) ou une télécommande (destinée au satellite).
- L'**identifiant de processus applicatif (APID)**, sur 11 bits, désigne le processus de bord qui a produit un rapport ou qui doit exécuter une commande. EOSAT-1 utilise un APID pour son logiciel applicatif et un autre pour son chargeur d'amorçage. Les deux sont faciles à distinguer au sol, et un opérateur qui voit arriver des rapports balise depuis l'APID du chargeur d'amorçage sait immédiatement que l'ordinateur a redémarré.
- Le **compteur de séquence de paquets**, sur 14 bits, augmente d'une unité pour chaque paquet que la source envoie sur cet APID et revient à zéro après 16 383. Un saut du compteur signifie que des paquets ont été perdus entre le satellite et le sol, ou n'ont jamais été produits. Un retour à une valeur basse signifie que la source a redémarré.
- La **longueur des données du paquet** donne la longueur de ce qui suit.

*[Source : CCSDS 133.0-B-2, §4.1.2–§4.1.3 (structure du paquet, APID, compteur de séquence de paquets)]*

Le compteur de séquence répond à la question « ai-je manqué quelque chose ? ». Une lacune pendant un passage faible, avec des trames qui échouent à leurs contrôles, est un problème de liaison ; une lacune avec une liaison propre est un problème de bord, des paquets jamais produits ou perdus à bord. EOSAT-1 présente le second cas s'il est maintenu au palier de 1 kbit/s avec toute la servitude activée : le retard s'accumule et les paquets les plus anciens sont perdus (chapitre 2).

### 3.2.2 L'en-tête secondaire PUS

Après l'en-tête primaire, un paquet PUS porte un en-tête secondaire qui indique à quel service il appartient et, pour la télémesure, quand il a été produit.

- Dans un paquet de **télémesure**, l'en-tête secondaire porte la version PUS, le **type de service** et le **sous-type de message**, ainsi que le **temps bord** auquel le paquet a été produit. L'ECSS-E-ST-70-41C prévoit aussi un compteur de types de messages et un identifiant de destination.
- Dans un paquet de **télécommande**, il porte la version PUS, les **indicateurs d'acquittement**, le type et le sous-type de service, et un identifiant de source. Les quatre indicateurs d'acquittement indiquent au satellite quels rapports de vérification le sol souhaite : acceptation réussie, début d'exécution réussi, progression réussie et fin d'exécution réussie. Les échecs sont toujours signalés.

EOSAT-1 utilise une forme réduite des deux en-têtes. Son en-tête de télémesure porte la version PUS, le type de service, le sous-type et une datation de six octets (quatre octets de secondes entières et deux de fractions) ; son en-tête de télécommande porte la version, le type de service et le sous-type, et aucune datation. EOSAT-1 renvoie des rapports d'acceptation, de début et de fin d'exécution pour chaque télécommande, et des rapports de progression pour les commandes qui s'exécutent par étapes, quoi que demande le sol. Une mission est libre d'adapter ainsi les en-têtes, pourvu qu'elle déclare ce qu'elle fait ; un opérateur doit connaître cette adaptation, car elle décide de ce que le sol peut voir et de ce qu'il ne peut pas voir.

*[Source : ECSS-E-ST-70-41C, articles 7.4.3 et 7.4.4 (champs de données des paquets de télémesure et de télécommande, dont les indicateurs d'acquittement) ; sim/configs/eosat1/manual/12_time_and_clocks.md §3 ; sim/docs/PUS_SERVICE_REFERENCE.md (cycle de vie du service 1)]*

**Les télécommandes ne portent pas de datation.** Une télécommande s'exécute dès qu'elle est acceptée. Si le sol veut qu'une commande soit exécutée plus tard, il l'enveloppe dans une demande de programmation du service 11 (§3.4.7), qui porte l'heure d'exécution.

**Chaque paquet de télémesure porte son heure de production.** La télémesure stockée en dépend. Un rapport de servitude relu trois heures après sa production porte le temps bord auquel il a été échantillonné, et le sol le range dans l'archive à cette heure, corrigée en UTC (§3.6), et non à l'heure de son arrivée.

---

## 3.3 Les trames, au niveau dont les opérateurs ont besoin

Les paquets ne voyagent pas seuls. Sur la liaison descendante, ils sont regroupés dans des **trames de transfert de télémesure** de longueur fixe ; sur la liaison montante, chaque télécommande est portée par une **trame de transfert de télécommande**, enveloppée dans une unité codée pour l'émission. Trois aspects de la couche trame apparaissent en exploitation.

**Canaux virtuels.** Une liaison descendante est divisée en canaux virtuels, chacun avec son propre compteur de trames. EOSAT-1 utilise le canal virtuel 0 pour la télémesure en temps réel, le canal virtuel 1 pour la relecture de la télémesure stockée et le canal virtuel 7 pour les trames de remplissage qui occupent la liaison lorsqu'il n'y a rien à envoyer. Le canal virtuel compte parce qu'un paquet relu est, octet pour octet, le paquet qui a été stocké : sans lui, le sol ne pourrait pas distinguer une alarme vieille de trois heures d'une nouvelle. Les trames de télémesure d'EOSAT-1 font 1115 octets.

**Compteurs de trames et contrôles.** Chaque trame porte un compteur et un champ de contrôle d'erreur. Des trames qui échouent à leur contrôle, ou un saut du compteur de trames du canal virtuel, indiquent à l'opérateur que des données ont été perdues sur la liaison, et non à bord.

**Acceptation des trames de télécommande.** Le CCSDS définit un protocole de retransmission des trames de télécommande, la procédure d'exploitation des communications (COP-1). Dans son service à contrôle de séquence, le sol numérote chaque trame, le satellite indique quelle trame il attend ensuite dans un mot de contrôle de liaison porté par les trames descendantes, et le sol renvoie tout ce qui n'a pas été acquitté ; un service accéléré envoie les trames une seule fois, sans retransmission, pour les cas où le service normal ne peut pas fonctionner. La COP-1 confirme qu'une trame a atteint le récepteur du satellite ; elle ne dit pas si la commande qu'elle contient a été acceptée par le logiciel de bord. C'est le rôle du service 1 (§3.4.1). Le simulateur d'EOSAT-1 modélise le codage des trames de télécommande mais pas la retransmission COP-1 ; dans ce livre, une télécommande qui atteint le satellite est donc soit acceptée, soit refusée au niveau du paquet.

*[Source : CCSDS 132.0-B-3 (canaux virtuels ; champ de contrôle opérationnel) ; CCSDS 232.0-B-4 §2.2.2 (services de type A et de type B) ; CCSDS 232.1-B-2 §2.2 (services à contrôle de séquence et accéléré ; mot de contrôle de liaison) ; sim/configs/eosat1/manual/11_rf_simulation.md §4.1–§4.3]*

Le codage situé sous les trames, les marqueurs de synchronisation attachés et les codes Reed–Solomon, convolutifs et BCH, détermine le nombre d'erreurs binaires auquel la liaison peut résister. L'opérateur en voit l'effet sous la forme d'un taux d'erreur binaire et d'un compte d'erreurs de trames sur l'affichage de la station, et dans la colonne codage de l'échelle de débits (chapitre 2). Le reste relève de *Signals from Orbit*.

---

## 3.4 La norme d'utilisation des paquets pour les opérateurs

### 3.4.1 Services, requêtes et rapports

L'ECSS-E-ST-70-41C organise tout ce qu'un engin spatial fait avec le sol en **services**. Chaque service a un numéro et contient des **types de messages**, identifiés par un numéro de sous-type. Un type de message envoyé par le sol est une **requête** (une télécommande) ; un type de message envoyé par le satellite est un **rapport** (de la télémesure). Ce livre les écrit TC[s,st] et TM[s,st], où s est le service et st le sous-type : TC[3,27] est la requête d'un rapport de servitude ponctuel, et TM[3,25] est le rapport de servitude lui-même.

La norme définit plus de vingt services et des centaines de types de messages, bien plus que n'en a besoin un seul engin spatial. Une mission choisit les services, et les sous-types en leur sein, qu'elle mettra en œuvre, déclare ses éventuelles extensions et publie le résultat. Ce choix fait partie de la définition de l'opérabilité du chapitre 1 : l'ECSS-E-ST-70C demande au projet de définir les services de bord, avec leurs requêtes et leurs rapports, dans le cadre de l'interface opérationnelle entre l'engin spatial et le sol.

*[Source : ECSS-E-ST-70-41C, articles 5 et 6 ; ECSS-E-ST-70C, article 5.2.2.3 (définition des services d'exploitation de la mission à bord)]*

Le tableau 3.1 énumère les services qu'EOSAT-1 met en œuvre et l'usage qu'en fait un opérateur. La base de données de télécommandes d'EOSAT-1 contient 220 télécommandes réparties entre ces services ; 120 d'entre elles sont des fonctions du service 8.

**Tableau 3.1** — Services PUS mis en œuvre par EOSAT-1, avec les types de messages que rencontre un opérateur.

| Service | Nom ECSS | Usage pour l'opérateur | Requêtes d'EOSAT-1 | Rapports d'EOSAT-1 |
|---|---|---|---|---|
| 1 | Vérification des requêtes | Savoir si chaque commande a été acceptée, a commencé, a progressé et s'est terminée | — | TM[1,1]–TM[1,5], TM[1,7], TM[1,8] |
| 2 | Accès aux équipements | Mettre un équipement individuel en marche ou à l'arrêt en dessous des fonctions de sous-système (mise en service et contingence) | TC[2,1], TC[2,8] | TM[2,9] |
| 3 | Servitude | Rapports d'état des sous-systèmes, périodiques et à la demande | TC[3,5], TC[3,6], TC[3,27], TC[3,31] | TM[3,25] |
| 5 | Signalement d'événements | Rapports autonomes des changements d'état et des anomalies, par gravité | TC[5,5], TC[5,6] | TM[5,1]–TM[5,4] |
| 6 | Gestion de la mémoire | Charger, vider et contrôler la mémoire de bord (correctifs logiciels, tables) | TC[6,2], TC[6,5], TC[6,9] | TM[6,6], TM[6,10] |
| 8 | Gestion des fonctions | Exécuter une fonction de bord nommée : presque toute la commande des sous-systèmes | TC[8,1] | — |
| 9 | Gestion du temps | Lire et régler l'horloge de bord | TC[9,128], TC[9,129] | TM[9,2] |
| 11 | Programmation temporelle | Charger des commandes pour une exécution ultérieure à un temps bord donné | TC[11,1]–TC[11,5], TC[11,16] | TM[11,10], TM[11,128] |
| 12 | Surveillance bord | Contrôle des limites à bord, avec rapports lors du franchissement d'une limite | TC[12,1], TC[12,2], TC[12,5], TC[12,6], TC[12,8], TC[12,15], TC[12,16] | TM[12,9], TM[12,12] |
| 13 | Transfert de gros paquets | Télécharger les produits d'image par blocs (schéma propre à EOSAT-1, tableau 3.2) | TC[13,128], TC[13,130], TC[13,132], TC[13,133] | TM[13,129], TM[13,131], TM[13,134] |
| 15 | Stockage et restitution à bord | Gérer les magasins de paquets et les relire | TC[15,1], TC[15,2], TC[15,11], TC[15,12], TC[15,128] | TM[15,13] |
| 17 | Test | Contrôler la chaîne de commande de bout en bout | TC[17,1] | TM[17,2] |
| 18 | Procédure de contrôle bord | Lancer, arrêter et charger les procédures de bord | TC[18,1]–TC[18,4], TC[18,8] | TM[18,9] |
| 19 | Événement-action | Réponses autonomes aux événements | TC[19,1], TC[19,2], TC[19,4], TC[19,5], TC[19,10] | TM[19,11] |
| 20 | Gestion des paramètres | Lire et régler des paramètres individuels | TC[20,1], TC[20,3] | TM[20,2] |

*[Source : sim/docs/PUS_SERVICE_REFERENCE.md (vue d'ensemble des services) ; sim/configs/eosat1/commands/tc_catalog.yaml (220 commandes ; 120 fonctions du service 8 ; numérotation conforme à l'ECSS-E-ST-70-41C) ; mcs/pus_services.yaml ; ECSS-E-ST-70-41C, article 6 (noms des services)]*

### 3.4.2 Sous-types propres à la mission

EOSAT-1 utilise les numéros de la norme partout où la norme définit la requête ou le rapport : TC[3,27] est la requête de servitude ponctuelle, TC[8,1] est « exécuter une fonction », TC[11,4] insère une activité dans le plan bord et TC[20,1] lit un paramètre, exactement comme dans l'ECSS-E-ST-70-41C. Lorsque EOSAT-1 a besoin d'une capacité que la norme ne définit pas, il utilise un sous-type égal ou supérieur à 128, la plage que la norme laisse aux missions. Le tableau 3.2 les énumère.

**Tableau 3.2** — Sous-types propres à la mission d'EOSAT-1.

| Service | Types de messages d'EOSAT-1 | Pourquoi les types de la norme ne sont pas utilisés |
|---|---|---|
| 9 | TC[9,128] règle l'horloge de bord ; TC[9,129] demande un rapport de temps, auquel répond le TM[9,2] standard | La norme définit le signalement du temps, y compris une requête qui fixe la cadence des rapports de temps, mais aucune requête qui règle l'horloge |
| 11 | TM[11,128] acquitte une insertion et renvoie l'identifiant qui permet de supprimer cette seule activité avec TC[11,5] | La norme ne confirme une insertion que par les rapports de vérification du service 1 |
| 13 | TC[13,128] ouvre une session de téléchargement pilotée par le sol pour une image stockée ; TC[13,130] demande un bloc, auquel répond TM[13,131] ; TC[13,132] ferme la session ; TC[13,133] en signale l'avancement ; TM[13,129] et TM[13,134] répondent aux requêtes d'ouverture et d'avancement | Le service 13 de la norme découpe un message trop grand pour un paquet en parties et les envoie dans l'ordre ; il n'a pas de requête de bloc pilotée depuis le sol |
| 15 | TC[15,128] vide un magasin de paquets entier et le purge | Les restitutions de la norme relisent un magasin par plage de temps ou à partir d'un point de départ de restitution, et la purge d'un magasin est une requête distincte |

*[Source : commands/tc_catalog.yaml (note d'en-tête sur les sous-types propres à la mission) ; sim/docs/PUS_SERVICE_REFERENCE.md (vue d'ensemble des services ; services 9, 11, 13 et 15) ; ECSS-E-ST-70-41C, articles 6 et 8 (types de messages des services 9, 11, 13 et 15)]*

Chaque mission adapte le PUS. La norme est rédigée comme un menu : une mission choisit les services et les sous-types dont son engin spatial a besoin, ajoute les siens là où le menu n'offre rien de convenable, et simplifie le contenu des paquets à ce que son ordinateur et sa liaison peuvent se permettre. Un petit engin spatial omet la plupart des sous-types facultatifs ; une mission dotée d'une charge utile inhabituelle ajoute ses propres services ou sous-types ; et certaines missions conservent la numérotation d'une version antérieure de la norme ou d'une plateforme héritée, afin de réutiliser les outils et les procédures sol existants. La règle qui rend l'adaptation sûre est qu'elle soit déclarée : la définition des services propre à la mission dit quels types de messages existent et ce que fait chacun, et la base de données, les synoptiques et les fiches sont tous construits à partir d'elle.

Pour l'opérateur, cela signifie apprendre chaque type de message dans la définition propre à la mission, plutôt que de mémoire à partir de la norme ou d'une mission précédente. Des numéros qui semblent familiers peuvent faire autre chose, ou rien du tout : sur EOSAT-1, TC[11,3] réinitialise le plan bord, supprime toutes les commandes programmées et laisse le plan bord désactivé jusqu'à ce que TC[11,1] le réactive, et la base de données le classe comme commande à précaution ; un sous-type que le satellite ne met pas en œuvre, comme un numéro retenu d'une autre mission, est refusé à l'acceptation avec TM[1,2] et ne fait rien du tout. Les fiches, les synoptiques et les bases de données doivent être construits à partir de la définition propre à la mission et vérifiés par rapport à elle.

### 3.4.3 Service 1 : vérification des requêtes

Le service 1 est le moyen par lequel le satellite dit au sol ce qu'il est advenu de chaque télécommande. La norme définit quatre étapes, chacune avec un rapport de succès et un rapport d'échec :

- **acceptation** : la commande a été reçue, contrôlée et jugée valide (TM[1,1]), ou rejetée (TM[1,2]) ;
- **début d'exécution** : l'exécution a commencé (TM[1,3]) ou n'a pas pu commencer (TM[1,4]) ;
- **progression** : une étape d'une exécution en plusieurs étapes s'est achevée (TM[1,5]) ou a échoué (TM[1,6]) ;
- **fin d'exécution** : l'exécution s'est terminée (TM[1,7]) ou a échoué (TM[1,8]).

Chaque rapport identifie la commande à laquelle il se rapporte par l'APID et le compteur de séquence de la commande, de sorte que le sol peut associer chaque rapport à la commande qui l'a provoqué. Chaque rapport d'échec porte un code d'échec.

*[Source : ECSS-E-ST-70-41C, article 6.1 (vérification des requêtes) et article 8.1 (types de messages TM[1,1]–TM[1,8])]*

EOSAT-1 utilise un petit vocabulaire partagé de codes d'échec, le même à bord et au sol, afin que les deux ne puissent pas diverger. Le tableau 3.3 les reformule.

**Tableau 3.3** — Codes d'échec des télécommandes d'EOSAT-1.

| Signification | Cause typique |
|---|---|
| Échec générique ou service inconnu | Un service que le satellite ne met pas en œuvre |
| Sous-type inconnu | Un sous-type que le service ne met pas en œuvre |
| Paramètre ou longueur de données invalide | Un argument hors plage ou une commande mal formée |
| Sous-système non alimenté ou inaccessible | La ligne d'alimentation de l'équipement visé est coupée, ou son bus est hors service |
| Invalide dans le mode courant | Une commande non autorisée dans le mode actuel de l'équipement |
| Non autorisé dans le chargeur d'amorçage | Toute commande hors du jeu du chargeur d'amorçage alors que l'ordinateur est dans le chargeur d'amorçage |
| Non autorisé dans l'état courant | Une condition non remplie : un verrouillage, une condition de l'échelle de débits, une condition de phase |

*[Source : sim/docs/PUS_SERVICE_REFERENCE.md, service 1 (codes d'échec et avis d'échec)]*

Le dernier code couvre de nombreuses conditions différentes ; le code seul ne dit donc pas à l'opérateur laquelle n'était pas remplie. EOSAT-1 ajoute par conséquent un court motif en texte à chaque rapport d'échec, dans le champ facultatif d'avis d'échec que la norme autorise, et déclenche un événement, COMMAND_REJECTED, qui porte l'identité de la commande, le code et le même motif. Le rejet apparaît alors dans le journal des événements et dans le journal des alarmes en plus d'apparaître en regard de la commande. L'opérateur lit donc le motif en texte, car le code seul est ambigu. Une conception qui ne signale que le code laisse l'opérateur deviner ; le parcours opérationnel de la conception de *Conception concourante d'engins spatiaux* consigne exactement cette lacune parmi ses constats pour EOSat-3U.

La norme d'opérabilité demande davantage que des rapports : elle exige que l'exécution de chaque télécommande puisse aussi être vérifiée dans des données de servitude produites chaque fois que la commande peut être exécutée. Un rapport de fin d'exécution dit que le logiciel a terminé ; la servitude dit que le matériel a fait ce qui lui était demandé (§3.5).

*[Source : ECSS-E-ST-70-11C Rev.1, article 5.5.4 (vérification des télécommandes)]*

### 3.4.4 Service 3 : servitude

Les rapports de servitude sont la déclaration courante que fait le satellite de son propre état. Chaque rapport a une structure, une liste fixe de paramètres, et il est produit soit périodiquement à un intervalle de collecte fixé, soit une seule fois sur demande.

EOSAT-1 définit onze structures de rapport : puissance toutes les 1 s ; attitude et détermination d'attitude toutes les 4 s ; gestion de la puissance, plateforme, charge utile, radio, propulsion et navigation GPS toutes les 8 s ; thermique toutes les 60 s ; et balise toutes les 30 s. Seuls le rapport de puissance et la balise sont activés au démarrage du logiciel applicatif ; tous les autres rapports sont activés par commande pendant la LEOP et la mise en service. Ce choix par défaut est délibéré : activer un rapport est une étape de mise en service qui prouve que le sous-système est vivant et que sa télémesure est cohérente, et un opérateur qui constate l'absence du rapport d'attitude après un redémarrage doit d'abord vérifier s'il a été réactivé.

L'opérateur active et désactive les rapports périodiques, modifie leur intervalle et demande des rapports ponctuels. La requête ponctuelle, TC[3,27], est la commande la plus utilisée dans les procédures : avant une décision, la fiche demande un rapport récent plutôt que de se fier à une valeur qui peut dater d'un intervalle entier. Les changements d'intervalle se font avec NOM-005 et doivent être vérifiés par rapport à chaque procédure qui s'appuie sur le rapport, car un délai prévu pour un rapport toutes les 8 s échoue si le rapport est ralenti à 60 s.

*[Source : journal des valeurs (Housekeeping) ; telemetry/hk_structures.yaml ; simulation.yaml default_enabled_sids ; ECSS-E-ST-70-41C, article 6.3]*

### 3.4.5 Service 5 : signalement d'événements

Les événements sont des rapports que le satellite produit lorsqu'il se passe quelque chose, plutôt que selon un calendrier : un changement de mode, une entrée en éclipse, une limite franchie, un délestage, une commande rejetée, un redémarrage. Le sous-type du rapport d'événement est sa gravité : TM[5,1] information, TM[5,2] anomalie de faible gravité, TM[5,3] moyenne et TM[5,4] haute. Le sol peut désactiver et réactiver la production d'événements individuels avec TC[5,6] et TC[5,5].

Les événements sont le moyen le plus rapide de savoir ce qui s'est passé entre les passages, puisque les événements de haute gravité sont aussi conservés dans un magasin d'alarmes de bord, et c'est à eux que réagit l'autonomie du satellite (§3.7.5). Désactiver un événement pour supprimer du bruit désactive aussi toutes les règles qui y auraient réagi.

*[Source : ECSS-E-ST-70-41C, article 6.5 et article 8.5 ; sim/docs/PUS_SERVICE_REFERENCE.md, services 5 et 15]*

### 3.4.6 Services 6, 8, 17 et 20 : mémoire, fonctions, test et paramètres

**Le service 8, gestion des fonctions,** porte la plus grande partie de la commande. Une requête unique, TC[8,1], « exécuter une fonction », désigne une fonction de bord et ses arguments. EOSAT-1 compte 120 fonctions, de la commutation d'une ligne d'alimentation au réglage du mode d'attitude, en passant par le déploiement d'une aile, l'armement de la propulsion ou la déclaration de la phase de mission. Chaque commande de sous-système du chapitre 2 est une fonction du service 8. La base de données attribue à chacune une criticité (normale, à précaution ou critique) ; le chapitre 6 explique comment le système de contrôle de mission les traite.

**Le service 6, gestion de la mémoire,** charge de la mémoire brute (TC[6,2]), la vide (TC[6,5], auquel répond TM[6,6]) et la contrôle (TC[6,9], auquel répond TM[6,10]), pour les correctifs logiciels et les tables (NOM-006) ; EOSAT-1 refuse les chargements hors des zones déclarées inscriptibles. Un chargement critique est vérifié avant d'être activé : chargement, somme de contrôle, comparaison avec la copie sol, puis basculement.

**Le service 17, test,** n'a qu'une requête sur EOSAT-1, le test de présence TC[17,1], auquel répond TM[17,2], qui ne porte que sa datation. Son arrivée prouve toute la chaîne, du sol à l'ordinateur et retour, sans rien modifier à bord ; il ouvre de nombreux passages et toutes les fiches de reprise de la liaison.

**Le service 20, gestion des paramètres,** lit (TC[20,1], auquel répond TM[20,2]) et règle (TC[20,3]) des paramètres individuels : une lecture donne une valeur qui ne figure dans aucun rapport de servitude, ou une valeur récente ; un réglage modifie directement un gain, un seuil ou un étalonnage et se fait toujours depuis une fiche.

*[Source : commands/tc_catalog.yaml ; sim/docs/PUS_SERVICE_REFERENCE.md, services 6, 8, 17 et 20 ; ECSS-E-ST-70-11C Rev.1, article 5.5.2 (commande d'exécution distincte pour les chargements critiques) ; ECSS-E-ST-70-41C, articles 6.6, 6.8, 6.17 et 6.20]*

### 3.4.7 Service 11 : programmation temporelle

Le service 11 permet au sol de charger des télécommandes dans un plan bord pour une exécution ultérieure. Une requête d'insertion, TC[11,4], porte une heure d'exécution en temps bord et la télécommande complète à libérer ; EOSAT-1 acquitte chaque insertion avec TM[11,128], qui renvoie un identifiant dont le sol peut se servir pour supprimer plus tard cette seule commande (TC[11,5]). Lorsque l'heure arrive, la commande stockée est distribuée exactement comme si elle venait d'arriver du sol, passe les mêmes contrôles d'acceptation et produit ses propres rapports de vérification. Le sol peut supprimer une commande, désactiver et activer le plan bord, le réinitialiser (TC[11,3], qui supprime toutes les commandes et laisse le plan bord désactivé) et demander un rapport de son contenu (TC[11,16], auquel répond TM[11,10]).

Trois propriétés du plan bord en déterminent l'usage.

- **Il fonctionne sur l'horloge de bord.** Une commande datée de 14:00:00 s'exécute quand le satellite croit qu'il est 14:00:00. Si l'horloge avance de 40 s, la commande s'exécute 40 s trop tôt (§3.6.5).
- **Il ne peut prendre aucune décision.** Une télécommande datée ne peut ni contrôler la télémesure ni attendre un GO. Lorsqu'une procédure sol est convertie en plan bord, ses contrôles de télémesure et ses points d'attente disparaissent, et les outils d'EOSAT-1 en avertissent.
- **Il exécute, que quelqu'un écoute ou non.** Un vidage de magasin de paquets programmé à une heure hors contact vide quand même le magasin ; les paquets sont émis vers personne et perdus.

Le chapitre 8 montre comment le planificateur construit et charge les plans bord.

*[Source : ECSS-E-ST-70-41C, article 6.11 ; sim/docs/PUS_SERVICE_REFERENCE.md, services 11 et 15 ; manual/12_time_and_clocks.md §10]*

### 3.4.8 Service 12 : surveillance bord

Le service 12 contrôle les paramètres par rapport à des limites à bord, à chaque cycle de traitement, que le sol soit en contact ou non. Lorsqu'un paramètre surveillé passe en violation, le satellite émet un rapport de transition de contrôle (TM[12,12]) et un événement ; lorsqu'il revient, un autre rapport de transition de contrôle, marqué comme retour au nominal, et un autre événement. Les rapports ne sont émis qu'à la transition : un paramètre qui reste hors limites pendant une heure produit un seul rapport.

EOSAT-1 embarque 41 définitions de surveillance, 30 de gravité avertissement et 11 de gravité alarme, couvrant l'état de charge de la batterie, la tension du bus, les vitesses des roues, le moment cinétique, l'erreur de pointage, les températures, la marge de liaison, etc. Une définition peut vérifier qu'une valeur reste dans une bande (contrôle absolu) ou que sa variation entre deux échantillons reste dans une bande (contrôle de variation). Une définition peut aussi exiger plusieurs violations consécutives avant de signaler, pour rejeter le bruit, et porter une condition de validité afin de n'être contrôlée que lorsque cela a un sens : les limites de température du plan focal, par exemple, ne sont contrôlées que lorsque la charge utile est alimentée ou que le refroidisseur fonctionne. Une surveillance dont la condition de validité est fausse est ignorée et ne signale aucune violation.

Le sol peut activer et désactiver la surveillance dans son ensemble ou définition par définition, ajouter et supprimer des définitions et demander un rapport. Désactiver une surveillance fait aussi taire toutes les règles événement-action qui en dépendent. La fiche de mise en service COM-008 configure et vérifie la protection contre les pannes ; ensuite, une modification d'une surveillance est maîtrisée comme une modification de procédure. Les limites de bord protègent le satellite lorsque le sol est absent ; les limites sol avertissent l'opérateur lorsqu'il est présent (chapitre 6). Sur EOSAT-1, elles sont alignées là où cela compte : l'avertissement de tension du bus à bord et la limite jaune au sol sont tous deux à 28,4 V.

*[Source : monitoring/s12_definitions.yaml (41 définitions : 30 WARNING, 11 ALARM ; options de répétition et de validité) ; sim/docs/PUS_SERVICE_REFERENCE.md, service 12 ; journal des valeurs (limites de tension du bus) ; ECSS-E-ST-70-41C, article 6.12]*

### 3.4.9 Service 15 : stockage et restitution à bord

Entre les passages, le satellite enregistre sa télémesure pour que le sol puisse la récupérer. EOSAT-1 possède quatre magasins de paquets : un magasin de servitude circulaire, qui écrase ses paquets les plus anciens lorsqu'il est plein ; un magasin d'événements ; un magasin scientifique pour les autres télémesures ; et un magasin d'alarmes pour les événements de haute gravité. Les trois magasins linéaires cessent d'enregistrer lorsqu'ils sont pleins et positionnent un indicateur de débordement.

L'opérateur active et désactive l'enregistrement dans un magasin, vide un magasin (TC[15,128]), le purge et demande l'état de tous les magasins (TC[15,12], auquel répond TM[15,13]). Un vidage est libéré au palier actif de l'échelle de débits : à 16 kbit/s sur LOW, huit fois plus vite sur HIGH. EOSAT-1 purge automatiquement le magasin une fois le vidage terminé. Un vidage lancé à LOW alors que HIGH était prévu prend donc huit fois plus de temps et peut ne pas se terminer avant la LOS, et un vidage libéré alors que la liaison descendante n'est pas active, parce que le passage est terminé ou parce qu'il a été programmé hors contact, perd les paquets, puisque le magasin est purgé dans tous les cas.

Les produits d'image sont traités à part, dans le magasin d'images de 20 000 Mo, et sont téléchargés bloc par bloc avec le service 13 (chapitre 8).

*[Source : mcs/pus_services.yaml, magasins s15 ; sim/docs/PUS_SERVICE_REFERENCE.md, service 15 ; ECSS-E-ST-70-41C, article 6.15]*

### 3.4.10 Services 18 et 19 : procédures de bord et événement-action

Ces deux services, avec le service 11, donnent au satellite sa capacité d'agir sans le sol. Le §3.7 les compare ; cette section décrit chacun d'eux.

**Le service 18, procédures de contrôle bord (OBCP),** stocke de courts programmes à bord et les exécute sur commande. Sur EOSAT-1, une OBCP est une liste ordonnée d'étapes, chacune étant une télécommande complète assortie d'un délai par rapport à l'étape précédente ; jusqu'à 16 procédures de 32 étapes au plus peuvent être conservées. Quatre sont chargées à l'amorçage : préparation de passage (ligne émetteur alimentée, amplificateur en marche, déploiement de l'antenne, mode balise désactivé, débit de télémesure réglé, émetteur en marche), entrée en mode survie (mode survie du sous-système de puissance, charge utile coupée et hors tension, refroidisseur coupé, attitude en COARSE_SUN), vérification de la charge utile et séquence de manœuvre orbitale. Le sol lance (TC[18,3]) et arrête (TC[18,4]) les procédures, les charge (TC[18,1]) et les supprime (TC[18,2]), et demande leur état.

**Le service 19, événement-action,** associe un événement à une action. Chaque règle d'EOSAT-1 désigne un déclencheur, soit un événement, soit un paramètre surveillé qui franchit sa limite, et une action, qui est exactement une fonction de bord, sans autres arguments que ceux stockés avec la règle. EOSAT-1 embarque 30 règles, dont 29 activées. Elles comprennent la coupure de la charge utile sur un événement de batterie critique, la désaturation des roues sur saturation du moment cinétique, le basculement sur le second senseur stellaire lorsque le premier est ébloui, la désactivation d'une roue en survitesse, le basculement des transpondeurs après 24 heures sans commande, l'abandon d'une poussée sur une grande erreur d'attitude et le désarmement de la propulsion à toute entrée en mode survie. Le sol ajoute, supprime, active et désactive des règles et en demande un rapport. Tant que l'ordinateur est dans le chargeur d'amorçage, aucune règle ne peut redémarrer l'ordinateur, basculer d'ordinateur ou amorcer l'application : le satellite ne peut pas faire ces choses dans le dos de l'opérateur.

*[Source : obcp/01–04 (quatre procédures d'amorçage) ; mcs/pus_services.yaml, limites s18 ; monitoring/s19_rules.yaml (30 règles, 29 activées) ; sim/docs/OBCP_GUIDE.md §1–§3 ; sim/docs/PUS_SERVICE_REFERENCE.md, service 19 ; ECSS-E-ST-70-41C, articles 6.18 et 6.19]*

---

## 3.5 La vie d'une télécommande

Les services deviennent concrets lorsqu'on suit une seule commande du début à la fin. L'exemple est une étape de la fiche de transmission des données au sol, NOM-003 : passer le débit de télémesure à HIGH avant de vider les données stockées. Sur EOSAT-1, c'est la fonction TTC_SET_DATA_RATE, envoyée sous forme de TC[8,1], avec l'argument du débit haut.

<!-- FIG: Sequence diagram with five lifelines: Card / operator; Mission control system; Ground station; Spacecraft receiver and computer; Spacecraft radio (TT&C). Messages in order: (1) card step read, GO requested and given on the voice loop; (2) MCS builds TC[8,1] TTC_SET_DATA_RATE(high) from the database: argument check, criticality, console authority; (3) released to station; (4) uplinked at 4 kbit/s (CLTU), light time a few ms; (5) on board: packet checks (length, CRC, service and subtype, boot-loader set, power gate) -> TM[1,1] accepted, or TM[1,2] with failure code and reason; (6) TM[1,3] execution started; (7) function executes: gate check antenna deployed? downlink mode on? -> TM[1,7] completed, or TM[1,8] failed "not permitted in current state" + notice naming the open gate, plus event COMMAND_REJECTED; (8) transmitter hold re-armed for 300 s; (9) next radio housekeeping report (8 s) shows active rung HIGH; operator verifies; (10) MCS logs each stage with ground and on-board time. Annotate the waits: verification timeout; housekeeping period. Data source: sim/docs/PUS_SERVICE_REFERENCE.md (Service 1; TTC_SET_DATA_RATE and its gates), simulation.yaml ttc.auto_tx_hold_s, number log (TC uplink rate; HK intervals). House style. -->

![Figure 3.2](figures/out/fig_b2_03_2_tc_life.png)

**Figure 3.2** — La vie d'une télécommande sur EOSAT-1, de l'étape de la fiche jusqu'à la confirmation en servitude. Chaque étape à bord produit un rapport de vérification ; l'effet n'est confirmé que lorsque le rapport de servitude suivant le montre.

### 3.5.1 Au sol : avant l'envoi

L'étape commence sur la boucle vocale : l'opérateur radio l'annonce et demande un GO, et le directeur de vol le donne (chapitre 5). Le système de contrôle de mission construit la commande à partir de sa base de données en contrôlant la plage de l'argument, l'autorité de la console sur les fonctions radio et la criticité de la commande ; pour cette commande, il avertit si HIGH est commandé en dessous de 10° d'élévation de la station. Ces contrôles détectent les erreurs plus tôt, et plus clairement, que ne le ferait le satellite.

### 3.5.2 À travers la station

La commande est libérée vers la station, mise en trames, codée et émise à 4 kbit/s. À 513 km, le temps de propagation aller est de quelques millisecondes, entre environ 3 ms au zénith et 22 ms au masque ; le délai que remarque un contrôleur vient donc du traitement et de la cadence de la télémesure, la propagation n'y ajoutant presque rien. Si la station ou la liaison est en panne, rien ne revient, et l'opérateur doit décider si la commande a atteint le satellite. Les compteurs de télécommandes de la servitude, qui comptent les commandes reçues, exécutées et rejetées à bord, répondent à cette question dans le rapport suivant.

*[Source : journal des valeurs (TC uplink rate) ; procedures/nominal/clock_sync.md, étape 1 (temps de propagation aller de 3–22 ms)]*

### 3.5.3 À bord : l'acceptation

L'ordinateur extrait le paquet et le contrôle : longueur, somme de contrôle, service et sous-type qu'il met en œuvre, fonction existante, arguments décodables. Si l'ordinateur est dans le chargeur d'amorçage, il contrôle aussi la commande par rapport au jeu du chargeur d'amorçage et, pour une fonction de sous-système, il vérifie que le sous-système est alimenté et accessible sur le bus. Une commande qui échoue à l'un de ces contrôles est rejetée avec TM[1,2], un code d'échec et un motif, et ne va pas plus loin. Une commande qui les passe est acceptée avec TM[1,1].

La norme d'opérabilité exige qu'une commande invalide échoue à l'acceptation et ne soit pas distribuée plus loin. Un TM[1,1] dit donc que la commande était bien formée et autorisée dans l'état présent.

*[Source : ECSS-E-ST-70-11C Rev.1, article 5.5.4 ; sim/docs/PUS_SERVICE_REFERENCE.md, service 1]*

### 3.5.4 À bord : l'exécution

La fonction démarre (TM[1,3]) et, pour cette fonction, contrôle ses propres conditions. HIGH est refusé si l'antenne n'est pas déployée et si le satellite n'est pas en mode liaison descendante. Si une condition n'est pas remplie, la commande échoue avec TM[1,8], le code « non autorisé dans l'état courant » et un motif qui nomme la condition, et un événement COMMAND_REJECTED est déclenché. Si les conditions sont remplies, le débit change et la commande se termine avec TM[1,7].

Chaque commande acceptée a un effet secondaire : le satellite réarme son maintien automatique de l'émetteur pour 300 s de plus, de sorte que la liaison descendante reste active tant que la commande se poursuit.

### 3.5.5 De retour au sol : la vérification

Un rapport de fin d'exécution ne marque pas la fin de l'étape. TM[1,7] dit seulement que le logiciel a exécuté la fonction, ce qui ne prouve pas que l'émetteur rayonne à 128 kbit/s. La vérification de cette étape sur la fiche lit le palier actif dans le rapport de servitude radio suivant, qui arrive dans les 8 s, et contrôle qu'il indique HIGH. Alors seulement l'opérateur déclare l'étape terminée.

Le chapitre 2 a expliqué pourquoi ce contrôle compte : le palier commandé et le palier actif peuvent différer, et un synoptique qui n'affiche que le palier commandé signale un succès alors que la liaison fonctionne au huitième de la vitesse attendue. La règle générale, que le chapitre 7 intègre à chaque fiche, est que chaque étape qui envoie une commande nomme la télémesure qui la vérifie, un délai et la réponse à apporter si la vérification n'arrive pas.

### 3.5.6 Lire les échecs

Chaque point d'échec dit quelque chose de différent à l'opérateur, et la réponse diffère aussi.

- **Aucun rapport** dans le délai : la commande n'a peut-être pas atteint le satellite. Vérifiez d'abord la station et la liaison, puis les compteurs de télécommandes de bord dans le rapport suivant. Ne renvoyez pas à l'aveugle : si la commande a bien été exécutée et que seul le rapport a été perdu, renvoyer une commande non idempotente, un pas dans un compteur ou un basculement relatif, l'exécute deux fois.
- **Rejet à l'acceptation (TM[1,2]) :** le satellite a refusé la commande parce qu'elle était mal formée ou non autorisée. Renvoyer la même commande entraînera un nouveau rejet. Lisez le motif et corrigez la cause : mauvais mode, équipement non alimenté, chargeur d'amorçage.
- **Échec à l'exécution (TM[1,4] ou TM[1,8]) :** le satellite a essayé et n'a pas pu. Si le motif nomme une condition, remplissez-la (par exemple, activez le mode liaison descendante) et renvoyez la commande comme l'indique la fiche. Sinon, traitez le cas comme une anomalie : annoncez-la et suivez la fiche de rejet de télécommande, CTG-030.
- **Fin d'exécution (TM[1,7]) mais aucun effet en servitude :** le logiciel a fait sa part et le matériel n'a pas répondu. C'est le cas le plus grave, car il indique une panne d'équipement ou de harnais plutôt qu'une erreur de procédure.

*[Source : procedures/procedure_index.yaml (CTG-030) ; sim/docs/PUS_SERVICE_REFERENCE.md (avis d'échec et événement COMMAND_REJECTED)]*

---

## 3.6 Le temps bord

### 3.6.1 Deux horloges

L'exploitation d'EOSAT-1 fait intervenir deux horloges qui peuvent être en désaccord. Le **temps sol** est l'UTC, entretenu par la référence de temps du segment sol et asservi à un étalon externe ; chaque affichage, journal, plan et entrée d'archive au sol l'utilise. Le **temps bord** est l'horloge propre de l'ordinateur ; le satellite en date chaque paquet qu'il produit, et le plan bord se déclenche sur elle. Une troisième grandeur, le **temps écoulé depuis le début de la mission**, est calculée au sol à partir du temps sol et de l'origine de la mission.

Corréler les deux horloges est une tâche d'exploitation, car rien d'autre ne le fait. L'ECSS-E-ST-70-41C indique que le sol corrèle le temps rapporté par l'engin spatial avec l'UTC afin de pouvoir reconstituer l'heure de tout événement de bord ; l'ECSS-E-ST-70-11C exige que l'engin spatial fournisse des informations de temps qui maintiennent cette corrélation dans une précision spécifiée, et qu'il permette au sol de régler le temps bord par télécommande.

*[Source : manual/12_time_and_clocks.md §1–§2 ; ECSS-E-ST-70-41C, article 6.9.1 ; ECSS-E-ST-70-11C Rev.1, article 5.4]*

### 3.6.2 Le code temporel

Le temps bord est transmis dans un code temporel non segmenté du CCSDS (CUC) : un compte binaire de secondes et de fractions de seconde depuis une origine. La norme CCSDS des codes temporels recommande comme origine le 1er janvier 1958 en temps atomique international ; un code qui utilise cette origine peut être interprété sans aucune autre information. Une mission peut au contraire définir sa propre origine, au prix de devoir la faire connaître au lecteur.

EOSAT-1 utilise sa propre origine : J2000, le 1er janvier 2000 à 12:00:00 UTC. Son code comporte quatre octets de secondes entières et deux octets de fractions, ce qui donne une résolution de 1/65 536 s, environ 15 µs. L'origine est déclarée une fois dans la configuration de la mission et utilisée par chaque outil sol.

*[Source : CCSDS 301.0-B-4, §3.2 (CUC, origines de niveau 1 et de niveau 2) ; mission.yaml time_epoch ; manual/12_time_and_clocks.md §3]*

### 3.6.3 Comment le satellite connaît l'heure

EOSAT-1 transmet en télémesure non seulement son horloge mais aussi la façon dont il croit connaître l'heure. Le paramètre de référence de temps (obdh.time_ref) prend l'une de quatre valeurs, et l'opérateur le lit avant de lire l'horloge.

**Tableau 3.4** — États de la référence de temps de bord d'EOSAT-1.

| État | Signification | L'horloge dérive-t-elle ? |
|---|---|---|
| NONE | Jamais réglée depuis la dernière réinitialisation du chargeur d'amorçage ; compte depuis l'origine, et se croit donc en janvier 2000 | Oui |
| GROUND | Réglée en dernier lieu par une télécommande sol | Oui |
| GPS | Maintenue à l'heure vraie par le récepteur GPS, avec une bonne solution | Non |
| HOLDOVER | Était asservie au GPS ; la solution a été perdue | Oui, à partir de sa dernière valeur |

*[Source : manual/12_time_and_clocks.md §4]*

Un paramètre associé donne le temps écoulé depuis la dernière synchronisation réussie, avec une limite sol jaune à 12 heures et rouge à 24 heures.

L'oscillateur est un quartz compensé en température, d'une dérive nominale de 12 parties par million, avec une dispersion d'environ 4 ppm d'un exemplaire à l'autre : l'horloge avance d'environ une seconde par jour. Un oscillateur dégradé, de l'ordre de 500 ppm, avancerait d'environ 43 s par jour, ce qui serait visible en un quart. La dérive étant une vitesse, un écart doit toujours être jugé par rapport au temps écoulé depuis la synchronisation : 3 s trois jours après une synchronisation, c'est une horloge saine ; 3 s dix minutes après une synchronisation, non.

*[Source : subsystems/obdh.yaml (clock_drift_ppm_nominal 12.0, clock_drift_sigma_ppm 4.0, clock_drift_failure_ppm 500.0) ; manual/12_time_and_clocks.md §4–§5]*

### 3.6.4 Corréler et corriger

La fiche de synchronisation de l'horloge, NOM-008, mesure et corrige l'écart. Elle demande un rapport de plateforme récent et un rapport de temps explicite (TM[9,2]), consigne le temps bord et le temps sol auquel le rapport a été reçu, et calcule

$$\Delta t = T_{\text{obc}} - \left(T_{\text{ground}} - \tau\right),$$

où $T_{\text{obc}}$ est le temps bord contenu dans le rapport, $T_{\text{ground}}$ le temps sol à la réception et $\tau$ le temps de propagation aller. Un $\Delta t$ positif signifie que l'horloge de bord avance, si bien que les télécommandes datées se déclenchent trop tôt. La vitesse de dérive implicite est $\Delta t$ divisé par le temps écoulé depuis la dernière synchronisation.

Sur EOSAT-1, $\tau$ vaut au plus environ 22 ms, une valeur négligeable devant la tolérance de la fiche : un écart inférieur à 1 s ne demande aucune correction ; un écart compris entre 1 et 10 s est corrigé en réglant l'horloge avec TC[9,128] ; un écart de 10 s ou plus est anormal pour une horloge synchronisée pendant le quart en cours, et l'équipe s'arrête pour en chercher la raison. Les deux voies par lesquelles l'horloge parvient au sol, le rapport de temps et le paramètre d'horloge du rapport de plateforme, sont comparées : un désaccord supérieur à l'intervalle du rapport de plateforme signifie que les deux rapportent des choses différentes, ce qui est une autre panne qu'une horloge fausse.

*[Source : procedures/nominal/clock_sync.md (NOM-008), étapes 1–2 ; manual/12_time_and_clocks.md §9]*

Il y a deux façons de corriger l'horloge, et elles ne laissent pas le satellite dans le même état.

**Tableau 3.5** — Réglage de l'horloge d'EOSAT-1 depuis le sol et par le GPS.

| | Réglage sol (TC[9,128]) | Synchronisation GPS (une fonction du service 8) |
|---|---|---|
| Source de vérité | L'horloge sol, corrigée par l'opérateur du temps de propagation et du délai de traitement | Le propre récepteur GPS du satellite |
| Référence de temps qui en résulte | GROUND | GPS, qui retombe en HOLDOVER si la solution est perdue |
| Dérive ensuite | Se poursuit à la vitesse de l'oscillateur | Aucune tant que la solution tient |
| Condition préalable | Logiciel applicatif en cours d'exécution | Logiciel applicatif en cours d'exécution et solution GPS tridimensionnelle |
| Effet secondaire | Un événement qui signale l'amplitude du saut | Un événement qui signale le saut ; un saut supérieur à 5 s fait retomber le sous-système d'attitude en SAFE_BOOT |

*[Source : manual/12_time_and_clocks.md §6–§7]*

Tout saut d'horloge de plus de 1 s déclenche un événement qui porte l'amplitude signée du saut, si bien que l'archive enregistre toujours de combien l'horloge était décalée.

### 3.6.5 Pourquoi le temps compte pour les opérateurs

Les erreurs de temps se propagent de trois façons.

**Les télécommandes datées se déclenchent sur l'horloge de bord.** Le planificateur travaille en UTC ; lorsqu'un plan est chargé, le système de contrôle de mission convertit chaque heure d'exécution en date bord à l'aide de la corrélation en vigueur. Si l'horloge dérive ensuite avant le déclenchement de la commande, celle-ci se déclenche en avance de la quantité dont l'horloge avance, ou en retard de la quantité dont elle retarde. Le planificateur ne précompense délibérément pas une horloge fausse, car infléchir le plan autour de l'erreur masquerait la raison de la corriger. Le remède est de synchroniser l'horloge avant que le plan ne compte.

**Les redémarrages réinitialisent l'horloge.** Après chaque réinitialisation du chargeur d'amorçage, l'horloge d'EOSAT-1 repart de l'origine, la référence de temps revient à NONE et le temps écoulé depuis la synchronisation indique « jamais ». L'amorçage de l'application ne rétablit pas l'heure. Une horloge qui affiche une date de l'an 2000 signifie donc que l'ordinateur a redémarré et n'a pas encore été synchronisé ; le code temporel, lui, fonctionne. La fiche de synchronisation temporelle de la LEOP, LEOP-006, existe précisément pour cette raison, et toute reprise après redémarrage se termine par une synchronisation. Une date calculée alors que l'horloge affiche 2000 peut se situer des décennies dans le futur du satellite et ne jamais se déclencher. La norme d'opérabilité demande un temps bord qui croît de façon monotone dans tous les modes et ne revient jamais à zéro ; la réinitialisation d'EOSAT-1 à l'origine est une simplification qu'une conception de vol éviterait, et elle rend le cas du redémarrage impossible à manquer à l'entraînement.

**L'attitude dépend du temps.** Un grand saut d'horloge invalide la solution d'attitude, qui est calculée par rapport à l'horloge. Sur EOSAT-1, une synchronisation GPS avec un saut de plus de 5 s force le sous-système d'attitude en SAFE_BOOT ; CTG-027 traite la reprise. Une correction de temps est donc planifiée en dehors de toute prise de vue et de toute commande programmée, et NOM-008 énumère ces deux conditions parmi ses conditions préalables.

*[Source : manual/12_time_and_clocks.md §7, §8, §10 ; procedures/nominal/clock_sync.md (conditions préalables) ; ECSS-E-ST-70-11C Rev.1, article 5.4 (temps bord monotone, sans retour à zéro)]*

<!-- FIG: Time-correlation diagram. Horizontal axis: ground UTC over three days. Vertical axis: on-board time minus UTC (seconds). Plot (schematic): a sawtooth for a GROUND-referenced clock drifting at +12 ppm (about +1 s/day) and stepped back to zero by TC[9,128] at each NOM-008; a flat line at zero during a GPS-disciplined interval; a HOLDOVER segment where drift resumes after fix loss; a reboot event where the offset drops to minus about 26 years (drawn with an axis break) and time_ref returns to NONE, followed by a LEOP-006/NOM-008 resynchronisation. Mark the 1 s correction threshold and 10 s anomaly threshold of NOM-008 as horizontal bands. Data source: subsystems/obdh.yaml clock parameters; manual/12_time_and_clocks.md; procedures/nominal/clock_sync.md. House style. -->

![Figure 3.3](figures/out/fig_b2_03_3_clock_offset.png)

**Figure 3.3** — L'écart de l'horloge d'EOSAT-1 au cours du temps (schéma). Une horloge réglée depuis le sol dérive d'environ une seconde par jour et est recalée à chaque synchronisation de l'horloge ; une horloge asservie au GPS reste à zéro jusqu'à la perte de la solution ; un redémarrage ramène l'horloge à son origine jusqu'à une nouvelle synchronisation.

---

## 3.7 Automatisation de bord et automatisation au sol

Une équipe des opérations peut faire agir le satellite de quatre façons : depuis le sol en temps réel, depuis le plan bord, par une procédure de bord ou par une règle événement-action. Les niveaux d'autonomie de l'ECSS-E-ST-70-11C (chapitre 1) sont construits à partir de ces mécanismes : la conduite en temps réel depuis le sol correspond au niveau E1, le plan bord au niveau E2, et les actions déclenchées par événement avec procédures de bord au niveau E3. Choisir entre eux est l'une des décisions de conception les plus courantes en exploitation.

### 3.7.1 Les quatre mécanismes comparés

**Tableau 3.6** — Quatre façons de faire agir EOSAT-1.

| | Procédure sol | Télécommande datée (service 11) | Procédure de contrôle bord (service 18) | Règle événement-action (service 19) |
|---|---|---|---|---|
| Où elle s'exécute | Système de contrôle de mission | À bord | À bord | À bord |
| Contact nécessaire pendant l'exécution | Oui, pour chaque étape | Non | Non | Non |
| Ce qui la déclenche | Un opérateur | Un temps bord | Une commande (envoyée en direct ou datée) | Un événement ou le franchissement d'une surveillance |
| Ce qu'elle peut faire | Toute séquence, avec contrôles de télémesure, attentes et branchements | Une commande à une heure | Une séquence fixe de commandes avec délais relatifs | Une fonction avec des arguments stockés |
| Peut-elle contrôler la télémesure ou se brancher ? | Oui | Non | Non | Seulement par son déclencheur |
| Rapidité | Quelques minutes, et seulement pendant un passage | À la seconde | Quelques secondes | En un cycle de traitement |
| Capacité d'EOSAT-1 | Illimitée | Configurée au sol | 16 procédures de 32 étapes | 30 règles (29 activées) |
| Usage typique sur EOSAT-1 | LEOP, mise en service, contingences, tout ce qui est nouveau | Prises de vue et vidages planifiés pour les orbites suivantes | Préparation de passage ; entrée en mode survie ; séquence de manœuvre | Protection : délestage, survitesse de roue, permutation des senseurs stellaires, abandon de poussée, permutation des transpondeurs |

*[Source : sim/docs/OBCP_GUIDE.md (tableau des capacités et limitations du §6) ; sim/docs/PUS_SERVICE_REFERENCE.md, services 11, 18 et 19 ; mcs/pus_services.yaml ; monitoring/s19_rules.yaml]*

### 3.7.2 Procédures sol

Une procédure sol peut envoyer, vérifier, attendre, se mettre en attente d'un GO et se brancher selon la télémesure, mais elle a besoin de la liaison pour chaque étape. C'est le bon outil chaque fois que l'équipe doit voir chaque effet avant l'étape suivante, ce qui couvre la LEOP, la plus grande partie de la mise en service, chaque contingence et tout ce qui n'a jamais été fait en vol (chapitre 7).

### 3.7.3 Télécommandes datées

Le plan bord est la bête de somme de l'exploitation courante : prises de vue et liaisons descendantes sont planifiées au sol, chargées lors d'un passage et exécutées au cours des orbites suivantes (chapitre 8). Parce qu'il est simple, il ne peut pas réagir à la télémesure. « Passer en pointage fin ; attendre que le mode affiche FINE_POINT ; lancer la prise de vue » devient trois commandes à trois heures, et si le pointage fin est en retard, la commande de prise de vue s'exécute quand même. Le plan bord dépend de l'horloge, et peu lui importe que quelqu'un écoute.

### 3.7.4 Procédures de contrôle bord

Une OBCP exécute une séquence à bord, après la perte du signal si nécessaire. Sur EOSAT-1, chaque étape est une télécommande complète assortie d'un délai, et chaque étape passe les mêmes contrôles d'acceptation qu'une commande venue du sol, avec les mêmes rapports de vérification ; une OBCP ne peut donc rien faire qu'un opérateur ne pourrait faire. Si une étape est rejetée, la procédure s'arrête là et n'exécute aucune des étapes suivantes. Ses rapports d'événement nomment la procédure, si bien qu'une commande autogénérée n'est jamais confondue avec une commande sol.

Les OBCP d'EOSAT-1 sont délibérément limitées : une procédure est une séquence linéaire et temporisée, sans conditions, sans boucles et sans « attendre que ». La procédure de manœuvre orbitale montre ce que cela signifie. Elle alimente la ligne propulsion et le réchauffeur du réservoir d'iode, attend un délai fixe de 840 s, confie le réchauffeur à son thermostat et, 120 s plus tard, charge l'arc, arme et met à feu. Elle ne contrôle pas la température du réservoir ; si le réservoir n'est pas assez chaud à la fin de l'attente, le verrouillage d'armement refuse, l'étape échoue et la procédure s'arrête. La protection vient du verrouillage d'armement. La norme ECSS des procédures de contrôle bord autorise des langages bien plus riches, avec conditions et branchements, et certaines missions les utilisent ; le prix à payer est qu'une procédure de bord dotée de logique doit être validée aussi soigneusement qu'un logiciel de vol (chapitre 7).

*[Source : obcp/04_orbit_manoeuvre.yaml ; sim/docs/OBCP_GUIDE.md §3 et §6 ; ECSS-E-ST-70-01C (domaine d'application) ; subsystems/prop.yaml, verrouillages]*

### 3.7.5 Règles événement-action

Une règle événement-action est le plus rapide et le plus simple des quatre mécanismes : lorsque le déclencheur survient, l'action est exécutée, en un cycle de traitement, sans personne dans la boucle. C'est le bon outil pour la protection : des choses qui doivent se produire immédiatement, dont la réponse correcte est connue à l'avance et qu'il est sans danger de faire même si le déclencheur était faux. Couper la charge utile sur un événement de batterie critique est le cas d'école : c'est rapide, c'est toujours sûr, et le coût d'un faux déclenchement n'est qu'une image perdue.

Les règles sont aussi l'automatisation la plus facile à mal concevoir, car leur effet reste invisible jusqu'au déclenchement. Chacune doit être examinée pour ce qu'elle fait au pire moment (pendant une poussée, un vidage ou un essai), et les règles qui gêneraient une activité planifiée sont désactivées pour celle-ci et réactivées ensuite, par fiche. La règle d'EOSAT-1 qui désarme la propulsion à toute entrée en mode survie est conçue dans cet esprit.

### 3.7.6 Choisir

Quatre questions décident de la place d'une activité.

1. **Doit-elle se produire lorsqu'aucune station n'est en visibilité ?** Si oui, elle doit être à bord : plan bord, OBCP ou règle.
2. **A-t-elle besoin d'une décision fondée sur la télémesure ?** Si oui et que la décision est complexe ou nouvelle, elle a sa place au sol. S'il s'agit d'un simple réflexe de protection, elle peut être une règle.
3. **Est-ce une séquence ou une action unique ?** Une action unique à une heure connue va dans le plan bord ; une séquence fixe qui doit s'exécuter d'un bloc va dans une OBCP ; un réflexe unique va dans une règle.
4. **Que se passe-t-il si elle s'exécute au mauvais moment ?** Si la réponse est « la mission est perdue », il faut une personne dans la boucle ou un verrouillage à bord, ou les deux.

La plupart des activités d'EOSAT-1 combinent les mécanismes. Une liaison descendante de routine est planifiée au sol, chargée sous forme de télécommandes datées qui lancent l'OBCP de préparation de passage avant l'acquisition, vérifiée par le sol pendant le passage, et protégée tout du long par des règles événement-action qui couperaient l'émetteur si l'amplificateur surchauffait.

---

## Synthèse

| Sujet | Point clé |
|---|---|
| Couches | Les opérateurs travaillent au niveau des paquets et des services ; ils reconnaissent les trames et les canaux virtuels ; le codage et la radio relèvent de *Signals from Orbit* |
| Paquets spatiaux | En-tête primaire de six octets ; l'APID désigne la source (le chargeur d'amorçage d'EOSAT-1 a le sien) ; une lacune dans le compteur de séquence de 14 bits signifie des paquets perdus ou non produits |
| En-têtes PUS | La télémesure porte le service, le sous-type et l'heure de production ; les télécommandes portent le service, le sous-type et les indicateurs d'acquittement, mais pas d'heure ; EOSAT-1 adapte les deux |
| Services | EOSAT-1 met en œuvre 15 services et 220 télécommandes ; le service 8 porte l'essentiel de la commande ; la numérotation suit l'ECSS-E-ST-70-41C, avec des sous-types propres à la mission (128 et au-delà) là où la norme n'a pas d'équivalent ; fiches et synoptiques suivent la définition propre à la mission |
| Vérification | Acceptation, début, progression, fin d'exécution, chacune avec un rapport de succès ou d'échec ; les rapports d'échec portent un code et un motif ; une fin d'exécution n'est un succès que lorsque la servitude confirme l'effet |
| Temps | CUC en secondes depuis J2000 avec une résolution de 1/65 536 s ; référence de temps NONE, GROUND, GPS ou HOLDOVER ; dérive d'environ 1 s par jour ; les redémarrages réinitialisent l'horloge ; les dates se déclenchent sur l'horloge de bord ; les grands sauts GPS font retomber le sous-système d'attitude en SAFE_BOOT |
| Automatisation | Les procédures sol décident ; le plan bord exécute à une heure ; les OBCP exécutent des séquences fixes ; les règles événement-action réagissent ; ce sont les verrouillages, non les séquences, qui protègent le satellite |

---

## Exercices

1. **Compteurs de séquence.** Pendant un passage, le système de contrôle de mission signale une lacune de 37 paquets dans le compteur de séquence de l'APID applicatif, alors que toutes les trames ont passé leur contrôle et que le compteur de trames du canal virtuel n'a montré aucune lacune. Où les paquets ont-ils été perdus, et quelles conditions de bord pourraient l'expliquer ? Quelle télémesure demanderiez-vous pour trancher ?

2. **Choisir le message.** Pour chaque tâche, donnez le service et le sous-type d'EOSAT-1 et indiquez s'il s'agit d'une requête ou d'un rapport : (a) obtenir un rapport de puissance récent avant un GO/NO-GO ; (b) lire un paramètre qui ne figure dans aucun rapport de servitude ; (c) retirer une commande du plan bord ; (d) confirmer qu'une définition de surveillance a été ajoutée ; (e) vérifier que la chaîne de commande fonctionne sans rien modifier à bord ; (f) savoir quelles procédures de bord sont chargées.

3. **Norme ou mission.** Un nouveau contrôleur, qui a appris le PUS sur une mission héritée dotée de sa propre numérotation, rédige une étape de fiche « TC[11,11] — supprimer toutes les commandes programmées » et une autre « TC[9,1] — régler l'horloge de bord ». À l'aide des tableaux 3.1 et 3.2, donnez le type de message d'EOSAT-1 correspondant à chaque intention, expliquez ce que le satellite ferait des numéros du contrôleur et la conséquence pour le plan et pour l'horloge, et nommez les deux contrôles du processus de validation des procédures (chapitre 7) qui devraient détecter les erreurs.

4. **Rapports d'échec.** Pour chaque séquence de rapports, indiquez ce qui s'est passé et ce que doit faire l'opérateur : (a) TM[1,1], TM[1,3], TM[1,7], et le rapport de servitude suivant ne montre aucun changement ; (b) TM[1,2] avec « non autorisé dans le chargeur d'amorçage » ; (c) TM[1,1], TM[1,3], TM[1,8] avec « non autorisé dans l'état courant : mode liaison descendante désactivé » ; (d) rien, et le rapport de plateforme suivant montre le compteur de commandes reçues augmenté d'une unité et le compteur de commandes exécutées inchangé.

5. **Servitude et délais.** Une fiche vérifie l'état d'un réchauffeur dans le rapport thermique avec un délai de 30 s. Le rapport thermique est produit toutes les 60 s. Qu'est-ce qui ne va pas dans la fiche, et comment la corriger sans modifier l'intervalle du rapport ? Qu'est-ce qui change si NOM-005 ralentit ensuite le rapport de plateforme de 8 s à 32 s ?

6. **Correction d'horloge.** Un rapport de temps donne un temps bord de 849 600 042,375 s depuis J2000 ; le temps sol à la réception, dans la même échelle, est de 849 600 039,900 s ; le temps de propagation aller est de 12 ms ; le temps écoulé depuis la synchronisation est de 2,5 jours. Calculez l'écart et la vitesse de dérive implicite. L'horloge est-elle saine ? Que vous demande de faire NOM-008 ? Si le plan suivant contient un vidage daté pour commencer 30 s après l'AOS, quand commencera-t-il réellement si aucune correction n'est faite ?

7. **Après un redémarrage.** EOSAT-1 a redémarré entre deux passages. Énumérez, dans l'ordre, la télémesure que vous liriez à l'AOS pour établir ce qui s'est passé, ainsi que la séquence d'actions nécessaire avant de pouvoir se fier à la prochaine commande de prise de vue datée. Pourquoi faut-il tenir compte du sous-système d'attitude pour choisir entre un réglage sol et une synchronisation GPS ?

8. **Où cela a-t-il sa place ?** Pour chaque activité, choisissez procédure sol, télécommande datée, OBCP ou règle événement-action, et justifiez votre choix à l'aide des quatre questions du §3.7.6 : (a) couper la charge utile si le plan focal surchauffe ; (b) une séquence d'étalonnage de la charge utile de six commandes qui doit s'exécuter au-dessus du Pacifique, loin de toute station ; (c) la première mise en marche du transpondeur redondant ; (d) lancer une capture d'image à l'heure de survol d'une cible ; (e) préparer l'émetteur, l'antenne et le débit deux minutes avant l'AOS.

9. **Retour à EOSat-3U.** La conception d'EOSat-3U dans *Conception concourante d'engins spatiaux* utilise des télécommandes datées pour sa fiche de prise de vue. Énumérez les services d'EOSAT-1 du tableau 3.1 dont aurait besoin un EOSat-3U minimal, ceux qu'il pourrait omettre et ce que chaque omission coûte à l'opérateur. Accordez une attention particulière aux services 1, 12, 15 et 19.

---

## Références

1. ECSS, *Space engineering — Telemetry and telecommand packet utilization* (ECSS-E-ST-70-41C), ECSS Secretariat, ESA-ESTEC, 15 avril 2016, articles 5–8. [https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/](https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/)
2. ECSS, *Space engineering — Space segment operability* (ECSS-E-ST-70-11C Rev.1), ECSS Secretariat, ESA-ESTEC, 15 octobre 2025, articles 5.4, 5.5 et 5.7. [https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/](https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/)
3. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 31 juillet 2008, article 5.2.2.3. [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
4. ECSS, *Space engineering — Spacecraft on-board control procedures* (ECSS-E-ST-70-01C), ECSS Secretariat, ESA-ESTEC, 2010. [https://ecss.nl/standard/ecss-e-st-70-01c-on-board-control-procedures/](https://ecss.nl/standard/ecss-e-st-70-01c-on-board-control-procedures/)
5. CCSDS, *Space Packet Protocol* (CCSDS 133.0-B-2), Blue Book, Issue 2, juin 2020. [https://ccsds.org/Pubs/133x0b2e2.pdf](https://ccsds.org/Pubs/133x0b2e2.pdf)
6. CCSDS, *TM Space Data Link Protocol* (CCSDS 132.0-B-3), Blue Book, Issue 3, octobre 2021. [https://ccsds.org/Pubs/132x0b3.pdf](https://ccsds.org/Pubs/132x0b3.pdf)
7. CCSDS, *TC Space Data Link Protocol* (CCSDS 232.0-B-4), Blue Book, Issue 4, octobre 2021. [https://ccsds.org/Pubs/232x0b4e1c1.pdf](https://ccsds.org/Pubs/232x0b4e1c1.pdf)
8. CCSDS, *Communications Operation Procedure-1* (CCSDS 232.1-B-2), Blue Book, Issue 2, septembre 2010. [https://ccsds.org/Pubs/232x1b2e2c1.pdf](https://ccsds.org/Pubs/232x1b2e2c1.pdf)
9. CCSDS, *TM Synchronization and Channel Coding* (CCSDS 131.0-B-5), Blue Book, Issue 5, septembre 2023. [https://ccsds.org/Pubs/131x0b5.pdf](https://ccsds.org/Pubs/131x0b5.pdf)
10. CCSDS, *TC Synchronization and Channel Coding* (CCSDS 231.0-B-4), Blue Book, Issue 4, juillet 2021. [https://ccsds.org/Pubs/231x0b4e1.pdf](https://ccsds.org/Pubs/231x0b4e1.pdf)
11. CCSDS, *Time Code Formats* (CCSDS 301.0-B-4), Blue Book, Issue 4, novembre 2010. [https://ccsds.org/Pubs/301x0b4e1.pdf](https://ccsds.org/Pubs/301x0b4e1.pdf)
12. Newland, F., *Concurrent Spacecraft Design*, manuel ouvert (CC BY 4.0), 2027, chapitres 17 et 19.
