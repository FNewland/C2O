# Annexe C — Exécuter les fiches sur le simulateur et le MCS ouverts

Chaque fiche de ce livre peut être exécutée sur le simulateur ouvert d'EOSAT-1 et sur son système de contrôle de mission (MCS). Cette annexe est le seul endroit du livre qui décrit leur interface : comment les démarrer, prendre un poste, s'orienter sur la console, rejoindre les boucles vocales et conduire une fiche de la première précondition jusqu'au visa. Les chapitres décrivent l'exploitation en général ; ici, les noms des pages, des boutons et des touches sont ceux du logiciel ouvert. Le logiciel évolue plus vite qu'un livre imprimé : cette annexe s'en tient donc à ce qui est stable, c'est-à-dire la disposition, le déroulement du travail et le rôle de chaque commande. Si un libellé de votre écran diffère de celui imprimé ici, c'est l'écran qui a raison, et le panneau d'aide de la console (touche **?**) donne les raccourcis de la version que vous utilisez.

## C.1 Ce qu'est le logiciel

La suite comprend cinq éléments utiles à un opérateur :

- le **simulateur du satellite**, qui modélise EOSAT-1 (orbite, puissance, thermique, attitude, propulsion, charge utile, gestion de bord, radio) et répond aux télécommandes par de la télémesure en paquets de la norme d'utilisation des paquets (PUS), exactement comme le ferait le vrai satellite ;
- le **système de contrôle de mission**, une console web qui offre les sept postes du chapitre 4 : affichages de télémesure, contrôle des limites et alarmes, commande, exécuteur de procédures, page FDIR, tendances et journal de console ;
- le **planificateur de mission**, une page web distincte pour les plans de passage, les opportunités de prise de vue, les bilans et la vérification des conflits (chapitre 8) ;
- l'**archive de télémesure différée** et les pages de **rapports**, pour la télémesure stockée vidée après un passage et pour les rapports de quart et de tendances (chapitre 11) ;
- une **console instructeur**, utilisée par la personne qui conduit la simulation pour régler le scénario et injecter des pannes. Les opérateurs ne l'utilisent pas, et aucune fiche n'en dépend.

Le simulateur et le MCS communiquent par une connexion réseau (socket) en paquets PUS : le MCS doit donc décoder une vraie télémesure ; rien de ce qui s'affiche sur la console n'est lu directement dans le simulateur. Le logiciel est publié sous licence publique générale GNU, version 3, dans le dossier `sim/` du dépôt public C2O, <https://github.com/FNewland/C2O/tree/main/sim>. Le satellite lui-même (sa liste de télémesure, son catalogue de commandes, ses limites, ses règles de surveillance et d'événement-action, son modèle FDIR et ses procédures) est un ensemble de fichiers de configuration rangés dans `sim/configs/eosat1/` ; c'est aussi la source de chaque valeur numérique d'EOSAT-1 citée dans ce livre et de la référence en ligne de l'annexe B.

## C.2 Démarrer la suite

Sur un ordinateur équipé de Python 3.11 ou d'une version ultérieure, avec les paquets installés comme l'indique le fichier README du dépôt, un seul script démarre l'ensemble :

- `./start.sh` démarre le simulateur, le MCS, le planificateur et les pages d'outils sur la machine locale ;
- `./start.sh --public` les rend accessibles depuis les autres machines du réseau, afin qu'une équipe puisse s'installer sur des ordinateurs distincts ;
- `./start.sh --rf` ajoute la chaîne radiofréquence (tramage CCSDS, erreurs binaires et modulation) entre le simulateur et le sol, pour les exercices de liaison du chapitre 10.

Le script démarre chaque service dans l'ordre et s'arrête sur une erreur nommée si l'un d'eux échoue : une console qui s'ouvre est donc une console connectée. Une installation hébergée fonctionne de la même façon ; son adresse remplace `localhost` ci-dessous.

Ouvrez un navigateur web sur la « Page d'accueil » (Welcome page), qui donne accès à tous les outils. Le tableau C.1 donne les adresses par défaut.

**Tableau C.1** — Les outils de l'opérateur et leurs adresses par défaut sur la machine locale.

| Outil | Adresse par défaut | Usage |
|---|---|---|
| Page d'accueil | `http://localhost:8090` | Accès à tous les outils |
| Système de contrôle de mission | `http://localhost:9090` | Tous les postes de console |
| Archive de télémesure différée | `http://localhost:9090/dumps` | Télémesure stockée vidée après le passage |
| Rapports | `http://localhost:9090/reports` | Rapports de quart, de passage et de tendances |
| Planificateur de mission | `http://localhost:9091` | Planification des passages et des activités |
| Visionneuse de documentation | `http://localhost:8095` | Manuels et procédures du simulateur |

