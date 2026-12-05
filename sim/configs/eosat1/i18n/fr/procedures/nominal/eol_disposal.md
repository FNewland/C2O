# NOM-014 : Poussées de retrait en fin de vie (abaissement du périgée)

**Sous-système :** Propulsion / dynamique du vol / tous sous-systèmes
**Phase :** NOMINAL (fin de mission)
**Révision :** 2.0 --- 2026-12-04 (propulseur à iode : les six poussées chimiques deviennent environ 460 arcs à faible poussée ; l'étape d'épuisement devient un relevé de l'iode, l'iode solide n'étant pas un danger d'énergie stockée). 1.1 --- 2026-11-28 (décision de l'auteur 13 : la fiche s'arrête à l'étape 9, propulsion mise en sécurité ; la passivation et le silence radio passent dans EOL-001 et EOL-002). 1.0 --- nouvelle fiche (décision de l'auteur Q3 modifiée, 2026-10-30)
**Approuvé par :** directeur des opérations de vol

## Objet
Abaisser le périgée avec le propulseur à iode afin qu'EOSAT-1 rentre dans l'atmosphère en moins de
5 ans même au minimum solaire, puis mettre la propulsion en sécurité.
La passivation de l'autonomie, des roues et de la batterie relève d'EOL-001 ; l'arrêt définitif
des émetteurs, d'EOL-002 ; les rapports et la clôture, d'EOL-003.

**Pourquoi un retrait de service est nécessaire.** Depuis l'orbite opérationnelle de 513 km (coefficient
balistique B = 77.9 kg/m2), le déclin d'orbite naturel prend environ 5,0 ans à activité solaire
moyenne et environ 14 ans au minimum solaire. L'ancien « 1,7-4,8 ans, aucune capacité
de désorbitation » avait été établi à l'altitude abandonnée de 450 km. Calcul et
bilan : `subsystems/prop.yaml`.

