# P1 Chapter 3 — Numbers (first-order design, f-number and form trades)

Every computed number quoted in Chapter 3, produced by the scripts named below (run 2026-12-01,
working tree of that date; outputs in the `.out` and `.json` files beside each script). Each table is the
script's own printed output, pasted unchanged. Labels: **C** calculated from config values; **E** depends on
an EXTENSION in `EOSAT1_EXTENSIONS.md`; **A** depends on an ASSUMPTION stated below. The editor merges this
file into `NUMBERS.md`.

## Script `ch03_first_order.py` (C, E, A)

Inputs: `payload.yaml`, `geometry.yaml` (FOV 29.856°), X-02 (N = 2.8), SIMERA-TS100 optics.
Assumptions: filter effective index n* = 2.0 [ASSUMPTION; Ch. 8 replaces with the vendor value];
last-element-to-image distance 20 mm [ASSUMPTION]; Cassegrain F/1 primary and image 15 mm behind the
primary vertex [ASSUMPTION, a favourable choice]. Paraxial model group focal lengths 120 / 60 mm are a design
choice.

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| Image line length 8192 x 5.5 um | 45.056 | mm | payload.yaml |  |
| Full field of view | 29.856 | deg |  | geometry.yaml fov_deg 29.856 |
| Entrance-pupil diameter f/N | 30.2 | mm | N = 2.8 [X-02] |  |
| Image-space marginal half-angle atan(1/2N) | 10.12 | deg |  |  |
| Exact cone factor sin^2 U = 1/(1+4N^2) | 0.03090 |  |  | paraxial 1/4N^2 = 0.03189, ratio 0.9691 |
| Airy diameter 2.44 lambda N at 443 nm | 3.03 | um |  | vs 5.5 um pixel |
| Airy diameter 2.44 lambda N at 560 nm | 3.83 | um |  | vs 5.5 um pixel |
| Airy diameter 2.44 lambda N at 665 nm | 4.54 | um |  | vs 5.5 um pixel |
| Airy diameter 2.44 lambda N at 865 nm | 5.91 | um |  | vs 5.5 um pixel |
| cos^4 at 14.928 deg | 0.8717 |  |  |  |
| Relative illumination, exact disc integral (stop at lens) | 0.8784 |  | F/2.8 pupil | differs from cos^4 by +0.77 % |
| On-axis projected solid angle, numeric / closed form | 0.097083 / 0.097083 | sr | pi sin^2 U |  |
| Edge irradiance loss, any distortion-free lens with fixed pupil | 12.8 | % | cos(theta) x cos^3(theta) | telecentricity does not remove it |
| Shot-limited SNR factor at swath edge sqrt(cos^4) | 0.934 |  |  |  |
| Paraxial model: group focal lengths f1 / f2 | 120 / 60 | mm | design choice |  |
| Paraxial model: separation d for EFL 84.5 mm | 94.79 | mm | d = f1+f2-f1 f2/f | matrix EFL 84.50 |
| Paraxial model: stop behind group 1 | 34.79 | mm | front focal plane of group 2 |  |
| Paraxial model: back focal distance | 17.75 | mm | -A/C | closed form f2(f1-d)/(f1+f2-d) = 17.75 |
| Paraxial model: total track L1 to image | 112.5 | mm |  |  |
| Paraxial model: entrance pupil behind L1 / magnification | 49.0 / 1.408 | mm / - | stop imaged by group 1 |  |
| Paraxial model: stop diameter for 30.2 mm entrance pupil | 21.4 | mm |  |  |
| Paraxial model: chief-ray height at stop | 0.00e+00 | mm |  | zero: stop is the aperture stop |
| Paraxial model: image height at full field | 22.528 | mm |  | target 22.528 |
| Paraxial model: chief-ray angle in image space | 1.78e-15 | deg |  | telecentric |
| Paraxial model: clear aperture group 1 / group 2 | 56.3 / 51.4 | mm | |chief| + |marginal| | envelope 98.3 mm |
| CRA 0.00 deg: 665 nm shift chief / with F/2.8 cone | 0.00 / 1.29 | nm | n_eff = 2.0 [ASSUMPTION] |  |
| CRA 0.00 deg: last-element diameter (b = 20 mm) | 52.2 | mm | 2(y - b tan c) + b/N |  |
| CRA 5.00 deg: 665 nm shift chief / with F/2.8 cone | 0.63 / 1.91 | nm | n_eff = 2.0 [ASSUMPTION] |  |
| CRA 5.00 deg: last-element diameter (b = 20 mm) | 48.7 | mm | 2(y - b tan c) + b/N |  |
| CRA 10.00 deg: 665 nm shift chief / with F/2.8 cone | 2.51 / 3.75 | nm | n_eff = 2.0 [ASSUMPTION] |  |
| CRA 10.00 deg: last-element diameter (b = 20 mm) | 45.1 | mm | 2(y - b tan c) + b/N |  |
| CRA 14.93 deg: 665 nm shift chief / with F/2.8 cone | 5.54 / 6.72 | nm | n_eff = 2.0 [ASSUMPTION] |  |
| CRA 14.93 deg: last-element diameter (b = 20 mm) | 41.5 | mm | 2(y - b tan c) + b/N |  |
| Check: small-angle shift lam theta^2/(2 n^2) at 14.93 deg, 665 nm | 5.64 | nm |  | exact 5.54 |
| P3: 665 nm filter at 10 deg chief ray | 2.51 | nm | n_eff 2.0 | n_eff 1.8: 3.10 |
| Edge (non-telecentric) cone shift as fraction of 30 nm 665 band | 22 | % |  |  |
| Cassegrain (F/1 primary): secondary magnification | 2.80 |  | f / f_primary |  |
| Cassegrain: mirror separation | 18.29 | mm | d = (m f1 - b)/(m+1) |  |
| Cassegrain: obscuration ratio on axis | 0.394 |  |  |  |
| Cassegrain: obscuration ratio for 29.856 deg field | 0.717 |  |  | secondary larger than primary if > 1 |
| Image line / aperture diameter | 1.49 |  | 45.056 / 30.2 | focal plane larger than the beam |
| P1: focal length for 10 m GSD | 282.2 | mm | p h / GSD |  |
| P1: N for Q = 1 at 665 nm, and D | 8.27 / 34.1 | - / mm | N = p/lambda |  |
| P1: image line for 273.5 km swath | 150.4 | mm |  |  |
| P5: two lenses 100/50 mm, 30 mm apart: EFL / BFD | 41.67 / 29.17 | mm | matrices | closed form 41.67 / 29.17 |
| P7: TriScape100 GSD / swath at 513 km | 4.86 / 19.9 | m / km | SIMERA-TS100 optics |  |
| P7: TriScape100 f-number; signal per pixel relative to EOSAT-1 | 6.11 / 0.210 |  | (2.8/6.1)^2 |  |
| Envelope length left after the 112.5 mm paraxial track | 64.0 | mm | 176.5 mm envelope | baffle, FPA, cooler, electronics |
| Envelope width minus group-1 clear aperture | 42.0 | mm | 98.3 mm | barrel walls and mounts |
| SpaceCDF aperture criteria: f/8 / 1.22 lambda h / GSD (550 nm) | 10.56 / 10.31 | mm | size_optical_imager | radiometric need is 30.2 mm |

