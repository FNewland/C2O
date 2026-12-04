# V2 — Tools

> **Status 2026-12-03 (reviewer).** As drafted, `launchkit` is not built: its validation cases run through the analysis scripts (Appendix D), random-vibration arithmetic uses V1's `tools/testlevels` (so the `levels` module below is superseded), and the analysis scripts are named `chNN_<topic>.py` rather than the `01_…08_` names in section 3. The table in section 3 is the original plan; `PLAN.md` lists the scripts each chapter uses.

V2 needs no major new tool. It reuses simulator capabilities for the separation-to-first-contact chapter and
proposes one small C2O package, `tools/launchkit/`, for the compliance arithmetic every launch interface needs.
`tools/TOOL_MAP.md` does not exist yet (only `tools/LICENSE` is present on 2026-12-01), so no ownership could be
checked; the test-level functions below are deliberately written to be absorbed by the S1/V1 test-level tool if
that tool is created first.

## 1. Existing simulator capabilities (sim/)

| Capability | Module | V2 use | Chapters |
|---|---|---|---|
| Separation phase state machine (PRE_SEPARATION → SEPARATION_TIMER → INITIAL_POWER_ON → BOOTLOADER_OPS) | `packages/smo-simulator/src/smo_simulator/engine.py` (`_tick_spacecraft_phase`, `configure_separation_state`) | Timer and inhibit timeline; the silent period; the 31.67-min first RF (H4) | 10, 13 |
| EPS model with stowed body panels, battery and load lines | `smo_simulator/models/eps_basic.py`, config `subsystems/eps.yaml`, `simulation.yaml` eps | Power balance of the stowed, tumbling spacecraft in beacon mode (H3); wing deployment energy | 8, 13 |
| Propulsion model, interlocks, arm code, blowdown | `smo_simulator/models/prop_basic.py`, `subsystems/prop.yaml` | Inhibit and interlock chain (X4); MEOP and blowdown (H2) | 9, 10 |
| AOCS detumble from separation rates | `smo_simulator/models/aocs_basic.py`, `subsystems/aocs.yaml` | Tip-off to detumble exit time (X6) | 4, 13 |
| Orbit propagation and contact windows | `packages/smo-common/src/smo_common` (`OrbitPropagator.contact_windows`), `sim/tools/orbit_tools.py`, `sim/tools/pass_gap_analysis.py` | First-pass prediction after separation; effect of the X8 timer; along-track error growth | 13 |
| Power budget over the year | `sim/tools/power_budget.py` | Eclipse fraction for the tumbling balance; reference for the LEOP energy plan | 8, 13 |
| Instructor scenarios / recorder | `smo_simulator/instructor/` | A problem set that starts the simulator in phase 1 and asks students to predict and then fly the first contact | 13 |

## 2. New C2O tool: `tools/launchkit/` (V2-owned, MIT, small)

Python package with a CLI (`launchkit <command> config.yaml`), YAML inputs, pytest tests reproducing the
benchmarks below. Four modules.

| Module | Purpose | Inputs | Method | Open validation benchmark | Chapters |
|---|---|---|---|---|---|
| `dispenser` | Check a CubeSat against a dispenser's limits | Mass, CG offset, envelope, rail length, protrusions (YAML); dispenser library YAML (CDS Rev 14.1, EXOpod Nova 6U/6UXL, J-SSOD) with the source clause per number | Limit table comparison with margins and a compliance matrix in Markdown | Reproduce CDS Table 1/Table 2 and EXOpod Tables 1/2 pass/fail cases; EOSAT-1 H1 (−0.40 kg CDS, +3.60 kg 6UXL) | 4, 5, App A |
| `pressure` | Classify a pressurised system and give required proof/burst | Volume, liquid load, pressure, load and hot temperatures, gas, propellant expansion coefficient; rule set (SpaceX RPUG Tables 5-6/5-7; NASA-STD-5001 factors once verified) | Ideal gas with ullage compression; isentropic and isothermal stored-energy formulas; factor tables | Analytic limits: isentropic energy below pV/(γ−1) and pV ln(p/pₐ); blowdown end pressure reproduces `prop.yaml` 9.33 bar; threshold logic reproduces RPUG Table 5-7. **A published worked stored-energy example from an open range-safety document is still needed** (pending source). | 9 |
| `sepgeo` | Relative motion after separation and recontact check | Orbit (TLE or a, i), Δv vector, times | Clohessy–Wiltshire closed form, checked against numerical two-body integration | CW vs two-body agreement (< 0.1 % at 45 min for 1.5 m/s, H5); textbook limit: along-track drift −6πΔv/n per orbit; O1's 2.2 s period change per m/s | 13 |
| `levels` | Random-vibration spectra arithmetic | ASD breakpoints (YAML) | Piecewise log-log integration for grms; dB offsets; enveloping check between two spectra; Miles' equation for an SDOF response | SpaceX RPUG Table 4-6 overall 5.57 grms; GEVS workmanship 6.8 grms (H6) | 3, 11 |

`levels` is the "S1/V1 test-level tool" mentioned in the series plan. If S1 or V1 builds a test-level tool, V2
will use it and drop `levels`; the two benchmarks above are offered to that tool as validation cases.

The analysis scripts in `analysis/` (starting with `00_baseline_check.py`) are standalone and do not depend on
`launchkit`; once `launchkit` exists, each script will be re-run through it and the results compared, so the tool
and the book check each other.

## 3. Planned analysis scripts (analysis/)

| Script | Computes | Chapter |
|---|---|---|
| `00_baseline_check.py` | H1–H6 (done) | all |
| `01_launch_trade.py` | Weighted trade of rideshare / dedicated / ISS for EOSAT-1 (orbit match, mass, schedule, cost points from SOA26, constraints) | 1 |
| `02_env_levels.py` | MPE vs protoflight vs workmanship spectra, Miles' response for a set of assumed modes (S1 owns first frequencies) | 3 |
| `03_dispenser_fit.py` | Mass, CG, envelope compliance for CDS / EXOpod / J-SSOD | 4 |
| `04_schedule.py` | Launch-campaign timeline and L-x deliverables; battery SoC through storage | 6, 12 |
| `05_pressure.py` | MEOP sensitivity to temperature and fill, stored energy, factors | 9 |
| `06_inhibits.py` | Inhibit-count and fault-tolerance check of the X2/X4 architecture (cut sets of the RF and propellant release paths) | 10 |
| `07_separation.py` | CW geometry, recontact, along-track error growth, first-pass timing with X8 | 13 |
| `08_tumble_power.py` | Stowed tumbling generation vs attitude-rate model; LEOP energy plan to wing deployment | 8, 13 |
