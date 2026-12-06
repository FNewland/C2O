# EOSAT-1 propulsion baseline: iodine gridded-ion thruster

**Status:** design note for the author's option 2 of `CGP_EXPORT_REVIEW.md` §4.1, 4 December 2026. Replaces the LMP-103S (ADN-class) monopropellant blowdown module with a solid-stored iodine gridded-ion thruster of the ThrustMe NPT30-I2-1U class. Simulator and tool changes are in the same commit series; book edits are left to a later pass that works from §9 and §10 of this note and from the passage index `EOSAT1_IODINE_PASSAGES.md`.

**Arithmetic:** `eosat1_iodine_sizing.py` in this folder (run with `python3 -I`); it writes `eosat1_iodine_sizing_out.json`. Each number below carries one tag: **[DS]** from a datasheet, **[PAPER]** from the in-orbit demonstration paper, **[CFG]** from `sim/configs/eosat1`, **[S5]** from the S5 analysis outputs, **[CALC]** calculated here, **[ASSUMED]** chosen here and open to the author, **[SIM]** measured with the simulator after the change.

The legal reading (L1, SpaceCDF `regulatory.py`, the parts library) belongs to another pass and is not repeated here beyond the threshold check in §2.

---

## 1. What changes, in one table

| Item | Old baseline | New baseline | Tag |
|---|---|---|---|
| Propulsion type | LMP-103S (ADN) monopropellant, blowdown, single 0.33 N thruster | Iodine gridded-ion thruster (RF inductively coupled discharge), solid iodine in a porous ceramic matrix, two filament neutralisers | DS, PAPER |
| Reference unit | generic LMP-103S thruster scaled to 0.33 N (nearest real unit ECAPS 1 N HPGP) | "NPT30-I2-class": ThrustMe NPT30-I2-1U | DS |
| Module envelope | "1U", 560 cm³ tank | 96 × 96 × 113 mm (brochure), 96 × 96 × 106 mm (paper) | DS, PAPER |
| Module wet mass | 1.55 kg (1.15 dry + 0.400 propellant) | 1.20 kg | CFG, DS |
| Module dry mass | 1.15 kg | 0.82 kg | CFG, CALC |
| Propellant | 0.400 kg LMP-103S, 1240 kg/m³ | 0.378 kg iodine, stored solid (up to 4.9 g/cm³ quoted by ThrustMe) | CALC, PAPER |
| Spacecraft dry mass allocation | 12.0 kg | 12.0 kg (unchanged; the 0.33 kg saved goes to unallocated margin, 0.77 → 1.10 kg) | ASSUMED |
| Spacecraft wet mass | 12.40 kg | 12.38 kg | CALC |
| Thrust | 0.33 → 0.14 N (blowdown) | 0.80 mN constant (thrust-locked "N1" mode); unit range 0.3–1.1 mN | PAPER, DS |
| Specific impulse used for sizing | 220 → 196 s (208 s mean) | 1165 s (design value, see §3.2); unit "up to 2400 s" | CALC, DS |
| Firing power | 2 W valve drivers | 60 W total system power (N1 cap); unit range 35–65 W | PAPER, DS |
| Preheat | catalyst bed 12 W to ≥ 180 °C, about 20 min | iodine reservoir 20 W to ≥ 80 °C, about 12 min | ASSUMED, CALC |
| Thermal hold band | catbed 190–230 °C | reservoir 85–95 °C (iodine melts at 113.7 °C) | ASSUMED |
| Tank pressure | 22.0 → 9.33 bar | none (iodine vapour 2–6 kPa at 80–100 °C, inside the matrix) | PAPER |
| Δv required | 64.1 m/s | 65.8 m/s (low-thrust arc losses added) | CALC |
| Δv capability | 66.9 m/s (mean Isp), 65.8 m/s (blowdown) | 354.3 m/s full load, 326.9 m/s after residual and start-up losses (corrected 2026-12-04 from 328) | CALC |
| Δv margin | +2.8 m/s (+4.4 %), +1.7 m/s (+2.6 %) | +262 m/s on propellant; the new limits are power, firing time and cycle count (§5, §7) | CALC |
| Total impulse used / rated | 816 N s / same (budget used the whole load) | 814 N s / 5500 N s (14.8 %) | CALC, DS |
| Total firing time | 4055 s (1.13 h) | 283 h | CALC |
| Firings | about 70 (six disposal burns of 5.72 m/s plus active-phase burns) | about 850 arcs of 20 min | CALC |
| Disposal burn | six retrograde burns of 5.72 m/s, 320–480 s each | about 460 retrograde arcs of 20 min, one per orbit, about 30 days | CALC |
| Collision-avoidance burn (0.1 m/s) | about 4 s | 26 min of firing, about 39 min from warm-up start to cut-off | CALC |
| Thrust-offset torque (5 mm) | 1.65 mN m at BOL | 4.0 µN m | CALC |
| XV(e)(11)(iv) position | n/a (chemical) | outside: 1.1 mN against 300 mN | DS, §2 |

---

## 2. The chosen unit and the export threshold

### 2.1 Published data used

ThrustMe NPT30-I2-1U product brochure (© 2021, `thrustme.fr`, read 4 December 2026) and the satsearch listing of the same unit (read 4 December 2026):

| Quantity | 1U | 1.5U |
|---|---|---|
| Thrust | 0.3–1.1 mN | 0.3–1.1 mN |
| Specific impulse | up to 2400 s | up to 2400 s |
| Total impulse | up to 5500 N s | up to 9500 N s |
| Total power | 35–65 W | 35–65 W |
| Wet mass | 1.2 kg | 1.7 kg |
| Dimensions | 96 × 96 × 113 mm | 93 × 93 × 155 mm |
| Input voltage / bus | 12–28 V / I2C, CAN | same |
| Thrust-vector accuracy | < 1° | not published in the brochure, the satsearch listing or the paper; 1° (3σ) is used as an assumption (S5 extension X4) [ASSUMED] |
| Operating temperature, radiation | −40 to +50 °C, > 20 krad (satsearch listing; the brochure states neither) | not in either source |

The operating temperature and radiation row comes from the satsearch listing alone (V1 `SOURCES.md` entry SATSEARCH-NPT30, fetched 2026-12-04; the listing covers the 1U unit). An earlier version of this note attributed it to the brochure, which gives no temperature range and no radiation figure (S5 `SOURCES.md` entry THRUSTME-NPT30, checked the same day). The listing gives no non-operating or storage range.

D. Rafalskyi et al., "In-orbit demonstration of an iodine electric propulsion system", *Nature* 599, 411–415 (2021), open access (PMC8599014). The values used here: nominal 55 W and 0.8 mN; thrust-locked mode N1 at 0.8 mN with a 60 W upper limit; low-thrust mode at 0.35 mN with a 50 W limit; typical mass flow 0.07 mg/s; 5500 N s corresponding to about 1500 h of firing; tank at 80–100 °C with an iodine saturation pressure of 2–6 kPa; cold-start heating about 10 min, self-test plus warm-up plus ignition 10–20 min; about 12 mg of iodine lost before thrust on each firing; net accelerating voltage 900–1300 V; beam divergence 10–15°; mass utilisation about 60 %; ion exhaust speed about 40 km/s; two thermionic filament neutralisers rated 3600 h; ground qualification 120 h with 109 on–off cycles; in orbit (Beihangkongshi-1, 12U, launched 6 November 2020) firings of 80–90 min, each raising the orbit by 200–400 m.

