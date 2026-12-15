# S2 — EOSAT-1 extensions

Values this volume needs that `sim/configs/eosat1/` does not define. Each is defined once here, marked
`[EXTENSION]` where first used in a chapter, and kept consistent with the configuration. None changes a
configured value. Status: **proposed** (pass 0, 2026-12-01), for the editor to reconcile across volumes.

The EOSAT-1 thermal design itself is already rich: a 16-node network with sourced coatings, masses and calibrated
conductances (`subsystems/tcs.yaml network:`), three heaters, an FPA cooler model and a hot/cold environment pair
(`docs/plan_2026-11/THERMAL_MODEL.md`). What is missing is the layer a thermal engineer adds around a model:
allowable temperatures, uncertainty and margin policy, end-of-life properties, sourced design environments, sensors
and a test campaign.

---

## X1 — Allowable flight temperatures (AFT) per unit

**Proposed values**

| Unit (network node) | Operating AFT (°C) | Non-operating AFT (°C) | Source |
|---|---|---|---|
| Battery, GomSpace BPX 100 Wh (`battery`) | charge 0 … +45; discharge −20 … +60 | not published: use discharge range | BPX datasheet DS 1076870 rev 1.1.0 |
| OBC, iOBC class (`obc`) | −25 … +65 | not published: use operating range | ISIS iOBC brochure |
| Imager, Simera TriScape100 (`payload`) | −10 … +50 | −25 … +65 (survivable) | TriScape100 datasheet |
| S-band transceiver (`ttc`) | TBD | TBD | datasheet range not yet verified |
| AOCS units (`aocs`) | TBD | TBD | not yet sourced |
| Deployable wings (`wing_py`, `wing_my`) | TBD | TBD | EnduroSat page publishes none |
| Catalyst bed (`thruster`) | per `tcs.yaml` hold 190 … 230 | — | configuration |

**Reasoning.** ECSS-E-ST-31C and GEVS both build margins from the unit's allowable range, and the volume cannot
teach margin analysis without one. The configuration holds monitoring limits (`mcs/limits.yaml`), which are an
operations product derived from the allowables, which the configuration does not record.

**Consistency check against the configuration**

- Battery: the yellow-low +2 °C and red-low 0 °C (`mcs/limits.yaml` `tcs.temp_battery`) sit at the charge AFT
  low, as they should for a Li-ion pack that is charged every orbit. The heater thermostat (+5/+10 °C) keeps
  ≥ 5 K above it. Consistent.
- OBC: red-low −20 °C is 5 K inside the −25 °C AFT (the "iOBC class with 5 K margin" ruling in
  THERMAL_MODEL.md §6). Consistent. **But red-high +70 °C and yellow-high +60 °C lie above or near the iOBC's
  +65 °C maximum.** The OBC analysis justified the high limits against "65–85 °C ratings", which mixes the iOBC
  (+65) with the A3200 (+85). Flagged as open question Q3.
- Imager: the simulator's own runs put the unpowered imager at −23.5 °C in a load shed and −26.7 °C in a
  cold-season load shed (OBC_THERMAL_ANALYSIS.md §8.1), at or below the −25 °C survivable limit. Flagged as Q4;
  Chapter 12's problems and Chapter 9's heater sizing use it as a real design finding.

## X2 — Prediction uncertainty and margin policy

**Proposed values**

| Item | Value | Source / basis |
|---|---|---|
| Uncertainty on predictions before correlation | 10 K | ECSS-E-ST-31C (uncertainties below 10 K are not normally applied before a thermal-balance test; as read in D1 §9.4.11) |
| Uncertainty after correlation | 5 K | GEVS §2.6.4.1 (5 °C uncertainty margin applied by reducing the AFT range) |
| Acceptance margin | 5 K on the design range | ECSS-E-ST-10-03C Rev.1 Tables 5-2, 5-4 (as read in D1); GEVS §2.6.1 acceptance 5 °C beyond AFT |
| Qualification margin | 5 K beyond acceptance (ECSS); protoflight 10 °C beyond AFT (GEVS) | same |
| Operational heater duty in the worst cold case | < 70 % | GEVS §2.6.4.1 |
| Heater-controlled cold margin | may fall to 5 °C for fixed-setpoint heaters | GEVS §2.6.3.2.1.1 |

**Reasoning.** EOSAT-1 is a protoflight CubeSat; the volume teaches the ECSS chain (predicted → design →
acceptance → qualification) and shows the GEVS equivalent once. D1 teaches a simpler ±5/±10/±15 °C convention around
the prediction; S2 will say how the two relate (interface item in PLAN.md).

