# Chapitre 3 — Normes internationales pour les systèmes spatiaux

> **Lectures préalables conseillées.** ECSS-S-ST-00C (description du système ECSS) ; NASA *Systems Engineering Handbook* §6.5 ; la *CubeSat Design Specification* Rev 14 ; les *IADC Space Debris Mitigation Guidelines*. Ce chapitre s'appuie sur le cadre d'ingénierie système du chapitre 1 et sur le contexte réglementaire canadien du chapitre 2.

## Objectifs d'apprentissage

À l'issue de ce chapitre, vous serez capable de :

1. Décrire le système de normes ECSS et sa structure hiérarchique (management, ingénierie, assurance produit, durabilité)
2. Comparer les normes ECSS et NASA et en identifier les équivalences
3. Expliquer la norme d'interface CDS Rev 14 et son rôle dans l'intégration au lanceur
4. Appliquer à la conception de mission les lignes directrices relatives à l'atténuation des débris spatiaux (IADC, ISO 24113, règle des 5 ans de la FCC)
5. Décrire le rôle du CUPEEA et le cadre du Traité sur l'espace extra-atmosphérique
6. Mettre en place le suivi de la conformité d'une mission de petit engin spatial et identifier les vérifications qui peuvent être automatisées

---

## 3.1 Pourquoi les normes sont importantes en ingénierie spatiale

### 3.1.1 Le coût de la non-conformité

Les missions spatiales se déroulent dans un environnement où les défaillances sont catastrophiques, où la réparation est impossible et où les conséquences des brouillages ou des débris touchent tous les utilisateurs de l'espace. Les normes existent pour :

1. **Garantir la sécurité et la fiabilité des missions**, en codifiant le retour d'expérience de plusieurs décennies d'opérations spatiales
2. **Permettre l'interopérabilité**, en définissant des interfaces, des formats de données et des protocoles communs
3. **Réduire les coûts**, en fournissant des démarches de conception éprouvées au lieu de réinventer des solutions
4. **Satisfaire aux exigences réglementaires**, en démontrant le respect des obligations nationales et internationales
5. **Faciliter le transfert de technologie**, en établissant un langage d'ingénierie commun

> **Pratique industrielle.** La perte de Mars Climate Orbiter (1999) est l'exemple canonique d'une défaillance de la maîtrise des interfaces. Un fichier du logiciel sol fourni par le maître d'œuvre de la sonde exprimait l'impulsion des propulseurs en livres-force seconde, alors que la spécification d'interface et le logiciel de navigation exigeaient des newtons-secondes [16]. L'erreur de trajectoire accumulée a amené la sonde à un périastre estimé à 57 km au lieu des 226 km prévus, et elle a été perdue lors de l'insertion en orbite martienne [16]. L'orbiteur et l'atterrisseur jumeau Mars Polar Lander avaient coûté 235,9 M$ en développement et en exploitation, hors lancement [17]. La maîtrise d'interfaces de ce type constitue aujourd'hui le processus 12 (gestion des interfaces) de la NPR 7123.1D. Les normes et la maîtrise des interfaces peuvent passer pour une charge bureaucratique, mais sur Mars Climate Orbiter une seule unité non vérifiée a coûté la mission entière.

### 3.1.2 Les grands systèmes de normes

Trois grands systèmes de normes encadrent les activités spatiales dans le monde :

| Système | Périmètre | Utilisateurs types | Nombre de documents |
|-----------|-------|----------------|---------------|
| **ECSS** (European Cooperation for Space Standardization) | Cycle de vie complet, toutes disciplines | ESA, industrie européenne ; l'ASC est membre associé de l'ECSS [25] | Environ 140 normes en vigueur, plus des manuels et des mémorandums techniques (ecss.nl, 2026) |
| **Normes techniques de la NASA** | Programmes et projets de la NASA | Centres de la NASA, maîtres d'œuvre américains | Séries NPR/NPD/NASA-STD |
| **ISO TC 20/SC 14** | Systèmes et opérations spatiaux | International (norme de référence) | Vaste catalogue (débris, environnement, interfaces, opérations) |

Ces systèmes ne s'excluent pas mutuellement. De nombreuses missions (y compris canadiennes) adoptent une combinaison adaptée : ECSS pour l'ingénierie système et l'assurance produit, normes NASA pour certains domaines techniques précis et ISO pour l'atténuation des débris.

---

## 3.2 Hiérarchie des normes ECSS

### 3.2.1 Structure

Le système ECSS organise les normes en quatre branches, chacune comportant trois niveaux. La figure 3.1 présente cette hiérarchie et les principales normes de chaque branche.

