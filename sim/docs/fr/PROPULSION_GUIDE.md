# Guide de la propulsion d'EOSAT-1 (phase D)

**Périmètre :** la propulsion sert aux **manœuvres d'évitement de débris**, au
**maintien d'orbite limité** (compensation de la traînée / biais du demi-grand
axe) et au **retrait de service en fin de vie**. Elle est volontairement
minimale. Depuis 2026-12, c'est un propulseur ionique à grilles à iode ; note de
conception et calculs : `docs/compliance/EOSAT1_IODINE_BASELINE.md` (racine du
dépôt). L'ancien module à monergol LMP-103S aurait été une marchandise contrôlée
au Canada s'il avait été construit (`docs/compliance/CGP_EXPORT_REVIEW.md`,
constat F1).

> **Décision de l'auteur Q3 (modifiée le 2026-10-30) :** le retrait de service
> se fait par abaissement du périgée en fin de vie avec le propulseur existant,
> dimensionné pour une rentrée en moins de 5 ans même au minimum solaire.
> L'ancien « 1,7–4,8 ans, aucune capacité de désorbitation » avait été établi à
> 450 km.

**Déclin naturel depuis 513 km** (B = 77,9 kg/m², décroissance due à la traînée
intégrée jusqu'à 120 km avec l'atmosphère exponentielle CIRA-72 pour l'activité
moyenne et 0,35 fois celle-ci au minimum solaire, méthode et facteur d'échelle
du dimensionnement initial) : environ **5,0 ans à activité solaire moyenne et
14 ans au minimum solaire** — hors de la règle des 5 ans. Orienter les ailes
face au flux (B ≈ 8,3 kg/m²) ramènerait ces durées à environ 0,5 / 1,5 an, mais
cela exige une attitude maîtrisée et n'est pas modélisé ; c'est un secours, pas
le plan.

**Retrait de service (NOM-014) :** abaisser le périgée de 513 km à **390 km** :
34,3 m/s en impulsionnel, **35,6 m/s** en environ **460 arcs rétrogrades de
20 min**, un par orbite, centrés sur l'apogée et déplacés avec lui à mesure que
J2 fait tourner la ligne des apsides (−3,5°/jour), soit environ 30 jours. Durée
de vie résiduelle **~1,5 an (moyenne), ~4,2 ans (minimum solaire)**. Ensuite :
verrouiller l'inhibition de la propulsion, couper la ligne, arrêter les roues,
couper le régulateur de charge de la batterie et faire taire les émetteurs.
Environ 300 g d'iode solide restent à bord ; non chauffé, il ne contient aucune
pression.

## Matériel

Propulseur ionique à grilles à iode de classe NPT30-I2 (plaquette ThrustMe
NPT30-I2-1U et Rafalskyi et al., *Nature* 599, 411–415, 2021) : iode solide dans
un réservoir poreux chauffé, décharge RF, grilles écran et accélératrice, deux
neutraliseurs à filament. Un seul propulseur sur la face −X poussant selon
**+X corps** — prograde dans l'attitude nadir nominale ; un arc rétrograde exige
un lacet délibéré de 180° (attente INERTIAL).

| Paramètre | Valeur |
|---|---|
| Poussée | 0,80 mN en N1 (≤ 60 W), 0,35 mN en LOW (≤ 50 W) ; plage du produit 0,3–1,1 mN |
| Isp | 1165 s de dimensionnement (débit typique de l'article, 0,07 mg/s à 0,8 mN) ; produit « jusqu'à 2400 s » |
| Iode | 0,378 kg solide, résidu inutilisable de 19 g |
| Réservoir | chauffe jusqu'à ≥ 80 °C, 20 W × ~12 min (4 Wh) via `HEATER_THRUSTER` (S8 fonction 42) ; thermostat 85/95 °C ; limite 110 °C (l'iode fond à 113,7 °C) |
| Allumage | 60 s, 35 W : filament du neutraliseur, démarrage RF, haute tension des grilles |
| Unité pleine | 1,2 kg, 96 × 96 × 113 mm |
| **ΔV total** | **~354 m/s** |

