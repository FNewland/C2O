# Appendix D — Derivations

The chapters use a small set of results that a test engineer needs often enough to know where they come from. This appendix derives each one, states the assumptions it rests on, and checks it against an independent numerical route. Every number quoted here is produced by `analysis/ch94_derivations.py`, which takes the spacecraft values from the volume's baseline script so that the appendix and the chapters agree.

## D.1 Integrating an acceleration spectral density on log–log segments

A random vibration specification is a table of break points $(f_i, W_i)$, with the acceleration spectral density (ASD) $W$ in g²/Hz varying as a straight line between break points on log–log axes. Between $f_1$ and $f_2$ the ASD is therefore a power law,

$$W(f) = W_1 \left(\frac{f}{f_1}\right)^{n}, \qquad n = \frac{\ln(W_2/W_1)}{\ln(f_2/f_1)}$$

A slope quoted in dB per octave, $s$, gives $n = s / (10\log_{10}2) = s/3.0103$, so +3 dB/oct is $n \approx 1$ and −6 dB/oct is $n \approx -2$. The mean square acceleration in the segment is the area under $W$:

$$\int_{f_1}^{f_2} W\,df = \frac{W_1 f_1}{n+1}\left[\left(\frac{f_2}{f_1}\right)^{n+1} - 1\right] \quad (n \neq -1), \qquad W_1 f_1 \ln\frac{f_2}{f_1} \quad (n = -1)$$

and the overall level is the square root of the sum over segments, $g_{rms} = \sqrt{\sum_k \int W\,df}$. The special case matters in practice: a −3 dB/oct roll-off is $n = -0.9966$, close enough to −1 that the general formula loses precision in single-precision arithmetic.

*Check.* For the GEVS component workmanship spectrum (0.01 g²/Hz at 20 Hz, +3 dB/oct to 0.04 g²/Hz at 80 Hz, flat to 500 Hz, −3 dB/oct to 2000 Hz) the three segments contribute 1.50, 16.80 and 27.79 g², and the closed form gives 6.789 grms; a numerical integration on 200 001 logarithmically spaced points gives the same 6.789 grms, against the 6.8 grms GEVS publishes [GEVS Table 2.4-4]. Treating the last segment as exactly −1 gives 27.73 g², which shows the size of the special-case approximation.

*[Source: analysis/ch94_derivations.py §D.1; analysis/ch03_test_levels.py]*

## D.2 Why +3 dB on a spectrum multiplies grms by √2

A level in decibels compares powers, and an ASD is a power-like quantity (acceleration squared per hertz). Adding $\Delta$ dB to every break point multiplies every $W_i$ by $10^{\Delta/10}$. The integral of D.1 is linear in $W$, so the mean square is multiplied by the same factor and the rms by its square root, $10^{\Delta/20}$. For $\Delta = 3$ dB the ASD factor is $10^{0.3} = 1.995$ and the grms factor $10^{0.15} = 1.4125$; the engineering convention rounds the ASD factor to 2, which makes the grms factor exactly $\sqrt{2} = 1.4142$. GEVS's qualification and acceptance spectra differ by exactly a factor 2 in ASD, which is why their overall levels, 14.1 and 10.0 grms, are in the ratio 1.4142.

*[Source: analysis/ch94_derivations.py §D.2; GEVS Table 2.4-3]*

## D.3 Miles' equation

A unit on a structure responds to base vibration roughly as a single-degree-of-freedom (SDOF) oscillator of natural frequency $f_n$ and damping ratio $\zeta = 1/(2Q)$. The absolute acceleration of the mass for base acceleration $\ddot{u}$ at frequency $f$ is $\ddot{x} = H(f)\,\ddot{u}$ with transmissibility

$$|H(f)|^2 = \frac{1 + (2\zeta r)^2}{(1 - r^2)^2 + (2\zeta r)^2}, \qquad r = \frac{f}{f_n}$$

For a random input the response mean square is $\int |H|^2 W\,df$. If $W$ is roughly constant, equal to $W(f_n)$, over the resonance (whose half-power bandwidth is $f_n/Q$), the integral can be done with the standard result $\int_0^\infty dr / [(1-r^2)^2 + (2\zeta r)^2] = \pi/(4\zeta)$, neglecting the numerator term $(2\zeta r)^2$, which is small for $Q$ of order 10. That gives Miles' equation:

$$\ddot{x}_{rms} \approx \sqrt{\frac{\pi}{2}\,f_n\,Q\,W(f_n)}$$

with $W$ in g²/Hz and the result in g rms. The same integral without the numerator, divided by $\omega_n^4$, gives the rms relative displacement $z_{rms} = \ddot{x}_{rms}\,g_0/(2\pi f_n)^2$, which is what a designer compares with clearances and what Chapter 9 uses for stroke and sway-space estimates.

