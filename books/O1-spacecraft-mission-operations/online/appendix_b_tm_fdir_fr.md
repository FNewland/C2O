# Annexe B — Référence de télémesure, de surveillance et de FDIR

*Annexe en ligne de* Exploitation des missions spatiales. *Produite à partir de la configuration du simulateur d'EOSAT-1 ; ne pas modifier à la main.*

Configuration de référence : commit C2O 2b4ff9c.

Cette annexe recense, pour EOSAT-1, chaque paramètre de télémesure transmis au sol avec son unité, sa signification et ses limites sol ; chaque événement que rapporte le satellite ; chaque définition de surveillance de bord (service PUS 12) ; chaque règle d'événement-action (service 19) ; et la logique de bord de détection, isolation et reprise des pannes (FDIR), des règles de seuil jusqu'à l'échelle d'escalade. Les chapitres expliquent comment s'en servir : chapitre 6 (limites, péremption et alarmes), chapitre 17 (FDIR de bord et méthode de traitement des anomalies) et chapitre 18 (fiches de contingence). Les paramètres, les événements et les commandes sont désignés par leurs identifiants EOSAT-1 ; les identifiants numériques sont volontairement omis.

## Comment lire les tableaux

- **Jaune** et **Rouge** sont les limites sol contrôlées par le système de contrôle de mission. Une valeur hors de la bande jaune est un avertissement ; hors de la bande rouge, l'opérateur agit. Un tiret signifie que le paramètre n'a pas de limite sol.
- **Paquet** désigne le paquet de servitude qui transporte périodiquement le paramètre. *Sur demande* signifie que le paramètre ne figure dans aucun paquet périodique et qu'il est lu, au besoin, par une requête de gestion des paramètres.
- **Fiche** est la fiche d'exploitation que propose le système de contrôle de mission lorsque le paramètre ou l'événement déclenche une alarme. Les identifiants de fiche sont ceux de l'annexe A.
- Les télécommandes sont notées TC[service,sous-type] et les rapports de télémesure TM[service,sous-type], comme dans le livre ; les numéros proviennent du catalogue de commandes d'EOSAT-1.

## B.1 Paramètres de télémesure

EOSAT-1 définit 395 paramètres de télémesure du satellite, regroupés ci-dessous par sous-système. 28 autres grandeurs sont calculées au sol et figurent en B.2. Les valeurs propres au simulateur (coefficients de modèle visibles par l'instructeur, 33 au total) et 14 emplacements réservés ne sont pas de la télémesure du satellite et sont omis.

### Puissance électrique (EPS)

**Tableau B.2** — Puissance électrique (EPS) : paramètres de télémesure

| Paramètre | Unité | Description | Jaune | Rouge | Paquet | Fiche |
|---|---|---|---|---|---|---|
| eps.actual_charge_current_a | A | Courant de charge batterie réel | — | — | EPS | — |
| eps.bat_capacity_wh | Wh | Capacité de la batterie | — | — | Sur demande | — |
| eps.bat_current | A | Courant batterie | — | — | EPS | — |
| eps.bat_cycles | — | Nombre de cycles charge/décharge de la batterie | — | — | EPS | — |
| eps.bat_dod | % | Profondeur de décharge batterie | 0 à 60 | 0 à 80 | EPS | CTG-023 |
| eps.bat_soc | % | État de charge batterie | 25 à 100 | 15 à 100 | EPS, Beacon | CTG-001 |
| eps.bat_temp | °C | Température batterie | 2 à 40 | 0 à 45 | EPS | CTG-013 |
| eps.bat_voltage | V | Tension batterie | 25,9 à 33,8 | 24,6 à 34,3 | EPS, Beacon | CTG-001 |
| eps.battery_health_pct | % | État de santé de la batterie (%) | — | — | EPS | — |
| eps.battery_heater_on | — | État du réchauffeur batterie | — | — | EPS | — |
| eps.battery_heater_setpoint | °C | Consigne du réchauffeur batterie | — | — | EPS | — |
| eps.bus_load_current | A | Courant total du bus de charge (somme des courants de toutes les lignes) | — | — | EPS Power Management | — |
| eps.bus_voltage | V | Tension bus | 28,4 à 34 | 27,7 à 34,6 | EPS | CTG-001 |
| eps.charge_rate_a | A | Forçage du régime de charge batterie | — | — | EPS | — |
| eps.eclipse_active | — | Indicateur d'éclipse active (0=soleil, 1=éclipse) | — | — | EPS Power Management | — |
| eps.eclipse_flag | — | Indicateur d'éclipse | — | — | EPS | — |
| eps.eps_mode | — | Mode EPS (0=nominal, 1=survie, 2=urgence) | — | — | EPS | — |
| eps.fpa_cooler_cmd | — | Indicateur de commande du refroidisseur FPA côté EPS  | — | — | Sur demande | — |
| eps.line_current_0 | A | Courant ligne d'alimentation 0 (OBC) | 0 à 1,8 | 0 à 2 | EPS | CTG-012 |
| eps.line_current_1 | A | Courant ligne d'alimentation 1 (TTC RX) | 0 à 0,25 | 0 à 0,3 | EPS | CTG-012 |
| eps.line_current_2 | A | Courant ligne d'alimentation 2 (TTC TX) | 0 à 0,9 | 0 à 1 | EPS | CTG-012 |
| eps.line_current_3 | A | Courant ligne d'alimentation 3 (charge utile) | 0 à 2,2 | 0 à 2,5 | EPS | CTG-012 |
| eps.line_current_4 | A | Courant ligne d'alimentation 4 (refroidisseur FPA) | 0 à 0,8 | 0 à 1 | EPS | CTG-012 |
| eps.line_current_5 | A | Courant ligne d'alimentation 5 (réchauffeur bat.) | 0 à 0,4 | 0 à 0,5 | EPS | CTG-012 |
| eps.line_current_6 | A | Courant ligne d'alimentation 6 (réchauffeur OBC) | 0 à 0,25 | 0 à 0,3 | EPS | CTG-012 |
| eps.line_current_7 | A | Courant ligne d'alimentation 7 (roues AOCS) | 0 à 0,7 | 0 à 0,8 | EPS | CTG-012 |
| eps.line_current_8 | A | Courant ligne d'alimentation 8 (propulsion) | — | — | EPS | — |
| eps.load_shed_stage | — | Niveau de délestage (0-3) | — | — | EPS | — |
| eps.oc_trip_flags | — | Masque d'état des disjonctions sur surintensité | — | — | EPS | — |
| eps.ov_flag | — | Indicateur de surtension | — | — | EPS | — |
| eps.pdm_unsw_status | — | Masque d'état des lignes non commutables du PDM (RX/OBC) | — | — | Sur demande | — |
| eps.per_switch_state | — | Masque des états de tous les commutateurs de charge | — | — | EPS | — |
| eps.pl_aocs_wheels | — | Ligne d'alimentation roues AOCS | — | — | EPS | — |
| eps.pl_fpa_cooler | — | Ligne d'alimentation refroidisseur FPA | — | — | EPS | — |
| eps.pl_htr_bat | — | Ligne d'alimentation réchauffeur batterie | — | — | EPS | — |
| eps.pl_htr_obc | — | Ligne d'alimentation réchauffeur OBC | — | — | EPS | — |
| eps.pl_obc | — | Ligne d'alimentation OBC (non commutable) | — | — | EPS | — |
| eps.pl_payload | — | Ligne d'alimentation charge utile | — | — | EPS | — |
| eps.pl_prop | — | Ligne d'alimentation propulsion (réchauffeur du lit catalytique + commandes de vannes ; DERNIÈRE dans l'ordre de délestage) | — | — | EPS | — |
| eps.pl_ttc_rx | — | Ligne d'alimentation TTC RX (non commutable) | — | — | EPS | — |
| eps.pl_ttc_tx | — | Ligne d'alimentation TTC TX | — | — | EPS | — |
| eps.power_cons | W | Puissance consommée | — | — | EPS | — |
| eps.power_gen | W | Puissance produite | — | — | EPS | — |
| eps.power_margin | W | Marge de puissance (production - consommation) | — | — | EPS Power Management | — |
| eps.power_margin_w | W | Puissance produite moins puissance consommée | — | — | EPS | — |
| eps.sa_a_current | A | Courant générateur solaire A | — | — | EPS | — |
| eps.sa_a_voltage | V | Tension générateur solaire A | — | — | EPS | — |
| eps.sa_a_yield_pct | % | Rendement de la chaîne A : courant mesuré en % de ce que fournit une chaîne A saine dans la géométrie du moment (0 hors éclairement, voir eps.sa_string_lit) | — | — | Sur demande | — |
| eps.sa_b_current | A | Courant générateur solaire B | — | — | EPS | — |
| eps.sa_b_voltage | V | Tension générateur solaire B | — | — | EPS | — |
| eps.sa_b_yield_pct | % | Rendement de la chaîne B : courant mesuré en % de ce que fournit une chaîne B saine dans la géométrie du moment (0 hors éclairement, voir eps.sa_string_lit) | — | — | Sur demande | — |
| eps.sa_lifetime_hours | h | Heures cumulées en éclairement du générateur solaire | — | — | Sur demande | — |
| eps.sa_mx_current | A | Courant panneau solaire -X | — | — | EPS | — |
| eps.sa_my_current | A | Courant panneau solaire -Y | — | — | EPS | — |
| eps.sa_mz_current | A | Courant panneau solaire -Z | — | — | EPS | — |
| eps.sa_px_current | A | Courant panneau solaire +X | — | — | EPS | — |
| eps.sa_py_current | A | Courant panneau solaire +Y | — | — | EPS | — |
| eps.sa_pz_current | A | Courant panneau solaire +Z | — | — | EPS | — |
| eps.sa_string_lit | — | Chaînes du générateur solaire assez éclairées pour être jugées (bit0 = A, bit1 = B) : éclairement, chaîne activée et au moins 0,2 A attendus d'une chaîne saine. Paramètre de validité des surveillances de rendement | — | — | EPS Power Management | — |
| eps.sa_wing_my_current | A | Courant de l'aile déployable -Y (aile seule, hors face de la structure) | — | — | EPS Power Management | — |
| eps.sa_wing_py_current | A | Courant de l'aile déployable +Y (aile seule, hors face de la structure) | — | — | EPS Power Management | — |
| eps.sep_timer_active | — | Minuterie de séparation active (0=non, 1=oui) | — | — | Sur demande | — |
| eps.sep_timer_remaining | s | Secondes restantes de la minuterie de séparation | — | — | Sur demande | — |
| eps.solar_array_drive_angle | ° | Angle d'entraînement du générateur solaire | — | — | EPS, EPS Power Management | — |
| eps.spacecraft_phase | — | Phase du satellite (0=pre-sep,1=sep-timer,2=init-pwr,3=bootloader,4=leop,5=commission,6=nominal) | — | — | Platform | — |
| eps.subsys_power_aocs | W | Consommation du sous-système AOCS | — | — | EPS Power Management | — |
| eps.subsys_power_eps | W | Consommation du sous-système EPS | — | — | EPS Power Management | — |
| eps.subsys_power_obdh | W | Consommation du sous-système OBDH | — | — | EPS Power Management | — |
| eps.subsys_power_payload | W | Consommation du sous-système charge utile | — | — | EPS Power Management | — |
| eps.subsys_power_tcs | W | Consommation du sous-système TCS | — | — | EPS Power Management | — |
| eps.subsys_power_ttc | W | Consommation du sous-système TTC | — | — | EPS Power Management | — |
| eps.sun_fraction | — | Fraction éclairée du disque solaire selon la source unique d'éclipse (0.0 = ombre, 1.0 = plein soleil ; entre les deux = pénombre). eps.eclipse_flag/eps.eclipse_active en sont la forme booléenne | — | — | EPS Power Management | — |
| eps.uv_flag | — | Indicateur de sous-tension | — | — | EPS | — |
| eps.wing_deploy_timer | s | Minuterie de déploiement des ailes solaires (compte à rebours, 0=terminé) | — | — | Sur demande | — |
| eps.wing_status | — | Masque d'état de déploiement des ailes solaires (bit0=+Y déployée, bit1=-Y déployée) | — | — | EPS, EPS Power Management | — |

### Contrôle d'attitude et d'orbite (SCAO)

**Tableau B.3** — Contrôle d'attitude et d'orbite (SCAO) : paramètres de télémesure

