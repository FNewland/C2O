# Appendix B — Derivations

This appendix collects the derivations the chapters use, each with the independent check that `analysis/appB_checks.py` runs. Symbols: σ = 5.670374419 × 10⁻⁸ W m⁻² K⁻⁴ (CODATA 2018), R the Earth radius, h the altitude, H = (R + h)/R. EOSAT-1 values use R = 6371 km and h = 513 km (`orbit.yaml`), so H = 1.0805.

## B.1 View factor from a flat plate to a spherical Earth

A differential plate dA, its normal at angle θ from nadir, sees the Earth as a disc of angular radius ρ, with sin ρ = 1/H. The view factor is

$$F = \frac{1}{\pi}\int_{\Omega_E} \cos\gamma \, d\Omega$$

where γ is the angle between the plate normal and a direction inside the Earth's disc. For a nadir-facing plate the integral over a cone of half-angle ρ gives

$$F_{nadir} = \frac{1}{\pi}\int_0^{2\pi}\!\!\int_0^{\rho}\cos\gamma\sin\gamma\, d\gamma\, d\phi = \sin^2\rho = \frac{1}{H^2}$$

the Nusselt-sphere result used in TFAWS-2014 [TFAWS-2014]. For a tilted plate there are three regimes. While the whole disc lies in front of the plate, $\theta \le \pi/2 - \rho$, the cosine weighting tilts uniformly and

$$F = \frac{\cos\theta}{H^2}$$

When the plate's horizon cuts the disc, $\pi/2 - \rho < \theta < \pi/2 + \rho$, only part of the disc is seen and

$$F = \frac{1}{2} - \frac{1}{\pi}\arcsin\frac{\sqrt{H^2-1}}{H\sin\theta} + \frac{1}{\pi H^2}\left[\cos\theta\,\arccos\!\left(-\sqrt{H^2-1}\cot\theta\right) - \sqrt{H^2-1}\sqrt{1-H^2\cos^2\theta}\right]$$

and beyond $\theta \ge \pi/2 + \rho$ the plate sees no Earth. Averaging over all orientations of a tumbling plate gives the sphere value $F = (1 - \cos\rho)/2$.

*Check.* At 513 km, closed form against direct quadrature over the disc: nadir 0.856512 against 0.856512, tilt 45° 0.632170 against 0.632170, side 0.264748 against 0.264748; the nadir value equals 1/H² exactly. *[Source: `analysis/appB_checks.py` B1.]*

## B.2 Eclipse fraction of a circular orbit, cylindrical shadow

Take the Sun direction ŝ at angle β out of the orbit plane, and the orbit phase u measured from orbit noon. For a satellite at radius r, its position vector projects onto ŝ as $r\cos\beta\cos u$, and its distance from the shadow axis through the Earth's centre is $r\sqrt{1-\cos^2\beta\cos^2u}$. The satellite is in the cylindrical shadow when it is behind the Earth ($\cos u < 0$) and within one Earth radius of the axis:

$$r^2\left(1 - \cos^2\beta\cos^2 u\right) < R^2$$

At the shadow boundary $\cos u = -\sqrt{1 - R^2/r^2}/\cos\beta$, so the eclipse half-angle about orbit midnight is $\pi - u_b$ and the eclipse fraction is

$$f_e = \frac{1}{\pi}\arccos\!\left(\frac{\sqrt{h^2 + 2Rh}}{(R+h)\cos\beta}\right), \quad |\beta| < \beta^* = \arcsin\frac{R}{R+h}$$

using $r^2 - R^2 = h^2 + 2Rh$. At β = 0 the argument becomes cos β\*, so $f_e = \beta^*/\pi$; for $|\beta| \ge \beta^*$ there is no eclipse.

*Check.* Against a direct count of shadowed phases over 200 000 points per orbit: β = 0, 0.376338 against 0.376335 (and β\*/π = 0.376338); β = 20.8°, 0.367199 against 0.367195; β = 31.2°, 0.353967 against 0.353965. The simulator's conical umbra on the propagated orbit gives 0.351–0.372 (NUMBERS H1). *[Source: B2.]*

