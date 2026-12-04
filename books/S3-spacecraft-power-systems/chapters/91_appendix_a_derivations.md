# Appendix A — Derivations

This appendix collects the derivations that the chapters use and states each in the form a practising engineer needs: the assumptions, the steps, the result, and a numerical check by an independent route. Every check is computed by `analysis/A_derivations.py`, which reuses the chapter modules (`ch02_geometry.py`, `ch05_cell_model.py`) so that the appendix tests the same code that produced the chapters' numbers.

---

## A.1 Eclipse fraction in a cylindrical shadow

**Assumptions.** Circular orbit of radius $a = R_E + h$; Earth a sphere of radius $R_E$; the Sun at infinite distance, so the shadow is a cylinder of radius $R_E$ behind the Earth; β is the angle between the Sun direction and the orbit plane.

**Derivation.** Place the orbit in the x–y plane with the Sun direction $\hat s = (\cos\beta, 0, \sin\beta)$, and let the spacecraft be at $\vec r = a(\cos\varphi, \sin\varphi, 0)$, with $\varphi$ measured from the point nearest the Sun. The spacecraft is in shadow when it is on the far side of the Earth, $\vec r\cdot\hat s < 0$, and within the cylinder, $|\vec r|^2 - (\vec r\cdot\hat s)^2 < R_E^2$. The second condition is

$$a^2\left(1 - \cos^2\beta\cos^2\varphi\right) < R_E^2 \quad\Longleftrightarrow\quad \cos^2\varphi > \frac{a^2 - R_E^2}{a^2\cos^2\beta}$$

The shadow is therefore an arc centred on $\varphi = \pi$ of half-width $\varphi_e$ with $\cos\varphi_e = \sqrt{a^2 - R_E^2}/(a\cos\beta)$, and since $a^2 - R_E^2 = h^2 + 2R_E h$ the eclipse fraction is

$$f = \frac{1}{\pi}\arccos\left(\frac{\sqrt{h^2 + 2R_E h}}{a\cos\beta}\right)$$

with no eclipse when the argument exceeds one, that is for $|\beta| > \beta^* = \arcsin(R_E/a)$, the Earth's angular radius seen from the orbit (68.1° for EOSAT-1, Chapter 2).

**Check.** A point-by-point shadow test at 400 000 positions round the orbit gives $f$ = 0.357555 at β = −30.66° against 0.357557 from the formula, and 0.378595 against 0.378596 at β = 0. The differences, 2 × 10⁻⁶ and 1 × 10⁻⁶, are the sampling resolution.

## A.2 Conical shadow and penumbra

The Sun is a disc of angular radius α = 0.266° (Chapter 2). Seen from the spacecraft, let ψ be the angle between the directions to the Sun's centre and to the Earth's centre, and ρ the Earth's angular radius. The spacecraft is in umbra when the Earth's disc covers the Sun's completely, $\psi < \rho - \alpha$, and in penumbra when it covers it partly, $\rho - \alpha < \psi < \rho + \alpha$. With the Sun at $\hat s$ as in A.1, $\cos\psi = -\cos\beta\cos\varphi'$ where $\varphi'$ is measured from orbit noon, and the umbra and total-shadow fractions are obtained by integrating these conditions over the orbit.

**Check.** At β = −30.66° the numerical integration of `ch02_geometry.conical_shadow` gives an umbra fraction of 0.355785 and a total-shadow fraction of 0.359325, which bracket the cylindrical fraction 0.357557. The mean of the two equals the cylindrical value to five figures, which is why a linear penumbra ramp leaves the orbit-average generation unchanged (Chapter 13, problem 13.1). Each penumbra crossing lasts about 10 s at EOSAT-1's altitude, which Chapter 2 obtained both numerically (10.0 s) and from the estimate $2\alpha/(n\,d\psi/d\varphi)$ (10.04 s).

## A.3 Orbit-average projected area per face

**Assumptions.** Nominal nadir attitude with +X along the velocity, +Y along the orbit normal and +Z to the zenith; the Sun vector in body axes is $\hat s = (\cos\beta\sin\varphi,\ \sin\beta,\ \cos\beta\cos\varphi)$ with φ from orbit noon; the spacecraft is lit for $|\varphi| < \varphi_s = \pi(1 - f)$; each face receives $\max(0, \hat n\cdot\hat s)$.

**Derivation.** The orbit average of a face's cosine factor is $\frac{1}{2\pi}\int_{-\varphi_s}^{\varphi_s}\max(0, \hat n\cdot\hat s)\,d\varphi$.

