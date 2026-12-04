# S3 — Tools

What *Spacecraft Power Systems* needs from software: the simulator capabilities that already exist in `sim/`, and new
C2O engineering tools under `tools/<name>/` (MIT licence, YAML inputs, CLI, tests reproducing open benchmarks;
DRAFTING_BRIEF §8). `tools/TOOL_MAP.md` does not exist yet (only `tools/LICENSE` is present), so no other volume has
claimed these tools; the editor should register them before anyone builds them.

## 1. Existing simulator capabilities (use and document; never edit `sim/`)

| Capability | Module / file | What it gives the book | Chapters | Known limits to state in the text |
|---|---|---|---|---|
| EPS physics model | `sim/packages/smo-simulator/src/smo_simulator/models/eps_basic.py` (`EPSBasicModel`, `EPSState`) | Per-face cosine generation with the K loss stack, SADA-tracked wings (rate-limited drive), sun-fraction illumination from the propagator, linear ageing per sunlit hour, string A/B currents and yields, nine PDM lines with over-current trips, tiered under-voltage load shed with hysteresis restore, coulombic charge efficiency, CV taper above 90 % SoC, linear OCV + series R battery, battery temperature first-order model, failure injection (panel loss, string degradation, cell failure, bus short, SADA stuck) | 2, 5, 7, 10–13 | No I–V curve or string voltage physics (fixed 32.4 V MPP constant); DET/MPPT not distinguished (MPPT efficiency constant 0.97); linear OCV; R = 0.05 Ω; cell failure modelled as a fixed −3.7 V; cycle count is a charge/discharge transition count, no capacity fade. |
| Power-budget closure tool | `sim/tools/power_budget.py` | Year-long β sweep, contact statistics, EOL generation and load per profile (quiescent, nominal, nominal_imaging, imaging_continuous, manoeuvre, worst) by ticking the production EPS + TCS models; sustainable imaging duty; CI closure gate (`--min-margin-ratio 1.10`) | 12, 13 | Profile timelines are scripted; heater duty depends on the TCS network; noise term in load. |
| Illumination authority | `sim/packages/smo-common/src/smo_common/orbit/eclipse.py` (`shadow_state`), `orbit/propagator.py` (`OrbitPropagator`, SGP4 + ground stations) | Sun fraction (umbra/penumbra), β angle, contact windows | 2, 12 | Uses the TLE in orbit.yaml (see NUMBERS N1). |
| AOCS power and sun vector | `smo_simulator/models/aocs_basic.py`; `configs/eosat1/subsystems/aocs.yaml` `control.modes.*.power_w` | Mode-dependent AOCS draw (0x02C8) and true sun vector in body axes (0x02B3–B5) | 2, 12 | Suite power 9–15 W is flagged as generous against flight hardware (POWER_SIZING.md §2.5). |
| Thermal coupling | `smo_simulator/models/tcs_basic.py`; `tcs.yaml` (battery node, heaters, dissipation shares, wing panel nodes) | Battery temperature, thermostat heater duty, battery heat (I²R + charge loss) | 6, 7, 12 | Array temperature for EPS is a constant 65 °C (`array_temp_sunlit_c`), not yet wired to the wing nodes. |
| FDIR and monitoring | `configs/eosat1/subsystems/fdir.yaml`, `fdir/fault_propagation.yaml`, `monitoring/s12_definitions.yaml`, `simulation.yaml eps.bus_protection / eps.load_shed` | Bus-voltage ladder (UV 28.4, EPS safe 27.7, AOCS safe 26.1, cascade 25.9 V), shed levels, string-yield monitors (70 %, report only), SoC stages | 11 | Ladder fixed for 8 series cells (EOSAT1_EXTENSIONS F1). |
| MCS power displays | `sim/packages/smo-mcs/src/smo_mcs/displays/power_budget.py`; `mcs/limits.yaml` | Operator view of the budget and limits | 16 | — |
| Procedures | `configs/eosat1/procedures/` (undervoltage_loadshed, eps_safe_mode, solar_array_degradation, progressive_load_shed, overcurrent_response; LEOP-007; COM-001 power checkout) | Link from design to the O1 cards | 11, 15, 16 | — |
| Consistency tests | `sim/tests/test_content/test_eps_config_manual_consistency.py`, `test_sim_consistency.py` | Show students how a design baseline is protected by tests | 13 | — |

**Use in the book.** Every EOSAT-1 generation and load figure quoted from the simulator is produced by
`power_budget.py` and logged in NUMBERS.md with an independent closed-form check (`analysis/00_baseline_check.py`
reproduces generation within 1.6 %). Problems ask students to run the simulator with failure injections (lost
string, stuck SADA, failed cell) and compare with their hand calculations.

## 2. New C2O tools

Two packages are proposed. They cover what the simulator does not model (I–V physics, strings and diodes,
radiation degradation, battery equivalent circuit and ageing) and give students a design tool that is independent
of the operational simulator, so one can check the other.

### 2.1 `tools/eps_sizing/` — energy balance, array sizing and I–V