## B.3 Radiative cooling of an isolated node

A node of capacitance C radiating εA to a 0 K sink with no input obeys $C\,dT/dt = -\varepsilon A\sigma T^4$. Separating variables,

$$\int_{T_0}^{T}\frac{dT}{T^4} = -\frac{\varepsilon A\sigma}{C}\, t \quad\Rightarrow\quad t(T) = \frac{C}{3\varepsilon A\sigma}\left(\frac{1}{T^3} - \frac{1}{T_0^3}\right)$$

which is the exact benchmark the network solver must reproduce (TOOLS.md benchmark 1).

*Check.* C = 1000 J/K, εA = 0.1 m², 300 K to 200 K: exact 5170.9 s, explicit integration with 0.5 s steps 5171.0 s. *[Source: B3.]*

## B.4 Effective emittance of N radiation shields

Two parallel grey surfaces of emittances ε₁ and ε₂ exchange, per unit area,

$$q = \frac{\sigma\left(T_1^4 - T_2^4\right)}{1/\varepsilon_1 + 1/\varepsilon_2 - 1}$$

Insert N thin shields, each of emittance ε on both sides, between walls of the same emittance. The N + 1 gaps carry the same flux in steady state, each with the resistance $2/\varepsilon - 1$; adding the gaps' $T^4$ differences gives

$$\varepsilon_{eff} = \frac{q}{\sigma\left(T_h^4 - T_c^4\right)} = \frac{1}{(N+1)(2/\varepsilon - 1)}$$

This is the ideal limit; real blankets are worse because of spacer conduction, seams and penetrations (Chapter 7).

*Check.* Against a numerical solution of the shield temperatures for equal flux in every gap, ε = 0.03: N = 0, 0.015228 (the parallel-plate result); N = 1, 0.0076142; N = 5, 0.0025381; N = 20, 7.2516 × 10⁻⁴, identical to the series formula. The N = 20 value is NUMBERS H7, the D1 interface item. *[Source: B4.]*

## B.5 The radiating fin

A plate of conductivity k and thickness t, its root held at $T_b$, radiating from one face with emittance ε to a 0 K sink, obeys along its length x

$$k t\,\frac{d^2T}{dx^2} = \varepsilon\sigma T^4$$

Linearising the emission about the root temperature, $\varepsilon\sigma T^4 \approx \varepsilon\sigma T_b^4 + 4\varepsilon\sigma T_b^3 (T - T_b)$, turns the drop $\theta = T_b - T$ into the classical fin equation with the tangent coefficient

$$m^2 = \frac{4\varepsilon\sigma T_b^3}{k t}$$

and, for an adiabatic tip at x = L, the efficiency (fin emission over the emission of an isothermal fin at $T_b$)

$$\eta = \frac{\tanh(mL)}{mL}$$

*Check.* A 1 mm skin of 6061-T6 (k = 154.4 W/m·K at 293 K, Table 5.1), half-width L = 0.113 m of the ±X face [ASSUMPTION: 1 mm skin, as Chapter 5], ε = 0.87, root 300 K: mL = 0.664, η = 0.875. The nonlinear equation solved as a boundary-value problem gives η = 0.881 with a tip 14.1 K below the root; the root flux equals the integrated emission to 10⁻⁶. Using the secant coefficient $\varepsilon\sigma T_b^3$ instead would give η = 0.965, a common error, because the emission lost along the fin follows the slope of the emission curve. *[Source: B5.]*

## B.6 Stability of explicit Euler on a thermal node

One node with $C\,dT/dt = -G(T - T_s)$ has time constant τ = C/G. An explicit step of length Δt gives

$$T_{n+1} - T_s = \left(1 - \frac{\Delta t}{\tau}\right)\left(T_n - T_s\right)$$

