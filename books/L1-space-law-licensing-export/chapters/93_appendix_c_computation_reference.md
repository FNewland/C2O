# Appendix C — Computation Reference and Validation Cases

The volume plan proposed a small C2O tool, `tools/compliance`, with four commands: emission designators, an Article 21 PFD check, a regulatory calendar and a register generator (TOOLS.md §2). When this edition was drafted the series tool map (`tools/TOOL_MAP.md`) had assigned a tool of that name (T20) to L2, *Space Sustainability*, as a debris-mitigation report generator over SpaceCDF, and had recorded that export classification is a document exercise that needs no tool. No `tools/compliance` package existed on 1 December 2026. This book therefore does its computing in short, single-purpose scripts in its `analysis/` folder, one or more per chapter, each written with the standard library, NumPy and PyYAML and, where a model already exists in the series, the MIT-licensed SpaceCDF physics modules. When T20 and a register tool exist, the scripts below are the validation cases they must reproduce.

## C.1 The scripts

Table C.1 lists the analysis scripts, the chapter each serves and the output each writes.

**Table C.1** — Analysis scripts of volume L1 (all in `books/L1-space-law-licensing-export/analysis/`).

| Script | What it computes | Chapters | Output |
|---|---|---|---|
| `00_baseline_check.py` | H1 GSD and swath; H2 emission designators; H3 PFD against Table 21-4 and the E-5 caps; H4 lifetime and disposal Δv; H5 regulatory calendar and the D19 test | all | `00_baseline_check.json`; NUMBERS.md |
| `ch01_authorisation_map.py` | Authorisation map against ECSS phases and D2's reviews; slack from evidence freeze to deadline | 1 | `ch01_authorisation_map.json` |
| `ch02_launching_states.py` | Launching States and liability regime for each launch scenario; claim timelines | 2, 10 | `ch02_launching_states.json` |
| `ch03_registration.py` | Registration orbital parameters by four routes; nodal period | 3, App. E | `ch03_registration.json` |
| `ch04_radio.py` | Designators re-checked; PFD sweep against elevation for each rung and PA level; antenna-pattern sensitivity | 4 | `ch04_radio.json` |
| `ch05_filing.py` | Filing orbital data and bandwidths; Resolution 32 test; ITU/ISED calendar; launch-slip case | 5 | `ch05_filing.json` |
| `ch06_beacon.py` | UHF beacon link budget at 437.5 and 401.5 MHz; beacon duty cycle; CDS timers | 6 | `ch06_beacon.json` |
| `ch07_rsssa.py` | Resolution statement at three altitudes; data volumes and retention; RSSSA calendar; imaging time by jurisdiction | 7 | `ch07_rsssa.json` |
| `ch08_export.py` | Imager, thruster and parts against the USML, CCL and ECL thresholds | 8 | `ch08_export.json` |
| `ch09_regimes.py` | EOSAT-1 against FCC §25.122, UK fees and other regime criteria | 9 | `ch09_regimes.json` |
| `ch10_insurance_mpl.py` | Casualty screening (SpaceCDF), expected third-party loss, comparison with insurance figures | 10 | `ch10_insurance_mpl.json` |
| `ch11_compliance.py` | Project compliance register, RACI consistency, records-retention dates | 11 | `ch11_compliance.json`, `ch11_register.csv` |
| `ch12_debris.py` | Lifetime and disposal (reproduces H4); lifetime against altitude; disposal sizing; SpaceCDF second model; collision probability; disposal reliability; casualty screening | 12 | `ch12_debris.json` |
| `ch13_ops_calendar.py` | Licence-driven operations calendar from T-0 to re-entry; amendment lead times; PFD at the lowest PA level | 13 | `ch13_ops_calendar.json` |
| `ch14_compliance_case.py` | Integrated register (Appendix B), critical path, Gantt rows, specimen values, stale-rule flags | 14, App. B, E | `ch14_compliance_case.json`, `ch14_register.md`, `ch14_register.csv` |
| `review_independent_checks.py` | Second-route recomputation of 25 key results (lifetimes by quadrature and by mean-anomaly averaging, Δv by energy, GSD and swath, PFD excess, bandwidths, dates, casualty and reliability by Monte Carlo) | all | `review_independent_checks.json` |