Par défaut, le simulateur démarre le satellite tel qu'il est juste après la séparation : l'ordinateur de bord est dans son chargeur d'amorçage et seule la télémesure de balise est active. Une nouvelle session est donc le début de la phase de lancement et de début d'orbite (LEOP), et la première fiche est LEOP-001, première acquisition du signal et amorçage de l'ordinateur. Les autres points de départ (un satellite mis en service, en exploitation courante, ou un satellite déjà affecté d'une panne) sont des scénarios choisis sur la console instructeur.

## C.3 Prendre un poste

Le sélecteur « Poste » (Position), en haut du MCS, fixe la console depuis laquelle vous travaillez. Il détermine trois choses : les pages qui apparaissent sur le rail de navigation, les commandes que vous pouvez envoyer et les sous-systèmes dont vous voyez les alarmes par défaut. Le tableau C.2 associe les sept postes aux indicatifs de fiche du chapitre 4 et aux pages que chacun voit.

**Tableau C.2** — Les sept postes du MCS, leurs indicatifs de fiche et les pages de leur rail de navigation.

| Poste du MCS | Indicatif de fiche | Pages du rail |
|---|---|---|
| Direction de vol | DV | Toutes les pages |
| Puissance et thermique | EPS/TCS | OVR, EPS, TCS, CMD, PRC, TRD, MAN |
| Dynamique du vol (FDYN) | DYN | OVR, AOC, PRP, CMD, PRC, TRD, MAN |
| TT&C | TT&C | OVR, TTC, CMD, PRC, TRD, MAN |
| Opérations charge utile | CU | OVR, PLD, CMD, PRC, TRD, MAN |
| FDIR / Systèmes | SYS | OVR, OBD, CMD, FDR, PUS, PRC, TRD, MAN |
| Propulsion | PROP | OVR, PRP, TCS, CMD, PRC, TRD, MAN |

*[Source : sim/configs/eosat1/mcs/positions.yaml]*

Voir une page ne permet pas pour autant d'en commander. Chaque poste ne peut envoyer que ses propres services PUS et fonctions de bord (chapitre 4, tableau 4.2) : la Dynamique du vol voit par exemple la page de propulsion, mais ne peut pas commander une poussée. Une commande hors de votre périmètre est refusée avant d'être construite, avec un message qui nomme le poste qui en est responsable.

