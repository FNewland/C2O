# S3 — EOSAT-1 extensions

Values *Spacecraft Power Systems* needs that `sim/configs/eosat1/` does not define. Each is defined once here, marked
`[EXTENSION]` where first used in a chapter, and kept consistent with the configuration. Nothing here changes a
config value; where the book's analysis disagrees with a config value, the disagreement is listed under "Findings
for the editor" and the book uses the config value until the author rules (DRAFTING_BRIEF §2).

Status: **proposed** (pass 0, 2026-12-01). Values marked `[ASSUMPTION]` still need a verified source.

## Proposed extensions

### EXT-S3-01 Solar cell type and AM0 electrical parameters
- **Proposed value:** AZUR Space 3G30-Advanced triple-junction (InGaP/GaAs/Ge) cell, BOL, AM0, 28 °C:
  η = 29.5 %, Voc = 2.700 V, Vmp = 2.411 V, Jsc = 17.2 mA/cm², Jmp = 16.71 mA/cm², Pmp = 403 W/m².
- **Reasoning:** Ch. 3 needs a real cell to build the I–V curve, fill factor and string voltage. The config fixes only
  `cell_efficiency: 0.295`; the 3G30-Adv is a widely flown cell with exactly that efficiency.
- **Source:** SoA2026 Table 3-1 (NASA/TP−20260003140).
- **Consistency check:** Pmp/S = 403/1361 = 0.296, against `cell_efficiency` 0.295 (0.3 % apart). Fill factor
  FF = (2.411 × 16.71)/(2.700 × 17.2) = 0.868, typical of TJ cells. The EnduroSat wing (EOSAT-1's reference part)
  quotes 30+ % BOL cells, compatible.

### EXT-S3-02 Cell area and temperature coefficients
- **Proposed value:** cell area 30.18 cm² `[ASSUMPTION: standard 40 × 80 mm-class 3G30 size, to verify against the
  manufacturer datasheet]`; dVmp/dT = −6.2 mV/K per cell and dJmp/dT = +0.01 mA/cm²/K `[ASSUMPTION: typical TJ
  values, to verify]`.
- **Reasoning:** needed for string length (EXT-S3-03), the hot-case MPP voltage and the cold eclipse-exit
  over-voltage transient (Ch. 3, 5, 9).
- **Source:** to find (SOURCES.md §E). The config's power coefficient −0.0020 /K is kept for power.
- **Consistency check:** power temperature coefficient implied by the two assumed values at 28 °C,
  (−6.2/2411 + 0.01/16.71) = −0.0020 /K, equals `temp_coeff_per_c` (−0.0020).

### EXT-S3-03 Array string design
- **Proposed value:** 18 cells in series per string; Vmp(BOL, 28 °C) = 43.4 V, Vmp(65 °C) ≈ 39.3 V, Vmp(EOL, 65 °C)
  ≈ 37 V `[derived from EXT-S3-01/02 and a 5 % EOL voltage loss ASSUMPTION]`. Each wing 0.120 m² of cells ≈ 39 cells
  → 2 strings of 18 plus spare positions; body faces carry partial strings grouped into string A (+X, +Y, +Z, +Y wing)
  and B (−X, −Y, −Z, −Y wing) as in eps_basic.
- **Reasoning:** a series (buck) MPPT feeding a battery-clamped bus of up to 33.6 V needs the hot-EOL string Vmp above
  33.6 V plus converter headroom. The simulator publishes a string MPP voltage of 32.4 V (code constant
  `_SA_MPP_V`), which would require a boost stage. Ch. 8 uses this conflict as the architecture trade (open
  question 1).
- **Source:** method from Rauschenbach1976 and ECSS-E-ST-20 §5.5.2–5.5.3.
- **Consistency check:** string count × cells × area = 2 × 18 × 30.18 cm² = 0.109 m² per wing, inside the
  0.120 m² configured; wing power uses the configured area and K, so no generation figure changes.

### EXT-S3-04 Battery usable energy window and charge limits
- **Proposed value:** recommended operating window 23.6–32.0 V (87 Wh), charge temperature 0–45 °C, discharge
  −20–60 °C, maximum charge current 3.4 A, end-of-charge voltage 4.0 V per cell recommended (32.0 V), 4.2 V per cell
  absolute (33.6 V).
- **Reasoning:** Ch. 6–7 need the operating limits of the reference part; the config carries only the 100 Wh
  nameplate and the 24.0–33.6 V OCV line.
- **Source:** GS-BPX (DS 1076870 rev 1.1.0) and GS-cell (DS 1076871).
- **Consistency check:** nameplate 3.47 Ah × 28.8 V = 100 Wh (config) and 3.5 Ah × 28.8 V = 100.8 Wh (datasheet)
  agree; the MCS limits for battery temperature (red 0–45 °C) match the charge window. The simulator charges to
  33.6 V (CV taper above 90 % SoC); the book keeps the config behaviour and explains the datasheet's lower EOCV as a
  life-extension choice (Ch. 7).

### EXT-S3-05 Battery equivalent-circuit parameters
- **Proposed value:** pack DC resistance R0 = 0.32 Ω (8 × 40 mΩ, the 1 kHz cell figure) `[ASSUMPTION: DC
  resistance at 20 s is higher than the 1 kHz value; replace with a measured value or a value from Ang2021/
  ECSS-E-HB-20-02]`; one RC pair for the 20 s response to be fitted to the PCoE-battery data in Ch. 6.
- **Reasoning:** the config's `internal_r_ohm: 0.05` (pack) is about six times lower than the series sum of the cell
  AC impedance. The book's voltage-sag and heat calculations need a defensible figure.
- **Source:** GS-cell (< 40 mΩ at 1 kHz); PCoE-battery (open cycling data).
- **Consistency check:** at the 22.9 W nominal load (0.80 A at 28.8 V) the sag is 0.26 V with 0.32 Ω against 0.04 V
  with 0.05 Ω; both leave the bus above the UV flag at the end of eclipse (H5.6: 31.4 V OCV), so no operational
  conclusion in O1 changes. Reported to the editor (finding F2).

### EXT-S3-06 Radiation environment for array degradation
- **Proposed value:** 1 MeV electron-equivalent fluence for 3 years at 513 km, 97.39°, behind 100 µm ceria-doped
  coverglass with infinite rear shielding: **to be computed** in Ch. 4 (`analysis/04_array_fluence.py`) with AE9/AP9
  or SPENVIS. Acceptance: the resulting Pmp remaining factor must be consistent with the config's
  `annual_degradation` 2.75 %/yr (0.9175 at 3 years) within the stated uncertainty, or the finding goes to the
  editor.
- **Reasoning:** the config states the degradation rate; the book must show where it comes from.
- **Source:** Tada1982, Anspaugh1996, Summers1994, ECSS-E-ST-10-12, AE9AP9, SPENVIS.
- **Consistency check:** pending; D3 (*Space Environment*) owns the environment, S3 the cell response.

### EXT-S3-07 Array operating temperatures for the electrical design
- **Proposed value:** sunlit steady 65 °C (config `array_temp_sunlit_c`); wing temperature at eclipse exit −60 °C
  `[ASSUMPTION: to be replaced by S2's wing thermal model result]`.
- **Reasoning:** the cold array at eclipse exit gives the highest string Voc, which sets the converter input rating
  and the bus over-voltage transient (Ch. 5, 9).
- **Source:** S2 (*Spacecraft Thermal Control*) when drafted; tcs.yaml wing nodes (`panel_py`, `panel_my`).
- **Consistency check:** the cold-string Voc (18 cells at −60 °C, i.e. 88 K below the 28 °C reference) is computed in
  Ch. 5 once the Voc temperature coefficient of EXT-S3-02 is verified; it must stay below the converter input rating
  chosen in Ch. 9. No config value is affected.

### EXT-S3-08 Point-of-load converter efficiency inside units
- **Proposed value:** 0.88 for 28 V → 3.3/5 V point-of-load converters inside units `[ASSUMPTION: typical isolated
  DC-DC module efficiency at 30–60 % load]`.
- **Reasoning:** Ch. 9 works the dissipation of a unit's internal rails; unit powers in the config are already
  quoted at the 28 V line, so the efficiency is only used to split line power into useful power and heat.
- **Source:** to find (a public space DC-DC converter datasheet).
- **Consistency check:** no config value changes; tcs.yaml dissipation shares already put 100 % of each line's power
  into heat except the RF share of `ttc_tx`.

## Findings for the editor (config or manual disagrees with sources or with itself)

| ID | Finding | Evidence | Book's handling |
|---|---|---|---|
| F1 | One shorted battery cell puts the 8S bus 1.0 V above the UV flag at full charge and below it at the recommended 4.0 V/cell EOCV; the protection ladder is fixed in volts for 8 cells. ECSS-E-ST-20C §5.6.2e asks for one-cell-failure tolerance and §5.2.2.2e for budget closure with one cell failed. | NUMBERS H7.2–H7.3; simulation.yaml bus_protection | Ch. 11 worked example; open question 3. |
| F2 | `internal_r_ohm: 0.05` is about 1/6 of the series cell impedance in the reference datasheet. | GS-cell; EXT-S3-05 | Book uses EXT-S3-05 for sag and heat; config value quoted where the simulator is described. |
| F3 | Battery capacity 100 Wh nameplate vs 87 Wh in the datasheet's recommended window; simulator charges to 33.6 V. | GS-BPX | Book uses 100 Wh for EOSAT-1 budgets (as O1) and shows the 87 Wh case as a sensitivity. |
| F4 | Manual 01_eps.md §3 mode table (~29 W nominal, ~33 W imaging) and the eps.yaml comment (28.8 W) are stale against power_budget.py (22.9 W / 26.5 W). | NUMBERS H4.3 | Book uses 22.9 W (O1 log). |
| F5 | Battery heater 8 W (tcs.yaml) vs 6 W integral heater in the BPX datasheet. | GS-BPX | Book uses 8 W (config) and notes the datasheet value. |
| F6 | The simulator's string MPP voltage (32.4 V) sits below the maximum battery bus (33.6 V); eps_basic comments call the bus "direct-energy transfer" while applying an MPPT efficiency. | eps_basic.py; manual 01_eps.md | Ch. 8 trade; open question 1. |
| F7 | TLE mean motion implies a ≈ 494 km mean altitude above R_eq, against 513 km in orbit.yaml. | NUMBERS note N1 | No S3 effect; passed to O1/S5. |

---

## Extensions and findings proposed in the chapters (merged in the review pass, 2026-12-01)

Copied from analysis/EXTENSIONS_chNN.md, which stay in place; the chapter files are the record of each drafting pass. Finding labels F*n*, C*n*-*m* and chapter-local numbers in these logs are provisional; Appendix E, Table E.1 maps each to its final S3-DR-nn identifier. Figure numbers in the chapter 1, 3, 4, 5 and 6 logs predate the review renumbering (see REVIEW.md).

### EOSAT-1 extensions proposed in Chapter 2

No new EOSAT-1 parameter is added. One modelling assumption is used and flagged:

- **Earth albedo for the albedo bound (§2.5.4):** 0.30, Lambertian, uniform `[ASSUMPTION]`. Used only to show that
  albedo adds about 1.2 W (2.5 %) to orbit-average generation at BOL and worst β; no budget uses it.

### EOSAT-1 extensions proposed in Chapter 3

- **Cell shunt resistance for the single-diode fit:** 1 × 10⁵ Ω cm² (3.31 kΩ for the 30.18 cm² cell)
  `[ASSUMPTION]`. Reasoning: the four-point fit of the 3G30-Adv datasheet values returns a per-junction ideality
  of 0.85 with this value, against 0.59 with the 500 Ω used by the Chapter 5 and Chapter 9 cell models and 0.89 as
  Rsh → ∞ (Table 3.2). Near the MPP the I–V curve is insensitive to the choice; for temperature translation and low
  irradiance the higher value is closer to physical. To be replaced by a measured dark I–V curve.
- **Nominal bandgaps for illustration:** InGaP 1.86 eV, GaAs 1.42 eV, Ge 0.67 eV `[ASSUMPTION]`; used for the AM0
  band currents and the ideal dVoc/dT estimate only.
- **dVoc/dT:** Chapter 3 adopts EXT-S3-09 (−6.0 mV/K, as defined by the Chapter 5 cell model) and reports the
  first-principles ideal estimate, −4.93 mV/K, as a check. Note for the editor: `ch09_cell_model.py` defines
  EXT-S3-09 as −6.2 mV/K; the two definitions must be reconciled.
- **dJsc/dT:** +0.01 mA/cm²/K, taken equal to the EXT-S3-02 dJmp/dT `[ASSUMPTION]` (same as EXT-S3-09 in ch05).

### EOSAT-1 extensions proposed in Chapter 4

- **EXT-S3-06 result (trapped radiation only):** three-year 1 MeV electron-equivalent fluence for Pmp at 513 km,
  97.39° (82.61° prograde equivalent), behind 100 µm ceria-doped coverglass: 1.20 × 10¹² e/cm² for body panels
  (infinite backshielding) and 1.61 × 10¹² e/cm² for the wings (front + rear). Source: Anspaugh (1996) Tables
  9-44..9-53 (AE8/AP8). Radiation-only Pmp remaining factor 0.987 (ASEC fit floored at 10¹³) to 0.996 (Spectrolab
  fit). Solar-proton contribution not included: requested from D3.
- **Wing panel rear shielding:** 1.6 mm FR-4 laminate, density 1.85 g/cm³, equivalent to 1.35 mm fused silica
  `[ASSUMPTION: typical PCB substrate; replace with the EnduroSat panel stack-up]`. Adds about one third to the
  body-panel fluence; changes no remaining factor by more than 0.1 %.
- **Density of ceria-doped coverglass:** 2.554 g/cm³ (Anspaugh 1996, p. 9-7). Coverglass mass on 0.438 m² of cells:
  111.9 g at 100 µm.

### EOSAT-1 extensions and findings proposed in Chapter 5

#### Extensions

##### EXT-S3-09 Open-circuit voltage and short-circuit current temperature coefficients
- **Proposed value:** dVoc/dT = −6.0 mV/K per cell; dJsc/dT = +0.010 mA/cm²/K `[ASSUMPTION: typical TJ GaAs values,
  to verify against a public 3G30-Advanced datasheet]`.
- **Reasoning:** needed for the cold-string open-circuit voltage (converter input rating, Ch. 5 and 9) and for
  translating the single-diode model in temperature (Ch. 5, 8). EXT-S3-02 gives only the Vmp and Jmp coefficients.
- **Consistency check:** with the fixed-ideality translation of `ch05_cell_model.py`, the model's Vmp at 65 °C is
  2.175 V against EXT-S3-02's linear 2.182 V (0.3 %); the model's power ratio 65/28 °C is 0.9155 against the
  config's 0.926 (the same −0.00228 /K that ch03_cell.py reports).
- **Note for the editor:** ch03_cell.py adopts this definition; `ch09_cell_model.py` (another chapter's script) is
  reported by Chapter 3 to use −6.2 mV/K under the same ID. Reconcile to one value.

##### EXT-S3-10 Body-face string layout and MPPT channel types
- **Proposed value:** ±X faces: one 18-cell string each (19 positions) on a buck MPPT channel; ±Y faces: one 9-cell
  string each and +Z: one 5-cell string, on boost MPPT channels; wings: two 18-cell strings each, one buck channel
  per string (EXT-S3-03). −Z carries no cells.
- **Reasoning:** a buck channel needs the hot end-of-life string Vmp above 36.12 V (Ch. 5 §5.5.1); 9 and 5 cells give
  18.51 V and 10.28 V, below the 24.0 V bus minimum, so they need boost channels.
- **Consistency check:** cell counts from the configured cell areas (eps.yaml) divided by 30.18 cm²; no generation
  figure changes because generation uses configured areas and K.

#### Findings for the editor

| ID | Finding | Evidence | Book's handling |
|---|---|---|---|
| F8 | eps_basic's non-tracking (stuck/disabled SADA) branch rotates the wing normal about body Z, (−sin θ, cos θ, 0), with cells on both faces, although `sada_axis: y` and the tracking branch use (cos θ, 0, sin θ). The stuck case therefore gives 20.7–22.8 W (50–55 % loss) regardless of the physical seize angle; the physical range for one-sided wing cells is 11.95–27.79 W (39–74 % loss). The manual's "~36 %" (01_eps.md §2.1) matches neither. | ch05_string_loss_sada.py: quadrature of the coded law agrees with simulator runs to 1 % (20.74 vs 20.97 W; 22.81 vs 22.84 W) | Ch. 5 WE5.3 design-review finding; recommend using `_wing_normal()` in the stuck branch, one-sided cells, and updating the manual figure. |
| F8b | A stuck SADA leaves generation below the 22.9 W nominal load for 51 % of seize angles. | as above | Ch. 5: attitude response (rotate about Y to put the frozen wing normal on the Sun, 41.2 W) for O1's contingency cards; park function for a successor. |
| — | The configured wings (0.240 m²) are 2.1 × the area the imaging budget needs at the worst β (0.114 m²); they carry 44.65 W orbit-average at EOL. | ch05_inverse_sizing.py | Reported as margin; no change proposed. |
| — | The 18-cell string has 0.91 V of buck headroom at hot EOL; it vanishes at a wing temperature of about 76 °C. | ch05_string_design.py | Requirement passed to S2: wing hot case below 76 °C. |

### EOSAT-1 extensions and findings proposed in Chapter 6

No new EOSAT-1 parameter. Two existing items are refined.

- **EXT-S3-05 (battery ECM), refined.** Pack DC resistance range 0.32–0.82 Ω: 8 × 40 mΩ (the 1 kHz datasheet bound,
  ohmic part only) to 8 × 40 mΩ × (Re + Rct)/Re with Re, Rct from the NASA PCoE cell B0005 (0.0447 Ω, 0.0695 Ω). The
  book keeps 0.32 Ω for sag and heat and uses 0.82 Ω as the sensitivity case. Slow RC time constant 86 s (B0005
  relaxation fit) `[ASSUMPTION for the EOSAT-1 cell]`. Replace with a measured 10 s DC resistance of flight cells.
- **Datasheet-anchored OCV curve** for the GomSpace 3500 mAh cell (three-parameter form; a = 1.013 V, b = 0.628 V,
  σ = 0.150), proposed for analysis only, not as a config change.

#### Findings for the editor

| ID | Finding | Evidence | Book's handling |
|---|---|---|---|
| F2 (refined) | `internal_r_ohm: 0.05` is 1/6 to 1/16 of the plausible pack DC resistance. | ch06_cell_fit.py | as before; range stated. |
| F3 (extended) | The datasheet's 87 Wh in the 23.6–32.0 V window is not reproduced by an OCV curve that meets the datasheet's 3.6 V nominal and both capacity points (69.4–71.0 Wh); 87 Wh implies 4.0 V per cell only at about 96 % SoC. One of the datasheet's figures is defined differently or optimistic. | ch06_ocv_compare.py | Book keeps 100 Wh (as O1) with 87 Wh as sensitivity; asks for a measured C/20 OCV curve of flight cells before setting the ladder in SoC. |
| F9 (cycle life) | On the NMC fit, cycle life is 1.63 × the 3-year need at nameplate but 0.83 × with the 87 Wh window and 20 % EOL fade together. | ch06_cycle_life.py | Ch. 6/7: governing sizing case; no downsizing possible; in-orbit capacity trending (Ch. 15). |
| — | A borrowed OCV curve (PCoE B0005) fails the GomSpace capacity check (98.7–99.3 % vs 88.6 % above 2.95 V). | ch06_cell_fit.py | Teaching point only. |

### EOSAT-1 extensions and findings proposed in Chapter 7

No new EOSAT-1 parameter. Assumptions used: 20 % capacity fade at EOL (conventional); battery heater at 50 % duty in the
LEOP case; thermal cold case = simulator nominal boundaries −10 K (pending S2).

#### Findings for the editor

| ID | Finding | Evidence | Book's handling |
|---|---|---|---|
| F1 (worked) | With one shorted cell the 7S pack crosses the 28.4 V UV flag at 88.1 % SoC and the 27.7 V EPS-safe level at 79.8 %; a nominal eclipse from 90 % ends at 27.44 V, so the ladder trips every orbit. An open cell loses the 1P battery. | ch07_cell_failure.py | Design-review finding with three options; recommended: cell-count-aware ladder (levels × 7/8: 24.85/24.24/22.84/22.66 V) on detection of a ~3.6 V step; cell bypass for a successor. Carried to Ch. 11. |
| F10 | The simulator's tumbling-generation branch multiplies the Cauchy mean projection by cos β; a randomly tumbling body's mean projection is independent of β. The factor understates LEOP generation by 7–14 % (8.50 vs 9.08 W; 7.97 vs 9.26 W). | ch07_battery_sizing.py | Conservative; reported, no change required. |
| — | LEOP with detumble running and wings stowed has a 2.42 W deficit (6.42 W with heater): 16.6 h (6.2 h) from 90 % to O1's 50 % abort rule. | ch07_battery_sizing.py | Operational constraint for LEOP planning (O1 ch. 14). |
| — | Cycle life with 20 % fade governs battery size: 96.3 Wh against 100 Wh fitted (4 % margin). | ch07_battery_sizing.py | Reported. |
| F5 (unchanged) | Heater 8 W (tcs.yaml) vs 6 W integral (GS-BPX): authority 26.7 K vs 20 K; matters only for sinks colder than −15 °C. | ch07_heater.py | Book uses 8 W. |

### EOSAT-1 extensions and findings proposed in Chapter 8

No new EOSAT-1 parameter. Assumed converter efficiencies for the trade only: boost 0.95, buck-boost 0.94, BCR and BDR
0.95 each (buck 0.97 is the simulator's constant).

#### Proposed answer to open question 1

EOSAT-1 is a **series buck MPPT system on a battery-clamped 24.0–33.6 V bus**, with 18-cell wing and ±X strings on buck
channels and boost channels for the short ±Y and +Z strings (EXT-S3-03, EXT-S3-10). The weighted trade (Ch. 8,
Table 8.2) selects it with a total of 3.85 against 3.18 for the next option, unchanged by ±20 % weight changes.

#### Findings for the editor

| ID | Finding | Evidence | Book's handling |
|---|---|---|---|
| F6 (worked) | eps_basic publishes a constant string voltage of 32.4 V, equivalent to a 15-cell string (14.9 cells at 65 °C BOL), which straddles the 24.0–33.6 V bus and could only be tracked by a buck-boost converter; the code comment calls the bus "direct-energy transfer" while applying a 0.97 MPPT efficiency. | ch08_trade.py | Recommend publishing 18 × Vmp(T) and correcting the comment; no generation figure changes. |
| F11 | The simulator's own thermal network gives a sunlit wing mean of 31.6 °C (max 57.0 °C, eclipse-exit min −49.3 °C) on the worst-β day, while generation uses a constant 65 °C. Generation is therefore underestimated (MPPT string energy 8 % lower at 65 °C than with the network temperatures). | ch08_det_vs_mppt.py | Conservative; flagged for Ch. 13 and S2; EXT-S3-07's −60 °C cold value kept as the design case. |
| — | DET with a well-chosen 16-cell string comes within 2.4 % per cell of MPPT near full charge but loses 28 % at a 26.0 V recovery bus; a DET shunt would have to absorb up to 36.45 W at BOL. | ch08_det_vs_mppt.py | Basis of the trade. |

### S3 — EOSAT-1 extensions used or proposed in chapters 9–12

Pass 1, 2026-12-01. Chapters 9–12 propose **no new extension**. They use EXT-S3-01 to -08 (pass 0) and two
extensions proposed in parallel by chapter 5 (EXTENSIONS_ch05.md):

- **EXT-S3-09** (dVoc/dT = −6.0 mV/K, dJsc/dT = +0.010 mA/cm²/K per cell). An early draft of `ch09_cell_model.py`
  used −6.2 mV/K under the same ID (chapter 5's editor note refers to it); the script now uses chapter 5's −6.0 mV/K,
  so the two chapters agree. Effect in chapter 9: cold 18-cell Voc 58.10 V (58.42 V with −6.2 mV/K).
- **EXT-S3-10** (one buck MPPT channel per 18-cell string, boost channels for ±Y and +Z). Chapter 9's WE9.1/WE9.2
  design and simulate a wing-string channel on this basis; chapter 10's figure 10.1 draws it.

Inputs that chapters 9–12 need but that are not EOSAT-1 configuration values are stated as `[ASSUMPTION]` in the
text and in NUMBERS_ch09–12.md (converter part parameters, unit input capacitances, harness lengths, FMECA ranks,
LEOP load, wing thermal time constant).

See EXTENSIONS_ch09.md (single file for chapters 9–12). No new EOSAT-1 values in chapter 10.

See EXTENSIONS_ch09.md (single file for chapters 9–12). No new EOSAT-1 values in chapter 11.

See EXTENSIONS_ch09.md (single file for chapters 9–12). No new EOSAT-1 values in chapter 12.

### S3 — EOSAT-1 extensions used or proposed in chapters 13–15 and the appendices

Pass 1, 2026-12-01. **No new EOSAT-1 value is proposed.** Chapters 13–15 use EXT-S3-01 to -10 as defined in
EOSAT1_EXTENSIONS.md and EXTENSIONS_ch05.md. Inputs that are not EOSAT-1 configuration values are stated as
assumptions in the text and in NUMBERS_ch13–15.md: K-factor uncertainties (Table 13.1), the ECM's RC pair and unit
coulombic efficiency, the synthetic flasher test and its uncertainty budget, cell-screening bands, the trending
scatter and illustrative 1.0 %/yr degradation, the 10 % capacity fade and 10 mA current offset of WE15.2.

Measurements that would replace extensions (Chapter 14, Table 14.1): cell area and temperature coefficients
(EXT-S3-02, -09) from lot data; pack DC resistance (EXT-S3-05) and the C/20 OCV curve from cell screening; wing
temperature extremes (EXT-S3-07) from S2.

See EXTENSIONS_ch13.md (single file for chapters 13–15 and the appendices). No new EOSAT-1 values in chapter 14.

See EXTENSIONS_ch13.md (single file for chapters 13–15 and the appendices). No new EOSAT-1 values in chapter 15.

