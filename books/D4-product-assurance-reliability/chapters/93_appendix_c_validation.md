# Appendix C — Validation Cases for the Dependability Calculations

The series' tool map assigns a dependability tool (FMECA worksheet, reliability block diagram, parts count and derating checks) to this volume as package T13, `tools/dependability`, under the MIT licence (`tools/TOOL_MAP.md`). When this edition was drafted the tool had not been built, so the book's worked examples use the volume's own analysis scripts. This appendix fixes the validation cases those scripts pass today and that the tool must pass when it is built: each case gives its inputs, an expected value from an independent route (a closed form, a published benchmark or a second implementation), the value the scripts produce, a tolerance and the result. The harness `analysis/chC_validation.py` runs the upstream scripts as separate programs and prints the table; all 20 cases pass.

## C.1 How the cases are chosen

The tool map's principles ask for at least one published open benchmark per method and an independent second route for every computed number. The cases below follow that rule. The second routes are of four kinds.

- **Published benchmark.** A value printed in an open source: D1, *Concurrent Spacecraft Design* §15.4.6 (CC BY 4.0) for the reaction-wheel example; the GSFC CubeSat data analysis for the Kaplan–Meier median; EEE-INST-002 and MSFC-STD-3012A for derating values.
- **Closed form.** A limit or identity the method must reproduce exactly, such as the cold-standby limits of Appendix A.3.
- **Second method.** A Monte Carlo simulation of the same logic, compared with the closed form within four standard errors.
- **Second implementation.** An independent code, such as `scipy.stats.weibull_min.fit`, or the simulator's own consistency check.

## C.2 The cases

**Table C.1** — Validation cases, expected values, values produced by the volume's scripts, tolerances and results.

| Case | What is checked | Expected | Produced | Tolerance | Result | Independent route |
|---|---|---|---|---|---|---|
| C-RBD-1 | 3 wheels in series, $R$ = 0.98 | 0.941 | 0.941 | 0.0005 | Pass | D1 §15.4.6 |
| C-RBD-2 | 3-of-4 wheels, $R$ = 0.98 | 0.9977 | 0.9977 | 0.00005 | Pass | D1 §15.4.6 |
| C-RBD-3 | Cold pair, $d \to 0$: $e^{-\lambda t}(1 + \lambda t)$, 1500 FIT, 26 298 h | 0.999242 | 0.999242 | $10^{-12}$ | Pass | Closed form |
| C-RBD-4 | Cold pair, $d$ = 1, equals hot parallel | 0.998504 | 0.998504 | $10^{-12}$ | Pass | Identity |
| C-RBD-5 | Cold pair, $d$ = 0.1, closed form vs Monte Carlo | 0.999167 | 0.999170 | $2.9 \times 10^{-5}$ (4σ) | Pass | Second method |
| C-RBD-6 | EOSAT-1 18-block mission RBD vs Monte Carlo | 0.830295 | 0.83005 | 0.0024 (4σ) | Pass | Second method |
| C-FTA-1 | Command-link fault tree: exact top event vs $1 - R$ of the equivalent RBD | 0.00449721 | 0.00449721 | $10^{-9}$ | Pass | RBD–FT equivalence |
| C-FTA-2 | Rare-event approximation bounds the exact value from above | true | true | — | Pass | Boolean algebra |
| C-FTA-3 | Dynamic (cold-spare) top event vs Monte Carlo | 0.0025085 | 0.0024764 | $7 \times 10^{-5}$ (4σ) | Pass | Second method |
| C-LIFE-1 | Weibull MLE 90 % interval covers the seeded $\beta$ = 0.54 | true | true | — | Pass | Seeded synthetic data |
| C-LIFE-2 | Weibull MLE 90 % interval covers the seeded $\eta$ = 200.25 d | true | true | — | Pass | Seeded synthetic data |
| C-LIFE-3 | Uncensored Weibull MLE $\beta$ vs SciPy | 0.573009 | 0.573009 | $10^{-4}$ | Pass | Second implementation |
| C-LIFE-4 | Success run, $R$ = 0.98, $C$ = 0.90 | 114 | 114 | 0 | Pass | $\ln 0.1/\ln 0.98 = 113.97$ |
| C-LIFE-5 | GSFC Weibull median vs reported Kaplan–Meier median | 110 d | 101.6 d | 11 d (10 %) | Pass | KAMINSKIY-GSFC-2015 |
| C-DER-1 | Ceramic capacitor: voltage a 100 V part may see | 60 V | 60 V | — | Pass | EEE-INST-002 (factor 0.60) |
| C-DER-2 | EOSAT-1 bus 34.0 V: minimum capacitor rating | 56.67 V | 56.67 V | 0.005 V | Pass | 34.0/0.60 |
| C-DER-3 | 24 AWG conductor in 18-wire bundle, 150 °C wire | 1.5275 A | 1.5275 A | $10^{-9}$ | Pass | MSFC-STD-3012A |
| C-FMECA-1 | Criticality rule on six hand-scored rows | 6 correct | 6 correct | 0 | Pass | Hand computation |
| C-SW-1 | FDIR table field and `threshold_ref` discrepancies | 0 | 0 | 0 | Pass | Simulator start-up check |
| C-SW-2 | CRC-16 undetected random-error probability | $1.52588 \times 10^{-5}$ | $1.52588 \times 10^{-5}$ | $10^{-15}$ | Pass | Definition |

*[Source: `analysis/chC_validation.py`, which runs `00_baseline_check.py`, `ch06_fta.py`, `ch07_life_test.py`, `ch13_harness.py` and `ch14_sw_audit.py` with `--json`.]*

The six FMECA rows of case C-FMECA-1 apply the rule used in Chapter 5 (severity category 1–4 mapped to severity number 4–1, criticality number = severity number × probability number, critical if catastrophic or criticality number ≥ 6): (severity 1, PN 1) critical; (2, 2) critical with CN 6; (3, 2) not critical with CN 4; (3, 3) critical with CN 6; (4, 4) not critical with CN 4; (2, 1) not critical with CN 3.

## C.3 What the cases do not cover

Three gaps remain for the tool's own test suite.

1. **Published fault-tree benchmarks.** The NASA *Fault Tree Handbook with Aerospace Applications* contains worked examples suitable as benchmarks, but it had not been verified for this volume when the cases were fixed (SOURCES.md §C), so the fault-tree cases rest on the RBD equivalence and Monte Carlo only.
2. **Parts-count prediction.** No open handbook model was verified for this edition (MIL-HDBK-217F and FIDES remain in SOURCES.md §C), so no parts-count benchmark is included; the tool's `partscount` command should be validated against the handbook it implements once that handbook is verified.
3. **ECSS-Q-ST-30-11C Rev.2 tables.** The derating cases use EEE-INST-002 and MSFC-STD-3012A values. A tool implementing the ECSS tables should reproduce one example per part family from that standard, with the clause cited.

## C.4 Using the cases

A reader can rerun the whole set with

```
python3 analysis/chC_validation.py
```

from the volume folder; the script exits after printing one line per case and a count of passes. When the tool is built, the same cases go into its `benchmarks/` folder as YAML files with the citation, URL and date checked that the tool map requires, and `c2o-dependability validate --report md` should print a table that matches Table C.1.
