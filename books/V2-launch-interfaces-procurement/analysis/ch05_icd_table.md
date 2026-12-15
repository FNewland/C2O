| Section | Parameter | Value | Unit | Source (config or clause) | Owner | Status |
|---|---|---|---|---|---|---|
| Mechanical | Launch (wet) mass | 12.378 | kg | prop.yaml sc_dry_mass_kg + propellant_mass_kg | EOSAT-1 systems | value |
| Mechanical | Mass allowance of slot (EXOpod Nova 6UXL) | 16.0 | kg | [EXONOVA] Table 1; X1 | Integrator | value |
| Mechanical | Envelope X x Y x Z (stowed) | 100 x 226 x 366 | mm | geometry.yaml bus.size_m | EOSAT-1 structures | value |
| Mechanical | Centre of gravity (stowed, wet) | TBD | mm | not in configs; S1 / measured (Ch 11) | EOSAT-1 structures | TBD |
| Mechanical | Stowed protrusions (wings, UHF dipole) | TBD | mm | S1 stowed geometry | EOSAT-1 structures | TBD |
| Mechanical | First natural frequency (hard-mounted) | TBD | Hz | S1 | EOSAT-1 structures | TBD |
| Mechanical | Quasi-static design loads | 10 axial / 17 lateral | g | [SXRPUG] Table 4-1; series baseline | Launch provider | value |
| Mechanical | Random vibration, protoflight | 8.19 | grms | series baseline: envelope of MPE + 3 dB and GEVS workmanship (Ch 3) | Launch provider | value |
| Electrical | Battery | BPX 8S1P Li-ion, 100 Wh | - | eps.yaml battery | EOSAT-1 power | value |
| Electrical | Battery capacity | 3.47 | Ah | capacity_wh / voltage_nom | EOSAT-1 power | value |
| Electrical | Battery voltage range (0-100 % SoC) | 24.0-33.6 | V | eps.yaml soc_0_v, soc_100_v | EOSAT-1 power | value |
| Electrical | Separation switches / RBF | 3 switches + 1 RBF (X2) | - | X2; [CDS14] 2.3.2, 2.3.5 | EOSAT-1 power | TBC |
| Electrical | SoC at final charge / at separation | TBC / 90 | % | simulation.yaml eps.initial.soc_pct; X5 | EOSAT-1 power | TBC |
| Electrical | Charging through the dispenser | none | - | X5 | Integrator | value |
| RF | S-band uplink / downlink | 2025.0 / 2200.0 | MHz | ttc.yaml ul_freq_mhz, dl_freq_mhz | EOSAT-1 TT&C | value |
| RF | S-band EIRP LOW / NOMINAL / HIGH | 3.0 / 6.0 / 10.0 | dBW | ttc.yaml eirp_dbw + sc_gain_dbi, pa_*_power_w | EOSAT-1 TT&C | value |
| RF | UHF beacon frequency / RF power | 437.5 / 1.0 | MHz / W | ttc.yaml beacon | EOSAT-1 TT&C | value |
| RF | UHF beacon EIRP | 0.0 | dBW | rf_power_w, sc_gain_dbi | EOSAT-1 TT&C | value |
| RF | RF inhibits | 3 (X2); timer not counted | - | [CDS14] 2.3.7 | EOSAT-1 TT&C | TBC |
| Timers | Deployables timer | 1800 | s | simulation.yaml phases.separation_timer_s | EOSAT-1 software | value |
| Timers | First RF emission after separation | 31.67 | min | H4b | EOSAT-1 software | non-compliant (V2-DR-16) |
| Propulsion | Propellant / load | iodine (solid), 0.378 | kg | prop.yaml | EOSAT-1 propulsion | value |
| Propulsion | Pressure vessel | none (iodine vapour <= 12.1 kPa at 113.7 C) | - | prop.yaml vapour fit; S5 Ch 16 | EOSAT-1 propulsion | value |
| Propulsion | Thruster temperature limit, non-operating | +50 (listed operating maximum; storage limit not published) | degC | supplier listing; V2-DR-11; S2-DR-19 | EOSAT-1 propulsion | TBC |
| Propulsion | Propellant-release inhibits | per the iodine hazard report (Ch 7, H-03, H-03a) | - | [CDS14] 2.1.4; [SXRPUG] 5.5.7 | EOSAT-1 propulsion | TBC |
| Thermal/contam. | Outgassing TML / CVCM | <= 1.0 / <= 0.1 | % | [CDS14] 2.1.7 | EOSAT-1 PA | TBC |
| Thermal/contam. | Max predicted thruster and battery temperature in dispenser | 50 (thruster, X3 hot case) / TBD (battery) | degC | X3; S2 | EOSAT-1 thermal | TBD |
| Operations | Separation state vector format | OPM (CCSDS 502.0-B-3) | - | [SXRPUG] App. E; [CCSDS502] | Launch provider | value |
| Operations | 18 SDS registration | by L-2 months | - | [SXRPUG] 9.5.7 | EOSAT-1 operations | value |
