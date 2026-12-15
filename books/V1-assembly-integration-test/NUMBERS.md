# V1 — Number log

Every computed or assumed number used in *Assembly, Integration and Test*. Each row gives the value, the script that
computes it, its inputs and the independent check. Rerun with:

    python3 books/V1-assembly-integration-test/analysis/00_baseline_check.py

The script also writes `analysis/00_baseline_check.json`. All checks passed on 2026-12-01 (35 results, 0 failed), and again on 2026-12-04 after the iodine baseline (H4 and H6 values updated).

## Baseline

- C2O commit 77a9368 (2026-11-30), `sim/configs/eosat1/` unmodified in the working tree.
- EOSAT-1 values read by the script: `subsystems/prop.yaml` (dry 12.0 kg, iodine 0.378 kg since 2026-12-04; 0.400 kg propellant before), `subsystems/aocs.yaml`
  (mass 12.0 kg, residual dipole [0.008, −0.005, 0.006] A·m²), `subsystems/tcs.yaml` (thermal network nodes, surfaces,
  heater set points), `mcs/limits.yaml` and `telemetry/parameters.yaml` (battery and OBC limit bands).
- External values: GSFC-STD-7000B Tables 2.2-2, 2.4-3, 2.4-4, 2.6-1 and Appendix B [GEVS]; SpaceX Rideshare Payload
  User's Guide v11, Tables 4-2, 4-6, 6-2 [SPX-RPUG]; LSP-REQ-317.01 Rev B Table 1 [LSP-317]; CDS Rev 14.1 Table 1
  [CDS-14.1]; GomSpace NanoPower BPX datasheet 1076870 v1.1.0 [GS-BPX].

## H1 Random vibration

| ID | Quantity | Value | Unit | Inputs | Independent check | Label |
|---|---|---|---|---|---|---|
| H1.1 | GEVS component minimum workmanship level | 6.79 | grms | GEVS Table 2.4-4 break points | Published 6.8 grms; numerical log-grid integral 6.789 | calculated |
| H1.2 | GEVS generalised component qualification level (≤ 22.7 kg) | 14.12 | grms | GEVS Table 2.4-3 | Published 14.1 grms; qual/acceptance ratio 1.4142 = √2 for +3 dB | calculated |
| H1.3 | GEVS generalised component acceptance level | 9.99 | grms | GEVS Table 2.4-3 | Published 10.0 grms | calculated |
| H1.4 | SpaceX rideshare random MPE (P95/50) | 5.57 | grms | SPX-RPUG Table 4-6 | Published 5.57 grms | calculated |
| H1.5 | EOSAT-1 protoflight random level: envelope of MPE + 3 dB and GEVS workmanship, 20–2000 Hz, 1 min/axis | 8.19 | grms | H1.1, H1.4; rule of GEVS App. B §2.4.2.3 | Lies within [7.87, 10.40] (larger parent, RSS of parents); closed form on 4001-point envelope 8.189 | calculated [EXTENSION V1-X03] |
| H1.6 | Band in which GEVS workmanship exceeds MPE + 3 dB | 59.9–667 | Hz | crossing of the two profiles | Workmanship plateau 0.04 g²/Hz above 2 × 0.015 = 0.03 g²/Hz | calculated |
| H1.7 | D1 Chapter 14 teaching proto-flight level (workmanship + 3 dB) | 9.60 | grms | H1.1 × √2 | D1 quotes 9.6 grms | calculated (interface check with D1) |
| H1.8 | 3σ input acceleration at the H1.5 level | 24.6 | g | 3 × H1.5 | Gaussian 99.73 % bound | calculated |

## H2 Sine vibration

| ID | Quantity | Value | Unit | Inputs | Independent check | Label |
|---|---|---|---|---|---|---|
| H2.1 | Protoflight sine sweep time per axis, 5–100 Hz at 4 oct/min | 1.08 | min | GEVS Table 2.2-2 sweep rate | log₂(20) = 4.322 octaves | calculated |
| H2.2 | Displacement demand at 5 Hz for 1.25 × 1.5 g lateral | 18.6 | mm 0-pk | SPX-RPUG Table 4-2; protoflight factor 1.25 (GEVS Table 2.2-2) | velocity route a/ω then v/ω gives 18.63 mm | calculated |
| H2.3 | Crossover frequency for a 12.7 mm 0-pk stroke | 6.06 | Hz | `[ASSUMPTION: 25.4 mm peak-to-peak shaker stroke, typical of electrodynamic shakers; S1/facility to confirm]` | d(f_c) returns 12.70 mm | calculated |
| H2.4 | First-mode frequency below which GEVS App. B asks for a sine test | 150 | Hz | 1.5 × 100 Hz upper sine frequency | GEVS App. B §2.4.3 | calculated |
| H2.5 | D1 Ch. 14 crossover benchmark (1.25 g, 12.5 mm) | 4.98 | Hz | D1 §14.3.2 inputs | D1 quotes 4.98 Hz | calculated (tool benchmark) |

## H3 Thermal-vacuum test temperatures

Predicted ranges are the thermal-network engine results in `docs/plan_2026-11/THERMAL_MODEL.md` §5, which `tcs.yaml`
cites. They are inputs to the test derivation until S2 publishes its correlated analysis.
`[ASSUMPTION: predicted battery +5…+22 °C and OBC −12.6…+33 °C, from the simulator's thermal network; to be replaced by S2]`

| ID | Quantity | Value | Unit | Inputs | Independent check | Label |
|---|---|---|---|---|---|---|
| H3.1 | Battery protoflight TVAC range (predicted ± 10 °C) | −5.0 … +32.0 | °C | predicted +5…+22 °C; GEVS Table 2.2-2 | GS-BPX charge 0…45 °C: cold −5 K, hot +13 K; MCS red 0…45 °C | calculated |
| H3.2 | OBC protoflight TVAC range | −22.6 … +43.0 | °C | predicted −12.6…+33 °C | iOBC-class −25 °C rating: cold +2.4 K; S2 X1 allowable +65 °C (review 2026-12-03; was `[ASSUMPTION: +85 °C]`): hot +22.0 K; MCS red −20…+70 °C | calculated **Chapter 10 replaces the test range with −25.0 … +48.0 °C (V1-DR-04).** |
| H3.3 | Battery cold plateau below the 0 °C charge limit | −5 | K | H3.1, GS-BPX | No charging at the cold plateau; battery soaks non-operating or on its heater | calculated |
| H3.4 | OBC cold plateau below the MCS red-low limit | −2.6 | K | H3.2, `mcs/limits.yaml` tcs.temp_obc red −20 °C | EGSE needs a test-mode limit set | calculated |
| H3.5 | Battery heater ON set point | +5 | °C | `tcs.yaml` heaters.battery.on_temp_c | equals the predicted battery minimum | read |

## H4 Thermal-vacuum time budget

| ID | Quantity | Value | Unit | Inputs | Independent check | Label |
|---|---|---|---|---|---|---|
| H4.1 | Spacecraft heat capacity | 9 859 | J/K | sum of `tcs.yaml` network nodes | 12 kg × 900 J/(kg K) = 10 800 J/K | calculated |
| H4.2 | External area, wings stowed | 0.2838 | m² | `tcs.yaml` body surfaces | 2 × (0.0827 + 0.0366 + 0.0226) m² | calculated |
| H4.3 | Area-weighted IR emissivity | 0.871 | – | `tcs.yaml` coatings | between 0.85 (cells) and 0.92 (Z-93) | calculated |
| H4.4 | Radiative time constant to a cold shroud | 1.94 | h | C/(4σεAT³), T = 293 K | see H4.5 | calculated |
| H4.5 | Time to settle within 1 K after a 10 K plateau step, radiation only | 4.12 | h | nonlinear ODE, shroud at plateau | linear estimate τ ln 10 at mean temperature 4.25 h (3 % apart) | calculated |
| H4.6 | TVAC test span (governing units) | 65.6 | K | −22.6 °C (OBC) to +43.0 °C (OBC) | – | calculated |
| H4.7 | Duration of one TVAC cycle | 12.2 | h | `[ASSUMPTION: 1 °C/min ramp (GEVS Table 2.6-1 maximum), 2 h dwell after stabilisation, 3 h comprehensive test per plateau]` | D1 Ch. 14 cycle formula | calculated **Superseded by Chapter 10 (T.cycle_h, 22.0 h, full-network transient); kept as the linear first estimate taught in Chapter 3.** |
| H4.8 | TVAC campaign chamber time, 4 cycles | 104.7 h (4.4 d) | h | H4.7; `[ASSUMPTION: 24 h pump-down and bake, 8 h set-up, 24 h thermal balance]` | – | calculated **Superseded by Chapter 10 (T.campaign_4cyc_h, 144 h = 6.0 d), which Chapters 4, 5, 7 and 8 now use.** |

## H5 Bake-out against battery limits

| ID | Quantity | Value | Unit | Inputs | Independent check | Label |
|---|---|---|---|---|---|---|
| H5.1 | Battery red-high limit minus LSP bake-out temperature | −25 | K | `mcs/limits.yaml` 45 °C; LSP-317 Table 1: 70 °C ≥ 3 h | LSP alternative 60 °C ≥ 6 h gives −15 K | calculated |
| H5.2 | BPX discharge maximum minus LSP bake-out temperature | −10 | K | GS-BPX 60 °C | negative: the battery cannot ride through a 70 °C system bake | calculated |

## H6 Mass and magnetic properties

| ID | Quantity | Value | Unit | Inputs | Independent check | Label |
|---|---|---|---|---|---|---|
| H6.1 | Wet mass at BOL | 12.378 | kg | `prop.yaml` 12.0 + 0.378 iodine | iodine baseline note §3.3 12.378 kg (12.40 kg before 2026-12-04) | calculated |
| H6.2 | Wet mass above the CDS 6U typical maximum | 0.378 (3.2 %) | kg | CDS-14.1 Table 1: 12.00 kg | dispenser provider must accept it (CDS 2.2.10.1) | calculated |
| H6.3 | Dry mass rolled up from the thermal network | 10.90 | kg | `tcs.yaml` node masses + 0.6 kg battery + 0.82 kg iodine thruster dry (11.29 kg with the former 1.15 kg module and a catbed estimate) | 1.10 kg short of the 12.0 kg budget: unallocated mass for the mass-properties chapter to reconcile with S1 | calculated **The series baseline and Chapters 1 and 12 use 11.23 kg / 0.77 kg, excluding the ~0.06 kg catbed estimate (C1.3, C1.6).** |
| H6.4 | Residual magnetic dipole | 0.0112 | A·m² | `aocs.yaml` disturbances.residual_dipole_am2 | config comment ~0.011 | calculated |
| H6.5 | Field of the dipole at 1 m on axis | 2.24 | nT | μ₀m/(2πr³) | equatorial value half, 1.12 nT | calculated |
| H6.6 | Dipole torque at 30 µT | 3.4 × 10⁻⁷ | N·m | m·B | `aocs.yaml` quotes ~5 × 10⁻⁷ N·m at its own field | calculated |

---

# Per-chapter number logs (merged 2026-12-03)

Appended by the volume review from `analysis/NUMBERS_ch*.md`, which stay in place and are regenerated by their scripts; if the two differ, the per-chapter file (rerun) is authoritative. Final finding identifiers (Appendix F) apply throughout.

## V1 Chapter 1 — number log

Script: `analysis/ch01_equipment_inventory.py` (run 2026-12-01; reads `sim/configs/eosat1/` read-only).
Rerun: `python3 books/V1-assembly-integration-test/analysis/ch01_equipment_inventory.py`.

| ID | Quantity | Value | Unit | Inputs | Independent check | Label |
|---|---|---|---|---|---|---|
| C1.1 | Inventory rows (Table 1.3) | 11 | – | eps, payload, aocs, ttc, prop, tcs YAML | – | read |
| C1.2 | Sum of thermal-network `mass_kg` nodes | 9.48 | kg | `tcs.yaml` network.nodes | hand sum 3.2 + 1.49 + 2.14 + 0.35 + 0.30 + 1.1 + 0.9 | calculated |
| C1.3 | Dry mass, route A (nodes + battery 0.6 + iodine thruster dry 0.82) | 10.90 | kg | C1.2; `tcs.yaml` comments | equals inventory sum; former 1.15 kg module gave the series baseline 11.23 kg | calculated |
| C1.4 | Dry mass, route B | 12.00 | kg | `prop.yaml` sc_dry_mass_kg; `aocs.yaml` mass_kg | two files agree | read |
| C1.5 | Unallocated dry mass (V1-DR-01) | 1.10 (9.2 %) | kg | C1.4 − C1.3 | 0.77 kg (former baseline) + 0.33 kg saved by the iodine unit, held as margin by `prop.yaml` | calculated |
| C1.6 | Route A with the former 1.15 kg module (comparison) | 11.23 | kg | C1.3 + 0.33 | former series baseline | calculated |
| C1.7 | Wet mass; excess over CDS 6U 12.00 kg | 12.378; 0.378 (3.2 %) | kg | prop.yaml | NUMBERS H6.1, H6.2 | calculated |
| C1.8 | Largest contributors: structure, wings, panels | 3.20 (26.7 %), 2.14 (17.8 %), 1.49 (12.4 %) | kg | tcs.yaml | sum within C1.3 | calculated |
| C1.9 | Four RW-0.03 wheels; remainder of AOCS node | 0.74; 0.16 | kg | `aocs.yaml` comment ~185 g/wheel; tcs.yaml aocs 0.9 kg | 4 × 0.185 | calculated |
| C1.10 | Power lines; on at power-up | 9; 2 (obc, ttc_rx) | – | `eps.yaml` power_lines | – | read |
| C1.11 | Total cell area | 0.438 | m² | `eps.yaml` solar_panels | O1 Table 2.1 0.438 m² | calculated |
| C1.12 | Separation timer | 1800 s = 30 min | s | `simulation.yaml` | O1 Table 12.1 | read |
| C1.13 | Heritage tally: category B items / mass; C items / mass | 8 / 9.45 kg (87 %); 3 / 1.45 kg (13 %) | – | Table 1.3 categories (V1-X01, V1-X17; iodine thruster B) | 9.45 + 1.45 = 10.90 | calculated |
| C1.14 | AIT campaign duration; environmental block share | 85 d; 22 d (26 %) | working days | `ch04_ait_schedule.py` | see NUMBERS_ch04 | calculated |
| C1.15 | Problem 1.6: CG shift from unallocated mass along Z | ± 16.3 (23 % of ± 70 mm) | mm | 1.10 kg × 183 mm ÷ 12.378 kg `[ASSUMPTION: rest of spacecraft CG at centre]` | dimensional: kg·mm/kg | calculated |
| C1.16 | Problem 1.7: second transponder share of gap | 0.25 kg = 23 %; 0.85 kg (77 %) remains | kg | `eps.yaml` comment 246 g, rounded 0.25 kg | – | calculated |

## V1 Chapter 2 — number log

Script: `analysis/ch02_vcd_eosat1.py` (run 2026-12-01). `--md` prints Table 2.2.

| ID | Quantity | Value | Unit | Inputs | Independent check | Label |
|---|---|---|---|---|---|---|
| C2.1 | Requirements; verification events | 30; 15 | – | requirement records in script (values read from configs) | – | read |
| C2.2 | Procedures in the index (R29) | 73 | – | `procedures/procedure_index.yaml` | O1 Table 2.1: 73 | read |
| C2.3 | Method assignments T / A / I / R; total | 24 / 10 / 8 / 7; 49 | – | Table 2.2 | column count by hand | calculated |
| C2.4 | Requirements with one method; with two or more | 12; 18 | – | Table 2.2 | 12 + 18 = 30 | calculated |
| C2.5 | Levels system / equipment | 27 / 3 | – | Table 2.2 | – | calculated |
| C2.6 | Stages PF / Acc / Pre-L / In-orbit | 10 / 7 / 10 / 3 | – | Table 2.2 | sum 30 | calculated |
| C2.7 | Requirements closed by V01 (CDR analyses) | 14 | – | matrix | Figure 2.2 column | calculated |
| C2.8 | Marked matrix cells | 58 of 450 | – | matrix | – | calculated |
| C2.9 | Coverage findings C1 / C2 / C3 / C4 / C5 | none / V09 / R05 / R18, R25 / R14, R15 | – | rules in script | inspection of Figure 2.2 (§2.5.2) | calculated |
| C2.10 | Revised plan (R31 added, illumination test in V05): C1–C3 | none | – | script | – | calculated |
| C2.11 | EOL orbit-average generation vs load | 45.1 W vs 28.8 W (×1.57) | W | `eps.yaml` comment (result of `sim/tools/power_budget.py`) | ratio 45.1/28.8 = 1.566 | read |
| C2.12 | Verification effort at T 4, A 3, R 1, I 0.5 person-days | 137.0 (T 96.0, A 30.0, R 7.0, I 4.0) | person-days | C2.3 `[ASSUMPTION: unit rates]` | hand sum | calculated |
| C2.13 | Problem 2.7: effort at T 5, A 2, R 1, I 0.5 | 151.0 (+14.0) | person-days | C2.3 | hand sum | calculated |
| C2.14 | Benchmark: D1 UniSat-1 matrix | 10 requirements, 0 without method, 2 need environmental facilities; A 3, T 4, I 2, R 1, D 3 | – | D1 §14.5 table | D1 text states the two environmental requirements | calculated (benchmark) |
| C2.15 | TriScape100 rating / EOSAT-1 envelope | 1.72 | – | 14.1 grms (SIMERA-TS100) ÷ 8.19 grms | – | calculated (from ch03 script) |

