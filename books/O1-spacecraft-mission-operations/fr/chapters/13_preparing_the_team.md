# Chapitre 13 — Préparer l'équipe : validation, formation et campagnes de simulations

> **Lectures préalables conseillées.** ECSS-E-ST-70C (Ground systems and operations), articles 5.4 (validation des données d'exploitation de la mission), 5.5 (constitution et formation des équipes d'exploitation), 5.6 (validation opérationnelle) et 5.7 (gestion de configuration opérationnelle) ; NASA Goddard GSFC-STD-1000 Rev. I (« GOLD Rules »), règles 1.08, 1.43, 3.05, 3.10, 3.11 et 3.14. Ce chapitre s'appuie sur la validation des procédures du chapitre 7, §7.5, sur la revue d'aptitude opérationnelle du chapitre 12, §12.3.2, et sur la vérification et la validation du chapitre 14 de *Conception concourante d'engins spatiaux*. Le déroulé de conception du chapitre 19 de ce livre répète l'exploitation pour améliorer une conception ; ce chapitre prépare une équipe à en faire voler une.

Aucun membre d'une équipe de LEOP n'a déjà fait voler le satellite. Le satellite n'a jamais été en orbite, les procédures n'y ont jamais été exécutées et l'équipe n'a peut-être jamais travaillé ensemble sous pression. Tout ce qu'une équipe peut savoir de son premier passage, elle doit l'apprendre avant, au sol. Ce chapitre décrit les trois préparations qui rendent une équipe prête, en tant qu'activité d'exploitation et non en tant qu'exercice de classe : la validation des produits d'exploitation par rapport à des modèles représentatifs du satellite, la formation et la certification de chaque contrôleur pour un poste, et la campagne de simulations au cours de laquelle toute l'équipe fait voler la mission, en nominal et en panne, avant d'être autorisée à la faire voler pour de bon. Les preuves que produisent ces préparations sont ce qu'examine la revue d'aptitude opérationnelle.

## Objectifs d'apprentissage

À la fin de ce chapitre, vous serez capable de :

1. Distinguer la validation des produits d'exploitation, la formation des personnes et la validation opérationnelle de l'ensemble du système, et nommer les preuves que produit chacune
2. Concevoir un parcours de formation et de certification par poste pour une petite équipe d'exploitation, y compris le maintien des compétences et la recertification
3. Planifier une campagne de simulations qui exerce au moins une fois chaque fiche de LEOP, chaque fiche critique et chaque fiche de contingence, et justifier le nombre et le type des simulations
4. Expliquer le rôle de l'officier de simulation et la séparation entre la vérité et la télémesure dans une simulation
5. Transformer les constats de simulation en modifications suivies des procédures, des plans, de la protection contre les pannes et de la formation

---

## 13.1 Trois sortes d'aptitude

L'ECSS-E-ST-70C distingue, dans la préparation de l'exploitation, des activités qu'une petite équipe a tendance à mener ensemble, et il vaut la peine de les garder séparées car chacune répond à une question différente (tableau 13.1).

**Tableau 13.1** — Les trois préparations à l'exploitation, la question à laquelle répond chacune, et ses preuves. Les numéros d'article sont ceux de l'ECSS-E-ST-70C.

| Préparation | Question | Ce qui est testé | Preuves | ECSS-E-ST-70C |
|---|---|---|---|---|
| Validation des produits d'exploitation | La base de données, les procédures, les synoptiques et les produits de dynamique du vol sont-ils corrects pour ce satellite ? | Les produits, par rapport à des modèles représentatifs du satellite | Enregistrements de validation par produit, rattachés à une configuration | 5.4 |
| Formation et certification | Chaque personne sait-elle faire son travail à son poste ? | Les personnes | Plan de formation ; dossiers de formation ; certification par poste | 5.5 |
| Validation opérationnelle | Les personnes, les produits et le segment sol fonctionnent-ils ensemble, dans un contexte opérationnel réaliste ? | L'ensemble du système d'exploitation | Rapports de simulation et de répétition ; liste des points ouverts | 5.6 |

*[Source : ECSS-E-ST-70C articles 5.4.2, 5.5.2, 5.6.2]*

L'ordre compte. Se former sur des procédures non validées enseigne de mauvaises pratiques ; mener une campagne de simulations avec des personnes non formées ne teste que leur capacité à apprendre sous pression. En pratique, les trois se chevauchent (les premières simulations révèlent des erreurs de procédure, et les procédures sont validées en partie en les exécutant en simulation), mais chacune a besoin de son propre enregistrement.

---

