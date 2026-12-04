# P1 Chapter 4 — Numbers (diffraction, wavefront budget, focus, colour)

Every computed number quoted in Chapter 4, produced by the scripts named below (run 2026-12-01,
working tree of that date; outputs in the `.out` and `.json` files beside each script). Each table is the
script's own printed output, pasted unchanged. Labels: **C** calculated from config values; **E** depends on
an EXTENSION in `EOSAT1_EXTENSIONS.md`; **A** depends on an ASSUMPTION stated below. The editor merges this
file into `NUMBERS.md`.

## Script `ch04_diffraction.py` (E)

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| 443 nm: cutoff 1/(lambda N) | 806 | cy/mm | N 2.8 | Nyquist 90.91 cy/mm; ratio 8.87 |
| 443 nm: diffraction MTF at Nyquist closed / numeric | 0.8567 / 0.8568 |  | H4 | diff 2.2e-05 |
| 443 nm: Q = lambda N / p | 0.23 |  |  |  |
| 443 nm: optics MTF at the sampling frequency 1/p | 0.715 |  |  | energy that can alias |
| 443 nm: first Airy dark ring radius 1.22 lambda N | 1.51 | um |  | pixel half-width 2.75 um |
| 560 nm: cutoff 1/(lambda N) | 638 | cy/mm | N 2.8 | Nyquist 90.91 cy/mm; ratio 7.02 |
| 560 nm: diffraction MTF at Nyquist closed / numeric | 0.8191 / 0.8192 |  | H4 | diff 5.2e-05 |
| 560 nm: Q = lambda N / p | 0.29 |  |  |  |
| 560 nm: optics MTF at the sampling frequency 1/p | 0.642 |  |  | energy that can alias |
| 560 nm: first Airy dark ring radius 1.22 lambda N | 1.91 | um |  | pixel half-width 2.75 um |
| 665 nm: cutoff 1/(lambda N) | 537 | cy/mm | N 2.8 | Nyquist 90.91 cy/mm; ratio 5.91 |
| 665 nm: diffraction MTF at Nyquist closed / numeric | 0.7855 / 0.7855 |  | H4 | diff 2.3e-05 |
| 665 nm: Q = lambda N / p | 0.34 |  |  |  |
| 665 nm: optics MTF at the sampling frequency 1/p | 0.577 |  |  | energy that can alias |
| 665 nm: first Airy dark ring radius 1.22 lambda N | 2.27 | um |  | pixel half-width 2.75 um |
| 865 nm: cutoff 1/(lambda N) | 413 | cy/mm | N 2.8 | Nyquist 90.91 cy/mm; ratio 4.54 |
| 865 nm: diffraction MTF at Nyquist closed / numeric | 0.7219 / 0.7220 |  | H4 | diff 2.0e-05 |
| 865 nm: Q = lambda N / p | 0.44 |  |  |  |
| 865 nm: optics MTF at the sampling frequency 1/p | 0.458 |  |  | energy that can alias |
| 865 nm: first Airy dark ring radius 1.22 lambda N | 2.95 | um |  | pixel half-width 2.75 um |
| Annulus formula, eps 0 at x 0.5 vs clear closed form | 0.3910 / 0.3910 |  |  | identical |
| P2: MTF at x = 0.5, eps = 0.3: overlap formula / grid | 0.3371 / 0.3371 |  | 1500 x 1500 grid | clear 0.3910; ratio 0.862 |
| Annulus eps 0.3: MTF at x 0.1 / 0.25 / 0.75 | 0.819 / 0.563 / 0.159 |  |  | clear 0.873 / 0.685 / 0.144 |
| Annulus eps 0.5: MTF at x 0.1 / 0.25 / 0.75 | 0.746 / 0.377 / 0.192 |  |  | clear 0.873 / 0.685 / 0.144 |
| Obscured eps 0.4 at Nyquist, 443 nm | 0.762 |  |  | clear 0.857 |
| Obscured eps 0.4 at Nyquist, 865 nm | 0.543 |  |  | clear 0.722 |
| Rayleigh angle 1.22 lambda/D projected to ground, 443 nm | 9.2 | m | D 30.2 mm, 513 km | vs GSD 33.39 m |
| Rayleigh angle 1.22 lambda/D projected to ground, 865 nm | 17.9 | m | D 30.2 mm, 513 km | vs GSD 33.39 m |
| 443 nm: encircled energy in a circle of the pixel's area | 0.914 |  | 1 - J0^2 - J1^2 |  |
| 560 nm: encircled energy in a circle of the pixel's area | 0.905 |  | 1 - J0^2 - J1^2 |  |
| 665 nm: encircled energy in a circle of the pixel's area | 0.872 |  | 1 - J0^2 - J1^2 |  |
| 865 nm: encircled energy in a circle of the pixel's area | 0.838 |  | 1 - J0^2 - J1^2 |  |
| 1 wave of spherical W040 (max dW/drho = 4): max transverse error at 665 nm | 14.90 | um | eps = 2 N lambda dW/drho | pixel 5.5 um |
| 1 wave of coma W131 (max 3): max transverse error at 665 nm | 11.17 | um | eps = 2 N lambda dW/drho | pixel 5.5 um |
| 1 wave of astigmatism W222 (max 2): max transverse error at 665 nm | 7.45 | um | eps = 2 N lambda dW/drho | pixel 5.5 um |
| 1 wave of field curvature W220 (max 2): max transverse error at 665 nm | 7.45 | um | eps = 2 N lambda dW/drho | pixel 5.5 um |
| 1 wave of distortion W311 (1): max transverse error at 665 nm | 3.72 | um | eps = 2 N lambda dW/drho | pixel 5.5 um |
| N for Q = 2 at 443 nm; aperture; signal vs F/2.8 | 24.8 / 3.4 mm / 0.0127 |  | N = 2p/lambda |  |
| N for Q = 2 at 665 nm; aperture; signal vs F/2.8 | 16.5 / 5.1 mm / 0.0287 |  | N = 2p/lambda |  |