**Consistency check.** Battery heater duty in the cold-season load shed with lines on is 49 %
(OBC_THERMAL_ANALYSIS.md §8.1) — inside 70 %. Long safe mode 22 %. The OBC heater at 55 % under the default cold
soak is an instructor failure case and is excluded from the design check.

## X3 — End-of-life thermo-optical properties

**Proposed values.** Z-93 white (non-cell areas, −Z radiator): α_BOL 0.17 (configured), α_EOL = 0.17 + Δα with Δα
taken from Kauder, NASA/TP-2005-212792, for a 3-year LEO exposure. **Provisional Δα = +0.05
[ASSUMPTION: placeholder until the TP table is read; to be replaced before any text cites it].** ε unchanged. Cells under
ceria-doped coverglass: α and ε unchanged over 3 years [ASSUMPTION, to be checked against the same source]. Black
aperture/baffle: unchanged.

**Reasoning.** The hot case must use EOL α, the cold case BOL α (D1 §9.4.6; ECSS-E-HB-31-01 Part 6). The configuration
holds only one set.

**Consistency check.** Design life 3 years matches `eps.yaml array_losses.design_life_years`. With the
placeholder, the −Z radiator's α rises from 0.28 to 0.32 (area-weighted), which raises the imager node's hot-case
temperature; the effect will be computed in `analysis/11_cases.py` and reported there.

## X4 — Design hot and cold environments, re-sourced

**Proposed values.** Keep the configured nominal environment (1361 W/m², 0.30, 237 W/m²). Replace the sources of
the hot (1414, 0.35, 261) and cold (1322, 0.25, 218) sets, which THERMAL_MODEL.md takes from a closed handbook, with
values extracted from Anderson, Justus & Batts, NASA/TM-2001-211221, for high-inclination orbits, at an averaging
time matched to the time constant of the node being designed (minutes for body panels and wings, about an orbit for
the structure and battery). Solar flux at perihelion and aphelion follows from 1361 W/m² and the eccentricity, as
the simulator already computes (`scale_solar_with_distance: true`).

**Reasoning.** TFAWS 2023 shows albedo and OLR extremes widen sharply as averaging time shortens (albedo
0.06–0.50 at 16 s against 0.18–0.24 at 24 h in its table). A single pair of hot and cold values cannot serve both a
171 J/K panel and a 2867 J/K structure.

**Consistency check.** The simulator keeps orbit-average constants (THERMAL_MODEL.md §7), so the book's
case environments are an analysis layer only and do not change the simulator. `analysis/02_environment_cases.py`
will tabulate the TM values and compare them with the configured hot/cold sets.

## X5 — Temperature sensors

**Proposed values.** One thermistor per published node (`param_ids` 0x0400–0x0409), NTC type, accuracy
±0.5 K over −40 … +60 °C [ASSUMPTION: typical of space-qualified NTC thermistors; to be sourced to a public
datasheet], read at the TCS housekeeping period of 60 s (O1 Ch. 16 packet arithmetic).

**Reasoning.** Correlation (Ch. 14) needs a stated measurement uncertainty. The simulator's 0.05 K noise
(`network.sensor_noise_k`) describes resolution; an accuracy figure is still needed.

**Consistency check.** 60 s sampling against the smallest published node time constant (OBC, 481 s, NUMBERS H5)
gives about 8 samples per τ: adequate.

## X6 — Joint-by-joint basis of the configured conductances

**Proposed values.** No change to any G. Each configured conductor is decomposed into (number of fastened joints) ×
(per-joint conductance) + (any strap or path), with per-joint conductance in the 0.1–0.5 W/K range that
THERMAL_MODEL.md §4 states for bolted CubeSat joints, so that, for example, panel_px–structure 1.5 W/K reads as six
joints at 0.25 W/K.

**Reasoning.** Chapter 5 teaches conductance estimation; the student must be able to reproduce a configured value
from geometry and a contact-conductance coefficient.

**Consistency check.** By construction the products equal the configured values; the per-joint values stay inside
the stated range. The source for the range is the gap listed in SOURCES.md (contact conductance).

## X7 — Thermal test campaign for EOSAT-1

**Proposed values.** Protoflight approach. Thermal balance at spacecraft level with three cases (hot operational,
cold operational, survival/safe), stabilisation < 0.1 °C/h on all sensors (GEVS §2.6.4.2.5). Thermal vacuum at
spacecraft level, CubeSat-tailored to 4 cycles (D1 §14.3.4) with the GEVS goal of 12 protoflight cycles stated and
the deviation argued; transition ≤ 1 °C/min; plateaus by internal stabilisation (GEVS App. B for CubeSats);
test temperatures at the AFT ± 10 °C protoflight margin where the AFT is known (X1).