- *Tracked wings* (normal kept perpendicular to the drive axis Y and towards the Sun): the factor is $\cos\beta$ whenever lit, so the average is $\cos\beta\,(1 - f)$.
- *Side face* (−Y for β < 0): the factor is $|\sin\beta|$, constant while lit: $|\sin\beta|\,(1 - f)$.
- *Zenith face* (+Z): $\cos\beta\max(0, \cos\varphi)$, positive for $|\varphi| < \pi/2$: the average is $\cos\beta\cdot 2\sin(\min(\varphi_s, \pi/2))/(2\pi)$.
- *Ram and wake faces* (±X): $\cos\beta\max(0, \pm\sin\varphi)$; each is lit on one half of the arc, giving $\cos\beta\,(1 - \cos\varphi_s)/(2\pi)$ each.

Multiplying each by its cell area and by K gives the closed form of Chapter 2:

$$\bar P = K\left[A_w\cos\beta(1-f) + A_{-Y}|\sin\beta|(1-f) + A_{+Z}\cos\beta\,\frac{\sin(\min(\varphi_s,\pi/2))}{\pi} + (A_{+X}+A_{-X})\cos\beta\,\frac{1-\cos\varphi_s}{2\pi}\right]$$

**Check.** At EOL and β = −30.66° (f = 0.35756) the closed form gives 45.668843 W and a 200 000-point quadrature of the face cosines 45.668843 W, a relative difference of 7 × 10⁻¹²; at β = −20.62° both give 47.711745 W.

## A.4 Single-diode model and its explicit solution

**Model.** The cell current at terminal voltage $V$ is

$$I = I_L - I_0\left[\exp\left(\frac{V + I R_s}{n V_t}\right) - 1\right] - \frac{V + I R_s}{R_{sh}}$$

with photocurrent $I_L$, saturation current $I_0$, ideality factor $n$ (for the whole junction stack), thermal voltage $V_t = kT/q$, series resistance $R_s$ and shunt resistance $R_{sh}$.

**Fitting to four datasheet points.** At short circuit ($V = 0$, $I = I_{sc}$) and open circuit ($I = 0$, $V = V_{oc}$) the equation gives two linear relations in $I_L$ and $I_0$, which eliminate both for given $n$ and $R_s$. The maximum-power point gives two more conditions: the curve passes through $(V_{mp}, I_{mp})$, and the power is stationary there, $dI/dV = -I_{mp}/V_{mp}$, where implicit differentiation gives $dI/dV = -g/(1 + g R_s)$ with $g = (I_0/nV_t)\exp((V+IR_s)/nV_t) + 1/R_{sh}$. Two equations in $n$ and $R_s$ remain and are solved numerically (`ch05_cell_model.fit`; Chapter 3 discusses the sensitivity to the assumed $R_{sh}$).

**Explicit solution.** The implicit equation can be solved for $I$ with the Lambert W function:

$$I = \frac{R_{sh}(I_L + I_0) - V}{R_s + R_{sh}} - \frac{nV_t}{R_s}\,W(x), \qquad x = \frac{R_s I_0 R_{sh}}{nV_t(R_s + R_{sh})}\exp\left(\frac{R_{sh}\left[R_s(I_L + I_0) + V\right]}{nV_t(R_s + R_{sh})}\right)$$

**Check.** For the EOSAT-1 cell at 28 °C, the explicit form and bracketed root-finding agree to 2.5 × 10⁻¹³ A at 271 voltages from zero to $V_{oc}$.

## A.5 Buck converter ripple and losses

**Ripple.** In continuous conduction the inductor sees $V_{in} - V_{out}$ for the on-time $DT_s$ and $-V_{out}$ for the off-time. The current rises and falls by the same amount in steady state, so $D = V_{out}/V_{in}$ (ideal) and the peak-to-peak ripple is

$$\Delta I_L = \frac{V_{out}(1 - D)}{L f_s}$$

**Losses.** Chapter 9 sums conduction loss in the switch and synchronous rectifier ($I^2 R_{ds,on}$ weighted by the duty), switching loss $\tfrac12 V_{in} I (t_r + t_f) f_s$, gate-drive loss $Q_g V_g f_s$, dead-time loss in the body diode, inductor winding loss $I_{rms}^2 R_{DCR}$, core loss and a fixed control loss, and iterates the duty until input power equals output power plus losses.

**Check.** At Chapter 9's operating point OP1 ($P_{out}$ = 16.58 W, $I_{out}$ = 0.553 A, so $V_{out}$ = 29.98 V; D = 0.767; L = 291.7 µH; $f_s$ = 150 kHz), the formula gives 0.15966 A and a piecewise-linear simulation of one switching period with an ideal switch gives 0.15966 A. Chapter 9 quotes 0.162 A because it uses the loss-adjusted duty.

