# Chapitre 8 — Architecture de mission : segments, interfaces et bilans d'ingénierie

> **Lectures préalables conseillées.** NASA *Systems Engineering Handbook* §4.4 (*Design Solution Definition*) et §6.3 (*Interface Management*) ; ECSS-E-ST-10-24C Rev.1 (gestion des interfaces) ; ECSS-E-ST-10C Rev.1 §5.4.1.2 et philosophie des marges de l'ESA pour les études d'évaluation (SRE-PA/2011.097) ; SMAD4 §6.2 et chap. 14. Ce chapitre suppose que les exigences (chapitre 5), les fonctions (chapitre 6) et une orbite (chapitre 7) ont été définies.

## Objectifs d'apprentissage

À la fin de ce chapitre, vous serez en mesure de :

1. décomposer une mission spatiale en ses segments constitutifs (spatial, sol, lancement, utilisateur) ;
2. construire un schéma fonctionnel de l'architecture du système faisant apparaître les frontières des sous-systèmes ;
3. identifier et classer toutes les interfaces entre sous-systèmes à l'aide d'une matrice N², et détecter les conflits d'interface ;
4. rédiger des exigences d'interface formelles pour les paires de sous-systèmes critiques ;
5. construire un bilan de masse selon la politique de marges à deux niveaux de l'ECSS, ainsi qu'un bilan de puissance par mode ;
6. interpréter un ensemble d'indicateurs de bilan (marge par bilan, marge par mode) et décider si une conception est bouclée.

---

## 8.1 Décomposition de la mission en segments

*[Source : NASA SEH sect. 4.4 ; ECSS-E-ST-10C Rev.1 sect. 5.4. Lecture complémentaire : SMAD4, §4.1.]*

Toute mission spatiale se décompose en segments, chacun doté de fonctions et d'interfaces propres. Le chapitre 4, §4.8.1, a présenté les segments au niveau du ConOps ; la présente section en constitue le traitement de référence. La figure 8.1 montre les quatre segments et les liens qui les relient.

<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 300" style="max-width:540px; font-family: Montserrat, sans-serif;">
  <rect x="6" y="6" width="230" height="104" rx="8" fill="#dbeafe" stroke="#2563eb" stroke-width="2"/>
  <text x="121" y="28" text-anchor="middle" font-size="14" font-weight="bold" fill="#1e40af">Segment spatial</text>
  <text x="121" y="48" text-anchor="middle" font-size="12" fill="#1e40af">Plateforme</text>
  <text x="121" y="64" text-anchor="middle" font-size="12" fill="#1e40af">Instrument(s) de charge utile</text>
  <text x="121" y="80" text-anchor="middle" font-size="12" fill="#1e40af">Sous-systèmes (EPS, SCAO…)</text>
  <text x="121" y="96" text-anchor="middle" font-size="12" fill="#1e40af">Logiciel de vol</text>
  <rect x="304" y="6" width="230" height="72" rx="8" fill="#fef3c7" stroke="#d97706" stroke-width="2"/>
  <text x="419" y="28" text-anchor="middle" font-size="14" font-weight="bold" fill="#92400e">Segment lancement</text>
  <text x="419" y="48" text-anchor="middle" font-size="12" fill="#92400e">Lanceur</text>
  <text x="419" y="64" text-anchor="middle" font-size="12" fill="#92400e">Déployeur (p. ex. ISIPOD)</text>
  <rect x="6" y="190" width="230" height="104" rx="8" fill="#dcfce7" stroke="#16a34a" stroke-width="2"/>
  <text x="121" y="212" text-anchor="middle" font-size="14" font-weight="bold" fill="#166534">Segment sol</text>
  <text x="121" y="232" text-anchor="middle" font-size="12" fill="#166534">Station(s) sol</text>
  <text x="121" y="248" text-anchor="middle" font-size="12" fill="#166534">Centre de contrôle</text>
  <text x="121" y="264" text-anchor="middle" font-size="12" fill="#166534">Traitement des données</text>
  <text x="121" y="280" text-anchor="middle" font-size="12" fill="#166534">Équipe d'opérations</text>
  <rect x="304" y="190" width="230" height="72" rx="8" fill="#fce7f3" stroke="#db2777" stroke-width="2"/>
  <text x="419" y="212" text-anchor="middle" font-size="14" font-weight="bold" fill="#9d174d">Segment utilisateur</text>
  <text x="419" y="232" text-anchor="middle" font-size="12" fill="#9d174d">Utilisateurs finaux</text>
  <text x="419" y="248" text-anchor="middle" font-size="12" fill="#9d174d">Produits de données</text>
  <line x1="304" y1="42" x2="246" y2="42" stroke="#d97706" stroke-width="2"/>
  <path d="M237.0,42.0 L246.0,37.5 L246.0,46.5 Z" fill="#d97706"/>
  <text x="270" y="34" text-anchor="middle" font-size="12" fill="#b45309">déploie</text>
  <line x1="121" y1="120" x2="121" y2="180" stroke="#64748b" stroke-width="2" stroke-dasharray="6,3"/>
  <path d="M121.0,111.0 L125.5,120.0 L116.5,120.0 Z" fill="#64748b"/>
  <path d="M121.0,189.0 L116.5,180.0 L125.5,180.0 Z" fill="#64748b"/>
  <text x="132" y="146" font-size="12" fill="#475569">liaison RF : TM, TC</text>
  <text x="132" y="161" font-size="12" fill="#475569">et données utiles</text>
  <line x1="236" y1="228" x2="294" y2="228" stroke="#64748b" stroke-width="2"/>
  <path d="M303.0,228.0 L294.0,232.5 L294.0,223.5 Z" fill="#64748b"/>
  <text x="270" y="220" text-anchor="middle" font-size="12" fill="#475569">données</text>
</svg>

**Figure 8.1** — Les quatre segments de la mission et leurs principaux liens : le segment lancement déploie le segment spatial ; les segments spatial et sol échangent télémesures, télécommandes et données par liaison RF ; le segment sol livre les produits de données au segment utilisateur.

| Segment | Éléments | Interfaces principales |
|---------|----------|---------------|
| **Spatial** | Plateforme, charge utile, logiciel de vol | Vers le sol (RF), vers le lancement (mécanique/électrique) |
| **Sol** | Station sol, CCM, traitement des données | Vers l'espace (RF), vers l'utilisateur (réseau) |
| **Lancement** | Lanceur, déployeur, adaptateur | Vers l'espace (mécanique, inhibitions électriques) |
| **Utilisateur** | Utilisateurs finaux, applications, consommateurs de données | Vers le sol (produits de données) |