| Paramètre | Unité | Description | Jaune | Rouge | Paquet | Fiche |
|---|---|---|---|---|---|---|
| aocs.att_error | ° | — | −1 à 1 (contrôlée seulement lorsque aocs.pointing_limits_valid le permet) | −2 à 2 | AOCS | CTG-002 |
| aocs.att_q1 | — | Quaternion d'attitude q1 | — | — | AOCS | — |
| aocs.att_q2 | — | Quaternion d'attitude q2 | — | — | AOCS | — |
| aocs.att_q3 | — | Quaternion d'attitude q3 | — | — | AOCS | — |
| aocs.att_q4 | — | Quaternion d'attitude q4 | — | — | AOCS | — |
| aocs.attitude_source | — | Source d'attitude (0=ST,1=CSS,2=Gyro) | — | — | AOCS | — |
| aocs.commanded_mode | — | Mode opérationnel commandé en dernier par le sol. Chaque transitoire et chaque rétrogradation automatique résout son chemin de retour par rapport à ce mode | — | — | AOCS | — |
| aocs.control_err | ° | Angle d'erreur de commande/pointage angle(q_est, q_ref) | — | — | AOCS_DETERMINATION | — |
| aocs.control_err_arcsec | arcsec | Erreur de commande, voie haute résolution | — | — | AOCS_DETERMINATION | — |
| aocs.css_mx | — | Éclairement de la face -X (CSS) | — | — | AOCS | — |
| aocs.css_my | — | Éclairement de la face -Y (CSS) | — | — | AOCS | — |
| aocs.css_mz | — | Éclairement de la face -Z (CSS) | — | — | AOCS | — |
| aocs.css_px | — | Éclairement de la face +X (CSS) | — | — | AOCS | — |
| aocs.css_py | — | Éclairement de la face +Y (CSS) | — | — | AOCS | — |
| aocs.css_pz | — | Éclairement de la face +Z (CSS) | — | — | AOCS | — |
| aocs.css_sun_confidence | — | Confiance du pointage solaire CSS (0..1) | — | — | Sur demande | — |
| aocs.css_sun_x | — | Vecteur Soleil CSS X | — | — | AOCS | — |
| aocs.css_sun_y | — | Vecteur Soleil CSS Y | — | — | AOCS | — |
| aocs.css_sun_z | — | Vecteur Soleil CSS Z | — | — | AOCS | — |
| aocs.css_valid | — | Indicateur de validité du vecteur Soleil CSS | — | — | AOCS | — |
| aocs.desat_ineffective | — | 1 = la dernière désaturation a expiré sans converger (voir l'événement AOCS_DESAT_INEFFECTIVE) | — | — | AOCS | — |
| aocs.desat_inhibit | — | 1 = déchargements du moment cinétique inhibés (verrou opérateur, ou activé automatiquement pendant la prise de vue) | — | — | AOCS | — |
| aocs.est_innov_rej_count | — | Mesures ST rejetées depuis l'amorçage (seuil d'innovation) | — | — | AOCS_DETERMINATION | — |
| aocs.est_source | — | Masque des sources de l'estimateur : bit0 ST, bit1 CSS, bit2 MAG, bit3 gyro | — | — | AOCS_DETERMINATION | — |
| aocs.fine_degraded | — | 1 = FINE_POINT fonctionne sur un jeu dégradé de 3 roues (autorisé selon R3, spécifications de gigue/bande morte assouplies) | — | — | AOCS | — |
| aocs.fine_ready | — | Masque des préconditions d'entrée en FINE (0 = prêt) : bit0 ST<5 étoiles, bit1 <3 roues (une pyramide 3 sur 4 couvre encore R^3 et vole en FINE dégradé — voir aocs.fine_degraded ; deux roues ne suffisent pas), bit2 MEKF non convergé, bit3 vitesses élevées, bit4 moment cinétique >70 %, bit5 propagation seule, bit6 basculement non inactif depuis 60s | — | — | AOCS_DETERMINATION | — |
| aocs.geoloc_err_m | m | Altitude x erreur de pointage totale — erreur de géolocalisation au sol | — | — | AOCS_DETERMINATION | — |
| aocs.gps_alt | km | Altitude géodésique GPS (mesurée ; valide si gps_fix >= 2) | — | — | GPS_NAV | — |
| aocs.gps_ecef_x | m | Position GPS ECEF X (mesurée ; valide si gps_fix >= 2) | — | — | GPS_NAV | — |
| aocs.gps_ecef_y | m | Position GPS ECEF Y (mesurée ; valide si gps_fix >= 2) | — | — | GPS_NAV | — |
| aocs.gps_ecef_z | m | Position GPS ECEF Z (mesurée ; valide si gps_fix >= 2) | — | — | GPS_NAV | — |
| aocs.gps_fix | — | Type de solution GPS (0=aucune, 1=2D, 2=3D, 3=3D+vit.) | — | — | AOCS, GPS_NAV | — |
| aocs.gps_lat | ° | Latitude géodésique GPS (mesurée ; valide si gps_fix >= 2) | — | — | GPS_NAV | — |
| aocs.gps_lon | ° | Longitude géodésique GPS (mesurée ; valide si gps_fix >= 2) | — | — | GPS_NAV | — |
| aocs.gps_num_sats | — | Nombre de satellites GPS suivis | — | — | AOCS, GPS_NAV | — |
| aocs.gps_pdop | — | Dilution de précision en position (PDOP) GPS | 0 à 4 | 0 à 6 | AOCS, GPS_NAV | CTG-027 |
| aocs.gps_vel_x | m/s | Vitesse GPS ECEF X (mesurée ; valide si gps_fix = 3) | — | — | GPS_NAV | — |
| aocs.gps_vel_y | m/s | Vitesse GPS ECEF Y (mesurée ; valide si gps_fix = 3) | — | — | GPS_NAV | — |
| aocs.gps_vel_z | m/s | Vitesse GPS ECEF Z (mesurée ; valide si gps_fix = 3) | — | — | GPS_NAV | — |
| aocs.gyro_bias_resid | °/s | Amplitude du biais encore présent en sortie gyroscope après compensation à bord. C'est ce qui déclenche GYRO_BIAS_HIGH ; un étalonnage réussi le ramène à zéro même si le biais matériel persiste | — | — | AOCS | — |
| aocs.gyro_bias_x | °/s | Estimation du biais du gyroscope, axe X | — | — | AOCS | — |
| aocs.gyro_bias_y | °/s | Estimation du biais du gyroscope, axe Y | — | — | AOCS | — |
| aocs.gyro_bias_z | °/s | Estimation du biais du gyroscope, axe Z | — | — | AOCS | — |
| aocs.gyro_cal_bias_x | °/s | Biais estimé par le DERNIER étalonnage gyroscopique achevé, axe X satellite | — | — | AOCS_DETERMINATION | — |
| aocs.gyro_cal_bias_y | °/s | Biais estimé par le dernier étalonnage gyroscopique achevé, axe Y satellite | — | — | AOCS_DETERMINATION | — |
| aocs.gyro_cal_bias_z | °/s | Biais estimé par le dernier étalonnage gyroscopique achevé, axe Z satellite | — | — | AOCS_DETERMINATION | — |
| aocs.gyro_cal_comp_mag | °/s | Amplitude de la compensation de biais gyroscopique appliquée à bord. Non nulle après un étalonnage réussi ; le biais MATÉRIEL est inchangé — l'étalonnage compense le défaut, il ne le répare pas | — | — | AOCS_DETERMINATION | — |
| aocs.gyro_cal_progress | % | Avancement de l'étalonnage du biais gyroscopique sur l'arc de moyennage (0-100) | — | — | AOCS_DETERMINATION | — |
| aocs.gyro_cal_reject | — | Code d'échec du dernier refus ou abandon d'étalonnage gyroscopique (0 = aucun). 0x0A01 non alimenté, 0x0A02 un gyroscope éteint, 0x0A03 pas de référence senseur stellaire, 0x0A04 vitesse trop élevée, 0x0A05 déjà en cours, 0x0A06 préconditions perdues en cours d'exécution, 0x0A07 abandon sans exécution en cours | — | — | AOCS_DETERMINATION | — |
| aocs.gyro_cal_result | — | Résultat de la dernière tentative d'étalonnage gyroscopique : 0=jamais exécuté, 1=SUCCESS, 2=FAILED/ABORTED | — | — | AOCS_DETERMINATION | — |
| aocs.gyro_cal_state | — | État de l'étalonnage du biais gyroscopique : 0=IDLE, 1=RUNNING, 2=COMPLETE, 3=ABORTED | — | — | AOCS_DETERMINATION | — |
| aocs.gyro_enabled | — | Gyroscope activé (0=arrêt, 1=marche) | — | — | AOCS | — |
| aocs.gyro_saturated | — | 1 = au moins une voie gyroscopique est en butée de gamme de mesure (connaissance de la vitesse perdue sur cet axe) | — | — | AOCS | — |
| aocs.gyro_temp | °C | Température du bloc gyroscopique | 0 à 50 | −10 à 60 | AOCS | CTG-025 |
| aocs.gyro_units_mask | — | État d'alimentation de chaque gyroscope sous forme de masque : bit0 = gyroscope X, bit1 = Y, bit2 = Z. 0x07 = les trois en marche. Indique à l'opérateur QUEL gyroscope est éteint, ce que le compte aocs.gyro_units_on ne permet pas | — | — | AOCS | — |
| aocs.gyro_units_on | — | Nombre de gyroscopes alimentés (équipements S2. 0 = le MEKF n'a aucune référence de vitesse et se contente de CSS+MAG | — | — | AOCS | — |
| aocs.h_body_mag | N·m·s | /h_body/ | — | — | AOCS_DETERMINATION | — |
| aocs.h_body_nms | N·m·s | Norme du moment cinétique STOCKÉ en repère satellite /A.h_wheel/ — la grandeur qu'un déchargement magnétique retire réellement | — | — | AOCS | — |
| aocs.h_body_x | N·m·s | Moment cinétique VECTORIEL des roues en repère satellite X | — | — | AOCS_DETERMINATION | — |
| aocs.h_body_y | N·m·s | Moment cinétique vectoriel des roues Y | — | — | AOCS_DETERMINATION | — |
| aocs.h_body_z | N·m·s | Moment cinétique vectoriel des roues Z | — | — | AOCS_DETERMINATION | — |
| aocs.h_env_frac | % | Utilisation de l'enveloppe de moment cinétique (roue la plus chargée), surveillée par S12 pour la désaturation automatique | 0 à 70 | 0 à 90 | AOCS_DETERMINATION | CTG-007 |
| aocs.knowledge_err_3sig | arcsec | Erreur de connaissance d'attitude 3σ issue de √(trace P_att) — covariance MEKF | — | — | AOCS_DETERMINATION | — |
| aocs.mag_enabled | — | Magnétomètre valide/activé (0=arrêt, 1=valide) | — | — | AOCS | — |
| aocs.mag_field_total | nT | Norme du champ total mesuré par le magnétomètre | — | — | AOCS | — |
| aocs.mag_x | nT | Champ mesuré Bx en repère satellite (bruité, affecté par les pannes ; 0 si invalide — voir aocs.mag_enabled) | — | — | AOCS | — |
| aocs.mag_y | nT | Champ mesuré By en repère satellite | — | — | AOCS | — |
| aocs.mag_z | nT | Champ mesuré Bz en repère satellite | — | — | AOCS | — |
| aocs.mode | — | — | — | — | AOCS | — |
| aocs.mode_demoted | — | 1 = le satellite N'EST PAS dans son mode commandé (transitoire ou rétrogradation automatique en cours) | — | — | AOCS | — |
| aocs.momentum_saturation_pct | % | Moment cinétique total en pourcentage du maximum | — | — | AOCS | — |
| aocs.mtq_dipole_x | A·m² | Dipôle MTQ commandé X restent en rapport cyclique) | — | — | AOCS_DETERMINATION | — |
| aocs.mtq_dipole_y | A·m² | Dipôle MTQ commandé Y | — | — | AOCS_DETERMINATION | — |
| aocs.mtq_dipole_z | A·m² | Dipôle MTQ commandé Z | — | — | AOCS_DETERMINATION | — |
| aocs.mtq_enabled | — | Magnétocoupleur activé (0=arrêt, 1=marche) | — | — | AOCS | — |
| aocs.mtq_x_duty | % | Rapport cyclique magnétocoupleur X | — | — | AOCS | — |
| aocs.mtq_y_duty | % | Rapport cyclique magnétocoupleur Y | — | — | AOCS | — |
| aocs.mtq_z_duty | % | Rapport cyclique magnétocoupleur Z | — | — | AOCS | — |
| aocs.nadir_body_x | — | Vecteur unitaire nadir en repère satellite X (d'après l'attitude estimée) | — | — | AOCS_DETERMINATION | — |
| aocs.nadir_body_y | — | Vecteur unitaire nadir en repère satellite Y | — | — | AOCS_DETERMINATION | — |
| aocs.nadir_body_z | — | Vecteur unitaire nadir en repère satellite Z | — | — | AOCS_DETERMINATION | — |
| aocs.pointing_frame | — | 0=INERTIAL, 1=LVLH_NADIR, 2=TARGET_TRACK, 3=SUN | — | — | AOCS_DETERMINATION | — |
| aocs.pointing_limits_valid | — | Validité de la limite d'erreur d'attitude : 1 = maintien sur roues (NOMINAL, FINE_POINT, INERTIAL), les limites de aocs.att_error et sa surveillance S12 sont contrôlées ; 0 = non contrôlée (DETUMBLE, COARSE_SUN, SAFE, DESAT, SLEW) | — | — | AOCS | — |
| aocs.power_w | W | Consommation de la chaîne AOCS selon le mode (COARSE 4 / NOMINAL 9 / FINE 15 W) ; l'EPS impute la ligne aocs_wheels à partir de cette valeur | — | — | AOCS_DETERMINATION | — |
| aocs.q_est_1 | — | Quaternion estimé X (MEKF — ce que croit le logiciel de vol) | — | — | AOCS_DETERMINATION | — |
| aocs.q_est_2 | — | Quaternion estimé Y | — | — | AOCS_DETERMINATION | — |
| aocs.q_est_3 | — | Quaternion estimé Z | — | — | AOCS_DETERMINATION | — |
| aocs.q_est_4 | — | Quaternion estimé W (scalaire) | — | — | AOCS_DETERMINATION | — |
| aocs.q_ref_w | — | Quaternion de référence commandé W | — | — | AOCS_DETERMINATION | — |
| aocs.q_ref_x | — | Quaternion de référence commandé X | — | — | AOCS_DETERMINATION | — |
| aocs.q_ref_y | — | Quaternion de référence commandé Y | — | — | AOCS_DETERMINATION | — |
| aocs.q_ref_z | — | Quaternion de référence commandé Z | — | — | AOCS_DETERMINATION | — |
| aocs.rate_est_x | °/s | Vitesse angulaire estimée corrigée du biais X | — | — | AOCS_DETERMINATION | — |
| aocs.rate_est_y | °/s | Vitesse angulaire estimée corrigée du biais Y | — | — | AOCS_DETERMINATION | — |
| aocs.rate_est_z | °/s | Vitesse angulaire estimée corrigée du biais Z | — | — | AOCS_DETERMINATION | — |
| aocs.rate_pitch | °/s | Vitesse tangage | −0,5 à 0,5 | −2 à 2 | AOCS | CTG-002 |
| aocs.rate_roll | °/s | Vitesse roulis | −0,5 à 0,5 | −2 à 2 | AOCS | CTG-002 |
| aocs.rate_stability_3sig | °/s | Indicateur de gigue de l'erreur de vitesse angulaire sur les 60 dernières s | — | — | AOCS_DETERMINATION | — |
| aocs.rate_yaw | °/s | Vitesse lacet | −0,5 à 0,5 | −2 à 2 | AOCS | CTG-002 |
| aocs.rw1_current | A | Courant roue de réaction 1 | — | — | AOCS | — |
| aocs.rw1_enabled | — | Roue de réaction 1 activée | — | — | AOCS | — |
| aocs.rw1_speed | tr/min | Vitesse roue de réaction 1 | −5000 à 5000 | −5500 à 5500 | AOCS | CTG-007 |
| aocs.rw1_temp | °C | — | 0 à 60 | −5 à 70 | AOCS | CTG-007 |
| aocs.rw2_current | A | Courant roue de réaction 2 | — | — | AOCS | — |
| aocs.rw2_enabled | — | Roue de réaction 2 activée | — | — | AOCS | — |
| aocs.rw2_speed | tr/min | — | — | — | AOCS | — |
| aocs.rw2_temp | °C | — | — | — | AOCS | — |
| aocs.rw3_current | A | Courant roue de réaction 3 | — | — | AOCS | — |
| aocs.rw3_enabled | — | Roue de réaction 3 activée | — | — | AOCS | — |
| aocs.rw3_speed | tr/min | — | — | — | AOCS | — |
| aocs.rw3_temp | °C | — | — | — | AOCS | — |
| aocs.rw4_current | A | Courant roue de réaction 4 | — | — | AOCS | — |
| aocs.rw4_enabled | — | Roue de réaction 4 activée | — | — | AOCS | — |
| aocs.rw4_speed | tr/min | — | — | — | AOCS | — |
| aocs.rw4_temp | °C | — | — | — | AOCS | — |
| aocs.rw_cmd_sum | N·m | Diagnostic de somme des commandes RW | — | — | Sur demande | — |
| aocs.settle_time_s | s | Temps écoulé depuis le dernier changement de mode/cible jusqu'à l'entrée dans la tolérance | — | — | AOCS_DETERMINATION | — |
| aocs.slew_progress | % | Avancement du basculement (%) | — | — | AOCS | — |
| aocs.slew_state | — | État du basculement (0=IDLE, 1=SLEWING, 2=SETTLING, 3=COMPLETE) | — | — | Sur demande | — |
| aocs.slew_time_remaining | s | Temps restant du basculement en cours | — | — | AOCS | — |
| aocs.st1_num_stars | — | Nombre d'étoiles suivies par le senseur stellaire 1 | — | — | AOCS | — |
| aocs.st1_status | — | État du senseur stellaire 1 (0=arrêt,1=amorçage,2=poursuite,3=aveugle,4=défaillant) | — | — | AOCS | — |
| aocs.st2_num_stars | — | Nombre d'étoiles suivies par le senseur stellaire 2 | — | — | AOCS | — |
| aocs.st2_status | — | État du senseur stellaire 2 (0=arrêt,1=amorçage,2=poursuite,3=aveugle,4=défaillant) | — | — | AOCS | — |
| aocs.st_selected | — | Senseur stellaire sélectionné (1 ou 2) | — | — | AOCS | — |
| aocs.submode | — | Sous-mode AOCS | — | — | AOCS | — |
| aocs.sun_body_x | — | Vecteur Soleil repère satellite X (composite CSS) | — | — | Sur demande | — |
| aocs.sun_body_y | — | Vecteur Soleil repère satellite Y (composite CSS) | — | — | Sur demande | — |
| aocs.sun_body_z | — | Vecteur Soleil repère satellite Z (composite CSS) | — | — | Sur demande | — |
| aocs.time_in_mode | s | Temps passé dans le mode AOCS courant | — | — | AOCS | — |
| aocs.total_momentum | N·m·s | Moment cinétique total du système | 0 à 0,018 | 0 à 0,03 | AOCS | CTG-007 |
| aocs.total_pointing_err_3sig | ° | Somme quadratique (RSS) des erreurs de connaissance et de commande | — | — | AOCS_DETERMINATION | — |
| aocs.wheels_commissioned | — | Verrouillé à 1 dès que >=3 roues ont été activées simultanément ; remis à zéro par une mise hors tension de l'AOCS. Permet à la FDIR de distinguer une double panne de roue d'un bus non mis en service | — | — | AOCS | — |
| aocs.wheels_enabled | — | Nombre de roues de réaction activées | — | — | Sur demande | — |