## 13.2 Valider les produits d'exploitation

### 13.2.1 Ce qui est validé, et par rapport à quoi

Les produits d'exploitation sont tout ce avec quoi l'équipe vole : la base de données de mission (chaque paramètre de télémesure avec son étalonnage et ses limites, chaque télécommande avec ses paramètres et sa vérification), les procédures et les fiches, les synoptiques, les procédures de contrôle bord et les séquences datées, les produits de dynamique du vol, les règles de planification et la configuration de la protection contre les pannes de bord que le sol doit connaître.

L'ECSS-E-ST-70C demande que ces produits soient validés avec des outils d'essai représentatifs de la conception du segment spatial, et note que le principal outil d'essai est un simulateur opérationnel. La validation sur le satellite de vol lui-même, pendant l'intégration, en est la forme la plus forte : les agences appellent ces essais des essais de validation système, au cours desquels l'équipe d'exploitation envoie ses propres procédures depuis le centre de contrôle vers le satellite au sol.

*[Source : ECSS-E-ST-70C article 5.4.2 b et sa note]*

Le chapitre 7, §7.5, décrit les niveaux de validation des procédures, de la vérification sur table à la répétition, ainsi que l'enregistrement de validation. Cette section y ajoute la vision système : les produits doivent être validés *ensemble*. Une procédure correcte par rapport à la base de données reste fausse si le synoptique qu'elle cite n'affiche pas le paramètre qu'elle vérifie, ou si la règle de planification qui la programme la place en éclipse.

### 13.2.2 Essais de bout en bout

Un essai de bout en bout prouve que toute la chaîne fonctionne : une télécommande composée à une console, envoyée par une station, exécutée par le satellite (ou par un modèle représentatif du vol) et suivie d'une télémesure qui atteint la console, l'archive et les outils de tendance. Les règles de conception de NASA Goddard demandent des essais système de bout en bout dans la configuration de vol finale, depuis l'entrée de l'instrument jusqu'au système sol de commande et de télémesure en passant par le satellite, ainsi qu'une démonstration avant le vol des chargements de logiciel depuis le centre de contrôle vers le satellite pour tout logiciel susceptible, de façon réaliste, d'être modifié en vol.

*[Source : GSFC-STD-1000 Rev. I, règles 1.08 et 1.43]*

Pour une petite mission, l'essai de bout en bout est souvent la première rencontre entre la station, le système de contrôle de mission et le satellite. Il révèle les défauts qu'aucun essai isolé ne peut trouver : une fréquence saisie avec un mauvais décalage, un champ de base de données dont l'ordre des octets diffère de celui du logiciel de vol, un rapport que l'archive rejette parce qu'il n'a jamais été déclaré. Ces défauts coûtent peu à corriger au sol et très cher en orbite.

### 13.2.3 La validation pour EOSAT-1

Les produits d'EOSAT-1 sont validés sur le simulateur ouvert, qui joue le rôle de simulateur opérationnel : il utilise la même base de données et le même acheminement des commandes du logiciel de vol que ceux qu'attend le système de contrôle de mission, et les fiches y sont exécutées de bout en bout. Le chapitre 7, §7.5.3, décrit les contrôles automatiques et les déroulements.

Une équipe qui utilise un simulateur dans ce rôle doit être honnête sur ce qu'elle a validé. Une procédure exécutée sur un simulateur est validée par rapport au modèle du satellite que contient le simulateur, et ce modèle ne vaut que ce que valent les informations qu'on y a mises. Trois éléments en particulier ne peuvent pas être validés sur un simulateur logiciel seul :

- **La liaison radio.** Le simulateur modélise le bilan de liaison, mais pas le pointage réel de la station, le Doppler réel ni l'environnement réel de brouillage. Seul un essai de bout en bout avec la station réelle, et en définitive le premier passage, valide ces éléments.
- **Le comportement thermique et électrique sur de longues durées.** Les modèles sont calés sur l'analyse. La mise en service (chapitre 15) mesure les valeurs réelles, qui remplacent les prédictions comme références.
- **Le comportement d'un équipement en dehors de sa fiche technique.** Le frottement réel d'une roue, l'aveuglement réel d'un senseur stellaire, le temps de stabilisation réel d'un refroidisseur s'apprennent en orbite.

Le simulateur reste le bon outil, à condition que l'équipe consigne, pour chaque fiche, ce par rapport à quoi elle a été validée, et planifie la première exécution en orbite de chaque fiche comme dernière étape de sa validation.

---

## 13.3 Formation et certification

### 13.3.1 Ce que demande la norme

