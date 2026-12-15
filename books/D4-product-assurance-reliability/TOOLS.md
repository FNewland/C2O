# D4 — Tools

What *Product Assurance and Reliability* needs from software: the simulator and SpaceCDF capabilities that already exist in this repository, and three new C2O tools. When this file was written (2026-12-01) `tools/TOOL_MAP.md` did not exist and `tools/` held only `LICENSE`.

**Status, 15 December 2026.** The tool map now exists and assigns this volume one package, T13 `tools/dependability`, which joins the three proposals of section 2 (`c2o-rbd`, `c2o-fmeca`, `c2o-derate`). It is built, with source, tests, a README and a VALIDATION file. Section 2 is kept as the record of what the volume asked for; the tool's README governs names, commands and file formats.

## 1. Existing capabilities used by the volume

### 1.1 Simulator (`sim/`)

| Module | What D4 uses it for | Chapters |
|---|---|---|
| `sim/packages/smo-simulator/src/smo_simulator/failure_catalog.py`, `failure_spec.py`, `failure_manager.py` | The catalogue of injectable failures per subsystem (each model's `FAILURE_SPECS`); used to check that every FMECA failure mode with a simulated counterpart can be injected, and to fly the FMECA's "effect" column on the simulator | 5, 6 |
| `sim/packages/smo-simulator/src/smo_simulator/fdir.py` with `configs/eosat1/subsystems/fdir.yaml` | Threshold FDIR rules (level, action, `min_phase`, `threshold_ref`) — the detection and compensation columns of the FMECA | 5, 14 |
| `configs/eosat1/fdir/fault_propagation.yaml` and `fdir/procedures/*.yaml` | Cascade model (e.g. `eps_undervoltage` → AOCS safe, payload off, heaters standby) and load-shed stages; source for Fig 5.3 and the HSIA example | 5, 6 |
| `sim/packages/smo-simulator/src/smo_simulator/scenario_engine.py`, `scenario_scoring.py` | Running failure scenarios to demonstrate detection and recovery times (verification of FMECA claims by demonstration) | 5, 15 |
| `sim/tools/failure_symptoms.py` | Symptom tables per failure, used to check the FMECA "detection" column against what telemetry actually shows | 5 |
| `sim/tools/power_budget.py` | Orbit-average generation and load profiles; rerun with one wing removed to replace the estimate in H1 (one-wing 1-of-2 assumption) | 3 |
| `sim/packages/smo-simulator/src/smo_simulator/models/eps_basic.py`, `obdh_basic.py`, `ttc_basic.py` | Bus-voltage envelope (derating inputs), watchdog/reboot behaviour (SEFI mitigation), transponder auto-switch (coverage model) | 3, 10, 11 |

### 1.2 SpaceCDF (`design/`)

| Module | What D4 uses it for | Chapters |
|---|---|---|
| `design/packages/spacecdf-server/src/spacecdf_server/services/reliability_model.py` | Existing RBD with k-of-n, one-shot events, dormant ratio and mission-success horizon; D4's baseline (H1) uses the same conventions so the two agree | 3, 4 |
| `design/configs/reliability_rates.yaml` | C2O planning FIT table and dormant ratio (X2, X3) | 2–6 |
| `design/packages/spacecdf-server/src/spacecdf_server/services/fmeca.py`, `fmeca_library.py`, `fmeca_closure.py` | Default CubeSat failure-mode library, worksheet and closure tracking. Note: `fmeca.py` scores severity, occurrence and detection 1–5 and computes an RPN, while ECSS-Q-ST-30-02C uses severity 1–4 × probability 1–4; the D4 FMECA tool must support the ECSS scheme and map between them (Ch. 5.6) | 5 |
| `design/packages/spacecdf-agents/src/spacecdf_agents/tier2/reliability.py` | Tier-2 "FMECA-lite" agent with heritage rates per subsystem and a fixed redundancy factor; D4 Chapter 4 uses it as an example of a parametric shortcut and shows where it departs from a block-level model | 4 |

## 2. New C2O tools

All three follow the brief's pattern: a small MIT-licensed Python package in `tools/<name>/` with a README, a CLI, YAML inputs, and tests that reproduce published or closed-form benchmarks. To avoid two implementations of the same mathematics, the RBD and FMECA tools should either become the engine SpaceCDF calls or be extracted from SpaceCDF's services (author's decision).

### 2.1 `tools/c2o-rbd/` — reliability block diagram, fault tree and life-data calculator

- **Purpose.** Compute system reliability for series, parallel, k-of-n, cold-standby (dormant rate, switching coverage), one-shot and β-factor common-cause blocks; minimal cut sets and top-event probability for fault trees; Weibull fitting (rank regression and MLE with right censoring) and zero-failure demonstration test sizing.
- **Inputs.** YAML: blocks (type, FIT or MTBF or Weibull β/η, one-shot probability, arrangement, k, n, dormant ratio, coverage, β), mission time; or a fault tree (gates and basic events); or a life-data table (times, censoring flags).
- **Method.** Closed-form evaluation recursively over the block tree; Monte Carlo check mode (seeded); cut sets by top-down Boolean expansion with absorption; Weibull MLE by Newton iteration on the profile likelihood; χ² and success-run formulas for demonstration tests.
- **Validation benchmarks (open, citable).**
  1. D1, *Concurrent Spacecraft Design* §15.4.6 (CC BY 4.0): 3 wheels at R = 0.98 in series → 0.941; 3-of-4 → 0.9977.
  2. Closed-form cold-standby identities: $d \to 0$ gives $e^{-\lambda t}(1+\lambda t)$; $d = 1$ equals hot parallel (H2: 0.99924 and 0.99850 for 1500 FIT over 26 298 h).
  3. RBD–fault-tree equivalence on the EOSAT-1 command-link branch (Chapter 6): $1 - R_{\mathrm{RBD}}$ equals the exact top-event probability to 10⁻⁹.
  4. Weibull: the GSFC CubeSat fit (KAMINSKIY-GSFC-2015, β = 0.54, η = 200.25 d) — reproduce its reported median relationship and recover the parameters from synthetic censored data drawn from it within their confidence bounds; cross-check against `scipy.stats.weibull_min.fit` on uncensored samples.
  5. Pending verification: worked examples in the NASA *Fault Tree Handbook with Aerospace Applications* (2002) and NIST/SEMATECH e-Handbook ch. 8 (SOURCES.md §C).
- **Chapters.** 2, 3, 4, 6, 7, 16; Appendix C.

### 2.2 `tools/c2o-fmeca/` — ECSS FMECA worksheet

- **Purpose.** Build, check and export FMEA/FMECA worksheets in the ECSS-Q-ST-30-02C format, produce the critical-item list and single-point-failure list, and trace each failure mode to its detection and compensating provision in a spacecraft's configuration.
- **Inputs.** YAML product tree (items, functions, failure modes, causes, local/system effects, severity 1–4, probability level 1–4 or failure rate and mission time, detection, compensating provision, links to FDIR rule IDs); optional path to `fdir.yaml` and monitoring tables for traceability checks.
- **Method.** Criticality number = severity number × probability number; flag critical items (catastrophic severity, or criticality number ≥ 6, as summarised in D1 §15.4.3 from ECSS-Q-ST-30-02C); optional RPN for comparison; traceability check that each severity 1–2 row cites a detection mechanism that exists in the configuration; export to Markdown/CSV for the book's Appendix B.
- **Validation benchmarks (open, citable).**
  1. ECSS-Q-ST-30-02C criticality rules applied to a small set of rows with hand-computed results (Appendix C).
  2. D1 §15.4.2 example rows (CC BY 4.0) re-scored on the ECSS scale, with the difference to D1's simplified scale reported.
  3. EOSAT-1 traceability: every FDIR rule in `subsystems/fdir.yaml` appears as a detection in at least one FMECA row, and every severity 1–2 row maps to an existing rule or S12 monitor (check passes or lists the gaps).
- **Chapters.** 5, 6, 14, 15; Appendix B, C.

### 2.3 `tools/c2o-derate/` — parts derating checker

- **Purpose.** Check a parts list against a derating table for voltage, current, power and junction temperature at the worst-case operating point, and report stress ratios, failures and required waivers.
- **Inputs.** YAML derating table (part family → parameter → factor, temperature limits; tables transcribed by the user from ECSS-Q-ST-30-11C Rev.2 or EEE-INST-002, with the clause cited per row); YAML parts list (part, family, ratings, applied stresses or a link to the node voltage/temperature); worst-case environment (bus voltage limits, unit temperatures).
- **Method.** Stress ratio = applied/rated; compare with factor; junction temperature from case temperature plus $\theta_{JC}\,P$; report per part and per board.
- **Validation benchmarks (open, citable).**
  1. EEE-INST-002 Table 4 worked rule: ceramic capacitor (CCR/CKS/CKR/CDR) factor 0.60, so a 100 V part may see 60 V (DC + peak AC ripple); the checker reproduces it.
  2. EOSAT-1 bus case H5: 34.0 V worst bus → 56.7 V minimum rating → 63 V part at stress ratio 0.54.
  3. MSFC-STD-3012A Appendix A derating criteria (to be transcribed in the chapter pass; the tool must reproduce one example per part family).
- **Chapters.** 10, 13; Appendix C.

## 3. What is not a tool

Hazard analysis, the PA plan, NCRs, the critical-item list and the declared lists (DCL, DML, DPL) are documents. Chapters 1, 8, 9, 12 and 15 provide templates (Appendix D) and small checking scripts in `analysis/` (for example `09_dcl_check.py`, `12_dml_check.py`), not packages.