The amplification factor $1 - \Delta t/\tau$ is positive (monotone decay) for Δt < τ, negative (decaying oscillation) for τ < Δt < 2τ, and of magnitude above 1 (divergence) for Δt > 2τ. A network is stable when the condition holds for its fastest mode; using each node's local τ = C_i/ΣG_ij (with radiation linearised as 4σεAT³) is a conservative proxy. The simulator sub-steps at 0.4 τ_min (`tcs.yaml network.integration`), which keeps the factor between 0.6 and 1. *[Source: B6.]*

## B.7 Newton–Raphson Jacobian for a radiative network

The steady network balance is $\mathbf{f}(\mathbf{T}) = \mathbf{0}$ with, for node i,

$$f_i = Q_i - \varepsilon_i A_i\sigma T_i^4 + \sum_j G_{ij}(T_j - T_i) + \sum_j (\varepsilon A)_{ij}\sigma(T_j^4 - T_i^4)$$

Its Jacobian has diagonal and off-diagonal terms

$$\frac{\partial f_i}{\partial T_i} = -4\varepsilon_i A_i\sigma T_i^3 - \sum_j G_{ij} - \sum_j 4(\varepsilon A)_{ij}\sigma T_i^3, \qquad \frac{\partial f_i}{\partial T_j} = G_{ij} + 4(\varepsilon A)_{ij}\sigma T_j^3$$

and Newton's update is $\mathbf{T} \leftarrow \mathbf{T} - \mathbf{J}^{-1}\mathbf{f}$. The same matrix, divided row by row by C_i, gives the linearised dynamics whose eigenvalues set the time constants of Chapter 13.

*Check.* For the 16-node EOSAT-1 network at a non-uniform state (260–320 K), analytic against central-difference Jacobian: largest difference 2.4 × 10⁻¹⁰ W/K against entries up to 8.96 W/K. *[Source: B7.]*

## B.8 Stabilisation time to a rate criterion

A node relaxing as $T - T_\infty = \Delta T_0 e^{-t/\tau}$ has rate $(\Delta T_0/\tau)e^{-t/\tau}$ and reaches a rate $r^*$ at

$$t^* = \tau\ln\frac{\Delta T_0}{\tau\, r^*}$$

Derivation and EOSAT-1 application in Chapter 13, Worked example 13.1.

## B.9 Achievable lift of a Carnot-fraction cooler

A cooler delivering a fraction η of the Carnot coefficient of performance lifts $Q_c = \eta P\,T_c/\Delta T$ with $T_c = T_h - \Delta T$. In steady state the lifted heat equals the parasitic leak and the load, $Q_c = U\!A\,\Delta T + Q_{load}$. Equating and multiplying by ΔT:

$$U\!A\,\Delta T^2 + \left(Q_{load} + \eta P\right)\Delta T - \eta P\,T_h = 0, \qquad \Delta T = \frac{\sqrt{(Q_{load}+\eta P)^2 + 4\,U\!A\,\eta P\,T_h} - (Q_{load}+\eta P)}{2\,U\!A}$$

*Check.* EOSAT-1 (UA 0.833 W/K, ηP = 3.45 W, Q_load 2 W, sink +12 °C): ΔT = 31.24 K, and both expressions for Q_c give 28.04 W. `tcs.yaml` quotes a −19.24 °C floor for this case, which is 12 − 31.24. *[Source: B8.]*

## B.10 Heater authority and duty

A heater of power P on a node coupled to its surroundings by G raises the node's steady temperature by at most P/G, its authority (Chapter 9). Under a thermostat with the heater needed at power $P_{req}$ to hold the setpoint, the duty is $P_{req}/P$; GEVS asks for it to stay below 70 % in the worst cold case [GEVS §2.6.4.1]. Chapter 14 uses the duty as correlation data: in a stable case, $P_{req}$ measured from the duty equals the node's net loss, which gives its mount conductance directly (Problem 14.3).

## References

- [GEVS] NASA GSFC, *General Environmental Verification Standard*, GSFC-STD-7000B, 2021.
- [TFAWS-2014] Rickman, S. L., *Introduction to On-Orbit Thermal Environments*, NESC, TFAWS 2014.