### Contrôle thermique (TCS)

**Tableau B.4** — Contrôle thermique (TCS) : paramètres de télémesure

| Paramètre | Unité | Description | Jaune | Rouge | Paquet | Fiche |
|---|---|---|---|---|---|---|
| tcs.cooler_fpa | — | — | — | — | TCS | — |
| tcs.decontamination_active | — | Chauffage de décontamination actif (0=non, 1=oui) | — | — | TCS | — |
| tcs.fpa_cooler_floor_c | °C | Température FPA la plus froide que le refroidisseur peut tenir avec le puits thermique et la charge actuels | — | — | Sur demande | — |
| tcs.fpa_cooler_margin_k | K | Consigne FPA commandée moins plancher atteignable ; <= 0 signifie que la consigne est hors d'atteinte | — | — | Sur demande | — |
| tcs.fpa_limits_valid | — | Validité des limites du FPA : 1 = charge utile alimentée (mode >= 1) ou refroidisseur du FPA / décontamination en marche, les surveillances du FPA sont vérifiées ; 0 = non vérifiées (imageur non refroidi en survie) | — | — | TCS | — |
| tcs.htr_battery | — | — | — | — | TCS | — |
| tcs.htr_duty_battery | % | Rapport cyclique du réchauffeur batterie | — | — | TCS | — |
| tcs.htr_duty_obc | % | Rapport cyclique du réchauffeur OBC | — | — | TCS | — |
| tcs.htr_duty_thruster | % | Rapport cyclique du réchauffeur du lit catalytique du propulseur (Phase D : vrai réchauffeur de lit catalytique de 12 W) | — | — | Sur demande | — |
| tcs.htr_obc | — | — | — | — | TCS | — |
| tcs.htr_thruster | — | État du réchauffeur du réservoir d'iode (20 W, ligne prop. de l'EPS, S8 fonction 42) | — | — | Sur demande | — |
| tcs.htr_total_power | W | Puissance totale consommée par les réchauffeurs | 0 à 12,5 | 0 à 14 | TCS | CTG-004 |
| tcs.setpoint_bat | °C | Consigne du réchauffeur batterie | — | — | Sur demande | — |
| tcs.setpoint_obc | °C | Consigne du réchauffeur OBC | — | — | Sur demande | — |
| tcs.temp_battery | °C | — | 2 à 40 | 0 à 45 | TCS | CTG-004 |
| tcs.temp_fpa | °C | — | −22 à 14 (contrôlée seulement lorsque tcs.fpa_limits_valid le permet) | −25,5 à 17,5 | TCS | CTG-004 |
| tcs.temp_obc | °C | — | −10 à 60 | −20 à 70 | TCS | CTG-004 |
| tcs.temp_panel_mx | °C | — | — | — | TCS | — |
| tcs.temp_panel_mx_ilm | °C | Température du panneau -X (couplée à l'éclairement) | — | — | Sur demande | — |
| tcs.temp_panel_my | °C | — | — | — | TCS | — |
| tcs.temp_panel_my_ilm | °C | Température du panneau -Y (couplée à l'éclairement) | — | — | Sur demande | — |
| tcs.temp_panel_mz | °C | — | — | — | TCS | — |
| tcs.temp_panel_mz_ilm | °C | Température du panneau -Z (couplée à l'éclairement) | — | — | Sur demande | — |
| tcs.temp_panel_px | °C | — | — | — | TCS | — |
| tcs.temp_panel_px_ilm | °C | Température du panneau +X (couplée à l'éclairement) | — | — | Sur demande | — |
| tcs.temp_panel_py | °C | — | — | — | TCS | — |
| tcs.temp_panel_py_ilm | °C | Température du panneau +Y (couplée à l'éclairement) | — | — | Sur demande | — |
| tcs.temp_panel_pz | °C | — | — | — | TCS | — |
| tcs.temp_panel_pz_ilm | °C | Température du panneau +Z (couplée à l'éclairement) | — | — | Sur demande | — |
| tcs.temp_radiator_n | °C | Température radiateur nord (approximation du premier ordre à partir du panneau -Z) | — | — | Sur demande | — |
| tcs.temp_radiator_s | °C | Température radiateur sud (approximation du premier ordre à partir du panneau -Z) | — | — | Sur demande | — |
| tcs.temp_regulation_margin | °C | Marge minimale d'une zone régulée (batterie/OBC/FPA) par rapport à sa bande d'alarme ; négative = hors bande | — | — | Sur demande | — |
| tcs.temp_thruster | °C | Température du réservoir d'iode (verrouillage d'armement de la propulsion >= 80 C, limite 110 C) | — | — | Sur demande | — |
| tcs.thermal_gradient | °C | Gradient thermique (écart max-min de température entre toutes les zones) | — | — | TCS | — |

### Gestion de bord (OBDH)

**Tableau B.5** — Gestion de bord (OBDH) : paramètres de télémesure

| Paramètre | Unité | Description | Jaune | Rouge | Paquet | Fiche |
|---|---|---|---|---|---|---|
| obdh.active_bus | — | Bus CAN actif (0=A, 1=B) | — | — | Platform | — |
| obdh.active_obc | — | OBC actif (0=A, 1=B) | — | — | Platform, Beacon | — |
| obdh.alarm_buf_fill | % | Remplissage de la mémoire S15 n° 4 (Alarm_Store) — même valeur que TM[15,13] pour la mémoire 4 | 0 à 80 | 0 à 95 | Platform | CTG-016 |
| obdh.boot_count_a | — | Nombre total d'amorçages de l'OBC-A | — | — | Sur demande | — |
| obdh.boot_count_b | — | Nombre total d'amorçages de l'OBC-B | — | — | Sur demande | — |
| obdh.boot_state | — | État d'amorçage de l'application (0=BOOTLOADER inactif, 1=VERIFYING vérification CRC de l'image, 2=APPLICATION en cours d'exécution, 3=FAILED — le dernier amorçage a échoué au CRC) | — | — | Platform | — |
| obdh.boot_time_remaining_s | s | Secondes restantes de la fenêtre de vérification CRC de OBC_BOOT_APP (0 si aucun amorçage en cours) | — | — | Platform | — |
| obdh.bus_a_status | — | État du bus A (0=OK, 1=ERROR) | — | — | Platform | — |
| obdh.bus_b_status | — | État du bus B (0=OK, 1=ERROR) | — | — | Platform | — |
| obdh.can_bus_status | — | État du bus CAN (0=hors ligne, 1=nominal, 2=dégradé) | — | — | Sur demande | — |
| obdh.cpu_load | % | — | 0 à 85 | 0 à 98 | Platform | CTG-010 |
| obdh.event_buf_fill | % | Remplissage de la mémoire S15 n° 2 (Event_Store) — même valeur que TM[15,13] pour la mémoire 2 | 0 à 80 | 0 à 95 | Platform | CTG-016 |
| obdh.heap_usage | % | Utilisation de la mémoire du tas | 0 à 80 | 0 à 95 | Platform | CTG-010 |
| obdh.hktm_buf_fill | % | Remplissage de la mémoire S15 n° 1 (HK_Store) — même valeur que TM[15,13] pour la mémoire 1 | 0 à 80 | 0 à 95 | Platform | CTG-016 |
| obdh.last_reboot_cause | — | Cause du dernier redémarrage (0=aucune,1=commandé,2=chien de garde,3=mémoire,4=basculement) | — | — | Sur demande | — |
| obdh.last_tc_error_code | — | Code d'échec S1 de la dernière télécommande refusée (0=aucune depuis l'amorçage ; voir FAILURE_CODES) | — | — | Platform | — |
| obdh.mem_errors | — | Nombre d'erreurs mémoire (corrigibles + non corrigibles) | — | — | Platform | — |
| obdh.mmm_used | % | — | — | — | Platform | — |
| obdh.mode | — | — | — | — | Platform, Beacon | — |
| obdh.obc_b_status | — | État de l'OBC de secours (0=OFF, 1=STANDBY) | — | — | Platform | — |
| obdh.obc_time | s | Temps bord CUC (secondes depuis l'époque) | — | — | Platform | — |
| obdh.obc_time_fine | — | Fraction de seconde CUC bord, en unités de 1/65536 s (~15.26 us) | — | — | Platform | — |
| obdh.reboot_count | — | — | 0 à 2 | 0 à 5 | Platform, Beacon | CTG-011 |
| obdh.scrub_progress | % | Avancement du nettoyage mémoire | — | — | Platform | — |
| obdh.seu_count | — | Compteur d'aléas logiques (SEU) | 0 à 10 | 0 à 50 | Platform | CTG-016 |
| obdh.stack_usage | % | Utilisation de la mémoire de pile | 0 à 80 | 0 à 95 | Platform | CTG-010 |
| obdh.storage_fill | % | Occupation de la mémoire de masse (copie de obdh.mmm_used) — PAS un remplissage de mémoire S15 | — | — | Sur demande | — |
| obdh.sw_image | — | Image en cours d'exécution (0=chargeur d'amorçage, 1=applicative) | — | — | Platform, Beacon | — |
| obdh.sw_version | — | Version du logiciel | — | — | Sur demande | — |
| obdh.task_count | — | Nombre de tâches actives du système d'exploitation | — | — | Platform | — |
| obdh.tc_acc_count | — | — | — | — | Platform | — |
| obdh.tc_rej_count | — | — | — | — | Platform | — |
| obdh.tc_rx_count | — | — | — | — | Platform | — |
| obdh.temp | °C | — | — | — | Sur demande | — |
| obdh.time_ref | — | Référence de temps bord (0=NONE, 1=GROUND, 2=GPS, 3=HOLDOVER) | — | — | Platform | — |
| obdh.time_since_sync_s | s | Secondes bord écoulées depuis la dernière synchronisation temporelle réussie ; sature au lieu de reboucler. 4294967295 (0xFFFFFFFF) = jamais synchronisé | 0 à 43 200 | 0 à 86 400 | Platform | NOM-008 |
| obdh.tm_pkt_count | — | — | — | — | Platform | — |
| obdh.uptime | s | — | — | — | Platform | — |

### Télémesure, poursuite et télécommande (TT&C)

**Tableau B.6** — Télémesure, poursuite et télécommande (TT&C) : paramètres de télémesure

| Paramètre | Unité | Description | Jaune | Rouge | Paquet | Fiche |
|---|---|---|---|---|---|---|
| ttc.antenna_deployed | — | État de déploiement de l'antenne (0=repliée, 1=déployée) | — | — | TTC | — |
| ttc.antenna_deployment_ready | — | Antenne prête au déploiement (continuité pyro OK ; 0=défaut, 1=prête) | — | — | Sur demande | — |
| ttc.antenna_deployment_sensor | — | État du capteur de déploiement de l'antenne (0=inconnu, 1=repliée, 2=déployée, 3=partiel/bloquée) | — | — | TTC | — |
| ttc.beacon_dl_freq | MHz | Fréquence descendante de la balise UHF (segment amateur-satellite 435-438 MHz ; 437,5 MHz en vol) | — | — | Sur demande | — |
| ttc.beacon_mode | — | Mode balise actif (0=non, 1=oui) | — | — | TTC | — |
| ttc.beacon_tx_on | — | Émetteur de la balise UHF commandé en marche (TTC_BEACON_TX_ON/OFF, S8 funcs 97/98). 0=arrêt, 1=marche | — | — | Sur demande | — |
| ttc.beacon_tx_power | W | Puissance RF de sortie de la balise UHF (1,0 W = 30 dBm, valeur typique EnduroSat UHF Type II). 0 W lorsque l'émetteur de balise est commandé à l'arrêt | — | — | Sur demande | — |
| ttc.bit_sync | — | Synchronisation bit (0=non, 1=oui) | — | — | TTC | — |
| ttc.carrier_lock | — | Verrouillage de la porteuse (0=non, 1=oui) | — | — | TTC | — |
| ttc.cmd_auth_status | — | Authentification des commandes (0=désactivée, 1=activée, 2=verrouillée) | — | — | TTC | — |
| ttc.cmd_decode_timer | s | Minuterie du canal de commande dédié (compte à rebours de 15 min) | — | — | TTC | — |
| ttc.cmd_rx_count | — | Compteur total de commandes reçues | — | — | TTC | — |
| ttc.doppler_hz | Hz | Décalage Doppler en liaison descendante | — | — | TTC | — |
| ttc.downlink_mode | — | Mode DOWNLINK / vidage charge utile (TTC_SET_DOWNLINK_MODE). 0=arrêt, 1=marche. C'est l'autorisation de mode du palier HIGH | 0 à 1 | 0 à 1 | TTC | CTG-003 |
| ttc.eirp_dbw | dBW | PIRE bande S instantanée à la puissance PA COMMANDÉE = eirp_dbw + 10*log10(P/pa_ref_power_w). Baisse de 3,01 dB en LOW et monte de 3,98 dB en HIGH — preuve que TTC_SET_TX_POWER agit sur la liaison et pas seulement sur la télémesure ttc.tx_fwd_power | — | — | Sur demande | — |
| ttc.frame_sync | — | Synchronisation trame (0=non, 1=oui) | — | — | TTC | — |
| ttc.link_status | — | — | — | — | TTC | — |
| ttc.mode | — | — | — | — | TTC | — |
| ttc.modulation_mode | — | Schéma de modulation (0=BPSK, 1=QPSK, 2=8PSK, 3=OQPSK) | — | — | Sur demande | — |
| ttc.pa_on | — | État du PA (0=arrêt, 1=marche) | — | — | TTC, Beacon | — |
| ttc.pa_temp | °C | Température de l'amplificateur de puissance | 0 à 55 | −10 à 65 | TTC | CTG-004 |
| ttc.ranging_status | — | Mesure de distance active (0=non, 1=oui) | — | — | TTC | — |
| ttc.time_since_last_tc | s | Minuterie de perte de commande bord : secondes écoulées depuis la dernière télécommande acceptée par l'OBC (remise à zéro à chaque acceptation de la TC). À chaque cmd_loss_switch_timeout_s (24 h, 48 h, …), l'événement CMD_LOSS_TIMEOUT est émis et la règle règle d'événement-action 4003 bascule sur l'autre transpondeur (FDIR TTC-01) | — | — | Sur demande | — |
| ttc.tm_data_rate | bit/s | Débit d'information TM actif (SAFE 1000 / LOW 16000 / HIGH 128000) | 16 000 à 128 000 | 900 à 130 000 | TTC | CTG-003 |
| ttc.tm_symbol_rate | Bd | Débit symbole émis = débit binaire actif / bits par symbole. 16 kBd en LOW (BPSK), 64 kBd en HIGH (QPSK) — le changement de palier est visible à la radio | 16 000 à 64 000 | 900 à 65 000 | TTC | CTG-003 |
| ttc.tm_tier | — | Indice du palier de débit TM ACTIF (0=SAFE 1 kbps, 1=LOW 16 kbps, 2=HIGH 128 kbps) — ce qui est émis actuellement, après les autorisations | 1 à 2 | −1 à 2,5 | TTC | CTG-003 |
| ttc.tm_tier_cmd | — | Indice du palier de débit TM COMMANDÉ (TTC_SET_DATA_RATE). Diffère de ttc.tm_tier dès qu'une autorisation rétrograde le palier actif | 1 à 2 | −1 à 2,5 | TTC | CTG-003 |
| ttc.total_bytes_rx | octet | Total d'octets reçus pendant ce passage | — | — | TTC | — |
| ttc.total_bytes_tx | octet | Total d'octets émis pendant ce passage | — | — | TTC | — |
| ttc.tx_active | — | Liaison descendante principale en bande S en émission (0=inhibée, 1=en émission). ET logique de : PA en marche et hors arrêt thermique, transpondeur vivant, ligne ttc_tx de l'EPS alimentée, station en visibilité. C'est l'autorisation de chaque paquet TM sauf le SID 11 de la balise UHF | — | — | TTC | — |
| ttc.tx_fwd_power | dBm | Puissance d'émission incidente | — | — | TTC | — |
| ttc.tx_gate_status | — | Détail des autorisations de liaison descendante, bit à 1 = permissif : bit0 PA en marche, bit1 ligne ttc_tx de l'EPS alimentée, bit2 station en visibilité, bit3 bande S en émission, bit4 émission balise UHF commandée, bit5 balise UHF en émission, bit6 antenne bande S déployée, bit7 MODE balise inactif. 0xDF = émission normale | — | — | Sur demande | — |
| ttc.xpdr_temp | °C | — | — | — | TTC | — |

### Charge utile

**Tableau B.7** — Charge utile : paramètres de télémesure

| Paramètre | Unité | Description | Jaune | Rouge | Paquet | Fiche |
|---|---|---|---|---|---|---|
| payload.active_bands | — | Nombre de bandes spectrales actives | — | — | Sur demande | — |
| payload.att_error_deg | ° | Erreur d'attitude utilisée pour le calcul de qualité | — | — | Sur demande | — |
| payload.band_enable_mask | — | Masque d'activation des bandes spectrales (bits 0-3 : bleu/vert/rouge/nir) | — | — | Sur demande | — |
| payload.bias_frame_cnt | — | Trames de champ plat/biais acquises lors de l'étalonnage en cours/dernier étalonnage | — | — | Sur demande | — |
| payload.cal_abort_reason | — | Raison de l'arrêt du dernier étalonnage (0=aucune/terminé, 1=détecteur non alimenté, 2=obturateur déplacé, 3=état de la lampe modifié, 4=FPA sorti de sa bande, 5=abandon opérateur) | — | — | Payload | — |
| payload.cal_flag | — | Indicateur d'étalonnage actif (copie de payload.calibration_active) | — | — | Sur demande | — |
| payload.cal_lamp_on | — | État de la lampe d'étalonnage (0=éteinte, 1=allumée) | — | — | Payload | — |
| payload.cal_mode | — | Ensemble de phases d'étalonnage demandé (0=DARK, 1=FLAT, 2=BOTH) | — | — | Payload | — |
| payload.cal_valid_mask | — | Bandes disposant à la fois d'un coefficient de biais ET de gain (bits 0-3 bleu/vert/rouge/nir ; 0x0F = entièrement étalonné) | — | — | Payload | — |
| payload.calibration_active | — | Étalonnage actif (0=non, 1=oui) | — | — | Payload | — |
| payload.calibration_progress | % | Avancement de l'étalonnage (%) | — | — | Payload | — |
| payload.checksum_errors | — | — | — | — | Payload | — |
| payload.compression_algo | — | Algorithme de compression (0=aucun, 1=CCSDS-121, 2=CCSDS-122, 3=CCSDS-123) | — | — | Sur demande | — |
| payload.compression_ratio | — | Taux de compression des images | — | — | Payload | — |
| payload.cooler_floor_c | °C | Température FPA la plus froide que le refroidisseur peut tenir avec le puits thermique et la charge actuels | — | — | Payload | — |
| payload.cooler_margin_k | K | Consigne commandée moins plancher atteignable ; <= 0 signifie que la consigne est hors d'atteinte | — | — | Payload | — |
| payload.cooler_pwr | W | — | — | — | Payload | — |
| payload.dark_frame_cnt | — | Trames d'obscurité acquises lors de l'étalonnage en cours/dernier étalonnage | — | — | Sur demande | — |
| payload.detector_temp | °C | Température du détecteur CCD/CMOS | −22 à 14 (contrôlée seulement lorsque tcs.fpa_limits_valid le permet) | −25,5 à 17,5 | Payload | CTG-006 |
| payload.duty_cycle_pct | % | Rapport cyclique de prise de vue | — | — | Sur demande | — |
| payload.filter_pos | — | Position de la roue à filtres (0=CLEAR, 1=ND2, 2=DIFFUSER, 3=DARK) | — | — | Sur demande | — |
| payload.fpa_ready | — | Température FPA dans la plage (0=non, 1=oui) | — | — | Payload | — |
| payload.fpa_setpoint | °C | Consigne de régulation du refroidisseur FPA (relecture de PAYLOAD_COOLER_SETPOINT) | — | — | Sur demande | — |
| payload.fpa_temp | °C | — | −22,5 à 13,5 (contrôlée seulement lorsque tcs.fpa_limits_valid le permet) | −26 à 17 | Payload | CTG-006 |
| payload.gain_code | × | Gain du détecteur (relecture de PAYLOAD_SET_GAIN) | — | — | Sur demande | — |
| payload.gsd_m | m | Distance d'échantillonnage au sol (33,4 m à 513 km = h * pas / focale ; fauchée / 8192 px) | — | — | Sur demande | — |
| payload.image_count | — | — | — | — | Payload | — |
| payload.imager_temp | °C | Température de l'électronique de l'imageur | — | — | Payload | — |
| payload.int_time_blue | ms | Temps d'intégration bande bleue | — | — | Sur demande | — |
| payload.int_time_green | ms | Temps d'intégration bande verte | — | — | Sur demande | — |
| payload.int_time_nir | ms | Temps d'intégration bande NIR | — | — | Sur demande | — |
| payload.int_time_red | ms | Temps d'intégration bande rouge | — | — | Sur demande | — |
| payload.integration_ms | ms | Réglage du temps d'intégration (moyenne des 4 bandes ; relecture de PAYLOAD_SET_INTEGRATION_TIME) | — | — | Sur demande | — |
| payload.integration_time | ms | Temps d'intégration du détecteur | — | — | Sur demande | — |
| payload.integration_time_ms | ms | Temps d'intégration du détecteur (moyenne de toutes les bandes) | — | — | Payload | — |
| payload.last_calibration_time | s | Horodatage de la fin du dernier étalonnage | — | — | Payload | — |
| payload.last_scene_id | — | Identifiant de la dernière scène acquise | — | — | Payload | — |
| payload.mem_segments_bad | — | Nombre de segments mémoire défectueux | — | — | Payload | — |
| payload.mem_total_mb | Mo | Mémoire totale de la charge utile | — | — | Payload | — |
| payload.mem_used_mb | Mo | Mémoire utilisée de la charge utile | — | — | Payload | — |
| payload.mode | — | — | — | — | Payload | — |
| payload.product_count | — | Nombre de produits image au catalogue | — | — | Payload | — |
| payload.product_mb | Mo | Volume occupé par les produits image CATALOGUÉS (distinct de mem_used_mb, qui inclut le remplissage préexistant de la mémoire) | — | — | Payload | — |
| payload.readout_active | — | 1 pendant la lecture d'une bande commandée (la prise de vue ne produit plus de données d'elle-même) | — | — | Payload | — |
| payload.scene_entropy | — | Estimation de l'entropie de scène pour la compression | — | — | Sur demande | — |
| payload.scene_id | — | Identifiant de scène courant (relecture de PAYLOAD_SET_SCENE ; PAYLOAD_CAPTURE l'écrase) | — | — | Sur demande | — |
| payload.shutter_pos | — | Position de l'obturateur (0=fermé, 1=ouvert) | — | — | Sur demande | — |
| payload.store_used | % | — | — | — | Payload | — |
| payload.swath_width_km | km | Largeur de fauchée au sol (~273 km à l'altitude moyenne de 513 km ; 2*h*tan(FOV/2), FOV 29.856 deg d'après l'optique) | — | — | Sur demande | — |
| payload.transfer_active | — | Transfert S13 actif (0=non, 1=oui) | — | — | Payload | — |
| payload.transfer_progress | % | Avancement du transfert S13 (%) | — | — | Payload | — |

### Propulsion

**Tableau B.8** — Propulsion : paramètres de télémesure

| Paramètre | Unité | Description | Jaune | Rouge | Paquet | Fiche |
|---|---|---|---|---|---|---|
| prop.abort_reason | — | Dernière interruption : 0=none, 1=att_err, 2=low_flow (réservoir froid / iode épuisé), 3=reservoir_overtemp, 4=low_SoC/shed, 5=eclipse, 6=ground, 7=timeout, 8=beam_fault (court-circuit de grilles / neutraliseur) | — | — | PROP | — |
| prop.arm_inhibit_mask | — | Masque des verrouillages bloquant l'armement : b0 réservoir froid, b1 réservoir chaud, b2 iode, b3 mode AOCS, b4 erreur d'attitude, b5 SoC, b6 phase, b7 éclipse, b8 neutraliseur, b9 inhibition verrouillée, b10 aucune poussée chargée | — | — | PROP | — |
| prop.beam_current | mA | Courant du faisceau d'ions (environ 12 mA en poussée N1 ; 0 sinon) | — | — | PROP | — |
| prop.burn_count | — | Nombre de poussées terminées ou interrompues | — | — | PROP | — |
| prop.burn_dv_achieved | m/s | Delta-V obtenu, dernier arc (recoupement avec la restitution d'orbite après poussée) | — | — | PROP | — |
| prop.burn_dv_cmd | m/s | Delta-V commandé de l'arc | — | — | PROP | — |
| prop.burn_status | — | État de la poussée : 0=inactif, 1=armé, 2=allumage/poussée, 3=terminé, 4=interrompu | — | — | PROP | — |
| prop.burn_time_cmd | s | Durée de poussée prévue de l'arc chargé (hors allumage de 60 s) | — | — | PROP | — |
| prop.burn_time_elapsed | s | Durée de poussée écoulée de l'arc en cours | — | — | PROP | — |
| prop.dv_accum | m/s | Delta-V cumulé sur la durée de vie (NOM-013 « dv vs plan ») | — | — | PROP | — |
| prop.dv_remaining | m/s | Delta-V restant selon Tsiolkovski sur l'iode utilisable (enveloppe utilisable de CTG-028) | 40 à 400 | 10 à 400 | PROP | CTG-028 |
| prop.grid_voltage | V | Haute tension de la grille écran (1100 V en poussée ; 0 sinon) | — | — | PROP | — |
| prop.isp_est | s | Impulsion spécifique au débit asservi (1165 s de dimensionnement ; baisse avec la dégradation de la poussée) | 900 à 3000 | 600 à 3000 | PROP | CTG-028 |
| prop.neut_a_state | — | Neutraliseur A : 0=arrêt, 1=émission, 2=en panne | — | — | PROP | — |
| prop.neut_b_state | — | Neutraliseur B : 0=arrêt, 1=émission, 2=en panne | — | — | PROP | — |
| prop.neut_select | — | Neutraliseur sélectionné pour le prochain allumage : 0=A, 1=B | — | — | PROP | — |
| prop.power_draw | W | Consommation instantanée de la propulsion (PPU 2 W en attente, 35 W à l'allumage, 60 W en poussée, + 20 W de réchauffeur du réservoir) — la ligne prop. de l'EPS l'impute | — | — | Sur demande | — |
| prop.propellant_mass | g | Iode restant (378 g en début de vie ; résidu inutilisable de 19 g) | 40 à 379 | 19 à 379 | PROP | CTG-028 |
| prop.propellant_pct | % | Iode restant, en pourcentage du chargement | — | — | PROP | — |
| prop.reservoir_vapour | kPa | Pression de vapeur d'iode dans le réservoir, déduite de sa température (environ 2 kPa à 80 C, 6 kPa à 100 C) | — | — | PROP | — |
| prop.sc_mass | kg | Masse du satellite m_sèche + m_iode (12,378 en début de vie -> 12,019 au résidu) | — | — | PROP | — |
| prop.state | — | État de la propulsion : 0=SAFED, 1=ARMED, 2=FIRING, 3=INHIBIT, 4=IGNITION | — | — | PROP | — |
| prop.tank_temp | °C | Température du réservoir d'iode (copie de tcs.temp_thruster ; armement >= 80 C, limite 110 C) | −20 à 105 | −30 à 110 | PROP | CTG-028 |
| prop.thrust_est | mN | Poussée sur laquelle la PPU s'asservit dans le mode sélectionné, dégradation comprise (N1 0,80, LOW 0,35 mN) ; poussée physique uniquement en FIRING | — | — | PROP | — |
| prop.total_on_time | s | Durée cumulée de faisceau (durée de vie nominale environ 1500 h) | — | — | PROP | — |

### État au niveau du satellite

**Tableau B.9** — État au niveau du satellite : paramètres de télémesure

| Paramètre | Unité | Description | Jaune | Rouge | Paquet | Fiche |
|---|---|---|---|---|---|---|
| sat.mode | — | Mode satellite dérivé — identique à sc_mode (0=SAFE, 1=NOMINAL, 2=SCIENCE, 3=EMERGENCY) | — | — | Sur demande | — |

### État FDIR

**Tableau B.10** — État FDIR : paramètres de télémesure

| Paramètre | Unité | Description | Jaune | Rouge | Paquet | Fiche |
|---|---|---|---|---|---|---|
| fdir.active_alarms | — | Nombre d'alarmes actives | — | — | Platform | — |
| fdir.critical_alarms | — | Nombre d'alarmes critiques | — | — | Platform | — |
| fdir.high_alarms | — | Nombre d'alarmes de gravité élevée | — | — | Platform | — |
| fdir.level | — | Niveau d'alerte FDIR (0=nominal, 1=attention, 2=avertissement, 3=critique) | — | — | Platform | — |

## B.2 Grandeurs calculées au sol

Ces valeurs ne sont pas mesurées à bord. Le sol les calcule à partir de la télémesure reçue, de la prévision d'orbite, du récepteur de la station ou de l'exécuteur de procédures, et les affiche à côté de la télémesure. Elles peuvent faire l'objet d'un contrôle de limites au sol, mais aucune surveillance ni aucune règle de bord ne peut les utiliser.

**Tableau B.11** — Grandeurs calculées au sol

| Grandeur | Unité | Description | Jaune | Rouge |
|---|---|---|---|---|
| aocs.solar_beta | ° | Angle bêta solaire | — | — |
| aocs.time_to_mom_70pct | s | Temps avant que aocs.momentum_saturation_pct atteigne 70 % (seuil bit 4 de fine_ready / planification de désaturation) à la pente archivée actuelle | — | — |
| contact.current_gs | — | Indice de la station sol courante (sol : propagation d'orbite par rapport à la liste des stations) | — | — |
| contact.in_contact | — | En contact actuellement (sol : élévation au-dessus du masque de la station) | — | — |
| contact.time_to_aos | s | Temps avant acquisition du signal (sol : prochaine fenêtre de visibilité) | — | — |
| eps.soc_at_eclipse_exit_pred | % | SoC batterie prévu en sortie d'éclipse (sol : pente du SoC archivé projetée sur time_to_eclipse_exit ; valide uniquement en éclipse) | — | — |
| eps.time_to_soc_yellow | s | Temps avant que eps.bat_soc franchisse sa limite jaune basse de sol à la pente archivée actuelle (valide uniquement en baisse) | — | — |
| obdh.time_offset_ms | ms | Décalage mesuré horloge bord moins horloge sol (CUC satellite vs temps simulé), en millisecondes | — | — |
| obdh.time_to_buf_full | s | Temps minimal avant qu'une mémoire OBDH (remplissage tampon HK/événements/alarmes) atteigne 100 % à la pente archivée actuelle | — | — |
| proc.current_step | — | Numéro de l'étape de procédure en cours | — | — |
| proc.progress | % | Avancement de l'exécution de la procédure | — | — |
| proc.state | — | État de la procédure (0=inactive, 1=en cours, 2=en pause, 3=terminée, 4=abandonnée) | — | — |
| proc.total_steps | — | Nombre total d'étapes de la procédure | — | — |
| prop.reservoir_ready_eta | s | Temps restant avant que la température du réservoir d'iode atteigne interlocks.reservoir_min_c à la pente de chauffe archivée actuelle | — | — |
| prop.sma_km | km | Demi-grand axe issu du jeu d'éléments actif (après poussée) | — | — |
| ttc.active_gs | — | Station sol active : indice (base 1) dans la liste des stations, 0 = hors contact | — | — |
| ttc.agc_level | dB | Niveau de commande automatique de gain (CAG) | — | — |
| ttc.beacon_active | — | Balise UHF effectivement en émission vers une station (commandée en marche ET en contact ET liaison bouclée). Indépendant de ttc.tx_active par construction — cette indépendance est la raison d'être de la balise comme second équipement | — | — |
| ttc.beacon_link_margin | dB | Marge de liaison de la balise UHF par rapport à son PROPRE bilan : 437,5 MHz, 1 W dans un dipôle de 0 dBi, 1 kbps, conv+RS, vers une station Yagi à -8 dB/K. Typiquement ~27 dB — à comparer aux ~46 dB du palier LOW en bande S, et à expliquer | — | — |
| ttc.ber | — | Taux d'erreur binaire (échelle log10, p. ex. -6 = 1e-6) | — | — |
| ttc.contact_elevation | ° | — | — | — |
| ttc.eb_n0 | dB | Énergie par bit sur densité de bruit (Eb/N0) | — | — |
| ttc.link_margin | dB | Marge de la liaison descendante par rapport au bilan de liaison sol | — | — |
| ttc.pass_data_capacity_bytes | octets | Capacité de liaison descendante du reste du passage courant (en contact) ou du prochain passage prévu : débit du palier TM actif x durée du passage en secondes — entrée TC5 | — | — |
| ttc.pass_fit_ratio | rapport | Verdict G3 en un nombre : octets en attente de liaison descendante / pass_data_capacity_bytes. >1.0 = ne tiendra PAS dans le passage au palier actif | — | — |
| ttc.range_km | km | — | — | — |
| ttc.range_rate | m/s | Vitesse radiale par rapport à la station sol | — | — |
| ttc.rssi | dBm | Niveau du signal descendant à l'antenne sol | — | — |

## B.3 Paquets de servitude

La télémesure de servitude périodique est regroupée dans les paquets ci-dessous (service PUS 3). L'intervalle est la période de génération par défaut ; le sol peut la modifier, et le débit de la liaison descendante détermine la part qui parvient au sol pendant un passage.

**Tableau B.12** — Paquets de servitude

| Paquet | Intervalle par défaut | Paramètres |
|---|---|---|
| EPS | 1 s | 52 |
| EPS Power Management | 8 s | 15 |
| AOCS | 4 s | 76 |
| TCS | 60 s | 18 |
| Platform | 8 s | 36 |
| Payload | 8 s | 29 |
| TTC | 8 s | 25 |
| AOCS_DETERMINATION | 4 s | 42 |
| PROP | 8 s | 24 |
| Beacon | 30 s | 7 |
| GPS_NAV | 8 s | 12 |

## B.4 Événements

Les événements sont rapportés par le service PUS 5 avec l'une de quatre gravités : information, puis faible, moyenne ou élevée. Un événement de gravité élevée déclenche une alarme au sol. Les événements sont aussi les déclencheurs de nombreuses règles d'événement-action (B.6).

**Tableau B.13** — Événements

| Événement | Sous-système | Gravité | Signification | Fiche |
|---|---|---|---|---|
| AOS | Orbite | Info | Acquisition du signal | — |
| LOS | Orbite | Info | Perte du signal | — |
| ECLIPSE_ENTRY | Orbite | Info | Entrée en éclipse | — |
| ECLIPSE_EXIT | Orbite | Info | Sortie d'éclipse (entrée en éclairement) | — |
| EPS_MODE_CHANGE | EPS | Moyenne | Transition de mode EPS | — |
| BATTERY_SOC_WARNING | EPS | Moyenne | SoC batterie sous 20 % | — |
| BATTERY_SOC_CRITICAL | EPS | Élevée | SoC batterie sous 10 % | CTG-001 |
| BUS_UNDERVOLTAGE_WARNING | EPS | Moyenne | Tension bus sous 28,4V (sous-tension du bus ; début du délestage) | — |
| BUS_UNDERVOLTAGE_CRITICAL | EPS | Élevée | Tension bus sous 27,7V (seuil du mode survie EPS) | CTG-001 |
| BUS_OVERCURRENT | EPS | Élevée | Courant bus au-delà de la limite nominale | CTG-012 |
| LOAD_SHED_STAGE_1 | EPS | Moyenne | Délestage niveau 1 activé | — |
| LOAD_SHED_STAGE_2 | EPS | Moyenne | Délestage niveau 2 activé | — |
| LOAD_SHED_STAGE_3 | EPS | Élevée | Délestage niveau 3 activé | CTG-023 |
| BATTERY_OVERTEMP | EPS | Moyenne | Température batterie au-delà de 45C | — |
| BATTERY_UNDERTEMP | EPS | Faible | Température batterie sous -5C | — |
| SOLAR_ARRAY_DEGRADED | EPS | Faible | Production du générateur solaire inférieure à l'attendu | — |
| ECLIPSE_ENTRY_EPS | EPS | Info | Entrée en éclipse - puissance solaire à zéro | — |
| ECLIPSE_EXIT_EPS | EPS | Info | Sortie d'éclipse - puissance solaire rétablie | — |
| CHARGE_COMPLETE | EPS | Info | Batterie à 100 % de SoC | — |
| PDU_OVERCURRENT | EPS | Élevée | Disjonction sur surintensité d'une ligne d'alimentation | CTG-012 |
| POWER_LINE_SWITCHED | EPS | Info | Changement d'état d'une ligne d'alimentation | — |
| EPS_SAFE_MODE_ENTRY | EPS | Moyenne | EPS passé en mode survie/contingence | CTG-005 |
| WING_PY_DEPLOYED | EPS | Info | Aile solaire +Y déployée avec succès | — |
| WING_MY_DEPLOYED | EPS | Info | Aile solaire -Y déployée avec succès | — |
| LOAD_SHED_ACTIVATED | EPS | Moyenne | Niveau de délestage activé | — |
| LOAD_SHED_DEACTIVATED | EPS | Info | Niveau de délestage désactivé | — |
| AOCS_MODE_CHANGE | AOCS | Faible | Transition de mode AOCS | — |
| RW_OVERSPEED | AOCS | Moyenne | Roue de réaction au-delà du seuil de vitesse (5000 RPM) | CTG-007 |
| RW_BEARING_DEGRADED | AOCS | Moyenne | Santé du roulement de roue de réaction < 50 % | — |
| ST_BLIND | AOCS | Moyenne | Senseur stellaire décroché (ébloui par le Soleil) | CTG-008 |
| ST_RECOVERY | AOCS | Info | Senseur stellaire raccroché | — |
| MOMENTUM_SATURATION | AOCS | Moyenne | Moment cinétique des roues de réaction > 90 % du maximum | CTG-007 |
| ATTITUDE_ERROR_HIGH | AOCS | Moyenne | Erreur de pointage au-delà du seuil | CTG-002 |
| DESATURATION_START | AOCS | Info | Séquence de désaturation des roues lancée | — |
| DESATURATION_COMPLETE | AOCS | Info | Séquence de désaturation des roues terminée | — |
| GPS_LOCK_LOST | AOCS | Moyenne | Accrochage GPS perdu (solution dégradée ou absente) | CTG-027 |
| GPS_LOCK_ACQUIRED | AOCS | Info | Accrochage GPS obtenu (solution 3D+) | — |
| GYRO_BIAS_HIGH | AOCS | Faible | Dérive du biais gyroscopique au-delà du seuil | — |
| CSS_DEGRADED | AOCS | Moyenne | Défaillance de plusieurs têtes du senseur solaire grossier (CSS) | — |
| AOCS_FAST_LOOP_BYPASSED | AOCS | Faible | Boucle rapide d'attitude AOCS contournée/rétablie (mode de fidélité séculaire au-delà d'une accélération du temps de 60x) | — |
| AOCS_DESAT_INEFFECTIVE | AOCS | Moyenne | Désaturation expirée sans convergence : le déchargement n'a pas pu retirer le moment cinétique stocké dans desaturation.timeout_s. L'AOCS revient au mode antérieur à la désaturation au lieu de rester en DESAT | — |
| AOCS_MODE_RESTORED | AOCS | Info | L'AOCS est revenu au mode commandé par le sol (aocs.commanded_mode) après un transitoire ou une rétrogradation automatique | — |
| AOCS_GYRO_CAL_START | AOCS | Info | Étalonnage du biais gyroscopique lancé. Le texte auxiliaire indique la durée de moyennage commandée ; l'avancement est aocs.gyro_cal_progress et l'état aocs.gyro_cal_state | — |
| AOCS_GYRO_CAL_COMPLETE | AOCS | Info | Étalonnage du biais gyroscopique terminé. Le texte auxiliaire indique le biais estimé par axe (aussi aocs.gyro_cal_bias_x/y/z ; l'estimation est appliquée comme compensation à bord, si bien que le biais résiduel en sortie gyroscope tombe à zéro alors que le défaut matériel lui-même reste intact | — |
| AOCS_GYRO_CAL_ABORT | AOCS | Moyenne | Étalonnage du biais gyroscopique abandonné avant la fin — une précondition a été perdue (senseur stellaire décroché, gyroscope éteint, vitesse angulaire au-delà de la limite) ou l'opérateur l'a abandonné. Code de raison dans aocs.gyro_cal_reject | — |
| SAFE_MODE_ENTRY | AOCS | Moyenne | Passage en mode survie commandé | — |
| SAFE_MODE_EXIT | AOCS | Info | Sortie du mode survie commandée | — |
| TCS_OVERTEMP_WARNING | TCS | Moyenne | Température de zone thermique au-dessus du seuil d'avertissement | — |
| TCS_OVERTEMP_ALARM | TCS | Élevée | Température de zone thermique au-dessus du seuil d'alarme | — |
| TCS_UNDERTEMP_WARNING | TCS | Moyenne | Température de zone thermique sous le seuil d'avertissement | — |
| TCS_UNDERTEMP_ALARM | TCS | Élevée | Température de zone thermique sous le seuil d'alarme | — |
| HEATER_ON | TCS | Info | Réchauffeur activé | — |
| HEATER_OFF | TCS | Info | Réchauffeur désactivé | — |
| HEATER_STUCK_ON | TCS | Élevée | Panne de réchauffeur, arrêt impossible | — |
| HEATER_STUCK_OFF | TCS | Élevée | Panne de réchauffeur, mise en marche impossible | — |
| TCS_MODE_CHANGE | TCS | Faible | Transition de mode TCS (p. ex. décontamination) | — |
| THERMAL_RUNAWAY | TCS | Élevée | Vitesse de variation de température au-delà du seuil | — |
| FPA_THERMAL_READY | TCS | Info | Température FPA dans la plage opérationnelle | — |
| FPA_THERMAL_NOT_READY | TCS | Moyenne | Température FPA sortie de la plage opérationnelle | — |
| SEPARATION_TIMER_EXPIRED | OBDH | Moyenne | Minuterie de séparation échue — mise sous tension initiale (phase 1 -> 2) | — |
| OBC_BOOTLOADER_STARTED | OBDH | Moyenne | Chargeur d'amorçage OBC démarré — mode balise (phase 2 -> 3) | — |
| OBC_APPLICATION_BOOTED | OBDH | Moyenne | Logiciel applicatif OBC amorcé — début de la LEOP (phase 3 -> 4) | — |
| OBC_REVERTED_TO_BOOTLOADER | OBDH | Élevée | Redémarrage OBC détecté — retour en mode chargeur d'amorçage/balise | — |
| MISSION_PHASE_CHANGED | OBDH | Moyenne | Phase de mission déclarée par télécommande sol (SYS_SET_MISSION_PHASE) — indique les phases de départ et d'arrivée | — |
| HK_ENABLE_SET_RESET | OBDH | Élevée | L'ensemble des HK activées à bord a été réinitialisé en bloc par un amorçage ou une entrée dans le chargeur d'amorçage, et non par TC[3,5]/TC[3,6] — indique les paquets HK désactivés et pourquoi. Ces SID cessent d'alimenter la HK périodique et la mémoire HK S15 jusqu'au renvoi de HK_ENABLE. | — |
| OBDH_MODE_CHANGE | OBDH | Moyenne | Transition de mode OBC | — |
| OBC_REBOOT | OBDH | Élevée | Redémarrage de l'OBC survenu | — |
| MEMORY_ERROR | OBDH | Moyenne | Erreur mémoire détectée | — |
| WATCHDOG_TIMEOUT | OBDH | Élevée | Expiration du chien de garde déclenchant un redémarrage | — |
| BUS_FAILURE | OBDH | Élevée | Panne du bus CAN détectée | — |
| BOOT_FAILURE | OBDH | Élevée | Échec du contrôle CRC de l'application | — |
| OBC_SWITCHOVER | OBDH | Moyenne | OBC redondant activé | — |
| SEU_DETECTED | OBDH | Faible | Aléa logique (SEU) détecté | — |
| SCRUB_COMPLETE | OBDH | Faible | Nettoyage mémoire terminé | — |
| TC_QUEUE_OVERFLOW | OBDH | Moyenne | File de programmation des TC S11 pleine | — |
| TM_STORE_OVERFLOW | OBDH | Moyenne | Mémoire de stockage TM S15 pleine | — |
| COMMAND_REJECTED | OBDH | Moyenne | Télécommande refusée à l'acceptation ou à l'exécution ; le texte auxiliaire indique l'identité de la commande (service/sous-type/func), le code d'échec et la raison donnée par le logiciel de bord | — |
| OBC_TIME_SET | OBDH | Moyenne | Horloge de bord réglée par commande sol (S9,128) ; le texte auxiliaire indique le saut signé en secondes et la référence de temps résultante | — |
| OBC_TIME_SYNC | OBDH | Moyenne | Horloge de bord synchronisée sur le GPS (ou réacquisition automatique après maintien) ; le texte auxiliaire indique le saut signé en secondes | — |
| OBC_TIME_REF_LOST | OBDH | Moyenne | Solution GPS perdue alors que l'horloge était asservie — la référence de temps retombe sur HOLDOVER et la dérive de l'oscillateur reprend | — |
| BOOT_COMPLETE | OBDH | Moyenne | L'image applicative a passé son CRC et s'exécute (obdh.sw_image = 1) ; le rapport différé S1.7 de fin d'exécution de l'OBC_BOOT_APP qui l'a lancée est libéré à ce pas | — |
| OBCP_STARTED | OBDH | Info | Procédure de contrôle bord démarrée | — |
| OBCP_COMPLETED | OBDH | Info | Procédure de contrôle bord terminée (toutes les étapes exécutées) | — |
| OBCP_ABORTED | OBDH | Moyenne | Procédure de contrôle bord abandonnée (TC[18,4], suppression ou échec d'étape) | — |
| OBCP_STEP_FAILED | OBDH | Moyenne | Étape de procédure de contrôle bord rejetée ou non distribuée | — |
| SCENARIO_CONFIG_INVALID | OBDH | Moyenne | La définition du scénario a rejeté un événement au chargement (action ou mode de panne inconnu) | — |
| PROCEDURE_STARTED | OBDH | Info | Exécution de la procédure démarrée | — |
| PROCEDURE_COMPLETED | OBDH | Info | Exécution de la procédure terminée | — |
| PROCEDURE_FAILED | OBDH | Élevée | Échec de l'exécution de la procédure | — |
| CARRIER_LOCK_ACQUIRED | TTC | Info | Verrouillage de la porteuse obtenu | — |
| CARRIER_LOCK_LOST | TTC | Moyenne | Verrouillage de la porteuse perdu | — |
| BIT_SYNC_ACQUIRED | TTC | Info | Synchronisation bit obtenue | — |
| BIT_SYNC_LOST | TTC | Moyenne | Synchronisation bit perdue | — |
| FRAME_SYNC_ACQUIRED | TTC | Info | Synchronisation trame obtenue | — |
| FRAME_SYNC_LOST | TTC | Moyenne | Synchronisation trame perdue | — |
| LINK_MARGIN_WARNING | TTC | Moyenne | Avertissement marge de liaison (Eb/N0 < 6 dB) | — |
| LINK_MARGIN_CRITICAL | TTC | Élevée | Marge de liaison critique (Eb/N0 < 3 dB) | — |
| PA_OVERTEMP_WARNING | TTC | Moyenne | Avertissement surchauffe amplificateur de puissance (T > 55C) | — |
| PA_OVERTEMP_SHUTDOWN | TTC | Élevée | Arrêt de l'amplificateur de puissance sur surchauffe (T > 65C) | — |
| PA_OVERTEMP_RECOVERY | TTC | Info | Température de l'amplificateur de puissance revenue (T < 50C) | — |
| TRANSPONDER_SWITCH | TTC | Moyenne | Transpondeur basculé (principal/redondant) | — |
| BER_THRESHOLD_EXCEEDED | TTC | Moyenne | Seuil de taux d'erreur binaire dépassé (TEB > 1e-5) | — |
| ANTENNA_DEPLOYED | TTC | Info | Déploiement de l'antenne confirmé | — |
| RANGING_ACQUIRED | TTC | Info | Séquence de mesure de distance acquise | — |
| RANGING_LOST | TTC | Info | Séquence de mesure de distance perdue | — |
| AGC_SATURATION | TTC | Faible | Saturation de la commande automatique de gain détectée | — |
| UPLINK_TIMEOUT | TTC | Élevée | Aucune commande montante valide reçue (seuil de délai dépassé) | — |
| ANTENNA_DEPLOY_READY_RECOVERED | TTC | Info | Aptitude au déploiement de l'antenne rétablie (continuité pyro OK) | — |
| UPLINK_LOCK_DROPOUT | TTC | Moyenne | Verrouillage de la porteuse montante perdu puis retrouvé en moins de 60 s (évanouissement en cours de passage, pas une LOS) : le signe, à bord, d'une liaison marginale. Déclenche la règle règle d'événement-action 4001 (puissance TX HIGH) | — |
| CMD_LOSS_TIMEOUT | TTC | Élevée | Minuterie de perte de commande expirée : aucune télécommande valide depuis un multiple entier de cmd_loss_switch_timeout_s (24 h, 48 h, …). Déclenche la règle règle d'événement-action 4003 (basculement sur l'autre transpondeur, FDIR TTC-01) | — |
| IMAGING_START | PAYLOAD | Info | Prise de vue démarrée | — |
| IMAGING_STOP | PAYLOAD | Info | Prise de vue arrêtée | — |
| PAYLOAD_MODE_CHANGE | PAYLOAD | Info | Changement de mode de la charge utile | — |
| STORAGE_WARNING | PAYLOAD | Faible | Stockage charge utile au-delà de 90 % | — |
| FPA_OVERTEMP | PAYLOAD | Moyenne | Température FPA au-delà de -3C | — |
| FPA_UNDERTEMP | PAYLOAD | Moyenne | Température FPA sous -15C | — |
| COOLER_FAILURE | PAYLOAD | Élevée | Dysfonctionnement du refroidisseur détecté | — |
| IMAGE_CHECKSUM_ERROR | PAYLOAD | Moyenne | Erreur de somme de contrôle sur une image acquise | — |
| SNR_DEGRADED | PAYLOAD | Faible | RSB moyen sous 25 dB | — |
| STORAGE_FULL | PAYLOAD | Élevée | Stockage charge utile à 100 % | — |
| BAD_SEGMENT_DETECTED | PAYLOAD | Moyenne | Défaillance de segment mémoire détectée | — |
| CALIBRATION_COMPLETE | PAYLOAD | Info | Séquence d'étalonnage terminée | — |
| STORAGE_CRITICAL | PAYLOAD | Élevée | Stockage charge utile au-delà de 95 % | — |
| COMPRESSION_ERROR | PAYLOAD | Moyenne | Anomalie du taux de compression détectée | — |
| SHUTTER_TEST_COMPLETE | PAYLOAD | Info | Test de cyclage du mécanisme d'obturateur terminé | — |
| FILTER_ROTATION_COMPLETE | PAYLOAD | Info | Roue à filtres arrivée à la position commandée | — |
| TRANSFER_START | PAYLOAD | Info | Transfert d'images à bord démarré (PAYLOAD_INITIATE_TRANSFER) | — |
| TRANSFER_COMPLETE | PAYLOAD | Info | Transfert d'images à bord terminé | — |
| CALIBRATION_ABORTED | PAYLOAD | Moyenne | Étalonnage arrêté avant la fin, ses produits ont été écartés (raison en payload.cal_abort_reason) | — |
| IMAGE_CAPTURED | PAYLOAD | Info | Un produit image a été écrit en mémoire | — |
| IMAGE_RELEASED | PAYLOAD | Info | Un produit image a été supprimé et son espace libéré (fin S13.132) | — |
| PROP_ARMED | PROP | Moyenne | Propulsion armée (tous les verrouillages franchis) | — |
| PROP_DISARMED | PROP | Info | Propulsion désarmée (commande sol, mise en sécurité ou ligne non alimentée) | — |
| PROP_ARM_REJECTED | PROP | Moyenne | PROP_ARM refusée — un verrouillage a échoué (voir prop.arm_inhibit_mask) | — |
| PROP_BURN_START | PROP | Moyenne | Arc lancé : l'allumage commence (PROP_EXECUTE ou étiquette temporelle S11) | — |
| PROP_BURN_COMPLETE | PROP | Info | Poussée terminée normalement (dv obtenu en prop.burn_dv_achieved) | — |
| PROP_BURN_ABORTED | PROP | Élevée | Arc interrompu (raison dans prop.abort_reason) ; le dv partiel est tout de même appliqué à l'orbite | — |
| PROP_RESERVOIR_COLD | PROP | Moyenne | Réservoir d'iode sous 80 C alors que le système est armé, en allumage ou en poussée | — |
| PROP_RESERVOIR_HOT | PROP | Élevée | Réservoir d'iode au-dessus de 110 C (l'iode fond à 113,7 C) — réchauffeur coupé, CTG-028 | — |
| PROP_IGNITION_FAILED | PROP | Moyenne | Séquence d'allumage terminée sans faisceau (raison dans le texte et dans prop.abort_reason) | — |
| PROP_GRID_SHORT | PROP | Élevée | Disjonction de la haute tension des grilles : court-circuit écran-accélératrice (CTG-028) | — |
| PROP_NEUTRALISER_FAULT | PROP | Élevée | Neutraliseur en panne — CTG-028 : sélectionner l'autre neutraliseur | — |
| PROP_LEAK_DETECTED | PROP | Élevée | Perte d'iode hors poussée supérieure à celle d'un réservoir chaud (perte injectée) | — |
| PROP_UNDERPERFORMANCE | PROP | Moyenne | Poussée inférieure à la consigne asservie (érosion des grilles / faible rendement d'utilisation) | — |
| PROP_PROPELLANT_LOW | PROP | Moyenne | Iode sous 40 g | — |
| PROP_PROPELLANT_DEPLETED | PROP | Élevée | Iode utilisable épuisé (au résidu de 19 g) | — |
| PROP_ORBIT_UPDATED | PROP | Info | Delta-V de poussée appliqué à l'orbite (indique da et epoch_version) | — |
| PROP_INHIBIT_LATCHED | PROP | Élevée | Second abandon — inhibition de la propulsion verrouillée, levée uniquement par PROP_INHIBIT_CLR | — |
| PROP_ORBIT_FIT_FAILED | PROP | Élevée | Le réajustement des éléments après poussée n'a pas convergé — orbite inchangée, analyse par le FDS | — |
| PROP_BEAM_ON | PROP | Info | Allumage terminé : faisceau d'ions établi, poussée délivrée | — |
| FDIR_FAULT_DETECTED | FDIR | Moyenne | Défaut détecté par la FDIR | — |
| FDIR_RECOVERY_STARTED | FDIR | Moyenne | Action de reprise FDIR lancée | — |
| FDIR_RECOVERY_COMPLETE | FDIR | Info | Reprise FDIR terminée avec succès | — |
| FDIR_RECOVERY_FAILED | FDIR | Élevée | Échec de la reprise FDIR, escalade au niveau suivant | — |
| FDIR_LEVEL_ESCALATION | FDIR | Élevée | Escalade de la FDIR à un niveau de réponse supérieur | — |

## B.5 Surveillance de bord (service PUS 12)

Le logiciel de bord contrôle 38 définitions de surveillance une fois par seconde. Un contrôle *absolu* compare la valeur à une limite basse et à une limite haute ; un contrôle *delta* examine la variation depuis le contrôle précédent. La *répétition* est le nombre de contrôles consécutifs hors limites nécessaires avant que la surveillance ne le signale ; une condition de *validité* signifie que la surveillance n'est contrôlée que lorsqu'un autre paramètre indique que le contrôle a un sens (par exemple, seulement lorsque la chaîne du générateur solaire est éclairée). Un franchissement est signalé au sol par un rapport de transition de contrôle et un événement ; lorsqu'une règle de B.6 est armée sur le paramètre, le satellite agit aussi de lui-même.

**Tableau B.14** — Définitions de surveillance de bord

| N° | Surveillance | Paramètre | Contrôle | Bas | Haut | Unité | Gravité | Conditions | Règle armée | Fiche |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | EPS SoC batterie avertissement | eps.bat_soc | Absolu | 20 | 100 | % | Avertissement | — | — | CTG-001 |
| 2 | EPS SoC batterie critique | eps.bat_soc | Absolu | 10 | 100 | % | Alarme | — | — | CTG-001 |
| 3 | EPS tension bus basse | eps.bus_voltage | Absolu | 28,4 | 35 | V | Avertissement | — | — | CTG-001 |
| 4 | EPS tension bus critique | eps.bus_voltage | Absolu | 27,7 | 35 | V | Alarme | — | — | CTG-001 |
| 5 | EPS surintensité batterie | eps.bat_current | Absolu | −15 | 15 | A | Avertissement | — | — | — |
| 6 | EPS surchauffe batterie | eps.bat_temp | Absolu | −5 | 45 | °C | Avertissement | — | — | CTG-013 |
| 7 | EPS sous-température batterie | eps.bat_temp | Absolu | −5 | 50 | °C | Avertissement | — | — | CTG-013 |
| 8 | EPS rendement faible générateur solaire A | eps.sa_a_yield_pct | Absolu | 70 | 1000 | % | Avertissement | répétition 30 ; valide seulement si eps.sa_string_lit concorde | — | — |
| 9 | EPS rendement faible générateur solaire B | eps.sa_b_yield_pct | Absolu | 70 | 1000 | % | Avertissement | répétition 30 ; valide seulement si eps.sa_string_lit concorde | — | — |
| 10 | AOCS survitesse roue de réaction 1 | aocs.rw1_speed | Absolu | −5000 | 5000 | tr/min | Avertissement | — | 2005 | CTG-007 |
| 11 | AOCS survitesse roue de réaction 2 | aocs.rw2_speed | Absolu | −5000 | 5000 | tr/min | Avertissement | — | 2006 | — |
| 12 | AOCS survitesse roue de réaction 3 | aocs.rw3_speed | Absolu | −5000 | 5000 | tr/min | Avertissement | — | 2007 | — |
| 13 | AOCS survitesse roue de réaction 4 | aocs.rw4_speed | Absolu | −5000 | 5000 | tr/min | Avertissement | — | 2008 | — |
| 14 | AOCS enveloppe de moment cinétique haute | aocs.h_env_frac | Absolu | −1 | 70 | % | Avertissement | — | 2001 | CTG-007 |
| 15 | AOCS erreur d'attitude élevée | aocs.att_error | Absolu | 0 | 1 | ° | Avertissement | valide seulement si aocs.pointing_limits_valid concorde | 2004, 8001 | CTG-002 |
| 16 | AOCS senseur stellaire 1 aveugle | aocs.st1_status | Absolu | 0 | 2,5 | — | Alarme | — | 2002 | — |
| 17 | AOCS senseur stellaire 2 aveugle | aocs.st2_status | Absolu | 0 | 2,5 | — | Alarme | — | 2003 | — |
| 18 | AOCS biais gyro axe X élevé | aocs.gyro_bias_x | Absolu | −0,5 | 0,5 | °/s | Avertissement | — | — | — |
| 19 | AOCS biais gyro axe Y élevé | aocs.gyro_bias_y | Absolu | −0,5 | 0,5 | °/s | Avertissement | — | — | — |
| 20 | AOCS biais gyro axe Z élevé | aocs.gyro_bias_z | Absolu | −0,5 | 0,5 | °/s | Avertissement | — | — | — |
| 21 | TCS avertissement température FPA | tcs.temp_fpa | Absolu | −22 | 14 | °C | Avertissement | valide seulement si tcs.fpa_limits_valid concorde | 3001 | CTG-004 |
| 22 | TCS alarme température FPA | tcs.temp_fpa | Absolu | −25,5 | 17,5 | °C | Alarme | valide seulement si tcs.fpa_limits_valid concorde | 3001 | CTG-004 |
| 23 | TCS surchauffe batterie | tcs.temp_battery | Absolu | −10 | 45 | °C | Avertissement | — | 3002 | CTG-004 |
| 24 | TCS surchauffe OBC | tcs.temp_obc | Absolu | −20 | 60 | °C | Alarme | — | 3003 | CTG-004 |
| 25 | TCS limite de puissance des réchauffeurs | tcs.htr_total_power | Absolu | 0 | 24,5 | W | Avertissement | — | — | CTG-004 |
| 26 | TTC surchauffe PA | ttc.pa_temp | Absolu | −10 | 60 | °C | Alarme | — | 4002 | CTG-004 |
| 27 | OBDH charge CPU élevée | obdh.cpu_load | Absolu | 0 | 90 | % | Avertissement | — | 5004 | CTG-010 |
| 28 | OBDH utilisation mémoire élevée | obdh.mmm_used | Absolu | 0 | 90 | % | Avertissement | — | — | — |
| 29 | OBDH redémarrages excessifs | obdh.reboot_count | Absolu | 0 | 3 | — | Alarme | — | 5002 | CTG-011 |
| 30 | OBDH erreurs mémoire | obdh.mem_errors | Absolu | 0 | 5 | — | Avertissement | — | 5003 | — |
| 31 | Charge utile température FPA | payload.fpa_temp | Absolu | −22,5 | 13,5 | °C | Avertissement | valide seulement si tcs.fpa_limits_valid concorde | 6002 | CTG-006 |
| 32 | Charge utile stockage plein | payload.store_used | Absolu | 0 | 95 | % | Avertissement | — | 6001 | — |
| 33 | Charge utile erreurs de somme de contrôle | payload.checksum_errors | Absolu | 0 | 0,5 | — | Avertissement | — | 6003 | — |
| 34 | PROP Plage de température du réservoir | prop.tank_temp | Absolu | −20 | 105 | °C | Avertissement | — | 8002 | CTG-028 |
| 35 | PROP Surchauffe du réservoir | prop.tank_temp | Absolu | −30 | 110 | °C | Alarme | — | 8002 | CTG-028 |
| 36 | PROP Iode bas | prop.propellant_mass | Absolu | 40 | 379 | g | Avertissement | — | — | CTG-028 |
| 37 | PROP Isp faible | prop.isp_est | Absolu | 900 | 3000 | s | Avertissement | — | — | CTG-028 |
| 38 | PROP Enveloppe de dV basse | prop.dv_remaining | Absolu | 40 | 400 | m/s | Avertissement | — | — | CTG-028 |

## B.6 Règles d'événement-action (service PUS 19)

Une règle d'événement-action relie une condition de bord à une fonction que le satellite exécute aussitôt, sans opérateur dans la boucle. EOSAT-1 embarque 30 règles, dont 29 activées au lancement. Une règle est déclenchée soit par un événement (B.4), soit par une surveillance de bord (B.5) qui sort de ses limites ; le *côté* indique si seul le franchissement haut ou seul le franchissement bas l'arme. Le numéro de règle est le numéro de définition d'événement-action que le sol utilise pour activer, désactiver ou faire rapporter la règle. La *fiche* est celle qu'utilise le sol lorsque le déclencheur provoque une alarme.

**Tableau B.15** — Règles d'événement-action

| Règle | Objet | Déclencheur | Côté | Action | PUS | Activée | Fiche |
|---|---|---|---|---|---|---|---|
| 1001 | EPS sous-tension bus → charge utile arrêt (délestage) | Événement BATTERY_SOC_CRITICAL | — | EPS_POWER_OFF (ligne payload) | TC[8,1] | Oui | CTG-001 |
| 1002 | EPS SoC batterie critique → refroidisseur FPA arrêt | Événement BATTERY_SOC_CRITICAL | — | EPS_FPA_COOLER (état arrêt) | TC[8,1] | Oui | CTG-001 |
| 1003 | EPS SoC batterie critique → charge utile hors tension | Événement BATTERY_SOC_CRITICAL | — | EPS_PAYLOAD_MODE (mode arrêt) | TC[8,1] | Oui | CTG-001 |
| 2001 | AOCS moment cinétique saturé → déclencher la désaturation | Surveillance de aocs.h_env_frac | les deux | AOCS_DESATURATE | TC[8,1] | Oui | CTG-007 |
| 2002 | AOCS senseur stellaire 1 aveugle → basculer sur ST2 | Surveillance de aocs.st1_status | les deux | ST_SELECT (unité 2) | TC[8,1] | Oui | — |
| 2003 | AOCS senseur stellaire 2 aveugle → repli ST | Surveillance de aocs.st2_status | les deux | ST_SELECT (unité ST1) | TC[8,1] | Oui | — |
| 2004 | AOCS erreur d'attitude élevée → mode survie | Surveillance de aocs.att_error | les deux | AOCS_SET_MODE (mode COARSE_SUN) | TC[8,1] | Non | CTG-002 |
| 3001 | TCS surchauffe FPA → charge utile arrêt | Surveillance de tcs.temp_fpa | haut | EPS_POWER_OFF (ligne payload) | TC[8,1] | Oui | CTG-004 |
| 3002 | TCS surchauffe batterie → TX transpondeur arrêt | Surveillance de tcs.temp_battery | haut | TTC_PA_OFF | TC[8,1] | Oui | CTG-004 |
| 3003 | TCS surchauffe OBC → OBC mode survie | Surveillance de tcs.temp_obc | haut | OBC_SET_MODE (mode survie) | TC[8,1] | Oui | CTG-004 |
| 4001 | TTC décrochage de la liaison montante → augmenter la puissance TX | Événement UPLINK_LOCK_DROPOUT | — | TTC_SET_TX_POWER (niveau 2) | TC[8,1] | Oui | — |
| 4002 | TTC surchauffe PA → PA arrêt | Surveillance de ttc.pa_temp | haut | TTC_PA_OFF | TC[8,1] | Oui | CTG-004 |
| 4003 | TTC minuterie de perte de commande (toutes les 24 h) → basculer sur l'autre transpondeur | Événement CMD_LOSS_TIMEOUT | — | TTC_SWITCH_OTHER | TC[8,1] | Oui | — |
| 5001 | Événement redémarrage OBC → acquitter (rapport de diagnostic OBC) | Événement OBC_REBOOT | — | OBC_DIAGNOSTIC | TC[8,1] | Oui | — |
| 5002 | OBDH redémarrages excessifs → basculer le bus CAN (sélection du bus B) | Surveillance de obdh.reboot_count | les deux | OBC_SELECT_BUS (bus Bus B) | TC[8,1] | Oui | CTG-011 |
| 5003 | OBDH erreurs mémoire → nettoyage mémoire | Surveillance de obdh.mem_errors | les deux | OBC_MEMORY_SCRUB | TC[8,1] | Oui | — |
| 5004 | OBDH surcharge CPU → mode survie | Surveillance de obdh.cpu_load | les deux | OBC_SET_MODE (mode survie) | TC[8,1] | Oui | CTG-010 |
| 6001 | Charge utile stockage plein → arrêter la prise de vue | Surveillance de payload.store_used | les deux | EPS_POWER_OFF (ligne payload) | TC[8,1] | Oui | — |
| 6002 | Charge utile surchauffe FPA → charge utile en attente | Surveillance de payload.fpa_temp | haut | PAYLOAD_SET_MODE (mode veille) | TC[8,1] | Oui | CTG-006 |
| 6003 | Charge utile erreurs de somme de contrôle → vérifier les données (rapport du catalogue d'images) | Surveillance de payload.checksum_errors | les deux | PAYLOAD_GET_IMAGE_CATALOG | TC[8,1] | Oui | — |
| 2005 | AOCS survitesse roue 1 → désactiver la roue 1 | Surveillance de aocs.rw1_speed | les deux | AOCS_DISABLE_WHEEL (roue 1) | TC[8,1] | Oui | CTG-007 |
| 2006 | AOCS survitesse roue 2 → désactiver la roue 2 | Surveillance de aocs.rw2_speed | les deux | AOCS_DISABLE_WHEEL (roue 2) | TC[8,1] | Oui | — |
| 2007 | AOCS survitesse roue 3 → désactiver la roue 3 | Surveillance de aocs.rw3_speed | les deux | AOCS_DISABLE_WHEEL (roue 3) | TC[8,1] | Oui | — |
| 2008 | AOCS survitesse roue 4 → désactiver la roue 4 | Surveillance de aocs.rw4_speed | les deux | AOCS_DISABLE_WHEEL (roue 4) | TC[8,1] | Oui | — |
| 8001 | Erreur d'attitude hors limites pendant un arc → interrompre l'arc (poussée hors axe ; voir CTG-002 pour la reprise AOCS) | Surveillance de aocs.att_error | les deux | PROP_ABORT | TC[8,1] | Oui | CTG-002 |
| 8002 | Réservoir d'iode hors plage → interrompre l'arc | Surveillance de prop.tank_temp | les deux | PROP_ABORT | TC[8,1] | Oui | CTG-028 |
| 8003 | Réservoir d'iode au-dessus de 110 C → réchauffeur du réservoir coupé (l'iode fond à 113,7 C) | Événement PROP_RESERVOIR_HOT | — | HEATER_THRUSTER (état arrêt) | TC[8,1] | Oui | — |
| 8004 | Perte d'iode hors poussée → lever l'inhibition de la propulsion jusqu'à ce que le sol ait borné la perte | Événement PROP_LEAK_DETECTED | — | PROP_INHIBIT_SET (état set) | TC[8,1] | Oui | — |
| 8005 | Passage en mode survie → désarmer la propulsion (la mise en sécurité doit toujours désarmer) | Événement SAFE_MODE_ENTRY | — | PROP_DISARM | TC[8,1] | Oui | — |
| 8006 | SoC de la batterie critique → interrompre l'arc (les 60 W de poussée sont la plus grosse charge commutable) | Événement BATTERY_SOC_CRITICAL | — | PROP_ABORT | TC[8,1] | Oui | CTG-001 |

La colonne *Objet* est la description propre de la règle ; la colonne *Action* est ce que la règle commande réellement. Lorsque les deux divergent, c'est l'action que le satellite exécute.

## B.7 Logique FDIR et échelle d'escalade

La FDIR de bord fonctionne par couches, de la réponse la plus étroite à la plus large. Les surveillances (B.5) et les règles d'événement-action (B.6) traitent des conditions isolées. Au-dessus, les règles de seuil FDIR ci-dessous attribuent un niveau à chaque panne : le niveau 1 est une réponse locale, à l'intérieur d'un équipement ou d'un sous-système ; le niveau 2 place un sous-système ou le satellite dans une configuration sûre ; et le niveau 3 est une urgence satellite. Lorsque la puissance baisse, une échelle fixe de protections déleste les charges dans un ordre établi. Si une réponse n'élimine pas la panne, une séquence de reprise passe au niveau supérieur.

### Règles de seuil FDIR

**Tableau B.16** — Règles de seuil FDIR

| Paramètre | Condition | Niveau | Réponse | Armée | Remarques |
|---|---|---|---|---|---|
| eps.bat_soc | inférieur à 20 % | 1 | Mise hors tension de la charge utile | Toutes | — |
| eps.bat_soc | inférieur à 15 % | 2 | Mode survie EPS | Toutes | — |
| eps.bus_voltage | inférieur à 27,7 V | 2 | Mode survie EPS | Toutes | — |
| tcs.temp_battery | supérieur à 42 °C | 1 | Réchauffeur batterie à l'arrêt | Toutes | à la disparition : réchauffeur batterie en automatique |
| tcs.temp_battery | inférieur à 1 °C | 1 | Réchauffeur batterie en automatique | Toutes | — |
| aocs.att_error | supérieur à 5° | 2 | Mode survie SCAO | dès la phase 6 (nominal) | maintenu 420 s |
| obdh.temp | supérieur à 65 °C | 2 | Mode survie OBC | Toutes | — |
| obdh.reboot_count | supérieur à 4 | 3 | Urgence satellite | Toutes | — |
| aocs.rw1_temp | supérieur à 65 °C | 1 | Désactivation RW1 | Toutes | — |
| aocs.rw2_temp | supérieur à 65 °C | 1 | Désactivation RW2 | Toutes | — |
| aocs.rw3_temp | supérieur à 65 °C | 1 | Désactivation RW3 | Toutes | — |
| aocs.rw4_temp | supérieur à 65 °C | 1 | Désactivation RW4 | Toutes | — |
| eps.bus_voltage | inférieur à 26,1 V | 2 | Mode survie SCAO | Toutes | — |
| tcs.temp_battery | supérieur à 50 °C | 2 | Mise hors tension de la charge utile | Toutes | — |
| aocs.wheels_enabled | inférieur à 2 | 2 | Mode survie SCAO | dès la phase 6 (nominal) | — |
| obdh.can_bus_status | inférieur à 1 | 3 | Urgence satellite | Toutes | — |
| ttc.pa_temp | supérieur à 75 °C | 1 | Arrêt du PA | Toutes | — |

### Échelle de protection électrique

Quand la tension du bus baisse, les protections agissent dans l'ordre ci-dessous, en commençant par la tension la plus haute. Chaque ligne n'est délestée que lorsque le bus atteint son propre niveau : le sol peut donc délester une ligne avant le satellite. Les lignes délestées sont rétablies une à une, dans l'ordre inverse, dès que le bus remonte de 0,5 V au-dessus du niveau de sous-tension.

**Tableau B.17** — Échelle de protection en tension du bus

| Tension du bus | État de charge approx. | Ce qui se passe |
|---|---|---|
| 28,4 V | 45,8 % | Sous-tension du bus : événement d'avertissement, avertissement de la surveillance de bord, jaune au sol ; le satellite commence à délester |
| 28,4 V | — | Délestage : ligne payload coupée |
| 27,8 V | — | Délestage : ligne fpa_cooler coupée |
| 27,7 V | 38,5 % | Mode survie EPS (FDIR niveau 2) : événement d'alarme, alarme de la surveillance de bord, rouge au sol |
| 27,2 V | — | Délestage : ligne ttc_tx coupée |
| 26,5 V | — | Délestage : ligne aocs_wheels coupée |
| 26,1 V | 21,9 % | SCAO en maintien de sécurité pointé Soleil (FDIR niveau 2) |
| 26,1 V | — | Délestage : ligne prop coupée |
| 25,9 V | 19,8 % | Cascade de pannes de sous-tension : SCAO en survie, charge utile arrêtée, réchauffeurs non essentiels arrêtés |

### Niveaux de délestage (état de charge de la batterie)

Indépendamment de l'échelle en tension du bus, la FDIR passe à un niveau de délestage lorsque l'état de charge de la batterie descend sous chaque seuil.

**Tableau B.18** — Niveaux de délestage

| Palier | Nom | Entrée | Lignes coupées | Commandes aux sous-systèmes |
|---|---|---|---|---|
| 1 | Économie d'énergie | sous 30 % | fpa_cooler | PAYLOAD mode veille ; TCS rapport cyclique des réchauffeurs 50 % |
| 2 | Charge utile hors ligne | sous 20 % | payload, fpa_cooler | PAYLOAD mode arrêt ; AOCS mode COARSE_SUN ; TCS rapport cyclique des réchauffeurs 0 % |
| 3 | Mode survie | sous 10 % | payload, fpa_cooler, prop | PAYLOAD mode arrêt ; AOCS mode COARSE_SUN ; TTC niveau de puissance 1 ; TCS rapport cyclique des réchauffeurs 10 % |

### Cascades de pannes

Une cascade de pannes modélise les réponses secondaires qu'une panne primaire déclenche dans d'autres sous-systèmes, chacune après un court délai.

**Tableau B.19** — Cascades de pannes

| Panne | Détectée lorsque | Réponses secondaires | Séquence de reprise |
|---|---|---|---|
| Tension du bus EPS sous le niveau de fonctionnement sûr | eps.bus_voltage inférieur à 25,9 V pendant 3 s | AOCS : Puissance disponible réduite, l'AOCS passe en mode survie pour économiser l'énergie (+5 s) ; PAYLOAD : Charge utile non essentielle mise hors tension pour économiser le courant du bus (+2 s) ; TCS : Réchauffeurs non essentiels désactivés (+1 s) | EPS |
| Disjonction sur surintensité EPS du bus d'alimentation AOCS | indicateur eps.oc_trip_flags positionné | AOCS : Alimentation du bus perdue, l'AOCS passe en mode survie (+0,5 s) ; PAYLOAD : Arrêt de la prise de vue en raison de l'instabilité d'attitude (+3 s) | EPS |
| État de charge batterie critique | eps.bat_soc inférieur à 10 % pendant 3 s | PAYLOAD : Charge utile mise hors tension en mode survie (+1 s) ; AOCS : AOCS en mode réduit pour minimiser la consommation (+2 s) ; TTC : Puissance TX réduite pour préserver la batterie (+3 s) | EPS |
| Plusieurs roues de réaction défaillantes (2 roues ou plus) | aocs.wheels_enabled inférieur à 2 pendant 5 s | AOCS : Roues insuffisantes pour un contrôle 3 axes, passage en mode survie (+1 s) ; PAYLOAD : Prise de vue désactivée en raison de l'instabilité d'attitude (+2 s) | AOCS |
| AOCS passé en mode survie, quelle qu'en soit la cause | aocs.mode égal à 3 | PAYLOAD : La charge utile passe en attente (pas à l'arrêt) lorsque l'AOCS est en mode survie (+5 s) | — |
| Température batterie au-delà de la limite de sécurité | tcs.temp_battery supérieur à 45 °C pendant 3 s | EPS : Réduire le régime de charge batterie pour abaisser les températures (+2 s) ; TCS : Arrêt d'urgence des réchauffeurs pour empêcher tout échauffement supplémentaire (+0,5 s) ; PAYLOAD : Réduire le rapport cyclique de la charge utile pour diminuer la chaleur du système (+5 s) | — |
| Perte de communication sur le bus CAN OBDH | obdh.can_bus_status égal à 0 | AOCS : Aucune commande possible, l'AOCS passe en mode survie autonome (+2 s) ; PAYLOAD : Charge utile impossible à commander, mise hors tension par sécurité (+1 s) ; EPS : L'EPS passe sur un profil d'alimentation de contingence (+3 s) ; TTC : TTC en attente du rétablissement des communications (+1 s) | — |
| Chien de garde OBDH déclenché, système redémarré | obdh.reboot_count supérieur à 1 | AOCS : L'AOCS passe en mode survie pendant le redémarrage de l'OBC (+2 s) ; PAYLOAD : Charge utile mise en sécurité pendant le redémarrage de l'OBC (+1 s) | — |
| Surchauffe de l'amplificateur de puissance TTC | ttc.pa_temp supérieur à 80 °C pendant 3 s | TTC : Réduire la puissance TX pour abaisser la température du PA (+1 s) ; TTC : Réduire le débit pour alléger la charge du PA si la réduction de puissance ne suffit pas (+5 s) | TTC |

### Escalade de la reprise

Si la réponse d'un niveau n'élimine pas la panne, la FDIR attend, puis passe au niveau suivant, jusqu'au niveau 3, qui est le dernier. Une séquence est tentée au plus 3 fois.

**Tableau B.20** — Séquences d'escalade de la reprise

| Séquence | Niveau | Procédure de bord | Attente avant escalade |
|---|---|---|---|
| AOCS | 1 | Reprise AOCS en mode survie | 30 s |
| AOCS | 2 | Réinitialisation AOCS | 60 s |
| AOCS | 3 | Mise hors tension d'urgence | 120 s |
| EPS | 1 | Délestage niveau 1 | 30 s |
| EPS | 2 | Délestage niveau 2 | 60 s |
| EPS | 3 | Délestage niveau 3 | 120 s |
| TTC | 1 | Réduction de puissance TTC | 30 s |
| TTC | 2 | Basculement d'antenne TTC | 60 s |
| TTC | 3 | Arrêt d'urgence TTC | 120 s |

### Procédures FDIR de bord

Chaque procédure de bord est une séquence courte et fixe de fonctions que le satellite exécute de lui-même lorsque la FDIR l'appelle.

**Tableau B.21** — Procédures FDIR de bord

| Procédure | Objet | Étapes | Délai |
|---|---|---|---|
| Réinitialisation AOCS | Reprise de niveau 2 : réinitialisation du sous-système AOCS | 1. PAYLOAD_SET_MODE (mode arrêt) ; 2. AOCS_DISABLE_WHEEL (roue 1) ; 3. AOCS_DISABLE_WHEEL (roue 2) ; 4. AOCS_DISABLE_WHEEL (roue 3) ; 5. AOCS_DISABLE_WHEEL (roue 4) ; 6. AOCS_SET_MODE (mode DETUMBLE) ; 7. AOCS_ENABLE_WHEEL (roue 1) ; 8. AOCS_ENABLE_WHEEL (roue 2) ; 9. AOCS_ENABLE_WHEEL (roue 3) ; 10. AOCS_ENABLE_WHEEL (roue 4) | 60 s |
| Reprise AOCS en mode survie | Reprise de niveau 1 : passage de l'AOCS en mode survie | 1. AOCS_SET_MODE (mode COARSE_SUN) ; 2. AOCS_RW_RAMP_DOWN (toutes les roues, consigne tr/min 1200) ; 3. PAYLOAD_SET_MODE (mode veille) | 20 s |
| Mise hors tension d'urgence | Arrêt d'urgence pour éviter des défaillances catastrophiques | 1. PAYLOAD_SET_MODE (mode arrêt) ; 2. TCS_DECONTAMINATION_STOP ; 3. AOCS_SET_MODE (mode COARSE_SUN) ; 4. TTC_PA_OFF ; 5. EPS_EMERGENCY_LOAD_SHED (niveau 3) | 15 s |
| Délestage niveau 1 | Activer le niveau de délestage 1 (SoC < 30 %) | 1. PAYLOAD_SET_MODE (mode veille) ; 2. TCS_SET_HEATER_DUTY_LIMIT (circuit batterie, rapport cyclique max. 50 %) ; 3. EPS_EMERGENCY_LOAD_SHED (niveau 1) | 20 s |
| Délestage niveau 2 | Activer le niveau de délestage 2 (SoC < 20 %) | 1. PAYLOAD_SET_MODE (mode arrêt) ; 2. AOCS_SET_MODE (mode COARSE_SUN) ; 3. HEATER_OBC (état arrêt) ; 4. EPS_EMERGENCY_LOAD_SHED (niveau 2) | 25 s |
| Délestage niveau 3 | Activer le niveau de délestage 3 - mode survie (SoC < 10 %) | 1. PAYLOAD_SET_MODE (mode arrêt) ; 2. AOCS_SET_MODE (mode COARSE_SUN) ; 3. TTC_SET_TX_POWER (niveau 0) ; 4. TCS_SET_HEATER_DUTY_LIMIT (circuit batterie, rapport cyclique max. 10 %) ; 5. EPS_EMERGENCY_LOAD_SHED (niveau 3) | 30 s |
| Passage en mode survie | Transition automatique du satellite en mode survie | 1. PAYLOAD_SET_MODE (mode arrêt) ; 2. AOCS_SET_MODE (mode COARSE_SUN) ; 3. TCS_SET_HEATER_DUTY_LIMIT (circuit batterie, rapport cyclique max. 50 %) ; 4. EPS_EMERGENCY_LOAD_SHED (niveau 1) | 30 s |
| Basculement d'antenne TTC | Reprise de niveau 2 : basculer sur le transpondeur redondant | 1. TTC_PA_OFF ; 2. TTC_SWITCH_REDUNDANT ; 3. TTC_SET_TX_POWER (niveau 0) | 20 s |
| Arrêt d'urgence TTC | Reprise de niveau 3 : arrêt d'urgence TTC | 1. TTC_PA_OFF ; 2. TTC_SWITCH_PRIMARY ; 3. TTC_SWITCH_REDUNDANT | 15 s |
| Réduction de puissance TTC | Reprise de niveau 1 : réduire la puissance TX et le débit TTC | 1. TTC_SET_DATA_RATE (débit 0) ; 2. TTC_SET_TX_POWER (niveau 0) | 15 s |

## B.8 Gestion de la surveillance et des règles d'événement-action depuis le sol

Le sol active, désactive, ajoute, supprime et fait rapporter les définitions de surveillance et les règles d'événement-action au moyen des télécommandes ci-dessous. Modifier, désactiver ou supprimer une surveillance ou une règle est un changement de la configuration du satellite, effectué uniquement depuis une fiche et sous l'autorité du directeur de vol (chapitres 4 et 17).

**Tableau B.22** — Télécommandes de surveillance et d'événement-action

| Commande | PUS | Objet |
|---|---|---|
| MON_ENABLE_DEF | TC[12,1] | Activer UNE définition de surveillance (12,15 active tout le service) |
| MON_DISABLE_DEF | TC[12,2] | Désactiver UNE définition de surveillance (12,16 désactive tout le service) |
| MON_ADD_DEF | TC[12,5] | Ajouter une définition de surveillance de paramètre (mon_id désigne la définition, pas le paramètre) |
| MON_DELETE_DEF | TC[12,6] | Supprimer une définition de surveillance de paramètre |
| MON_REPORT_DEFS | TC[12,8] | Rapporter toutes les définitions de surveillance -> TM[12,9] |
| MON_ENABLE | TC[12,15] | Activer la surveillance bord des paramètres |
| MON_DISABLE | TC[12,16] | Désactiver la surveillance bord des paramètres |
| EA_ADD | TC[19,1] | Ajouter une définition événement-action (trigger_kind 0=identifiant d'événement S5, 1=identifiant de paramètre surveillé S12) |
| EA_DELETE | TC[19,2] | Supprimer une définition événement-action |
| EA_ENABLE | TC[19,4] | Activer une définition événement-action |
| EA_DISABLE | TC[19,5] | Désactiver une définition événement-action |
| EA_REPORT_DEFS | TC[19,10] | Rapporter toutes les définitions événement-action -> TM[19,11] |

## B.9 De l'alarme à la fiche

Lorsqu'aucune fiche propre au paramètre ou à l'événement ne s'applique, le système de contrôle de mission propose une fiche de départ pour le sous-système qui a déclenché l'alarme.

**Tableau B.23** — Fiche par défaut par sous-système

| Sous-système | Fiche de départ |
|---|---|
| EPS | CTG-005 Mode survie EPS |
| AOCS | CTG-002 Reprise après anomalie SCAO |
| TCS | CTG-004 Dépassement thermique |
| TTC | CTG-003 Reprise après perte de liaison TTC |
| OBDH | CTG-010 Reprise après chien de garde OBDH |
| PAYLOAD | CTG-006 Anomalie charge utile |
| PROP | CTG-028 Anomalie de propulsion |
| Orbite / contact | CTG-019 Absence de télémesure en début de passage |
| FDIR | EMG-001 Mode survie d'urgence |

**Tableau B.24** — Fiches citées dans cette annexe

| Fiche | Titre |
|---|---|
| CTG-001 | Délestage sur sous-tension |
| CTG-002 | Reprise après anomalie SCAO |
| CTG-003 | Reprise après perte de liaison TTC |
| CTG-004 | Dépassement thermique |
| CTG-005 | Mode survie EPS |
| CTG-006 | Anomalie charge utile |
| CTG-007 | Anomalie de roue de réaction |
| CTG-008 | Panne du senseur stellaire |
| CTG-010 | Reprise après chien de garde OBDH |
| CTG-011 | Basculement sur l'OBC redondant |
| CTG-012 | Traitement d'une surintensité |
| CTG-013 | Défaillance d'un élément de batterie |
| CTG-014 | Anomalie de TEB |
| CTG-016 | Défaillance d'un segment mémoire |
| CTG-019 | Absence de télémesure en début de passage |
| CTG-023 | Délestage progressif |
| CTG-025 | Reprise après perte de capteur SCAO |
| CTG-027 | Synchronisation temporelle GPS et reprise SCAO |
| CTG-028 | Anomalie de propulsion |
| EMG-001 | Mode survie d'urgence |
| NOM-008 | Synchronisation de l'horloge |
