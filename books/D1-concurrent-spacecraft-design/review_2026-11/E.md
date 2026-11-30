# E — budgets re-baseline (follow-up pass, 27 Nov 2026)

Scope: rulings 3, 4, 6, 11, 18, 19 plus the follow-ups from C (coatings source, Ch 16 §16.1.5) and R1 (Ch 12 TID). Every EN edit is mirrored in FR (heading/line/reference counts match for ch 07, 08, 09, 10, 12, 13, 16, 21, 22). French spacing rules applied (NNBSP before ; ? », NBSP before : % and in `k\$ CA`). `build_oer.py` not run. Calculations: `review_2026-11/E_calc.py` (the log is in §6).

## 1. Product table (old book value → datasheet value)

| Product (where) | Old | Datasheet | Source |
|---|---|---|---|
| GomSpace NanoPower P31u (12, 13) | 0.10 kg, 0.5 W | 100 g, **0.16 W** own consumption | DS 1009525 rev 32 (2023), gomspace.com/shop/subsystems/power/nanopower-p31u.aspx |
| GomSpace BP4 (12, 9) | 38 Wh, 0.20 kg | **43 Wh** (2P-2S, 6.0 Ah, four 3.0 Ah 18650), **270 g** (258 g in §6 of the same sheet; 270 used) | DS 1013024 rev 3.1 (2023) |
| "P31us + 10 Wh" (UniSat-1, 12, 13, 9) | 200 g, 0.3 W, 10 Wh | no current product; P31u has no on-board battery → **P31u + 2 × 2.6 Ah 18650 (2S1P) ≈ 19 Wh, 196 g** (cells 48 g each) | P31u DS; gs-ds-nanopower-battery rev 1.7 |
| MMA HaWK (12) | 2 × 0.225 kg, ~24 W BOL | **17A-42: 42 W BOL two wings (AM0, 28 °C), 99 W/kg → 0.424 kg** | mmadesignllc.com/specs-table |
| Linux Cortex-A OBC, generic (12) | 0.08 kg, 1.0 W, 4 GB | **NanoMind Z7000: 76.8 g shielded, 2.3 W max (≈ 1.0 W idle), 32 GB** | DS 1019292 rev 1.5 |
| 10 mN m s wheel, generic (12, 10) | 55 g, 0.6 W | **Rocket Lab RW-0.01: 122 g, 1 mN m, 10/18 mN m s, 0.11 W (5 mN m s) / 0.25 W / 1.05 W full torque** | satsearch RW-0.01 listing (Rocket Lab datasheet URL blocked to fetch: rocketlabcorp.com permission timeout) |
| Other wheel classes (10 table) | 1: 30 g; 15: 50 g; 40: 4 mN m, 120 g | 60 g (CW0017); 145 g (CW0162 144 g); **RW-0.03: 2 mN m, 183 g → slew 10.5 s** | CubeSpace Gen 2 actuators 2023; satsearch RW-0.03 |
| CubeSpace CR0002 (12, 10) | 30 g, 0.1 W | **16.5 g**, 0.2 A m² at 5 V, 51 Ω → **0.49 W** at full drive | CubeSpace Gen 2 actuators 2023 (cubesatshop PDF) |
| Blue Canyon NST (12) | 0.35 kg, 1.5 W, 6″ | unchanged (0.35 kg, < 1.5 W at 5 V, 6″/15″ 1σ Gen 2); interface → RS-422/485 | BCT NST-1_2025.pdf |
| NewSpace NCSS-SA05 (12, 10) | 5 g, 0.01 W, "0.5° assumed", listed as coarse | < 5 g, **0.5° RMS**, 114°, < 10 mA at 5 V (≤ 0.05 W); moved to the fine-analogue row. NFSS-411 → digital row (0.1°, 140°, 35 g) | NewSpace sun-sensor sheet 2020-10a; satnow |
| Endurosat S-band TX/RX (12) | 0.10 kg, 6.0 W TX | **0.25 kg** (transmitter, catalogue 2022); DC not published → **11 W** (Endurosat S-band transceiver, 33 dBm), cf. ISIS TXS **13 W** typ.; RX idle 1.2 W | Endurosat catalogue 02/22; endurosat.com/products/s-band-transceiver; ISIS-TXS-DSH-0001 |
| Endurosat S-band antenna (12) | 0.02 kg, 6 dBi | **64 g, > 7 dBi** (6 dBi kept for the Ch 11 link) | Endurosat catalogue |
| ISIS 3U structure (12) | 0.30 kg | 0.304 kg (primary + secondary) | isispace.nl/?p=2271 |
| GomSpace NanoCom AX100 (12, 13, 8, 9) | 0.5 W TX, 0.1 W RX, 55–60 g | **2.64 W DC in TX at 30 dBm** (800 mA × 3.3 V; only DC figure given), 0.18 W RX, **24.5 g**; adjustable 24–30 dBm | gs-ds-nanocom-ax100 rev 3.3 |
| UHF antenna "Endurosat UHF-ANT-S" (13) | 25 g | part not found; Endurosat UHF antenna is 85 g turnstile → BOM row made in-house nitinol monopole, 20 g (matches Ch 12) | Endurosat catalogue |