**Checks.** Matrix EFL and BFD equal the closed forms f1f2/(f1+f2−d) and f2(f1−d)/(f1+f2−d); chief-ray
height at the stop is zero and its image-space angle is zero (telecentric) to machine precision; the traced
image height equals 22.528 mm; the on-axis projected solid angle by numerical integration equals π sin²U;
the exact relative illumination differs from cos⁴ by +0.77 %, the expected finite-pupil correction; the
small-angle filter shift (5.64 nm) brackets the exact 5.54 nm.

## Script `ch03_fnumber_trade.py` (E)

Same radiometric and MTF models as `00_baseline_check.py`; the script asserts that N = 2.8 reproduces the H3
SNR and H4 system MTF exactly.

Check: N = 2.8 reproduces H3 SNR and H4 system MTF (asserted).
| N | D (mm) | SNR 443 | SNR 865 | SNR 865 at 1 km | Ltyp(560) well fill | MTF_diff 443 | MTF_diff 865 | MTF_sys 865 | Q 865 | DOF 443 (+/- um) | Lmax(443) fill |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2.0 | 42.2 | 147.2 | 58.8 | 1762 | 0.879 | 0.898 | 0.801 | 0.364 | 0.31 | 3.5 | 5.27 |
| 2.4 | 35.2 | 122.0 | 47.6 | 1426 | 0.611 | 0.877 | 0.761 | 0.346 | 0.38 | 5.1 | 3.66 |
| 2.8 | 30.2 | 103.8 | 39.5 | 1183 | 0.449 | 0.857 | 0.722 | 0.328 | 0.44 | 6.9 | 2.69 |
| 3.2 | 26.4 | 90.1 | 33.4 | 1000 | 0.344 | 0.836 | 0.683 | 0.310 | 0.50 | 9.1 | 2.06 |
| 4.0 | 21.1 | 70.7 | 24.8 | 742 | 0.220 | 0.796 | 0.606 | 0.276 | 0.63 | 14.2 | 1.32 |
| 4.8 | 17.6 | 57.7 | 19.1 | 571 | 0.153 | 0.755 | 0.531 | 0.241 | 0.75 | 20.4 | 0.92 |
| 5.6 | 15.1 | 48.2 | 15.1 | 452 | 0.112 | 0.715 | 0.458 | 0.208 | 0.88 | 27.8 | 0.67 |
N where SNR(865, 1 km) = 600: 4.64; N where SNR(443, 1 km) = 1000: 7.55; N where Ltyp(560) fills 50 % of the well: 2.65
Full-resolution SNR(865) at N = 4.64: 20.0 (0.51 of the N = 2.8 value)

**Checks.** Signal scales as 1/N² (147.2 → 103.8 SNR at 443 nm follows the read-noise-modified √ law);
diffraction MTF falls linearly with N at small x; DOF ∝ N².

## Script `ch03_trade.py` (judgement scores, computed totals)

| Criterion | Weight | R | C | T |
|---|---|---|---|---|
| Field coverage and image quality over 29.9 deg | 0.25 | 5 | 2 | 3 |
| Fit in the 1.5U envelope | 0.15 | 4 | 4 | 1 |
| Mass within 1.1 kg | 0.10 | 3 | 4 | 3 |
| Filter incidence (telecentricity) | 0.10 | 5 | 3 | 3 |
| Stray light and obscuration | 0.10 | 4 | 2 | 4 |
| Focus stability with temperature | 0.10 | 3 | 3 | 5 |
| Maturity, procurement and cost | 0.15 | 4 | 3 | 2 |
| Chromatic correction 443-865 nm | 0.05 | 3 | 4 | 5 |
| Weighted total | 1.00 | 4.10 | 2.95 | 2.95 |
One-at-a-time +/-20 %: winner always {'R refractive'}, smallest margin 1.053
Monte Carlo win fractions [1.0, 0.0, 0.0], smallest margin 0.913
P4 mass x2 totals [4.0, 3.045, 2.955]

**Checks.** Weights sum to 1; the ranking holds for every one-at-a-time ±20 % change and for all 20 000
random weight sets (seed 2026); doubling the mass weight leaves R first (Problem 4).
