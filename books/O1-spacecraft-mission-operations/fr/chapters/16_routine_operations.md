# Chapitre 16 — Exploitation courante

> **Prérequis recommandés.** Ce chapitre suppose connus le cycle de planification du chapitre 8, les produits d'orbite, de passage et de manœuvre du chapitre 9, l'exploitation des stations et des liaisons du chapitre 10, l'archive et le suivi des tendances du chapitre 11, ainsi que les boucles vocales et la passation de consignes du chapitre 5. Il part de l'état que laisse la fiche de clôture de la mise en service (chapitre 15). Les calculs de l'opérateur utilisent les valeurs de configuration d'EOSAT-1 du journal des valeurs ; les calculs sont reproduits par le script publié avec les sources du livre. Le contrôle de cohérence de la liaison reste au niveau de l'exploitation ; *Signals from Orbit* (Signaux venus de l’orbite) établit le bilan de liaison.

L'exploitation courante est ce pour quoi le satellite a été construit. Après quelques jours de LEOP et quelques semaines de mise en service, EOSAT-1 s'installe dans des années de la même journée répétée : une cinquantaine de passages, quinze éclipses, quelques images, quelques vidages, un déchargement du moment cinétique de temps à autre, un contrôle d'horloge, un bilan de santé, une passation de consignes. Le danger de la routine est qu'elle devienne inattentive, et les fiches et les calculs de ce chapitre ont pour but de la garder attentive à faible coût. Le chapitre décrit ce que l'exploitation courante doit fournir et comment on la mesure, le déroulement de la journée et du passage de routine, les six calculs qu'un opérateur utilise pour vérifier que ce que disent le plan et les écrans est crédible, et les quatorze fiches nominales (de l'ouverture de passage aux poussées de retrait de fin de vie) avec les raisons de chacune.

## Objectifs d'apprentissage

À la fin de ce chapitre, vous serez capable de :

1. Décrire les objectifs et l'état de routine d'EOSAT-1 en phase 6, ainsi que les mesures à l'aune desquelles l'exploitation courante est jugée
2. Organiser un passage de routine du briefing au débriefing et attribuer chaque partie à sa fiche
3. Effectuer les six calculs de l'opérateur (horaires de passage, état de charge en sortie d'éclipse, erreur de pointage RSS, lacune de télémesure différée, contrôle de cohérence de la liaison et programmation des désaturations) et reconnaître un résultat qui ne peut pas être juste
4. Calculer l'effet d'une manœuvre sur les horaires de passage et l'incrément de vitesse nécessaire à un petit déplacement le long de la trace
5. Expliquer l'objet et la décision principale de chacune des quatorze fiches nominales
6. Décider quelles activités de routine peuvent être automatisées et lesquelles doivent garder une personne dans la boucle

---

## 16.1 À quoi servent l'exploitation courante

### 16.1.1 Objectifs et mesures

L'exploitation courante a deux objectifs qui tirent en sens contraire. Le premier est de réaliser la mission : acquérir des images des cibles demandées et les rapatrier au sol, au rythme prévu. Le second est de garder le satellite capable de continuer à la réaliser : en bonne santé, sur son orbite, avec ses consommables gérés et ses tendances comprises. Une équipe qui prend des images à chaque occasion et ne désature jamais les roues perdra le pointage fin ; une équipe qui protège chaque marge et prend une image par semaine s'est offert un moyen coûteux de regarder de la télémesure de servitude.

La phase est jugée sur des mesures examinées à intervalles réguliers par rapport au plan (chapitre 11) :

- **Retour de données.** Images demandées, acquises et livrées ; délai entre acquisition et livraison.
- **Disponibilité.** Fraction du temps passée en mode nominal ; temps perdu en modes survie et en anomalies.
- **Santé et tendances.** Marges de puissance, thermiques, de moment cinétique, d'ergols et de stockage ; tendances par rapport aux valeurs de référence de la mise en service.
- **Orbite.** Altitude par rapport à la bande de maintien ; conjonctions criblées et traitées ; ergols restants par rapport à la réserve de retrait.
- **Exploitation.** Anomalies ouvertes et closes ; modifications de procédures ; commandes refusées ; coût en heures de personnel par passage.

La dernière mesure est celle qui distingue l'exploitation courante de la LEOP. Les opérateurs réduisent les effectifs une fois la mission en routine, et les grandes constellations commerciales exploitent la plupart des passages sans personne pour les suivre (chapitre 4, §4.5.4). Ce n'est sûr que si les activités de routine sont assez fiables pour être exécutées par le plan et contrôlées après coup, et c'est à cela que servent les fiches nominales et les calculs de ce chapitre.

### 16.1.2 L'état de routine

La fiche de clôture de la mise en service (COM-013) laisse le satellite dans l'état d'où part chaque journée de routine :

- phase de mission 6, avec la protection contre les pannes conditionnée par la phase armée et la propulsion autorisée à s'armer ;
- le contrôle d'attitude en mode nominal, pointant la charge utile au nadir sur quatre roues de réaction, avec le senseur stellaire dans la boucle et les gyromètres étalonnés ;
- la charge utile en attente, refroidisseur éteint (le refroidisseur ne fonctionne que pour préparer une prise de vue et pendant celle-ci) ;
- la liaison descendante sur le palier de routine, 16 kbit/s, avec le mode de liaison descendante haut débit libéré ;
- l'ordinateur de bord en mode nominal, sans verrou, session ni condition laissés ouverts.

Chaque fiche nominale part de cet état ou d'une variante nommée de celui-ci, et chaque fiche nominale y revient. Quand une fiche se termine, le débit haut est libéré, la charge utile est revenue en attente et le contrôle d'attitude est revenu dans son mode commandé. Une fiche qui laisse quelque chose d'ouvert tend un piège à la fiche suivante.

---

## 16.2 La journée et le passage de routine

### 16.2.1 Une journée en chiffres

La journée de routine d'EOSAT-1 est fixée par son orbite et ses cinq stations.

**Tableau 16.1** — La journée de routine d'EOSAT-1 en chiffres.