Le segment sol est conçu au chapitre 17 et exploité au chapitre 18 ; l'interface avec le lancement (déployeur, inhibitions, *CubeSat Design Specification*) est traitée avec la structure au chapitre 12.

---

## 8.2 Schéma fonctionnel de l'architecture du système

Le schéma fonctionnel du système montre l'architecture interne du segment spatial : tous les sous-systèmes et leurs liaisons de données, d'alimentation et mécaniques. La figure 8.2 présente l'architecture CubeSat de référence utilisée pour l'exemple fil rouge du CubeSat 3U d'observation de la Terre (EOSat-3U) tout au long des chapitres 9 à 12.

<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 430" style="max-width:540px; font-family: Montserrat, sans-serif;">
  <rect x="6" y="6" width="528" height="372" rx="10" fill="none" stroke="#94a3b8" stroke-width="1.5" stroke-dasharray="8,4"/>
  <line x1="20" y1="104" x2="520" y2="104" stroke="#dc2626" stroke-width="2.5"/>
  <line x1="95" y1="70" x2="95" y2="104" stroke="#dc2626" stroke-width="2.5" stroke-dasharray="none"/>
  <line x1="445" y1="70" x2="445" y2="104" stroke="#dc2626" stroke-width="1.2" stroke-dasharray="4,3"/>
  <line x1="95" y1="104" x2="95" y2="262" stroke="#dc2626" stroke-width="1.2" stroke-dasharray="4,3"/>
  <line x1="445" y1="104" x2="445" y2="262" stroke="#dc2626" stroke-width="1.2" stroke-dasharray="4,3"/>
  <line x1="300" y1="104" x2="300" y2="156" stroke="#dc2626" stroke-width="1.2" stroke-dasharray="4,3"/>
  <line x1="170" y1="70" x2="215" y2="156" stroke="#64748b" stroke-width="1.6"/>
  <line x1="370" y1="70" x2="325" y2="156" stroke="#64748b" stroke-width="1.6"/>
  <line x1="170" y1="278" x2="200" y2="212" stroke="#64748b" stroke-width="1.6"/>
  <line x1="370" y1="278" x2="340" y2="212" stroke="#64748b" stroke-width="1.6"/>
  <line x1="270" y1="318" x2="270" y2="212" stroke="#64748b" stroke-width="1.6"/>
  <rect x="110" y="82" width="320" height="17" fill="white"/>
  <text x="270" y="95" text-anchor="middle" font-size="12" font-weight="bold" fill="#dc2626">bus d'alimentation (3,3 V, 5 V, batterie)</text>
  <rect x="14" y="20" width="196" height="50" rx="6" fill="#dbeafe" stroke="#2563eb" stroke-width="2"/>
  <text x="112.0" y="41" text-anchor="middle" font-size="13" font-weight="bold" fill="#1e40af">EPS</text>
  <text x="112.0" y="59" text-anchor="middle" font-size="12" fill="#1e40af">GS + batterie + régulateur</text>
  <rect x="344" y="20" width="182" height="50" rx="6" fill="#fce7f3" stroke="#db2777" stroke-width="2"/>
  <text x="435.0" y="41" text-anchor="middle" font-size="13" font-weight="bold" fill="#9d174d">Charge utile</text>
  <text x="435.0" y="59" text-anchor="middle" font-size="12" fill="#9d174d">télescope / capteur</text>
  <rect x="160" y="156" width="220" height="56" rx="6" fill="#fef3c7" stroke="#d97706" stroke-width="2"/>
  <text x="270.0" y="177" text-anchor="middle" font-size="13" font-weight="bold" fill="#92400e">OBC / gestion des données</text>
  <text x="270.0" y="195" text-anchor="middle" font-size="12" fill="#92400e">bus I²C / SPI / CAN</text>
  <rect x="20" y="262" width="150" height="50" rx="6" fill="#dcfce7" stroke="#16a34a" stroke-width="2"/>
  <text x="95.0" y="283" text-anchor="middle" font-size="13" font-weight="bold" fill="#166534">SCAO</text>
  <text x="95.0" y="301" text-anchor="middle" font-size="12" fill="#166534">RW + MTQ + ST + SS</text>
  <rect x="370" y="262" width="150" height="50" rx="6" fill="#e0e7ff" stroke="#4f46e5" stroke-width="2"/>
  <text x="445.0" y="283" text-anchor="middle" font-size="13" font-weight="bold" fill="#3730a3">TT&amp;C (télécom)</text>
  <text x="445.0" y="301" text-anchor="middle" font-size="12" fill="#3730a3">TX + RX + antenne</text>
  <rect x="170" y="318" width="200" height="50" rx="6" fill="#fef9c3" stroke="#ca8a04" stroke-width="2"/>
  <text x="270.0" y="339" text-anchor="middle" font-size="13" font-weight="bold" fill="#854d0e">Thermique</text>
  <text x="270.0" y="357" text-anchor="middle" font-size="12" fill="#854d0e">réchauffeurs, MLI, radiateurs</text>
  <line x1="10" y1="396" x2="34" y2="396" stroke="#dc2626" stroke-width="2.5"/><text x="40" y="400" font-size="12" fill="#333">bus d'alimentation</text>
  <line x1="10" y1="414" x2="34" y2="414" stroke="#dc2626" stroke-width="1.2" stroke-dasharray="4,3"/><text x="40" y="418" font-size="12" fill="#333">alimentation</text>
  <line x1="200" y1="396" x2="224" y2="396" stroke="#64748b" stroke-width="1.6"/><text x="230" y="400" font-size="12" fill="#333">liaison de données</text>
  <rect x="200" y="408" width="24" height="12" fill="none" stroke="#94a3b8" stroke-width="1.2" stroke-dasharray="4,2"/><text x="230" y="418" font-size="12" fill="#333">structure (primaire + secondaire)</text>
</svg>

**Figure 8.2** — Schéma fonctionnel du système d'un CubeSat de référence : l'OBC au centre du bus de données, l'EPS qui alimente chaque sous-système par un bus d'alimentation régulé, et la structure qui les enveloppe tous.

### 8.2.1 Rôle des sous-systèmes (référence CubeSat)