**Reasoning.** Chapter 13 plans EOSAT-1's own campaign; D1 and V1 need one set of numbers.

**Consistency check.** The D1 TVAC table states "predicted ± 10 °C"; GEVS §2.6.1 states "10 °C beyond the AFT range".
These differ for any unit whose prediction sits inside its AFT. Interface item for D1/V1 (PLAN.md).

---

## Per-chapter refinements (merged 2026-12-03 by the volume review)

Refinements of X1–X7 and one proposal (X8, battery exterior emittance, Chapter 7 and finding S2-DR-06) recorded while drafting, copied from `analysis/EXTENSIONS_chNN.md` (left in place). X8 is a proposal awaiting the author's ruling; no chapter uses it as a baseline value.

### Chapter 2 (from `analysis/EXTENSIONS_ch02.md`)

### EOSAT-1 extension values proposed in Chapter 2 (refines X4; for the editor)

**X4 (refined) — design environments matched to time constant.** Source NASA/TM-2001-211221 Tables 4.2.3-3 (high inclination) and 4.2.1-1 (orbit-average albedo correction ⟨C⟩, 0.0508 at |β| 20.8°, 0.0612 at 31.2°); solar flux from S0 = 1361 W/m² and e = 0.0167. Albedo values below already include ⟨C⟩ and are for analyses that weight albedo by cos(SZA).

| Set | Use | S (W/m²) | Albedo | OLR (W/m²) | β |
|---|---|---|---|---|---|
| Hot, 90 min | structure, battery, internal units, body | 1407.6 | 0.321 | 244 | −31.2° |
| Cold, 90 min | same | 1316.7 | 0.311 | 193 | −20.8° |
| Hot, 896 s | panels, wings, radiators (τ ≈ 5–20 min) | 1407.6 | 0.261 | 294 | −31.2° |
| Cold, 896 s | same | 1316.7 | 0.381 | 148 | −20.8° |
| Hot / cold, 128 s | nodes with τ < ~5 min where single-scene response matters | 1407.6 / 1316.7 | 0.281 (max OLR) or 0.551 (max albedo) / 0.431 | 331 or 184 / 111 | as above |

Governing pair chosen on the EOSAT-1 body (90 min) and on the −Z radiator (896 s) by `analysis/ch02_environment_cases.py`. The simulator keeps its configured sets (1414/0.35/261, 1322/0.25/218); body temperatures with the two differ by 1.4 K hot and 0.8 K cold. Finding S2-DR-03 (provisional). Consistency: no configured value changes.

### Chapter 3 (from `analysis/EXTENSIONS_ch03.md`)

### EOSAT-1 extension notes from Chapter 3 (for the editor)

No new value. X3 (end-of-life Δα of Z-93) remains a placeholder: Kauder, NASA/TP-2005-212792, was downloaded from NTRS but its tables are not text-extractable (scanned/encoded), so the value could not be read in this pass. Chapter 3 therefore brackets Δα at 0.02 / 0.05 / 0.10 and reports the sensitivity (0.24 K per 0.01 on an isolated −Z radiator, 0.17 K per 0.01 on the body). The X3 entry should be completed from TP-2005-212792 (or ECSS-E-HB-31-01 Part 6) before Chapter 11 uses an EOL value.

### Chapter 4 (from `analysis/EXTENSIONS_ch04.md`)

### EOSAT-1 extension values proposed in Chapter 4 (for the editor)

**X-ch04-1 (proposed; editor to assign an X number) — interior radiative properties for the enclosure model.** Inner faces of body panels and internal hardware ε = 0.85 (black-anodised / solder-masked interiors); inner face of the −Z radiator ε = 0.05 (vapour-deposited aluminium, as `tcs.yaml` describes it); internal hardware lumped as a box 10 mm inside each wall (sensitivity 5 and 20 mm). [ASSUMPTION in all three; no EOSAT-1 source defines them.]

Consistency with the configuration: the configured panel-to-structure couplings (0.03/0.015/0.01 m²) are 55–78 % of the enclosure values, i.e. they correspond to an interior emittance of 0.57–0.71, which the book accepts as engineering estimates. The configured −Z coupling (0.003 m²) corresponds to an inner emittance of 0.20, four times the coupling a VDA back gives (0.0008 m²): finding S2-DR-04 (provisional). No configured value is changed.

Geometry assumption for the wing–body exchange (Chapter 4, WE4.3): wing root at the centre of the ±Y face with no hinge stand-off (`geometry.yaml` gives panel size and drive axis only).

