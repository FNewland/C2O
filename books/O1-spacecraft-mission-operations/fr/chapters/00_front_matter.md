---
title: "Exploitation des missions spatiales — Un manuel ouvert sur la conduite d'un petit satellite"
authors: "Franz Newland"
version: "OER edition 1.0 — 2027"
licence: "CC BY 4.0"
language: fr
toc: true
---

# Comment utiliser ce livre

Ce livre est un manuel ouvert consacré à l'exploitation d'un petit engin spatial : ce que fait une équipe, depuis l'instant où l'engin quitte le lanceur jusqu'à celui où il est éteint pour de bon, pour le garder en bonne santé et lui faire remplir sa mission. Il s'adresse aux étudiantes et étudiants de dernière année de premier cycle et des cycles supérieurs, ainsi qu'aux jeunes ingénieures et ingénieurs qui ont abordé la conception des engins spatiaux et veulent maintenant savoir comment on les pilote, et à toute personne qui rejoint une équipe d'exploitation pour la première fois.

C'est le volume O1 de la collection ouverte de manuels spatiaux. Le volume D1, *Conception concourante d'engins spatiaux*, conduit une mission du besoin jusqu'à une conception revue et traite les opérations dans la mesure où la conception doit les permettre. Ce livre commence là où D1 s'arrête. Il y renvoie par son titre lorsqu'un sujet de conception importe à l'opérateur, et il laisse la chaîne radiofréquence à *Signals from Orbit* (O2, « Les signaux venus de l’orbite »), la détermination d'orbite et l'analyse des conjonctions à *Space Situational Awareness Analysis* (O3 : surveillance, catalogage et analyse des rapprochements à partir de données publiques). Chaque sous-système y est vu du côté de l'opérateur : ce que l'on surveille, ce que l'on commande et ce qui tombe en panne.

**Partie I — Fondements (chapitres 1–3)** fait le pont entre la conception et l'exploitation, présente le satellite que le livre fait voler et son segment sol, et suit une télécommande de la console de l'opérateur jusqu'à l'engin spatial, puis retour.

**Partie II — Le centre de contrôle des opérations et ses outils (chapitres 4–11)** décrit le centre d'opérations : ses salles, ses postes et ses lignes d'autorité ; la boucle vocale et la passation de consignes entre quarts ; le système de contrôle de mission ; les procédures et les outils qui les exécutent ; la planification et la programmation ; la dynamique du vol ; les stations sol et les réseaux ; enfin l'archive, l'analyse de tendances, les rapports et le suivi des anomalies.

**Partie III — Les phases d'exploitation et leurs fiches (chapitres 12–16)** parcourt les phases d'une mission et les revues d'aptitude qui les séparent, la préparation de l'équipe, la phase de lancement et de début d'orbite, la mise en service et l'exploitation courante, avec les fiches d'exploitation de chaque phase.

**Partie IV — Anomalies, contingences et urgences (chapitres 17–19)** donne une méthode de traitement des anomalies, les fiches de contingence, ainsi que les fiches d'urgence, de fin de vie et de retrait de service.

**Partie V — Référence** contient le catalogue des fiches (annexe A), la référence de télémesure, de surveillance et de FDIR, publiée en ligne (annexe B), la seule description du livre de l'interface utilisateur du simulateur ouvert (annexe C) et un glossaire bilingue (annexe D).

Chaque chapitre des parties I–IV s'ouvre sur un court paragraphe et une liste d'objectifs d'apprentissage, et se termine par une synthèse, des exercices et des références. La plupart des exercices demandent une calculatrice ou un tableur ; certains vous demandent de dérouler une fiche sur le simulateur ouvert décrit à l'annexe C.

### L'exemple de vol : EOSAT-1

Un seul satellite porte le livre. EOSAT-1 est un CubeSat 6U d'observation de la Terre d'une masse sèche de 12,0 kg, sur une orbite héliosynchrone d'altitude moyenne 513 km et d'inclinaison 97,39°, avec une heure locale du nœud ascendant d'environ 10 h 00. Il boucle une orbite en 94,5 minutes et est suivi par un réseau de cinq stations à haute latitude. Sa liaison descendante en bande S offre trois débits : un palier de survie à 1 kbit/s, un palier à 16 kbit/s pour la servitude courante et un palier à 128 kbit/s pour les vidages d'images. EOSAT-1 emporte une propulsion, un récepteur GPS, un détecteur d'imageur refroidi et des équipements redondants : il peut donc tomber en panne de toutes les façons dont un livre d'exploitation a besoin.

EOSAT-1 vole sur un simulateur et un système de contrôle de mission à code source ouvert écrits par l'auteur. Chaque fiche de ce livre, à l'exception des trois fiches de fin de vie rédigées pour le chapitre 19, provient d'une procédure de ce simulateur et peut y être déroulée ; c'est ainsi que les fiches ont été vérifiées. Le livre a pour objet l'exploitation. Les chapitres décrivent les centres d'opérations et les outils en général, avec le simulateur comme exemple suivi, et les écrans et les touches du simulateur n'apparaissent qu'à l'annexe C. EOSat-3U, le satellite 3U de *Conception concourante d'engins spatiaux*, apparaît dans le pont du chapitre 1 et dans certains exercices.

