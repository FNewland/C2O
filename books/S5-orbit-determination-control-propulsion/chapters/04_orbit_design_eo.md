# Chapter 4 — Orbit design for Earth observation

An Earth-observation orbit is designed around the light. An ocean-colour instrument measures sunlight reflected from the sea, so the Sun's elevation over the target, and its consistency from one visit to the next, matter as much as the ground resolution. A Sun-synchronous orbit delivers that consistency by holding the orbit plane at a fixed angle to the Sun, using the Earth's oblateness to turn the plane once a year. On top of that condition the designer chooses the local time, the altitude and therefore the ground-track pattern, and the eccentricity that keeps the altitude profile steady. Each choice has a precision attached, and each precision has a cost in Δv that a small spacecraft may not be able to pay.

This chapter works through the design of a Sun-synchronous Earth-observation orbit and applies it to EOSAT-1. It derives the Sun-synchronous inclination and the LTAN drift that follows from an inclination error, relates the LTAN to the β-angle and the eclipse, designs repeat ground tracks and finds the ones near EOSAT-1's orbit, explains frozen eccentricity and shows that EOSAT-1's TLE is close to it, and then examines launch dispersions and what EOSAT-1 can and cannot correct. It ends with the reasoning behind EOSAT-1's 97.39° inclination and the coverage it gives over the ocean-current regions. The analysis produces design-review findings about the LTAN.

## Learning outcomes

By the end of this chapter you will be able to:

1. Size a Sun-synchronous orbit for a given altitude, and compute the inclination from mean elements to the precision a mission needs.
2. Relate the LTAN to the β-angle and the eclipse, and compute the LTAN drift caused by an inclination error and by solar and lunar gravity.
3. Design a repeat-ground-track orbit and compute its grid spacing, its sub-cycles and the revisit it gives a swath at a given latitude.
4. Choose a frozen eccentricity and explain why it matters for payloads whose performance depends on altitude.

---

## 4.1 Sun-synchronous orbits

### 4.1.1 The condition and its mean-element form

The mean Sun moves eastward along the equator by 360° in a tropical year, 0.985647° per day. An orbit whose node also moves eastward at that rate keeps the same orientation relative to the Sun, so it crosses each latitude at the same local solar time on every orbit, all year. Chapter 3 showed that the first-order $J_2$ node rate of a near-circular orbit is

$$\dot\Omega = -\frac{3}{2}\,nJ_2\left(\frac{R_E}{p}\right)^2\cos i$$

Setting it equal to the Sun rate $\dot\Omega_\odot$ gives the Sun-synchronous inclination

$$\cos i_{SSO} = -\frac{2}{3}\,\frac{\dot\Omega_\odot}{nJ_2}\left(\frac{p}{R_E}\right)^2$$

which, because $n \propto a^{-3/2}$, makes $\cos i_{SSO}$ proportional to $-a^{7/2}$. Sun-synchronous orbits are retrograde, with inclinations from 96.33° at 200 km to 100.42° at 1200 km by this formula (Figure 4.1). Above about 5974 km of altitude no inclination is steep enough, because $|\cos i|$ would have to exceed 1.

![Figure 4.1](figures/out/fig_s5_04_1_sso.png)

**Figure 4.1** — Sun-synchronous inclination against altitude from the first-order $J_2$ condition with $a = R_E + h$, with EOSAT-1 and Sentinel-2 marked. The inset shows how the three EOSAT-1 values differ: the textbook value at "513 km" (97.451°), the value with the Keplerian $a$ from the TLE (97.378°) and the configured 97.39°.

*[Source: c2o_core `orbit.sso_inclination`; analysis/ch04_sso.py; Sentinel-2 from [S2-MISSION]; figures/scripts/fig_s5_04_1_sso.py.]*

The formula is easy and the trap is in its inputs. The mean motion and semi-major axis that go into it must be mean elements consistent with the theory used to predict the node, and the theory must include enough terms. EOSAT-1's history illustrates both: its inclination has been 98.0°, then 97.45°, then 97.39°, and each change came from correcting an input.

**Worked example 4.1 — EOSAT-1's Sun-synchronous inclination by five routes.**
*Inputs.* TLE mean motion 15.24 rev/day and $e$ = 0.00012 (`orbit.yaml`); Keplerian $a$ = 6871.93 km, Brouwer $a$ = 6868.88 km (Chapter 1); configured altitude 513 km; $J_2$, $J_4$ (EGM96), WGS-84 $R_E$; Sun rate 0.985647°/day.

*Method.* (1) The first-order formula with $a = R_E$ + 513 km, as a textbook would apply it to the configured altitude. (2) The same formula with the Keplerian $a$. (3) With the Brouwer $a$. (4) SGP4's secular node rate, which includes $J_2^2$ and $J_4$, solved for the inclination at which it equals the Sun rate by bisection. (5) An independent numerical route: Cowell integrations with $J_2$ to $J_4$ for six days at 97.30° and 97.50°, each started from the SGP4 state of a TLE that differs only in inclination, with the fitted node rates interpolated to the Sun rate.

*Result.* Table 4.1.

**Table 4.1** — EOSAT-1 Sun-synchronous inclination by five routes.

| Route | $i_{SSO}$ (°) | Difference from 97.39° |
|---|---|---|
| First-order $J_2$, $a = R_E$ + 513 km | 97.451 | +0.061 |
| First-order $J_2$, Keplerian $a$ from $n$ | 97.378 | −0.012 |
| First-order $J_2$, Brouwer $a$ | 97.367 | −0.023 |
| SGP4 secular rate ($J_2$, $J_2^2$, $J_4$) | 97.391 | +0.001 |
| Cowell $J_2$–$J_4$, interpolated | 97.391 | +0.001 |

