# S3 — Number log

Every computed or assumed number used in *Spacecraft Power Systems*. Each row gives the value, unit, the script that
produces it, its inputs and the independent check (DRAFTING_BRIEF §4). Configuration baseline: `sim/configs/eosat1/`
as on disk 2026-12-01 (same baseline as O1's NUMBER_LOG.md). Rerun:

    python3 books/S3-spacecraft-power-systems/analysis/00_baseline_check.py

Output also in `analysis/out/00_baseline.json`. The simulator reference run (`sim/tools/power_budget.py --profile all
--orbits 12`, EOL) was repeated on 2026-12-01 and reproduced the O1 number log exactly.

Labels: **C** calculated, **E** estimated (basis given), **A** assumed (`[ASSUMPTION: …]`), **R** read from config.

## Headline numbers (pass 0, 2026-12-01)

| ID | Quantity | Value | Unit | Label | Script / inputs | Independent check | Date |
|---|---|---|---|---|---|---|---|
| H1.1 | Orbit period | 94.49 | min | C | 00_baseline_check.py; TLE mean motion 15.24 rev/day | Kepler with a = R_eq + 513 km gives 94.88 min; the 0.4 % gap is the mean-motion vs altitude convention (see note N1) | 2026-12-01 |
| H1.2 | J2 nodal rate at i = 97.39° | 0.9872 | deg/day | C | a from mean motion, J2 = 1.08263e-3 | Sun-synchronous rate 0.9856 deg/day (0.16 % apart: the Kepler-only a ignores the J2 correction to mean motion) | 2026-12-01 |
| H1.3 | LTAN | 10.02 | h | C | RAAN 120° at TLE epoch 2026-232.5, low-precision solar RA | Mission definition: LTAN about 10:00 | 2026-12-01 |
| H1.4 | \|β\| range over a year | 20.6–30.7 | deg | C | analytic SSO precession + solar ephemeris, daily for 366 d | Simulator SGP4 sweep 20.8–31.2° (O1 log); agreement within 0.5° | 2026-12-01 |
| H1.5 | β sign | negative all year | — | C | as H1.4 | Manual 01_eps.md: −Y body face lit, +Y dark | 2026-12-01 |
| H1.6 | Eclipse fraction range | 0.358–0.370 | — | C | cylindrical shadow, f = acos(√(h²+2Rh)/(a cos β))/π | Simulator (conical shadow, SGP4) 0.351–0.372; cylindrical model narrower as expected (no penumbra) | 2026-12-01 |
| H1.7 | Eclipse duration | 33.8–34.9 | min | C | fraction × period | O1 log 33.2–35.2 min | 2026-12-01 |
| H2.1 | Plane-of-array constant K, BOL | 291.2 | W/m² | C | 1361 × 0.295 × 0.85 × [1 − 0.0020 × (65 − 28)] × 0.97 × 0.95 | eps.yaml and manual quote 292 W/m² (rounded) | 2026-12-01 |
| H2.2 | Array age factor at 3-yr EOL | 0.9175 | — | C | linear law 1 − 0.0275 × 3 (eps_basic) | compounded law (1 − 0.0275)³ = 0.9197; difference 0.2 % | 2026-12-01 |
| H2.3 | K, 3-yr EOL | 267.2 | W/m² | C | K_BOL × 0.9175 | Endurosat 6U wing "19.2 W in LEO" over 0.0715 m² = 268.5 W/m² (POWER_SIZING.md; product page 2026-12-01 confirms 30+ % BOL / 29+ % EOL cells) | 2026-12-01 |
| H3.1 | Orbit-average generation, NOMINAL, BOL, worst-generation β | 49.8 | W | C | closed form, β = −30.7°, f = 0.358 | numeric quadrature 49.77 W; simulator 49.1 W (+1.4 %) | 2026-12-01 |
| H3.2 | Orbit-average generation, NOMINAL, EOL, worst-generation β | 45.7 | W | C | as H3.1 with K_EOL | numeric 45.67 W; simulator 45.1 W (+1.3 %) | 2026-12-01 |
| H3.3 | Orbit-average generation, BOL, longest-eclipse β | 52.0 | W | C | β = −20.6°, f = 0.370 | numeric 52.00 W; simulator 51.2 W (+1.6 %) | 2026-12-01 |
| H3.4 | Orbit-average generation, EOL, longest-eclipse β | 47.7 | W | C | as H3.3 with K_EOL | numeric 47.71 W; simulator 47.0 W (+1.5 %) | 2026-12-01 |
| H3.5 | Wing pair, BOL, normal incidence | 69.9 | W | C | 0.240 m² × K_BOL | MMA eHaWK 6U+ "starts at 72 W" (NASA SoA via POWER_SIZING.md) | 2026-12-01 |
| H4.1 | Fixed nominal loads | 18.9 | W | C | OBC 6 + S-band RX 1.5 + AOCS NOMINAL 9 + payload standby 2.4 (eps.yaml, aocs.yaml) | simulator line averages 18.90 W | 2026-12-01 |
| H4.2 | Transmitter duty, nominal profile | 0.499 | — | C | pass duty 0.332 incl. 300 s hold + 25 % commanding of the remainder | power_budget.py COMMANDING_DUTY convention | 2026-12-01 |
| H4.3 | Nominal orbit-average load | 22.9 | W | C | fixed + simulator TX (3.60 W) + battery heater (0.37 W) | simulator 22.9 W; **manual 01_eps.md §3 mode table still says ~29 W (stale, see open question 4)** | 2026-12-01 |
| H5.1 | Eclipse energy, longest eclipse | 13.3 | Wh | C | 22.9 W × 34.9 min, discharge efficiency 1.0 (eps.yaml) | O1 ch. 17: about 13 Wh per 35-min eclipse | 2026-12-01 |
| H5.2 | Eclipse depth of discharge, nameplate | 13.3 | % | C | 13.3 Wh / 100 Wh | simulator per-orbit SoC minima 85.3–88.9 % under a CV-taper ceiling that starts at 90 % (swing of order 11–14 %); manual limit 35 % | 2026-12-01 |
| H5.3 | Eclipse DoD against the datasheet window | 15.3 | % | C | 13.3 Wh / 87 Wh (GomSpace DS 1076870, 23.6–32.0 V) | — (same energy, different denominator) | 2026-12-01 |
| H5.4 | Charge–discharge cycles per year | 5566 | 1/yr | C | 15.24 × 365.25 | GomSpace DS 1076871 lifetime projection assumes 5500 cycles/yr | 2026-12-01 |
| H5.5 | NMC cycle life at 13.3 % DoD | ≈27 300 | cycles | E | D1 §9.3.2 fit N = 618 DoD^−1.88 (Preger et al. 2020, 25 °C, 0.5C/1C) | 3-yr requirement 16 700 cycles; ratio 1.63. Screening value only (lab cells, 25 °C) | 2026-12-01 |
| H5.6 | OCV at end of longest eclipse, from 90 % SoC | 31.4 | V | C | linear OCV 24.0 + 9.6 × SoC | above UV flag 28.4 V by 3.0 V | 2026-12-01 |
| H6.1 | Energy margin per orbit, EOL, worst-generation β | 35.9 | Wh | C | (45.7 − 22.9) W × 94.49 min | simulator 35.0 Wh | 2026-12-01 |
| H6.2 | Energy margin per orbit, EOL, longest eclipse | 39.1 | Wh | C | (47.7 − 22.9) W × T | simulator 37.9 Wh | 2026-12-01 |
| H6.3 | Power margin, GSFC definition, EOL worst β | 49.9 | % | C | (available − estimated)/available | GSFC-STD-1000I Table 1.06-1: > 5 % at launch, > 25 % pre-Phase A | 2026-12-01 |
| H7.1 | Series cells in battery | 8 | — | C | 28.8 V / 3.6 V | BPX 8S-1P (DS 1076870) | 2026-12-01 |
| H7.2 | Battery voltage at full charge with one cell shorted | 29.4 | V | C | 7 × 4.2 V | UV flag 28.4 V, EPS safe 27.7 V (simulation.yaml): only 1.0 V of headroom at 100 % SoC | 2026-12-01 |
| H7.3 | Same, at the GomSpace recommended end-of-charge 4.0 V/cell | 28.0 | V | C | 7 × 4.0 V | below the UV flag: a single shorted cell would hold the bus in load shed. ECSS-E-ST-20C Rev.2 §5.6.2e asks for one-cell-failure tolerance | 2026-12-01 |
| H7.4 | SoC at the UV flag, healthy 8S | 45.8 | % | C | (28.4 − 24.0)/9.6 | simulation.yaml comment 45.8 % | 2026-12-01 |

## Notes

- **N1 — altitude vs mean motion.** The TLE mean motion (15.24 rev/day) gives a = 6872 km, 494 km above the
  equatorial radius (501 km above the 6371 km mean radius used in orbit.yaml), against the 513 km quoted in
  orbit.yaml. A circular orbit 513 km above R_eq would have T = 94.88 min. The eclipse fraction moves by about 0.002
  across that range, which does not change any S3 conclusion. Reported to the editor through the interfaces list in
  PLAN.md (owner: O1/S5); S3 uses the propagated values.
- **N2 — MPPT efficiency 0.97** is a code constant (`eps_basic.EPSState.mppt_efficiency`), not a config key.
- **N3 — conservative eclipse load.** H5.1 keeps the full nominal orbit-average load (TX duty included) through
  eclipse, as O1 does. The eclipse-specific load without transmitter (fixed loads 18.9 W) gives 11.0 Wh and 11.0 % DoD.

## Assumptions in force

None of the headline numbers rests on an assumption beyond the configuration and the cited datasheets.
Assumptions that later chapters will need are listed in `EOSAT1_EXTENSIONS.md` and will be entered here with
`[ASSUMPTION: …]` when a script first uses them.

---

## Chapter number logs (merged in the review pass, 2026-12-01)

Copied from analysis/NUMBERS_chNN.md and NUMBERS_appendices.md, which stay in place; the chapter files are the record of each drafting pass. Finding labels F*n*, C*n*-*m* and chapter-local numbers in these logs are provisional; Appendix E, Table E.1 maps each to its final S3-DR-nn identifier. Figure numbers in the chapter 1, 3, 4, 5 and 6 logs predate the review renumbering (see REVIEW.md).

### NUMBERS — Chapter 1 (EPS requirements)

Script: `analysis/ch01_requirements.py` (imports `ch02_geometry.py`). Run 2026-12-01; full output in
`analysis/out/ch01_requirements.log` and `.json`. Labels: C calculated, E estimated, A assumed, R read from config.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Peak bus power (imaging pass, HIGH-rate TX) | 62.0 | W | C | OBC 6 + RX 1.5 + TX HIGH 11 + payload imaging 5.5 + cooler 15 + AOCS FINE 15 + battery heater 8 (eps.yaml, aocs.yaml, simulation.yaml) | Sum checked by hand; every term is a config value |
| Peak / orbit-average | 2.71 | — | C | 62.0 / 22.9 | — |
| Peak current at 24.0 V / 33.6 V | 2.58 / 1.85 | A | C | P/V | dimensional |
| Load energy per orbit | 36.1 | Wh | C | 22.9 W × 94.49 min | NUMBERS H6.1 arithmetic |
| Eclipse energy, longest eclipse | 13.3 | Wh | C | 22.9 W × 34.9 min | NUMBERS H5.1; O1 ≈ 13 Wh |
| Wing string cell area | 0.0543 | m² | C | 18 × 30.18 cm² (EXT-S3-02/03 [ASSUMPTION]) | — |
| ΔP, one wing string lost (EOL, worst β) | 8.0 | W | C | 267.2 × 0.0543 × cos 30.66° × (1 − 0.3576) | wing term 35.4 W × 0.0543/0.240 = 8.0 W (second route) |
| EOL generation, one string lost | 37.6 | W | C | 45.67 − 8.02 | — |
| EPS-R1 ratio (nominal) / EPS-R2 (imaging) | 1.64 / 1.42 | — | C | 37.65/22.9; /26.5 | — |
| eps_basic "string A" (half array) lost | 23.5 W, ratio 1.03 | W | C | −Y wing + −Y body + −X wake | not used in R1 (section, not string) |
| 3-year cycles | 16 699 | cycles | C | 15.24 × 365.25 × 3 | GomSpace 5500/yr × 3 = 16 500 |
| DoD limit / actual | 2.62 | — | C | 0.35 / 0.1334 | — |
| Cycle-life screen at 13.3 % DoD | 27 285 | cycles | E | D1 fit N = 618 DoD^−1.88 (Preger 2020) | NUMBERS H5.5 (27 300) |
| SAFE load (bottom up) | 14.6 | W | E | 6 + 1.5 + 4 (COARSE_SUN) + 5 × 0.499 + 0.64 | manual "~20 W" (stale, like F4) |
| One cell shorted, full charge | 29.4 | V | C | 7 × 4.2 | NUMBERS H7.2 |
| Headroom to UV flag | 1.0 | V | C | 29.4 − 28.4 | — |
| SoC at UV flag, 7-cell pack | 88.1 | % | C | (28.4 − 21.0)/(29.4 − 21.0), linear OCV | limiting case: 8 cells gives 45.8 % (H7.4) |
| LEOP tumbling generation vs unswitched load | 9.26 vs 7.5; ratio 1.23 | W | C | ch02 Cauchy result | see NUMBERS_ch02 |
| Margin, GSFC form, EOL worst β / longest eclipse | 49.9 / 52.0 | % | C | (G − L)/G | NUMBERS H6.3 (49.9 %) |
| Margin, ratio form | 99.4 / 108.3 | % | C | G/L − 1 | limiting case: both forms → 0 as G → L |
| Energy margin per orbit | 35.9 / 39.1 | Wh | C | (G − L) × T | simulator 35.0 / 37.9 Wh |
| 5 % margin thresholds | 24.05 (ratio), 24.11 (GSFC) | W | C | 1.05 L; L/0.95 | — |
| GSFC margin, imaging profile | 42.0 | % | C | (45.67 − 26.5)/45.67 | — |
| 10-min peak in eclipse | 10.3 Wh, 10.3 % DoD; 19.9 Wh, 19.9 % with nominal eclipse | — | C | 62 W × 10 min; 13.34 + (62 − 22.9)/6 | — |
| OC trip / line current (24.0–33.6 V) | obc 8.0–11.2; ttc_rx 4.8–6.7; ttc_tx 2.2–3.1; payload 10.9–15.3; fpa_cooler 1.6–2.2; htr_bat 1.5–2.1; htr_obc 1.8–2.5; aocs 1.28–1.79; prop 1.37–1.92 | — | C | trips eps_basic OC_THRESHOLDS; max line powers from config | manual claim "150 % of nominal": contradicted (finding F8) |
| OBC trip power at 28.8 V | 57.6 | W | C | 2.0 A × 28.8 V | — |
| 150 % OBC trip at 24 V | 0.375 | A | C | 1.5 × 6/24 | — |
| Jacklin (2019) Appendix A entries | 199 | — | C | keyword parser on `analysis/data/jacklin2019_appendixA.txt` | Jacklin's own summary percentages quoted separately |
| Entries mentioning power | 30 (15.1 %) | — | C | regex in script | manual skim: ~6 entries are consequential mentions (e.g. BIRD, MAST, SwissCube) |
| No contact / unknown | 89 | — | C | regex | — |
| Power share of entries with a stated failure | 27.3 | % | C | 30/110 | — |
| Jacklin summary: failed or partial 2000–2016 | 41.3 (24.2 total, 11 partial, 6.1 launch) | % | R | Jacklin 2019 summary | sums: 24.2 + 11.0 + 6.1 = 41.3 |

### NUMBERS — Chapter 2 (Sunlight, orbit and eclipse)

Script: `analysis/ch02_geometry.py`. Run 2026-12-01; output `analysis/out/ch02_geometry.log` and `.json`.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Irradiance perihelion / aphelion | 1407.6 / 1316.7 | W/m² | C | 1361/(1 ∓ 0.0167)² | ephemeris distance over 366 d: 1316.6–1407.6 |
| Period | 94.49 | min | C | TLE mean motion 15.24 rev/d | NUMBERS H1.1 |
| Semi-major axis; height above R_eq | 6871.9; 493.8 | km | C | Kepler | NUMBERS note N1 |
| J2 node rate | 0.9872 | deg/d | C | J2 = 1.08263e-3 | SSO rate 0.9856 deg/d |
| LTAN | 10.02 | h | C | RAAN 120°, solar RA at epoch | mission: 10:00 |
| \|β\| range; sign | 20.6–30.7; negative all year | deg | C | analytic node + low-precision Sun, 366 d | simulator SGP4 20.8–31.2° |
| Worst-β day; longest-eclipse day | 2027-07-29; 2026-11-23 | — | C | sweep from TLE epoch | — |
| Eclipse fraction; duration | 0.358–0.370; 33.8–34.9 min | — | C | cylindrical shadow | simulator 0.351–0.372; 33.2–35.2 min |
| Eclipse-free threshold β* | 68.1 | deg | C | arccos(√(h²+2Rh)/a) | equals Earth angular radius ρ = 68.15° (identity) |
| β at equinox: LTAN 12:00 / 10:00 / 06:00 | 0.02 / −29.7 / −82.5 | deg | C | 2027-03-20 | limiting case noon ≈ 0 |
| \|β\| range at LTAN 10:30 | 13.8–23.6 | deg | C | RAAN + 7.5° | — |
| Conical shadow at worst β: umbra / total | 0.3558 / 0.3593 | — | C | apparent disc radii, 200 000-point quadrature | brackets cylindrical 0.3576 |
| Penumbra per crossing (worst β / longest eclipse) | 10.0 / 9.1 | s | C | numerical | closed-form estimate 2α/(n dψ/dφ) = 10.04 s |
| Earth / Sun angular radius | 68.15 / 0.266 | deg | C | — | — |
| Temperature factor 65 °C | 0.926 | — | C | 1 − 0.0020 × 37 | — |
| K BOL / EOL | 291.2 / 267.2 | W/m² | C | loss stack, eps.yaml; MPPT 0.97 code constant | NUMBERS H2.1, H2.3 |
| Wings at normal incidence BOL | 69.9 | W | C | 0.240 × 291.2 | MMA eHaWK "starts at 72 W" |
| Peak instantaneous BOL, β = 0 | 88.1 (at 73.3° from noon) | W | C | K(A_w + √(A_z² + A_x²)) | manual ≈ 89 W (K = 292) |
| Orbit-average generation (Table 2.1) BOL/EOL worst β | 49.8 / 45.7 | W | C | closed form | quadrature 49.77/45.67; simulator 49.1/45.1 |
| BOL/EOL longest eclipse | 52.0 / 47.7 | W | C | closed form | quadrature 52.00/47.71; simulator 51.2/47.0 |
| Face breakdown EOL worst β: wings / −Y / +Z / ±X | 35.4 / 2.63 / 1.32 / 6.29 | W | C | closed form | sums to 45.7 |
| EOL worst β with distance correction (aphelion / perihelion) | 44.2 / 47.2 | W | C | × (1 ± e)^−2 | — |
| EOL worst β at LTAN 10:30 | 47.2 | W | C | β −23.57° | cos-gain 1.0655 |
| SADA parked, wing normal at zenith, EOL worst β | 27.8 (wing ratio 0.495) | W | C | wings × cos β/π | limiting: ratio = 1/(π(1−f)) |
| Parked plus one wing string lost | 23.8 | W | C | − K A_str cos β/π | — |
| Tumbling, body only, BOL worst β / longest eclipse | 9.26 / 9.08 | W | C | K A/4 (1−f), Cauchy | flat-face mean ⟨max(0,cos)⟩ = 1/4 (analytic) |
| Simulator-style (× \|cos β\|) | 7.97 / 8.50 | W | C | eps_basic fallback | finding F9 |
| Tumbling, deployed, BOL worst β | 20.5 | W | C | 0.438/4 | — |
| Albedo, BOL worst β: wings / −Y / ±X / +Z / total | 0.24 / 0.21 / 0.77 / 0 / 1.22 | W | C | Lambertian Earth, albedo 0.30 [ASSUMPTION], numerical integral | integrator check 349.8 W/m² vs analytic upper bound 351.7 W/m² (nadir plate, sub-solar) |
| Albedo share of direct | 2.5 | % | C | 1.22/49.8 | — |

### NUMBERS — Chapter 3 (Solar cells)

Script: `analysis/ch03_cell.py`. Run 2026-12-01; output `analysis/out/ch03_cell.log` and `.json`.
Cell inputs: EXT-S3-01 (SoA2026 Table 3-1), area 30.18 cm² [ASSUMPTION EXT-S3-02], Rsh = 1e5 Ω cm² [ASSUMPTION].

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Isc / Imp | 0.5191 / 0.5043 | A | C | J × area | — |
| Fitted Iph / I0 / n / Rs | 0.5191 A / 8.26e-19 A / 2.539 / 0.102 Ω (3.07 Ω cm²) | — | C | 4 conditions, nested root search | residual 4e-16; model reproduces Voc, Isc, Vmp, Imp to rounding |
| Rsh sweep n (Rs) | 331 Ω: 1.321 (0.286); 500 Ω: 1.771 (0.214); 3313 Ω: 2.539 (0.102); 3.3 MΩ: 2.677 (0.083) | — | C | same fit | trend physical: n → ideal-diode value as Rsh → ∞ |
| Pmp per cell; FF | 1.216 W; 0.868 | — | C | Vmp Imp; FF formula | SoA Pmp 403 W/m² vs 402.9 |
| Efficiency at 1361 W/m² | 29.6 | % | C | 402.9/1361 | — |
| Datasheet reference irradiance | 1366.1 | W/m² | C | 403/0.295 | — |
| Config cell power density | 401.5 | W/m² | C | 1361 × 0.295 | 0.37 % below datasheet |
| Newton vs Lambert-W max difference | 2.5e-15 | A | C | 271 voltages | second method |
| Voc from diode equation | 2.700 (2.7001 without shunt) | V | C | fitted parameters | equals datasheet |
| ΔVoc at half sun | 18.0 mV/junction (n = 1); 45.7 mV (fitted stack) | V | C | nVt ln 2 | — |
| Imp/Isc, Vmp/Voc: data vs ideal n = 3 | 0.9715 vs 0.9690; 0.8930 vs 0.8999 | — | C | ideal diode, no resistances | explains n < 3 |
| Pmp change: Rsh −10 % / Rsh ÷ 10 / Rs × 2 | −0.016 / −1.30 / −2.13 | % | C | fitted model | — |
| Current at −5 V | 0.521 | A | C | no breakdown term | — |
| Config power factor 65 °C | 0.926 | — | C | — | — |
| Vmp, Jmp at 65 °C (EXT-S3-02) | 2.182 V; 17.08 mA/cm² | — | C | linear | power ratio 0.925 |
| Implied power coefficient | −0.00197 | 1/K | C | dVmp/Vmp + dJmp/Jmp | config −0.0020 (1.4 %) |
| Ideal dVoc/dT (γ = 3, n_i = 1) | −4.93 (−4.15 without T³) | mV/K | C | ΣEg 3.95 eV [ASSUMPTION nominal gaps] | 0.82 × EXT-S3-09 (−6.0) |
| Diode model at 65 °C (dVoc −6.0 mV/K) | Voc 2.478, Vmp 2.175 V, Pmp 1.113 W; coefficient −0.00228 /K; dVmp/dT −6.38 mV/K | — | C | translated model | brackets config with ideal case −0.00183 /K; dVmp within 3 % of EXT −6.2 |
| Diode model at −60 °C | Voc 3.228, Vmp 2.985 V, Pmp 1.445 W | — | C | translated model | +19 % power vs 28 °C |
| 18-cell string: cold Voc / hot Vmp | 58.1 / 39.3 | V | C | 18 × cell values | (computed in ch04 script) |
| Temperature for −10 % Pmp | 78 | °C | C | 28 + 0.10/0.0020 | — |
| AM0 table integral (0.205–2.95 µm) | 1342.9 | W/m² | C | Anspaugh 1996 Table 3-1 | table's own running integral reproduced to 0.012 mW/cm² |
| Junction cut-offs | 667 / 873 / 1851 | nm | C | hc/Eg | — |
| Ideal band currents top / middle / Ge | 23.8 / 14.6 / 42.0 | mA/cm² | C | QE = 1, spectrum scaled to 1361 | real Jsc 17.2 lies between middle and matched values |
| Matched current; top fraction x | 19.2; 0.806 | — | C | x J_top = (1−x) J_top + J_mid | Jsc/matched = 0.897 |
| Stack current: blue −5 % / +5 % | −5.0 / +1.2 | % | C | matched stack | limiting: asymmetric by construction |
| SoA fill factors | 3G30-Adv 0.868, XTJ-Prime 0.846, ZTJ 0.838; TJ range 0.828–0.868; Si 0.797 | — | C | SoA Table 3-1 | — |
| SoA implied reference irradiances | mostly 1346–1368; Z4J 1301; TASC inconsistent | W/m² | C | VmpJmp/η | — |
| 1U face, 80 % packing: Si / TJ | 1.83 / 3.22 | W | C | SoA Pmp | — |

### NUMBERS — Chapter 4 (Radiation and environmental degradation)

Script: `analysis/ch04_array_fluence.py`. Run 2026-12-01; output `analysis/out/ch04_array_fluence.log` and `.json`.
Data: Anspaugh (1996) JPL Publication 96-9 Tables 9-44..9-53 (annual fluences, read from the NTRS page images 9-49..9-58)
and Tables 6-1/6-2 (remaining-factor fits). Assumptions: wing rear 1.6 mm FR-4 at 1.85 g/cm³ [ASSUMPTION];
coverglass 100 µm CMG (EXT-S3-06).

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Equivalent inclination | 82.61 | deg | C | 180 − 97.39 | — |
| Front equivalent fused silica | 116.1 | µm | C | 100 × 2.554/2.2 | Anspaugh's own 12 mil CMG → 13.9 mil example |
| Rear equivalent fused silica | 1.35 | mm | C | 1.6 × 1.85/2.2 | — |
| Interpolation benchmark | 1.338e16 | e/cm² | C | Anspaugh p. 9-8 example | handbook: 1.34e16 |
| Annual front: e max / e min / p Pmax / p Voc / p Isc | 1.13e11 / 5.59e10 / 2.88e11 / 4.02e11 / 1.02e11 | e/cm²/yr | C | 513 km, 82.6°, 116 µm | monotonic in altitude and thickness |
| Annual rear (wing) | 2.36e10 / 1.21e10 / 1.13e11 / 1.58e11 / 2.38e10 | e/cm²/yr | C | 1.35 mm | — |
| Annual bare front: e max / p Pmax | 1.72e11 / 4.61e14 | e/cm²/yr | C | t = 0 | proton ratio bare/shielded 1603 |
| 3-yr Pmp fluence: body / wing (e max) | 1.20e12 / 1.61e12 | e/cm² | C | sum × 3 | wing (e min) 1.40e12 |
| 3-yr Voc, Isc fluence (wing) | 2.09e12 / 7.89e11 | e/cm² | C | — | — |
| Linear-thickness interpolation (wing Pmp) | 1.68e12 (+4 %) | e/cm² | C | — | method sensitivity |
| At 494 km (TLE-implied) | 1.37e12 | e/cm² | C | — | altitude sensitivity |
| RF Pmp / Voc / Isc, ASEC floored at 1e13 | 0.987 / 0.990 / 0.985 | — | C | Table 6-1 | second cell: Spectrolab 0.983 / 0.988 / 0.994 |
| RF Pmp, Spectrolab at actual fluence | 0.996 | — | C | Table 6-2 extrapolated (monotonic) | — |
| RF at 1e15 (ASEC): Isc / Voc / Imp / Vmp / Pmp | 0.831 / 0.916 / 0.827 / 0.940 / 0.783 | — | C | Table 6-1 | Imp × Vmp = 0.777 vs Pmp 0.783 (second route, 0.8 %) |
| EOL cell at 1e15: Isc / Voc / Imp / Vmp / FF | 0.431 A / 2.473 V / 0.417 A / 2.265 V / 0.886 | — | C | ch03 cell × RF | — |
| Linear vs compounded age, 3 yr | 0.9175 vs 0.9198 (0.22 points) | — | C | 2.75 %/yr | second-order term t(t−1)a²/2 = 0.0023 |
| Generation EOL worst β, linear vs compounded | 45.67 vs 45.78 (0.11 W) | W | C | ch02 closed form | — |
| 5-yr age factors | 0.8625 / 0.8699 | — | C | — | — |
| Area ratio 5 yr vs 3 yr | 1.064 (linear), 1.057 (compounded) | — | C | — | — |
| Simulator rate per sunlit hour | 4.83e-6 | 1/h | C | 0.0275/(8760 × 0.65) | eps.yaml comment 4.83e-6 |
| Fluence implied by config 3-yr factor (ASEC Pmp) | 1.50e14 | e/cm² | C | root of fit = 0.9175 | 93 × trapped wing fluence |
| Non-radiation allowance in config factor | 0.929 (2.4 %/yr) | — | C | 0.9175/0.987 | — |
| Fluence for RF 0.95; additional | 6.02e13; 5.86e13 | e/cm² | C | root of fit | 36 × trapped |
| Coverglass trade 50/75/100/150/300 µm: fluence | 2.30e12 / 1.80e12 / 1.61e12 / 1.40e12 / 1.14e12 | e/cm² | C | wing, front+rear | monotonic |
| RF (Spectrolab) | 0.9942 / 0.9956 / 0.9961 / 0.9969 / 0.9979 | — | C | — | — |
| Coverglass mass on 0.438 m² | 55.9 / 83.9 / 111.9 / 167.8 / 335.6 | g | C | 2.554 g/cm³ | linear in thickness |
| Bare front 3-yr Pmp fluence; RF | 1.38e15; 0.747 | — | C | — | why coverglass is fitted |
| Altitude series (front, ∞ back) 277/400/463/513/555/700/800/833 km | 1.70e11 / 4.02e11 / 7.87e11 / 1.20e12 / 1.76e12 / 4.58e12 / 9.13e12 / 1.15e13 | e/cm² | C | 400, 700, 800 interpolated | 400→800: ×23 (e ×3.4, p ×49) |
| DDD of wing 3-yr fluence | 4.27e7 | MeV/g | C | × 26.5 eV cm²/g (Summers 1994) | dimensional |
| 2 MeV → 1 MeV electron factor: quadratic / linear | 2.78 / 1.67 | — | C | NIEL 44.2/26.5 | — |
| Cell Voc at −60 °C; 18-cell string | 3.228; 58.1 | V | C | EXT-S3-09 −6.0 mV/K, EXT-S3-07 | ch03 model gives 3.228 V |
| 18-cell string Vmp at 65 °C BOL | 39.3 | V | C | EXT-S3-02 | — |

### S3 — Number log, Chapter 5 (Solar array design and sizing)

Pass 1, 2026-12-01. Every computed number in `chapters/05_solar_array_design.md`. Rerun (from `analysis/`):

    python3 ch05_string_design.py; python3 ch05_inverse_sizing.py; python3 ch05_string_loss_sada.py
    python3 ch05_mass.py; python3 ch05_problems.py

Logs in `analysis/out/ch05_*.log`, data in `analysis/out/ch05_*.json`. The simulator closure run used for loads is
`analysis/out/ch05_power_budget_all.json` (`sim/tools/power_budget.py --profile all --orbits 12 --report json`, EOL).
Labels: C calculated, E estimated, A assumed, R read from config.

#### Cell and string (WE5.1) — `ch05_cell_model.py`, `ch05_string_design.py`

| ID | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| N5.1 | Cell Isc, Imp (BOL, 28 °C) | 0.5191, 0.5043 | A | C | EXT-S3-01 Jsc, Jmp × 30.18 cm² [ASSUMPTION area] | Pmp 1.2159 W = 2.411 × 0.5043 (fit reproduces datasheet MPP exactly) |
| N5.2 | Single-diode fit n, Rs (28 °C) | 2.539, 0.1018 | –, Ω | C | four datasheet points, Rsh 1e5 Ω cm² [ASSUMPTION] | identical to ch03_cell.py (n 2.53879, Rs 0.101813 Ω) |
| N5.3 | Cell Vmp at 65 °C BOL / EOL | 2.175 / 2.057 | V | C | fixed n, Rs; Voc(T) with −6.0 mV/K [EXT-S3-09, A]; EOL V × 0.95 [A] | linear EXT-S3-02 value 2.182 V (0.3 %) |
| N5.4 | Pmp(65 °C)/Pmp(28 °C) | 0.9155 | – | C | model | config 0.926; ch03 model coefficient −0.00228/K gives the same |
| N5.5 | Cell Voc at −60 °C | 3.228 | V | C | 2.700 + 0.0060 × 88 | linear by construction |
| N5.6 | 18-cell string Vmp 28 °C / 65 °C BOL / 65 °C EOL | 43.4 / 39.15 / 37.02 | V | C | N5.3 | EXT-S3-03 hand values 43.4 / 39.3 / ≈37 |
| N5.7 | Buck minimum string voltage | 36.12 | V | C | 33.6/0.95 + 0.45 + 0.30 [A: Dmax, diode, harness] | dimensional |
| N5.8 | Hot-EOL headroom, 18 cells | 0.91 | V | C | N5.6 − N5.7 | 17 cells: 34.97 V < 36.12 V (fails) |
| N5.9 | Wing temperature at which headroom vanishes | 76.2 | °C | C | linear Vmp coefficient, EOL factor | — |
| N5.10 | Cold string Voc, 18 cells at −60 °C | 58.1 | V | C | N5.5 | simulator thermal-network wing minimum −49.3 °C gives 56.95 V |
| N5.11 | Converter input rating after 0.80 derating | 72.6 | V | C | N5.10 / 0.80 [A] | — |
| N5.12 | Cells per wing / ±X / ±Y / +Z | 39 / 19 / 9 / 5 | – | C | eps.yaml areas / 30.18 cm² | wing 2 × 18 = 36 used, 0.1086 m² |
| N5.13 | Short-string Vmp hot EOL: 9 cells / 5 cells | 18.51 / 10.28 | V | C | N5.3 | both < 24.0 V bus minimum → boost |
| N5.14 | Short-string Voc cold: 9 / 5 cells | 29.05 / 16.14 | V | C | N5.5 | — |
| N5.15 | Wing (36 cells) Pmp at 65 °C; after 0.97 × 0.95 | 40.07; 36.93 | W | C | model | config wing at normal incidence 34.95 W → implied assembly factor 0.946 |
| N5.16 | Bypass diode Vf and dissipation at Imp, 65 °C | 0.672; 0.339 | V; W | C | Si diode Is 1e-8 A, n 1.3 [A] | typical Si junction 0.6–0.7 V |

#### Shading (Fig. 5.2) — `ch05_string_design.py`

| ID | Quantity | Value | Unit | Label | Inputs | Check |
|---|---|---|---|---|---|---|
| N5.17 | Healthy 18-cell string Pmp, 65 °C BOL | 20.04 at 39.20 V | W | C | model | = 18 × cell Pmp at 65 °C |
| N5.18 | One cell at 50 %, bypass: Pmp; loss | 18.59 at 36.37 V; 7.2 % | W | C | model | one cell = 5.6 % of string + diode drop |
| N5.19 | Second (low-current) maximum | 11.28 at 42.7 V | W | C | model | below the shaded cell's photocurrent |
| N5.20 | One cell at 50 %, no bypass: Pmp; loss; cell voltage | 13.98 at 27.64 V; 30.2 %; −9.71 V | W; –; V | C | breakdown −10 V [A, illustrative] | — |
| N5.21 | Hot-spot dissipation, string shorted | 5.15 | W | C | as N5.20 | — |

#### Inverse sizing (WE5.2, Fig. 5.4) — `ch05_inverse_sizing.py`

| ID | Quantity | Value | Unit | Label | Inputs | Check |
|---|---|---|---|---|---|---|
| N5.22 | Required wing area, imaging 26.5 W, worst β | 0.1143 | m² | C | D1 chain, η_ecl 0.94, K_EOL 267.2, β −30.66°, f 0.3576 | forward route residual 3.6e-15 W |
| N5.23 | Required wing area, nominal 22.9 W, worst β | 0.0893 | m² | C | as N5.22 | forward route |
| N5.24 | Required area, longest eclipse: nominal / imaging | 0.0860 / 0.1094 | m² | C | β −20.62°, f 0.3698 | forward route |
| N5.25 | Body faces sunlit average, worst β / longest eclipse | 15.93 / 15.69 | W | C | ch05_orbit_power closed form | quadrature (00_baseline) |
| N5.26 | Configured / required (governing) | 2.10 | – | C | 0.240 / N5.22 | — |
| N5.27 | Largest orbit-average load the configured wings carry, worst β / longest eclipse | 44.65 / 46.61 | W | C | bisection | simulator imaging_continuous 46.10 W load against 45.07 W generation runs a −1.04 W deficit (consistent) |
| N5.28 | Limiting case: imaging, β = 0, no body | 0.161 | m² | C | — | upper bound |

Loads 22.9 W and 26.5 W: simulator closure run (nominal 22.86 W, nominal_imaging 26.47 W, worst β, EOL).

#### One string lost and stuck SADA (WE5.3, Fig. 5.3) — `ch05_string_loss_sada.py`

| ID | Quantity | Value | Unit | Label | Inputs | Check |
|---|---|---|---|---|---|---|
| N5.29 | Generation, nominal, EOL worst β (quadrature) | 45.67 | W | C | ch05_orbit_power | 00_baseline H3.2 45.67 W; simulator 45.18 W (4 orbits) |
| N5.30 | One wing string lost: generation; ratio to 22.9 W | 36.81; 1.61 | W; – | C | half of +Y wing removed | — |
| N5.31 | +X face lost | 42.53 | W | C | — | — |
| N5.32 | Simulator "string A" lost | 23.49 (ratio 1.03) | W | C | +X, +Y, +Z, +Y wing removed | simulator injection 23.26 W (−1 %) |
| N5.33 | Body only, EOL / BOL | 10.23 / 11.15 | W | C | wings removed | tumbling and limiting checks |
| N5.34 | Stuck SADA, one-sided cells: best (θ 65–115°) / worst (θ −90°) / mean | 27.79 / 11.95 / 21.5 | W | C | n = (cos θ, 0, sin θ) | best < tracking; worst > body only |
| N5.35 | Stuck: total generation loss best / worst | 39 / 74 | % | C | N5.34 / N5.29 | — |
| N5.36 | Fraction of seize angles with generation < 22.9 W | 51 | % | C | 5° sweep | — |
| N5.37 | Simulator frozen-wing law (as coded): θ 0 / 45 / 90 | 20.74 / 20.25 / 22.81 | W | C | n = (−sin θ, cos θ, 0), back-to-back cells | simulator runs: 20.97 (θ 0), 22.84 (θ 90) W |
| N5.38 | Simulator law total loss θ 0 / 90 | 54.6 / 50.0 | % | C | — | manual 01_eps.md "~36 %" (disagrees: finding F8) |
| N5.39 | Wings re-pointed at the Sun (attitude mitigation) | 41.2 | W | C | 0.240 × 267.2 × (1 − 0.3576) | > 22.9 W load |

#### Mass (WE5.4) — `ch05_mass.py`

| ID | Quantity | Value | Unit | Label | Inputs | Check |
|---|---|---|---|---|---|---|
| N5.40 | Wings at normal incidence BOL / EOL | 69.89 / 64.12 | W | C | 0.240 m² × K | H3.5 |
| N5.41 | Specific power BOL / EOL / orbit-average EOL | 32.7 / 30.0 / 16.6 | W/kg | C | 2 × 1.07 kg (R) | EnduroSat 36.1 W/kg (2 × 19.2 W, 1.065 kg) |
| N5.42 | Areal density of wing assembly | 7.48 | kg/m² | C | 1.07 / 0.143 | D1 Step 5 range gives 0.41–0.89 kg per wing (rule undercounts mechanism) |
| N5.43 | EOSAT-1 wing EOL / EnduroSat "in LEO" | 0.835 | – | C | — | — |

#### Problems — `ch05_problems.py`

P1 9 cells, 29.05 V; P2 0.114 Wh; P3 365 K, 394 K; P4 10.23 W, 45 %; P5 0.0648 °/s, 360 s; P6 0.159 m²;
P7 0.443 kg, 72 W/kg; P8 2.63 W, 1.31 W.

#### Assumptions in force (Chapter 5)

- `[ASSUMPTION]` cell area 30.18 cm² (EXT-S3-02); dVoc/dT −6.0 mV/K and dJsc/dT +0.010 mA/cm²/K (EXT-S3-09, new);
  EOL voltage factor 0.95 (EXT-S3-03); Rsh 1e5 Ω cm² (shared with ch03).
- `[ASSUMPTION]` buck Dmax 0.95, blocking diode 0.45 V, harness 0.30 V, voltage derating 0.80.
- `[ASSUMPTION]` reverse breakdown −10 V and Bishop parameters for Fig. 5.2 (illustrative only).
- `[ASSUMPTION]` cold wing −60 °C (EXT-S3-07), compared with the thermal network's −49.3 °C.

### S3 — Number log, Chapter 6 (Lithium-ion cells)

Pass 1, 2026-12-01. Rerun (from `analysis/`):

    python3 ch06_cell_fit.py --b0005 "<path>/5. Battery Data Set/fy08/B0005.mat"
    python3 ch06_ocv_compare.py; python3 ch06_cycle_life.py; python3 ch06_problems.py

The NASA PCoE Battery Data Set (SOURCES key PCoE-battery) was downloaded on 2026-12-01 from the PCoE repository's
zip ("5. Battery Data Set", 209.7 MB) and unpacked outside the repository; the scripts read it by path and the
repository holds no copy. Logs `analysis/out/ch06_*.log`.

#### Equivalent circuit from open data (WE6.1) — `ch06_cell_fit.py`

| ID | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| N6.1 | B0005 first discharge current; capacity to 2.7 V | 2.0126; 1.857 | A; Ah | R | PCoE data | dataset field "Capacity" |
| N6.2 | Relaxation time constant | 85.8 | s | C | least squares on rest after cut-off | r.m.s. residual 5.4 mV |
| N6.3 | R0 and R1 at end of discharge | 0.162; 0.167 | Ω | C | extrapolation to cut-off | — |
| N6.4 | EIS Re, Rct (first record); sum | 0.0447, 0.0695; 0.114 | Ω | R | PCoE data | start-of-discharge step over 18.9 s: 0.107 Ω (−6 %) |
| N6.5 | Start-of-discharge model r.m.s. error (10 samples) | 8.7 | mV | C | step I(Re+Rct) + fitted OCV slope | — |
| N6.6 | OCV slope at full charge: fitted / from pseudo-OCV | −5.48e-4 / −4.71e-4 | V/s | C | two routes | agree to 16 % |
| N6.7 | Transfer check: fraction above 2.95 V at 1.5 A, R 40 / 102 mΩ | 99.3 / 98.7 | % | C | B0005 curve shifted to 4.2 V | datasheet 88.6 % → transfer FAILS |
| N6.8 | Mean OCV of borrowed curve | 3.78 | V | C | — | datasheet 3.6 V → fails |
| N6.9 | EOSAT-1 pack DC resistance range | 0.32–0.82 | Ω | E | 8 × 40 mΩ (EXT-S3-05) to 8 × 40 mΩ × (Re+Rct)/Re | config 0.05 Ω (finding F2) |
| N6.10 | Sag at 0.795 A: 0.05 / 0.32 / 0.82 Ω | 0.040 / 0.254 / 0.650 | V | C | I = 22.9/28.8 | — |
| N6.11 | I²R at 0.795 A: same three | 0.032 / 0.202 / 0.517 | W | C | — | — |
| N6.12 | B0005 cycles to 80 %; capacity after 168 cycles | 101; 71.4 % | –; – | C | 100 % DoD, 2 A, 24 °C | NMC fit 618 at 100 % (ratio 0.16) |

#### Linear vs curved OCV (WE6.2) — `ch06_ocv_compare.py`

| ID | Quantity | Value | Unit | Label | Inputs | Check |
|---|---|---|---|---|---|---|
| N6.13 | Anchored OCV parameters a, b, σ | 1.013 V, 0.628 V, 0.150 | – | C | mean 3.6 V; 2.5 V and 2.95 V loaded at 1.5 A, R 40 mΩ [A: functional form] | residuals < 1e-15 V; monotonic |
| N6.14 | Pack OCV at 0 % (anchored) | 20.48 | V | C | — | linear model 24.0 V |
| N6.15 | Linear-model SoC error, 20–100 % | +6.0 (at 46.7 %) / −1.3 (at 20 %) | points | C | — | — |
| N6.16 | UV flag 28.4 V as SoC: linear / anchored / B0005 | 45.8 / 40.1 / 9.2 | % | C | simulation.yaml | linear value = simulation.yaml comment 45.8 % |
| N6.17 | EPS safe 27.7 V: same | 38.5 / 33.7 / 6.0 | % | C | — | — |
| N6.18 | AOCS safe 26.1 V; cascade 25.9 V (linear / anchored) | 21.9/21.9; 19.8/20.6 | % | C | — | — |
| N6.19 | End-of-eclipse pack OCV from 90 %, DoD 13.34 %: anchored / linear | 31.68 / 31.36 | V | C | — | H5.6 31.36 V |
| N6.20 | SoC at 4.0 V per cell (anchored) | 80.5 | % | C | — | — |
| N6.21 | Energy in the 2.95–4.0 V window (anchored): loaded / OCV bottom | 69.4 / 71.0 | Wh | C | — | datasheet 87 Wh → check FAILS (finding F3 extended) |
| N6.22 | Energy below the window; SoC at 4.0 V implied by 87 Wh | 9.0; 95.8 % | Wh; – | E | mean 4.1 V above 4.0 V [A] | — |

#### Cycle life (WE6.3) — `ch06_cycle_life.py`

| ID | Quantity | Value | Unit | Label | Inputs | Check |
|---|---|---|---|---|---|---|
| N6.23 | Required cycles 3 yr / 5 yr | 16 699 / 27 832 | – | C | 15.24 × 365.25 × years | H5.4 |
| N6.24 | NMC / NCA / LFP cycles at 13.34 % DoD | 27 285 / 18 364 / 61 346 | – | E | D1 fits to Preger2020 | H5.5 ≈27 300 |
| N6.25 | Allowable NMC DoD 3 yr / 5 yr | 17.32 / 13.20 | % | C | inverse fit | — |
| N6.26 | NMC fit / measured at 100, 60, 20 % DoD | 1.44 / 0.59 / 1.18 | – | C | Preger points 430, 2750, 10 750 | scatter factor ≈1.7 |
| N6.27 | Variations: window 15.33 %, fade 16.67 %, both 19.16 %, no TX 11.0 % → cycles | 21 000 / 17 936 / 13 805 / 39 190 | – | E | — | ratios 1.26 / 1.07 / 0.83 / 2.35 |
| N6.28 | Battery energy needed for 3-yr life; with 20 % fade | 77.0; 96.3 | Wh | C | 13.34 Wh / 0.1732 (/0.8) | used in Ch. 7 |

#### Problems — `ch06_problems.py`

P1 12.6 Wh, 9.80 Wh (mean 3.48 V); P2 80 mΩ, 30.8 mΩ; P3 0.49/1.25 W per cell, 3.9/10.0 W pack; P4 2.0 h;
P5 3.5 %, 16.5 points; P6 13.2 %, 101 Wh; P7 78.4 Wh, 17.0 %, 17 250 cycles (1.03); P8 9S, 61 346 cycles, 3P, 27 cells, 130 Wh.

#### Assumptions in force (Chapter 6)

- `[ASSUMPTION]` OCV functional form (three parameters). `[ASSUMPTION]` 20 % fade at EOL (conventional). Cell DC resistance
  40 mΩ for the OCV anchoring (EXT-S3-05). Mean 4.1 V above 4.0 V per cell in N6.22.

### S3 — Number log, Chapter 7 (Battery design, sizing and safety)

Pass 1, 2026-12-01. Rerun (from `analysis/`, after the ch05 and ch06 scripts):

    python3 ch07_battery_sizing.py; python3 ch07_cell_failure.py; python3 ch07_heater.py; python3 ch07_problems.py

`ch07_heater.py` runs the production simulator (`sim/tools/power_budget.py` run_profile, nominal profile, EOL, 12 orbits,
worst-β and longest-eclipse days) read-only, logging the TCS nodes through a subclass. Logs `analysis/out/ch07_*.log`.

#### Sizing (WE7.1) — `ch07_battery_sizing.py`

| ID | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| N7.1 | Longest eclipse | 34.94 | min | C | f 0.3698 × 94.49 min | H1.7 |
| N7.2 | Case A: 13.34 Wh / 0.35 | 38.1 | Wh | C | manual DoD limit 35 % (R) | — |
| N7.3 | Case B: 13.34 Wh / 0.1732; with 20 % fade | 77.0; 96.3 | Wh | C | N6.25 | D1 EOSat-3U method (cycle life governs) |
| N7.4 | Safe load; with heater | 11.5; 19.5 | W | C | OBC 6 + RX 1.5 + COARSE_SUN 4 (+8) | manual SAFE ~20 W |
| N7.5 | Case C: 19.5 W × 34.94 min / 0.35 | 32.5 | Wh | C | — | — |
| N7.6 | One orbit with no generation at 11.5 / 19.5 W | 18.1 / 30.7 | Wh | C | — | — |
| N7.7 | Tumbling body generation, BOL, longest eclipse / worst β | 9.08 / 9.26 | W | C | 0.198/4 × 291.2 × (1 − f) (Cauchy) | simulator law with cos β: 8.50 / 7.97 W |
| N7.8 | LEOP net power: 7.5 / 11.5 / 15.5 W loads | +1.58 / −2.42 / −6.42 | W | C | N7.7 | — |
| N7.9 | Time from 90 % to 50 % SoC (40 Wh): 11.5 W / 15.5 W | 16.6 / 6.2 | h | C | — | — |
| N7.10 | Nameplate for 24 h at 11.5 W within 90→50 % | 145 | Wh | C | 2.42 × 24 / 0.40 | — |
| N7.11 | Governing case | 96.3 (B′) | Wh | C | — | 100 Wh fitted, margin 4 % |

#### One failed cell (WE7.2) — `ch07_cell_failure.py`

| ID | Quantity | Value | Unit | Label | Inputs | Check |
|---|---|---|---|---|---|---|
| N7.12 | 7S full charge; at 4.0 V/cell | 29.4; 28.0 | V | C | — | H7.2, H7.3 |
| N7.13 | UV 28.4 V as SoC: 8S lin / 7S lin / 7S anchored | 45.8 / 88.1 / 86.0 | % | C | — | — |
| N7.14 | EPS safe 27.7 V: 7S lin / anchored | 79.8 / 76.3 | % | C | — | — |
| N7.15 | AOCS safe 26.1 V; cascade 25.9 V (7S lin / anchored) | 60.7/55.0; 58.3/52.5 | % | C | — | — |
| N7.16 | 7S end of eclipse from 100 %: lin / anchored | 28.28 / 28.45 | V | C | DoD 13.34 % | — |
| N7.17 | 7S end of eclipse from 90 %: lin / anchored | 27.44 / 27.72 | V | C | — | — |
| N7.18 | Simulator injection (8S − 3.7 V) vs true 7S at 100 / 90 / 50 % | 29.9/29.4; 28.94/28.56; 25.10/25.20 | V | C | eps_basic | within 0.5 V |
| N7.19 | Cell-count-aware ladder (× 7/8) | 24.85 / 24.24 / 22.84 / 22.66 | V | C | simulation.yaml levels | same per-cell voltage |

#### Heater (WE7.3) — `ch07_heater.py`

| ID | Quantity | Value | Unit | Label | Inputs | Check |
|---|---|---|---|---|---|---|
| N7.20 | Heater authority 8 W / 6 W | 26.7 / 20.0 | K | C | G = 0.30 W/K (tcs.yaml) | — |
| N7.21 | Lowest sink holding 5 °C: 8 W / 6 W | −21.7 / −15.0 | °C | C | — | — |
| N7.22 | Node time constant | 30 | min | C | 540 / 0.30 | — |
| N7.23 | +Y wall mean / min / max (worst β, last 2 orbits) | 4.4 / −4.1 / 9.6 | °C | R | simulator TCS | — |
| N7.24 | Structure mean | 10.1 | °C | R | simulator | — |
| N7.25 | Battery range (simulator) | 4.96–10.1 | °C | R | — | thermostat 5/10 °C |
| N7.26 | Heater duty, last 2 orbits: book / simulator | 6.8 % (0.54 W) / 7.0 % (0.56 W) | – | C | worst β | r.m.s. temperature difference 0.57 K (0.04 K longest eclipse) |
| N7.27 | Simulator 12-orbit heater line average, worst β / longest eclipse | 0.37 / 0.46 | W | R | includes warm start | NUMBERS H4.3 0.37 W |
| N7.28 | Cold case (−10 K) heater average, R 0.05 / 0.32 Ω | 3.14 / 2.98 | W | C | [ASSUMPTION −10 K] | steady estimate 0.30 × 10 = 3.0 W |
| N7.29 | Cold case battery minimum | 4.9 | °C | C | — | — |

#### Problems — `ch07_problems.py`

P1 1.59/0.795 A, 50 Wh, 12.6 V; P2 28.7 V, 0.56 W; P3 24 µA, 2.7 s; P4 1.33 atm; P5 35.6 K, −30.6 °C; P6 31.7 %.

#### Assumptions in force (Chapter 7)

- `[ASSUMPTION]` 20 % fade at EOL; heater 50 % duty in the LEOP case; cold case boundaries −10 K (pending S2).

#### Added 2026-12-15 (review against launch specifications and bought-unit data)

| ID | Quantity | Value | Unit | Label | Script / inputs | Independent check |
|---|---|---|---|---|---|---|
| N7.30 | Pack nameplate energy by cell arithmetic; excess over 100 Wh | 100.8; 0.8 (0.8 %) | Wh | C | 8 × 3.5 Ah × 3.6 V [GS-cell] | EOSAT1_EXTENSIONS consistency check gives the same 100.8 Wh |
| N7.31 | 100 Wh figure: note in CDS Rev 14.1 §2.1.5; requirement in the 6U specification §3.1.5 | 100 | Wh | R | [CDS14.1]; [CDS-6U] read by text extraction in the research pass | to be confirmed in the specification and with the launch provider (S3-DR-30) |
| N7.32 | JSC-20793 propagation-evaluation trigger: battery energy; cell specific energy | 80; 80 | Wh; Wh/kg | R | [JSC-20793D] clause 5.1.5.1, read by text extraction | to be confirmed against Rev. D |
| N7.33 | Inhibits in the series baseline | RBF pin + 3 separation switches (2 positive, 1 return) | — | R | V2 extension X2; ruling of 2026-12-15 | [NR-NRCSD-S0003] asks three with one in the negative leg (to be confirmed) |

### S3 — Number log, Chapter 8 (Power architectures)

Pass 1, 2026-12-01. Rerun (from `analysis/`): `python3 ch08_det_vs_mppt.py; python3 ch08_trade.py; python3 ch08_problems.py`.
`ch08_det_vs_mppt.py` runs the production simulator (nominal profile, EOL, 8 orbits, worst-β day) read-only and logs
the TCS wing nodes and the EPS bus voltage. Logs `analysis/out/ch08_*.log`.

#### DET vs MPPT (WE8.1) — `ch08_det_vs_mppt.py`

| ID | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| N8.1 | Simulator wing temperature: eclipse min / sunlit mean / max | −49.3 / 31.6 / 57.0 | °C | R | TCS wing_py/wing_my | config array_temp_sunlit_c 65 °C |
| N8.2 | Simulator bus voltage min / max / sunlit mean | 32.37 / 33.43 / 33.26 | V | R | EPS | bus cap 33.4 V |
| N8.3 | Energy per string per orbit, EOL: MPPT 18 / DET 18 / DET 16 | 16.32 / 14.46 / 14.16 | Wh | C | cell model, cos β 0.860, drops 0.75 V [A], η 0.97 | limiting case below |
| N8.4 | MPPT gain vs DET 18; vs best DET per cell (16) | 12.8 %; 2.4 % | – | C | — | — |
| N8.5 | BOL: MPPT gain vs DET 18; vs best DET (15) | 19.5 %; 2.3 % | – | C | — | — |
| N8.6 | Bus held 28.8 V: DET 16 energy; gain; best N | 12.53 Wh; 15.7 %; 14 | – | C | — | — |
| N8.7 | Bus held 26.0 V: DET 16 energy; gain; best N | 11.32 Wh; 28.2 %; 14 | – | C | — | — |
| N8.8 | Wing at constant 65 °C: MPPT / DET 16 / gain | 15.02 / 13.37 Wh / −0.1 % | – | C | — | MPPT 8 % lower than with network temperatures (≈ −0.2 %/K × 34 K) |
| N8.9 | Limiting case DET/MPPT at bus = Vmp − drops | 1.031 | – | C | — | 1/0.97 = 1.0309 |
| N8.10 | First sunlit sample: MPPT / DET 18 / DET 16 scaled | 19.05 / 13.28 / 14.93 | W | C | ch08_problems.py | gains 43 % / 28 % |
| N8.11 | Crossover (DET 16 scaled ≥ MPPT) after eclipse exit; wing temperature | 21 min; 33.6 °C | – | C | — | — |
| N8.12 | DET shunt at BOL, full battery: wings at 33.4 V; shunt upper bound | 59.35; 36.45 | W | C | 4 strings × 16 cells | — |
| N8.13 | Cold Voc 18 cells: simulator minimum / −60 °C | 56.95 / 58.1 | V | C | — | N5.10 |

#### Trade (WE8.2) — `ch08_trade.py`

| ID | Quantity | Value | Unit | Label | Inputs | Check |
|---|---|---|---|---|---|---|
| N8.14 | String voltages 7/15/16/18 cells (hot EOL Vmp; cold Voc) | 14.40/22.60; 30.85/48.42; 32.91/51.65; 37.02/58.10 | V | C | cell model | — |
| N8.15 | Simulator 32.4 V string = cells at 65 °C BOL / 28 °C | 14.9 / 13.4 | – | C | eps_basic _SA_MPP_V | finding F6 |
| N8.16 | Eclipse share of load energy | 0.370 | – | C | 13.34 / (13.34 + 22.9 × sunlit h) | — |
| N8.17 | Energy per cell per orbit A/B/C/D/E | 0.796/0.907/0.888/0.878/0.874 | Wh | C | η buck 0.97 (sim), boost 0.95, buck-boost 0.94, BCR/BDR 0.95 [A] | — |
| N8.18 | Weighted totals A/B/C/D/E | 3.05/3.85/3.18/2.85/2.95 | – | C | weights 0.25/0.15/0.15/0.20/0.15/0.10 | — |
| N8.19 | One-at-a-time ±20 % flips; Monte-Carlo win share of B | 0; 100 % | – | C | 20 000 draws, seed 20261201 | — |
| N8.20 | User-rail weight at which E wins | 0.35 | – | C | others rescaled | — |

#### Problems — `ch08_problems.py`

P1 46.45 W, 281 W, 16.5 %; P2 13.33 W, 19.15 W, 1.44; P3 25.25 V; P4 9 / 3 cells; P5 0.118 / 0.781 W (×6.6);
P6 28.8 V, 33.6 V, 5.21 / 14.16 Wh; P7 2.65 / 3.95.

#### Assumptions in force (Chapter 8)

- `[ASSUMPTION]` converter efficiencies other than the simulator's 0.97; judgement scores of Table 8.2 (reasons in text);
  drops 0.75 V; wing temperature history from the simulator thermal network (provisional, pending S2).

#### Added 2026-12-15 (review against bought-unit data)

Rerun: `python3 ch08_rail_users.py` (reads `simulation.yaml` load-shed levels; writes `out/ch08_rail_users.json`).

| ID | Quantity | Value | Unit | Label | Script / inputs | Independent check |
|---|---|---|---|---|---|---|
| N8.21 | State of charge at which the open-circuit bus is 28.0 V | 41.67 | % | C | ch08_rail_users.py; OCV 24.0 + 9.6 SoC (eps.yaml) | (28.0 − 24.0)/9.6; below the 28.4 V flag at 45.83 % |
| N8.22 | Bus at the nominal eclipse minimum (13.34 % DoD); excess over 28 V in normal operation; at 33.6 V | 32.32 V; 4.3 to 5.4 V; 5.6 V (20 %) | | C | ch08_rail_users.py | 24.0 + 9.6 × 0.8666 = 32.32 |
| N8.23 | Thruster line powered and in range: volts; state of charge | 26.1–28.0; 21.88–41.67 | V; % | C | shed level `prop` 26.1 V (simulation.yaml) | (26.1 − 24)/9.6 = 21.9 % |
| N8.24 | Transmitter line powered and in range: volts; state of charge | 27.2–28.0; 33.33–41.67 | V; % | C | shed level `ttc_tx` 27.2 V | (27.2 − 24)/9.6 = 33.3 % |
| N8.25 | 28.0 V terminal crossing on nominal discharge (0.795 A × 0.32 Ω = 0.254 V) | 44.3 | % | C | ch08_rail_users.py; EXT-S3-05 | (28.254 − 24)/9.6 |
| N8.26 | Published input ranges: thruster; S-band transceiver; wheel; tracker (wide-input build); GNSS board | 12–28; 11–28; 3.5–6.0 (abs. max 7); 9–34; 3.3 ± 5 % | V | R | [THRUSTME-NPT30] (S5); eps.yaml comment and [ES-SBAND]; [RL-RW-ICD]; [RL-ST16-ICD]; [NOVATEL-OEM719]; read by text extraction in the research pass, not re-opened | to be confirmed against the current datasheet of the unit selected |
| N8.27 | Battery rails of catalogue power units by class | 2S about 6.4–8.4; 4S about 12.8–17.5; 8S 24.0–33.6 | V | R | Table 8.5 sources, read by text extraction | 2 × and 4 × (3.2 to 4.2 V) = 6.4–8.4, 12.8–16.8 |
| P8.8 | 82 W line on a 12.8 V rail; ratio to 3.417 A | 6.41 A; 1.9 | | C | 82/12.8 | — |

### S3 — Number log, chapter 9 (Power conditioning and charge control)

Pass 1, 2026-12-01. Every number quoted in `chapters/09_power_conditioning.md`, with the script that produces it,
its inputs and the independent check (DRAFTING_BRIEF §4). Labels: **C** calculated, **E** estimated, **A** assumed,
**R** read from config. Rerun from `analysis/`:

    python3 ch09_cell_model.py; python3 ch09_mppt_sim.py; python3 ch09_buck_design.py
    python3 ch09_cccv.py; python3 ch09_stability.py; python3 ch09_problems.py

(ch09_mppt_sim.py takes about 70 s; ch09_buck_design.py reads its output for the combined efficiency.)

#### Assumptions in force (chapter 9)

- dVoc/dT = −6.0 mV/K and dJsc/dT = +0.010 mA/cm²/K per cell: EXT-S3-09 as proposed by chapter 5 [ASSUMPTION].
- Channel layout EXT-S3-10 (chapter 5): one buck per 18-cell string (4 wing, 2 ±X), boost for ±Y and +Z.
- [ASSUMPTION: shunt resistance 500 Ω per cell] — shapes the curve near Isc only.
- [ASSUMPTION: buck part set] f_s 150 kHz; Rds,on 50 mΩ (75 mΩ hot); 20 ns transitions; Qg 6 nC at 10 V; dead time 30 ns, 0.8 V body diode; DCR 0.15 Ω; core 0.04 W; channel control 0.08 W; Dmax 0.95; ripple 30 %.
- [ASSUMPTION: MOSFET voltage derating 0.75, to confirm against ECSS-Q-ST-30-11].
- [ASSUMPTION: wing thermal time constant 400 s; eclipse-exit −60 °C is EXT-S3-07].
- [ASSUMPTION: P&O update 10 Hz].
- [ASSUMPTION: RC pair 0.08 Ω / 300 s; C/20 cut-off; re-arm 0.2 V below EOCV].
- [ASSUMPTION: bus capacitance 220 µF / 50 mΩ; battery loop 0.5 µH; harness 30 mΩ; POL filter 10 µH / 22 µF damped by 0.5 Ω + 47 µF].
- [ASSUMPTION: cold charge limit C/5 below 10 °C] (problem 9.4 only).

#### Numbers

| ID | Quantity | Value | Unit | Label | Script / inputs | Independent check |
|---|---|---|---|---|---|---|
| N9.1 | String Vmp / Voc, BOL 28 °C | 43.40 / 48.60 | V | C | ch09_cell_model.py; EXT-S3-01/02/03 | 18 × datasheet Vmp = 43.40 V, Voc = 48.60 V (exact) |
| N9.2 | String Vmp / Voc, BOL 65 °C | 39.27 / 44.60 | V | C | as N9.1, coefficients | 18 × (2.411 − 0.0062 × 37) = 39.27 V (fit reproduces the translated point) |
| N9.3 | String Vmp / Voc, EOL 65 °C | 37.30 / 42.37 | V | C | as N9.2 × 0.95 voltage | 39.27 × 0.95 = 37.31 V |
| N9.4 | String Vmp / Voc, BOL −60 °C | 53.22 / 58.10 | V | C | as N9.1, EXT-S3-07 | 18 × (2.700 + 0.0060 × 88) = 58.10 V |
| N9.5 | Effective fit parameters at 28 °C: n, Rs | 1.771, 0.2137 | —, Ω | C | ch09_cell_model.py | curve passes through Voc, Isc, MPP and dP/dV = 0 (residuals < 1e-9); FF 0.868 = EXT-S3-01 |
| N9.6 | Peak projected area, wing-string channel (= ±X channel) | 0.0562 | m² | C | ch09_buck_design.py; 0.060 m² × cos(−20.62°) | 0.060 × 0.936 |
| N9.7 | Peak converter input, BOL 65 °C / −60 °C | 16.86 / 21.41 | W | C | 0.0562 × 291.21/0.97; × 1.176/0.926 | ratio 1.270 = 1.176/0.926 |
| N9.8 | Temperature factors at 65 / −60 °C | 0.926 / 1.176 | — | C | 1 − 0.0020 (T − 28) | eps.yaml coefficient |
| N9.9 | Vin needed for 33.4 V at Dmax 0.95 | 35.16 | V | C | 33.4/0.95 | — |
| N9.10 | Headroom, EOL hot string | 2.15 | V | C | 37.30 − 35.16 | — |
| N9.11 | 17-cell hot EOL Vmp | 35.23 | V | C | 37.30 × 17/18 | sits at the 35.16 V limit |
| N9.12 | Cold BOL − hot EOL Vmp | 15.91 | V | C | 53.22 − 37.30 (unrounded) | — |
| N9.13 | Switch rating at 0.75 derating | 77.5 | V | C | 58.10/0.75 | → 100 V class |
| N9.14 | Inductor | 291.7 | µH | C | L = Vout(1 − D)/(0.3 Iout f) at OP1 | ripple 0.162 A = 0.29 × 0.553 A (ideal-duty formula, P9.1a) |
| N9.15 | OP1: Pin, Pout, Iout, Iin, D, ripple, losses (cond, sw, gate, dead, DCR), η | 16.86, 16.58, 0.553, 0.429, 0.767, 0.162, 0.023, 0.065, 0.018, 0.004, 0.046, 0.9836 | W, A, — | C | ch09_buck_design.py | Pin = Pout + Σlosses (iterated); Iin × Vin = 16.86 W; D > Vout/Vin = 0.764 |
| N9.16 | OP2 EOL hot at cap: Pin, Pout, D, ripple, loss, η | 15.47, 15.23, 0.898, 0.080, 0.239, 0.9845 | | C | as N9.15 | Pin − Pout = loss |
| N9.17 | OP3 cold exit: Pin, Pout, Iout, D, ripple, sw loss, loss, η, Icin,rms | 21.41, 21.06, 0.671, 0.593, 0.294, 0.107, 0.353, 0.9835, 0.329 | | C | as N9.15 | Icin = Iout √(D(1−D)) = 0.671 × 0.491 = 0.329 |
| N9.18 | OP4 quarter power: Pin, loss (of which fixed + gate 0.098), η | 4.21, 0.159, 0.9622 | | C | as N9.15 | limiting case: losses → 0 gives η → 1 |
| N9.19 | Orbit-weighted converter efficiency, EOL worst β | 0.9828 | — | C | ch09_buck_design.py; 4 wing + 2 ±X channels over the sunlit arc | lies between OP4 and OP2 values, as an average must |
| N9.20 | Output capacitor for 50 mV pp (no battery) | 4.9 | µF | C | ΔI/(8 f ΔV), ΔI 0.294 A | — |
| N9.21 | Penumbra ramp | 9.8 | s | C | ch09_mppt_sim.py; 0.533°/(360°/T)/cos β | order of magnitude: Sun diameter / orbital rate = 8.4 s |
| N9.22 | Ideal wing-string energy per sunlit arc | 14.829 | Wh | C | ch09_mppt_sim.py | average 14.66 W vs EOL hot value 15.47 W × cos-β share |
| N9.23 | P&O 0.1 / 0.3 / 1.0 V: efficiency | 99.98 / 99.84 / 99.11 | % | C | ch09_mppt_sim.py | loss ratio 1.0/0.1 V = 53.8 vs 100 for pure square law |
| N9.24 | P&O losses per orbit per channel | 0.002 / 0.024 / 0.132 | Wh | C | as N9.23 | — |
| N9.25 | First-10-min efficiency (0.1 / 0.3 / 1.0 V) | 99.95 / 99.48 / 99.21 | % | C | as N9.23 | penumbra excursion visible only in this window |
| N9.26 | Fixed 37.30 V tracker: efficiency, loss, first 10 min | 96.99 %, 0.447 Wh, 86.34 % | | C | as N9.23 | — |
| N9.27 | Fractional Voc, k 0.880: efficiency, first 10 min | 99.60 %, 98.63 % | | C | as N9.23; k = 37.30/42.37 | cold Vmp/Voc = 0.916 ≠ k explains the early loss |
| N9.28 | P&O excursion during penumbra | 54.9 → 29.1 V at 10 s, back by 18 s | V, s | C | out/ch09_po_traj.json | — |
| N9.29 | Shaded string: global / local maximum | 14.51 W at 28.20 V / 6.56 W at 42.52 V | | C | ch09_mppt_sim.py shaded_case | P&O settles 42.51 V, 6.56 W = 45.2 % of global |
| N9.30 | Converter × tracking | 0.9812 | — | C | 0.9828 × 0.9984 | vs simulator constant 0.97 (note N2) |
| N9.31 | Gen orbit average / sunlit average (EOL worst β) | 45.66 / 71.09 | W | C | ch09_cccv.py closed form | 00_baseline H3.2 numeric 45.67 W |
| N9.32 | Sunlit surplus; charge current at 31 V | 48.19 W; 1.554 A | | C | 71.09 − 22.9; /31 | < 3.4 A limit |
| N9.33 | Model A: SoC eclipse exit / entry; 90 % at; 99 % at | 86.97 / 99.86 %; 3.93 min; 35.05 min | | C | ch09_cccv.py | simulator nominal worst-β orbit minimum 86.86 % (power_budget.py) |
| N9.34 | Model B 33.6 V: exit / entry; CV at; end at; peak I; idle | 87.79 / 99.15 %; 9.22 min; 29.13 min; 1.507 A; 31.6 min | | C | ch09_cccv.py | Ah vs Wh SoC: 12.89 Wh / 32.5 V = 0.397 Ah → 11.4 % of 3.472 Ah; model swing 11.36 points |
| N9.35 | Model B 32.0 V: exit / entry; CV; end; peak I | 70.53 / 82.48 %; 9.20 min; 29.62 min; 1.582 A | | C | ch09_cccv.py | ceiling 83.33 % on the linear OCV |
| N9.36 | Offered / eclipse energy (model A orbit) | 45.83 / 12.89 | Wh | C | 48.19 × 60.70 min × 0.94; 22.9 × 33.79 min | taper discards the excess |
| N9.37 | Sunlit surplus, Sun-pointing survival | 68.02 | W | C | ch11_safe_mode: 80.16 − 12.14 | — |
| N9.38 | Constant-power input resistance: bus (26.5 W) / 15 W unit at 24 V | 21.74 / 38.4 | Ω | C | ch09_stability.py; V²/P | — |
| N9.39 | Masks (6 dB) | 10.87 / 19.2 | Ω | C | half of N9.38 | — |
| N9.40 | Bus impedance max: R0 0.32 / 0.05 | 0.350 / 0.080 | Ω | C | ch09_stability.py | low-f limit = R_bat + R_h exactly |
| N9.41 | Margin to |R_in|, bus | 35.9 / 48.7 | dB | C | 20 log(21.74/Zmax) | — |
| N9.42 | Filter: Z0, resonance; damped peak; margin | 0.674 Ω, 10.73 kHz; 0.676 Ω at 8.2 kHz; 35.1 dB | | C | ch09_stability.py | Z0 = √(L/C) exact |
| N9.43 | Bus impedance at 150 kHz; ripple per A pp | 0.048 Ω; 48 mV | | C | ch09_stability.py | tends to ESR 0.050 Ω |
| P9.1 | Ripple (a) 291.7 µH/150 kHz (b) 150 µH/300 kHz; switching loss if f doubles | 0.162, 0.157 A; 0.130 W | | C | ch09_problems.py | — |
| P9.2 | f where switching = conduction; ratio at 150 kHz | 52.8 kHz; 2.82 | | C | ch09_problems.py | — |
| P9.3 | Energy per year 1.0 vs 0.1 V, four wing channels; in days of load | 2887 Wh; 5.25 d | | C | ch09_problems.py | — |
| P9.4 | C/5 limit; restore time; sunlight left | 0.70 A; 38.6 min; 22.1 min | | C | ch09_problems.py | — |
| P9.5 | SoC ceiling; OCV at exit; above UV | 83.3 %; 30.77 V; 2.37 V | | C | ch09_problems.py | — |
| P9.6 | fr; L; Z0; dB below 38.4 Ω | 15 kHz; 5.12 µH; 0.48 Ω; 38.0 dB | | C | ch09_problems.py | — |
| P9.7 | POL heat payload; fixed loads | 0.66; 2.27 W | | C | ch09_problems.py | — |
| P9.8 | Wing temperature at 75 V × 0.75 | −42.8 | °C | C | ch09_problems.py, −6.0 mV/K | — |
| N9.44 | Bus ripple from one channel's OP3 ripple | 14.1 | mV pp | C | 0.294 A × 0.048 Ω | — |

### S3 — Number log, chapter 10 (Power distribution, protection, grounding and EMC)

Pass 1, 2026-12-01. Rerun from `analysis/`:

    python3 ch10_trip_levels.py; python3 ch10_harness.py; python3 ch10_battery_fault.py
    python3 ch10_emc.py; python3 ch10_problems.py

#### Assumptions in force (chapter 10)

- [ASSUMPTION: unit input capacitances] obc 100, ttc_rx 22, ttc_tx 100, payload 47, fpa_cooler 220, aocs 220, prop 47 µF; heaters resistive.
- [ASSUMPTION: proposed trip rule 1.5 × Pmax / 24.0 V, rounded up to 0.05 A, floor 0.10 A].
- [ASSUMPTION: harness lengths] obc 0.15, ttc 0.25, payload/cooler 0.35, htr_bat 0.20, htr_obc 0.15, aocs 0.30, prop 0.40 m one way; 60 °C hot case; 1 % drop allocation.
- [ASSUMPTION: array side] 0.45 V Schottky; 4 contacts × 5 mΩ; SADA circuit 0.10 Ω round trip; 0.6 m AWG 26.
- [ASSUMPTION: fuse derating 0.75; battery harness 30 mΩ].
- [ASSUMPTION: POL] 300 kHz, 20 ns edges, 5 V output, 10 µF/10 mΩ input capacitor, 4.7 µH/10 µF stage, 50 Ω LISN; illustrative limit line.
- [ASSUMPTION: battery loop 20 mm × 150 mm; string return along the far panel edge, enclosing half a 209 × 342 mm panel].

#### Numbers

| ID | Quantity | Value | Unit | Label | Script / inputs | Independent check |
|---|---|---|---|---|---|---|
| N10.1 | Trip/I_max ratios: obc, rx, tx, payload, cooler, htr_bat, htr_obc, aocs, prop | 8.00, 4.80, 2.18, 10.91, 1.60, 1.50, 1.80, 1.28, 1.17 (82 W line, 4.00 A trip; former 14 W line 1.37) | — | C | ch10_trip_levels.py; simulation.yaml eps.overcurrent; eps.yaml; aocs.yaml; prop.yaml | e.g. 0.80 A / (15 W/24 V) = 1.28 |
| N10.2 | Fault power before trip at 33.4 V (payload) | 83.5 | W | C | 2.50 × 33.4 | — |
| N10.3 | Payload trip / '150 % at 28 V' rule | 19.44 | — | C | 2.50 / (1.5 × 2.4/28) | — |
| N10.4 | Proposed trips (as Table 10.1) | 0.10 … 0.95; prop 5.15 | A | C | ch10_trip_levels.py | each ≥ 1.5 × I_max |
| N10.5 | Payload fault power, proposed | 11.7 | W | C | 0.35 × 33.4 | — |
| N10.6 | Longest inrush, configured / proposed | 9.19 / 7.73 | ms | C | C V / I | 220e-6 × 33.4/0.8 = 9.19 ms < 50 ms |
| N10.7 | Sum of worst-case line powers; current at 24 V; sum of trips | 148.0 W; 6.17 A; 12.40 A (former 14 W line: 80.0 W; 3.33 A; 9.20 A) | | C | ch10_trip_levels.py | 148.0 − 80.0 = 82 − 14 = 68 W |
| N10.8 | AWG 28/26/24/22 resistance, 20 °C | 212.9 / 133.9 / 84.2 / 53.0 | mΩ/m | C | ch10_harness.py; AWG diameter formula, ρ 1.7241e-8 | published copper tables (e.g. AWG 26 ≈ 0.134 Ω/m) agree to < 1 % |
| N10.9 | Same at 60 °C | 246.4 / 155.0 / 97.5 / 61.3 | mΩ/m | C | × (1 + 0.00393 × 40) | — |
| N10.10 | Drops per line (Table 10.2) | 3.0 … 107.8 on eight lines; prop 673.5 / 423.5 / 266.4 (AWG 28 / 26 / 24), 88.8 in three paralleled AWG 24 pairs | mV | C | ch10_harness.py | prop single pair > 240 mV allocation (S3-DR-27); 266.4 / 3 = 88.8 |
| N10.11 | Total distribution loss at worst-case currents, AWG 26 / 28; without prop (AWG 26); prop in three AWG 24 pairs | 1.559 / 2.479; 0.112; 0.303 | W | C | ch10_harness.py | 0.0888 V × 3.417 A = 0.303 W; 0.112 W is 0.17 % of 66 W |
| N10.12 | Array string at hot EOL MPP: I, V, P | 0.423 A, 37.31 V, 15.79 W | | C | ch10_harness.py with ch09_cell_model × 0.85 | — |
| N10.13 | Array losses: wire, diode, contacts, SADA | 33.3, 190.4, 3.6, 35.8 | mW | C | ch10_harness.py | diode = 0.45 × 0.423 |
| N10.14 | Bottom-up array harness efficiency; gain vs 0.95 | 0.9833; 3.5 % | | C | ch10_harness.py | — |
| N10.15 | Hard short, R0 0.32 / config 0.05 (33.6 V) | 96.0 / 420 | A | C | ch10_battery_fault.py | at 24 V: 68.6 A (proportional) |
| N10.16 | Power dissipated in battery, hard short (R0 0.32) | 2949 | W | C | I² R0 | — |
| N10.17 | Soft short (80 W + 22.9 W) currents at 33.4 / 28.8 / 24.0 V | 3.08 / 3.57 / 4.29 | A | C | ch10_battery_fault.py | < 6 A pin |
| N10.18 | Soft short: net, time 90 % → UV, then to empty after full shed | −57.2 W; 0.772 h; 1.001 h | | C | ch10_battery_fault.py | 44.2 Wh / 57.2 W = 0.772 h |
| N10.19 | Former module (14 W line): max normal battery current; fuse rating min | 3.33 A (discharge), 3.4 A (charge); 4.53 A | | C | ch10_battery_fault.py (`*_former` keys) | 5 A fuse < 6 A pin |
| N10.19a | 82 W line: max discharge; fuse rating min; next standard value | 6.17 A; 8.22 A; 10 A | | C | ch10_battery_fault.py, sum from out/ch10_trips.json; standard values [ASSUMPTION] | 10 A > 6 A pin: sizing does not close |
| N10.19b | 5 A fuse derated: carries; power at 24 V; room beside the 82 W line | 3.75 A; 90 W; 8 W | | C | ch10_battery_fault.py | other eight lines' worst cases sum to 66 W |
| N10.19c | 6 A pins at 24 V: power; room beside the 82 W line | 144 W; 62 W | | C | ch10_battery_fault.py | 62 < 66 W |
| N10.20 | Hard short / 5 A fuse; / 10 A fuse | 19.2; 9.6 | — | C | 96/5; 96/10 | — |
| N10.21 | POL: Iout, duty, fundamental | 2.64 A, 0.183, 0.913 A | | C | ch10_emc.py | 2 I D sinc(D) = 2 × 2.64 × 0.183 × 0.946 = 0.913 |
| N10.22 | Fundamental at LISN: cap only / with LC; attenuation | 59.9 / 15.7 dBµA; 44.2 dB | | C | ch10_emc.py | second-order slope above 23.2 kHz: 40 log(300/23.2) ≈ 44.5 dB |
| N10.23 | LC stage resonance | 23.2 | kHz | C | 1/(2π√(LC)) | — |
| N10.24 | Battery loop moment; string loop moment | 2.39e-3; 1.51e-2 | A m² | C | ch10_emc.py; m = I A | — |
| N10.25 | Residual dipole magnitude (aocs.yaml) | 0.0112 | A m² | C | √(0.008² + 0.005² + 0.006²) | config comment ≈ 0.011 |
| N10.26 | String loop / residual; torques at 30 µT | 1.35; 4.5e-7 vs 3.4e-7 N m | | C | ch10_emc.py | — |
| N10.27 | Eclipse-entry step I R0 | 0.26 | V | C | 0.80 × 0.32 (EXT-S3-05) | EXT-S3-05 quotes 0.26 V |
| P10.1–P10.8 | Answers | see out/ch10_problems.json | | C | ch10_problems.py | 10.8: ΔV = I t/C = 0.795e-3/220e-6 = 3.61 V; 10.4 now 6.17 A and 7.71 A (former 3.33 and 4.17 A) |
| N10.28 | Stack connector, contact current for 30 °C rise in air with 2 / 4 / 6 / 8 / 100 contacts powered | 6.3 / 4.4 / 3.9 / 3.6 / 2.3 | A | R | [SAMTEC-TC0838], read by text extraction (research pass 2026-12); not re-opened | vendor figures 2 to 3 A per pin [PUMPKIN-CSK; GS-TESTDOCK]; vacuum derating not found: to be confirmed |
| N10.29 | Illustrative link-open resistance: 4 × 510 kΩ in parallel with 4 × 1 MΩ; wheel capacitors | 84.4 kΩ; 160 nF | | C | 1/(1/127.5 + 4/1000) kΩ; 4 × 4 × 10 nF | hole-tie values R from [ISIS-ICEPS2-OS], [RL-RW-ICD], to be confirmed |
| N10.30 | Measured residual dipole of two nanosatellites, as delivered / after demagnetisation | 142, 80 / 4, 17 | mA m² | R | [INTA-ANSER], read by text extraction | configured 11.2 mA m² lies in the demagnetised range |

### S3 — Number log, chapter 11 (Fault management)

Pass 1, 2026-12-01. Rerun from `analysis/`:

    python3 ch11_fmeca.py; python3 ch11_ladder.py; python3 ch11_safe_mode.py
    python3 ch11_sim_failure_runs.py     # drives the production EPS+TCS models, ~4 s
    python3 ch11_problems.py

#### Assumptions in force (chapter 11)

- [ASSUMPTION: FMECA severity/probability ranks and the critical-item rule CN ≥ 6 or S = 4] (teaching values).
- [ASSUMPTION: cold-case battery heater 50 % of 8 W] (as O1 problem 17.3); warm case = simulator orbit average 0.64 W.
- [ASSUMPTION: battery resistance doubles to 0.64 Ω at 0 °C] (problem 11.3 only).
- Shorted cell modelled as 7 identical cells at the same SoC (7/8 of the 8S OCV); simulator model −3.7 V (eps_basic).

#### Numbers

| ID | Quantity | Value | Unit | Label | Script / inputs | Independent check |
|---|---|---|---|---|---|---|
| N11.1 | FMECA critical items before / after | 9 / 5 of 17 | — | C | ch11_fmeca.py | count by rule |
| N11.2 | SoC at rungs, open circuit 8S (28.4 … 25.9 V) | 45.8, 39.6, 38.5, 33.3, 26.0, 21.9, 19.8 | % | C | ch11_ladder.py; simulation.yaml | config comment 45.8 % at 28.4 V |
| N11.3 | SoC at rungs, loaded 22.9 W, R 0.05 / 0.32; 46.5 W, 0.32 | Table 11.2 | % | C | ch11_ladder.py bisection | each > open-circuit value |
| N11.4 | Restore level and SoC | 28.9 V, 51.0 % | | C | 28.4 + 0.5 | — |
| N11.5 | Nominal orbit-minimum SoC worst β / longest eclipse | 86.86 / 85.25 | % | R | power_budget.py nominal EOL | ch09_cccv model A 86.97 % |
| N11.6 | OCV and headroom at nominal minimum (worst β) | 32.34 V; 3.94 V; 41.0 points | | C | ch11_ladder.py | — |
| N11.7 | Same, longest eclipse | 32.18 V; 3.78 V; 39.4 points | | C | ch11_ladder.py | — |
| N11.8 | Per-line shed spread | 2.3 V = 23.96 points | | C | ch11_problems.py aux | — |
| N11.9 | Safe-mode sunlit generation: Sun-pointing wings EOL / tumbling wings EOL / Sun +X stowed BOL / tumbling stowed BOL / nominal EOL | 80.16 / 29.26 / 17.47 / 14.41 / 71.09 | W | C | ch11_safe_mode.py | Sun-pointing area 0.300 m² × 267.18 |
| N11.10 | Loads: survival warm / cold; EPS safe | 12.14 / 15.50; 20.5 | W | C | ch11_safe_mode.py | — |
| N11.11 | ΔE per orbit and recovery times (Table 11.3) | +57.85 … −4.67 Wh | | C | ch11_safe_mode.py | simulator deep run (N11.12) |
| N11.12 | Simulator deep recovery from 12 %: 30 / 45.8 / 51 % reached at | 0.20 / 0.38 / 0.43 orbits; load 12.96 W | | C | ch11_sim_failure_runs.py | closed form, starting in sunlight: 20 points in 0.366 h at 54.64 W |
| N11.13 | Arrays lost: 45.8 → 10 % | 2.95 h warm, 2.31 h cold | | C | ch11_safe_mode.py | 35.8 Wh / 12.14 W |
| N11.14 | Passes per orbit (contact analysis) | 3.38 | — | R | power_budget.py contact_stats | O1 number log |
| N11.15 | String group A lost (simulator): gen, load, orbit minima range, bus min | 23.20 W, 20.72 W, 84.1–85.2 %, 32.03 V | | C | ch11_sim_failure_runs.py | gen ≈ half of 45.07 W |
| N11.16 | Nominal profile minus string-run load | 2.14 | W | C | 22.86 − 20.72 | — |
| N11.17 | Group B orbit average; yield after one wing string lost | 23.49 W; 65.9 % | | C | ch11_problems.py (P11.6) | — |
| N11.18 | 7S rungs SoC (28.4 … 25.9 V) | 88.1, 81.0, 79.8, 73.8, 65.5, 60.7, 58.3 | % | C | ch11_ladder.py | 28.4 = 7/8 (24 + 9.6 s) → s = 88.1 % |
| N11.19 | Simulator −3.7 V model rung SoC | 84.4 … 58.3 | % | C | ch11_ladder.py | equals 7S at 58.3 % where OCV/8 = 3.7 V |
| N11.20 | 7S bus at nominal minimum: worst β / longest eclipse; sim model | 28.30 / 28.16 V; 28.64 / 28.48 V | | C | ch11_ladder.py | — |
| N11.21 | Simulator cell-failure run: UV events, bus min (4 orbits) | 0; 28.77 V | | C | ch11_sim_failure_runs.py | above the 28.4 V flag, consistent with N11.20 sim model |
| N11.22 | Cell voltage if pack held at 33.6 / 32.0 V with 7 cells | 4.80 / 4.57 | V | C | ch11_ladder.py | > 4.2 V safe max (GS-cell) |
| N11.23 | Cell-count-aware 7S rungs | 24.85, 24.32, 24.24, 23.80, 23.19, 22.84, 22.66 | V | C | × 7/8 | — |
| N11.24 | 7S capacity / eclipse energy | 6.56 | — | C | 87.5 / 13.34 | — |
| N11.25 | −Y body panel loss; margin left | 2.63 W; 20.1 W | | C | ch11_problems.py | — |
| P11.2–P11.8 | Answers | see out/ch11_problems.json | | C | ch11_problems.py | — |

### S3 — Number log, chapter 12 (Energy balance and power budgets)

Pass 1, 2026-12-01. Rerun from `analysis/`:

    python3 ch12_sim_export.py   # runs sim/tools/power_budget.py EOL and BOL, ~40 s
    python3 ch12_budget.py; python3 ch12_phases.py; python3 ch12_duty_cycle.py; python3 ch12_problems.py

The simulator run of 2026-12-01 in this pass gave nominal worst-β 45.07 W / 22.86 W / 34.97 Wh, identical to the
pass-0 run recorded in NUMBERS.md H3/H6.

#### Assumptions in force (chapter 12)

- [ASSUMPTION: LEOP load 13.16 W = OBC 6 + RX 1.5 + DETUMBLE 4 + TX 5 × 0.332; heater idle].
- [ASSUMPTION: unit maturity classes for §12.1.4] 5 % OBC, RX; 10 % AOCS, payload, TX; 20 % heater.
- [ASSUMPTION: passivation 2 h at 7.5 W] (problem 12.7).

#### Numbers

| ID | Quantity | Value | Unit | Label | Script / inputs | Independent check |
|---|---|---|---|---|---|---|
| N12.1 | Nominal load, bottom up | 22.87 | W | C | ch12_budget.py | simulator 22.86 W |
| N12.2 | Imaging increments: FINE, payload, cooler, heater | 0.381, 0.197, 3.440, −0.370 | W | C | duty from power_budget timelines (capture fraction 0.0635) | simulator line averages: aocs 9.38, cooler 3.41, payload 2.60 |
| N12.3 | Nominal + three captures | 26.52 | W | C | ch12_budget.py | simulator 26.47 W |
| N12.4 | Manoeuvre increments; total | 2.540, 0.435, 0.017, 0.340, −0.370; 25.83 | W | C | ch12_budget.py | simulator 25.82 W; prop line 2.98 W |
| N12.5 | GSFC margin / ratio / Wh per orbit: nominal, imaging, manoeuvre | 49.9 % / 2.00 / 35.91; 41.9 % / 1.72 / 30.16; 43.4 % / 1.77 / 31.24 | | C | gen 45.67 W (H3.2) | simulator nominal 34.97 Wh |
| N12.6 | Max load meeting GSFC thresholds pre-A / D | 34.25 / 43.39 | W | C | 45.67 (1 − m) | — |
| N12.7 | CBE / MEV; maturity allowance; GSFC margin on MEV; with 20 % Phase A; margin | 22.87 / 24.82 W; 8.5 %; 45.7 %; 29.78 W; 34.8 % | | C | ch12_budget.py maturity_and_year | — |
| N12.8 | LEOP tumbling stowed: gen, ΔE, orbits/hours to 50 % | 9.26 W; −6.22 Wh; 6.4; 10.1 h | | C | ch12_phases.py | simple balance −6.14 Wh |
| N12.9 | LEOP +X Sun stowed | 11.23 W; −3.31 Wh; 12.1; 19.0 h | | C | ch12_phases.py | — |
| N12.10 | LEOP no generation 90 → 50 % | 3.04 | h | C | 40 / 13.16 | — |
| N12.11 | LEOP deployed Sun-pointing | 56.13 W; +63.16 Wh | | C | ch12_phases.py | — |
| N12.12 | Phase table rows (Table 12.3) | as table | | C | ch12_phases.py with ch12_power_budget_*.json | simple vs η-aware both listed |
| N12.13 | Nominal sunlit surplus per orbit; η effect | 47.85 Wh; 2.87 Wh = 8.2 % | | C | ch12_problems.py aux | — |
| N12.14 | Cooler / (FINE + payload) increments | 5.95 | — | C | ch12_problems.py aux | — |
| N12.15 | Imaging orbit + preheat | 29.48 | W | C | 26.52 + 2.96 | — |
| N12.16 | Imaging duty worst β: break-even / design (bottom-up ΔP 24.1 W) | 94.5 / 77.3 | % | C | ch12_duty_cycle.py | simulator 95.5 / 77.9 %; planner 77 % |
| N12.17 | Longest eclipse: break-even (uncapped) / design | 102.9 / 84.9 | % | C | ch12_duty_cycle.py | simulator 100 / 83.7 % |
| N12.18 | Five-year worst-β gen; nominal ratio; design duty | 42.93 W; 1.87; 66.9 % | | C | ch12_duty_cycle.py | age factor 0.8625 |
| N12.19 | Year surplus range (sim β sweep, closed-form gen) | 35.70 (day 345) – 39.08 (day 95) | Wh | C | ch12_budget.py maturity_and_year | H6.1 35.9 / H6.2 39.1 at analytic extremes |
| N12.20 | One string area; loss; gen | 0.0543 m²; 8.02 W; 37.65 W | | C | ch12_budget.py | 17.6 % of gen for 12.4 % of area (cos β 0.860, lit all arc) |
| N12.21 | Failure-case margins: load-referenced nominal / GSFC / imaging | 64.6 / 39.3 / 42.0 | % | C | ch12_budget.py | ≥ 5 % ECSS |
| N12.22 | One cell shorted: capacity; DoD | 87.5 Wh; 15.2 % | | C | 13.34/87.5 | — |
| N12.23 | Closed form − simulator, generation | +1.3 % (worst β), +1.5 % (longest eclipse), +1.3 % (BOL) | | C | 00_baseline vs ch12_power_budget_* | NUMBERS H3 |
| P12.1–P12.9 | Answers | see out/ch12_problems.json | | C | ch12_problems.py | 12.4: wings cos 75° = 0.259 |

### S3 — Number log, chapter 13 (Modelling and simulating the power system)

Pass 1, 2026-12-01. Every computed number in `chapters/13_modelling_simulation.md`. Rerun from `analysis/`:

    python3 ch13_sim_runs.py          # drives the production EPS (+TCS) models read-only, ~10 s
    python3 ch13_validation.py; python3 ch13_battery_models.py; python3 ch13_k_budget.py

`ch13_k_budget.py` reads `out/ch08_det_vs_mppt.json` (run ch08 first) and `out/ch13_validation.json`;
`ch13_battery_models.py` reads `out/ch06_ocv_compare.json`. Logs in `out/ch13_*.log`, data in `out/ch13_*.json`.
Labels: C calculated, E estimated, A assumed, R read from config or simulator.

#### Assumptions in force (chapter 13)

- [ASSUMPTION] relative 1σ uncertainties of the K factors (Table 13.1): cell efficiency 1.0 %, inherent factor 2.0 %,
  array temperature σ 10 K, tracking/conversion 1.0 %, harness 1.5 %, age factor 3.0 %; TSI 0.5 W/m² [KoppLean2011].
- [ASSUMPTION] battery model E: one RC pair 0.08 Ω / 300 s (as ch09_cccv), coulombic efficiency 1.0 with resistive
  loss explicit, CC 3.4 A / CV 33.6 V, termination C/20; R0 0.32 Ω is EXT-S3-05; OCV is the anchored curve of ch06.
- The `worst` profile run disables the protection ladder and load shed in an in-memory copy of the configuration only.
- WE13.3 uses the simulator thermal network's wing temperature (provisional, EXT-S3-07, pending S2).

#### Numbers

| ID | Quantity | Value | Unit | Label | Script / inputs | Independent check |
|---|---|---|---|---|---|---|
| N13.1 | K_BOL / K_EOL | 291.21 / 267.18 | W/m² | C | ch13_k_budget.py (ch02_geometry loss stack) | simulator attribute value 267.18 at EOL (ch13_validation) |
| N13.2 | K uncertainty, RSS BOL / EOL | 3.59 / 4.68 | % | E | ch13_k_budget.py, Table 13.1 | Monte Carlo 200 000 draws: 4.68 % |
| N13.3 | σ of K_EOL; σ of EOL worst-β generation | 12.5; 2.14 | W/m²; W | E | × 267.18; × 45.67 W | dimensional |
| N13.4 | Monte Carlo 5th percentile | −7.57 | % | E | seed 20261201 | ≈ −1.645 σ = −7.7 % (normal limit) |
| N13.5 | EOL margin in σ of generation | 10.65 | — | C | (45.67 − 22.9)/2.14 | — |
| N13.6 | K σ / model-to-model difference | 3.37 | — | C | 4.68 % / 1.39 % | — |
| N13.7 | Best-estimate K_EOL; ratio to design | 299.77; 1.122 | W/m²; — | E | T 31.6 °C (N8.1), conversion 0.981 (N9.30), harness 0.983 (N10.14), age as config | each factor ratio: 0.9928/0.926 × 0.981/0.97 × 0.983/0.95 = 1.122 |
| N13.8 | Closed form − simulator over 25 dates | +1.09 to +1.67 (mean +1.45) | % | C | ch13_validation.py | NUMBERS H3 (+1.3 to +1.6 % at the extremes) |
| N13.9 | Same at the simulator's own β | +1.08 to +1.57 | % | C | ch13_validation.py | — |
| N13.10 | Day 345: closed form / simulator / total | 45.67 / 45.04 / +0.63 (+1.39 %) | W | C | β analytic −30.66°, simulator −31.17° | H3.2 45.67 W |
| N13.11 | Day 345 terms: β / shadow / drive / noise | +0.13 / −0.14 / +0.63 / −0.00 | W | C | replicas with logged and perfect tracking | sum = total |
| N13.12 | Day 90: closed form / simulator / total | 47.70 / 47.00 / +0.70 (+1.49 %) | W | C | β −20.67° / −20.80° | H3.4 47.71 W |
| N13.13 | Day 90 terms: β / shadow / drive / noise | +0.02 / −0.05 / +0.73 / −0.01 | W | C | as N13.11 | sum = total |
| N13.14 | Term ranges over 25 dates: β / shadow / drive / noise | 0.00 to +0.14 / −0.16 to −0.03 / +0.62 to +0.78 / −0.01 to +0.01 | W | C | ch13_validation.py | — |
| N13.15 | Drive term as % of simulator generation | 1.37 to 1.66 | % | C | ch13_validation.py | — |
| N13.16 | Drive share of total difference, day 345 / day 90 | 1.01 / 1.05 | — | C | — | — |
| N13.17 | Sun bearing change in eclipse; catch-up time | 127.75; 127.75 | deg; s | C | 360 f (f 0.35485), 1°/s | — |
| N13.18 | Equivalent full-wing seconds lost; closed-form drive loss | 70.45; 0.68 | s; W | C | ∫(1 − max(0, cos ε)) dε / rate; × K A_w cos β / T | replica 0.63 W (7 % apart: 10 s step) |
| N13.19 | Simulator eclipse fraction at day 345 / cylindrical at its β | 0.35485 / 0.35675 | — | C | sun-fraction mean | — |
| N13.20 | Penumbra per orbit in the simulator | 20.0 | s | C | ticks with 0 < sun fraction < 1 | ch02: 10.0 s per crossing |
| N13.21 | β analytic − simulator over the year | −0.01 to +0.54 | deg | C | — | grows linearly from the epoch |
| N13.22 | Simulator generation range over the year (EOL) | 44.99 to 47.00 | W | R | 25 dates | power_budget sweep 45.07 / 46.99 W |
| N13.23 | Residual with the drive term removed | −0.30 to +0.22 | % | C | ch13_k_budget.py (problem 13.6) | — |
| N13.24 | Replica S vs simulator: SoC max abs difference; voltage r.m.s. | 0.000; 0.020 | points; V | C | ch13_battery_models.py | simulator voltage noise 0.02 V |
| N13.25 | Nominal: lowest SoC in orbit 4: simulator / S / E / E0 | 88.29 / 88.29 / 88.87 / 89.83 | % | C | 4-orbit nominal run, EOL, day 345 | — |
| N13.26 | Nominal: last complete eclipse, end voltage simulator / S / E / E0 | 32.44 / 32.46 / 32.42 / 32.75 | V | C | t = 17 040 s | — |
| N13.27 | Nominal: SoC swing S / E | 11.30 / 9.90 | points | C | Wh vs Ah definitions | ch09 C9-5: ≈ 1.5 points difference |
| N13.28 | Nominal eclipse mean discharge; E mean current | 20.34; 0.619 | W; A | C | — | 20.34/0.619 = 32.9 V (plausible pack voltage) |
| N13.29 | Worst unshed: time to 28.4 V simulator / S / E / E0 | 6.25 / 6.25 / 7.76 / 9.38 | h | C | 16-orbit run, shed disabled | S equals simulator (replica) |
| N13.30 | Worst unshed: SoC at the flag simulator / S / E / E0 | 46.7 / 46.8 / 46.5 / 40.8 | % | C | — | E0 near anchored OCV value 40.1 % (N6.16) |
| N13.31 | Worst: mean eclipse voltage E0 − E; E0 − S | 0.66; 0.89 | V | C | eclipses before S reaches the flag | — |
| N13.32 | Worst: mean net power; mean eclipse discharge | −4.82; 49.02 | W | C | — | power_budget worst load 46.4 W with shed; 49.9 W unshed |
| N13.33 | WE13.3 wing temperature, illumination-weighted; range lit | 31.5; −49.0 to 56.9 | °C | R | ch08 trace (TCS wing_py) | N8.1 31.6 °C mean |
| N13.34 | Wing energy ratio network / 65 °C; first 10 min | 1.072; 1.196 | — | C | −0.0020 /K | — |
| N13.35 | Wings EOL worst β: 65 °C / network; gain; total | 35.44 / 38.00; 2.56; 48.23 | W | C | ch02 closed form wing term | ch08 N8.8: MPPT string energy 8 % lower at 65 °C |
| P13.1 | f_umbra / f_total / f_cyl / f_eff; ΔP | 0.35579 / 0.35933 / 0.35756 / 0.35756; 0.0001 | —; W | C | ch13_k_budget.py | ch02 N2 conical values |
| P13.2 | RSS EOL with σ_T 5 K | 4.29 | % | C | — | — |
| P13.3 | σ load / σ gen per orbit; σ margin | 0.042 / 0.011; 0.068 | W; Wh | E | 1 W per tick, 0.5 % per face | — |
| P13.4 | K change for a 0.5 K edit | 0.31 | W/m² | C | — | — |
| P13.5 | K-model loss; ratios bypass / no bypass | 2.78 %; 2.59 / 10.87 | — | C | ch05 N5.18, N5.20 | — |
| P13.6 | Residual without drive term | −0.30 to +0.22 | % | C | — | — |

### S3 — Number log, chapter 14 (Verifying the power system)

Pass 1, 2026-12-01. Every computed number in `chapters/14_verification_test.md`. Rerun from `analysis/`:

    python3 ch14_iv_translation.py
    python3 ch14_acceptance.py --pcoe "<dir with B0005.mat ... B0044.mat>"
    python3 ch14_ditl_profile.py      # reads out/ch08_det_vs_mppt.json
    python3 ch14_problems.py          # reads out/ch14_acceptance.json

The NASA PCoE battery data set (SOURCES key PCoE-battery) was unpacked outside the repository (`/tmp/pcoe/all`,
all six zips of "5. Battery Data Set"); no data are copied into the repository. Logs in `out/ch14_*.log`.

#### Assumptions in force (chapter 14)

- [ASSUMPTION] WE14.2 synthetic test: wing current factor 0.96 (mismatch 1 %, interconnects 1 %, coverglass 2 %);
  flasher 1300 W/m², spectral mismatch 1.010, 25.0 °C, 0.1 % electrical noise (seed 20261201).
- [ASSUMPTION] uncertainty budget of Table 14.2 (reference cell 1.0 %, mismatch 0.7 %, non-uniformity 1.0 %,
  temperature 1 K, electrical 0.2 %, repeatability 0.3 %; orbit temperature σ 10 K, conversion 1.0 %, harness 1.5 %,
  age 3.0 %).
- [ASSUMPTION] WE14.3: matching band = half the sizing margin, rounded down to ±1.5 %; impedance band ±10 %;
  self-discharge screen sized for a 50 µA leak over 14 days.
- [ASSUMPTION] WE14.4: the wing thermal-network temperature history applied to every SAS channel (body panels pending S2).

#### Numbers

| ID | Quantity | Value | Unit | Label | Script / inputs | Independent check |
|---|---|---|---|---|---|---|
| N14.1 | True wing at AM0, 28 °C: Pmp / Isc / Voc | 42.02 / 0.9967 / 48.60 | W / A / V | C | ch14_iv_translation.py; 2 × 18 cells (ch05_cell_model) × 0.96 | Voc = 18 × 2.700 V |
| N14.2 | Measured Isc / Pmp (1300 W/m², 25 °C) | 0.9595 / 40.86 | A / W | C | synthetic | — |
| N14.3 | Translated Pmp / Vmp at AM0, 28 °C | 42.05 / 43.23 | W / V | C | translation equations of §14.2.3 | true 42.02 W: error +0.07 % |
| N14.4 | Error with no correction | −2.75 | % | C | — | ≈ 1300/1361 × 1.010 − 1 = −3.5 %, partly offset by temperature (+3 K) |
| N14.5 | Wing coefficients: dIsc/dT, dVoc/dT; Rs | +0.58 mA/K, −108 mV/K; 0.92 Ω | — | C | EXT-S3-09 × 18 cells, × 2 strings; fit Rs × 18/2 | dimensional |
| N14.6 | Predicted delivered wing power BOL / EOL (normal incidence) | 35.88 / 32.92 | W | C | × 0.926 × 0.97 × 0.95 (× 0.9175) | second route: ch05 N5.15 × 0.96 = 35.45 W (1.2 %: diode-model vs linear temperature translation) |
| N14.7 | Configuration wing BOL / EOL | 34.95 / 32.06 | W | C | 0.120 m² × K | H3.5/2 |
| N14.8 | Prediction / configuration; implied inherent factor | 1.027; 0.964 | — | C | on 0.1086 m² of cells | config 0.85 on 0.120 m² |
| N14.9 | Uncertainty: measurement / BOL / EOL | 1.63 / 3.25 / 4.42 | % | E | RSS of Table 14.2 | — |
| N14.10 | k = 2 bands: Pmp at AM0 / BOL / EOL | 40.68–43.42 / 33.55–38.21 / 30.01–35.83 | W | E | ± 2u | config EOL 32.06 W inside |
| N14.11 | Cell energy / capacity minimum | 12.04 Wh / 3.344 Ah | — | C | ch14_acceptance.py; 96.3 Wh / 8 / 3.6 V (N7.11) | 8 × 3.344 × 3.6 = 96.3 Wh |
| N14.12 | Capacity minimum fraction; to 2.95 V | 0.955; 2.962 Ah | — | C | of 3.5 Ah / 3.1 Ah (GS-cell) | — |
| N14.13 | Sizing margin; half; rounded band | 3.84 %; 1.92 %; 1.5 % | — | C | 100/96.3 − 1 | — |
| N14.14 | Weakest cell DoD factor; cycle-life change | 1.0152; −2.80 % | — | C | D1 fit exponent −1.88 | — |
| N14.15 | Eclipse current; impedance-spread heat / voltage | 0.795 A; 2.53 mW / 3.18 mV | — | C | 10 % of 40 mΩ | I²ΔR, IΔR |
| N14.16 | OCV slope at 50 % SoC; 50 µA × 14 d; ΔV | 11.63 mV/%; 0.48 %; 5.58 mV | — | C | anchored OCV (ch06) | — |
| N14.17 | PCoE cells (7): capacity to 2.7 V range; spread; R range | 1.687–2.035 Ah; 19.1 %; 99.7–224.8 mΩ | — | R/C | B0005–7, B0018, B0042–44 first records | B0005 recomputed 1.8565 Ah vs dataset 1.857 Ah |
| N14.18 | PCoE passing capacity limit; largest matched set | 1; 2 (B0005, B0007) | — | C | exhaustive subsets | — |
| N14.19 | DITL: SAS orbit average at terminals; after 0.97; closed form | 47.05; 45.64; 45.67 | W | C | ch14_ditl_profile.py | 0.07 % (10 s discretisation) |
| N14.20 | SAS peak total | 75.9 | W | C | — | — |
| N14.21 | Channel peaks (Table 14.4): wing string Pmax / Isc / Voc | 14.22 W / 0.389 A / 54.07 V | — | C | EOL, worst β | +X 14.22 W, 0.378 A, 44.52 V; −X 14.22 W, 0.322 A, 54.07 V; −Y 4.21 W, 0.230 A, 27.03 V; +Z 4.26 W, 0.414 A, 14.06 V; +Y dark |
| N14.22 | Wing channel Vmp at exit (−49.0 °C) / hot minimum | 49.64 / 37.90 | V | C | cell model EOL | — |
| N14.23 | DITL per orbit: net simple; sunlit surplus; deficit energy | +35.80; 48.72; 12.91 | Wh | C | vs 22.9 W | H6.1 35.9 Wh |
| N14.24 | DITL: cycles in 24 h; share of 3-year need | 15.24; 0.091 % | — | C | 86 400 / T; / 16 699 | — |
| P14.1 | Corrected Isc; error | 0.4902 A; 2.0 % | — | C | ch14_problems.py | — |
| P14.2 | u with 2 % non-uniformity; k = 2 | 2.38 %; 4.76 % | — | C | — | — |
| P14.3 | Fraction ≥ 3.344 Ah; within ±1.5 %; cells to screen | 0.99998; 0.789; 11 | — | C | normal, σ 1.2 % | — |
| P14.5 | Trip energy; staircase energy | 4.2 J; 0.30 Wh | — | C | 2.5 A × 33.4 V × 0.05 s | — |
| P14.6 | Deficit; hours 90 % → 45.8 % | 10.95 W; 4.04 h | — | C | N5.34 11.95 W | — |
| P14.7 | Sun-pointed BOL / EOL; peak EOL | 87.4 / 80.2; 80.8 | W | C | 0.300 m² × K; 88.1 × 0.9175 | COM-001 states about 74 W (DR-25) |
| P14.8 | ΔV 25→28 °C; 28→65 °C; relative; share of 0.91 V headroom | 10.8 mV; 133 mV; 0.36 %; 14.6 % | — | C | 18 × 0.2 mV/K | — |

### S3 — Number log, chapter 15 (From design to operations)

Pass 1, 2026-12-01. Every computed number in `chapters/15_design_to_operations.md`. Rerun from `analysis/`, after
`ch13_sim_runs.py` (which writes the commissioning telemetry, runs `comm` and `comm_weak`) and the ch06, ch11 and
ch12 scripts:

    python3 ch15_baseline_fit.py; python3 ch15_capacity_estimation.py; python3 ch15_trending.py
    python3 ch15_planning.py          # reads the outputs of the three above and of ch12/ch13

Logs in `out/ch15_*.log`. Labels: C calculated, E estimated, A assumed, R read from config or simulator.

#### Assumptions in force (chapter 15)

- [ASSUMPTION] WE15.1 weak-string run: string group A 4 % weak (`solar_array_partial`, magnitude 0.04), standing in
  for a flight array that differs from design; 1 % gain uncertainty per string-current channel for detectability.
- [ASSUMPTION] trending: true degradation 1.0 %/yr; day-to-day scatter 0.3 %; commissioning ratio 0.9876 (WE15.1).
- [ASSUMPTION] WE15.2: true capacity faded 10 % (3.125 Ah); current-sensor offset +10 mA; ground knows the anchored OCV
  curve and R_DC = 0.40 Ω from acceptance; telemetry noise as eps_basic (0.02 V, 0.1 A).
- WE15.3 OCV-curve margin = the largest linear-vs-anchored difference of ch06 (N6.15, 6.0 points).
- Passivation: discharge from 70 Wh on the energy (linear) model; loads 12.5 W (computer, receiver, transmitter LOW)
  and 7.5 W.

#### Numbers

| ID | Quantity | Value | Unit | Label | Script / inputs | Independent check |
|---|---|---|---|---|---|---|
| N15.1 | Fitted K from power_gen; from strings × bus | 291.18 ± 0.03; 291.21 ± 0.03 | W/m² | C | ch15_baseline_fit.py; BOL, 2026-08-26, orbits 2–3, 730 samples | design K_BOL 291.21 (ratio 0.99991) |
| N15.2 | Fit residual r.m.s. | 0.22 | W | C | — | panel noise 0.5 % × ~80 W / √3 faces ≈ 0.23 W |
| N15.3 | Simulator β on the day | −30.01 | deg | R | — | — |
| N15.4 | Measured / predicted orbit-average generation | 49.33 / 49.95 (−1.24 %) | W | C | closed form at BOL, day's β | drive term of WE13.1 (1.4–1.7 %) |
| N15.5 | Measured load; margin measured / predicted | 22.93; 41.6 / 42.6 | W; Wh | C | — | — |
| N15.6 | Measured / closed ratio; EOL projection; EOL margin | 0.9876; 45.10 W; 35.0 Wh | — | C | K_fit × 0.9175 at β −30.66°, × ratio | simulator EOL 45.07 W, 34.97 Wh (N12.5) |
| N15.7 | COM-001 eclipse SoC rate at 22.9 W | 0.38 | %/min | C | 22.9/100 × 100/60 | card limit 1.5 %/min |
| N15.8 | COM-001 Sun-pointed EOL | 80.2 | W | C | 0.300 m² × 267.18 | card: about 74 W (DR-25) |
| N15.9 | Weak run: K_A / K_B; ratio | 279.59 / 291.17; 0.960 | W/m² | C | string-by-string fit | injected 4 % |
| N15.10 | Weak deficit in statistical σ; with 1 % gains | 187; 2.8 | — | C | — | — |
| N15.11 | Weak run generation drop | 1.95 | % | C | 48.37 vs 49.33 W | ≈ half of 4 % (group A ≈ half the array) |
| N15.12 | Sun-distance factor peak to peak | 6.91 | % | C | ch15_trending.py | (1.0167/0.9833)² − 1 = 6.9 % |
| N15.13 | Rate fits, model with distance: 90 / 180 / 365 d | 0.79 ± 0.45 / 0.83 ± 0.17 / 0.98 ± 0.05 | %/yr | C | true 1.0 %/yr | converges to the truth |
| N15.14 | Same without distance; raw | −19.4 / −11.4 / +5.3; −40.1 / −13.4 / +8.2 | %/yr | C | — | — |
| N15.15 | 5 % string-A loss: total step; in daily σ; group channel σ | 2.5 %; 8.3; 16.7 | — | C | — | — |
| N15.16 | Projected 3-yr age factor; 2σ low; gain over config | 0.971; 0.967; +5.8 % | — | C | vs 0.9175 | — |
| N15.17 | Capacity method A: single-orbit σ; mean error after 40 orbits; SE | 3.13 %; −0.34 %; 0.50 % | — | C | ch15_capacity_estimation.py | error budget 3.07 % (voltage 2.86 %, current 1.14 %) |
| N15.18 | Method A: no offset; R 10 % low; cold (R doubled) | +0.14 %; −4.47 %; −23.9 % | — | C | — | budget: offset −1.6 %, R term 2.7 % |
| N15.19 | True SoC swing A; B | 11.0; 29.3 | % | C | charge basis | ratio 2.65 |
| N15.20 | Method B: mean error; σ; minimum SoC; end voltage | −1.12 %; 1.29 %; 69.7 %; 30.72 V | — | C | 200 realisations | offset alone −1.4 % (10 mA × 79 min / 0.91 Ah) |
| N15.21 | Noise ratio A/B | 2.42 | — | C | — | swing ratio 2.65 |
| N15.22 | OCV slope near full charge | 8.20 | V/unit SoC | C | anchored curve at 88 % | — |
| N15.23 | Imaging duty BOL / EOL / 5 yr (measured basis) | 90.4 / 75.1 / 64.9 | % | C | ch15_planning.py; gen × 0.9876 | ch12: 92.7 % BOL, 77.3 % EOL without the ratio |
| N15.24 | Planner 77 % minus measured-basis EOL duty | 1.9 | points | C | — | — |
| N15.25 | Current at the UV flag (22.9 W); OCV; SoC | 0.806 A; 28.66 V; 48.5 % | — | C | linear OCV, R0 0.32 Ω | ch11 loaded rungs |
| N15.26 | Survival eclipse energy | 7.07 | Wh | C | 12.14 W × 34.94 min | — |
| N15.27 | Floor BOL; rounded; EOL with 20 % fade | 61.6; 62; 63.4 | % | C | 48.5 + 6.0 + 7.1 | — |
| N15.28 | Floor − COM-001 50 %; COM-001 over open-circuit flag | 12; 4.2 | points | C | — | — |
| N15.29 | Nominal minimum over floor; max single-eclipse load from full | 24.9 points; 65.3 W | — | C | N11.5 86.86 % | peak bus 62.0 W (ch01) |
| N15.30 | Continuous imaging orbits above floor (EOL, from 90 %) | 4 | orbits | R | ch12 simulator run | — |
| N15.31 | Passivation hours, TX on / off | 5.6 / 9.3 | h | C | 70 Wh / 12.5 W, / 7.5 W | — |
| N15.32 | Anchored SoC at 24.0 V; energy below | 11.1 %; 8.63 Wh | — | C | ch06 OCV | — |
| P15.2 | Reported capacity, cold battery uncorrected | 2.38 | Ah | C | 3.125 × (1 − 0.239) | — |
| P15.3 | Apparent rate from raw generation, day 90 → 345 | −6.0 | %/yr | C | 47.00 → 45.04 W over 255 d | true degradation in the simulator: 0 |
| P15.6 | Implied generation; ratio to 45.67 W; in σ_K | 38.86 W; 0.851; −3.19 | — | C | 22.9 + 0.7 × 35.9 Wh / T | — |

### S3 — Number log, appendices A–C

Pass 1, 2026-12-01. Rerun from `analysis/` after the chapter scripts:

    python3 A_derivations.py; python3 B_datasheet.py; python3 C_validation.py

Appendix B's table is `out/B_datasheet.md`, generated from the configuration and the chapter outputs and pasted
verbatim; Appendix C's table is `out/C_validation.md`. Appendices D (glossary) and E (findings register) contain no
new computed numbers; E quotes numbers from the chapter logs.

| ID | Quantity | Value | Unit | Label | Script / inputs | Independent check |
|---|---|---|---|---|---|---|
| NA.1 | Cylindrical eclipse fraction, β −30.66°: formula / point test | 0.357557 / 0.357555 | — | C | A_derivations.py, 400 000 points | sampling resolution |
| NA.2 | Same at β = 0 | 0.378596 / 0.378595 | — | C | — | — |
| NA.3 | Conical umbra / total; cylindrical | 0.355785 / 0.359325; 0.357557 | — | C | ch02_geometry.conical_shadow | bracket |
| NA.4 | Face-average closed form / quadrature, β −30.66° and −20.62° | 45.668843 / 45.668843; 47.711745 / 47.711745 | W | C | 200 000 points | relative 7e-12 |
| NA.5 | Lambert-W vs root finding, max difference | 2.5e-13 | A | C | 271 voltages, ch05 cell at 28 °C | — |
| NA.6 | Buck ripple at OP1: formula / simulation | 0.15966 / 0.15966 | A | C | Vout 29.98 V, D 0.767, L 291.7 µH, 150 kHz | ch09 N9.14 0.162 A with loss-adjusted duty |
| NA.7 | ECM step: Euler error dt 1 s / 10 s; final value | 0.039 / 0.398 mV; −0.3198 V | — | C | −0.8 A, 0.32 + 0.08 Ω, 300 s | analytic |
| NA.8 | Rainflow: sine 10 periods; hand sequence | 9.5 full cycles of range 10 (+ two halves of 5); 3 entries, full range 3 | — | C | — | by hand |
| NA.9 | EOSAT-1 nominal: cycles ≥ 1 point; mean range; damage per orbit | 4; 11.2 points; 2.65e-5 | — | C | ch13_sim_runs nominal trace | one 13.34 % cycle per orbit: 3.67e-5 (1/27 285, H5.5) |
| NA.10 | Worst (first 6 orbits): cycles; mean range; damage per orbit | 6; 22.0 points; 1.30e-4 | — | C | unshed worst trace | 4.9 × nominal |
| NB.1 | Appendix B table | 42 rows | — | R/C | B_datasheet.py | every row names its source |
| NC.1 | D1 EOSat-3U chain: P_EOL / P_BOL / A | 18.48 W / 21.45 W / 0.0704 m² | — | C | C_validation.py; D1 ch. 9 inputs | D1 prints 18.49 / 21.45 / 0.0704 |
| NC.2 | Cell MPP from the fit: Vmp / Jmp / Pmp | 2.411 V / 16.71 mA/cm² / 402.9 W/m² | — | C | ch05_cell_model | SoA2026 Table 3-1 |
| NC.3 | β analytic − simulator max; to day 330; eclipse fraction max difference | 0.54°; 0.48°; 0.0022 | — | C | ch13_validation rows | tolerance 0.5° / 0.01 |