## V1 Chapter 3 — number log

Script: `analysis/ch03_test_levels.py` (run 2026-12-01). Reproduces NUMBERS H1–H4 of `00_baseline_check.py` exactly.

| ID | Quantity | Value | Unit | Inputs | Independent check | Label |
|---|---|---|---|---|---|---|
| C3.1 | GEVS workmanship; generalised qual; generalised acc; SpaceX MPE | 6.79; 14.12; 9.99; 5.57 | grms | GEVS Tables 2.4-4, 2.4-3; SPX-RPUG Table 4-6 | published 6.8, 14.1, 10.0, 5.57 | calculated (benchmarks) |
| C3.2 | MPE + 3 dB | 7.87 | grms | C3.1 × √2 | lower bound of envelope | calculated |
| C3.3 | EOSAT-1 protoflight envelope (V1-X03) | 8.19 | grms | max(2 × MPE, workmanship), 200 001-pt grid | bounds [7.87, 10.40]; break-point table closed form 8.189 | calculated |
| C3.4 | Band where workmanship governs | 59.9–667 | Hz | crossings | 0.04 > 0.03 plateau check | calculated |
| C3.5 | Mean-square share of workmanship band | 35 | % | envelope integral | – | calculated |
| C3.6 | Envelope break points (Table 3.4) | 20/0.02, 50/0.03, 59.9/0.03, 80/0.04, 500/0.04, 667/0.03, 700/0.03, 800/0.06, 925/0.06, 2000/0.0129 | Hz / g²/Hz | parents' break points + crossings | closed-form grms 8.189 = numerical | calculated |
| C3.7 | D1 teaching level; envelope/D1 | 9.60; 0.853 (−1.38 dB in grms) | grms | workmanship × √2 | D1 quotes 9.6 | calculated |
| C3.8 | 3σ input | 24.6 | g | 3 × C3.3 | Gaussian bound | calculated |
| C3.9 | Qual/acc ratio; 10^(3/20); √2 | 1.4142; 1.4125; 1.4142 | – | C3.1 | identity | calculated |
| C3.10 | GEVS acceptance segment mean-squares (P3.1) | 1.25 + 60.0 + 38.5 = 99.75 | g² | GEVS Table 2.4-3 | √99.75 = 9.99 | calculated |
| C3.11 | P3.3: flat 7.0 grms MPE; +3 dB; envelope | 0.02475 g²/Hz; 9.90; 9.90 grms | – | 7²/1980 | 0.0495 > 0.04 everywhere | calculated |
| C3.12 | P95/50 example: k(95/50), k(95/90), s, mean log | 1.938; 5.311; 0.1281; −1.8662 | – | synthetic 0.010/0.014/0.018 g²/Hz `[ASSUMPTION: synthetic data]` | n = 10 000 gives k → 1.645 | calculated |
| C3.13 | Geometric mean; P95 (k = z); P95/50; P95/90 | 0.0136; 0.0221; 0.0241; 0.0652 | g²/Hz | C3.12 | P95/50 ÷ max observed = 1.34; P95/90 ÷ P95/50 = 2.70 | calculated |
| C3.14 | Damage ratio env 1 min / LSP 2 min, b = 4, 6, 8 | 0.58, 0.63, 0.68 (LSP/env 1.71, 1.58, 1.46) | – | t·G^b `[ASSUMPTION: b illustrative]` | b → 0 gives 0.5 (time ratio) | calculated |
| C3.15 | SpaceX PF damage / env, b = 4, 6, 8 | 0.214, 0.099, 0.046 | – | (5.57/8.19)^b | – | calculated |
| C3.16 | Minutes at MPE equivalent to 1 min at +3 dB, b = 4, 6, 8 | 4, 8, 16 | min | 2^(b/2) | – | calculated |
| C3.17 | Sine sweep 5–100 Hz: octaves; at 4 and 2 oct/min | 4.322; 1.08; 2.16 | oct; min | log2(20) | NUMBERS H2.1 | calculated |
| C3.18 | PF sine lateral/axial; disp at 5 Hz; crossover for 12.7 mm | 1.875/1.750 g; 18.6/17.4 mm; 6.06/5.85 Hz | – | SPX-RPUG Table 4-2 × 1.25 | v/ω route (NUMBERS H2.2) | calculated |
| C3.19 | Quasi-static on 12.378 kg: limit; ×1.25 | 1.21/2.06 kN; 1.52/2.58 kN (12.5/21.25 g) | kN | series baseline 10/17 g | F = m n g0 | calculated |
| C3.20 | TVAC battery: acceptance; PF; margins to rating | 0.0…+27.0; −5.0…+32.0 °C; −5.0 / +13.0 K | °C, K | V1-X06 predicted | GEVS ±10 = ECSS 5 + 5 | calculated |
| C3.21 | TVAC OBC: acceptance; PF; margins to rating; to MCS red | −17.6…+38.0; −22.6…+43.0 °C; +2.4/+22.0 K; −2.6/+27.0 K | °C, K | V1-X06; `mcs/limits.yaml`; OBC allowable −25…+65 °C (S2 X1; review 2026-12-03, was +85 °C assumed) | as above | calculated |
| C3.22 | If simulator ranges are "calculated" (+10 K uncertainty): PF ranges (V1-DR-04) | battery −15…+42 °C; OBC −32.6…+53.0 °C (7.6 K below −25 °C rating) | °C | ECSS-E-ST-31 uncertainty ≥ 10 K | – | calculated |
| C3.23 | TVAC span; cycle; 4-cycle campaign | 65.6 K; 12.19 h; 104.7 h = 4.4 d | – | NUMBERS H4.6–H4.8 assumptions | reproduces H4 | calculated |
| C3.24 | Model trade scores PFM / EM+PFM / QM+FM | 3.00 / 4.10 / 3.45 | – | Table 3.2 `[ASSUMPTION: scores and weights]` | hand weighted sum | calculated |
| C3.25 | Trade sensitivity: one-at-a-time ×0.5/×1.5/×2 flips; random weights wins (n = 10 000, seed 20261201); cost share for PFM-only to win | none; 580 / 6685 / 2735; 64 % | – | Dirichlet(1) | analytic: PFM-only minus EM+PFM = w_cost − (3 × 0.25 + 3 × 0.20) = w_cost − 1.35 with the other weights fixed (sum 0.75); break-even share 1.35/2.10 = 64 % | calculated |

## V1 Chapter 4 — number log

Scripts: `analysis/ch04_shaker_sizing.py`, `analysis/ch04_ait_schedule.py` (run 2026-12-01).

| ID | Quantity | Value | Unit | Inputs | Independent check | Label |
|---|---|---|---|---|---|---|
| C4.1 | Random force at 8.19 grms, m = 25 kg: rms; 3σ | 2.01; 6.02 | kN | V1-X03; `[ASSUMPTION V1-X14: 25 kg moving mass]` | F = m a; matches V1-X14 ≥ 6 kN | calculated |
| C4.2 | Sine peak force at 1.875 g | 0.46 | kN | Ch. 3 | random/sine computed separately; random governs | calculated |
| C4.3 | Random d_rms; 3σ peak-to-peak; v_rms | 0.245 mm; 1.47 mm; 59.2 mm/s | – | ASD/(2πf)^4, ^2 integrals | flat 0.04 g²/Hz case: numerical 0.3207 mm = closed form 0.3207 mm | calculated |
| C4.4 | Share of displacement mean-square below 40 Hz | 83 | % | – | f^−4 weighting | calculated |
| C4.5 | Sine at 5 Hz: displacement; velocity | 18.6 mm 0-pk (37.3 p-p); 0.585 m/s | – | a/ω², a/ω | NUMBERS H2.2 | calculated |
| C4.6 | Crossover for 25.4 mm p-p stroke | 6.06 | Hz | `[ASSUMPTION: stroke]` | d(f_c) = 12.7 mm | calculated |
| C4.7 | Sensitivity: 3σ force at 20 / 25 / 30 kg | 4.82 / 6.02 / 7.23 | kN | – | linear in m | calculated |
| C4.8 | Problem 4.2: 39 kg moving mass: rms; 3σ; sine | 3.13; 9.40; 0.72 | kN | 24 + 9 + 6 kg `[ASSUMPTION: 6 kg fixture]` | – | calculated |
| C4.9 | AIT campaign duration | 85 working days (17.0 weeks) | d | Table 4.3 `[ASSUMPTION: durations]`; TVAC 7 d from 143 h (Ch. 10) | enumerated longest path 85 d, same activities | calculated |
| C4.10 | Critical path | A02 A03 A06–A17 A19 A20 A21 (17 activities) | – | CPM | all zero-float, connected chain | calculated |
| C4.11 | Float: A01, A04, A05; A18 | 11; 6 | d | CPM | LS − ES | calculated |
| C4.12 | Facility days: cleanroom / lab / transport / shaker / TVAC / RF | 57 / 25 / 4 / 5 / 7 / 4 | d | Table 4.3 | sum = 102 activity-days | calculated |
| C4.13 | Environmental block A11–A16 | 22 d (26 %) | d | – | – | calculated |
| C4.14 | Schedule with 20 % / 25 % margin | 102 d (20.4 wk) / 107 d (21.4 wk) | d | `[ASSUMPTION: margin policy]` | – | calculated |
| C4.15 | TVAC slip 10 d; with re-plan | 95 d (+10); 89 d (+4) | d | CPM with availability constraint | slip on zero-float path passes through in full | calculated |
| C4.16 | TVAC shifts | 18 eight-hour shifts; 36 person-shifts; 6.0 per person for 6 people | – | 142.7 h (ch10_tvac.json, rerun 2026-12-04 on the iodine network; was 144.1 h) | ceil(142.7/8) | calculated |
| C4.17 | Problem 4.6: external campaign cost | 98 000 + 50 400 = 148 400 | CAD | `[ASSUMPTION: day rates in problem]` | hand sum | calculated |
| C4.18 | Problem 4.7: A02 = 10 d | duration 80 d; TF(A05) 6 d | d | CPM | – | calculated |
| C4.19 | Problem 4.8: six cycles | 186.1 h; 24 shifts; 48 person-shifts | – | 6 × 21.68 + 56 h (Ch. 10 cycle; review 2026-12-03) | – | calculated |

## NUMBERS — Chapter 5: Cleanliness, contamination control and ESD

Generated by `analysis/ch05_contamination.py` on 2026-12-04. Rerun the script to regenerate this file; the chapter text quotes these values exactly.

Assumptions are marked in the Inputs column. The molecular-deposit values are a first-order budget for teaching; P1 owns the optical allowable.

