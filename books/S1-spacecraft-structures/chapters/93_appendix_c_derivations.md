# Appendix C — Derivations

This appendix collects seven derivations that the chapters use and do not derive in full. Each ends with the check that was run on it; the numbers come from `analysis/chApp_C_derivation_checks.py`, which writes `analysis/out/chApp_C.json`. The notation follows the chapters: $f$ in Hz, $\omega = 2\pi f$ in rad/s, $\zeta$ the damping ratio and $Q = 1/(2\zeta)$ the amplification at resonance, $P(f)$ an acceleration spectral density in g²/Hz.

## C.1 Miles' equation from the single-degree-of-freedom integral

A mass $m$ on a spring $k$ and damper $c$ is driven through its base by an acceleration $\ddot{u}(t)$. With $\omega_n^2 = k/m$ and $2\zeta\omega_n = c/m$, the absolute acceleration of the mass $\ddot{x}$ is related to the base acceleration in the frequency domain by the transmissibility

$$H(f) = \frac{1 + 2i\zeta r}{1 - r^2 + 2i\zeta r}, \quad r = f/f_n$$

so that

$$|H|^2 = \frac{1 + (2\zeta r)^2}{(1 - r^2)^2 + (2\zeta r)^2}$$

For a stationary random input of spectral density $P(f)$, the output spectral density is $|H|^2 P$, and the mean-square response is

$$\ddot{x}_{rms}^2 = \int_0^\infty |H(f)|^2 P(f)\, df$$

If $P$ is constant, equal to $P_n$, over the band in which $|H|^2$ is large, it comes out of the integral, and the remaining integral has a closed form. Substituting $r = f/f_n$,

$$\int_0^\infty |H|^2 df = f_n \int_0^\infty \frac{1 + 4\zeta^2 r^2}{(1 - r^2)^2 + 4\zeta^2 r^2}\, dr = \frac{\pi f_n}{4\zeta}\left(1 + 4\zeta^2\right)$$

The integral is a standard rational form: the denominator factors into two quadratics in $r$ with complex roots, and residues or partial fractions give $\pi/(4\zeta)$ for the term without $r^2$ in the numerator and $\pi\zeta$ for the $4\zeta^2 r^2$ term. Hence

$$\ddot{x}_{rms}^2 = \frac{\pi}{2} f_n Q P_n \left(1 + \frac{1}{4Q^2}\right)$$

Miles' equation drops the bracket, which is the contribution of the damper force transmitted directly from the base:

$$\ddot{x}_{rms} = \sqrt{\frac{\pi}{2} f_n Q P_n}$$

For Q = 10 the bracket is 1.0025 and its square root 1.0050, so Miles' equation is 0.5 % low for a flat spectrum extending to infinity. In practice the spectrum is band-limited, which removes some of the high-frequency tail and moves the exact result back towards Miles. The approximation fails when $P$ changes appreciably across the half-power bandwidth $f_n/Q$, which is why Chapter 9 maps its error across the EOSAT-1 spectrum.

**Check.** For $f_n$ = 300 Hz and Q = 10, numerical quadrature of $|H|^2$ gives 4 759.51 Hz, equal to $\pi f_n (1 + 4\zeta^2)/(4\zeta)$ to machine precision. With $P_n$ = 0.04 g²/Hz, Miles gives 13.73 g rms and the infinite-band flat-spectrum result 13.80 g rms, a ratio of 1.00499. On EOSAT-1's band-limited envelope, whose plateau is the same 0.04 g²/Hz, Chapter 9 obtains 13.73 g rms by Miles and 13.74 g rms by integration over 20–2000 Hz (NUMBERS H5.2).

## C.2 The exact integral of a log–log PSD segment

Test and environment spectra are specified as breakpoints joined by straight lines on log–log axes. Between $(f_1, P_1)$ and $(f_2, P_2)$ the spectrum is therefore a power law,

$$P(f) = P_1\left(\frac{f}{f_1}\right)^n, \quad n = \frac{\ln(P_2/P_1)}{\ln(f_2/f_1)}$$