### Valeurs numériques

Chaque valeur numérique d'EOSAT-1 dans ce livre provient de la configuration du simulateur figée pour cette édition, ou est calculée à partir d'elle. La version de la configuration et l'origine de chaque valeur sont consignées dans le journal des valeurs publié avec les sources du livre : chacun peut ainsi vérifier une valeur, et l'édition suivante pourra les mettre toutes à jour ensemble. Les lignes de source sous les tableaux et les figures citent le journal des valeurs et, lorsqu'une valeur est lue directement, le fichier de configuration du simulateur dont elle provient (par exemple `ttc.yaml` ou `procedure_index.yaml`) ; les deux font partie des sources publiques du livre.

### Conventions

Le livre utilise les unités SI ; l'édition française suit les conventions typographiques du français européen. Les télécommandes et les rapports de télémesure de la norme ECSS d'utilisation des paquets (PUS) s'écrivent TC[service, sous-type] et TM[service, sous-type], comme dans le premier volume. Les noms de paramètres (tels que `eps.bus_voltage`) et les mnémoniques de commande (tels que `AOCS_SET_MODE`) sont des identifiants d'EOSAT-1 ; ils sont imprimés dans une police sans empattement et ne sont pas traduits. Les heures sont en UTC. Les postes d'exploitation sont désignés par les indicatifs du tableau des postes du chapitre 4. Les intitulés de postes désignent des fonctions et s'appliquent indifféremment à toutes et à tous.

# Comment lire une fiche d'exploitation

Chaque procédure de ce livre est imprimée sous forme de fiche qu'un opérateur de console peut suivre sous la pression du temps, parfois à la fin d'un quart de nuit, souvent photocopiée en noir et blanc. Une fiche dit ce qui doit être vrai avant de commencer, ce qu'il faut surveiller, ce qu'il faut envoyer et ce qu'il faut voir après chaque étape, quand s'arrêter et où aller ensuite. Les fiches sont identifiées par une famille et un numéro, comme `LEOP-001` ou `CTG-005`. Les numéros sont ceux du simulateur : une fiche, la procédure du simulateur dont elle provient et tout support de cours qui la cite partagent ainsi un même identifiant.

### Familles de fiches

La famille d'une fiche est indiquée de quatre façons à la fois, de sorte qu'une copie en noir et blanc se lise exactement comme l'original en couleur : une étiquette textuelle, une forme, un style de bandeau et une couleur.

{{card-key}}

### Formats

Une fiche complète est imprimée sur une **double page**. Elle commence toujours sur une page de gauche, pour que le livre s'ouvre à plat : le résumé (quoi, quand, qui, limites, critères d'abandon) est à gauche et les étapes sont à droite. Une fiche courte tient sur **une page**. Une fiche abrégée de contingence, d'urgence ou de passation est imprimée sous forme de **fiche rapide** d'une demi-page, deux par page, avec un trait tireté le long duquel découper. Une fiche n'est jamais coupée ailleurs.

### Règles de lecture

1. **Lisez toute la fiche avant l'étape 1**, y compris l'encadré d'abandon. Cochez chaque précondition GO. Une case que vous ne pouvez pas cocher est un NO-GO.
2. **Une étape, une vérification.** N'envoyez pas la télécommande suivante avant d'avoir vu la télémesure de la colonne de vérification. Si elle n'apparaît pas, faites ce que dit la ligne **SI NON** en italique.
3. **Les lignes marquées ATTENTE sont des points d'attente.** Rien de ce qui suit n'est envoyé avant que le directeur de vol ait donné le GO sur la boucle vocale.
4. **Les lignes SI en retrait sont des branchements.** Un numéro de fiche encadré, comme `CTG-005`, signifie : quittez cette fiche et déroulez celle-là.
5. **L'encadré hachuré arrête la fiche.** Les critères d'abandon s'appliquent à chaque étape, y compris celles où ils ne sont pas imprimés.
6. **Les télécommandes suivent la notation PUS-C** : la TC[service, sous-type] encadrée, puis le mnémonique de la commande et ses arguments, puis la fonction en clair.
7. **L'état final d'une fiche est la condition préalable de la suivante.** Chaque fiche nomme sa fiche suivante ; une fiche de contingence nomme la fiche qui permet de s'en rétablir. Une fiche de contingence qui se termine avec le satellite revenu là où il était au début du problème porte la mention **RETOUR → fiche interrompue** : revenez à la fiche que vous avez quittée, à l'étape notée en entrant.
8. **Signez la fiche** à la fin : le responsable, le directeur de vol, le numéro de passage ou d'anomalie, et les heures en UTC. La fiche signée fait partie du journal d'exploitation.
