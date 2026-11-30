# Prose rewrite log: 22_derivations.md (P1c, 2026-11-29)

Changes in document order. BEFORE is the original English; AFTER is the rewritten English. Each entry gives the whole sentence(s) affected; list items and short lines are given whole. Section labels of the form "A > B" give the H2 and H3 headings.

### Part V — First-Principles Derivations
- BEFORE: Every derivation is paired with a worked sanity check against a published reference value, and — where the chapters do not already show it — with a plot of the formula in action.
- AFTER: Every derivation is paired with a worked sanity check against a published reference value and, where the chapters do not already show it, with a plot of the formula in action.

### Part V — First-Principles Derivations
- BEFORE: > **Standard reference.** The constants and conventions used throughout this part follow the IERS Conventions 2010 — [https://iers-conventions.obspm.fr/content/tn36.pdf](https://iers-conventions.obspm.fr/content/tn36.pdf) — with WGS-84 and CODATA 2018 for the values marked so in Table V.1.
- AFTER: > **Standard reference.** The constants and conventions used throughout this part follow the IERS Conventions 2010 ([https://iers-conventions.obspm.fr/content/tn36.pdf](https://iers-conventions.obspm.fr/content/tn36.pdf)), with WGS-84 and CODATA 2018 for the values marked so in Table V.1.

### V.2 — Kepler's Third Law > Verification
- BEFORE: The same arithmetic at 500 km gives $a = 6878.137$ km and $T = 94.6$ min, and at 400 km gives 92.6 min — the values used throughout Chapter 7 and the subsystem chapters. Expressed as a mean motion, 93.6 min is 15.38 revolutions per day; the slightly lower figures quoted in two-line element sets for real spacecraft at this altitude (≈ 15.2–15.3 rev/day) reflect the $J_2$ perturbation of the nodal period, not an error in the formula.
- AFTER: The same arithmetic at 500 km gives $a = 6878.137$ km and $T = 94.6$ min, and at 400 km gives 92.6 min, the values used throughout Chapter 7 and the subsystem chapters. Expressed as a mean motion, 93.6 min is 15.38 revolutions per day; the slightly lower figures quoted in two-line element sets for real spacecraft at this altitude (≈ 15.2–15.3 rev/day) reflect the $J_2$ perturbation of the nodal period rather than an error in the formula.

### V.3 — Tsiolkovsky Rocket Equation > Verification
- BEFORE: Total $\Delta V = 3.854$ km/s — matching Figure 7.4 (≈ 3.85 km/s); the rounded components sum to 3.853 km/s.
- AFTER: Total $\Delta V = 3.854$ km/s, matching Figure 7.4 (≈ 3.85 km/s); the rounded components sum to 3.853 km/s.

### V.4 — $J_2$ Nodal Regression > Verification
- BEFORE: At 600 km the same calculation gives 97.8°, and at 500 km 97.4° — the Chapter 7 values.
- AFTER: At 600 km the same calculation gives 97.8°, and at 500 km 97.4°; these are the Chapter 7 values.

### V.5 — Eclipse Fraction (analytical, circular orbit) > Derivation
- BEFORE: — the maximum-eclipse case used for power and thermal sizing (Chapter 7 presents this as the corollary; Chapter 9 §9.2–§9.3 use it).
- AFTER: This is the maximum-eclipse case used for power and thermal sizing (Chapter 7 presents this as the corollary; Chapter 9 §9.2–§9.3 use it).

### V.5 — Eclipse Fraction (analytical, circular orbit) > Verification
- BEFORE: At 500 km the same calculation gives $f_{ecl,max} = 0.378$, $t_{ecl} = 35.8$ min — the EOSat-3U values of Chapter 7 §7.2 and Chapter 9.
- AFTER: At 500 km the same calculation gives $f_{ecl,max} = 0.378$, $t_{ecl} = 35.8$ min, the EOSat-3U values of Chapter 7 §7.2 and Chapter 9.

### V.7 — Link-Budget Algebra > Derivation
- BEFORE: Adding the losses that free space does not include — atmospheric absorption $L_{atm}$, antenna mispointing $L_{point}$, polarisation mismatch $L_{pol}$ and the receive-side feed and line loss $L_{rx}$ between the antenna and the point at which the system noise is referenced — the received carrier power is
- AFTER: Adding the losses that free space does not include (atmospheric absorption $L_{atm}$, antenna mispointing $L_{point}$, polarisation mismatch $L_{pol}$ and the receive-side feed and line loss $L_{rx}$ between the antenna and the point at which the system noise is referenced), the received carrier power is

### V.8 — $E_b/N_0$ versus BER > Derivation
- BEFORE: Chapter 11 §11.6 and Figure 11.4 plot these curves together with a representative concatenated (convolutional + Reed–Solomon) coded curve, whose horizontal offset from the uncoded curve at a given BER is the coding gain — about 7 dB at BER $10^{-5}$ for that scheme, more for LDPC codes.
- AFTER: Chapter 11 §11.6 and Figure 11.4 plot these curves together with a representative concatenated (convolutional + Reed–Solomon) coded curve, whose horizontal offset from the uncoded curve at a given BER is the coding gain: about 7 dB at BER $10^{-5}$ for that scheme, and more for LDPC codes.

### V.8 — $E_b/N_0$ versus BER > Verification
- BEFORE: To one significant figure this is $10^{-5}$, which is why 9.6 dB is the figure usually quoted for uncoded BPSK at BER $10^{-5}$.
- AFTER: To one significant figure this is $10^{-5}$, so 9.6 dB is the figure usually quoted for uncoded BPSK at BER $10^{-5}$.

### V.9 — Ground Sample Distance Geometry > Derivation (pixel limit)
- BEFORE: The achievable GSD is the *larger* of the two — the system cannot resolve better than the optics allow, nor better than the detector samples.
- AFTER: The achievable GSD is the *larger* of the two: the system cannot resolve better than the optics allow, nor better than the detector samples.

### V.9 — Ground Sample Distance Geometry > Verification
- BEFORE: $\text{GSD}_{diff} = 1.22 \times 550 \times 10^{-9} \times 5 \times 10^5 / 0.09 = 3.7$ m; with $p = 5.5$ µm and $f = 500$ mm, $\text{GSD}_{pix} = 5.5 \times 10^{-6} \times 5 \times 10^5 / 0.5 = 5.5$ m — pixel-limited, so the achievable GSD is 5.5 m.
- AFTER: $\text{GSD}_{diff} = 1.22 \times 550 \times 10^{-9} \times 5 \times 10^5 / 0.09 = 3.7$ m; with $p = 5.5$ µm and $f = 500$ mm, $\text{GSD}_{pix} = 5.5 \times 10^{-6} \times 5 \times 10^5 / 0.5 = 5.5$ m. The imager is pixel-limited, so the achievable GSD is 5.5 m.

### V.10 — Radiative Thermal Equilibrium > Derivation
- BEFORE: The ratio $\alpha_s/\varepsilon$ is the dominant design knob.
- AFTER: The ratio $\alpha_s/\varepsilon$ dominates the result.

### V.10 — Radiative Thermal Equilibrium > Verification
- BEFORE: The same balance with $\alpha_s/\varepsilon \approx 5$ (bare polished aluminium) gives roughly +120 °C — the reason bare metal is never left facing the Sun.
- AFTER: The same balance with $\alpha_s/\varepsilon \approx 5$ (bare polished aluminium) gives roughly +120 °C, so bare metal is never left facing the Sun.

### V.11 — Solar Array Sizing > Derivation
- BEFORE: — the array power required at end of life (Chapter 9 §9.2, step 2).
- AFTER: This is the array power required at end of life (Chapter 9 §9.2, step 2).

### V.11 — Solar Array Sizing > Derivation
- BEFORE: Here $\theta$ is the angle between the array normal and the Sun vector — zero for a Sun-tracking array; for a body-fixed panel on a nadir-pointed spacecraft it is set by the orbit $\beta$-angle (a panel whose normal is perpendicular to the orbit plane sees $\theta = 90° - |\beta|$ constantly; a zenith panel sees $\cos\theta = \cos\beta\cos\nu$ varying through the sunlit arc, so its sunlit-arc average is used).
- AFTER: Here $\theta$ is the angle between the array normal and the Sun vector. It is zero for a Sun-tracking array; for a body-fixed panel on a nadir-pointed spacecraft it is set by the orbit $\beta$-angle (a panel whose normal is perpendicular to the orbit plane sees $\theta = 90° - |\beta|$ constantly; a zenith panel sees $\cos\theta = \cos\beta\cos\nu$ varying through the sunlit arc, so its sunlit-arc average is used).

### V.11 — Solar Array Sizing > Equivalence to the eclipse-fraction form
- BEFORE: The Chapter 9 form is preferred because it separates the peak sunlit mode from the eclipse mode (the array must cover the worst sunlit mode, not the average) and because it keeps the two path efficiencies distinct.
- AFTER: The Chapter 9 form is preferred because it separates the peak sunlit mode from the eclipse mode (the array must cover the worst sunlit mode rather than the average) and because it keeps the two path efficiencies distinct.

### V.11 — Solar Array Sizing > Verification
- BEFORE: The EOSat-3U case of Chapter 9 §9.2 — $P_{sun} = 13.5$ W, $P_{ecl} = 4.5$ W, $t_{sun} = 58.8$ min, $t_{ecl} = 35.8$ min, $\eta_{sun} = 0.90$, $\eta_{ecl} = 0.786$ — gives $P_{SA,EOL} = 18.5$ W, $P_{SA,BOL} = 21.45$ W and $A_{SA} = 0.0704$ m².
- AFTER: The EOSat-3U case of Chapter 9 §9.2 ($P_{sun} = 13.5$ W, $P_{ecl} = 4.5$ W, $t_{sun} = 58.8$ min, $t_{ecl} = 35.8$ min, $\eta_{sun} = 0.90$, $\eta_{ecl} = 0.786$) gives $P_{SA,EOL} = 18.5$ W, $P_{SA,BOL} = 21.45$ W and $A_{SA} = 0.0704$ m².

### V.12 — Battery Sizing > Derivation
- BEFORE: — the form of Chapter 9 §9.3.
- AFTER: This is the form of Chapter 9 §9.3.

### V.12 — Battery Sizing > Verification
- BEFORE: A three-year mission at 15 eclipses per day is about 16 650 cycles; the fits of Chapter 9 §9.3.2 (Figure 9.4) give that many cycles only below about 17 % DoD for NMC cells and 14 % for NCA, so cycle life, not energy, sets the size: the 22 Wh pack selected in Chapter 9 runs at 13 % DoD ($2.83/22$).
- AFTER: A three-year mission at 15 eclipses per day is about 16 650 cycles; the fits of Chapter 9 §9.3.2 (Figure 9.4) give that many cycles only below about 17 % DoD for NMC cells and 14 % for NCA, so cycle life sets the size rather than energy: the 22 Wh pack selected in Chapter 9 runs at 13 % DoD ($2.83/22$).

### V.14 — Disturbance Torque Order-of-Magnitude > Derivation (aerodynamic drag)
- BEFORE: With a 10 cm lever arm (a deployed panel far off the centre of mass) the figure is five times larger; across the solar cycle $\rho$ at 500 km varies by more than an order of magnitude either way, which is why Chapter 10 Figure 10.4 shows a band rather than a line.
- AFTER: With a 10 cm lever arm (a deployed panel far off the centre of mass) the figure is five times larger; across the solar cycle $\rho$ at 500 km varies by more than an order of magnitude either way, and Chapter 10 Figure 10.4 therefore shows a band rather than a line.

### V.14 — Disturbance Torque Order-of-Magnitude > Verification
- BEFORE: Chapter 10 Figure 10.4 shows the accumulated wheel momentum against orbits since the last desaturation, and the order-of-magnitude disturbance torques by source, for a spacecraft of a few tens of kilograms; the EOSat-3U values of Chapter 10 §10.2 are roughly a tenth of those, and for a 3U at 500 km the magnetic torque, not drag, dominates.
- AFTER: Chapter 10 Figure 10.4 shows the accumulated wheel momentum against orbits since the last desaturation, and the order-of-magnitude disturbance torques by source, for a spacecraft of a few tens of kilograms; the EOSat-3U values of Chapter 10 §10.2 are roughly a tenth of those, and for a 3U at 500 km the magnetic torque dominates over drag.

### V.15 — Daily Data Volume Closure
- BEFORE: $C = 4 \times 10^6 \times 5 \times 360 \times 0.85 / 8 = 765$ MB/day against 720 MB/day generated — closes, with a thin 6 % margin (the case of Chapter 11 §11.9 and Chapter 17 §17.2.4). UniSat-1 at 4800 bit/s with five minutes of usable contact per pass to a single station: 0.61 MB/day against 1.13 MB/day generated — does not close (Chapter 11 §11.8.2, Chapter 17 §17.6).
- AFTER: $C = 4 \times 10^6 \times 5 \times 360 \times 0.85 / 8 = 765$ MB/day against 720 MB/day generated, so the budget closes with a thin 6 % margin (the case of Chapter 11 §11.9 and Chapter 17 §17.2.4). UniSat-1 at 4800 bit/s with five minutes of usable contact per pass to a single station: 0.61 MB/day against 1.13 MB/day generated, so the budget does not close (Chapter 11 §11.8.2, Chapter 17 §17.6).
