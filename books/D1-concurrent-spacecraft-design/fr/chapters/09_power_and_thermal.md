# Partie II — Conception des sous-systèmes

# Chapitre 9 — Alimentation électrique et contrôle thermique

> **Lectures préalables conseillées.** SMAD4 §21.2 (puissance) et §22.2 (thermique) ; ECSS-E-ST-20C Rev.2 §5 (puissance électrique) ; ECSS-E-ST-31C (contrôle thermique) ; Patel, *Spacecraft Power Systems*, chap. 3–4 ; Gilmore, *Spacecraft Thermal Control Handbook*, vol. 1, chap. 1–4. Ce chapitre utilise l'orbite du chapitre 7 (période, fraction d'éclipse) et le bilan de puissance par mode du chapitre 8, §8.4.3 ; les équations de dimensionnement sont démontrées à partir des premiers principes dans la partie V (§V.10–§V.12).

## Objectifs d'apprentissage

À la fin de ce chapitre, vous serez en mesure de :

1. dimensionner un générateur solaire à partir de la demande de puissance de la mission, du profil d'éclipse et de la dégradation ;
2. dimensionner une batterie à partir de la demande d'énergie en éclipse, de la profondeur de décharge et des exigences de durée de vie en cycles ;
3. calculer la puissance moyenne sur l'orbite par une analyse des rapports cycliques ;
4. expliquer l'architecture de l'EPS (DET ou PPT, MPPT, régulation du bus) et exposer la physique de chaque solution ;
5. effectuer une analyse de bilan thermique de premier ordre (cas chaud et cas froid) avec la démonstration radiative complète ;
6. choisir les moyens de contrôle thermique et appliquer les marges thermiques de l'ECSS ;
7. expliquer la constitution d'un MLI, le fonctionnement d'un caloduc et le dimensionnement des réchauffeurs ;
8. vérifier le bouclage d'une conception électrique et thermique dans chaque mode opérationnel.

---

## 9.1 Architecture du sous-système d'alimentation électrique

*[Source : NASA, *State-of-the-Art Small Spacecraft Technology* (2026), §3.1 et §3.6 (p. 28 et 50) ; Rojas, Takashi et Cho (2020) pour les topologies DET et PPT ; ECSS-E-ST-20C Rev.2. Lecture complémentaire : SMAD4, §21.2 ; Patel, chap. 3.]*

Tout le reste du satellite fonctionne avec ce que fournit l'EPS. Son rôle est de produire de l'énergie électrique à partir du rayonnement solaire, d'en stocker assez pour alimenter les charges pendant chaque éclipse, puis de la conditionner et de la commuter afin que chaque équipement reçoive, dans chaque mode, la tension qu'il attend. Il n'existe aucune source extérieure de secours ni aucun technicien pour remplacer une pièce : générateur solaire, batterie et électronique de puissance doivent fonctionner comme un système fermé et autogéré, de la séparation à la fin de la mission. La figure 9.1 présente l'architecture de référence retenue dans ce chapitre.

<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 272" style="max-width:540px; font-family: Montserrat, sans-serif;">
  <rect x="6" y="96" width="120" height="64" rx="4" fill="#fef3c7" stroke="#d97706" stroke-width="2"/>
  <text x="66.0" y="116" text-anchor="middle" font-size="13" fill="#92400e" font-weight="bold">Gén. solaire</text>
  <text x="66.0" y="132" text-anchor="middle" font-size="12" fill="#92400e">GaAs, η 29,5 %</text>
  <text x="66.0" y="148" text-anchor="middle" font-size="12" fill="#92400e">à 1361 W/m²</text>
  <line x1="126" y1="128" x2="140" y2="128" stroke="#64748b" stroke-width="2"/>
  <path d="M138,123 L148,128 L138,133 Z" fill="#64748b"/>
  <rect x="148" y="96" width="96" height="64" rx="4" fill="#e0e7ff" stroke="#4f46e5" stroke-width="2"/>
  <text x="196.0" y="124" text-anchor="middle" font-size="13" fill="#3730a3" font-weight="bold">MPPT</text>
  <text x="196.0" y="140" text-anchor="middle" font-size="12" fill="#3730a3">régulateur</text>
  <line x1="244" y1="128" x2="364" y2="128" stroke="#dc2626" stroke-width="3"/>
  <text x="306" y="102" text-anchor="middle" font-size="12" font-weight="bold" fill="#dc2626">bus régulé</text>
  <text x="306" y="118" text-anchor="middle" font-size="12" fill="#dc2626">3,3 V, 5 V, batt.</text>
  <line x1="298" y1="130" x2="298" y2="200" stroke="#16a34a" stroke-width="2"/>
  <text x="290" y="176" text-anchor="end" font-size="12" fill="#15803d">charge /</text>
  <text x="290" y="191" text-anchor="end" font-size="12" fill="#15803d">décharge</text>
  <rect x="240" y="200" width="116" height="56" rx="4" fill="#dcfce7" stroke="#16a34a" stroke-width="2"/>
  <text x="298.0" y="224" text-anchor="middle" font-size="13" fill="#166534" font-weight="bold">Batterie</text>
  <text x="298.0" y="240" text-anchor="middle" font-size="12" fill="#166534">Li-ion, DoD 30 %</text>
  <line x1="364" y1="57" x2="364" y2="233" stroke="#64748b" stroke-width="1.5"/>
  <text x="534" y="17" text-anchor="end" font-size="12" font-weight="bold" fill="#475569">lignes de charge commutées</text>
  <text x="534" y="32" text-anchor="end" font-size="12" fill="#475569">(C = commutable)</text>
  <line x1="364" y1="57" x2="374" y2="57" stroke="#64748b" stroke-width="1.5"/>
  <rect x="374" y="40" width="160" height="34" rx="4" fill="#dbeafe" stroke="#2563eb"/>
  <text x="454" y="62" text-anchor="middle" font-size="12" fill="#1e40af">Charge utile (C)</text>
  <line x1="364" y1="101" x2="374" y2="101" stroke="#64748b" stroke-width="1.5"/>
  <rect x="374" y="84" width="160" height="34" rx="4" fill="#dbeafe" stroke="#2563eb"/>
  <text x="454" y="106" text-anchor="middle" font-size="12" fill="#1e40af">SCAO (C)</text>
  <line x1="364" y1="145" x2="374" y2="145" stroke="#64748b" stroke-width="1.5"/>
  <rect x="374" y="128" width="160" height="34" rx="4" fill="#dbeafe" stroke="#2563eb"/>
  <text x="454" y="150" text-anchor="middle" font-size="12" fill="#1e40af">Émetteur (C)</text>
  <line x1="364" y1="189" x2="374" y2="189" stroke="#64748b" stroke-width="1.5"/>
  <rect x="374" y="172" width="160" height="34" rx="4" fill="#dbeafe" stroke="#2563eb"/>
  <text x="454" y="194" text-anchor="middle" font-size="12" fill="#1e40af">OBC (permanent)</text>
  <line x1="364" y1="233" x2="374" y2="233" stroke="#64748b" stroke-width="1.5"/>
  <rect x="374" y="216" width="160" height="34" rx="4" fill="#dbeafe" stroke="#2563eb"/>
  <text x="454" y="238" text-anchor="middle" font-size="12" fill="#1e40af">Réchauffeurs (thermost.)</text>
</svg>

**Figure 9.1** — EPS de référence d'un CubeSat : générateur solaire, dispositif de recherche du point de puissance maximale, bus régulé, batterie et lignes de charge commutées.

### 9.1.1 Physique de la cellule solaire

Une cellule photovoltaïque convertit l'énergie des photons en énergie électrique par effet photovoltaïque. Lorsqu'un photon d'énergie $E = h\nu \geq E_g$ (où $E_g$ est la largeur de bande interdite du semi-conducteur) frappe la cellule, il fait passer un électron de la bande de valence à la bande de conduction, créant une paire électron-trou. Le champ électrique interne de la jonction p-n entraîne les porteurs vers des bornes opposées, ce qui produit une tension ($V_{oc}$) et un courant ($I_{sc}$).

**Cellules à simple jonction et cellules multijonctions :**

Une cellule à simple jonction (p. ex. en silicium, $E_g = 1.12$ eV) ne peut absorber que les photons tels que $E \geq E_g$. Les photons tels que $E < E_g$ la traversent sans être absorbés ; les photons tels que $E \gg E_g$ perdent leur énergie excédentaire sous forme de chaleur (pertes par thermalisation). Le rendement maximal théorique d'une cellule à simple jonction sous éclairement AM0 (spatial) est d'environ 31 % (limite de Shockley-Queisser).

Les cellules multijonctions (MJ) empilent deux ou trois jonctions p-n de matériaux semi-conducteurs différents, chacune étant accordée pour absorber une partie différente du spectre solaire :

| Technologie de cellule | Structure | Bandes interdites (eV) | Rendement AM0 | Coefficient de température | Héritage en vol |
|----------------|-----------|---------------|----------------|------------------|-----------------|
| **Si monocristallin** | Simple jonction | 1,12 | 16–18 % | −0,45 %/°C | Très étendu (ISS, nombreux satellites LEO) |
| **GaAs simple jonction** | Simple jonction | 1,42 | 22–24 % | −0,21 %/°C | Modéré |
| **InGaP/GaAs double jonction** | 2 jonctions | 1,86 / 1,42 | 26–28 % | −0,20 %/°C | Modéré |
| **InGaP/GaAs/Ge triple jonction** | 3 jonctions (à accord de maille) | 1,86 / 1,42 / 0,67 | 28–30 % | −0,19 %/°C | Très étendu (> 90 % des engins spatiaux modernes) |
| **InGaP/GaAs/InGaAs IMM** | 3 jonctions (métamorphique inversée) | 1,86 / 1,42 / 1,0 | 32–33 % | −0,18 %/°C | En progression |

*[Source : fiches techniques de fabricants de cellules spatiales ; NASA, *State-of-the-Art Small Spacecraft Technology* (2026), §3.2.1 et tableau 3-1 (p. 30–31 : cellules III–V multijonctions, environ 30 % nominal et jusqu'à 34 %, contre environ 20 % pour le silicium monojonction) ; Green et al., « Solar Cell Efficiency Tables (version 62) », 2023, pour les rendements records de laboratoire (surtout terrestres, AM1.5). Les produits de fabricants cités dans ce chapitre sont des exemples représentatifs, et non des recommandations.]*

**Pourquoi le GaAs triple jonction domine dans l'espace :** le spectre solaire AM0 (au-dessus de l'atmosphère) est plus riche en photons UV et bleus que le spectre terrestre AM1.5. Les cellules triple jonction captent cette énergie sur trois bandes interdites. La cellule supérieure (InGaP, $E_g = 1.86$ eV) absorbe le bleu et l'UV, la cellule intermédiaire (GaAs, $E_g = 1.42$ eV) le visible, et la cellule inférieure (Ge, $E_g = 0.67$ eV) le proche infrarouge. Chaque jonction apporte sa tension en série, tandis que le courant est limité par la jonction qui débite le moins (contrainte d'égalité des courants).

**Effets de la température :** en orbite, les cellules solaires fonctionnent entre 40 et 80 °C selon leur montage et l'orbite. Le rendement des cellules diminue lorsque la température augmente, en raison de l'accroissement de la concentration intrinsèque de porteurs (qui réduit $V_{oc}$). Le coefficient de température du GaAs triple jonction est d'environ −0,19 %/°C en relatif, si bien qu'une cellule donnée pour 29,5 % à 28 °C tombe à environ 28,5 % à 80 °C. Il faut en tenir compte dans les calculs du bilan de puissance :

$$\eta_{\text{cell}}(T) = \eta_{\text{ref}} \times [1 + \beta_T (T - T_{\text{ref}})]$$

où $\beta_T \approx -0.0019$ /°C pour le GaAs triple jonction et $T_{\text{ref}} = 28$ °C (conditions d'essai normalisées). (L'indice distingue ce coefficient de l'angle bêta de l'orbite du chapitre 7.)