A slope quoted in dB per octave converts to $n$ through $n = s_{dB}/(10\log_{10}2) = s_{dB}/3.0103$, so +3 dB/oct is $n \approx 1$ and −6 dB/oct is $n \approx -2$. Integrating,

$$\int_{f_1}^{f_2} P\, df = \frac{P_1 f_1}{n + 1}\left[\left(\frac{f_2}{f_1}\right)^{n+1} - 1\right], \quad n \ne -1$$

and, for $n = -1$ (−3 dB/oct exactly),

$$\int_{f_1}^{f_2} P\, df = P_1 f_1 \ln\frac{f_2}{f_1}$$

which is the limit of the first form as $n \to -1$. The g rms of the spectrum is the square root of the sum of the segment integrals. Integrating a log–log spectrum with a trapezoid in linear coordinates overestimates every sloped segment, because the straight chord lies above the convex power law; Chapter 2 measures the error at 7.33 % for the SpaceX MPE.

**Check.** For the SpaceX MPE (RPUG Table 4-6), the segment formula gives 5.5678 g rms; a trapezoid on 200 001 logarithmically spaced points of the log-interpolated spectrum gives the same value to within 10⁻⁹; the published value is 5.57 g rms.

## C.3 First frequency of a simply supported rectangular plate

A thin plate of flexural rigidity $D = Eh^3/[12(1 - \nu^2)]$ and areal density $\rho h$ obeys

$$D\nabla^4 w + \rho h \frac{\partial^2 w}{\partial t^2} = 0$$

On a rectangle $0 \le x \le a$, $0 \le y \le b$ with simply supported edges ($w = 0$ and zero bending moment, which for a straight edge means $\partial^2 w/\partial n^2 = 0$), the separable function

$$w = W\sin\frac{m\pi x}{a}\sin\frac{n\pi y}{b}\, e^{i\omega t}$$

satisfies every boundary condition. Substituting, $\nabla^4 w = \pi^4 (m^2/a^2 + n^2/b^2)^2 w$, and the equation gives

$$\omega_{mn} = \pi^2\left(\frac{m^2}{a^2} + \frac{n^2}{b^2}\right)\sqrt{\frac{D}{\rho h}}$$

The first mode, $m = n = 1$, in Hz:

$$f_{11} = \frac{\pi}{2}\left(\frac{1}{a^2} + \frac{1}{b^2}\right)\sqrt{\frac{D}{\rho h}}$$

The solution is exact within Kirchhoff theory, and it is the benchmark for numerical plate models. For other boundary conditions no separable solution exists and the frequency parameters are tabulated from series or energy solutions [NASA-SP-160].

**Check.** For EOSAT-1's stowed wing panel (209 × 342 mm, D = 6.94 N·m, ρh = 7.48 kg/m²) the formula gives 47.573 Hz; a finite-difference solution of the eigenproblem on 20, 40 and 80 points, Richardson-extrapolated, gives 47.572 Hz (NUMBERS H4.5).

## C.4 Effective mass

A structure with mass matrix $\mathbf{M}$, stiffness matrix $\mathbf{K}$ and modes $\boldsymbol{\phi}_r$ is driven by a base translation $u(t)$ in one direction. Writing the absolute displacement as $\mathbf{x} = \mathbf{y} + \mathbf{t}\,u$, where $\mathbf{t}$ is the rigid-body vector (1 in each degree of freedom along the direction of motion, 0 elsewhere) and $\mathbf{y}$ the motion relative to the base, the equation of motion becomes

$$\mathbf{M}\ddot{\mathbf{y}} + \mathbf{C}\dot{\mathbf{y}} + \mathbf{K}\mathbf{y} = -\mathbf{M}\mathbf{t}\,\ddot{u}$$

Expanding $\mathbf{y} = \sum_r \boldsymbol{\phi}_r q_r$ and using orthogonality gives, for each mode,

$$\ddot{q}_r + 2\zeta_r\omega_r\dot{q}_r + \omega_r^2 q_r = -\Gamma_r\ddot{u}, \quad \Gamma_r = \frac{\boldsymbol{\phi}_r^{\mathsf{T}}\mathbf{M}\mathbf{t}}{\boldsymbol{\phi}_r^{\mathsf{T}}\mathbf{M}\boldsymbol{\phi}_r}$$