L'ECSS-E-ST-70C demande que les équipes d'exploitation soient affectées et formées de façon à connaître la mission ; que la formation soit décrite dans un plan de formation à l'exploitation ; qu'elle comprenne une formation théorique et pratique, simulations réalistes comprises ; et que des dossiers de formation soient tenus pour chaque membre de l'équipe. Elle demande aussi que les nouveaux membres de l'équipe, arrivés après le début de l'exploitation, suivent une formation formelle et des exercices opérationnels dans un environnement d'essai avant de travailler en autonomie. La validation opérationnelle démontre ensuite, entre autres, que tout le personnel d'exploitation et de maintenance est qualifié.

*[Source : ECSS-E-ST-70C articles 5.5.2 c–f, 5.6.2 a, 5.7.2 f]*

La norme ne prescrit pas de dispositif de certification. Les agences et les opérateurs définissent le leur. Le dispositif ci-dessous est à la portée d'une petite équipe.

### 13.3.2 Un parcours par poste

La formation est organisée par poste, car un contrôleur est certifié pour tenir une console donnée plutôt que pour « connaître le satellite » en général. Le tableau 13.2 présente un parcours en six étapes pour les sept consoles d'EOSAT-1.

**Tableau 13.2** — Parcours de formation et de certification par poste pour un contrôleur d'EOSAT-1. À titre d'illustration ; chaque mission fixe son propre contenu et ses propres durées.

| Étape | Contenu | Méthode | Test de sortie |
|---|---|---|---|
| 1. Connaissance de la mission | Objectifs de la mission, orbite et contacts, modes du satellite, sous-système du poste vu par l'opérateur, tableau des phases | Lecture (chapitres 2, 3 et 12), présentations par l'équipe de conception | Contrôle écrit ou oral sur les questions propres au poste |
| 2. Outils | Synoptiques, limites et alarmes du poste dans le système de contrôle de mission ; pile de commandes ; outils d'archive et de tendance ; boucles vocales | Séances pratiques sur le simulateur | Trouver, tracer et expliquer n'importe quel paramètre du poste dans un temps imparti |
| 3. Procédures | Chaque fiche que le poste dirige ou soutient : lecture, déroulé pas à pas, puis exécution seul sur le simulateur | Travail personnel, déroulés avec un contrôleur certifié, séances partielles sur simulateur | Exécuter sans erreur chaque fiche nominale du poste ; énoncer le déclencheur de chaque fiche de contingence |
| 4. Simulations intégrées | Simulations en équipe complète avec injection de pannes (§13.4) | La campagne de simulations | Prestation satisfaisante dans un nombre fixé de simulations, appréciée par le directeur de vol et l'officier de simulation |
| 5. Certification | Validation formelle pour le poste | Examen du dossier par un contrôleur certifié du poste et par le directeur de vol | Certification inscrite au dossier de formation |
| 6. Maintien des compétences | Simulations de remise à niveau ; recertification après des modifications ou une longue absence | Simulations programmées ; présentations des modifications | Relevé de participation ; nouveau test si les fiches du poste ont changé |

C'est à l'étape 3 que le format des fiches porte ses fruits. Un contrôleur qui a exécuté sur le simulateur toutes les fiches de son poste les a aussi toutes vérifiées : formation et validation se renforcent mutuellement, et la question d'un stagiaire (« pourquoi attend-on 30 s ici ? ») est souvent le premier signe qu'une fiche manque de clarté.

### 13.3.3 Ce que certifie la certification

Une certification est une déclaration selon laquelle une personne nommément désignée sait faire des choses nommément désignées à une console nommément désignée. Mettre cette déclaration par écrit la rend vérifiable. Le tableau 13.3 en donne un exemple pour la console Puissance et thermique d'EOSAT-1.

**Tableau 13.3** — Exemple de critères de certification pour la console Puissance et thermique. Chaque ligne est démontrée en simulation ou par examen oral.