*[Source : NASA, *State-of-the-Art Small Spacecraft Technology* (2026), §3.2.1 (p. 31 : rayonnements, noircissement du verre de protection et de l'adhésif, contamination, défaillances mécaniques et électriques) ; Rauschenbach, *Solar Cell Array Design Handbook* (JPL SP 43-38), vol. 1, 1976 (effets des rayonnements, des ultraviolets et des micrométéoroïdes ; verres de protection). Les taux de perte annuels sont des valeurs indicatives propres à ce livre.]*

**Pourquoi un générateur perd de la puissance.** La puissance d'un générateur solaire diminue au fil de la mission pour plusieurs raisons, que le concepteur regroupe dans un facteur de dégradation unique. Dans la plupart des orbites, la principale est le rayonnement corpusculaire : les protons et électrons piégés, ainsi que les protons des événements solaires, déplacent des atomes du cristal de la cellule ; ces défauts raccourcissent la durée de vie des porteurs minoritaires et le courant diminue. Les dommages radiatifs s'expriment généralement en fluence équivalente d'électrons de 1 MeV. À titre indicatif, on retient des pertes annuelles de 2–3 % en LEO, de 5–8 % en MEO, où l'orbite traverse la ceinture de protons, et de 1–2 % en GEO. Des contributions plus faibles proviennent du noircissement de l'adhésif du verre de protection sous l'effet des ultraviolets, du piquage lent de ce verre par les micrométéoroïdes, de la contamination des surfaces et, en GEO et en orbite polaire où la charge différentielle est la plus forte, d'arcs électrostatiques susceptibles d'endommager définitivement les interconnexions.

Un verre de protection en borosilicate dopé au cérium, généralement de 100 à 150 µm d'épaisseur, arrête une grande partie du flux de particules de faible énergie et filtre les ultraviolets. Le facteur de dégradation combiné s'écrit :

$$L_d = (1 - \delta)^n$$

où $\delta = 0.025$ (2,5 %/an pour le GaAs triple jonction en LEO avec un verre de protection standard) et $n$ = durée de la mission en années.

### 9.1.2 Générateurs solaires fixés sur la structure ou déployables

Les **cellules fixées sur la structure** sont collées directement sur les panneaux extérieurs du satellite. C'est la solution la plus simple et la plus fiable (ni mécanisme de déploiement, ni charnières, ni moteurs d'entraînement), mais sa surface est fortement limitée.

| Montage | Avantages | Inconvénients | Puissance typique |
|----------|-----------|---------------|--------------|
| **Fixé sur la structure** | Aucun risque lié à un mécanisme, aucune puissance consommée pour l'orientation, masse faible, coût faible | Surface limitée (surface du satellite seulement), géométrie d'éclairement défavorable pour un satellite pointé au nadir, température des cellules élevée | 1U : ~2 W, 3U : ~7 W, 6U : ~12 W |
| **Déployable fixe** | Surface 2–4× plus grande, meilleur angle solaire, cellules moins chaudes (refroidissement radiatif par la face arrière) | Mécanisme de déploiement (point de défaillance unique), augmentation de la traînée aérodynamique, dynamique structurale | 3U : ~15–25 W, 6U : ~30–48 W |
| **Déployable orientable** | Incidence solaire optimale ($\cos\theta \approx 1$), puissance maximale | Le SADM (mécanisme d'entraînement du générateur solaire) ajoute masse, coût et complexité, et le moteur consomme en permanence | Grands engins spatiaux : 100+ W |

**Exemples de missions réelles :**

- **Planet SuperDove (3U+) :** cellules fixées sur la structure + deux ailes déployables fixes ; environ 25 W en BOL selon les estimations (Planet ne publie pas les caractéristiques de son EPS). Les panneaux déployables, à charnières à ressort, sont repliés contre le corps 3U pendant le lancement et se déploient après l'éjection du distributeur.
- **ASTERIA (6U, JPL) :** deux panneaux déployables plus des cellules sur le panneau supérieur, 48 W en BOL, cellules triple jonction sur des générateurs déployables commerciaux.
- **CubeSats 1U déployés depuis l'ISS :** cellules fixées sur la structure uniquement, 2–3 W. Suffisant pour des missions simples de capteurs à faible rapport cyclique.

### 9.1.3 Types d'architectures

| Architecture | Principe de fonctionnement (physique) | Rendement | Complexité | Usage typique |
|-------------|----------------------|-----------|-----------|------------|
| **DET** (transfert direct d'énergie, *Direct Energy Transfer*) | Le générateur solaire est relié directement au bus ; un régulateur shunt dérive l'excédent de courant vers un banc de résistances (dissipé sous forme de chaleur) lorsque la production du générateur dépasse la charge. Aucun régulateur série entre le générateur et le bus. La tension varie avec l'éclairement. | 80–85 % (pertes shunt) | Faible | Engins spatiaux GEO éprouvés, certains CubeSats |
| **PPT / MPPT** (recherche du point de puissance maximale) | Un convertisseur continu-continu (généralement élévateur ou abaisseur-élévateur) placé entre le générateur et le bus ajuste en permanence son impédance d'entrée pour faire fonctionner le générateur à son point de puissance maximale (MPP). Utilise un algorithme de perturbation et observation ou de conductance incrémentale. Extrait 10–15 % de puissance de plus qu'une architecture DET, surtout aux températures hors nominal et en fin de vie. | 90–95 % | Moyenne | La plupart des CubeSats modernes |
| **Bus non régulé** | La batterie est reliée directement au bus d'alimentation par de simples transistors FET de protection. La tension du bus est égale à celle de la batterie (de 3,0 V à vide à 4,2 V en pleine charge par élément, soit 6,0–8,4 V en configuration 2S). Les sous-systèmes doivent tolérer les variations de tension. | La plus élevée (aucune perte de régulateur) | La plus faible | CubeSats très simples, missions 1U |
| **Bus régulé** | Des convertisseurs continu-continu créent des rails de tension fixes (3,3 V, 5 V, 12 V) à partir de la batterie ou du générateur. Les sous-systèmes voient une tension constante quel que soit l'état de la batterie. Ajoute ~5–10 % de pertes dans les régulateurs, mais simplifie grandement la conception des sous-systèmes. | Bon (85–90 % au global) | Moyenne | La plupart des cartes EPS COTS pour CubeSat |

*[Source : topologies DET et PPT, bus fixé par la batterie et bus régulé tels que définis par Rojas, Takashi et Cho (2020), §1 (en libre accès, CC BY) ; NASA, *State-of-the-Art Small Spacecraft Technology* (2026), §3.6 (p. 50 : un bus batterie à 8,2 V avec des sorties régulées à 5,0 V et 3,3 V constitue l'architecture traditionnelle des petits engins spatiaux). Les rendements et les valeurs du point de puissance maximale donnés dans ce tableau et dans le paragraphe suivant sont des valeurs indicatives propres à ce livre.]*

**Physique du MPPT :** la caractéristique I-V d'une cellule solaire présente un « coude » marqué où la puissance extraite ($P = I \times V$) est maximale. En circuit ouvert ($I = 0$), la tension est maximale mais la puissance est nulle. En court-circuit ($V = 0$), le courant est maximal mais la puissance est nulle. Le MPP se situe à environ 75–80 % de $V_{oc}$ et 90–95 % de $I_{sc}$. La température déplace la caractéristique I-V (une température $T$ plus élevée décale $V_{oc}$ vers la gauche), donc le MPP se déplace. Un contrôleur MPPT suit ce point de façon dynamique, avec une mise à jour typiquement toutes les 0,1 à 1 s. Les convertisseurs MPPT courants pour CubeSat atteignent un rendement de suivi de 95–97 %.

**Régulation de la charge de la batterie :** l'EPS doit empêcher la surcharge (qui provoque un dépôt de lithium métallique, un dégagement gazeux et un emballement thermique dans les éléments Li-ion) et la décharge profonde (qui provoque la dissolution du cuivre du collecteur de courant négatif et endommage définitivement l'élément). Les cartes EPS modernes pour CubeSat mettent en œuvre :

- **la charge CC-CV :** charge à courant constant jusqu'à ce que la tension de l'élément atteigne 4,2 V, puis charge à tension constante avec décroissance du courant jusqu'à ce qu'il passe sous C/20 ;
- **la coupure sur sous-tension :** déconnexion du bus lorsque la tension de l'élément descend sous 3,0 V (ou 2,8 V en urgence) ;
- **l'équilibrage des éléments :** pour les configurations à plusieurs éléments en série (2S ou plus), des circuits d'équilibrage passifs ou actifs maintiennent les éléments à moins de 50 mV les uns des autres ;
- **les seuils de coupure en température :** charge inhibée en dessous de 0 °C et au-dessus de 45 °C (charger un élément Li-ion sous 0 °C provoque un dépôt de lithium métallique).

**Standard CubeSat :** la plupart des cartes EPS commerciales associent MPPT et bus régulé avec des rails de 3,3 V et 5 V, plus un rail batterie non régulé (6,0–8,4 V pour du Li-ion 2S).

---

## 9.2 Dimensionnement du générateur solaire

La chaîne de dimensionnement ci-dessous est la forme de référence utilisée dans tout le manuel ; la partie V, §V.11, la démontre à partir du bilan énergétique sur l'orbite et montre son équivalence avec la forme fondée sur la fraction d'éclipse que l'on trouve dans certains ouvrages.

> **Équations clés — dimensionnement du générateur solaire**
>
> **Étape 1 : demande de puissance moyenne sur l'orbite** (chapitre 8, §8.4.4) :
> $$P_{\text{avg}} = \sum_{\text{modes}} P_{\text{mode}} \times f_{\text{duty,mode}}$$
>
> **Étape 2 : puissance requise du générateur en fin de vie.** Pendant l'arc éclairé ($t_{\text{sun}}$), le générateur doit fournir la charge de la phase éclairée par la chaîne diurne et, dans le même temps, restituer à la batterie l'énergie que la charge en éclipse ($P_{\text{ecl}}$ pendant $t_{\text{ecl}}$) y a puisée, par la chaîne charge-stockage-décharge :
> $$P_{\text{SA,EOL}} = \frac{\dfrac{P_{\text{sun}}\, t_{\text{sun}}}{\eta_{\text{sun}}} + \dfrac{P_{\text{ecl}}\, t_{\text{ecl}}}{\eta_{\text{ecl}}}}{t_{\text{sun}}}$$
> où $P_{\text{sun}}$ est la demande du mode éclairé de pointe (le générateur doit couvrir le mode éclairé le plus défavorable, et non la moyenne), $\eta_{\text{sun}}$ est le rendement de la chaîne générateur-charge en phase éclairée (régulateur seul, ≈ 0,90) et $\eta_{\text{ecl}} = \eta_{\text{charge}} \times \eta_{\text{discharge}} \times \eta_{\text{regulator}}$ est le rendement de la chaîne générateur-batterie-charge (≈ 0,92 × 0,95 × 0,90 ≈ 0,79 pour un EPS de CubeSat typique). Utiliser un rendement global $\eta_{\text{ecl}} \approx 0.90$ est courant dans les manuels, mais légèrement optimiste.
>
> **Étape 3 : puissance en début de vie, compte tenu de la dégradation et de la température :**
> $$P_{\text{SA,BOL}} = \frac{P_{\text{SA,EOL}}}{L_d \times L_T}$$
> où $L_d = (1 - \delta)^n$ est le facteur de dégradation due aux rayonnements ($\delta = 0.025$/an pour le GaAs triple jonction en LEO) et $L_T = 1 + \beta_T (T_{\text{cell}} - T_{\text{ref}})$ est le facteur de déclassement en température ($\beta_T = -0.0019$/°C, $T_{\text{ref}} = 28$ °C, $T_{\text{cell}}$ typiquement 60–80 °C en LEO). Pour une cellule fonctionnant à 65 °C : $L_T = 1 + (-0.0019)(65 - 28) = 0.930$ (7 % de perte de puissance due à la température).
>
> **Étape 4 : surface du générateur :**
> $$A_{\text{SA}} = \frac{P_{\text{SA,BOL}}}{\eta_{\text{cell}} \times S \times \cos\theta \times f_{\text{pack}} \times f_{\text{cover}}}$$
> où :
> - $\eta_{\text{cell}} = 0.295$ (rendement du GaAs triple jonction sous AM0 et à 28 °C, soit la valeur nominale STC) ;
> - $S = 1361$ W/m² (constante solaire à 1 UA, Kopp & Lean 2011) ;
> - $\theta$ = **angle d'incidence solaire sur le générateur** (angle entre la normale au générateur et la direction du Soleil). Il vaut 0° pour un générateur orienté vers le Soleil. Pour un panneau fixe sur un satellite pointé au nadir, il est fixé par l'angle bêta de l'orbite du chapitre 7 : un panneau dont la normale est perpendiculaire au plan orbital voit un angle constant $\theta = 90° - |\beta|$, tandis qu'un panneau dont la normale est dans le plan orbital (la face zénith) voit $\cos\theta = \cos\beta\cos\nu$ varier le long de l'arc éclairé, si bien que l'on retient sa moyenne sur l'arc éclairé. Une aile déployable inclinée vers le Soleil sur une orbite héliosynchrone atteint typiquement un $\theta$ effectif moyen sur l'orbite de 20 à 25° ;
> - $f_{\text{pack}} = 0.85$–$0.90$ (taux de remplissage : fraction de la surface du panneau couverte de cellules, une fois déduits les espaces réservés aux interconnexions, aux dégagements en bordure et au passage du harnais) ;
> - $f_{\text{cover}} = 0.97$ (pertes de transmission du verre de protection, typiquement 2 à 4 %).
>
> **Étape 5 : masse du générateur :**
> $$m_{\text{SA}} = A_{\text{SA}} \times \sigma_{\text{SA}} + m_{\text{mechanism}}$$
> où $\sigma_{\text{SA}}$ est la masse surfacique du panneau : fixé sur la structure (cellules sur substrat Al) ≈ 2,0–2,5 kg/m² ; déployable rigide (nid d'abeilles Al/CFRP) ≈ 1,5–2,0 kg/m² ; déployable souple ≈ 0,8–1,2 kg/m² ; $m_{\text{mechanism}}$ (charnière, ressort, mécanisme de gerbage) vaut typiquement 0,1–0,3 kg par panneau pour les CubeSats.

La figure 9.2 montre ce que l'équation de dimensionnement met en balance : la production est une impulsion quasi rectangulaire sur l'arc éclairé, tandis que la charge est un empilement de la puissance permanente du bus, de la puissance des réchauffeurs et des pointes brèves de prise de vue et de liaison descendante, dont certaines tombent en éclipse et doivent être fournies par la batterie.

![Production de puissance et profil de charge empilé sur une orbite.](../assets/figures/fig_power_modes.png)

**Figure 9.2** — En haut : production du générateur solaire au cours d'une orbite (arc éclairé et éclipse). En bas : profil de charge empilé illustratif par sous-système, avec les pointes de prise de vue et de liaison descendante superposées aux charges permanentes du bus et des réchauffeurs. Le générateur doit fournir la charge de la phase éclairée et recharger l'énergie de l'éclipse pendant l'arc éclairé.

> **Exemple résolu — générateur solaire d'EOSat-3U**
>
> **Données** (chapitre 7, §7.2, et chapitre 8, tableau 8.5) : orbite héliosynchrone à 500 km, $T = 94.6$ min, $t_{\text{sun}} = 58.8$ min, $t_{\text{ecl}} = 35.8$ min ; demande de pointe en phase éclairée $P_{\text{sun}} = 13.5$ W (mode prise de vue), $P_{\text{ecl}} = 4.5$ W ; durée de la mission 3 ans ; température des cellules 65 °C ; des ailes déployables avec un angle effectif moyen sur l'orbite $\theta = 23°$ ; $\eta_{\text{sun}} = 0.90$, $\eta_{\text{ecl}} = 0.92 \times 0.95 \times 0.90 = 0.786$.
>
> **Étape 2 : puissance du générateur en EOL**
> $\dfrac{P_{\text{sun}}}{\eta_{\text{sun}}} = \dfrac{13.5}{0.90} = 15.00$ W $\qquad \dfrac{P_{\text{ecl}}\, t_{\text{ecl}}}{\eta_{\text{ecl}}\, t_{\text{sun}}} = \dfrac{4.5 \times 35.8}{0.786 \times 58.8} = \dfrac{161.1}{46.2} = 3.49$ W
>
> $P_{\text{SA,EOL}} = 15.00 + 3.49 = 18.49$ W
>
> **Étape 3 : puissance en BOL, avec 3 ans de dégradation et la température**
> $L_d = (1 - 0.025)^3 = 0.9269$ ; $\quad L_T = 1 + (-0.0019)(65 - 28) = 0.930$
>
> $P_{\text{SA,BOL}} = \dfrac{18.49}{0.9269 \times 0.930} = \dfrac{18.49}{0.862} = 21.45$ W
>
> **Étape 4 : surface du générateur**
> $A_{\text{SA}} = \dfrac{21.45}{0.295 \times 1361 \times \cos 23° \times 0.85 \times 0.97} = \dfrac{21.45}{0.295 \times 1361 \times 0.9205 \times 0.85 \times 0.97} = \dfrac{21.45}{304.7} = 0.0704$ m²
>
> Cela correspond à environ 27 cm × 27 cm, un peu plus que ce qu'offre une seule aile déployable commerciale pour 3U (jusqu'à ~0,06 m² chacune) : la conception exige donc deux ailes.
>
> **Étape 5 : masse du générateur (déployable, rigide)**
> $m_{\text{SA}} = 0.0704 \times 1.8 + 0.15 = 0.127 + 0.15 = 0.28$ kg (panneau + mécanisme)
>
> **Comparaison avec Planet SuperDove :** le SuperDove utilise des cellules fixées sur la structure plus deux ailes déployables, pour environ 25 W en BOL selon les estimations. Les 21 W en BOL calculés ici sont cohérents avec cette valeur ; les quelques watts supplémentaires du SuperDove permettent de faire se chevaucher la prise de vue et la liaison descendante en bande X.
>
> **Mise en garde sur les données d'entrée.** Le dimensionnement ci-dessus utilise les allocations du tableau 8.5 (pointe de 13,5 W en prise de vue, 4,5 W en éclipse). Le chapitre 12, §12.5.3, le refait avec les valeurs des fiches techniques des équipements choisis : 13,2 W en prise de vue et 4,4 W en éclipse donnent ≈ 21,0 W en BOL, dans les 36 W des deux ailes retenues. Le mode liaison descendante (11,2 W) dépasse son allocation de 10 W mais reste sous la pointe de prise de vue, si bien que le générateur n'est pas concerné et que le point ouvert est l'allocation de la liaison descendante. Lors de la première itération, avec un émetteur de 2 W RF consommant 11 W en continu, la même vérification demandait ≈ 31 W en BOL. C'est une itération typique du CDF.

La figure 9.3 généralise le calcul sous forme d'abaque : pour un rendement de cellule, une dégradation, un angle solaire et un rendement de chaîne donnés, la surface du générateur requise se lit directement à partir de la charge moyenne sur l'orbite et de la fraction d'éclipse.

![Abaque de dimensionnement du générateur solaire.](../assets/figures/fig_solar_array.png)

**Figure 9.3** — Abaque de dimensionnement du générateur solaire suivant la chaîne du §9.2. À gauche : puissance du générateur en BOL en fonction de la charge moyenne sur l'orbite pour trois fractions d'éclipse (étapes 2–3, avec $\eta_{\text{sun}} = 0.90$, $\eta_{\text{ecl}} = 0.79$ et $L_d L_T = 0.86$) ; la fraction d'éclipse accroît le besoin, car l'énergie de l'éclipse doit être rechargée pendant l'arc éclairé. À droite : surface du générateur obtenue à l'étape 4, $A = P_{\text{BOL}}/(\eta_{\text{cell}} S \cos\theta f_{\text{pack}} f_{\text{cover}})$, pour trois angles solaires, avec le point d'EOSat-3U (21,45 W en BOL → 0,070 m² à θ = 23°) repéré.

### 9.2.1 Puissance des générateurs solaires de CubeSats : valeurs de référence

| Configuration | 1U | 3U | 6U | 12U |
|--------------|-----|-----|-----|------|
| Fixé sur la structure uniquement | ~2 W | ~7 W | ~12 W | ~20 W |
| Un panneau déployable | ~4 W | ~15 W | ~30 W | ~55 W |
| Deux panneaux déployables | — | ~25 W | ~48 W | ~100 W |
| Quatre panneaux déployables | — | — | ~80 W | ~180 W |

*[Source : fiches techniques de fournisseurs ; ASTERIA : 48 W en BOL d'après eoPortal ; la valeur de ~25 W pour Dove/SuperDove est une estimation]*

---

## 9.3 Dimensionnement de la batterie

### 9.3.1 Chimie et physique de l'élément Li-ion

Toutes les batteries modernes d'engins spatiaux utilisent la chimie lithium-ion (Li-ion). Pendant la décharge, les ions lithium migrent de l'anode en graphite (électrode négative), à travers un électrolyte organique et un séparateur polymère, vers la cathode en oxyde métallique lithié (électrode positive), tandis que les électrons circulent dans le circuit extérieur en fournissant un travail. Pendant la charge, le processus s'inverse.

**Chimies de cathode couramment employées dans l'espace :**

| Chimie | Cathode | Tension nominale | Énergie massique | Durée de vie en cycles (DoD de 30 %) | Stabilité thermique | Héritage spatial |
|-----------|---------|----------------|---------------|----------------------|-------------------|----------------|
| **LCO** (LiCoO₂) | Oxyde de cobalt | 3,7 V | 150–200 Wh/kg | s.o. (absente du jeu de données ouvert) | Modérée | ISS, nombreux CubeSats (éléments 18650) |
| **NMC** (LiNiMnCoO₂) | Nickel-manganèse-cobalt | 3,7 V | 170–250 Wh/kg | ~5900 | Modérée | Héritage en progression |
| **LFP** (LiFePO₄) | Phosphate de fer | 3,2 V | 90–120 Wh/kg | ~25 000 | Excellente | Marginal (lorsque la durée de vie en cycles domine le choix) |
| **NCA** (LiNiCoAlO₂) | Nickel-cobalt-aluminium | 3,6 V | 200–260 Wh/kg | ~3400 | Plus faible | Héritage spatial limité |

*[Source : tensions et énergies massiques tirées de fiches techniques d'éléments 18650 commerciaux et qualifiés pour l'espace et de NASA, *State-of-the-Art Small Spacecraft Technology* (2026), §3.4.1 (p. 41–43 : éléments Li-ion commerciaux de 150 à 270 Wh/kg et 3,6 V en moyenne ; éléments 18650 comme standard des CubeSats). Durée de vie à 30 % de DoD tirée de l'ajustement en loi puissance du §9.3.2 sur le jeu de données ouvert de Sandia publié par Preger et al. (2020) : éléments 18650 commerciaux à 25 °C, charge à 0,5C / décharge à 1C, fin de vie à 80 % de la capacité. Les éléments spatiaux, d'autres températures et d'autres régimes donnent des valeurs différentes.]*

**Formats d'éléments :**

- **Cylindrique 18650 :** 18 mm de diamètre, 65 mm de long. Le cheval de bataille des missions CubeSat, de 2500 à 3350 mAh par élément selon le type ; énergie de 9 à 12 Wh par élément.
- **Éléments souples (*pouch*) :** dimensions sur mesure, énergie massique plus élevée (~250 Wh/kg), mais nécessitent un support structural externe. Utilisés sur certaines missions 6U+ et sur tous les grands engins spatiaux.
- **Éléments prismatiques :** boîtier rigide, intermédiaires entre les formats cylindrique et souple. Utilisés dans certaines conceptions propres à une mission.

**Configuration des éléments :**

Les éléments sont montés en série (S) pour augmenter la tension et en parallèle (P) pour augmenter la capacité :

- **1S (un seul élément) :** bus de 3,0–4,2 V. Utilisé pour les CubeSats 1U très simples.
- **2S (deux en série) :** bus de 6,0–8,4 V. Standard pour la plupart des CubeSats.
- **2S2P (deux en série, deux en parallèle) :** bus de 6,0–8,4 V, capacité doublée (≈ 43 Wh avec quatre éléments 18650 de 3,0 Ah, par exemple la GomSpace BP4). Utilisé pour les missions plus énergivores.

**Circuits de protection :** tout pack de batterie de vol comporte :

- **la surveillance de la tension des éléments :** mesure de la tension de chaque élément pour détecter les surtensions et sous-tensions ;
- **la protection contre les surintensités :** résistances de mesure de courant + interrupteurs MOSFET pour déconnecter en cas de surintensité (prévient l'emballement thermique par court-circuit) ;
- **la surveillance de la température :** thermistances sur chaque élément ; charge inhibée en dessous de 0 °C et au-dessus de 45 °C ;
- **le circuit de réchauffage :** réchauffeur Kapton sur le pack de batterie, régulé par thermostat, pour maintenir les éléments au-dessus de la température minimale de charge pendant l'éclipse.

**Modèle de perte de capacité :** les éléments Li-ion perdent de la capacité au fil du temps en raison de la croissance de l'interphase électrolyte solide (SEI) sur l'anode. Un modèle simplifié de perte calendaire et de perte par cyclage :

$$C(t, N) = C_0 \times (1 - \alpha \sqrt{t}) \times (1 - \beta_c \cdot N \cdot \text{DoD}^{\gamma})$$

où $C_0$ = capacité initiale, $t$ = temps (années), $N$ = nombre de cycles, $\alpha \approx 0.02$ (perte calendaire), $\beta_c \approx 3 \times 10^{-6}$, $\gamma \approx 2.1$ (perte par cyclage). En LEO avec une DoD de 30 %, on obtient une perte de capacité d'environ 5 à 8 % par an, valeur cohérente avec les données de vol issues des remplacements de batteries de l'ISS et de la télémesure des flottes de CubeSats.

### 9.3.2 Équations de dimensionnement

> **Équations clés — dimensionnement de la batterie**
>
> **Énergie requise de la batterie :**
> $$E_{\text{bat}} = \frac{P_{\text{ecl}} \times t_{\text{ecl}}}{\text{DoD} \times \eta_{\text{dis}}}$$
> où DoD est la profondeur de décharge maximale, $\eta_{\text{dis}} = 0.95$ (rendement de décharge, qui tient compte des pertes $I^2R$ dans la résistance interne) et $t_{\text{ecl}}$ est exprimé en heures.
>
> **Masse de la batterie :**
> $$m_{\text{bat}} = \frac{E_{\text{bat}}}{e_{\text{specific}}}$$
> où $e_{\text{specific}} = 150$–$200$ Wh/kg pour des éléments Li-ion 18650 intégrés en pack (l'énergie massique au niveau de l'élément est plus élevée, mais l'intégration ajoute ~30 % de masse).
>
> **Relation entre durée de vie en cycles et DoD** (éléments 18650 commerciaux, cycles jusqu'à 80 % de la capacité à 25 °C ; ajustement $N = A\,\text{DoD}^{-k}$ sur le jeu de données ouvert de Preger et al., 2020) :
>
> | DoD | NMC ($A$ = 618, $k$ = 1,88) | NCA ($A$ = 278, $k$ = 2,08) | LFP ($A$ = 6555, $k$ = 1,11) | Durée de vie NMC en LEO (15 éclipses/jour) |
> |-----|------|------|------|------|
> | 100 % (mesurée) | 430 | 230 | 6400 | — |
> | 80 % | ~900 | ~400 | ~8400 | 2 mois |
> | 60 % (mesurée) | 2750 | 1070 | 12 000 | 6 mois |
> | 30 % | ~5900 | ~3400 | ~25 000 | 1,1 an |
> | 20 % (mesurée) | 10 750 | 7250 | 39 000 | 2,0 ans |
> | 10 % (extrapolée) | ~47 000 | ~33 000 | ~85 000 | 8,5 ans |
>
> Les lignes mesurées sont les cycles complets équivalents du jeu de données divisés par la DoD des fenêtres d'état de charge 0–100 %, 20–80 % et 40–60 % (les valeurs LFP ont été extrapolées par les auteurs à partir d'une perte linéaire) ; les autres lignes viennent de l'ajustement. Le cyclage en laboratoire à 25 °C est plus sévère par cycle que pour une batterie LEO régulée en température, mais moins sévère que pour une batterie froide ou chaude ; ces valeurs ne servent donc qu'à un premier tri.
>
> **Règle empirique de conception :** pour une mission LEO de plusieurs années, partez d'une DoD de 10 à 15 % pour des éléments NMC/NCA (20 à 30 % pour du LFP). Pour une courte démonstration technologique (< 4 mois), une DoD de 40 à 50 % est acceptable et réduit nettement la taille, la masse et le coût de la batterie.

La figure 9.4 montre les courbes de durée de vie en cycles qui sous-tendent ce tableau pour trois familles Li-ion, avec les nombres de cycles en LEO correspondant à 1, 5 et 10 ans.

![Durée de vie en cycles de la batterie en fonction de la profondeur de décharge.](../assets/figures/fig_battery_dod.png)

**Figure 9.4** — Nombre de cycles jusqu'à 80 % de la capacité en fonction de la profondeur de décharge pour des éléments 18650 commerciaux NMC, NCA et LFP : points mesurés du jeu de données ouvert de Sandia (Preger et al., 2020, 25 °C, 0,5C/1C) et ajustements en loi puissance du tableau du §9.3.2. Les droites horizontales repèrent les nombres de cycles de missions LEO de 1, 3 et 5 ans à ~15 éclipses par jour ; le point de conception d'EOSat-3U (batterie de 22 Wh, DoD de 13 %) est indiqué.

> **Exemple résolu — batterie d'EOSat-3U**
>
> **Données :** $P_{\text{ecl}} = 4.5$ W, $t_{\text{ecl}} = 35.8$ min $= 0.597$ h, DoD $= 0.25$ (valeur prudente pour une mission de 3 ans), $\eta_{\text{dis}} = 0.95$.
>
> **Étape 1 : énergie requise de la batterie**
> $E_{\text{bat}} = \dfrac{4.5 \times 0.597}{0.25 \times 0.95} = \dfrac{2.69}{0.2375} = 11.3$ Wh
>
> **Étape 2 : application de la marge système de phase A (20 %, tableau 8.4)**
> $E_{\text{bat,spec}} \geq 11.3 \times 1.20 = 13.6$ Wh, soit **14 Wh au minimum** du seul point de vue de l'énergie. L'étape 3 montre que c'est la durée de vie en cycles qui dimensionne cette batterie.
>
> **Étape 3 : vérification de la durée de vie en cycles**
> Une mission de 3 ans à $1440/94.6 = 15.2$ orbites/jour donne $3 \times 365 \times 15.2 \approx 16\,650$ éclipses. Avec une DoD de 25 %, l'ajustement NMC du tableau ci-dessus ne donne que ~8400 cycles (NCA ~5000). **Non conforme.** La résolution de $N = 16\,650$ donne une DoD admissible d'environ 17 % (NMC) ou 14 % (NCA). En spécifiant **22 Wh**, la DoD en exploitation vaut $2.83/22 = 12.9$ % et la durée de vie ~29 000 cycles (NMC) ou ~20 000 (NCA). **Conforme, avec une marge ≥ 19 %.**
>
> En tenant compte de la perte de capacité : après 3 ans, ~15–20 % de perte de capacité due au vieillissement calendaire et au cyclage. La DoD effective passe à $0.129/0.82 = 0.157$, soit encore ~20 000 cycles selon l'ajustement NMC. **Acceptable sous surveillance.**
>
> **Étape 4 : masse de la batterie**
> $m_{\text{bat}} = \dfrac{22}{170} = 0.13$ kg (avec 170 Wh/kg pour des éléments 18650 intégrés en pack)
>
> **Étape 5 : volume de la batterie**
> Deux éléments 18650 en 2S1P : environ 34 mL, ce qui tient facilement dans un empilement 3U.
>
> **Comparaison avec Planet SuperDove :** Planet ne publie pas la conception de sa batterie ; une batterie estimée à environ 20 Wh en configuration 2S2P (4 éléments) serait cohérente avec ce dimensionnement. La DoD en exploitation serait alors d'environ 10–15 % par éclipse, ce qui laisse une marge de durée de vie en cycles confortable au regard de la cadence de renouvellement pluriannuelle de la constellation.

**Modes de défaillance à surveiller.** Trois défaillances au niveau de l'élément conditionnent la conception d'un pack Li-ion (NASA, *State-of-the-Art Small Spacecraft Technology* (2026), §3.4, p. 41, recense les causes de l'emballement thermique et les facteurs qui pilotent le vieillissement) :

- **Emballement thermique.** Une surcharge, un endommagement mécanique, une surchauffe ou un court-circuit interne peuvent déclencher dans l'élément des réactions qui dégagent de la chaleur. Dès que l'élément produit plus de chaleur qu'il ne peut en évacuer, sa température continue de monter d'elle-même, jusqu'à 600 °C ou davantage, et l'électrolyte inflammable peut dégazer ou brûler. Les parades se superposent : fusibles au niveau de l'élément, surveillance de la tension de chaque élément et coupures thermiques.
- **Dépôt de lithium métallique.** Chargé en dessous d'environ 0 °C, un élément dépose le lithium sous forme métallique à la surface de l'anode au lieu de le stocker dans le graphite. La capacité ainsi perdue ne se récupère pas, et les dépôts peuvent évoluer en court-circuit interne. La réponse habituelle associe un réchauffeur à thermostat sur le pack et une interdiction logicielle de charge à froid.
- **Déséquilibre des éléments.** Une chaîne en série ne vaut que par son élément le plus faible : si les éléments vieillissent inégalement, l'un atteint le seuil de coupure sur sous-tension alors que les autres sont encore chargés. Des éléments appariés issus d'un même lot de fabrication, complétés par des circuits d'équilibrage, maintiennent la cohérence de la chaîne.

---

## 9.4 Sous-système de contrôle thermique

*[Source : NASA, *State-of-the-Art Small Spacecraft Technology* (2026), §7.1–§7.3 (p. 198–216) ; Anderson, Justus et Batts, NASA/TM-2001-211221 (environnement thermique proche de la Terre) ; ECSS-E-ST-31C. Lecture complémentaire : Gilmore, chap. 1–4 ; SMAD4, §22.2.]*

La figure 9.5 résume le bilan énergétique développé dans cette section : quatre apports de chaleur (flux solaire direct, albédo terrestre, infrarouge terrestre et dissipation électrique propre du satellite) et une seule sortie, le rayonnement vers l'espace profond, avec les conditions de cas chaud et de cas froid qui encadrent la conception.

![Schéma du bilan énergétique thermique d'un CubeSat en LEO avec les apports solaire, d'albédo, d'infrarouge terrestre et interne, le rayonnement vers l'espace et les annotations de cas chaud et de cas froid.](../assets/figures/fig_thermal_schematic.png)

**Figure 9.5** — Bilan énergétique thermique d'un CubeSat en LEO. Le flux solaire direct, l'albédo terrestre et l'infrarouge terrestre sont absorbés selon les propriétés du revêtement $\alpha_s$ et $\varepsilon$ et selon les facteurs de forme ; la dissipation interne ajoute la puissance électrique convertie en chaleur ; la seule sortie est le rayonnement vers l'espace profond, $\varepsilon \sigma A_{\text{rad}} T^4$. Le cas chaud combine Soleil au périhélie, dissipation maximale, revêtements en fin de vie et albédo maximal ; le cas froid correspond à l'éclipse en mode survie avec des revêtements en début de vie et un infrarouge terrestre minimal (§9.4.5).

### 9.4.1 La physique du contrôle thermique d'un engin spatial

Le contrôle thermique d'un engin spatial diffère fondamentalement de la thermique terrestre, car **il n'y a pas de convection dans le vide**. Les seuls modes de transfert de chaleur sont :

1. **la conduction :** flux de chaleur à travers un matériau solide, régi par la loi de Fourier : $\dot{Q} = -kA \dfrac{dT}{dx}$. Elle est déterminante au sein de la structure du satellite et entre les composants et leurs surfaces de montage ;
2. **le rayonnement :** transfert de chaleur par rayonnement électromagnétique, régi par la loi de Stefan-Boltzmann : $\dot{Q} = \varepsilon \sigma A T^4$. C'est le **seul** mécanisme permettant de rejeter de la chaleur vers l'environnement.

Sans convection, un composant qui surchauffe ne peut pas être refroidi par un ventilateur : toute la chaleur dissipée doit être conduite jusqu'à une surface rayonnante, puis rayonnée vers l'espace, et cette contrainte façonne l'ensemble de la conception thermique d'un engin spatial.

### 9.4.2 Environnement thermique en LEO

Un engin spatial en LEO reçoit quatre apports thermiques et dispose d'un puits thermique :

| Source | Flux | Direction | Variabilité |
|--------|------|-----------|-------------|
| **Flux solaire direct** | $S = 1361 \pm 1$ W/m² (à 1 UA) | Faces orientées vers le Soleil uniquement | Saisonnière (environ ±3,4 % du fait de l'excentricité de l'orbite terrestre : $S_{\text{perihelion}} = 1408$ W/m² début janvier, $S_{\text{aphelion}} = 1317$ W/m² début juillet) |
| **Albédo terrestre** | $\alpha_E \times S \approx 0.30 \times 1361 \approx 408$ W/m² | Faces orientées vers la Terre (nadir) | Varie selon la couverture nuageuse et le type de surface (0,06 pour l'océan à 0,80 pour la neige fraîche) ; plage moyenne sur l'orbite 0,25–0,35 |
| **Infrarouge terrestre** | $q_{\text{IR}} \approx 240$ W/m² (moyenne sur l'orbite) | Faces orientées vers la Terre (nadir) | Plage de 200–270 W/m² selon la latitude, la saison et la couverture nuageuse |
| **Dissipation interne** | $Q_{\text{int}} = P_{\text{dissipated}}$ | Chaleur dissipée par l'électronique | Varie selon le mode opérationnel ; la quasi-totalité de la puissance électrique finit en chaleur |
| **Espace profond** (puits) | $T_{\text{space}} \approx 2.7$ K (CMB) | Surfaces radiatives orientées vers le zénith | Pratiquement 0 K pour l'ingénieur |

*[Source : Anderson, Justus et Batts (2001), §3 (variation saisonnière de ±3,4 % du flux solaire, albédo et rayonnement infrarouge sortant d'après les données ERBE) ; Kopp et Lean (2011) pour S = 1361 W/m². Les plages d'albédo et d'infrarouge terrestre sont arrondies pour ce livre.]*

### 9.4.3 Facteurs de forme

La fraction de la « vue » radiative d'une surface qui voit chaque source thermique est déterminante pour la précision de la modélisation thermique. Pour une surface plane orientée vers le nadir en LEO :

$$F_{\text{Earth}} = \frac{1}{1 + (h/R_E)^2 + 2(h/R_E)} = \left(\frac{R_E}{R_E + h}\right)^2$$

où $h$ est l'altitude et $R_E = 6378.137$ km. Pour une orbite à 500 km : $F_{\text{Earth}} = (6378.137/6878.137)^2 = 0.860$. La face nadir voit 86 % de Terre et 14 % d'espace profond. La face zénith voit 100 % d'espace profond (en l'absence d'ombre portée du satellite sur lui-même). Les faces latérales voient un mélange des deux.

Aux altitudes plus élevées, $F_{\text{Earth}}$ diminue : il vaut 0,79 à 800 km et seulement 0,023 à 35 786 km (GEO), si bien que la conception thermique en GEO est dominée par le flux solaire et la dissipation interne plutôt que par l'infrarouge terrestre et l'albédo.

### 9.4.4 Équation du bilan thermique

> **Équations clés — équilibre thermique** (partie V, §V.10)
>
> En régime permanent, la chaleur absorbée est égale à la chaleur rayonnée :
> $$Q_{\text{in}} = Q_{\text{out}}$$
>
> **Chaleur absorbée (forme développée) :**
> $$Q_{\text{in}} = \underbrace{\alpha_s \cdot A_{\text{sun}} \cdot S}_{\text{flux solaire direct}} + \underbrace{\alpha_s \cdot A_{\text{alb}} \cdot F_{\text{alb}} \cdot \alpha_E \cdot S}_{\text{albédo terrestre}} + \underbrace{\varepsilon \cdot A_{\text{IR}} \cdot F_{\text{IR}} \cdot q_{\text{IR}}}_{\text{IR terrestre}} + \underbrace{Q_{\text{int}}}_{\text{dissipation interne}}$$
>
> **Chaleur rayonnée :**
> $$Q_{\text{out}} = \varepsilon \cdot \sigma \cdot A_{\text{rad}} \cdot T^4$$
>
> où :
> - $\alpha_s$ = absorptivité solaire du revêtement de surface (sans dimension, 0–1) ;
> - $\varepsilon$ = émissivité infrarouge du revêtement de surface (sans dimension, 0–1) ;
> - $\sigma = 5.670 \times 10^{-8}$ W/m²/K⁴ (constante de Stefan-Boltzmann) ;
> - $A_{\text{sun}}$, $A_{\text{alb}}$, $A_{\text{IR}}$, $A_{\text{rad}}$ = surfaces projetées pour chaque flux (m²) ;
> - $F_{\text{alb}}$, $F_{\text{IR}}$ = facteurs de forme vers la Terre des surfaces exposées à l'albédo et à l'infrarouge ;
> - $T$ = température d'équilibre (K).
>
> **Remarque sur $\alpha_s$ et $\varepsilon$ :** l'absorptivité solaire ($\alpha_s$) se mesure sur le spectre solaire (0,2–2,5 µm, maximum à 0,5 µm dans le visible). L'émissivité infrarouge ($\varepsilon$) se mesure sur le spectre de l'infrarouge thermique (3–50 µm, maximum vers ~10 µm pour des objets à température ambiante). Ce sont des **domaines spectraux différents** ; on a donc $\alpha_s \neq \varepsilon$ pour la plupart des surfaces réelles. Ce découplage est le fondement de tout contrôle thermique passif : en choisissant le rapport $\alpha_s/\varepsilon$, le concepteur maîtrise la température d'équilibre.
>
> **Résolution pour la température d'équilibre :**
> $$T = \left(\frac{Q_{\text{absorbed}} + Q_{\text{internal}}}{\varepsilon \sigma A_{\text{rad}}}\right)^{1/4}$$
>
> Cette équation n'est valable que pour un nœud isotherme unique (modèle à paramètres localisés). Pour les modèles thermiques à plusieurs nœuds (indispensables pour tout engin spatial réel), le bilan thermique est résolu simultanément pour tous les nœuds à l'aide d'un logiciel numérique d'analyse thermique.

### 9.4.5 Cas chaud et cas froid

| Cas | Conditions | Préoccupation de conception |
|------|-----------|----------------|
| **Cas chaud** | Exposition solaire maximale ($S = 1408$ W/m², périhélie), tous les sous-systèmes actifs ($Q_{\text{int}}$ maximal), angle solaire le plus défavorable ($A_{\text{sun}}$ maximale), revêtements en EOL ($\alpha_s$ accrue par le noircissement sous UV), albédo maximal (0,35) | Des composants dépassent leur température maximale de fonctionnement |
| **Cas froid** | Éclipse (pas de flux solaire), dissipation minimale (mode survie, $Q_{\text{int}}$ minimal), revêtements en BOL ($\alpha_s$ à son minimum), infrarouge terrestre minimal (200 W/m²), vue sur l'espace profond | Des composants descendent sous leur température minimale de fonctionnement |

L'ingénieur thermicien conçoit le système de façon à maintenir tous les composants dans leur plage de température qualifiée, aussi bien dans le cas chaud que dans le cas froid les plus défavorables, en appliquant les marges imposées par l'ECSS.

### 9.4.6 Revêtements de surface — la boîte à outils du contrôle thermique passif

| Revêtement | $\alpha_s$ (BOL) | $\alpha_s$ (EOL, 5 ans en LEO) | $\varepsilon$ | $\alpha_s/\varepsilon$ (BOL) | Cas d'emploi |
|---------|-----------|---------------------------|--------------|------------------------|----------|
| Peinture blanche (AZ-93, S13G-LO) | 0,14–0,20 | 0,25–0,35 | 0,89–0,92 | 0,16–0,22 | Surfaces de radiateurs (restent froides : faible absorption solaire, forte émission infrarouge) |
| Peinture noire (Aeroglaze Z306) | 0,96 | 0,96 | 0,91 | 1,05 | Surfaces internes (maximiser les échanges radiatifs entre composants) |
| Ruban doré (Kapton 2 mil + VDA) | 0,22–0,25 | 0,25–0,30 | 0,03–0,05 | 5,0–7,5 | Couche externe du MLI, isolation thermique |
| Aluminium nu (poli) | 0,10–0,15 | 0,15–0,20 | 0,03–0,05 | 2,5–4,0 | Surfaces réfléchissantes, faible émissivité |
| Alodine (conversion chromatée sur Al) | 0,35–0,40 | 0,40–0,50 | 0,12–0,16 | 2,5–3,0 | Contrôle thermique modéré, surfaces structurales |
| Aluminium anodisé (incolore ou noir) | 0,27–0,50 | 0,35–0,55 | 0,75–0,86 | 0,35–0,65 | Structure externe des CubeSats (finition standard selon le CDS) |
| Couverture MLI (valeur effective) | 0,05–0,15 | 0,10–0,20 | 0,02–0,05 | ~3 | Isolation thermique des composants sensibles |
| Cellules solaires (avec verre de protection) | 0,75–0,92 | 0,78–0,92 | 0,80–0,85 | ~1,0 | Surfaces du générateur solaire (forte absorption inévitable ; les cellules chauffent) |
| OSR (réflecteur solaire optique) | 0,05–0,08 | 0,08–0,12 | 0,78–0,80 | 0,06–0,10 | Radiateurs à hautes performances (grands engins spatiaux, GEO) |

*[Source : NASA RP-1121 (Henninger, 1984, œuvre du gouvernement des États-Unis : peinture blanche Z-93 0,17/0,92, Chemglaze Z306 0,96/0,91, anodisation incolore 0,27–0,35/0,76–0,84, feuille d'aluminium 0,14–0,21/0,03) ; NASA, *State-of-the-Art Small Spacecraft Technology* (2026), §7.2.1 (p. 201–203 : peintures blanches et noires, ruban FEP argenté, noircissement des revêtements en orbite et nécessité d'utiliser les propriétés EOL pour les cas chauds). Les autres lignes sont des valeurs typiques et les colonnes EOL sont indicatives. Lecture complémentaire : Gilmore, *Spacecraft Thermal Control Handbook*, vol. I.]*

**Choix du rapport :** une surface à faible rapport $\alpha_s/\varepsilon$ (p. ex. peinture blanche : 0,2) reste froide, car elle réfléchit l'essentiel de l'énergie solaire tout en rayonnant efficacement dans l'infrarouge thermique. Une surface à rapport $\alpha_s/\varepsilon$ élevé (p. ex. ruban doré : 6,0) reste chaude, car elle absorbe l'énergie solaire mais ne rayonne presque pas. La peinture blanche sert donc aux radiateurs, et l'or ou le MLI à l'isolation. La figure 9.6 trace la température d'équilibre d'une plaque plane en LEO en fonction de ce rapport.

![Équilibre thermique radiatif en fonction de α/ε.](../assets/figures/fig_thermal_balance.png)

**Figure 9.6** — Température d'équilibre moyenne sur l'orbite d'une plaque plane en LEO en fonction de $\alpha_s/\varepsilon$, avec les revêtements du tableau du §9.4.6 repérés à leurs valeurs en début de vie. La peinture blanche se situe à la limite froide de la plage de fonctionnement de l'électronique, l'aluminium anodisé et la peinture noire à l'intérieur, tandis que les finitions métalliques à faible émissivité et le ruban doré sont bien plus chauds ; la ligne tiretée indique la température en éclipse seule (sans Soleil).

**Dégradation des revêtements :** le rayonnement UV noircit progressivement la plupart des peintures blanches, ce qui augmente $\alpha_s$ en laissant $\varepsilon$ presque inchangée. Le rapport $\alpha_s/\varepsilon$ augmente donc, et la surface est plus chaude en EOL. La conséquence pour l'analyse des cas les plus défavorables est facile à inverser par erreur : en BOL, la peinture blanche a l'$\alpha_s$ la *plus faible* ; le **cas froid est donc le plus conservatif avec les propriétés en BOL**, tandis que le **cas chaud est le plus conservatif avec les propriétés en EOL**, une fois que $\alpha_s$ a augmenté. Chaque cas doit être évalué avec les propriétés qui le rendent le plus défavorable.

### 9.4.7 MLI (isolant multicouche) — constitution et physique

*[Source : NASA, *State-of-the-Art Small Spacecraft Technology* (2026), §7.2.1 (p. 203 : généralement 10 à 20 couches internes à faible émissivité séparées par un filet ou un gaufrage, une couche externe résistante, la mise à l'air, les pertes de bord et les limites du MLI sur les CubeSats lancés depuis un distributeur). L'expression de l'émissivité effective ci-dessous découle des échanges radiatifs entre écrans réfléchissants parallèles ; les épaisseurs de film sont des valeurs typiques.]*

Lorsqu'une surface ne doit ni gagner ni perdre beaucoup de chaleur par rayonnement, la solution habituelle est une couverture faite de nombreux films minces réfléchissants. Chaque film renvoie l'essentiel de l'infrarouge qu'il reçoit, le vide entre les films ne permet aucune convection, et un séparateur léger empêche les films voisins de se toucher, ce qui limite la conduction à travers l'empilement.

**Ce que contient une couverture typique.** De l'extérieur vers l'intérieur : une enveloppe externe plus robuste, souvent en Kapton de 1 mil (25 µm) aluminisé sur une face (VDA, aluminium déposé sous vide), qui supporte les manipulations et fixe l'absorptivité solaire vue de l'extérieur ; puis 10 à 20 films réflecteurs en Mylar de 0,25 mil (6 µm) aluminisé sur les deux faces (DAM), séparés deux à deux par un filet lâche de Dacron ou de Nomex pour qu'ils ne se touchent jamais ; enfin une enveloppe interne du même Kapton aluminisé de 1 mil, qui protège l'empilement côté intérieur.

**Émissivité effective :** une couverture MLI idéale comportant $N$ couches réfléchissantes a une émissivité effective de :

$$\varepsilon_{\text{eff}} = \frac{1}{2/\varepsilon_{\text{inner}} + (N-1)(2/\varepsilon_{\text{layer}} - 1)}$$

Pour 20 couches de DAM ($\varepsilon_{\text{layer}} = 0.03$) : $\varepsilon_{\text{eff}} \approx 0.002$. En pratique, un MLI réel atteint $\varepsilon_{\text{eff}} = 0.01$–$0.03$ en raison des coutures, des traversées (harnais, fixations) et des effets de bord. Les performances réelles sont typiquement 2 à 5 fois moins bonnes que les performances théoriques.

**Difficultés du MLI sur CubeSat :** les CubeSats disposent d'une surface limitée et de nombreuses traversées (connecteurs, antennes, capteurs, cellules solaires), ce qui rend difficile l'obtention de bonnes performances du MLI. La plupart des CubeSats en LEO n'utilisent pas de MLI ; ils s'appuient sur l'environnement thermique modéré (l'infrarouge terrestre fournit un « plancher chaud ») et sur les revêtements de surface. Le MLI devient indispensable pour les CubeSats d'exploration lointaine (p. ex. MarCO, CAPSTONE) ou pour les missions à charge utile sensible (détecteurs infrarouges, systèmes laser).

### 9.4.8 Dimensionnement des réchauffeurs

*[Source : NASA, *State-of-the-Art Small Spacecraft Technology* (2026), §7.3.1 (p. 212 : réchauffeurs en film Kapton, souvent dotés d'un adhésif sensible à la pression, commandés par thermostat ou par capteur de température ; de faibles puissances suffisent sur les petits engins spatiaux). Les masses et puissances ci-dessous sont des valeurs typiques.]*

Lorsque le contrôle thermique passif ne peut empêcher un composant de descendre sous sa température minimale (typiquement pendant l'éclipse ou en mode survie), des réchauffeurs électriques sont nécessaires.

> **Équations clés — dimensionnement des réchauffeurs**
>
> **Puissance de réchauffage requise** (pour maintenir la température minimale dans le cas froid le plus défavorable) :
> $$P_{\text{heater}} = \varepsilon \sigma A_{\text{rad}} T_{\text{min}}^4 - Q_{\text{environment,cold}} - Q_{\text{internal,cold}}$$
> où $T_{\text{min}}$ est la température minimale admissible du composant (en kelvins).
>
> **Types de réchauffeurs pour CubeSat :**
> - **Réchauffeurs souples en Kapton :** une piste résistive en feuille métallique scellée entre des films de polyimide (Kapton), généralement munie d'un adhésif sensible à la pression qui permet de la coller directement sur la pièce à réchauffer. Ils sont souples, minces (0,2–0,5 mm) et légers (2–10 g chacun), avec une puissance typique de 0,5 à 5 W chacun.
> - **Réchauffeurs à cartouche :** cylindriques, insérés dans des alésages. Densité de puissance plus élevée, mais plus lourds et moins courants sur les CubeSats.
>
> **Régulation par thermostat :** de simples thermostats bimétalliques mettent les réchauffeurs en marche et à l'arrêt à des températures de consigne (p. ex. marche à −5 °C, arrêt à +5 °C). Masse : ~2 g chacun. Pour une plus grande fiabilité, les CubeSats modernes privilégient des réchauffeurs pilotés par logiciel à partir des capteurs de température et des interrupteurs de l'EPS, mais ces réchauffeurs exigent que l'OBC fonctionne, ce qui peut ne pas être le cas en mode survie.

### 9.4.9 Caloducs et tresses thermiques

*[Source : NASA, *State-of-the-Art Small Spacecraft Technology* (2026), §7.2.8 (p. 209 : fonctionnement des caloducs, variantes rainurées et plates, exemples sur petits engins spatiaux) et §7.2.2 (p. 204 : tresses thermiques). Les capacités, conductivités et masses de cette sous-section sont des valeurs indicatives.]*

Les **caloducs** transportent la chaleur par évaporation et condensation plutôt que par simple conduction, ce qui leur permet de transférer de fortes puissances thermiques avec de très faibles écarts de température. Courants sur les engins spatiaux de plus grande taille, ils commencent à apparaître sur les CubeSats 6U et plus.

**Le cycle de fonctionnement.** Un tube scellé contient une petite charge de fluide de travail (ammoniac, méthanol ou eau) et une mèche qui en tapisse la paroi, faite de poudre métallique frittée, de rainures axiales ou d'une toile. À l'extrémité chaude, l'évaporateur, le liquide bout et absorbe de la chaleur latente. La vapeur circule dans le cœur creux jusqu'à l'extrémité froide, le condenseur, où elle se condense et restitue cette chaleur. Les forces capillaires de la mèche ramènent ensuite le liquide vers l'évaporateur, et le cycle se répète sans pompe, sans puissance électrique et sans pièce mobile. Un petit caloduc transporte typiquement 10 à 100 W sur 20 à 50 cm avec moins de 5 °C d'écart entre ses extrémités.

**Conductance thermique d'un caloduc :** sa conductivité thermique effective est de 10 000 à 100 000 W/m/K (contre 400 W/m/K pour le cuivre et 237 W/m/K pour l'aluminium). Un caloduc à ammoniac de 6 mm de diamètre peut transporter ~30 W sur 30 cm avec un gradient < 3 °C.

Les **tresses thermiques** sont des liaisons conductrices souples (cuivre tressé, fibres de graphite ou feuille de graphite pyrolytique) qui conduisent la chaleur entre des composants ne pouvant pas être reliés rigidement (p. ex. au travers d'une charnière, ou entre une charge utile isolée des vibrations et la plateforme). Conductance typique : 0,5–5 W/K.

| Moyen de transport de la chaleur | Conductance | Masse | Puissance | Sensibilité à l'orientation | Emploi sur CubeSat |
|----------------------|-------------|------|-------|------------------------|------------|
| Conduction dans l'aluminium | ~0,5–2 W/K par chemin | Fait partie de la structure | 0 W | Aucune | Toujours (intrinsèque) |
| Tresse thermique en cuivre | 1–5 W/K | 10–50 g | 0 W | Aucune | Occasionnel (6U+) |
| Caloduc (ammoniac) | 5–50 W/K | 20–100 g | 0 W | Dépend de la gravité (à essayer dans l'orientation représentative) | Rare (6U+, quelques 3U) |
| Boucle fluide pompée | 50–500 W/K | 500+ g | 5–20 W | Aucune | Grands engins spatiaux uniquement |

### 9.4.10 Synthèse des moyens de contrôle thermique

| Moyen | Type | Incidence sur la masse | Emploi typique | Paramètre de conception clé |
|--------|------|-------------|------------|---------------------|
| **Revêtements de surface** | Passif | Négligeable | Toujours — choisir le rapport $\alpha_s/\varepsilon$ de chaque face | Rapport $\alpha_s/\varepsilon$ |
| **Couvertures MLI** | Passif | 0,5–2,0 kg/m² | Isoler les composants sensibles de l'environnement | Nombre de couches, $\varepsilon_{\text{eff}}$ |
| **Radiateurs** | Passif | Fait partie de la structure | Rejeter la chaleur dissipée vers l'espace profond | Surface du radiateur, $\varepsilon$, vue sur l'espace |
| **Réchauffeurs** | Actif | 0,005–0,02 kg chacun | Maintenir la température minimale pendant l'éclipse ou en mode survie | Puissance, consigne du thermostat |
| **Caloducs** | Passif | 0,02–0,10 kg chacun | Transporter la chaleur de la source vers le radiateur | Fluide de travail, $Q_{\text{max}}$, orientation |
| **Tresses thermiques** | Passif | 0,01–0,05 kg chacune | Liaison conductrice souple au travers des jonctions et charnières | Conductance (W/K) |
| **Persiennes** | Actif | 0,1–0,5 kg | Radiateurs à conductance variable (rares sur les CubeSats) | Plage de températures d'ouverture/fermeture |

### 9.4.11 Marges thermiques de l'ECSS

*[Source : convention pédagogique propre à ce manuel ; les normes sont commentées sous le tableau]*

| Niveau | Marge chaude (au-dessus du maximum prédit) | Marge froide (en dessous du minimum prédit) |
|-------|----------------------------------|-----------------------------------|
| **Qualification** | Prédiction + 15 °C | Prédiction − 15 °C |
| **Recette** | Prédiction + 10 °C | Prédiction − 10 °C |
| **Fonctionnement** | Prédiction + 5 °C | Prédiction − 5 °C |

Ces marges garantissent que les incertitudes du modèle thermique (typiquement ±5 à 10 °C pour les modèles simplifiés, ±2 à 5 °C pour les modèles détaillés corrélés) ne provoquent pas de dépassements de température en orbite.

**Lien avec les normes.** L'ECSS-E-ST-31C ne tabule pas ces valeurs. Sa figure 3-1 définit l'enchaînement qui va de la température prédite, en passant par l'incertitude, aux températures de recette et de qualification ; elle laisse les marges à l'autorité système et précise qu'on n'applique normalement pas d'incertitude inférieure à 10 K avant un essai d'équilibre thermique. L'ECSS-E-ST-10-03C Rev.1 (tableaux 5-2 et 5-4) ajoute à cette plage une marge de recette de 5 °C et une marge de qualification de 5 °C, et le GSFC-STD-7000B §2.6 essaie une unité de protovol aux températures maximale et minimale prédites ± 10 °C, pendant au moins 4 cycles. Le niveau de vide thermique en protovol du chapitre 14, §14.3.4 (prévision ± 10 °C), suit ces normes.

> **Exemple résolu — analyse thermique à un nœud d'EOSat-3U**
>
> **Cas chaud (phase éclairée, mode de pointe, périhélie, revêtements en EOL) :**
>
> Modèle simplifié à un seul nœud. CubeSat 3U, pointé au nadir.
>
> - Surface exposée au Soleil (+Z, panneau 3U orienté vers le zénith) : $A_{\text{sun}} = 0.034$ m²
> - Surfaces du générateur solaire (exposées au Soleil) : $\alpha_s = 0.85$, $\varepsilon = 0.82$ (propriétés des cellules solaires)
> - Face nadir (−Z) : $A_{\text{nadir}} = 0.034$ m², Al anodisé ($\alpha_s = 0.45$ en EOL, $\varepsilon = 0.82$)
> - Faces latérales (4×) : $A_{\text{side}} = 4 \times 0.01$ m² $= 0.04$ m², Al anodisé
> - Dissipation interne (mode de pointe, prise de vue à 13,5 W, tableau 8.5) : $Q_{\text{int}} = 13.5$ W. La quasi-totalité de la puissance électrique consommée par les charges finit en chaleur à l'intérieur du satellite ; la puissance RF effectivement rayonnée par l'antenne (un ou deux watts) est la seule exception, et elle est ici négligée par prudence.
>
> $Q_{\text{solar}} = 0.85 \times 0.034 \times 1408 = 40.7$ W, mais les cellules convertissent une bonne partie de cette énergie en électricité ; l'apport thermique net par le générateur est donc $Q_{\text{solar,thermal}} = \alpha_s A S (1 - \eta_{\text{cell}}) = 0.85 \times 0.034 \times 1408 \times 0.705 = 28.7$ W
>
> $Q_{\text{albedo}} = 0.45 \times 0.034 \times 0.35 \times 1408 = 7.5$ W
>
> $Q_{\text{Earth IR}} = 0.82 \times 0.034 \times 270 = 7.5$ W (face nadir, infrarouge terrestre du cas chaud)
>
> Au total, $Q_{\text{in}} \approx 28.7 + 7.5 + 7.5 + 13.5 = 57.2$ W
>
> Surface rayonnante totale (les six faces, moins la surface du générateur, qui absorbe plus qu'elle ne rayonne, et compte tenu du masquage partiel de la face nadir par la Terre) : $A_{\text{rad}} \approx 0.066$ m² ; émissivité moyenne $\varepsilon_{\text{avg}} \approx 0.82$
>
> $T_{\text{hot}} = \left(\dfrac{57.2}{0.82 \times 5.67 \times 10^{-8} \times 0.066}\right)^{1/4} = \left(\dfrac{57.2}{3.07 \times 10^{-9}}\right)^{1/4} = (1.863 \times 10^{10})^{1/4} = 369$ K $= +96$ °C
>
> **Cette valeur dépasse les limites de la plupart des composants.** Ce calcul simplifié surestime toutefois la température, car il traite le satellite comme un nœud isotherme unique et y intègre l'absorption des cellules solaires de la face zénith. En pratique :
> - la face zénith (cellules solaires) est plus chaude que la plateforme ;
> - les composants internes sont couplés par conduction à toutes les faces, y compris à la face nadir, plus froide ;
> - un modèle à plusieurs nœuds prédit typiquement des températures internes maximales de +40 à +55 °C pour ce scénario.
>
> **Réponse de l'ingénieur thermicien :** si le calcul à un nœud dépasse 60 °C, un modèle thermique détaillé à plusieurs nœuds est nécessaire. Le calcul simplifié ne suffit qu'à un premier tri.
>
> **Cas froid (éclipse, mode survie, aphélie, revêtements en BOL) :**
>
> - Ni flux solaire ni albédo
> - Infrarouge terrestre seul : $Q_{\text{Earth IR}} = 0.82 \times 0.034 \times 200 = 5.58$ W (cas froid : 200 W/m²)
> - Dissipation interne (mode survie, tableau 8.5) : $Q_{\text{int}} = 4.0$ W
> - Au total, $Q_{\text{in}} = 5.58 + 4.0 = 9.58$ W
>
> $T_{\text{cold}} = \left(\dfrac{9.58}{0.82 \times 5.67 \times 10^{-8} \times 0.070}\right)^{1/4} = \left(\dfrac{9.58}{3.25 \times 10^{-9}}\right)^{1/4} = (2.95 \times 10^{9})^{1/4} = 233$ K $= -40$ °C
>
> **C'est trop froid** pour les batteries Li-ion (−20 °C minimum en fonctionnement, 0 °C minimum en charge) et pour la plupart des électroniques COTS (−40 °C minimum), *si* le satellite avait le temps d'atteindre le régime permanent.
>
> **Vérification du réchauffeur en régime permanent.** Maintenir l'ensemble du satellite à $T_{\text{min}} = -10$ °C $= 263$ K exigerait
> $Q_{\text{heater}} = \varepsilon \sigma A_{\text{rad}} T_{\text{min}}^4 - Q_{\text{in}} = 3.25 \times 10^{-9} \times 263^4 - 9.58 = 15.6 - 9.58 = 6.0$ W
>
> Un réchauffeur de 6 W en éclipse ferait plus que doubler la charge d'éclipse de 4,5 W. Mais il s'agit d'un calcul isotherme sur l'ensemble du satellite : en réalité, la batterie se trouve à l'intérieur de la plateforme, partiellement isolée par la structure et les cartes qui l'entourent, et un réchauffeur ciblé de 0,5 à 1,0 W placé sur le pack de batterie, avec un enveloppement MLI, suffit généralement. Surtout, l'éclipse ne dure que 36 minutes, et l'inertie thermique de la structure empêche le satellite de s'approcher, si peu que ce soit, du régime permanent.
>
> **Vérification en transitoire.** En éclipse, la vitesse de refroidissement nette est $Q_{\text{out}} - Q_{\text{in}}$. À l'entrée en éclipse, $T = 293$ K (+20 °C) :
>
> $Q_{\text{out}} = 0.82 \times 5.67 \times 10^{-8} \times 0.070 \times 293^4 = 3.25 \times 10^{-9} \times 7.37 \times 10^{9} = 24.0$ W
>
> $Q_{\text{net cooling}} = 24.0 - 9.58 = 14.4$ W
>
> Pour un satellite de 5 kg dont l'inertie thermique est dominée par l'aluminium ($c_p \approx 900$ J/kg/K) :
> $\Delta T = \dfrac{Q_{\text{net}} \times t}{m \times c_p} = \dfrac{14.4 \times 2150}{5.0 \times 900} = \dfrac{30\,960}{4500} = 6.9$ °C de baisse en 36 minutes
>
> Partant de +20 °C, le satellite se refroidit donc jusqu'à environ +13 °C après une éclipse, largement dans les limites (et l'estimation linéaire est elle-même prudente, puisque $Q_{\text{out}}$ diminue en $T^4$ à mesure que le satellite se refroidit). **Aucun réchauffeur n'est nécessaire pour la plateforme ; un réchauffeur de batterie seulement si la batterie est thermiquement isolée de la plateforme.**
>
> **Vérification des marges ECSS, détecteur de la charge utile :**
> Température maximale prédite du détecteur de la charge utile = 42 °C.
> - Limite de fonctionnement = 50 °C. Marge = 50 − 42 = 8 °C > 5 °C. **Conforme.**
> - Essai de qualification : à réaliser à 42 + 15 = 57 °C. Si la limite de qualification est de 60 °C : **conforme.**
>
> Température minimale prédite de la batterie = −8 °C pendant l'éclipse la plus défavorable.
> - Limite de fonctionnement = −10 °C. Marge = −8 − (−10) = 2 °C < 5 °C. **Non conforme : marge insuffisante.**
> - **Action :** ajouter un réchauffeur de survie de 0,5 W avec thermostat réglé à −5 °C, ou envelopper le pack de batterie de MLI.

---

## 9.5 Exemple résolu : puissance et thermique d'UniSat-1

Retour sur UniSat-1, le démonstrateur 1U du chapitre 1, §1.7, sur l'orbite de l'ISS à 400 km du chapitre 7, §7.7 (période de 92,6 min, 56,5 min d'ensoleillement, 36 min d'éclipse).

**Dimensionnement de la puissance : cellules fixées sur la structure uniquement.** UniSat-1 utilise des cellules solaires fixées sur les cinq faces exposées au Soleil (la sixième face porte l'interface de l'interrupteur de déploiement). En l'absence de panneaux déployables, le sous-système d'alimentation est plus simple, plus léger et moins cher, mais sa puissance est fortement limitée.

> **Exemple résolu — générateur solaire d'UniSat-1**
>
> **Données :** cellules fixées sur 5 faces d'un 1U (100 × 100 mm chacune). $P_{\text{ecl}} = 0.5$ W (OBC seul), $P_{\text{sun}} = 3.1$ W (pointe en liaison descendante, AX100 en émission ; chevauchement science + liaison descendante évité par la programmation). Durée de la mission : 6 mois. Température des cellules : 55 °C (sur un 1U, les cellules fixées sur la structure sont moins chaudes grâce à un bon couplage thermique avec la masse de la plateforme).
>
> **Étape 1 : surface éclairée effective**
> Avec une attitude magnétique passive (culbutage lent d'environ 1°/s), seules ~1,5 face sont en moyenne bien éclairées à un instant donné. Surface moyenne effective :
> $A_{\text{eff}} \approx 1.5 \times (0.10 \times 0.10) = 0.015$ m²
>
> **Étape 2 : puissance du générateur en BOL (avec déclassement en température)**
> $L_T = 1 + (-0.0019)(55 - 28) = 0.949$
>
> $P_{\text{SA,BOL}} = \eta_{\text{cell}} \times L_T \times S \times A_{\text{eff}} \times f_{\text{pack}} = 0.295 \times 0.949 \times 1361 \times 0.015 \times 0.80 = 4.57$ W (crête en éclairement)
>
> **Étape 3 : puissance moyenne disponible sur l'orbite**
> $P_{\text{avg,avail}} = P_{\text{SA,BOL}} \times \dfrac{t_{\text{sun}}}{T} \times \eta_{\text{EPS}} = 4.57 \times \dfrac{56.5}{92.6} \times 0.85 = 2.37$ W
>
> Après 6 mois de dégradation ($(1 - 0.025)^{0.5} = 0.987$) : $P_{\text{avg,EOL}} = 2.37 \times 0.987 = 2.34$ W
>
> **Étape 4 : demande de puissance (moyenne sur l'orbite).** D'après le chapitre 8, §8.5 : $P_{\text{avg,demand}} = 0.73$ W.
>
> **Marge de puissance :** $2.34 - 0.73 = 1.61$ W (**marge de 69 %**). Même avec des hypothèses géométriques prudentes, le bilan se boucle confortablement.
>
> **Remarque sur les générateurs fixés sur la structure et le culbutage :** la principale incertitude sur la puissance d'un 1U à cellules fixées sur la structure est l'attitude. Avec une stabilisation magnétique passive, le satellite s'aligne approximativement sur le champ magnétique terrestre, ce qui rend l'éclairement plus prévisible qu'un culbutage aléatoire ; la surface effective varie toutefois sensiblement le long de l'orbite, car la direction du champ change avec la latitude. La moyenne de 1,5 face est prudente : une simulation de Monte-Carlo de la géométrie d'éclairement sur de nombreuses orbites donne typiquement 1,7 à 1,9 face effective.

> **Exemple résolu — batterie d'UniSat-1**
>
> **Données :** $P_{\text{ecl}} = 0.5$ W, $t_{\text{ecl}} = 36$ min $= 0.60$ h, DoD $= 0.50$ (acceptable pour une mission de 6 mois : ~2740 cycles), $\eta_{\text{dis}} = 0.95$.
>
> $E_{\text{bat}} = \dfrac{0.5 \times 0.60}{0.50 \times 0.95} = \dfrac{0.30}{0.475} = 0.63$ Wh
>
> Avec marge : la paire d'éléments 18650 de 2,6 Ah (2S1P) utilisée avec la GomSpace P31u donne $2 \times 3.7 \times 2.6 \approx 19$ Wh, la plus petite option COTS pratique.
>
> **Vérification du nombre de cycles :** 6 mois à 15,5 orbites/jour ≈ 2840 éclipses. Avec une DoD de 50 %, l'ajustement NMC du §9.3.2 ne donne que ~2300 cycles : **une DoD de 50 % ne serait pas conforme**.
>
> **DoD réelle en exploitation :** avec une batterie de 19 Wh et 0,63 Wh par éclipse, la DoD réelle = 0,63/19 = **3,3 %** par éclipse, bien en deçà de la plus faible DoD du jeu de données ; l'ajustement, extrapolé, donne des centaines de milliers de cycles. **Conforme.** **La dégradation de la batterie est négligeable** sur la mission de 6 mois.
>
> La batterie de 19 Wh contient environ 30 fois l'énergie qu'exige une éclipse. C'est fréquent sur les missions 1U, où la plus petite batterie COTS disponible offre bien plus de capacité que nécessaire. Cette capacité excédentaire donne une marge confortable et permet de se remettre d'anomalies (plusieurs périodes éclairées manquées).

**Thermique : contrôle passif uniquement.** UniSat-1 n'utilise ni réchauffeurs, ni MLI, ni contrôle thermique actif. Trois facteurs le justifient :

1. **Basse altitude (400 km) :** le fort flux infrarouge terrestre (~240 W/m²) fournit un plancher chaud qui évite les cas froids extrêmes ;
2. **Mission courte (6 mois) :** aucune dégradation à long terme des revêtements n'est à craindre ;
3. **Composants tolérants :** l'électronique COTS fonctionne typiquement de −20 °C à +60 °C ; l'environnement thermique LEO à 400 km reste compris entre −10 °C et +45 °C pour un 1U à surfaces standard en aluminium nu ou anodisé.

> **Vérification thermique rapide — cas froid d'UniSat-1 (transitoire)**
>
> Éclipse la plus défavorable, tous les sous-systèmes éteints sauf l'OBC (0,5 W de dissipation interne) :
> - infrarouge terrestre absorbé : $\varepsilon \times A_{\text{nadir}} \times q_{\text{IR}} = 0.85 \times 0.01 \times 240 = 2.04$ W ;
> - dissipation interne : 0,5 W ;
> - chaleur entrante totale : 2,54 W.
>
> Température en régime permanent (si l'éclipse durait indéfiniment) :
> $T_{\text{steady}} = \left(2.54 / (0.85 \times 5.67 \times 10^{-8} \times 0.045)\right)^{1/4} = 195$ K $= -78$ °C
>
> **Cela semble alarmant**, mais l'éclipse ne dure que 36 minutes, et l'inertie thermique empêche le satellite d'atteindre le régime permanent.
>
> **Analyse transitoire :** en partant de $T_0 = +20$ °C (293 K) à l'entrée en éclipse :
>
> $Q_{\text{rad,out}} = 0.85 \times 5.67 \times 10^{-8} \times 0.045 \times 293^4 = 2.17 \times 10^{-9} \times 7.37 \times 10^{9} = 16.0$ W
>
> Refroidissement net : $16.0 - 2.54 = 13.5$ W
>
> Estimation linéaire : $\Delta T = \dfrac{Q_{\text{net}} \times t}{m \times c_p} = \dfrac{13.5 \times 36 \times 60}{1.0 \times 900} = \dfrac{29\,160}{900} = 32$ °C
>
> L'estimation linéaire est prudente : à mesure que le satellite se refroidit, la puissance rayonnée diminue en $T^4$, si bien que le refroidissement réel ralentit. Une estimation plus précise donne $\Delta T \approx 20$–$25$ °C, soit une température minimale d'environ −5 à −10 °C.
>
> **Conclusion :** le 1U à 400 km atteint environ −5 à −10 °C pendant l'éclipse la plus défavorable, en partant d'une entrée chaude depuis la phase éclairée. Ces valeurs restent dans les limites de fonctionnement des COTS (−20 °C à +60 °C pour la plupart des composants) et dans la plage de décharge de la batterie. **Aucun réchauffeur n'est nécessaire.** La brièveté de l'éclipse et le fort flux infrarouge terrestre à 400 km rendent le contrôle thermique passif viable pour une mission 1U.

---

## 9.6 Exemples de missions réelles

### 9.6.1 EPS de Planet SuperDove

| Paramètre | Valeur | Justification de conception |
|-----------|-------|-----------------|
| Format | 3U, ~5–6 kg | Constellation Flock ; compatible avec le distributeur |
| Configuration du générateur solaire | Cellules fixées sur la structure + deux ailes déployables | ~25 W en BOL (estimation) pour la prise de vue + la liaison descendante en bande X |
| Cellules du générateur | GaAs triple jonction | Qualité spatiale standard, 29,5 % sous AM0 |
| Batterie | Li-ion, ~20 Wh (2S2P 18650) | Assure une charge en éclipse de ~3,5 W pendant 35 min avec une DoD < 20 % |
| Tension du bus | Non régulée 7,2–8,4 V (2S) + régulée 3,3 V, 5 V | Architecture EPS standard des CubeSats |
| Demande de pointe | ~18 W (mode prise de vue) | Imageur multispectral + senseur stellaire + roues de réaction + OBC |
| Orbite | SSO à 475–525 km, période de ~94–95 min | Héliosynchrone pour un éclairement constant |
| Éclipse | ~35 min au maximum, ~3 W de demande | OBC + SCAO seulement pendant l'éclipse ; ni prise de vue ni liaison descendante |
| Thermique | Panneaux radiateurs fixés sur la structure + réchauffeur de batterie | Contrôle thermique passif ; réchauffeur de batterie pour la marge de charge en éclipse |

*[Source : format, masse, orbite et bande de liaison descendante d'après la documentation PlanetScope de Planet, l'OFR 2021-1030-F de l'USGS et Devaraj et al., SSC 2017. Planet ne publie pas de données détaillées sur son EPS ni sur son contrôle thermique : les lignes puissance du générateur, batterie, tension de bus, demande, éclipse et thermique sont des estimations illustratives pour un CubeSat 3U d'observation de la Terre, et non des spécifications de Planet.]*

### 9.6.2 Conception thermique de CAPSTONE

CAPSTONE, de la NASA (12U, environ 25 kg, construit sur une plateforme 12U commerciale de Tyvak/Terran Orbital), évolue sur une orbite de halo quasi rectiligne (NRHO) autour de la Lune : il passe à environ 1600 km de la surface lunaire au périlune et à environ 70 000 km à l'apolune, avec une période d'environ six jours et demi. Il emporte un système de propulsion monergol à l'hydrazine. Son problème de conception thermique n'a guère de points communs avec celui de la LEO :

- près du périlune, l'engin reçoit l'infrarouge et l'albédo lunaires en plus du flux solaire ; pendant la plus grande partie de l'orbite, il ne voit que le Soleil et l'espace profond, si bien qu'il n'y a pas de « plancher chaud » d'infrarouge terrestre ;
- les passages dans l'ombre de la Terre ou de la Lune sont rares sur la NRHO mais, lorsqu'ils se produisent, peuvent durer bien plus longtemps qu'une éclipse en LEO ;
- les lignes et le réservoir d'hydrazine doivent être maintenus au-dessus du point de congélation de l'ergol (environ 2 °C), ce qui fait des réchauffeurs de propulsion une charge électrique permanente ;
- le MLI et les réchauffeurs, plutôt que les seuls revêtements, constituent donc la solution de base, à l'inverse de la plupart des CubeSats en LEO (§9.4.7).

Les descriptions publiées de la mission ne donnent ni les puissances de réchauffage ni les limites de température de CAPSTONE ; les points ci-dessus sont donc des considérations de conception déduites de l'orbite plutôt que des données de mission.

*[Source : eoPortal, « CAPSTONE » ; Advanced Space, page de mission « CAPSTONE »]*

---

## Synthèse

| Thème | Point clé |
|-------|-------------|
| Physique des cellules solaires | Le GaAs triple jonction (InGaP/GaAs/Ge) atteint 28–30 % sous AM0 ; l'empilement multijonction capte une partie plus large du spectre solaire |
| Effets de la température | Les cellules perdent ~0,19 %/°C (en relatif) ; fonctionner à 65 °C coûte ~7 % de puissance par rapport aux STC |
| Dégradation | Dommages dus aux rayonnements : $(1-\delta)^n$, $\delta \approx 2.5$ %/an en LEO ; le verre de protection atténue les dommages dus aux protons et aux électrons |
| Architecture de l'EPS | MPPT + bus régulé est le standard CubeSat ; le MPPT extrait 10–15 % de puissance de plus que le DET |
| Dimensionnement du générateur | $P_{\text{SA,EOL}} = (P_{\text{sun}} t_{\text{sun}}/\eta_{\text{sun}} + P_{\text{ecl}} t_{\text{ecl}}/\eta_{\text{ecl}})/t_{\text{sun}}$ ; déclassement pour la dégradation $L_d$ et la température $L_T$ |
| Surface du générateur | $A = P_{\text{BOL}} / (\eta_{\text{cell}} \cdot S \cdot \cos\theta \cdot f_{\text{pack}} \cdot f_{\text{cover}})$ ; θ découle de la géométrie du générateur et de l'angle bêta de l'orbite |
| Chimie de la batterie | Li-ion (LCO/NMC) : 150–200 Wh/kg intégré en pack ; 3,0–4,2 V par élément ; charge CC-CV |
| Dimensionnement de la batterie | $E = P_{\text{ecl}} \cdot t_{\text{ecl}} / (\text{DoD} \cdot \eta_{\text{dis}})$ ; DoD de 10–15 % (NMC/NCA) pour une mission LEO de plusieurs années, fixée par la durée de vie en cycles |
| Modes de défaillance de la batterie | Emballement thermique (surcharge), dépôt de lithium métallique (charge à froid), déséquilibre de capacité (éléments en série) |
| Puissance des générateurs : valeurs de référence | Fixé sur la structure : 2–20 W ; un panneau déployable : 4–55 W ; deux panneaux déployables : 25–100 W (1U–12U, §9.2.1) |
| Physique thermique | Pas de convection dans le vide ; le rayonnement ($\varepsilon \sigma T^4$) est le seul mécanisme de rejet de la chaleur |
| Bilan thermique | $Q_{\text{in}} = Q_{\text{out}}$ ; résoudre $T = (Q/\varepsilon\sigma A)^{1/4}$ (nœud unique) ; modèle à plusieurs nœuds pour la conception réelle |
| Rapport $\alpha_s/\varepsilon$ | Rapport faible = surface froide (radiateur) ; rapport élevé = surface chaude (isolation) |
| Constitution du MLI | Enveloppe externe en Kapton VDA + 10–20 couches de DAM + intercalaires en Dacron ; $\varepsilon_{\text{eff}} = 0.01$–$0.03$ |
| Dimensionnement des réchauffeurs | $P_{\text{heater}} = \varepsilon\sigma A T_{\text{min}}^4 - Q_{\text{env}} - Q_{\text{int}}$ ; réchauffeurs souples en Kapton, régulation par thermostat |
| Marges thermiques | Convention du manuel : ±5 °C en fonctionnement, ±10 °C en recette, ±15 °C en qualification ; TVAC de protovol à la prévision ±10 °C (GSFC-STD-7000B §2.6) |
| Effets transitoires | L'inertie thermique ($mc_p$) empêche d'atteindre le régime permanent pendant les éclipses courtes ; un 1U à 400 km se refroidit de ~20–25 °C pendant une éclipse de 36 min |

## Exercices

1. **Dimensionnement du générateur.** Un CubeSat 3U d'observation de la Terre sur une orbite héliosynchrone à 550 km (calculez $T$, $t_{\text{sun}}$ et $t_{\text{ecl}}$ pour β = 0 à l'aide du chapitre 7) présente une demande de pointe en phase éclairée de 12 W et une charge en éclipse de 4 W. Dimensionnez le générateur solaire pour une mission de 4 ans avec des cellules à 70 °C et un angle solaire effectif de 25°, en détaillant les cinq étapes. Quelles surface et masse du générateur obtenez-vous ?

2. **Sensibilité au rendement de chaîne.** Reprenez l'exemple résolu d'EOSat-3U du §9.2 avec le rendement global $\eta_{\text{ecl}} = 0.90$ au lieu de 0,786, puis avec $\eta_{\text{sun}} = 1$ (aucune perte de régulateur en phase éclairée). De quel pourcentage la puissance requise en BOL varie-t-elle dans chaque cas ? Quelle hypothèse accepteriez-vous en phase A, et pourquoi ?

3. **Angle solaire et β.** Pour l'orbite d'EOSat-3U (LTAN 10 h 30 ; supposez β compris entre 20° et 30° au cours de l'année), comparez la valeur moyenne de $\cos\theta$ sur l'orbite (a) d'un panneau latéral dont la normale est perpendiculaire au plan orbital et (b) de la face zénith. Quel montage fournit le plus d'énergie par orbite, et comment la réponse change-t-elle pour une orbite aube-crépuscule (β ≈ 85°) ?

4. **Dimensionnement de la batterie et durée de vie en cycles.** Dimensionnez la batterie du satellite de l'exercice 1 pour une DoD de 20 % et de 35 %. Pour chacune, calculez le nombre de cycles d'éclipse sur 4 ans et comparez-le au tableau de durée de vie en cycles. Quelle DoD retiendriez-vous, et quelle masse de batterie implique-t-elle à 170 Wh/kg ?

5. **Bouclage sur l'orbite.** À l'aide du tableau des modes du chapitre 8 (tableau 8.5) et des rapports cycliques du §8.4.4, confirmez la demande moyenne sur l'orbite de 6,01 W. Calculez ensuite la puissance moyenne sur l'orbite effectivement fournie par le générateur du §9.2 (puissance en BOL × fraction éclairée × $\eta_{\text{sun}}$) et montrez si le bilan énergétique sur l'orbite se boucle en BOL et en EOL.

6. **Tri du cas chaud.** Refaites le calcul à un nœud du cas chaud du §9.4.11 pour un satellite dont la face zénith est une structure peinte en blanc ($\alpha_s = 0.30$ en EOL, $\varepsilon = 0.90$) au lieu de cellules solaires, le générateur étant reporté sur une aile déployable thermiquement découplée de la plateforme. Quelle température à un nœud obtenez-vous, et que vous apprend la comparaison sur l'emplacement du générateur du point de vue thermique ?

7. **Refroidissement transitoire.** Intégrez numériquement le refroidissement en éclipse du §9.4.11 (pas de temps de 2 minutes, en recalculant $Q_{\text{out}}$ à chaque pas) et comparez le résultat à l'estimation linéaire de 6,9 °C. Recommencez pour le cas du 1U UniSat-1 et comparez avec les 20–25 °C indiqués au §9.5.

8. **Dimensionnement d'un réchauffeur.** Un pack de batterie de 0,15 kg (chaleur massique effective $c_p = 1000$ J/kg/K) est enveloppé de MLI avec $\varepsilon_{\text{eff}} = 0.03$ et une surface rayonnante de 0,01 m², et il entre en éclipse à +15 °C. Estimez son refroidissement sur 36 minutes sans réchauffeur, et dimensionnez un réchauffeur régulé par thermostat qui le maintient au-dessus de 0 °C. Quelle fraction du bilan d'énergie en éclipse du §9.3 le réchauffeur consomme-t-il ?

9. **Marges de l'ECSS.** La plage de température prédite d'un senseur stellaire va de −18 °C à +48 °C et ses limites de fonctionnement de −30 °C à +60 °C. Vérifiez la marge de fonctionnement, indiquez les températures d'essai de recette et de qualification, et décidez si la conception est conforme. Si la limite de qualification de l'équipement est de +60 °C, que faut-il modifier ?

10. **Compromis pour UniSat-1.** Supposons qu'UniSat-1 ajoute un unique panneau déployable 1U (0,01 m², $\theta$ ≈ 30° en moyenne). Recalculez la puissance moyenne disponible sur l'orbite et la marge. Énumérez ensuite les trois nouvelles interfaces (chapitre 8, §8.3) et le nouveau mode de défaillance qu'introduit le panneau, et discutez de l'intérêt de ce 1 W supplémentaire pour une mission magnétométrique.

## Références

1. Wertz, J. R., Everett, D. F. & Puschell, J. J. (dir.), *Space Mission Engineering: The New SMAD*, Microcosm Press, 2011, §21.2 (Power) et §22.2 (Thermal Control). Lecture complémentaire. [https://search.worldcat.org/oclc/747731146](https://search.worldcat.org/oclc/747731146)
2. ECSS, *Electrical and Electronic* (ECSS-E-ST-20C Rev.2), ESA-ESTEC, 2022. [https://ecss.nl/standard/ecss-e-st-20c-rev-2-electrical-and-electronic-8-april-2022/](https://ecss.nl/standard/ecss-e-st-20c-rev-2-electrical-and-electronic-8-april-2022/)
3. ECSS, *Thermal Control General Requirements* (ECSS-E-ST-31C), ESA-ESTEC, 2008. [https://ecss.nl/standard/ecss-e-st-31c-thermal-control/](https://ecss.nl/standard/ecss-e-st-31c-thermal-control/)
4. Patel, M. R., *Spacecraft Power Systems*, CRC Press, 2004 (©2005), chap. 3–8. Lecture complémentaire. [https://doi.org/10.1201/9781420038217](https://doi.org/10.1201/9781420038217)
5. Gilmore, D. G. (ed.), *Spacecraft Thermal Control Handbook, Vol. I: Fundamental Technologies*, 2e éd., Aerospace Press / AIAA, 2002. Lecture complémentaire. [https://doi.org/10.2514/4.989117](https://doi.org/10.2514/4.989117)
6. Donabedian, M. (ed.), *Spacecraft Thermal Control Handbook, Vol. II: Cryogenics*, Aerospace Press / AIAA, 2003. Lecture complémentaire. [https://doi.org/10.2514/4.989148](https://doi.org/10.2514/4.989148)
7. Yost, B. D. et al., *State-of-the-Art Small Spacecraft Technology* (NASA/TP−20260003140), NASA Ames Research Center, 2026, chap. 3 (Power) et chap. 7 (Thermal Control) (œuvre du gouvernement des États-Unis). [https://www.nasa.gov/wp-content/uploads/2026/05/soa-2026.pdf](https://www.nasa.gov/wp-content/uploads/2026/05/soa-2026.pdf)
8. Kopp, G. & Lean, J. L., « A new, lower value of total solar irradiance: Evidence and climate significance », *Geophys. Res. Lett.* 38, L01706, 2011. [https://doi.org/10.1029/2010GL045777](https://doi.org/10.1029/2010GL045777)
9. Green, M. A. et al., « Solar cell efficiency tables (version 62) », *Progress in Photovoltaics* 31(7), 651–663, 2023. [https://doi.org/10.1002/pip.3726](https://doi.org/10.1002/pip.3726)
10. USGS, *System Characterization Report on Planet's SuperDove* (Open-File Report 2021-1030-F), U.S. Geological Survey, 2021. [https://doi.org/10.3133/ofr20211030F](https://doi.org/10.3133/ofr20211030F)
11. eoPortal, *CAPSTONE* (page de mission), ESA eoPortal. [https://eoportal.org/satellite-missions/capstone](https://eoportal.org/satellite-missions/capstone)
12. ECSS, *Testing* (ECSS-E-ST-10-03C Rev.1), ESA-ESTEC, 2022, tableaux 5-2 et 5-4. [https://ecss.nl/standard/ecss-e-st-10-03c-rev-1-testing-31-may-2022/](https://ecss.nl/standard/ecss-e-st-10-03c-rev-1-testing-31-may-2022/)
13. NASA GSFC, *General Environmental Verification Standard (GEVS) for GSFC Flight Programs and Projects* (GSFC-STD-7000B), NASA Goddard Space Flight Center, 2021, §2.6. [https://standards.nasa.gov/standard/GSFC/GSFC-STD-7000](https://standards.nasa.gov/standard/GSFC/GSFC-STD-7000)
14. eoPortal, *ASTERIA* (page de mission), ESA eoPortal. [https://www.eoportal.org/satellite-missions/asteria](https://www.eoportal.org/satellite-missions/asteria)
15. Planet, *PlanetScope* (documentation produit), Planet Labs PBC. [https://docs.planet.com/data/imagery/planetscope/](https://docs.planet.com/data/imagery/planetscope/)
16. Devaraj, K. et al., « Dove High Speed Downlink System », *Small Satellite Conference*, Utah State University, 2017. [https://digitalcommons.usu.edu/smallsat/2017/TS7AdvTech2/8/](https://digitalcommons.usu.edu/smallsat/2017/TS7AdvTech2/8/)
17. Advanced Space, *CAPSTONE* (page de mission), Advanced Space LLC. [https://advancedspace.com/capstone/](https://advancedspace.com/capstone/)
18. Henninger, J. H., *Solar Absorptance and Thermal Emittance of Some Common Spacecraft Thermal-Control Coatings* (NASA RP-1121), NASA Goddard Space Flight Center, 1984 (œuvre du gouvernement des États-Unis). [https://ntrs.nasa.gov/citations/19840015630](https://ntrs.nasa.gov/citations/19840015630)
19. Preger, Y., Barkholtz, H. M., Fresquez, A., Campbell, D. L., Juba, B. W., Romàn-Kustas, J., Ferreira, S. R. & Chalamala, B., "Degradation of Commercial Lithium-Ion Cells as a Function of Chemistry and Cycling Conditions," *J. Electrochem. Soc.* 167, 120532, 2020 (en libre accès ; données sur batteryarchive.org). [https://doi.org/10.1149/1945-7111/abae37](https://doi.org/10.1149/1945-7111/abae37)
20. GomSpace, *NanoPower BP4* (fiche technique DS 1013024, rév. 3.1, 2023) et *NanoPower 18650 Li-ion cell* (gs-ds-nanopower-battery rév. 1.7, 2018), GomSpace A/S (exemples représentatifs). [https://gomspace.com/shop/subsystems/power/nanopower-bp4.aspx](https://gomspace.com/shop/subsystems/power/nanopower-bp4.aspx)
21. Rojas, J. J., Takashi, Y. & Cho, M., « A Lean Satellite Electrical Power System with Direct Energy Transfer and Bus Voltage Regulation Based on a Bi-Directional Buck Converter », *Aerospace* 7(7), 94, 2020 (en libre accès, CC BY). [https://doi.org/10.3390/aerospace7070094](https://doi.org/10.3390/aerospace7070094)
22. Rauschenbach, H. S., *Solar Cell Array Design Handbook, Vol. 1* (JPL SP 43-38, NASA-CR-149364), Jet Propulsion Laboratory, 1976. [https://ntrs.nasa.gov/citations/19770007250](https://ntrs.nasa.gov/citations/19770007250)
23. Anderson, B. J., Justus, C. G. & Batts, G. W., *Guidelines for the Selection of Near-Earth Thermal Environment Parameters for Spacecraft Design* (NASA/TM-2001-211221), NASA Marshall Space Flight Center, 2001 (œuvre du gouvernement des États-Unis). [https://ntrs.nasa.gov/citations/20020004360](https://ntrs.nasa.gov/citations/20020004360)
