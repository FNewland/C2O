# Chapitre 1 — De la conception à l'exploitation

> **Lectures préalables conseillées.** ECSS-E-ST-70C (*Ground systems and operations*), articles 4 et 5 ; ECSS-E-ST-70-11C Rev.1 (*Space segment operability*), articles 4 et 5.7 et annexe A ; NASA *Systems Engineering Handbook*, §3.8–§3.9 (phases E et F). Ce chapitre suppose que le lecteur a mené à terme la conception d'un engin spatial, idéalement selon la méthode de conception concourante de *Conception concourante d'engins spatiaux*, dont il prolonge les chapitres consacrés aux opérations (segment sol, opérations et FDIR, parcours opérationnel de la conception). Il présente le cycle de vie de l'exploitation, les activités de l'équipe des opérations, ce que l'exploitation attend de la conception, la façon dont l'engin spatial passe des personnes qui l'ont construit à celles qui le pilotent, et la raison pour laquelle ce livre fait voler un autre engin spatial que celui conçu dans *Conception concourante d'engins spatiaux*.

La conception d'un engin spatial est terminée lorsqu'elle a passé ses revues. Son exploitation se poursuit jusqu'à ce que la dernière commande éteigne l'émetteur. Entre les deux, le travail, les personnes et les risques changent. L'équipe de conception travaillait sur papier et sur des modèles, vérifiait ses réponses par rapport aux exigences et pouvait prendre une semaine pour réfléchir. L'équipe des opérations travaille par passages de quelques minutes, avec un véhicule qu'on ne peut pas toucher, et doit décider avec l'information dont elle dispose. Ce chapitre accompagne l'engin spatial à travers cette frontière. Il décrit les phases d'exploitation et les activités que l'équipe des opérations mène dans chacune, explique ce que signifie « opérable » en tant que propriété de la conception, énumère ce que l'équipe de conception doit transmettre et à quel moment, et présente les deux engins spatiaux de cette collection : EOSat-3U, l'exemple de conception 3U de *Conception concourante d'engins spatiaux*, et EOSAT-1, le CubeSat 6U d'observation de la Terre que ce livre fait voler.

## Objectifs d'apprentissage

À la fin de ce chapitre, vous serez capable de :

1. Décrire les phases de l'exploitation d'un engin spatial, de la préparation avant le lancement jusqu'au retrait de service, avec l'objet, la durée typique et les effectifs de chacune
2. Énumérer les activités d'ingénierie des opérations définies par l'ECSS-E-ST-70C et identifier le produit livré par chacune
3. Expliquer l'opérabilité en tant que propriété de la conception et évaluer une conception par rapport aux exigences générales d'opérabilité de l'ECSS-E-ST-70-11C
4. Dresser la liste de transfert des documents, données, modèles et personnes que l'équipe de conception doit remettre à l'équipe des opérations, et indiquer à quel moment chaque élément est nécessaire
5. Comparer EOSat-3U et EOSAT-1 et expliquer ce qui se transpose d'un parcours opérationnel de la conception à l'exploitation d'un autre engin spatial

---

## 1.1 Deux natures de travail

Les ingénieurs qui spécifient un engin spatial et ceux qui le pilotent sont souvent les mêmes personnes, surtout sur une petite mission, mais le travail est de nature différente.

Le travail de conception est analytique et réversible : un bilan qui ne boucle pas est recalculé, une exigence est renégociée, un défaut trouvé en revue coûte un mois, et chaque décision peut être vérifiée avant de coûter quoi que ce soit. Le travail d'exploitation se fait en temps réel et il est en grande partie irréversible : une télécommande acceptée est exécutée, une poussée modifie l'orbite, une batterie descendue sous sa limite est endommagée, que quelqu'un l'ait voulu ou non. Les décisions se prennent avant la fin du passage, par une équipe qui ne voit l'engin spatial qu'à travers la télémesure qu'il envoie.

Il en découle trois conséquences, qui traversent tout le livre.

- **L'exploitation est l'affaire d'équipes.** Personne ne peut surveiller chaque sous-système tout en décidant et en commandant ; le travail est donc réparti entre des postes de console à l'autorité définie (chapitre 4), coordonnés à la voix (chapitre 5).
- **L'exploitation repose sur des procédures écrites.** La réflexion est sortie du passage et placée dans des procédures écrites et validées à l'avance (chapitre 7) ; à la console, l'équipe exécute et vérifie.
- **L'exploitation dépend de ce que la conception a rendu possible.** L'équipe ne peut voir que ce que l'engin spatial transmet en télémesure et ne peut faire que ce qu'il accepte comme commande (§1.4).

---

## 1.2 Le cycle de vie de l'exploitation