| N° | Le contrôleur sait… |
|---|---|
| 1 | Énoncer dans l'ordre l'échelle de protection du bus (indicateur de sous-tension et début du délestage à 28,4 V, mode survie de l'EPS à 27,7 V, mode survie du contrôle d'attitude à 26,1 V) et ce que supprime chaque échelon |
| 2 | Prédire l'état de charge en sortie d'éclipse à partir de la valeur d'entrée, de la charge et de la durée de l'éclipse (chapitre 16, §16.3.5), et reconnaître une erreur de prédiction supérieure à quelques pour cent |
| 3 | Exécuter sans erreur les fiches puissance et thermique de la mise en service (COM-001, COM-002) et de l'exploitation courante (NOM-010) |
| 4 | Reconnaître les déclencheurs des fiches de sous-tension, de mode survie de l'EPS, de surintensité, de batterie et de générateur solaire, et lancer le premier appel sur la boucle sous la forme normalisée (chapitre 5, §5.6) |
| 5 | Expliquer au directeur de vol, en une phrase, le coût en puissance d'une demande d'un autre poste (une prise de vue, un vidage à haut débit, un préchauffage du lit catalytique) |
| 6 | Passer la console à son successeur à l'aide de la fiche de passation (chapitre 5, §5.8), anomalies ouvertes et prochaine éclipse comprises |

*[Source : simulation.yaml eps.bus_protection ; procedure_index.yaml]*

Deux caractéristiques du tableau valent pour tous les postes. Il teste les décisions aussi bien que les actions (lignes 2 et 5), car la plupart des erreurs en console sont des erreurs de jugement plutôt que de frappe. Il inclut aussi les interfaces humaines (l'appel sur la boucle et la passation), car un contrôleur incapable de transmettre l'information n'est pas prêt, quelles que soient ses connaissances.

### 13.3.4 Maintien des compétences et recertification

Les compétences s'émoussent : un contrôleur certifié avant la LEOP, qui revoit la fiche de manœuvre huit mois plus tard, pendant une conjonction, n'est plus à jour sur cette fiche. Une équipe reste à jour en respectant les règles suivantes :

- **Se remettre à niveau avant les événements critiques rares.** Une campagne de manœuvres, un chargement de logiciel ou le retrait de service en fin de vie est précédé d'une simulation de l'opération, avec les personnes qui l'exécuteront.
- **Reformer à chaque modification.** Quand une fiche, une limite ou une règle de protection contre les pannes change, toutes les personnes qui l'utilisent en sont informées et, pour une modification importante, exécutent la nouvelle version sur le simulateur avant de l'utiliser (chapitre 7, §7.6).
- **Former les nouveaux venus au même niveau.** Un contrôleur qui arrive en exploitation courante suit le même parcours, avec des simulations intégrées programmées pour lui, avant de travailler en autonomie.

### 13.3.5 Les petites équipes

Une équipe universitaire de cinq personnes ne peut pas former deux contrôleurs par console pour sept consoles, mais elle peut faire ce qui suit.

- **Certifier chaque personne pour plusieurs fonctions.** Chaque personne est certifiée pour deux ou trois postes, et le tableau de service de la LEOP est construit de sorte que chaque console soit couverte par au moins deux personnes certifiées sur l'ensemble des quarts (chapitre 12, tableau 12.4, ligne 4). Les règles de regroupement des postes du chapitre 4, §4.6, s'appliquent aussi à la certification : certifier les regroupements qui seront effectivement pratiqués en vol.
- **Faire du directeur de vol un rôle appris.** Dans une petite équipe, le directeur de vol est souvent l'ingénieur le plus expérimenté, et la tentation est de croire que ce rôle va de soi, alors que mener un tour de table, ordonner une attente, écouter sans commander et garder l'œil sur l'heure sont des comportements qui s'apprennent (chapitre 5, §5.7).
- **Tenir un cahier personnel pendant la formation.** Chaque stagiaire consigne ses décisions, ses questions et ses réflexions après chaque simulation, pour son propre usage. Ce cahier est distinct du journal d'exploitation (chapitre 11, §11.5.4) et personne d'autre ne le lit ; le stagiaire peut donc y noter ce qu'il ne comprend pas encore.

---

## 13.4 Campagnes de simulations

### 13.4.1 Pourquoi les agences simulent

Une campagne de simulations est une série d'exercices en temps réel au cours desquels l'équipe d'exploitation fait voler la mission depuis sa propre salle de contrôle, à ses propres consoles, avec ses propres procédures, face à un simulateur qui joue le satellite et les stations sol, tandis qu'une équipe distincte injecte des pannes. C'est la seule préparation qui teste ensemble, dans un contexte réaliste, les personnes, les produits et le segment sol, et c'est ce que l'ECSS-E-ST-70C entend par validation opérationnelle : des simulations et des répétitions au cours desquelles les équipes d'exploitation exécutent des scénarios nominaux et de contingence.

*[Source : ECSS-E-ST-70C article 5.6.2 b]*

Les agences y consacrent des moyens considérables. Le centre d'opérations de l'ESA décrit des campagnes de plusieurs dizaines de scénarios en temps réel avant chaque lancement ou opération critique, et ses ingénieurs évoquent parfois 15 simulations avant un lancement réel. La campagne a deux objectifs faciles à confondre. Le premier est de former l'équipe aux pannes qui pourraient survenir : le responsable des opérations de mission de l'ESA a déclaré que « 95 % de ce que nous exerçons ne servira jamais », et que la valeur d'une équipe entraînée se révèle quand survient la crise rare. Le second est de tester le plan lui-même. Un ancien directeur de vol de la NASA, décrivant les simulations de la navette, dit que la question est de savoir si le plan est bon, autant que de voir comment l'équipe répond aux pannes. Une simulation qui se termine par « nous avons rétabli la situation, mais la fiche était fausse » a rempli son rôle.

*[Source : ESA, « Is this the real launch, or is this just fantasy ? », 26 November 2020 ; W. Hale, NASA blog, 16 February 2010]*

### 13.4.2 Types de simulations

Les simulations diffèrent par ce qu'elles couvrent et par leur difficulté. Les règles de conception de NASA Goddard énumèrent les types auxquels une équipe d'exploitation en vol doit participer avant le lancement, avec des nombres minimaux par classe de mission. Le tableau 13.4 les reformule dans les termes de ce livre pour la classe de mission la plus basse, celle à laquelle un CubeSat universitaire ressemble le plus.

**Tableau 13.4** — Types de simulations avant lancement, d'après le tableau 3.10 de la GSFC-STD-1000 Rev. I, avec le minimum qui y est indiqué pour la classe de mission la plus basse (classe D) et les fiches d'EOSAT-1 que chacune exercerait.

| Type | Ce qu'il couvre | Minimum pour la classe D | Fiches d'EOSAT-1 exercées |
|---|---|---|---|
| Essai de bout en bout | La chaîne complète de commande et de télémesure, du centre de contrôle au satellite | 3 | LEOP-001 (première commande), NOM-001, NOM-003 |
| Journée type | Une journée complète d'exploitation courante, l'une centrée sur le satellite et l'autre sur l'instrument | 1 de chaque | NOM-001 à NOM-012 |
| LEOP | De la séparation à la fin de la LEOP, en temps réel | 2 | LEOP-001 à LEOP-007 |
| Opérations critiques | Chaque opération critique prévue (par exemple un déploiement, la première poussée) | Chacune au moins une fois | LEOP-004, COM-010, NOM-006, NOM-013 |
| Opérations de contingence | Chaque opération de contingence ou critique en situation de panne | Chacune au moins une fois | Les fiches CTG et EMG, regroupées en scénarios |
| Exploitation du système de vol | Heures d'exploitation du système de vol avec le satellite pendant l'intégration | 200 heures | Toutes |

*[Source : GSFC-STD-1000 Rev. I, règle 3.10 et tableau 3.10 ; les classes supérieures exigent davantage de chaque type, et deux simulations de chaque opération critique et de contingence, dont une en LEOP]*

Les mêmes règles recommandent un essai long, ininterrompu et sans panne du logiciel de vol et du système sol intégrés, à l'aide de scénarios de journée type représentatifs du vol : 36 heures au minimum pour la classe la plus basse. Son objectif diffère de celui d'une simulation : il prouve que le système fonctionne pendant un jour et demi sans un défaut que personne n'a injecté.

*[Source : GSFC-STD-1000 Rev. I, règle 3.11]*

### 13.4.3 L'équipe de simulation

Une simulation demande deux équipes. L'équipe d'exploitation est à ses consoles et ne voit que la télémesure, exactement comme en vol. L'équipe de simulation (à l'ESA, un petit groupe d'officiers de simulation ; à la NASA, un superviseur de simulation et l'équipe de simulation) est installée à part, voit la vérité et décide de ce qui tombe en panne et quand. Le chapitre 4, §4.2.6, décrit la salle.

