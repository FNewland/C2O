# NOM-013 : Exécution d'une manœuvre de maintien d'orbite

**Sous-système :** Propulsion
**Phase :** NOMINAL
**Révision :** 1.0
**Approuvé par :** directeur des opérations de vol

## Objet
Exécuter un arc de delta-V planifié sur le propulseur à iode (évitement de débris ou compensation
de la traînée, issu de NOM-004) : chauffe du réservoir, armement, allumage, poussée, surveillance
en direct avec critères d'interruption, et restitution d'orbite après la poussée. Généralement
réalisé au-dessus d'une station sol pour une observation directe. Un arc N1 de 0,078 m/s pousse
pendant environ 20 min (0,80 mN sur 12,38 kg) après un allumage de 60 s ; un arc d'évitement de
collision de 0,1 m/s pousse pendant environ 26 min.

> Remarque (concordance avec le livre) : le guide de l'animateur numérote cette fiche NOM-005.
> Dans le simulateur, NOM-005 est la procédure livrée de configuration HK ; la fiche
> d'exécution est donc ici NOM-013 ; le guide comporte une note de la rédaction.

## Prérequis
- [ ] NOM-004 achevée : paramètres de l'arc autorisés, séquence S11 chargée (ou
      exécution manuelle autorisée pendant le passage)
- [ ] AOCS en NOMINAL (4), FINE_POINT (5) ou en attente INERTIAL (9) pour un arc
      rétrograde : `aocs.mode` (0x020F)
- [ ] Erreur d'attitude < 2.0 deg : `aocs.att_error` (0x0217)
- [ ] SoC de la batterie > 45 % : `eps.bat_soc` (0x0101)
- [ ] Hors éclipse, avec au moins 39 min d'éclairement restantes (verrouillage
      d'armement ; une entrée en éclipse interrompt la poussée)
- [ ] Neutraliseur sélectionné et sain : `prop.neut_select` (0x0B1D), 0x0B1E/0x0B1F != 2
- [ ] Données de servitude PROP activées (SID 9)

## Déroulement

### Étape 1 --- Alimentation et chauffe du réservoir (T-15 min)
**TC:** `EPS_POWER_ON(line_index=8)` (Service 8, Subtype 1) func_id = 19 --- alimenter la ligne de propulsion
**Verify:** `eps.pl_prop` (0x014A) = 1
**TC:** `HEATER_THRUSTER(on=1)` (Service 8, Subtype 1) func_id = 42 --- chauffe du réservoir d'iode, 20 W
**TC:** `GET_PARAM(param_id=0x0409)` (Service 20, Subtype 1) — `tcs.temp_thruster` (à la demande : aucun SID HK ne le transporte)
**TC:** `GET_PARAM(param_id=0x041B)` (Service 20, Subtype 1) — `tcs.htr_thruster` (à la demande : aucun SID HK ne le transporte)
**Verify:** `tcs.htr_thruster` (0x041B) = 1 ; `tcs.temp_thruster` (0x0409)
en hausse (~6 °C/min au début)
**Note:** La chauffe jusqu'au verrouillage d'armement de 80 °C prend ~12 min (4 Wh). Une fois le
réservoir au-delà de 80 °C, confier le réchauffeur à son thermostat :
**TC:** `HEATER_AUTO_MODE(circuit=2)` (Service 8, Subtype 1) func_id = 45 --- maintien 85/95 °C
**Attention :** Laissé en marche manuelle, le réchauffeur de 20 W porte le réservoir au-delà de la
limite d'interruption de 110 °C pendant l'arc (l'iode fond à 113,7 °C). Un réservoir chaud laisse
aussi fuir de la vapeur d'iode (jusqu'à ~0,07 mg/s) : ne pas chauffer trop tôt. Un arc est une
activité de PUISSANCE : chauffe 4 Wh + allumage 0,6 Wh + poussée 20 Wh à 60 W doivent tenir dans
le bilan de puissance de la période éclairée.

