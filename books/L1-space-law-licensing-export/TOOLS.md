# L1 — Tools

What volume L1 needs from software. L1 is a regulatory volume, so most of its "analysis" is the disciplined assembly of facts, dates and obligations; only a few checks are numerical. The plan is to reuse what the simulator and SpaceCDF already do and to build one small C2O tool, `tools/compliance/`, that turns a mission description into a dated compliance register and runs the three numerical regulatory checks. The tool must never present a classification or a legal conclusion as a determination: its outputs are worksheets for an engineer and a compliance office.

`tools/TOOL_MAP.md` does not exist in the repository yet (only `tools/LICENSE`). Before `tools/compliance/` is created, the editor should confirm that no other volume (L2, *Space Sustainability*, in particular) claims the debris checks; L1's tool calls L2's or SpaceCDF's debris code rather than duplicating it.

---

## 1. Existing capabilities used by L1

| Capability | Where | What L1 uses it for | Chapters |
|---|---|---|---|
| TTC link model and margin ladder | `sim/packages/smo-simulator` (`TTCBasicModel.link_margin_for`), `sim/tools/link_budget_ladder.py` | Margins at NOMINAL, from which the Article 21 back-off headroom is computed (NUMBERS.md H3) | 4 |
| Orbit propagation and contact windows | `sim/packages/smo-common` (`OrbitPropagator.contact_windows`), `sim/tools/orbit_tools.py`, `sim/tools/pass_gap_analysis.py` | Elevation statistics per station for the PFD-versus-elevation exposure; which stations (and so which countries) see EOSAT-1 and how often | 4, 7 |
| Propulsion model and disposal procedure | `sim/configs/eosat1/subsystems/prop.yaml`; procedures `nominal/eol_disposal.md`, `eol_passivation.md`, `eol_transmitter_shutdown.md`, `eol_close_out.md` (NOM-014, EOL-001…003) | The disposal plan an ISED and RSSSA application describes; emission cessation (RR No. 22.1) flown on the simulator | 6, 12, 13 |
| Telecommand catalogue | `sim/configs/eosat1/commands/tc_catalog.yaml` (`TTC_PA_OFF`, `TTC_BEACON_TX_OFF`, `EPS_TRANSPONDER_TX`) | Evidence for the "positive command to re-enable" and telecommand shut-down requirements (IARU-CTRL; RR 22.1) | 6 |
| SpaceCDF debris model | `design/packages/spacecdf-common/src/spacecdf_common/physics/debris.py` (`estimate_orbital_lifetime`, `compute_debris_compliance`, `reentry_casualty`); agent `spacecdf_agents/tier2/debris.py` (`DebrisComplianceAgent`) | Lifetime and casualty-risk figures for the debris section of a licence application (cross-check of NUMBERS.md H4; E-6) | 12 |
| SpaceCDF requirements model and ReqIF export | `spacecdf_common/models/requirement(s).py`; `spacecdf_agents/exporters/reqif/` | Regulatory requirements written as "shall" statements and traced to verification evidence, exported to a requirements tool | 1, 14 |
| CubeSat standards model | `spacecdf_common/models/cubesat_standards.py` | CDS-derived launch-provider constraints (RF inhibits, deployment timers) that a licensing package must evidence | 6, 9 |
| Simulator itself, as an export-control case | the whole of `sim/` | ECL 1-9.A.4.f.2 controls simulators "specially designed for verification of operational procedures" and ECCN 9A515.b controls training simulators; the open-source, published simulator is the worked example of the public-domain and published-software releases | 8, 11 |

## 2. New C2O tool: `tools/compliance/` (MIT licence)

Small Python package, CLI `c2o-compliance`, YAML inputs, tests reproducing open benchmarks. Four commands.

### 2.1 `c2o-compliance designator` — emission designators

- **Purpose.** Necessary bandwidth and RR Appendix 1 emission designator for each link of a mission.
- **Inputs.** YAML per link: bit rate, frame overhead, coding chain (convolutional rate, RS), modulation, roll-off, or a measured 99 % bandwidth.
- **Method.** Symbol-rate chain as in `analysis/00_baseline_check.py`; (1+α)Rs and numerically integrated 99 % bandwidth; Appendix 1 formatting with round-half-up; class symbols chosen from a small table (G1D, G7D, F1D, …) with the user confirming.
- **Validation benchmark (open).** The eight bandwidth examples printed in RR (2024) Appendix 1 §2 footnote 1 (2.4 kHz → 2K40, 12.5 kHz → 12K5, 180.5 kHz → 181K, 1.25 MHz → 1M25 …), already passing in the baseline script; ITU-R SM.1138-3 formula examples once SM.1138 is verified (T).
- **Chapters.** 5 (application), 4 (as input to PFD).