Not re-baselined: payload, harness, ISIS 1U frame (200 g; no datasheet found), Azur 3G30C per-face mass, generic FEEP column of §12.2.5 (0.9 kg vs NANO R3 < 1.3 kg dry — left generic, open issue).

## 2. Budgets before → after

**EOSat-3U equipment list (Ch 12 §12.5.2)**
| | Before | After |
|---|---|---|
| CBE | 3.59 kg (−2 % vs parametric 3.68) | **4.06 kg (+10 %)** |
| MEV + system (uniform 20/20) | 5.17 kg, margin 0.83 kg (14 %) amber | **5.84 kg, 0.16 kg (2.6 %) red**; item-by-item Table 8.3 (5 % COTS, 20 % payload/harness): 5.41 kg, 0.59 kg (9.9 %) red |
| Imaging power | 10.3 W vs 8 W (−2.3) | **16.6 W vs 8 W (−8.6)** (new mode table) |
| Downlink power | not checked | **20.5 W vs 10 W (−10.5)** |
| Orbit average | 4.63 W parametric | **7.55 W** equipment-based |
| Array | 16 W req vs ~24 W | **31.0 W BOL req (A = 0.102 m²) vs 42 W rated = 38.7 W at θ 23° → 7.7 W (20 %) amber** |
| Battery | ≥ 11 Wh vs 38 Wh | **≥ 23 Wh (cycle life, NCA ≤ 14 % DoD) vs 43 Wh; DoD 7.5 %** |
| Hardware cost | 313 / 320 kEUR | **≈ 494 / 505 kCAD (2 %) red** |

Ch 8 Table 8.4 (parametric 2/4/8/10/3.5 W) and the Ch 9 §9.2 parametric sizing (16.0 W, 0.053 m²) are **kept** as the pre-selection allocation that the closure check tests; the equipment re-run lives in Ch 12 §12.5.3 and the Ch 9 "caution" note quotes its results. Ch 9 battery example: 25 % DoD now **fails** cycle life (NMC fit 8 400 < 16 650); 20 Wh → 11 % DoD → ~39 000 cycles, pass.

**UniSat-1**
| | Before | After |
|---|---|---|
| CBE (Ch 12/13) | 690 g | **651 g**; MEV 937 g; margin to 2000 g 1063 g (53 %) |
| Peak power (TX) | 1.3 W, "margin 1.0 W (43 %)" | **3.3 W**; exceeds orbit-average array (2.3 W) by 1.0 W → battery, ≈ 0.55 Wh per 10-min pass |
| Orbit average (Ch 8 §8.5) | 0.68 W | **0.73 W** (idle 0.64, science 0.84, downlink 3.10, eclipse 0.5) |
| Ch 9 §9.5 margin | 1.66 W (71 %) | **1.61 W (69 %)**; Ch 8: ~1.3 W (63 %) |
| Battery | 10 Wh, DoD 6.3 % | **≈ 19 Wh, DoD 3.3 %**; 50 % DoD would fail (NMC ~2 300 < 2 840) |
| Hardware / mission cost | 44 / 85 kEUR | **≈ 69 / ≈ 134 kCAD** |

