# P1 Chapter 6 — number log

Script: `analysis/ch06_radiometry.py` (run 2026-12-01; output `ch06_radiometry.out`, data `ch06_radiometry.json`).
Inputs: `payload.yaml`, `00_baseline_check.json` (H1–H3), X-02/X-04/X-05/X-06/X-07, IOCCG-13 Table 4.1
(Ltyp, Lmax, Lmin, Lhigh, SNR-spec, verified by WebFetch 2026-12-01), IOCCG-1 §5.1.3 NEΔL targets,
MEISTER2011 (2 % pre-launch), Chapter 2 (LTAN 10.017 h, SZA 29.7° at the equator at equinox).

## Assumptions introduced in this chapter

| ID | Assumption | Value | Where used |
|---|---|---|---|
| A6-1 | AR reflectance per surface, 20 surfaces | 0.6 / 0.4 / 0.4 / 0.6 % | R5 |
| A6-2 | Internal glass transmittance | 0.90 / 0.97 / 0.98 / 0.98 | R5 |
| A6-3 | Strip-filter peak (in-band mean) | 0.82 / 0.85 / 0.85 / 0.83 | R5; Ch. 8 S3 uses 0.83 |
| A6-4 | Detector window | 0.99 | R5 |
| A6-5 | Reference SZA for Ltyp; radiance ∝ cos θs | 30° | R7 |
| A6-6 | Constant local solar time along the orbit (latitude band) | 10.017 h, hour angle −29.75° | R7 |
| A6-7 | Uncertainty-budget terms marked "Assumed" in Table 6.6 | see table | R8 |

## Results

| # | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| 6-1 | D, A_ap, Ω_px, etendue | 30.18 mm, 7.153 × 10⁻⁴ m², 4.237 × 10⁻⁹ sr, 3.030 × 10⁻¹² m² sr | | E | Image-side p²π/(4N²) equal to the last digit ✓ |
| 6-2 | Ltyp 443 / 865 in mW cm⁻² µm⁻¹ sr⁻¹ | 7.02 / 0.45 | | C | ×0.1 unit factor (dimensional) ✓; PACE-SDT units |
| 6-3 | Photon rate at 865 nm: aperture / pixel; e⁻ per dwell | 2.375 × 10⁶ / 1.663 × 10⁶ s⁻¹; 2044 | | E | ×τ, ×t×QE returns H3 signal ✓ |
| 6-4 | Signal etendue route 443/560/665/865 | 11 374 / 17 946 / 8 334 / 2 044 | e⁻ | E | Asserted equal to H3 ✓ |
| 6-5 | Signal exact cone | 11 023 / 17 392 / 8 077 / 1 981 | e⁻ | E | Ratio 0.9691 = 4N²/(1+4N²) in all bands ✓ |
| 6-6 | Image irradiance at Ltyp | 0.0914 / 0.0856 / 0.0346 / 0.0126 | W m⁻² | E | ✓ |
| 6-7 | Responsivity (e⁻ per W m⁻² µm⁻¹ sr⁻¹ at 4.098 ms); 560/443 ratio | 162.0 / 529.4 / 520.9 / 454.3; 3.27 | | E | ✓ |
| 6-8 | Hand check 443: L_band, π/4N², E, P, photons, e⁻, photon energy | 1.404 W m⁻² sr⁻¹, 0.10018, 0.09142 W m⁻², 2.766 pW, 25 276, 11 374, 4.484 × 10⁻¹⁹ J | | E | Second method equal to script ✓ |
| 6-9 | n and √n for 300 m / 1 km | 80.7 (8.98) / 896.9 (29.95) | | C | (300/33.39)² ✓ |
| 6-10 | SNR pixel / 300 m / 1 km | see Table 6.3 (103.8/933/3109 … 39.5/355/1183) | | E | Asserted equal to H3 ✓ |
| 6-11 | 1 km margin vs IOCCG-13 | 3.11 / 3.94 / 2.64 / 1.97 | | E | ✓ |
| 6-12 | Aggregate side meeting spec | 322 / 254 / 379 / 507 | m | E | (side/GSD)² = (spec/SNR)² ✓ |
| 6-13 | NEΔL pixel / 2×2 / 300 m / 1 km | 0.676/0.338/0.0753/0.0226; 0.257/0.129/0.0287/0.0086; 0.182/0.091/0.0202/0.0061; 0.114/0.057/0.0127/0.0038 | W m⁻² µm⁻¹ sr⁻¹ | E | NEΔL·SNR = Ltyp ✓ |
| 6-14 | SNR at 2.0 ms pixel / 1 km; gain of full dwell | 70.6/2114, 90.4/2707, 59.3/1777, 24.7/740; ×1.471/1.457/1.484/1.599 | | E | Shot-limited bound √(4.098/2) = 1.431 ≤ gains ✓ |
| 6-15 | 865 nm 1 km margin at 2.0 ms | 1.23 | | E | 740/600 ✓ |
| 6-16 | Smear at 2.0 ms; MTF at Nyquist | 0.422 px; 0.929 | | C | Same as Ch. 7 M6 (0.3046/0.328) ✓ |
| 6-17 | L_sat | 246.9 / 75.6 / 76.8 / 88.1 | W m⁻² µm⁻¹ sr⁻¹ | E | Lmax/L_sat = H3 Lmax fill ✓ |
| 6-18 | L_sat / Ltyp; / Lhigh | 3.52/2.23/4.80/19.57; 2.44/1.45/2.02/5.50 | | E | All > 1 vs Lhigh (IOCCG-13 §4.8.1 met) ✓ |
| 6-19 | Fill at Lmin / Lhigh / Lmax | 0.170/0.409/2.69; 0.251/0.688/8.51; 0.130/0.495/6.98; 0.025/0.182/3.78 | | E | ✓ |
| 6-20 | Dwell for Lmax at 90 % FW; SNR pixel / 1 km | 1.371 ms 57.1/1711; 0.433 ms 37.7/1130; 0.528 ms 26.0/779; 0.975 ms 14.5/435 | | E | Signal scales with t ✓ |
| 6-21 | Transmittance budget product vs X-05 | 0.648 / 0.753 / 0.761 / 0.714 (−0.3/+4.6/+5.7/+2.0 %) | | A6-1…4 | ✓ |
| 6-22 | Gain options: e⁻/DN, max e⁻, qnoise, read in DN, SNR865 | 9.77/39 990/2.82/2.56/39.50; 12.50/51 188/3.61/2.00/39.47; 25.00/102 375/7.22/1.00/39.18 | | E | q/√12 ✓ |
| 6-23 | SZA where SNR_1km = spec: 865 / 665 / 443 | 71.6 / 80.6 / 83.2 | deg | A6-5 | Monotonic in SZA ✓ |
| 6-24 | Latitude band with SNR_1km(865) ≥ 600 | equinox ±68.7°; June 42.7° S–90° N; December 90° S–42.7° N | | A6-5, A6-6 | Symmetric at equinox, mirrored at solstices ✓ |
| 6-25 | Uncertainty RSS; margin; dominant share | 3.01 %; 1.99 points; 44 % (pre-flight cal) | | A6-7 | RSS of listed terms ✓ |
| 6-26 | Ltyp(560) interpolated vs 555 | 32.86 (−3.1 %) | W m⁻² µm⁻¹ sr⁻¹ | C | Ch. 8 S1 ✓ |