La séparation entre la vérité et la télémesure est le cœur de la méthode. L'officier de simulation sait que l'élément de batterie est défaillant ; le contrôleur Puissance et thermique voit une tension de batterie un peu basse pour l'état de charge, et doit trouver le reste. Une simulation dans laquelle l'équipe d'exploitation peut voir la panne injectée, ou la deviner à l'attitude de l'officier de simulation, n'entraîne à rien.

Les récits publics de la pratique des agences décrivent le métier d'officier de simulation de façon concordante :

- **Les pannes éprouvent l'équipe mais lui laissent une issue.** Pour SMART-1, l'ESA a décrit une dizaine de simulations avant le lancement, suivies par toute l'équipe d'exploitation, au cours desquelles les pannes simples étaient traitées avec les procédures de contingence et les plus difficiles remontées à une décision conjointe du directeur des opérations en vol et du directeur de mission. Les superviseurs de simulation de la NASA recherchaient des combinaisons de problèmes qui poussaient l'équipe au bord de l'échec, mais évitaient les scénarios sans issue.
- **Certaines injections enseignent les priorités.** Une simulation d'ascension de la navette concentrait 47 dysfonctionnements en dix minutes, pour apprendre à l'équipe à distinguer les problèmes qui la tueraient immédiatement de ceux qui pouvaient attendre.
- **Les personnes et le sol tombent aussi en panne.** Les simulations de Sentinel-2C en 2024, pour une équipe de plus de 40 personnes, comprenaient des données corrompues, des stations sol perdues, des membres du personnel absents, des pannes d'instrument et de transmission, des alertes de débris exigeant de se tenir prêt à un évitement de collision, et un incendie simulé qui a contraint l'équipe à quitter la salle de contrôle.
- **Les injections restent dans les limites de la sécurité.** La NASA a interdit les urgences médicales simulées dans son centre de contrôle après qu'une note disant à un contrôleur « vous faites une crise cardiaque » a conduit un collègue à appeler les secours.

