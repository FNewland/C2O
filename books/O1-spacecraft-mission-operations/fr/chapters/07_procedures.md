# Chapitre 7 — Procédures et outils d'exécution des procédures

> **Prérequis conseillés.** ECSS-E-ST-70-32C (*Test and operations procedure language*) ; ECSS-E-ST-70C (*Ground systems and operations*), clauses 5.3, 5.4 et 5.8 ; ECSS-E-ST-70-01C (*On-board control procedures*). Ce chapitre s'appuie sur les types de procédures et la structure de procédure en sept parties de *Conception concourante d'engins spatiaux*, chapitre 18, §18.4, sur la vie d'une télécommande et ses rapports de vérification au chapitre 3, et sur le système de contrôle de mission et sa pile de commandes au chapitre 6. Le format de fiche présenté au §7.7 est celui de toutes les fiches des parties III et IV ; la clé de lecture des fiches figure dans les pages liminaires.

Un engin spatial se pilote à partir de procédures. Chaque télécommande qui quitte le sol pendant un passage a été écrite, vérifiée et approuvée des jours ou des mois plus tôt, et le travail du contrôleur à la console est d'exécuter ce plan écrit, de vérifier chaque étape dans la télémesure et de s'arrêter dès que le satellite le contredit. Ce chapitre explique ce que contient une procédure d'exploitation, comment le langage de procédures de l'ECSS la structure, quelle part une machine peut en exécuter, comment se comporte un exécuteur de procédures étape par étape, comment on démontre qu'une procédure est correcte avant de l'avoir jamais exécutée en vol, et comment le jeu de procédures est maintenu sous gestion de configuration pendant toute la vie de la mission. Il se termine par la fiche de référence d'exploitation, le format sous lequel ce livre imprime chaque procédure d'EOSAT-1.

## Objectifs d'apprentissage

À la fin de ce chapitre, vous serez capable de :

1. Identifier les parties conditions préalables, corps principal, surveillance et confirmation d'une procédure d'exploitation et expliquer l'apport de chacune
2. Classer une étape de procédure selon son niveau d'automatisation et justifier la place d'une procédure donnée sur cette échelle
3. Suivre les états d'un exécuteur de procédures à travers une étape, une vérification, un branchement et une attente, et indiquer ce que fait l'exécuteur à l'expiration d'un délai
4. Planifier la validation d'une procédure nouvelle ou modifiée, en choisissant entre relecture, exécution sur simulateur, essai de validation système et répétition
5. Appliquer la gestion de configuration à une modification de procédure, y compris une modification urgente faite pendant une contingence
6. Lire une fiche de référence d'exploitation d'EOSAT-1 et faire correspondre chacun de ses blocs à la structure de procédure de l'ECSS

Les produits commerciaux et logiciels sont cités dans ce chapitre à titre d'exemples représentatifs, sans aucune recommandation.

---

## 7.1 À quoi sert une procédure

Une procédure d'exploitation est une suite d'actions écrite et approuvée qui fait passer le satellite d'un état connu à un autre. Elle désigne les télécommandes à envoyer, la télémesure qui prouve que chacune a fonctionné, les décisions que l'équipe doit prendre en chemin, et la conduite à tenir quand le satellite ne réagit pas comme prévu.

Les procédures existent pour trois raisons. D'abord, elles sortent la réflexion du passage. Un passage en orbite basse au-dessus d'une station polaire dure quelques minutes, et chacune d'elles sert à envoyer, vérifier et décider ; il n'y a pas le temps d'élaborer une séquence de commandes à partir du manuel utilisateur. Ensuite, elles permettent de vérifier la réflexion. Une séquence écrite peut être revue par les ingénieurs du satellite, exécutée sur un simulateur et comparée à la conception avant que quiconque lui confie le véritable engin. Enfin, elles rendent les opérations reproductibles. Une procédure exécutée aujourd'hui par le quart du matin et le mois prochain par le quart de nuit donne le même résultat, et quand ce n'est pas le cas, la différence est un fait à analyser plutôt qu'une question de style.