*Check.* For $f_n$ = 150 Hz (the first-mode frequency below which GEVS Appendix B asks for a sine test, V1-X04), $Q$ = 10 and the 0.04 g²/Hz that governs the EOSAT-1 envelope between 60 and 667 Hz (NUMBERS H1.6), Miles gives 9.708 grms. Numerical integration of the full transmissibility over a flat 0.04 g²/Hz gives 9.715 grms between 20 and 2000 Hz and 9.757 grms over an unbounded band; the difference, 0.5 %, is the numerator term Miles neglects. The 3σ peak is 29.1 g. The relative displacement by numerical integration and by the Miles route both give 0.107 mm rms.

*[Source: analysis/ch94_derivations.py §D.3]*

Miles' equation assumes a flat input near $f_n$, one dominant mode and light damping. It underestimates when the input rises steeply through the resonance, and it says nothing about the force the unit puts back into its support, which is what force limiting (NASA-HDBK-7004) addresses.

## D.4 Sine displacement and the crossover frequency

A sinusoidal acceleration of amplitude $a$ at frequency $f$ corresponds to a displacement amplitude

$$d = \frac{a}{(2\pi f)^2}$$

because $x = d\sin\omega t$ gives $\ddot{x} = -\omega^2 d \sin\omega t$. Low frequencies need large displacements: the protoflight lateral sine level for EOSAT-1, 1.25 × 1.5 g = 1.875 g, needs 18.6 mm (zero to peak) at 5 Hz, computed both directly and through the velocity amplitude $v = a/\omega$, $d = v/\omega$. A shaker with a stroke limit $d_{max}$ can deliver the acceleration only above the crossover frequency

$$f_c = \frac{1}{2\pi}\sqrt{\frac{a}{d_{max}}}$$

which is 6.06 Hz for 12.7 mm zero to peak (a 25.4 mm peak-to-peak stroke); below it the test runs at constant displacement. Substituting $f_c$ back gives exactly 12.7 mm, the check.

*[Source: analysis/ch94_derivations.py §D.4; NUMBERS H2.2, H2.3]*

## D.5 Radiative time constant and settling in thermal vacuum

In a chamber with a cold shroud and no conductive coupling, a spacecraft of heat capacity $C$, external area $A$ and mean infrared emissivity $\varepsilon$ exchanges heat with a shroud at $T_s$ as

$$C\,\frac{dT}{dt} = -\varepsilon\,\sigma A\,(T^4 - T_s^4)$$

Linearising about a temperature $\bar{T}$, $T^4 - T_s^4 \approx 4\bar{T}^3 (T - T_s)$, gives a first-order system with time constant

$$\tau = \frac{C}{4\,\varepsilon\,\sigma\,A\,\bar{T}^3}$$

After a step, the temperature approaches the new plateau as $e^{-t/\tau}$, so reaching within 1 K of a 10 K step takes $\tau \ln 10$.

*Check.* With the EOSAT-1 network values (C = 10 939 J/K, A = 0.2838 m², ε = 0.870, NUMBERS H4.1–H4.3) and $\bar{T}$ = 293.15 K, τ = 2.15 h. The nonlinear equation integrated numerically for a 10 K step from 293.15 K to 303.15 K reaches within 1 K in 4.57 h; the linear estimate at the mean temperature gives 4.71 h, 3 % longer. Both reproduce NUMBERS H4.4 and H4.5. The result explains why a CubeSat chamber uses a temperature-controlled baseplate as well as the shroud: radiation alone takes most of a working shift to settle each plateau (Chapter 10).

*[Source: analysis/ch94_derivations.py §D.5; analysis/00_baseline_check.py H4]*

## D.6 Field and torque of a magnetic dipole

A spacecraft's residual magnetic moment $\mathbf{m}$ produces, at distance $r$ along its axis, a field

$$B_{axis} = \frac{\mu_0\,m}{2\pi r^3}$$

and half that value in the equatorial plane. The result follows from the scalar potential $\phi = m\cos\theta/(4\pi r^2)$ with $\mathbf{B} = -\mu_0\nabla\phi$: on the axis ($\theta = 0$), $B = -\mu_0\,\partial\phi/\partial r = \mu_0 m/(2\pi r^3)$. In orbit the moment feels a torque $\boldsymbol{\tau} = \mathbf{m} \times \mathbf{B}_{Earth}$, of magnitude at most $mB$.

*Check.* EOSAT-1's configured residual dipole $(0.008, -0.005, 0.006)$ A·m² has magnitude 0.01118 A·m² (`aocs.yaml`), giving 2.236 nT on axis at 1 m and 1.118 nT at the equator, and a torque of at most 3.35 × 10⁻⁷ N·m in a 30 µT field. A finite-difference gradient of the potential gives the same 2.236 nT. These are NUMBERS H6.4–H6.6; Chapter 11 uses them to set the resolution a dipole measurement needs.

*[Source: analysis/ch94_derivations.py §D.6]*

## D.7 Doppler shift and Doppler rate for a pass

The received frequency is shifted by $f_D = -f\dot{\rho}/c$, where $\dot{\rho}$ is the range rate. For a circular orbit of radius $r = R + h$ over a spherical, non-rotating Earth, and a pass directly overhead, the Earth-central angle between station and spacecraft is $\theta = \omega t$ with $\omega = v/r$ and $v = \sqrt{\mu/r}$. The law of cosines gives