The force at the base is $F = \mathbf{t}^{\mathsf{T}}\mathbf{M}\ddot{\mathbf{x}}$. The contribution of mode $r$ to it, per unit of modal response, defines the effective mass

$$m_{eff,r} = \frac{(\boldsymbol{\phi}_r^{\mathsf{T}}\mathbf{M}\mathbf{t})^2}{\boldsymbol{\phi}_r^{\mathsf{T}}\mathbf{M}\boldsymbol{\phi}_r}$$

which does not depend on how the mode is normalised. Expanding $\mathbf{t}$ itself in the modes, $\mathbf{t} = \sum_r \Gamma_r\boldsymbol{\phi}_r$, and forming $\mathbf{t}^{\mathsf{T}}\mathbf{M}\mathbf{t}$ shows that the effective masses of all the modes sum to the total mass moving in that direction. ECSS-E-ST-32-11 uses the effective mass to rank modes and sets its correlation criteria by it [ECSS-E-ST-32-11]. A fixed-base model in which some mass sits on the supports reports that mass separately: it moves with the base and appears in no mode (Chapter 8's "support mass" and Chapter 13's "residual mass").

**Check.** A two-degree-of-freedom chain, 10 kg on 4.0 × 10⁷ N/m carrying 1.1 kg on 3.9 × 10⁶ N/m, has modes at 262.4 and 363.5 Hz with effective masses 7.167 and 3.933 kg, which sum to 11.100 kg, the total.

## C.5 The load-introduction factor of a preloaded joint

A bolt clamps a stack of members with preload $F_p$. Let the bolt stiffness be $k_b$ and the clamped members' stiffness $k_c$, both in the bolt's axis. An external tensile load $P$ applied at the bolt head and nut faces stretches the bolt by $\delta$ and relieves the members by the same $\delta$, so the bolt gains $k_b\delta$ and the members lose $k_c\delta$, with $k_b\delta + k_c\delta = P$. The bolt's share is

$$\Delta F_b = \frac{k_b}{k_b + k_c} P = \Phi P$$

In a real joint the load enters inside the clamped stack, between its outer faces; only the part of the members between the planes of load introduction is unloaded, and the rest acts in series with the bolt. NASA-TM-106943 and ECSS-E-HB-32-23 represent this by a load-introduction factor $n$ between 0 and 1, which gives a bolt share of $n\Phi P$ and a member relief of $(1 - n\Phi)P$ [NASA-TM-106943; ECSS-E-HB-32-23]. The joint separates when the member relief equals the preload, at

$$P_{sep} = \frac{F_p}{1 - n\Phi}$$

**Check (limiting cases).** With $k_b/k_c$ = 1/4 and $n$ = 0.5, the bolt sees 10 % of the external load. Infinitely stiff members ($k_c \to \infty$) give $\Phi \to 0$: the bolt sees nothing until separation. Infinitely soft members ($k_c \to 0$) with $n = 1$ give $\Phi \to 1$: the bolt carries all of it, as an unpreloaded bolt would.

## C.6 The motorisation rule

A mechanism that must move against resistive torques needs a driving torque with margin over them. ECSS-E-ST-33-01 writes the minimum driving torque as twice the sum of the resistive torques, each multiplied by an uncertainty factor that depends on its kind and on whether it was measured or estimated, plus terms for the torque needed to achieve the required acceleration and for any delivered output torque (clause 4.7.5.3 and Table 4-2) [ECSS-E-ST-33-01]. For a deployment with negligible delivered torque and acceleration torque,

$$T_{min} = 2\left(1.2\, T_S + 3\, T_{FR} + 3\, T_{HY} + 3\, T_{HA} + 3\, T_{AD}\right)$$