*[Source : ECSS-E-ST-70C, §5.3.2 (procédures d'exploitation : autorisation, applicabilité, conditions avant, pendant et après l'exécution) et §5.4.2 (validation des données d'exploitation de la mission)]*
*[URL : https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/]*

### 7.1.1 D'où viennent les procédures

Le constructeur du satellite livre un manuel utilisateur accompagné d'un ensemble de procédures d'utilisation de chaque équipement : séquences de mise sous tension, changements de mode, étalonnages, reprises après des pannes connues. ECSS-E-ST-70C les appelle procédures du manuel utilisateur et demande à l'équipe d'exploitation de les développer en procédures d'exploitation en vol en y ajoutant le côté segment sol : quelle station, quelle console, quelle vue, quelle vérification, quelle autorité. Une procédure du manuel utilisateur dit comment mettre la charge utile sous tension ; la procédure d'exploitation en vol dit qui la met sous tension, pendant quel passage, après quel GO, et ce que l'opérateur charge utile doit voir sur la vue avant de dire « terminé ».

Deux autres sources alimentent le jeu. Le concept d'opérations propre à la mission définit les activités de routine (prise de vue, transmission des données, gestion du moment cinétique, synchronisation de l'horloge) et donc les procédures nominales. L'analyse des défaillances de la conception (l'AMDEC de *Conception concourante d'engins spatiaux*, chapitre 15) liste les défaillances auxquelles l'équipe doit être prête, et chaque défaillance crédible appelant une réponse sol devient une procédure de contingence ou d'urgence.

### 7.1.2 Familles et effectifs pour EOSAT-1

EOSAT-1 dispose de 73 procédures d'exploitation, réparties en six familles (tableau 7.1). Ce sont les procédures mêmes qu'exécutent le simulateur ouvert et le système de contrôle de mission, et chaque fiche des parties III et IV est l'une d'elles.

**Tableau 7.1** — Le jeu de procédures d'EOSAT-1 par famille (index des procédures du simulateur au commit de référence du livre).

| Famille | Plage d'identifiants | Nombre | Utilisation | Chapitre du livre |
|---|---|---|---|---|
| Lancement et début d'orbite (LEOP) | LEOP-001 … LEOP-007 | 7 | Premiers passages après la séparation | 14 |
| Mise en service (COM) | COM-001 … COM-013 | 13 | Vérification équipement par équipement jusqu'à la déclaration des opérations nominales | 15 |
| Nominal (NOM) | NOM-001 … NOM-014 | 14 | Exploitation courante, y compris les manœuvres et le retrait de service | 16 (NOM-014 : 19) |
| Contingence (CTG) | CTG-001 … CTG-030 | 30 (27 actives ; CTG-018, CTG-022 et CTG-026 retirées) | Anomalies connues avec une réponse planifiée | 18 |
| Urgence (EMG) | EMG-001 … EMG-006 | 6 | Menaces pour le satellite qui exigent une réponse immédiate | 19 |
| Fin de vie (EOL) | EOL-001 … EOL-003 | 3 | Passivation, arrêt définitif des émetteurs et clôture après les poussées de retrait de service | 19 |

La distinction entre contingence et urgence est une question de temps. Une procédure de contingence suppose que le satellite est en sécurité pour l'instant et que l'équipe peut diagnostiquer avant d'agir ; une procédure d'urgence suppose qu'attendre est en soi un risque, si bien que le directeur de vol peut agir directement, sans le tour de table habituel. Le chapitre 17 développe cette distinction.

### 7.1.3 Ce qu'une procédure n'est pas

Une procédure n'est pas un guide de dépannage. Elle couvre les cas que ses auteurs ont prévus et s'arrête à leur limite. Quand le satellite fait quelque chose que la procédure ne décrit pas, la bonne réponse est de se mettre en attente, de mettre en sécurité et de faire remonter, plutôt que d'improviser l'étape suivante. Le chapitre 17 appelle cela « mettre en sécurité avant de diagnostiquer ».

Une procédure ne remplace pas non plus la connaissance du satellite. Un contrôleur capable d'exécuter chaque étape de la fiche de transmission des données (NOM-003), mais incapable de dire pourquoi la liaison doit être au palier de haut débit avant le début du transfert, ne reconnaîtra pas le moment où la fiche ne correspond plus à la situation.

---

## 7.2 L'anatomie d'une procédure

ECSS-E-ST-70-32C définit un langage pour les procédures d'essai et d'exploitation, appelé PLUTO, et avec lui une structure à laquelle toute procédure, écrite ou non en PLUTO, peut être rapportée. Cette structure comporte quatre parties, dont seul le corps principal est obligatoire.

*[Source : ECSS-E-ST-70-32C, clause 5.1 et annexe A.1–A.2 (structure des procédures, étapes, logique d'exécution)]*
*[URL : https://ecss.nl/standard/ecss-e-st-70-32c-test-and-operations-procedure-language/]*

### 7.2.1 Les quatre corps

**Tableau 7.2** — Les quatre parties d'une procédure selon ECSS-E-ST-70-32C, décrites avec les mots de ce livre, et leur équivalent sur une fiche d'EOSAT-1.

| Partie | Rôle | En cas d'échec | Sur une fiche d'EOSAT-1 |
|---|---|---|---|
| **Conditions préalables** | Énonce ce qui doit être vrai avant que la procédure puisse commencer : une heure, un état du satellite, la décision d'une personne | La procédure ne commence pas | Préconditions GO (liste à cocher) |
| **Corps principal** | Poursuit le but : une suite d'étapes et d'activités, chacune avec sa propre vérification | Le résultat de chaque étape décide de la suite (§7.2.3) | Tableau des étapes |
| **Surveillance** | S'exécute en parallèle du corps principal et guette les conditions qui doivent l'interrompre ; elle peut suspendre le corps principal pendant qu'elle agit, le reprendre, y mettre fin prématurément ou l'abandonner | Passe la main à une réponse de contingence | Encadré d'abandon et d'attente (« s'applique à chaque étape ») |
| **Confirmation** | Décide si le but a été atteint une fois le corps principal terminé | La procédure se termine « non confirmée » | État final et fiche suivante |

La partie surveillance est celle qui manque le plus souvent dans les procédures artisanales, et c'est son absence qui fait le plus de dégâts. Une liste d'étapes dit quoi faire si chaque commande fonctionne. La surveillance dit pour quoi s'arrêter, quelle que soit l'étape en cours : la batterie qui descend sous sa ligne rouge, une entrée en mode survie, la fin du passage. Sur une fiche imprimée, elle devient l'encadré d'abandon en haut de la page de résumé, afin que l'opérateur le lise avant l'étape 1 plutôt qu'après l'étape 9.

La partie confirmation est la deuxième le plus souvent absente. « Toutes les étapes exécutées » et « but atteint » sont deux résultats différents : un vidage peut terminer toutes ses commandes et laisser pourtant le produit à bord parce que la liaison a lâché à mi-chemin. Un test de confirmation lit donc le résultat de la procédure plutôt que la trace de ses étapes.

### 7.2.2 Étapes et activités

À l'intérieur du corps principal, la norme distingue deux types d'éléments. Une **activité** est une chose que le système sait faire : envoyer une télécommande, exécuter une autre procédure, appeler une fonction sol. Une **étape** est un groupe nommé d'instructions doté de ses propres conditions préalables, corps principal, surveillance et confirmation, ce qui permet à l'auteur de construire une procédure à partir de sous-buts : « configurer la liaison », « ouvrir le transfert », « libérer le palier de haut débit ». Les étapes peuvent contenir des étapes, et une procédure peut en appeler une autre.

La norme distingue aussi **lancer** et **lancer et confirmer**. Lancer une activité la démarre et passe aussitôt à la suite. Lancer et confirmer la démarre et attend que sa confirmation soit connue avant que la procédure continue. Presque toutes les étapes d'une procédure d'exploitation sont du second type : envoyer, puis attendre la preuve, puis décider. Le simple lancement est réservé aux activités dont le résultat sera vérifié plus tard, comme un long étalonnage dont l'achèvement est confirmé quelques étapes plus loin.

### 7.2.3 Ce qui se passe après une étape

Quand une étape se termine, son état de confirmation est l'un de trois : confirmée, non confirmée ou abandonnée. La procédure applique alors une règle de continuation choisie par l'auteur pour chaque état. ECSS-E-ST-70-32C liste les actions possibles ; le tableau 7.3 les donne avec la formulation en clair utilisée sur les fiches.

**Tableau 7.3** — Actions de continuation après une étape (ECSS-E-ST-70-32C, annexe A.2.5), et leur expression sur une fiche.

| Action | Signification | Formulation sur la fiche |
|---|---|---|
| Continuer | Passer à l'instruction suivante | (la ligne suivante) |
| Recommencer | Répéter l'étape depuis ses conditions préalables, avec une limite de tentatives ou de durée | « SI NON : répéter une fois » |
| Lever un événement | Signaler une condition traitée par une étape de surveillance | « SI NON : aller à l'encadré d'abandon » |
| Reprendre | (surveillance uniquement) Revenir au corps principal là où il a été suspendu | « Reprendre à l'étape n » |
| Terminer | (surveillance uniquement) Mettre fin prématurément au corps principal et passer à la confirmation | « Aller à la clôture » |
| Abandonner | Finir avec l'état « abandonnée » | « ABANDON : aller à la fiche de contingence désignée » |
| Demander à l'utilisateur | Laisser une personne choisir, dans certaines limites | Ligne ATTENTE : « Tour de table du DV : GO pour continuer » |

En règle de conception, toute reprise a besoin d'une limite, faute de quoi une procédure peut tourner en boucle pendant tout un passage sur une commande qui ne réussira jamais. La décision sur la conduite à tenir quand une procédure *appelée* échoue appartient à l'appelant ; les fiches de contingence d'EOSAT-1 se terminent donc par un encadré « fiche suivante » : la fiche qui a diagnostiqué la panne passe la main à la fiche de reprise par l'intermédiaire du directeur de vol, au lieu de décider seule de la reprise.

### 7.2.4 Une panne, un niveau

ECSS-E-ST-70-32C recommande de traiter une contingence au niveau où elle se produit. Une vérification ratée à l'intérieur de « ouvrir le transfert » doit être traitée dans cette étape si une réponse locale existe (répéter la demande ; vérifier la table de transfert), et remontée seulement dans le cas contraire. Le même principe régit la gestion des pannes de bord de *Conception concourante d'engins spatiaux*, chapitre 18, §18.3 : chaque couche résout ce qu'elle peut et fait remonter le reste.

---

## 7.3 Langages de procédures et niveaux d'automatisation

Une procédure peut exister sous forme de texte lu par une personne, de script exécuté par une machine, ou de quelque chose d'intermédiaire. Choisir la place de chaque procédure est une décision de conception aux conséquences sur la sécurité.

### 7.3.1 L'échelle d'automatisation

Le tableau 7.4 place l'exécution des procédures sur une échelle à cinq niveaux. Ces niveaux sont propres à ce livre ; les systèmes sol réels emploient d'autres noms, mais tous les systèmes que connaît l'auteur peuvent y être rapportés.

**Tableau 7.4** — Niveaux d'automatisation des procédures.

| Niveau | Qui décide | Qui envoie | Qui vérifie | Exemple |
|---|---|---|---|---|
| 0 Papier | L'opérateur | L'opérateur, depuis la pile de commandes | L'opérateur, sur les vues | Une fiche de contingence imprimée à la console |
| 1 Procédure électronique | L'opérateur | L'opérateur ; la procédure préremplit chaque commande | L'opérateur, avec les valeurs attendues affichées à côté des valeurs en direct | Le MCS affiche la fiche et le paramètre en direct côte à côte |
| 2 Exécuteur supervisé | L'opérateur approuve chaque étape ou chaque attente | L'exécuteur | L'exécuteur contrôle la télémesure ; l'opérateur confirme les attentes | Un exécuteur de procédures sol qui s'arrête à chaque GO/NO-GO |
| 3 Script sol automatique | Le script, dans les limites fixées par son auteur | Le script | Le script ; l'opérateur surveille et peut l'arrêter | Un passage de routine sans opérateur |
| 4 À bord | Le logiciel de vol, dans les limites envoyées par le sol | Le satellite | Le satellite, ou personne jusqu'au passage suivant | Télécommandes datées (TC[11,4]) ; procédures de contrôle bord (démarrage par TC[18,3]) |

Monter sur l'échelle procure vitesse et constance, au prix du jugement. Un script n'oublie jamais une étape et ne fait jamais de faute de frappe dans un argument, mais il ne remarque jamais non plus que la température de la batterie monte lentement depuis trois orbites. Descendre sur l'échelle procure du jugement, au prix de la vitesse et, sous l'effet de la fatigue, de la précision.

### 7.3.2 Choisir le niveau

Trois questions déterminent la place d'une procédure.

1. **À quelle fréquence est-elle exécutée ?** Une procédure exécutée à chaque passage, comme l'ouverture de passage ou une collecte de servitude de routine, rentabilise vite son automatisation, et elle est bien caractérisée au moment où on l'automatise.
2. **Combien de ses décisions relèvent du jugement ?** Si chaque branchement peut s'écrire comme un test de télémesure, un exécuteur peut s'en charger. Si un branchement dit « évaluer si la tendance est cohérente avec la saison d'éclipses », il ne le peut pas.
3. **Que coûte une étape erronée ?** Une étape erronée dans une demande de servitude coûte quelques secondes de liaison descendante. Une étape erronée dans une séquence de propulsion ou un correctif mémoire peut coûter la mission.

EOSAT-1 montre le résultat. Sur ses 73 procédures, quatre sont liées à des définitions exécutables par la machine au commit de référence du livre : la séance de prise de vue (NOM-002), la transmission des données (NOM-003), la synchronisation de l'horloge (NOM-008) et le bilan de santé de routine (NOM-009). Les autres sont exécutées comme procédures électroniques (niveau 1) ou avec l'exécuteur s'arrêtant à chaque décision (niveau 2). La documentation du schéma de procédures du simulateur en donne la raison : la plupart des procédures de contingence ne sont volontairement pas automatisées, car leurs commandes dépendent de jugements que le texte décrit et qu'un script ne peut pas porter.

### 7.3.3 Langages et outils

Les langages de procédures sol se répartissent en trois groupes.

- **Les langages normalisés.** PLUTO (ECSS-E-ST-70-32C) est la norme européenne. Il est conçu pour être lisible par des ingénieurs qui ne sont pas programmeurs et pour exprimer directement la structure en quatre parties du §7.2. Les agences l'utilisent généralement au moyen d'un outil de préparation et d'exécution des procédures plutôt qu'en écrivant du PLUTO brut.
- **Les langages de script généralistes dotés d'une bibliothèque spatiale.** Plusieurs systèmes sol ouverts et commerciaux exécutent les procédures sous forme de scripts Python ou Ruby avec des appels de bibliothèque du type « envoyer cette commande » et « attendre cette condition de télémesure ». L'exécuteur de scripts d'OpenC3 COSMOS et l'environnement libre SPELL de SES en sont des exemples ; Yamcs propose dans le même esprit des scripts, des piles de commandes et des activités planifiées.
- **Les listes d'étapes structurées.** De nombreuses petites missions conservent leurs procédures sous forme de données structurées (YAML, JSON, table de base de données) avec un vocabulaire fixe de types d'étapes. Le segment sol d'EOSAT-1 suit cette approche, avec cinq types d'étapes : commande, attente, contrôle de télémesure, GO/NO-GO et note.

Le choix du langage compte moins que la discipline qui l'entoure. Quel que soit le langage, un outil de procédures doit fournir la structure en quatre parties, une vérification explicite pour chaque commande, le refus d'exécuter ce qu'il ne peut pas contrôler, et un journal complet.

*[Source : Yamcs Server Manual, « Activities » (activités de commande, de pile et de script ; programmation sur la chronologie) ; ECSS-E-ST-70-32C, annexe A]*

### 7.3.4 Les procédures de bord et les limites de chaque forme

Deux mécanismes de bord prolongent les procédures au-delà du passage, et le chapitre 8 utilise les deux.

Les **télécommandes datées** (service PUS 11) sont des télécommandes isolées stockées à bord et libérées à un temps bord absolu. Elles ne peuvent pas contrôler la télémesure. Quand une liste d'étapes sol est convertie en télécommandes datées, chaque contrôle de télémesure et chaque GO/NO-GO disparaissent, et tout temps de stabilisation exprimé sous la forme « attendre que le paramètre indique X » se réduit à rien, à moins que l'auteur n'ait aussi indiqué un délai explicite. Le planificateur d'EOSAT-1 émet un avertissement lorsqu'il supprime une telle étape. L'auteur d'une séquence destinée à être envoyée à bord doit donc exprimer sa temporisation par des attentes explicites.

Les **procédures de contrôle bord** (OBCP, service PUS 18) sont des séquences à plusieurs étapes stockées à bord et démarrées par une télécommande. Les OBCP d'EOSAT-1 sont des séquences temporisées linéaires : chaque étape est un délai suivi d'une télécommande complète, exécutée à travers les mêmes contrôles d'acceptation qu'une commande venue du sol, et la première étape rejetée arrête toute la procédure (arrêt sur échec). Elles n'ont ni branchement ni test de télémesure. EOSAT-1 peut contenir 16 OBCP de 32 étapes au plus chacune et démarre avec quatre d'entre elles chargées : préparation de passage, entrée en mode survie, vérification de la charge utile et manœuvre orbitale.

**Tableau 7.5** — Où s'exécute chaque forme de procédure et ce qu'elle peut faire (EOSAT-1).

| Forme | S'exécute sur | Survit à la perte du signal | Contrôle la télémesure | Branchements |
|---|---|---|---|---|
| Procédure sol (exécuteur ou manuelle) | Sol | Non | Oui | Oui |
| Télécommande datée (service 11) | Satellite | Oui | Non | Non |
| Règle événement-action (service 19) | Satellite | Oui | Déclenchée par un événement de bord | Une action par règle |
| Procédure de contrôle bord (service 18) | Satellite | Oui | Non (mise en œuvre d'EOSAT-1) | Non (mise en œuvre d'EOSAT-1) |

ECSS-E-ST-70-01C autorise des OBCP plus riches, avec conditions et boucles ; la mise en œuvre plus simple d'EOSAT-1 est typique d'un petit satellite et c'est la plus sûre pour commencer, car chaque OBCP peut être validée de manière exhaustive au sol.

*[Source : ECSS-E-ST-70-01C (procédures de contrôle bord des engins spatiaux) ; ECSS-E-ST-70-41C, services 11, 18 et 19]*

---

## 7.4 L'exécuteur de procédures : étape, vérification, branchement, attente

Un exécuteur de procédures est le logiciel sol qui exécute une procédure étape par étape sous la supervision de l'opérateur. Il se place entre le texte de la procédure et la pile de commandes du système de contrôle de mission (chapitre 6). Cette section décrit le comportement d'un exécuteur à l'aide d'un modèle d'états générique qui correspond à l'exécuteur d'EOSAT-1 et à la plupart des autres.

### 7.4.1 États de l'exécuteur

<!-- FIG: State diagram of a procedure runner. States: LOADED, READY (preconditions met), EXECUTING STEP, AWAITING VERIFICATION, HOLD (operator decision), BRANCH, SUSPENDED (watchdog active), COMPLETED (confirmed / not confirmed), ABORTED. Transitions labelled: start, step sent, verification passed, verification timeout, IF NOT, GO, NO-GO, watchdog trigger, resume, abort. Data source: generic, consistent with sim/docs/PROCEDURE_SCHEMA.md step types and ECSS-E-ST-70-32C continuation actions. House figure style. -->

![Figure 7.1](figures/out/fig_b2_07_1_runner_states.png)

**Figure 7.1** — États d'un exécuteur de procédures. Une procédure chargée devient prête quand ses conditions préalables sont remplies ; chaque étape est envoyée puis attend sa vérification ; une vérification réussie mène à la suite, une vérification ratée suit la règle SI NON de l'étape ; une attente attend une personne ; un déclenchement de la surveillance suspend le corps principal ; l'exécution se termine confirmée, non confirmée ou abandonnée.

Les états sont les suivants :

- **Chargée.** La procédure a été lue et vérifiée. Un bon exécuteur refuse de charger une procédure qui fait référence à un paramètre de télémesure qu'il ne connaît pas ou à une télécommande absente de la base de données. L'exécuteur d'EOSAT-1 vérifie chaque nom de télémesure par rapport au vocabulaire de paramètres en vigueur au moment du chargement ; un nom inconnu est rejeté avec une suggestion, au lieu d'être accepté puis découvert sous la forme d'un délai d'attente de 30 secondes expiré au milieu d'un passage.
- **Prête.** Les conditions préalables ont été évaluées et sont remplies. Celles qui exigent une personne (« directeur de vol en console ») sont confirmées par l'opérateur.
- **Exécution d'une étape.** L'exécuteur libère la télécommande de l'étape vers la pile de commandes, où elle subit les mêmes contrôles qu'une commande saisie manuellement (chapitre 6) : autorité du poste, armement des commandes critiques et éventuels verrouillages.
- **Attente de vérification.** L'exécuteur guette le résultat attendu : les rapports de vérification du service 1 (acceptation, début, fin) et la condition de télémesure désignée dans l'étape. Chaque attente a un délai.
- **Attente.** L'exécuteur a atteint un point GO/NO-GO ou une vérification ratée dont la règle est « demander ». Il attend l'opérateur, qui peut lui-même avoir besoin d'un tour de table du directeur de vol (chapitre 5).
- **Branchement.** Un test de télémesure choisit entre deux chemins. La fiche de transmission d'EOSAT-1, par exemple, teste la marge de liaison pendant le transfert et saute à l'étape de fin si elle passe sous sa limite.
- **Suspendue.** Une condition de surveillance s'est déclenchée ; le corps principal attend pendant que la réponse de contingence s'exécute.
- **Terminée ou abandonnée.** Le test de confirmation a été évalué, ou un abandon a mis fin à l'exécution.

### 7.4.2 Vérification : ce que signifie « terminé »

Le chapitre 3 a décrit les rapports de vérification qu'un satellite PUS-C renvoie pour chaque télécommande : acceptation réussie, début d'exécution, progression et fin, ou le rapport d'échec correspondant avec un code d'erreur. Un exécuteur doit les traiter comme nécessaires mais insuffisants. Un rapport de fin dit que le logiciel de bord a exécuté la commande et ne dit rien de ce qu'a fait le matériel par rapport à ce que voulait l'opérateur. Une commande de mise sous tension peut se terminer alors que le courant de l'équipement reste à zéro.

Chaque étape qui envoie une télécommande porte donc une seconde vérification dans la télémesure de servitude, avec une valeur, une tolérance et un délai. Après avoir commandé le palier de haut débit, la fiche d'EOSAT-1 pour la transmission des données demande plus que le rapport de fin : le débit TM actif doit indiquer 128 000 bit/s et les indicateurs de palier actif et commandé doivent concorder, dans un délai de 10 s. Alors seulement l'étape est terminée.

Le délai mérite réflexion. Trop court, l'exécuteur déclare un échec sur un paramètre qui allait arriver avec le paquet de servitude suivant. Trop long, une étape ratée consomme le passage. Une règle utile est « une période de servitude, plus le temps de stabilisation physique attendu, plus une marge », et la période du rapport de servitude concerné fait partie des connaissances de l'auteur de la procédure.

### 7.4.3 Attentes et GO/NO-GO

Les attentes sont les points où la procédure rend la décision aux personnes. Elles ont leur place à trois endroits : avant toute étape irréversible (un déploiement, une poussée, un correctif mémoire, la suppression d'une mémoire), à la frontière entre configurer et agir (la fiche de transmission marque une attente après la configuration de la liaison et avant l'ouverture du transfert), et partout où l'étape suivante dépend d'une information que l'exécuteur ne peut pas lire (un compte rendu de station sol, un jugement sur une tendance).

Une attente désigne qui décide et sur quoi porte la décision. « ATTENTE — le DV interroge TT&C et Payload : GO pour ouvrir le transfert » est une attente ; un simple « Pause » ne nomme ni l'un ni l'autre et ne suffit pas.

### 7.4.4 Le journal

Un exécuteur inscrit chaque événement qu'il traite dans un journal horodaté : procédure chargée, conditions préalables confirmées et par qui, chaque commande libérée et le résultat de sa vérification, chaque attente et la décision prise, chaque branchement et la valeur qui l'a déterminé, l'état final. Les horodatages portent à la fois le temps sol et le temps bord de la télémesure qui a satisfait chaque contrôle, afin que le journal puisse ensuite être aligné sur l'archive de télémesure (chapitre 11).

Le journal est la preuve de ce qui s'est passé : quand on soupçonne plus tard une procédure d'avoir causé une anomalie, il dit ce qui a été envoyé, quand, et sur la décision de qui.

### 7.4.5 L'exécuteur et l'opérateur

L'exécuteur ne remplace pas l'attention de l'opérateur. L'expérience des outils de procédures automatisés montre un schéma d'échec constant : une fois qu'un exécuteur a déroulé correctement une procédure une douzaine de fois, l'opérateur cesse de lire les étapes et se met à regarder la barre de progression. Un exécuteur supervisé doit donc faire faire à l'opérateur, à chaque attente, quelque chose qui exige de lire, comme énoncer la valeur qui a satisfait le contrôle, plutôt que d'appuyer simplement sur « continuer ». Les annonces sur la boucle vocale du chapitre 5 servent le même but. L'aviation est arrivée à la même conclusion depuis longtemps : les orientations de la FAA sur les procédures d'exploitation normalisées traitent la procédure et les tâches de surveillance du pilote qui ne pilote pas comme un seul sujet, car une procédure que personne ne vérifie activement perd une grande partie de sa protection.

---

## 7.5 Valider les procédures

Une procédure qui n'a jamais été exécutée sur un satellite représentatif est une hypothèse. La validation est l'activité qui en fait quelque chose que l'équipe peut exécuter en vol.

*[Source : ECSS-E-ST-70C, §5.3.2 (vérification des entrées du client des opérations par rapport à des modèles représentatifs du segment spatial), §5.4.2 (validation des données d'exploitation de la mission, procédures comprises), §5.6.2 (validation opérationnelle)]*

### 7.5.1 Ce que demande la norme

ECSS-E-ST-70C exige que les données d'exploitation de la mission, qui comprennent les procédures et la base de données de surveillance et de contrôle qu'elles utilisent, soient validées comme correctes et compatibles avec le satellite. Trois points de ses exigences façonnent la pratique :

- La validation utilise des outils d'essai représentatifs du satellite, principalement le simulateur opérationnel.
- La validation comprend aussi des essais sur un satellite représentatif du vol avant le lancement. Ces essais mettent en œuvre les procédures d'exploitation et les télécommandes en modes nominal et non nominal et sur les redondances. La norme précise qu'on les appelle habituellement essais de validation système (SVT).
- Les résultats, et l'état de validation de chaque donnée, sont consignés.

Une quatrième exigence concerne les contingences : si une situation non couverte par les procédures existantes survient en vol, la nouvelle procédure écrite pour y répondre est produite, validée et approuvée avant d'être exécutée. L'urgence raccourcit ce processus sans le supprimer (§7.6.4).

### 7.5.2 Niveaux de validation

La validation fonctionne comme une échelle, dont chaque barreau intercepte des erreurs que le précédent ne peut pas voir.

**Tableau 7.6** — Niveaux de validation des procédures et ce que chacun intercepte.

| Niveau | Ce qui est fait | Intercepte | Laisse passer |
|---|---|---|---|
| Relecture | Un ingénieur qui ne l'a pas écrite lit la procédure en regard du manuel utilisateur et de la base de données | Noms de commandes ou arguments erronés, vérifications manquantes, limites erronées, critères d'abandon manquants | La temporisation ; les interactions entre étapes ; tout ce que les documents eux-mêmes comportent d'erroné |
| Contrôle de base de données et de syntaxe | L'outil de procédures charge la procédure et vérifie chaque commande, argument et paramètre par rapport à la base de données | Fautes de frappe, paramètres renommés, commandes retirées de la base de données | Tout ce qui est faux sur le fond mais valide syntaxiquement |
| Exécution sur simulateur | La procédure est exécutée sur le simulateur opérationnel, en nominal et avec injection de pannes | Temporisation, temps de stabilisation, erreurs de séquencement, verrouillages, branchements qui ne se déclenchent jamais | Erreurs partagées par le simulateur et la procédure ; comportements matériels que le simulateur ne modélise pas |
| Essai de validation système | La procédure est exécutée au sol sur le satellite de vol (ou son modèle d'ingénierie), à travers le segment sol réel | Comportement du matériel, temporisation réelle, formats de télémesure réels, flux de données de bout en bout | Conditions impossibles à reproduire au sol (orbite, thermique, éclipse) |
| Répétition | L'équipe exécute la procédure dans un scénario réaliste, à la cadence réelle, avec boucles vocales et attentes | Facteurs humains : formulation peu claire, postes surchargés, attentes sans responsable clair | Combinaisons rares non scénarisées dans la répétition |

L'exécution sur simulateur mérite le plus d'attention dans une petite mission, car c'est le barreau que l'équipe peut répéter à volonté. Sa faiblesse est le piège de l'erreur partagée : si le simulateur a été construit sur le même malentendu que la procédure, tous deux seront d'accord et tous deux auront tort. Un simulateur qui n'est pas à jour par rapport au logiciel de vol est pire que pas de simulateur du tout, car il valide les procédures sur un satellite qui n'existe plus. Le cas de SOHO au §7.6.5 illustre cette défaillance.

### 7.5.3 Ce que « validé » doit signifier pour EOSAT-1

Le jeu de procédures d'EOSAT-1 est validé de deux façons qu'un lecteur peut reproduire. D'abord, un ensemble de contrôles automatiques s'exécute sur chaque procédure à chaque modification de la configuration du simulateur : chaque télécommande citée par une fiche doit exister et être acheminée par le modèle du logiciel de vol ; chaque paramètre doit exister dans la base de données de télémesure ; la liste des services PUS qu'utilise chaque fiche doit être égale à celle que le vérificateur extrait de ses étapes ; et une fiche qui ne commande rien doit être déclarée consultative, avec une raison. Ensuite, les fiches sont exécutées de bout en bout sur le simulateur, dans l'ordre du vol, et chaque constat issu d'une exécution donne lieu à une modification d'une fiche, de la configuration ou de la formation (chapitre 13, §13.4.5).

Le premier type de contrôle est peu coûteux et intercepte les dérives. Deux types de dérive sont courants dans tout jeu de procédures qui s'est étoffé au fil des ans : une entrée d'index qui liste des services que sa procédure n'utilise plus, et une procédure qui ne décrit ses commandes qu'en prose, de sorte qu'un exécuteur ne peut rien en extraire. Ni l'une ni l'autre n'est visible à la relecture, car les deux documents se lisent bien.

### 7.5.4 Le dossier de validation

Chaque procédure porte un état de validation, et cet état fait partie de sa configuration (§7.6). Un dossier minimal comprend :

- la révision validée ;
- la méthode (relecture, simulateur, SVT, répétition) et la date ;
- la configuration du simulateur ou du satellite sur laquelle elle a été validée (version du logiciel, version de la base de données) ;
- les scénarios exécutés, nominaux et avec pannes ;
- les constats ouverts et la suite qui leur est donnée ;
- le nom de la personne qui l'a approuvée.

La validation est liée à la configuration sur laquelle elle a été menée. Quand le logiciel de vol ou la base de données change, chaque procédure qui utilise l'élément modifié perd son état validé jusqu'à ce qu'elle soit exécutée de nouveau. Une base de procédures capable de répondre à la question « quelles procédures touchent ce paramètre ? » rend cette revalidation possible.

---

## 7.6 Gestion de configuration et révision

Le jeu de procédures est un article de configuration maîtrisé, comme le logiciel de vol. Sa maîtrise permet à un contrôleur d'être sûr que la fiche posée sur la console est bien celle qui a été validée.

### 7.6.1 Identité et révision

Chaque procédure a un identifiant permanent et une révision. L'identifiant ne change jamais et n'est jamais réutilisé : quand la procédure de reprise par le chargeur d'amorçage d'EOSAT-1 a été remplacée par une meilleure, l'ancien identifiant CTG-018 a été conservé, marqué comme retiré et réduit à un renvoi vers son successeur, CTG-021. Toutes les références dans les autres fiches, les diapositives et les vidéos restent valables, et personne ne peut confondre les deux.

La révision change à chaque modification approuvée. Les fiches d'EOSAT-1 affichent le numéro et la date de révision dans le bandeau d'en-tête ; la fiche d'absence de télémesure en début de passage (CTG-019), par exemple, est à la révision 1.1, datée du 7 novembre 2026, avec une note d'une ligne sur ce qui a changé.

### 7.6.2 Le processus de modification

<!-- FIG: Procedure lifecycle as a loop: need identified (design, anomaly, lesson learned, software change) → draft → desk check → database check → simulator validation → approval board → release to the operational set (revision n+1) → flown → findings feed back to need. Side branch for an urgent in-flight change: draft → simulator check → Flight Director and spacecraft engineer approval → flown once → formal review afterwards. Data source: generic, from ECSS-E-ST-70C §5.4.2 and §5.8.2.3(j); house style. -->

![Figure 7.2](figures/out/fig_b2_07_2_procedure_lifecycle.png)

**Figure 7.2** — Le cycle de vie d'une procédure. Le besoin d'une procédure nouvelle ou modifiée passe par la rédaction, la vérification, la validation et l'approbation avant la mise en service ; l'exécution en vol produit des constats qui relancent la boucle. Une modification urgente en vol suit un chemin raccourci, mais elle est tout de même validée et approuvée avant exécution, puis revue formellement après coup.

Une modification de procédure suit la boucle de la figure 7.2. Les étapes qui comptent le plus sont aussi les plus faciles à sauter :

1. **Une demande de modification motivée.** Le motif est souvent une fiche d'anomalie ou un retour d'expérience (chapitre 11), et le lien entre les deux est conservé.
2. **Une analyse d'impact.** Quelles autres procédures appellent celle-ci, utilisent les mêmes paramètres ou supposent son état final ? L'état final d'une fiche est la condition préalable de la suivante ; une modification d'un état final peut donc invalider une fiche à laquelle on n'a pas touché.
3. **Une revalidation au bon niveau.** Une limite modifiée peut ne nécessiter qu'une relecture ; une séquence modifiée exige une exécution sur simulateur.
4. **Une approbation par l'autorité compétente.** Le directeur des opérations de vol ou la commission des procédures pour les modifications courantes ; l'accord de l'ingénieur satellite pour tout ce qui change ce qu'on demande au satellite de faire.
5. **La diffusion et le retrait.** La nouvelle révision entre dans le jeu opérationnel et l'ancienne en sort, de chaque console, de chaque classeur imprimé et de chaque exemplaire de formation.

### 7.6.3 Les modifications manuscrites

Une modification manuscrite (*redline*) est une modification faite à la main sur une procédure pendant son exécution : une valeur barrée, une étape ajoutée, une étape sautée. Chaque organisation d'exploitation a une règle à leur sujet, et cette règle comporte toujours les mêmes parties : une modification manuscrite est approuvée en temps réel par le directeur de vol et consignée sur la fiche ou dans le journal de l'exécuteur ; elle ne s'applique qu'à cette exécution ; et elle est ensuite réinjectée dans le processus de modification, soit pour être intégrée à la révision suivante, soit pour être rejetée. Une modification manuscrite qui n'est pas réinjectée devient du folklore : le quart de nuit « sait » que l'étape 4 est fausse, et le quart de jour ne le sait pas.

### 7.6.4 Modifications urgentes

Pendant une contingence, l'équipe peut avoir besoin d'une procédure qui n'existe pas. ECSS-E-ST-70C exige toujours qu'elle soit produite, validée et approuvée avant d'être exécutée. En pratique, le chemin est court : rédigée par l'ingénieur responsable, exécutée une fois sur le simulateur si le temps le permet, revue par un second ingénieur, approuvée par le directeur de vol, exécutée avec l'exécuteur dans son mode le plus supervisé, et revue formellement après coup. La pression pour sauter la validation est la plus forte précisément au moment où la validation compte le plus, car une procédure non testée écrite sous stress est de toutes la plus susceptible de contenir une erreur.

### 7.6.5 Deux cas tirés de rapports publics

**SOHO, 1998.** Les 24 et 25 juin 1998, l'ESA et la NASA ont perdu le contact avec l'observatoire solaire et héliosphérique SOHO pendant un étalonnage de routine des gyroscopes et une opération de gestion du moment cinétique. La commission d'enquête conjointe n'a trouvé aucune panne du satellite : la perte résultait directement d'erreurs d'exploitation. Parmi ses conclusions figuraient des modifications de séquences de commandes prédéfinies qui n'avaient été vérifiées que sur un simulateur non à jour par rapport au logiciel de bord, sans revue indépendante. Les modifications n'avaient pas été correctement maîtrisées par la commission de configuration ni approuvées par les agences, et le relecteur avait vérifié les noms des procédures plutôt que les commandes qu'elles produisaient. Une des séquences modifiées omettait la commande qui réactivait une fonction automatique des gyroscopes sur laquelle reposait le mode survie. La commission a également relevé un calendrier comprimé et trop ambitieux, ainsi qu'une décision d'éteindre un gyroscope sans télémesure de corroboration. SOHO a été récupéré des mois plus tard ; le rapport est une lecture obligatoire pour quiconque tient à jour un jeu de procédures.

*[Source : SOHO Mission Interruption Joint NASA/ESA Investigation Board, Final Report, 31 août 1998]*
*[URL : https://soho.nascom.nasa.gov/operations/Recovery/docs/SOHO_final_report.html]*

**Mars Global Surveyor, 2006.** L'examen par la NASA de la perte de Mars Global Surveyor, dont le dernier contact remonte au 2 novembre 2006, l'a attribuée à une erreur dans une mise à jour de la mémoire de bord effectuée environ cinq mois plus tôt. Une commande de routine des générateurs solaires, des mois plus tard, a déclenché une séquence au cours de laquelle une batterie a été exposée au Soleil, a surchauffé, et les deux batteries ont fini par s'épuiser. La commission a constaté que l'équipe avait suivi ses procédures, mais que celles-ci ne suffisaient pas à intercepter l'erreur, et elle a recommandé un examen plus approfondi de toute modification non courante des données stockées avant leur envoi à bord.

*[Source : NASA, « Report Reveals Likely Causes of Mars Spacecraft Loss » (communiqué de presse), 13 avril 2007]*
*[URL : https://nssdc.gsfc.nasa.gov/planetary/text/mgs_pr_20070413.txt]*

Les deux cas montrent, par des chemins différents, que la gestion de configuration s'applique à tout ce que le sol envoie, y compris les séquences de commandes et les chargements mémoire, et qu'un contrôle qui lit des noms au lieu du contenu laisse passer les erreurs qu'il est censé trouver.

### 7.6.6 Langues et versions

Les procédures d'EOSAT-1 existent en anglais et en français. Les deux versions forment un seul article de configuration : une modification de l'une est une modification de l'autre, faite dans la même révision. L'outillage du projet impose une règle de sécurité précise. La prose française ne peut pas demander à l'opérateur de sauter à une autre étape si la fiche anglaise ne déclare pas le même branchement, afin que les deux versions ne puissent pas envoyer les opérateurs sur des chemins différents. Pour une équipe d'exploitation bilingue, maintenir les deux langues en phase fait partie de la gestion de configuration.

---

## 7.7 La fiche de référence d'exploitation

Ce livre imprime chaque procédure d'EOSAT-1 sous forme de fiche de référence d'exploitation. Le format suit la structure du §7.2 et les principes du §7.4, et il est conçu pour être lu sous pression, à la fin d'un quart de nuit, et en photocopie noir et blanc. La clé de lecture des fiches, dans les pages liminaires, montre une fiche complète dont chaque bloc est légendé. Cette section explique pourquoi chaque bloc est à sa place.

### 7.7.1 Trois formats

**Tableau 7.7** — Les trois formats de fiche.

| Format | Utilisé pour | Mise en page |
|---|---|---|
| Double page (par défaut) | Toute fiche dotée d'un tableau d'étapes complet : la plupart des fiches LEOP et de mise en service et les principales fiches nominales, de contingence et d'urgence | Deux pages en regard qui s'ouvrent à plat. Page de gauche, le **résumé** : en-tête, objectif, déclencheur, préconditions GO, télémesure requise, contexte, encadré d'abandon et d'attente, notes de console. Page de droite, le côté **action** : tableau des étapes, état final et fiche suivante, signature |
| Une page | Fiches courtes (jusqu'à cinq étapes environ, peu de lignes de télémesure, pas de contexte) | Résumé et action sur une seule page |
| Fiche rapide | Réponses abrégées de contingence et d'urgence, passation de consignes et contrôles simples | Une demi-page : déclencheur, mise en sécurité, diagnostic (ou passation), reprise, état final, signature |

Une fiche n'est jamais coupée entre deux pages, sauf en double page. Un opérateur qui doit tourner une page au milieu d'un tableau d'étapes perdra le fil au pire moment.

### 7.7.2 L'ordre de lecture est l'ordre d'utilisation

La fiche est mise en page dans l'ordre où l'équipe l'utilise.

- **Le résumé d'abord.** Avant le passage, le responsable lit à quoi sert la fiche, quand elle s'applique, qui est concerné, ce qui doit être vrai, quelles valeurs surveiller et quand s'arrêter. Tout cela figure sur la page de gauche.
- **L'action ensuite.** Pendant le passage, la page de droite porte les étapes, une ligne par étape : qui agit, l'action ou la télécommande, la vérification attendue avec sa réponse SI NON, et une case à cocher.
- **La clôture en dernier.** L'état final, la fiche suivante et la signature. Une fiche de contingence qui a remis le satellite dans l'état où il était avant le problème ne désigne pas de successeur fixe : sa fiche suivante indique RETOUR → fiche interrompue, et l'équipe reprend la fiche qu'elle a quittée, à l'étape qu'elle a notée en entrant dans la contingence (la continuation « reprendre » du tableau 7.3).

### 7.7.3 Les blocs et leurs équivalents ECSS

**Tableau 7.8** — Blocs de la fiche rapportés à la structure de procédure d'ECSS-E-ST-70-32C et au fichier de procédure source.

| Bloc de la fiche | Partie ECSS-E-ST-70-32C | Source dans le fichier de procédure d'EOSAT-1 |
|---|---|---|
| Bandeau d'en-tête (identifiant, famille, révision, titre, responsable, appui, autorité de GO, phase, durée) | Identification de la procédure (hors des quatre corps) | Champs d'en-tête et index des procédures |
| Objectif | Énoncé du but testé par la confirmation | Objectif ou objet |
| Déclencheur (contingence et urgence uniquement) | L'événement qui appelle la procédure | Conditions de déclenchement dans l'objectif |
| Préconditions GO | Corps des conditions préalables | Liste de vérification des prérequis |
| Télémesure requise (nom, limite GO, ligne rouge) | Valeurs lues par les conditions préalables, les étapes et la surveillance | Tableau de télémesure requise (noms uniquement) |
| Encadré d'abandon et d'attente | Corps de surveillance | Conduite hors nominal et critères d'abandon |
| Tableau des étapes | Corps principal : étapes, chacune de type lancer et confirmer | Étapes de la procédure (télécommande, vérification, GO/NO-GO) |
| Ligne SI NON | Règle de continuation pour « non confirmée » | Texte hors nominal de l'étape |
| Ligne ATTENTE | Continuation « demander à l'utilisateur » ; un tour de table GO/NO-GO | Lignes GO/NO-GO |
| Ligne de branchement | Une étape dont le résultat choisit l'étape suivante | Lignes de branchement |
| État final et fiche suivante | Corps de confirmation ; la continuation de l'appelant | Postconditions et procédure suivante |
| Signature | Trace pour le journal | (ajoutée sur la fiche) |

### 7.7.4 Conventions communes à toutes les fiches

- **Une étape, une vérification.** Chaque ligne qui envoie une télécommande a une vérification visible dans la télémesure, avec un délai, et une réponse SI NON.
- **Des noms, jamais des codes.** La télémesure est désignée par le nom de paramètre d'EOSAT-1 et les télécommandes par leur service et sous-type PUS, TC[s,st], suivis de la fonction en clair ; le mnémonique de commande d'EOSAT-1 peut suivre en tant qu'identifiant. Les identifiants hexadécimaux de paramètres et de fonctions n'apparaissent nulle part dans le livre.
- **L'état final d'une fiche est la condition préalable de la suivante.** L'encadré « fiche suivante » est obligatoire. Une fiche de contingence désigne sa fiche de reprise.
- **La couleur n'est jamais le seul indice.** Chaque famille a une étiquette textuelle, une forme et un style de bandeau qui résistent à l'impression en niveaux de gris. Les fiches de contingence et d'urgence énoncent leur gravité en toutes lettres.
- **L'abandon s'applique à chaque étape.** L'encadré d'abandon est lu dans le résumé et reste valable sur tout le côté action.

### 7.7.5 Deux exemples

La fiche de transmission des données, NOM-003, illustre le schéma nominal : des conditions préalables qui incluent le résultat de la fiche précédente (ouverture de passage terminée avec un GO général) ; une attente après le passage de la liaison au palier de haut débit et avant l'ouverture du transfert ; un branchement sur la marge de liaison pendant le transfert ; une confirmation qui compare la somme de contrôle du produit reçu à la valeur signalée par le satellite ; et un état final où la liaison est revenue au palier courant, parce que c'est là que se déroule l'exploitation courante. Le chapitre 16 l'imprime en entier.

La fiche d'absence de télémesure en début de passage, CTG-019, illustre le schéma de contingence : un déclencheur (pas de verrouillage à l'heure d'acquisition prévue), une première étape qui vérifie la station sol avant que quoi que ce soit soit envoyé au satellite, et une séquence qui parcourt la chaîne radio du sol vers le satellite. Le chapitre 10 en expose le raisonnement et le chapitre 18 imprime la fiche.

Les deux fiches montrent aussi les limites du format. Le raisonnement qui sous-tend chaque procédure est laissé aux chapitres, et la fiche ne porte que ce dont la console a besoin.

---

## Résumé

| Thème | À retenir |
|---|---|
| Objet | Les procédures sortent la réflexion du passage, permettent de la vérifier et rendent les opérations reproductibles ; elles s'arrêtent à la limite de ce que leurs auteurs ont prévu |
| Structure | ECSS-E-ST-70-32C : conditions préalables, corps principal, surveillance, confirmation ; les étapes sont de type lancer et confirmer, et chaque résultat a une règle de continuation |
| Automatisation | Cinq niveaux, du papier au bord ; automatiser ce qui est fréquent, décidable par la télémesure et peu coûteux en cas d'erreur ; quatre des 73 procédures d'EOSAT-1 sont liées à la machine |
| Formes de bord | Les télécommandes datées et les OBCP d'EOSAT-1 ne peuvent pas contrôler la télémesure ; la temporisation doit prendre la forme d'attentes explicites |
| Exécuteur | Contrôles au chargement, étape, vérification (rapports de vérification *et* télémesure de servitude), branchement, attente, suspension, confirmation ; chaque attente a un délai ; chaque événement est consigné |
| Validation | ECSS-E-ST-70C exige une validation sur des modèles représentatifs et sur le satellite de vol (SVT) ; échelle allant de la relecture à la répétition ; état lié à la configuration |
| Gestion de configuration | Identifiants permanents, révisions, demandes de modification avec analyse d'impact, modifications manuscrites réinjectées, modifications urgentes tout de même validées ; SOHO et MGS montrent le coût d'une maîtrise insuffisante |
| Fiches | Double page, une page ou fiche rapide ; le résumé avant l'action, l'action avant la clôture ; une étape, une vérification ; des noms plutôt que des codes ; fiche suivante obligatoire |

---

## Exercices

1. **Les quatre corps.** Prenez la fiche de gestion du moment cinétique d'EOSAT-1 (NOM-007) telle qu'elle est décrite au chapitre 16, ou toute procédure de votre choix. Écrivez ses conditions préalables, son corps principal (sous forme de liste de noms d'étapes), ses conditions de surveillance et son test de confirmation sous forme de quatre listes distinctes. Identifiez une condition de surveillance qui n'est rattachée à aucune étape particulière et expliquez pourquoi elle ne peut pas s'écrire comme une ligne SI NON.

2. **Règles de continuation.** Une étape envoie une commande de mise sous tension de la charge utile. Écrivez la règle de continuation pour chacun des trois résultats (confirmée, non confirmée, abandonnée) à l'aide des actions du tableau 7.3. Indiquez la limite de tentatives que vous fixeriez et justifiez-la par le coût d'une nouvelle tentative ratée.

3. **Niveau d'automatisation.** Placez chacun des éléments suivants sur l'échelle du tableau 7.4 et justifiez votre choix à l'aide des trois questions du §7.3.2 : a) collecte de servitude de routine ; b) délestage sur sous-tension (CTG-001) ; c) envoi d'un correctif du logiciel de vol (NOM-006) ; d) passivation de fin de vie (EOL-001) ; e) synchronisation de l'horloge (NOM-008).

4. **Danger de l'envoi à bord.** Une liste d'étapes sol pour une séance de prise de vue comporte : régler le mode d'attitude ; attendre que le mode d'attitude indique le pointage fin (délai 180 s) ; régler le mode de la charge utile ; prise de vue. Elle est convertie en télécommandes datées. Écrivez ce que le satellite exécute réellement et à quel moment, et réécrivez la liste d'étapes pour que la version envoyée à bord conserve sa temporisation. Quelle vérification est désormais perdue, et comment l'équipe la retrouvera-t-elle au passage suivant ?

5. **Dimensionner un délai.** Une vérification contrôle un paramètre porté par un rapport de servitude produit toutes les 30 s ; la réponse physique prend jusqu'à 20 s. Proposez un délai et justifiez-le. Expliquez ensuite ce qui se passe si la période du rapport passe plus tard à 60 s par la fiche de configuration de la servitude (NOM-005) sans que la procédure soit révisée.

6. **Plan de validation.** Le logiciel de vol d'EOSAT-1 est mis à jour pour faire passer l'unité d'un paramètre SCAO des degrés aux radians. Rédigez le plan de validation du jeu de procédures : comment trouver les procédures concernées, quel niveau de validation exige chacune (tableau 7.6) et ce que doit contenir le dossier de validation.

7. **Modification manuscrite.** Pendant un passage de transmission, l'opérateur charge utile découvre que l'étape 4 d'une fiche demande un rapport d'état dont la réponse arrive désormais dans un autre rapport. Le directeur de vol approuve une modification manuscrite. Rédigez la modification telle qu'elle doit apparaître dans le journal, et listez les trois choses qui doivent se produire après le passage.

8. **Lecture du rapport SOHO.** Lisez le rapport final de la commission d'enquête sur SOHO (référence 7). Listez trois conclusions qui concernent les procédures ou leur gestion de configuration et, pour chacune, indiquez quelle pratique du §7.5 ou du §7.6 l'aurait interceptée.

9. **Conception d'une fiche.** Convertissez le texte suivant en lignes d'étapes d'une fiche de référence d'exploitation (qui, action/télécommande, vérification attendue avec SI NON) : « Mettre en marche le transpondeur redondant, vérifier que la porteuse se verrouille en moins de 30 s et, sinon, revenir sur le transpondeur principal et appeler le directeur de vol. » Identifiez le point d'attente, s'il y en a un.

---

## Références

1. ECSS, *Space engineering — Test and operations procedure language* (ECSS-E-ST-70-32C), ECSS Secretariat, ESA-ESTEC, 31 juillet 2008. [https://ecss.nl/standard/ecss-e-st-70-32c-test-and-operations-procedure-language/](https://ecss.nl/standard/ecss-e-st-70-32c-test-and-operations-procedure-language/)
2. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 31 juillet 2008, clauses 5.3.2, 5.4.2, 5.6.2 et 5.8.2. [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
3. ECSS, *Space engineering — Spacecraft on-board control procedures* (ECSS-E-ST-70-01C), ECSS Secretariat, ESA-ESTEC, 2010. [https://ecss.nl/standard/ecss-e-st-70-01c-on-board-control-procedures/](https://ecss.nl/standard/ecss-e-st-70-01c-on-board-control-procedures/)
4. ECSS, *Space engineering — Telemetry and telecommand packet utilization* (ECSS-E-ST-70-41C), ECSS Secretariat, ESA-ESTEC, 15 avril 2016. [https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/](https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/)
5. Yamcs, *Yamcs Server Manual*, « Activities », Space Applications Services (documentation web, consultée en novembre 2026). [https://docs.yamcs.org/yamcs-server-manual/activities/](https://docs.yamcs.org/yamcs-server-manual/activities/)
6. Federal Aviation Administration, *Standard Operating Procedures and Pilot Monitoring Duties for Flight Deck Crewmembers* (Advisory Circular AC 120-71B), US Department of Transportation, 10 janvier 2017. Lecture complémentaire sur la conception des procédures et les tâches de surveillance. [https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_120-71B.pdf](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_120-71B.pdf)
7. SOHO Mission Interruption Joint NASA/ESA Investigation Board, *Final Report*, 31 août 1998. [https://soho.nascom.nasa.gov/operations/Recovery/docs/SOHO_final_report.html](https://soho.nascom.nasa.gov/operations/Recovery/docs/SOHO_final_report.html)
8. NASA, « Report Reveals Likely Causes of Mars Spacecraft Loss » (communiqué de presse sur l'examen de Mars Global Surveyor), 13 avril 2007, archivé par le NASA Space Science Data Coordinated Archive. [https://nssdc.gsfc.nasa.gov/planetary/text/mgs_pr_20070413.txt](https://nssdc.gsfc.nasa.gov/planetary/text/mgs_pr_20070413.txt)
9. Newland, F., *Concurrent Spacecraft Design*, open textbook (CC BY 4.0), 2027, chapitres 15 et 18.