- **Purpose.** Size and check a CubeSat EPS from mission inputs: orbit geometry and eclipse over a year, attitude and
  projected area per face, cell I–V from datasheet parameters, string and bypass-diode behaviour under partial
  shading, temperature and radiation degradation, array-to-bus architecture (DET with shunt, series MPPT,
  battery-clamped or regulated bus), mode power budgets and margins by phase.
- **Inputs (YAML).** `orbit:` (altitude or TLE mean motion, inclination, LTAN); `attitude:` (named profiles: nadir with
  tracked wings, Sun-pointing, tumbling); `array:` (faces, areas, cell type parameters Voc/Vmp/Jsc/Jmp and temperature
  coefficients, cells per string, strings per section, diode drops, coverglass); `environment:` (equivalent fluence or
  remaining-factor table); `loads:` (modes, unit powers, duty cycles); `architecture:` (DET/MPPT, converter
  efficiencies, bus window); `margins:` (policy: ECSS system margin, GSFC Table 1.06-1). An EOSAT-1 input file is
  generated from `sim/configs/eosat1/` by a loader so that no value is copied by hand.
- **Method.** Analytic β and cylindrical/conical eclipse (cross-checked against the simulator propagator);
  closed-form orbit-average projected area per face (as in `analysis/00_baseline_check.py`) plus time-stepped
  integration; single-diode model fitted to four datasheet points (Voc, Isc, Vmp, Imp) with series and shunt
  resistance; string summation with bypass diodes; MPP search; D1 sizing chain (Steps 1–5) for the inverse problem;
  margin report.
- **Open, citable validation benchmarks.**
  1. Cell MPP: reproduce Vmp, Jmp and Pmp of AZUR 3G30-Adv and Spectrolab XTJ Prime from SoA2026 Table 3-1 within
     0.5 %.
  2. Single-diode solution: agree with `pvlib.pvsystem.singlediode` (pvlib v0.16.1) to 1e-6 relative on a parameter
     sweep.
  3. Eclipse fraction and β over a year: agree with `sim/tools/power_budget.py` within 0.01 and 0.5° (current analytic
     result: 0.358–0.370 vs 0.351–0.372; 20.6–30.7° vs 20.8–31.2°).
  4. Sizing chain: reproduce D1's EOSat-3U worked example (21.45 W BOL, 0.0704 m²) exactly.
  5. EOSAT-1 orbit-average generation: agree with power_budget.py within 2 % (current closed form: +1.3 % to +1.6 %).
  6. DET/MPPT comparison: reproduce the DET bus behaviour of Rojas2020 (open access) for its published design point.
- **Chapters.** 2, 3, 5, 8, 9, 12; Appendix C.

### 2.2 `tools/battery_cycling/` — battery equivalent circuit, cycling and ageing

- **Purpose.** Simulate a Li-ion pack through orbits and mission phases: voltage under load, heat, charge control
  (CC–CV, taper, temperature inhibits), DoD per cycle, rainflow cycle counting of irregular profiles, capacity and
  resistance growth (calendar + cycle), cell-failure cases (open, shorted, bypassed) against a bus-protection ladder.
- **Inputs (YAML).** `cell:` (OCV–SoC table, R0, RC pairs, capacity, limits); `pack:` (series/parallel, cell spread,
  heater, BMS limits); `profile:` (power vs time, or a power_budget.py export, or a tools/eps_sizing timeline);
  `ageing:` (model choice and coefficients); `protection:` (voltage levels, shed order).
- **Method.** Thevenin equivalent circuit (R0 + n RC) integrated in time; OCV from table; coulombic and voltage
  efficiency; lumped thermal node; ASTM-style rainflow counting; power-law cycle-life model (D1 fit to Preger2020) and
  a calendar term; Miner-type damage accumulation; optional PyBaMM single-particle model as a physics-based
  reference.
- **Open, citable validation benchmarks.**
  1. Capacity fade of NASA PCoE cells B0005/B0006/B0018 (Saha & Goebel 2007) to within the scatter of the data.
  2. Cycles-to-80 % for the Preger2020 NMC/NCA/LFP sets at 20/60/100 % DoD (batteryarchive.org data).
  3. Discharge curve of the GomSpace 3500 mAh cell (GS-cell, 1500 mA, 2.5 V and 2.95 V cut-offs: 3500/3100 mAh).
  4. Voltage response cross-checked against PyBaMM (SPM/DFN) for a 1C pulse.
  5. EOSAT-1 nominal profile: per-orbit SoC minimum within 1 % of `power_budget.py` when given the same R, OCV and
     efficiencies as eps.yaml.
- **Chapters.** 6, 7, 11, 12, 13, 16; Appendix C.

### 2.3 Analysis scripts in this volume (not tools)

`analysis/` holds the one-off scripts that produce each chapter's numbers (00_baseline_check.py exists; the rest are
listed per chapter in PLAN.md). They call the two tools once these exist and use only stdlib + numpy/scipy/matplotlib
otherwise.

## 3. Requests to other owners (not S3's to build)

- **Simulator (author):** optional upgrade of `eps_basic` to take string voltage from an I–V model and array
  temperature from the TCS wing nodes, and a cell-count-aware battery model (open questions 1, 3, 7).
- **D3:** the trapped-proton/electron spectra for the EOSAT-1 orbit, so S3 computes only the cell response.
- **S2:** wing temperature extremes (EXT-S3-07).