### Chapter 5 (from `analysis/EXTENSIONS_ch05.md`)

### EOSAT-1 extension notes from Chapter 5 (for the editor to merge into EOSAT1_EXTENSIONS.md)

#### X6 — Joint-by-joint basis of the configured conductances (refined; no configured value changes)

The X6 proposal read each conductor as joints × per-joint conductance in the 0.1–0.5 W/K range of THERMAL_MODEL.md §4,
for which SOURCES.md listed no open source. Chapter 5 supplies the source and the decomposition:

- Per-fastener conductance: SOA-2026 Table 7-6 (Table 7-3 of the 2022 edition, same values), 4-40 class (nearest unified size to M3): 0.26 W/K on small stiff
  surfaces, 0.132 W/K on large thin surfaces.
- ±X panels, 1.5 W/K: twelve M3 fasteners at ≈ 100 mm pitch, in series with the panel's own in-plane conduction
  (1 mm 6061 skin [ASSUMPTION], lumped 3.00 W/K), give 1.53 W/K with stiff-surface joints and 1.04 W/K with thin-surface
  joints. The configured value therefore implies flat, well-torqued interfaces (a mechanical requirement) and is the first
  correlation target. Previous X6 wording ("six joints at 0.25 W/K") is replaced by this reading.
- ±Y 1.0 W/K and +Z 0.6 W/K: 4/8 and 3/5 fasteners (stiff/thin) without spreading; same caveat.
- Imager island: panel_mz–structure 0.04 W/K = eight Ti-6Al-4V standoffs 5.0/3.2 mm × 15 mm (0.0436 W/K) or four 7.9 mm
  long; payload–structure 0.02 W/K ≈ two G-10 washers 8/3.2 × 2 mm (0.023 W/K). [ASSUMPTION: hardware dimensions typical of M3.]
- Battery 0.25 + 0.05 W/K = four 6061 standoffs 5.0/3.2 × 10 mm with joints (0.301 W/K).
- OBC 0.6 W/K = 4.7 PC/104 boards with two 1 oz planes and corner standoffs (0.127 W/K each), or 2.7 boards with four
  planes. Implies a multi-board stack with each board's own path to the frame.

Consistency: by construction the decomposition reproduces the configured values within 3 %; materials from NIST-CRYO.

- **OBC stack, 0.6 W/K (added 2026-12-15; finding S2-DR-20; no configured value changes).** The reading "4.7 two-plane
  boards in parallel, each with four handbook joints" does not close on the node's mass: at 0.100 kg per board (S1 WE 6.1)
  the 0.35 kg node holds 3.5 boards, which give 0.443 W/K. With the measured board path of 0.05 W/K (TU Delft; MinXSS)
  the same 3.5 boards give 0.130 W/K, and a rod-and-spacer stack read in series gives 0.03 to 0.28 W/K
  (`analysis/ch05_conductance.py`, WE5.2d; Chapter 5 Table 5.3). The stack joint is to be measured in vacuum; the
  conductor's range until then is 0.03 to 0.6 W/K.

#### Assumption used (not an extension value)

- Body panel in-plane conduction carried by a 1.0 mm 6061 skin (`tcs.yaml` gives ≈ 5 kg/m² areal mass but no build-up).
  Used only in Chapter 5's fin analysis; flagged in the text.

### Chapter 7 (from `analysis/EXTENSIONS_ch07.md`)

### EOSAT-1 extension proposal from Chapter 7 (for the editor)

#### X8 (proposed) — Battery exterior emittance and radiative coupling

**Proposed value.** BPX exterior hemispherical emittance 0.80 [ASSUMPTION: typical of anodised/painted aluminium and
PCB surfaces; the BPX datasheet gives no finish], area 0.0307 m² from the datasheet envelope 93 × 86 × 41 mm, giving a
battery–structure radiative coupling (εA)_eff ≈ 0.0245 m² (enclosure much larger than the battery).

**Reasoning.** `tcs.yaml network.radiative` has no battery coupling, so the model's battery loses heat by conduction only
(0.30 W/K). The physical radiative path is 0.123 W/K at the battery's temperature (41 % of the conduction). With it, the
cold-season load-shed heater duty rises from 53.6 % to 68.9 % in the book's network (finding S2-DR-51, provisional).

**Consistency.** Not added to the configuration by this volume. If the recommended low-emittance finish (ε ≈ 0.05) is
adopted, the coupling becomes ≈ 0.0015 m² and the duty returns to ≈ 53 %.

### Chapter 10 (from `analysis/EXTENSIONS_ch10.md`)