ThrustMe's 2021 conference paper (Rafalskyi, Martínez Martínez, Habl, Aanesland, "Development and in-flight testing of an iodine ion thruster", August 2021) quotes 0.4–1.2 mN, up to 2450 s, 35–65 W at 10–36 V, and 150 h over 126 cycles across its test units.

EOSAT-1 uses the unit as a class: "NPT30-I2-class iodine gridded-ion thruster". The books should name the product once, with these two sources and the read date, and use the class name after that.

### 2.2 Check against USML XV(e)(11)

22 CFR 121.1 Category XV(e)(11)(iv), as published on the Cornell LII copy of 22 CFR 121.1 read 4 December 2026, covers "electric (plasma/ion) propulsion systems that provide a thrust greater than 300 milli-Newtons and a specific impulse greater than 1,500 sec, or that operate at an input power of more than 15kW". Both thrust and specific impulse must exceed their thresholds, or power must exceed 15 kW.

| Criterion | Threshold | NPT30-I2 | Result |
|---|---|---|---|
| Thrust | > 300 mN | 1.1 mN maximum (0.37 % of the threshold) | below |
| Specific impulse | > 1500 s | up to 2400 s | above |
| Input power | > 15 kW | 65 W maximum | below |

The unit is outside XV(e)(11)(iv) because of thrust and power. Its specific impulse is above 1500 s, so a summary that has both values below their thresholds misdescribes it: the thrust criterion carries the result, and the books should say so. A 2024 State Department proposal (89 FR 84482, 23 October 2024) would raise the thresholds to 400 mN and 1900 s and move the entry to XV(d)(4); that is a proposal and changes nothing here. The unit is French-made, so the USML reaches it under schedule section 2 only if US-origin parts are involved; the legal pass should confirm that and record the maker's published export classification before any purchase.

---

## 3. Performance model used for EOSAT-1

### 3.1 Operating point

Thrust-locked N1 mode: F = 0.80 mN [PAPER], system power budgeted at the 60 W cap [PAPER] (the 55 W nominal would give a 5 W lower figure). Thrust to power 0.80/0.060 = 13.3 mN/kW [CALC].

### 3.2 Design specific impulse

The datasheet's "up to 2400 s" is a best point. The paper's typical flow gives a lower, conservative system value at the operating point:

Isp = F / (ṁ g₀) = 0.80 × 10⁻³ / (0.07 × 10⁻⁶ × 9.80665) = **1165 s** [CALC], vₑ = 11.43 km/s.

A cross-check against the rating: 0.07 mg/s for 1500 h is 0.07 × 10⁻⁶ × 5.4 × 10⁶ = **0.378 kg** of iodine [CALC], and 5500 N s / (0.378 × 9.80665) = 1484 s average [CALC]. The ion physics gives the upper end: 0.6 mass utilisation × 40 km/s ≈ 24 km/s, about 2400 s. EOSAT-1 sizes on 1165 s. Propellant has so much margin (§5) that the choice changes no conclusion.

### 3.3 Masses

Unit dry mass = 1.2 − 0.378 = **0.82 kg** [CALC from DS and the 0.378 kg estimate; the maker does not publish it]. The as-built dry mass of EOSAT-1 would be 12.0 − 1.15 + 0.82 = 11.67 kg [CALC]. The note keeps the 12.0 kg dry allocation and books the 0.33 kg saving as unallocated margin (0.77 → 1.10 kg) [ASSUMED]. This keeps the ballistic coefficient B = 77.9 kg/m², the inertia tensor and every decay figure in the series unchanged. Wet mass 12.0 + 0.378 = **12.38 kg** [CALC], still above the CDS 6U 12.00 kg figure, so the series' mass-waiver teaching case stands. If the author prefers to show the saving, wet mass drops to 12.05 kg and B to 75.7 kg/m², and every lifetime number in S5, L2, D3 and L1 moves.

### 3.4 Acceleration and arcs

a = F/m = 0.80 × 10⁻³ / 12.378 = 6.46 × 10⁻⁵ m/s² [CALC]. One 20 min arc gives Δv = 6.46 × 10⁻⁵ × 1200 = **0.0776 m/s** [CALC] and spans 76.2° of the 5669 s orbit [CALC, period from the S5 TLE mean motion 15.24 rev/day].

The arc length comes from the power budget (§6): 21.5 min is the longest arc that keeps generation/load ≥ 1.10 at end of life and worst β.

### 3.5 Arc efficiency

For a near-circular orbit, a tangential impulse Δv at argument of latitude u₀ changes the radius at u by (2a Δv / v)(1 + cos(u − u₀)). Spreading the same Δv over an arc of half-angle φ centred on u₀ gives, at the opposite point,

η_apsis = (1 + sin φ / φ) / 2,

and for the eccentricity vector η_e = sin φ / φ. With φ = 38.1°: η_e = 0.928, η_apsis = **0.964** [CALC]. Semi-major-axis changes (drag make-up, biasing) lose nothing to arc length. This is the same law as `tools/dvbud` `finite_burn.perigee_lowering_loss_fraction` ((1 − sinc)/2).

The argument of perigee of the disposal orbit drifts at ω̇ = −3.49°/day [CALC, J2, i = 97.39°]. Over the 30-day disposal campaign that is 105°. Two ways to fly it:

- **Tracked (baseline):** centre each arc on the current apogee, moving the burn centre by 3.5°/day. The sunlit arc is 61 min (232°; corrected 2026-12-04 from 229°, S5 Chapter 10) [CALC, eclipse fraction 0.356], the firing arc 76°, which leaves 153° for the burn centre to move. Δv = 34.32 / 0.964 = **35.60 m/s** [CALC].
- **Fixed centre:** burn at a fixed argument of latitude; the earlier Δe rotates away, η = (1 + sinc φ · sinc(ω̇T/2))/2 = 0.902, Δv = 38.06 m/s [CALC].

---

## 4. Δv budget

Lines and margin rules as before (5 % on the subtotal, 10 % on the running sum). Impulsive values from [S5] `ch10_budget_out.json`.

| Line | Impulsive (m/s) | Arc efficiency | Low thrust (m/s) |
|---|---|---|---|
| Drag make-up, 2 years (7.56 m/s per year at 513 km, design density) | 15.11 | 1.00 | 15.11 |
| SMA/LTAN biasing | 3.00 | 1.00 | 3.00 |
| Collision avoidance (6 × 0.1 m/s) | 0.60 | 1.00 | 0.60 |
| Commissioning and calibration | 1.00 | 1.00 | 1.00 |
| Eccentricity control | 1.50 | 0.928 | 1.62 |
| End-of-life disposal 513 → 390 km perigee | 34.32 | 0.964 | 35.60 |
| Subtotal | 55.53 | | **56.93** |
| ECSS Phase-C margin 5 % | 2.78 | | 2.85 |
| Ops / dispersion reserve 10 % | 5.83 | | 5.98 |
| **Total required** | **64.14** | | **65.76** |

[CALC] The 64.1 m/s of the old baseline is met and exceeded; the budget grows by 1.6 m/s because of arc losses.

**Residual lifetime** after disposal is unchanged: the arcs reach the same 513 × 390 km orbit, 4.17 years at solar minimum and 1.46 years at mean activity [CALC with the S5 `ch05_lifetime` model; S5 quotes 4.18 / 1.46].