*[Source: analysis/ch04_sso.py.]*

*Check.* The two independent higher-order routes agree to 0.0004° (97.3910° and 97.3905°). The configuration's own derivation quotes 97.391° with SGP4's WGS-72 constants and 97.390° with WGS-84 (`orbit.yaml` comment), matching route 4. As a benchmark of the first-order formula, Sentinel-2's published 786 km gives 98.544° against its published 98.62° [S2-MISSION]; the 0.08° difference combines the higher-order terms with the altitude convention of the published figure, which the source does not state.

*Interpretation.* The first-order formula with the "513 km" altitude gives 97.451°, essentially the interim 97.45° that the configuration used before October 2026, which made the node run 0.0078°/day fast. With the Brouwer $a$, the theory SGP4 actually uses, the first-order formula is 0.023° low, because it omits the $J_4$ and $J_2^2$ terms that slow the node by 0.0032°/day at this inclination (Chapter 3). The textbook approach is good to about 0.02° only if the semi-major axis is the right one; it is wrong by 0.06° if the altitude convention is wrong as well.

*[Source: analysis/ch04_sso.py, analysis/ch03_j2_rates.py.]*

### 4.1.2 LTAN, β-angle and seasonal eclipse

The local time of the ascending node is the mean solar time at the longitude where the spacecraft crosses the equator northward. It is fixed by the right ascension of the node relative to the mean Sun:

$$\mathrm{LTAN} = 12\ \mathrm{h} + \frac{\Omega - \alpha_{\bar\odot}}{15^\circ/\mathrm{h}}$$

At T-0, EOSAT-1's node is at 120.0° and the C2O core library gives an LTAN of 10.08 h, or 10:05, by the mean Sun. O1's number log, using the apparent Sun, gives 10:01; the difference is the equation of time, about 3.5 minutes in late August. Both describe the same orbit, and the configuration's "about 10:00" covers either. The descending node, on the night side, is at about 22:00.

An LTAN of 10:00 is a compromise. Ocean colour needs enough Sun to measure the weak water-leaving radiance, which argues for a time near noon; but near noon the specular reflection of the Sun from the sea (sunglint) falls inside the swath of a nadir-looking imager, and cloud over the ocean tends to build through the day. Mid-morning crossings are one answer: EOSAT-1 crosses at about 10:00 ascending, and Sentinel-2 crosses at 10:30 descending [S2-MISSION]. The choice also sets the power and thermal environment through the β-angle, the angle between the Sun direction and the orbit plane:

$$\sin\beta = \hat{\mathbf s}\cdot\hat{\mathbf h}$$

For a Sun-synchronous orbit $\beta$ depends on the LTAN and the season. At 10:00 the orbit plane is 30° from the noon-midnight meridian; the Sun's declination then swings $\beta$ through a band about 10° wide over the year. The eclipse fraction of a circular orbit at altitude $h$ in a cylindrical shadow is

$$f_e = \frac{1}{\pi}\arccos\left(\frac{\sqrt{h^2 + 2R_E h}}{(R_E + h)\cos\beta}\right)$$

for $|\beta|$ below the limit $\beta^* = \arcsin[R_E/(R_E + h)]$, above which there is no eclipse.

**Worked example 4.2 — β-angle and eclipse over a year for EOSAT-1.**
*Inputs.* The EOSAT-1 TLE (node 120.0° at T-0, $i$ = 97.39°) read through the C2O core library's configuration reader; the SGP4 secular node rate; $r = a$ = 6871.93 km.

*Method.* `c2o_core.orbit.beta_series_for` evaluates $\beta$ every six hours for a year from T-0 with the node advancing at the SGP4 rate and the Sun from the low-precision solar formula. `eclipse_duration` gives the eclipse per orbit in the cylindrical and in the conical-umbra model.

*Result.* $\beta$ ranges from −31.18° (day 344 after T-0, late July 2027) to −20.76° (day 94, late November 2026), always negative because the Sun lies south of the orbit plane as seen along its normal. The eclipse lasts 33.71 to 34.93 min in the cylindrical model and 33.54 to 34.78 min in the conical-umbra model, an eclipse fraction of 0.355 to 0.368. The no-eclipse limit $\beta^*$ is 68.1°, so EOSAT-1 is eclipsed on every orbit of the year (Figure 4.2).

*Check.* O1's number log, from the simulator's power-budget tool with SGP4 propagation and its own shadow model, gives $\beta$ from −31.2° to −20.8° and eclipses of 33.2 to 35.2 min. The β range agrees to the precision quoted. The eclipse range is 0.35 to 0.4 min wider at each end, as expected: the simulator propagates the real orbit, whose height varies by 27 km and whose eclipse occurs at different heights in different seasons, where this example uses a fixed circular radius. The C2O core library's independent numerical eclipse fraction (3-D sampling of the orbit against the shadow cylinder) reproduces the analytic cylindrical values exactly (0.35672 and 0.36968).

*[Source: analysis/ch04_beta_eclipse.py; O1 NUMBER_LOG.]*

![Figure 4.2](figures/out/fig_s5_04_2_beta.png)

**Figure 4.2** — Solar β-angle over the first year from T-0 for LTAN 10:00 (EOSAT-1), 09:40 and 10:30, with the conical-umbra eclipse duration for LTAN 10:00 on the right axis.

*[Source: analysis/ch04_beta_eclipse.py (c2o_core `orbit.beta_series`, `eclipse_duration`); figures/scripts/fig_s5_04_2_beta.py.]*