**Bilan de ΔV (phase active de 2 ans + retrait) :** compensation de la traînée
15,1 + biais SMA/LTAN 3,0 + CAM (6 × 0,1) 0,6 + mise en service/étalonnage 1,0 +
contrôle de l'excentricité 1,6 (1,5 / rendement d'arc 0,928) + **retrait 35,6**
(34,3 / 0,964) = 56,9, plus les marges de 5 % (2,8) et 10 % (6,0) = **65,8 m/s
nécessaires** pour environ 354 m/s de capacité en iode. L'iode ne limite pas
EOSAT-1. Trois choses le limitent : la **durée de poussée** (283 h sur ~1500 h
nominales), les **cycles d'allumage** (~850 arcs contre 109 cycles dans la
qualification au sol publiée, un écart de vérification) et la **puissance en
période éclairée** (60 W en poussée pour 45 W de production moyenne sur l'orbite
en fin de vie). Garder `prop.dv_remaining` (0x0B0C) ≥ 40 m/s, 170 h de durée de
fonctionnement et 500 cycles en réserve à partir de la mi-mission.

Arcs types : un arc N1 de 20 min donne 0,078 m/s (0,14 km de SMA) ; une CAM de
0,1 m/s pousse ~26 min après 12 min de chauffe, et se décide donc au moins une
orbite avant le TCA ; la compensation de la traînée représente environ deux arcs
par semaine. Une variation prograde de 1,0 m/s relève le SMA de 1,79 km et
décale les heures de passage d'environ 34 s/jour.

## Automate d'états et verrouillages

`SAFED(0) → ARMED(1) → IGNITION(4) → FIRING(2)`, plus `INHIBIT(3)` verrouillé
après une seconde interruption (effacé uniquement par `PROP_INHIBIT_CLR`).
Armement en deux temps : `PROP_SET_BURN` (≤ 0,5 m/s) doit précéder `PROP_ARM`
(code 0xA5C3) de ≤ 300 s. Les verrouillages d'armement (réservoir 80–110 °C,
iode > 19 g, mode AOCS ∈ {4,5,9}, att_error < 2°, SoC > 45 %, phase NOMINAL,
hors éclipse, neutraliseur sélectionné sain, aucune inhibition, poussée chargée)
renvoient des **codes S1(8) distincts** et lèvent leur bit dans
`prop.arm_inhibit_mask` (0x0B15) — le paramètre le plus utile au stagiaire.

Interruptions à bord pendant l'allumage ou la poussée : att_error > 2°,
réservoir < 75 °C (débit trop faible) ou > 110 °C, entrée en éclipse, panne de
neutraliseur, court-circuit de grilles, chien de garde de 1800 s, délestage de
la ligne EPS `prop`. Autonomie S19 : règles 8001–8006 (interruption sur 0x0217,
interruption sur réservoir hors plage, réchauffeur coupé sur réservoir chaud,
inhibition sur perte d'iode, désarmement en mode survie, interruption sur SoC
critique). Le **ΔV partiel d'un arc interrompu perturbe quand même l'orbite** —
la restitution d'orbite après poussée est obligatoire.

Un **réservoir chaud laisse fuir l'iode** même sans décharge (pas de vanne) : le
modèle pondère le débit de poussée par la pression de vapeur, soit environ
0,07 mg/s à 90 °C. Chauffer juste avant l'arc et couper le réchauffeur ensuite.

## Intégration orbitale (ce qui la rend réaliste)

Un arc fini est intégré par sous-pas de ≤ 1 s ; le ΔV obtenu (le long de la
trace × cos θ + latéral × sin θ, θ = att_error) est appliqué à SGP4 comme **une
seule impulsion au milieu de l'arc** par une correction différentielle de TLE à
6 paramètres (paramétrage équinoxial ; 3 à 6 itérations, résidu inférieur au
millimètre ; divergence → événement 0x0812, orbite inchangée). Pour un arc de
20 min, cela surestime une variation d'apside d'un facteur 1/0,964 (enseigné
dans S5, non modélisé). Chaque arc appliqué incrémente `epoch_version`
(0x0B19, `/api/state`) : le planificateur et le MCS le traitent comme un saut
de temps, vident les caches de contacts et de trace au sol et adoptent le
nouveau TLE. Les points de reprise sérialisent le jeu d'éléments
(`orbit_elset`).

Pendant IGNITION et FIRING, le moteur **plafonne l'accélération du temps à
≤ 10×** (événement 0x0811 `PROP_SPEED_CLAMPED`) : un arc de 20 min dure 2 min
en temps réel.

## Puissance et thermique