Each script is run from the repository root with `python3 books/L1-space-law-licensing-export/analysis/<script>.py`. Scripts that depend on another script's output read its JSON file, so the run order is `00_baseline_check`, `ch12_debris` (read by Chapters 9, 10 and 13), Chapters 2 to 8, 10, 9, 13 (read by Chapters 1, 11 and 14), 11, 14 and 1, and finally `review_independent_checks`. Every value the text quotes is logged in `NUMBERS.md` and the chapter files `analysis/NUMBERS_chNN.md`, with its inputs and its independent check.

## C.2 Validation cases

The scripts are checked against benchmarks that a reader can obtain independently. Table C.2 lists the cases and their results on 1 December 2026.

**Table C.2** — Validation cases for the volume's computations.

| Case | Benchmark | Result |
|---|---|---|
| Emission designator formatter | The bandwidth examples printed in RR (2024) Appendix 1 (2.4 kHz → 2K40, 6 kHz → 6K00, 12.5 kHz → 12K5, 180.4 kHz → 180K, 180.5 kHz → 181K, 1.25 MHz → 1M25, 400 Hz → 400H, 25.3 Hz → 25H3) | All eight pass (assertions in `00_baseline_check.py`) |
| 99 % power bandwidth | Numerical integration of the raised-cosine spectrum must give less than (1 + α)Rs | 1.167 Rs < 1.35 Rs: passes |
| PFD at nadir | Hand calculation, SAFE rung, 2 W, 3 dBi: −119.18 dB(W/m²) | Script −119.2: agrees |
| Slant range at 5° | Law of cosines with the Earth-central angle: 2 111.72 km | Script 2 111.7 km: agrees |
| PFD reference-bandwidth limit | For Rs < 4 kHz the excess of SAFE over LOW must equal 10 log₁₀(Rs,LOW/4 kHz) = 9.6 dB | 24.8 − 15.2 = 9.6 dB: passes |
| Table 21-4 transcription | The three segments for 2 200–2 300 MHz, read against the RR 2024 page | Checked by hand on 1 December 2026 |
| Lifetime integrator | Reproduce prop.yaml's 5.0 / 14.2 / 1.5 / 4.2 years and 34.3 m/s | 4.95 / 14.15 / 1.46 / 4.17 years, 34.32 m/s: agrees to the configuration's rounding and with L2's quadrature |
| Lifetime scaling limit | With density scaled by k, lifetime scales by 1/k exactly: 2.857 for k = 0.35 | 2.857: passes (the drafting version's fixed-step Euler gave 2.836 and lifetimes 1.3 % long; replaced by an adaptive Runge–Kutta solver in review) |
| Lifetime closed form | Single-scale-height formula must exceed the integrated value at 513 km | 5.29 > 4.95 years: passes |
| Disposal Δv | Linearised and angular-momentum routes | 33.94 (1.1 % low) and 34.32 m/s: passes |
| Second lifetime model | SpaceCDF NRLMSIS 2.1 model, independent density table | Natural decay 6.95–15.03 years by cycle-26 case; reported, not forced to agree |
| Casualty screening | Product of debris casualty area and population density | 1.9189 m² × 14 km⁻² = 2.686 × 10⁻⁵: agrees; same as Chapter 10 |
| Calendar arithmetic | Interval checks: T-0 − API preferred date = 730 days; notice to end of operational life ≥ six months; 60-day final report | 730, 182 and 60 days: pass |
| End-of-life obligations | Reproduce the rows of O1 Table 19.2 from the Chapter 13 rules | Eight of the nine O1 rows appear in Tables 13.2–13.4 (passivation is carried by the cards, Table 12.7); five obligations added (Table 13.4) |
| Register totals | Count by status equals the number of entries | 44 = 44: passes |

*[Source: analysis scripts and their JSON outputs; NUMBERS.md; NUMBERS_ch12.md; NUMBERS_ch13.md]*

## C.3 What the scripts do not do

The scripts compute numbers and dates; they do not decide anything that belongs to a person. They do not classify items for export (Chapter 8 gives the decision tree and the reasoning; the determination is the export office's). They do not decide which version of a rule applies when the regulator's text is ambiguous (the D19 dates and the "controlled re-entry" wording are computed both ways and flagged). They do not replace the tools a regulator names: the collision and environment assessments of ISED's decisions D1 and D7 need DAS, DRAMA or MASTER, and the casualty estimate needs L2's survivability analysis. Every output that carries a regulatory consequence is labelled "as of 1 December 2026" and "not legal advice" where it is printed.