The figure also shows why the LTAN must be held. Moving the LTAN to 09:40 shifts $\beta$ to −35.9° to −25.2° and shortens the eclipse to 32.7–34.3 min; moving it to 10:30 gives −24.1° to −13.9° and 34.5–35.3 min. For power and thermal these are modest changes; S3 and S2 confirm their budgets over the range. For the payload the change in solar geometry over the targets is the larger concern, and P1, *Optical Payloads*, sets the tolerance. A dawn-dusk orbit (LTAN 06:00) would put $\beta$ between −89.8° and −59.2° and confine eclipses to 28 % of the days of the year, around the December solstice, a choice made by missions that need power more than light on the ground.

### 4.1.3 Inclination errors and LTAN drift

If the inclination differs from the Sun-synchronous value by $\Delta i$, the node runs fast or slow by

$$\Delta\dot\Omega = \frac{\partial\dot\Omega}{\partial i}\Delta i = \frac{3}{2}nJ_2\left(\frac{R_E}{a}\right)^2\sin i\,\Delta i$$

and the LTAN drifts linearly, by 4 minutes of time for each degree of node. For EOSAT-1 SGP4's secular rate gives $\partial\dot\Omega/\partial i$ = 0.1326°/day per degree, so each 0.01° of inclination error drifts the LTAN by 1.94 minutes per year, and each 0.1° by 19.4 minutes per year. The configuration's history makes the numbers concrete (Table 4.2).

**Table 4.2** — LTAN drift for EOSAT-1's three configured inclinations (SGP4 secular node rate against the mean Sun).

| Inclination | Node rate (°/day) | LTAN drift | Over the 2-year active phase |
|---|---|---|---|
| 98.0° (retired) | 1.06638 | +117.9 min per year | +3.9 h |
| 97.45° (interim) | 0.99348 | +11.4 min per year | +0.38 h |
| 97.39° (ruling of 2026-10-30) | 0.98552 | −0.19 min per year | −22 s |

*[Source: analysis/ch04_sso.py.]*

The 97.39° row is where the configuration's analysis stops, and it is correct as far as it goes: the $J_2$ and $J_4$ node rate matches the Sun to 1.3 × 10⁻⁴ °/day. It assumes, though, that the inclination stays at 97.39°. In a Sun-synchronous orbit it does not.

The Sun and the Moon pull on the orbit plane. In most orbits the plane turns relative to the Sun and the pull averages out over a year. In a Sun-synchronous orbit the plane keeps its orientation to the Sun, and the solar part of the torque on the orbit has a component that never averages away. For a circular orbit, averaging the tidal potential of a body over one revolution gives

$$\langle R\rangle = \frac{\mu_b a^2}{4d^3}\left(1 - 3\sin^2\beta_b\right)$$

where $\beta_b$ is the body's elevation above the orbit plane. Lagrange's equation for the inclination then gives

$$\frac{di}{dt} = \frac{3\mu_b}{2nd^3\sin i}\,\sin\beta_b\,\frac{\partial\sin\beta_b}{\partial\Omega}$$

For the Sun and an LTAN of 10:00 this rate is negative all year: the inclination falls, the node slows, and the LTAN moves earlier at a rate that grows with time. The LTAN error after time $t$ from a constant inclination drift $\dot i$ is

$$\Delta\mathrm{LTAN}(t) = \frac{1}{2}\,\frac{\partial\dot\Omega}{\partial i}\,\dot i\,t^2$$

quadratic because the inclination error itself grows linearly.

**Worked example 4.3 — Solar and lunar inclination drift and the LTAN it builds up.**
*Inputs.* EOSAT-1 SGP4 state at T-0; Cowell propagator with $J_2$–$J_4$, with and without the Sun and the Moon (Chapter 3); $\partial\dot\Omega/\partial i$ = 0.1326°/day per degree.

*Method.* (1) Propagate for 60 days with $J_2$–$J_4$ only, with the Sun added, and with the Sun and the Moon added; fit a straight line to the orbit-averaged osculating inclination. (2) Independently, average the analytic rate above over the same 60 days for the Sun and for the Moon, and over a whole year for the Sun. (3) Convert the drift to LTAN error after one and two years.

*Result.* With zonal terms only the inclination drift is −2.8 × 10⁻⁹ °/day, numerically zero. The Sun adds −1.057 × 10⁻⁴ °/day and the Moon a further −3.27 × 10⁻⁵ °/day over these 60 days, a total of −0.0505° per year. The analytic averages give −1.049 × 10⁻⁴ °/day for the Sun over the same 60 days (0.7 % from the integration), −1.021 × 10⁻⁴ °/day for the Sun over a year, and −2.52 × 10⁻⁵ °/day for the Moon. Taking the annual Sun value and the 60-day Moon value as the mission estimate, the drift is −0.0465° per year and the LTAN error is −4.5 min after one year and −18.0 min after two. With the 60-day integrated rate it is −4.9 and −19.6 min.

*Check.* The analytic and numerical solar rates agree to 0.7 %, a strong check on both the propagator and the formula. The lunar term agrees less well (23 %), as expected: the Moon's contribution depends on the orientation of its own orbit, which changes on an 18.6-year cycle, and its monthly variation (visible as the fortnightly wiggles of Figure 3.2) is not fully averaged in 60 days. The sign and the 10:00 dependence can be checked by hand: the rate is proportional to $\sin 2(\Omega - \alpha_\odot)$ to leading order, which is $\sin(-60°)$ for a 10:00 orbit, negative and close to its largest value.

*[Source: analysis/ch04_sso.py, analysis/ch04_third_body_inclination.py.]*

![Figure 4.3](figures/out/fig_s5_04_3_ltan_drift.png)

**Figure 4.3** — LTAN error over the 2-year active phase for inclination offsets of 0.01° to 0.1° (linear growth), and for the solar and lunar inclination drift of EOSAT-1's 10:00 orbit without and with an initial inclination bias of +0.046° (quadratic growth).