| ID | Quantity | Value | Unit | Inputs | Independent check | Label |
|---|---|---|---|---|---|---|
| C5.1.1 | Battery, MCS red-high (0x0407) minus 70 / 60 °C bake | -25 / -15 | K | 45 °C (limit); LSP-317 70 °C/3 h, 60 °C/6 h | sign gives pass/fail; each limit read from config or datasheet | calculated |
| C5.1.2 | Battery, BPX discharge maximum minus 70 / 60 °C bake | -10 / +0 | K | 60 °C (rating); LSP-317 70 °C/3 h, 60 °C/6 h | sign gives pass/fail; each limit read from config or datasheet | calculated |
| C5.1.3 | Imager, TriScape100 survival maximum minus 70 / 60 °C bake | -5 / +5 | K | 65 °C (rating); LSP-317 70 °C/3 h, 60 °C/6 h | sign gives pass/fail; each limit read from config or datasheet | calculated |
| C5.1.4 | S-band PA, MCS red-high (0x050F) minus 70 / 60 °C bake | -5 / +5 | K | 65 °C (limit); LSP-317 70 °C/3 h, 60 °C/6 h | sign gives pass/fail; each limit read from config or datasheet | calculated |
| C5.1.5 | Gyro, MCS red-high (0x0273) minus 70 / 60 °C bake | -10 / +0 | K | 60 °C (limit); LSP-317 70 °C/3 h, 60 °C/6 h | sign gives pass/fail; each limit read from config or datasheet | calculated |
| C5.1.6 | OBC, MCS red-high (0x0406) minus 70 / 60 °C bake | +0 / +10 | K | 70 °C (limit); LSP-317 70 °C/3 h, 60 °C/6 h | sign gives pass/fail; each limit read from config or datasheet | calculated |
| C5.1.7 | Wheels, MCS red-high (0x0218) minus 70 / 60 °C bake | +0 / +10 | K | 70 °C (limit); LSP-317 70 °C/3 h, 60 °C/6 h | sign gives pass/fail; each limit read from config or datasheet | calculated |
| C5.2 | Activation energy implied by LSP 70 °C/3 h = 60 °C/6 h | 65.9 | kJ/mol | LSP-317 Table 1 pair, Arrhenius rate | check: rate ratio exp(Ea/R(1/T2-1/T1)) returns 2.000 | calculated |
| C5.3 | Battery bake at 40 °C: duration equivalent to 70 °C/3 h | 27.4 | h | Ea from C5.2; V1-X08 battery bake 40 °C [ASSUMPTION: same Ea for the battery's materials] | rule of thumb x2 per 10 K: 3 h x 2^3 = 24 h (12 % lower) | calculated |
| C5.4 | Battery bake temperature margin to BPX 45 °C charge maximum | 5 | K | GS-BPX | – | calculated |
| C5.5 | Condensable mass able to leave the 40 g of materials (CVCM 0.1 %) | 40 | mg | m_nm 40 g, CVCM 0.1 % | dimensional: g x (-) = g | calculated |
| C5.6 | Deposit on window, no bake: areal mass | 80 | µg/cm² | F 0.02, s 1, A 10 cm² | limit F -> 0 gives 0; linear in m, CVCM, F, s | calculated |
| C5.7 | Deposit thickness, no bake | 0.80 | µm | rho 1 g/cm³ | 1 µg/cm² = 10 nm at 1 g/cm³ | calculated |
| C5.8 | Transmission loss at 443 nm, no bake | 14.8 | % | k 0.2 /µm | thin-film limit k·d = 16.0 % (exp form lower) | calculated |
| C5.9 | Deposit after bake (10 % of condensables left): areal mass | 8 | µg/cm² | C5.6 x 0.10 | – | calculated |
| C5.10 | Transmission loss at 443 nm after bake | 1.59 | % | C5.9 | thin-film limit 1.60 % | calculated |
| C5.11 | Allowable deposit for 2 % loss at 443 nm | 10.1 | µg/cm² | k 0.2 /µm; allowable 2 % [ASSUMPTION] | d = -ln(0.98)/k = 0.101 µm | calculated |
| C5.12 | Ratio allowable / after-bake deposit | 1.26 | – | C5.11 / C5.9 | > 1 passes | calculated |
| C5.13 | After-bake loss for k = 0.05/0.1/0.2/0.5/1.0 per µm | 0.40 / 0.80 / 1.59 / 3.92 / 7.69 | % | C5.9 deposit | monotonic in k | calculated |
| C5.14 | Absorption coefficient at which the after-bake deposit uses the whole 2 % allowance | 0.25 | 1/µm | C5.9 | k_crit x d1 = 0.0202 | calculated |
| C5.15 | FPA decontamination target above the FPA red-high | 32.5 | K | tc_catalog +50 °C; limits 0x0408 red-high 17.5 °C | manual 03_tcs: the bake 'will breach the red high' | calculated |
| C5.16 | FPA operating set point (default) | -15 | °C | tcs.yaml fpa_envelope | read | read |
| C5.17.2 | HBM discharge at 2 kV: energy / peak current | 0.20 mJ / 1.33 A |  | C 100 pF, R 1.5 kΩ | E = Q V / 2 with Q = C V | calculated |
| C5.17.4 | HBM discharge at 4 kV: energy / peak current | 0.80 mJ / 2.67 A |  | C 100 pF, R 1.5 kΩ | E = Q V / 2 with Q = C V | calculated |
| C5.17.8 | HBM discharge at 8 kV: energy / peak current | 3.20 mJ / 5.33 A |  | C 100 pF, R 1.5 kΩ | E = Q V / 2 with Q = C V | calculated |
| C5.18 | HBM discharge time constant | 150 | ns | RC | dimensional: Ω·F = s | calculated |
| C5.19 | Battery SoC above which the unregulated bus exceeds 30 V | 62.5 | % | eps.yaml linear OCV 24.0-33.6 V | V(62.5 %) = 24.0 + 0.096 x 62.5 = 30.0 V | calculated |
| C5.20 | Bus voltage at the 90 % separation SoC | 32.64 | V | simulation.yaml eps.initial.soc_pct | below the 33.4 V cap | calculated |
| C5.21 | Bus voltage range (empty battery to cap) | 24.0 – 33.4 | V | eps.yaml, BUS_CAP_V | read | read |
| C5.22 | Iodine thruster operating maximum minus 70 / 60 °C bake | -20 / -10 | K | satsearch NPT30-I2-1U listing: -40 to +50 °C operating; no storage limit listed | subtraction | calculated |
| C5.23 | Nominal iodine flow at N1 | 0.070 | mg/s | prop.yaml thrust_n / (isp_s g0) | paper: typical 0.07 mg/s | calculated |
| C5.24.70 | Iodine at 70.0 °C: vapour pressure / release rate / release over 3.0 h (LSP 70 °C bake) | 1.063 kPa / 77.2 mg/h / 232 mg |  | prop.yaml vapour fit; open-orifice law [ASSUMPTION, upper bound] | fit gives 1.95 kPa at 80 °C (note §7) | calculated |
| C5.24.60 | Iodine at 60.0 °C: vapour pressure / release rate / release over 6.0 h (LSP 60 °C bake (option a)) | 0.557 kPa / 40.5 mg/h / 243 mg |  | prop.yaml vapour fit; open-orifice law [ASSUMPTION, upper bound] | fit gives 1.95 kPa at 80 °C (note §7) | calculated |
| C5.24.45 | Iodine at 45.0 °C: vapour pressure / release rate / release over 18.4 h (45 °C bake, Arrhenius-equivalent duration) | 0.196 kPa / 14.2 mg/h / 262 mg |  | prop.yaml vapour fit; open-orifice law [ASSUMPTION, upper bound] | fit gives 1.95 kPa at 80 °C (note §7) | calculated |
| C5.24.tvac | Iodine at 42.0 °C: vapour pressure / release rate / release over 1.0 h (TVAC two-zone hot plateau, reservoir node (Ch. 10)) | 0.157 kPa / 11.4 mg/h / 11 mg |  | prop.yaml vapour fit; open-orifice law [ASSUMPTION, upper bound] | fit gives 1.95 kPa at 80 °C (note §7) | calculated |
| C5.25 | Check: fit at 80 °C | 1.95 | kPa | prop.yaml vapour_a, vapour_b_k | note §7 1.95 kPa | calculated |
| P5.1 | Material screening against TML ≤ 1.0 %, CVCM ≤ 0.1 % | A:accept, B:reject, C:reject, D:accept, E:accept |  | problem data | – | calculated |
| P5.2 | Particles ≥ 5 µm settling on a 30 mm aperture in 40 days at 2000 /m²/day | 57 | particles | problem data | rate x area x time | calculated |
| P5.2b | Same with the aperture cover on except for 8 h of access | 0.5 | particles | problem data | scales with exposed time | calculated |
| P5.3 | Bake at 45 °C equivalent to 70 °C/3 h (unit limited to 50 °C) | 18.4 | h | C5.2 | x2 per 10 K: 3 x 2^2.5 = 17.0 h | calculated |
| P5.4 | FPA set point to decontamination target span | 65 | K | C5.15, C5.16 | – | calculated |
| P5.7 | After-bake deposit and loss with F = 0.05 | 20 µg/cm² / 3.92 % |  | C5.9 with F 0.05 | scales with F | calculated |
| P5.8 | HBM energy at 8 kV relative to 2 kV | 16 | – | E ∝ V² | (8/2)² = 16 | calculated |

## NUMBERS — Chapter 6: Handling, storage and transport

Generated by `analysis/ch06_handling_transport.py` on 2026-12-04. Rerun the script to regenerate this file; the chapter text quotes these values exactly.

Assumptions are marked in the Inputs column. ECSS-E-ST-32-10 factors apply to the spacecraft structure, not to GSE (clause 4.1.2a).

| ID | Quantity | Value | Unit | Inputs | Independent check | Label |
|---|---|---|---|---|---|---|
| C6.1 | Lifted mass, EOSAT-1 wet in handling fixture | 16.38 | kg | 12.378 kg wet + 4.0 kg fixture [ASSUMPTION] | – | calculated |
| C6.2 | Weight of lifted assembly | 160.6 | N | m g0 | 16.378 x 9.807 | calculated |
| C6.3 | Static tension per sling, two legs at 60° from horizontal | 92.7 | N | W/(2 sin 60°) | 90° limit gives W/2 = 80.3 N | calculated |
| C6.4 | Hoisting test load per sling attachment (KQ = 2) | 185.5 | N | ECSS-E-ST-32-10 Table 4-2 KQ 2 | – | calculated |
| C6.5 | Peak tension in remaining sling after loss of one leg (swing from 30°) | 203.6 | N | T = W(3 − 2 cos θ0), θ0 = 30° [point-mass pendulum] | numerical pendulum integration 203.6 N; limit θ0 → 0 gives W | calculated |
| C6.6 | Fail-safe test load (KQ = 1) relative to nominal hoisting test load | 1.10 | – | C6.5 / C6.4 | > 1 means the sling-loss case governs | calculated |
| C6.7b | Load per lug screw, sling-loss case shared by two screws | 102 | N | C6.5 / 2 | – | calculated |
| C6.7 | Yield load of one M6 A4-70 screw | 9.04 | kN | As 20.1 mm², Rp0.2 450 MPa | σ·A | calculated |
| C6.8 | Margin of safety, 2 × M6 lug screws on the sling-loss load, FOS 3 on yield | 28.6 | – | C6.5/2 per screw | MoS = F_y/(FOS F) − 1 | calculated |
| C6.9 | Fixture proof load at 2 × rated working load (25 kg rating) | 490 | N | [ASSUMPTION: project rule, 2 x rated load] | rated load exceeds lifted mass 16.40 kg | calculated |
| C6.10b | Pulse duration × natural frequency, isolator / hard-mount | 0.09 / 1.8 | – | 6 ms; 15 Hz, 300 Hz | << 1 impulsive, > 1 quasi-static | calculated |
| C6.10 | Peak acceleration of spacecraft on 15 Hz isolators, 15 g 6 ms floor shock | 4.72 | g | f 15 Hz, ζ 0.10, half-sine [ASSUMPTION] | impulsive upper bound ΔV·ω_n = 4 A T f_n = 5.4 g; finite pulse and damping lower it | calculated |
| C6.11 | Same shock, spacecraft hard-mounted (300 Hz, ζ 0.05) | 19.4 | g | same input | quasi-static limit → A (×1 to ×2) | calculated |
| C6.12a | Isolated transport load × local transport and storage (KQ 2) | 9.43 | g | ECSS-E-ST-32-10 Table 4-2 | compare with QS 10 g axial | calculated |
| C6.12b | Isolated transport load × other transport (KQ 1.4) | 6.60 | g | ECSS-E-ST-32-10 Table 4-2 | compare with QS 10 g axial | calculated |
| C6.13 | Hard-mounted transport load × 1.4 against 10 g axial QS limit | 2.71 | – | C6.11; QS 10 g (series baseline) | > 1: not enveloped by the launch design load | calculated |
| C6.14 | Dew point of cleanroom air at 25 °C, 65 % RH (sealed into container) | 18.0 | °C | SPX-RPUG processing limits; Magnus a 17.62, b 243.12 °C | RH 100 % returns dew point = T | calculated |
| C6.15 | Dew point at 20 °C, 30 % RH | 1.9 | °C | lower processing humidity | – | calculated |
| C6.16 | Separation timer (deployables and transmitters inhibited until expiry) | 30 | min | simulation.yaml phases.separation_timer_s 1800 | CDS 30 min deployables: margin 0 min | calculated |
| C6.16b | Timer error from 12 ppm OBC clock drift over 1800 s | 0.0216 | s | series baseline clock drift 12 ppm | 1800 × 12e-6 | calculated |
| C6.17 | UHF beacon start minus CDS 45 min RF limit | -14 | min | V1-X16 (≈31 min); CDS-14.1 | negative = deviation needing a waiver | calculated |
| C6.18 | Non-switchable load if the inhibits are bypassed (OBC + receiver) | 7.5 | W | eps.yaml 6.0 + 1.5 W | – | calculated |
| C6.19 | Time to drain the battery from 90 % SoC through that load | 12.0 | h | 100 Wh x 0.90 / 7.5 W | energy / power | calculated |
| C6.20 | Energy at the 50 % storage SoC | 50 | Wh | [ASSUMPTION: storage SoC 50 %, S3 owns] | – | calculated |
| C6.21 | Battery voltage at 50 % SoC | 28.8 | V | eps.yaml linear OCV | midpoint = 28.8 V nominal | calculated |
| C6.22 | SoC change for a 0.3 V fall in open-circuit voltage | 3.1 | % | linear OCV 0.096 V per % | – | calculated |
| P6.1 | Two-point lift, 6 kg fixture, 60° slings: test load per attachment (KQ 2) / sling-loss peak | 208 N / 229 N |  | C6.4, C6.5 method | – | calculated |
| P6.3 | Road trip 600 km at 60 km/h average: duration | 10 | h | problem data | – | calculated |
| P6.3b | Isolated peak with ζ = 0.25 (same 15 Hz isolator) | 4.34 | g | C6.10 with ζ 0.25 | damping lowers the peak slightly for this pulse | calculated |

## NUMBERS — Chapter 7: EGSE and test software

Generated by `analysis/ch07_egse.py` on 2026-12-04. Rerun the script to regenerate this file; the chapter text quotes these values exactly.

The procedure audit ran on the configuration at the time of writing; rerunning after a configuration change may change C7.6 and C7.7.

| ID | Quantity | Value | Unit | Inputs | Independent check | Label |
|---|---|---|---|---|---|---|
| C7.1 | COM-001 steps extracted by the MCS markdown adapter (commands / GO-NO-GO) | 10 / 7 |  | smo_common.procedures.markdown_steps | adapter problems reported: 0 | calculated |
| C7.2 | Verify lines in COM-001 | 14 |  | eps_checkout.md | count by regex on **Verify:** | calculated |
| C7.3 | Verify lines convertible to tlm_check steps / left as operator checks | 7 / 7 |  | name-ID pairs all agree with telemetry/parameters.yaml | sum = C7.2 | calculated |
| C7.4 | tlm_check steps generated (a range gives two checks) | 11 |  | C7.3 | – | calculated |
| C7.5 | COM-001 verifications on the bench as is / with a solar array simulator / orbit only | 6 / 8 / 0 |  | step classification in this script | sum = C7.2 | calculated |
| C7.6 | Procedures scanned / audit findings | 73 / 0 |  | sim/tools/procedure_audit.py (output redirected) | procedure_index lists 73 | calculated |
| C7.7 | TC catalogue entries / TM parameters / in HK / on demand | 233 / 459 / 324 / 129 |  | audit summary | HK + on-demand ≤ catalogue | calculated |
| C7.14 | XTCE MetaCommands / catalogue commands / names in one but not the other | 220 / 220 / 0 |  | xtce/eosat1.xml; commands/tc_catalog.yaml | set difference empty | calculated |
| C7.15 | XTCE Parameter elements / of which packet-header fields (CCSDS, PUS, SID) | 472 / 13 |  | xtce/eosat1.xml | 472 − 13 = 459 vs 459 in parameters.yaml | calculated |
| C7.8b | BATTERY cold plateau minus flight red-low / yellow-low | -5.0 / -7.0 | K | plateau -5.0 °C (H3); limits.yaml | negative = alarm in flight limit set | calculated |
| C7.9b | BATTERY cold plateau margin to AIT red-low | +5.0 | K | AIT red-low -10.0 °C (V1-X15) | must exceed chamber tolerance 2.0 K | calculated |
| C7.10b | BATTERY hot plateau margin to flight yellow-high | +8.0 | K | plateau 32.0 °C | positive = no hot alarm | calculated |
| C7.8o | OBC cold plateau minus flight red-low / yellow-low | -2.6 / -12.6 | K | plateau -22.6 °C (H3); limits.yaml | negative = alarm in flight limit set | calculated |
| C7.9o | OBC cold plateau margin to AIT red-low | +2.4 | K | AIT red-low -25.0 °C (V1-X15) | must exceed chamber tolerance 2.0 K | calculated |
| C7.10o | OBC hot plateau margin to flight yellow-high | +17.0 | K | plateau 43.0 °C | positive = no hot alarm | calculated |
| C7.11 | FPA decontamination (+50 °C) above FPA red-high, expected alarm in TVAC bake | 32.5 | K | tc_catalog; limits 0x0408 | same as C5.15 | calculated |
| C7.12 | Raw TM archive for 143 h of TVAC at 16 kbit/s | 1028 | MB | ttc.yaml LOW; ch10_tvac.json | 16 000/8 B/s × 513791 s | calculated |
| C7.13 | Same with HIGH tier 128 kbit/s throughout (upper bound) | 8221 | MB | ×8 | – | calculated |
| P7.6 | Archive for a 14-day campaign at 16 kbit/s, 3 copies | 7.3 | GB | problem data | – | calculated |

## NUMBERS — Chapter 8: Electrical integration and functional tests

Generated by `analysis/ch08_electrical.py` on 2026-12-04. Rerun the script to regenerate this file; the chapter text quotes these values exactly.

Assumptions are marked in the Inputs column. Power values are configuration values; measured currents in AIT replace them.

| ID | Quantity | Value | Unit | Inputs | Independent check | Label |
|---|---|---|---|---|---|---|
| C8.1.0 | Step 0: Separation switches released: OBC + S-band receiver (non-switchable) | 7.5 W / 0.260 A |  | eps.yaml, aocs.yaml control.modes, at 28.8 V | I at 24.0 V 0.312 A; at 33.4 V 0.225 A | calculated |
| C8.1.1 | Step 1: TX on, LOW tier into RF load (LEOP-004 state) | 12.5 W / 0.434 A |  | eps.yaml, aocs.yaml control.modes, at 28.8 V | I at 24.0 V 0.521 A; at 33.4 V 0.374 A | calculated |
| C8.1.2 | Step 2: AOCS suite line on, AOCS MODE_OFF (LEOP-007 step 3) | 13.5 W / 0.469 A |  | eps.yaml, aocs.yaml control.modes, at 28.8 V | I at 24.0 V 0.562 A; at 33.4 V 0.404 A | calculated |
| C8.1.3 | Step 3: DETUMBLE commanded (LEOP-007 step 5) | 16.5 W / 0.573 A |  | eps.yaml, aocs.yaml control.modes, at 28.8 V | I at 24.0 V 0.688 A; at 33.4 V 0.494 A | calculated |
| C8.1.4 | Step 4: Wheels enabled, NOMINAL (COM-004) | 21.5 W / 0.747 A |  | eps.yaml, aocs.yaml control.modes, at 28.8 V | I at 24.0 V 0.896 A; at 33.4 V 0.644 A | calculated |
| C8.1.5 | Step 5: Payload line on, STANDBY (COM-009) | 23.9 W / 0.830 A |  | eps.yaml, aocs.yaml control.modes, at 28.8 V | I at 24.0 V 0.996 A; at 33.4 V 0.716 A | calculated |
| C8.1.6 | Step 6: FPA cooler on (COM-010) | 38.9 W / 1.351 A |  | eps.yaml, aocs.yaml control.modes, at 28.8 V | I at 24.0 V 1.621 A; at 33.4 V 1.165 A | calculated |
| C8.1.7 | Step 7: FINE_POINT (COM-012 step 1) | 44.9 W / 1.559 A |  | eps.yaml, aocs.yaml control.modes, at 28.8 V | I at 24.0 V 1.871 A; at 33.4 V 1.344 A | calculated |
| C8.1.8 | Step 8: Payload IMAGING (COM-012 step 4) | 48.0 W / 1.667 A |  | eps.yaml, aocs.yaml control.modes, at 28.8 V | I at 24.0 V 2.000 A; at 33.4 V 1.437 A | calculated |
| C8.1.9 | Step 9: TX HIGH tier for dump (COM-012 step 8) | 54.0 W / 1.875 A |  | eps.yaml, aocs.yaml control.modes, at 28.8 V | I at 24.0 V 2.250 A; at 33.4 V 1.617 A | calculated |
| C8.2 | Steady NOMINAL ground configuration (TX LOW continuous, payload STANDBY) | 23.9 | W | 6.0 + 1.5 + 5.0 + 9.0 + 2.4 | power_budget.py nominal orbit-average 22.6 W with TX duty 3.77 W: 23.9 − (5.0 − 3.77) = 22.67 W | calculated |
| C8.3 | Peak ground load (step 9) relative to the 28.8 W sizing load in eps.yaml | 1.88 | – | C8.1.9 / 28.8 W | – | calculated |
| C8.4 | Pass band on the step-0 current at 28.8 V (±10 % of power, telemetry or EGSE ammeter) | 0.234 – 0.286 | A | [ASSUMPTION: ±10 %] | – | calculated |
| C8.5.0 | OBC: current at 24.0 V vs yellow / red high | 0.250 vs 1.8 / 2.0 | A | 6.0 W; limits.yaml 0x118 | margin to yellow +620% | calculated |
| C8.5.1 | TTC RX: current at 24.0 V vs yellow / red high | 0.062 vs 0.25 / 0.3 | A | 1.5 W; limits.yaml 0x119 | margin to yellow +300% | calculated |
| C8.5.2 | TTC TX (HIGH): current at 24.0 V vs yellow / red high | 0.458 vs 0.9 / 1.0 | A | 11.0 W; limits.yaml 0x11a | margin to yellow +96% | calculated |
| C8.5.3 | Payload (IMAGING): current at 24.0 V vs yellow / red high | 0.229 vs 2.2 / 2.5 | A | 5.5 W; limits.yaml 0x11b | margin to yellow +860% | calculated |
| C8.5.4 | FPA cooler: current at 24.0 V vs yellow / red high | 0.625 vs 0.8 / 1.0 | A | 15.0 W; limits.yaml 0x11c | margin to yellow +28% | calculated |
| C8.5.5 | Battery heater: current at 24.0 V vs yellow / red high | 0.333 vs 0.4 / 0.5 | A | 8.0 W; limits.yaml 0x11d | margin to yellow +20% | calculated |
| C8.5.6 | OBC heater: current at 24.0 V vs yellow / red high | 0.167 vs 0.25 / 0.3 | A | 4.0 W; limits.yaml 0x11e | margin to yellow +50% | calculated |
| C8.5.7 | AOCS suite (FINE_POINT): current at 24.0 V vs yellow / red high | 0.625 vs 0.7 / 0.8 | A | 15.0 W; limits.yaml 0x11f | margin to yellow +12% | calculated |
| C8.6b | AOCS suite FINE_POINT margin to yellow at the 27.7 V EPS-safe bus level | +29% | – | simulation.yaml eps_safe_v 27.7 V | 15 W / 27.7 V = 0.542 A | calculated |
| C8.6 | Smallest margin of worst-case line current to its yellow-high | AOCS suite (FINE_POINT): +12% |  | C8.5 | – | calculated |
| C8.7 | Resistance of AWG 24 copper | 84.0 | mΩ/m | ρ 1.72e-8 Ω m; AWG diameter law | tables quote ≈ 84 mΩ/m | calculated |
| C8.8 | Round-trip drop, 0.5 m AWG 24 pair, TX HIGH at 24.0 V | 39 | mV | C8.7, 0.458 A | I R | calculated |
| C8.9 | EGSE supply current limit for the full-load step (120 % of 54.0 W at 24.0 V) | 2.70 | A | C8.1.9 | – | calculated |
| C8.10 | EGSE current limit for first power-on (120 % of step 0 at 24.0 V) | 0.375 | A | C8.1.0 | a short draws the limit, not the supply's full rating | calculated |
| C8.11 | Commissioning steps in COM-001…COM-013 | 112 |  | 13 procedure files | sum of per-procedure counts | calculated |
| C8.12 | Steps runnable on the bench / with stimulus / orbit only | 76 / 28 / 8 |  | classification table in this script | shares 68% / 25% / 7% | calculated |
| C8.13 | TC lines / Verify lines in ground-runnable steps (G + S) | 215 / 275 |  | regex on **TC:** / **Verify:** | orbit-only steps hold 12 TC, 17 verifies | calculated |
| C8.14 | Estimated CPT duration (setup 60 min, 1 min per TC, 0.5 min per verification) | 6.9 | h | [ASSUMPTION: unit times] | order of a working day | calculated |
| C8.15.1 | Bench integration and safe-to-mate power-ons | 90.0 | h | [ASSUMPTION: campaign schedule] | – | calculated |
| C8.15.2 | CPTs (4 off) | 27.5 | h | [ASSUMPTION: campaign schedule] | – | calculated |
| C8.15.3 | LPTs around vibration (6 off, 2 h) | 12.0 | h | [ASSUMPTION: campaign schedule] | – | calculated |
| C8.15.4 | TVAC powered (90 % of 143 h) | 128.4 | h | [ASSUMPTION: campaign schedule] | – | calculated |
| C8.15.5 | EMC and RF self-compatibility | 16.0 | h | [ASSUMPTION: campaign schedule] | – | calculated |
| C8.15.6 | Deployment, mass properties, alignment | 8.0 | h | [ASSUMPTION: campaign schedule] | – | calculated |
| C8.15.7 | System validation and end-to-end tests | 48.0 | h | [ASSUMPTION: campaign schedule] | – | calculated |
| C8.15.8 | Launch-site checks | 6.0 | h | [ASSUMPTION: campaign schedule] | – | calculated |
| C8.16 | Powered hours accumulated in the campaign | 336 | h | sum C8.15 | GEVS 2.3.4 baseline 1000 h | calculated |
| C8.17 | Fraction of GEVS 1000 h baseline / 350 h failure-free window | 0.34 / 0.96 | – | C8.16 | – | calculated |
| C8.18 | Hours in vacuum relative to GEVS 200 h in-vacuum share | 0.64 | – | C8.15.4 | – | calculated |
| C8.19 | Total with a 500 h elevated-temperature burn-in (GEVS App. B 2.3.4 option) | 836 | h | C8.16 + 500 | – | calculated |
| C8.7b | Resistance of 0.5 m of AWG 24 | 42 | mΩ | C8.7 | – | calculated |
| C8.14b | CPT duration increase if each verification takes 1 min | 2.3 | h | C8.13 | – | calculated |
| C8.18b | Extra vacuum hours to reach the GEVS 200 h share | 71.6 | h | C8.15.4 | = 3.0 days | calculated |
| C8.20 | Return to structure, link open, three RC-tied boards (510 kΩ, 510 kΩ, 1 MΩ) | 203 | kΩ | published option-sheet examples [ISIS-EPS-OS, RL-RW-ICD]; illustrative stack | limits: one board alone 510 kΩ; n equal boards R/n | calculated |
| C8.21 | CAN bus resistance, power off, two 120 Ω terminations | 60 | Ω | 120 Ω per termination (ISO 11898-2) | three terminations would read 40 Ω | calculated |
| C8.22 | Pack energy by S3's arithmetic / excess over the 100 Wh figure | 100.8 / 0.8 | Wh | 3.5 Ah cell capacity (S3 Ch. 6) x eps.yaml voltage_nom; CP-6UCDS-1.0 §3.1.5 figure | eps.yaml capacity_wh 100 Wh | calculated |
| C8.23 | State of charge at which 100.8 Wh stores 100 Wh | 99.2 | % | C8.22 | below 100 % | calculated |
| P8.2 | Bus current after steps 0–3 at 28.8 V | 0.260 / 0.434 / 0.469 / 0.573 | A | C8.1 | – | calculated |
| P8.2b | Step-3 pass band at ±10 % | 0.516 – 0.630 | A | C8.1.3 | – | calculated |
| P8.2c | Extra load implied by a 0.70 A reading at step 3 | 3.7 | W | 0.70 A × 28.8 V − 16.5 W | – | calculated |
| P8.1 | TX LOW / RX line currents at 28.8 V | 0.174 / 0.052 | A | eps.yaml | – | calculated |
| P8.5b | Hours after a repair at 250 h within the campaign plan / extra needed for 100 h failure-free | 86 / 14 | h | C8.16 | – | calculated |
| P8.7 | FPA cooler current at 27.7 V / margin to 0.8 A yellow | 0.542 A / +48% |  | limits 0x011C | – | calculated |
| P8.5 | Campaign hours without burn-in vs 1000 h | 336 h (34%) |  | C8.16 | – | calculated |
| P8.6 | LPT with 20 TCs and 30 verifications, 30 min setup | 1.08 | h | unit times of C8.14 | < 2 h | calculated |

## V1 Chapter 9 — number log

Generated by `analysis/ch09_mechanical.py` (rerun to refresh). Inputs: NUMBERS.md H1/H2 profiles (GEVS Table 2.4-4, SPX-RPUG Table 4-6 and 4-2), GEVS Table 2.2-2 factors and §1.13 tolerances, S1 E-07/E-12/E-13 (first-mode goal 100 Hz, Q = 10, imager bracket 300 Hz). Assumptions: 12.7 mm 0-pk shaker stroke and 25 kg moving mass (V1-X14); abort at ±6 dB (test-house practice); synthetic post-test SDOF (92 Hz, Q 8).

| ID | Value | Unit | Inputs | Independent check | Label |
|---|---|---|---|---|---|
| R.env_grms | 8.19 | grms | max(2 x RPUG MPE, GEVS 2.4-4) | closed form on dense break points 8.189; NUMBERS H1.5 8.19 | calculated |
| R.wm_band_lo_hz | 59.9 | Hz | crossing | H1.6 59.9 Hz | calculated |
| R.wm_band_hi_hz | 667 | Hz | crossing | H1.6 667 Hz | calculated |
| R.wm_band_share_pct | 35 | % | integral of envelope inside 59.9-667 Hz / total | between 0 and 100 | calculated |
| R.env_asd_100hz | 0.0400 | g2/Hz | envelope | read off profile | calculated |
| R.env_asd_200hz | 0.0400 | g2/Hz | envelope | read off profile | calculated |
| R.env_asd_300hz | 0.0400 | g2/Hz | envelope | read off profile | calculated |
| R.env_asd_2000hz | 0.0129 | g2/Hz | envelope | read off profile | calculated |
| R.tol_grms_lo | 7.37 | grms | -10 % (GEVS 1.13) | rms band | calculated |
| R.tol_grms_hi | 9.01 | grms | +10 % (GEVS 1.13) | rms band | calculated |
| R.tol_3db_factor | 1.995 | - | +3 dB on ASD | x1.995, i.e. x sqrt(2) on grms | calculated |
| R.abort_6db_grms_if_whole_band | 16.3 | grms | [ASSUMPTION] abort line +6 dB applied over the whole band | x2.0 in grms | calculated |
| R.runup_12db_grms | 2.06 | grms | -12 dB level | grms scales by 10^(dB/20) | calculated |
| R.runup_6db_grms | 4.10 | grms | -6 dB level | grms scales by 10^(dB/20) | calculated |
| R.runup_3db_grms | 5.80 | grms | -3 dB level | grms scales by 10^(dB/20) | calculated |
| R.runup_0db_grms | 8.19 | grms | 0 dB level | grms scales by 10^(dB/20) | calculated |
| R.input_disp_rms_mm | 0.245 | mm rms | sqrt(int ASD/(2 pi f)^4) x g0 | dominated by 20 Hz end | calculated |
| R.input_disp_3sig_pp_mm | 1.47 | mm p-p | 2 x 3 sigma | far below a 25.4 mm stroke | calculated |
| R.input_disp_check_20hz_mm | 0.393 | mm rms | ASD(20) x 20 Hz band lumped at 20 Hz | same order as integral | calculated |
| R.miles_100hz_q10_grms | 7.9 | grms | Miles, fn=100 Hz, Q=10 | numerical SDOF 7.84 grms (-1.0 %) | calculated |
| R.miles_100hz_q10_3sig_g | 24 | g | 3 x Miles | Gaussian 99.73 % | calculated |
| R.miles_100hz_q25_grms | 12.5 | grms | Miles, fn=100 Hz, Q=25 | numerical SDOF 12.47 grms (-0.5 %) | calculated |
| R.miles_100hz_q25_3sig_g | 38 | g | 3 x Miles | Gaussian 99.73 % | calculated |
| R.miles_200hz_q10_grms | 11.2 | grms | Miles, fn=200 Hz, Q=10 | numerical SDOF 11.20 grms (-0.1 %) | calculated |
| R.miles_200hz_q10_3sig_g | 34 | g | 3 x Miles | Gaussian 99.73 % | calculated |
| R.miles_300hz_q10_grms | 13.7 | grms | Miles, fn=300 Hz, Q=10 | numerical SDOF 13.74 grms (+0.1 %) | calculated |
| R.miles_300hz_q10_3sig_g | 41 | g | 3 x Miles | Gaussian 99.73 % | calculated |
| R.miles_300hz_q25_grms | 21.7 | grms | Miles, fn=300 Hz, Q=25 | numerical SDOF 21.69 grms (-0.1 %) | calculated |
| R.miles_300hz_q25_3sig_g | 65 | g | 3 x Miles | Gaussian 99.73 % | calculated |
| R.rel_disp_100hz_3sig_mm | 0.59 | mm 0-pk | 3 x grms g0/(2 pi f)^2 | pseudo-static | calculated |
| R.qs_lateral_test_g | 21.25 | g | 1.25 x 17 g (EOSAT1_SERIES_BASELINE) | protoflight factor GEVS Table 2.2-2 | calculated |
| R.shaker_force_random_kN | 6.02 | kN | 25 kg x 3 sigma input | H1.8 and V1-X14 6 kN | calculated |
| R.cycles_100hz_60s | 6000 | cycles | fn x 60 s | fatigue exposure per axis | calculated |
| S.pf_level_lat_g | 1.875 | g | 1.25 x 1.5 g lateral (RPUG Table 4-2) | GEVS Table 2.2-2 factor | calculated |
| S.pf_level_ax_g | 1.75 | g | 1.25 x 1.4 g axial |  | calculated |
| S.sweep_min | 1.08 | min | 5-100 Hz at 4 oct/min | 4.322 oct; H2.1 | calculated |
| S.disp_5hz_mm | 18.6 | mm 0-pk | a/(2 pi f)^2 | v/omega route 18.63 mm | calculated |
| S.vel_5hz_m_s | 0.585 | m/s 0-pk | a/omega | typical shaker limit ~1-2 m/s | calculated |
| S.crossover_hz | 6.06 | Hz | 12.7 mm 0-pk [ASSUMPTION stroke] | d(fc) = 12.70 mm | calculated |
| S.gevs_limit_f1_hz | 150 | Hz | 1.5 x 100 Hz (GEVS App. B 2.4.3) | H2.4 | calculated |
| S.s1_goal_f1_hz | 100 | Hz | S1 E-07 design goal | below 150 Hz => sine test planned | read (S1) |
| S.resp_100hz_q10_g | 18.8 | g | Q x 1.875 g | exact transmissibility 18.84 g | calculated |
| S.notch_q10_db | 0.0 | dB | limit 21.25 g | 0 if no notch needed | calculated |
| S.resp_100hz_q25_g | 46.9 | g | Q x 1.875 g | exact transmissibility 46.91 g | calculated |
| S.notch_q25_db | -6.9 | dB | limit 21.25 g | 0 if no notch needed | calculated |
| S.sweep_6oct_min | 0.72 | min | 5-100 Hz at 6 oct/min | faster sweep lowers overstress | calculated |
| S.t_halfpower_4oct_s | 2.06 | s | log2(1+1/Q)/rate | 206 cycles at 100 Hz | calculated |
| G.sweep_5_2000_2oct_min | 4.32 | min | 5-2000 Hz at 2 oct/min, 0.1 g [V1-X04 <=3 oct/min] | 8.64 oct | calculated |
| G.sweep_5_2000_3oct_min | 2.88 | min | at 3 oct/min |  | calculated |
| G.t_halfpower_2oct_s | 4.13 | s | time in half-power band, Q=10, 2 oct/min | 413 cycles at 100 Hz | calculated |
| G.criterion_freq_100hz_hz | 10 | Hz | 10 % of 100 Hz (RPUG Table 6-3) |  | calculated |
| G.synth_pre_peak_hz | 99.8 | Hz | synthetic SDOF 100 Hz, Q 10 |  | calculated |
| G.synth_post_peak_hz | 91.6 | Hz | synthetic SDOF 92 Hz, Q 8 |  | calculated |
| G.synth_freq_shift_pct | -8.1 | % | peak frequency change | pass if |.| < 10 % | calculated |
| G.synth_amp_shift_pct | -19.7 | % | peak amplitude change | pass if |.| < 30 % | calculated |
| G.stiffness_loss_8pct_pct | 15.4 | % | f ~ sqrt(k): 1 - 0.92^2 | a mass gain gives the same shift | calculated |
| G.stiffness_loss_12pct_pct | 22.6 | % | f1 down 12 % | fails 10 % criterion | calculated |
| G.mass_gain_for_8pct_pct | 18.1 | % | f ~ 1/sqrt(m) | same shift as the 15.4 % stiffness loss | calculated |
| K.srs_eq_100hz_g | 24 | g | 3 x Miles(fn, Q=10) of the protoflight envelope | LSP note 3 compares with the qual shock SRS | calculated |
| K.srs_eq_500hz_g | 53 | g | 3 x Miles(fn, Q=10) of the protoflight envelope | LSP note 3 compares with the qual shock SRS | calculated |
| K.srs_eq_1000hz_g | 85 | g | 3 x Miles(fn, Q=10) of the protoflight envelope | LSP note 3 compares with the qual shock SRS | calculated |
| K.srs_eq_2000hz_g | 60 | g | 3 x Miles(fn, Q=10) of the protoflight envelope | LSP note 3 compares with the qual shock SRS | calculated |
| K.lsp_above2k_limit_2000hz_g | 1600 | g | 0.8 x f (LSP note 3, 50 in/s) | applies above 2000 Hz | calculated |
| P.stiffness_loss_10pct_pct | 19 | % | f down 10 % | limit of the SPX criterion | calculated |
| P.mass_gain_12pct_pct | 29.1 | % | f down 12 % | Problem 3 | calculated |
| P.input_5hz_disp_limited_g | 1.28 | g | 12.7 mm at 5 Hz | below crossover | calculated |
| P.gauss_exceed_3sig_pct | 0.27 | % | two-sided P(|x| > 3 sigma) |  | calculated |
| P.halfpower_oct_q10 | 0.138 | oct | log2(1 + 1/Q) |  | calculated |
| P.p2_T_at_100hz | 2.19 | - | 135 Hz mode, Q 10, r = 0.741 |  | calculated |
| P.p2_resp_g | 4.1 | g | x 1.875 g |  | calculated |
| P.p4_apparent_mass_kg | 124 | kg | Q x 12.4 kg | upper bound | calculated |
| P.p5_srs_qual_1000hz_g | 130 | g | 3 Miles with 4 x 0.03 g2/Hz |  | calculated |
| P.p7_runup_share_pct | 7.9 | % | damage ~ G^4 t |  | calculated |

## V1 Chapter 10 — number log

Generated by `analysis/ch10_tvac.py` (rerun to refresh). Inputs: `tcs.yaml` network (nodes, conductors, internal radiation, surfaces, heaters), `eps.yaml`/`aocs.yaml` line powers, NUMBERS H3 predicted ranges (simulator thermal network; S2 to replace), S2 X1 allowable flight temperatures, GEVS Table 2.6-1 and §2.6.3.2. Assumptions: structure-to-baseplate conductance 2 W/K; shroud and baseplate driven together; wings stowed with no view to the shroud; 3 h CPT per plateau, 24 h pump-down and bake, 8 h set-up, 24 h thermal balance (H4.7/H4.8).

| ID | Value | Unit | Inputs | Independent check | Label |
|---|---|---|---|---|---|
| M.battery_x06 | -5.0 .. +32.0 | C | predicted +/- 10 (V1-X06 as written) | no uncertainty allowance on uncorrelated predictions | calculated |
| M.battery_gevs | -10.0 .. +37.0 | C | predicted +/- (5 uncertainty + 10 test), GEVS Table 2.6-1 note 5 |  | calculated |
| M.battery_ecss | -15.0 .. +42.0 | C | predicted +/- (10 K uncertainty + 5 acceptance + 5 qualification) | ECSS-E-ST-31 / -10-03 chain as read by S2 X2 | calculated |
| M.battery_target | +0.0 .. +37.0 | C | GEVS route capped by S2 X1 AFT |  | calculated |
| M.obc_x06 | -22.6 .. +43.0 | C | predicted +/- 10 (V1-X06 as written) | no uncertainty allowance on uncorrelated predictions | calculated |
| M.obc_gevs | -27.6 .. +48.0 | C | predicted +/- (5 uncertainty + 10 test), GEVS Table 2.6-1 note 5 |  | calculated |
| M.obc_ecss | -32.6 .. +53.0 | C | predicted +/- (10 K uncertainty + 5 acceptance + 5 qualification) | ECSS-E-ST-31 / -10-03 chain as read by S2 X2 | calculated |
| M.obc_target | -25.0 .. +48.0 | C | GEVS route capped by S2 X1 AFT |  | calculated |
| M.obc_cold_shortfall_K | 2.6 | K | AFT -25 vs GEVS -27.6 | cold margin achieved 12.4 K, not 15 K | calculated |
| M.obc_cold_margin_achieved_K | 12.4 | K | -12.6 - (-25) |  | calculated |
| M.obc_hot_to_aft_K | 17 | K | 65 - 48 | S2 X1 +65 C (H3.2 assumed +85) | calculated |
| M.battery_hot_to_charge_K | 8 | K | 45 - 37 |  | calculated |
| M.battery_cold_nonop_c | -10 | C | max(5-15, discharge AFT -20); no charging | battery heater-controlled when operating (GEVS 2.6.3.2.1.1) | calculated |
| C.nodes | 16 | - | tcs.yaml network nodes | 16 expected | calculated |
| C.conductors | 18 | - | tcs.yaml conductors (+2 stowed wing contacts added here) |  | calculated |
| C.radiative | 7 | - | tcs.yaml internal radiative couplings |  | calculated |
| C.ext_epsA_m2 | 0.2470 | m2 | sum eps*A body surfaces | H4.2 x H4.3 = 0.2472 | calculated |
| C.hot_op_power_W | 41.25 | W | OBC 6, RX 1.5, TX 5 x 0.85, payload 5.5, cooler 15, AOCS 9 | eps.yaml / aocs.yaml line powers | calculated |
| C.cold_op_power_W | 11.5 | W | OBC 6, RX 1.5, AOCS 4 (COARSE_SUN) | heaters on thermostat in addition | calculated |
| C.sz_hot_tc_need_obc | +32.1 | C | chamber at which obc reaches its target +48.0 C | single zone | calculated |
| C.sz_hot_tc_need_battery | +26.8 | C | chamber at which battery reaches its target +37.0 C | single zone | calculated |
| C.sz_hot_tc_limit_battery | +35.2 | C | chamber at which battery reaches its limit +45 C | single zone | calculated |
| C.sz_hot_tc_limit_obc | +49.8 | C | chamber at which obc reaches its limit +65 C | single zone | calculated |
| C.sz_hot_tc_limit_payload | +16.6 | C | chamber at which payload reaches its limit +50 C | single zone | calculated |
| C.sz_hot_governing | payload | - | first unit to reach a limit |  | calculated |
| C.sz_hot_tc_c | +16.6 | C | single-zone hot plateau |  | calculated |
| C.sz_hot_battery_c | +27.3 | C | at the single-zone hot plateau | target +37.0; shortfall 9.7 K | calculated |
| C.sz_hot_obc_c | +33.2 | C | at the single-zone hot plateau | target +48.0; shortfall 14.8 K | calculated |
| C.tz_hot_tc_c | +32.4 | C | two-zone hot plateau, main zone | set by obc reaching its target | calculated |
| C.tz_hot_tz_c | +5.1 | C | -Z zone temperature holding the imager at +50 C |  | calculated |
| C.tz_hot_governing | obc | - |  |  | calculated |
| C.sz_cold_tc_limit_battery | -39.4 | C | chamber at which battery reaches +0 C | single zone, heaters on thermostat | calculated |
| C.sz_cold_tc_limit_obc | -44.9 | C | chamber at which obc reaches -25 C | single zone, heaters on thermostat | calculated |
| C.sz_cold_tc_limit_payload | -29.1 | C | chamber at which payload reaches -25 C | single zone, heaters on thermostat | calculated |
| C.sz_cold_governing | payload | - | first unit to reach a limit |  | calculated |
| C.sz_cold_obc_c | -10.1 | C | OBC at the single-zone cold plateau | target -25; shortfall 14.9 K | calculated |
| C.tz_cold_charging_tc_c | -39.6 | C | two-zone cold plateau if the battery may charge (limit 0 C) | battery heater saturated | calculated |
| C.tz_cold_charging_obc_c | -19.7 | C | OBC reached in that case | shortfall 5.3 K to -25 C | calculated |
| C.tz_cold_tc_c | -45.3 | C | two-zone cold op plateau, charging inhibited, main zone | governing: obc | calculated |
| C.tz_cold_tz_c | -14.6 | C | -Z zone holding the imager at -25 C |  | calculated |
| C.tz_cold_governing | obc | - |  |  | calculated |
| C.tz_cold_bat_heater_W | 8.00 | W | battery heater at cold op plateau | duty 100 % | calculated |
| C.tz_cold_obc_heater_W | 4.00 | W | OBC heater at cold op plateau | duty 100 % | calculated |
| C.nonop_tc_c | -10.0 | C | cold non-op soak, everything off | spacecraft equilibrates to the chamber | calculated |
| C.T_panel_px | +26.3 / +41.1 / -22.1 / -37.1 | C | 0x0400: hot 1-zone / hot 2-zone / cold 1-zone / cold 2-zone |  | calculated |
| C.T_panel_mx | +26.6 / +41.4 / -22.0 / -37.0 | C | 0x0401: hot 1-zone / hot 2-zone / cold 1-zone / cold 2-zone |  | calculated |
| C.T_panel_py | +27.0 / +41.8 / -16.8 / -31.1 | C | 0x0402: hot 1-zone / hot 2-zone / cold 1-zone / cold 2-zone |  | calculated |
| C.T_panel_my | +26.9 / +41.7 / -21.8 / -36.8 | C | 0x0403: hot 1-zone / hot 2-zone / cold 1-zone / cold 2-zone |  | calculated |
| C.T_panel_pz | +26.9 / +41.7 / -21.8 / -36.8 | C | 0x0404: hot 1-zone / hot 2-zone / cold 1-zone / cold 2-zone |  | calculated |
| C.T_panel_mz | +46.6 / +46.4 / -25.1 / -24.9 | C | 0x0405: hot 1-zone / hot 2-zone / cold 1-zone / cold 2-zone |  | calculated |
| C.T_obc | +33.2 / +48.0 / -10.1 / -25.0 | C | 0x0406: hot 1-zone / hot 2-zone / cold 1-zone / cold 2-zone |  | calculated |
| C.T_battery | +27.3 / +42.1 / +6.3 / -5.3 | C | 0x0407: hot 1-zone / hot 2-zone / cold 1-zone / cold 2-zone |  | calculated |
| C.T_payload | +50.0 / +50.0 / -25.0 / -25.0 | C | 0x0603 imager body: hot 1-zone / hot 2-zone / cold 1-zone / cold 2-zone |  | calculated |
| C.T_thruster | +27.2 / +42.0 / -21.7 / -36.7 | C | 0x0409: hot 1-zone / hot 2-zone / cold 1-zone / cold 2-zone |  | calculated |
| C.T_structure | +28.7 / +43.5 / -21.0 / -36.1 | C | -: hot 1-zone / hot 2-zone / cold 1-zone / cold 2-zone |  | calculated |
| C.T_ttc | +35.9 / +50.7 / -19.1 / -34.2 | C | -: hot 1-zone / hot 2-zone / cold 1-zone / cold 2-zone |  | calculated |
| C.T_aocs | +37.7 / +52.5 / -17.0 / -32.1 | C | -: hot 1-zone / hot 2-zone / cold 1-zone / cold 2-zone |  | calculated |
| C.T_prop | +27.2 / +42.0 / -21.7 / -36.7 | C | -: hot 1-zone / hot 2-zone / cold 1-zone / cold 2-zone |  | calculated |
| C.hot_balance_residual_W | -6.8e-14 | W | sum P - radiation - baseplate (2-zone hot) | should be ~0 | calculated |
| C.hand_one_node_c | +28.6 | C | one-node balance at the single-zone hot plateau | area-weighted network skin +28.3 C | calculated |
| C.sz_hot_rad_share_pct | 42 | % | radiated / dissipated, single zone hot | baseplate 58 % | calculated |
| T.C_total_JK | 9859 | J/K | sum of node capacitances | H4.1 9 859 | calculated |
| T.G_rad_WK | 1.41 | W/K | 4 sigma epsA T^3, 293 K |  | calculated |
| T.tau_rad_h | 1.94 | h | C/G_rad | H4.4 1.94 h | calculated |
| T.tau_bp_h | 0.80 | h | C/(G_rad + 2.0 W/K) | baseplate shortens tau | calculated |
| T.t_1K_rad_h | 4.47 | h | tau ln(10 K / 1 K), linear |  | calculated |
| T.t_0p1Kph_rad_h | 7.6 | h | tau ln(dT0/(0.1 K/h x tau)) | GEVS system criterion < 0.1 C/h | calculated |
| T.t_1K_bp_h | 1.85 | h | tau ln(10 K / 1 K), linear |  | calculated |
| T.t_0p1Kph_bp_h | 3.9 | h | tau ln(dT0/(0.1 K/h x tau)) | GEVS system criterion < 0.1 C/h | calculated |
| T.ramp_h | 1.29 | h | largest zone change at 1 C/min | chamber transition | calculated |
| T.to_hot_stable_h | 6.6 | h | full network: start of ramp to all units within 2 C of hot steady state | GEVS system criterion (98 % within 2 C) | calculated |
| T.to_cold_stable_h | 9.0 | h | same, hot to cold (heaters on thermostat) |  | calculated |
| T.cycle_linear_formula_h | 12.6 | h | 2 dT/rate + 2(2 h dwell + 3 h CPT), H4.7 formula with these plateaus | first-order lag ignored | calculated |
| T.cycle_h | 21.7 | h | network transitions to stability + 2 x 3 h CPT |  | calculated |
| T.hot_cpt_hours_4cyc | 12 | h | 4 x 3 h CPT at the hot plateau | GEVS App. B suggests 100 h hot and 100 h cold failure-free | calculated |
| T.campaign_4cyc_h | 143 | h | 4 cycles + 24 h pump/bake + 8 h set-up + 24 h balance (H4.8 assumptions) | 5.9 days | calculated |
| T.campaign_4cyc_d | 5.9 | d |  |  | calculated |
| T.hot_cpt_hours_12cyc | 36 | h | 12 x 3 h CPT at the hot plateau | GEVS App. B suggests 100 h hot and 100 h cold failure-free | calculated |
| T.campaign_12cyc_h | 316 | h | 12 cycles + 24 h pump/bake + 8 h set-up + 24 h balance (H4.8 assumptions) | 13.2 days | calculated |
| T.campaign_12cyc_d | 13.2 | d |  |  | calculated |
| B.rate_3pct_hot_Kph | 0.45 | K/h | 0.03 x 41.2 W / 9859 J/K | compare with 0.1 C/h overall criterion | calculated |
| B.t_to_3pct_hot_h | 4.7 | h | tau_rad ln(10 K/(rate x tau)) | first-order estimate | calculated |
| B.rate_3pct_cold_Kph | 0.13 | K/h | 0.03 x 11.5 W / 9859 J/K | compare with 0.1 C/h overall criterion | calculated |
| B.t_to_3pct_cold_h | 7.2 | h | tau_rad ln(10 K/(rate x tau)) | first-order estimate | calculated |
| P.bat_hot_to_charge_2zone_K | 2.9 | K | 45 C minus battery at two-zone hot plateau |  | calculated |
| P.imager_cold_below_opmin_K | 15 | K | -10 minus -25 | imager not switched on at the cold plateau | calculated |
| P.bake_over_imager_survival_K | 5 | K | LSP 70 C minus TriScape100 +65 C survival |  | calculated |
| P.prop_propellant_C_JK | 55 | J/K | 0.378 kg iodine x 145 J/(kg K) (tcs.yaml comment) | of the reservoir node's 200 J/K | calculated |
| P.p1_imager_targets | -10 .. +45 | C | hypothetical +5..+30 +/- 15 | within -10..+50 operating | calculated (hypothetical input) |
| P.p2_ramp_1cpm_h | 1.29 | h | 77.7 K at 1 C/min |  | calculated |
| P.p2_ramp_3cpm_h | 0.43 | h | 77.7 K at 3 C/min |  | calculated |
| P.p3_battery_no_heater_c | -39.3 | C | two-zone cold plateau, battery heater disabled | discharge AFT -20 C | calculated |
| P.p3_obc_no_bat_heater_c | -27.8 | C | OBC in the same case |  | calculated |
| P.p7_obc_ecss_cold_beyond_aft_K | 7.6 | K | -25 - (-32.6) |  | calculated |
| F.lift_slope_K_per_K | 0.060 | K/K | tcs.yaml measured lifts at +12 and +20 C sink |  | calculated |
| F.floor_hot_c | +15.4 | C | payload sink +50.0 C, linear extrapolation of lift | imaging needs <= -3 C (tcs.yaml); -15 C setpoint not holdable | estimated |

## V1 Chapter 11 — number log

Generated by `analysis/ch11_emc_magnetic.py` (rerun to refresh). Inputs: `ttc.yaml` (frequencies, rates, losses, required Eb/N0, RSSI threshold), `manual/05_ttc.md` §3.1 (ground EIRP 53 dBW, T_sys 800 K), `aocs.yaml` (residual dipole, wheel torque, rod dipole), `eps.yaml` (bus voltages), GEVS App. B §2.5 and §1.13 (±1 nT), CDS-14.1 §2.1.8. Assumptions: TC noise bandwidth 4 kHz; spectrum-analyser DANL −150 dBm/Hz without preamplifier; LNA noise figure 1 dB; measurement ring of 36 points at 1 m with uniform ±1 nT error.

| ID | Value | Unit | Inputs | Independent check | Label |
|---|---|---|---|---|---|
| U.slant_5deg_km | 2112 | km | 513 km, 5 deg elevation, spherical Earth | between 513 km and horizon range | calculated |
| U.fspl_5deg_db | 165.1 | dB | 20 log(4 pi d / lambda) | 10 deg: 163.3 dB (manual quotes 164.0) | calculated |
| U.prx_dbm | -82.2 | dBm | EIRP 53 dBW - FSPL - 3.17 dB (cosec atmosphere) + 3.0 dBi | S8 N3 quotes -84 dBm with its own loss set | calculated |
| U.c_n0_dbhz | 87.3 | dB-Hz | Pr - k - 10 log Tsys (800 K) |  | calculated |
| U.ebn0_db | 49.3 | dB | C/N0 - 10 log 4000 - impl 2.0 dB |  | calculated |
| U.margin_db | 39.7 | dB | minus required 9.6 dB | manual: '> 6 dB at 5 deg'; S8 N3: 39.7 dB | calculated |
| U.sensitivity_dbm | -121.9 | dBm | Eb/N0 req + impl + kT + 10 log Rb | Pr - sensitivity = 39.7 dB = margin | calculated |
| U.rssi_threshold_dbm | -105 | dBm | ttc.yaml cmd_loss_rssi_threshold_dbm | used by the command-loss timer | read |
| D.noise_floor_4khz_dbm | -133.5 | dBm | k Tsys B, Tsys 800 K, B 4 kHz |  | calculated |
| D.noise_psd_dbm_hz | -169.6 | dBm/Hz | k Tsys | kT0 (290 K) = -174.0 dBm/Hz | calculated |
| D.limit_10db_dbm | -143.5 | dBm | interference -10.0 dB re noise floor in 4 kHz | desense 0.41 dB | calculated |
| D.desense_10db_db | 0.41 | dB | 10 log(1 + I/N) |  | calculated |
| D.limit_5.87db_dbm | -139.4 | dBm | interference -5.87 dB re noise floor in 4 kHz | desense 1.00 dB | calculated |
| D.desense_5.87db_db | 1.00 | dB | 10 log(1 + I/N) |  | calculated |
| D.margin_with_I_200dbm_db | 39.7 | dB | I = -200.0 dBm in 4 kHz | I -> 0 gives the clear-sky margin | calculated |
| D.margin_with_I_143dbm_db | 39.3 | dB | I = -143.5 dBm in 4 kHz | I -> 0 gives the clear-sky margin | calculated |
| D.margin_with_I_133dbm_db | 36.7 | dB | I = -133.5 dBm in 4 kHz | I -> 0 gives the clear-sky margin | calculated |
| D.margin_with_I_120dbm_db | 26.0 | dB | I = -120.0 dBm in 4 kHz | I -> 0 gives the clear-sky margin | calculated |
| D.margin_with_I_100dbm_db | 6.2 | dB | I = -100.0 dBm in 4 kHz | I -> 0 gives the clear-sky margin | calculated |
| D.I_closes_link_dbm | -93.8 | dBm | I for which desense = margin | far above any credible self-emission | calculated |
| D.limit_psd_dbm_hz | -179.6 | dBm/Hz | limit spread over 4 kHz (broadband case) | below kT0 = -174 dBm/Hz | calculated |
| D.meas_floor_lna_rbw4000_dbm | -137.0 | dBm | LNA NF 1 dB, RBW 4000 Hz | limit for a CW spur -143.5 dBm | calculated |
| D.meas_floor_lna_rbw100_dbm | -153.0 | dBm | LNA NF 1 dB, RBW 100 Hz | limit for a CW spur -143.5 dBm | calculated |
| D.meas_floor_lna_rbw10_dbm | -163.0 | dBm | LNA NF 1 dB, RBW 10 Hz | limit for a CW spur -143.5 dBm | calculated |
| D.meas_floor_noLNA_rbw10_dbm | -140.0 | dBm | DANL -150 dBm/Hz [ASSUMPTION], RBW 10 Hz | too high: preamp needed | calculated |
| D.broadband_rise_at_limit_db | 0.86 | dB | floor rise in the LNA chain if the spacecraft adds broadband noise at the limit | needs a reference measurement with the port terminated | calculated |
| P.gevs_ratio_pct | 1.67 | % | 200 mV p-p on 12 V (GEVS App. B 2.5) |  | calculated |
| P.scaled_28v8_mV | 480 | mV p-p | same ratio on 28.8 V | proportional scaling; S3 owns the limit | calculated |
| P.ratio_200mV_at_24V_pct | 0.83 | % | 200 mV unscaled at 24.0 V |  | calculated |
| P.ratio_200mV_at_33.6V_pct | 0.60 | % | 200 mV unscaled at 33.6 V |  | calculated |
| M.dipole_Am2 | 0.0112 | A m2 | aocs.yaml residual_dipole_am2 magnitude | H6.4 0.0112 | calculated |
| M.B_axial_1m_nT | 2.24 | nT | mu0 m/(2 pi r^3), r = 1.0 m | equatorial is half | calculated |
| M.B_axial_1.5m_nT | 0.66 | nT | mu0 m/(2 pi r^3), r = 1.5 m | equatorial is half | calculated |
| M.B_axial_2m_nT | 0.28 | nT | mu0 m/(2 pi r^3), r = 2.0 m | equatorial is half | calculated |
| M.B_equat_1m_nT | 1.12 | nT | mu0 m/(4 pi r^3), r = 1 m |  | calculated |
| M.r_for_1nT_axial_m | 1.31 | m | distance where the axial field falls to 1 nT | B(r1) = 1.000 nT | calculated |
| M.r_for_5nT_axial_m | 0.76 | m | axial field 5 nT (5 x the GEVS +/-1 nT tolerance) |  | calculated |
| M.torque_30uT_Nm | 3.35e-07 | N m | |m| B, B = 30 uT | aocs.yaml ~5e-7 N m | calculated |
| M.torque_50uT_Nm | 5.59e-07 | N m | |m| B, B = 50 uT | aocs.yaml ~5e-7 N m | calculated |
| M.torque_frac_wheel_pct | 0.028 | % | at 50 uT vs 2 mN m wheel torque |  | calculated |
| M.dipole_frac_mtq_pct | 0.70 | % | vs 1.6 A m2 rod |  | calculated |
| M.orbit_period_min | 94.9 | min | 513 km circular |  | calculated |
| M.h_peak_Nms | 5.07e-04 | N m s | tau/omega_orbit for a torque cycling at orbit rate | 1.7 % of the 0.030 N m s wheel | calculated |
| M.h_peak_pct_wheel | 1.7 | % |  |  | calculated |
| M.accept_torque_50uT_Nm | 1.0e-06 | N m | 0.02 A m2 x 50 uT | V1-X11 1 uN m | calculated |
| M.cds_magnet_5cm_Am2 | 0.0313 | A m2 | dipole giving 50 uT on axis at 5 cm | CDS 2.1.8 0.5 G limit | calculated |
| M.cds_magnet_2cm_Am2 | 0.0020 | A m2 | dipole giving 50 uT on axis at 2 cm | CDS 2.1.8 0.5 G limit | calculated |
| M.fit_points | 36 | - | 12 azimuths x 3 heights on a 1 m ring |  | calculated |
| M.fit_mean_Am2 | 0.0112 | A m2 | least-squares fit, 2000 noise draws, uniform +/-1 nT | true 0.0112 | calculated |
| M.fit_sigma_Am2 | 0.00079 | A m2 | standard deviation of fitted |m| | 7.1 % of |m| | calculated |
| M.fit_sigma_pct | 7.1 | % |  |  | calculated |
| M.fit_noise_free_err | 2.6e-18 | A m2 | noise-free fit error | should be ~0 (method check) | calculated |
| P.rel_200 | -66.5 | dB | I = -200.0 dBm relative to the floor |  | calculated |
| P.desense_200 | 0.00 | dB | 10 log(1 + I/N) |  | calculated |
| P.rel_143 | -10.0 | dB | I = -143.5 dBm relative to the floor |  | calculated |
| P.desense_143 | 0.42 | dB | 10 log(1 + I/N) |  | calculated |
| P.rel_133 | +0.0 | dB | I = -133.5 dBm relative to the floor |  | calculated |
| P.desense_133 | 3.03 | dB | 10 log(1 + I/N) |  | calculated |
| P.rel_120 | +13.5 | dB | I = -120.0 dBm relative to the floor |  | calculated |
| P.desense_120 | 13.74 | dB | 10 log(1 + I/N) |  | calculated |
| P.rel_100 | +33.5 | dB | I = -100.0 dBm relative to the floor |  | calculated |
| P.desense_100 | 33.55 | dB | 10 log(1 + I/N) |  | calculated |
| P.close_above_limit_dB | 50 | dB | I that closes the link minus the S8 limit |  | calculated |
| P.floor10_below_limit_dB | 19.5 | dB | limit minus LNA floor in 10 Hz |  | calculated |
| P.loop_dipole_Am2 | 0.010 | A m2 | 2 A x 50 cm2 |  | calculated |
| P.p5_field_uT | 7.0 | uT | mu0 m/(2 pi r^3), r = 0.10 m | CDS limit 50 uT | calculated |
| P.p6_margin_dB | 29.3 | dB | margin - 10 - 0.41 |  | calculated |
| P.p6_I_for_3dB_dbm | -106.8 | dBm | I leaving 3 dB with EIRP -10 dB | 37 dB above the limit | calculated |
| P.p6_I_above_limit_dB | 37 | dB |  |  | calculated |
| P.p7_above_floor_rbw100_dB | 3 | dB | spur over LNA floor, RBW 100 Hz |  | calculated |
| P.p7_above_floor_rbw10_dB | 13 | dB | spur over LNA floor, RBW 10 Hz |  | calculated |
| P.p7_below_limit_dB | 6.5 | dB | limit minus spur |  | calculated |

## V1 Chapter 12 — number log

Generated by `analysis/ch12_mass_deploy_align.py` (rerun to refresh). Inputs: `prop.yaml`, `tcs.yaml` network masses, `aocs.yaml` (inertia, pointing, star-tracker misalignment), `eps.yaml`, `payload.yaml`, `simulation.yaml`, `geometry.yaml`; S1 E-10 unit layout, S1 E-14/E-15, S4 E1; CDS-14.1 Tables 1 and 2; GEVS §1.13 and §2.4.5.3. Assumptions are marked in the Label column and in the script.

| ID | Value | Unit | Inputs | Independent check | Label |
|---|---|---|---|---|---|
| W.wet_kg | 12.378 | kg | prop.yaml 12.0 + 0.378 iodine | H6.1 | calculated |
| W.over_cds_kg | 0.378 | kg | CDS-14.1 Table 1 6U 12.00 kg | 3.2 % | calculated |
| W.over_cds_pct | 3.2 | % |  |  | calculated |
| W.node_masses_kg | 9.48 | kg | tcs.yaml nodes with mass_kg |  | calculated |
| W.rollup_dry_kg | 10.90 | kg | + battery 0.5 + bracket 0.1 + iodine thruster dry 0.82 (tcs.yaml comments) | former module 1.15 kg gave 11.23 kg | calculated |
| W.unallocated_kg | 1.10 | kg | 12.0 - roll-up | 0.77 kg + 0.33 kg saved against the former module (prop.yaml) | calculated |
| W.former_rollup_dry_kg | 11.23 | kg | same with the former 1.15 kg monopropellant module (tcs.yaml at 300f32c) | comparison only | calculated |
| W.imager_delta_kg | 0.16 | kg | TriScape100 product page 1.26 vs configured 1.10 (S1 E-14) | 15 % of the unallocated mass | calculated |
| W.gevs_tol_g | 24.8 | g | GEVS 1.13 weight +/-0.2 % | V1-X12 asks +/-5 g | calculated |
| G.layout_dry_kg | 12.00 | kg | S1 E-10 items incl. 1.10 kg unallocated at centre | = 12.00 kg | calculated |
| G.cg_wet_mm | (0.0, -5.2, -1.1) | mm | body axes, origin geometric centre | S1 ch12_mass_properties (0, -5.15, -1.07) | calculated |
| G.cg_dry_mm | (0.0, -5.3, -2.7) | mm | body axes | S1 ch12_mass_properties (0, -5.31, -2.74) | calculated |
| G.margin_cds_X_mm | 39.8 | mm | CDS X (body Y): limit +/-45 mm | used 11 % of the half-width | calculated |
| G.margin_cds_Y_mm | 20.0 | mm | CDS Y (body X): limit +/-20 mm | used 0 % of the half-width | calculated |
| G.margin_cds_Z_mm | 68.9 | mm | CDS Z (body Z): limit +/-70 mm | used 2 % of the half-width | calculated |
| G.prop_shift_x_mm | -1.22 | mm | 0.378 kg iodine moved 40 mm towards -X | CDS Y limit +/-20 mm | calculated |
| G.loadcell_err_mm | 0.025 | mm | sqrt(sum x_i^2) dF / W, 3 cells at 0.25 m, dF 0.01 N | negligible against fixture datum error | calculated |
| G.cg_budget_mm | 0.77 | mm | RSS: datum transfer 0.5, table axis 0.3, fixture tare 0.5 mm [ASSUMPTIONS] | V1-X12 +/-1 mm; GEVS 1.13 +/-1.5 mm | calculated |
| I.stowed_diag | 0.180, 0.150, 0.060 | kg m2 | aocs.yaml tensor (stowed per S1 E-15 / S4 E1) | uniform 12 kg box 0.185, 0.144, 0.061 (S1) | calculated |
| I.k_Nm_rad | 0.3509 | N m/rad | 4 pi^2 (I_s + I_f)/T^2, T = 3 s |  | calculated |
| I.T_fixture_s | 1.500 | s | fixture alone |  | calculated |
| I.err_timing_pct | 0.005 | % | 20 periods timed to 1 ms |  | calculated |
| I.err_total_pct | 0.50 | % | RSS timing + 0.5 % stiffness calibration | GEVS 1.13 +/-1.5 %; V1-X12 +/-5 % | calculated |
| I.axis_offset_1mm_pct | 0.021 | % | m d^2 / I_zz for d = 1 mm | rotation axis must pass through the CG | calculated |
| I.axis_offset_5mm_pct | 0.516 | % | m d^2 / I_zz for d = 5 mm | rotation axis must pass through the CG | calculated |
| I.deployed_diag | 0.40, 0.15, 0.28 | kg m2 | stowed - stowed wings + deployed wings (thin plates) | S4 E1 0.43, 0.14, 0.30 | calculated |
| I.deployed_vs_S4_pct | -7, +7, -6 | % | difference from S4 E1 | S4 owns the value | calculated |
| D.gravity_torque_Nm | 0.548 | N m | 0.535 kg panel x g x 0.105 m (hinge axis horizontal) | S1 H4.2 panel mass | calculated |
| D.offload_friction_mNm | 1.10 | mN m | mu 0.002 x panel weight x 0.105 m |  | calculated |
| D.offload_level_mNm | 0.96 | mN m | 0.1 deg out of level |  | calculated |
| D.TM_ambient | 0.90 | - | Tavail 60, Tknown 5, Tvar 12 mN m (illustrative) | > 0 required (GEVS 2.4.5.3) | calculated (assumed inputs) |
| D.TM_cold | 0.18 | - | Tvar x 1.8 at the cold predicted temperature | still > 0 | calculated (assumed inputs) |
| D.Tvar_at_TM0_mNm | 26.2 | mN m | variable torque at which TM = 0 | 2.2 x the ambient value | calculated |
| D.sep_timer_min | 30 | min | simulation.yaml phases.separation_timer_s | CDS 2.4.4 deployables >= 30 min | read |
| D.beacon_start_min | 31 | min | O1 Ch. 14 (timer + boot) | CDS 2.4.5 >= 45 min | read (O1) |
| D.rf_deficit_min | 14 | min | 45 - 31 | V1-X16 deviation | calculated |
| D.wing_deploy_s | 30 | s | eps.yaml wing_deploy_time_s | LEOP-004 verifies 0x0144 = 0x03 within 45 s | read |
| D.wing_burn_energy_Wh | 0.96 | Wh | 2 wings x ~2 A x 28.8 V x 30 s (LEOP-004 note) | 1.0 % of 100 Wh | calculated |
| A.ifov_urad | 65.1 | urad | 5.5 um / 84.5 mm | 13.4 arcsec | calculated |
| A.ifov_arcsec | 13.4 | arcsec |  |  | calculated |
| A.gsd_m | 33.4 | m | IFOV x 513 km at nadir |  | calculated |
| A.m_per_arcsec | 2.49 | m | 513 km x 1 arcsec |  | calculated |
| A.nominal_sigma_arcsec | 72 | arcsec | aocs.yaml NOMINAL pointing_sigma_deg 0.020 |  | read |
| A.nominal_sigma_m | 179 | m | at nadir |  | calculated |
| A.term_theodolite | 7.1 | arcsec | theodolite measurement (each of 2 cubes) |  | assumed |
| A.term_st_cube | 10.0 | arcsec | ST cube to ST frame |  | assumed |
| A.term_imager_cube | 10.0 | arcsec | imager cube to imager boresight |  | assumed |
| A.term_shift | 15.0 | arcsec | post-launch and thermoelastic shift |  | assumed |
| A.budget_rss_arcsec | 21.8 | arcsec | RSS of the four terms | 30 % of the 72 arcsec pointing sigma | calculated |
| A.budget_geoloc_m | 54 | m | at nadir | 1.6 GSD | calculated |
| A.budget_gsd | 1.6 | GSD |  |  | calculated |
| A.st_misalign_cfg_arcsec | 15 | arcsec | aocs.yaml star_tracker.misalign_arcsec | simulated after calibration | read |
| P.gravity_over_spring | 9.1 | - | 0.548 N m / 60 mN m |  | calculated |
| P.residuals_pct_spring | 3.4 | % | (friction + level) / 60 mN m |  | calculated |
| P.residual_each_max_pct | 1.8 | % | largest single residual / spring | under 2 % | calculated |
| P.p2_friction_mu002_mNm | 11.0 | mN m | mu 0.02 |  | calculated |
| P.p2_friction_mu002_pct | 18 | % | of 60 mN m |  | calculated |
| P.tvar_cold_mNm | 21.6 | mN m | 12 x 1.8 |  | calculated |
| P.unalloc_pct_wet | 8.9 | % | 1.10 / 12.378 |  | calculated |
| P.unalloc_cg_shift_mm | 4.0 | mm | 1.10 kg at 45 mm |  | calculated |
| P.p1_pct_halfwidth | 6.1 | % | 1.22 / 20 mm |  | calculated |
| P.budget_no_shift_arcsec | 15.8 | arcsec | RSS without the 15 arcsec shift |  | calculated |
| P.threshold_arcsec | 7.3 | arcsec | a third of the budget |  | calculated |
| P.p3_third_sigma_arcsec | 24 | arcsec | 72 / 3 |  | calculated |
| P.p6_timing_10ms_pct | 0.05 | % | 10 ms over 20 periods |  | calculated |
| P.p7_unalloc_left_kg | 0.94 | kg | 1.10 - 0.16 |  | calculated |
| P.p7_dry_kg | 12.16 | kg | 12.0 + 0.16 |  | calculated |
| P.p7_wet_kg | 12.538 | kg | + 0.378 iodine |  | calculated |
| P.p7_over_cds_pct | 4.5 | % |  |  | calculated |

## V1 Chapter 13 — Number log

Scripts (run in this order from the repository root):

    python3 books/V1-assembly-integration-test/analysis/ch13_doppler.py
    python3 books/V1-assembly-integration-test/analysis/ch13_rf_test_matrix.py
    python3 books/V1-assembly-integration-test/analysis/ch13_svt_coverage.py
    python3 books/V1-assembly-integration-test/analysis/ch13_upload.py

Each writes a JSON file of the same name beside it. All values below were produced on 2026-12-01 against
`sim/configs/eosat1/` unmodified (C2O commit 77a9368 baseline of the volume).

### Doppler (ch13_doppler.py)

| ID | Quantity | Value | Unit | Inputs | Independent check | Label |
|---|---|---|---|---|---|---|
| C13.1 | Passes above 5° at the five stations in 48 h | 103 | – | orbit.yaml TLE, SGP4, 1 s step; ground_stations.yaml | Mean pass 441.9 s vs 448 s quoted in ttc.yaml (1.4 %) | calculated |
| C13.2 | Maximum downlink Doppler shift, 2200.0 MHz (Iqaluit) | 52.06 | kHz | as C13.1 | Bound f v/c = 55.84 kHz; overhead closed form at 5°: 51.48 kHz (ratio 1.011) | calculated |
| C13.3 | Maximum downlink Doppler shift at Svalbard | 52.02 | kHz | as C13.1 | as C13.2 | calculated |
| C13.4 | Maximum downlink Doppler rate (Svalbard, 85.6° pass) | 790.7 | Hz/s | as C13.1 | Overhead closed form f v²R/(c r h) = 766.6 Hz/s (ratio 1.031; SGP4 radius 6873.4 km < 6884 km configured) | calculated |
| C13.5 | Maximum uplink Doppler shift, 2025.0 MHz | 47.92 | kHz | as C13.1 | = C13.2 × 2025/2200 | calculated |
| C13.6 | Maximum uplink Doppler rate | 727.8 | Hz/s | as C13.1 | = C13.4 × 2025/2200 | calculated |
| C13.7 | Orbital speed at 6884 km | 7609.4 | m/s | μ = 3.986004418e14 m³/s², R = 6371 km, h = 513 km | dimensional | calculated |
| C13.8 | Highest Svalbard pass in 48 h | 85.6° max elevation, 550 s (9.2 min) | – | as C13.1 | – | calculated |
| C13.9 | SGP4 mean orbit radius | 6873.4 | km | as C13.1 | configured 6884 km; difference explained in D3 (series baseline) | calculated |
| C13.10 | Test offsets (rounded up) | DL ±53 kHz, ramp 800 Hz/s; UL ±48 kHz, ramp 750 Hz/s | – | C13.2–C13.6 | ≥ maxima | calculated |

### Link levels and test matrix (ch13_rf_test_matrix.py)

| ID | Quantity | Value | Unit | Inputs | Independent check | Label |
|---|---|---|---|---|---|---|
| C13.11 | Strongest C/N0 (90°, Inuvik 22.0 dB/K) | 100.3 | dBHz | ttc.yaml EIRP 3.0 dBW + 3.0 dBi, losses | sim/tools/link_budget_ladder.py run as separate process: max diff 0.048 dB over 60 cases | calculated |
| C13.12 | SAFE weakest (5°, Troll 18.5 dB/K): C/N0, margin | 80.6; 48.5 | dBHz; dB | as C13.11 | ladder 48.5 dB | calculated |
| C13.13 | LOW weakest (5°, Troll): margin | 36.5 | dB | as C13.11 | ladder 36.5 dB | calculated |
| C13.14 | HIGH weakest (10°, Troll): C/N0, margin | 84.8; 30.1 | dBHz; dB | min_elevation_deg 10 | ladder 30.1 dB | calculated |
| C13.15 | Threshold C/N0 (implementation loss included): SAFE, LOW, HIGH, UL | 32.1, 44.1, 54.7, 45.6 | dBHz | required 9.6 dB − coding gain (7.5/7.5/6.0/0) + 10 log R_b | dimensional | calculated |
| C13.16 | Threshold + 3 dB C/N0: SAFE, LOW, HIGH, UL | 35.1, 47.1, 57.7, 48.6 | dBHz | as C13.15 | – | calculated |
| C13.17 | Uplink baselines at 5° (Eb/N0; margin): manual 53 dBW/800 K; S8 649 K; planning file 200 W on 7.3 m dish (EIRP 64.2 dBW, gain 41.2 dBi); rfsim constant; spread | 49.3 (39.7); 50.2 (40.6); 60.5 (50.9); 25.0; 35.5 | dB | ttc.yaml losses with cosec atmosphere (2.87 dB), FSPL 165.07 dB at 2111.7 km, 2025 MHz; `[ASSUMPTION: 55 % dish efficiency]` | Ch. 11 (U.margin_db) gives the same 39.7 dB with the cosec atmosphere (review 2026-12-03; was 42.1 dB with 0.5 dB zenith loss); S8 N3 39.7 dB | calculated (V1-DR-16) |
| C13.18 | BER at threshold / threshold + 3 dB (effective 9.6 / 12.6 dB, BPSK) | 9.74 × 10⁻⁶ / 8.06 × 10⁻¹⁰ | – | 0.5 erfc(√(Eb/N0)) | config treats 9.6 dB as the 10⁻⁵ point | calculated |
| C13.18b | Uplink nominal test level (manual values): C/N0 incl. impl. loss | 85.3 | dBHz | Eb/N0 49.3 + 10 log 4000 | – | calculated |
| C13.19 | Test points | 48 DL + 12 UL = 60 | – | 3 rungs × 4 levels × 4 Doppler; UL 3 × 4 | – | calculated |
| C13.20 | Zero-error bits for 10⁻⁵ at 95 % | 2.996 × 10⁵ | bits | N = −ln(0.05)/p | exact binomial ln(0.05)/ln(1 − p) agrees to 4 figures | calculated |
| C13.21 | Demonstration time for 10⁻⁵: SAFE, LOW, HIGH, UL | 299.6, 18.7, 2.3, 74.9 | s | C13.20 / R_b | – | calculated |
| C13.22 | Zero-error bits for 10⁻⁶; time at LOW | 2.996 × 10⁶; 187.2 | bits; s | as C13.20 | – | calculated |
| C13.23 | Test time for the matrix | 5.2 | h | `[ASSUMPTION: 2 min set-up + 1 min record per point; ramp points +2 min]` + C13.21 | – | estimated |

### SVT coverage (ch13_svt_coverage.py)

| ID | Quantity | Value | Unit | Inputs | Independent check | Label |
|---|---|---|---|---|---|---|
| C13.24 | LEOP steps, TCs, verifications (7 cards) | 50, 63, 119 | – | procedures/leop/*.md | second parser agrees | calculated |
| C13.25 | Steps G / S / O | 30 / 17 / 3 (60 / 34 / 6 %) | – | per-step classification in the script (author judgement, stated per step) | sums to 50 | assessed |
| C13.26 | Steps O without a GPS signal simulator | 9 (18 %) | – | 6 GPS-stimulated steps move S → O | – | assessed |

### Software upload (ch13_upload.py)

| ID | Quantity | Value | Unit | Inputs | Independent check | Label |
|---|---|---|---|---|---|---|
| C13.27 | Image slot app_b | 524 288 (512 KiB) | B | memory_map.yaml | – | read |
| C13.28 | CLTU length for 200 B data | 274 | B | packet 218, frame 225, 33 BCH codewords; CCSDS 231.0-B-4 start 2 B, tail 8 B; `[ASSUMPTION: 200 B data per MEM_LOAD]`; TC frame overhead 7 B (typical 5 B header + 2 B FECF) | – | calculated |
| C13.29 | Efficiency | 0.730 | – | 200/274 | product of per-layer ratios agrees | calculated |
| C13.30 | Packets; uplink time | 2622; 1437 s (23.95 min) | – | 4000 bit/s | – | calculated |
| C13.31 | Usable time per pass; passes needed | 353.5 s; 4.07 (five in practice) | – | mean pass 441.9 s × `[ASSUMPTION: 0.8 usable]` | – | calculated |
| C13.32 | Variant 400 B: CLTU, efficiency, time, passes | 498 B, 0.803, 1306 s, 3.69 | – | as above | – | calculated |
| C13.33 | CRC block (MEM_CHECK uint16 length) and number of checks | 32 KiB; 16 | – | max length 65 535 B | 16 × 32 768 = 524 288 | calculated |

## V1 Chapter 14 — Number log

Script: `python3 books/V1-assembly-integration-test/analysis/ch14_retest_cycles.py` (writes `ch14_retest_cycles.json`).
Run 2026-12-01 against the volume baseline.

Inputs: system cycle 21.68 h (rerun 2026-12-04; 22.04 h before the iodine network) read from `ch10_tvac.json` (`T.cycle_h`, Chapter 10 full-network transient with a
3 h CPT per plateau); OBC targets −25.0 to +48.0 °C (Chapter 10, V1-DR-04), ΔT = 73.0 K for the unit cycle; transition
1 °C/min; 24 h pump-down/bake + 8 h set-up per chamber entry (NUMBERS H4.8 assumptions);
`[ASSUMPTION: unit cycle with 1 h dwell + 1 h functional test per plateau; 8 h unit-chamber overhead]`;
`[ASSUMPTION: OBC supplier acceptance record of 8 cycles, the supplier-evidence option of V1-DR-14]`; four planned
system cycles; failure in cycle 2 (teaching case).

| ID | Quantity | Value | Unit | Independent check | Label |
|---|---|---|---|---|---|
| C14.1 | System TVAC cycle duration (Chapter 10 network) | 21.68 | h | linear formula with the V1-X06 span gives 12.19 h = NUMBERS H4.7 (formula check) | read from Ch. 10 |
| C14.2 | Unit TVAC cycle duration | 6.43 | h | 2 × 73.0/60 + 2 × (1 + 1) | calculated |
| C14.3 | GEVS minimum after system-level failure, testing remaining | 6 unit + 2 system | cycles | rule function reproduces the other GEVS §2.6.2.2.2 branches: unit-level failure → repeat all; subsystem → 4 + 2 (8 if none); system, none remaining → 10 | read/applied |
| C14.4 | OBC cycles before the failure (failed cycle excluded) | 9 | cycles | 8 assumed + 1 system | calculated |
| C14.5 | Option A (6 + 2): after rework, OBC total, rest of spacecraft, unit/system chamber, delta vs plan | 8 (short 4); 17; 3 (short of plan); 46.6 h / 75.4 h; 56.9 h (2.4 d) | – | – | calculated |
| C14.6 | Option B (6 + 3) | 9 (short 3); 18; 4; 46.6 h / 97.0 h; 78.6 h (3.3 d) | – | – | calculated |
| C14.7 | Option C (9 + 3), recommended | 12; 21; 4; 65.9 h / 97.0 h; 97.9 h (4.1 d); 0.8 d more than B | – | – | calculated |
| C14.8 | Option D (6 + 6) | 12; 21; 7; 46.6 h / 162.1 h; 143.6 h (6.0 d) | – | – | calculated |
| C14.9 | Vibration retest after rework | single axis, 6.8 grms, 1 min | – | GEVS §2.4.2.8, Table 2.4-4, Table 2.2-2 (NUMBERS H1.1: 6.79 grms) | read |
| C14.10 | Variant: failure on last cycle, no system retest | 10 unit cycles, 72.3 h unit chamber, 10 after rework (short 2) | – | – | calculated |
| C14.11 | Variant: 2 h test per plateau | cycle 19.68 h; delta A/B/C/D 58.9 / 78.6 / 97.9 / 137.6 h | – | B and C unchanged (run exactly the remaining plan) | calculated |
| C14.12 | OBC cold plateau below flight red-low; margin to the V1-X15 AIT red-low | −5.0; 0 | K | −25.0 − (−20); −25.0 − (−25) (Chapter 7 had 2.4 K at −22.6 °C) | calculated |
| C14.13 | TVAC chamber time, four cycles | 143 (5.9 d) | h | Chapter 10 Table 10.4 (quoted); supersedes NUMBERS H4.8 104.7 h | read |
| C14.14 | ECSS-E-ST-10-03 TRR topics | 14 (topic 1 with sub-items a–h) | – | §4.3.2.2b, read from the standard | read |

## V1 Chapter 15 — Number log

Scripts (in this order):

    python3 books/V1-assembly-integration-test/analysis/ch15_soc_budget.py
    python3 books/V1-assembly-integration-test/analysis/ch15_launch_timeline.py

Run 2026-12-01 against the volume baseline. Inputs: `eps.yaml` (capacity 100 Wh, OBC 6.0 W, receivers 1.5 W, body
panel cell areas, array loss stack), `simulation.yaml` (initial SoC 90 %, separation timer 1800 s), GomSpace BPX
datasheet DS 1076870 v1.1.0 Table 2.2 [GS-BPX], SpaceX RPUG v11 Table 4-12, §§7.6, 9.5, 10 [SPX-RPUG], O1 Ch. 14 LEOP
thresholds (60 %, 50 %), eclipse fraction 0.372 (sim/tools/power_budget.py year sweep, via tools/TOOL_MAP.md).
Assumptions: `[ASSUMPTION: cell self-discharge 2 %/month (1 and 3 % sensitivity); no drain behind actuated deployment
switches; 3 h launch to deployment; 7.5 W from separation; random tumble (mean projected area A/4 per face);
launch-site activity durations and arrival at L−26 d; hazardous-operation notice sent 3 days before arrival]`.

| ID | Quantity | Value | Unit | Independent check | Label |
|---|---|---|---|---|---|
| C15.1 | Battery capacity | 3.472 | Ah | 100 Wh / 28.8 V | calculated |
| C15.2 | Standby drain at BPX maximum (120 µA) | 0.0829 | %/day | Ah and Wh routes agree (60 d: 0.1728 Ah = 4.98 Wh = 4.98 %) | calculated |
| C15.3 | SoC at launch, 30 / 60 / 90 days, 120 µA, 2 %/month | 95.5 / 91.1 / 86.6 | % | zero drain and zero self-discharge give 100 % | calculated |
| C15.4 | Same, 50 µA, 2 %/month | 97.0 / 94.0 / 91.0 | % | – | calculated |
| C15.5 | Same, 120 µA, 1 %/month and 3 %/month | 96.5/93.1/89.6 and 94.6/89.1/83.7 | % | – | calculated |
| C15.6 | 90-day drain and self-discharge terms (120 µA, 2 %/month) | 7.46; 5.91 | % | – | calculated |
| C15.7 | Charge needed for 90 % after 90 days (base / worst) | 103.4 / 106.3 | % | > 100 %: impossible | calculated |
| C15.8 | Latest last charge for 90 % at launch (2 %/month / 3 %/month) | 67.3 / 55.1 | days | 10 % / daily rate | calculated |
| C15.9 | Enable line active: rate (typ / max) | 3.46 / 5.53 | %/day | 5.0 / 8.0 mA × 24 h / 3.472 Ah | calculated |
| C15.10 | Enable line active: days 100 → 60 % (typ / max) | 11.6 / 7.2 | days | – | calculated |
| C15.11 | Enable line active: days 100 → 0 % (typ / max) | 28.9 / 18.1 | days | – | calculated |
| C15.12 | SoC at separation after 90 days + 3 h | 86.6 | % | deployment drain 0.01 % | calculated |
| C15.13 | Hours to 60 % / 50 % at 7.5 W, no generation, from 86.6 % | 3.55 / 4.88 | h | from the simulator's 90 %: 4.00 h to 60 % | calculated |
| C15.14 | Array constant K at BOL from the eps.yaml loss stack | 291.2 | W/m² | eps.yaml comment rounds to 292 | calculated |
| C15.15 | Body cell area; mean projected area (A/4) | 0.198; 0.0495 | m² | sum of px, mx, py, my, pz, mz | calculated |
| C15.16 | Tumbling orbit-average generation (eclipse 0.372) | 9.05 | W | below the 10.97 W bound of the largest face held normal | estimated |
| C15.17 | Net power while tumbling | +1.55 | W | 9.05 − 7.5 | estimated |
| C15.18 | Timer setting for "no earlier than" T with tolerance δ = 10⁻⁴ / 1 % / 5 % | 30 min: 1800.2 / 1818.2 / 1894.7 s; 45 min: 2700.3 / 2727.3 / 2842.1 s | s | T/(1 − δ) | calculated |
| C15.19 | Margin of the configured timer on the CDS 30 min rule | 0 | s | 1800 − 1800 (V1-DR-07) | calculated |
| C15.20 | Extra energy for a 45 min timer instead of 30 min | 1.875 (1.9 %) | Wh (% of capacity) | 7.5 W × 0.25 h | calculated |
| C15.21 | Customer PPF days in the plan | 6.0 | days | ≤ 45 (RPUG Table 4-12) | calculated |
| C15.22 | Days from last charge to launch in the plan | 23.0 | days | ≤ 55.1 (C15.8) | calculated |
| C15.23 | SoC at launch in the plan (2 % / 3 %/month, 120 µA) | 96.6 / 95.8 | % | – | calculated |
| C15.24 | Slip tolerated after the last charge (3 %/month) | 32.1 | days | 55.1 − 23.0 | calculated |
| C15.25 | Planned encapsulated period | 7.0 | days | ≤ 40 | calculated |
| C15.26 | Hazardous operations; all with procedure and safe state; 72 h notice met | 3 (A3, A5, A6); yes; yes | – | timeline checks in the script | calculated |
| C15.27 | Open-circuit voltage at 96.6 % SoC; SoC at which the linear OCV reaches 30 V | 33.27 V; 62.5 % | – | eps.yaml soc_0_v 24.0 V, soc_100_v 33.6 V; Chapter 5 quotes 62.5 % | calculated |

## V1 Appendix A — Number log

Script: `python3 books/V1-assembly-integration-test/analysis/ch91_testlevels_validation.py` (exit 0 when all pass;
writes `ch91_testlevels_validation.json`). Imports the functions of `ch03_test_levels.py` and `ch14_retest_cycles.py`.
Run 2026-12-01: 14/14 pass.

| ID | Benchmark | Computed | Published | Tolerance | Source |
|---|---|---|---|---|---|
| A.1 | GEVS component workmanship random | 6.789 grms | 6.8 | ± 0.05 | GEVS Table 2.4-4 |
| A.2 | GEVS generalised qualification random | 14.12 grms | 14.1 | ± 0.05 | GEVS Table 2.4-3 |
| A.3 | GEVS generalised acceptance random | 9.988 grms | 10.0 | ± 0.05 | GEVS Table 2.4-3 |
| A.4 | SpaceX rideshare MPE | 5.568 grms | 5.57 | ± 0.005 | SPX-RPUG Table 4-6 |
| A.5 | D1 teaching protoflight level | 9.601 grms | 9.6 | ± 0.05 | D1 Ch. 14 |
| A.6 | Qual/acc ratio | 1.414 | √2 | ± 0.001 | identity |
| A.7 | Sine crossover 1.25 g, 12.5 mm | 4.984 Hz | 4.98 | ± 0.01 | D1 §14.3.2 |
| A.8 | Sweep 5–100 Hz at 4 oct/min | 1.08 min | 1.08 | ± 0.005 | log₂(20)/4 |
| A.9 | Envelope closed form vs numerical | 8.189 grms | 8.189 | ± 0.001 | internal |
| A.10–A.14 | GEVS §2.6.2.2.2 rework branches | repeat all; 4+2; 8; 6+2; 10 | same | exact | GEVS |
| A.15 | Cross-check prototype vs tools/testlevels (four spectra, EOSAT-1 envelope 8.1889 grms, Miles 9.7081 grms, crossover 4.984 Hz) | max relative difference 1.0 × 10⁻¹⁰ | – | – | package run from source, no bytecode written |
| A.16 | tools/testlevels own suite | 96 tests pass; 13 benchmark files | – | – | `pytest tools/testlevels/tests`, run 2026-12-01 |

## V1 Appendix B — Number log

Script: `python3 books/V1-assembly-integration-test/analysis/ch92_vcd_status.py --md` (writes `ch92_vcd_status.json`).
Imports the requirement records of `ch02_vcd_eosat1.py`; adds R31 (Chapter 2 revision). Run 2026-12-01.

| ID | Quantity | Value | Check |
|---|---|---|---|
| B.1 | Requirements | 31 | 30 from Ch. 2 + R31 |
| B.2 | Status at AR: closed / open launch site / open in orbit / finding | 18 / 3 / 4 / 6 | sum 31 asserted; each requirement exactly one status |
| B.3 | Requirements closing in orbit and their O1 cards | R08 COM-006, R14 COM-005, R15 LEOP-005, R19 LEOP-004 | every open-orbit requirement names a card (asserted) |
| B.4 | Requirements governed by findings | R17 (V1-DR-07), R18 (V1-DR-02), R22 (V1-DR-12), R23 (V1-DR-04, -13, -14), R25 (V1-DR-03, -05), R27 (V1-DR-18) | – |

## V1 Appendix D — Number log

Script: `python3 books/V1-assembly-integration-test/analysis/ch94_derivations.py` (writes `ch94_derivations.json`).
Spacecraft inputs read from `00_baseline_check.json`. Run 2026-12-01.

| ID | Derivation | Closed form | Independent route | Agreement |
|---|---|---|---|---|
| D.1 | Log–log ASD integration, GEVS workmanship | 6.789 grms (segments 1.50, 16.80, 27.79 g²) | numerical 200 001-pt log grid 6.789 grms | exact to 4 figures; n = −1 special case 27.73 g² |
| D.2 | +3 dB | ASD × 1.995, grms × 1.4125 | convention ×2 → √2 = 1.4142 | 0.1 % |
| D.3 | Miles, f_n 150 Hz, Q 10, 0.04 g²/Hz | 9.708 grms; 3σ 29.1 g; z_rms 0.107 mm | numerical SDOF 9.715 (20–2000 Hz), 9.757 (unbounded); z_rms 0.107 mm | 0.5 % (numerator term) |
| D.4 | Sine displacement 1.875 g at 5 Hz; crossover 12.7 mm | 18.63 mm; 6.056 Hz | velocity route 18.63 mm; back-substitution 12.70 mm | exact |
| D.5 | Radiative τ; settle 1 K of 10 K | 1.94 h; linear τ ln 10 = 4.25 h | nonlinear ODE 4.12 h | 3 %; reproduces H4.4, H4.5 |
| D.6 | Dipole field 0.01118 A·m² at 1 m; torque at 30 µT | 2.236 nT axial, 1.118 nT equatorial; 3.35 × 10⁻⁷ N·m | finite-difference gradient 2.236 nT | exact; reproduces H6.4–H6.6 |
| D.7 | Doppler-rate at TCA, overhead pass, 513 km | ρ̈ = 104.459 m/s²; 766.6 Hz/s at 2200 MHz | central difference of ρ(t) 104.459 m/s² | exact to 5 figures |
| D.8 | Zero-error bits for 10⁻⁵ at 95 % | 2.9957 × 10⁵ (Poisson) | exact binomial 2.9957 × 10⁵ | fifth figure |
| D.9 | Timer setting 1 % | 45 min: 2727.3 s; 30 min: 1818.2 s | T/(1 − δ) | – |


## 2026-12-15 — values added from the GenCube review (not computed by a script)

Quoted values, each with its source and reading status. "Extracted" means read by text extraction for the GenCube
research (files 03 and 11) and not yet checked against the PDF.

| ID | Quantity | Value | Unit | Source | Status | Used in |
|---|---|---|---|---|---|---|
| Q8.1 | Mounting-hole tie, catalogue power board (default) | 510 | kΩ, with capacitors in parallel | ISIS-ICEPS2-OS-0001 issue 03_00 | extracted | §8.2.1 |
| Q8.2 | Housing tie, catalogue reaction wheel (default) | 1 MΩ with 4 × 10 nF | – | Rocket Lab RW-0.01/0.03 ICD | extracted | §8.2.1 |
| Q8.3 | Floor for an RC-tied stack reading | 10 | kΩ | ECSS-E-ST-20C Rev.2 §5.7.5 (converter secondary reference to case) | extracted; to be confirmed | Table 8.3a |
| Q8.4 | Band on the computed parallel value / hard-tie threshold | ± 20 % / 1 Ω | – | assumption of this book (V1-X19) | assumption | Table 8.3a |
| Q8.5 | Shield termination at both ends above | 0.1 MHz; edges faster than 1 µs | – | NASA-HDBK-4001A §5.2.6, §5.2.8 | read through a summary; to be confirmed | §8.1.1 |
| Q8.6 | JSC 20793 acceptance vibration, short-tolerant / not tolerant designs | 6.06 / 9.65 | grms, ≥ 1 min per axis | JSC 20793 Rev. D Appendix A, Tables A-3 and A-4 | extracted | §8.1.4 |
| Q8.7 | JSC 20793 lot-screening change limits: OCV and mass / capacity | 1 / 3 | % | JSC 20793 Rev. D §6.4.3.3 | extracted | §8.1.4 |
| Q8.8 | JSC 20793 trigger for thermal-runaway propagation evaluation | 80 Wh pack, 80 Wh/kg cells | – | JSC 20793 Rev. D §5.1.5.1 | extracted | §8.1.4 |
| Q8.9 | 6U specification ceiling on stored chemical energy | 100 | Wh | CP-6UCDS-1.0 §3.1.5 | extracted; to be read and confirmed with the launch provider | V1-DR-20 |
| Q8.10 | Bus range used for the supply-range check | 24.0 to 33.6 | V | `eps.yaml` battery | configuration | Table 8.2a |
| Q8.11 | Input ranges carried as series findings: thruster / S-band transceiver | 12 to 28 / 11 to 28 | V | owner rulings of 15 December 2026; S5, S3, S8 | ruling | §8.1.3 |
| Q10.1 | Provider's advised protoflight thermal range and cycles | −24 to +61 °C, 14 cycles | – | SpaceX Rideshare Payload User's Guide v11, Table 6-2 | extracted; to be confirmed | §10.3.1 |
| Q10.2 | 14 cycles against 4 planned; +61 °C against battery hot plateau +42.1 °C | 3.5 × ; 18.9 K | – | Q10.1, Table 10.3 | arithmetic | §10.3.1 |
| Q9.1 | Provider's advised protoflight shock test | MPE + 3 dB, 2 hits per axis | – | SpaceX guide v11, Table 6-2 | extracted; to be confirmed | §9.6 |