**Disposal reserve policy.** The old rule kept `prop.dv_remaining` (0x0B0C) ≥ 38 m/s from mid-mission. Propellant no longer limits; the scarce items are firing hours and cycles. New rule [ASSUMED]: from mid-mission keep 40 m/s of Δv (35.6 × 1.1 = 39.2, rounded up), 170 h of rated firing life and 500 firing cycles in reserve for disposal. The 500 cycles are below 1.1 × 459 = 505 disposal arcs; S5 records this as finding S5-DR-15 (raise the reserve to 505 starts, or accept a 9 % margin).

**Lower disposal perigee (option for the author).** S5 and `prop.yaml` record that a 360 km perigee meets the five-year rule even under the sustained F10.7 = 70 bound but "does not close" with the monopropellant. With iodine it closes: 42.81 m/s impulsive, 44.41 m/s tracked, 2.90 years residual at solar minimum [CALC]. It adds 8.8 m/s, about 113 arcs and about 7.5 days of campaign. This note keeps 390 km so that the disposal orbit, its lifetimes and the L2/L1 compliance text stay as they are.

---

## 5. Propellant, impulse, firing time and life

| Quantity | Value | Tag |
|---|---|---|
| Iodine for 65.76 m/s (rocket equation from 12.378 kg at 1165 s) | 71.0 g | CALC |
| Start-up losses, 848 firings × 12 mg | 10.2 g | CALC, PAPER |
| Unusable residual | 5 % of load | ASSUMED |
| Required load | (71.0 + 10.2) / 0.95 = 85.5 g | CALC |
| Loaded | 378 g (4.4 × required) | CALC |
| Capability, full load | 11 429 × ln(12.378 / 12.0) = 354 m/s | CALC |
| Capability after residual and start-up losses | 326.9 m/s (corrected from 328) | CALC |
| Total impulse used | 12.378 × 65.76 = 814 N s, 14.8 % of 5500 N s | CALC |
| Total firing time | 814 / 0.80 × 10⁻³ = 1.02 × 10⁶ s = 283 h, 18.8 % of the 1500 h rating | CALC |
| Neutraliser use | 283 h of 3600 h per filament (7.9 %) | CALC |
| Firing cycles (20 min arcs) | 65.76 / 0.0776 = 848 | CALC |
| Firing energy | 60 W × 283 h = 17.0 kWh | CALC |

Per manoeuvre (one 20 min arc per orbit unless stated):

| Manoeuvre | Δv (m/s) | Impulse (N s) | Firing (h) | Arcs | Days at one arc per orbit |
|---|---|---|---|---|---|
| Drag make-up, 2 years | 15.11 | 187 | 65.0 | 195 | 12.8 in total, spread over two years (about 2 arcs a week) |
| SMA/LTAN biasing | 3.00 | 37 | 12.9 | 39 | 2.5 |
| Collision avoidance, per event | 0.10 | 1.2 | 0.43 | 1.3 | one arc of 26 min |
| Commissioning and calibration | 1.00 | 12 | 4.3 | 13 | 0.8 |
| Eccentricity control | 1.62 | 20 | 6.9 | 21 | 1.4 |
| Disposal | 35.60 | 441 | 153.0 | 459 | 30.1 |

**What does not close on heritage.** 848 cycles is 7.8 times the 109 cycles of the published ground qualification, and 283 h is 2.4 times its 120 h. The rated life (1500 h) and the in-orbit demonstration (80–90 min firings) are both consistent with the need, but no published test covers 850 on–off cycles. Smallest fix: make a cycle-life test to 1.5 × 848 = 1272 cycles a requirement of the propulsion verification plan (S5 chapter 16) and ask the supplier for current life-test data; if it fails, lengthen arcs to the 21.5 min power limit (790 cycles) and shed the payload standby load during campaigns (about 24 min, 700 cycles).

---

## 6. Power

Old module: 2.98 W orbit-average during the manoeuvre profile [CFG, `sim/tools/power_budget.py`]. New module, per arc [ASSUMED loads, CALC energy]:

| Phase | Power | Duration | Energy |
|---|---|---|---|
| Reservoir warm-up heater (TCS thruster circuit) | 20 W | 12 min | 4.0 Wh |
| Ignition (neutraliser filament, RF start, no thrust) | 35 W | 60 s | 0.58 Wh |
| Firing, N1 | 60 W | 20 min | 20.0 Wh |
| PPU housekeeping while the line is on | 2 W | 45 min | 1.5 Wh |
| AOCS hold during firing above NOMINAL (12 W against 9 W) | 3 W | 20 min | 1.0 Wh |
| **Per orbit** | | | **27.1 Wh** |

Orbit-average propulsion load 27.1 Wh / 1.575 h = 17.2 W [CALC]. With the manoeuvre-profile base load of 22.8 W and the end-of-life worst-β generation of 45.1 W [CFG], the load is 40.0 W and the ratio 1.13, above the 1.10 the power tool requires [CALC]. The longest arc at 1.10 is 21.5 min.

Firing in sunlight: daylight generation averages about 45.1 / 0.644 = 70 W; the firing load is 22.8 + 60 + 2 + 3 = 87.8 W, so the battery supplies about 17.8 W for 20 min (5.9 Wh); eclipse then takes 12.8 Wh. Worst depth of discharge per orbit about 19 % of the 100 Wh battery [CALC]. A 20 min arc in eclipse would draw 29 Wh from the battery; `allow_eclipse_burn` stays false and the SoC interlock stays at 45 %.

The warm-up, ignition and arc together take 33 min, inside the 61 min sunlit arc. The `prop` EPS line now carries up to 80 W (heater and firing together): its fallback rating in `simulation.yaml` and its overcurrent trip must rise (§9.1).

Simulator measurement after the change: see §11.

---

## 7. Thermal

Lumped estimate [ASSUMED node values, CALC result]: reservoir node (iodine 0.378 kg × 145 J/(kg K) plus matrix, tank and heater block) C = 200 J/K, linked to the module at G = 0.057 W/K. With 20 W from 15 °C, the reservoir reaches 80 °C in 719 s (12.0 min), inside the paper's 10–20 min. Holding 90 °C costs G × 70 K ≈ 4.0 W. During firing the discharge back-heats the reservoir; the paper reports less than 1 W of extra heater power in steady state, so the simulator adds 3.5 W to the reservoir node while firing.

Iodine vapour pressure from a Clausius–Clapeyron fit through 0.0413 kPa at 25 °C and 12.07 kPa at the 113.7 °C triple point [CALC]: 0.03 kPa at 20 °C, 0.28 kPa at 50 °C, 1.95 kPa at 80 °C, 3.47 kPa at 90 °C, 5.99 kPa at 100 °C, matching the paper's 2–6 kPa; 10.0 kPa at the 110 °C limit and 12.1 kPa at the melting point. The arm interlock uses 80 °C (≈ 2 kPa, enough flow for N1) and the over-temperature limit 110 °C, below the melting point.

Module heat while firing: 60 W less about 16 W of beam power (0.8 mN × 40 km/s / 2) less 3.5 W into the reservoir leaves about 40 W in the module [CALC]. The old thermal network links the module node to the structure at 0.4 W/K and to the −X panel at 0.3 W/K. At 0.7 W/K a 20 min arc raises the module by roughly 45 K, which can take it past the unit's +50 °C operating limit. Smallest fix: a doubler from the thruster flange to the −X panel, raising that link to 0.6 W/K (1.0 W/K in total), and a module red limit of 50 °C with an abort. The simulator network carries this (§9.1); §11 gives the result.