| Conception du retrait | Valeur |
|-----------------|-------|
| Orbite visée | apogée ~513 km, périgée 390 km |
| Delta-V de retrait | 34,3 m/s impulsionnel ; 35,6 m/s en arcs rétrogrades de 20 min (rendement d'arc 0,964) |
| Arcs | ~460 arcs de 0,078 m/s, un par orbite, ~30 jours |
| Durée de vie résiduelle | ~1,5 an (activité solaire moyenne), ~4,2 ans (minimum solaire) |
| Position des arcs | centrés sur l'apogée du moment et déplacés avec lui (J2 fait tourner la ligne des apsides de -3,5 deg/jour, ~105 deg sur la campagne) |
| Poussée | ~153 h de faisceau, ~460 allumages |
| Iode | ~38 g des 378 g embarqués (le reste demeure à bord à l'état solide) |

Chaque arc rétrograde abaisse l'orbite du côté opposé : le centre de l'arc reste l'apogée et
chaque arc abaisse le même périgée. Les arcs doivent rester au soleil (verrouillage d'armement,
interruption en éclipse) et sous le chien de garde de poussée de 1800 s. Pousser en un point
fixe au lieu de suivre l'apogée coûte environ 2,5 m/s de plus (38,1 m/s).

## Prérequis
- [ ] Fin de mission prononcée par le directeur de vol ; campagne de prises de vue close
      et dernières données scientifiques transmises
- [ ] Phase de mission 6 (NOMINAL) : `eps.spacecraft_phase` (0x0129) = 6 --- le
      verrouillage d'armement de la propulsion l'exige
- [ ] `prop.dv_remaining` (0x0B0C) >= 40 m/s (35,6 m/s plus la réserve de dispersion
      de 10 %) ; `prop.total_on_time` (0x0B13) laisse >= 170 h des ~1500 h nominales
- [ ] Santé de la propulsion nominale : `prop.state` (0x0B00) = 0, aucune inhibition
      verrouillée, un neutraliseur sain sélectionné (`prop.neut_select` 0x0B1D)
- [ ] SoC de la batterie > 55 % : `eps.bat_soc` (0x0101)
- [ ] La dynamique du vol dispose de l'orbite courante issue du GPS (`aocs.gps_alt` 0x0212)
      et d'un plan d'arcs pour la campagne (un arc par orbite, replanification quotidienne)

## Déroulement

### Étape 1 --- Plan de retrait de service du FDS
**Évaluer :** Choisir le premier centre d'arc (argument de latitude) du côté d'entrée de la
période éclairée, afin que le centre puisse suivre l'apogée à -3,5 deg/jour pendant 30 jours
sans quitter le soleil. Pour chaque jour : dates des arcs, dV par arc (0,078 m/s), durée de
poussée prévue et périgée prévu (environ 4 km plus bas chaque jour : 513 -> ~470 après 10 jours
-> ~430 après 20 -> 390 km).
**Évaluer :** Attitude rétrograde : le quaternion inertiel qui fait tourner l'attitude nominale de
180 deg en lacet afin que +X corps pointe à l'opposé de la vitesse au milieu de l'arc. Sur un arc
de 20 min, la direction de la vitesse tourne de ~76 deg dans l'espace inertiel ; tenir l'attitude
du milieu de l'arc fait perdre (1 + sinc)/2 de l'arc, déjà compté dans les 35,6 m/s.
**Consigner :** Dates quotidiennes des arcs (CUC), dV par arc, quaternions cibles.
**GO/NO-GO:** Le directeur de vol autorise le plan de retrait de service

### Étape 2 --- Contrôle de santé de la propulsion
**TC:** `HK_ENABLE(sid=9)` (Service 3, Subtype 5) --- servitude PROP
**Verify:** `prop.state` (0x0B00) = 0 within 20s
**Verify:** `prop.tank_temp` (0x0B04) in range [-20.0, 60.0] within 20s
**Verify:** `prop.propellant_mass` (0x0B02) reported within 20s --- consigner
**Verify:** `prop.dv_remaining` (0x0B0C) >= 40 within 20s
**Verify:** `prop.arm_inhibit_mask` (0x0B15) reported within 20s --- consigner
**GO/NO-GO:** La propulsion peut fournir le delta-V de retrait ; sinon exécuter
d'abord CTG-028

### Étape 3 --- Confirmer le chien de garde de poussée
**TC:** `PROP_SET_LIMITS(att_err_max_deg=2.0, reservoir_min_c=75.0, reservoir_max_c=110.0, t_burn_max_s=1800.0)` (Service 8, Subtype 1, func_id 115) --- valeurs par défaut, réaffirmées
**Note:** Un arc de 0,078 m/s pousse pendant environ 1200 s ; le chien de garde de 1800 s le
couvre avec marge. Ne pas le relever : un arc plus long déborde sur l'éclipse.

### Étape 4 --- Alimentation et chauffe du réservoir (T-15 min, à chaque arc)
**TC:** `EPS_POWER_ON(line_index=8)` (Service 8, Subtype 1) func_id = 19 --- alimenter la ligne de propulsion
**TC:** `HEATER_THRUSTER(on=1)` (Service 8, Subtype 1) func_id = 42 --- chauffe du réservoir d'iode, 20 W
**Verify:** `eps.pl_prop` (0x014A) = 1 within 10s
**TC:** `GET_PARAM(param_id=0x0409)` (Service 20, Subtype 1) — `tcs.temp_thruster` (à la demande : aucun SID HK ne le transporte)
**Verify:** `tcs.temp_thruster` (0x0409) >= 80 within 1200s
**TC:** `HEATER_AUTO_MODE(circuit=2)` (Service 8, Subtype 1) func_id = 45 --- maintien 85/95 °C pendant l'arc
**GO/NO-GO:** Réservoir entre 80 et 110 °C

### Étape 5 --- Attitude rétrograde
**TC:** `AOCS_SET_TARGET_QUAT(q_x=QX, q_y=QY, q_z=QZ, q_w=QW)` (Service 8, Subtype 1, func_id 86) --- le quaternion rétrograde de l'étape 1
**TC:** `AOCS_SET_MODE(mode=9)` (Service 8, Subtype 1) func_id = 0 --- attente INERTIAL
**Verify:** `aocs.mode` (0x020F) = 9 within 120s
**Verify:** `aocs.att_error` (0x0217) < 0.5 within 600s
**Note:** Le lacet de 180 deg fait tourner la face -X du propulseur de sorte que l'axe de
poussée +X pointe à l'opposé de la vitesse. Prévoir que le basculement se termine avant l'armement.

### Étape 6 --- Arc de retrait de service (à répéter une fois par orbite)
**TC:** `PROP_SET_BURN(dv_m_s=0.078, direction=1, mode=1, t_start_cuc=0)` (Service 8, Subtype 1, func_id 110) --- rétrograde, coupure en boucle fermée sur le dV
**Verify:** `prop.burn_time_cmd` (0x0B10) à 10 % près de la prévision du FDS
**TC:** `PROP_ARM(arm_code=0xA5C3)` (Service 8, Subtype 1) func_id = 108 --- dans les 300 s qui suivent SET_BURN
**Verify:** `prop.state` (0x0B00) = 1 within 10s
**TC:** `PROP_EXECUTE` (Service 8, Subtype 1) func_id = 111 --- lancer l'arc (ou le dater avec S11 comme dans NOM-004)
**Verify:** `prop.state` (0x0B00) = 2 within 120s
**Surveiller :** `prop.beam_current` (0x0B20), `prop.tank_temp` (0x0B04),
`aocs.att_error` (0x0217), `prop.burn_time_elapsed` (0x0B11). Les critères d'interruption et
l'interruption manuelle relèvent de NOM-013 (étape 5).
**Verify:** événement PROP_BURN_COMPLETE (0x0804) reçu within 1800s
**Verify:** `prop.burn_dv_achieved` (0x0B0F) à 2 % près de 0.078
**TC:** `PROP_DISARM` (Service 8, Subtype 1) func_id = 109 --- ARMED -> SAFED ; PROP_ARM est refusé (0x0B10) tant que le système n'est pas SAFED
**Verify:** `prop.state` (0x0B00) = 0 within 10s
**TC:** `HEATER_THRUSTER(on=0)` (Service 8, Subtype 1) func_id = 42 --- réchauffeur du réservoir coupé jusqu'à l'arc suivant (un réservoir chaud laisse fuir l'iode)
**Note:** Après chaque arc, revenir en NOMINAL (`AOCS_SET_MODE`, mode 4) pour l'éclipse et
reprendre l'attente rétrograde avant l'arc suivant. La ligne peut rester alimentée entre les arcs
d'une campagne. Les passages sol ne couvrent qu'une partie des arcs : charger les arcs de chaque
jour en séquences S11 (NOM-004, étape 4) et vérifier une fois par jour `prop.burn_count` (0x0B12),
`prop.dv_accum` (0x0B0B) et le périgée GPS.
**GO/NO-GO:** Arc réalisé ; passer à l'arc suivant ou à l'étape 7

### Étape 7 --- Confirmer l'orbite de retrait de service
**TC:** `HK_REQUEST(sid=12)` (Service 3, Subtype 27) --- navigation GPS, échantillonner sur une orbite complète
**Verify:** `aocs.gps_alt` (0x0212) minimum over the orbit in range [380, 400]
**Évaluer :** Le FDS ajuste l'orbite (demi-grand axe attendu ~6830 km) et calcule la durée de vie
résiduelle à activité moyenne et au minimum solaire. Si la durée au minimum solaire dépasse 5 ans,
prévoir d'autres arcs (de nouveau l'étape 6) avant la passivation.
**GO/NO-GO:** Périgée à ~390 km ; durée de vie résiduelle < 5 ans au minimum solaire

### Étape 8 --- Iode restant à bord
**Verify:** `prop.propellant_mass` (0x0B02) reported within 20s --- consigner
**Note:** Il reste environ 300 g d'iode. L'expulser demanderait plus de 1000 h de poussée, bien
au-delà de la durée de vie restante du propulseur, et ce n'est pas nécessaire : l'iode solide dans
un réservoir non chauffé ne contient ni pression ni énergie stockée (le réservoir reste proche de
la température du satellite, où la pression de vapeur est inférieure à 0,1 kPa). Utiliser les arcs
disponibles pour abaisser encore le périgée, ce qui ne fait que raccourcir le déclin. Consigner le
résidu dans le rapport de retrait.

### Étape 9 --- Mise en sécurité de la propulsion
**TC:** `PROP_DISARM` (Service 8, Subtype 1) func_id = 109 --- ARMED -> SAFED
**TC:** `HEATER_THRUSTER(on=0)` (Service 8, Subtype 1) func_id = 42 --- réchauffeur du réservoir coupé
**TC:** `PROP_INHIBIT_SET(on=1)` (Service 8, Subtype 1, func_id 116) --- verrouiller l'inhibition sol pour que plus rien ne puisse pousser
**Verify:** `prop.state` (0x0B00) = 0 within 10s
**Verify:** `prop.arm_inhibit_mask` (0x0B15) bit 9 set within 10s --- inhibition verrouillée
**TC:** `EPS_POWER_OFF(line_index=8)` (Service 8, Subtype 1) func_id = 20 --- couper l'alimentation de la ligne de propulsion
**Verify:** `eps.pl_prop` (0x014A) = 0 within 10s
**Note:** Ligne coupée, le réchauffeur du réservoir ne peut plus être alimenté et l'iode ne peut
plus être réchauffé en vapeur. Il n'y a aucun réservoir sous pression à purger.

## Écarts
- **Un arc est interrompu.** Appliquer NOM-013 (étape 5) et CTG-028. Le dV partiel est déjà
  dans l'orbite ; le FDS replanifie les arcs restants à partir de la nouvelle orbite.
- **Un neutraliseur tombe en panne en cours de campagne.** Sélectionner l'autre (CTG-028) et
  continuer ; la campagne se poursuit alors sans redondance.
- **Durée de vie ou cycles bientôt épuisés.** Abaisser le périgée autant que le propulseur le
  permet et rapporter la durée de vie résiduelle obtenue. Chaque tranche de 1 m/s de dV rétrograde
  abaisse le périgée d'environ 3,6 km (environ 0,28 km par arc).
- **Propulsion inutilisable en fin de vie.** Le satellite subit un déclin d'orbite naturel en
  environ 5 ans à activité solaire moyenne, 14 au minimum solaire. Mettre la propulsion
  en sécurité (étape 9), passiver avec EOL-001 et signaler la non-conformité.
- **Phase de mission.** Il n'existe pas de phase DISPOSAL dans `SYS_SET_MISSION_PHASE`
  (phases 3-6 seulement). Le satellite reste en phase 6 tout du long ; le verrouillage
  de la propulsion l'exige.

## Postconditions
- [ ] Périgée ~390 km confirmé par le GPS et l'ajustement d'orbite du FDS
- [ ] Durée de vie résiduelle < 5 ans au minimum solaire
- [ ] Propulsion inhibée, réchauffeur du réservoir coupé ; `eps.pl_prop` (0x014A) = 0
- [ ] Données de retrait consignées pour EOL-003 (orbite, dV consommé, arcs réalisés, heures de faisceau, iode restant à bord)

**PROCÉDURE SUIVANTE :** EOL-001 (Passivation de l'autonomie de bord et de l'énergie stockée)