*[Source : ESA, « SMART-1 simulation campaign », 13 August 2003 ; ESA, « Sentinel-2C operators complete final rehearsals », 3 September 2024 ; W. Hale, NASA blog, 16 February 2010]*

La campagne se termine en général par une répétition générale aussi proche que possible de l'événement réel. Pour Sentinel-2C, le centre d'opérations a répété l'intégralité du compte à rebours et du lancement avec l'équipe de lancement sur le site de lancement, en recevant les signaux du satellite en direct par sa liaison ombilicale.

### 13.4.4 Concevoir une campagne

Une campagne se conçoit à rebours à partir de la revue d'aptitude opérationnelle. L'ORR veut savoir que chaque fiche de LEOP a été exécutée dans l'ordre, que chaque opération critique et chaque fiche de contingence ont été exercées, et que chaque console est couverte par des personnes certifiées (tableau 12.4, lignes 2 à 4). La campagne est le plan qui produit ces preuves.

La campagne est structurée par les principes suivants.

1. **Construire une matrice de couverture.** Énumérer les fiches sur un côté et les simulations prévues en haut, et marquer quelle simulation exerce quelle fiche. Une fiche sans marque n'est pas couverte. Les fiches de contingence sont regroupées en scénarios par phase : un premier passage muet trouve sa place dans une simulation de LEOP ; une panne de roue, dans la mise en service ou l'exploitation courante.
2. **Progresser du nominal vers la panne.** La première simulation de chaque phase est nominale, pour que l'équipe apprenne la séquence et que les procédures soient vérifiées. Viennent ensuite les pannes simples, puis les combinaisons, puis une répétition générale.
3. **Inclure le sol et les personnes.** Une station qui ne poursuit pas, une prédiction d'orbite périmée, un serveur du système de contrôle de mission qui redémarre, un contrôleur qui rentre chez lui malade : ces événements sont aussi probables dans une vraie LEOP qu'une panne du satellite, et le jeu de fiches en couvre plusieurs.
4. **Laisser le temps de corriger.** Une campagne qui se termine la semaine précédant l'ORR laisse ses constats ouverts lors de la revue. La dernière simulation doit avoir lieu au moins quelques semaines avant l'ORR, pour que les modifications de procédures puissent être faites, validées et présentées.

Le tableau 13.5 esquisse pour EOSAT-1 une campagne qui respecte les minimums du tableau 13.4.

**Tableau 13.5** — Exemple de campagne de simulations pour EOSAT-1. Chaque simulation est un exercice en temps réel d'un ou de plusieurs quarts.

