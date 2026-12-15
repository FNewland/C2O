# Appendix D — Review Packs and Earned Value: User Guide and Validation Cases

This appendix specifies the review-pack and earned-value functions of the series' tool `review_pack` (tool T2 in the C2O tool map, owned by D2 and used by V1; TOOLS.md of this volume proposed it as `reviewpack`). The tool was built in December 2026 and is in `tools/review_pack` with its tests and a validation file; this appendix was written before the build, as its specification, and the tool's `README.md` governs the command line where it differs from section D.5. Chapters 9 and 11 compute their review and earned-value numbers with the volume's analysis scripts, and the tool's tests must reproduce them.

## D.1 Purpose

`review_pack` assembles the data pack for any project review (ECSS SRR to MCR, or NASA MCR to DRR, Appendix E) from the controlled files of a project kept in Git: the gate criteria with links to their evidence, requirement and verification status from `se_trace` (Appendix B), budget margins from the margin tracker (Appendix C), the risk register, the open RIDs, nonconformances, deviations and waivers, an earned-value status page, and a list of stale results. It writes the pack as Markdown, rendered to PDF or HTML in the series' style, and a RID sheet in CSV for the reviewers.

## D.2 Inputs

- **Review type and baseline tag**, for example `--review PDR --baseline d2-pdr-2024-07-15`.
- **Gate criteria** (`gates/<review>.yaml`), starting from SpaceCDF's `configs/gate_exit_criteria.yaml` and extended with QR, AR, ORR, FRR, LRR, CRR, ELR and MCR from ECSS-M-ST-10C Rev.1 §4.4.3 and NPR 7123.1D Appendix G. Each criterion names the evidence that answers it.
- **`risks.yaml`**, **`rids.yaml`**, **`ncr.yaml`** (or one open-item list with a type field, as the tailored plan of Chapter 15 keeps).
- **`evm.yaml`**: budget at completion (BAC), time-phased planned value (PV) by month and WBS element, earned value (EV) and actual cost (AC) to date.
- **Result files** from any tool run with `--format json`, each with the hash of the inputs it was run on.

## D.3 Earned value

The tool computes the indicators of the NASA EVM Implementation Handbook (Chapter 11) [NASA-EVM]:

$$CV = EV - AC, \qquad SV = EV - PV$$

$$CPI = \frac{EV}{AC}, \qquad SPI = \frac{EV}{PV}$$

and three estimates at completion,

$$EAC_{CPI} = \frac{BAC}{CPI}, \qquad EAC_{budget} = AC + (BAC - EV), \qquad EAC_{comp} = AC + \frac{BAC - EV}{CPI \cdot SPI}$$

with the variance at completion $VAC = BAC - EAC_{CPI}$, the to-complete performance index

$$TCPI = \frac{BAC - EV}{BAC - AC}$$

and a schedule forecast, both by $T/SPI$ and by earned schedule as Chapter 11 develops it.

## D.4 Stale results

A result is stale when the hash of the inputs it was produced from no longer matches the controlled configuration at the review's baseline tag. The pack lists every stale result with the VCD lines that rest on it (Chapter 13 §13.4.3). An analysis that runs in continuous integration is never stale; one run by hand months ago often is, and the list shows the board which evidence it should not rely on.

## D.5 Command line (proposed)

```
c2o-review_pack build  --review PDR --baseline d2-pdr-2024-07-15 --out packs/PDR/
c2o-review_pack evm    --input evm.yaml --month 15 --format md
c2o-review_pack stale  --results results/ --eosat1 sim/configs/eosat1
```

## D.6 Validation cases

**Table D.1** — Validation cases for the review-pack and earned-value functions, with the script that produces the expected result today.

| Case | Inputs | Expected result | Produced today by |
|---|---|---|---|
| D-1 EVM indicators at month 15 | BAC 1 256 kCAD; PV 691, EV 603, AC 703 kCAD (X-11) | CV −100.5, SV −87.9 kCAD; CPI 0.857; SPI 0.873 | `analysis/00_baseline_check.py` (H5); `analysis/ch11_cpm.py` (11D) |
| D-2 Estimates at completion | as D-1 | EAC 1 465 (CPI), 1 356 (budget), 1 576 (composite) kCAD; VAC −209.3 kCAD | as D-1 |
| D-3 To-complete index | as D-1 | TCPI 1.182 | as D-1 |
| D-4 Schedule forecast | 31-month plan, SPI 0.873 | 35.5 months by T/SPI (slip 4.5 months) | as D-1 |
| D-5 Algebraic identity | as D-1 | AC + (BAC − EV)/CPI = BAC/CPI = 1 465 kCAD | `analysis/00_baseline_check.py` (H5) |
| D-6 PDR pack outcome | EOSAT-1 PDR margins, requirement status, risks, scorecard | mass margin −24.7 % (allocation needed 14.96 kg); power 41.2 %; ΔV +288.6 m/s (EOSAT-1 rule), +278.7 m/s (ESA rule) with the iodine thruster; 1 critical and 3 high risks; outcome GO WITH ACTIONS | `analysis/ch09_reviews.py` (9A) |
| D-7 VCD page at AR | 30-line VCD of Chapter 13 | 20 due, 14 closed, 6 open, 3 in orbit | `analysis/ch13_verification.py` (13A); `analysis/ch09_reviews.py` (9B) |
| D-8 Byte-identical rebuild | unchanged baseline | regenerated pack identical to the previous one | to be written with the tool |
| D-9 Stale result | `power_budget.py` result hashed on one configuration, then one EPS line changed | result listed as stale with SR-PWR-001 and SR-PWR-002 | to be written with the tool |

*[Source: the scripts named in the table; NUMBERS.md H5; Chapters 9, 11 and 13]*

## D.7 What a pack cannot do

A complete and current review pack makes a review possible, and the review still has to be held by people who read it. Chapter 9 estimates the reading time a pack of EOSAT-1's size needs from its board, and Chapter 16 shows, from the Genesis report, what a review that checks the presence of evidence without examining it misses. The tool can show the board where the evidence is thin (stale results, open lines, margins outside the envelope); the board still has to look.