## A.6 Equivalent-circuit step response

**Model.** For a battery with series resistance $R_0$ and one RC pair ($R_1$, $\tau = R_1 C_1$), a current step $I$ applied at $t = 0$ from rest changes the terminal voltage by

$$\Delta V(t) = I\left[R_0 + R_1\left(1 - e^{-t/\tau}\right)\right]$$

The instantaneous step $I R_0$ identifies $R_0$; the slow approach to $I(R_0 + R_1)$ identifies $R_1$ and τ. The in-orbit resistance estimate of Chapter 15 uses the first; the capacity estimator's voltage correction uses the sum, the DC resistance.

**Check.** For $I$ = −0.8 A, $R_0$ = 0.32 Ω, $R_1$ = 0.08 Ω and τ = 300 s, explicit Euler integration of $dv_{RC}/dt = (I R_1 - v_{RC})/\tau$ differs from the analytic response by at most 0.039 mV with a 1 s step and 0.398 mV with the simulator's 10 s step; after 30 minutes the response is −0.3198 V, which is $I(R_0 + R_1(1 - e^{-6}))$.

## A.7 Rainflow cycle counting

**Purpose.** A real state-of-charge history contains cycles of many depths: the eclipse swing, smaller dips during passes, and occasional deep discharges. A cycle-life law written for constant-depth cycles needs the history broken into cycles of known depth, which rainflow counting does.

**Method** (three-point form). Reduce the history to its turning points. Push them onto a stack one at a time; after each push, let X be the range between the last two points and Y the range between the two before. While X ≥ Y: if Y includes the first point of the history, count it as a half cycle of range Y and remove the first point; otherwise count a full cycle of range Y and remove the two points that form it. At the end, count each remaining range as a half cycle. Damage is then accumulated by Miner's rule, $D = \sum_k c_k/N(r_k)$, with $c_k$ = 1 or 0.5 and $N(r)$ the cycle life at depth $r$ (here the D1 fit $N = 618\,\mathrm{DoD}^{-1.88}$ of Chapter 6).

**Checks.**

- *Limiting case.* Ten periods of a sine of amplitude 5 starting at its mean give 9.5 full cycles of range 10 and two half cycles of range 5 at the ends, as they must.
- *Hand count.* The sequence 0, 5, 1, 4, 0 gives one full cycle of range 3 (the 1–4 excursion) and two half cycles of range 5.
- *EOSAT-1.* The simulator's nominal EOL state-of-charge trace over four orbits contains 4 cycles of at least one point, with a mean range of 11.2 points, and a Miner damage of 2.65 × 10⁻⁵ per orbit; one 13.34 % cycle per orbit, the longest-eclipse case of Chapter 6, gives 3.67 × 10⁻⁵ (1/27 285). The first six orbits of the unshed worst profile contain 6 cycles with a mean range of 22.0 points and a damage of 1.30 × 10⁻⁴ per orbit, 4.9 times the nominal rate.

*[Source: analysis/A_derivations.py; out/A_derivations.json]*

## A.8 Two operational formulas

**Sustainable duty of a mode** (Chapter 12). With orbit-average generation $\bar P_{gen}$, nominal load $\bar P_{nom}$, mode increment $\Delta P$ and margin ratio $r$, the largest duty that keeps $\bar P_{gen} \ge r(\bar P_{nom} + d\,\Delta P)$ is

$$d = \frac{\bar P_{gen}/r - \bar P_{nom}}{\Delta P}$$

Limiting cases: $d = 0$ when $\bar P_{gen} = r\bar P_{nom}$; $d$ grows without bound as $\Delta P \to 0$, so the illumination and thermal limits must be applied separately (Chapter 12, §12.3).

**Capacity from two pseudo-OCV points** (Chapter 15). With open-circuit voltages $V_a$ and $V_b$ estimated as $V - I(R_0 + R_1)$ and converted to states of charge $s_a$, $s_b$ through the OCV curve, and the charge $Q = \int I\,dt$ counted between them,

$$\hat C = \frac{Q}{s_a - s_b}, \qquad \frac{\sigma_C}{C} \approx \sqrt{\left(\frac{\sqrt2\,\sigma_{V}}{(dV_{oc}/ds)(s_a - s_b)}\right)^2 + \left(\frac{\sigma_Q}{Q}\right)^2}$$

where $\sigma_V$ is the noise of each averaged pseudo-OCV point (voltage noise and current noise through the resistance correction). The error falls in proportion to the swing $s_a - s_b$, which is why a planned deep discharge improves the estimate (Chapter 15, WE15.2).