## 3. Rulings 6, 11, 18, 19, 4
- **Battery (6):** Preger et al., *J. Electrochem. Soc.* 167, 120532 (2020), Sandia, open access (licence CC BY-NC-ND 4.0 per Crossref — only facts used, re-plotted in our own form; no figure reproduced). EFC to 80 % at 25 °C, 0.5C/1C read from Fig 2a: NMC 2150/1650/430, NCA 1450/640/230, LFP 7800/7200/6400 (DoD 20/60/100 %). Cycles = EFC/DoD; fits N = A·DoD^−k: NMC 618, 1.88; NCA 278, 2.08; LFP 6555, 1.11. Ch 9 §9.3.1 cycle column (LCO → "n/a"), §9.3.2 table, rule of thumb (10–15 % DoD NMC/NCA), both worked examples, summary, Fig 9.4, Part V §V.12 rewritten. Bar values read by eye (± ~5 %).
- **Margins (11):** Table 8.3 system margins now 20 % (Phase 0/A, ESA SRE-PA/2011.097) / 10 % at PDR / 5 % at CDR (2 % SIR) / 0 % Phase D, from **NASA GSFC-STD-1000I (Aug 2025) Table 1.06-1** (public domain; stated as facts in our own table; definition difference noted). Compound text 16 % → 10 %; fig_mass_budget regenerated; summary row; ref 9 added.
- **CAD (18):** Ch 10, 12, 13 converted (×1.5782, rounded, "illustrative"); cross-checked with C.md list (494 kCAD, 237 kCAD telescope, 69/134 kCAD, 254 kCAD, 777 kCAD) — all consistent. No CubeSat vendor publishes list prices, so none could be verified.
- **TRL formula deleted (19)** in §13.2.2, Think-about-it, summary, Problem 2; TRL discussion kept. Stack-height row reworded (no CDS limit inside frame; structure ICD).

## 4. Knock-on edits outside my chapters (single-value; EN+FR)
| File | Edit |
|---|---|
| 16 §16.1.5 table (C finished; coordinator authorised) | masses EPS 0.75→0.79, AOCS 0.69→0.92, TT&C 0.12→0.31; CER 270→290, 660→840, 240→500; ratio 11→12, 10→13, 8→16 (CER set of §16.1.3 re-evaluated). No other Ch 16 total depends on these. |
| 16 l.359 gate table | Phase B system margin 15 % → 10 % |
| 21 l.210 | "25–30 % DoD" → "10–15 % DoD (NMC/NCA cells)" (rest of sentence on LCO left; R2 may want to reword) |
| 07 l.402 (UniSat table) | "10 Wh battery" → "≈ 19 Wh battery" |
| 09 coatings (C follow-up) | Z306 0.95/0.89 → 0.96/0.91 (ratio 1.05); anodise α 0.30 → 0.27 lower bound, ratio 0.35–0.65; source line added, spot-checked against NASA RP-1121 (Z-93 0.17/0.92 ✓, clear anodise 0.27–0.35/0.76–0.84, Al foil 0.14–0.21/0.03); ref 18 added. **fig_thermal_balance (not mine) plots BOL coating values — F/lead should check Z306 and anodise points.** |
| 12 §12.3.2 TID (R1 follow-up) | dose bullets, 3-yr total (3–15 → 3–10 krad) and summary row aligned with the new Ch 7 §7.6.1 table |