<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 578 572" style="max-width:578px; font-family: Montserrat, sans-serif;">
  <!-- System level and the four branches -->
  <rect x="171" y="6" width="236" height="34" rx="6" fill="#37474f"/>
  <text x="289" y="28" text-anchor="middle" font-size="13" fill="white" font-weight="bold">ECSS-S · niveau système</text>
  <line x1="289" y1="40" x2="289" y2="54" stroke="#555" stroke-width="1.5"/>
  <line x1="73.0" y1="54" x2="505.0" y2="54" stroke="#555" stroke-width="1.5"/>
  <line x1="73.0" y1="54" x2="73.0" y2="64" stroke="#555" stroke-width="1.5"/>
  <rect x="4" y="64" width="138" height="46" rx="6" fill="#1565c0"/>
  <text x="73.0" y="83" text-anchor="middle" font-size="14" fill="white" font-weight="bold">M</text>
  <text x="73.0" y="101" text-anchor="middle" font-size="12" fill="white">Management</text>
  <text x="8" y="132" font-size="12" font-weight="bold" fill="#1565c0">ECSS-M-ST-10C</text>
  <text x="8" y="147" font-size="12" fill="#444">Planification et mise</text>
  <text x="8" y="162" font-size="12" fill="#444">en œuvre du projet</text>
  <text x="8" y="186" font-size="12" font-weight="bold" fill="#1565c0">ECSS-M-ST-40C</text>
  <text x="8" y="201" font-size="12" fill="#444">Gestion de la</text>
  <text x="8" y="216" font-size="12" fill="#444">configuration et</text>
  <text x="8" y="231" font-size="12" fill="#444">de l'information</text>
  <text x="8" y="255" font-size="12" font-weight="bold" fill="#1565c0">ECSS-M-ST-80C</text>
  <text x="8" y="270" font-size="12" fill="#444">Gestion des risques</text>
  <line x1="217.0" y1="54" x2="217.0" y2="64" stroke="#555" stroke-width="1.5"/>
  <rect x="148" y="64" width="138" height="46" rx="6" fill="#2e7d32"/>
  <text x="217.0" y="83" text-anchor="middle" font-size="14" fill="white" font-weight="bold">E</text>
  <text x="217.0" y="101" text-anchor="middle" font-size="12" fill="white">Ingénierie</text>
  <text x="152" y="132" font-size="12" font-weight="bold" fill="#2e7d32">ECSS-E-ST-10C</text>
  <text x="152" y="147" font-size="12" fill="#444">Ingénierie système</text>
  <text x="152" y="171" font-size="12" font-weight="bold" fill="#2e7d32">ECSS-E-ST-20C</text>
  <text x="152" y="186" font-size="12" fill="#444">Électricité et</text>
  <text x="152" y="201" font-size="12" fill="#444">électronique</text>
  <text x="152" y="225" font-size="12" font-weight="bold" fill="#2e7d32">ECSS-E-ST-31C</text>
  <text x="152" y="240" font-size="12" fill="#444">Contrôle thermique</text>
  <text x="152" y="264" font-size="12" font-weight="bold" fill="#2e7d32">ECSS-E-ST-32C</text>
  <text x="152" y="279" font-size="12" fill="#444">Structures</text>
  <text x="152" y="303" font-size="12" font-weight="bold" fill="#2e7d32">ECSS-E-ST-33-01C</text>
  <text x="152" y="318" font-size="12" fill="#444">Mécanismes</text>
  <text x="152" y="342" font-size="12" font-weight="bold" fill="#2e7d32">ECSS-E-ST-35C</text>
  <text x="152" y="357" font-size="12" fill="#444">Propulsion</text>
  <text x="152" y="381" font-size="12" font-weight="bold" fill="#2e7d32">ECSS-E-ST-40C</text>
  <text x="152" y="396" font-size="12" fill="#444">Logiciel</text>
  <text x="152" y="420" font-size="12" font-weight="bold" fill="#2e7d32">ECSS-E-ST-50C</text>
  <text x="152" y="435" font-size="12" fill="#444">Communications</text>
  <text x="152" y="459" font-size="12" font-weight="bold" fill="#2e7d32">ECSS-E-ST-60C</text>
  <text x="152" y="474" font-size="12" fill="#444">Contrôle-commande</text>
  <text x="152" y="498" font-size="12" font-weight="bold" fill="#2e7d32">ECSS-E-ST-70C</text>
  <text x="152" y="513" font-size="12" fill="#444">Systèmes sol</text>
  <text x="152" y="528" font-size="12" fill="#444">et opérations</text>
  <line x1="361.0" y1="54" x2="361.0" y2="64" stroke="#555" stroke-width="1.5"/>
  <rect x="292" y="64" width="138" height="46" rx="6" fill="#d84315"/>
  <text x="361.0" y="83" text-anchor="middle" font-size="14" fill="white" font-weight="bold">Q</text>
  <text x="361.0" y="101" text-anchor="middle" font-size="12" fill="white">Assurance produit</text>
  <text x="296" y="132" font-size="12" font-weight="bold" fill="#d84315">ECSS-Q-ST-10C</text>
  <text x="296" y="147" font-size="12" fill="#444">Management de l'AP</text>
  <text x="296" y="171" font-size="12" font-weight="bold" fill="#d84315">ECSS-Q-ST-20C</text>
  <text x="296" y="186" font-size="12" fill="#444">Assurance qualité</text>
  <text x="296" y="210" font-size="12" font-weight="bold" fill="#d84315">ECSS-Q-ST-30C</text>
  <text x="296" y="225" font-size="12" fill="#444">Sûreté de</text>
  <text x="296" y="240" font-size="12" fill="#444">fonctionnement</text>
  <text x="296" y="264" font-size="12" font-weight="bold" fill="#d84315">ECSS-Q-ST-40C</text>
  <text x="296" y="279" font-size="12" fill="#444">Sécurité</text>
  <text x="296" y="303" font-size="12" font-weight="bold" fill="#d84315">ECSS-Q-ST-60C</text>
  <text x="296" y="318" font-size="12" fill="#444">Composants EEE</text>
  <text x="296" y="342" font-size="12" font-weight="bold" fill="#d84315">ECSS-Q-ST-70C</text>
  <text x="296" y="357" font-size="12" fill="#444">Matériaux, pièces</text>
  <text x="296" y="372" font-size="12" fill="#444">et procédés</text>
  <line x1="505.0" y1="54" x2="505.0" y2="64" stroke="#555" stroke-width="1.5"/>
  <rect x="436" y="64" width="138" height="46" rx="6" fill="#6a1b9a"/>
  <text x="505.0" y="83" text-anchor="middle" font-size="14" fill="white" font-weight="bold">U</text>
  <text x="505.0" y="101" text-anchor="middle" font-size="12" fill="white">Durabilité</text>
  <text x="440" y="132" font-size="12" font-weight="bold" fill="#6a1b9a">ECSS-U-AS-10C</text>
  <text x="440" y="147" font-size="12" fill="#444">Adoption de</text>
  <text x="440" y="162" font-size="12" fill="#444">l'ISO 24113</text>
  <text x="440" y="177" font-size="12" fill="#444">(atténuation des</text>
  <text x="440" y="192" font-size="12" fill="#444">débris ; rév. 2)</text>
  <rect x="292" y="444" width="282" height="122" rx="5" fill="#fff9c4" stroke="#f9a825" stroke-width="1"/>
  <text x="300" y="463" font-size="12" fill="#333" font-weight="bold">Types de document</text>
  <text x="300" y="480" font-size="12" fill="#333" font-weight="bold">ST</text>
  <text x="328" y="480" font-size="12" fill="#333">norme (exigences, « shall »)</text>
  <text x="300" y="497" font-size="12" fill="#333" font-weight="bold">HB</text>
  <text x="328" y="497" font-size="12" fill="#333">manuel (recommandations)</text>
  <text x="300" y="514" font-size="12" fill="#333" font-weight="bold">TM</text>
  <text x="328" y="514" font-size="12" fill="#333">note technique</text>
  <text x="300" y="531" font-size="12" fill="#333" font-weight="bold">AS</text>
  <text x="328" y="531" font-size="12" fill="#333">avis d'adoption (p. ex. d'une ISO)</text>
  <text x="300" y="548" font-size="12" fill="#333">Lettre finale = édition : E-ST-10C, édition C</text>
</svg>

**Figure 3.1** — La hiérarchie des normes ECSS : les documents ECSS-S de niveau système, les quatre branches (M, E, Q, U), les types de documents (ST, HB, TM et les avis d'adoption AS), les principales normes de chaque branche et le sens de la lettre finale (l'édition).

### 3.2.2 Les quatre branches

| Branche | Code | Périmètre | Exemple de norme |
|--------|------|-------|-----------------|
| **Management** | M | Management de projet, planification, revues, gestion de configuration, gestion des risques | ECSS-M-ST-10C Rev.1 (*Space Project Management*) |
| **Ingénierie** | E | Disciplines techniques : système, structures, thermique, EPS, télécommunications, SCAO, logiciel, sol | ECSS-E-ST-10C (*Systems Engineering General Requirements*) |
| **Assurance produit** | Q | Qualité, fiabilité, sécurité, composants EEE, matériaux, contamination | ECSS-Q-ST-10C (*Product Assurance Management*) |
| **Durabilité** | U | Atténuation des débris spatiaux, retrait de service en fin de vie, protection de l'environnement spatial | ECSS-U-AS-10C Rev.2 (adoption de l'ISO 24113) |

### 3.2.3 Types de documents

| Type | Code | Signification | Obligation |
|------|------|---------|-----------|
| **Norme** | ST | Contient des exigences en « shall » (« doit ») — obligatoires lorsqu'elle est rendue applicable | Conformité obligatoire ou demande formelle de dérogation |
| **Manuel** | HB | Contient des recommandations, des bonnes pratiques, des exemples résolus | Consultatif — non obligatoire mais fortement recommandé |
| **Note technique** | TM | Contient des informations de contexte, l'état de l'art | Purement informatif |

### 3.2.4 Adaptation

L'**adaptation** (*tailoring*), processus qui consiste à sélectionner les normes, et les exigences au sein de ces normes, applicables à un projet donné, est une notion centrale de l'ECSS comme de tout autre système de normes.