*[Source: analysis/ch04_sso.py, analysis/ch04_third_body_inclination.py; figures/scripts/fig_s5_04_3_ltan_drift.py.]*

The standard remedy is visible in the figure. If the orbit is injected with an inclination bias $\Delta i_0 = -\dot i\,T/2$ above the Sun-synchronous value, where $T$ is the mission duration, the inclination drifts down through the Sun-synchronous value at mid-mission, the LTAN error rises to a maximum at mid-mission and returns to zero at the end. For EOSAT-1 the bias is +0.046° and the largest LTAN error falls from 18 min to 4.5 min, at no cost in Δv. The catch is that the bias must be delivered at injection, which brings in §4.4.

**Design-review finding S5-DR-02. The LTAN will drift by about 18 minutes over the active phase, and neither the configuration nor the simulator shows it.**

*Observation.* `orbit.yaml` and the orbit-operations manual state that the 97.39° ruling holds the LTAN to within half a minute over the two-year active phase. That statement accounts for $J_2$ and $J_4$ only. Solar and lunar gravity lower EOSAT-1's inclination by 0.047–0.051° per year, which drifts the LTAN earlier by 18–20 min over two years. The simulator propagates with SGP4, which omits lunar and solar terms for periods below 225 minutes [VALLADO-2006], so it will never show the drift.

*Analysis.* Worked example 4.3: two independent routes agree on the solar term to 0.7 %; the lunar term is uncertain to about 25 % and is about a fifth of the total.

*Consequence.* At the end of the active phase the LTAN is near 09:40. The β range moves to about −36° to −25° and the eclipse shortens by about 0.5 min (Figure 4.2), which is benign for power and thermal; the change in Sun elevation over the targets is for P1 to assess. Training and operations that rely on the simulator will not see the drift, and the orbit-determination residuals of a filter that omits third-body forces will absorb it as a slowly growing error.

*Options.* (a) Accept the drift, state it in the configuration comment and the manual, and give P1 the 09:40–10:05 range to assess. (b) Request an inclination bias of +0.046° at injection, which halves the worst LTAN error to 4.5 min and returns it to zero at the end of the active phase, if the launch provider can deliver it (see S5-DR-03). (c) Correct the inclination in orbit: the 0.093° lost over two years costs 12.4 m/s by a plane change, which the budget cannot carry. (d) Add a "third-body" option to the simulator's orbit model for training, owned by the simulator team. Option (a) with (d) recommended; (b) if the launch interface allows.

*[Source: analysis/ch04_sso.py, analysis/ch04_third_body_inclination.py.]*

---

## 4.2 Repeat ground tracks

### 4.2.1 The repeat condition with J₂

A ground track repeats when, after a whole number $D$ of days, the spacecraft has completed a whole number $R$ of revolutions and the Earth has turned under the orbit plane by a whole number of turns. The revolution that counts is the nodal revolution, from one ascending node to the next, and the turn of the Earth that counts is its rotation relative to the node, $\omega_E - \dot\Omega$. The condition is

$$R\,T_N = D\,\frac{2\pi}{\omega_E - \dot\Omega}$$

with the nodal period $T_N = 2\pi/(\dot M + \dot\omega)$, both rates from the $J_2$ theory of Chapter 3. A Sun-synchronous orbit simplifies this: $\omega_E - \dot\Omega_\odot$ is exactly one turn per mean solar day, so a Sun-synchronous track repeats after $D$ days and $R$ revolutions when

$$T_N = \frac{86\,400\ \mathrm{s}\times D}{R}$$

or, equivalently, when the number of nodal revolutions per day $\nu = R/D$ is rational with a small denominator. The repeat orbit is found by solving for the semi-major axis that gives the required $\nu$, with the inclination updated to stay Sun-synchronous at each trial $a$.

### 4.2.2 Grid spacing, sub-cycles and revisit

Over one repeat cycle the $R$ ascending tracks are spaced evenly around the equator at

$$\Delta\lambda_{grid} = \frac{2\pi R_E}{R}$$

and consecutive tracks on the same day are $2\pi R_E/\nu$ apart, about 2600 km for a 15-revolution-per-day orbit. The order in which the grid fills is set by the fractional part of $\nu$: a cycle that fills the grid in nearly even steps has useful sub-cycles, in which a coarser but still regular grid is complete after a few days. A swath of width $w$ covers the whole equator in one repeat cycle only if $w \geq \Delta\lambda_{grid}$; at latitude $\phi$ the track spacing shrinks by $\cos\phi$, so coverage improves towards the poles. Without a repeat, the long-run fraction of days on which a given point at latitude $\phi$ is seen is approximately

$$f \approx \frac{w}{(2\pi R_E/\nu)\cos\phi}$$

for one pass per orbit (only the daylit pass counts for an optical imager), and the mean revisit interval is $1/f$ days.

### 4.2.3 Case: Sentinel-2's 10-day, 143-orbit repeat

Sentinel-2 flies at 786 km on a Sun-synchronous orbit at 98.62° with a 10:30 descending node, and its ground track repeats every 10 days after 143 orbits; the ground track is controlled within ±2 km [S2-MISSION]. The repeat gives $\nu$ = 14.3 nodal revolutions per day, a grid spacing at the equator of $2\pi R_E/143$ = 280.2 km, and a fixed sequence of acquisition geometries that repeats every 10 days, which simplifies the time-series analysis of land cover. Solving the $J_2$ repeat condition of §4.2.1 for $\nu$ = 14.3 gives an altitude of 786.1 km above the equatorial radius, matching the published 786 km to within 0.1 km, a benchmark that also validates the nodal-period expressions used for EOSAT-1 below.