## 5. Open issues for the author
1. Table 8.4 kept parametric; the equipment re-run shows imaging 16.6 W and downlink 20.5 W. Re-baseline Table 8.4 (ripples to Ch 4, 9, 18, fig_power_modes, fig_solar_array) or keep the parametric-vs-equipment lesson as now written?
2. EOSat-3U mass margin is now red (2.6 % uniform; 9.9 % item-by-item) — mostly 4 × 122 g wheels. Accept as a teaching red, or change wheel/payload?
3. S-band transmitter DC power is a proxy (vendor's transceiver figure); a datasheet value for the DVB-S2 unit would be better. The vendor's actual TX-only unit has no receiver; the row is labelled "transmitter + receiver, Endurosat S-band class".
4. Generic FEEP dry mass 0.9 kg vs Enpulsion NANO R3 < 1.3 kg; ISIS 1U frame mass unverified.
5. Battery cycle data are terrestrial commercial cells at 25 °C; flagged in text. GomSpace's own 3000 mAh cell sheet has LEO ageing graphs (no numbers).
6. Ch 8 figure alt text still says "ECSS margin policy" (image line, not edited).

## 6. Calculation log (`python3 -I review_2026-11/E_calc.py`)
```
=== Battery cycle-life fit (Preger et al. 2020, 25C, C/2 discharge, EOL 80%) ===
LFP cycles at data DoD: {0.2: 39000.0, 0.6: 12000.0, 1.0: 6400.0} fit N=6555*DoD^-1.11
  table: {0.8: 8400, 0.5: 14200, 0.3: 25100, 0.25: 30800, 0.2: 39400, 0.1: 85400}
NMC cycles at data DoD: {0.2: 10750.0, 0.6: 2750.0, 1.0: 430.0} fit N=618*DoD^-1.88
  table: {0.8: 900, 0.5: 2300, 0.3: 5900, 0.25: 8400, 0.2: 12700, 0.1: 46800}
NCA cycles at data DoD: {0.2: 7250.0, 0.6: 1067.0, 1.0: 230.0} fit N=278*DoD^-2.08
  table: {0.8: 400, 0.5: 1200, 0.3: 3400, 0.25: 5000, 0.2: 7900, 0.1: 33500}
EOSat 3yr eclipses 16668
NMC DoD for 3yr: 0.173266061318484
eclipse energy from battery Wh 2.1994736842105267
 Eb 11 DoD 0.2 NMC cycles 12734 NCA 7928
 Eb 20 DoD 0.11 NMC cycles 39164 NCA 27500
 Eb 43 DoD 0.051 NMC cycles 165049 NCA 135194
UniSat 6mo eclipses 2838
 uni DoD 0.5 NMC 2275
 uni DoD 0.033 NMC 376093
 uni DoD 0.063 NMC 111574
=== EOSat-3U equipment list ===
P31u             q1 mass 0.100 kg  P 0.16 W  8 kEUR = 12.6 kCAD
BP4              q1 mass 0.270 kg  P 0.00 W  5 kEUR = 7.9 kCAD
HaWK 17A-42      q1 mass 0.424 kg  P 0.00 W  25 kEUR = 39.5 kCAD
NanoMind Z7000   q1 mass 0.077 kg  P 2.30 W  12 kEUR = 18.9 kCAD
RW-0.01          q4 mass 0.488 kg  P 4.20 W  32 kEUR = 50.5 kCAD
CR0002           q3 mass 0.050 kg  P 1.47 W  9 kEUR = 14.2 kCAD
NST              q1 mass 0.350 kg  P 1.50 W  35 kEUR = 55.2 kCAD
NCSS-SA05        q6 mass 0.030 kg  P 0.30 W  6 kEUR = 9.5 kCAD
S-band TX        q1 mass 0.250 kg  P 11.00 W  15 kEUR = 23.7 kCAD
S-band antenna   q1 mass 0.064 kg  P 0.00 W  3 kEUR = 4.7 kCAD
Payload          q1 mass 1.500 kg  P 5.00 W  150 kEUR = 236.7 kCAD
ISIS 3U          q1 mass 0.304 kg  P 0.00 W  8 kEUR = 12.6 kCAD
Harness          q1 mass 0.150 kg  P 0.00 W  5 kEUR = 7.9 kCAD
CBE 4.0565 vs 3.68 diff % 10.2
uniform: MEV 4.868 sys 5.841 margin 0.159 2.6 %
itemised: MEV 4.507 tot 5.408 margin 0.592 9.9
cost kEUR 313 kCAD 494.0 ceiling 320-> 505.024
EPS mass 0.794 AOCS 0.9175 TTC 0.314
imaging sum (old set) 14.93 vs 8 -> -6.93
OBC      [1.0, 1.0, 2.3, 2.3, 1.0]
EPS      [0.16, 0.16, 0.16, 0.16, 0.16]
AOCS     [1.77, 2.24, 7.47, 6.0, 2.24]
Payload  [0, 0, 5.0, 0, 0]
Comms    [1.2, 1.2, 1.2, 11.0, 1.2]
Thermal  [0.5, 1.0, 0.5, 1.0, 0.5]
TOTAL [4.63, 5.6, 16.63, 20.46, 5.1]
orbit avg 7.55
Psun 20.46 Pecl 5.1 EOL 26.68 BOL 30.96 area 0.1016 den 304.7
HaWK eff 38.7 margin 7.7 19.9 %
battery E 25% 12.8 x1.2 15.4
BP4 DoD 0.075 NMC cycles 81350 NCA 61773
DoD needed NCA 3yr 0.13989793392287447
=== UniSat-1 ===
peak 3.3000000000000003 margin vs 2.3 -1.0
modes [0.64, 0.84, 3.1, 0.5] [0.32, 0.084, 0.155, 0.175] avg 0.734
Ch9 margin 1.61 69.0
Ch8 margin vs 2 W 1.27 63.0
uni mass old 690; P31u+2 cells=196
cbe 686 823.1999999999999 987.8399999999999
=== Ch16 16.1.5 recompute ===
EPS 0.79 286.5 ratio 11.9
AOCS 0.92 838.4 ratio 13.3
TT&C 0.31 498.5 ratio 15.6
OBC 0.08 180.5 ratio 11.3
Structure 0.3 76.3 ratio 5.9
Payload 1.5 3320.5 ratio 42.0
```