L'ECSS-S-ST-00C Rev.2 décrit l'adaptation comme un processus en sept étapes qui va de l'identification des caractéristiques et des risques du projet à la sélection des normes et exigences applicables ; son résultat est consigné dans une matrice des exigences ECSS applicables (EARM) [1]. Pour chaque norme partiellement applicable, l'EARM indique le statut de chaque exigence (applicable sans modification, applicable avec modification ou non applicable) et donne la formulation complète de toute exigence supplémentaire (ECSS-S-ST-00C Rev.2, §9.2) [1]. La méthode détaillée relève de la norme d'adaptation ECSS-S-ST-00-02, qui n'est encore disponible que sous forme de projet (Draft 1, 2020) dans l'attente d'un cas pilote (voir aussi [24], projet). À l'échelle d'une norme entière, le résultat peut se résumer en trois grands niveaux :

| Niveau d'adaptation | Description | Application habituelle |
|----------------|-------------|-------------------|
| **Application complète** | Toutes les exigences de la norme rendue applicable s'appliquent | Grandes missions de l'ESA (Sentinel, JUICE) |
| **Application partielle** | Certaines clauses s'appliquent ; les autres sont écartées avec justification | Missions moyennes ; projets qui n'invoquent l'ECSS que partiellement |
| **Non applicable** | La norme n'est pas rendue applicable au projet | Missions CubeSat, démonstrateurs technologiques |

L'EARM fait partie des documents d'exigences du projet ; la réponse du fournisseur, et la justification de toute adaptation qu'il propose, figurent ensuite dans les plans du projet, tels que le **plan d'assurance produit et de sécurité (PASP)** et le **plan de management de l'ingénierie système (SEMP)**.

> **Équation clé.** Le coût de la conformité aux normes croît de façon non linéaire avec la classe de mission. Relation d'échelle illustrative (heuristique proposée par les auteurs pour la discussion, et non résultat publié par l'ESA) :
>
> $$C_{\text{compliance}} \approx k \cdot M_{SC}^{0.7} \cdot N_{\text{standards}}^{0.3}$$
>
> où $M_{SC}$ est la masse sèche de l'engin spatial (kg), $N_{\text{standards}}$ le nombre de normes rendues applicables et $k$ une constante qui dépend de la maturité de l'organisation. Pour un CubeSat de 10 kg auquel 5 normes sont applicables, les coûts de conformité représentent environ 5–10 % du coût de la mission. Pour un satellite de 1000 kg auquel 40 normes sont applicables, ils peuvent atteindre 15–20 %.

---

## 3.3 Principales normes d'ingénierie ECSS

### 3.3.1 Ingénierie système (ECSS-E-ST-10C)

Il s'agit de la norme d'ingénierie maîtresse, équivalente à la NPR 7123.1D de la NASA. Elle définit :

- les processus et activités d'ingénierie système ;
- l'ingénierie des exigences (rédaction, vérification, traçabilité) ;
- l'analyse et la décomposition fonctionnelles ;
- la gestion des interfaces ;
- la gestion de configuration (aspects techniques).

| Notion ECSS-E-ST-10C | Équivalent NASA | Différence principale |
|----------------------|----------------|----------------|
| Spécification des exigences système | Référentiel des exigences techniques | L'ECSS définit la forme et le contenu d'une spécification technique des exigences (TS) dans l'ECSS-E-ST-10-06C |
| Analyse fonctionnelle | Décomposition logique (processus 3) | Périmètre similaire |
| Matrice de vérification | Matrice de vérification des exigences | L'ECSS utilise une DRD formelle (définition des exigences documentaires) |
| Dossier de justification de la conception | Référentiel de la solution de conception | L'ECSS exige un DJF qui assure la traçabilité de chaque décision de conception |

### 3.3.2 Principales normes de sous-systèmes

| Norme | Discipline | Exigences principales | Équivalent NASA |
|----------|-----------|-----------------|----------------|
| ECSS-E-ST-20C | Électricité et électronique | Conception de l'EPS, mise à la masse, CEM, harnais | NASA-STD-4003A (*electrical bonding*), NASA-HDBK-4001 (mise à la masse) |
| ECSS-E-ST-31C | Contrôle thermique | Conception, analyse et essais thermiques | — (essais thermiques selon le GEVS, GSFC-STD-7000) |
| ECSS-E-ST-32C | Structures | Conception structurale, facteurs de sécurité, essais | NASA-STD-5001B, GEVS (GSFC-STD-7000A) |
| ECSS-E-ST-33-01C | Mécanismes | Conception, essais et lubrification des mécanismes | NASA-STD-5017 |
| ECSS-E-ST-35C | Propulsion | Conception et essais du système propulsif | — |
| ECSS-E-ST-40C | Logiciel | Développement et vérification du logiciel, FDIR | NPR 7150.2 (ingénierie du logiciel) ; NASA-STD-8739.8 (assurance logiciel) |
| ECSS-E-ST-50C | Communications | Conception du système de télécommunications, bilan de liaison, protocoles | Normes CCSDS |
| ECSS-E-ST-60C | Contrôle-commande | Conception du SCAO, pointage, navigation | — |
| ECSS-E-ST-70C | Systèmes sol | Conception du segment sol, opérations | Normes CCSDS |

### 3.3.3 Exigences de conception structurale (exemple)

Pour illustrer le niveau de détail des normes ECSS, considérons les facteurs de sécurité structuraux de l'ECSS-E-ST-32-10C, norme compagne de l'ECSS-E-ST-32C [3, 15] :