Ligne EPS 8 `prop` (OFF par défaut, **dernière** de l'ordre de délestage — la
délester en plein arc déclenche l'interruption ; seuil de surintensité 4,0 A).
La facturation suit l'état de l'actionneur : 2 W de PPU ligne alimentée, 35 W à
l'allumage, 60 W en poussée, +20 W tant que le réchauffeur du réservoir
fonctionne. Le réservoir est le nœud TCS `thruster` (`tcs.temp_thruster`
0x0409, état du réchauffeur 0x041B, 200 J/K, 0,057 W/K vers le corps du
propulseur) : manuel via la fonction 42, thermostat 85/95 °C via
`HEATER_AUTO_MODE circuit=2`. Environ 27 % de la puissance de poussée quitte le
satellite dans le faisceau, 5 % réchauffe le réservoir, le reste chauffe le
corps du propulseur, qui l'évacue par un doubleur vers le panneau −X. Un arc est
une **activité de puissance** : environ 27 Wh par orbite, 17 W en moyenne ; le
rapport production/consommation vaut 1,13 en fin de vie avec un arc de 20 min
par orbite.

## Interfaces

- **Commandes :** S8 fonctions **108–118** (`PROP_ARM` 108, `PROP_DISARM` 109,
  `PROP_SET_BURN` 110, `PROP_EXECUTE` 111, `PROP_ABORT` 112,
  `PROP_NEUT_SELECT` 113, `PROP_SET_THRUST_MODE` 114, `PROP_SET_LIMITS` 115,
  `PROP_INHIBIT_SET/CLR` 116/117, `PROP_GET_STATUS` 118) + fonction 42
  (réchauffeur), fonction 45 (mode automatique du réchauffeur). Les fonctions
  113/114 étaient les commandes des vannes à verrouillage de l'ancien module à
  monergol.
- **Télémesure :** bloc **0x0B00–0x0B21** (0x0B01 pression du réservoir, 0x0B05
  lit catalytique et 0x0B06–0x0B08 vannes retirés) ; **SID HK 9** à 8 s
  (désactivé à la mise sous tension, `HK_ENABLE sid=9`). Paramètres de ligne
  EPS 0x014A/0x014B ; TCS 0x0409/0x041B. Paramètre dérivé sol 0x0808
  `prop.reservoir_ready_eta`.
- **Événements :** **0x0800–0x0813** (0x0806–0x080A : réservoir froid,
  réservoir chaud, échec d'allumage, court-circuit de grilles, panne de
  neutraliseur ; 0x0813 faisceau établi). **S12 :** plage et alarme du
  réservoir, iode bas, Isp faible, enveloppe de ΔV. **S19 :** ea_id 8001–8006.
- **Procédures :** **NOM-004** (planification), **NOM-013** (exécution ; la
  NOM-005 du livre), **NOM-014** (retrait de service en fin de vie), **CTG-028**
  (anomalie ; la CTG-006 du livre, et « SID 5/propulsion » est ici le SID 9).
  L'OBCP 4 (`obcp/04_orbit_manoeuvre.yaml`) est l'arc daté à bord. Activité de
  planification `orbit_manoeuvre` (un arc).
- **Scénarios de formation :** `prop_neutraliser_failure`, `prop_slow_leak`,
  `prop_underperformance`, `prop_burn_eclipse_power`,
  `prop_attitude_loss_mid_burn`.

## Limites du modèle (enseignées, non simulées)

Un seul propulseur, un seul axe — pas d'orientation de la poussée, pas de
désaturation par propulseur (NOM-007 reste limitée aux magnétocoupleurs). Pas de
physique du plasma de décharge : la poussée est asservie à la consigne du mode
et ne se dégrade que par la panne `thrust_degraded`. L'érosion des grilles au
fil du temps, le reflux du panache, le dépôt d'iode et la CEM de la décharge RF
sont enseignés dans S5, non modélisés. Le retrait de service se fait par des
arcs rétrogrades ordinaires ; le déclin et la rentrée qui suivent ne sont pas
simulés. Pas de changement de plan, de relèvement d'orbite, de phasage, de
rendez-vous, de contrôle d'orbite en boucle fermée ni de criblage réel des
conjonctions (la CAM est une entrée scénarisée). La masse n'est qu'une
télémesure (pas de couplage d'inertie). Le déclin dû à la traînée est celui que
donne le B* de SGP4 — le bilan de ΔV ci-dessus est un calcul de dimensionnement
hors ligne, pas une boucle de rétroaction.
