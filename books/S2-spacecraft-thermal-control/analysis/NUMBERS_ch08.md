# NUMBERS — Chapter 8, Radiators and heat transport

Run 2026-12-01. Script `analysis/ch08_imager_radiator.py` (→ `ch08_imager_radiator.json`, about 7 s).

| ID | Quantity | Value | Inputs | Check |
|---|---|---|---|---|
| R1 | Z-93 back-load nadir / +Y / zenith (β −31.2, nominal) | 202.9 / 62.7 / 63.0 W/m² | F 0.8565 / 0.2647; mean albedo cos; zenith αS cosβ/π | closed-form zenith term as H3 |
| R2 | gross emission at +20 °C; net nadir / +Y / zenith | 385.3; 182.3 / 322.5 / 322.3 W/m² | ε 0.92 | — |
| R3 | area ratio nadir/+Y | 1.77 | R2 | — |
| R4 | nadir zero-net temperature | −23.4 °C | R1 | — |
| L1 | lift law reproduces tcs.yaml | 32.35, 31.24, 32.83 K | UA 0.833 W/K, ηP 3.45 W | exact to quoted digits |
| I1 | −Z α, ε, εA | 0.2795, 0.914, 0.0207 m² | [Cfg] | — |
| I2 | Q_abs −Z nominal / hot (β −30.44) | 5.04 / 5.61 W | `ch06_network` | — |
| I3 | imager / −Z, nominal cooler off | +10.9 / +9.3 °C (sim +10.9 / +9.3) | T_s +9.9 [Sim] | ≤ 0.15 K |
| I4 | imager / −Z, cooler running | +16.5 / +14.8 (sim +16.4 / +14.7) | T_s +23.1 | — |
| I5 | imager / −Z, hot imaging | +38.0 / +34.5 (sim +37.9 / +34.4) | T_s +27.7, 5.5 W | Ch. 6 network +38.03 |
| I6 | FPA floor / margin: nominal off, cooler running, hot imaging | −21.4 / +6.4; −16.1 / +1.1; +5.3 / −20.3 K | lift law | above −3 °C limit by 8.3 K |
| I7 | sensitivity dT_p/dP; dT_p/dT_s; G_rad −Z (hot) | 5.10 K/W; 0.37; 0.136 W/K | — | — |
| S1 | survival: network imager mean [min, max]; structure | −29.0 [−30.2, −27.6]; −12.0 °C | tumbling, cold env, 7.5 W | island −29.0 (0.01 K) |
| S2 | engine imager; margin mean / min to −25 °C | −26.7 [−30.8, −24.0]; −1.7 / −5.8 K; book min −5.2 K | [Sim] | — |
| S3 | heater for −15 °C / −25 °C | 1.89 / 0.52 W | island | — |
| S4 | standby 2.4 W: island / network | −11.4 / −10.8 °C | — | — |
| S5 | G_ps for −15 °C; hot imager with it; FPA floor | 0.64 W/K; +30.1 °C; −2.2 °C | — | — |
| B1 | body εA; Q_env nominal / hot | 0.2470 m²; 62.71 / 67.23 W | — | H4 consistent |
| B2 | single node at 23.65 / 38.46 / 41.64 W | +7.1 / +18.4 / +23.8 °C (sim structure +9.9 / +23.1 / +27.7) | — | difference 2.9–4.8 K |
| B3 | P_max for +30 °C hot; headroom; dT/dP | 51.1 W; 9.4 W; 0.72 K/W | — | network 0.85 K/W |
| C1 | lifted heat not routed (UA × ΔT) | 26.2 W | imager +16.5, FPA −15 | — |
| C2 | routed, UA 0.833: imager; lift; COP; bus warming | −10.0 °C; 4.2 W; 0.28; ≈ 3.0 K | island with ua term | — |
| C3 | routed, UA 0.05 [ASSUMPTION]: imager; lift; COP | +9.3 °C; 1.2 W; 0.081 | — | — |
| H1 | heat pipe: N_l; KA; Δp_cap; Q_cap orbit; QL | 1.09e11 W/m²; 8.53e-14 m⁴; 105 Pa; 155 W; 46.5 W·m | [ASSUMPTION ammonia 20 °C: ρ 610, σ 0.021, h_fg 1.19e6, μ 1.4e-4]; 20 grooves 0.4 × 0.8 mm, L_eff 0.3 m | dimensional; h → 0 limit |
| H2 | zero-transport elevation; tilt | 17.5 mm; 2.5° over 400 mm | — | — |
| P8.1 | area 10 W at 20 °C: nadir / zenith / +Y | 0.0548 / 0.0310 / 0.0310 m²; nadir 2.4 × −Z face | R2 | — |
| P8.2 | strap G 1.5 W/K, 100 mm: Cu / Al / graphite 700; Cu mass | 382 / 972 / 214 mm²; 0.342 kg | M1, M3 of ch05; 700 W/mK [SOA-2022-TH §7.2.3] | — |
| P8.2b | strap efficiency (added 2026-12-15): Cu foil strap 0.41 W/K measured against 0.54 W/K ideal (0.76) [NASA-STRAPS]; Cu at overall 0.5 | 764 mm²; 0.684 kg | hand: 2 × 382; 2 × 0.342 |
| P8.4 | Δα 0.05 on Z-93: ΔQ; imager | +0.15 W; +38.7 °C (+0.68 K) | X3 placeholder | — |
| P8.5 | extra nadir area for −5 K; FPA floor | 0.0051 m²; +0.5 °C | — | — |
| P8.7 | G_ps 0.04: nominal / survival / hot | +10.8 / −26.7 / +37.1 °C (base +10.9 / −29.0 / +38.0) | — | — |