where $T_S$ is a spring torque that opposes motion (zero for the driving spring itself), $T_{FR}$ friction, $T_{HY}$ hysteresis, $T_{HA}$ harness and $T_{AD}$ adhesion, all with the factors for theoretical (unmeasured) values. The factor of 2 is a margin on the factored sum; the factors of 3 recognise that friction, hysteresis, harness and adhesion torques of an unbuilt mechanism are known to perhaps a factor of three. Measured values carry smaller factors, which is why a mechanism's torque margin improves after its engineering-model test. The driving spring's torque must exceed $T_{min}$ over the whole range of travel, at the worst temperature and at end of life.

**Check (arithmetic).** With friction 0.010 N·m, hysteresis 0.002 N·m, harness 0.005 N·m and adhesion 0.001 N·m, $T_{min}$ = 2 × 3 × 0.018 = 0.108 N·m. Chapter 11 applies the rule to EOSAT-1's wing hinge with its own torque estimates.

## C.7 The Rayleigh quotient

For a conservative system vibrating in a shape $\mathbf{v}$ at frequency $\omega$, the maximum strain energy $\frac{1}{2}\mathbf{v}^{\mathsf{T}}\mathbf{K}\mathbf{v}$ equals the maximum kinetic energy $\frac{1}{2}\omega^2\mathbf{v}^{\mathsf{T}}\mathbf{M}\mathbf{v}$, so

$$\omega^2 = R(\mathbf{v}) = \frac{\mathbf{v}^{\mathsf{T}}\mathbf{K}\mathbf{v}}{\mathbf{v}^{\mathsf{T}}\mathbf{M}\mathbf{v}}$$

Expanding any admissible $\mathbf{v}$ in the true modes shows that $R(\mathbf{v}) \ge \omega_1^2$, with equality only for the first mode; and because $R$ is stationary at the modes, an error of order $\varepsilon$ in the shape produces an error of order $\varepsilon^2$ in the frequency. A shape that is close to the first mode therefore gives a frequency estimate that is accurate and always high.

A good shape for a structure loaded by its own inertia is its static deflection under gravity applied in the direction of vibration. For lumped masses $m_i$ with static deflections $u_i$ under $m_i g$, the strain energy equals half the work of the gravity loads, and

$$f_R = \frac{1}{2\pi}\sqrt{\frac{g\sum m_i u_i}{\sum m_i u_i^2}}$$

which is the form Chapter 8 uses for EOSAT-1's lumped model.

**Check.** A uniform cantilever (EI = 2.0 × 10⁴ N·m², 10 kg/m, 0.366 m) with a 1 kg tip mass has an exact first frequency of 128.60 Hz from a 200-element eigen-solution. The Rayleigh quotient with the static deflection shape gives 128.92 Hz (+0.25 %); with a quadratic shape $(x/L)^2$, which does not satisfy the free-end conditions, it gives 154.42 Hz (+20.1 %). Both are above the exact value, as the theory requires, and the better shape is much closer.

## References

- [ECSS-E-HB-32-23] ECSS, *Space engineering — Threaded fasteners handbook*, ECSS-E-HB-32-23A Rev.1, 6 February 2023. https://ecss.nl/home/ecss-e-hb-32-23a-rev-1-threaded-fasteners-handbook-6-february-2023/
- [ECSS-E-ST-32-11] ECSS, *Space engineering — Modal survey assessment*, ECSS-E-ST-32-11C, 31 July 2008. https://ecss.nl/wp-content/uploads/standards/ecss-e/ECSS-E-ST-32-11C31July2008.pdf
- [ECSS-E-ST-33-01] ECSS, *Space engineering — Mechanisms*, ECSS-E-ST-33-01C Rev.2, 1 March 2019, clause 4.7.5.3, Table 4-2. https://ecss.nl/wp-content/uploads/2019/05/ECSS-E-ST-33-01C-Rev.2(1March2019).pdf
- [NASA-SP-160] A. W. Leissa, *Vibration of Plates*, NASA SP-160, 1969. https://ntrs.nasa.gov/citations/19700009156
- [NASA-TM-106943] J. A. Chambers, *Preloaded Joint Analysis Methodology for Space Flight Systems*, NASA TM-106943, 1995. https://ntrs.nasa.gov/citations/19960012183
