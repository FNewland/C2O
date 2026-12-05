# CTG-028 : Anomalie de propulsion

**Sous-système :** Propulsion
**Phase :** CONTINGENCY
**Révision :** 2.0 --- 2026-12-04 (propulseur à iode : les étapes vannes et pression du réservoir sont remplacées par des étapes réservoir, neutraliseur et grilles)
**Approuvé par :** directeur des opérations de vol

## Objet
Traiter un déclenchement de la FDIR propulsion — Isp faible, panne de neutraliseur, court-circuit
de grilles, échec d'allumage, perte d'iode ou réservoir hors plage — en mettant le propulseur en
sécurité, en bornant le delta-V utilisable et la durée de fonctionnement restants, et en protégeant
la réserve d'évitement des débris. Sur EOSAT-1, le système de propulsion existe POUR l'évitement de
collision et le retrait de service : l'objectif de la reprise n'est pas de « réparer le propulseur »,
mais de « savoir exactement quelle capacité de CAM et de retrait subsiste et la préserver ».

> Remarque (rapprochement avec le livre) : le guide de l'animateur numérote cette fiche CTG-006
> et son étape 1 indique « SID 5 / propulsion ». Dans le simulateur, CTG-006 est l'anomalie charge utile
> et le SID 5 est la charge utile ; la fiche propulsion est CTG-028 et la structure de servitude
> de la propulsion est le SID 9.

