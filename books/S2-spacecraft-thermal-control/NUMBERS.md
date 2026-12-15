# S2 number log — *Spacecraft Thermal Control: Design, Analysis and Test*

Every computed or assumed number the volume uses, with the script that produces it, its inputs and an
independent check. Scripts are in `analysis/`; rerun with `python3 analysis/<script>.py`. Configuration paths are
relative to `sim/configs/eosat1/`. Baseline: the working tree of 2026-12-01 (the same configuration O1's
`NUMBER_LOG.md` records at commit 2373ae0; no thermal key differs).

Labels: **[Calc]** computed by a script; **[Cfg]** read from configuration; **[Sim]** measured on the simulator
(quoted from `docs/plan_2026-11/OBC_THERMAL_ANALYSIS.md`); **[ASSUMPTION: …]** chosen without a better basis.

## Pass 0 — baseline check (`analysis/00_baseline_check.py`, run 2026-12-01)

Output: `analysis/00_baseline_check.json`. Runtime under 1 s. Needs numpy, scipy, PyYAML.

### Inputs read

| Quantity | Value | Source |
|---|---|---|
| Mean altitude | 513 km | [Cfg] `orbit.yaml altitude_km` |
| Mean motion → period | 15.24 rev/day → 94.49 min | [Cfg] `orbit.yaml tle_line2`; [Calc] |
| Inclination, RAAN at epoch | 97.39°, 120° (epoch 2026-08-20T12:00Z) | [Cfg] `orbit.yaml` |
| Earth radius in the simulator | 6371 km (the volume also runs 6378.137 km, D1's value) | [Cfg] `orbit.yaml earth_radius_km` |
| Nominal environment | S 1361 W/m², albedo 0.30, OLR 237 W/m² | [Cfg] `simulation.yaml tcs.environment` |
| Hot environment | S 1414 W/m², albedo 0.35, OLR 261 W/m² | [Cfg-doc] `docs/plan_2026-11/THERMAL_MODEL.md` §4; re-sourcing proposed in `EOSAT1_EXTENSIONS.md` X4 |
| Cold environment | S 1322 W/m², albedo 0.25, OLR 218 W/m² | as above |
| Body faces, coatings, conductors, capacitances, heaters | as configured | [Cfg] `subsystems/tcs.yaml network:`, `heaters:` |
| Cell areas, loss stack (K) | 0.060/0.060/0.030/0.030/0.018/0 m²; K = 292 W/m² BOL | [Cfg] `subsystems/eps.yaml solar_panels`, `array_losses` |
| Internal dissipation per case | hot 41.6 W, nominal (cooler off) 23.7 W, cold-season load shed 7.7 W | [Sim] OBC_THERMAL_ANALYSIS.md §8.1 `P_int` column |

### H1 — beta angle and eclipse

| Number | Value | Method | Independent check | Result |
|---|---|---|---|---|
| β over one year | −31.2° to −20.8° | [Calc] low-precision Sun ephemeris (Astronomical Almanac formula) + SSO node rate 0.98565°/day from the TLE epoch | O1 NUMBER_LOG (SGP4 propagator via `sim/tools/power_budget.py`): −31.2 to −20.8° | agrees to 0.1° |
| LTAN at epoch | 10.02 h | [Calc] | NUMBER_LOG 10:01 | agrees |
| Shadow half-angle β* | 67.7° (both radii) | [Calc] arcsin(R/(R+h)) | D1 worked example 500 km → 68.0°; falls with h as it should | consistent |
| Eclipse fraction, β = 0 (limit) | 0.376 | [Calc] cylindrical shadow | limiting case f = β*/π = 67.75/180 = 0.376 | exact |
| Eclipse fraction, \|β\| = 20.8° | 0.367 (34.7 min) | [Calc] cylindrical shadow, D1 eq. V.5 | NUMBER_LOG 0.372 (35.2 min) | differs by 0.005 (0.5 min) |
| Eclipse fraction, \|β\| = 31.2° | 0.354 (33.4–33.5 min) | [Calc] | NUMBER_LOG 0.351 (33.2 min) | differs by 0.003 |

Note on the eclipse residual: the simulator's single eclipse authority (`smo_common/orbit/eclipse.py`) uses a conical
umbra with a finite-disc penumbra on the propagated (503–530 km) SGP4 orbit; the cylindrical formula uses one mean
altitude. A residual of 0.003–0.005 (10–30 s) is the size of the penumbra crossings and the altitude variation.
Chapter 2 will show both and quote the propagator's values as the EOSAT-1 numbers; reconcile with
`analysis/02_eclipse_models.py` (planned) before the text is written.

### H2 — Earth view factors at 513 km (H = (R+h)/R = 1.0805)

| Number | Closed form | Numerical quadrature | Agreement |
|---|---|---|---|
| Nadir-facing plate | 0.8565 | 0.8565 | < 1e-4 |
| Side plate (normal ⟂ nadir) | 0.2647 | 0.2650 | 3e-4 (quadrature grid) |
| Plate tilted 45° | 0.6322 | 0.6323 | 1e-4 |
| Orientation average (sphere) | 0.3106 | mean over cos θ: 0.3106 | exact; also matches the simulator test value 0.311 |
| Nadir, WGS-84 radius | 0.8566 | — | radius choice changes F by 1e-4 |

### H3 — orbit-average absorbed environmental heat per face, nominal nadir attitude, nominal environment

Net = solar + albedo + Earth IR − electrical power extracted by the face's cells (K = 292 W/m² × cell area × cos).
Wings excluded (separate nodes on 0.05 W/K hinges).

| Face (node) | β = −31.2°: net W (W/m²) | β = −20.8°: net W (W/m²) |
|---|---|---|
| +X (panel_px) | 18.50 (224) | 19.46 (235) |
| −X (panel_mx) | 18.50 (224) | 19.46 (235) |
| +Y (panel_py), never sunlit | 2.82 (77) | 2.90 (79) |
| −Y (panel_my), sun side | 12.84 (351) | 9.63 (263) |
| +Z zenith (panel_pz) | 4.95 (219) | 5.41 (240) |
| −Z nadir radiator (panel_mz) | 5.04 (223) | 5.07 (224) |
| **Body total** | **62.65** | **61.94** |
| Sunlit fraction | 0.6458 | 0.6331 |

Independent check (closed-form orbit average of direct sun): +Z face αSA cos β/π = 6.381 W at β −31.2° and
6.974 W at −20.8°, numerical 6.38 and 6.97 W; −Y face αSA|sin β|(1 − f_ecl) = 12.950 and 8.695 W, numerical 12.95
and 8.70 W. Exact to the quoted digits. The largest-|β| case gives the larger body total, so it is the hot-case β
for the body; the smallest-|β| case (longest eclipse) is the cold-case β.

### H4 — single-node body: orbit-average equilibrium and orbit swing

Body C = 9013 J/K (all non-wing nodes), Σ εA = 0.2470 m² over A = 0.2838 m² (mean ε 0.870).
T_eq = ((Q_env + P_int)/(σ Σ εA))^¼; transient integrated for 8 orbits, last orbit reported.

| Case | β | Q_env (W) | P_int (W) | T_eq (°C) | Transient mean [min … max] (°C) | Simulator network, structure mean [Sim] |
|---|---|---|---|---|---|---|
| Hot (1414/0.35/261, imaging all orbit) | −31.2° | 67.2 | 41.6 | **+23.7** | +23.6 [+18.1 … +28.7] | +27.7 |
| Nominal, cooler off | −31.2° | 62.7 | 23.7 | **+7.1** | +7.0 [+1.8 … +11.8] | +9.9 |
| Cold-season load shed (1322/0.25/218) | −20.8° | 58.3 | 7.7 | **−11.2** | −11.2 [−16.2 … −6.5] | −11.4 |

Checks: (1) energy closure of the transient over the last orbit 4–13 J against 0.37–0.62 MJ throughput (< 3e-5);
(2) transient mean equals T_eq within 0.1 K, as it must for a small swing; (3) the single node sits 0–4 K below the
16-node simulator's structure node, which is expected because the network's warm units (OBC, AOCS, TT&C) radiate
internally and the structure is not the hottest node; (4) sensitivity: d T_eq/d P = T/(4(Q+P)) = 0.8 K/W nominal,
consistent with the ≈1 K/W "less power = colder" slope measured in OBC_THERMAL_ANALYSIS.md §8.1.

### H5 — heater authority and node time constants

| Heater | P (W) | Coupling G (W/K) | Authority P/G (K) | τ = C/G (s) | Thermostat ON/OFF (°C) | Check |
|---|---|---|---|---|---|---|
| Battery | 8.0 | 0.25 (+Y panel) + 0.05 (structure) = 0.30 | **26.7** | 1800 | +5 / +10 | numerical 3-node steady state: rise 26.67 K; THERMAL_MODEL.md §6 quotes 27 K |
| OBC | 4.0 | 0.60 conduction + 0.054 linearised internal radiation (4σεA T³, εA 0.01 m², 288 K) = 0.654 | **6.1** (6.7 conduction only) | 481 | −10 / −5 | tcs.yaml and manual 03 quote 6.7 K (conduction only); OBC_THERMAL_ANALYSIS §8.3 uses 0.66 W/K → 4.5 K for the 3 W self-heating, consistent |

### H6 — FPA cooler

| Number | Value | Check |
|---|---|---|
| Cooler parasitic UA = C/τ | 0.833 W/K | [Cfg] 100 J/K / 120 s |
| Lift at −15 °C from a +12 °C sink | 27.0 K | — |
| Heat pumped | 22.5 W | — |
| Required COP | **1.500** | tcs.yaml derivation quotes 1.50 |
| Carnot COP T_c/ΔT | 9.56 | tcs.yaml quotes 9.56 |
| Fraction of Carnot | **0.157** | tcs.yaml quotes 15.7 %; the simulator's Stirling model runs at 0.23 (`fpa_cooler_carnot_fraction`) |

### H7 — interface check on D1 §9.4.7 (MLI), not an EOSAT-1 number

| Number | Value | Check |
|---|---|---|
| Ideal ε_eff, N = 20 shields, ε = 0.03, series of N+1 gaps: 1/((N+1)(2/ε − 1)) | **7.25e-4** | N = 0 reduces to the parallel-plate result 1/(1/ε+1/ε−1) = 0.01523 (exact) |
| D1's printed formula with the same inputs | 7.61e-4 | — |
| D1's quoted value | 0.002 | does not follow from either expression: reported to the editor (PLAN.md, interfaces) |

## Assumptions used so far

- [ASSUMPTION: body faces see no wing shadowing and no inter-face external radiation] — same as the simulator
  (THERMAL_MODEL.md §7); Chapter 4 quantifies the error with the planned view-factor tool.
- [ASSUMPTION: albedo uses the flat-plate IR view factor times max(0, r̂·ŝ)] — the simulator's sub-satellite
  approximation; Chapter 2 compares it with the solar-zenith-angle correction cited in TFAWS 2023.
- [ASSUMPTION: per-case internal dissipation taken from the simulator runs] — to be replaced by the bottom-up EPS
  line budget in `analysis/11_cases.py`.

---

## Chapter number logs (merged 2026-12-03 by the volume review)

The per-chapter logs below are copied from `analysis/NUMBERS_chNN.md`, which stay in place as the working copies. All scripts were rerun from a clean shell on 2026-12-03 and reproduced every JSON output (REVIEW.md §1).

### Chapter 1 (from `analysis/NUMBERS_ch01.md`)

### S2 number log — Chapter 1 (Thermal control in the spacecraft lifecycle)

Drafting pass 1, 2026-12-01. Script: `analysis/ch01_aft_bands.py` → `ch01_aft_bands.json` (run 2026-12-01, < 1 s; needs PyYAML).
Labels: [Calc] script; [Cfg] configuration; [Sim] quoted from `docs/plan_2026-11/OBC_THERMAL_ANALYSIS.md` §8.1; [X] extension.

#### Inputs

| Quantity | Value | Source |
|---|---|---|
| Battery AFT | charge 0…+45 °C, discharge −20…+60 °C | [X1] BPX datasheet |
| OBC AFT | −25…+65 °C | [X1] iOBC brochure |
| Imager AFT | operating −10…+50 °C, survivable −25…+65 °C | [X1] TriScape100 datasheet |
| Uncertainty | 10 K pre-correlation, 5 K post | [X2] |
| ECSS margins | acceptance 5 K, qualification +5 K | [X2] (ECSS-E-ST-10-03C as read in D1) |
| GEVS margins | acceptance 5, protoflight 10, qualification 15 °C beyond AFT; fixed-setpoint heater cold margin 5 °C; system protoflight 15 °C beyond predictions | GEVS §2.6.1, §2.6.3.2.1.1 (read from the PDF 2026-12-01) |
| Simulator extremes | OBC +38.0 / −12.6 °C; battery hot max +26.9 °C; imager hot +37.9 °C, unpowered cold −26.7 °C | [Sim] |
| Thermostats | battery ON +5 / OFF +10 °C; OBC ON −10 / OFF −5 °C | [Cfg] `tcs.yaml` |
| Limits | OBC 0x0406 Y −10/+60, R −20/+70; battery 0x0407 Y +2/+40, R 0/+45 | [Cfg] `mcs/limits.yaml` |

#### Results

| Number | Value | Method | Independent check |
|---|---|---|---|
| Battery charge calc. band (10 K / 5 K) | +10…+35 / +5…+40 °C | [Calc] AFT ∓ U | U = 0 returns AFT (script check) |
| Battery discharge calc. band (10 K / 5 K) | −10…+50 / −15…+55 °C | [Calc] | as above |
| OBC calc. band (10 K / 5 K) | −15…+55 / −20…+60 °C | [Calc] | as above |
| Imager operating band (10 K / 5 K) | 0…+40 / −5…+45 °C | [Calc] | as above |
| Imager non-op band (10 K / 5 K) | −15…+55 / −20…+60 °C | [Calc] | as above |
| ECSS acceptance / qualification, OBC | −30…+70 / −35…+75 °C | [Calc] | equals GEVS acceptance / protoflight (script check `ecss_qual_equals_gevs_pf` = True for all operating ranges) |
| ECSS acc / qual, battery charge | −5…+50 / −10…+55 °C | [Calc] | same check |
| GEVS qualification, OBC; battery charge | −40…+80; −15…+60 °C | [Calc] | dimensional (AFT ± 15) |
| Strict reading calc. band (battery charge, OBC, imager) | +20…+25; −5…+45; +10…+30 °C | [Calc] AFT ∓ (5+5+10) | widths 5, 50, 20 K |
| OBC hot margin vs 10 K band | 17.0 K | [Calc] 55 − 38.0 | arithmetic |
| OBC cold margin vs 10 K band | 2.4 K | [Calc] −12.6 − (−15) | arithmetic |
| Imager hot margin vs 10 K band | 2.1 K | [Calc] 40 − 37.9 | arithmetic |
| Imager unpowered vs survivable AFT | −1.7 K | [Calc] −26.7 − (−25) | arithmetic |
| Imager unpowered vs non-op 10 K band | −11.7 K | [Calc] | arithmetic |
| Battery hot margin vs 10 K band | 8.1 K | [Calc] 35 − 26.9 | arithmetic |
| Battery thermostat ON minus charge low | 5.0 K (meets GEVS 5 °C heater rule) | [Calc] | rule check in script |
| OBC red-high − AFT high; yellow-high − AFT high; red-low − AFT low | +5.0; −5.0; +5.0 K | [Calc] | read from `limits.yaml` by the script |
| Battery red limits − charge limits | 0.0 / 0.0 K | [Calc] | as above |
| Node mass sum (dry) | 11.23 kg | [Calc] tcs.yaml masses; battery 0.6, prop 1.15 dry | battery C 539.6 vs 540, prop C 1830.4 vs 1830 J/K reconstruct the configured capacitances |
| Unallocated mass | 0.77 kg, 6.42 % of 12.0 kg | [Calc] | matches EOSAT1_SERIES_BASELINE (0.77 kg) |
| Unallocated mass as Al capacitance | 689.9 J/K, 7.65 % of body 9013 J/K | [Calc] 0.77 × 896 | body C equals NUMBERS H4 (9013 J/K) |
| Total network C (with wings) | 10 939 J/K | [Calc] | THERMAL_MODEL.md "≈10.9 kJ/K" |
| GEVS system protoflight, OBC | −27.6…+53.0 °C | [Calc] Sim extremes ∓ 15 | inside unit protoflight −35…+75 |
| Battery heater authority (WE1.2) | 26.7 K | NUMBERS H5 (pass 0) | numeric 3-node steady state 26.67 K |
| Single-node slope dT/dP (§1.1.2) | 0.8 K/W | NUMBERS H4 | — |

### Chapter 2 (from `analysis/NUMBERS_ch02.md`)

### S2 number log — Chapter 2 (The orbital thermal environment)

Drafting pass 1, 2026-12-01. Scripts (run in this order; all < 5 s): `ch02_orbit_flux.py` (also the volume's flux module),
`ch02_solar_spectrum.py`, `ch02_eclipse_models.py` (needs `sgp4`), `ch02_environment_cases.py` (reads the other JSONs).
Inputs from `sim/configs/eosat1/` (orbit.yaml TLE, 513 km, R 6371 km; tcs.yaml surfaces; eps.yaml loss stack;
simulation.yaml nominal environment 1361 / 0.30 / 237) and from the open sources named.

#### Solar flux and spectrum (`ch02_solar_spectrum.py`)

| Number | Value | Method | Independent check |
|---|---|---|---|
| Perihelion / aphelion flux (S0 1361, e 0.0167) | 1407.6 / 1316.7 W/m² | [Calc] S0/(1∓e)² | c2o_core Sun distance, 2027: 1407.7 (4 Jan) / 1316.6 (6 Jul); mean 1361.2 |
| Swing | 6.68 % (+3.43 / −3.26 %) | [Calc] | — |
| Same with S0 = 1367 | 1413.8 / 1322.5 W/m² | [Calc] | rounds to configured hot/cold 1414 / 1322 → S2-DR-03 |
| ΔS 1367 vs 1361 at perihelion; ΔT Sun-normal plate α/ε 0.817 | 6.2 W/m²; 0.42 K | [Calc] (`ch02_environment_cases.py` derived) | ΔT ≈ T/4 · ΔS/S = 374/4 × 0.0044 = 0.41 K |
| 5772 K fraction below 0.3 / 0.4 / 0.7 / 2.5 / 4 µm | 3.17 / 12.18 / 48.81 / 96.56 / 99.02 % | [Calc] numerical Planck integral | ∫M_λ = σT⁴ to 4 digits (6.2939e7) |
| 290 K fraction above 4 µm; below 2.5 µm | 99.85 %; 3.4e-6 | [Calc] | — |
| Wien peaks | 0.502 µm (5772 K), 9.99 µm (290 K) | [Calc] | — |
| Blackbody flux at 1 AU, σT⁴(R⊙/AU)² | 1361.2 W/m² | [Calc] IAU 2015 B3 constants | equals S0 = 1361 (IAU B3) |

#### β and eclipse (`ch02_eclipse_models.py`)

| Number | Value | Method | Independent check |
|---|---|---|---|
| SGP4 secular node rate | 0.98552 °/day | [Calc] sgp4 `nodedot` | SSO rate 0.98565 °/day (orbit.yaml comment) |
| β range (analytic) | −31.21 … −20.76° | [Calc] c2o_core Sun + SGP4 node rate | SGP4-propagated orbit normal −31.20 … −20.79°; NUMBER_LOG −31.2…−20.8 |
| Dates of \|β\| min / max | 2026-11-22 / 2027-07-30 | [Calc] | — |
| LTAN at epoch | 10.08 h | [Calc] c2o_core mean Sun | NUMBERS H1 10.02 h (true Sun); NUMBER_LOG 10:01 |
| β* cyl / umbra / penumbra (513 km) | 67.74 / 67.47 / 68.01° | [Calc] | β* = asin(R/r) |
| f cylindrical β 0, 20.8, 31.2 | 0.3763, 0.3672 (34.70 min), 0.3540 (33.45 min) | [Calc] closed form | brute force 200 000 pts: 0.37634, 0.36720, 0.35397; β=0 limit β*/π = 0.3763 |
| f umbra β 0, 20.8, 31.2 | 0.3749, 0.3656 (34.54), 0.3522 (33.28 min) | [Calc] | — |
| f umbra+penumbra | 0.3778, 0.3688 (34.85), 0.3558 (33.61 min) | [Calc] | — |
| Penumbra crossing | 9.1 s (20.8°), 10.1 s (31.2°) | [Calc] (f_pen − f_umb)/2 · P | — |
| SGP4 umbra fraction range | 0.3532 … 0.3673 | [Calc] finite-disc shadow, 2 s steps | — |
| SGP4 any-shadow range | 0.3567 … 0.3705 | [Calc] | — |
| SGP4 light-weighted dark fraction | 0.3552 … 0.3688 (33.56 … 34.85 min) | [Calc] | NUMBER_LOG 0.351…0.372: residuals −0.0042 / +0.0032 inside its 30 s sampling resolution 0.0053 |
| SGP4 height above 6371 km sphere | 492.2 / 502.2 / 509.1 km (min/mean/max) | [Calc] | configured 513 km is geodetic WGS-84 (D3 owns) |
| Eclipse change over the year | 1.29 min | [Calc] | — |
| Dawn-dusk problem (LTAN 18:00, 513 km, 97.39°) | β 59.2 … 90.0°; eclipses for δ > 14.87°; season 2027-05-01 … 2027-08-12 (104 days); longest 22.2 min | [Calc] β = asin(sin(i+δ)) | threshold δ = 180° − β* − i analytically = 14.87° |

#### Face fluxes (`ch02_orbit_flux.py`)

| Number | Value | Method | Independent check |
|---|---|---|---|
| Body total, β −31.2 / −20.8 | 62.65 / 61.94 W | [Calc] 3600-point orbit average | equals pass-0 H3 to 0.01 W |
| Face nets, peaks, components | Table 2.3 of the chapter | [Calc] | +Z sun closed form 6.381 / 6.974 W = numeric; −Y closed form 12.950 / 8.695 vs 12.946 / 8.699 W |
| Body peak / eclipse | 95.8 / 17.2 W (β −31.2) | [Calc] | eclipse value = Σ εqF A (IR only) |
| K BOL | 291.2 W/m² | [Calc] eps.yaml loss stack | eps.yaml comment 292 |
| Circular speed at 513 km (R 6371) | 7.61 km/s | [Calc] √(μ/r) | — |

#### Environments (`ch02_environment_cases.py`)

| Number | Value | Method | Independent check |
|---|---|---|---|
| TM Table 4.2.3-3 (high incl.) | transcribed | page image of NASA/TM-2001-211221 p. 17 checked 2026-12-01 | TFAWS-2023 slide reprint agrees for albedo and combined columns; its min/max OLR columns differ (noted in text) |
| ⟨C⟩ at \|β\| 20.8 / 31.2 | 0.0508 / 0.0612 | [Calc] linear interpolation of TM Table 4.2.1-1 | table nodes returned exactly |
| SZA correction at 60° / 90° | 0.081 / 0.314 | [Calc] TM §4.2.1 polynomial | 90° value consistent with ⟨C⟩(90°) 0.31 |
| TOA factor at 513 km | 0.9913 | [Calc] TM §3.4.1 formula | TM quotes 0.9911 at 300 km; tends to 1 with altitude |
| (1−a)S/4 | 238.2 W/m² | [Calc] | configured OLR 237 |
| Node time constants at 283 K | Table 2.1 (81 s … 2467 s; body 7086 s) | [Calc] C/(ΣG + 4σεAT³ + Σ4σ(εA)T³) | OBC 484 s vs H5 481 s (288 K, conduction + rad) |
| Governing pairs and Q (Table 2.4) | hot 90 min combined 0.321/244, Q 65.14 W; cold 90 min min-OLR 0.311/193, Q 57.51 W; hot 896 s max-OLR 0.261/294; cold 896 s min-OLR 0.381/148 | [Calc] | — |
| Single node, configured vs TM 90 min (Table 2.5) | +23.7 vs +22.3 °C; −11.2 vs −11.9 °C | [Calc] | configured rows = NUMBERS H4 |
| Differences | 1.39 K hot, 0.75 K cold | [Calc] | — |
| Annual coupled body Q (nominal a/OLR) | max 63.94 W 2027-01-17 (β −25.9, S 1406); min 61.15 W 2027-07-06 (β −30.5, S 1317) | [Calc] 5-day steps | decoupled stack 64.21 / 60.48 W bounds them |
| Coupling effect | 0.28 W → 0.19 K (slope 0.70 K/W); 0.67 W → 0.64 K (slope 0.95 K/W) | [Calc] T/(4(Q+P)) | NUMBERS H4 slope 0.8 K/W nominal |
| Problem 2.7 albedos | 0.281, 0.431, 0.551; τ 300 s ratios 2.34 (128 s) vs 2.99 (896 s) | [Calc] | — |

Assumptions: [ASSUMPTION: sub-satellite cosine albedo model with the TM orbit-average correction added]; [ASSUMPTION:
TM high-inclination statistics (ERBE 1984–1987) still representative; CERES check left as an exercise].

### Chapter 3 (from `analysis/NUMBERS_ch03.md`)

### S2 number log — Chapter 3 (Surfaces: absorptance, emittance and coatings)

Drafting pass 1, 2026-12-01. Scripts: `ch03_face_properties.py` → `ch03_face_properties.json`; `ch03_wing_plate.py` →
`ch03_wing_plate.json` (both import `ch02_orbit_flux.py`; < 5 s). Figure 3.1's schematic band averages are computed in
`figures/scripts/fig_S2_03_1_spectral.py`.

#### Face properties and cells (`ch03_face_properties.py`)

| Number | Value | Method | Independent check |
|---|---|---|---|
| ᾱ/ε̄ ±X, ±Y, +Z, −Z, wing front, wing back | 0.7102/0.8689, 0.7768/0.8626, 0.7620/0.8640, 0.2795/0.9140, 0.8844/0.85, 0.75/0.85 | [Calc] area weighting of tcs.yaml coatings | rounds to THERMAL_MODEL.md §3 table |
| Loaded-cell ᾱ_eff (BOL) ±X, ±Y, +Z, wing front | 0.554, 0.601, 0.591, 0.705 | [Calc] ᾱ − f_cell K/S | — |
| Temperature factor | 0.926 | [Calc] 1 − 0.002 (65 − 28) | — |
| K BOL / EOL / at cell terminals | 291.2 / 267.2 / 316.0 W/m² | [Calc] | K recomputed from factors 291.2; eps.yaml comments quote 292 and 267.9 (= 292 × 0.9175); the script's 267.2 = 291.2 × 0.9175 |
| η_el = K/S BOL / EOL / terminal | 0.2140 / 0.1963 / 0.2322 | [Calc] | — |
| α_eff cell BOL / EOL / terminal | 0.6960 / 0.7137 / 0.6778 | [Calc] | manual 03 "about a fifth": share 0.235 |
| Terminal − delivered Δα; extra heat per ±X face | 0.0182; 0.29 W | [Calc] | — |
| Two-wing BOL power at normal incidence | 69.9 W | [Calc] 2 × 0.120 × 291.2 | eps.yaml comment 70.1 W vs published 72 W class |
| Sun-normal plate T at α/ε = 1 | +120.46 °C (393.6 K) | [Calc] | exact (S/σ)^¼ |
| α/ε for +20 °C Sun-normal | 0.3077 | [Calc] σT⁴/S | −Z face 0.306, difference 0.0019 |
| Plate temperatures (marks in Fig 3.2) | Z-93 −15.1 / −11.0 °C; cells open 127.2 / 44.5; loaded 101.3 / 31.6; −Z face 19.5 / −1.2 (Sun-normal / nadir subsolar) | [Calc] | limiting cases α→0, ε→0 |
| Z-93 nadir plate orbit average | 209.4 W/m², −21.4 °C (β −31.2); 210.4 W/m², −21.2 °C (β −20.8) | [Calc] orbit flux routine | — |
| Net capacity at +20 °C (BOL; EOL α 0.22) | 175.8; 169.2 W/m² (−3.79 %) | [Calc] | — |
| EOL bracket (Table 3.2) | Δα 0.02/0.05/0.10 → ΔT island 0.485/1.208/2.402 K, ΔT body 0.338/0.843/1.678 K | [Calc] [ASSUMPTION: Δα bracket, X3 unsourced] | linearised ΔT body 0.339/0.847/1.693 K |
| Sensitivities | 0.240 K and 0.168 K per 0.01 Δα (island, body) | [Calc] | — |
| Baseline isolated island / body | +9.1 / +7.1 °C | [Calc] | simulator uncooled imager +10.9 °C [Sim] |
| MPPT outage +X | 3.431 W; G_local 2.024 W/K; ΔT 1.70 K local; 5.57 K body (both faces) | [Calc] | — |
| Problem 3.1 two-band α | 0.5095 | [Calc] Planck fractions from ch02 | — |

#### Wing plate (`ch03_wing_plate.py`)

| Number | Value | Method | Independent check |
|---|---|---|---|
| Wing C, τ at 280 K | 963 J/K, 764 s | [Cfg]/[Calc] | — |
| Table 3.3 (q avg, steady noon/midnight, eq, min/mean/max) | nominal −31.2: 104.03 W, +62.1/−67.5, +20.8, −45.0/+15.3/+55.5; nominal −20.8: 110.24, +68.6/−67.5, +25.0, −45.5/+18.6/+62.2; hot −20.8: 117.41, +75.2/−62.4, +29.7, −43.1/+22.9/+68.8; cold −20.8: 104.53, +62.8/−71.7, +21.2, −47.6/+15.1/+56.6 °C | [Calc] explicit integration, 12 orbits × 3600 steps | exact radiative cooling 203.875 K vs numeric 203.863 K (0.012 K) |
| Electrical per wing | 19.30 W (β −31.2), 20.68 W (−20.8) | [Calc] | — |
| cos β | 0.855 / 0.935 | [Calc] | — |
| Sunlit arc at β −31.2 | 61.0 min | [Calc] | — |
| Mean below equilibrium (6 cases) | 5.2 … 6.8 K | [Calc] | sign expected from T⁴ convexity |
| Min vs simulator −52 °C | +7.0 K (nominal −31.2), +4.4 K (cold −20.8); 6.5 % / 4.1 % of 107.7 K swing | [Calc] | [Sim] range −52…+63 °C |
| Back-ε sensitivity (β −20.8) | ε_b 0.60/0.70/0.85/0.90 → min −35.9/−40.0/−45.5/−47.2, max +71.6/+67.6/+62.2/+60.5 °C | [Calc] | monotonic |

Assumptions: [ASSUMPTION: hinge boundary at 0 °C]; [ASSUMPTION: Δα bracket 0.02–0.10 for Z-93 pending X3].

### Chapter 4 (from `analysis/NUMBERS_ch04.md`)

### S2 number log — Chapter 4 (View factors and radiative exchange)

Drafting pass 1, 2026-12-01. Scripts: `ch04_viewfactors.py` (closed forms, Monte Carlo tracer, Earth factors,
linearisation; ~10 s, seed 20261201), `ch04_internal_exchange.py` (~10 s, seed 42), `ch04_wing_body_vf.py` (~10 s,
seed 7; reads `ch03_wing_plate.json`). `tools/viewfactor` does not exist; these scripts stand in for it.

#### Closed forms and Monte Carlo (`ch04_viewfactors.py`)

| Number | Value | Method | Independent check |
|---|---|---|---|
| Perpendicular unit squares | 0.20004 | [Calc] closed form | catalogue value (HOWELL) 0.20004; MC 10⁶ rays 0.20002 |
| Parallel unit squares, c = 1 | 0.19982 | [Calc] | MC 0.20035 ± 0.00063 |
| Parallel 2×1 at 0.5; perp 1×1→1×2; 1×2→1×1 | 0.50899; 0.23285; 0.11643 | [Calc] | reciprocity 0.23285 = 2 × 0.11643; MC A1F12 0.23296, A2F21 0.23342 |
| Cube: opposite + 4 adjacent | 1.0000 | [Calc] | MC row sum 1.0000, none to space |
| MC RMS error (N = 10²…10⁶) | 0.0331, 0.0219, 0.0129, 0.0081, 0.0055, 0.0021, 0.0012, 0.00061, 0.00029 | [Calc] 20 (5) repeats | binomial σ 0.040 … 0.00040 |
| Rays for ±0.005 at 95 % | 24 590 (F 0.2); 38 416 (F 0.5) | [Calc] (1.96/δ)² F(1−F) | — |
| Earth F nadir / 45° / 60° / side / sphere | 0.8565 / 0.6322 / 0.5086 / 0.2647 / 0.3106 | [Calc] c2o_core | quadrature 0.8565 / 0.6323 / 0.5088 / 0.2650 / mean over cos θ 0.3106 |
| ρ; full-view and no-view limits | 67.74°; 22.26°; 157.74° | [Calc] | — |
| Linearised h: secant 250–290 K; error at 290 K / at mean | 4.489 W/(m² K); +23.2 % / −0.55 % | [Calc] | — |
| 330–290 K | 6.785; −18.5 % / −0.41 % | [Calc] | — |
| 4σT³ at 283 K | 5.15 W/(m² K) | [Calc] (`ch04_internal_exchange.py` derived) | — |
| Problems: hemisphere cavity F; apparent ε (0.85) | 0.5; 0.919 | [Calc] | — |
| Problem 4.4 cube (ε 0.9/0.1/0.5) | B_top,bottom 0.0358, B_bottom,top 0.3220, (εA) 0.0322 m²; B row sums 1.0000 | [Calc] Gebhart | reciprocity εAB symmetric |

#### Internal enclosure (`ch04_internal_exchange.py`)

| Number | Value | Method | Independent check |
|---|---|---|---|
| F to core (±X, ±Y, +Z, −Z) | 0.861/0.860, 0.759/0.758, 0.732, 0.733 | [Calc] MC 2×10⁵ rays | F row sums 1.0000 (core 1.0005) |
| (εA) to core, m² | 0.0548/0.0547, 0.0219/0.0218, 0.0129, 0.0008 | [Calc] Gebhart | radiosity route agrees to 5e-5; parallel-plate bound +X 0.0611 |
| (εA) to other panels | 0.0127, 0.0087/0.0088, 0.0062, 0.0004; ratio to core 0.23…0.49 | [Calc] | — |
| Configured / computed | 0.55, 0.69, 0.78, 3.97 | [Calc] | — |
| Gap 5 / 20 mm (εA) to core | +X 0.0584 / 0.0472; +Y 0.0246 / 0.0166; +Z 0.0148 / 0.0094; −Z 0.0009 / 0.0005 | [Calc] | bracket the 10 mm values |
| Implied interior ε | ±X 0.567, ±Y 0.653/0.654, +Z 0.711, −Z inner 0.199 | [Calc] bisection | — |
| −Z leak at ΔT 20 K (283/263 K) | configured 0.28 W, computed 0.07 W, conduction 0.8 W | [Calc] | → S2-DR-04 |
| +X view not on core | 13.9 % | [Calc] | — |

#### Wing–body (`ch04_wing_body_vf.py`)

| Number | Value | Method | Independent check |
|---|---|---|---|
| F +Y face → wing (both sides) | 0.327 (a 90°) … 0.402 (a 0°); orbit mean 0.356 | [Calc] MC reciprocity | direct trace 0.3978 (0°), 0.3261 (90°) |
| F wing side → +Y face | 0.041 … 0.051 (se 0.0005) | [Calc] | wing/face area ratio 3.91 |
| F wing front → +X | ≤ 0.0083 | [Calc] | +Z sees none (geometry) |
| +Y Earth view hidden | 0.097 … 0.122 of 0.2645 (mean 0.107) | [Calc] | F_earth MC 0.2645 vs closed 0.2647 |
| Irradiation from wing (orbit mean) | 4.06 W | [Calc] | product of means 4.057 W (mean σT_w⁴ 424.8 W/m²) |
| Earth load hidden | 1.14 W | [Calc] 2.82 W × F_blocked/F_earth | — |
| Net change on +Y panel | +2.92 W | [Calc] | — |
| Net exchange wing–panel at 0 °C | −1.62 … +3.14 W | [Calc] | — |
| +Y local ΔT; body ΔT (both wings) | 2.0 K (G 1.47 W/K); 4.7 K (εA 0.2470, 7.1 °C) | [Calc] | → S2-DR-05 |

Assumptions: [ASSUMPTION: core gap 10 mm]; [ASSUMPTION: interior ε 0.85, −Z inner 0.05]; [ASSUMPTION: no hinge
stand-off]; [ASSUMPTION: +Y panel at 0 °C for the exchange estimate; single-reflection approximation].

### Chapter 5 (from `analysis/NUMBERS_ch05.md`)

### NUMBERS — Chapter 5, Conduction and contact conductance

Run 2026-12-01. Scripts: `analysis/ch05_conductance.py` (→ `ch05_conductance.json`), `analysis/ch05_fin_panel.py`
(→ `ch05_fin_panel.json`), time constants from `analysis/ch06_stiffness.py` (→ `ch06_stiffness.json`, using
`ch06_network.Model.taus`). Rerun: `cd analysis && python3 ch05_conductance.py && python3 ch05_fin_panel.py`.
Labels: [Calc] computed; [Cfg] configuration; [Src] from a cited source; [ASSUMPTION] chosen without better basis.
Text values are the script outputs rounded to the digits shown.

#### Materials (NIST cryogenic material property fits, [NIST-CRYO], evaluated by `k_poly`, `k_cu`)

| ID | Quantity | Value | Inputs | Check |
|---|---|---|---|---|
| M1 | k Al 6061-T6, 293 K / 300 K | 154.4 / 155.3 W/(m·K) | NIST coefficients a–h | plausibility: familiar room-temperature handbook value ≈ 150–170 W/(m·K); fit error 0.5 % |
| M2 | k Ti-6Al-4V, 293 / 300 K | 7.37 / 7.56 W/(m·K) | NIST fit | room-temperature value ≈ 7 W/(m·K) in common references; fit 2 % |
| M3 | k Cu OFHC RRR 50, 293 / 300 K | 392.8 / 392.4 W/(m·K) | NIST rational fit | ≈ 390–400 W/(m·K) at room temperature; fit 2 % |
| M4 | k G-10 CR normal / warp, 293 K | 0.596 / 0.851 W/(m·K) | NIST fits | normal < warp, as expected for woven laminate; fit 5 % |
| M5 | ratio Al/Ti; Al/G-10 normal | 21.0; 259 | M1–M4 | arithmetic |
| M6 | through-thickness G, 1 mm Al, 0.01 m² | 1544 W/K | kA/t | dimensional |
| M7 | kt two 1 oz Cu planes; laminate; copper share | 0.0275; 0.0013 W/K; 95 % | 35 µm Cu, 1.53 mm G-10 warp | sum = 0.0288 W/K |
| M8 | kt 1 mm Al | 0.154 W/K | M1 | — |

#### Board spreading (WE in §5.1.3 and §5.5.3)

| ID | Quantity | Value | Inputs | Check |
|---|---|---|---|---|
| B1 | G/kt, PC/104 90.2 × 95.9 mm, 6 mm corner pads | 4.57 (n 121), 4.71 (181), 4.79 (241); Richardson p = 1: 5.01 | 2-D FD | second Richardson pair (181/241) 5.01; first-order convergence consistent with corner singularity |
| B2 | 1-D edge-cooled bound 12 kt W/L | 0.367 W/K | kt 0.0288 | must exceed corner-cooled value: 0.367 > 0.144 ✓ |
| B3 | G_spread two-plane board | 0.144 W/K | B1 × M7 | — |
| B4 | board + 4 corner joints (4 × 0.26) | 0.127 W/K | series | — |
| B5 | boards for 0.6 W/K: two-plane; four-plane | 4.7; 2.7 (0.222 W/K each) | B4 | — |

#### Fin / panel (WE5.3, `ch05_fin_panel.py`)

| ID | Quantity | Value | Inputs | Check |
|---|---|---|---|---|
| F1 | +X face α, ε (area-weighted) | 0.710, 0.869 | `tcs.yaml` coatings [Cfg] | Chapter 3 face table |
| F2 | absorbed peak sun / eclipse | 810 / 54.5 W/m² | α·1361 − K·f_cell + ε·237·F_side; K 292 W/m², f_cell 0.726, F_side 0.2647 | components summed |
| F3 | N_c, mL, η (1 mm Al) [ASSUMPTION skin 1 mm] | 0.0925, 0.608, 0.897 (linear 0.893) | L 113 mm, T_rail +10 °C | nonlinear BVP vs tanh(mL)/mL |
| F4 | centre − rail, sun / eclipse (1 mm Al) | +17.5 / −9.4 K (linear +17.7 / −9.4) | F2 | two routes agree to 0.2 K |
| F5 | mean − rail, sun (1 mm Al) | 11.7 K | — | ≈ 2/3 of centre rise as for parabolic profile |
| F6 | PCB-only N_c, η; centre − rail sun/eclipse | 0.496, 0.665 (linear 0.630); +52.5 / −33.9 K | kt 0.0288 | linearisation error grows with range, as expected |
| F7 | lumped panel spreading 6 kt W/L | 3.00 W/K | W 366 mm | limits: G→joints when kt→∞ |
| F8 | series with 12 × 0.132; with 12 × 0.26 | 1.04; 1.53 W/K | SOA Table 7-3 | — |
| F9 | kt needed for 1.5 W/K with 12 thin joints | 1.46 W/K (≈ 9.4 mm Al) | — | — |
| F10 | Problem 5.4 wing: h_r, m, mL, η at −45 °C | 4.58 W/(m²K), 5.45 m⁻¹, 1.86, 0.51 | two faces ε 0.85, L 342 mm [ASSUMPTION 1 mm Al] | — |

#### Joints and mounts (WE5.1, WE5.2, §5.5.3)

| ID | Quantity | Value | Inputs | Check |
|---|---|---|---|---|
| J1 | per-fastener G, 4-40: stiff / thin | 0.26 / 0.132 W/K | [SOA-2026 Table 7-6; 2022 edition Table 7-3] [Src] | inside 0.1–0.5 W/K of THERMAL_MODEL.md |
| J2 | panel fastener counts (exact), pitch | ±X 6 (5.77) / 12 (11.36), 197 / 99 mm; ±Y 4 (3.85) / 8 (7.58), 233 / 117 mm; +Z 3 (2.31) / 5 (4.55), 217 / 130 mm | G_cfg 1.5/1.0/0.6 [Cfg] | pitches typical of CubeSat panels |
| J3 | Ti standoff 5.0/3.2 mm × 15 mm: G; path | 0.00569; 0.00545 W/K | M2, area 11.59 mm² [ASSUMPTION dims] | joints change path < 5 % |
| J4 | Ti standoffs for 0.04 W/K; eight give; four give; length for four | 7.3; 0.0436; 0.0218 W/K; 7.9 mm | J3 | — |
| J5 | Al standoff 15 mm: G; path; four paths; ratio Al/Ti path | 0.119; 0.0622; 0.249 W/K; 11.4 | M1 | — |
| J6 | G-10 washer 8/3.2 × 2 mm: area; G; path; count for 0.02 | 42.2 mm²; 0.0126; 0.0115 W/K; 1.74 (two give 0.023) | M4 | — |
| J7 | battery Al standoff 10 mm; path; four paths | 0.179; 0.0753; 0.301 W/K | — | vs configured 0.30 W/K [Cfg] |
| J8 | filler bulk h and G (30 × 30 mm): 5 W/mK 0.25 mm; 6 W/mK 2 mm | 20 000 W/(m²K), 18 W/K; 3000 W/(m²K), 2.7 W/K | [SOA-2026 §7.2.4; 2022 edition §7.2.5] material classes | upper bound (no interface resistance) |
| J9 | radiative short, 0.01 m², ε_eff 0.5, 293 K | 0.0286 W/K | 4σεAT³ | ≈ 5 × J3 |
| J10 | OBC stack readings (WE5.2d, added 2026-12-15): boards from mass; handbook 3.5 boards; measured board (0.144 in series with 0.05); measured 3.5 boards; boards for 0.6 at measured | 3.5; 0.443 W/K; 0.0371 W/K; 0.130 W/K; 16.2 | 0.35 kg node [Cfg] / 0.100 kg board (S1 WE 6.1) [ASSUMPTION]; 0.05 W/K board path [PATADIA-TUD; MASON-MINXSS] | 3.5 × 0.1266 = 0.443; 1/(1/0.1442 + 1/0.05) = 0.0371 |
| J11 | Rise at 3 W with G_rad 0.0543: configured; handbook 3.5; measured 3.5 | 4.59; 6.03; 16.3 K | T5 | 3/(0.130 + 0.0543) = 16.3 |
| J12 | Series ladder, four boards on rods, spacer Al 5.0/3.2 × 13.64 mm 0.131 W/K: level conductance handbook / measured | 0.349 / 0.050 W/K | 4 × series(0.131, 0.26); 4 × 0.0125 [PATADIA-TUD] [ASSUMPTION spacer section] | — |
| J13 | Series ladder, handbook contacts: both ends G, mean (max) rise; one end | 0.284 W/K, 8.9 (9.7) K; 0.143 W/K, 15.2 (18.5) K | J12, 0.144 W/K spreading per board, G_rad/4 per board | rigid levels return 4 × 0.144 (ratio 1.000); one board, one level returns the series formula (ratio 1.000) |
| J14 | Series ladder, measured contacts: both ends; one end | 0.072 W/K, 23.8 (27.3) K; 0.029 W/K, 36.1 (44.1) K | J12 | — |
| J15 | Battery at a fifth of the configured coupling: steady heater power at +5 °C against −11.6 °C; rise per watt at 0.06 and 0.30 W/K | 1.0 W (4.97 W configured); 16.7 and 3.3 K/W | 0.06 × 16.6; 1/G; [MASON-MINXSS] for the direction | hand |
| J16 | Interface materials, 30 × 30 mm pad from per-area values (Table 5.5) | 1.0 to 4.9 W/K | [SOA-2026 Table 7-7], 0.75 to 3.5 W/(in²·°C) ÷ 6.4516 × 9 cm² | 3.5/6.4516 × 9 = 4.88 |
| J17 | Class capacities T0 to T3 (Table 5.4) | 1 W; 4 W; 4 W per 1U face; heater ≥ GΔT/0.7 | GenCube research synthesis [Est]; 0.01 × 0.85 × 545 W/m² = 4.6 W | EOSAT-1 battery 0.30 × 16.6/0.7 = 7.1 W = Figure 9.2 |

#### Capacitance and time constants (WE5.4)

| ID | Quantity | Value | Check |
|---|---|---|---|
| T1 | τ panels: mz, py, my, pz, mx, px | 81, 110, 131, 142, 161, 184 s | — |
| T2 | τ structure, ttc, obc, payload, wings, aocs | 314, 338, 481, 651, 703, 810 s | — |
| T3 | τ thruster, battery, prop | 1199, 1800, 2467 s | battery 540/0.30 = 1800 exact; OBC 315/(0.6 + 0.0543) = 481 |
| T4 | slowest network mode (from Ch. 6) | 8101 s | eigenvalue |
| T5 | OBC rise 3 W; with filler (G doubled) | 4.59 K; 2.39 K | simulator 4.5–4.6 K (OBC_THERMAL_ANALYSIS §8.1) |
| T6 | panel swings, nominal case (Ch. 6) | sunlit faces 13–32 K; −Z 3.1 K | `ch06_network.json` |

#### Problems

| ID | Value |
|---|---|
| P5.1 | Ti standoff 5.0/2.5 × 10 mm: 0.0108 W/K; path 0.0100 W/K |
| P5.2 | kt 2 × 2 oz = 0.0562 W/K; G_spread 0.282 W/K |
| P5.3 | 3.32 paths → 4, 0.301 W/K |
| P5.4 | η 0.51 (F10) |
| P5.5 | 4.59 → 2.39 K |
| P5.6 | τ 1199 s; authority 288 K; t(10→190 °C) 1178 s |
| P5.8 | measured joints: board 0.0371 W/K; 16.2 boards for 0.6 W/K; 3.5 boards 0.130 W/K, rise 16.3 K |
| P5.7 | paths 0.00545 / 0.0115 / 0.0833; total 0.100 W/K; without bracket 0.0169 W/K |

### Chapter 6 (from `analysis/NUMBERS_ch06.md`)

### NUMBERS — Chapter 6, Thermal mathematical models

Run 2026-12-01. Scripts: `analysis/ch06_network.py` (→ `ch06_network.json`; about 45 s, drives the simulator's
`thermal_network.py` for the second route), `analysis/ch06_stiffness.py`, `analysis/ch06_slab_benchmark.py`,
`analysis/ch06_problems.py`. WE6.1 values are NUMBERS.md H4 (`00_baseline_check.py`).

#### Network model inputs (WE6.3)

| ID | Quantity | Value | Source |
|---|---|---|---|
| N1 | nodes / conductors / radiative couplings / surfaces | 16 / 18 / 7 / 10 | [Cfg] `tcs.yaml network` |
| N2 | β, environment | −30.44°; nominal 1361/0.30/237, hot 1414/0.35/261 | `network_summary.json` beta; [Cfg] / X4 |
| N3 | node loads nominal: obc 3, structure 3, ttc 5.75 (1.5 + 0.85 × 5), aocs 9, payload 2.4 | 23.15 W | [Cfg] `eps.yaml`, dissipation map; [ASSUMPTION: TX on at 5 W, inferred from engine P_int and ttc node rise] |
| N4 | hot loads: + payload 5.5, + cooler 15 on structure | 41.25 W | as N3 |
| N5 | engine P_int nominal / hot | 23.65 / 41.64 W | [Sim] |
| N6 | time step implicit Euler | 7.87 s (720/orbit) | — |

#### Results

| ID | Quantity | Value | Check |
|---|---|---|---|
| R1 | orbits to periodic steady state (1e-3 K), nominal / hot | 9 / 10 | slowest eigenvalue: factor 0.497 per orbit |
| R2 | energy closure last orbit | 2.3e-9 J on 1.68 MJ | round-off |
| R3 | Newton iterations, steady state | 5 (to 1e-9 K) | — |
| R4 | Radau vs implicit Euler, max difference | 0.19 K (wing) | second integrator |
| R5 | vs simulator solver, identical inputs: worst node | 0.26 K (wings); body ≤ 0.07 K; battery duty 9.2 % both | target 0.5 K met |
| R6 | vs engine, nominal: mean differences | +0.34…+0.89 K body; aocs +1.58; battery −0.67; wing +1.73 | load allocation |
| R7 | vs engine, hot: mean differences | within ±0.6 K except aocs +0.82, battery −3.67, wing +1.24 | battery heat absent |
| R8 | battery heat implied by hot residual | 1.1 W (3.67 K × 0.30 W/K) | — |
| R9 | aocs rise above structure book / engine | 9.0 / 8.2 K → 0.8 W | G 1.0 W/K |
| R10 | Table 6.1 values | as printed (rounded from `ch06_network.json`) | — |
| R11 | steady orbit-average minus periodic mean | bus 0.3–0.9 K; wings 5.6 K | T⁴ nonlinearity (sign check: positive) |
| R12 | q_abs (after extraction) / extraction, nominal | 272.1 / 50.1 W | — |
| R13 | panel swings nominal: my 25.9, py 12.8, structure 13.8 K; OBC, AOCS above structure 4.6, 9.0 K | — | Fig 6.4 |

#### Stiffness (WE6.2, `ch06_stiffness.py`, T_ref 288.15 K)

| ID | Quantity | Value | Check |
|---|---|---|---|
| S1 | τ_min (panel_mz) book / simulator definition | 80.9 / 80.1 s | — |
| S2 | simulator Δt (0.4 τ_min), cap | 32.1 s, capped 20 s | `tcs.yaml integration` |
| S3 | λ_max; exact explicit limit 2/λ_max | 0.01374 s⁻¹; 146 s | all eigenvalues real ✓ |
| S4 | Gershgorin bound | 83.7 s | ≤ S3 ✓ |
| S5 | λ_min; slowest time constant | 1.234e-4 s⁻¹; 8101 s | — |
| S6 | fastest mode | 72.8 s | < τ_min, island coupling |
| S7 | stiffness ratio; τ_max/τ_min | 111; 30.5 | — |
| S8 | steps/orbit: explicit sim rule / exact / implicit 60 s | 284 / 39 / 95 | — |
| S9 | two-node (panel_pz + structure): G (incl. rad), h1, Δt_crit, τ1 | 0.654 W/K, 0.106 W/K, 276 s, 142 s | single node 2τ recovered |
| S10 | single-node check τ 100 s → 200 s | 200 s | eigen formula |

#### Slab benchmark (`ch06_slab_benchmark.py`)

| ID | Quantity | Value | Check |
|---|---|---|---|
| L1 | max error node 1, k = 1, 2, 4, 10 | 0.120, 0.034, 0.0091, 0.0015 | — |
| L2 | fitted order | −1.99 | second order expected |
| L3 | nodes for 1 % | 4 | — |
| L4 | k = 1 vs exp(−2 Fo) | 0 (machine) | closed form |
| L5 | time for Fo = 1: 10 mm Al; 1.6 mm FR-4 | 1.55 s; 8.7 s | [ASSUMPTION FR-4 k 0.6, ρ 1850, cp 1100] |

#### Problems (`ch06_problems.py`)

| ID | Value |
|---|---|
| P6.1 | 162 s |
| P6.2 | iterates (281.29, 261.29), (270.89, 250.89), (270.21, 250.21), (270.204, 250.204) K; steps 38.7, 10.4, 0.68, 0.0028 K; closed form 270.20 / 250.20 K |
| P6.4 | in 296.0 W, out 291.0 W, imbalance 5.0 W = 1.7 % |
| P6.5 | merged: structure +7.6 [−1.4, +15.2] (base +10.7 [+3.0, +16.8]); OBC +12.2 (+15.3); battery duty 0 %, +5.0…+11.8 °C; px base −5.8…+22.0 |
| P6.6 | cooler on: structure +23.5 (+12.8 K, 0.85 K/W), OBC +28.0, battery +16.5 °C, duty 0 %; engine +23.1 |
| P6.7 | 284 vs 95 steps; error vs 1 s reference 0.34 K explicit, 1.13 K implicit 60 s; run-time ratio machine dependent (7 and 9 in two runs) |

### Chapter 7 (from `analysis/NUMBERS_ch07.md`)

### NUMBERS — Chapter 7, Insulation

Run 2026-12-01. Script `analysis/ch07_mli.py` (→ `ch07_mli.json`, about 70 s: three network runs).

| ID | Quantity | Value | Inputs | Check |
|---|---|---|---|---|
| I1 | ideal ε*, N 20, ε 0.03 / 0.031 | 7.25e-4 / 7.50e-4 | 1/((N+1)(2/ε−1)) | N = 0 → 0.01523 = parallel plates ✓ (H7) |
| I2 | Lockheed Eq. 4-14, N_s 20, 290/250 K: q, solid share, ε* at 10/20/30/60 layers/cm | 0.149 W/m², 11 %, 8.28e-4; 0.230, 43 %, 1.28e-3; 0.410, 68 %, 2.28e-3; 1.77, 93 %, 9.87e-3 | C_s 8.95e-8, C_r 5.39e-10, ε_TR 0.031 [CR-134477]; [ASSUMPTION T_m mean of boundaries] | radiation term alone 7.35e-4 vs ideal 7.50e-4 (2 %) |
| I3 | seam 5 % at gap ε 0.667 | ε* 0.0346 (× 26.9) | area weighting | — |
| I4 | 10 mm hole in 0.01 m² | ε* 9.1e-3 | black aperture | — |
| W1 | −Z absorbed (β −31.2, nominal) | 222.8 W/m² | `ch06_network` fluxes | offsets 58 % of emission at 20 °C |
| W2 | −Z net rejection at +20 °C | 159.9 W/m² | ε 0.914 | — |
| W3 | blanketed area; leak at ε* 0.02 | 0.2612 m²; 1.03 W | [ASSUMPTION outer 250 K] | — |
| W4 | required radiator; ratio to −Z; −Z alone T | 0.155 m²; 6.8; +126 °C | load 24.7 W | ≈ half total face area |
| B1 | BPX area; εA; G_rad lin | 0.0307 m²; 0.0245 m²; 0.123 W/K (41 % of 0.30) | 93 × 86 × 41 mm [BPX]; [ASSUMPTION ε 0.80] | — |
| B2 | duty cold-season load shed: configured / + radiation / blanketed | 53.6 % / 68.9 % / 52.6 % | tumbling, cold env, heaters on | simulator 49.0 %; hand quasi-steady 52.1 % |
| B3 | configured run vs engine: battery, structure, +Y | +7.3 / −7.9 / −6.3 vs +7.4 / −8.0 / −6.6 °C | — | within 0.3 K |
| P7.1 | ε*, N 10, 0.85/0.05 boundaries | 1.48e-3 | — | symmetric reduction to 1e-19 |
| P7.2 | leak 0.01 m²: ε* 0.02; Lockheed | 0.0359 W; 0.0023 W | — | — |
| P7.5 | G at 280 K bare / tape 0.05 / blanket 0.02 | 0.122 / 0.0076 / 0.0031 W/K; tape 96 % of blanket reduction | — | — |
| P7.6 | solid term ×; ε* 20 → 60 layers/cm | 16.7; 1.28e-3 → 9.87e-3 | — | 3^2.56 = 16.7 ✓ |

### Chapter 8 (from `analysis/NUMBERS_ch08.md`)

### NUMBERS — Chapter 8, Radiators and heat transport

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
| P8.2b | strap efficiency (added 2026-12-15): factors end 0.3–1.0, packing 0.5–1.0, shape 0.5–0.75 [NASA-STRAPS]; measured Cu foil strap 0.41 W/K against ideal 401 × 111.1e-6/0.08255 = 0.54 W/K (0.76); Cu at overall 0.5 | 764 mm²; 0.684 kg | hand: 2 × 382; 2 × 0.342 |
| P8.4 | Δα 0.05 on Z-93: ΔQ; imager | +0.15 W; +38.7 °C (+0.68 K) | X3 placeholder | — |
| P8.5 | extra nadir area for −5 K; FPA floor | 0.0051 m²; +0.5 °C | — | — |
| P8.7 | G_ps 0.04: nominal / survival / hot | +10.8 / −26.7 / +37.1 °C (base +10.9 / −29.0 / +38.0) | — | — |

### Chapter 9 (from `analysis/NUMBERS_ch09.md`)

### S2 number log — Chapter 9 (heaters, thermostats, thermal control software)

Scripts: `analysis/ch09_harness.py` (network harness shared by ch09–ch12; writes `ch09_harness.json`) and
`analysis/ch09_heater_duty.py` (writes `ch09_heater_duty.json`). Run 2026-12-01 with numpy 2.5, scipy 1.18.
Rerun: `cd analysis && python3 ch09_harness.py && python3 ch09_heater_duty.py`. Config paths relative to
`sim/configs/eosat1/`. Labels: [Calc] script; [Cfg] configuration; [Sim] simulator engine quoted from
`docs/plan_2026-11/OBC_THERMAL_ANALYSIS.md`; [ASSUMPTION] stated.

#### Harness (method used by ch09–ch12)

Network built with the simulator's own `build_network` and `absorbed_flux` (`thermal_network.py`, loaded by path);
independent explicit integrator (sub-step ≤ 0.4 τ_min), thermostats, 600 s duty window, duty limits, stuck-on/open
heaters, soak leaks. Orbit: 513 km circular, R_E 6378.137 km (as `tcs_basic._geometry`), cylindrical shadow,
360 steps per 5669.3 s orbit. Attitudes: nadir (body Sun vector of `00_baseline_check.py`), sun_x
[ASSUMPTION: orbit-normal component on body +Z], sun_my, tumble (orientation averages). Wings deployed, SADA tracking.
Array electrical extraction: K_BOL = 291.2 W/m² × S/1361 × A_cell × cos i; convention "sim" = full MPP removed
(reproduces the engine); "physical" = scaled so orbit-average delivered = load [Calc].
Loads per case [ASSUMPTION: eps.yaml/tcs.yaml line loads; residual of measured P_int on the structure]:
nominal 23.14 W, safe 16.5 W, shed 7.7 W, hot 41.25 W heat + 0.75 W RF. Battery I²R/charge heat omitted.

**Independent check (harness vs engine, sim convention, β −30.4°)** — orbit means, harness − engine (K):
nominal +0.8/+1.0/−0.6/+0.4 (structure/OBC/battery/imager); safe +8.4/+8.6/−0.2/−8.1; shed −0.2/−0.2/−1.2/−1.8;
shed lines on +0.3/+0.4/−0.1/−1.2; cold −0.1/−0.1/−1.1/−2.0; cold lines on +0.4/+0.5/+0.3/−1.4;
hot 0.0/+0.2/−3.6/+0.2. Six of seven within 1 K on structure and OBC. Residuals explained: safe-mode roll
(attitude law), battery I²R + charge heat (hot), tumble vs drift (imager).

#### Numbers used in Chapter 9

| Quantity | Value | Unit | Inputs | Independent check |
|---|---|---|---|---|
| Battery G, authority, τ | 0.30; 26.7; 1800 | W/K; K; s | tcs.yaml conductors, heater 8 W, C 540 J/K | NUMBERS H5 (26.67 K); network with neighbours fixed gives exactly P/G |
| OBC G (0.600 cond + 0.054 rad), authority, τ | 0.654; 6.1 (6.7 cond only); 481 | W/K; K; s | εA 0.01 m² at 288.15 K | tcs.yaml quotes 6.7 K (conduction only) |
| Catbed authority, τ | 287.8; 1199 | K; s | 12 W, 0.0417 W/K, 50 J/K | tcs.yaml "~288 K" |
| Network rise, battery heater (cold shed) | 37.6 (panel_py +11.6) | K | orbit-average Newton steady state, sim conv. | > P/G as §9.1.1 predicts; = P/G with fixed neighbours |
| Network rise, OBC heater; structure | 10.5; 4.4 | K | same | same logic |
| Voltage derating at 24.0 V | 0.69 | — | (24.0/28.8)² | dimensional |
| Fig 9.2 sinks (battery, OBC) | −11.5; −11.1 | °C | conductance-weighted neighbours, heater off, cold shed, β −30.4° | — |
| Battery P_req for +5 °C; installed at 70 % | 4.96; 7.09 | W | G(T−T_s) | ≤ configured 8 W |
| OBC P_req for −10 °C | 0.74 | W | same | — |
| Battery duty, cold shed lines on, sim conv.: β −30.4 / −20.8 / −31.2 | 51.8 / 54.4 / 52.1 | % | 16 orbits, last 3 averaged | engine 49 % at −30.4° (OBC_THERMAL_ANALYSIS §8.1) |
| Same, physical conv. | 36.0 / 37.6 / 35.6 | % | — | — |
| Hand duty, fixed sink | 72 (5.7 W) | % | 0.30 × (7.5 − (−11.5)) / 8 | conservative upper bound vs 51.8 % |
| Battery min/max under thermostat | +4.9 / +10.1 | °C | — | thermostat band |
| Fig 9.1: +Y panel, structure ranges | −15.3…+0.8; −13.8…−2.2 | °C | sim conv., β −30.4° | — |
| Heating / cooling rate max at battery | 0.68 / 0.80 | K/min | trace gradient | P/C = 0.89 K/min upper bound |
| Cycles per orbit; heater energy per orbit; in eclipse | 3–4; 6.26; 2.97 (22.3 min on) | —; Wh; Wh | last orbit | E = P × t_on |
| Eclipse length (fig case) | 33.3 | min | harness, β −30.4° | NUMBERS H1 33.4 min at |β| 31.2 |
| Load-shed eclipse drain | 4.3 | Wh | 7.7 W × 0.556 h | — |
| Minimum hysteresis (±0.5 K, 60 s) | 2.5 | K | 2u + (0.68+0.80)×1 min | — |
| 6 W BPX heater: authority; duty sim/phys (β −20.8) | 20.0; 70.0 / 53.3 | K; % | heater_power override | 54.4 × 8/6 = 72.5 % (1/P scaling) |
| FDIR duty limits → battery min (100/50/30/10/0 %) | +4.9 / +2.5 / −3.6 / −11.1 / −15.4 | °C | β −20.8, sim conv. | monotone; 0 % ≈ unheated |
| Battery mean at those limits | +7.7 / +4.8 / −0.7 / −8.2 / −12.6 | °C | — | — |
| Band lowering 3 K | 0.9 W, 11 pp | W; % | 0.30 × 3 | — |
| Catbed: t to 190 °C from +10 closed / two-node | 1178 (19.6 min) / 1170 | s | τ ln form; solve_ivp, module free | agree 0.7 % |
| Catbed from 0 °C / −10 °C | 1294 / 1424 | s | closed form | — |
| Catbed: module rise at 190; hold duty at 210 °C; energy to 190 | 2.4 K; 69.5 %; 3.93 Wh | — | — | initial slope 0.24 K/s |
| Stuck-on (nominal): start; t to 40 °C; final mean/max | +8.1; 126 min; +41.2/+43.8 | °C; min; °C | sim conv. | initial rate 0.89 K/min |
| Stuck-on (hot): start; t to 40 / 45 °C; final mean/max | +19.4; 28 / 42 min; +56.0/+58.7 | — | — | hand 28.8 min to 45 °C (rate only) |
| Open-circuit battery heater, cold shed β −20.8 | mean −11.9, min −14.7, duty 100 % | °C | — | vs 0 % limit −15.4 (OBC heater difference) |
| Problems: P1 4.0 / 5.7 W; P5 −5.7 °C; P8 t 23.7 min, P = 15.8 W | — | — | `problems`, `text_checks` keys | closed forms |

### Chapter 10 (from `analysis/NUMBERS_ch10.md`)

### S2 number log — Chapter 10 (variable and storage devices)

Scripts: `analysis/ch10_cooler.py` (→ `ch10_cooler.json`), `analysis/ch10_pcm.py` (→ `ch10_pcm.json`),
`analysis/ch10_vardevice.py` (→ `ch10_vardevice.json`); network from `ch09_harness.py`. Run 2026-12-01.
Rerun 2026-12-04 on the iodine `tcs.yaml` network (prop 600 J/K on 0.4 + 1.0 W/K; reservoir 200 J/K on 0.057 W/K); the values below are that rerun's.
Rerun in that order (`ch10_vardevice.py` imports `ch10_cooler.py`).

| Quantity | Value | Unit | Inputs | Independent check |
|---|---|---|---|---|
| FPA parasitic UA | 0.833 | W/K | tcs.yaml fpa zone 100 J/K / 120 s | NUMBERS H6 |
| Lift, pumped heat, COP at +12 °C sink | 27.0; 22.5; 1.50 | K; W; — | setpoint −15 °C, 15 W | tcs.yaml derivation 1.50 |
| Carnot COP; fraction | 9.56; 15.7 % | — | Tc/ΔT | tcs.yaml 9.56, 15.7 % |
| TEC COP_max (Goldsmid), ZT 0.73 / 0.70 | 0.87 / 0.83 | — | Tm mean of Th, Tc | tcs.yaml quotes 0.88 (Tm choice) |
| Floor at +12 °C (idle); margin | −20.4; +5.4 | °C; K | η 0.23, quadratic | bracketed root identical |
| Floor at +16.4 °C (engine nominal standby, cooler on); margin; COP needed (fraction) | −16.2; +1.2; 1.74 (21.2 %) | — | — | engine "≈ 2 K" margin (transient vs steady) |
| Floor at +37.9 °C imaging (engine hot); margin; COP needed (fraction) | +5.1; −20.1; 3.07 (63.0 %) | — | Q_L 2 W | engine FPA +5.1 °C (exact) |
| Sink limit for −15 °C: idle / imaging / TEC idle | +17.7 / +16.5 / +6.6 | °C | brentq | — |
| Carnot-limit lift (η 1, no load, uncapped) | 63.2 | K | — | residual 7e-15 W |
| Floor slope vs sink | 0.99 | K/K | 21.5 K sink → 21.3 K floor | near-linear as derived |
| Cooler bus cost (engine): structure / OBC / imager rise | 13.2 / 13.2 / 5.5; 0.88 K/W | K | §8.1 nominal vs cooler off | Ch 12 slope 0.86 K/W |
| Imager if it followed structure | +24.1 | °C | 10.9 + 13.2 | > 17.7 limit |
| Imager island C | 1125 | J/K | payload 990 + panel_mz 135 | — |
| Capture pulse: E; ΔT; eicosane mass | 372; 0.33; 1.5 | J; K; g | 3.1 W × 120 s; L 246 kJ/kg [SSC21-P2-06 published value] | OBC study 0.3 K |
| 10-min pass: E; ΔT adiabatic; PCM; device | 1860; 1.65; 7.6; 15 | J; K; g; g | [ASSUMPTION 50 % PCM fraction] | — |
| Problem 1: 20 W × 10 min | 12 kJ; 48.8 g eicosane; 49.2 g octadecane | — | L 246/244 kJ/kg | — |
| Island hot idle / imaging equilibrium; G_eff; τ | +21.2 / +38.3; 0.181; 6221 s (1.73 h) | °C; W/K | Newton steady state, hot inputs | first-order 120 s rise 0.33 K = adiabatic |
| 10-min pass rise with rejection | 1.58 | K | first-order | ≈ adiabatic 1.65 |
| Continuous hot imaging: t to 37 °C; 12 h end with/without 30 g PCM; melt fraction | 4.4 h; +37.1 / +38.3 °C; 0.79 | — | lumped island, G_pcm 2 W/K [ASSUMPTION] | PCM heat flow ≤ 0.181×1.3 ≈ 0.24 W |
| −Z ε baseline (area-weighted) | 0.914 | — | 0.85×0.92 + 0.15×0.88 | THERMAL_MODEL.md 0.91 |
| Table 10.1 rows (ε_white 0.92/0.70/0.50/0.30/0.15): cold min | −30.5/−25.9/−20.8/−14.4/−8.4 | °C | cold shed lines off, β −20.8, sim conv. | single-node estimate 46 K per halving vs network 13.4 K (paths explained) |
| … nominal imager mean | +11.3/+15.5/+20.5/+26.9/+33.3 | °C | nominal cooler off | — |
| … nominal FPA floor imaging | −19.9/−15.9/−11.3/−5.2/+0.8 | °C | cooler model | — |
| … hot imager mean | +38.7/+45.1/+52.6/+62.5/+72.6 | °C | hot, physical conv. | — |
| Survival heater P → imager min (0/0.5/1/1.5/2/3 W) | −30.5/−26.5/−22.6/−18.8/−15.1/−8.0 | °C | cold shed, β −20.8 | slope 7.5 K/W vs hot-island 5.5 K/W; (243/311)³ = 0.48 |
| P for −20 °C / −25 °C min | 1.35 / 0.69 | W | interpolation | — |
| Trade totals (baseline / power-heavy) | heater 4.10/3.80; rule 3.70/4.15; VE 3.25/3.40; PCM 2.95/3.55; deployable 2.70/3.30 | — | scores [ASSUMPTION: author judgement] | weights sum 1.00 |
| Problem 6 tie | w = 0.22, 3.94 | — | heater 3.50+2w, rule 4.60−3w | — |
| Problem 4 louvre | εA 0.0209 / 0.0137 m²; ratio 1.52; A 0.0261 m²; ε_closed 0.53 | — | 10 W @ 30 °C, 5 W @ 10 °C | — |
| Problem 5 switch | G_on ≥ 0.10, G_off ≤ 0.05 W/K, 2:1 | — | 1 W | — |
| PCM cycles in 3 years | ≈ 16 700 | — | 15.24 orbits/day | — |

### Chapter 11 (from `analysis/NUMBERS_ch11.md`)

### S2 number log — Chapter 11 (worst cases, uncertainty, margins)

Scripts: `analysis/ch11_cases.py` (→ `ch11_cases.json`), `analysis/ch11_margins.py` (→ `ch11_margins.json`,
includes Monte Carlo text checks), `analysis/ch11_monte_carlo.py 2000` (→ `ch11_monte_carlo.json`, seed 20261201,
runtime 379 s; 99 s on the rerun). Network: `ch09_harness.py`. Run 2026-12-01. Order: cases → monte_carlo → margins.
Rerun 2026-12-04 on the iodine `tcs.yaml` network (prop 600 J/K on 0.4 + 1.0 W/K; reservoir 200 J/K on 0.057 W/K); the values below are that rerun's.
The 2026-12-04 third pass ran `ch11_margins.py` before `ch11_monte_carlo.py`, so its Monte Carlo text checks were stale; `ch11_margins.py` was rerun after the Monte Carlo on 2026-12-04 (margins unchanged, text checks refreshed).

#### Case definitions (Fig 11.1)

HOT-OP: hot env 1414/0.35/261, β −31.2°, nadir, imaging + cooler + TX (41.2 W), EOL Δα +0.05 on Z-93 fractions
[ASSUMPTION: X3 provisional], physical array convention. HOT-OP-B: same, BOL. COLD-OP: cold env, β −20.8°,
nadir, nominal cooler off, sim convention. SAFE-C: cold, β −20.8°, sun_x [ASSUMPTION roll], safe loads.
SURV-ON / SURV-OFF: cold, β −20.8°, tumble, OBC + RX, heater lines on / off. 18 orbits; duty last 3 orbits.

| Quantity | Value | Unit | Check |
|---|---|---|---|
| Eclipse at β −20.8 / −31.2 (harness) | 34.9 / 33.3 | min | NUMBERS H1 34.7 / 33.4 (R_E 6371) |
| Body absorbed heat at β −31.2 / −20.8 | 62.65 / 61.94 | W | NUMBERS H3 |
| Table 11.1 (min/mean/max °C) | as in chapter, from `ch11_cases.json` | °C | SURV-OFF vs engine cold-season shed: structure −12.1 vs −11.4, OBC −7.4 vs −6.7, battery −12.6 vs −10.9 (≤ 1.7 K) |
| Propulsion module (iodine body) min/mean/max: HOT-OP / COLD-OP / SAFE-C / SURV-ON / SURV-OFF | +16.7/+25.8/+40.0; −2.9/+5.4/+19.0; −5.7/+1.1/+6.6; −15.2/−9.3/−3.8; −18.9/−13.0/−7.6 | °C | former module HOT-OP +24.5/+27.3/+31.0; hot swing 23.3 K against 6.5 K |
| Propulsion module margin by hand (AFT −40/+50 °C, satsearch listing via the iodine baseline note) | design −28.9 … +50.0 °C; cold +11.1 K, hot +0.0 K (+0.02) | K | `ch11_margins.py` does not carry the unit; arithmetic on Table 11.1 |
| P_int per case | 41.2 / 24.5 / 17.9 / 12.0 / 7.7 | W | includes heater duty |
| Battery duty COLD-OP / SAFE-C / SURV-ON | 17 / 18 / 53 | % | — |
| EOL effect: imager / OBC max | +0.9 / +0.8 | K | HOT-OP − HOT-OP-B |
| −Z α BOL → EOL | 0.28 → 0.32 | — | 0.85×(0.17+0.05) + 0.15×0.90 |
| FPA floor HOT-OP / HOT-OP-B | +6.7 / +5.8 | °C | ch10 cooler model |
| Bus slope used in §11.1.3 | 0.86 | K/W | ch12_obc_modes |

#### Margins (Table 11.4), U = 10 K

| Case / unit | Cold margin (K) | Hot margin (K) |
|---|---|---|
| HOT-OP battery / OBC / imager | +9.5 / +43.1 / +38.5 | +9.9 / +15.0 / −0.5 |
| HOT-OP-B imager | — | +0.5 |
| HOT-OP FPA vs −15 °C | — | −21.7 |
| COLD-OP battery (thermostat) / OBC / imager | +5.0 / +21.7 / +6.8 | +24.9 / +37.8 / +31.8 |
| SAFE-C battery / OBC / imager (non-op) | +4.9 / +19.7 / −15.7 | +24.9 / +38.3 / +83.8 |
| SURV-ON battery / OBC / imager (non-op) | +5.0 / +6.8 / −13.3 | +24.9 / +53.6 / +80.7 |
| SURV-OFF battery (non-op) / OBC / imager (non-op) | −5.3 / +2.8 / −15.5 | +59.6 / +57.7 / +82.8 |

Check: each margin recomputable from Table 11.1 by the two formulas (script performs only that arithmetic).
ECSS chain: OBC pred −12.2…+40.0, design −22.2…+50.0, acceptance −27.2…+55.0, qualification −32.2…+60.0 °C;
GEVS protoflight on AFT −35…+75 °C. Battery: design +5.0…+35.1, acceptance 0.0…+40.1, qualification −5.0…+45.1 °C.
Imager survival margin before uncertainty: −3.3 (SURV-ON) to −5.7 K (SAFE-C).

#### Sensitivity and Monte Carlo (N = 2000 per case, 120 steps/orbit, 12 orbits)

| Output | Nominal | MC mean (σ) | Percentile [95 % CI] | Stack | Stack − pct | Pct − nominal | Stack − nominal |
|---|---|---|---|---|---|---|---|
| OBC max HOT-OP | 39.65 | 39.70 (1.78) | P95 42.58 [42.47, 42.69] | 48.24 | 5.66 | 2.93 | 8.59 |
| Imager max HOT-OP | 40.30 | 40.31 (2.35) | P95 44.03 [43.90, 44.16] | 49.44 | 5.40 | 3.74 | 9.14 |
| Imager min SURV-ON | −28.55 | −28.57 (1.09) | P5 −30.39 [−30.51, −30.31] | −34.49 | 4.10 | — | — |
| OBC min SURV-ON | −8.51 | −8.38 (1.10) | P5 −10.03 [−10.04, −10.02] | −10.01 | 0.01 | — | heater clamps |
| Battery duty SURV-ON | 55.8 % | 53.9 % (4.7) | P95 61.9 % [61.7, 62.2] | 75.8 % | 13.9 pp | — | — |

Resolution check (120 vs 360 steps at nominal inputs): −0.30 K (OBC max), −0.24 K (imager max), −0.33 (OBC min),
−0.23 (imager min). RSS-from-tornado σ: 2.06 / 2.46 / 1.31 / 1.34 K / 5.9 pp (vs MC 1.78 / 2.35 / 1.10 / 1.09 /
4.7): higher, as expected when group members move together. Stack lies beyond all 2000 samples for the hot outputs,
imager minimum and duty. Tornado values: `ch11_monte_carlo.json` key `tornado` (e.g. P_int ±10 %: OBC max
−2.75/+2.71 K, imager max −3.74/+3.66 K). Ranges [ASSUMPTION]: G ×0.8–1.2, α/ε ±0.02, albedo ±0.03,
OLR ±12 W/m², P_int ×0.9–1.1.
Problem 7: CI width 0.22 K at N 2000 → ~8000 runs to halve. Problem 3: imager max EOL − BOL 1.03 K (+40.54 − 39.51); Δα for zero imager margin ≈ 0.05 × 0.49/1.03 ≈ 0.02 (the former answer's 0.95 K did not match the case maxima).

### Chapter 12 (from `analysis/NUMBERS_ch12.md`)

### S2 number log — Chapter 12 (the OBC thermal case)

Scripts: `analysis/ch12_obc_zone.py` (→ `ch12_obc_zone.json`), `analysis/ch12_obc_modes.py` (→ `ch12_obc_modes.json`;
needs `00_baseline_check.json`, `ch09_harness.json`, `ch10_pcm.json`), `analysis/ch12_obc_soak.py`
(→ `ch12_obc_soak.json`). Run 2026-12-01. Simulator values quoted from `docs/plan_2026-11/OBC_THERMAL_ANALYSIS.md`.
Rerun 2026-12-04 on the iodine `tcs.yaml` network (prop 600 J/K on 0.4 + 1.0 W/K; reservoir 200 J/K on 0.057 W/K); the values below are that rerun's.

| Quantity | Value | Unit | Inputs | Independent check |
|---|---|---|---|---|
| Zone UA; τ_eff; orbit-average sink | 0.889; 809; 11.27 | W/K; s; °C | C 800, τ 900, G 0.1, f_ecl 0.363 | study §2 (809 s) |
| Zone heater authority (with / without battery path) | 4.04 / 4.5 | K | 4 W | study 4.0 / 4.5 K |
| Six-case hand T_ss vs simulator | max |Δ| 0.24 | K | Table 12.1 | study §4.1 (0.25 K) |
| Zone orbit swing closed form / integrated | 1.639 / 1.639 | K | square-wave response | study's 1.8 K estimate (no battery path) |
| R1 deepest soak (zone) | −9.4 | K | battery +7.5 °C | study −9.4 K |
| R2 heater power (zone) | 17.9 (72 % of 25 W) | W | — | study 17.9 W |
| Single-node slope hot / nominal / cold | 0.68 / 0.81 / 0.99 | K/W | T/(4(Q+P)), NUMBERS H4 | — |
| Network slope structure (fit; low end; high end); OBC | 0.86 (0.95; 0.78); 1.05 | K/W | nadir, nominal env, β −30.4, 8–45 W, lines off | falls with T as single-node predicts |
| Engine mode-to-mode slope structure / OBC | 0.99 / 0.99 | K/W | 38.5 → 7.7 W | study "about 1 K/W" |
| OBC offset over structure: hand / network | 4.6 / 5.2 | K | 3 W / 0.654 W/K | engine 4.5–4.6 K |
| Harness − engine table (Table 12.2) | see NUMBERS_ch09 | K | — | — |
| Surplus array power discarded (sim conv.): nominal / safe / shed / hot | 27.1 / 40.0 / 12.9 / 11.0 | W | MPP capability − load | — |
| Structure, physical − sim conv. | +4.1 … +5.8 (cold/nominal), +1.6 (hot) | K | ch09_harness | — |
| Default OBC soak: leak; zone move factor | −12 W; 1.46× | — | G 0.6 W/K × −20 K | engine "~1.4×" |
| Soak harness vs engine (pre; off mean/min; on mean/min; duty; after) | +15.3 vs +14.9; −13.9/−19.9 vs −13.6/−20.4; −8.3/−11.6 vs −8.6/−12.8; 53 vs 55 %; +14.7 vs +12.6 | °C | 3 orbits off (4.7 h), 4 on (6.3 h) vs engine 4 h / 6 h | ≤ 0.4 K on means |
| Soak scan (−10/−15/−20/−25/−30 K): OBC mean; min; duty | +1.1/−4.5/−8.3/−10.7/−17.9; −4.6/−10.0/−11.6/−16.5/−23.7; 0/15/50/100/100 % | °C | lines on from start | deepest recoverable −20 K |
| Network dT/dP at OBC | 2.44 | K/W | orbit-average Newton | 4 W × 2.44 = 9.8 K recovery vs 36 K soak impact (1.46 × 25) |
| WE12.4 power for +6.5 °C under −25 K soak (network) | 11.1 | W | — | zone model 17.9 W |
| Power for −5 °C under −20 K soak | 3.5 | W | — | 4 W heater cycles (Table 12.3) |
| OBC limits: red-high over AFT; proposed red/yellow high; design max; gap | 5; +60/+55; +50.0; 10.0 | K; °C | iOBC +65 °C | — |
| Problem 3: safe +X vs −Y (cold env): OBC mean; array capability | +10.7 vs −6.6 °C; 53.5 vs 5.4 W | — | sun_x / sun_my | power-negative at −Y |
| Problem 4: OBC on +Y: nominal mean/min; hot max | +15.3→+11.3 / +9.6→+5.8; +37.5→+30.4 | °C | conductor moved | — |
| Hot-season FPA: island idle; floor idle; floor end of 10-min pass; setpoint proposal | +21.2; −11.7; −9.1; −8 | °C | ch10 island + cooler model | — |
| Continuous hot imaging until floor reaches −3 °C | 66 | min | sink 29.3 °C, τ 1.73 h | — |
| Safe vs nominal (engine) structure; cooler effect; shed cost | 9.3; 13.2; 17–31 | K | §8.1 | — |
| Network OBC orbit swing (nominal / shed / cold) | 11.4 / 9.8 / 9.3 | K | fig 12.1 traces | zone 1.6 K |

### Chapter 13 (from `analysis/NUMBERS_ch13.md`)

### NUMBERS — Chapter 13 (thermal testing)

Run 2026-12-01. All scripts in `analysis/`; rerun in this order: `ch13_test_levels.py`, `ch13_stabilisation.py`,
`ch13_chamber.py`, `ch13_problems.py` (the last two read the others' JSON; `ch13_chamber.py` reads
`ch13_stabilisation.json`; `ch13_problems.py` reads all three). Shared model: `ch13_netlib.py` (independent
implementation of the `tcs.yaml network:` block; self-check `python3 ch13_netlib.py` reproduces the simulator's
nominal and hot cases within 0.6 K for structure, OBC, battery and imager means, OBC_THERMAL_ANALYSIS §8.1).
Rerun 2026-12-04 on the iodine `tcs.yaml` network (prop 600 J/K on 0.4 + 1.0 W/K; reservoir 200 J/K on 0.057 W/K); the values below are that rerun's.
The 2026-12-04 third pass ran these scripts alphabetically, so `ch13_chamber.py` and `ch13_problems.py` read the pre-iodine `ch13_stabilisation.json` (chamber column, chamber-minus-flight errors, P13.2, P13.4 chamber value, P13.5). Both were rerun in the order above on 2026-12-04; the 3.11 K thruster error that pass recorded was that artefact.

Labels: [Calc] script result; [Cfg] configuration; [Sim] simulator run (`docs/plan_2026-11/obc_thermal/network_summary.json`);
[ASSUMPTION] stated basis.

#### Model inputs used throughout

| Item | Value | Basis |
|---|---|---|
| Hot-case dissipation | 41.55 W (OBC 6, RX 1.5, TX 5 billed/4.25 dissipated, imager 5.5, cooler 15 on structure, AOCS 8.6, battery 0.7) | [ASSUMPTION: AOCS 8.6 W and battery 0.7 W chosen so the total matches the simulator's measured 41.6 W] |
| Nominal (cooler off) dissipation | 22.6 W + thermostat heaters (AOCS 12, OBC 6, RX 1.5, imager idle 2.4, battery 0.7) | [Cfg] eps.yaml, simulation.yaml; battery heat [ASSUMPTION] |
| Shroud | black, 100 K | [ASSUMPTION] typical LN2 shroud |
| Shroud emission 100 K / black 290 K | 5.67 / 401.05 W/m² (ratio 0.0141) | [Calc] ch13_chamber.json |

#### WE13.1 / Section 13.3 — equivalent sinks (`ch13_chamber.py`)

| Number | Value | Check |
|---|---|---|
| Hot op. body total Q̄ | 67.15 W | vs H3 62.65 W nominal env, same β: higher S, albedo, OLR, consistent |
| ±X Q̄ / T_sink (hot) | 19.80 W / −9.1 °C | T_sink⁴ = Q/(εAσ), dimensional check |
| +Y Q̄ / T_sink (hot, cold, survival) | 3.20 W −67.6 °C; 2.56 W −78.6 °C; 7.60 W −17.9 °C | +Y never sunlit in nadir: only albedo/IR, consistent |
| −Y Q̄ / T_sink (hot, cold, survival) | 13.61 W +22.1 °C; 9.09 W −6.2 °C; 7.60 W −17.9 °C | −Y direct-sun share ∝ |sin β|: hot β 31.2 > cold 20.8 |
| +Z (hot, cold, survival) | 5.15 W −12.0; 5.26 W −10.6; 4.64 W −18.7 °C | |
| −Z (hot, cold, survival) | 5.60 W −10.2; 4.60 W −22.8; 2.91 W −49.9 °C | |
| Cold op. / survival body totals | 58.19 / 55.25 W | cold op. vs H4 cold 58.3 W (same env, β): agrees |
| −Y hot Q range | 2.18 … 21.49 W | min = albedo/IR only (eclipse) |
| 2 % heater error on −Y hot | 0.27 W | 0.02 × 13.61 |

#### Table 13.4 — flight vs chamber, hot case (`ch13_chamber.py`)

Flight: transient, 16 orbits, last orbit. Chamber: steady, stowed wings, 100 K shroud, orbit-average heaters.

| Node | Flight mean, min, max (°C) | Steady avg-input (°C) | Chamber (°C) | T⁴ effect / configuration (K) |
|---|---|---|---|---|
| structure | 27.67, 20.04, 33.80 | 28.37 | 29.14 | 0.70 / 0.77 |
| panel_my | 26.53, 10.09, 35.94 | 27.40 | 28.24 | 0.87 / 0.84 |
| panel_mz | 34.47, 33.08, 36.39 | 34.72 | 35.54 | 0.25 / 0.82 |
| obc | 32.19, 26.29, 37.48 | 32.89 | 33.66 | 0.69 / 0.77 |
| battery | 23.13, 20.32, 25.73 | 23.93 | 24.54 | 0.79 / 0.62 |
| payload | 38.00, 37.09, 38.91 | 38.26 | 39.08 | 0.25 / 0.82 |
| prop (iodine body) | 23.54, 15.00, 36.84 | 24.24 | 25.04 | 0.70 / 0.80 |
| Max chamber − flight mean (units / panels) | 1.50 / 1.71 K | | | Check: sign of T⁴ effect positive (Jensen: convex emission), as theory requires |

#### WE13.1 stabilisation (`ch13_stabilisation.py`)

| Number | Value | Method / check |
|---|---|---|
| C all nodes (stowed wings) / body only | 9859.2 / 7933.2 J/K | sum of tcs.yaml; H4's 9013 J/K is the pre-iodine body (former module 1830 J/K) |
| Body εA | 0.2470 m² | matches H4 |
| Chamber structure T | 302.3 K (29.14 °C) | steady solve |
| G_rad = 4σεAT³ | 1.548 W/K | |
| τ single node (all) / (body) | 6370 s (1.77 h) / 5126 s | |
| t* single node, 5 K → 0.1 °C/h | 5.91 h (21 284 s) | closed form τ ln(ΔT0/(τr)) |
| Eigen τ1…τ4 | 7909, 5386, 3605, 2143 s | linearised C⁻¹J at chamber steady state; mode shapes: τ1 structure, imager, wings; τ2 imager island; τ3 iodine reservoir (local 3509 s); τ4 battery |
| t* from τ1 | 6.87 h (+4 h = 10.87 h) | closed form |
| t* numerical, full nonlinear network | 7.26 h (+4 h = 11.26 h) | second method; within 6 % of τ1 estimate |
| Local τ: structure, OBC, imager, battery, +X panel, −Z panel | 311, 473, 651, 1800, 180, 80 s | C_i/(−J_ii) |
| Battery alone t* | 2.30 h | 1800 ln(100) s, closed form exact |

#### WE13.2 campaign duration (`ch13_stabilisation.py`)

Inputs [ASSUMPTION]: plate G 1.0 W/K, overdrive 10 K, 1 °C/min cap, tolerance 2 °C, functional test 2 h, pump-down 8 h,
bakeout 24 h, return 6 h, 3 TB cases × 11.26 h.

| Number | Value | Check |
|---|---|---|
| Plateaus (structure) | +45.41 / −12.78 °C | from ch13_test_levels |
| τ at hot / cold plateau | 0.97 / 1.38 h | C/(G_plate + 4σεAT³) |
| Transition up / down | 1.76 / 2.30 h | 58.2 K at 1 °C/min alone = 58 min (lower bound) |
| First ramp (ambient → hot) / last (cold → ambient) | 1.06 / 1.46 h | |
| Dwell hot / cold (tailored) | 4.94 / 5.68 h | t*(τ, 2 K) + 2 h |
| 4 cyc tailored: TVAC / total | 59.5 / 131.3 h (5.5 d); hot dwell 19.8 h, cold 22.7 h | |
| 12 cyc tailored | 177.0 / 248.8 h (10.4 d); hot dwell 59.3 h | |
| 4 cyc, 24 h dwells | 209.0 / 280.8 h (11.7 d) | |
| 12 cyc, 24 h dwells | 625.5 / 697.2 h (29.1 d) | |
| Figure 13.1 timeline total | 137.3 h | 131.3 h + 3 × 2 h transitions into TB cases |

#### WE13.3 test levels (`ch13_test_levels.py`)

Predictions [Sim] from network_summary.json (operating = heater lines on; imager: powered cases only).

| Unit | Prediction (°C) | (a) AFT±10 | (b) ECSS qual from prediction; margin to datasheet | (c) GEVS PF from prediction; margin |
|---|---|---|---|---|
| Battery (charge 0/45; cold end thermostat 5 − 0.5) | +4.99 / +26.93 | −10 / +55 | −5.5 / +46.9; −5.5 / −1.9 K | −0.5 / +41.9; −0.5 / +3.1 K |
| OBC (−25/65) | −9.15 / +38.00 | −35 / +75 | −29.2 / +58.0; −4.2 / +7.0 K | −24.2 / +53.0; +0.9 / +12.0 K |
| Imager op (−10/50) | +10.13 / +38.86 | −20 / +60 | −9.9 / +58.9; +0.1 / −8.9 K | −4.9 / +53.9; +5.1 / −3.9 K |
| Imager non-op min | −30.77 (cold) | | margin to −25: −5.8 K | |

Check: OBC (a) equals Chapter 1 protoflight band (ch01_aft_bands.json, −35/+75).

System plateau limits: hot offsets battery −7.34, OBC +3.73, imager +4.59 K → structure max 52.3, 61.3, **45.4** °C;
cold offsets +3.57, +5.94, −12.22 K → structure min −23.6, −30.9, **−12.8** °C. Structure predictions +34.27 (hot max),
−18.54 (cold min). Hot plateau 11.14 K above prediction; ECSS wants +54.27. Cold plateau 5.77 K warmer than prediction.

#### Problems (`ch13_problems.py`)

P13.1 −15/+55; −30/+70; −35/+75; −35/+75; −20/+60. P13.2 1.77 h, 5.91 h, 9.91 h. P13.3 −0.5 °C (hot 41.9). P13.4 see
above. P13.5 131.3, 248.8, 280.8, 697.2 h. P13.6 28. P13.7 0.16 g, 0.01 g. P13.8 +22.1, −6.2, −17.9 °C. P13.9 2.30 h.

### Chapter 14 (from `analysis/NUMBERS_ch14.md`)

### NUMBERS — Chapter 14 (correlation)

Run 2026-12-01. Scripts: `ch14_simarticle.py` (loads `sim/.../models/thermal_network.py` read-only as the test
article), `ch14_correlation.py` (seed 20261201), `ch14_inflight.py` (seed 20261202), `ch14_problems.py`.
Rerun order: correlation, inflight, problems. Measurement noise σ = 0.25 K [ASSUMPTION: X5 ±0.5 K read as 2σ].
Rerun 2026-12-04 on the iodine `tcs.yaml` network (prop 600 J/K on 0.4 + 1.0 W/K; reservoir 200 J/K on 0.057 W/K); the values below are that rerun's.

#### WE14.1 synthetic balance correlation

| Number | Value | Check |
|---|---|---|
| Code check at true parameters (test article vs book model) | 2.8e-12 K, 2.2e-13 W | independent codes agree to round-off: second method |
| True battery heater duty hot / cold / survival | 0 / 9.99 / 45.54 % | |
| Start set | conductances ×1.3/×0.7 alternating, (εA)int ×1.3, ε_ext ×0.92 | |
| Before: mean / sd / max / n>5 K / duty error | +4.89 K / 1.82 K / 9.86 K / 20 of 42 / 18.5 pts | mean dominated by ε_ext: −73 K per ln ε × ln 0.92 = +6.1 K, consistent |
| After: mean / sd / max / duty error | −0.0006 K / 0.22 K / 0.57 K / 0.24 pts | sd ≈ injected σ 0.25 K: residual = noise |
| nfev | 8 | |
| Fitted multipliers (1σ ln) | pmX 1.018 (0.104); pmY 1.003 (0.080); pZ 0.935 (0.109); mZ 0.909 (0.262); obc 0.969 (0.077); bat_pY 1.010 (0.043); bat_str 0.962 (0.195); payload_mZ 1.045 (0.088); ttc 0.987 (0.038); aocs 0.956 (0.019); eA_int 1.104 (0.718); eps_ext 1.0007 (0.0010) | 11 of 12 within 2σ of truth (1.0); aocs at 2.4σ (also 2.4σ in the pre-iodine run, where the text had said all) |
| Singular values (max, min) / condition | 1561.0, 1.28 / 1220 | |
| Top correlations | mZ–eA_int −0.991; pmX–eA_int −0.910; pmX–mZ +0.901; pmY–eA_int −0.873; pmX–pmY +0.871; pmY–mZ +0.865 | |
| Sensitivity: ε_ext column | −73 K/ln (hot), −50…−56 (survival) | single node dT/dlnε = −T/4 = −75 K at 300 K (ch14_problems text) |
| 10 % ε change in hot case | −6.96 K | −73 ln 1.1 |
| −Z back linearised G at 300 K | 0.018 W/K | 4σ·0.003·300³ |
| Four-case fit (extra 3 W on −Z face): 1σ mZ / eA_int; condition; corr mZ–eA | 0.167 / 0.590; 1098; −0.985 | improvement vs 0.262 / 0.718; 1220 |
| Flight hot-case 2σ from parameter covariance: OBC / battery / imager | 0.33 / 0.43 / 0.47 K | linearised propagation, central differences |
| Fitted-model error vs truth (same) | −0.05 / −0.12 / −0.17 K | within 2σ |
| Start-set error (same) | +4.31 / +5.25 / +7.57 K | |

#### WE14.2 / 14.3 in-orbit correlation (`ch14_inflight.py`)

| Number | Value | Check |
|---|---|---|
| Samples per sensor (3 orbits at 60 s) | 284 | 3 × 94.49 min / 1 min |
| Model at true parameters vs data: mean / sd / max | +0.032 / 0.260 / 1.06 K; node RMS 0.23–0.30 K | equals noise: transient code check |
| Before (start ±30 %): mean / sd / max | +0.19 / 1.55 / 5.26 K; RMS −Y 1.94 K, −Z 0.23 K | −Z unperturbed, consistent |
| After: mean / sd / max | +0.02 / 0.254 / 0.96 K | |
| Fitted pmX / pmY / pZ / obc (1σ ln) | 1.000 (0.0018) / 0.995 (0.0022) / 0.994 (0.0014) / 1.011 (0.0026) | pZ, obc 4.3σ off, pmY 2.1σ: model-form floor ≈ 1 % |
| Correlations among the four (script) | pZ–obc +1.000; others ≤ 0.15 in magnitude | the +1.000 comes from the optimiser's final finite-difference Jacobian; a Jacobian recomputed at the solution (steps 1e-3, 1e-2, 5e-2 in ln p; check run 2026-12-04, not committed) gives −0.03 to −0.06; the chapter reports neither as a result |
| nfev | 29 | |

#### Problems (`ch14_problems.py`)

P14.1 mean 1.39 K, sd 2.08 K, one > 5 K. P14.2 −0.991; 0.262→0.167, 0.718→0.590. P14.3 P_h 0.799 W, G 0.250 W/K;
0.273 W/K with +0.5 K error. P14.5 94.5 samples/orbit, 33.4 in eclipse. P14.6 factor 2.05; condition 1220.

### Chapter 15 (from `analysis/NUMBERS_ch15.md`)

### NUMBERS — Chapter 15 (operations)

Run 2026-12-01. Scripts: `ch15_limits_audit.py`, `ch15_stuck_heater.py`, `ch15_fpa_duty.py`, `ch15_trends.py`,
`ch15_problems.py` (reads the others).

#### WE15.1 limits audit (`ch15_limits_audit.py`, reads configuration at run time)

| Number | Value | Check |
|---|---|---|
| Stuck-heater rate P/C: battery / OBC / catbed | 0.89 / 0.76 / 14.4 K/min | adiabatic upper bound |
| Onboard response time | 68 s (60 s HK + 8 s check) | [Cfg] hk_structures SID 3, limits check_interval_s |
| Ground response | 90 min | [ASSUMPTION] one contact gap |
| Rise in 68 s: OBC / battery | 0.86 / 1.01 K | |
| Rise in 90 min: OBC / battery | 68.6 / 80.0 K | |
| OBC red margin to AFT (cold / hot) | +5 / −5 K | fails check A (red-high 70 > 65) |
| Battery red margin | 0 / 0 K | |
| Rule-of-15.1.2 OBC red / yellow | −20/+60, −15/+55 | |
| Rate monitor 2.0 °C/min fires for: | catbed only | |
| Heater power: MCS yellow/red high; S12 high; installed; battery+catbed | 12.5 / 14 W; 24.5 W; 24 W; 20 W | |
| Unmonitored temperatures | 0x0400–0x0405 (0x0409 mirrored at 0x0B05) | |
| Battery other definitions: S12 0x0407 WARNING; TCS warn/alarm; CTG-004 | −10/45; 0/40, −10/50; 2/42 | FDIR heater-off at >42 (fdir.yaml) |
| FPA CTG-004 yellow vs MCS | −45/−15 vs −22/+14 | |

#### WE15.2 FPA duty (`ch15_fpa_duty.py`)

| Number | Value | Check |
|---|---|---|
| UA, ηP | 0.833 W/K, 3.45 W | [Cfg] 100/120; 0.23 × 15 |
| Floor at sink +12 °C idle / imaging | −20.35 / −19.24 °C | tcs.yaml comment: −20.35 / −19.24: exact |
| Sink max for −15 °C hold (imaging) / ready (−10 °C) | +16.51 / +21.83 °C | brentq on floor |
| d = 1, hot loads: imager mean / max, floor max | +38.03 / +38.97 °C, +6.14 °C | [Sim] +37.9 °C, FPA +5.1 mean (+6.0 max) |
| Hot env: d_max hold / ready | 2.77 % (2.62 min) / 18.3 % (17.31 min) | bisection, 8 halvings |
| Nominal env: d_max hold / ready | 15.5 % (14.69 min) / 33.3 % (31.48 min) | |
| Power-sustainable duty | 77.9–83.7 % | O1 NUMBER_LOG |
| Floor slope | 2–3 K per 10 % duty | sweep |

#### WE15.3 stuck battery heater (`ch15_stuck_heater.py`)

| Case | Before | to +40 / +45 / +50 | final orbit mean / max |
|---|---|---|---|
| Nominal (network) | +9.7 °C | 113 / 316 min / not reached | +43.2 / +45.9 °C |
| Hot (network) | +21.8 °C | 23.5 / 33.6 / 85.6 min | +58.6 / +61.3 °C |
| Hot single node (τ 1800 s, T∞ +48.5 °C) | | 34.4 / 61.2 min / not reached | second method; slower because mounts held fixed |
| OBC stuck, hot | +32.3 °C | not reached (final max +46.9 °C) | |

#### Catbed preheat (`ch15_problems.py`)

τ 1199 s; from +8 °C: T∞ 295.8 °C, 20.0 min, 4.0 Wh; from −11.7 °C: 24.1 min, 4.8 Wh. Check: authority 12/0.0417 = 288 K (tcs.yaml).

#### WE15.4 seasons and degradation (`ch15_trends.py`)

| Number | Value | Check |
|---|---|---|
| Dates (NUMBER_LOG days 345, 95 from epoch 2026-08-20) | 2027-07-31 (β −31.2°), 2026-11-23 (β −20.8°) | Ch. 2: 30 July, 22 November |
| S on those dates | 1320.4 / 1395.7 W/m² | e = 0.0167, perihelion day 3 |
| −Y orbit-average July / November | +9.86 / +9.15 °C (Δ +0.71 K) | sun on −Y ∝ |sin β|; S lower in July: opposing drivers |
| Other panels Δ / structure Δ | −1.0 … −2.2 / −1.36 K | weaker Sun dominates where β matters little |
| Sensitivity per 0.01 Δα(white): −Z, imager / other panels | 0.20 / 0.11–0.15 K | −Z 85 % white: largest |
| Δα 0.05: −Y / −Z / +Y | 0.69 / 0.98 / 0.56 K | |
| Battery Δ between dates | 0.07 K | thermostat-held |

#### WE15.2 addition — TM 90-min hot set (1407.6 / 0.321 / 244)

d_max hold 10.0 % (9.4 min), ready 26.9 % (25.4 min).