**Worked example 4.4 — Repeat ground tracks near EOSAT-1's orbit.**
*Inputs.* SGP4's secular rates for the EOSAT-1 TLE (mean anomaly, perigee and node rates); the $J_2$ nodal-rate model of §4.2.1 for trial orbits; the design density and $B$ = 77.9 kg/m² for drift.

*Method.* (1) Compute EOSAT-1's present nodal revolutions per day from SGP4's rates. (2) Search all $R/D$ with $D \leq 30$ days within 0.1 rev/day of it; for each, solve for the Sun-synchronous semi-major axis that gives $\nu = R/D$, correcting the $J_2$ model by its offset from SGP4 at EOSAT-1's present orbit (0.0101 rev/day), and compute the Δv of the change by the small-change formula $v\,\Delta a/(2a)$, checked against the Hohmann expression. (3) Compute the drift of the grid under drag at the design density.

*Result.* EOSAT-1 makes 15.2302 nodal revolutions per day, with a nodal period of 94.549 min (the anomalistic period is 94.488 min; the 3.6 s difference is the perigee's regression). Consecutive tracks are 2631 km apart at the equator. Table 4.3 lists the nearest repeat orbits, and Figure 4.4 shows them.

**Table 4.3** — Repeat ground tracks within reach of EOSAT-1's orbit ($D \leq$ 30 days), sorted by the size of the change.

| $R/D$ | Repeat (days) | $\Delta a$ (km) | Δv (m/s) | Equatorial grid (km) |
|---|---|---|---|---|
| 198/13 | 13 | −0.19 | 0.10 | 202.4 |
| 335/22 | 22 | +0.87 | 0.48 | 119.6 |
| 457/30 | 30 | −0.96 | 0.53 | 87.7 |
| 259/17 | 17 | −1.55 | 0.86 | 154.7 |
| 137/9 | 9 | +2.39 | 1.33 | 292.5 |
| 320/21 | 21 | −2.40 | 1.33 | 125.2 |
| 381/25 | 25 | −2.97 | 1.64 | 105.2 |
| 61/4 | 4 | −5.98 | 3.31 | 657.0 |

*[Source: analysis/ch04_rgt_search.py.]*

*Check.* The Hohmann and small-change Δv agree to better than 0.1 % for every entry (for 1 km, 0.55408 against 0.55414 m/s). The Sentinel-2 benchmark of §4.2.3 validates the nodal-rate model to 0.1 km. The coverage simulation of §4.5.2 independently shows the near-13-day pattern: points in the target boxes are revisited at intervals of 4 and 9 days, which sum to 13.

*Interpretation.* EOSAT-1 is already 0.19 km from a 13-day repeat with a 202 km grid. Every 13 days its ground track returns to within 18.7 km of where it started, about a tenth of the 202 km grid spacing. The operations manual's statement that the track "repeats approximately every 5 days" with a 525 km grid does not survive the calculation: after five days EOSAT-1 has made 76.15 revolutions, and the track is 398 km from where it started, most of the way to the next grid line.

Holding any repeat costs propellant. At the design density the semi-major axis decays by 37.4 m per day, which changes $\nu$ by −0.0033 rev/day per km and moves the ground track at the equator by 16 km in 10 days and 147 km in 30 days; it reaches the ±2 km deadband that Sentinel-2 uses within 3.5 days of a perfect start. EOSAT-1's budget has no ground-track-control line and its imager does not need one: with a 273 km swath and no time-series requirement on exact geometry, the near-13-day pattern is adequate.

*[Source: analysis/ch04_rgt_search.py.]*

![Figure 4.4](figures/out/fig_s5_04_4_rgt.png)

**Figure 4.4** — Repeat-ground-track solutions within 6 km of EOSAT-1's semi-major axis: repeat cycle against the change in $a$, coloured by equatorial grid spacing, with the Δv of the change on the top axis.

*[Source: analysis/ch04_rgt_search.py; figures/scripts/fig_s5_04_4_rgt.py.]*

---

## 4.3 Frozen orbits and altitude profiles

The zonal harmonic $J_3$ makes the Earth slightly pear-shaped, with more mass in the southern hemisphere. Its effect on a near-circular orbit is a long-period change in the eccentricity vector that depends on the argument of perigee. Combined with the $J_2$ perigee regression of Chapter 3, the mean eccentricity vector $(e_x, e_y) = (e\cos\omega, e\sin\omega)$ obeys, to first order,

$$\dot e_x = -\dot\omega_{J_2}\,(e_y - e_f), \qquad \dot e_y = \dot\omega_{J_2}\,e_x$$

which describes a circle around the point $(0, e_f)$, traversed at the perigee rate. The centre is the frozen eccentricity,

$$e_f = -\frac{J_3}{2J_2}\frac{R_E}{a}\sin i$$

with the perigee at $\omega$ = 90°, over the northern hemisphere's highest latitude. An orbit placed exactly at that point keeps a constant eccentricity and perigee: its altitude over each latitude is the same on every orbit. Missions whose measurements depend on the altitude profile, such as radar altimeters, commonly fly frozen orbits for this reason, and any payload whose performance depends on altitude (ground resolution, radiometric calibration, signal level) benefits from one. An orbit off the frozen point has an eccentricity that swings around the circle with a period of months, so its altitude over a given latitude changes by up to twice the circle's radius times $a$.

For EOSAT-1, $e_f$ = 0.001077. The TLE gives a mean eccentricity of only 0.00012 with $\omega$ = 90°, which looks far from frozen. It is not, for a reason that Chapter 2 hinted at: SGP4's mean elements exclude the $J_3$ long-period term, and SGP4 adds it back when it propagates. An SGP4 element set with a small $e$ and $\omega$ = 90° therefore describes an orbit whose actual mean eccentricity vector sits close to the frozen point.

**Worked example 4.5 — EOSAT-1's eccentricity vector.**
*Inputs.* EOSAT-1 TLE and SGP4 state at T-0; $J_2$, $J_3$, $J_4$ (EGM96); Keplerian $a$ = 6871.93 km.

*Method.* (1) Frozen eccentricity from the formula above. (2) Propagate for 210 days with the Cowell propagator ($J_2$–$J_4$) and, separately, with SGP4; compute the osculating eccentricity vector relative to the node every 120 s, average it over each orbit, and fit a circle to the orbit-averaged points.

*Result.* $e_f$ = 0.0010766 (0.0010771 with the Brouwer $a$). The Cowell eccentricity vector circulates about (0.0000, 0.0010802) with a radius of 0.000120 and a period of 102.4 days; SGP4 gives a centre of (−0.0000004, 0.0010815), a radius of 0.000122 and the same period (Figure 4.5). The orbit-mean eccentricity therefore stays between 0.00096 and 0.00120.

*Check.* The fitted centres agree with the analytic frozen eccentricity to 0.3 % (Cowell) and 0.5 % (SGP4). The circulation period matches the $J_2$ perigee regression period of 102.3 days from Chapter 3. The radius equals the TLE's mean eccentricity, 0.00012, as the interpretation of SGP4 mean elements above predicts.

*Interpretation.* EOSAT-1 is a near-frozen orbit: the mean eccentricity vector circles within 0.00012 of the frozen point, so the frozen eccentricity contributes a steady altitude difference of ±7.4 km between perigee over the north and apogee over the south, and the off-frozen part adds at most ±0.82 km that rotates with a period of 102 days. Removing that residual would cost $v\,\Delta e/2$ = 0.46 m/s (two tangential burns half an orbit apart), within the configuration's 1.5 m/s eccentricity-control line, which also has to absorb the solar-radiation-pressure forcing of Chapter 3 over two years (Chapter 10). The 27 km variation of geodetic height around the orbit found in Chapter 1 comes mostly from the flattening of the Earth, partly offset by the frozen-orbit perigee lying over the northern high latitudes where the surface is lowest.

*[Source: analysis/ch04_frozen.py.]*

![Figure 4.5](figures/out/fig_s5_04_5_frozen.png)

**Figure 4.5** — EOSAT-1's orbit-averaged eccentricity vector over 210 days from a Cowell $J_2$–$J_4$ integration and from SGP4, circulating once every 102 days about the frozen point.

*[Source: analysis/ch04_frozen.py; figures/scripts/fig_s5_04_5_frozen.py.]*

---

## 4.4 Launch dispersion, injection errors and orbit acquisition

A rideshare launch delivers its passengers to a common orbit chosen by the primary customer, with dispersions in altitude and inclination that the passenger accepts. The CubeSat then either lives with the orbit it is given or corrects what it can. For a Sun-synchronous mission the errors that matter are inclination (which sets the LTAN drift), altitude (which changes the node rate slightly and the lifetime strongly) and the LTAN at injection (set by the launch time, which the passenger does not choose).

The reference launch for the series is a Transporter-class rideshare (series baseline), whose user guide gives the injection accuracy; V2, *Launch Interfaces and Procurement*, owns that interface. This chapter assumes dispersions of ±0.1° in inclination and ±10 km in altitude (3σ) to show the method; V2 replaces them with the guide's values.

The LTAN drift from an inclination error is the linear term of §4.1.3: ±19.4 min per year for ±0.1°. An altitude error of +10 km slows the node by 0.0050°/day and drifts the LTAN by −7.3 min per year. The two errors are independent, so their effects combine; the inclination error dominates.

What can EOSAT-1 correct? Its single thruster points along +X, which in the nominal attitude is close to the velocity; it changes $a$ and $e$ efficiently and $i$ not at all. A plane change would need the spacecraft to turn the thruster to the orbit normal at a node, which the AOCS can do in principle (INERTIAL mode holds any attitude) but which the operations concept and the simulator do not support (`prop.yaml`, out of scope). Its cost is

$$\Delta v = 2v\sin\frac{\Delta i}{2}$$

1.33 m/s per 0.01°, 6.65 m/s for 0.05° and 13.3 m/s for 0.1°. The whole propellant load would buy 0.50°.

The alternative is indirect: change the altitude so that the node rate matches the Sun at the inclination actually delivered. Since $\partial\dot\Omega/\partial a$ = −0.000503°/day per km (Chapter 3), cancelling an inclination error of 0.01° needs an altitude change of 2.64 km, at 1.46 m/s, and 0.1° needs 26.4 km at 14.6 m/s. The indirect route costs about 10 % more than a plane change but uses the thruster in its natural direction and leaves the attitude concept unchanged; it also changes the lifetime and the ground track. The configuration's "SMA/LTAN biasing" line of 3.0 m/s buys an altitude change of 5.41 km, which cancels an inclination error of 0.021°.

**Design-review finding S5-DR-03. EOSAT-1 cannot correct a typical rideshare inclination dispersion, so the 97.39° ruling needs an injection requirement.**

*Observation.* The ruling sets the inclination to 0.001° precision. A rideshare dispersion of ±0.1° (assumed here; V2 to confirm the reference launcher's value) is a hundred times larger, and the budget's SMA/LTAN line can compensate only 0.021° of it.

*Analysis.* At ±0.1° the LTAN drifts ±19.4 min per year, ±39 min over two years, before the solar and lunar drift of S5-DR-02 is added. Compensating 0.1° costs 13.3 m/s by a plane change or 14.6 m/s by an altitude bias, against a budget margin of 1.6 to 2.7 m/s.

*Options.* (a) Write an injection requirement into the launch interface control document, with the allowed inclination window derived from the LTAN tolerance that P1 sets: for an LTAN held within ±15 min over two years, with the third-body drift included, the injected inclination must lie between 0.008° and 0.085° above 97.39°, a window of ±0.038° about the +0.046° bias of S5-DR-02; (b) choose the rideshare slot partly on its inclination dispersion; (c) accept the LTAN drift and set the payload's tolerance accordingly; (d) increase the SMA/LTAN line, which the budget cannot afford without more propellant. The finding goes to V2 and P1; EOSAT-1's configuration is unchanged.

*[Source: analysis/ch04_injection.py, analysis/ch04_sso.py.]*

Orbit acquisition after separation is then a short sequence: determine the orbit from GPS within the first day (Chapters 6 and 7), compare it with the target orbit, and, if the budget allows, raise or lower the semi-major axis to the chosen value with one or two burns once the propulsion system has been commissioned (the commissioning and calibration line of 1.0 m/s covers the calibration burns, Chapter 9). For EOSAT-1 the targets are the near-frozen eccentricity (already given by the injection if the launcher's orbit is near-circular), the semi-major axis that the LTAN strategy calls for, and nothing else.

---

## 4.5 EOSAT-1's orbit choice

### 4.5.1 Why 97.39°

EOSAT-1's orbit was not designed from scratch; it was inherited and then corrected, which is how many CubeSat orbits come about. The TLE was taken as truth in August 2026, fixing the mean motion at 15.24 rev/day. The inclination was then corrected twice. The first correction, from 98.0° to 97.45°, used the first-order formula with an altitude of 513 km and left the node running 0.0078°/day fast. The second, to 97.39°, used SGP4's own secular rate with its Brouwer semi-major axis, and made the node match the Sun to 1.3 × 10⁻⁴ °/day. Worked example 4.1 reproduces that value by two independent higher-order routes.

The analysis of this chapter adds to the ruling. The solar and lunar inclination drift moves the LTAN by about 18 minutes in two years regardless of the initial inclination (S5-DR-02). Injection dispersion is likely to dominate everything else unless the launch interface constrains it (S5-DR-03). And the orbit is close to frozen and close to a 13-day repeat, both by accident of the TLE, neither of which the configuration records; both are worth stating, because a manoeuvre that changes the semi-major axis by a few kilometres will change the second.

### 4.5.2 Coverage of the ocean-current target regions

The planner's seven target regions (Figure 1.2) span latitudes from 65°S to 60°N. Each carries a `revisit_days` value of 3 to 10 days that the planner enforces as the minimum spacing between captures of the same target, and a minimum solar elevation of 10°. The planner's imaging model accepts a capture when the target lies within half a swath of the ground track, so coverage follows from the swath, the ground-track pattern and the daylight condition.

**Worked example 4.6 — Daylight coverage of the target regions.**
*Inputs.* SGP4 propagation of the EOSAT-1 TLE for 30 days from T-0 at 10 s steps; sub-satellite point on WGS 84; target boxes, revisit spacing and minimum solar elevation from `planning/imaging_targets.yaml`; swath 273 km (`payload.yaml` optics at 513 km, as `planner.yaml` computes it) and, for comparison, the 240 km of the 2026-08 swath ruling.

*Method.* Lay a 1° grid over each box. A grid point is imaged when its great-circle distance from the sub-satellite point is less than half the swath and the local solar elevation exceeds 10°. For each box, compute the fraction of grid points imaged at least once in each window of length `revisit_days` (sliding by a day), and the revisit gaps at the box centre. Check against the long-run fraction $f \approx w\,\nu\cos^{-1}\phi/(2\pi R_E)$ of §4.2.2.

*Result.* Table 4.4.

**Table 4.4** — Fraction of each target region imaged within one revisit window, EOSAT-1, 30 days from T-0 (mean over windows, with the minimum in brackets), and revisit at the box centre.

| Region (centre latitude) | Window (days) | 273 km swath | Long-run estimate | 240 km swath | Centre: images in 30 days, mean gap |
|---|---|---|---|---|---|
| Gulf Stream (35°N) | 3 | 0.39 (0.32) | 0.38 | 0.34 (0.27) | 3, 6.5 days |
| Kuroshio (32.5°N) | 3 | 0.37 (0.30) | 0.37 | 0.33 (0.26) | 5, 6.5 days |
| Agulhas (32.5°S) | 5 | 0.58 (0.52) | 0.62 | 0.52 (0.47) | 5, 6.5 days |
| Brazil (30°S) | 5 | 0.57 (0.53) | 0.60 | 0.51 (0.45) | 2, 13.0 days |
| East Australian (30°S) | 5 | 0.57 (0.52) | 0.60 | 0.50 (0.46) | 4, 7.3 days |
| Labrador (51°N) | 7 | 0.88 (0.81) | 1.00 | 0.83 (0.74) | 5, 6.5 days |
| Antarctic Circumpolar (60°S) | 10 | 1.00 (1.00) | 1.00 | 1.00 (1.00) | 4, 5.7 days |

*[Source: analysis/ch04_coverage.py.]*

*Check.* The simulation counts 15.23 daylit ascending equator crossings per day, the nodal revolution rate of §4.2. The window coverage agrees with the long-run estimate to within 0.04 for the mid-latitude boxes; where the estimate exceeds 1 (Labrador) the simulation is lower because the near-13-day pattern leaves gaps that a uniform spread would fill. The centre-point gaps are 4 and 9 days, the near-repeat of §4.2.

*Interpretation.* A nadir-pointed 273 km swath images about 13 % of a mid-latitude region per day, so about 40 % of the Gulf Stream box in a 3-day window and a given point once every 6.5 days on average. The `revisit_days` values are therefore spacing limits that the orbit cannot reach at mid-latitudes; a mission requirement of "every point every three days" would need about three times the swath, a constellation of three, or off-nadir pointing beyond the planner's present limit of half the field of view. The 240 km swath of the ruling lowers every mid-latitude figure by about 12 %, in proportion to the swath. EOSAT-1 has no stated coverage requirement; P1 owns that requirement, and this table is the input to it.

*[Source: analysis/ch04_coverage.py; `planner.yaml` `max_off_nadir_deg`.]*

---

## Verification note

The orbit-design values are verified by analysis with independent routes for each: SGP4 secular rates against Cowell integration (inclination, eccentricity vector), closed-form averaging against numerical integration (third-body inclination drift), the published Sentinel-2 orbit as a benchmark of the repeat-track model, and O1's number log for the β and eclipse ranges. In flight, the LTAN, inclination drift and eccentricity vector are verified by orbit determination: a monthly fit of mean elements to the definitive orbits gives the drift rates directly, and a year of data separates the solar term from the lunar one. The injection requirement of S5-DR-03, if adopted, is verified by review of the launch provider's dispersion analysis and by orbit determination after separation.

## Summary

The Sun-synchronous inclination follows from setting the $J_2$ node rate equal to the Sun's motion, but its precision depends on using mean elements from the right theory and including $J_4$: for EOSAT-1 the textbook formula gives 97.378° to 97.451° depending on the semi-major axis used, while SGP4's secular theory and a Cowell integration both give 97.391°. Each 0.01° of inclination error drifts the LTAN by 1.94 min per year. Solar and lunar gravity lower EOSAT-1's inclination by about 0.047–0.051° per year, which moves the LTAN about 18 minutes earlier over two years; neither the configuration nor the SGP4-based simulator shows it (S5-DR-02). The β-angle ranges from −31.2° to −20.8° and EOSAT-1 is eclipsed for 33.5–34.8 min on every orbit. The orbit is 0.19 km from a 13-day repeat with a 202 km grid (the manual's 5-day repeat does not exist), and its eccentricity vector circles within 0.00012 of the frozen point 0.00108. EOSAT-1 can change its altitude but not its inclination, so a ±0.1° rideshare dispersion would drift the LTAN by ±19 min per year with no affordable correction (S5-DR-03). A 273 km nadir swath images about 40 % of a mid-latitude target region in three days.

## Problems

**4.1** Find the Sun-synchronous inclination for circular orbits at 400, 600 and 800 km using the first-order formula with $a = R_E + h$.

**4.2** A rideshare delivers EOSAT-1 with an inclination 0.1° above the Sun-synchronous value. What is the LTAN drift per year, and the LTAN error at the end of the 2-year active phase (ignore third-body effects)?

**4.3** Find the altitudes of the Sun-synchronous orbits that repeat their ground tracks after exactly 15 and exactly 16 revolutions in one day, using the $J_2$ nodal-rate model.

**4.4** Verify Sentinel-2's altitude from its 143-orbit, 10-day repeat, and compute its equatorial grid spacing.

**4.5** Compute the frozen eccentricity for Sentinel-2 (786 km, 98.62°).

**4.6** What is the no-eclipse limit $\beta^*$ at EOSAT-1's altitude? For a dawn-dusk orbit (LTAN 06:00) at the same altitude and inclination, what is the β range over the year and the longest eclipse?

**4.7** What Δv would correct a 0.05° inclination error by a plane change, and what fraction of EOSAT-1's 354 m/s iodine capability is that? Why can EOSAT-1 not make the correction as configured?

**4.8** Estimate the mean revisit interval for a point at 45° latitude imaged by EOSAT-1 with (a) a 20 km swath and (b) the 273 km swath, counting only the daylit ascending passes.

## Answers

**4.1** 97.03° at 400 km, 97.79° at 600 km, 98.60° at 800 km.

**4.2** 19.4 min per year; 38.8 min after two years.

**4.3** 561.0 km for 15 rev/day; 268.1 km for 16 rev/day.

**4.4** 786.1 km above the equatorial radius (published 786 km); grid spacing 280.2 km.

**4.5** $e_f$ = 0.00103.

**4.6** $\beta^*$ = 68.1°. Dawn-dusk: β from −89.8° to −59.2°; eclipses only around the December solstice, up to 22.4 min.

**4.7** 6.65 m/s, 1.9 % of the capability (it would have been 9.9 % of the former monopropellant's 66.9 m/s). The thruster is fixed along +X; a plane change needs thrust along the orbit normal at the nodes, held for about 86 arcs of 20 minutes, and the configuration's operations concept and the simulator support only prograde and retrograde arcs (`prop.yaml`, thrust-vector steering out of scope).

**4.8** (a) 92.9 days; (b) 6.8 days.

*[Source for all answers: analysis/ch04_problems.py and the Chapter 4 scripts it reads.]*

## References

[S2-MISSION] ESA/Copernicus, *Sentinel-2 Mission* (SentiWiki), https://sentiwiki.copernicus.eu/web/s2-mission.
[VALLADO-2006] Vallado, D. A., Crawford, P., Hujsak, R. and Kelso, T. S., "Revisiting Spacetrack Report #3", AIAA 2006-6753, 2006.
[GMAT-MATH] Hughes, S., *General Mission Analysis Tool (GMAT) Mathematical Specifications*, NASA GSFC, 2007.
[WEBER-OM] Weber, B., *Orbital Mechanics & Astrodynamics*, open textbook, CC BY 4.0.

Further reading (closed): Vallado, *Fundamentals of Astrodynamics and Applications*; Wertz et al., *Space Mission Engineering: The New SMAD*.
