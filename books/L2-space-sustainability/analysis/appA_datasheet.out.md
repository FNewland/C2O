**Table A.1** — EOSAT-1 configuration values used in this book, read by `analysis/appA_datasheet.py`.

| Group | Quantity | Value | Unit | File | Key | Chapters |
|---|---|---|---|---|---|---|
| Orbit | Mean geodetic altitude | 513.0 | km | `orbit.yaml` | `altitude_km` | all |
| Orbit | Inclination | 97.39 | ° | `orbit.yaml` | `inclination_deg` | 1, 8, 11 |
| Orbit | TLE epoch (taken as launch) | 2026-08-20T12:00:00Z | UTC | `orbit.yaml` | `t0_epoch` | 13, 15 |
| Mass | Dry mass | 12.0 | kg | `subsystems/prop.yaml` | `sc_dry_mass_kg` | 3, 6, 8 |
| Mass | Propellant at BOL | 0.378 | kg | `subsystems/prop.yaml` | `propellant_mass_kg` | 6, 7 |
| Propulsion | Propellant | iodine (solid) | — | `subsystems/prop.yaml` | `propellant` | 7, 12 |
| Mass | Unusable iodine residual | 0.019 | kg | `subsystems/prop.yaml` | `residual_propellant_kg` | 7 |
| Propulsion | Specific impulse (design) | 1165.0 | s | `subsystems/prop.yaml` | `isp_s` | 6 |
| Propulsion | Thrust, N1 mode | 0.0008 | N | `subsystems/prop.yaml` | `thrust_n` | 6, 9 |
| Propulsion | Firing power, N1 mode | 60.0 | W | `subsystems/prop.yaml` | `firing_power_w` | 6 |
| Propulsion | Reservoir heater | 20.0 | W | `subsystems/prop.yaml` | `reservoir_heater_w` | 7 |
| Propulsion | Arm interlock: reservoir maximum | 110.0 | °C | `subsystems/prop.yaml` | `interlocks.reservoir_max_c` | 7 |
| Propulsion | Arm interlock: minimum propellant | 19.0 | g | `subsystems/prop.yaml` | `interlocks.prop_min_g` | 7 |
| Drag | Drag coefficient | 2.2 | — | `subsystems/aocs.yaml` | `disturbances.cd` | 3 |
| Drag | Drag area (AOCS disturbance model) | 0.06 | m² | `subsystems/aocs.yaml` | `disturbances.drag_area_m2` | 3 (N-1) |
| Geometry | Bus envelope | 0.1 × 0.226 × 0.366 | m | `geometry.yaml` | `bus.size_m` | 1, 8, 9, 11 |
| Geometry | Wing panel size | 0.209 × 0.342 | m | `geometry.yaml` | `wings.0.panel_size_m` | 3, 10, 11 |
| Geometry | Panels per wing | 2 | — | `geometry.yaml` | `wings.0.panels` | 3, 10, 11 |
| AOCS | Wheel rotor inertia | 5.2e-05 | kg·m² | `subsystems/aocs.yaml` | `reaction_wheels.rotor_inertia_kgm2` | 7, 8 |
| AOCS | Wheel bias speed | 1200 | rpm | `subsystems/aocs.yaml` | `reaction_wheels.nominal_speed_rpm` | 7 |
| Power | Battery capacity | 100.0 | Wh | `subsystems/eps.yaml` | `capacity_wh` | 7 |
| Power | Design life (sizing case) | 3.0 | yr | `subsystems/eps.yaml` | `design_life_years` | 13, 15 |
| Radio | S-band uplink frequency | 2025.0 | MHz | `subsystems/ttc.yaml` | `ul_freq_mhz` | 11 |
| Radio | S-band downlink frequency | 2200.0 | MHz | `subsystems/ttc.yaml` | `dl_freq_mhz` | 11 |
| Radio | S-band PA power, nominal | 2.0 | W | `subsystems/ttc.yaml` | `pa_nominal_power_w` | 11 |
| Radio | S-band PA power, high | 5.0 | W | `subsystems/ttc.yaml` | `pa_max_power_w` | 11 |
| Radio | UHF beacon downlink frequency | 437.5 | MHz | `subsystems/ttc.yaml` | `beacon.dl_freq_mhz` | 11 |
| Radio | UHF beacon RF power | 1.0 | W | `subsystems/ttc.yaml` | `beacon.rf_power_w` | 11 |
| Payload | Imager focal length | 84.5 | mm | `subsystems/payload.yaml` | `focal_length_mm` | 8, 11 |

**Table A.2** — Headline computed numbers (from `analysis/00_baseline_check.py`; NUMBERS.md).

| Quantity | Value | Unit | Number ID |
|---|---|---|---|
| Ballistic coefficient (configuration value, behind every compliance number) | 77.9 | kg/m² | prop.yaml header; N-1 |
| Natural lifetime from 513 km, mean / solar minimum | 4.95 / 14.15 | yr | H1 |
| Disposal Δv, perigee 513 → 390 km | 34.32 | m/s | H2 |
| Residual lifetime of 513 × 390 km, mean / solar minimum | 1.46 / 4.17 | yr | H3 |
| Disposal flown as 20-min arcs: Δv / arcs / days | 35.6 / 459.1 / 30.1 | m/s, —, d | H4 |
| Δv capability / disposal share | 354.3 / 10.0 % | m/s, % | H4 |
| Disposal iodine, rocket equation / simulator | 38.4 / 97.8 | g | H4 |
| Reserve kept from mid-mission | 40 | m/s | prop.yaml; H4 |
| Drag make-up, design case | 7.56 | m/s per yr | H5 |
| Area-time product, no disposal / disposal (mean) | 0.487 / 0.242 | m²·yr | H6 |
| Area-time product, no disposal / disposal (solar min.) | 1.13 / 0.432 | m²·yr | H6 |
| Tumbling mean cross-section / B if tumbling | 0.214 / 25.5 | m², kg/m² | S1, X-1 |
| Ram-facing bus face (+X) | 0.0827 | m² | S1e |