Lorsque l'installation attribue les places, la commande de poste de console (Desk), à côté du sélecteur, indique qui occupe chaque console ; l'interface la libelle elle aussi « Poste ». Vous *prenez* (« Prendre » [Claim]) un poste de console vacant, vous *demandez* (« Demander » [Request]) un poste occupé (son titulaire dispose d'une minute pour le céder ou le garder) et vous le *libérez* (« Libérer » [Release]) en partant. Une même personne peut occuper plusieurs postes de console, comme dans les petites équipes du chapitre 4 ; le sélecteur change alors le poste actif, et chaque commande, étape de procédure et entrée de journal est enregistrée au nom du poste d'où elle a été envoyée et de la personne qui l'a envoyée. Lorsque les places ne sont pas attribuées, le sélecteur change simplement de poste et le journal marque chaque entrée comme non vérifiée.

## C.4 La console en un coup d'œil

Le MCS a la même disposition à tous les postes.

- **Barre supérieure.** Les horloges (UTC, temps écoulé depuis le lancement et heure bord ; une étiquette « FORMATION » [TRAINING] signale que l'horloge sol est le temps du simulateur), le sélecteur de poste, le bouton des alarmes avec le nombre d'alarmes non acquittées, les liens vers la télémesure différée et vers le journal de bord, le bouton « Voix » (Voice), les sélecteurs de thème et de langue, le bouton d'aide (**?**) et un indicateur de liaison.
- **Bandeau de situation.** Sous la barre supérieure, quatre cases répondent aux questions qu'un opérateur se pose d'abord : « Je le vois ? » (Can I see it?) pour l'arrivée de la télémesure et sa fraîcheur, « Je lui parle ? » (Can I talk?) pour le temps avant l'acquisition ou la perte du signal, la station et le débit descendant actif et commandé, « Va-t-il bien ? » (Is it well?) pour les alarmes, et « Et ensuite ? » (What's next?) pour le prochain événement programmé. Lisez-le avant tout le reste.
- **Rail de navigation.** À gauche, un bouton par page (tableau C.3). Une petite marque sur le bouton d'un sous-système signale un avertissement ou une alarme sur ce sous-système.
- **Zone de travail.** La page choisie sur le rail.
- **Volet droit.** Le journal des alarmes, le journal de bord et les boucles vocales s'ouvrent ici, à côté de la zone de travail, et restent ouverts quand vous changez de page.
- **Tiroir inférieur.** Des onglets pour le flux d'événements, les paquets de télémesure bruts, l'historique des commandes, le journal de console (avec « Note » et « Repère » [Mark]), les notes de passation et le tour GO/NO-GO.

**Tableau C.3** — Pages du rail de navigation.

| Rail | Page | Ce qu'elle affiche ou permet |
|---|---|---|
| OVR | Vue d'ensemble | Tout le satellite sur une page : mode, puissance, attitude, thermique, liaison et les sous-systèmes que suit votre poste |
| EPS, TCS, AOC, TTC, PLD, PRP, OBD | Pages de sous-système | Un synoptique et une mosaïque de télémesure pour un sous-système, avec les couleurs de limite et la péremption, et les commandes rapides de ce sous-système |
| CMD | Commande | Le constructeur de commandes, les commandes rapides, le vidage de la télémesure stockée et le pilotage de la télémesure de servitude |
| FDR | FDIR | Les surveillances de bord et les règles d'événement-action telles que le satellite les a rapportées en dernier, l'état FDIR et le journal des alarmes et anomalies |
| PRC | Procédures | Le chargeur et l'exécuteur de procédures, la fiche de procédure, le forçage manuel et un éditeur de procédure |
| TRD | Tendances | Les valeurs archivées de tout paramètre en fonction du temps, et la relecture de la télémesure stockée d'un sous-système |
| PUS | Services PUS | Des commandes service par service (télémesure de servitude, événements, mémoire, temps, plan bord, surveillance et événement-action) |
| MAN | Manuel | Le manuel utilisateur du satellite, filtré sur les sous-systèmes de votre poste |

La couleur des affichages suit le chapitre 6. Une valeur est verte à l'intérieur de ses limites, jaune dans la bande d'avertissement et rouge dans la bande d'alarme ; la péremption est signalée à part, car une valeur périmée est une valeur que le sol ne connaît plus, ce qui est autre chose qu'une valeur mauvaise. La couleur de limite provient de deux sources indépendantes, les limites sol et les surveillances de bord, qui forment volontairement deux ensembles différents (l'annexe B donne les deux). La couleur n'est jamais le seul repère : chaque état a aussi une forme et un mot, et le bouton « Niveaux de gris » (Greyscale) du panneau d'aide affiche la console sans couleur.

## C.5 Boucles vocales

Le bouton « Voix » ouvre le panneau des boucles vocales dans le volet droit. Chaque boucle est une touche à trois états : « Arrêt » (off), « Écoute » (monitor : vous l'entendez) et « Parole » (talk : vous l'entendez et pouvez parler). Le tableau C.4 donne les boucles ; les états de touche permis à chaque poste sont fixés dans la configuration, et le panneau s'ouvre avec votre propre boucle en parole et la boucle du directeur de vol en écoute.

**Tableau C.4** — Les boucles vocales d'EOSAT-1 dans le MCS.

| Boucle | Qui y parle | Qui l'écoute |
|---|---|---|
| Boucle DV | Tous les postes | Tous les postes |
| Coordination ops | Tous les postes (conversations parallèles qui ne doivent pas encombrer la boucle DV) | Désactivée par défaut |
| EPS / TCS | Puissance et thermique, Propulsion, DV | Tous les autres |
| SCAO / FDYN | Dynamique du vol (FDYN), Propulsion, DV | Tous les autres |
| TT&C | TT&C, DV | Tous les autres |
| Charge utile | Opérations charge utile, DV | Tous les autres |
| FDIR / Systèmes | FDIR / Systèmes, DV | Tous les autres |
| Propulsion | Propulsion, Dynamique du vol (FDYN), DV | Tous les autres |

*[Source : sim/configs/eosat1/voice/voice_loops.yaml]*

La parole fonctionne en alternat : maintenez la barre **Espace** (quand le panneau a le focus et que vous n'êtes pas en train de saisir du texte) ou maintenez le bouton de parole, et relâchez pour arrêter. Un verrou (« Verrouiller » [Latch]) garde le micro ouvert, pour les rares cas du chapitre 5 où le DV passe en micro ouvert ; il est signalé par un contour orange. Fermer le volet vous laisse connecté ; « Quitter » (Leave), dans le panneau, vous déconnecte. Les boucles ont besoin d'un serveur vocal, que fournit une installation hébergée ; sur une installation sur ordinateur portable qui n'en a pas, n'importe quelle conférence téléphonique ou une salle commune remplit le même rôle, et la discipline du chapitre 5 ne change pas.

Deux règles du chapitre 5 s'appliquent ici : un GO n'est valable que s'il est prononcé sur la boucle, jamais s'il est saisi par écrit, et le journal de console et les notes de passation portent les valeurs, les notes et les points à transmettre plutôt que des intentions de commande.

## C.6 Où se trouve chaque champ de la fiche sur la console

Le MCS possède sa propre copie de chaque procédure, sous le même identifiant que la fiche du livre. La copie du simulateur est le texte complet du manuel dont la fiche a été tirée : elle est donc plus longue et plus explicative, mais elle envoie les mêmes commandes et contrôle les mêmes limites, car toutes deux proviennent de la même configuration. Le tableau C.5 indique où chaque champ d'une fiche du livre (voir « Comment lire une fiche d'exploitation » dans les pages liminaires) se trouve ou s'exécute sur la console.

**Tableau C.5** — Les champs de la fiche et leur place dans le MCS.

| Champ de la fiche | Sur la console |
|---|---|
| Identifiant, titre, famille, révision | La liste des procédures de la page PRC (choisir « Procédure ops » [Ops procedure] comme source) ; l'en-tête de la fiche chargée |
| Phase, responsable, appui, autorité GO | L'en-tête de la fiche ; le responsable est le poste qui la charge et l'exécute, et seuls ce poste ou le DV peuvent la démarrer, la mettre en pause, la faire avancer d'une étape ou l'abandonner |
| Objectif, déclencheur, état d'entrée | Les premières sections de la fiche sur la page PRC. Pour les fiches de contingence, le déclencheur est aussi l'alarme qui propose la fiche (§C.8) |
| Préconditions GO | Les prérequis de la fiche, qui deviennent des cases à cocher sur la page PRC ; les valeurs se lisent sur les pages de sous-système, la vue d'ensemble et le bandeau de situation |
| Télémesure requise et lignes rouges | Les pages de sous-système (les couleurs de limite proviennent des mêmes limites) ; TRD pour l'historique récent |
| Encadré ABANDON et ATTENTE | Les boutons « Abandonner » (Abort ; appuyer, puis confirmer) et « Pause » de l'exécuteur ; la décision est annoncée sur la boucle DV |
| Étape : Qui | Le poste qui envoie la commande de l'étape. Changer de poste (ou de poste de console) avant l'envoi si l'étape relève d'une autre console |
| Étape : télécommande TC[s,st] et mnémonique | L'exécuteur l'envoie avec « Étape » (Step) ; ou bien sélectionner la même commande dans la liste du catalogue de la page CMD, remplir les champs et « Envoyer » (Send) |
| Étape : vérification attendue et délai | Le suivi de vérification de la commande (acceptation, démarrage, fin d'exécution) sur la page CMD et dans l'historique des commandes ; la valeur de télémesure sur la page du sous-système ; « Relever les valeurs » (Capture values) pour l'étape, sur la fiche de procédure |
| SI NON | Le résultat « Échouée » (Failed) de l'étape et une note ; suivre la branche que donne la fiche, ou mettre en pause et appeler le DV |
| État final | La vue d'ensemble et les pages de sous-système ; relever les valeurs à la dernière étape |
| Fiche suivante | La charger sur la page PRC ; l'exécuteur n'enchaîne pas les fiches de lui-même |
| Visa | L'enregistrement de l'exécution dans le journal de bord (onglet « Cahier d'exercices » [Workbook]) et une entrée dans le journal de console ; l'onglet « Passation » (Handover) pour tout ce que le quart suivant doit savoir |

## C.7 Exécuter une fiche de bout en bout

La séquence ci-dessous est la même pour toutes les fiches. Elle suppose que le poste responsable tient la fiche et que le DV détient le GO ; dans une petite équipe, une seule personne peut assurer les deux rôles.

1. **Briefing.** Ouvrez la fiche sur la page PRC : choisissez « Procédure ops » comme source, sélectionnez la fiche par son identifiant et appuyez sur « Charger » (Load). La fiche s'affiche en entier sous l'exécuteur. Lisez à voix haute sur la boucle l'objectif, les critères d'abandon et les étapes si l'équipe ne l'a jamais exécutée (chapitre 7).
2. **Vérifier les préconditions.** Cochez chaque prérequis sur la fiche de procédure (Procedure card) à mesure que vous le confirmez sur les affichages. Consultez le bandeau de situation : une fiche qui envoie des commandes a besoin d'un contact (« Je lui parle ? ») et d'un temps de contact restant suffisant pour ses étapes. Une case que vous ne pouvez pas cocher est un NO-GO.
3. **Demander le GO.** Appelez le DV sur la boucle. Pour une fiche qui exige l'accord de tous les postes, le DV lance un tour (« Lancer le sondage » [Start poll]) dans l'onglet GO/NO-GO du tiroir inférieur ; chaque poste y répond GO, NO-GO ou STANDBY, ainsi que sur la boucle, et le tour est consigné.
4. **Dérouler les étapes une à une.** Laissez « pas à pas » (step-by-step) coché, appuyez sur « Début » (Start), puis sur « Étape » pour chaque étape après l'avoir annoncée sur la boucle. Chaque étape de commande envoie sa télécommande ; chaque étape de vérification attend la condition de télémesure, avec le délai de l'étape. Vous pouvez tout aussi bien envoyer chaque commande vous-même depuis la page CMD : sélectionnez-la dans la liste du catalogue (seules les commandes de votre poste sont proposées), remplissez les champs typés (les octets bruts sont construits pour vous et affichés en dessous), et appuyez sur « Envoyer » ou sur **Entrée**.
5. **Commandes critiques.** Une commande marquée critique dans le catalogue a un bouton d'envoi à rayures orange : un premier appui l'arme, et un second appui dans les secondes qui suivent l'envoie. Ne l'armez qu'après le GO du DV sur la boucle. La même règle des deux appuis protège le bouton « Abandonner » de l'exécuteur.
6. **Vérifier.** Après chaque commande, suivez sa vérification : acceptée, démarrée, terminée, ou en échec avec un motif. Un refus s'affiche avec son motif (mauvais poste, argument hors plage, commande non autorisée dans l'image logicielle en cours, pas de contact) et n'est jamais corrigé automatiquement. Lisez ensuite la valeur attendue sur la page du sous-système, et marquez l'étape « Fait » (Done) ou « Échouée » sur la fiche de procédure. « Relever les valeurs » inscrit les valeurs en direct à côté des valeurs attendues dans l'enregistrement.
7. **Hors nominal.** Si un contrôle échoue, marquez l'étape « Échouée », ajoutez une note et suivez la ligne SI NON de la fiche. Si la fiche demande une attente, appuyez sur « Pause » et annoncez-le sur la boucle ; le DV autorise la reprise (« Reprendre » [Resume]). « Sauter » (Skip) n'est permis que si la télémesure montre déjà l'état final de l'étape, et le saut est consigné. Le « Forçage manuel » (Manual override), sur la page PRC, envoie une commande hors fiche pendant une exécution ; c'est une décision du directeur de vol, consignée comme un écart. « Abandonner » met fin à l'exécution.
8. **Clôturer.** Confirmez l'état final, relevez les valeurs finales et utilisez « Consigner une décision » (Record decision) à la dernière étape pour tout ce qui a été décidé pendant l'exécution. Chargez la fiche suivante indiquée sur la fiche, ou passez la main : l'onglet « Passation » contient les points destinés au quart suivant, et l'onglet « Cahier d'exercices » du journal de bord contient la fiche remplie, qui est l'enregistrement de l'exécution qu'utilisent un débriefing ou une fiche d'anomalie.

Pour que l'enregistrement soit utile, appuyez sur « Repère » dans le journal de console à chaque moment clé (acquisition du signal, GO, anomalie, perte du signal), afin que la chronologie puisse être reconstituée plus tard à partir de l'archive de télémesure, et rédigez les notes comme des constats chiffrés plutôt que comme des impressions.

## C.8 Alarmes et fiches de contingence

Une alarme apparaît dans le « Journal des alarmes » (Alarm journal) du volet droit (le bouton des alarmes ou la touche **A** l'ouvre). Chaque ligne indique l'heure, une priorité, le sous-système, le paramètre ou l'événement et la valeur. Deux boutons figurent sur la ligne :

- « ACQ » (ACK) acquitte l'alarme : vous l'avez vue. L'alarme cesse de clignoter, mais le paramètre reste hors limites tant que la télémesure ne montre pas le contraire. **K** acquitte la première alarme non acquittée de la liste.
- Le **bouton de fiche**, libellé d'un identifiant de fiche, ouvre la fiche de contingence que le MCS associe à ce paramètre ou à cet événement (l'annexe B, §B.9, donne les associations). C'est un point de départ pour la méthode de traitement des anomalies du chapitre 17, qui ne remplace pas le diagnostic.

Le journal affiche par défaut les sous-systèmes de votre poste ; le filtre l'élargit à tous les sous-systèmes ou le restreint par gravité. Le bouton chaîne d'une alarme ouvre une vue de « Chaîne causale » (Causal chain) qui relie l'alarme aux événements de bord et aux déclenchements de règles qui l'entourent.

La page FDR montre ce que le satellite a rapporté de sa propre gestion des pannes : l'état FDIR, chaque surveillance de bord et chaque règle d'événement-action avec son état tel qu'il a été rapporté en dernier, et un journal des événements, des transitions de surveillance, des déclenchements de règles, des rejets de commandes et des changements de mode. Ses boutons demandent au satellite un nouveau rapport de ses surveillances et de ses règles, et activent ou désactivent la surveillance de bord dans son ensemble. Modifier une seule surveillance ou une seule règle est un changement de configuration, effectué uniquement depuis une fiche et sous l'autorité du DV (chapitre 17).

## C.9 S'entraîner

- **Exécutez d'abord les fiches nominales.** De LEOP-001 à LEOP-007, puis les fiches de mise en service dans l'ordre, à partir d'une nouvelle session. L'état du satellite à la fin de chaque fiche est la précondition de la suivante : l'enchaînement fait donc connaître le satellite autant que les procédures.
- **Seul d'abord, puis en équipe.** Une personne peut occuper les sept postes de console et exécuter n'importe quelle fiche, en changeant de poste au gré de la colonne Qui. C'est la meilleure façon d'apprendre une fiche ; c'est en l'exécutant en équipe, sur les boucles, qu'on apprend l'exploitation.
- **Annoncez chaque étape sur une boucle, même seul.** Énoncer l'étape, la commande et la valeur attendue à voix haute, puis relire le résultat, est l'habitude qui compte dans une vraie salle.
- **Utilisez la page des tendances après chaque passage.** Tracez les paramètres que la fiche surveillait sur le passage et sur l'orbite qui l'a précédé. L'essentiel de ce que dit le chapitre 11 sur l'analyse de tendances s'apprend en faisant cela.
- **Lisez la télémesure stockée.** Après la perte du signal, la page de télémesure différée montre ce qui s'est passé pendant que le satellite était hors contact ; comparez-le avec ce que prévoyaient les fiches.
- **Tenez un enregistrement honnête.** Une étape échouée marquée « Échouée », avec une note, apprend davantage au débriefing qu'une exécution d'apparence parfaite.
- **Vérifiez les libellés à l'écran.** Si une page, un bouton ou une touche diffère de cette annexe, suivez l'écran et le panneau d'aide.

## C.10 Raccourcis clavier

**Tableau C.6** — Raccourcis clavier de la console du MCS et du panneau vocal. Les touches de lettre sont sans effet tant que le curseur est dans un champ de texte.

| Touche | Action |
|---|---|
| **?** | Afficher ou masquer le panneau d'aide (« Raccourcis clavier » [Keyboard shortcuts]), qui donne les raccourcis de la version en cours |
| **Échap** | Fermer la boîte de dialogue ou le tiroir ouvert ; sinon, revenir à la page Vue d'ensemble |
| **F6** | Déplacer le focus vers la région suivante : barre supérieure, rail, zone de travail, tiroir inférieur |
| **←** **→** sur le rail | Page précédente ou suivante |
| **Entrée** dans un champ de commande | Envoyer la commande (une commande critique doit d'abord être armée) |
| **Entrée** dans la zone de passation ou du journal de console | Ajouter la note |
| **A** | Ouvrir le journal des alarmes |
| **K** | Acquitter la première alarme non acquittée |
| **Tab** dans le journal des alarmes | Parcourir ses commandes |
| **Espace** dans le panneau vocal | Parler en alternat (maintenir) |

*[Source : le panneau d'aide et le panneau vocal du MCS du logiciel ouvert, à la configuration de référence du livre]*
