# D4 — Number log, Chapter 12 (materials and processes)

Script: `analysis/ch12_materials.py` (run 2026-12-01). Data: `analysis/data/ch12_eosat1_dml.yaml` (GSFC Outgassing Database records, queried 2026-12-01 through the public search page's data service). Labels as NUMBERS.md.

## Inputs

| Input | Value | Source | Label |
|---|---|---|---|
| CDS limits | TML ≤ 1.0 %, CVCM ≤ 0.1 % | CDS-R14.1 §2.1.7.1–2 | published |
| ECSS limits | RML < 1.0 %, CVCM < 0.10 %; RML = TML − WVR | ECSS-Q-ST-70-02C cl. 5.5.3.1, 3.2.6 | published |
| Screening test | 24 h at 125 °C, collector 25 °C | ECSS-Q-ST-70-02C | published |
| Material TML/CVCM/WVR | Table 12.1, with record IDs | GSFC-OUTGASSING-DB | published |
| Material masses | Table 12.1 | — | [A] A12-1 |
| FPA envelope | setpoint −20..0 °C, default −15 °C; uncooled max 12.5 °C; alarm −25.5/+17.5 °C | `tcs.yaml` | config |
| Decontamination target | +50 °C (typical) | `manual/09_command_reference.md`; `tcs_basic.py` default | config |
| Galvanic codes | subset | ECSS-Q-ST-70C-R2 Table 5-1 | published |

## Results

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| Pass both / ECSS only / CDS only / neither | 9 / 2 (M11, M14) / 0 / 4 (M07, M08, M10, M15) | — | [C] | Row-by-row hand check of Table 12.1 |
| RML values (examples) | M07 1.32, M08 4.09, M11 0.85, M14 0.83 | % | [C] | TML − WVR |
| Rejected on CVCM | M10, M15 | — | [C] | CVCM ≥ 0.10 % |
| Condensable inventory (retained 13) | 30.9 | mg | [C] | Hand sum in §12.6.1 |
| Top three | M01 15.0, M02 5.0, M09 4.0 | mg | [C] | mass × CVCM |
| FR-4 share | 0.485 | — | [C] | 15.0/30.9 |
| Near-FPA condensable | 2.4 | mg | [C] | M03 + M04 + M05 + M07 + M11 = 1.6 + 0 + 0.2 + 0.6 + 0 |
| Bound for CVCM = 0.00 entries | 2.45 | mg | [C] | 0.005 % × (15 + 12 + 10 + 12) g |
| FPA below collector | 40 | K | [C] | 25 − (−15) |
| Decontamination above FPA red-high | 32.5 | K | [C] | 50 − 17.5 |
| P12.6: inventory with 20 g coating; FR-4 share | 35.9 mg; 0.418 | — | [C] | 30.9 + 5.0 |