$$\rho^2 = r^2 + R^2 - 2rR\cos\theta$$

Differentiating once, $\rho\dot{\rho} = rR\omega\sin\theta$. Differentiating again and evaluating at closest approach ($\theta = 0$, $\rho = h$, $\dot{\rho} = 0$) gives $h\ddot{\rho} = rR\omega^2$, so

$$\ddot{\rho}_{max} = \frac{rR\omega^2}{h} = \frac{v^2 R}{r\,h}, \qquad \dot{f}_{D,max} = \frac{f}{c}\,\frac{v^2 R}{r\,h}$$

*Check.* For R = 6371 km and h = 513 km, v = 7609.4 m/s and $\ddot{\rho}$ = 104.459 m/s²; a central finite difference of $\rho(t)$ with a 0.01 s step gives 104.459 m/s². At 2200 MHz the Doppler rate is 766.6 Hz/s. Chapter 13 compares this with the SGP4 maximum over five stations, 790.7 Hz/s, and explains the 3 % difference by the TLE's lower mean radius.

*[Source: analysis/ch94_derivations.py §D.7; analysis/ch13_doppler.py]*

## D.8 How many bits demonstrate a bit error rate

If bits fail independently with probability $p$, the chance of seeing no errors in $N$ bits is $(1-p)^N$. To claim with confidence $CL$ that the error rate is at most $p$, the test must make "no errors if the rate were $p$" improbable: $(1-p)^N \le 1 - CL$, so

$$N \ge \frac{\ln(1 - CL)}{\ln(1 - p)} \approx \frac{-\ln(1 - CL)}{p}$$

where the approximation uses $\ln(1-p) \approx -p$ for small $p$, equivalent to a Poisson count with mean $Np$. For $p$ = 10⁻⁵ and 95 % confidence, $N$ = 2.9957 × 10⁵ bits by the Poisson form and 2.9957 × 10⁵ by the exact form (they differ in the fifth figure). The rule of thumb "three over p" comes from $-\ln 0.05 = 3.00$. If errors are seen, the bound needs more bits; the chi-squared form of the Poisson confidence interval gives the count.

*[Source: analysis/ch94_derivations.py §D.8]*

## D.9 Setting a timer that must not fire early

A timer with fractional tolerance $\delta$ (it may run fast by up to $\delta$) and nominal setting $t_{set}$ fires no earlier than $t_{set}(1 - \delta)$. A rule "not earlier than $T$" is met for every unit only if

$$t_{set} \ge \frac{T}{1 - \delta}$$

For the CDS 45-minute RF rule and a 1 % timer, $t_{set}$ ≥ 2727.3 s; for the 30-minute deployables rule, 1818.2 s. Chapter 15 tabulates the settings for other tolerances and Chapter 6 discusses EOSAT-1's 1800 s timer (V1-DR-07).

*[Source: analysis/ch94_derivations.py §D.9; analysis/ch15_soc_budget.py]*

## D.10 State of charge after a period with no charging

A battery of capacity $C_{Ah}$ charged to 100 % and left with a constant drain current $I$ and a cell self-discharge rate $r_{sd}$ (percent per month) has, after $t$ days,

$$SoC(t) = 100 - 100\,\frac{24\,I\,t}{C_{Ah}} - r_{sd}\,\frac{t}{30.44}$$

The first term is coulomb counting; the second is a linear model of self-discharge, adequate for the weeks of a launch campaign at room temperature, with the rate itself an assumption until the cell supplier or S3 provides it. The latest permissible last-charge date for a target $SoC_{min}$ at launch follows by setting $SoC(t) = SoC_{min}$ and solving for $t$. Chapter 15 Worked example 15.1 applies it to EOSAT-1.

---

## References

1. NASA Goddard Space Flight Center, *General Environmental Verification Standard*, GSFC-STD-7000B, 28 April 2021, Tables 2.4-3 and 2.4-4. [https://standards.nasa.gov/sites/default/files/standards/GSFC/B/0/gsfc-std-7000b_signature_cycle_04_28_2021_fixed_links.pdf](https://standards.nasa.gov/sites/default/files/standards/GSFC/B/0/gsfc-std-7000b_signature_cycle_04_28_2021_fixed_links.pdf)
2. NASA, *Force Limited Vibration Testing*, NASA-HDBK-7004C, 30 November 2012. [https://everyspec.com/NASA/NASA-NASA-HDBK/NASA-HDBK-7004C_46750/](https://everyspec.com/NASA/NASA-NASA-HDBK/NASA-HDBK-7004C_46750/)
3. NASA, *Dynamic Environmental Criteria*, NASA-HDBK-7005, 4 December 2000. [https://everyspec.com/NASA/NASA-NASA-HDBK/NASA-HDBK-7005_2000_39105/](https://everyspec.com/NASA/NASA-NASA-HDBK/NASA-HDBK-7005_2000_39105/)