| Sous-système | Abréviation | Fonction principale | Fraction de masse typique |
|-----------|-------------|-----------------|----------------------|
| **Charge utile** | PL | Détection ou communication propre à la mission | 25–40 % |
| **Sous-système d'alimentation électrique** | EPS | Produire, stocker et distribuer l'énergie électrique | 15–25 % |
| **Contrôle d'attitude et d'orbite** | AOCS | Déterminer et contrôler l'attitude ; connaissance de l'orbite | 8–15 % |
| **Télécommunications (TTC)** | LINK / TTC | Liaison descendante de télémesure, liaison montante de télécommande, liaison descendante des données | 5–10 % |
| **Calculateur de bord** | OBC / C&DH | Exécution des commandes, gestion des données, logiciel de vol | 2–5 % |
| **Contrôle thermique** | TCS | Maintenir tous les composants dans leurs limites de température | 1–5 % |
| **Structure** | STR | Soutien mécanique, cheminement des charges du lancement, conformité au CDS | 15–25 % |
| **Propulsion** | PROP | Manœuvres orbitales, désorbitation (si nécessaire) | 0–15 % |
| **Harnais** | HAR | Interconnexions électriques | 3–7 % |

*[Source : fourchettes indicatives établies pour ce livre et cohérentes avec les budgets d'EOSat-3U et d'UniSat-1 des §8.4.2 et §8.5 ; elles ne sont pas tirées d'un tableau publié, et une conception réelle les remplace par son propre budget ascendant.]*

---

## 8.3 La matrice d'interfaces N²

*[Source : NASA SEH sect. 6.3 — Interface Management ; ECSS-E-ST-10-24C Rev.1]*

Les problèmes d'interface sont une cause fréquente d'échec à l'intégration ; c'est pourquoi le NASA SEH fait de la gestion des interfaces un processus à part entière : « The definition, management, and control of interfaces are crucial to successful programs or projects » (la définition, la gestion et la maîtrise des interfaces sont essentielles à la réussite des programmes et des projets). La matrice N², largement utilisée dans la pratique de la conception concourante à la NASA et à l'ESA, est l'outil de référence pour recenser tôt chaque interface, avant que l'intégration ne révèle celles qui avaient été oubliées. Cette section constitue le traitement de référence du manuel ; le chapitre 15 revient sur les interfaces en tant que source de risque.

### 8.3.1 Structure de la matrice N²

Pour un système de $N$ sous-systèmes, la matrice N² est une grille $N \times N$ dans laquelle :

- les **cellules diagonales** contiennent les noms des sous-systèmes (EPS, SCAO, télécom, thermique, structure, propulsion, OBC, charge utile) ;
- les **cellules hors diagonale** contiennent les interfaces entre sous-systèmes ;
- la **cellule $(i, j)$** = ce que le sous-système $i$ fournit AU sous-système $j$ (lecture en ligne) ;
- la **cellule $(j, i)$** = ce que le sous-système $j$ fournit AU sous-système $i$ (lecture en colonne).

Pour 8 sous-systèmes, on compte $8 \times 7 / 2 = 28$ paires d'interfaces potentielles (56 cellules orientées). Un CubeSat typique compte 18 à 22 paires actives.

### 8.3.2 Un exemple à six sous-systèmes

Le tableau ci-dessous est une matrice N² complète pour un CubeSat à six sous-systèmes. Chaque cellule se lit « ce que le sous-système de la ligne fournit au sous-système de la colonne ».

| DE ↓ / VERS → | EPS | OBC | SCAO | TTC | Charge utile | Structure |
|---|---|---|---|---|---|---|
| **EPS** | *[EPS]* | Bus 28 V ; 5 V régulé ; HK I²C | Bus 28 V ; 5 V régulé ; HK I²C | Bus 28 V ; 5 V régulé ; HK I²C | Bus 28 V ; 5 V régulé ; HK I²C | Boulons de fixation |
| **OBC** | Commandes d'alimentation ; télémesure | *[OBC]* | Commandes (I²C/SPI) | Données TC (UART) | Commandes (SPI/UART) | — |
| **SCAO** | Demande d'alimentation | Données d'attitude ; HK du SCAO | *[SCAO]* | Attitude pour le pointage de l'antenne | Données d'attitude pour le pointage | Fixation ; vibrations |
| **TTC** | Demande d'alimentation | Données reçues ; transfert des commandes | — | *[TTC]* | — | Fixation de l'antenne |
| **Charge utile** | Demande d'alimentation | Données scientifiques ; HK de la charge utile | Demande de pointage | — | *[Charge utile]* | Dégagement du champ de vue |
| **Structure** | — | — | Fixation des capteurs | Fixation de l'antenne | Fixation de la charge utile | *[Structure]* |

**Tableau 8.1** — Matrice N² d'un CubeSat à six sous-systèmes. Ligne = source, colonne = destination.

### 8.3.3 Types d'interfaces

Chaque entrée de la matrice est étiquetée par un ou plusieurs types d'interfaces. Les codes à une lettre ci-dessous sont utilisés dans tout le manuel (le chapitre 15 emploie les mêmes codes dans le registre des risques d'interface).