| Grandeur | Valeur | Source |
|---|---|---|
| Orbites par jour ; période | 15,24 ; 94,5 min | Moyen mouvement du TLE |
| Passages par jour, cinq stations | 51,5 (dont 42,5 atteignant 10° d'élévation) | Propagation sur 48 h depuis l'époque |
| Durée des passages | moyenne 7,5 min ; la plus longue 9,5 min ; la plus courte 1,8 min | Propagation |
| Intervalle entre contacts | médiane 33 min ; le plus long 79 min | Propagation |
| Éclipses par jour ; durée | 15 ; 33–35 min (à chaque orbite, toute l'année) | Chapitre 9, §9.3.3 ; analyse de puissance sur un an |
| Flux de télémesure de servitude sur le canal | environ 1,6 kbit/s (moins de 10 % du palier de routine) | Configuration du simulateur |
| Une image au débit haut | 262 s de temps de canal (328 s avec la marge de protocole du planificateur) | Taille d'image et palier haut |

*[Source : journal des valeurs (Orbit, Contacts, TM rate ladder) ; scripts/D4_calc.py §B, §G ; chapitre 8, §8.3.4]*

Deux caractéristiques du tableau façonnent chaque journée de routine. D'abord, les contacts sont fréquents mais courts : le satellite est rarement à plus d'une heure d'une station, mais aucun passage ne dure dix minutes, et seuls les passages qui dépassent 10° peuvent porter un vidage d'images, car la règle du sol n'autorise le débit haut qu'au-dessus de 10°. Ensuite, il y a des éclipses à chaque orbite. L'orbite de milieu de matinée d'EOSAT-1 ne connaît pas de saison sans éclipse ; les contrôles de puissance et de thermique de la transition d'éclipse font donc partie de chaque journée plutôt que d'une campagne saisonnière.

### 16.2.2 Le cycle quotidien

Le cycle de planification quotidien est décrit au chapitre 8, §8.7 : revoir les passages de la nuit, recevoir les nouveaux produits de dynamique du vol, construire et vérifier le plan du lendemain, l'approuver, le télécharger à bord et le vérifier lors d'un passage suivi, l'exécuter, rendre compte et passer les consignes. Ce chapitre porte sur ce qui se passe à la console à l'intérieur de ce cycle.

### 16.2.3 Le passage de routine

Un passage de routine suit le même déroulement, qu'il porte un vidage, un chargement ou un simple contrôle de santé. Le tableau 16.2 présente ce déroulement avec la fiche qui porte chaque partie.

**Tableau 16.2** — Le passage de routine, du briefing au débriefing.

| Moment | Activité | Fiche |
|---|---|---|
| AOS − 30 à −10 min | Briefing avant passage : les six contrôles du §16.3.10 ; le plan de passage ; les anomalies ouvertes | — |
| AOS − 10 min | Station prête ; âge de la prévision contrôlé ; antenne prépositionnée | Conditions préalables de NOM-001 |
| AOS | Accrochage ; contrôles de la liaison et de la télémesure de servitude ; tour de table d'aptitude | NOM-001 |
| AOS + 1 à 2 min | Bilan de santé par rapport aux limites et aux tendances | NOM-009 |
| Partie principale du passage | L'activité prévue : vidage, chargement, changement de configuration | NOM-003, NOM-011, NOM-005, NOM-006, NOM-008, etc. |
| LOS − 1 min | Débit haut libéré ; configuration revenue à la routine ; entrée au journal | État final de la fiche d'activité |
| LOS à LOS + 15 min | Rapport de passage ; fiches d'anomalie ; préparation du passage suivant | — |
| Changement de quart | Passation de consignes | NOM-012 |

La prise de vue, les déchargements du moment cinétique et les transitions d'éclipse ont généralement lieu hors contact, à partir du plan bord daté. Leurs fiches sont exécutées quand l'activité est commandée en direct, et leurs contrôles sont appliqués à la télémesure enregistrée dans le cas contraire.

Beaucoup de passages de routine ne sont pas suivis du tout. Un passage qui ne porte qu'un vidage programmé et de la télémesure de servitude peut être conduit par l'automatisation : un logiciel compare la télémesure aux valeurs attendues et n'appelle une personne qu'en cas de désaccord (chapitre 8, §8.4.4). Les fiches s'appliquent quand même : c'est à partir d'elles que l'automatisation a été écrite, et c'est elles que l'ingénieur d'astreinte exécute quand l'automatisation s'arrête.

---

## 16.3 Calculs de l'opérateur

### 16.3.1 Pourquoi les opérateurs calculent

Les outils de planification, les produits de dynamique du vol et le système de contrôle de mission calculent tout ce qui figure dans cette section avec plus de précision qu'une personne munie d'un crayon. Les opérateurs doivent pourtant savoir faire ces calculs, pour trois raisons.

- **Pour reconnaître un nombre impossible.** Un passage prévu pour durer douze minutes, un vidage programmé au débit haut sur un passage qui n'atteint jamais 10°, un état de charge de 40 % en sortie d'éclipse un jour nominal : chacun signale qu'une erreur s'est produite en amont, et un opérateur qui connaît la plage attendue la voit d'un coup d'œil.
- **Pour savoir quel terme traquer.** Quand une erreur de pointage ou une marge de liaison est fausse, le calcul dit quelle contribution a pu en être la cause.
- **Pour décider sans l'outil.** Lors d'une anomalie, l'outil peut être indisponible ou ses entrées fausses. Le directeur de vol qui sait estimer l'état de charge à la prochaine sortie d'éclipse à partir de trois nombres peut décider s'il faut délester maintenant ou après le passage.

Chaque calcul ci-dessous donne la formule, un exemple traité avec les valeurs d'EOSAT-1, la plage dans laquelle tombe une réponse correcte, et ce qui tourne mal s'il n'est pas vérifié.

### 16.3.2 Horaires de passage

Pour une orbite circulaire d'altitude $h$ et une station de masque d'élévation $\varepsilon$, le demi-angle au centre de la Terre du cercle de visibilité de la station vaut

$$\lambda = \arccos\!\left(\frac{R_E\cos\varepsilon}{R_E+h}\right) - \varepsilon$$

et le passage le plus long possible, à la verticale, dure

$$t_{max} = \frac{2\lambda}{360^\circ}\,T$$

où $T$ est la période orbitale.

**Exemple traité.** Le moyen mouvement d'EOSAT-1, 15,24 révolutions par jour, donne $T = 5669$ s (94,5 min). Avec $R_E = 6371$ km, $h = 513$ km et le masque de 5° des stations, $\lambda = 22.79^\circ - 5^\circ = 17.79^\circ$, et

$$t_{max} = \frac{35.57}{360} \times 5669 = 560\ \text{s} = 9.3\ \text{min}$$

Sans masque, d'horizon à horizon, la même formule donne 11,7 minutes. La propagation complète, qui inclut la variation d'altitude entre 503 et 530 km le long de l'orbite et l'aplatissement de la Terre, donne un passage le plus long de 9,5 minutes sur 48 heures et une moyenne de 7,5 minutes, car la plupart des passages ne sont pas à la verticale.

*[Source : scripts/D4_calc.py §A, §C ; journal des valeurs (Contacts)]*

**Un passage réel.** Le propagateur donne un passage à Iqaluit le jour de l'époque, le 20 août 2026, avec l'AOS à 13:46:50 et la LOS à 13:56:10 UTC : 9,3 minutes, plus courte distance à 13:51:25 (AOS + 4,6 min) pour une élévation maximale de 71,4° et une distance oblique de 537 km. Le satellite est au-dessus de 10° de 13:47:45 à 13:55:05, soit un arc de 7,3 minutes (440 s). Le passage a lieu au soleil : le satellite est sorti d'éclipse 40 minutes avant l'AOS.

**Plages typiques et contrôles.** Avant chaque briefing, confrontez l'entrée du programme à quatre règles.

1. **L'AOS est dans le futur.** Un programme peut être périmé d'une orbite.
2. **L'élévation maximale dépasse 10° si un vidage est prévu.** La marge se ferme à 5° (§16.3.8) ; la règle des 10° est une politique du sol pour le débit haut, et un passage qui ne l'atteint jamais ne porte pas d'image.
3. **La durée est dans la norme.** De sept à neuf minutes et demie pour un bon passage, quelques minutes pour un passage rasant. Une durée prévue supérieure à 9,5 minutes environ est impossible à cette altitude et avec ce masque, et signifie que la prévision est fausse.
4. **La prévision est fraîche.** La fiche d'ouverture de passage exige une prévision de trajectoire datant de moins de quatre heures.

**Ce qui tient dans le passage.** L'arc au-dessus de 10° est le budget du débit haut. Une image demande 262 s de temps de canal, ou 328 s avec la marge de protocole de 20 % du planificateur ; elle tient dans l'arc de 440 s du passage de l'exemple avec près de deux minutes d'avance, après le tour de table d'ouverture. Deux images ne tiennent pas. Au débit de routine, une image demanderait plus d'une demi-heure, plus que n'importe quel passage, si bien qu'aucune image ne peut descendre au débit de routine. Le chapitre 8, §8.4.3, déroule un vidage dans un plan de passage.

### 16.3.3 Temps de propagation et effet Doppler, en passant

La station gère le temps de propagation et le Doppler, mais l'opérateur doit en connaître l'ordre de grandeur. Le temps de propagation aller est inférieur à 2 ms à la plus courte distance d'un passage haut, et d'environ 7 ms au masque de 5° (2111 km), ce qui est négligeable pour tout usage opérationnel sauf le réglage de l'horloge, où la fiche l'inclut par habitude (chapitre 14, §14.3.7). Le décalage Doppler atteint environ ±52 kHz sur la liaison descendante à 2200 MHz lors d'un passage haut (chapitre 9, §9.3.1) ; une station qui décroche à la plus courte distance d'un passage haut peut simplement ne pas suivre la variation Doppler la plus rapide.

*[Source : scripts/D4_calc.py §C ; chapitre 9, §9.3.1]*

### 16.3.4 Manœuvres et horaires de passage

Une manœuvre modifie l'orbite, et toute prévision faite avant elle est fausse après. L'ampleur du changement est simple à estimer. Pour un petit incrément de vitesse $\Delta v$ dans la direction du mouvement, sur une orbite quasi circulaire de demi-grand axe $a$ et de vitesse $v$,

$$\Delta a = \frac{2a\,\Delta v}{v}, \qquad \Delta T = \frac{3}{2}\,T\,\frac{\Delta a}{a}$$

**Exemple traité.** Avec $a = 6872$ km et $v = 7.616$ km/s, une poussée prograde de 1 m/s relève le demi-grand axe de 1,80 km et allonge la période de 2,23 s. Au bout de 24 heures, soit 15,24 orbites, le satellite atteint un point donné environ **34 s plus tard** que ne le disait l'ancienne prévision. Une vérification avec le propagateur du simulateur, qui applique la poussée et réajuste l'orbite, décale de 35 s une AOS à Iqaluit environ un jour plus tard.

*[Source : scripts/D4_calc.py §D]*

Le sens compte, et il est facile de se tromper. Une poussée prograde relève l'orbite et allonge la période : le satellite arrive donc *plus tard* ; une poussée rétrograde le fait arriver plus tôt. Une prévision de passage ou un vidage daté qui n'est pas recalé après une poussée est en retard ou en avance de dizaines de secondes au bout d'un jour, et de minutes au bout d'une semaine. La fiche d'exécution de manœuvre (NOM-013) se termine donc par une détermination d'orbite, et la planification recale tout après une poussée (chapitre 9, §9.5.2).

La même relation dimensionne une petite poussée de phasage. Un incrément de vitesse tangentiel fait dériver le satellite le long de sa trace, par rapport à la position qu'il aurait occupée, d'environ $3\,\Delta v\,t$ au bout d'un temps $t$. Pour se trouver à 500 m le long de la trace d'un rapprochement prévu, l'incrément nécessaire est :

**Tableau 16.3** — Incrément de vitesse pour un déplacement de 500 m le long de la trace, selon le préavis.

| Préavis | $\Delta v$ | Durée de poussée à 0,80 mN (12,378 kg) |
|---|---|---|
| 1 orbite (94,5 min) | 29,4 mm/s | 7,6 min |
| 2 orbites | 14,7 mm/s | 3,8 min |
| 3 orbites | 9,8 mm/s | 2,5 min |

*[Source : scripts/D4_calc.py §D ; subsystems/prop.yaml thrust_n ; journal des valeurs, masse humide]*

Plus la poussée est précoce, plus elle est petite : trois orbites de préavis coûtent le tiers de l'incrément de vitesse d'une seule, et la réponse aux conjonctions repose sur ce calcul (chapitre 9, §9.6). Pour le maintien de routine, chaque mètre par seconde coûte environ 4,3 h de poussée, exécutées en arcs de 20 minutes de 0,078 m/s, un par orbite.

### 16.3.5 État de charge en sortie d'éclipse

Pendant l'éclipse, les générateurs solaires ne produisent rien et la batterie fournit toute la charge. L'état de charge en sortie d'éclipse vaut

$$SoC_{exit} = SoC_{entry} - \frac{P\,t_{ecl}}{E_{bat}} \times 100\,\%$$

avec $P$ la charge en éclipse (W), $t_{ecl}$ la durée de l'éclipse (h) et $E_{bat}$ l'énergie de la batterie (Wh). Prendre la charge moyenne sur l'orbite pour $P$ est une première estimation raisonnable un jour nominal ; une activité prévue en éclipse ajoute sa propre puissance.

**Exemple traité.** La batterie d'EOSAT-1 stocke 100 Wh. La charge moyenne sur l'orbite du profil nominal est de 22,9 W, et l'éclipse la plus longue de l'année dure 35,2 min (0,587 h). À partir d'un état de charge d'entrée de 85 % :

$$SoC_{exit} = 85\,\% - \frac{22.9 \times 0.587}{100} \times 100\,\%
= 85\,\% - 13.4\,\% = 71.6\,\%$$

Cela fait environ 0,38 % par minute d'éclipse. Sur la courbe à vide de la batterie, linéaire de 24,0 V à vide à 33,6 V à pleine charge, 71,6 % correspond à environ 30,9 V.

*[Source : subsystems/eps.yaml battery ; journal des valeurs (Power profiles, eclipse duration) ; scripts/D4_calc.py §E]*

**Tableau 16.4** — État de charge en sortie d'éclipse à partir de 85 % à l'entrée, pour l'éclipse la plus longue (35,2 min), selon le profil de charge.

| Profil | Charge | Énergie en éclipse | État de charge en sortie | Tension à vide |
|---|---|---|---|---|
| Nominal | 22,9 W | 13,4 Wh | 71,6 % | 30,9 V |
| Nominal avec prise de vue | 26,4 W | 15,5 Wh | 69,5 % | 30,7 V |
| Le plus défavorable (pointage fin sur toute l'orbite, refroidisseur en marche, prise de vue en éclipse, vidages au débit haut à chaque passage) | 47,6 W | 27,9 Wh | 57,1 % | 29,5 V |

**Plage typique.** Un jour nominal, la sortie d'éclipse devrait se situer entre le haut des soixante et le bas des soixante-dix pour cent, soit une baisse d'un peu plus de dix points. Une baisse bien plus forte signifie que la charge est supérieure à ce qui était prévu (un refroidisseur oublié, un réchauffeur bloqué allumé, une charge parasite) et mérite une fiche d'anomalie même si aucune alarme ne s'est déclenchée.

**Ce que protège ce nombre.** L'échelle de protection du bus commence par l'indicateur de sous-tension et le premier délestage bord à 28,4 V, ce qui correspond sur la courbe linéaire à un état de charge d'environ 46 %, puis le mode survie EPS à 27,7 V, environ 39 %. En remontant le calcul, l'état de charge d'entrée le plus bas qui permet encore de sortir de l'éclipse la plus longue au-dessus du niveau de sous-tension avec la charge nominale est d'environ 59 %. Outre une décharge plus profonde, le profil le plus défavorable produit moins qu'il ne consomme sur une orbite (45–47 W contre 46–48 W), si bien que chaque orbite commence plus bas que la précédente. Son bilan de puissance ne boucle pas, et le plan limite pour cette raison la prise de vue continue (chapitre 8, §8.3.3).

*[Source : simulation.yaml eps.bus_protection ; scripts/D4_calc.py §E]*

### 16.3.6 Erreur de pointage RSS

Des erreurs de pointage indépendantes se combinent en racine de la somme des carrés (RSS) :

$$\theta_{tot} = \sqrt{\theta_{noise}^2 + \theta_{bias}^2 + \theta_{align}^2 + \theta_{ctrl}^2}$$

EOSAT-1 calcule à bord sa propre erreur de pointage totale, à partir d'un terme de connaissance (à quel point il connaît son attitude) et d'un terme de contrôle (à quel point il la tient), et l'acquisition d'image est refusée tant que le total n'est pas inférieur à 0,05°. Le calcul à la main permet à l'opérateur de vérifier que le nombre publié est crédible, et de savoir quel terme traquer quand il ne l'est pas.

**Exemple traité (pointage fin, par axe, 3σ).**

**Tableau 16.5** — Budget de pointage d'EOSAT-1 en pointage fin.

| Terme | Valeur de configuration | 3σ, degrés | Part de la somme des carrés |
|---|---|---|---|
| Bruit du senseur stellaire, transverse à l'axe de visée | 6″ (1σ) | 0,0050 | 5 % |
| Biais basse fréquence du senseur stellaire | 3″ (1σ) | 0,0025 | 1 % |
| Désalignement de montage du senseur | 15″ | 0,0042 | 4 % |
| Erreur de contrôle en pointage fin | 0,007° (1σ) | 0,0210 | 90 % |
| **Total (RSS)** | | **0,0221** | |

*[Source : subsystems/aocs.yaml, bloc star tracker et control.modes.FINE_POINT.pointing_sigma_deg ; scripts/D4_calc.py §F]*

Le total, 0,022°, utilise 44 % du seuil d'acquisition de 0,05°. Les termes de connaissance représentent ensemble 0,007° ; le terme de contrôle pèse 90 % de la somme. Lorsque le total publié est trop grand, la console soupçonne donc d'abord la boucle de contrôle (vitesses de roues proches d'une limite, jeu de roues dégradé, perturbation) plutôt que le senseur stellaire. Si le terme de connaissance est le plus grand, c'est l'estimation d'attitude elle-même qui pose problème, et c'est dans la télémesure de santé de l'estimateur qu'il faut chercher.

**Au sol.** À 513 km, 0,022° représente environ 198 m, soit six pixels au sol pour la résolution au sol de 33,4 m de l'imageur. Au seuil de 0,05°, ce serait 448 m, environ treize pixels. L'opérateur qui le sait peut répondre sans outil à la question de l'équipe charge utile : « de combien l'image peut-elle être décalée ? »

### 16.3.7 Lacune de télémesure différée

La télémesure de servitude qui n'est pas vue en direct est enregistrée à bord et récupérée plus tard. Deux calculs en découlent : combien est perdu quand le flux en direct présente une lacune, et combien de temps il faut pour rapatrier les données enregistrées.

**Calcul des paquets.** Avec les onze rapports de télémesure de servitude activés à leurs périodes configurées (puissance toutes les 1 s ; attitude et détermination d'attitude toutes les 4 s ; six rapports toutes les 8 s ; balise toutes les 30 s ; thermique toutes les 60 s), le satellite génère 2,30 paquets par seconde. Une coupure de 90 secondes du flux en direct fait donc perdre environ 207 paquets, dont 90 rapports de puissance et un ou deux rapports thermiques. Le rapport de puissance domine le décompte : pour une même coupure, une lacune paraît donc bien plus large dans les données de puissance que dans les données thermiques.

**Compteurs de séquence.** Chaque paquet porte un compteur de séquence de 14 bits, tenu par processus applicatif, qui reboucle à 16 384 (CCSDS 133.0-B-2 §4.1.3). Une lacune apparaît comme un palier dans le temps suivi d'un saut du compteur, et le saut donne le nombre de paquets perdus. Si toute la télémesure de servitude partage un seul flux de paquets, le compteur reboucle au bout de deux heures environ à 2,30 paquets par seconde ; un saut de compteur ne peut donc pas à lui seul dimensionner une lacune plus longue : il faut utiliser les horodatages.

**La mémoire.** La mémoire de télémesure de servitude d'EOSAT-1 contient 18 000 paquets, en mode circulaire, soit 2,17 heures du flux complet. Sur le réseau de cinq stations, le plus long intervalle entre contacts, 79 minutes, produit environ 10 900 paquets, ce qui tient. Sur le réseau de deux stations utilisé pour la LEOP et la mise en service, le plus long intervalle, 147 minutes, produirait environ 20 200 paquets avec tous les rapports activés, plus que la mémoire n'en contient ; les données les plus anciennes seraient écrasées avant le passage suivant. En pratique, tous les rapports ne sont pas activés pendant la LEOP, mais le calcul vaut la peine d'être fait à chaque changement de réseau, par exemple lors d'une indisponibilité de station en exploitation courante.

**Restitution.** Une orbite de télémesure de servitude enregistrée représente environ 1,0 Mo de paquets, environ 1,1 Mo sur le canal après codage et mise en trames. Au débit haut, elle descend en 70 s ; au débit de routine, il lui faut 563 s, plus de neuf minutes, plus qu'un passage moyen. La télémesure de servitude enregistrée, comme l'imagerie, est donc restituée lors des passages qui atteignent 10°.

*[Source : telemetry/hk_structures.yaml ; mcs/pus_services.yaml, mémoires s15 ; simulation.yaml, commentaire housekeeping et occupation du canal ; scripts/D4_calc.py §G]*

**Règle de travail.** Quand une lacune apparaît, vérifiez d'abord si la liaison est coupée ou seulement retardée : le compteur de paquets continue-t-il d'augmenter, et la synchronisation de trame est-elle toujours tenue ? Si la liaison est coupée, la fiche de perte de liaison s'applique (CTG-003). Si elle est établie, dimensionnez la lacune à partir des compteurs et des horodatages ; quelques paquets en fin de passage relèvent de l'évanouissement normal, des dizaines en milieu de passage signifient que la liaison s'est dégradée et qu'il faut lire les tendances de marge et de taux d'erreur. Avant de qualifier une lacune de problème de liaison, vérifiez que le rapport manquant a bien été activé, car un rapport que personne n'a mis en marche ne laisse aucune lacune. Enfin, réservez la restitution sur un passage qui dépasse 10°.

### 16.3.8 Contrôle de cohérence de la liaison

La marge de liaison est la différence entre l'énergie par bit qui atteint la station et l'énergie par bit dont le démodulateur a besoin. En décibels :

$$M = EIRP + \frac{G}{T} + 228.6 - L_{fs} - L_{atm} - L_{pol} - L_{impl}
\qquad - 10\log_{10} R_b - \left[\left(\frac{E_b}{N_0}\right)_{req} - G_{code}\right]$$

où 228,6 dB est l'opposé de la constante de Boltzmann en décibels, $L_{fs}$ l'affaiblissement en espace libre à la distance oblique, et $R_b$ le débit binaire. La démonstration relève de *Signals from Orbit* ; l'opérateur a besoin du résultat, de son ordre de grandeur et des quelques termes qui varient en cours d'exploitation.

**Exemple traité.** Avec le bilan de liaison configuré d'EOSAT-1 (PIRE du satellite 6,0 dBW : 3,0 dBW au port d'antenne plus l'antenne patch de 3 dBi ; G/T d'Iqaluit 20,0 dB/K ; pertes de 0,5, 0,3 et 2,0 dB ; $E_b/N_0$ requis de 9,6 dB moins 7,5 dB de gain de codage au palier de routine et 6,0 dB au palier haut), à 30° d'élévation la distance oblique est de 931 km, l'affaiblissement en espace libre de 158,7 dB, et la marge est d'environ 49 dB à 16 kbit/s et d'environ 38 dB à 128 kbit/s. À 5° d'élévation, la distance passe à 2111 km, ce qui ajoute 7,1 dB d'affaiblissement de trajet, et la perte atmosphérique à basse élévation ainsi que la dégradation du G/T de la station coûtent un peu plus ; le cas le plus défavorable du réseau, le palier haut à Troll à 5°, garde encore environ 26 dB.

*[Source : subsystems/ttc.yaml (eirp_dbw, sc_gain_dbi, losses, tm_rate_tiers, required_eb_n0_db, dégradation du G/T) ; planning/ground_stations.yaml ; scripts/D4_calc.py §H]*

**Tableau 16.6** — Marge de liaison descendante configurée à Iqaluit selon l'élévation et le palier.

| Élévation | Distance oblique | Marge, palier de routine (16 kbit/s) | Marge, palier haut (128 kbit/s) |
|---|---|---|---|
| 30° | 931 km | 49,0 dB | 38,4 dB |
| 10° | 1726 km | 42,2 dB | 31,6 dB |
| 5° | 2111 km | 38,0 dB | 27,5 dB |

**Ce que signifient ces nombres.** Deux conséquences comptent à la console.

- **Les seuils des fiches sont des seuils de cohérence.** La fiche de transmission des données au sol passe en attente si la marge tombe sous 3 dB et arrête le transfert sous 2 dB. Avec des dizaines de décibels attendus, une valeur proche de ces seuils indique une panne (la puissance de l'émetteur du satellite, son attitude, l'antenne ou le récepteur de la station, ou le modèle) plutôt qu'une géométrie limite. Traitez une marge à un seul chiffre comme une alarme d'équipement.
- **Les écarts entre paliers sont fixes.** Passer du palier de survie (1 kbit/s) au palier de routine (16 kbit/s) coûte 12,0 dB, le seul rapport des débits, car le codage est le même. Passer du palier de routine au palier haut coûte 9,0 dB pour le débit multiplié par huit plus 1,5 dB pour le codage plus faible, soit 10,5 dB en tout. Un écart mesuré très différent de ces valeurs signale une erreur de configuration ou de modélisation plutôt qu'un problème de la liaison elle-même.

**Règle de travail.** Quand la console TT&C annonce une marge, comparez-la à la valeur de référence mesurée en mise en service pour la même station, le même palier et la même élévation (COM-006). Un écart d'un ou deux décibels est une variation normale ; au-delà d'environ 3 dB, un diagnostic s'impose avant la LOS. Contrôlez d'abord la puissance commandée et la puissance directe de l'émetteur, puis l'attitude, puis la station.

### 16.3.9 Moment cinétique et programmation des désaturations

Une roue de réaction stocke un moment cinétique $H = I_w\,\omega$. Les couples d'environnement ajoutent du moment cinétique en continu, les roues l'absorbent en accélérant, et avant qu'une roue atteigne sa vitesse limite, le moment cinétique doit être déchargé à l'aide des magnétocoupleurs.

**Capacité.** Chaque roue d'EOSAT-1 a une inertie de rotor de $5.2 \times 10^{-5}$ kg·m² et une vitesse limite de 5500 tr/min (576 rad/s) ; elle stocke donc 0,030 N·m·s. Dans la pyramide à quatre roues, la capacité autour des deux axes transverses du corps est d'environ 0,037 N·m·s, et autour du troisième axe d'environ 0,060 N·m·s.

**Accumulation.** La configuration d'attitude borne les couples perturbateurs à environ $4.5\times10^{-7}$ N·m pour le gradient de gravité, $5\times10^{-7}$ N·m pour le dipôle magnétique résiduel, $2.3\times10^{-7}$ N·m pour la traînée aérodynamique et $1.1\times10^{-7}$ N·m pour la pression de radiation solaire. Leur racine de la somme des carrés, $7.2\times10^{-7}$ N·m, remplirait une roue partant de zéro en

$$t_{sat} = \frac{H_{max}}{\tau} = \frac{0.030}{7.2\times10^{-7}} \approx 4.2\times10^{4}\ \text{s} = 11.6\ \text{h} \approx 7.3\ \text{orbites}$$

Mais l'essentiel de la perturbation est cyclique et s'annule de lui-même sur une orbite ; seul le terme aérodynamique est séculaire dans le repère orbital, et à lui seul il mettrait environ 36 heures, soit 23 orbites, à remplir une roue. Le moment cinétique s'accumule donc sur une journée plutôt que sur une orbite. Une roue qui grimpe vers son seuil en une seule orbite signale une perturbation qui n'a pas été prise en compte.

*[Source : subsystems/aocs.yaml reaction_wheels et disturbances ; scripts/D4_calc.py §I]*

**Seuils.** La fiche de gestion du moment cinétique (NOM-007) déclare un déchargement *obligatoire* dès qu'une roue dépasse 4500 tr/min (82 % de la limite) et *facultatif* quand toutes sont sous 3000 tr/min (55 %). La variable de décision est le moment cinétique du corps plutôt que la vitesse d'une roue isolée, car une pyramide à quatre roues peut faire tourner chaque roue vite sans moment cinétique net, et la fiche vérifie à la fin le moment cinétique du corps par rapport à la zone morte du déchargement.

**Durée.** Un déchargement magnétique prend bien plus longtemps que ne le laisse penser le couple instantané. Un magnétocoupleur ne peut produire de couple que perpendiculairement au champ magnétique local ; à chaque instant, seule la part du moment stocké perpendiculaire au champ peut donc être retirée, et le reste attend que la direction du champ balaie le satellite au fil de l'orbite. La configuration d'attitude enregistre sur le modèle des déchargements complets de 25 à 48 minutes, et la logique de bord abandonne au bout de 3600 s (environ deux tiers d'orbite) en déclarant le déchargement inefficace plutôt que de rester indéfiniment dans le mode de déchargement. Le planificateur réserve 30 minutes (entre 20 et 60). Piloter les magnétocoupleurs plus fort n'aide pas : cela retire plus vite la part perpendiculaire et laisse le moment cinétique bloqué le long du champ.

*[Source : subsystems/aocs.yaml magnetorquers.desaturation (délai maximal, zone morte, durées mesurées) ; planning/activity_types.yaml momentum_desaturation]*

**Règles de programmation.**

1. **Inscrire les déchargements au plan.** Un déchargement demande environ une demi-orbite sans prise de vue. Le déchargement est refusé en pointage fin et automatiquement inhibé pendant que la charge utile prend des images, pour qu'un déchargement ne puisse jamais prendre le pas sur une acquisition ; le plan doit lui laisser de la place.
2. **Préférer les hautes latitudes.** Le déchargement magnétique dépend de l'intensité et de la direction du champ local, plus fort près des pôles magnétiques. L'éclipse n'a pas d'importance : la pression de radiation solaire est la plus faible des perturbations.
3. **Ne pas commander de mode ensuite.** Le déchargement ramène le contrôle d'attitude au mode d'où il venait, et le satellite repasse de lui-même en pointage fin si c'était le mode commandé. Commander le mode nominal à la fin écrase le mode commandé par le sol et annule ce retour automatique.
4. **Ne pas interrompre prématurément un déchargement sain.** Attendre le délai maximal de bord, sauf si une vérification échoue réellement.

### 16.3.10 Le briefing avant passage

Les six calculs se rejoignent dans le briefing qui précède un passage suivi. Le directeur de vol attend six réponses, chacune en une phrase, et le briefing devrait durer deux minutes quand elles sont nettes. Le tableau 16.7 montre un briefing pour le passage à Iqaluit du §16.3.2. Les valeurs marquées comme exemples sont des lectures d'illustration ; les autres proviennent de la configuration.

**Tableau 16.7** — Un briefing avant passage pour le passage à Iqaluit du 20 août 2026, 13:46:50 UTC.

| Contrôle | Annonce sur la boucle | Calcul |
|---|---|---|
| Passage | « Iqaluit AOS 13:46:50, TCA plus quatre-six, LOS 13:56:10, maximum 71°, au-dessus de dix degrés pendant sept-vingt. Prévision vieille de deux heures. » | §16.3.2 |
| Puissance | « Sortie d'éclipse à 13:06, quarante minutes avant l'AOS. État de charge à l'AOS 94 % (exemple) ; prochaine éclipse après la LOS ; sortie prévue au-dessus de 80 %. » | §16.3.5 |
| Pointage | « Pointage total 0,021° (exemple), dans le seuil de 0,05 ; terme de contrôle dominant, comme prévu. » | §16.3.6 |
| Liaison | « Attendu environ 43 dB sur le palier haut à la plus courte distance. La référence de mise en service concorde à un dB près. » | §16.3.8 |
| Données | « Une image en file : 328 s avec marge pour 440 s au-dessus de dix degrés. Un seul vidage. » | §16.3.2 |
| Moment cinétique | « Roue la plus rapide 3400 tr/min (exemple), moment cinétique du corps faible ; pas de déchargement nécessaire sur cette orbite ; prochain déchargement réservé sur l'arc polaire dans deux orbites. » | §16.3.9 |

Si une réponse n'est pas nette, le briefing devient une décision : reporter le vidage, délester, recaler un programme, annoncer l'anomalie. Dans tous les cas, la décision est prise avant l'AOS.

---

## 16.4 Les fiches nominales

EOSAT-1 compte quatorze fiches nominales. Treize sont reproduites ci-dessous dans l'ordre du catalogue, chacune après un bref exposé de son objet et de la décision qui en est le cœur ; la quatorzième, les poussées de retrait (NOM-014), n'est exécutée qu'une fois, à la fin de la mission, et elle est reproduite au chapitre 19 avec les fiches de fin de vie qui la suivent. Les exposés donnent les raisons des étapes, qui figurent sur les fiches.

**Tableau 16.8** — Les fiches nominales d'EOSAT-1. Indicatifs tels qu'imprimés sur les fiches : DV, SYS (FDIR / Systèmes), EPS/TCS (Puissance et thermique), DYN (Dynamique du vol, SCAO), TT&C, CU (Opérations charge utile), PROP (Propulsion).

| Fiche | Titre | Responsable | Quand |
|---|---|---|---|
| NOM-001 | Ouverture de passage | TT&C | Chaque passage suivi |
| NOM-002 | Séance de prise de vue | CU | Chaque acquisition prévue |
| NOM-003 | Transmission des données au sol | TT&C | Passages au-dessus de 10° avec des produits à bord |
| NOM-004 | Planification de manœuvre | DYN | Compensation de traînée ou évitement de collision |
| NOM-005 | Configuration de la télémesure de servitude | SYS | Changements de phase ; campagnes particulières |
| NOM-006 | Chargement de logiciel | SYS | Selon les besoins, rarement |
| NOM-007 | Gestion du moment cinétique | DYN | Quand le moment cinétique des roues l'exige |
| NOM-008 | Synchronisation de l'horloge | SYS | Quand l'écart d'horloge dépasse la tolérance |
| NOM-009 | Bilan de santé de routine | DV | Chaque contact |
| NOM-010 | Transition d'éclipse | EPS/TCS | Chaque éclipse pendant une activité critique, et à titre de contrôle |
| NOM-011 | Changement de débit | TT&C | Avant et après chaque vidage |
| NOM-012 | Passation de consignes | DV | Chaque changement de quart |
| NOM-013 | Exécution de manœuvre | PROP | Chaque poussée autorisée |
| NOM-014 | Poussées de retrait en fin de vie (chapitre 19) | PROP | Une fois, à la fin de la mission |

*[Source : procedures/procedure_index.yaml ; champs lead des fiches]*

### 16.4.1 Ouverture de passage (NOM-001)

Chaque passage suivi commence par cette fiche, et rien d'autre ne se passe tant qu'elle ne s'est pas terminée par le tour de table d'aptitude du directeur de vol. La fiche confirme que la liaison est accrochée avec de la marge, que chaque sous-système est dans l'état attendu, qu'un jeu complet de télémesure de servitude a été recueilli et archivé, et que la charge utile est en attente si le plan de passage l'utilise. Le chapitre 5, §5.5.2, liste la condition de GO de chaque poste.

Ce sont ses sorties qui font l'utilité de la fiche. Un poste qui n'est pas GO répond en donnant la raison, et la fiche indique où aller : un EPS en mode survie ou un état de charge bas vers la fiche de mode survie EPS, un contrôle d'attitude dans son mode survie vers la fiche d'anomalie d'attitude. Le tour de table a des sorties définies, et c'est le moment où l'équipe s'accorde sur l'état avant de le modifier.

{{card NOM-001}}

### 16.4.2 Séance de prise de vue (NOM-002)

Une acquisition exige quatre conditions au même instant : la charge utile en mode imagerie, le plan focal refroidi et stable à sa consigne, le contrôle d'attitude en pointage fin avec une erreur totale dans le seuil et des vitesses angulaires stables, et la cible sous le satellite. La fiche existe pour les réunir dans l'ordre et confirmer chacune.

Le refroidisseur est l'élément à long délai. Il est éteint en mode attente et il lui faut six minutes et demie environ pour amener le plan focal à sa consigne ; la fiche l'allume donc au moins dix minutes avant la fenêtre. Le pointage fin a son propre contrôle d'aptitude à bord, qui en refuse l'entrée tant que le senseur, les roues, l'estimateur et le moment cinétique ne sont pas tous dans leurs limites ; la fiche demande ce contrôle plutôt que de commander le mode à l'aveugle. La charge utile refuse l'acquisition elle-même si le pointage fin ne tient pas ; ce refus est une protection qui fonctionne comme prévu.

Pendant que la charge utile prend des images, le contrôle d'attitude inhibe les déchargements automatiques du moment cinétique. La dernière étape de la fiche ramène la charge utile en attente, ce qui éteint le refroidisseur, et le contrôle d'attitude dans son mode de routine. Rester en pointage fin ferait échouer le déchargement suivant : le déchargement est refusé en pointage fin.

{{card NOM-002}}

### 16.4.3 Transmission des données au sol (NOM-003)

La fiche de transmission au sol rapatrie un produit image catalogué et prouve qu'il est arrivé intact. Elle monte le débit au palier haut, ouvre un transfert de gros volume de données pour le produit, en fait descendre les segments un à un, compare la somme de contrôle du produit reconstitué avec celle annoncée par le satellite, et libère le débit haut avant la LOS. Le chapitre 7, §7.7.5, l'utilise comme exemple de fiche nominale.

Le palier haut se mérite. À bord, il exige l'antenne déployée (opération faite une fois, en mise en service) et le mode de liaison descendante réglé ; au sol, il n'est utilisé qu'au-dessus de 10°. L'attente de la fiche avant le transfert est le moment où l'équipe confirme ces trois conditions et la marge. Sa branche pendant le transfert est la chute de la marge sous 2 dB, à laquelle le transfert s'arrête proprement plutôt que de corrompre le produit. Le produit reste à bord jusqu'à ce que le sol l'ait confirmé ; la fiche qui transmet ne supprime pas.

{{card NOM-003}}

### 16.4.4 Planification de manœuvre (NOM-004)

Les manœuvres sont planifiées sur une fiche et exécutées sur une autre, parce qu'elles relèvent d'autorités et d'échelles de temps différentes. NOM-004 en est la moitié planification : la dynamique du vol conçoit la poussée (incrément de vitesse, direction, époque, orbite prévue et décalages des passages, §16.3.4) ; l'ingénieur propulsion confirme la santé du système ; le directeur de vol autorise ; la poussée est chargée à bord sous forme de télécommandes datées.

La protection principale de la fiche est un plancher. Le budget d'incrément de vitesse restant doit dépasser la poussée prévue plus une réserve gardée pour l'évitement de collision, et la réserve de retrait est protégée pendant toute la mission (chapitre 9, §9.5.1). Une poussée de routine qui entamerait l'une ou l'autre est refusée. L'état de charge doit aussi permettre la chauffe du réservoir, qui coûte environ 4 Wh, la part de batterie d'un arc de 60 W au soleil (environ 6 Wh), et respecter la limite d'état de charge propre au verrouillage d'armement. Tout indicateur de santé de la propulsion qui n'est pas nominal renvoie d'abord l'équipe vers la fiche d'anomalie de propulsion.

{{card NOM-004}}

### 16.4.5 Configuration de la télémesure de servitude (NOM-005)

Les cadences de télémesure de servitude sont une ressource. Chaque rapport activé coûte de la capacité de liaison descendante et de la place en mémoire ; chaque rapport désactivé est une lacune si quelque chose tourne mal. La fiche de configuration modifie les rapports activés et leur cadence, pour une phase, une campagne ou un schéma de contacts, et vérifie que les nouveaux rapports arrivent aux cadences attendues.

Les décisions qu'elle sert sont celles du §16.3.7 : quels rapports doivent être actifs pour qu'une lacune puisse être reconstituée, jusqu'où la mémoire peut se remplir entre les passages, et combien de temps prendra la restitution. La fiche rappelle aussi que le logiciel applicatif démarre avec seulement la télémesure de servitude de puissance et de balise activée ; après tout redémarrage, les rapports doivent être réactivés.

{{card NOM-005}}

### 16.4.6 Chargement de logiciel (NOM-006)

Charger un nouveau logiciel de vol est l'activité de routine la plus lourde de conséquences. Une image corrompue ou un démarrage raté pourrait laisser l'ordinateur de bord incapable d'exécuter son application. La fiche est donc construite comme une suite de conditions : un satellite en bonne santé et une marge de liaison supérieure à 6 dB avant de commencer ; les activités non critiques arrêtées et la charge utile en sécurité ; l'image chargée par segments ; la somme de contrôle comparée à celle du sol avant toute activation ; et, pour une image complète, un redémarrage volontaire sur le nouveau logiciel.

Le redémarrage a des conséquences que la fiche traite explicitement (chapitre 12, §12.1.2) : l'ordinateur passe par le chargeur d'amorçage, la phase de mission indique LEOP après le démarrage, les rapports de télémesure de servitude reviennent au jeu de démarrage et l'horloge repart de son époque. La fiche réactive les rapports, l'horloge est recalée avec la fiche d'horloge (NOM-008), et le directeur de vol redéclare la phase 6 avant la reprise de l'exploitation courante. L'image précédente est archivée au sol, car revenir en arrière signifie la charger à nouveau.

{{card NOM-006}}

### 16.4.7 Gestion du moment cinétique (NOM-007)

La fiche du moment cinétique applique les règles du §16.3.9 : évaluer le moment cinétique du corps et les vitesses des roues par rapport aux seuils, enregistrer l'attitude avant le déchargement, commander le déchargement, le regarder agir, et confirmer que le contrôle d'attitude est revenu de lui-même dans son mode commandé.

Deux points de la fiche vont à l'encontre de l'intuition et sont donc écrits sous forme d'étapes. Le déchargement est commandé depuis le mode nominal, car il est refusé en pointage fin. Et l'opérateur ne commande pas de mode à la fin : le retour est automatique, et une commande de mode écraserait l'intention du sol. L'état final de la fiche comprend l'erreur et les vitesses d'attitude revenues dans leurs limites de routine et les vitesses des roues sous le seuil facultatif.

{{card NOM-007}}

### 16.4.8 Synchronisation de l'horloge (NOM-008)

L'oscillateur de bord d'EOSAT-1 dérive d'environ 12 parties par million, soit à peu près une seconde par jour. Quand l'horloge est asservie au GPS, elle reste juste et cette fiche est un contrôle. Quand l'asservissement GPS est perdu (récepteur éteint, solution perdue, référence en maintien), l'horloge dérive, et la fiche mesure l'écart et le corrige par commande sol lorsqu'il dépasse 1 s. Le contrôle après correction accepte un résidu allant jusqu'à 1 s, car la commande de mise à l'heure porte des secondes entières et prend effet à la seconde de bord suivante, si bien qu'un réglage depuis le sol ne peut pas faire mieux qu'une seconde. Seul l'asservissement GPS apporte une précision inférieure à la seconde (LEOP-006).

La condition préalable de la fiche est celle qui compte le plus : aucune télécommande datée ne doit arriver à échéance dans la fenêtre de mise à jour, car un saut de temps décale chaque date enregistrée par rapport à l'horloge. Une commande datée d'une seconde que l'horloge saute, ou par laquelle elle passe deux fois, ne s'exécutera pas comme prévu. L'état final de la fiche comprend un nouveau contrôle du plan bord par rapport à l'horloge corrigée.

{{card NOM-008}}

### 16.4.9 Bilan de santé de routine (NOM-009)

Le bilan de santé ne commande rien. Il recueille chaque rapport de télémesure de servitude, contrôle chaque paramètre par rapport à ses limites, compare les valeurs avec celles du passage précédent et avec les tendances, consigne tout ce qui sort de l'ordinaire et fait un point au directeur de vol. Il est exécuté au moins une fois par contact.

Son but est la détection précoce. Les limites attrapent un paramètre qui a déjà dérapé ; les tendances en attrapent un qui est en train de déraper. Une température de batterie supérieure d'un degré à celle du même point de l'orbite la semaine précédente est dans les limites et mérite une note. C'est lors de ce contrôle que la plupart des anomalies de l'exploitation courante sont vues pour la première fois, bien avant qu'une alarme retentisse (chapitre 11, §11.3).

{{card NOM-009}}

### 16.4.10 Transition d'éclipse (NOM-010)

EOSAT-1 entre en éclipse à chaque orbite, et la plupart des éclipses n'exigent rien du sol. La fiche d'éclipse est exécutée quand une éclipse coïncide avec un élément qui la rend critique (une forte charge, une anomalie récente, une batterie froide, une campagne de manœuvres), et comme contrôle périodique que le satellite gère les éclipses comme il le faisait en mise en service.

Elle confirme l'état de charge avant l'entrée par rapport au calcul du §16.3.5 ; contrôle les réchauffeurs pour la phase froide ; éteint le refroidisseur s'il n'est pas nécessaire ; vérifie que le contrôle d'attitude passe la main à son mode éclipse, qui propage l'attitude sans les capteurs solaires ; suit la tension du bus pendant l'entrée ; et confirme que la production reprend rapidement après la sortie. Les critères d'abandon de la fiche sont ceux de puissance de l'échelle de sous-tension.

{{card NOM-010}}

### 16.4.11 Changement de débit (NOM-011)

L'échelle de débits compte trois paliers, et le satellite se tient sur le palier de routine. La fiche de changement de débit le fait monter pour un vidage et redescendre ensuite. Elle contrôle les conditions de bord du palier visé, règle le mode de liaison descendante pour le palier haut, commande le changement, confirme le nouveau débit et un taux d'erreur acceptable, et libère le palier haut après le vidage.

La règle qu'elle traduit est que le palier haut se mérite pour un but précis et se libère ensuite, au lieu de rester en place comme un meilleur débit. La fiche rappelle aussi la station : le démodulateur sol doit être reconfiguré pour le nouveau débit de symboles et la nouvelle modulation avant le changement, faute de quoi la liaison tombe au moment même où le satellite obéit. Si l'accrochage est perdu et n'est pas retrouvé en quelques secondes, la fiche revient au palier de routine.

{{card NOM-011}}

### 16.4.12 Passation de consignes (NOM-012)

La fiche de passation de consignes est une fiche rapide de cinq étapes qui transmettent l'état de la mission d'un directeur de vol au suivant : états des sous-systèmes, alarmes et anomalies, contacts à venir, plan bord, et déclaration formelle consignée par les deux. Le chapitre 5, §5.8, décrit le point de situation et son ordre. La règle qui compte le plus figure dans la condition préalable de la fiche plutôt que dans ses étapes : pendant une urgence en cours, le directeur de vol sortant garde l'autorité jusqu'à ce que la situation soit stable.

{{card NOM-012}}

### 16.4.13 Exécution de manœuvre (NOM-013)

La moitié exécution d'une manœuvre transforme le plan autorisé en poussée. Elle alimente la ligne de propulsion et chauffe le réservoir d'iode (environ 12 minutes pour atteindre la température d'armement de 80 °C, puis le thermostat maintient 85–95 °C, si bien que l'activité commence quelque 15 minutes avant l'arc) ; place le contrôle d'attitude dans un mode et une attitude compatibles avec la poussée ; charge, arme et exécute, avec un allumage de 60 s avant le faisceau ; suit la poussée par rapport à des critères d'abandon permanents qui n'exigent aucune décision du directeur de vol ; détermine la nouvelle orbite ; et met le système en sécurité.

Les verrouillages d'armement du chapitre 9, §9.5.3, sont la liste de contrôle du satellite lui-même : température du réservoir, iode, neutraliseur, mode et erreur d'attitude, état de charge, phase de mission et éclairement. Les règles propres de la fiche en ajoutent deux venant de l'équipe. Une poussée insuffisante est suivie d'une détermination d'orbite et d'une poussée de correction replanifiée, jamais d'une prolongation improvisée. Et la détermination d'orbite après la poussée est obligatoire même après un abandon, car une poussée partielle a tout de même modifié l'orbite, et chaque prévision de passage faite avant elle est désormais fausse de la quantité calculée au §16.3.4.

{{card NOM-013}}

### 16.4.14 Poussées de retrait en fin de vie (NOM-014)

La fiche de retrait est une fiche nominale parce qu'elle est planifiée dès le premier jour, mais elle n'est exécutée qu'une fois, et elle compte pour l'exploitation courante bien avant ce moment. Sa condition préalable réserve au moins 40 m/s d'incrément de vitesse (les 35,6 m/s des arcs de retrait plus une marge de dispersion), 170 h de durée de poussée et 500 allumages ; l'incrément de vitesse représente environ un neuvième des 354 m/s de capacité d'EOSAT-1, et ce sont la durée de poussée et les allumages qui limitent. Pour préserver cette réserve, la fiche de planification de manœuvre (NOM-004) protège un plancher de retrait à chaque poussée de routine. La fiche elle-même, les arcs qu'elle exécute et les fiches de passivation qui la suivent figurent au chapitre 19, §19.9.

*[Source : procédure NOM-014 (incrément de vitesse de retrait, réserve) ; subsystems/prop.yaml (politique de réserve) ; journal des valeurs (capacité d'incrément de vitesse de 354,3 m/s sur la pleine charge)]*

---

## 16.5 Des exploitation courante économes et attentives

Une mission qui exécute la même journée pendant des années doit rendre cette journée assez économe pour durer des années, et assez attentive pour que le satellite ne soit pas perdu un mardi ordinaire. Trois pratiques servent ces deux objectifs.

**Automatiser ce qui est fréquent, décidable à partir de la télémesure et peu coûteux en cas d'erreur.** La programmation des passages, la collecte de la télémesure de servitude, le bilan de santé par rapport aux limites et les vidages sur des passages dégagés remplissent les trois conditions et sont les premiers candidats (chapitre 7, §7.3.2). Un chargement de logiciel, une manœuvre et le retrait n'en remplissent aucune et restent entre des mains humaines. Entre les deux se trouvent le déchargement du moment cinétique, la correction d'horloge et le changement de débit : fréquents et décidables, mais chacun avec un piège qu'il fallait une personne pour voir. Les automatiser est une décision de conception qui exige sa propre validation.

**Laisser les tendances faire la surveillance.** Les valeurs de référence de la mise en service, les tendances des bilans de santé et les revues périodiques (chapitre 11) détectent des évolutions lentes qu'aucune limite n'attrape. Une équipe qui lit ses tendances chaque semaine verra un élément qui se dégrade, une roue qui chauffe ou une horloge qui dérive avant que le satellite se protège.

**Maintenir l'équipe à niveau.** L'exploitation courante est le moment où les compétences s'émoussent (chapitre 13, §13.3.4). Une équipe qui n'a pas exécuté de fiche de contingence depuis six mois devrait en exécuter une sur le simulateur avant d'avoir à le faire pour de vrai, et les fiches nominales rares (chargement de logiciel, exécution de manœuvre, retrait) sont répétées avant chaque utilisation.

---

## Synthèse

| Thème | Point clé |
|---|---|
| Objectifs | Livrer l'imagerie au rythme prévu tout en gardant le satellite en bonne santé ; jugés sur le retour de données, la disponibilité, les tendances, l'orbite et le coût |
| État de routine | Phase 6 ; pointage nadir nominal sur quatre roues ; charge utile en attente, refroidisseur éteint ; palier de routine ; rien laissé ouvert ; chaque fiche y revient |
| La journée | 15,24 orbites, environ 51 passages (42 au-dessus de 10°), 15 éclipses de 33–35 min ; passages de 7,5 min en moyenne, jamais plus d'environ 9,5 |
| Le passage | Briefing, NOM-001 avec son tour de table, NOM-009, l'activité prévue, libération et journal, rapport de passage ; beaucoup de passages sans surveillance |
| Horaires de passage | Passage à la verticale de 9,3 min avec un masque de 5° ; un passage prévu de plus de 9,5 min est faux ; une image tient dans l'arc au-dessus de 10°, deux non |
| Manœuvres | +1 m/s prograde : +1,8 km, +2,2 s par orbite, arrivée environ 34 s plus tard au bout d'un jour ; 500 m le long de la trace en 3 orbites demandent environ 10 mm/s |
| SoC en éclipse | Environ 13 points par éclipse un jour nominal (0,38 %/min) ; entrer au-dessus d'environ 59 % pour sortir au-dessus du premier niveau de délestage |
| Pointage | 0,022° au total pour un seuil de 0,05° ; le terme de contrôle représente 90 % du budget ; environ 200 m au sol |
| TM différée | 2,3 paquets/s ; la mémoire contient 2,2 h ; une orbite est restituée en 70 s au débit haut et en 9 min au débit de routine |
| Liaison | Des dizaines de dB de marge partout ; les seuils des fiches sont des contrôles de cohérence ; écarts entre paliers de 12,0 et 10,5 dB |
| Moment cinétique | 0,030 N·m·s par roue ; se remplit en une journée ; les déchargements durent 25–48 min, refusés en pointage fin, inhibés pendant la prise de vue ; ne jamais commander de mode ensuite |
| Fiches | Quatorze fiches nominales (NOM-014 reproduite au chapitre 19) ; le débit haut se mérite et se libère ; manœuvres planifiées et exécutées sur des fiches distinctes ; redémarrage après chargement : réactiver, recaler, redéclarer |

---

## Exercices

1. **Cohérence d'un passage.** Un programme indique un passage à Svalbard de 10 min 40 s avec une élévation maximale de 8° et un vidage prévu. Listez toutes les raisons pour lesquelles l'entrée ne peut pas être juste ou ne peut pas être exécutée comme prévu, et dites ce que vous demanderiez à la dynamique du vol.

2. **Calcul de masque.** Calculez le passage le plus long possible pour EOSAT-1 avec des masques d'élévation de 0°, 5°, 10° et 20°, ainsi que le temps passé au-dessus de 10° lors d'un passage à la verticale. Quelle part du passage à la verticale est utilisable pour un vidage au débit haut ?

3. **Calage d'une poussée.** Une poussée prograde de compensation de traînée de 0,85 m/s est exécutée à 10:00 UTC. Un vidage daté avait été programmé d'après l'ancienne prévision pour un passage 30 heures plus tard, 60 s après l'AOS. Le vidage commencera-t-il avant ou après la nouvelle AOS, et de combien ? Faut-il recaler le vidage ? Montrez vos calculs et précisez la convention de signe.

4. **Phasage.** Une conjonction est prévue dans 2,5 orbites. La dynamique du vol veut 400 m de séparation le long de la trace. Estimez l'incrément de vitesse, la durée de poussée et la masse d'iode consommée (poussée 0,80 mN, Isp 1165 s, masse humide 12,378 kg). Que coûterait la même séparation si la poussée attendait une orbite de plus ?

5. **Éclipse.** Le satellite entre dans une éclipse de 35 minutes avec un état de charge de 68 %, le refroidisseur en marche pour une séance de prise de vue prévue juste après la sortie d'éclipse. Estimez l'état de charge et la tension à vide en sortie, et dites si un seuil de protection est menacé. Que conseilleriez-vous au directeur de vol ?

6. **Pointage.** L'erreur de pointage totale publiée est de 0,045° et le terme de connaissance de 0,040°. Quel terme domine, en quoi cela diffère-t-il du tableau 16.5, et que contrôleriez-vous en premier ? Laisseriez-vous l'acquisition se faire ?

7. **Télémesure différée.** Une indisponibilité de station retire Svalbard du réseau pendant une journée, et le plus long intervalle entre contacts passe à 110 minutes. Avec tous les rapports de télémesure de servitude activés, la mémoire couvre-t-elle encore la lacune ? Combien de temps prendra la restitution de cette lacune à chaque palier, et sur quels passages la réserveriez-vous ?

8. **Liaison.** Lors d'un passage à 35° au-dessus d'Inuvik (G/T 22,0 dB/K), la console TT&C annonce une marge de 41 dB sur le palier de routine. Estimez la marge attendue à partir du tableau 16.6 et de la différence de G/T, décidez si la valeur est normale, et listez les trois premières choses à contrôler si elle ne l'est pas.

9. **Moment cinétique.** Sur trois jours, la vitesse de la roue la plus rapide relevée lors du bilan de santé de chaque matin est de 2200, 3100 et 4300 tr/min, sans déchargement entre-temps. Estimez le taux d'accumulation, comparez-le au §16.3.9, et décidez quand le prochain déchargement doit être programmé et à quel endroit de l'orbite.

10. **Automatisation.** Pour chacune des fiches NOM-003, NOM-007, NOM-008 et NOM-011, décidez si elle doit s'exécuter sans surveillance en exploitation courante, à l'aide des trois conditions du §16.5. Pour chacune de celles que vous automatisez, nommez une condition dans laquelle l'automatisation doit s'arrêter et appeler une personne.

---

## Références

1. Newland, F., *Concurrent Spacecraft Design*, manuel ouvert (CC BY 4.0), 2027, chapitres 10, 11 et 18.
2. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 31 July 2008, clause 5.8.2.3 (routine mission operations). [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
3. ECSS, *Space engineering — Telemetry and telecommand packet utilization* (ECSS-E-ST-70-41C), ECSS Secretariat, ESA-ESTEC, 15 April 2016. [https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/](https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/)
4. CCSDS, *Space Packet Protocol* (CCSDS 133.0-B-2, Blue Book), CCSDS, 2020, §4.1.3 (packet sequence count). [https://ccsds.org/Pubs/133x0b2e2.pdf](https://ccsds.org/Pubs/133x0b2e2.pdf)