### S2 Chapter 10 — proposed EOSAT-1 values (for the editor)

None of these changes a configured value; each is a design option tied to a finding and marked as a proposal.

| ID (provisional) | Value | Basis | Finding |
|---|---|---|---|
| X-C10-1 | Payload survival heater: 1.5 W Kapton heater on the TriScape100 baseplate, thermostat ON −22 °C / OFF −18 °C, on a heater line kept powered in load shed | Network sizing: 1.35 W gives −20 °C minimum (5 K above survivable) in the cold-season load shed; 7.5 K/W slope (`analysis/ch10_vardevice.py`) | S2-DR-94 |
| X-C10-2 | (analysis-only assumptions, not EOSAT-1 values) PCM device mass = 2 × PCM mass; PCM housing coupling 2 W/K | stated in Ch 10 as [ASSUMPTION] | — |

### Chapter 12 (from `analysis/EXTENSIONS_ch12.md`)

### S2 Chapters 9, 11, 12 — proposed EOSAT-1 values (for the editor)

Proposals tied to findings; none changes a configured value until the author rules.

| ID (provisional) | Value | Basis | Finding |
|---|---|---|---|
| X-C12-1 | OBC red-high +60 °C, yellow-high +55 °C | iOBC +65 °C AFT minus 5/10 K; design max +50.2 °C | S2-DR-96 |
| X-C12-2 | Hot-season FPA cooler setpoint −8 °C; continuous imaging ≤ about 60 min in the hot season | cooler floor −9.1 °C at end of a 10-min pass from the +21.2 °C hot idle island; floor reaches −3 °C after 66 min | S2-DR-95 |
| X-C9-1 | Battery heater exempt from FDIR duty limits (or load-shed band +2/+5 °C) | Ch 9 §9.3.3 | S2-DR-91 |
| X-C9-2 | Optional mechanical backup thermostat on the battery, ON +2.5 °C / OFF +6.5 °C (±1.5 K bimetal) | Ch 9 §9.3.1, problem 6 | — |
| X5 use | Thermistor accuracy ±0.5 K, 60 s sampling used for hysteresis sizing | EOSAT1_EXTENSIONS X5 (unchanged) | — |

### Chapter 13 (from `analysis/EXTENSIONS_ch13.md`)

### EOSAT-1 extension values proposed in Chapters 13–15 (refines X7; for the editor)

**X7 (refined) — protoflight thermal campaign.** No configured value changes.

| Item | Value | Basis |
|---|---|---|
| Thermal-balance cases | hot operational, cold operational, survival, plus a designed cold case with an extra 3 W test heater on the −Z face | Ch. 13 §13.7.3; Ch. 14 §14.3.3 (separates the imager-island conductance from internal radiation) |
| Balance configuration | wings stowed (1.0 W/K contact), black LN2 shroud ≈ 100 K, absorbed-flux heaters on each body face at the orbit-average absorbed power of Table 13.3, zero-Q guard on the harness | Ch. 13 §13.3 |
| Stabilisation | < 0.1 °C/h for 4 h (GEVS §2.6.4.2.5); expected ≈ 8 h + 4 h per case (slowest mode τ₁ = 2.50 h) | `ch13_stabilisation.py` |
| TVAC plateaus (structure reference) | +45.4 / −12.8 °C, limited at both ends by the imager | `ch13_test_levels.py`; cf. S2-DR-02, S2-DR-11 |
| TVAC cycles and dwells | 4 cycles, tailored dwells (stabilisation + 2 h functional) per GEVS App. B; 12 cycles and 100 h hot/cold recorded as the GEVS goal and argued as a deviation | Ch. 13 §13.5.3 |
| Thermocouples | 28 (14 nodes, 6 face extras, 3 heater pairs, 2 guards) | Ch. 13 §13.4 |
| Chamber time | 137 h (tailored, 4 cycles) | `ch13_stabilisation.py` [ASSUMPTION: pump-down 8 h, bakeout 24 h, return 6 h, plate 1.0 W/K] |

Consistency: depends on the X1 ruling (S2-DR-13); if the AFTs are re-based inside the datasheet ratings, the unit levels
of Table 13.6 change, the system plateaus do not (they are set by the ratings).

**X5 (use).** Correlation and in-orbit fitting take the ±0.5 K sensor accuracy as 2σ (σ = 0.25 K).

**Operations (for O1, not an extension value).** Proposed limit rule (Ch. 15 §15.1.2): red = allowable inset 5 K,
yellow = red inset 5 K or the stuck-heater rise in the response time; OBC red −20/+60, yellow −10/+55 °C (S2-DR-01).