---

## 8. Integration, operations and FDIR

### 8.1 Plume, contamination and grid erosion

- Beam half-angle 10–15° [PAPER] along −X from the −X face. A 209 mm wing panel turned edge-on by the array drive reaches about 55 mm beyond the −X face; there the 15° cone has grown by 15 mm beyond the grid radius (about 15 mm for a 30 mm grid [ASSUMED]), against wing inner edges at |y| = 113 mm: no direct impingement [CALC, eps.yaml geometry]. Charge-exchange ions and neutral iodine can still reach the wings and the −X radiator.
- Iodine is corrosive and condenses on cold surfaces. Silver interconnects of solar cells, bare aluminium and some coatings are at risk. Requirement for the books: no cold optical surface in view of the exit plane; the −Z imager aperture is 90° away and shadowed by the body.
- About 12 mg leaves as neutral vapour on each start [PAPER], and any hot reservoir without a discharge leaks vapour at a rate set by its temperature. Operations therefore switch the reservoir heater off at the end of each arc.
- Grid erosion sets the 1500 h rating; EOSAT-1 uses 19 % of it. Flakes can short the grids; the simulator models a grid short (§9.1) cleared by a restart attempt.
- EMC: an RF discharge at a few MHz and 800–1300 V on the grids (the paper's range; corrected 2026-12-04 from 900–1300 V). S8 should check the S-band and UHF receivers against the unit's emission data before the books claim compatibility.

### 8.2 Attitude

Thrust 0.80 mN with the old 5 mm offset gives 4.0 µN m [CALC] (old: 1.65 mN m). Over a 20 min arc that stores 4.8 mN m s, 16 % of one 30 mN m s wheel [CFG]; the magnetorquers dump it between arcs. Thrust-vector accuracy: not published [ASSUMED 1° (3σ), S5 X4; the earlier "< 1° [DS]" was not found in the datasheet]. The thrust axis stays +X, so retrograde arcs keep the 180° yaw; the solar array drive still turns about the orbit normal, so generation is unchanged in that attitude.

### 8.3 Operational concept

One arc per orbit, centred on the target point in sunlight:

1. Power the `prop` line (PPU housekeeping, 2 W).
2. `HEATER_THRUSTER on` (reservoir warm-up, 20 W, about 12 min to 80 °C; auto mode holds 85–95 °C).
3. `PROP_SET_BURN` (Δv and direction; the planner default becomes 0.078 m/s, one 20 min arc), then `PROP_ARM` within 300 s; the interlocks check reservoir temperature, propellant, neutraliser, AOCS mode and error, SoC, phase and eclipse.
4. `PROP_EXECUTE`: 60 s ignition (neutraliser filament, RF discharge, grid high voltage), then thrust; the closed-loop Δv cut-off or the timer ends the arc. A watchdog (default 1800 s) aborts an over-long firing.
5. `HEATER_THRUSTER off`, line off after the module cools, or keep the line on for the next arc.

Campaigns: disposal about 460 arcs on consecutive orbits (about 30 days, with ground contact checks once a day and a planner template per day); drag make-up about two arcs a week; collision avoidance one arc, committed at least one orbit before TCA (0.1 m/s gives about 1.7 km of along-track separation one orbit after the burn).

### 8.4 FDIR

| Old | New |
|---|---|
| Arm interlock catbed ≥ 180 °C (bit 0) | reservoir ≥ 80 °C (bit 0) |
| Tank 6–24 bar (bit 1) | reservoir ≤ 110 °C (bit 1) |
| Propellant ≥ 5 g (bit 2) | iodine ≥ 19 g (the 5 % residual) (bit 2) |
| A latch branch open (bit 8) | a healthy neutraliser selected (bit 8) |
| Abort: P < 4 bar (reason 2) | reservoir < 75 °C, flow too low to hold the discharge (reason 2) |
| Abort: catbed > 350 °C (reason 3) | reservoir > 110 °C (reason 3) |
| Abort: latch valves closed (reason 8) | beam fault: grid short, neutraliser failure or ignition failure (reason 8) |
| Watchdog 300 s | 1800 s |
| S12 monitor on tank pressure 0x0B01 | retired; S12 on reservoir temperature 0x0B04 and iodine loss rate 0x0B16 |
| S19 `prop_isolate_on_leak` (close both latch valves) | retired with the valves; replaced by `prop_safe_on_iodine_loss` (reservoir heater off, propulsion inhibit set) |
| Failure "latch valve stuck open" | "neutraliser failed" (A or B) |
| Failure "tank overpressure" | "grid short" |
| Failures "leak", "thrust degraded" | kept: iodine loss, and thrust loss from grid erosion or low mass utilisation |
| Load-shed order: prop last | unchanged; firing at 60 W makes the line the largest switchable load, so a shed mid-arc is now a realistic abort case |

---

## 9. Simulator, configuration and tool changes

### 9.1 Simulator telemetry and commands

Parameter IDs are kept where the meaning carries over.

| ID | Old | New |
|---|---|---|
| 0x0B00 | state SAFED/ARMED/FIRING/INHIBIT (0–3) | same, plus 4 = IGNITION |
| 0x0B01 | tank pressure, bar | **retired** |
| 0x0B02, 0x0B03 | propellant g, % | iodine g, % |
| 0x0B04 | tank temperature (a static 15 °C) | iodine reservoir temperature, °C (mirror of `tcs.temp_thruster` 0x0409) |
| 0x0B05 | catbed temperature | **retired** |
| 0x0B06–0x0B08 | latch A, latch B, flow-control valve | **retired** |
| 0x0B09, 0x0B0A | thrust estimate, Isp estimate | same (mN, s) |
| 0x0B0B–0x0B15 | Δv, burn, counters, abort reason, inhibit mask | same IDs; reason and bit meanings per §8.4 |
| 0x0B16 | leak rate, mg/s | iodine lost outside firing, mg/s (hot-reservoir vapour plus any injected loss) |
| 0x0B17–0x0B1B | offset torque, mass, epoch version, SMA, power draw | same |
| 0x0B1C | new | reservoir vapour pressure, kPa |
| 0x0B1D | new | selected neutraliser (0 = A, 1 = B) |
| 0x0B1E, 0x0B1F | new | neutraliser A, B state (0 off, 1 emitting, 2 failed) |
| 0x0B20 | new | beam current, mA |
| 0x0B21 | new | grid voltage, V |

`tcs.temp_thruster` (0x0409) becomes the iodine reservoir temperature; the `thruster` heater circuit becomes the 20 W reservoir heater with an 85/95 °C thermostat. Commands keep their function IDs: `PROP_ISO_OPEN` (113) becomes `PROP_NEUT_SELECT` (u8: 0 = A, 1 = B); `PROP_ISO_CLOSE` (114) becomes `PROP_SET_THRUST_MODE` (u8: 0 = N1 0.8 mN at 60 W, 1 = LOW 0.35 mN at 50 W); `PROP_SET_LIMITS` keeps four f32 fields, renamed attitude error, reservoir minimum, reservoir maximum and watchdog. `PROP_SET_BURN` caps Δv at 0.5 m/s per command. Events 0x0806–0x080A are renamed reservoir cold, reservoir hot, ignition failed, grid short and neutraliser fault; 0x0813 PROP_BEAM_ON is new.

### 9.2 Tools

- `tools/c2o_core` `eosat1.prop` reads the new `prop.yaml` keys (thrust, Isp, firing power, iodine mass); every tool reading the old blowdown keys through it changes with it.
- `tools/dvbud`: the EOSAT-1 examples move to a constant-thrust electric system with arc losses; the blowdown machinery stays as teaching code with its own generic example.
- `tools/launch_if`, `tools/se_trace`, `tools/adcsbud`, `tools/compliance`, `tools/mfg`: examples that encode the old propellant, tank or thrust.
- `tools/gnc_lab`: the semi-major-axis plan takes `max_burn` and becomes a train of arcs; its hand-off case runs in `dvbud` on the electric system (§11.4).

---

## 10. Book and course changes

The passage index `EOSAT1_IODINE_PASSAGES.md` lists every matching line with a tag: **B** carries an old baseline number or a retired item and must change; **E** names EOSAT-1 with a propulsion term and must be read; **T** is general teaching and may stay. The counts below are B/E/T lines.

**Design-baseline statements (must change):**

- **S5** (B 562, E 37, T 137). Chapter 9 §9.3.2 (disposal as six finite burns), §9.6 (constraints: preheat, interlocks, planner default 0.85 m/s); chapter 10 §10.1.2 (blowdown capability), §10.5.3 (S5-DR-08 unusable propellant), §10.6 (budget line by line); chapter 11 §11.6 (CAM capability: a 4 s burn becomes a 26 min arc with a commit point one orbit ahead); chapter 12 §12.4.1 and §12.7 (blowdown thrust and Isp "EOSAT-1's numbers"); chapter 13 §13.6 entire (EOSAT-1's blowdown module, tank, diaphragm X8, interfaces, trade §13.6.4); chapter 14 §14.8 (the FEEP what-if becomes the baseline description; recommend rewriting it as "EOSAT-1's iodine ion thruster" with the arithmetic of §3–§7 here, and keeping FEEP as the comparison); chapter 15 §15.3, §15.5 (pressurant passivation becomes reservoir passivation: heater off, PPU off, residual iodine left solid), §15.7; chapter 16 §16.2 (pressurised hardware no longer applies to EOSAT-1), §16.3.2 (catbed life becomes grid and cycle life, with the 1270-cycle test of §5), §16.4 (inhibits), §16.7 (verification plan); appendix D tables D.4–D.6 (old → new from §1, §4, §5 of this note); appendix F findings S5-DR-08, -10, -11, -13, -14 (re-scope or close). `analysis/` scripts `ch09_common.py` (blowdown state from `prop.yaml`), `ch10_budget.py`, `ch12_rocket_eq.py`, `ch13_blowdown.py`, `ch13_interfaces.py`, `ch15_disposal.py`, `ch16_pressure_levels.py` read the retired keys and fail until retargeted. NUMBERS, EOSAT1_EXTENSIONS (X4, X6, X8), CHANGES, PLAN.
- **S5 chemical-propulsion teaching may stay.** Chapter 13 §13.1–§13.5 (architectures, feed systems, monopropellants including LMP-103S and ASCENT) and chapter 12 nozzle theory stay as teaching. Each must stop calling the module "EOSAT-1's"; add one sentence that a liquid module with propellant management, its ADN or hydrazine propellant and its tank would be controlled goods in Canada (review §3.2), which is why EOSAT-1 flies iodine.
- **O1** (B 116): cards NOM-013 (catbed preheat → reservoir warm-up), NOM-004 (burn execution), NOM-014 (disposal: six burns → 30-day arc campaign, passivation), CTG-028 (propulsion anomaly: valves → neutraliser and grid faults), EMG-006, CTG-009, EMG-001/002, LEOP-004; chapters 2, 9, 16, 19 and the online appendix B TM/FDIR tables (EN and FR).
- **L2** (B 176): chapters 6 (design for disposal: Δv and the campaign), 7 (passivation: stored energy of a pressurised tank becomes zero; the residual is solid iodine and a discharged battery), 8 (re-entry casualty: Ti tank item retired), 9 (CAM), 15 and appendices; NUMBERS H-rows on pressurant energy.
- **D2** (B 152): chapters 2 (requirements and the Δv trace), 6, 7 (budgets and margins: the 64.1/66.9 margin story becomes a power-and-life margin story), 14 (operations and EOL), appendices; `analysis/ch02_*` read `prop.yaml:isp_*`.
- **V2** (B 118): procurement and launch hazards (propellant loading, pressure vessel, range safety) for a non-pressurised solid propellant; the launch-provider questionnaire.
- **V1** (B 64): propellant loading and pressurised-system tests become thruster functional tests in vacuum and iodine handling.
- **S2** (B 69): chapter 9 catbed heater case (figure `fig_S2_09_3_catbed.py`) becomes the reservoir heater case; chapters 5, 15; the thermal network node values.
- **S1** (B 60): chapter 12 accommodation (pressure ladder, CG migration figure) for a 1.2 kg unit without a pressure vessel.
- **D4** (B 43): chapter 8 safety (stored tank energy, inhibits figure), FMECA appendix.
- **L1** (B 30): chapters 8, 9, 12 (handled by the legal pass; listed for completeness).
- **S7** (B 28), **S4** (B 13, thrust-offset torque 1.65 mN m → 4.0 µN m), **D1** (B 14), **S3** (B 9, firing power and battery DoD), **D3** (B 2).

**Course material:** `design/docs` (B 144, including the course facilitator notes), `design/moodle` (B 3), `sim/configs/eosat1/worksheets` and `video` storyboards. SpaceCDF code and the parts library (`design/packages`) belong to the legal pass.

---

## 11. Results after the simulator change, and follow-ups

Tags as before; [SIM] is a value measured in the simulator after the change (commits 5cc6af0 to 19a658b), [TEST] a result of a test suite on 2026-12-04.

### 11.1 Values the simulator replaces

| Quantity | Phase-1 estimate (§) | After the change | Tag |
|---|---|---|---|
| Thrust, Isp, firing power (N1) | 0.80 mN, 1165 s, 60 W (§3) | unchanged; unit maxima 1.1 mN, 2400 s, 65 W | CFG |
| Reduced mode (LOW) | 0.35 mN, 50 W (§3) | unchanged, `PROP_SET_THRUST_MODE` | CFG |
| Reservoir back-heating while firing | 3.5 W (§7) | 5 % of firing power, 3.0 W | CFG |
| Module to −X panel conductance | 0.6 W/K with a doubler (§7) | 1.0 W/K; 0.3 W/K left the module at 56.8 °C | CFG, SIM |
| Module peak temperature in one arc | about 45 K rise without the doubler (§7) | 50.6 °C, at the +50 °C limit | SIM |
| Reservoir warm-up 15 to 80 °C | 12.0 min (§7) | 800 s (13.3 min) | SIM |
| Reservoir during firing | 90 °C hold (§7) | 90.7 to 96.2 °C; S12 warning band widened to 105 °C | SIM |
| Start-up loss per firing | 12 mg (§5) | 13.7 mg | SIM |
| Iodine lost while the reservoir cools after an arc | not estimated | 114.6 mg per arc | SIM |
| Iodine per 20 min arc, all causes | 84 mg firing + 12 mg start (§5) | 213 mg | SIM |
| Unusable residual | 5 % of load, 19 g (§5) | 19 g, `residual_propellant_kg`; arm interlock `prop_min_g` 19 | CFG |
| Capability above the residual, fresh load | 336.3 m/s above the residual; 326.9 m/s after start-up losses (§5) | 336.6 m/s at constant Isp (telemetry 0x0B0C at load) | SIM |
| Orbit-average generation and load, arc profile | 45.1 W, 40.0 W, ratio 1.13 (§6) | 45.1 W, 39.2 W, ratio 1.15, minimum SoC 84.3 % | SIM (`sim/tools/power_budget.py`) |
| `prop` EPS line rating and trip | up to 80 W (§6) | 82 W, 4.0 A | CFG |
| Arc geometry | 20 min = 0.0776 m/s, 76.2° (§3) | unchanged; the simulator applies the impulse in segments of at most 300 s along the velocity vector | SIM |

### 11.2 Do the budgets close

- **Δv.** 65.76 m/s required (§4) against 336.6 m/s usable at constant Isp. Closes.
- **Iodine.** The hot-reservoir loss is the largest correction to phase 1. At 213 mg per arc, 848 arcs use 181 g; with the 19 g residual the mission needs 200 g of the 378 g loaded, a factor of 1.9 where §5 gave 4.4. Closes. The cool-down loss is a property of the simulator's model (loss proportional to vapour pressure through an open orifice whenever the reservoir is hot) [ASSUMED]; the published unit lets iodine re-solidify in the feed path when the heater is off [PAPER], so the flight figure should be lower. Two consequences are kept in the procedures: NOM-013 and the planner switch the reservoir heater off at the end of every arc, and S19 rule 8003 does the same on board.
- **Power.** Ratio 1.15 against the 1.10 the tool requires. Closes for one 20 min arc per orbit in sunlight on the manoeuvre load profile of `sim/tools/power_budget.py`.
- **Total impulse and firing time.** 814 N s (14.8 % of 5500 N s) and 283 h (18.8 % of 1500 h). Close.
- **Cycles.** 848 firings against 109 qualified. Open, with the 1272-cycle life test of §5 as the fix.

### 11.3 Open items for the design

1. Cycle life (§5): 848 arcs against 109 published cycles.
2. Module temperature: 50.6 °C peak against a +50 °C limit with the doubler [SIM]. Smallest fix: 18 min arcs in the hot season (a lower peak in proportion to the firing heat, 940 arcs) or a second doubler path to the structure.
3. Packaging: the unit is 113 mm along its thrust axis in a bus 100 mm deep in X [DS]. The former module had the same protrusion. The thruster must sit in the launcher's "tuna can" volume or the X envelope needs a waiver (V2 chapter 4).
4. PDM and harness: one 24 AWG pair cannot carry the 82 W line (3.14 A, 265 mV drop against 240 mV, above the 200 °C derated rating); the PFM harness case runs three paralleled pairs and passes [TEST, `tools/harness`]. With every line on, the PDM input is 5.95 A, 1.19 of the J1 rating against the 0.75 derating limit [TEST, `tools/pcb`]; a flight rule that excludes imaging and the high-rate transmitter during arcs or a larger input connector closes it (D4 chapters 9, 10, 13).
5. Collision avoidance: a 0.1 m/s manoeuvre is a 26 min arc, so the commit point moves about one orbit earlier than for the 4 s burn (S5 §11.6, L1 §12 D8 text).
6. S4-DR-05 (thrust-offset torque against wheel authority) no longer applies: 4.0 µN m and 4.8 mN m s per arc.
7. **V1-DR-19**, bake-out and TVAC. The launch provider's 70 °C bake and its 60 °C alternative are 20 K and 10 K above the unit's +50 °C operating maximum, and the listing gives no storage limit. With the feed path open to vacuum, the simulator's open-orifice law gives up to 0.24 g of iodine over the 60 °C bake and 11 mg/h at the hot TVAC plateau; both are upper bounds, since the published unit re-solidifies iodine in its feed path when unheated. Recommendation (V1): bake the bus without the thruster, and fit the unit after the system bake, until the supplier states a non-operating range and iodine retention when unheated.
8. **S2-DR-16**, as re-scoped on 4 December 2026. The total heater power limits on 0x0411 predate the 20 W reservoir heater. A routine warm-up with the battery heater on draws 28 W, above the onboard S12 limit of 24.5 W and red on the ground (yellow 12.5 W, red 14 W); the installed total is 32 W. S2 proposes S12 high 33 W, ground yellow 30 W and red 32.5 W, or inhibiting the battery and reservoir heaters together.
9. **D2-DR-20**. ECR-006 changed SR-DV-001 to 65.76 m/s and left its two children unchanged: SSR-PROP-001 (load ≥ 0.400 kg) fails against 0.378 kg although that load gives 354.3 m/s, and SSR-PROP-002 (Isp ≥ 196 s at end-of-life tank pressure) names a tank the iodine unit lacks. Neither constrains starts (848) or firing hours (283 h). The texts need the author's rewrite; D2 offers a re-derived load and specific impulse with start and firing-hour children verified by the 1272-cycle life test.

**For the simulator owner.** These are in `sim/configs/eosat1/` or follow from it, and were left because the books do not own them:

- `telemetry/parameters.yaml` still describes `eps.pl_prop` (0x014A) as "catbed heater + valve drivers" and `tcs.htr_duty_thruster` (0x0410) as the duty of a "12 W catbed heater".
- `procedures/procedure_index.yaml` still gives NOM-014 the role "six retrograde burns"; the disposal is about 460 arcs (§4, §8.3).
- `procedures/nominal/eol_passivation.md` (and its French copy) still enters from the NOM-014 end state "propellant depleted"; disposal no longer depletes the propellant, since the mission needs 200 g of the 378 g loaded (§11.2).
- O1's regenerated number log gives the nominal worst-β load as 22.8 W against the 22.9 W in O1's text (Chapters 1, 2, 8, 16 and 17). The cause was not traced and may not be propulsion.
- `prop.yaml` comments still carry 328 m/s and "900-1300 V" (§12).

### 11.4 Tools

Every tool under `tools/` was searched for the retired keys and run one suite at a time [TEST]. A case that reproduces a printed book number keeps the former value explicitly and names its source; no case reads a key that is gone.

| Tool | What changed | Tests |
|---|---|---|
| `c2o_core` | `PropSpec` on the new keys; `isp_bol_s`, `isp_eol_s`, `thrust_bol_n` kept as read-only aliases of the constant values | 158 passed |
| `dvbud` | `ElectricSystem` (constant thrust and Isp, arc losses); EOSAT-1 examples on iodine; S5 cases as `s5_former_monoprop_*.yaml` with inline values; the blow-down case runner accepts the electric system | 144 passed |
| `gnc_lab` | `max_burn` in the manoeuvre block: +1 km of mean semi-major axis is 0.603 m/s in 8 arcs of 0.075 m/s; hand-off runs in `dvbud` at about 19.5 min and 0.08 g per arc | 49 passed |
| `adcsbud` | thrust disturbance from the iodine arc; S4 chapter 4 rows in `s4_former_monoprop_actuators.yaml` | 68 passed |
| `dependability` | FMECA rows PROP-01, PROP-02 for the reservoir, neutralisers and grids | 155 passed |
| `fsw_kit` | arc counts 459, 472, 156 | 57 passed |
| `harness` | live line 82 W, 4.0 A (three 24 AWG pairs, 73 conductors); S3 Table 10.2 and D4 Table 13.4 cases freeze the 14 W line with the new `line_overrides` key | 67 passed |
| `pcb` | PDM power-tree case keeps the 14 W line D4 prints and records the J1 open item | 72 passed |
| `launch_if` | V2 chapter 4 and 5 cases hold the former 0.400 kg load as an extension (wet 12.40 kg); the CDS and launch-provider fit cases read 12.378 kg | 50 passed |
| `se_trace` | D2 cases read the former Isp, load and node capacitance from `examples/eosat1/d2_former_prop.yaml`; five tests that execute D2 scripts are expected failures until D2 is revised | 65 passed, 2 skipped, 5 expected failures |
| `review_pack` | loads the `se_trace` budgets with the same overlay; two tests that execute D2's `00_baseline_check.py` are expected failures | 52 passed, 2 expected failures |
| `thermnet` | S2 cases, benchmarks and tests read `examples/eosat1/networks/s2_tcs_network.yaml`, the network S2 prints; `network: eosat1` reads the live file | 71 passed |
| `struct` | S1 cases carry the 0.400 kg load explicitly | 68 passed |
| `compliance` | example wording | 61 passed |
| `ait_kit`, `fe_bridge`, `fpga_flow`, `fsw_sil`, `mfg`, `mmod`, `optpay`, `orbenv`, `powerbal`, `radenv`, `sclink`, `testlevels` | no change needed | 44, 46, 90, 43, 73, 110, 71, 59, 57, 148, 45, 96 passed |
| `c2o_web` | another agent's folder, not edited; run to confirm the changed examples still load | 244 passed |

Left for the book pass in the tools: `tools/mfg/examples/eosat1/eosat1_parts.yaml` still lists the D2 X-06 "1U green-monopropellant module" (EO1-1710-001) with its cost basis; `tools/fe_bridge` keeps S1's E-10 module mass as an extension.

Follow-ups for `gnc_lab` beyond what was done: its finite-burn work is still impulsive at the arc midpoint (the arc efficiency of §3.5 is applied by `dvbud`, so a plan sized in `gnc_lab` under-delivers by 3.6 % on semi-major axis unless the hand-off is run); the attitude simulations do not yet hold the yaw-flipped firing attitude for 20 min with the 4.0 µN m offset torque; the orbit-determination cases do not model the thrust acceleration during arcs.

The acceleration during an arc is 0.80 mN / 12.378 kg = 6.5 × 10⁻⁵ m/s² [CALC], about 270 times the mean drag acceleration implied by the 15.1 m/s two-year make-up (2.4 × 10⁻⁷ m/s²), so an orbit determination that spans an arc needs it as a modelled force.

### 11.5 Simulator tests

Affected suites only, never the whole suite [TEST]: `test_prop_basic` 39 passed; `test_prop_engine` 15 passed; failure specifications, failure injection, missing-argument refusal and derived parameters 447 passed; MCS content and displays 358 passed; procedure audit, ruling cards and activity function ids 82 passed; fly-a-plan and planner 62 passed; propulsion acceptance 7 passed. The classic MCS page hash was re-pinned after the propulsion page edit.

### 11.6 Book analysis scripts that read retired keys

These scripts read `prop.yaml` keys that no longer exist and stop with a `KeyError` or `ConfigKeyError` until retargeted (keys in brackets). The simulator schema forbids undeclared keys, so the keys were not kept as dead entries.

- **D2**: `00_baseline_check.py` (isp_bol_s); `ch02_dv_trace.py` (isp_bol_s, isp_eol_s); `ch02_requirements_metrics.py` (isp_bol_s, isp_eol_s); `ch03_tailoring.py` (propellant_density_kg_m3, tank_p_min_bar, tank_pressure_bol_bar, tank_pressure_eol_bar, tank_volume_cm3); `ch05_interfaces.py` (thrust_bol_n); `ch07_margins.py` (isp_bol_s, isp_eol_s); `ch12_readiness.py` (isp_bol_s, isp_eol_s); `ch13_verification.py` (isp_bol_s, isp_eol_s)
- **D4**: `00_baseline_check.py` (propellant_density_kg_m3, tank_pressure_bol_bar, tank_pressure_eol_bar, tank_volume_cm3); `ch08_safety.py` (propellant_density_kg_m3, tank_pressure_bol_bar, tank_pressure_eol_bar, tank_volume_cm3)
- **L2**: `00_baseline_check.py` (isp_bol_s, isp_eol_s); `appA_datasheet.py` (isp_bol_s, isp_eol_s, tank_pressure_bol_bar, tank_pressure_eol_bar, tank_volume_cm3, thrust_bol_n); `ch01_datasheet.py` (isp_bol_s, isp_eol_s, tank_pressure_bol_bar, tank_pressure_eol_bar, tank_volume_cm3); `ch06_disposal_trade.py` (isp_bol_s, isp_eol_s, tank_pressure_bol_bar, tank_pressure_eol_bar, thrust_bol_n); `ch07_passivation.py` (isp_bol_s, isp_eol_s, propellant_density_kg_m3, tank_pressure_bol_bar, tank_pressure_eol_bar, tank_volume_cm3); `ch08_demise_screen.py` (tank_volume_cm3); `ch09_collision.py` (tank_pressure_bol_bar, tank_pressure_eol_bar, thrust_bol_n)
- **S1**: `ch12_mass_properties.py` (tank_pressure_bol_bar, tank_pressure_eol_bar, thrust_bol_n); `ch12_tank.py` (propellant_density_kg_m3, tank_pressure_bol_bar, tank_volume_cm3)
- **S3**: `ch10_trip_levels.py` (catbed_heater_w, valve_power_w)
- **S4**: `ch04_disturbances.py` (thrust_bol_n)
- **S5**: `00_baseline_check.py` (isp_bol_s, isp_eol_s, propellant_density_kg_m3, tank_pressure_bol_bar, tank_pressure_eol_bar, tank_volume_cm3, thrust_bol_n); `ch01_baseline.py` (isp_bol_s, isp_eol_s, propellant_density_kg_m3, tank_pressure_bol_bar, tank_pressure_eol_bar, tank_volume_cm3, thrust_bol_n); `ch09_common.py` (isp_bol_s, isp_eol_s, propellant_density_kg_m3, tank_pressure_bol_bar, tank_pressure_eol_bar, tank_volume_cm3, thrust_bol_n); `ch09_execution_error.py` (thrust_bol_n); `ch09_finite_burn.py` (isp_bol_s, thrust_bol_n); `ch09_impulsive.py` (catbed_heater_w, isp_bol_s, isp_eol_s, tank_pressure_bol_bar, tank_pressure_eol_bar, thrust_bol_n); `ch10_budget.py` (isp_bol_s, isp_eol_s, propellant_density_kg_m3, tank_volume_cm3); `ch11_cam_sizing.py` (tank_pressure_bol_bar, tank_pressure_eol_bar, thrust_bol_n); `ch11_problems.py` (thrust_bol_n); `ch12_nozzle.py` (isp_bol_s, isp_eol_s, tank_pressure_bol_bar, tank_pressure_eol_bar, thrust_bol_n); `ch12_problems.py` (isp_bol_s, isp_eol_s); `ch12_rocket_eq.py` (isp_bol_s, isp_eol_s, propellant_density_kg_m3); `ch13_blowdown.py` (propellant_density_kg_m3, tank_p_max_bar, tank_pressure_bol_bar, tank_volume_cm3, thrust_bol_n); `ch13_interfaces.py` (catbed_heater_w, tank_pressure_bol_bar, tank_pressure_eol_bar, thrust_bol_n, valve_power_w); `ch15_disposal.py` (tank_pressure_eol_bar, tank_volume_cm3); `ch16_pressure_levels.py` (propellant_density_kg_m3, tank_pressure_bol_bar, tank_volume_cm3); `ch16_verification_matrix.py` (catbed_heater_w, isp_bol_s, isp_eol_s, tank_pressure_bol_bar, tank_volume_cm3, thrust_bol_n, valve_power_w)
- **V2**: `00_baseline_check.py` (propellant_density_kg_m3, tank_pressure_bol_bar, tank_volume_cm3); `appD_validation.py` (tank_pressure_eol_bar); `ch02_users_guide.py` (propellant_density_kg_m3, tank_pressure_bol_bar, tank_volume_cm3); `ch05_icd.py` (tank_pressure_bol_bar, tank_volume_cm3); `ch09_pressure.py` (isp_bol_s, isp_eol_s, propellant_density_kg_m3, tank_p_max_bar, tank_p_min_bar, tank_pressure_bol_bar, tank_pressure_eol_bar, tank_volume_cm3, thrust_bol_n)

Scripts that still run but now compute from the iodine values, so their printed book numbers no longer reproduce: D4 `ch13_harness.py` (`line_power_w.prop` 82 W, trip 4.0 A: Table 13.4 prop row becomes 3.142 A, ratios 1.37 and 1.27); S1 `ch05_common.py` (wet mass 12.378 kg); D2 `ch14_operations_eol.py` (remaining Δv at the end-of-life review); every V2, V1, L1, L2, D3 and P2 script that reads `propellant_mass_kg` (0.378 kg) or the `tcs.yaml` propulsion nodes; S2 `ch06_network.py` and the heater scripts (prop node 600 J/K, reservoir 200 J/K, links 1.0 and 0.057 W/K, heater 20 W at 85/95 °C).

### 11.7 L1 passages outside chapter 8 that still carry the former propulsion

Chapter 8 already quotes this note (0.80 mN, 1165 s, 60 W; unit maxima 1.1 mN, 2400 s, 65 W), and those numbers did not change in phase 2. Line numbers are those of `books/L1-space-law-licensing-export/chapters/` on 2026-12-04.

| Chapter, line | Text now | Becomes |
|---|---|---|
| 1, lines 126 and 364 | general propulsion rule (D15, D16) | no change needed; no EOSAT-1 number |
| 5, line 285 (Table, item 5.1.6) | "collision-avoidance capability (thruster, 0.33 N)" | iodine ion thruster, 0.80 mN; a 0.1 m/s avoidance manoeuvre is a 26 min arc |
| 5, line 345 (answer 5.6) | disposal "costs 34.32 m/s" | 34.32 m/s impulsive, 35.60 m/s flown as arcs (38.06 m/s with the fixed-attitude allowance) |
| 9, line 262 (payload description) | "wet mass 12.40 kg ... hazardous materials (LMP-103S/ADN propellant, Li-ion battery), pressure vessel (22.0 bar tank)" | wet mass 12.378 kg; hazardous materials: 0.378 kg solid iodine, Li-ion battery; no pressure vessel (reservoir vapour 6.0 kPa at 100 °C, 10.0 kPa at the 110 °C limit) |
| 9, line 284 | "12.40 kg (`prop.yaml`: 12.0 kg dry plus 0.400 kg propellant)" | 12.378 kg (12.0 kg dry plus 0.378 kg iodine) |
| 9, line 285 | "single-thruster propulsion with 66.9 m/s capability" | single thruster with two neutralisers, 336.6 m/s usable |
| 9, lines 321 and 344 | "12.40 kg ... 6.9 % of the limit (ratio 0.0689)" | 12.378 kg, 6.9 % (ratio 0.0688) |
| 9, line 354 | "35.31 m/s ... The 0.99 m/s increase" against the 2.8 m/s margin | same impulsive figures; the margin sentence changes, since capability is no longer the constraint (cycles and campaign time are) |
| 10, lines 155, 214, 216 | fragment list from `ch12_debris.py` D8 | remove the propellant tank from the fragment list; the iodine unit has no titanium or pressurised part |
| 12, line 83 (D16 row) | "Single thruster, two feed branches" | single thruster, two neutraliser filaments |
| 12, line 96 | "one thruster" discussion of D16 | still one thruster; wording on feed branches goes |
| 12, line 125 (item f) | "Propellant residue below 5 g (NOM-014 interlock), LMP-103S/ADN class" | iodine residue of about 19 g, solid at spacecraft temperature, sublimes on re-entry |
| 12, line 197 (inputs of WE 12.1) | "propellant 0.400 kg, Isp 220 s at beginning of life" | iodine 0.378 kg, Isp 1165 s |
| 12, line 215 | "Disposal propellant at Isp 205 / 196 s: 0.207 / 0.217 kg; 0.211 kg (blowdown-integrated)" | 38 g at 1165 s for 35.60 m/s, about 98 g with start and cool-down losses over 459 arcs |
| 12, line 224 | "34.32 m/s, a little over half of the 66.9 m/s capability" | 35.60 m/s as 459 arcs over about 30 days, about a tenth of the capability |
| 12, lines 251, 254, 256 (Table 12.5 and text) | "Thruster, valve, catalyst bed ... 0.96"; "two latch-valve branches, one thruster" | thruster, power unit and neutralisers (two filaments in parallel); the 0.96 needs a new basis, and the campaign length (30 days of arcs) enters the attitude and power blocks |
| 12, line 283 (D8 evidence) | avoidance capability from the configuration | add the 26 min arc and the earlier commit point |
| 12, line 398 (problem 8) | "after 30 m/s because the catalyst-bed heater fails" | because both neutraliser filaments fail |
| 12, line 402 (answer 1) | "propellant 0.223 kg against 0.217 kg at Isp 196 s, 6 g more ... 2.8 m/s margin" | about 1.1 g more iodine; 13 more arcs |
| 12, line 404 (answer 3) | planning lead time "(catalyst-bed ...)" | reservoir warm-up of about 13 min and a 26 min arc |
| 12, line 405 (answer 4) | two thrusters | unchanged arithmetic; the block name changes |
| 13, line 23 | flight rule example on minimum propellant | residual 19 g of iodine (`prop_min_g`) |
| 13, line 206 | "NOM-014 flies the six burns" | NOM-014 flies about 460 arcs over about 30 days |
| 13, line 208 | "passivation state of the battery, wheels and pressurant" | battery, wheels and iodine reservoir (heater off, power unit off) |

The whole-repository index of book and course lines is `EOSAT1_IODINE_PASSAGES.md`; §10 lists the passages by book.

## 12. Corrections of 4 December 2026

Checks made while revising the books (S5, L1, L2) disagreed with this note in seven places, corrected above: capability after start-up losses 326.9 m/s (ve·ln((m0 − 848 × 12 mg)/(m_dry + residual))), not 328; sunlit arc 232°, not 229°; reservoir vapour pressure 10.0 kPa at the 110 °C limit (6 kPa is the 100 °C value); grid voltage 800–1300 V per the paper, not 900–1300 V; life test 1.5 × 848 = 1272 cycles; thrust-vector accuracy not published, so 1° (3σ) is an assumption; the 500-start reserve is below the 505 that 1.1 × 459 arcs needs (S5-DR-15). `prop.yaml` comments still carry 328 m/s and "900-1300 V"; they are simulator configuration and were left for its owner.