Le cycle de vie d'un projet spatial est découpé en phases, chacune close par une revue. Dans le modèle ECSS, les phases 0 à D conduisent le projet de l'analyse de mission jusqu'à un engin spatial prêt à voler, la phase E est l'utilisation (l'exploitation) et la phase F le retrait de service ; le cycle de vie de la NASA emploie les mêmes lettres pour ses deux dernières phases. *Conception concourante d'engins spatiaux* a suivi le projet pendant les premières phases. Ce livre se situe dans les phases E et F, à une exception importante près : la préparation des opérations commence bien avant le lancement.

*[Source : ECSS-M-ST-10C Rev.1, §4.4 (phases et revues du projet) ; NASA SEH Rev 2, §3.8–§3.9 ; ECSS-E-ST-70C, article 7 (cycle de vie du segment sol et des opérations)]*

### 1.2.1 Les phases

Le tableau 1.1 énumère les phases d'exploitation telles que ce livre les emploie. Elles suivent le modèle des agences, ramené à l'échelle d'un petit engin spatial. Chaque phase a ses propres objectifs, son propre rythme et sa propre famille de procédures ; la dernière colonne indique les familles de fiches d'EOSAT-1 qui la mettent en œuvre (les familles de fiches sont présentées au chapitre 7).

**Tableau 1.1** — Les phases de l'exploitation d'un engin spatial telles que ce livre les emploie, avec les familles de fiches d'EOSAT-1 qui mettent en œuvre chacune d'elles.

| Phase | Objet | Durée typique (petit engin spatial en LEO) | Effectifs | Familles de fiches d'EOSAT-1 | Chapitre |
|---|---|---|---|---|---|
| **Préparation avant le lancement** | Produire et valider les produits d'exploitation ; constituer et former l'équipe ; valider le segment sol | 6–18 mois avant le lancement | Équipe de base, à temps partiel puis à plein temps | Toutes (validation) | 12, 13 |
| **Phase de lancement et de début d'orbite (LEOP)** | Premier contact ; confirmer la survie ; démarrer le logiciel de vol ; stabiliser l'attitude ; atteindre un état pointé vers le Soleil à bilan de puissance positif ; déterminer l'orbite | De quelques heures à quelques jours | jour et nuit | LEOP | 14 |
| **Mise en service** | Vérifier chaque équipement ; étalonner les capteurs ; configurer la protection contre les pannes ; amener la charge utile à sa première lumière ; déclarer l'engin spatial opérationnel | D'une à plusieurs semaines | Quarts prolongés | COM | 15 |
| **Exploitation courante** | Livrer les données de la mission au rythme et au coût prévus, avec un engin spatial en bonne santé | Durée de vie de la mission | Un quart ou des passages automatisés | NOM | 16 |
| **Opérations de contingence et d'urgence** | Garder l'engin spatial en sécurité, diagnostiquer et rétablir | De quelques minutes à quelques semaines, dans n'importe quelle phase | D'astreinte, renforcés selon la gravité | CTG, EMG | 17–19 |
| **Fin de vie et retrait de service** | Retirer l'engin spatial de l'orbite ou le laisser décroître ; le passiver ; mettre fin aux émissions | Des semaines de poussées ou de vérifications, puis décroissance naturelle | Réduits | NOM (fiche de retrait de service), EOL | 19 |

Les opérations de contingence n'occupent pas de place propre dans le calendrier. Elles se superposent à toutes les autres phases : une sous-tension pendant la LEOP et la même sous-tension au cours de la deuxième année d'exploitation courante se traitent avec la même fiche, par une équipe qui sait des choses très différentes sur ce qu'est la normale.

Les durées du tableau 1.1 valent pour un petit engin spatial en orbite basse (LEO). Une mission d'agence dure plus longtemps et mobilise davantage de personnel : l'Agence spatiale européenne (ESA) indique que la LEOP dans son centre d'opérations dure typiquement de trois à quatorze jours, avec une salle de contrôle occupée jour et nuit, suivie d'une mise en service en vol de plusieurs semaines à plusieurs mois avant le début de l'exploitation courante. Un CubeSat raccourcit ces étapes parce qu'il a moins d'équipements à vérifier, mais il n'en saute aucune.

*[Source : ESA, « Liftoff! » (durée et effectifs de la LEOP à l'ESOC ; mise en service et phase d'exploitation courante)]*

<!-- FIG: Horizontal timeline (not to scale) of the operations lifecycle: pre-launch preparation (operations products, validation, training, ORR) -> launch -> LEOP -> commissioning (ending in the declaration of routine operations) -> routine operations (years) -> end of life and disposal. A hatched band labelled "contingency and emergency operations" runs beneath the whole timeline from launch to disposal. Above the timeline, the ECSS project phases D, E, F are marked; below it, the EOSAT-1 card families (LEOP, COM, NOM, CTG/EMG, disposal). Review milestones as diamonds: ORR, FRR, LRR, end of LEOP review, commissioning review, end-of-life review. House style. -->

![Figure 1.1](figures/out/fig_b2_01_1_ops_lifecycle.png)

**Figure 1.1** — Le cycle de vie de l'exploitation. La préparation commence en phase D, bien avant le lancement ; la LEOP et la mise en service sont courtes et intenses ; l'exploitation courante dure toute la vie de la mission ; les opérations de contingence peuvent commencer à tout moment ; le retrait de service clôt la phase F. Chaque frontière est une revue.

### 1.2.2 Chaque frontière est une décision

La frontière entre deux phases est une décision, prise sur preuves, que l'engin spatial et l'équipe sont prêts pour la suite : procédures validées et équipe formée avant le lancement ; engin spatial stable, à bilan de puissance positif et en contact à son débit opérationnel à la fin de la LEOP ; chaque équipement en fonctionnement et charge utile conforme à ses exigences à la fin de la mise en service. Le chapitre 12 présente les critères sous forme de tableau.

EOSAT-1 rend cette décision visible. Son compteur de phase de mission avance de lui-même jusqu'à la LEOP, jamais au-delà ; la mise en service et l'exploitation courante sont déclarées par le sol au moyen de la commande de phase de mission, l'une des cinq seules télécommandes de la base de données classées critiques. La phase conditionne le comportement de bord : la propulsion ne peut pas être armée, et les règles de propagation des pannes au niveau système restent désarmées, tant que la phase d'exploitation courante n'a pas été déclarée (chapitre 2).

*[Source : sim/configs/eosat1/manual/00_mission_overview.md §6.0 ; subsystems/prop.yaml, verrouillages (min_phase) ; commands/tc_catalog.yaml (criticité)]*

### 1.2.3 Pourquoi chaque phase est différente

Les phases diffèrent par ce que l'équipe sait et par ce qu'elle peut se permettre. La LEOP se joue une seule fois, sous la pression du temps, par une équipe qui n'a jamais vu le véritable engin spatial et qui suit une courte séquence de fiches séparées par des décisions GO/NO-GO. La mise en service est méthodique : chaque équipement est mis sous tension, comparé à ses résultats d'essais au sol et étalonné, et l'équipe apprend à quoi ressemble la normale, qui devient la référence pour juger toutes les anomalies ultérieures. L'exploitation courante est répétitive et doit devenir peu coûteuse ; le travail passe de l'exécution à la planification, à l'automatisation et au suivi des tendances (chapitres 8 et 11). Les contingences arrivent sans prévenir, et la première tâche est de mettre l'engin spatial en sécurité (chapitre 17). La fin de vie est la dernière occasion de laisser l'orbite propre (chapitre 19).

---

## 1.3 Ce que fait l'équipe des opérations

L'ECSS-E-ST-70C divise le domaine du segment sol et des opérations en deux disciplines d'ingénierie. L'ingénierie du segment sol définit, construit, vérifie et maintient les systèmes sol : stations, système de contrôle de mission, dynamique du vol, planification, archivage et réseaux qui les relient. L'ingénierie des opérations prépare et exécute les opérations elles-mêmes. Ce sont deux chaînes de processus distinctes, avec de nombreux liens entre elles, et toutes deux contribuent aux exigences portant sur l'engin spatial et à la revue de sa conception.

*[Source : ECSS-E-ST-70C, articles 4.1–4.4]*

### 1.3.1 Huit activités d'exploitation

La norme décompose l'ingénierie des opérations en huit processus. Le tableau 1.2 les reformule avec les mots de ce livre, avec le principal produit de chacun et le chapitre où le livre le traite.

**Tableau 1.2** — Les processus d'ingénierie des opérations de l'ECSS-E-ST-70C, décrits avec les mots de ce livre.

| Processus | Ce qu'il fait | Principaux produits | Chapitre |
|---|---|---|---|
| **Analyse des exigences et élaboration du concept** | Analyse la mission (lancement, orbites, stations, contraintes), rédige le concept d'opérations, identifie les exigences d'opérabilité portant sur l'engin spatial et les services de bord qu'il doit fournir, et définit les interfaces opérationnelles avec les parties extérieures | Rapport d'analyse de mission ; concept d'opérations de la mission ; exigences d'opérabilité ; définition des services de bord ; accords d'interface opérationnelle | 1, 3 |
| **Production des données d'exploitation de la mission** | Transforme le manuel utilisateur de l'engin spatial et les données de conception en matériel avec lequel l'équipe pilote : le plan d'exploitation de la mission, les procédures et la base de données de surveillance et de commande | Plan d'exploitation de la mission ; procédures de vol ; bases de données renseignées (télémesure, télécommandes, synoptiques, procédures de bord, plans) | 6, 7 |
| **Validation des données d'exploitation de la mission** | Vérifie les procédures et les bases de données sur un modèle représentatif de l'engin spatial et, si possible, sur l'engin spatial lui-même | Procédures et bases de données validées | 7 |
| **Constitution et formation de l'équipe des opérations** | Recrute, forme et certifie les personnes | Équipe formée et certifiée | 13 |
| **Validation opérationnelle** | Démontre dans des scénarios réalistes que le segment sol, les données et l'équipe fonctionnent ensemble : simulations et répétitions, essais d'aptitude des stations, essais de flux de données | Rapports de validation ; aptitude pour la revue d'aptitude opérationnelle | 12, 13 |
| **Gestion de configuration opérationnelle** | Maintient les produits opérationnels (procédures, bases de données, images du logiciel de bord, plans) sous contrôle des modifications pendant toute la vie de la mission | Référentiels maîtrisés ; enregistrements des modifications | 7, 11 |
| **Exécution des opérations** | Pilote la mission : LEOP, mise en service et exploitation courante, avec planification, surveillance, archivage, rapports et traitement des anomalies | Plans exécutés ; archive de télémesure ; rapports ; fiches d'anomalie | 8–11, 14–18 |
| **Opérations de retrait de service du segment spatial** | Retire l'engin spatial du service et le met en sécurité | Rapport de retrait de service | 19 |

Six des huit processus commencent, et se déroulent en grande partie, avant le lancement : l'essentiel de l'effort d'une équipe des opérations, et la plupart des décisions qui font que l'exploitation se passe bien, interviennent tôt. La validation opérationnelle exige aussi un simulateur opérationnel, c'est-à-dire quelque chose qui se comporte comme l'engin spatial ; pour les lecteurs de ce livre, c'est le simulateur ouvert d'EOSAT-1 (annexe C).

*[Source : ECSS-E-ST-70C, article 5.1 et articles 5.2–5.9 (descriptions, entrées et sorties des processus)]*

### 1.3.2 Qui le fait

La même norme énumère les personnes qui composent habituellement les équipes des opérations : responsables des opérations ; opérateurs de l'engin spatial (ingénieurs d'exploitation, analystes de l'engin spatial, contrôleurs satellite) ; opérateurs de la charge utile ; planificateurs de mission ; ingénieurs de dynamique du vol ; opérateurs des systèmes sol ; personnel d'exploitation de la mission, qui transforme les données en produits pour les utilisateurs ; et ingénieurs de maintenance des systèmes sol. Une mission universitaire a les mêmes fonctions avec beaucoup moins de personnes, et la plupart d'entre elles tiennent plusieurs rôles. Le chapitre 4 fait correspondre ces rôles aux sept postes de console du centre d'opérations d'EOSAT-1 et montre comment des équipes de trois, cinq et sept personnes les combinent.

*[Source : ECSS-E-ST-70C, article 4.2]*

### 1.3.3 Les documents qui portent le travail

Quatre documents définis dans les annexes de l'ECSS-E-ST-70C reviennent tout au long de ce livre. Le **concept d'opérations de la mission** dit comment la mission sera exploitée : phases, scénarios, automatisation, effectifs. Le **manuel utilisateur du segment spatial**, rédigé par le fournisseur de l'engin spatial, décrit l'engin spatial tel que l'opérateur doit le connaître : résumé de la conception, autonomie, modes et transitions, bilans, chronologies, analyse des défaillances et procédures des sous-systèmes ; celui d'EOSAT-1 est un ensemble de manuels de sous-systèmes. Le **plan d'exploitation de la mission** transforme le manuel utilisateur en ce que l'équipe fera réellement : organisation et règles de décision, séquences d'événements des phases critiques, et procédures, que la norme demande à l'équipe des opérations d'établir en complétant les procédures du fournisseur par le côté segment sol (qui, depuis quelle console, avec quelle autorité). La **fiche d'anomalie d'exploitation** consigne chaque anomalie, de sa détection à sa clôture (chapitre 11).

*[Source : ECSS-E-ST-70C, article 5.3.2 et annexes C, E, G et H]*

---

## 1.4 L'opérabilité : ce que l'exploitation attend de la conception

Un engin spatial est opérable si le sol peut voir ce qu'il a besoin de voir, faire ce qu'il a besoin de faire et se rétablir de ce dont il a besoin de se rétablir, avec les personnes et les stations dont il dispose. L'opérabilité est une propriété de l'engin spatial, et elle est en majeure partie fixée lors de la conception. L'ECSS-E-ST-70-11C Rev.1 le rend explicite en formulant l'opérabilité sous forme d'exigences portant sur le segment spatial.

*[Source : ECSS-E-ST-70-11C Rev.1, articles 4.2–4.8]*

### 1.4.1 Les exigences générales

La norme s'ouvre sur sept exigences générales. Le tableau 1.3 formule chacune avec les mots de ce livre, donne une disposition d'EOSAT-1 qui la satisfait et décrit ce à quoi un opérateur fait face lorsqu'un engin spatial en est dépourvu.

**Tableau 1.3** — Les exigences générales d'opérabilité de l'ECSS-E-ST-70-11C Rev.1, avec les mots de ce livre et des exemples tirés d'EOSAT-1.

| Exigence | Signification | Disposition d'EOSAT-1 | En son absence |
|---|---|---|---|
| **Observabilité** | Le sol voit l'état, la configuration et les performances de l'engin spatial avec assez de détail et assez tôt pour chaque opération d'exploitation courante et chaque opération de contingence prévue, diagnostic compris | Onze structures de rapports de servitude, un service d'événements, des rapports de surveillance bord, un état de la référence de temps transmis en télémesure et des compteurs de commandes | L'équipe voit un symptôme mais ne peut pas dire laquelle de trois causes l'a produit |
| **Commandabilité** | Le sol peut atteindre les objectifs de la mission dans toutes les circonstances spécifiées, y compris au moyen des équipements redondants | 220 télécommandes ; ordinateur, transpondeur et chaînes de distribution de puissance en redondance froide, chacun commutable par commande | Un équipement de secours en bon état qu'on ne peut pas sélectionner n'est pas un secours |
| **Compatibilité** | L'exploitation ne dépend pas des liaisons sol-bord et ne les surcharge pas ; les liaisons ont la capacité nécessaire dans chaque cas nominal et de contingence | Une échelle de débits de télémesure à trois paliers ; un débit de routine qui achemine la servitude en temps réel à moins d'un dixième de sa capacité ; une radio balise distincte | Chaque passage impose de choisir entre voir l'engin spatial et descendre les données |
| **Sécurité et tolérance aux pannes** | Aucune commande envoyée au mauvais moment ne peut faire perdre la mission ; la reprise est possible après toute panne simple ; la protection contre les pannes surmonte ou signale clairement chaque défaillance prévue | Armement en deux temps de la propulsion ; verrouillages liés à la phase de mission ; surveillance bord avec réponses autonomes ; mode survie | Une seule commande mal saisie met fin à la mission |
| **Flexibilité** | Les équipements principaux et redondants se comportent de la même façon ; le sol peut choisir quel équipement est principal ; les seuils d'autonomie peuvent être modifiés par commande | Les limites de surveillance bord et les règles événement-action peuvent être ajoutées, modifiées, activées et désactivées depuis le sol | Un seuil réglé trop serré avant le lancement provoque un mode survie à chaque orbite, et seul un correctif logiciel peut le modifier |
| **Testabilité** | Les fonctions peuvent être testées au sol et vérifiées en vol, y compris sur les équipements redondants | Essai de connexion, lectures de diagnostic de tout paramètre catalogué, basculements sur équipement redondant par commande | Un équipement redondant est utilisé pour la première fois le jour où l'on en a besoin |
| **Désactivation** | L'engin spatial peut être rendu définitivement sûr et silencieux à la fin de la mission | Fiche de retrait de service qui se termine avec la propulsion en sécurité et inhibée, la chaîne de charge de la batterie désactivée et tous les émetteurs éteints | L'engin spatial continue d'émettre, ou conserve une énergie stockée qui peut le fragmenter |

*[Source : ECSS-E-ST-70-11C Rev.1, articles 4.2–4.8 ; dispositions d'EOSAT-1 tirées de sim/configs/eosat1/telemetry/hk_structures.yaml, commands/tc_catalog.yaml, subsystems/ttc.yaml, subsystems/prop.yaml, monitoring/, manual/00_mission_overview.md §4.3]*

### 1.4.2 Constantes de mission : les valeurs que l'exploitation doit fournir à la conception

Les articles détaillés de la même norme contiennent des emplacements à renseigner, appelés constantes de mission, que chaque projet doit remplir ; plusieurs ne peuvent être fixées qu'en se demandant comment l'engin spatial sera exploité : la durée d'opérations nominales sans contact avec le sol, l'intervalle pendant lequel la sécurité est assurée sans action du sol, le délai sans télécommande reçue au bout duquel l'engin spatial lance sa propre reprise, le débit minimal de télémesure en mode survie et la précision de la corrélation entre le temps bord et le temps sol. Chacune a une conséquence sur la conception, et aucune ne peut être fixée par un seul ingénieur de sous-système. Sur EOSAT-1, le délai sans télécommande est de 24 heures : après une journée sans commande acceptée, le satellite bascule de lui-même sur l'autre transpondeur, et continue de basculer toutes les 24 heures jusqu'à ce qu'une commande passe ; un week-end sans commande n'est donc pas anodin. Le mode survie conserve le débit de télémesure de routine de 16 kbit/s, et l'horloge, qui dérive d'environ une seconde par jour, est corrigée par commande sol ou entretenue par le récepteur GPS (chapitre 3).

*[Source : ECSS-E-ST-70-11C Rev.1, article 5.4 et annexe A ; EOSAT-1 : manual/05_ttc.md §2.1 et monitoring/s19_rules.yaml (minuterie de perte de commande), subsystems/ttc.yaml (paliers par défaut, de survie et balise), subsystems/obdh.yaml (dérive de l'horloge)]*

### 1.4.3 L'autonomie : ce que l'engin spatial fait par lui-même

La norme définit aussi des niveaux d'autonomie de bord, qui fixent la répartition du travail entre l'engin spatial et le sol. Pour l'exécution des opérations, il y en a quatre : **E1**, conduite en temps réel depuis le sol avec une capacité de bord limitée pour la sécurité ; **E2**, opérations préprogrammées à partir d'un plan bord ; **E3**, opérations adaptatives au moyen d'actions déclenchées par événement et de procédures de contrôle bord ; et **E4**, replanification à bord orientée vers des objectifs. Pour les données, il y en a deux : **D1**, stockage des données essentielles, telles que les événements, pendant une interruption du sol, et **D2**, stockage de toutes les données de la mission. EOSAT-1 dispose d'un plan bord, de règles événement-action et de procédures de bord ; il peut donc être exploité au niveau E3, et il stocke toute sa télémesure et toutes ses images, ce qui correspond à D2. Le niveau employé est un choix d'exploitation : la LEOP et la mise en service se déroulent en grande partie au niveau E1, les passages de routine surtout à partir du plan bord (chapitre 8). Le chapitre 3 explique les trois mécanismes de bord.

*[Source : ECSS-E-ST-70-11C Rev.1, article 5.7.3 (tableau 5-1) et article 5.7.4 (tableau 5-2) ; sim/configs/eosat1/mcs/pus_services.yaml]*

### 1.4.4 L'opérabilité se vérifie en parcourant les opérations

Comment une équipe de conception sait-elle si son engin spatial est opérable ? Le contrôle le plus efficace consiste à parcourir la mission, phase par phase, en se demandant à chaque étape si la conception permet l'opération : l'opérateur peut-il voir ceci, commander cela, survivre à autre chose ? *Conception concourante d'engins spatiaux* mène un tel parcours pour EOSat-3U dans son chapitre de répétition et consigne vingt constats, parmi lesquels un mode d'amortissement des vitesses angulaires sans valeur de puissance, une batterie qui se vide avant le déploiement des générateurs si celui-ci est tardif, une minuterie sans liaison montante plus courte qu'un week-end et des rapports d'échec qui ne disent pas quel verrouillage a refusé une commande. Chaque constat est une lacune d'opérabilité, trouvée avant que quoi que ce soit ne soit construit.

L'équipe des opérations hérite des constats qui n'ont pas été clos. Une partie du transfert, décrit ci-après, consiste à s'assurer que l'équipe sait lesquels.

---

## 1.5 Le transfert depuis l'équipe de conception

À un moment donné, l'engin spatial cesse d'être le produit de l'équipe de conception et devient la responsabilité de l'équipe des opérations. Sur une mission d'agence, c'est un transfert formel entre organisations ; sur une mission universitaire, ce peuvent être les mêmes cinq personnes qui changent de casquette. Dans les deux cas, l'équipe des opérations a besoin d'un ensemble défini d'éléments, et elle en a besoin assez tôt pour construire ses produits à partir d'eux.

### 1.5.1 Ce qui doit être transmis

L'ECSS-E-ST-70C demande au projet d'énumérer, dans un document d'exigences dédié, les éléments et services que l'équipe des opérations recevra du côté de l'engin spatial. Le tableau 1.4 reformule cette liste avec les mots de ce livre et donne l'équivalent d'EOSAT-1 pour chaque élément. Sa dernière colonne indique quand l'élément est nécessaire ; la plupart des échéances sont plus précoces que ne le pensent les équipes de conception.

**Tableau 1.4** — Ce que l'équipe de conception transmet à l'équipe des opérations, avec les équivalents d'EOSAT-1.

| Élément | Pourquoi l'exploitation en a besoin | Équivalent d'EOSAT-1 | Nécessaire pour |
|---|---|---|---|
| **Manuel utilisateur de l'engin spatial** | La base de chaque procédure, de chaque synoptique et de chaque limite | L'ensemble des manuels utilisateur : présentation de la mission ; manuels de puissance, d'attitude, de thermique, de gestion de bord, de radio et de charge utile ; opérations orbitales ; FDIR ; LEOP ; temps et horloges | Début de la rédaction des procédures (phase C/D) |
| **Documents de conception détaillée** | Les réponses, pendant les anomalies, aux questions que le manuel n'anticipe pas | Fichiers de configuration et notes de conception des sous-systèmes | Phase D, puis tenus à jour |
| **Base de données de surveillance et de commande** | Chaque paramètre de télémesure avec son étalonnage et ses limites, chaque télécommande avec ses arguments et sa vérification | 220 télécommandes ; 48 entrées de limites sol ; catalogues des paramètres et des événements | Premiers essais du segment sol (phase D) |
| **Procédures validées de l'engin spatial** | Les procédures du fournisseur, déjà exécutées pendant l'intégration et les essais, sont le germe des procédures de vol | 73 procédures d'exploitation en six familles, déroulées sur le simulateur | Validation des procédures (phase D) |
| **Échantillons représentatifs de télémesure et de télécommande** | Tester le logiciel sol avant que l'engin spatial soit disponible | Télémesure enregistrée lors de sessions du simulateur | Intégration du segment sol |
| **Équipement d'essai de compatibilité radio et accès à l'engin spatial** | Prouver que les stations sol et l'engin spatial se comprennent | Une simulation logicielle radiofréquence de la liaison | Avant la revue d'aptitude opérationnelle |
| **Simulateur opérationnel et modèles** | Valider les procédures et former l'équipe | Le simulateur ouvert du satellite EOSAT-1 | Formation et validation (phase D) |
| **Logiciel de bord et sa documentation** | Comprendre le comportement, préparer des correctifs, gérer la mémoire | Référence des services de bord ; guide des procédures de contrôle bord | Phase D, puis à chaque version du logiciel |

*[Source : ECSS-E-ST-70C, article 5.2.2.3 (exigence relative au document des éléments et services fournis par le client) et article 5.3.1 (entrées de la production des données d'exploitation de la mission, dont le manuel utilisateur du segment spatial et la base de données) ; NASA SoA 2026, chapitre 11, §11.7 (essais de bout en bout des communications et de compatibilité) ; décomptes d'EOSAT-1 tirés de sim/configs/eosat1/commands/tc_catalog.yaml, mcs/limits.yaml, procedures/procedure_index.yaml]*

La norme ajoute une exigence qui compte plus que n'importe quel élément pris isolément : avant que le fournisseur ne livre la base de données et les procédures du manuel utilisateur, il doit les vérifier sur des modèles représentatifs de l'engin spatial. Tant qu'elles n'ont pas été déroulées sur un tel modèle, la base de données ne contient que des valeurs non vérifiées et chaque procédure reste un brouillon.

*[Source : ECSS-E-ST-70C, article 5.3.2 (vérification des entrées fournies par le client sur des modèles représentatifs)]*

### 1.5.2 Ce que l'on oublie facilement

Quatre choses manquent souvent dans un transfert. **Les points ouverts** : toute conception se clôt avec des limitations connues, des dérogations et des constats non résolus, et chacun est une contrainte d'exploitation ou une contingence en attente ; un élément de bilan à l'orange devient une règle de vol, un constat de parcours accepté devient une fiche. **La justification** : une procédure dit quoi faire, la conception dit pourquoi, et un opérateur qui sait pourquoi la consigne du réchauffeur batterie est à 5 °C reconnaît plus tôt un réchauffeur bloqué. **La configuration telle que construite** : des équipements sont remplacés et le logiciel mis à jour pendant l'intégration ; l'équipe a donc besoin de l'engin spatial tel que construit et du logiciel tel que lancé, qui peuvent tous deux différer du référentiel de conception. **L'actualité de la documentation** : les documents dérivent. Un manuel utilisateur rédigé à la revue critique de conception peut décrire un débit de liaison descendante, un réseau de stations sol et une capacité de batterie qui changent tous avant le lancement : un débit est ajouté par une mise à jour logicielle, des stations s'ajoutent au réseau, une batterie est redimensionnée après la qualification. Chaque énoncé était exact au moment de sa rédaction. Une équipe qui pilote à partir de l'ancien document planifiera des vidages à un débit qui n'existe plus et comptera une énergie dont l'engin spatial ne dispose pas. La configuration à partir de laquelle un livre, une fiche ou un synoptique est construit doit donc être consignée, comme ce livre le fait dans son journal des valeurs, et pour la même raison la gestion de configuration opérationnelle (tableau 1.2) est un processus à part entière.

*[Source : ECSS-E-ST-70C, article 5.3.2 (le manuel utilisateur du segment spatial comme entrée de la production des données d'exploitation) ; le journal des valeurs (l'enregistrement de référence employé par ce livre)]*

### 1.5.3 Des personnes autant que des documents

Ce qu'une équipe de conception transmet de plus précieux, ce sont des connaissances qui ne sont pas écrites. Sur les petites missions, les concepteurs deviennent les opérateurs : l'ingénieur puissance de l'équipe de conception tient la console puissance pendant la LEOP ; il apporte une connaissance approfondie du sous-système, mais souvent peu d'expérience d'une console sous la pression du temps, et une tendance à faire davantage confiance au modèle qu'à la télémesure. Les agences font appel à une équipe des opérations dédiée qui arrive tôt, revoit la conception du point de vue de l'opérabilité, rédige les procédures et s'entraîne sur le simulateur, les concepteurs assurant un rôle d'appui en salle arrière. Dans les deux cas, le transfert doit être planifié. Le chapitre de répétition de *Conception concourante d'engins spatiaux* attribue à chacun de ses seize postes de conception le rôle d'exploitation le plus proche ; le chapitre 4 de ce livre reprend cette correspondance du côté de l'exploitation.

---

## 1.6 D'EOSat-3U à EOSAT-1

*Conception concourante d'engins spatiaux* conçoit un engin spatial : EOSat-3U, un CubeSat 3U d'observation de la Terre destiné à la surveillance agricole. Son dernier chapitre consacré aux opérations répète cette conception en parcourant sa mission sur papier, au moyen d'une poignée de fiches d'exploitation qui servent à demander ce que la conception doit fournir. Ce livre fait voler un engin spatial : EOSAT-1, un CubeSat 6U d'observation de la Terre destiné à la surveillance des courants océaniques le long des côtes canadiennes. Cette section explique pourquoi l'exemple change et ce que le lecteur emporte avec lui.

### 1.6.1 Pourquoi un autre engin spatial

Il y a deux raisons.

**EOSAT-1 peut voler.** Son simulateur et son système de contrôle de mission ouverts exécutent les mêmes procédures, la même base de données et les mêmes services de bord que le satellite décrit ici ; chaque fiche des parties III et IV est l'une des soixante-treize procédures du simulateur, et un lecteur peut dérouler une fiche, injecter la panne pour laquelle elle a été écrite et contrôler sa colonne de vérification. EOSat-3U n'existe que comme conception.

**EOSAT-1 possède les caractéristiques dont un livre d'exploitation a besoin.** Un exemple de conception reste simple pour que ses bilans bouclent à la main ; un exemple d'exploitation a besoin d'assez d'équipements pour tomber en panne de façon instructive. EOSAT-1 dispose d'une propulsion avec verrouillages d'armement et d'une poussée de retrait de service, d'un récepteur GPS et d'une horloge asservie, d'un plan focal cryorefroidi, d'ordinateurs, de transpondeurs et de chaînes de puissance en redondance froide, de procédures de contrôle bord, d'une radio balise distincte et d'une échelle de débits à trois paliers. EOSat-3U n'a, par conception, rien de tout cela.

### 1.6.2 Comparaison des deux engins spatiaux

Le tableau 1.5 compare les deux engins spatiaux. Les valeurs d'EOSat-3U sont celles de *Conception concourante d'engins spatiaux* ; les valeurs d'EOSAT-1 sont celles de la configuration du simulateur consignée dans le journal des valeurs de ce livre.

**Tableau 1.5** — EOSat-3U (l'exemple de conception de *Conception concourante d'engins spatiaux*) et EOSAT-1 (l'exemple de vol de ce livre).

| Élément | EOSat-3U | EOSAT-1 |
|---|---|---|
| Objet | Surveillance agricole ; exemple de conception | Surveillance des courants océaniques et des côtes ; exemple de vol |
| Format et masse | 3U ; 3,68 kg en meilleure estimation actuelle, 5,30 kg avec marges (allocation de 6,0 kg) | 6U ; 12,0 kg à sec, 12,378 kg avec 0,378 kg d'iode |
| Orbite | 500 km héliosynchrone, heure locale du nœud ascendant 10 h 30 | Altitude moyenne 513 km, héliosynchrone à 97,39°, nœud ascendant vers 10 h 00 heure locale |
| Période et éclipse | 94,6 min ; éclipse d'environ 36 min | 94,5 min ; éclipse de 33–35 min à chaque orbite |
| Batterie et bus | 22 Wh, deux éléments en série (6,0–8,4 V) | 100 Wh, huit éléments en série (24,0–33,6 V, 28,8 V nominal) |
| Puissance par mode | Survie 4,0 W, nominal 5,0 W, prise de vue 13,5 W, liaison descendante 10,0 W | Charge moyenne sur l'orbite 19,8 W au repos, 22,9 W en nominal, 26,5 W en nominal avec prise de vue (fin de vie, pire saison) |
| Propulsion | Aucune ; décroissance naturelle en cinq ans environ | Propulseur ionique à grilles à iode, 0,80 mN ; environ 354 m/s d'incrément de vitesse idéal sur la pleine charge d'iode |
| Radio | Liaison descendante en bande S de 1–4 Mbit/s ; récepteur de télécommande en ultra-haute fréquence (UHF) | Bande S : télémesure à 1, 16 ou 128 kbit/s, télécommande à 4 kbit/s ; émetteur balise UHF distinct |
| Stations sol | Une station universitaire | Cinq stations polaires ; environ 51 passages par jour |
| Redondance | Quatre roues de réaction (une option à trois roues pour gagner de la masse a été rejetée lors du parcours) | Ordinateur, transpondeur et distribution de puissance en redondance froide ; quatre roues pour trois axes |
| Fiches d'exploitation | Quatre imprimées dans le chapitre de répétition, identifiants à deux chiffres (par exemple LEOP-01, CTG-01) | 73 procédures, identifiants à trois chiffres (LEOP-001 … EOL-003) |
| Usage dans ce livre | Comparaison et exercices | Chaque chapitre et chaque fiche |

*[Source : EOSat-3U : *Conception concourante d'engins spatiaux*, chapitre 8 (bilans de masse et de puissance par mode), chapitre 9 (batterie), chapitre 11 §11.8.1 (liaison descendante), chapitre 12 (note sur la propulsion), chapitre 18 tableau 18.1 (modes) et chapitre 19 (constats du parcours). EOSAT-1 : journal des valeurs, groupes Orbit, Ground stations, Contacts, Mass and propulsion, Battery and bus, Power profiles, TM rate ladder and link, Procedures]*

L'échelle change la nature de l'exploitation. La batterie de 22 Wh d'EOSat-3U laisse peu de marge : presque toute contingence est une contingence de puissance qui se développe en une ou deux orbites. EOSAT-1 emporte plus de quatre fois plus d'énergie, avec une marge moyenne sur l'orbite d'environ 22 W dans sa configuration nominale à la pire saison ; la plupart des contingences laissent donc le temps de diagnostiquer. Et là où la station unique d'EOSat-3U offre quelques passages par jour, le réseau d'EOSAT-1 offre en moyenne un passage toutes les demi-heures : l'équipe travaille donc selon un cycle régulier de passages tout au long de la journée.

### 1.6.3 Ce qui se transpose

La méthode se transpose presque entièrement à EOSAT-1 ; très peu de valeurs, en revanche, s'y transposent.

**La méthode se transpose.** Les phases et leurs critères d'entrée et de sortie, le format des fiches (conditions préalables, télémesure requise, étapes vérifiées, critères d'abandon, état final ; chapitre 7), les niveaux de gestion des pannes et la méthode de traitement des anomalies (détecter, mettre en sécurité, diagnostiquer, rétablir, clore ; chapitre 17) sont les mêmes pour les deux engins spatiaux. Il en va de même de l'habitude de lire une fiche comme l'énoncé de ce que la conception doit fournir : le lecteur qui demandait à propos d'EOSat-3U « la conception permet-elle cela ? » demande maintenant à propos d'EOSAT-1 « que me dit l'engin spatial, et qu'acceptera-t-il ? »

**Les constats se transposent sous forme de questions.** La plupart des vingt constats du parcours d'EOSat-3U sont des questions que toute équipe des opérations doit poser à son propre engin spatial. Le tableau 1.6 en reprend six et montre comment EOSAT-1 y répond.

**Tableau 1.6** — Six constats du parcours d'EOSat-3U et la réponse d'EOSAT-1 à la même question.

| Constat sur EOSat-3U (*Conception concourante d'engins spatiaux*, chapitre 19) | La question qu'il pose | La réponse d'EOSAT-1 |
|---|---|---|
| Pas de puissance d'amortissement des vitesses angulaires dans le tableau des modes | Chaque mode figure-t-il dans le bilan de puissance ? | Chaque mode d'attitude a une puissance comptabilisée, de 1 W (arrêt) à 15 W (pointage fin) ; l'amortissement des vitesses angulaires consomme 4 W |
| Batterie vide avant le déploiement des ailes si celui-ci est tardif | L'engin spatial survit-il à la LEOP en configuration repliée ? | Les cellules montées sur le corps offrent 0,198 m² replié contre 0,438 m² déployé ; les ailes sont déployées par commande sol pendant la LEOP une fois l'attitude stabilisée |
| Minuterie sans liaison montante plus courte qu'un week-end | La réponse à la perte de commande est-elle compatible avec le plan d'effectifs ? | La minuterie de perte de commande est de 24 heures ; un week-end sans commande fait basculer les transpondeurs, et le plan doit en tenir compte |
| Les rapports d'échec doivent nommer le verrouillage | L'opérateur peut-il savoir pourquoi une commande a été refusée ? | Chaque rapport d'échec porte un code d'échec et un motif en texte, et déclenche un événement (chapitre 3) |
| Une station unique est un point de défaillance unique | Que se passe-t-il quand la station est hors service ? | Cinq stations dans les deux régions polaires ; le plus long intervalle entre contacts est d'environ 79 min |
| Déconnexion de la batterie et inhibition de l'émetteur non démontrées en fin de vie | L'engin spatial peut-il être rendu silencieux et sûr ? | La fiche de retrait de service (NOM-014) se termine avec la propulsion en sécurité et inhibée, la chaîne de charge de la batterie désactivée et tous les émetteurs éteints, la perte du signal étant confirmée sur deux passages |

*[Source : *Conception concourante d'engins spatiaux*, chapitre 19, tableau 19.14 (constats RF-01, RF-04, RF-12, RF-18, RF-19, RF-20) ; EOSAT-1 : journal des valeurs (puissances des modes SCAO, surface des cellules solaires, intervalles entre contacts), manual/01_eps.md §2.1, manual/05_ttc.md §2.1, sim/docs/PUS_SERVICE_REFERENCE.md (avis d'échec), procedures/procedure_index.yaml (NOM-014)]*

**Les valeurs ne se transposent pas.** Un lecteur qui se souvient du bus d'EOSat-3U à 7,8 V ou de son mode survie à quatre watts lira de travers tous les synoptiques de puissance d'EOSAT-1. Les identifiants de fiches changent aussi : les fiches d'EOSat-3U utilisent deux chiffres (CTG-01) et celles d'EOSAT-1 trois (CTG-001), et un même identifiant ne désigne pas la même fiche. Lorsque ce livre fait référence à une fiche, il s'agit toujours de la fiche d'EOSAT-1 portant cet identifiant à trois chiffres.

### 1.6.4 Où EOSat-3U apparaît dans ce livre

EOSat-3U ne réapparaît que dans les exercices, qui demandent au lecteur de prendre un produit d'EOSAT-1 (une fiche, un plan de passage, une règle de surveillance) et d'en déduire l'équivalent pour EOSat-3U. C'est l'inverse du parcours de conception, et cela vérifie si le lecteur comprend pourquoi chaque ligne d'une fiche d'EOSAT-1 est là.

Tout au long du livre, les sous-systèmes sont vus du point de vue de l'opérateur : ce que l'on surveille, ce que l'on commande et ce qui tombe en panne. La chaîne radiofréquence est traitée au niveau dont un opérateur a besoin ; sa physique relève de *Signals from Orbit* (« Les signaux venus de l’orbite »). Les conjonctions apparaissent sous l'angle de la réponse de l'opérateur ; leur analyse relève de *Space Situational Awareness Analysis* (surveillance, catalogage et analyse des rapprochements à partir de données publiques). Les pages liminaires expliquent comment les parties du livre s'articulent.

---

## Synthèse

| Sujet | Point clé |
|---|---|
| Deux natures de travail | La conception est analytique et réversible ; l'exploitation se fait en temps réel, en équipe, selon des procédures, et elle est en grande partie irréversible |
| Cycle de vie | Préparation avant le lancement, LEOP, mise en service, exploitation courante et retrait de service, avec des opérations de contingence possibles dans n'importe quelle phase ; chaque frontière est une décision prise sur preuves |
| Activités d'exploitation | L'ECSS-E-ST-70C définit huit processus d'ingénierie des opérations ; six d'entre eux se déroulent avant le lancement |
| Opérabilité | Une propriété de l'engin spatial : observabilité, commandabilité, compatibilité, sécurité et tolérance aux pannes, flexibilité, testabilité, désactivation ; les constantes de mission et les niveaux d'autonomie sont des décisions d'exploitation aux conséquences sur la conception |
| Transfert | Manuel utilisateur, documents de conception, base de données, procédures validées, échantillons de données, essais de compatibilité, simulateur, logiciel de bord ; plus les points ouverts, la justification, la configuration telle que construite, une documentation à jour et les personnes |
| D'EOSat-3U à EOSAT-1 | L'exemple de conception devient un exemple qui vole, avec un simulateur ouvert et les équipements dont un livre d'exploitation a besoin ; la méthode et les questions se transposent, les valeurs et les identifiants de fiches ne se transposent pas |

---

## Exercices

1. **Frontières de phase.** Pour chaque frontière du tableau 1.1 (lancement, fin de la LEOP, fin de la mise en service, début du retrait de service), rédigez trois critères de sortie mesurables pour EOSAT-1, en n'utilisant que des grandeurs lisibles en télémesure ou calculables à partir de l'orbite. Pour chaque critère, nommez la personne qui décide s'il est satisfait.

2. **Où va l'effort.** Placez les huit processus du tableau 1.2 sur une chronologie allant du début de la phase C à un an après le lancement. Ombrez les périodes pendant lesquelles chaque processus est actif. Quels processus sont encore actifs un an après le lancement, et pourquoi ?

3. **Audit d'opérabilité.** Prenez le tableau des modes d'EOSat-3U de *Conception concourante d'engins spatiaux* (chapitre 18) et évaluez la conception par rapport à chaque ligne du tableau 1.3. Pour chaque exigence, indiquez une disposition dont EOSat-3U dispose, une qui lui manque, et la conséquence opérationnelle de cette lacune.

4. **Constantes de mission.** Proposez pour EOSat-3U des valeurs du délai sans télécommande, de la durée d'opérations nominales sans contact avec le sol et de l'intervalle pendant lequel la sécurité est assurée sans action du sol. Justifiez chacune à partir du plan d'effectifs (une station, passages en semaine uniquement) et de la batterie de 22 Wh et de la charge de 4,0 W en mode survie. Comparez votre délai sans télécommande avec les 24 heures d'EOSAT-1 et expliquez la différence.

5. **Niveau d'autonomie.** EOSAT-1 peut être exploité aux niveaux E1, E2 ou E3. Pour chacun des cas suivants, indiquez le niveau que vous emploieriez et pourquoi : (a) le premier passage après la séparation ; (b) une orbite de routine avec prise de vue et liaison descendante ; (c) une reprise après un mode survie ; (d) les poussées de retrait de service.

6. **Liste de transfert.** Vous êtes responsable des opérations d'une mission universitaire 3U dont l'équipe de conception obtiendra son diplôme six mois après le lancement. Rédigez la liste de transfert du tableau 1.4 pour votre mission, ajoutez-y les quatre éléments du §1.5.2 et donnez pour chacun une date par rapport au lancement. Sur quel élément insisteriez-vous en premier, et pourquoi ?

7. **Dérive de la documentation.** Une fiche rédigée à partir d'un manuel utilisateur publié un an avant le lancement commande la liaison descendante au « débit haut » avant un vidage de données. Depuis, le logiciel de vol a ajouté un troisième débit et changé ce que signifie « haut ». Énumérez les contrôles du processus de transfert et de gestion de configuration qui auraient dû détecter l'incohérence, et décrivez ce que l'opérateur verrait au premier passage si aucun ne l'avait fait.

8. **D'EOSAT-1 à EOSat-3U.** À l'aide du tableau 1.5, énumérez les familles de fiches d'EOSAT-1 et, pour chacune, déterminez de quelles fiches EOSat-3U n'aurait pas besoin (faute de l'équipement correspondant) et desquelles il aurait besoin sous une autre forme. Estimez la taille du jeu de fiches d'EOSat-3U et comparez-la aux quatre fiches du parcours de conception.

---

## Références

1. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 31 juillet 2008, articles 4, 5 et 7 et annexes C, E, G et H. [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
2. ECSS, *Space engineering — Space segment operability* (ECSS-E-ST-70-11C Rev.1), ECSS Secretariat, ESA-ESTEC, 15 octobre 2025, articles 4.2–4.8, 5.4 et 5.7 et annexe A. [https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/](https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/)
3. ECSS, *Space project management — Project planning and implementation* (ECSS-M-ST-10C Rev.1), ECSS Secretariat, ESA-ESTEC, 2009, §4.4 (phases et revues du projet). [https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/](https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/)
4. NASA, *NASA Systems Engineering Handbook* (NASA/SP-2016-6105 Rev 2), NASA, 2016, §3.8 (Phase E: Operations and Sustainment) et §3.9 (Phase F: Closeout). Œuvre du gouvernement des États-Unis. [https://www.nasa.gov/reference/systems-engineering-handbook/](https://www.nasa.gov/reference/systems-engineering-handbook/)
5. ESA, « Liftoff! » (page web sur la phase de lancement et de début d'orbite à l'ESOC), European Space Agency. [https://www.esa.int/About_Us/ESOC/Liftoff](https://www.esa.int/About_Us/ESOC/Liftoff)
6. NASA Small Spacecraft Systems Virtual Institute, *State-of-the-Art of Small Spacecraft Technology*, chapitre 11 « Ground Data Systems and Mission Operations », NASA Ames Research Center, édition 2026, §11.7 (essais de bout en bout des communications et de compatibilité). Œuvre du gouvernement des États-Unis. [https://www.nasa.gov/smallsat-institute/sst-soa/ground-data-systems-and-mission-operations/](https://www.nasa.gov/smallsat-institute/sst-soa/ground-data-systems-and-mission-operations/)
7. Newland, F., *Concurrent Spacecraft Design*, manuel ouvert (CC BY 4.0), 2027, chapitres 8, 9, 11, 12, 17, 18 et 19.