### 2.2 `c2o-compliance pfd` — Article 21 power flux-density check

- **Purpose.** PFD at the Earth's surface against RR Table 21-4 versus elevation, and the maximum power per mode that complies.
- **Inputs.** Altitude (or orbit file), EIRP per mode, antenna pattern (constant gain or a gain-versus-off-boresight table with attitude), symbol rate and spectrum shape, band.
- **Method.** Free-space spreading over slant range; worst 4 kHz (or the table's reference bandwidth) from the spectrum shape; limit piecewise from a data file of Table 21-4 rows (band, service, three angle segments, reference bandwidth), each row tagged with the RR edition.
- **Validation benchmark (open).** (i) Table 21-4 values transcribed from RR 2024 and checked by a test that prints them against the page; (ii) hand-calculated nadir case (NUMBERS.md H3, −119.18 dB(W/m²)); (iii) limiting case Rs < reference bandwidth; (iv) a published small-satellite PFD analysis from an ITU-R report or an FCC application exhibit, to be selected (T).
- **Chapters.** 4, 5.

### 2.3 `c2o-compliance calendar` — regulatory calendar

- **Purpose.** Back-schedule every filing and decision from launch (or forward from today), with the governing rule and its date of currency.
- **Inputs.** Mission YAML (launch date, bringing-into-use, jurisdictions, services, Earth-imaging yes/no, US content yes/no); a rules YAML per jurisdiction, each rule with source key, version and "as of" date (e.g. RR 9.1 seven/two years; RR 11.25 three years; RR 11.44 seven years; CPC-2-6-02 six-month filing window and 126-day standard; N2 60 days; RSSSA 180 days; ISED D19 applicability).
- **Method.** Interval arithmetic on dates; critical-path report; flags rules whose "as of" date is older than a set age (default 12 months) so a stale rule cannot pass silently.
- **Validation benchmark (open).** EOSAT-1 calendar in NUMBERS.md H5 (dates checked by hand); the RR No. 9.1/11.44 example timelines in the ITU-R Handbook on Small Satellites (ITU-HDB65), to be extracted (T).
- **Chapters.** 5, 7, 14.

### 2.4 `c2o-compliance register` — compliance register and checklist generator

- **Purpose.** The "compliance checklist generator" of the volume brief: from the mission YAML, produce the list of authorisations and obligations (treaty-derived, national, export, launch-provider), each with owner, evidence, lifecycle phase by which it must close (ECSS review gate), and source key; export as Markdown, CSV and ReqIF (through SpaceCDF's exporter).
- **Inputs.** Mission YAML; rules library (YAML) for Canada, the US and the UK, each rule dated and sourced to SOURCES.md keys; an export bill of materials with country of origin and the classification the user has determined.
- **Method.** Rule-based applicability (if Earth-imaging and operated from Canada → RSSSA licence; if US-origin 9A515 content and foreign launch → EAR licence or exception check; …); no inference beyond the encoded rules; every output line carries "as of" and "not legal advice".
- **Validation benchmark (open).** Reproduce O1's Table 19.2 (end-of-life obligations for a Canadian-licensed LEO EO satellite) and D1's Table 3.1 register rows from the EOSAT-1 YAML; reproduce the application content list of GAC-RSSSA-GUIDE and of ISED-CPC-2-6-02 §§ on application contents as checklists, item for item.
- **Chapters.** 1, 11, 14, Appendix B.

### Non-goals

No export-classification engine (classification is a reasoned determination by a person, supported by the decision tree printed in Ch 8); no legal advice; no debris physics of its own (calls SpaceCDF or L2's tool).

## 3. Analysis scripts in `analysis/` (volume-local)

| Script | Purpose | Status |
|---|---|---|
| `00_baseline_check.py` | Headline numbers H1–H5 | Written and run 2026-12-01 |
| `01_launching_states.py` | Enumerates launching States and the liability regime for each EOSAT-1 launch scenario (Ch 2, 10) | Planned |
| `02_pfd_sweep.py` | PFD versus elevation with a patch pattern and attitude (refines H3; Fig 4.3) | Planned |
| `03_reg_calendar.py` | Gantt data for the regulatory calendar (Fig 14.1) | Planned (later replaced by the tool) |
| `04_insurance_mpl.py` | Order-of-magnitude third-party loss and insurance comparison across regimes (Ch 10), using casualty expectation from E-6 | Planned |
| `05_footprint_jurisdiction.py` | Imaging opportunities over each jurisdiction and over RSSSA-relevant areas per day, from the propagator (Ch 7) | Planned |