| N° | Simulation | Phase | Fiches principales | Exemples d'injections |
|---|---|---|---|---|
| 1 | LEOP, nominale | LEOP | LEOP-001 à LEOP-003 dans l'ordre de vol | Aucune |
| 2 | LEOP avec pannes | LEOP | Fiches de LEOP ; CTG-019, CTG-021, CTG-001 | Premier passage muet dû à une prédiction périmée ; échec du démarrage du logiciel applicatif ; amortissement lent qui vide la batterie |
| 3 | Mise en service, nominale | Mise en service | COM-001 à COM-013 (en accéléré) | Aucune |
| 4 | Mise en service avec pannes | Mise en service | Fiches COM ; CTG-007, CTG-008, CTG-004 | Surchauffe d'une roue pendant l'essai de mise en rotation ; senseur stellaire aveuglé pendant l'étalonnage ; refroidisseur qui n'atteint pas sa consigne |
| 5 | Journée type, satellite | Routine | NOM-001, NOM-007, NOM-008, NOM-009, NOM-010, NOM-012 | Indisponibilité d'une station ; passation de consignes pendant une anomalie ouverte |
| 6 | Journée type, instrument | Routine | NOM-002, NOM-003, NOM-011 | Remplissage d'une mémoire ; produit corrompu (CTG-015) |
| 7 | Manœuvre | Routine | NOM-004, NOM-013 ; CTG-028 | Abandon de la poussée sur erreur d'attitude ; sous-performance |
| 8 | Marathon de contingences | Toutes | Fiches CTG et EMG non encore couvertes | Cascades : sous-tension menant à un mode survie ; redémarrage pendant un vidage |
| 9 | Répétition générale de la LEOP | LEOP | Toutes les fiches de LEOP ; NOM-012 au changement de quart | À la discrétion de l'officier de simulation |

### 13.4.5 Des constats aux modifications

Chaque simulation produit des constats : une étape de fiche qui n'a pas pu être vérifiée, un synoptique qui n'affichait pas ce dont la fiche avait besoin, une décision trop longue à prendre, une passation qui a perdu de l'information. Chaque constat est consigné avec un responsable et devient l'une de quatre sortes de modifications (chapitre 11, §11.7) :

- une modification de **procédure**, validée et présentée avant la prochaine simulation qui utilise la fiche ;
- une modification de **protection contre les pannes ou de limite**, convenue avec l'équipe de conception ;
- une modification du **plan ou des effectifs**, par exemple une allocation de passage plus longue ou un autre tableau de service ;
- une modification de la **formation**, par exemple une remise à niveau sur une fiche ou un poste.

Un bref débriefing après chaque simulation, pendant que les souvenirs sont frais, permet de recueillir les constats. Le débriefing reconstitue ce qui s'est passé à partir des enregistrements (le journal, l'historique des commandes, l'historique des alarmes, les enregistrements de la boucle) avant que quiconque ne discute du pourquoi. Le rapport de campagne, qui énumère chaque constat et la suite qui lui a été donnée, est la principale preuve présentée à l'ORR.

### 13.4.6 Les limites de la simulation

Une campagne de simulations entraîne l'équipe sur le simulateur, et le risque est que l'équipe apprenne le simulateur plutôt que le satellite : son rythme, ses bizarreries, le type de pannes qu'offre son menu d'injection. Pour réduire ce risque, l'équipe de simulation varie ses injections et leur moment, pour qu'aucun scénario ne puisse être reconnu à son premier symptôme. Le simulateur est comparé aux données d'essais d'intégration du satellite chaque fois que c'est possible, et ses écarts connus sont consignés et présentés. On rappelle aussi à l'équipe, lors de la présentation précédant la LEOP, que le satellite réel fera au moins une chose qu'aucune simulation n'a faite. Aucune campagne ne peut tout montrer à l'équipe ; son but est de former une équipe capable de faire face à ce qu'elle n'a pas vu.

---

## Synthèse

| Thème | À retenir |
|---|---|
| Trois préparations | Valider les produits (ECSS-E-ST-70C 5.4), former et certifier les personnes (5.5), valider opérationnellement l'ensemble du système (5.6) ; tenir un enregistrement pour chacune |
| Validation des produits | Par rapport à des modèles représentatifs, idéalement le satellite de vol ; essais de bout en bout en configuration de vol ; consigner ce par rapport à quoi chaque fiche a été validée ; la première exécution en orbite achève la validation |
| Formation | Parcours par poste : connaissances, outils, procédures, simulations intégrées, certification, maintien des compétences |
| Certification | Une déclaration écrite de ce qu'une personne sait faire à une console, qui teste les décisions et les interfaces humaines aussi bien que les actions |
| Campagnes de simulations | Former l'équipe et tester le plan ; simulations nominales, de LEOP, de journée type, d'opérations critiques et de contingence ; minimums du tableau 3.10 de la GSFC-STD-1000 |
| Équipe de simulation | Voit la vérité ; l'équipe d'exploitation ne voit que la télémesure ; les injections éprouvent l'équipe, enseignent les priorités, incluent le sol et les personnes, et restent dans les limites de la sécurité |
| Constats | Chacun devient une modification de procédure, de protection, de plan ou de formation avec un responsable ; le rapport de campagne est la principale preuve pour l'ORR |

---

## Exercices