**Checks.** Closed-form clear-pupil MTF agrees with the 1024² numerical autocorrelation of H4 to 5e−5; the
annulus overlap formula at ε = 0 equals the clear closed form; at ε = 0.3, x = 0.5 the overlap formula and a
1500² grid agree to 1e−4; cutoff/Nyquist = 2/Q.

## Script `ch04_wfe_budget.py` (E, A)

Random Zernike mixes Z4–Z11 (Noll), 120 mixes (seed 4), 360² pupil grid, both directions averaged.
Allocation (design 30, fabrication 35, alignment 30, environment 25 nm rms) is a P1 proposal [ASSUMPTION
until the lens supplier's tolerance analysis replaces it].

| Band (nm) | x = nu/nu_c at Nyquist | grid diffraction MTF | closed form | sigma for ratio 0.75 (waves) | (nm) | sigma for ratio 0.5 (waves) | (nm) | Strehl at sigma_0.75 (Marechal) |
|---|---|---|---|---|---|---|---|---|
| 443 | 0.1128 | 0.8571 | 0.8567 | 0.1671 | 74.02 | 0.2806 | 124.3 | 0.3321 |
| 560 | 0.1425 | 0.8194 | 0.8191 | 0.1395 | 78.09 | 0.2313 | 129.6 | 0.4641 |
| 665 | 0.1693 | 0.7858 | 0.7855 | 0.1231 | 81.87 | 0.2024 | 134.6 | 0.5497 |
| 865 | 0.2202 | 0.7219 | 0.7219 | 0.1035 | 89.57 | 0.1681 | 145.4 | 0.6549 |

| Allocation term | nm rms |
|---|---|
| Design residual (field average) | 30 |
| Fabrication (surface figure, index, centring) | 35 |
| Assembly and alignment | 30 |
| Environment (launch shift, thermal, gravity release) | 25 |
| RSS total | 60.4 |

allocation at 443 nm: sigma 0.1364 waves, mean ratio 0.821, worst of 120 mixes 0.725, Strehl (Marechal) 0.480
allocation at 560 nm: sigma 0.1079 waves, mean ratio 0.838, worst of 120 mixes 0.763, Strehl (Marechal) 0.632
allocation at 665 nm: sigma 0.0908 waves, mean ratio 0.852, worst of 120 mixes 0.793, Strehl (Marechal) 0.722
allocation at 865 nm: sigma 0.0698 waves, mean ratio 0.875, worst of 120 mixes 0.829, Strehl (Marechal) 0.825
Strehl check (defocus, 0.05 waves rms): direct 0.9052, Marechal 0.9060

**Checks.** σ = 0 reproduces the closed-form diffraction MTF to 4e−4 (grid); the computed Strehl of 0.05 wave
rms defocus (0.9052) agrees with the Maréchal value (0.9060). Conclusion: a 60.4 nm rms total keeps the
mean aberration factor ≥ 0.82 in every band, so A-01 = 0.75 is a conservative allocation; the 443 nm band
binds (σ for 0.75 is 74.0 nm there against 89.6 nm at 865 nm).

## Script `ch04_focus.py` (E, A)

Assumptions: crown glass α = 7.1e−6 /K, dn/dT = 1.7e−6 /K, n = 1.517; aluminium α = 23.6e−6 /K; titanium
α = 8.6e−6 /K; barrel length taken equal to f; Sellmeier coefficients of N-BK7 / F2 type for the colour
estimate [ASSUMPTION: handbook-class values, not verified against a catalogue this pass; the open catalogue
check was refused for lack of approval]. Design-residual profile 20 + 30h² nm rms (field mean 30 nm).

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| 443 nm: quarter-wave depth of focus +/-2 lambda N^2 | 6.9 | um |  | MTF ratio there 0.952 |
| 443 nm: defocus for 10 % MTF loss at Nyquist | 10.1 | um | exact defocused OTF | 1.46 x quarter-wave |
| 560 nm: quarter-wave depth of focus +/-2 lambda N^2 | 8.8 | um |  | MTF ratio there 0.929 |
| 560 nm: defocus for 10 % MTF loss at Nyquist | 10.5 | um | exact defocused OTF | 1.20 x quarter-wave |
| 665 nm: quarter-wave depth of focus +/-2 lambda N^2 | 10.4 | um |  | MTF ratio there 0.907 |
| 665 nm: defocus for 10 % MTF loss at Nyquist | 10.8 | um | exact defocused OTF | 1.04 x quarter-wave |
| 865 nm: quarter-wave depth of focus +/-2 lambda N^2 | 13.6 | um |  | MTF ratio there 0.865 |
| 865 nm: defocus for 10 % MTF loss at Nyquist | 11.6 | um | exact defocused OTF | 0.85 x quarter-wave |
| Check: OTF routine at W020 = 0 vs closed form, 443 nm | 0.8567 |  |  | 0.8567 closed form |
| P5: MTF ratio at Nyquist for 8 um defocus, 443 nm | 0.937 |  |  | 8 um > 6.9 um quarter-wave limit |
| aluminium 6061: barrel image-plane motion | 1.99 | um/K | f x alpha |  |
| aluminium 6061: net defocus rate | 1.67 | um/K | barrel - lens focal shift |  |
| aluminium 6061: allowed bulk change for half the 443 nm DOF | +/-2.1 | K |  |  |
| titanium Ti-6Al-4V: barrel image-plane motion | 0.73 | um/K | f x alpha |  |
| titanium Ti-6Al-4V: net defocus rate | 0.40 | um/K | barrel - lens focal shift |  |
| titanium Ti-6Al-4V: allowed bulk change for half the 443 nm DOF | +/-8.6 | K |  |  |
| Thermal glass constant gamma = (dn/dT)/(n-1) - alpha_g | -3.81 | 1e-6/K | assumed crown data |  |
| Lens focal-length change df/dT = -f gamma | 0.32 | um/K |  |  |
| Barrel CTE for a passively athermal singlet (alpha = -gamma) | 3.81 | 1e-6/K |  | below titanium (8.6) |
| Crown singlet: focal length 443 / 865 nm (f = 84.5 at 665) | 82.585 / 85.242 | mm | assumed Sellmeier | spread 2658 um |
| Thin achromat (443 & 865 equalised): focal lengths 443/560/665/865 | 84.7084 / 84.4737 / 84.5000 / 84.7084 | mm |  | secondary spectrum 235 um |
| Secondary spectrum vs 443 nm quarter-wave DOF | 33.8 | x |  | needs apochromatic correction |
| Strehl at quarter-wave defocus (Marechal, rms = W020/sqrt 12) | 0.814 |  |  |  |
| P7: Al barrel allowance if the full 443 nm quarter-wave DOF is thermal | +/-4.2 | K |  |  |
| Achromat: 560 nm focus short of the 443/865 nm focus | 235 | um |  |  |
| Achromat: 665 nm focus short of the 443/865 nm focus | 208 | um |  |  |
| P6: distortion giving 1 GSD (1 px) at the swath edge | 0.0244 | % | 1 px / 22.528 mm |  |
| P3: lateral colour (443 vs 865) for 0.2 px at the edge | 1.10 um = 49 ppm |  |  | fraction of image height |
| 443 nm: polychromatic optics x detector MTF at Nyquist, axis / edge | 0.459 / 0.413 |  | allocation model | diffraction x detector 0.545 |
| 560 nm: polychromatic optics x detector MTF at Nyquist, axis / edge | 0.447 / 0.405 |  | allocation model | diffraction x detector 0.521 |
| 665 nm: polychromatic optics x detector MTF at Nyquist, axis / edge | 0.435 / 0.398 |  | allocation model | diffraction x detector 0.500 |
| 865 nm: polychromatic optics x detector MTF at Nyquist, axis / edge | 0.409 / 0.379 |  | allocation model | diffraction x detector 0.460 |
| 443 nm: aberration factor (allocation model / diffraction), axis / edge | 0.841 / 0.757 |  |  | A-01 = 0.75 |
| 560 nm: aberration factor (allocation model / diffraction), axis / edge | 0.857 / 0.777 |  |  | A-01 = 0.75 |
| 665 nm: aberration factor (allocation model / diffraction), axis / edge | 0.869 / 0.795 |  |  | A-01 = 0.75 |
| 865 nm: aberration factor (allocation model / diffraction), axis / edge | 0.890 / 0.825 |  |  | A-01 = 0.75 |
| Filter-substrate thickness difference to cancel the secondary spectrum | 745 | um | n = 1.46 assumed | t = dz / (1 - 1/n) |

**Checks.** The defocused-OTF routine at W020 = 0 returns the closed-form 0.8567; the quarter-wave Strehl
(0.81 by Maréchal for λ/4 PV defocus) is consistent with the 5–14 % MTF loss at Nyquist, which grows with x;
the athermal condition α_barrel = −γ makes the net rate zero by construction; the achromat solution has equal
focal lengths at 443 and 865 nm (84.7084 mm) and 84.5000 at 665 nm, as specified.