### Étape 2 --- Attitude de l'arc
**Verify:** `aocs.mode` (0x020F) = 4 (prograde) ou 9 avec le quaternion cible de lacet à 180 deg
chargé (rétrograde)
**Verify:** `aocs.att_error` (0x0217) < 0.5 deg et stable
**Note:** L'axe de poussée est +X corps : l'attitude nadir nominale donne une poussée
prograde. Chaque degré d'erreur d'attitude coûte cos(theta) du dV le long de la trace et
fait fuir sin(theta) dans une composante latérale (normale à l'orbite).

### Étape 3 --- Charger et armer
**TC:** `PROP_SET_BURN(dv_m_s=DV, direction=DIR, mode=MODE, t_start_cuc=0)` (Service 8, Subtype 1, func_id 110) --- charger la manœuvre
**Verify:** `prop.burn_dv_cmd` (0x0B0E) = dV prévu ; `prop.burn_time_cmd`
(0x0B10) à 10 % près de la prévision du FDS — un désaccord signifie que le modèle sol
et le satellite divergent sur la masse ou le mode de poussée : ARRÊTER et résoudre.
**TC:** `GET_PARAM(param_id=0x0409)` (Service 20, Subtype 1) — `tcs.temp_thruster` (à la demande : aucun SID HK ne le transporte)
**Verify:** `tcs.temp_thruster` (0x0409) >= 80 et <= 110 ; `prop.arm_inhibit_mask`
(0x0B15) = 0
**TC:** `PROP_ARM(arm_code=0xA5C3)` (Service 8, Subtype 1) func_id = 108 --- armer (dans les 300 s qui suivent SET_BURN)
**Verify:** `prop.state` (0x0B00) = 1 (ARMED) ; événement PROP_ARMED (0x0800)
**Note:** Un rejet renvoie un code distinct par verrouillage et positionne le
bit bloquant dans 0x0B15 — lire le masque avant de réessayer quoi que ce soit.

### Étape 4 --- Exécuter et surveiller
**TC:** `PROP_EXECUTE` (Service 8, Subtype 1) func_id = 111 --- lancer l'arc (ou S11 le déclenche)
**Verify:** `prop.state` (0x0B00) = 4 (IGNITION) ; événement PROP_BURN_START (0x0803)
**Verify:** après ~60 s `prop.state` (0x0B00) = 2 (FIRING) ; événement PROP_BEAM_ON (0x0813)
**Surveiller (en continu, pendant tout l'arc) :**
  - `prop.thrust_est` (0x0B09) = 0,80 mN en N1 ; `prop.beam_current` (0x0B20) ~ 12 mA ;
    `prop.grid_voltage` (0x0B21) ~ 1100 V
  - `prop.tank_temp` (0x0B04) entre 80 et 110 °C
  - `aocs.att_error` (0x0217) — la règle de bord interrompt au-delà de 1.0 deg
    (règle S19 8001) et le modèle interrompt à 2.0 deg
  - `prop.burn_time_elapsed` (0x0B11) par rapport à `prop.burn_time_cmd` (0x0B10)
**Attention :** L'accélération du temps est plafonnée à 10x pendant l'allumage et la poussée
(PROP_SPEED_CLAMPED 0x0811) — ne pas lutter contre ce plafond.

### Étape 5 --- Critères d'interruption (permanents, sans décision du FD)
**TC:** `PROP_ABORT` (Service 8, Subtype 1) func_id = 112 --- interruption manuelle immédiate
**Évaluer :** Interrompre IMMÉDIATEMENT si : erreur d'attitude > 1.0 deg et croissante ; courant de
faisceau < 60 % du nominal ; température du réservoir hors de 80-110 °C ; entrée en éclipse plus
proche que le temps de poussée restant ; toute rétrogradation de mode AOCS.
**Vérifier (après toute interruption) :** `prop.burn_status` (0x0B0D) = 4 et
`prop.abort_reason` (0x0B14) identifie la cause. Le dV partiel déjà
délivré A modifié l'orbite — la restitution d'orbite après poussée (étape 6) reste obligatoire.
**Note:** L'interruption d'une poussée hors axe est d'abord une anomalie AOCS : exécuter CTG-002, puis
replanifier le reliquat selon NOM-004. Une seconde interruption verrouille INHIBIT (0x0810) ;
seul PROP_INHIBIT_CLR (func 117) l'efface, après analyse.

### Étape 6 --- Restitution d'orbite après poussée
**Verify:** événement PROP_BURN_COMPLETE (0x0804) ; `prop.burn_dv_achieved`
(0x0B0F) par rapport à `prop.burn_dv_cmd` (0x0B0E) — à 2 % près en nominal
**Verify:** la détermination d'orbite sol après la poussée : `prop.sma_km`
(0x0B1A, produit de détermination d'orbite sol) déplacé du da prévu (1.80 km par m/s
prograde, soit environ 0,14 km pour un arc de 0,078 m/s). Une fois le nouveau jeu d'éléments
publié par la dynamique du vol, le planificateur et les prévisions de contact du MCS suivent la
nouvelle orbite
**Évaluer :** Sur les passages suivants, comparer l'AOS observée à la prévision
d'avant poussée : une variation de 1,0 m/s décale les heures de passage d'environ 34 s/jour ; un
seul arc ne se voit donc qu'après plusieurs jours. Un résultat inférieur au plan de plus de 5 %
signale un propulseur sous-performant : replanifier les arcs restants selon NOM-004 et ouvrir une
fiche (érosion possible des grilles — voir CTG-028).

### Étape 7 --- Mise en sécurité et clôture
**TC:** `PROP_DISARM` (Service 8, Subtype 1) func_id = 109 --- ARMED -> SAFED
**TC:** `HEATER_THRUSTER(on=0)` (Service 8, Subtype 1) func_id = 42 --- réchauffeur du réservoir coupé (un réservoir chaud laisse fuir l'iode)
**TC:** `EPS_POWER_OFF(line_index=8)` (Service 8, Subtype 1) func_id = 20 --- couper l'alimentation de la ligne de propulsion
**Verify:** `prop.state` (0x0B00) = 0 ; `eps.pl_prop` (0x014A) = 0
**Verify:** `aocs.total_momentum` (0x025B) < 0.018 N m s. Le couple dû au désalignement de la poussée
(4 µN m) stocke ~5 mN m s dans les roues sur un arc de 20 min — si le moment cinétique s'est
approché de l'enveloppe, exécuter NOM-007 (gestion du moment cinétique).
**Note:** Pour une campagne d'arcs consécutifs (retrait de service, NOM-014), la ligne peut rester
alimentée entre les arcs ; le réchauffeur doit tout de même être coupé après chaque arc.
**Consigner :** dV obtenu, iode consommé (écart de 0x0B02), nombre d'allumages
(0x0B12), heures de faisceau (0x0B13) et enveloppe restante (0x0B0C) dans le journal du bilan de dV.

## Écarts
- **L'arc ne démarre pas** -> vérifier `prop.arm_inhibit_mask` (0x0B15) et la
  ligne de propulsion EPS ; une ligne délestée désarme le système par conception. Un allumage
  qui se termine sans PROP_BEAM_ON (PROP_IGNITION_FAILED 0x0808 ou PROP_GRID_SHORT 0x0809)
  -> exécuter CTG-028.
- **L'arc est sous-performant** -> achever la restitution d'orbite après poussée, puis replanifier
  les arcs restants (NOM-004). Ne pas prolonger l'arc de façon improvisée.
- **AOCS hors axe pendant l'arc** -> l'interruption automatique se déclenche ; exécuter CTG-002.

**PROCÉDURE SUIVANTE :** NOM-001 (Ouverture de passage)