1. **Trois préparations.** Pour chacun des cas suivants, dites s'il s'agit de validation des produits, de formation ou de validation opérationnelle, et quel enregistrement il produit : (a) exécuter NOM-003 sur le simulateur pour vérifier que chaque vérification est visible sur le synoptique de la charge utile ; (b) un nouveau contrôleur Charge utile qui exécute seul NOM-003 ; (c) toute l'équipe qui exécute une journée type avec injection d'une indisponibilité de station.

2. **Ce que le simulateur ne peut pas valider.** Énumérez trois étapes des fiches de LEOP d'EOSAT-1 (chapitre 14) dont la validation ne peut pas être achevée sur le simulateur, et dites comment et quand chacune sera validée.

3. **Critères de certification.** Rédigez un tableau de certification dans le style du tableau 13.3 pour la console TT&C, avec cinq ou six lignes. Incluez au moins une ligne qui teste une décision et une ligne qui teste une interface humaine.

4. **Tableau de service.** Une équipe de six personnes doit tenir les sept consoles d'EOSAT-1 jour et nuit pendant une LEOP de trois jours, en trois quarts de huit heures, en utilisant les regroupements du chapitre 4, §4.6. Proposez un plan de certification (qui est certifié pour quelles consoles) et un tableau de service qui maintient chaque console couverte par une personne certifiée à chaque quart. Quel est le point faible de votre plan ?

5. **Matrice de couverture.** Construisez la matrice de couverture du tableau 13.5 pour les sept fiches de LEOP et les fiches de contingence CTG-001, CTG-003, CTG-019, CTG-021 et EMG-003. Quelles fiches ne sont exercées qu'une fois ? Proposez une modification de la campagne qui exerce chacune au moins deux fois sans ajouter de simulation.

6. **Conception d'une injection.** Concevez pour la simulation 4 une injection qui teste la séparation entre la vérité et la télémesure : décrivez ce que fait l'officier de simulation, ce que voit d'abord l'équipe d'exploitation, la fiche à laquelle elle devrait aboutir et la décision que vous voulez observer.

7. **Calendrier de la campagne.** Le lancement a lieu dans 20 semaines, l'ORR dans 12. Chaque simulation demande un jour de préparation, un jour d'exécution et deux jours de traitement des constats, et l'équipe de simulation peut mener au plus une simulation par semaine. Planifiez les neuf simulations du tableau 13.5 et décidez lesquelles supprimer ou fusionner si le simulateur est livré avec quatre semaines de retard.

---

## Références

1. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 31 July 2008, articles 5.4.2, 5.5.2, 5.6.2 et 5.7.2. [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
2. NASA Goddard Space Flight Center, *Rules for the Design, Development, Verification, and Operation of Flight Systems* (GSFC-STD-1000, Rev. I), NASA, 19 August 2025, règles 1.08, 1.43, 3.05, 3.10 (tableau 3.10), 3.11 et 3.14. Œuvre du gouvernement des États-Unis. [https://standards.nasa.gov/standard/GSFC/GSFC-STD-1000](https://standards.nasa.gov/standard/GSFC/GSFC-STD-1000)
3. ESA, « Is this the real launch, or is this just fantasy ? » (article web), European Space Agency, 26 November 2020. [https://www.esa.int/Enabling_Support/Operations/Is_this_the_real_launch_or_is_this_just_fantasy](https://www.esa.int/Enabling_Support/Operations/Is_this_the_real_launch_or_is_this_just_fantasy)
4. ESA, « SMART-1 simulation campaign » (article web), European Space Agency, 13 August 2003. [https://www.esa.int/Science_Exploration/Space_Science/SMART-1/SMART-1_simulation_campaign](https://www.esa.int/Science_Exploration/Space_Science/SMART-1/SMART-1_simulation_campaign)
5. ESA, « Sentinel-2C operators complete final rehearsals » (article web), European Space Agency, 3 September 2024. [https://www.esa.int/Enabling_Support/Operations/Sentinel-2C_operators_complete_final_rehearsals](https://www.esa.int/Enabling_Support/Operations/Sentinel-2C_operators_complete_final_rehearsals)
6. Hale, W., billet sur les simulations et le superviseur de simulation, *Wayne Hale's Blog*, NASA Blogs, 16 February 2010. [https://blogs.nasa.gov/waynehalesblog/2010/02/16/post_1266353065166](https://blogs.nasa.gov/waynehalesblog/2010/02/16/post_1266353065166)
7. Newland, F., *Concurrent Spacecraft Design*, open textbook (CC BY 4.0), 2027, chapitres 14 et 19.
