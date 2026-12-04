# P1 Chapter 8 — number log

Script: `analysis/ch08_spectral.py` (run 2026-12-01; output `ch08_spectral.out`, data `ch08_spectral.json`).
Inputs: `payload.yaml`, `mission.yaml`, manual 06 §2.1 widths, `00_baseline_check.json` (H1, H2, H3, H5),
IOCCG-13 Table 4.1, IOCCG-1 §4.1–4.2 (channels, water-vapour band 567–637 nm), tc_catalog
`PAYLOAD_SELECT_FILTER` (2 s per 90° step), `aocs.yaml` (FINE_POINT 0.007°, GPS telemetry present).

## Assumptions introduced in this chapter

| ID | Assumption | Value | Where used |
|---|---|---|---|
| A8-1 | Effective index of filter stacks | n* = 2.0 (same as Ch. 3) | S2 |
| A8-2 | Edge chief-ray angle of the near-telecentric lens | ≤ 5° | S2; proposed in EXTENSIONS_ch08 |
| A8-3 | QE at 400 nm / 950 nm for spectral integration | 0.35 / 0.12 | S3 |
| A8-4 | Filter-to-die gap; masked dead zone | 0.30 mm; 50 µm | S4; proposed in EXTENSIONS_ch08 |
| A8-5 | Registration allocations: attitude 0.08 px, resampling 0.05, lateral colour 0.05, spacing 0.1 µm, GPS altitude 50 m | — | S4 |
| A8-6 | DoLP of TOA ocean scene | 0.3 / 0.5 / 0.7 | S5 |

## Results

| # | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| 8-1 | Band edges | 433–453, 542.5–577.5, 650–680, 845–885 | nm | C | ✓ |
| 8-2 | Width ratio vs IOCCG-13; shot-limited SNR ratio | 1.33/2.33/3.00/1.00; 1.155/1.528/1.732/1.000 | | C | √ ✓ |
| 8-3 | Green band into 567–637 nm water-vapour band: manual / 20 nm width | 10.5 / 3.0 | nm | C | ✓ |
| 8-4 | Model widths 20/20/20/40: SNR pixel / 1 km | 103.8/3109, 98.3/2943, 70.6/2115, 39.5/1183 | | E | Signal × width ratio; 443/865 unchanged ✓ |
| 8-5 | Green SNR ratio (20 vs 35 nm) | 0.746 | | E | ✓ |
| 8-6 | Ltyp(560) interpolated | 32.86 (−3.1 % vs 555) | W m⁻² µm⁻¹ sr⁻¹ | C | ✓ |
| 8-7 | Marginal angle f/2.8; half field | 10.12°; 14.928° | | C | atan(1/2N) ✓; Ch. 3 ✓ |
| 8-8 | Filter shift table (chief / cone mean) | Table 8.2 | nm | A8-1 | Small-angle 5.64 vs exact 5.54 nm at 665/14.93° (Ch. 3) ✓; Ch. 3 cone means within 0.2 nm ✓ |
| 8-9 | Centre-to-edge change, CRA 5° / non-telecentric, % of width | 0.40/0.50/0.60/0.78 nm (2.0/1.4/2.0/1.9 %); 3.49/4.42/5.25/6.82 nm (17.5/12.6/17.5/17.1 %) | | A8-1, A8-2 | ✓ |
| 8-10 | dlnL/dλ (IOCCG-13 Ltyp) | −0.052 / −0.630 / −0.579 / −0.346 | %/nm | C | Sign: spectrum falls with λ ✓ |
| 8-11 | Radiance change at edge, CRA 5° / non-telecentric | +0.021/+0.316/+0.345/+0.268; +0.181/+2.784/+3.039/+2.359 | % | A | ✓ |
| 8-12 | 665 nm chief-ray shift at 10° | 2.51 | nm | A8-1 | Equals Ch. 3 P3 ✓ |
| 8-13 | OOB 0.1 % over 400–700 nm at 865 nm: ocean / cloud error | 6.43 / 1.54 | % | A8-3 | Hand: 8.90 × 0.3/40 = 6.68 % before QE weighting ✓ |
| 8-14 | Leak for 1 % error: ocean / cloud; for 0.1 % ocean | 1.55 × 10⁻⁴ / 6.49 × 10⁻⁴; 1.55 × 10⁻⁵ | of peak | A | ✓ |
| 8-15 | Absolute blocking for 1 % (×0.83) | 1.29 × 10⁻⁴ | | A | ✓ |
| 8-16 | IOCCG-13 OOB metric for 0.1 % leak | 0.744 | % of total response | C | < 1 % criterion ✓ |
| 8-17 | Mean visible Ltyp / Ltyp(865) | 8.90 | | C | ✓ |
| 8-18 | Footprint g/N; minimum spacing; adopted spacing | 107.1 µm; 157.1 µm; 30 px = 165.0 µm | | A8-4 | ✓ |
| 8-19 | Four-line span | 500.5 | µm | A8-4 | 3 × 165 + 5.5 ✓ |
| 8-20 | Band delay adjacent / extreme; in 244 Hz lines | 142.2 / 426.7 ms; 34.71 / 104.12 | | C | 30/210.9 ✓ |
| 8-21 | Earth-rotation cross-track offset per spacing / total | 64.8 m = 1.94 px / 5.83 px | | C | 455.9 × 0.1422 ✓ |
| 8-22 | Spacing for delay < 1 line at 244 Hz | 4.75 | µm | C | p × 210.9/244 ✓ |
| 8-23 | Registration RSS (GPS altitude); overlap | 0.121 px; 87.9 % | | A8-5 | Each term listed in Table 8.3 ✓ |
| 8-24 | Altitude term with TLE (1 km); RSS | 0.175 px; 0.213 px | | A | Exceeds 0.2 goal ✓ |
| 8-25 | Attitude allocation in µrad | 5.21 | µrad | A8-5 | 0.08 × 65.09 ✓ |
| 8-26 | 100 µm spacing: px, delay, offset | 18.18 px, 86.2 ms, 39.3 m (1.18 px) | | C | ✓ |
| 8-27 | Polarisation sensitivity for 0.5 % error at DoLP 0.3/0.5/0.7 | 1.67 / 1.0 / 0.71 | % | A8-6 | m·P ✓ |
| 8-28 | Filter-wheel step: ground; GSD; three steps | 14.08 km; 422; 42.25 km | | C | v_g × 2 s ✓ |
