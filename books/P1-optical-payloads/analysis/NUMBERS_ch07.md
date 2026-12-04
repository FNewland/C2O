# P1 Chapter 7 — number log

Script: `analysis/ch07_mtf_budget.py` (run 2026-12-01; output `ch07_mtf_budget.out`, data `ch07_mtf_budget.json`).
Inputs: `payload.yaml`, `aocs.yaml` (FINE_POINT 0.007°, NOMINAL 0.020°, star-tracker NEA 6″, gyro ARW
0.001 °/√s), `orbit.yaml`, `00_baseline_check.json` (H1, H2, H4), X-02, X-07, A-01, A-02.

## Assumptions introduced in this chapter

| ID | Assumption | Value | Where used |
|---|---|---|---|
| A7-1 | Shape of the A-01 aberration MTF between 0 and Nyquist | Gaussian through 0.75 at 0.5 cy/px | M1 curves, M8, M10 |
| A7-2 | Synthetic attitude history (bias 0.004°, drift 0.002°, wander 0.003° at 0.05 Hz, 3 µrad at 47 Hz, 2 µrad white) | illustrative | M7, Fig 7.3 |
| A7-3 | Synthetic edge: 5°, 100 × 40 px, 600/2044 e⁻, 25 e⁻ read noise, ¼-px bins, Hamming window | — | M8 |
| A7-4 | Stability criterion for P1-DR-07a | 0.01 °/s | M3x |

## Results

| # | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| 7-1 | Component MTFs at Nyquist: detector, smear (0.864 px), jitter, aberration | 0.637, 0.720, 0.952, 0.75 | — | E, A | Detector = 2/π ✓; smear → 1 as t → 0 ✓ |
| 7-2 | Diffraction at Nyquist 443/560/665/865 | 0.857 / 0.819 / 0.786 / 0.722 | — | E | H4 closed form vs numerical ✓ |
| 7-3 | System across / along | 0.389/0.280; 0.372/0.268; 0.357/0.257; 0.328/0.236 | — | E, A | Asserted equal to H4 ✓ |
| 7-4 | Jitter 0.10 px in angle / arcsec / ground | 6.51 µrad / 1.34″ / 3.34 m | | A | 0.1 × 65.09 µrad ✓ |
| 7-5 | Star-tracker NEA vs jitter; gyro ARW over dwell vs jitter | 29.1 µrad (4.5×); 1.12 µrad (0.17×) | | C | Scale check only |
| 7-6 | Displacement for 0.007/0.02/0.1/0.5/1.0° | 62.7/179.1/895.4/4477/8954 m; 1.88/5.36/26.81/134.08/268.17 GSD | | C | 0.007° and 0.1° equal H6 ✓ |
| 7-7 | Rate for 0.1 px in one dwell | 1.588 mrad/s = 0.0910 °/s | | C | 0.1 IFOV / t ✓ |
| 7-8 | Strip duration (2048 lines at 244 Hz); drift for 1 px | 8.39 s; 7.75 µrad/s = 4.44 × 10⁻⁴ °/s | | C | ✓ |
| 7-9 | Margin of 0.01 °/s criterion; 0.01° knowledge | 9.1; 89.5 m = 2.68 GSD | | A7-4 | ✓ |
| 7-10 | Sinusoidal jitter 0.2 px: 50 Hz / 500 Hz / 5 kHz mean MTF (range) | 0.987 (0.975–0.999) / 0.904 (0.902–0.906) / 0.904 | | C | High-frequency limit J0(0.2π) = 0.9037 ✓ |
| 7-11 | σ for jitter MTF 0.95 / 0.90 | 0.102 / 0.146 px (0.146 px = 9.51 µrad) | | C | Inverse of Gaussian MTF ✓ |
| 7-12 | Along-track spacing; ground Nyquist across / along | 28.86 m; 14.97 / 17.32 cy/km | | C | v_g/244 ✓ |
| 7-13 | Smear in along samples; MTF at along-sample Nyquist | 1.00; 0.637 | | C | t·f_line = 1 exactly ✓ |
| 7-14 | Re-allocation to along 0.30 at 865: smear, dwell, SNR | 0.462 px, 2.19 ms, 26.32 (from 39.50) | | E | sinc(0.231) = 0.915 = 0.30/0.328 ✓ |
| 7-15 | At 2.0 ms: along 865, SNR | 0.305, 24.70 | | E | Equals Ch. 6 R3 (24.7) ✓ |
| 7-16 | A-01 needed for along 0.30; along with zero jitter | 0.953; 0.248 | | E | ✓ |
| 7-17 | Synthetic indices: APE, MPE (4.1 ms), RPE (99.73 %), RPE rms, APE/RPE | 0.0079°, 0.0077°, 6.32 µrad, 2.10 µrad, 21.7 | | A7-2 | APE in µrad 137.2 ✓ |
| 7-18 | Slanted edge: truth, estimate ± σ (40 trials), bias, fitted angle | 0.328, 0.308 ± 0.021, −0.020, 4.99° | | A7-1, A7-3 | Low-frequency agreement (Fig 7.4d); fitted angle within 0.01° ✓ |
| 7-19 | Smear MTF at Nyquist for 0.5/1/2 px | 0.900 / 0.637 / 0.000 | | C | sinc ✓ |
| 7-20 | System MTF at 0.25 / 0.75 cy/px; aliased ratio | 443: 0.768/0.111 (14.4 %); 560: 0.753/0.103 (13.6 %); 665: 0.739/0.096 (13.0 %); 865: 0.712/0.083 (11.6 %) | | E, A7-1 | At 0.5 returns 7-3 ✓ |
| 7-21 | Q = λN/p | 0.23 / 0.29 / 0.34 / 0.44 | | E | H4 ✓ |
