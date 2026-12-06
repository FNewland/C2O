# Chapitre 11 — Archives, tendances, comptes rendus et suivi des anomalies

> **Lectures préalables conseillées.** ECSS-E-ST-70C (Ground systems and operations), articles 5.8.2.3 et 5.8.2.4 (commission d'examen des anomalies, fiches d'anomalie d'exploitation, comptes rendus périodiques) et annexe H ; ECSS-Q-ST-10-09C (Nonconformance control system) ; ECSS-E-ST-70-41C, service 15 (stockage et restitution à bord). Ce chapitre s'appuie sur le processus de traitement des anomalies et sur les champs de la fiche d'anomalie du chapitre 18, §18.5, de *Conception concourante d'engins spatiaux*, sur la chaîne de traitement de la télémesure du chapitre 6, sur le journal de l'exécuteur de procédures du chapitre 7 et sur la passation de consignes du chapitre 5. Le chapitre 17 utilise les fiches d'anomalie décrites ici.

L'exploitation produit des enregistrements en continu : chaque paquet reçu, chaque commande envoyée, chaque décision prise sur la boucle. La plupart de ces enregistrements ne sont jamais relus. Ceux que l'on consulte le sont en général parce que quelque chose a mal tourné, et ils sont alors ce que l'équipe possède de plus précieux. Ce chapitre traite de l'archive de télémesure et de la récupération de la télémesure enregistrée à bord, de l'analyse des tendances qui révèle une dégradation lente avant qu'elle ne devienne une alarme, des comptes rendus qui résument un passage, une journée ou une anomalie, du journal d'exploitation, de la vie d'une fiche d'anomalie de la détection à la clôture, et du passage d'une anomalie close à un enseignement qui change réellement quelque chose.

## Objectifs d'apprentissage

À la fin de ce chapitre, vous serez capable de :

1. Décrire les deux voies par lesquelles la télémesure parvient à l'archive (temps réel et enregistrée) et expliquer ce qui est perdu quand un vidage de données enregistrées est mal calé
2. Calculer la profondeur d'historique que contient une mémoire de paquets de bord et décider de la fréquence à laquelle elle doit être vidée
3. Concevoir une analyse de tendance pour un paramètre qui se dégrade lentement, avec la bonne base de temps, les bonnes statistiques et la bonne référence
4. Rédiger un rapport de passage et un compte rendu quotidien d'exploitation qui commencent par les décisions plutôt que par les données
5. Tenir un journal d'exploitation au niveau d'exigence qu'impose une enquête
6. Mener une fiche d'anomalie à travers son cycle de vie jusqu'à la clôture, et transformer ses conclusions en un retour d'expérience suivi

Les produits et logiciels commerciaux sont cités dans ce chapitre à titre d'exemples représentatifs, sans aucune recommandation.

---

## 11.1 Pourquoi l'exploitation conserve des enregistrements

Les enregistrements servent trois objectifs.

- **La preuve.** Quand une anomalie fait l'objet d'une enquête, l'équipe doit savoir exactement ce que le satellite a rapporté, ce que le sol a envoyé et ce que l'équipe a décidé, et dans quel ordre. Les souvenirs ne peuvent pas servir de preuve ; une entrée de journal écrite sur le moment, un historique des commandes et une archive de télémesure le peuvent.
- **Les tendances.** Beaucoup de défaillances s'annoncent des semaines à l'avance par une lente dérive d'un paramètre qui ne franchit jamais de limite. Seule une archive conservée pendant toute la vie de la mission, et analysée, peut montrer cette dérive.
- **La responsabilité et l'apprentissage.** Les comptes rendus disent aux clients et à la direction de la mission ce qui a été accompli. Les fiches d'anomalie et le retour d'expérience disent à l'équipe de quart suivante, à la mission suivante et à l'équipe de conception suivante ce qui n'a pas fonctionné et ce qui a été fait.

L'ECSS-E-ST-70C énumère, parmi les produits de l'exploitation, l'archive de l'historique de la mission, l'analyse des performances et des tendances, les comptes rendus d'exploitation de routine et des comptes rendus d'état périodiques à une fréquence convenue avec le client. Elle exige que les anomalies du segment spatial et du segment sol soient consignées formellement, conservées pendant toute la vie de la mission et suivies jusqu'à leur clôture.

*[Source : ECSS-E-ST-70C, Table 5-14 (produits de l'exploitation) et §5.8.2.4 (comptes rendus ; fiches d'anomalie d'exploitation)]*
*[URL : https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/]*

---

## 11.2 L'archive de télémesure et la récupération des données

### 11.2.1 Deux voies vers le sol

La télémesure parvient à l'archive par deux voies.

- **La télémesure temps réel** est produite et émise pendant que le satellite est en contact. C'est elle qu'affichent les écrans des consoles, et elle est sujette aux pertes : tout paquet produit par le satellite alors qu'aucune station n'écoute, ou que la liaison défaille, n'atteint jamais le sol par cette voie.
- **La télémesure enregistrée** (aussi appelée télémesure différée ou de relecture) est enregistrée à bord dans des mémoires de paquets et relue lors d'un passage ultérieur. Elle comble les vides entre les passages, et c'est par elle que l'équipe apprend ce que le satellite a fait pendant que personne ne regardait.

L'archive contient les deux, avec un marquage qui permet de retrouver pour chaque paquet comment et quand il est arrivé. Un paquet temps réel et sa copie enregistrée sont le même paquet ; l'archive en conserve un et consigne qu'il a été vu deux fois.

### 11.2.2 Les mémoires de paquets d'EOSAT-1

EOSAT-1 enregistre la télémesure dans quatre mémoires de paquets, gérées par le service PUS 15 (tableau 11.1). Le logiciel de bord oriente chaque paquet vers une mémoire selon son type : la télémesure de servitude vers la mémoire de servitude, les rapports d'événement vers la mémoire des événements et, pour les plus graves, également vers la mémoire des alarmes, et tout le reste vers la mémoire scientifique.

**Tableau 11.1** — Mémoires de paquets de bord d'EOSAT-1 (configuration du simulateur au commit de référence).

| Mémoire | Capacité (paquets) | Comportement une fois pleine | Contenu |
|---|---|---|---|
| Servitude | 18 000 | Circulaire : écrase les paquets les plus anciens | Rapports de servitude périodiques |
| Événements | 2000 | Linéaire : arrête l'enregistrement et lève un indicateur | Rapports d'événement |
| Scientifique | 10 000 | Linéaire | Enregistrements des produits image et autre télémesure |
| Alarmes | 500 | Linéaire | Rapports d'événement de gravité plus élevée |

Les deux comportements ont des modes de défaillance opposés. Une mémoire circulaire ne se bloque jamais, mais elle oublie : la télémesure de servitude non vidée à temps est écrasée. Une mémoire linéaire n'oublie jamais ce qu'elle contient, mais elle cesse d'enregistrer les nouveaux paquets une fois pleine, et ce sont les événements les plus récents, souvent les plus intéressants, qui sont perdus.

La mémoire scientifique contient l'enregistrement de chaque produit image. Les images elles-mêmes résident dans la mémoire de masse propre à la charge utile et descendent par le service de transfert de grands volumes de données, en blocs accompagnés d'une somme de contrôle que le sol compare à la valeur calculée par le satellite à la prise de vue (chapitre 7, §7.7.5).

### 11.2.3 Quelle profondeur d'historique une mémoire contient-elle ?

La capacité de la mémoire de servitude n'a de sens qu'exprimée en temps. EOSAT-1 définit onze rapports de servitude, du rapport de puissance émis chaque seconde au rapport thermique émis chaque minute. Avec les onze activés, le satellite produit environ 2,3 paquets de servitude par seconde : 18 000 paquets représentent donc environ 2,2 heures, soit environ 1,4 orbite, d'historique. Avec seulement les deux rapports activés au démarrage du logiciel applicatif (puissance et balise), la même mémoire contient environ 4,8 heures.

En exploitation, **la mémoire de servitude doit être vidée au moins une fois par durée de mémoire**, faute de quoi de l'historique est perdu. Avec l'ensemble complet activé, un intervalle de plus d'environ 2 heures entre deux vidages fait perdre des données. Le plus long intervalle entre deux contacts d'EOSAT-1 est d'environ 79 minutes : la règle est donc facile à respecter un jour normal, mais un passage manqué, une indisponibilité de station ou un épisode de mode survie qui suspend les vidages peuvent la mettre en défaut. La fiche de configuration de la télémesure de servitude (NOM-005) modifie les rapports produits et leur fréquence, et modifie donc la durée de la mémoire, et avec elle le plan de vidage.

### 11.2.4 Récupération

Sur EOSAT-1, une demande de vidage (TC[15,128], un sous-type propre à la mission) lance la relecture d'une mémoire entière. Les paquets sont émis au débit actif de l'échelle de débits descendants (chapitre 10) : lentement au palier de routine de 16 kbit/s, rapidement au palier de 128 kbit/s. La mémoire est effacée à la fin de la relecture, d'où les règles suivantes.

- **Vider pendant le passage.** Si la relecture s'effectue alors qu'aucune station ne reçoit, les paquets sont émis dans le vide et la mémoire est tout de même vidée. Un vidage qui commence en retard, ou un vidage daté qui se déclenche d'après une prédiction de passage périmée (chapitre 8, §8.5.1), détruit les données qu'il devait sauver.
- **Vider au bon débit.** Une mémoire volumineuse vidée au palier de routine risque de ne pas se terminer pendant le passage. Il faut d'abord augmenter le débit, comme le fait la fiche de liaison descendante, et le confirmer avant de commencer.

L'écart entre ce que le satellite a relu et ce que le sol a reçu est une grandeur mesurée, et l'outil de compte rendu d'EOSAT-1 en fait une section du rapport de passage : « archive moins direct » est ce que la liaison a coûté.

### 11.2.5 Ce que contient l'archive

Une archive d'exploitation complète contient plus que la télémesure :

- les trames brutes telles que reçues dans chaque station, avec l'identité de la station et l'heure de réception ;
- les paquets décodés, dédoublonnés entre stations et entre voies ;
- les valeurs décodées des paramètres, avec leur horodatage bord ;
- l'historique des commandes : chaque télécommande émise, par qui, depuis quelle procédure, avec ses rapports de vérification ;
- les rapports d'événement et l'historique des alarmes, acquittements compris ;
- les journaux de l'exécuteur de procédures (chapitre 7), le journal d'exploitation (§11.5) et les comptes rendus ;
- la configuration en vigueur : version de la base de données, limites, procédures et version du logiciel de bord.

Le dernier point est souvent oublié. La valeur d'un paramètre de l'année dernière ne signifie pas grand-chose si l'équipe ne peut pas dire quelle courbe d'étalonnage et quelles limites s'y appliquaient alors.

### 11.2.6 Deux horloges

Chaque paquet porte le temps bord du satellite (chapitre 3) ; le sol y ajoute l'heure de réception. L'analyse se fait toujours en temps bord, converti en UTC par la corrélation de temps en vigueur, car pour la télémesure enregistrée l'heure de réception peut suivre l'événement de plusieurs heures. Les outils d'EOSAT-1 sélectionnent les périodes des comptes rendus et des tendances d'après le temps bord, jamais d'après l'horodatage des fichiers dans lesquels les données sont arrivées. La différence compte surtout dans un simulateur qui tourne plus vite que le temps réel, mais c'est la même erreur en vol : une relecture reçue à 14:00 peut décrire 11:30.

---

## 11.3 Analyse des tendances et santé à long terme

### 11.3.1 À quoi servent les tendances

Un affichage en direct répond à la question « que fait-il maintenant ? ». Une tendance répond à « qu'a-t-il fait ? », qui est la question que pose réellement une anomalie, et à « où va-t-il ? », qui est la question qui permet d'en éviter une.

Les tendances ont deux échelles de temps. **Les tendances à court terme**, de la dernière heure à la dernière journée, replacent une valeur alarmante dans son contexte. Le guide d'exploitation d'EOSAT-1 le dit sans détour : avant de commander quoi que ce soit en réaction à une lecture, tracez la tendance du paramètre et regardez la dernière heure, car à peu près la moitié des « anomalies » de ses scénarios de formation se révèlent être un cycle orbital normal vu un échantillon à la fois. **Les tendances à long terme**, sur des semaines ou des années, révèlent la dégradation.

<!-- FIG: Archive-to-trend pipeline. Left: two telemetry inputs — real-time TM via station(s) during passes; stored TM via S15 dump (HK, event, science, alarm stores) — plus command history and event logs. Middle: ingest (de-duplicate across stations/paths, time-correlate to UTC via on-board time), archive (packets, parameters, commands, events, configuration versions). Right: products — short-term trend plots with eclipse and contact overlays and limit bands; per-orbit statistics (min/mean/max, eclipse-phased) feeding long-term trends against a commissioning baseline; pass, daily and anomaly reports; "archive minus live" data-loss measure. Data source: generic; EOSAT-1 store names from mcs/pus_services.yaml; report types from configs/eosat1/reports. House style. -->

![Figure 11.1](figures/out/fig_b2_11_1_archive_to_trend.png)

**Figure 11.1** — De l'archive à la tendance. La télémesure temps réel et enregistrée, l'historique des commandes et les journaux d'événements sont dédoublonnés, ramenés à une base de temps bord commune et archivés avec la configuration en vigueur. Les tendances à court terme, les statistiques par orbite, les tendances à long terme par rapport à une référence de mise en service et les comptes rendus normalisés sont tous tirés de la même archive.

### 11.3.2 Lire une tendance à court terme

Une courbe de tendance utile porte trois superpositions.

- **Les bandes de limites**, ombrées, pour qu'une dérive vers une limite soit visible avant de devenir une alarme.
- **Les arcs d'éclipse**, car la plupart des comportements de puissance et de thermique ne s'interprètent que par rapport à eux. Une tension de batterie qui baisse pendant 34 minutes et remonte pendant 60 suit simplement l'orbite.
- **Les arcs de contact**, car un trou dans les données hors contact vient de la liaison plutôt que du satellite.

### 11.3.3 Tendances à long terme

Les tendances à long terme réduisent chaque orbite, ou chaque jour, à quelques statistiques et les tracent sur des mois. Une année d'échantillons bruts est illisible, alors que le minimum, la moyenne et le maximum de la tension de batterie à chaque éclipse se lisent d'un coup d'œil.

**Tableau 11.2** — Tendances à long terme envisageables pour EOSAT-1 et ce que chacune révèle.

| Paramètre | Statistique | Révèle |
|---|---|---|
| Tension de batterie en fin d'éclipse ; profondeur de décharge par orbite | Minimum par orbite | Perte de capacité ; charges croissantes |
| Courant du générateur solaire à angle solaire fixe | Moyenne dans une attitude définie | Dégradation du générateur |
| Température de la batterie ; rapport cyclique des réchauffeurs | Moyenne et rapport cyclique par orbite | Vieillissement thermique ; effets saisonniers (angle bêta) |
| Vitesses, courants et températures des roues de réaction | Moyenne et maximum par orbite ; courant à vitesse fixe | Frottement croissant des roulements |
| Moment cinétique accumulé entre deux désaturations | Taux par orbite | Évolution des couples perturbateurs ; performance des magnétocoupleurs |
| Refroidisseur du détecteur : temps pour atteindre la température de prise de vue | Temps par activité de prise de vue | Dégradation du refroidisseur |
| Dérive de l'horloge de bord par rapport à l'UTC | Écart par jour | Vieillissement de l'oscillateur (la dérive nominale d'EOSAT-1 est d'environ 12 parties par million, soit environ 1 s par jour) |
| Estimation de l'iode et température du réservoir | Après chaque arc | Perte d'iode ; performance du propulseur |
| Demi-grand axe | Par jour | Traînée ; activité solaire ; besoin d'une poussée de maintien |
| Effets d'événements singuliers (corrections EDAC, réinitialisations) | Nombre par jour et par emplacement | Environnement radiatif ; santé des mémoires |
| Rejets de télécommandes ; retour de données par passage | Nombre et pourcentage par jour | Problèmes au sol ou de procédure |

Les tendances à long terme ne sont utiles que si l'équipe respecte les règles suivantes.

1. **Comparer ce qui est comparable.** Le courant d'une roue ne signifie rien s'il n'est pas comparé à même vitesse et même température ; le courant du générateur ne signifie rien s'il n'est pas comparé au même angle solaire. Choisissez les conditions dans lesquelles la statistique est calculée, et gardez-les fixes.
2. **Conserver une référence.** Les valeurs mesurées pendant la mise en service (chapitre 15) sont la référence par rapport à laquelle toute tendance ultérieure est lue. Une tendance sans référence montre un changement, mais pas si ce changement est nouveau.
3. **S'attendre aux saisons.** L'angle bêta d'EOSAT-1 varie entre environ 21° et 31° sur une année, et sa fraction d'éclipse entre 0,351 et 0,372 (chapitre 9). Une lente évolution des paramètres thermiques et de puissance qui suit la saison n'est pas une dégradation. Tracez une année entière avant de conclure à une tendance.

### 11.3.4 De la tendance à l'action

Une tendance se traduit en action quand elle prédit le franchissement d'une limite dans un horizon qui compte. L'analyse indique quand le paramètre devrait franchir ses limites jaune et rouge, avec quel niveau de confiance, et quelles sont les options opérationnelles : modifier une procédure (désaturer plus souvent), modifier une limite avec l'accord de l'ingénierie, planifier en conséquence (éviter les prises de vue quand le refroidisseur est lent) ou préparer un basculement sur la redondance. Une tendance qui ne franchit aucune limite pendant des années mérite tout de même sa place dans le compte rendu hebdomadaire si elle évolue, car ses lecteurs peuvent alors planifier.

L'historique des roues de réaction du télescope Kepler, décrit au chapitre 18, §18.5.4, de *Conception concourante d'engins spatiaux*, est l'exemple de référence : un frottement accru sur une roue a été reconnu dans la télémesure de servitude comme une signature de dégradation connue et surveillé de plus près avant la défaillance de la roue, et quand une deuxième roue a ensuite défailli, l'équipe a pu concevoir un nouveau mode d'exploitation.

---

## 11.4 Comptes rendus

Un compte rendu est écrit pour un lecteur qui n'était pas là. Sa première fonction est de lui dire ce qu'il doit décider ou savoir ; la seconde, de lui en donner les preuves.

### 11.4.1 Le rapport de passage

Un rapport de passage consigne un contact. Le modèle d'EOSAT-1 comprend :

- la station, l'AOS, la LOS et la durée ;
- le retour de données : le pourcentage de télémesure attendue effectivement reçue, par type de rapport, avec le plus long trou et la liste des trous ;
- les commandes envoyées et rejetées, et les événements de gravité plus élevée ;
- la liaison au cours du passage : palier de débit commandé et actif, élévation, état de la liaison ;
- ce que le vidage des données enregistrées a rapporté, et ce que la liaison a coûté (archive moins direct).

Le modèle demande aussi à l'opérateur trois phrases qu'aucun outil ne peut écrire : ce que le passage cherchait à accomplir, ce qu'il a accompli et ce que l'équipe de quart suivante doit reprendre. Le modèle l'énonce clairement : un rapport de passage qui ne fait qu'aligner des chiffres est incomplet.

### 11.4.2 Le compte rendu quotidien d'exploitation

Le compte rendu quotidien d'exploitation (DOR) couvre une journée. Sa partie la plus importante est la synthèse en tête, écrite pour les lecteurs qui ne liront rien d'autre : mode du satellite au début et à la fin de la journée, appréciation globale de l'état de santé en un paragraphe, puis les écarts et les décisions à prendre. Le modèle d'EOSAT-1 reprend l'état de charge minimal de la batterie de la journée et l'heure à laquelle il a été atteint, le nombre de passages et le retour de données moyen, le nombre d'événements critiques et le nombre de rejets de commandes. Sous la synthèse viennent les données : complétude de la télémesure par type de rapport, par passage et par orbite ; synthèses puissance, thermique, attitude et charge utile ; commandes et leur vérification ; alarmes et anomalies ; et volume de données produit et descendu.

La section de complétude applique une règle simple pour décider de ce qui constitue un trou : un manque plus long que trois fois l'intervalle attendu d'un rapport. Un rapport de puissance émis chaque seconde qui manque pendant 2 s relève de la gigue ; s'il manque pendant une minute, c'est un trou qui mérite une explication.

### 11.4.3 Comptes rendus hebdomadaires, mensuels et de campagne

Les comptes rendus plus longs résument les tendances, les réalisations par rapport au plan, les anomalies ouvertes et l'état des bilans de consommables (ergol, cycles de batterie, volume de données). C'est là qu'apparaissent les tendances à long terme du §11.3.3, et c'est là que la direction et les clients apprennent si la mission atteint ses objectifs. L'ECSS-E-ST-70C laisse leur fréquence à l'accord avec le client ; une petite mission produit en général un compte rendu hebdomadaire pendant la mise en service et un compte rendu mensuel en exploitation courante.

### 11.4.4 Le rapport d'enquête sur anomalie

Un rapport d'enquête sur anomalie rassemble tout ce qui entoure un événement. Le modèle d'EOSAT-1 prend un instant T0 et une liste de sous-systèmes suspects, et rassemble l'heure qui précède et l'heure qui suit : les courbes des paramètres suspects et des paramètres de contexte (modes de fonctionnement, palier de débit, mode d'attitude), les événements et les actions de surveillance bord qui se sont déclenchés, les commandes envoyées par les opérateurs et la procédure de reprise exécutée. Il puise dans la télémesure enregistrée des quatre mémoires et dans l'archive sol pour les commandes, les alarmes et les événements. Les sections rédigées (identification, observation, diagnostic, action, résultat) suivent les champs de la fiche d'anomalie du §11.6.

### 11.4.5 Hygiène des comptes rendus

- Un compte rendu est un document autonome qui peut être lu sans le système sol, des années plus tard.
- Chaque chiffre qu'il contient indique sa provenance (quelle mémoire, quelle période, quel outil).
- Il est versionné et archivé avec les données qu'il décrit.
- Il est écrit pour être lu : les décisions d'abord, les données ensuite, rien de décoratif.

---

## 11.5 Le journal d'exploitation et les cahiers de bord

### 11.5.1 Le journal d'exploitation

Le journal d'exploitation est l'enregistrement officiel et horodaté de ce que l'équipe d'exploitation a fait et décidé. Il est tenu par chaque poste pendant un quart et par le directeur de vol pour l'ensemble du quart. Le chapitre 5 traite de la discipline de sa tenue en console ; cette section traite de ce qu'il doit contenir et pourquoi.

Une entrée du journal d'exploitation consigne :

- l'heure, en UTC, et, quand elle se rapporte à la télémesure, le temps bord des données ;
- l'auteur de l'entrée et son poste ;
- ce qui s'est passé : une commande envoyée, une procédure commencée ou terminée, une décision GO/NO-GO, une alarme et son acquittement, un compte rendu de station, une anomalie ouverte ;
- pour les décisions : ce qui a été décidé, par qui et sur quelles preuves ;
- les références : la procédure et sa révision, le numéro d'anomalie, le passage.

### 11.5.2 Règles de tenue du journal

- **L'écrire sur le moment.** Une entrée écrite une heure plus tard est un souvenir.
- **Séparer les faits des interprétations.** « Tension de batterie 28,3 V à 04:18:22 temps bord » est un fait. « Probablement le réchauffeur » est une interprétation, et est signalé comme tel.
- **Ne jamais effacer.** Les corrections sont de nouvelles entrées qui renvoient à l'ancienne. Les outils sol d'EOSAT-1 stockent les journaux sous forme d'enregistrements en ajout seul, dans lesquels une modification ou une suppression constitue elle-même un nouvel enregistrement ; l'original demeure. Une enquête a besoin de savoir ce que l'équipe croyait sur le moment, y compris ce qu'elle croyait à tort.
- **Un journal, plusieurs vues.** Les journaux des postes, le journal du directeur de vol, le journal de l'exécuteur de procédures et l'historique des commandes sont alignés en temps dans l'archive, pour qu'un enquêteur puisse les lire ensemble.

### 11.5.3 Passation de consignes et journal de passage

Le journal est le moyen par lequel une équipe de quart dit à la suivante ce qui s'est passé. La fiche de passation de consignes d'EOSAT-1 (NOM-012) exige que le journal de passage soit à jour avant la passation, passe en revue l'état des sous-systèmes, les alarmes et anomalies en attente, les prochains contacts et le plan bord enregistré, et se termine par la signature du journal de passage par le directeur de vol sortant et par le directeur de vol entrant. Le chapitre 5 décrit la passation elle-même.

### 11.5.4 Cahiers personnels

Beaucoup d'opérateurs tiennent aussi des notes personnelles : raisonnements, questions, points à vérifier. Elles sont précieuses pour l'apprentissage et pour la mémoire de l'opérateur, mais tout ce qui compte pour l'équipe de quart suivante ou pour une enquête va dans le journal d'exploitation, qui constitue l'enregistrement. En formation, un cahier personnel dans lequel chaque participant consigne ses décisions et ses réflexions, et que lui seul peut lire, est un outil utile pour le débriefing ; le chapitre 13 en traite.

---

## 11.6 Fiches d'anomalie, tickets et commissions d'examen

### 11.6.1 Ce qui constitue une anomalie

Une anomalie est tout comportement du satellite ou du segment sol qui diffère de ce qui était attendu : une alarme, un rapport d'événement inattendu, une commande refusée, une tendance hors de sa prédiction, une panne de station. Toute anomalie n'est pas un défaut. Une commande refusée peut être une erreur de procédure ; une tendance inattendue peut être une saison. Mais toute anomalie est consignée, car la configuration d'ensemble des anomalies est souvent plus instructive que n'importe laquelle d'entre elles.

L'ECSS-E-ST-70C exige que les anomalies du segment spatial et du segment sol soient consignées formellement dans une fiche d'anomalie d'exploitation, conservées pendant toute la vie de la mission et suivies jusqu'à leur clôture. L'annexe H de la norme en définit le contenu. Le chapitre 17 traite de la méthode de traitement d'une anomalie en temps réel ; cette section traite de l'enregistrement.

### 11.6.2 Le ticket d'anomalie

La plupart des équipes tiennent leurs fiches d'anomalie sous forme de tickets dans un système de suivi, de sorte que chacune a un numéro, un responsable, un état et un historique. Le tableau 11.3 complète les champs du chapitre 18, §18.5.3, de *Conception concourante d'engins spatiaux* par les liens opérationnels qui rendent un ticket utile pour une enquête.

**Tableau 11.3** — Champs d'un ticket d'anomalie d'exploitation (ensemble recommandé par ce livre).

| Champ | Contenu |
|---|---|
| Identifiant | Permanent, jamais réutilisé (par exemple ANO-2027-031) |
| Titre | Une ligne, qui décrit le symptôme plutôt que la cause présumée |
| Détection | UTC et temps bord ; par qui ou par quoi (opérateur, surveillance bord, revue après passage, analyse de tendance) |
| Gravité | Vert, jaune, orange ou rouge (chapitre 17), et qui l'a attribuée |
| Éléments concernés | Sous-systèmes, équipements, éléments sol |
| Observation | Ce qui a été vu : valeurs, événements, courbes (avec références d'archive) |
| Action immédiate | Ce qui a été fait pour la mise en sécurité, avec quelle fiche, à quelle révision |
| Fenêtre de données | La période et les sources de données qui couvrent l'événement (pour le rapport d'enquête) |
| Diagnostic | Hypothèses, essais et, une fois trouvée, la cause première |
| Action corrective | Ce qui sera modifié : procédure, limite, paramètre de bord, logiciel, formation, conception ; chaque point avec un responsable et une échéance |
| Vérification | Comment l'efficacité de l'action corrective a été démontrée |
| Liens | Entrées de journal, journaux de l'exécuteur, demandes de modification, anomalies liées ou récurrentes, retour d'expérience |
| État et historique | Chaque changement d'état, avec la date et son auteur |

### 11.6.3 Le cycle de vie d'un ticket

<!-- FIG: Anomaly ticket lifecycle as a state diagram. States: DETECTED → OPEN (ticket raised, severity set) → SAFE (make-safe action confirmed) → INVESTIGATING → ROOT CAUSE IDENTIFIED (or ROOT CAUSE UNKNOWN, accepted by ARB) → CORRECTIVE ACTION (change requests to procedures/limits/software/training) → VERIFIED → CLOSED. Side paths: DUPLICATE/LINKED (merged into an existing ticket); RECURRED (reopened, linked to the earlier ticket); ARB REVIEW gate between INVESTIGATING and CLOSED for orange/red. Lessons-learned output from CLOSED. Data source: generic, consistent with ECSS-E-ST-70C §5.8.2.3–5.8.2.4 and Annex H; house style. -->

![Figure 11.2](figures/out/fig_b2_11_2_anomaly_ticket.png)

**Figure 11.2** — Le cycle de vie d'un ticket d'anomalie. Un ticket est ouvert à la détection, passe par la mise en sécurité, l'enquête et la cause première jusqu'à l'action corrective et à la vérification, et n'est clos que lorsque l'efficacité de l'action corrective est démontrée. Les anomalies graves passent devant une commission d'examen des anomalies avant la clôture ; une récurrence rouvre le ticket antérieur et s'y rattache ; la clôture produit un retour d'expérience.

Les deux derniers états sont ceux qui pèsent le plus. Un ticket reste ouvert après la reprise du satellite, et il n'est clos que quand l'action corrective a été mise en œuvre et vérifiée, ou quand la commission d'examen des anomalies a formellement accepté qu'aucune action n'est nécessaire. Une mission qui clôt ses tickets à la reprise rencontrera de nouveau la même anomalie.

### 11.6.4 Commissions d'examen

L'ECSS-E-ST-70C exige qu'une commission d'examen des anomalies (ARB) examine les anomalies du segment spatial et convienne des mesures correctives. Elle peut comprendre des experts du fournisseur du satellite aussi bien que l'équipe d'exploitation, et elle assume aussi les fonctions de la commission d'examen des non-conformités définie par l'ECSS-Q-ST-10-09. Dans une petite mission, la commission peut se réduire à trois personnes qui se réunissent chaque semaine, à condition qu'elle existe, qu'elle voie chaque anomalie orange et rouge et un échantillon des autres, et qu'elle consigne ses décisions sur le ticket.

La commission répond à quatre questions pour chaque anomalie qui lui est soumise : la cause première est-elle connue, ou « inconnue » est-elle acceptable ? L'action corrective est-elle suffisante, et introduit-elle un nouveau risque ? L'anomalie concerne-t-elle d'autres satellites ou de futures missions ? Le ticket peut-il être clos ?

*[Source : ECSS-E-ST-70C §5.8.2.3 (commission d'examen des anomalies) et §5.8.2.4 (fiche d'anomalie d'exploitation, annexe H) ; ECSS-Q-ST-10-09C Rev.1 (système de maîtrise des non-conformités)]*

### 11.6.5 Anomalies récurrentes

Les anomalies récurrentes sont des tendances à part entière. Un décompte hebdomadaire des anomalies par sous-système et par catégorie de cause (satellite, sol, procédure, facteur humain) montre où l'exploitation est fragile. Une hausse du nombre d'anomalies dues aux procédures après une mise à jour logicielle, par exemple, indique que le jeu de procédures n'a pas été entièrement revalidé (chapitre 7, §7.5.4). Une anomalie du segment sol qui réapparaît à la même station toutes les quelques semaines relève plus probablement d'un problème de réservation que d'une série de coïncidences.

---

## 11.7 Retour d'expérience

### 11.7.1 De l'anomalie à la modification

Un enseignement n'est tiré que lorsque quelque chose change grâce à lui. À chaque anomalie close, constat de répétition ou incident évité de justesse, on pose une question : qu'est-ce qui empêcherait que cela se reproduise ? Les réponses sont des modifications des procédures (chapitre 7), des limites de surveillance bord ou des règles événement-action (chapitre 17 et annexe B), des plans et des règles de planification (chapitre 8), de la formation (chapitre 13), du segment sol ou, pour la mission suivante, de la conception. Chaque modification a un responsable et une échéance, et elle est suivie jusqu'à son achèvement par le processus normal de modification.

Les cas de SOHO et de Mars Global Surveyor, au chapitre 7, §7.6.5, montrent le coût des enseignements non appliqués : les deux enquêtes ont relevé des faiblesses de procédure que l'expérience antérieure aurait pu révéler, et toutes deux ont formulé des recommandations sur la revue des modifications des séquences de commandes et des données enregistrées avant leur envoi.

### 11.7.2 Bases de retour d'expérience

Les grandes organisations conservent leurs enseignements dans des bases de données pour que d'autres projets puissent les retrouver. Le Lessons Learned Information System (LLIS) de la NASA en est l'exemple le plus connu et il est accessible au public ; le jeu de données public de ses enseignements validés couvre la période de 1970 à 2013. Chaque enseignement décrit l'événement qui l'a suscité et recommande des modifications des pratiques.

Une base de données ne suffit pas à faire apprendre une organisation. L'Office of Inspector General de la NASA a examiné le LLIS en 2012 et l'a trouvé sous-utilisé : peu de chefs de projet le consultaient, la plupart des centres y contribuaient peu, et la politique s'était assouplie, passant d'une exigence d'enseignements tout au long de la vie d'un projet à une exigence limitée à sa clôture. Le rapport s'interrogeait sur l'efficacité du système, tel qu'il était structuré, comme outil de partage des enseignements. Ce constat n'est pas propre à la NASA. Les enseignements sont le plus souvent retenus quand ils sont rattachés à quelque chose que les gens utilisent déjà : une révision de procédure, un point de liste de contrôle, un scénario de formation, une question de revue.

*[Source : NASA Office of Inspector General, Review of NASA's Lessons Learned Information System, IG-12-012, 6 March 2012]*
*[URL : https://www.oversight.gov/sites/default/files/oig-reports/IG-12-012.pdf]*

### 11.7.3 Pratique pour une petite équipe

Une petite mission peut se passer de base de données si elle garde les habitudes suivantes :

1. Chaque ticket d'anomalie clos comporte un champ « enseignement », même si l'enseignement est « aucun ».
2. Chaque enseignement devient une demande de modification ou est explicitement rejeté, avec une justification.
3. Les enseignements sont passés en revue à chaque revue d'aptitude de phase (chapitre 12) et avant chaque répétition (chapitre 13).
4. À la fin de la mission, les enseignements sont rédigés pour l'équipe suivante et pour l'équipe de conception du satellite suivant. Le chapitre 18 de *Conception concourante d'engins spatiaux* boucle la boucle de l'exploitation vers la conception.

---

## Synthèse

| Thème | À retenir |
|---|---|
| Pourquoi des enregistrements | Preuve, tendances, responsabilité ; l'ECSS-E-ST-70C exige des archives, une analyse des tendances, des comptes rendus périodiques et des fiches d'anomalie suivies jusqu'à la clôture |
| Deux voies | La télémesure temps réel subit des pertes ; la télémesure enregistrée comble les vides ; l'archive conserve les deux et dédoublonne |
| Mémoires d'EOSAT-1 | Servitude : 18 000 paquets, circulaire ; événements 2000, scientifique 10 000, alarmes 500, linéaires ; les images descendent par transfert de grands volumes avec somme de contrôle |
| Durée de mémoire | Avec les onze rapports de servitude activés, la mémoire de servitude contient environ 2,2 h (1,4 orbite) ; vider au moins aussi souvent |
| Récupération | Un vidage hors passage vide la mémoire et perd les données ; augmenter d'abord le débit ; « archive moins direct » mesure ce que la liaison a coûté |
| Temps | Analyser en temps bord converti en UTC, jamais d'après l'heure de réception ou celle des fichiers |
| Tendances | À court terme avec superposition des limites, des éclipses et des contacts ; à long terme sous forme de statistiques par orbite par rapport à une référence de mise en service ; s'attendre aux saisons |
| Comptes rendus | Rapport de passage, DOR, comptes rendus périodiques, rapport d'enquête sur anomalie ; décisions d'abord, données ensuite ; autonomes et sourcés |
| Journal d'exploitation | Écrit sur le moment ; faits séparés des interprétations ; jamais effacé ; aligné sur les journaux de l'exécuteur et l'historique des commandes |
| Tickets d'anomalie | Identifiant permanent ; mise en sécurité, enquête, cause première, action corrective, vérification, clôture ; ARB pour les anomalies graves ; suivi des récurrences |
| Retour d'expérience | Un enseignement n'est tiré que si quelque chose change ; les bases de données aident moins que le rattachement des enseignements aux procédures, listes de contrôle, formations et revues |

---

## Exercices

1. **Durée de mémoire.** EOSAT-1 a activé son rapport de puissance (toutes les 1 s), son rapport d'attitude (toutes les 4 s) et son rapport de plateforme (toutes les 8 s), et rien d'autre. Combien de temps sa mémoire de servitude de 18 000 paquets couvre-t-elle ? Si un épisode de mode survie empêche les vidages pendant 6 heures, quelle part d'historique est perdue, et laquelle ?

2. **Calage du vidage.** Un vidage daté de la télémesure de servitude est programmé au milieu prédit d'un passage à Troll. Une manœuvre effectuée la veille a décalé le passage de 40 s, et le vidage de la mémoire au débit de routine dure 4 minutes. Des données seront-elles perdues ? Décrivez deux modifications du processus de planification qui l'éviteraient.

3. **Mémoire linéaire.** La mémoire des événements d'EOSAT-1 se remplit pendant un week-end au cours duquel un défaut intermittent lève un événement toutes les 90 s. Combien de temps faut-il pour qu'elle soit pleine, en partant vide ? Quels événements l'équipe verra-t-elle le lundi, et lesquels seront perdus ? Proposez une modification de la configuration de bord ou du plan d'exploitation.

4. **Conception d'une tendance.** Concevez une tendance à long terme qui détecterait l'augmentation du frottement d'une des roues de réaction d'EOSAT-1. Indiquez les paramètres, la statistique, les conditions dans lesquelles elle est calculée, la référence, et le seuil à partir duquel vous ouvririez un ticket d'anomalie.

5. **Saison ou dégradation ?** En trois mois, la température moyenne de la batterie d'EOSAT-1 par orbite a augmenté de 1,5 °C. Décrivez l'analyse que vous feriez pour décider s'il s'agit d'un effet saisonnier ou d'une dégradation, et les données dont vous auriez besoin.

6. **Rapport de passage.** Rédigez le texte de l'opérateur (trois phrases) et les chiffres clés d'un passage dont le début s'est déroulé normalement, dont le vidage d'une image s'est arrêté à 70 % quand la marge de liaison est tombée sous 2 dB, et au cours duquel deux commandes ont été rejetées à cause d'un argument erroné.

7. **Synthèse du DOR.** Rédigez la synthèse d'un compte rendu quotidien d'exploitation pour une journée où EOSAT-1 a exécuté son plan type, où une acquisition d'image a été refusée parce que le détecteur n'a pas atteint à temps sa température de prise de vue, et où l'état de charge minimal a été de 84 %.

8. **Entrées de journal.** Réécrivez les entrées de journal suivantes au niveau d'exigence du §11.5 : (a) « EPS bizarre, vérifié, OK maintenant » ; (b) « Envoyé la réinitialisation » ; (c) « Tension batterie basse en éclipse – sans doute réchauffeur bloqué allumé – à voir plus tard ».

9. **Cycle de vie d'un ticket.** Une acquisition d'image échoue trois fois en une semaine, chaque fois parce que la prise de vue est refusée faute d'avoir atteint le pointage fin. Faites passer l'anomalie par le cycle de vie de la figure 11.2, en proposant une cause première plausible, une action corrective et une vérification, et indiquez à quel moment le ticket peut être clos.

10. **Retour d'expérience.** Lisez le rapport de 2012 de l'OIG de la NASA sur le LLIS (référence 4). Proposez trois pratiques pour une équipe d'exploitation CubeSat de cinq personnes qui éviteraient les problèmes relevés par le rapport.

---

## Références

1. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 31 July 2008, Table 5-14, articles 5.8.2.3 et 5.8.2.4, et annexe H. [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
2. ECSS, *Space product assurance — Nonconformance control system* (ECSS-Q-ST-10-09C Rev.1), ECSS Secretariat, ESA-ESTEC, 1 March 2018. [https://ecss.nl/standard/24183](https://ecss.nl/standard/24183)
3. ECSS, *Space engineering — Telemetry and telecommand packet utilization* (ECSS-E-ST-70-41C), ECSS Secretariat, ESA-ESTEC, 15 April 2016, service 15. [https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/](https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/)
4. NASA Office of Inspector General, *Review of NASA's Lessons Learned Information System* (Report IG-12-012), NASA, 6 March 2012. [https://www.oversight.gov/sites/default/files/oig-reports/IG-12-012.pdf](https://www.oversight.gov/sites/default/files/oig-reports/IG-12-012.pdf)
5. NASA, *NASA Engineering Network Lessons Learned* (jeu de données public du Lessons Learned Information System), notice du catalogue data.gov ; système à l'adresse https://llis.nasa.gov/ (consulté en novembre 2026). [https://catalog-beta.data.gov/dataset/nasa-engineering-network-lessons-learned](https://catalog-beta.data.gov/dataset/nasa-engineering-network-lessons-learned)
6. Newland, F., *Concurrent Spacecraft Design*, open textbook (CC BY 4.0), 2027, chapitre 18.