| Type | Code | Description | Exemples |
|------|------|-------------|----------|
| **Mécanique** | M | Fixation physique, charges, tolérances d'alignement, tresses thermiques, pions d'alignement | Fixation de la charge utile sur une face de la structure |
| **Électrique / alimentation** | E | Connexions d'alimentation, tension du bus, lignes commutées | Bus 28 V, 5 V régulé, lignes commutées vers tous les sous-systèmes |
| **Thermique** | T | Chemins de transfert de chaleur, couplages conductif et radiatif | Chaleur dissipée par le transpondeur vers le panneau radiateur |
| **Données** | D | Bus numérique (I²C, SPI, UART, CAN, RS-422) | Commandes de l'OBC vers le contrôleur SCAO |
| **RF** | R | Chemins RF intentionnels (câble coaxial, guide d'ondes) et couplage électromagnétique | Couplage des émissions de l'émetteur dans le récepteur de la charge utile |
| **Optique** | O | Chemins lumineux, dégagement du champ de vue, lumière parasite | Dégagement du champ de vue du senseur stellaire par rapport au générateur solaire |
| **Logiciel** | S | Interfaces de commande, définitions des paquets de télémesure, transitions de mode | Dictionnaire des commandes OBC-SCAO |

**Tableau 8.2** — Codes des types d'interfaces utilisés dans tout le manuel.

La figure 8.3 montre une matrice N² en couleurs pour un CubeSat 6U à huit sous-systèmes utilisant ces codes. On remarque que la ligne Alimentation est presque entièrement de type E (chaque sous-système consomme de la puissance), que la ligne et la colonne Données/OBC sont majoritairement de type D, et que les rares entrées M, T, R et O sont celles que l'on risque le plus d'oublier.

![Matrice d'interfaces N² d'un CubeSat 6U.](../assets/figures/fig_n2_matrix.png)

**Figure 8.3** — Matrice d'interfaces N² illustrative d'un CubeSat 6U à huit sous-systèmes, colorée selon le type d'interface (M mécanique, E électrique, T thermique, D données, R RF, O optique, S logiciel ; tableau 8.2). Les cellules diagonales nomment les sous-systèmes ; les cellules hors diagonale se lisent ligne → colonne.

### 8.3.4 Préoccupations courantes aux interfaces d'un CubeSat

| Paire d'interfaces | Types | Préoccupation principale |
|----------------|-------|-------------|
| EPS ↔ SCAO | E | Compatibilité de la tension du bus ; appel de puissance crête des roues de réaction |
| EPS ↔ télécom | E | Demande de puissance crête de l'émetteur (~6–10 W) ; affectation des lignes commutées |
| EPS ↔ thermique | E, T | Couplage thermique du générateur solaire ; concurrence entre surfaces de radiateur et de générateur solaire sur les faces externes |
| EPS ↔ charge utile | E | Commutation de la puissance crête ; coordination des rapports cycliques |
| Structure ↔ SCAO | M | Alignement du montage des roues de réaction et du senseur stellaire ; isolation vibratoire |
| Structure ↔ charge utile | M, O | Stabilité d'alignement de la charge utile ; dégagement du champ de vue optique |
| OBC ↔ SCAO | D, S | Données d'attitude pour le pointage de la charge utile ; commandes de transition de mode |
| OBC ↔ télécom | D, S | Routage des paquets de télémesure ; distribution des télécommandes |
| OBC ↔ charge utile | D, S | Déclenchement de l'acquisition des données scientifiques ; commande de l'instrument |
| Télécom ↔ charge utile | R | **CEM :** émissions conduites/rayonnées de l'émetteur face à la sensibilité du récepteur de la charge utile |
| Télécom ↔ SCAO | R, O | Diagramme de rayonnement de l'antenne face au champ de vue du senseur stellaire ; coordination du pointage de l'antenne |
| Thermique ↔ charge utile | T | Besoin de refroidissement du détecteur ; limites de température de fonctionnement |
| SCAO ↔ charge utile | M | Microvibrations des roues de réaction face à la stabilité de pointage de la charge utile (gigue) |

### 8.3.5 Détection et résolution des conflits

Un **conflit d'interface** existe lorsque deux sous-systèmes ont des attentes incompatibles à leur frontière commune. Cas typiques :

- le sous-système A s'attend à fournir du 28 V, mais le sous-système B n'accepte que du 5 V (E) ;
- le sous-système A utilise l'I²C, mais le sous-système B ne dispose que du SPI ou du RS-422 (D) ;
- le sous-système A émet en bande S, mais l'antenne du sous-système B est en bande X (R) ;
- le sous-système A se monte sur la face +Z, mais la structure ne prévoit aucune fixation sur +Z (M).

Nombre de ces vérifications sont mécaniques (comparer les deux côtés de chaque cellule en tension, protocole, bande et emplacement), et un outil de conception concourante doté d'un moteur de contraintes les signale automatiquement à mesure que les équipements sont choisis. Les autres relèvent du jugement de l'ingénieur, et c'est là que la classification par gravité est utile.

**Classification par gravité :**

| Gravité | Description | Exemple | Action requise |
|----------|-------------|---------|----------------|
| **Critique** | La conception ne peut pas être bouclée sans résolution | CEM : le rayonnement de l'émetteur empêche le fonctionnement de la charge utile | À résoudre avant la PDR |
| **Majeur** | Incidence notable sur les marges de conception | La surface de radiateur entre en concurrence avec celle du générateur solaire | Plan de réduction exigé à la PDR |
| **Mineur** | Gérable par un ajustement mineur | Champ de vue du senseur stellaire partiellement masqué par l'antenne repliée | Analyse d'aménagement |

**Options de résolution :**

1. **Déplacer :** déplacer un composant pour éviter le conflit (p. ex. placer le senseur stellaire sur une autre face) ;
2. **Blinder/isoler :** ajouter un blindage CEM, des isolateurs de vibrations, une isolation thermique ;
3. **Partager dans le temps :** programmer les activités en conflit pour éviter leur simultanéité (p. ex. pas d'émission pendant la prise de vue) ;
4. **Accepter le risque :** consigner le risque résiduel et son incidence sur les marges dans le registre des risques (chapitre 15).

> **Exemple résolu — détection d'un conflit de protocole de données**
>
> *Problème :* l'OBC envoie ses commandes aux roues de réaction par I²C. L'ensemble de roues de réaction retenu (un Blue Canyon Technologies RWp100, cité comme exemple représentatif sans valoir recommandation) utilise le RS-422. La cellule (OBC → SCAO) de la matrice N² indique donc « commandes, I²C » d'un côté de la frontière et « commandes, RS-422 » de l'autre : c'est un conflit d'interface de type D.
>
> *Options de résolution :*
> 1. choisir une autre roue de réaction compatible I²C ;
> 2. ajouter un pont I²C/RS-422 (composant supplémentaire, avec sa masse, son coût et son point de défaillance) ;
> 3. choisir un autre OBC compatible RS-422.
>
> *Gravité :* majeure. La conception peut être bouclée avec l'option 2, mais au prix de la masse, du harnais et de la fiabilité. Le conflit est consigné dans le registre des interfaces avec sa résolution et son responsable, et la résolution devient une exigence d'interface (voir ci-dessous). Dans un outil de conception concourante disposant des données de protocole au niveau des équipements, ce conflit apparaît sous forme d'avertissement dès que la roue est sélectionnée.

### 8.3.6 Rédaction des exigences d'interface

Pour chaque interface importante, rédigez des exigences formelles sous la forme « doit » du chapitre 5. Le tableau 8.3 en donne des exemples pour trois interfaces ; la dernière consigne la solution retenue dans l'exemple résolu du §8.3.5.

| ID | Interface (type) | Exigence | Vérification |
|---|---|---|---|
| IR-PWR-001 | EPS ↔ tous les sous-systèmes (E) | « L'EPS doit fournir à tous les sous-systèmes des tensions de bus régulées de 3,3 V ± 0,1 V et 5,0 V ± 0,25 V. » | Essai |
| IR-PWR-002 | EPS ↔ tous les sous-systèmes (E) | « Aucun sous-système ne doit dépasser la puissance qui lui est allouée sans coordination avec l'EPS. » | Analyse (bilan de puissance), puis essai |
| IR-EMC-001 | Télécom ↔ charge utile, CEM (R) | « Les émissions conduites de l'émetteur (TX) doivent rester sous −60 dBm dans la bande du récepteur charge utile (1,5–1,6 GHz) en mode prise de vue. » | Essai |
| IR-EMC-002 | Télécom ↔ charge utile, CEM (R) | « L'émission (TX) et l'acquisition charge utile ne doivent pas fonctionner simultanément, sauf si IR-EMC-001 est vérifiée par essai. » | Revue de conception (règles d'exploitation) |
| IR-DAT-003 | OBC ↔ SCAO, données (D, E) | « L'OBC doit commander l'ensemble de roues de réaction par une liaison RS-422 à 115,2 kbit/s via le pont I²C/RS-422 ; le pont doit être alimenté par la ligne commutée AOCS. » | Essai |

**Tableau 8.3** — Exemples d'exigences d'interface, avec les codes de type d'interface du tableau 8.2 et une méthode de vérification proposée (chapitre 14).

---

## 8.4 Bilans d'ingénierie : masse et puissance

*[Source : ECSS-E-ST-10C Rev.1 sect. 5.4.1.2 ; ESA SRE-PA/2011.097 (philosophie des marges) ; NASA GSFC-STD-1000I, tableau 1.06-1. Lecture complémentaire : SMAD4, §6.2 et §14.5.]*

Les bilans d'ingénierie constituent l'ossature quantitative de la conception. Ils répondent à la question : **« Cette conception est-elle bouclée ? »**

### 8.4.1 Bilan de masse

> **Équations clés — bilan de masse**
>
> **Marge de masse :**
> $$\text{Marge}_{\%} = \frac{M_{\text{allocation}} - M_{\text{MEV}}}{M_{\text{allocation}}} \times 100\,\%$$
>
> où MEV = valeur maximale attendue (*Maximum Expected Value*) = CBE + marges de maturité (au niveau des équipements), à laquelle s'ajoute la marge au niveau système avant comparaison avec l'allocation.
>
> **Seuils d'état :** vert : > 20 % | orange : 10–20 % | rouge : < 10 % | dépassement : < 0 %

| Terme | Définition |
|------|-----------|
| **CBE** (meilleure estimation actuelle, *Current Best Estimate*) | Meilleure estimation de la masse réelle compte tenu des connaissances actuelles |
| **MEV** (valeur maximale attendue, *Maximum Expected Value*) | CBE + marge de maturité des équipements = masse attendue dans le cas le plus défavorable |
| **Marge de maturité des équipements** | Appliquée composant par composant selon la maturité de la conception (TRL / héritage en vol) |
| **Marge système** | Appliquée au niveau système, à titre de réserve de gestion, et décroissante au fil des phases du projet |

### 8.4.2 La politique de marges ESA/ECSS — deux niveaux

La philosophie des marges appliquée aux projets de l'ESA et de l'ECSS comporte **deux niveaux**, qui doivent tous deux être appliqués. D'abord, chaque équipement porte une **marge de maturité** qui dépend du degré de connaissance de sa masse ; ensuite, le projet porte une **marge au niveau système** sur la somme des MEV, qui dépend de la phase du cycle de vie (chapitre 1, §1.4). Le tableau 8.4 est l'énoncé unique de la politique utilisée dans tout le manuel ; la partie IV et les chapitres suivants y renvoient plutôt que de répéter les valeurs.

| Niveau | Base | Marge |
|-------|-------|--------|
| **Maturité des équipements** | Sur étagère, ayant volé, sans modification | 5 % |
| | Sur étagère avec modification mineure | 10 % |
| | Nouvelle conception ou modification majeure | 20 % |
| **Niveau système, par phase** | Phase 0 / A (concept, faisabilité) | 20 % |
| | Phase B (définition préliminaire ; à la PDR) | 10 % |
| | Phase C (définition détaillée ; à la CDR) | 5 % (2 % à la revue d'intégration système) |
| | Phase D (qualification et production ; masses mesurées) | 0 % (la marge doit rester ≥ 0) |

**Tableau 8.4** — Barème de référence des marges de masse utilisé dans ce manuel : marges de maturité des équipements (appliquées article par article pour obtenir la MEV) plus une marge au niveau système selon la phase (appliquée à la somme des MEV). Les marges de maturité de 5/10/20 % et la marge système de 20 % suivent la philosophie des marges de l'ESA pour les études d'évaluation (SRE-PA/2011.097), qui rattache les classes de maturité aux catégories d'équipement de l'ECSS-E-ST-10-02C ; les valeurs des phases B à D sont les marges de masse au niveau mission du tableau 1.06-1 de la norme NASA GSFC-STD-1000I (> 10 % à la PDR, > 5 % à la CDR, > 2 % à la SIR, 0 en phase D ; œuvre du gouvernement des États-Unis), qui demande aussi des marges de puissance, rapportées à la capacité en fin de vie, de > 25 / 20 / 15 / 10 / 5 % de la pré-phase A à la phase D. Le GSFC mesure la marge de masse par (masse admissible − masse prédite)/masse de base, alors que ce manuel applique la marge système à la somme des MEV ; à l'échelle d'un CubeSat, l'écart est faible. L'ECSS-E-ST-10C Rev.1 §5.4.1.2 laisse la politique de marges à l'accord entre client et fournisseur.

Les deux niveaux se cumulent. Pour une conception de phase A dans laquelle la plupart des équipements sont nouveaux (marge de maturité de 20 %), la provision totale au-dessus de la CBE est de $1.20 \times 1.20 - 1 \approx 44\,\%$ ; en phase C, avec des équipements en grande partie éprouvés en vol, elle tombe à environ $1.05 \times 1.05 - 1 \approx 10\,\%$, et en phase D, lorsque les masses sont mesurées, la provision au-dessus de la masse mesurée est consommée et il ne reste qu'une marge non négative par rapport à l'allocation. La figure 8.4 montre cette enveloppe qui se resserre, à côté d'une répartition typique de la masse à sec.

![Répartition de la masse et politique de marges de l'ECSS par phase.](../assets/figures/fig_mass_budget.png)

**Figure 8.4** — En haut : répartition typique de la masse à sec d'un engin spatial de la classe CubeSat de 8,5 kg (la structure, l'alimentation et la charge utile dominent). En bas : l'enveloppe des marges cumulées équipement + système selon la phase, qui montre comment la provision au-dessus de la CBE se réduit à mesure que la conception mûrit (tableau 8.4).

> **Exemple résolu — bilan de masse d'EOSat-3U (phase A)**
>
> Tous les équipements sont traités comme de nouvelles conceptions (marge de maturité de 20 %) ; marge système de 20 % (phase A).
>
> | Sous-système | CBE (kg) | Marge équip. (20 %) | MEV (kg) |
> |-----------|---------|---------------------|---------|
> | Charge utile | 1,50 | 0,30 | 1,80 |
> | EPS | 0,75 | 0,15 | 0,90 |
> | SCAO | 0,55 | 0,11 | 0,66 |
> | Télécom (TTC) | 0,25 | 0,05 | 0,30 |
> | OBC | 0,08 | 0,02 | 0,10 |
> | Thermique | 0,05 | 0,01 | 0,06 |
> | Structure | 0,35 | 0,07 | 0,42 |
> | Harnais | 0,15 | 0,03 | 0,18 |
> | **Total à sec** | **3,68** | | **4,42** |
> | Marge système (20 %) | | | **0,88** |
> | **MEV à sec + marge système** | | | **5,30** |
> | Ergols | | | 0,00 |
> | **Masse humide** | | | **5,30** |
> | **Allocation lanceur** | | | **6,00** (limite 3U) |
> | **Marge de masse** | | | **0,70 kg (11,7 %)**, orange |
>
> La CBE de 3,68 kg est l'estimation paramétrique que le chapitre 12 remplacera par une liste d'équipements ascendante.

### 8.4.3 Bilan de puissance par mode

Le bilan de puissance est calculé **mode opérationnel par mode opérationnel**, car tous les sous-systèmes ne consomment pas simultanément. Les modes sont ceux du ConOps (chapitre 4, §4.8.3 ; le tableau complet des modes, avec leurs transitions et les déclencheurs FDIR, figure au chapitre 18). Le tableau ci-dessous détaille la consommation par sous-système d'EOSat-3U ; ses totaux (survie 4 W, nominal 5 W, prise de vue 13,5 W, liaison descendante 10 W) sont les valeurs utilisées aux chapitres 4, 9 et 18.

| Sous-système | Survie (W) | Nominal (W) | Prise de vue (W) | Liaison descendante (W) | Éclipse (W) |
|-----------|---------|---------|-------------|-------------|-------------|
| OBC | 1,0 | 1,0 | 2,3 | 1,0 | 1,0 |
| EPS (consommation propre) | 0,2 | 0,2 | 0,2 | 0,2 | 0,2 |
| SCAO | 2,0 | 2,5 | 3,2 | 2,5 | 2,5 |
| Charge utile | 0 | 0 | 7,0 | 0 | 0 |
| Télécom (récepteur toujours actif ; émetteur en liaison descendante) | 0,3 | 0,3 | 0,3 | 5,3 | 0,3 |
| Thermique (réchauffeurs) | 0,5 | 1,0 | 0,5 | 1,0 | 0,5 |
| **Total** | **4,0** | **5,0** | **13,5** | **10,0** | **4,5** |

**Tableau 8.5** — Bilan de puissance par mode d'EOSat-3U. La colonne éclipse correspond au mode nominal avec les charges thermiques et SCAO de l'arc d'éclipse ; c'est la $P_{\text{ecl}}$ utilisée pour le dimensionnement de la batterie au chapitre 9. Les allocations ont été fixées à partir des classes de produits de la deuxième itération de CDF (un imageur COTS de 7 W, un émetteur en bande S de 1 W RF consommant environ 5 W, un récepteur de télécommande UHF) et des règles d'exploitation du chapitre 12, §12.5.3, qui confronte à ces allocations les valeurs des fiches techniques.

### 8.4.4 Puissance moyenne sur l'orbite

> **Équation clé — puissance moyenne sur l'orbite**
>
> $$P_{\text{avg}} = \sum_{\text{modes}} \left(P_{\text{mode}} \times \text{duty}_{\text{mode}}\right)$$
>
> **Exemple pour l'orbite de 94,6 min à 500 km du chapitre 7 (58,8 min d'ensoleillement, 35,8 min d'éclipse) :**
>
> | Mode | Puissance (W) | Rapport cyclique (%) | Contribution (W) |
> |------|----------|----------|-------------------|
> | Nominal (phase éclairée) | 5,0 | 45 % | 2,25 |
> | Prise de vue | 13,5 | 10 % | 1,35 |
> | Liaison descendante | 10,0 | 7 % | 0,70 |
> | Éclipse | 4,5 | 38 % | 1,71 |
> | **Total** | | **100 %** | **6,01 W** |

La demande moyenne sur l'orbite est ce que le générateur solaire doit fournir en moyenne ; le mode éclairé de pointe (13,5 W, prise de vue) et la charge en éclipse (4,5 W) dimensionnent respectivement le générateur et la batterie (chapitre 9, §9.2–§9.3).

### 8.4.5 Autres types de bilans (aperçu)

Chacun des bilans restants est développé dans son propre chapitre :

| Bilan | Équation clé | Chapitre |
|--------|-------------|---------|
| **Liaison** | $\text{Marge} = \text{PIRE} - \text{FSPL} + G/T - k - 10\log_{10}(R_b) - E_b/N_0$ | 11 |
| **Pointage** | $\theta_{\text{total}} = \sqrt{\sum \theta_i^2}$ (somme quadratique, RSS) | 10 |
| **ΔV** | $\Delta V = I_{sp} \cdot g_0 \cdot \ln(m_0/m_f)$ (Tsiolkovski) | 12 |
| **Données** | Capacité de transmission quotidienne vers le sol ≥ volume produit quotidien | 11 |

---

## 8.5 Exemple résolu : architecture d'UniSat-1

Retour sur UniSat-1, le démonstrateur 1U du chapitre 1, §1.7 : il montre qu'un CubeSat 1U peut être réalisé avec une architecture radicalement simplifiée par rapport à la mission 3U d'observation de la Terre. Plusieurs sous-systèmes disparaissent entièrement.

| Sous-système | EOSat-3U | UniSat-1 (1U) | Justification de la suppression |
|-----------|--------------|---------------|--------------------------|
| **EPS** | Nécessaire | **Nécessaire** | Toujours indispensable |
| **OBC** | Nécessaire | **Nécessaire** | Toujours indispensable (minimal : classe MSP430 ou ARM Cortex-M) |
| **Télécom** | Liaison descendante en bande S + TT&C en UHF | **UHF seule** | 9600 bit/s suffisent pour des données de charge utile < 1 kbit/s |
| **Structure** | Nécessaire | **Nécessaire** | Toujours indispensable (cadre 1U COTS) |
| **Charge utile** | Télescope (complexe) | **Magnétomètre MEMS** (simple : 50 g, 0,2 W) | — |
| **SCAO** | Senseur stellaire + roues de réaction + magnétocoupleurs | **Supprimé** | Stabilisation magnétique passive uniquement (aimant permanent + barreaux d'hystérésis, traités comme de la structure et non comme un sous-système) |
| **Thermique** | MLI + réchauffeurs | **Supprimé** | Revêtements passifs uniquement ; l'environnement thermique LEO à 400 km est clément pour une mission de 6 mois |
| **Propulsion** | Parfois nécessaire | **Supprimée** | L'orbite à 400 km décroît naturellement en moins d'un an (chapitre 7, §7.7) ; aucun maintien d'orbite nécessaire |
| **Harnais** | Important | **Minimal** | Seulement 3–4 connexions carte à carte via l'empilement PC/104 |

**Matrice N², considérablement réduite :** pour UniSat-1, la matrice d'interfaces passe de 28 paires potentielles (8 sous-systèmes) à seulement 10 paires (5 sous-systèmes). Les interfaces actives sont :

| Paire d'interfaces | Types | Préoccupation principale |
|----------------|-------|-------------|
| EPS ↔ OBC | E, D | Régulation de puissance, télémesure de servitude |
| EPS ↔ télécom | E | Puissance crête de l'émetteur (≈ 2,6 W en continu — la plus forte charge ; fournie par la batterie pendant les passages) |
| EPS ↔ charge utile | E | Commutation de la charge utile (0,2 W — négligeable) |
| OBC ↔ télécom | D, S | Routage des paquets TM/TC |
| OBC ↔ charge utile | D | Acquisition des données du magnétomètre (I²C ou SPI) |
| Structure ↔ tous | M | Fixation, conformité des rails au CDS |

**Bilan de masse (phase A) :**

| Sous-système | CBE (g) | Marge équip. (20 %) | MEV (g) |
|-----------|---------|---------------------|---------|
| Charge utile (magnétomètre MEMS) | 50 | 10 | 60 |
| EPS (carte + batterie + cellules fixées sur la structure) | 250 | 50 | 300 |
| OBC (carte MSP430/Cortex-M) | 30 | 6 | 36 |
| Télécom (émetteur-récepteur UHF + antenne) | 80 | 16 | 96 |
| Structure (cadre 1U) | 200 | 40 | 240 |
| SCAO magnétique passif (aimant + barreaux) | 30 | 6 | 36 |
| Harnais | 50 | 10 | 60 |
| **Total à sec** | **690** | | **828** |
| Marge système (20 %) | | | **166** |
| **MEV à sec + marge système** | | | **994** |
| **Allocation du déployeur** (1U ; voir chapitre 12) | | | **1330** |
| **Marge de masse** | | | **336 g (25,3 %)**, vert |

**Bilan de puissance (tous les modes utilisent le même rapport cyclique simple) :**

| Mode | Puissance (W) | Rapport cyclique (%) | Contribution (W) |
|------|----------|----------|-------------------|
| Veille (OBC + EPS + récepteur UHF) | 0,64 | 50 % | 0,32 |
| Science (+ magnétomètre) | 0,84 | 10 % | 0,08 |
| Liaison descendante (+ émetteur UHF, 2,6 W en continu) | 3,10 | 5 % | 0,16 |
| Éclipse (OBC seul) | 0,5 | 35 % | 0,18 |
| **Moyenne sur l'orbite** | | **100 %** | **0,73 W** |

Avec ~2 W disponibles grâce aux cellules fixées sur la structure, la marge de puissance est confortable (~1,3 W, soit 63 %), un luxe que permet une charge utile simple sur une plateforme 1U ; la pointe de 3,1 W en liaison descendante dépasse la production du générateur et est assurée par la batterie pendant les quelques minutes de chaque passage.

L'architecture d'UniSat-1 est assez simple pour qu'une petite équipe (3 à 5 personnes) puisse la concevoir, la construire, l'essayer et l'exploiter, ce qui la rend bien adaptée à un programme universitaire ou pédagogique. Le processus de conception concourante s'applique toujours, avec des boucles de conception plus courtes et un espace des compromis plus restreint.

---

## Synthèse

| Thème | Point clé |
|-------|-------------|
| Segments de la mission | Spatial, sol, lancement, utilisateur ; chacun avec des interfaces définies |
| Architecture du système | Le schéma fonctionnel montre les sous-systèmes, les bus de données et la distribution de puissance |
| Matrice N² | Recense les 28 paires d'interfaces potentielles ; 7 types (M, E, T, D, R, O, S) ; lecture ligne → colonne |
| Conflits d'interface | Détectés en comparant les deux côtés de chaque cellule ; gravité (critique/majeur/mineur) ; 4 options de résolution |
| Exigences d'interface | Accords formels aux frontières ; doivent être vérifiables |
| Bilan de masse | CBE + marge de maturité des équipements = MEV ; + marge système ; comparaison avec l'allocation |
| Marges de l'ECSS | Deux niveaux : équipements 5/10/20 % selon la maturité ; système 20/10/5/0 % selon la phase (tableau 8.4) |
| Bilan de puissance | Par mode ; les rapports cycliques donnent la moyenne sur l'orbite ; le générateur solaire doit couvrir la pointe + la recharge |
| Bouclage des bilans | Marge négative = conception non bouclée ; réduire la demande ou augmenter l'allocation |

## Exercices

1. **Segments et interfaces.** Pour un CubeSat 3U d'observation de la Terre qui livre des images à des utilisateurs agricoles par l'intermédiaire d'un réseau commercial de stations sol, énumérez chaque segment, les éléments de chacun et l'interface entre chaque paire de segments avec son code de type (tableau 8.2). Quelle interface entre segments est régie par un document que l'équipe de mission ne maîtrise pas ?

2. **Construire une matrice N².** Construisez la matrice N² complète 8 × 8 de l'architecture de référence de la figure 8.2 (charge utile, EPS, SCAO, télécom, OBC, thermique, structure, harnais). Renseignez chaque cellule active avec l'élément fourni et son ou ses codes de type. Comptez les paires actives et comparez-les à la plage typique de 18 à 22.

3. **Détection des conflits.** Dans votre matrice de l'exercice 2, introduisez trois conflits : une incompatibilité de tension, une incompatibilité de protocole et une obstruction de champ de vue. Pour chacun, classez la gravité, choisissez une option de résolution et rédigez l'exigence d'interface qui consigne la résolution.

4. **Interface CEM.** L'émetteur télécom rayonne 2 W à 2,2 GHz et la charge utile comporte un récepteur GNSS à 1,575 GHz. Expliquez pourquoi il s'agit d'un conflit de type R bien que les fréquences diffèrent, proposez deux options de résolution tirées du §8.3.5 et rédigez une exigence d'interface vérifiable pour celle que vous retenez.

5. **Bilan de masse par phase.** Reprenez les valeurs de CBE d'EOSat-3U du §8.4.2 et recalculez la marge de masse par rapport à une allocation de 6,0 kg pour la phase B (en supposant que la charge utile et le SCAO sont désormais des produits sur étagère avec modification mineure, et le reste de nouvelles conceptions) et pour la phase C (tous les équipements sur étagère, sans modification). À quelle phase le bilan passe-t-il au vert ?

6. **Sensibilité à l'allocation.** Le fournisseur de lancement réduit l'allocation 3U de 6,0 kg à 5,5 kg. À partir du bilan de phase A du §8.4.2, calculez la nouvelle marge et l'état correspondant. Identifiez les deux sous-systèmes dont la réduction de CBE rétablirait le plus rapidement une marge de 10 %, et indiquez la masse que chacun doit perdre.

7. **Puissance par mode.** À l'aide du tableau 8.5, calculez la puissance moyenne sur l'orbite pour une orbite de type ISS de 92,6 min (36 min d'éclipse) dans laquelle la prise de vue occupe 15 % et la liaison descendante 5 % de l'orbite. Refaites ensuite le calcul pour une orbite héliosynchrone aube-crépuscule sans éclipse. De combien la demande moyenne varie-t-elle, et quelles lignes de sous-systèmes sont concernées ?

8. **Interfaces d'UniSat-1.** Rédigez la matrice N² complète 5 × 5 d'UniSat-1 (§8.5), y compris la ligne et la colonne Structure, et étiquetez chaque cellule avec ses codes de type. Identifiez l'unique interface que vous vérifieriez par essai plutôt que par inspection, et justifiez votre choix.

9. **Tension des bilans.** Une conception présente une marge de masse de 12 %, une marge de puissance en mode prise de vue de 4 %, une marge de liaison de 6 dB et une marge de pointage de 60 %. Quel bilan est le plus tendu, quelle modification de conception unique l'améliorerait le plus, et quels autres bilans cette modification affecterait-elle (suivez le couplage à travers la matrice N²) ?

## Références

1. NASA, *Systems Engineering Handbook* (NASA/SP-2016-6105 Rev 2), NASA, 2016, §4.4 (Design Solution Definition) et §6.3 (Interface Management). [https://www.nasa.gov/reference/systems-engineering-handbook/](https://www.nasa.gov/reference/systems-engineering-handbook/)
2. ECSS, *Interface Management* (ECSS-E-ST-10-24C Rev.1), ESA-ESTEC, 2024 (remplace l'édition de 2015). [https://ecss.nl/standard/ecss-e-st-10-24c-rev-1-interface-management-15-november-2024/](https://ecss.nl/standard/ecss-e-st-10-24c-rev-1-interface-management-15-november-2024/)
3. ESA, *Margin Philosophy for Science Assessment Studies* (SRE-PA/2011.097, Issue 1 Rev 3), ESA-ESTEC, 2012. [https://sci.esa.int/documents/34375/36249/1567260131067-Margin_philosophy_for_science_assessment_studies_1.3.pdf](https://sci.esa.int/documents/34375/36249/1567260131067-Margin_philosophy_for_science_assessment_studies_1.3.pdf)
4. ECSS, *Verification* (ECSS-E-ST-10-02C Rev.1), ESA-ESTEC, 2018. [https://ecss.nl/standard/ecss-e-st-10-02c-rev-1-verification-1-february-2018/](https://ecss.nl/standard/ecss-e-st-10-02c-rev-1-verification-1-february-2018/)
5. Wertz, J. R., Everett, D. F. & Puschell, J. J. (dir.), *Space Mission Engineering: The New SMAD*, Microcosm Press, 2011, §4.1, §6.2 et chap. 14. Lecture complémentaire. [https://search.worldcat.org/oclc/747731146](https://search.worldcat.org/oclc/747731146)
6. ECSS, *Electrical and Electronic* (ECSS-E-ST-20C Rev.2), ESA-ESTEC, 2022. [https://ecss.nl/standard/ecss-e-st-20c-rev-2-electrical-and-electronic-8-april-2022/](https://ecss.nl/standard/ecss-e-st-20c-rev-2-electrical-and-electronic-8-april-2022/)
7. ECSS, *System Engineering General Requirements* (ECSS-E-ST-10C Rev.1), ESA-ESTEC, 2017, §5.4 (dont §5.4.1.2, bilans techniques et politique de marges). [https://ecss.nl/standard/ecss-e-st-10c-rev-1-system-engineering-general-requirements-15-february-2017/](https://ecss.nl/standard/ecss-e-st-10c-rev-1-system-engineering-general-requirements-15-february-2017/)
8. Blue Canyon Technologies (désormais MDA Space), *Reaction Wheels* (fiche produit), 2025 (exemple représentatif). [https://mdaspaceusa.com/components/](https://mdaspaceusa.com/components/)
9. NASA Goddard Space Flight Center, *Rules for the Design, Development, Verification, and Operation of Flight Systems* (GSFC-STD-1000 Rev I), NASA GSFC, 2025, règle 1.06 et tableau 1.06-1. [https://standards.nasa.gov/standard/GSFC/GSFC-STD-1000](https://standards.nasa.gov/standard/GSFC/GSFC-STD-1000)