| Exigence | Valeur | Justification |
|-------------|-------|-----------|
| Facteur de sécurité à la limite élastique (FOSY), pièces métalliques de satellite | 1,1 si vérifié par essai ; 1,25 si vérifié par analyse seule | Éviter toute déformation permanente sous les charges limites de conception |
| Facteur de sécurité à la rupture (FOSU), pièces métalliques de satellite | 1,25 si vérifié par essai ; 2,0 si vérifié par analyse seule | Éviter la ruine de la structure |
| Facteur d'essai de qualification $K_Q$ (satellite, niveau système) | $1.25 \times$ charges limites | Démontrer une marge au-delà de l'environnement attendu |
| Première fréquence propre (axiale) | $> 25$ Hz en général (fixée par le manuel utilisateur du lanceur, non par l'ECSS) | Éviter le couplage avec les modes du lanceur |
| Première fréquence propre (latérale) | $> 10$ Hz en général (fixée par le manuel utilisateur du lanceur, non par l'ECSS) | Éviter le couplage avec les modes du lanceur |

Les exemples traités dans cet ouvrage utilisent les facteurs de conception plus prudents de 1,25 (limite élastique) et 1,5 (rupture) (chapitre 12, §12.1.6) ; en pratique, utilisez les facteurs effectivement imposés par votre client et votre fournisseur de lancement.

> **Équation clé.** La marge de sécurité (MoS) est définie par
>
> $$MoS = \frac{\sigma_{\text{allowable}}}{FoS \times \sigma_{\text{applied}}} - 1$$
>
> Une MoS positive ($MoS > 0$) indique que la structure satisfait l'exigence. Une MoS de 0,0 signifie que la structure satisfait exactement l'exigence, sans aucune marge.
>
> Exemple : si la contrainte admissible vaut 280 MPa, la contrainte appliquée 150 MPa et le FoS 1,5 :
>
> $$MoS = \frac{280}{1.5 \times 150} - 1 = \frac{280}{225} - 1 = 0.244$$
>
> L'emploi de cette marge en dimensionnement structural, ainsi que sa démonstration, sont développés au chapitre 12, §12.1.6, et dans la partie V, §V.13.

---

## 3.4 Comparaison avec les normes de la NASA

### 3.4.1 Architecture des normes techniques de la NASA

Les normes de la NASA sont organisées différemment des normes ECSS. Principaux types de documents :

| Type | Code | Exemple | Obligation |
|------|------|---------|-----------|
| **Directive de politique de la NASA** | NPD | NPD 8700.1 (*Safety and Mission Assurance*) | Obligatoire pour tous les programmes de la NASA |
| **Exigence procédurale de la NASA** | NPR | NPR 7123.1D (*SE Processes*) | Obligatoire ; définit des processus et des exigences |
| **Norme technique de la NASA** | NASA-STD | NASA-STD-5001B (*Structural Design*) | Obligatoire lorsqu'elle est rendue applicable |
| **Manuel de la NASA** | NASA-HDBK | NASA-HDBK-4001 (*Electrical Grounding Architecture for Unmanned Spacecraft*) | Recommandations à titre consultatif |
| **Publication spéciale** | SP | SP-2016-6105 (SEH) | Ouvrage de référence |

### 3.4.2 Tableau de correspondance

| Domaine | Norme ECSS | Norme NASA | Norme ISO |
|--------|--------------|--------------|-------------|
| Ingénierie système | ECSS-E-ST-10C | NPR 7123.1D, SP-2016-6105 | ISO 15288 |
| Management de projet | ECSS-M-ST-10C | NPR 7120.5F | ISO 21500 |
| Gestion de configuration | ECSS-M-ST-40C | NPR 7123.1D §3.2.15 | ISO 10007 |
| Gestion des risques | ECSS-M-ST-80C | NPR 8000.4C | ISO 31000 |
| Conception structurale | ECSS-E-ST-32C | NASA-STD-5001B | — |
| Atténuation des débris | ECSS-U-AS-10C | NASA-STD-8719.14C | ISO 24113 |
| Propreté | ECSS-Q-ST-70-01C | NASA-SN-C-0005 | ISO 14644 |
| Logiciel | ECSS-E-ST-40C | NPR 7150.2 ; NASA-STD-8739.8 | ISO 12207 |

---

## 3.5 CDS Rev 14 — norme d'interface avec le lanceur

### 3.5.1 Qu'est-ce que la CDS ?

La **CubeSat Design Specification (CDS)**, tenue à jour par la California Polytechnic State University (Cal Poly) et révisée par la communauté CubeSat, définit les interfaces mécaniques, électriques et opérationnelles entre les CubeSats et leurs systèmes de déploiement (P-POD, ISIPOD, etc.).

[Source : CDS Rev 14 (2020) ; édition en vigueur Rev 14.1 (2022), que Cal Poly classe dans le domaine public [7]]

### 3.5.2 Principales exigences de la CDS

| Paramètre | Exigence de la CDS Rev 14 | Justification |
|-----------|----------------------|-----------|
| **Dimensions d'une unité** | $100 \times 100 \times 113.5$ mm par U | Écartement standard des rails du déployeur |
| **Masse par U** | Masse maximale usuelle de 2,00 kg par U (tableau 1) ; masses supérieures évaluées mission par mission avec le fournisseur du déployeur | Limites du mécanisme à ressort du déployeur |
| **Matériau des rails** | Alliage d'aluminium recommandé (généralement 7075, 6061, 6082, 5005 ou 5052) ; surfaces en contact avec les rails du déployeur anodisées dur | Éviter le grippage à froid dans le déployeur |
| **Centre de gravité** | À ±2 cm du centre géométrique en X et Y ; en Z, de ±2 cm (1U) à ±7 cm (3U) | Dynamique de déploiement, maîtrise de la vitesse de culbutage |
| **Éléments déployables** | Maintenus pendant le lancement ; aucun composant ne dépasse de plus de 6,5 mm le plan des rails ; déploiement au plus tôt 30 minutes après l'éjection | Protéger les charges utiles voisines dans le déployeur |
| **Mécanisme de séparation** | Obligatoire lorsque le CubeSat partage un déployeur avec d'autres (p. ex. ressorts de séparation sur les plots –Z) | Garantir une séparation nette des CubeSats voisins |
| **Silence RF** | Aucun signal RF généré ou émis moins de 45 minutes après le déploiement en orbite ; au moins trois inhibitions RF indépendantes | Éviter les brouillages avec le lanceur et les autres charges utiles |
| **Interrupteurs de déploiement** | Au moins un interrupteur de déploiement qui coupe l'alimentation pendant l'intégration ; au moins trois inhibitions indépendantes sur les éléments déployables | Empêcher une activation ou un déploiement prématurés |
| **Protection de la batterie** | Circuit de protection en charge et en décharge ; broche « remove before flight » qui coupe toute alimentation | Sécurité pendant l'intégration et le lancement |
| **Propulsion** | Le cas échéant : au moins 3 inhibitions à l'activation ; conçue, intégrée et essayée selon l'AFSPCMAN 91-710 vol. 3 | Sécurité de la charge utile principale et du déployeur |

### 3.5.3 Formats

| Format | Dimensions (mm) | Masse maximale | Applications habituelles |
|------------|-----------------|------------|---------------------|
| 1U | 100 × 100 × 113,5 | 2,0 kg | Démonstrateurs technologiques, nœuds IoT |
| 1,5U | 100 × 100 × 170,2 | 3,0 kg | Démonstrateurs technologiques avancés |
| 2U | 100 × 100 × 227,0 | 4,0 kg | Instruments simples, stockage et retransmission |
| 3U | 100 × 100 × 340,5 | 6,0 kg | Missions standard d'observation de la Terre et scientifiques |
| 6U | 100 × 226,3 × 366,0 | 12,0 kg | Observation de la Terre avancée, télécommunications |
| 12U | 226,3 × 226,3 × 366,0 | 24,0 kg | Missions à hautes performances |
| 16U | 226,3 × 226,3 × 454,0 | 32,0 kg | Capacités proches d'un microsatellite (hors CDS Rev 14 ; propre au déployeur) |

### 3.5.4 Interfaces de lancement partagé

Pour les petits satellites qui ne sont pas des CubeSats (microsatellites de 10–200 kg), la norme d'interface dépend du lanceur (les fournisseurs cités sont des exemples représentatifs et ne valent pas recommandation) :

| Opérateur de lancement | Norme d'interface | Type d'adaptateur | Document de référence |
|----------------|-------------------|-------------|-------------|
| SpaceX (Rideshare) | Classe ESPA | Port ESPA de 15" ou 24" | SpaceX Rideshare User's Guide |
| Rocket Lab (Electron) | Système de séparation spécifique | Fourni par Rocket Lab | Electron Payload User's Guide |
| Arianespace (Vega-C) | Distributeur SSMS (*Small Spacecraft Mission Service*) | Distributeur multicharge | Vega-C User's Manual |
| ISRO (PSLV) | Adaptateur spécifique | Fourni par l'ISRO | PSLV User Manual |

> **Pratique industrielle.** Planet a lancé plus de 360 CubeSats 3U Dove, d'environ 5,8 kg chacun, qui imagent avec une distance d'échantillonnage au sol d'environ 3 m depuis des orbites héliosynchrones comprises entre 474 et 524 km ; la génération SuperDove emporte un imageur à huit bandes [22]. Construire et lancer des satellites en tel nombre est possible notamment parce que la CDS offre à chacun la même interface mécanique stable avec son déployeur.

---

## 3.6 Atténuation des débris spatiaux

### 3.6.1 Le problème des débris

En novembre 2026, l'ESA estime [18] :

- environ **47 000** objets régulièrement suivis et catalogués par les réseaux de surveillance de l'espace ;
- environ **68 000** objets de plus de 10 cm (modèle statistique) ;
- environ **1 500 000** objets de 1–10 cm (pour la plupart non suivis, mortels pour un engin spatial) ;
- environ **230 000 000** objets de 1 mm–1 cm (susceptibles d'endommager des composants).

La population de débris augmente sous l'effet des collisions (syndrome de Kessler), des essais antisatellites (p. ex. l'essai ASAT chinois de 2007, qui a produit des milliers de fragments catalogués) et de la croissance rapide des méga-constellations.

[Source : ESA Space Debris Office, « Space debris by the numbers » [18] ; NASA ODPO, *Orbital Debris Quarterly News*]

### 3.6.2 Hiérarchie des textes relatifs à l'atténuation des débris

| Niveau | Document | Périmètre | Statut |
|-------|----------|-------|--------|
| **International volontaire** | IADC Space Debris Mitigation Guidelines (IADC-02-01 Rev. 4, 2025) | Bonnes pratiques mondiales | Consultatif ; base des lignes directrices du CUPEEA |
| **Norme internationale** | ISO 24113:2023 | Exigences relatives à l'atténuation des débris | Norme ; rendue applicable par de nombreuses agences |
| **Norme européenne** | ECSS-U-AS-10C Rev.2 | Avis d'adoption ECSS de l'ISO 24113 | Obligatoire pour les missions de l'ESA |
| **Réglementation américaine** | FCC 47 CFR Part 25 (règle des cinq ans, FCC 22-74) | Retrait de service des satellites sous licence américaine ou accédant au marché américain | Juridiquement contraignant pour les titulaires d'autorisations FCC |
| **Norme NASA** | NASA-STD-8719.14C | Processus de la NASA pour limiter les débris orbitaux | Obligatoire pour les missions de la NASA |
| **Exigence ESA** | ESA/ADMIN/IPOL(2023)1 et ESSB-ST-U-007 | Politique et exigences de l'ESA en matière d'atténuation des débris spatiaux | Obligatoire pour les missions de l'ESA (à partir de 2023) |

### 3.6.3 Principales exigences d'atténuation des débris

| Exigence | Source | Valeur | Remarques |
|-------------|--------|-------|-------|
| **Retrait de service** | IADC, ISO 24113 | $\leq 25$ ans | Ligne directrice volontaire ; en cours de durcissement |
| **Retrait de service** | FCC (à partir de 2024) | $\leq 5$ ans | Juridiquement contraignant pour les satellites sous licence FCC |
| **Probabilité de réussite du retrait de service** | ISO 24113, IADC | $\geq 0.9$ | La fiabilité du dispositif de désorbitation doit être démontrée |
| **Risque de victimes lors de la rentrée** | NASA-STD-8719.14C, IADC | $\leq 1:10{,}000$ par événement | Oriente le choix des matériaux et la conception pour la désintégration |
| **Probabilité de collision** | IADC | À estimer et limiter (aucune valeur chiffrée fixée par l'IADC ; les agences fixent leurs propres seuils) | Oriente le choix de l'orbite et la capacité de manœuvre |
| **Passivation** | ISO 24113, ECSS-U-AS-10C | Toutes les sources d'énergie stockée vidées en fin de vie | Batteries, réservoirs sous pression, roues, RF |

### 3.6.4 Options de retrait de service

| Méthode | Orbite concernée | Mécanisme | Délai avant rentrée |
|--------|-----------------|-----------|------------------|
| **Traînée atmosphérique (naturelle)** | LEO < 600 km | Déclin d'orbite naturel | De quelques mois à quelques années |
| **Traînée atmosphérique (augmentée)** | LEO < 700 km | Voile de traînée, câble de traînée | De quelques semaines à quelques années |
| **Désorbitation propulsive** | LEO | Les propulseurs abaissent le périgée à env. 200 km | Quelques jours |
| **Orbite cimetière** | GEO | Relèvement de l'orbite d'env. 300 km au-dessus de la GEO | Indéfini (pas de rentrée) |
| **Retrait de service héliocentrique** | Au-delà de la GEO | Échappement à l'orbite terrestre | Sans objet |

[Source : IADC-02-01 Rev. 4 [6] (options de retrait de service en LEO et en GEO) ; NASA, *State-of-the-Art of Small Spacecraft Technology*, Deorbit Systems, §13.1–§13.3 [27] (déclin naturel, dispositifs de traînée et désorbitation propulsive des petits engins spatiaux)]

Le paramètre déterminant est la durée de vie orbitale. La figure 3.2 montre comment la durée de vie varie avec l'altitude pour des coefficients balistiques représentatifs, ainsi que les limites de 25 ans de l'IADC et de 5 ans de la FCC ; les équations ci-dessous en donnent une première estimation, et le chapitre 7 traite en détail l'environnement de traînée atmosphérique.

![Durée de vie orbitale en fonction de l'altitude pour des coefficients balistiques représentatifs, avec les limites de 5 ans de la FCC et de 25 ans de l'IADC.](../assets/figures/fig_orbital_lifetime.png)

**Figure 3.2** — Durée de vie orbitale en fonction de l'altitude circulaire initiale pour des coefficients balistiques représentatifs $B = m/(C_D A)$ en activité solaire moyenne, calculée par la méthode de décroissance par traînée du chapitre 7 §7.3.3 (au maximum solaire, ces durées sont plusieurs fois plus courtes ; au minimum solaire, plusieurs fois plus longues). Les lignes horizontales indiquent les limites de retrait de service de 5 ans de la FCC et de 25 ans de l'IADC ; l'altitude à laquelle la courbe d'un engin spatial donné croise chaque ligne est l'orbite la plus haute qu'il peut occuper sans capacité de désorbitation active.

> **Équation clé.** La durée de vie orbitale d'un satellite en LEO due à la traînée atmosphérique vaut approximativement
>
> $$\tau \approx \frac{C_D \cdot A \cdot \rho \cdot a^2}{2m} \cdot \text{(intégrale complexe)}$$
>
> Règle empirique plus simple pour les orbites circulaires :
>
> $$\tau_{\text{years}} \approx \frac{h - 200}{30} \cdot \frac{m / A}{50}$$
>
> où $h$ est l'altitude en km, $m$ la masse en kg et $A$ la section transversale en m². Il ne faut y voir qu'un ordre de grandeur : la durée de vie réelle est fixée par l'activité solaire (à travers la densité de la haute atmosphère), par le coefficient de traînée et par l'excentricité, dont aucun ne figure dans la formule. Pour justifier la conformité, on utilise un outil de calcul de durée de vie tel que le logiciel DAS (*Debris Assessment Software*) de la NASA ou l'outil DRAMA de l'ESA.
>
> Plus précisément, le coefficient balistique vaut
>
> $$B = \frac{m}{C_D \cdot A}$$
>
> Plus $B$ est faible (masse plus faible, surface plus grande), plus la rentrée est rapide. Un CubeSat 3U ($m \approx 4$ kg, $A \approx 0.03$ m², $C_D \approx 2.2$) à 400 km a un $B \approx 61$ kg/m² et rentre dans l'atmosphère en 9 mois environ (entre 3 mois et 2 ans environ selon le cycle solaire ; chapitre 7, §7.3.3) ; la règle empirique ci-dessus surestime cette durée d'un facteur supérieur à dix.

### 3.6.5 Conséquences pratiques pour la conception de mission

| Décision de conception | Conséquence pour l'atténuation des débris |
|----------------|--------------------------|
| Choix de l'altitude de l'orbite | Les altitudes > 600 km exigent une désorbitation active ; > 700 km est fortement déconseillé pour un engin spatial non manœuvrant |
| Système propulsif | Exigé pour les altitudes > 500–600 km afin de respecter la règle des 25 ans (ou celle des 5 ans de la FCC) |
| Conception de la passivation | Il faut concevoir les circuits de déconnexion de la batterie, de dépressurisation et d'arrêt des roues |
| Choix des matériaux | Structures en aluminium privilégiées pour la conception pour la désintégration ; le titane et la fibre de carbone survivent à la rentrée |
| Évitement des collisions | Capacité de manœuvre ou service d'analyse de conjonctions (p. ex. 18th SDS, SSA de l'ESA) nécessaire |

> **Pratique industrielle.** La constellation OneWeb de première génération (648 satellites à environ 1200 km) embarque sur chaque satellite une propulsion électrique au xénon, utilisée pour monter d'une orbite d'injection d'environ 450 km jusqu'à l'altitude opérationnelle [23]. La décroissance naturelle depuis 1200 km prendrait des siècles : le retrait de service en fin de vie doit donc être actif, assuré soit par la propulsion du satellite, soit par un véhicule de servitude, et la fiabilité de la propulsion devient la question centrale de la conformité des grandes constellations en matière de débris.

---

## 3.7 Droit international de l'espace et CUPEEA

### 3.7.1 Les traités des Nations unies sur l'espace

Le cadre juridique des activités spatiales est établi par cinq traités des Nations unies négociés au sein du Comité des utilisations pacifiques de l'espace extra-atmosphérique (CUPEEA) :

| Traité | Année | Principales dispositions | États parties (1er janvier 2025) [19] |
|--------|------|----------------|-------------|
| **Traité sur l'espace extra-atmosphérique (OST)** | 1967 | L'exploration de l'espace est libre ; aucune appropriation nationale ; les États sont responsables de leurs activités nationales ; responsabilité pour les dommages | 116 États parties (dont le Canada) |
| **Accord sur le sauvetage** | 1968 | Restitution des astronautes et des objets spatiaux | 100 États parties |
| **Convention sur la responsabilité** | 1972 | L'État de lancement est responsable des dommages causés sur Terre (responsabilité absolue) et dans l'espace (responsabilité pour faute) | 100 États parties |
| **Convention sur l'immatriculation** | 1976 | Les États doivent immatriculer leurs objets spatiaux auprès des Nations unies | 76 États parties |
| **Accord sur la Lune** | 1979 | La Lune et les corps célestes sont le « patrimoine commun de l'humanité » | 17 États parties (NI les États-Unis, NI la Russie, NI la Chine) |

### 3.7.2 Principes juridiques clés pour la conception de mission

| Principe | Source | Conséquence |
|-----------|--------|------------|
| **Responsabilité de l'État** | OST, art. VI | Le gouvernement du Canada porte la responsabilité internationale de toutes les activités spatiales canadiennes, y compris les missions privées et universitaires |
| **Autorisation et surveillance** | OST, art. VI | Le Canada doit autoriser et surveiller en permanence toutes les activités spatiales non gouvernementales (d'où l'existence de la LSTS ; voir le chapitre 2, §2.6) |
| **Responsabilité pour les dommages** | Convention sur la responsabilité | Le Canada (en tant qu'État de lancement) est responsable des dommages causés par les satellites canadiens ; responsabilité absolue sur Terre, pour faute dans l'espace |
| **Immatriculation** | Convention sur l'immatriculation | Le Canada doit immatriculer ses objets spatiaux auprès des Nations unies ; l'ASC tient le registre national canadien des objets spatiaux et en transmet les données à Affaires mondiales Canada, qui les communique au Secrétaire général de l'ONU par la mission permanente à Vienne [26] |
| **Non-contamination** | OST, art. IX | Éviter toute contamination nuisible de l'espace et des corps célestes (protection planétaire) |
| **Prise en compte des intérêts d'autrui** | OST, art. IX | Mener les activités en tenant dûment compte des intérêts des autres États (atténuation des débris) |

### 3.7.3 Lignes directrices du CUPEEA sur la viabilité à long terme (2019)

En 2019, le CUPEEA a adopté 21 lignes directrices aux fins de la viabilité à long terme des activités spatiales. Elles sont volontaires mais politiquement importantes :

| Catégorie de lignes directrices | Nombre | Points clés |
|--------------------|----|------------|
| A. Cadre politique et réglementaire des activités spatiales | 5 | Cadres réglementaires nationaux et supervision, utilisation du spectre et des orbites, immatriculation des objets spatiaux |
| B. Sécurité des opérations spatiales | 10 | Échange de coordonnées et de données orbitales, surveillance des débris, analyse de conjonctions (y compris avant lancement), météorologie de l'espace, conception sûre, rentrées non contrôlées, lasers |
| C. Coopération internationale, renforcement des capacités et sensibilisation | 4 | Coopération, partage d'expérience, renforcement des capacités, sensibilisation du public |
| D. Recherche-développement scientifique et technique | 2 | Recherche pour une utilisation durable de l'espace ; nouvelles mesures de gestion de la population de débris |

[Source : A/74/20, rapport du CUPEEA, 2019, annexe II]

---

## 3.8 Suivi de la conformité dans une étude de conception concourante

Dans une équipe de conception concourante, le poste d'**ingénieur conformité** (chapitre 1, tableau 1.4 ; partie IV) est responsable de l'état de la conception au regard des normes, des licences et du contrôle des exportations. Ce poste tient un registre de conformité qui comprend au minimum les éléments du tableau 3.1. Certaines de ces vérifications peuvent être calculées directement à partir du modèle paramétrique partagé (durée de vie orbitale à partir de l'altitude, de la masse et de la surface ; limites de masse, de dimensions et de centre de gravité de la CDS), et un outil de conception concourante peut les signaler automatiquement dès qu'un paramètre change. D'autres sont par nature manuelles : les dépôts de licences, les classifications au titre du contrôle des exportations et l'applicabilité d'une norme relèvent du jugement et de démarches administratives que le registre consigne mais ne peut trancher.

**Tableau 3.1** — Éléments d'un registre de conformité de mission et degré d'automatisation possible de chacun.

| Élément | Objet du suivi | Niveau d'automatisation |
|---------|---------------|-----------------|
| **Matrice d'applicabilité des normes** | Normes ECSS/NASA/ISO applicables à la mission, et niveau d'adaptation retenu | Semi-automatisé (proposé selon le type de mission ; confirmé par jugement) |
| **Conformité en matière de débris** | Durée de vie après la mission, plan de passivation, risque de victimes | Automatisé (calculé à partir de l'orbite et de la masse) |
| **Liste de vérification LSTS** | Exigences de licence pour les missions canadiennes de télédétection | Manuel (liste de vérification avec conseils) |
| **État des notifications de spectre** | Avancement des démarches auprès d'ISDE et de l'UIT | Manuel (suivi d'état) |
| **Classification au titre du contrôle des exportations** | Classification ECCN/USML des composants clés | Manuel (par composant) |
| **Conformité à la CDS** | Conformité des interfaces mécaniques et électriques à la CDS Rev 14 | Semi-automatisé (vérifie masse, dimensions, centre de gravité) |

---

## Synthèse

| Thème | Point clé |
|-------|-------------|
| Système ECSS | Quatre branches (M, E, Q, U) ; trois types de documents (ST, HB, TM) ; l'adaptation est indispensable |
| Normes NASA | Organisées en NPD/NPR/NASA-STD/NASA-HDBK ; globalement équivalentes aux normes ECSS |
| CDS Rev 14 | Définit les interfaces mécaniques, électriques et opérationnelles des CubeSats ; la conformité est exigée pour un lancement partagé |
| Atténuation des débris | Règle des 25 ans de l'IADC ; règle des 5 ans de la FCC (à partir de 2024) ; passivation exigée ; oriente la conception de l'orbite et de la propulsion |
| Droit international | L'OST établit la responsabilité des États ; le Canada est responsable de toutes les activités spatiales canadiennes |
| CUPEEA | 21 lignes directrices sur la viabilité (2019) ; volontaires mais de plus en plus influentes |
| Suivi de la conformité | Relève du poste d'ingénieur conformité ; automatisé lorsque la vérification est numérique, manuel lorsqu'il s'agit d'un dépôt ou d'un jugement |

---

## Exercices

1. **Les interfaces et Mars Climate Orbiter.** Identifiez lesquels des 17 processus techniques communs du chapitre 1, §1.3, ont failli lors de la perte de Mars Climate Orbiter, et rédigez l'exigence d'interface (sous la forme en « doit » du chapitre 5) qui, si elle avait figuré dans le document de contrôle d'interface et avait été vérifiée, aurait évité la perte. Quelle méthode de vérification (ATIR(D)) lui attribueriez-vous ?

2. **Adapter un ensemble de normes.** Pour un CubeSat 3U d'observation de la Terre construit par une équipe universitaire disposant d'un budget modeste, sélectionnez cinq normes ECSS de la figure 3.1 à rendre applicables. Pour chacune, indiquez le niveau d'adaptation (complète, partielle, non applicable), donnez une justification en une phrase et nommez le document (PASP ou SEMP) dans lequel cette justification serait consignée. Identifiez une norme que vous avez délibérément choisi de *ne pas* rendre applicable et expliquez le risque que vous acceptez en l'omettant.

3. **Évolution du coût de la conformité.** À l'aide de la relation du §3.2.4, calculez le rapport entre le coût de conformité d'un satellite de 1000 kg auquel 40 normes sont applicables et celui d'un CubeSat de 10 kg auquel 5 normes sont applicables, en supposant le même $k$. Si le coût d'une mission évolue approximativement comme $M_{SC}^{0.9}$, la hausse annoncée du coût de conformité, de 5–10 % à 15–20 % du coût de la mission, est-elle cohérente avec l'équation ? Commentez ce que les exposants impliquent quant à l'endroit où concentrer l'effort de conformité pour les petites missions.

4. **Marge de sécurité.** Un rail de CubeSat est usiné dans de l'aluminium 7075-T6 (contrainte admissible à la limite élastique de 503 MPa, contrainte admissible à rupture de 572 MPa). L'analyse donne une contrainte appliquée de 310 MPa sous charge limite. Calculez la marge de sécurité vis-à-vis de la limite élastique (FoS 1,25) et vis-à-vis de la rupture (FoS 1,5) à l'aide du §3.3.3. Quel cas est dimensionnant ? Quelle contrainte appliquée ramènerait la marge dimensionnante à zéro, et à quelle charge de qualification (en multiples de la charge limite) la structure devrait-elle alors résister ?

5. **Audit de conformité à la CDS.** Retour sur UniSat-1 (chapitre 1, §1.7) : la conception a une masse de 1,0 kg, un centre de gravité situé à 1,5 cm du centre géométrique selon le grand axe, une antenne UHF déployable en ruban et un émetteur qui doit rester silencieux après le déploiement. Confrontez la conception à chaque ligne du §3.5.2 et indiquez si elle est conforme, non conforme, ou si une caractéristique de conception doit être ajoutée. Recommencez pour un CubeSat 3U d'OT de 4,2 kg doté de panneaux solaires déployables et d'un module de propulsion à gaz froid.

6. **Durée de vie orbitale et règle des 5 ans.** (a) À l'aide de la règle empirique du §3.6.4, estimez la durée de vie orbitale d'un CubeSat 3U ($m = 4$ kg, $A = 0.03$ m²) à 400, 500 et 600 km, ainsi que celle d'UniSat-1 ($m = 1$ kg, $A = 0.01$ m²) à 400 km. (b) Comparez votre résultat à 400 km avec l'affirmation de la même section fondée sur le coefficient balistique (« environ 9 mois, entre 3 mois et 2 ans environ selon le cycle solaire ») et avec la figure 3.2. Les estimations divergent ; expliquez pourquoi une règle empirique qui ignore l'activité solaire et la densité atmosphérique peut se tromper d'un facteur important, et indiquez sur quelle source vous vous appuieriez lors d'une revue de conception (le calcul physique du chapitre 7, §7.3.3, donne ≈ 9 mois à 400 km et ≈ 5 ans à 500 km pour le cas 3U). (c) Estimez, à partir de la figure 3.2, l'altitude circulaire la plus élevée à laquelle le CubeSat 3U pourrait être exploité sans propulsion tout en respectant la règle des 5 ans de la FCC.

7. **Passivation.** Énumérez toutes les sources d'énergie stockée d'un CubeSat 3U d'OT qui emporte une batterie lithium-ion, trois roues de réaction, un module de propulsion à gaz froid et un émetteur en bande S. Pour chacune, indiquez l'action de passivation exigée par l'ISO 24113 en fin de vie et la caractéristique de conception (circuit, vanne, commande) qui la permet. Lesquelles de ces actions doivent encore fonctionner après la défaillance du calculateur de vol principal ?

8. **État de lancement et responsabilité.** Un CubeSat universitaire canadien est lancé par un PSLV indien dans le cadre d'un contrat négocié par une société néerlandaise et, trois ans plus tard, entre en collision avec un étage supérieur russe hors d'usage. À l'aide du §3.7, identifiez les États qui sont des « États de lancement » au sens de la Convention sur la responsabilité, indiquez si c'est la responsabilité absolue ou la responsabilité pour faute qui s'applique, et quel État doit avoir immatriculé le CubeSat. Qu'implique l'article VI de l'OST quant aux obligations de l'université envers le gouvernement du Canada avant le lancement ?

9. **Constituer un registre de conformité.** Pour le CubeSat 3U d'OT, constituez un registre de conformité au format du tableau 3.1 comportant au moins huit lignes et couvrant l'applicabilité des normes, l'atténuation des débris, la LSTS, le spectre, le contrôle des exportations et la CDS. Pour chaque ligne, indiquez le ou les paramètres du modèle de conception partagé dont elle dépend, si la vérification peut être automatisée, et la phase du cycle de vie (chapitre 1, §1.4) à laquelle elle doit être close.

---

## Références

1. ECSS, *ECSS-S-ST-00C Rev.2 — ECSS system : Description, implementation and general requirements*, 2025. [https://ecss.nl/standard/ecss-s-st-00c-rev-2-description-implementation-and-general-requirements-21-november-2025/](https://ecss.nl/standard/ecss-s-st-00c-rev-2-description-implementation-and-general-requirements-21-november-2025/)
2. ECSS, *ECSS-E-ST-10C Rev.1 — System Engineering General Requirements*, 2017. [https://ecss.nl/standard/ecss-e-st-10c-rev-1-system-engineering-general-requirements-15-february-2017/](https://ecss.nl/standard/ecss-e-st-10c-rev-1-system-engineering-general-requirements-15-february-2017/)
3. ECSS, *ECSS-E-ST-32C Rev.1 — Structural General Requirements*, 2008. [https://ecss.nl/standard/ecss-e-st-32c-rev-1-structural-general-requirements/](https://ecss.nl/standard/ecss-e-st-32c-rev-1-structural-general-requirements/)
4. ECSS, *ECSS-U-AS-10C Rev.2 — Adoption Notice of ISO 24113 : Space systems — Space debris mitigation requirements*, 2024. [https://ecss.nl/standard/ecss-u-as-10c-rev-2-adoption-notice-of-iso-24113-space-systems-space-debris-mitigation-requirements-9-february-2024/](https://ecss.nl/standard/ecss-u-as-10c-rev-2-adoption-notice-of-iso-24113-space-systems-space-debris-mitigation-requirements-9-february-2024/)
5. ISO, *ISO 24113:2023 — Space Systems : Space Debris Mitigation Requirements*, 2023. [https://www.iso.org/standard/83494.html](https://www.iso.org/standard/83494.html)
6. IADC, *IADC-02-01 Rev. 4 — IADC Space Debris Mitigation Guidelines*, 2025 (reproduit dans le document des Nations unies A/AC.105/C.1/2025/CRP.9). [https://www.unoosa.org/res/oosadoc/data/documents/2025/aac_105c_12025crp/aac_105c_12025crp_9_0_html/AC105_C1_2025_CRP09E.pdf](https://www.unoosa.org/res/oosadoc/data/documents/2025/aac_105c_12025crp/aac_105c_12025crp_9_0_html/AC105_C1_2025_CRP09E.pdf)
7. Cal Poly, *CubeSat Design Specification (CDS) Rev 14.1*, 2022. [https://www.cubesat.org/s/CDS-REV14_1-2022-02-09.pdf](https://www.cubesat.org/s/CDS-REV14_1-2022-02-09.pdf)
8. NASA, *Systems Engineering Handbook* (SP-2016-6105 Rev 2), 2016. [https://www.nasa.gov/reference/systems-engineering-handbook/](https://www.nasa.gov/reference/systems-engineering-handbook/)
9. NASA, *NASA-STD-8719.14C — Process for Limiting Orbital Debris*, 2021. [https://standards.nasa.gov/standard/NASA/NASA-STD-871914](https://standards.nasa.gov/standard/NASA/NASA-STD-871914)
10. UNOOSA, *A/74/20 — Report of COPUOS*, 2019. [https://www.unoosa.org/oosa/en/ourwork/copuos/2019/index.html](https://www.unoosa.org/oosa/en/ourwork/copuos/2019/index.html)
11. UNOOSA, *Outer Space Treaty*, 1967. [https://www.unoosa.org/oosa/en/ourwork/spacelaw/treaties/outerspacetreaty.html](https://www.unoosa.org/oosa/en/ourwork/spacelaw/treaties/outerspacetreaty.html)
12. UNOOSA, *COPUOS Guidelines for the Long-term Sustainability of Outer Space Activities*, 2019. [https://www.unoosa.org/oosa/en/ourwork/topics/long-term-sustainability-of-outer-space-activities.html](https://www.unoosa.org/oosa/en/ourwork/topics/long-term-sustainability-of-outer-space-activities.html)
13. ESA, *ESA Space Debris Mitigation Compliance Verification Guidelines* (ESSB-HB-U-002 Issue 3), 2025. [https://sdup.esoc.esa.int/documents/download/ESA_Space_Debris_Mitigation_Compliance_Verification_Guidelines.pdf](https://sdup.esoc.esa.int/documents/download/ESA_Space_Debris_Mitigation_Compliance_Verification_Guidelines.pdf)
14. FCC, *47 CFR Part 25 — Satellite Communications* (y compris la règle de retrait de service en cinq ans adoptée par la décision FCC 22-74, applicable aux satellites lancés après le 29 septembre 2024). [https://www.ecfr.gov/current/title-47/chapter-I/subchapter-B/part-25](https://www.ecfr.gov/current/title-47/chapter-I/subchapter-B/part-25)
15. ECSS, *ECSS-E-ST-32-10C Rev.2 Corr.1 — Structural Factors of Safety for Spaceflight Hardware*, 2019. [https://ecss.nl/standard/ecss-e-st-32-10c-rev-2-corr-1-structural-factors-of-safety-for-spaceflight-hardware-1-august-2019/](https://ecss.nl/standard/ecss-e-st-32-10c-rev-2-corr-1-structural-factors-of-safety-for-spaceflight-hardware-1-august-2019/)
16. NASA, *Mars Climate Orbiter Mishap Investigation Board Phase I Report*, 1999. [https://llis.nasa.gov/llis_lib/pdf/1009464main1_0641-mr.pdf](https://llis.nasa.gov/llis_lib/pdf/1009464main1_0641-mr.pdf)
17. NASA/JPL, *Mars Climate Orbiter Arrival* (dossier de presse), 1999. [https://www.jpl.nasa.gov/news/press_kits/mcoarrivehq.pdf](https://www.jpl.nasa.gov/news/press_kits/mcoarrivehq.pdf)
18. ESA Space Debris Office, « Space debris by the numbers » (statistiques DISCOS, mises à jour le 17 novembre 2026). [https://sdup.esoc.esa.int/discosweb/statistics/](https://sdup.esoc.esa.int/discosweb/statistics/)
19. UNOOSA, *Status of International Agreements relating to Activities in Outer Space as at 1 January 2025* (A/AC.105/C.2/2025/CRP.9/Corr.1), 2025. [https://www.unoosa.org/documents/pdf/copuos/lsc/wg-tre/AC105_C2_2025_CRP09Corr01E.pdf](https://www.unoosa.org/documents/pdf/copuos/lsc/wg-tre/AC105_C2_2025_CRP09Corr01E.pdf)
20. ESA, *ESA Space Debris Mitigation Policy* (ESA/ADMIN/IPOL(2023)1), 2023. [https://technology.esa.int/upload/media/ESA-ADMIN-IPOL-2023-1-Space-Debris-Mitigation-Policy-Final.pdf](https://technology.esa.int/upload/media/ESA-ADMIN-IPOL-2023-1-Space-Debris-Mitigation-Policy-Final.pdf)
21. ESA, *ESA Space Debris Mitigation Requirements* (ESSB-ST-U-007 Issue 1), 2023. [https://technology.esa.int/upload/media/DGHKMZ_6542582e18e33.pdf](https://technology.esa.int/upload/media/DGHKMZ_6542582e18e33.pdf)
22. USGS, *System Characterization Report on Planet's SuperDove* (Open-File Report 2021–1030–F), US Geological Survey, 2022. [https://pubs.usgs.gov/publication/ofr20211030F](https://pubs.usgs.gov/publication/ofr20211030F)
23. eoPortal, « OneWeb Minisatellite Constellation », ESA eoPortal Directory. [https://eoportal.org/satellite-missions/oneweb](https://eoportal.org/satellite-missions/oneweb)
24. ECSS, *ECSS system — Tailoring* (ECSS-S-ST-00-02C Draft 1 ; projet non approuvé, voir aussi), 2020. [https://ecss.nl/standard/ecss-s-st-00-02c-draft-1-tailoring-15-june-2020/](https://ecss.nl/standard/ecss-s-st-00-02c-draft-1-tailoring-15-june-2020/)
25. ECSS, « Members » (ASC inscrite comme membre associé), ecss.nl, consulté en novembre 2026. [https://ecss.nl/organization/members/](https://ecss.nl/organization/members/)
26. Sous-comité juridique du CUPEEA, *Schematic overview of national regulatory frameworks for space activities* (A/AC.105/C.2/2025/CRP.6), UNOOSA, 2 mai 2025, entrée « Canada », colonne « Registration ». [https://www.unoosa.org/documents/pdf/copuos/lsc/wg-tre/AC105_C2_2025_CRP06E.pdf](https://www.unoosa.org/documents/pdf/copuos/lsc/wg-tre/AC105_C2_2025_CRP06E.pdf)
27. NASA Small Spacecraft Systems Virtual Institute, *State-of-the-Art of Small Spacecraft Technology*, chapitre 13 « Deorbit Systems », NASA Ames Research Center, édition 2026. [https://www.nasa.gov/smallsat-institute/sst-soa/deorbit-systems/](https://www.nasa.gov/smallsat-institute/sst-soa/deorbit-systems/)