## Critères d'entrée
L'un des cas suivants :
- Alarme S12 sur `prop.tank_temp` (0x0B04, réservoir d'iode) ou avertissement sur
  `prop.isp_est` (0x0B0A, Isp faible)
- Événement PROP_LEAK_DETECTED (0x080B), PROP_NEUTRALISER_FAULT (0x080A),
  PROP_GRID_SHORT (0x0809), PROP_IGNITION_FAILED (0x0808),
  PROP_UNDERPERFORMANCE (0x080C), PROP_RESERVOIR_HOT (0x0807)
- La restitution d'orbite après poussée montre un dV obtenu < 90 % du plan (NOM-013, étape 6)

## Déroulement

### Étape 1 --- Lire l'ensemble de la télémesure de propulsion
**TC:** `HK_ENABLE(sid=9)` (Service 3, Subtype 5) --- s'assurer que la structure PROP est active
**TC:** `PROP_GET_STATUS` (Service 8, Subtype 1, func_id 118) --- rapport d'état ponctuel de la propulsion
**TC:** `GET_PARAM(param_id=0x041B)` (Service 20, Subtype 1) — `tcs.htr_thruster` (à la demande : aucun SID HK ne le transporte)
**Verify:** Relever et consigner TOUS les paramètres suivants : `prop.state` (0x0B00),
`prop.propellant_mass` (0x0B02) et sa tendance, `prop.tank_temp` (0x0B04),
`prop.reservoir_vapour` (0x0B1C), `prop.isp_est` (0x0B0A), états des neutraliseurs
(0x0B1D/0x0B1E/0x0B1F), `prop.beam_current` (0x0B20), `prop.abort_reason`
(0x0B14), `tcs.htr_thruster` (0x041B). Aucun capteur de débit de perte n'existe à
bord : une perte d'iode se voit dans la tendance de la masse ; comparer donc 0x0B02 aux valeurs
relevées lors des passages précédents et au journal des poussées (`prop.total_on_time` 0x0B13).
**Évaluer :** Masse en baisse sans poussée avec un réservoir chaud = perte de vapeur (attendue,
jusqu'à ~0,07 mg/s à 90 °C : couper le réchauffeur) ; masse en baisse avec le réservoir froid =
perte réelle ; réservoir en hausse réchauffeur coupé = problème thermique (vérifier le TCS et les
états des réchauffeurs).

### Étape 2 --- Mettre en sécurité
**TC:** `HEATER_THRUSTER(on=0)` (Service 8, Subtype 1) func_id = 42 --- réchauffeur du réservoir coupé : un réservoir froid arrête le flux de vapeur
**TC:** `GET_PARAM(param_id=0x041B)` (Service 20, Subtype 1) — `tcs.htr_thruster` (à la demande : aucun SID HK ne le transporte)
**Verify:** `tcs.htr_thruster` (0x041B) = 0 ; `prop.tank_temp` (0x0B04) en baisse
au cours des passages suivants.
**Note:** Les règles de bord 8003 (réservoir chaud -> réchauffeur coupé) et 8004 (perte d'iode
-> inhibition) ont peut-être déjà agi ; cette étape vérifie et achève ce que l'autonomie a commencé.
**Évaluer :** Panne de neutraliseur : si le neutraliseur sélectionné indique 2 (FAILED),
sélectionner l'autre.
**TC:** `PROP_NEUT_SELECT(branch=1)` (Service 8, Subtype 1) func_id = 113 --- sélectionner le neutraliseur sain (branch=0 pour A, 1 pour B)
**Verify:** `prop.neut_select` (0x0B1D) = le neutraliseur sain ; `prop.arm_inhibit_mask`
(0x0B15) bit 8 à zéro. Le système n'a plus de redondance.
**Évaluer :** Court-circuit de grilles ou échec d'allumage : une nouvelle tentative d'allumage est
admise après accord du FD (un redémarrage peut éliminer une écaille) ; une seconde interruption
verrouille l'inhibition par conception.

### Étape 3 --- Borner le delta-V utilisable et la durée de fonctionnement restants
**Verify:** `prop.dv_remaining` (0x0B0C) — la valeur de Tsiolkovski calculée à bord sur
l'iode utilisable.
**Évaluer :** La corriger selon le mode de défaillance : pour une perte d'iode, extrapoler la masse
au débit mesuré jusqu'à la prochaine conjonction plausible et jusqu'à la date du retrait de
service ; pour une Isp faible, réduire la capacité restante et allonger les heures de poussée par arc
du facteur de performance mesuré ; pour un neutraliseur perdu, noter que les arcs restants dépendent
d'un seul filament. **Consigner la réserve de CAM et de retrait bornée et la communiquer au
directeur de vol** — en dessous de ~40 m/s ou de ~170 h de durée de fonctionnement, le retrait de
service est menacé et le plan de fin de vie change.

### Étape 4 --- Inhiber et ouvrir une fiche
**TC:** `PROP_INHIBIT_SET(on=1)` (Service 8, Subtype 1) func_id = 116 --- verrouiller l'inhibition sol tant que l'anomalie est ouverte
**Verify:** `prop.arm_inhibit_mask` (0x0B15) bit 9 levé.
**Consigner :** Fiche d'anomalie : déclencheur, relevé de télémesure, état de mise en sécurité,
dV et durée de vie bornés. Une sous-performance (0x080C) avec un réservoir nominal indique une
érosion des grilles ou un faible rendement d'utilisation de l'iode — les arcs futurs sont
replanifiés avec le facteur de performance mesuré.

### Étape 5 --- Escalade
**Évaluer :** Un réservoir qui continue de MONTER (0x0807) alors que le réchauffeur est commandé
à l'arrêt signale un réchauffeur bloqué : l'iode fond à 113,7 °C et une charge fondue peut
s'écouler hors de la matrice. Couper la ligne de propulsion (`EPS_POWER_OFF`, ligne 8), exécuter
CTG-004 (dépassement thermique) et préparer EMG-001 (mode survie) — le mode survie désarme la
propulsion par la règle 8005.

## Critères de sortie
- Propulseur en sécurité : réchauffeur coupé, neutraliseur sain sélectionné ou perte de
  redondance consignée
- dV utilisable et durée de fonctionnement restants bornés, consignés et communiqués au FD
- Inhibition sol verrouillée ; sa levée (PROP_INHIBIT_CLR, func 117) exige une
  fiche d'anomalie close et l'autorisation du FD

**PROCÉDURE SUIVANTE :** NOM-004 (Planification des manœuvres, avec le ΔV borné)
