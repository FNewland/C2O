# Chapter 14 — Drag, Orbital Decay and Lifetime

> **Recommended background.** Chapter 1 (F10.7, Ap and the Cycle 25 forecast), Chapter 10 (the thermosphere and NRLMSIS 2.x) and Chapter 1 (the WGS-84 altitude of the EOSAT-1 orbit). Open references used throughout: the NRLMSIS 2.0 description paper [EMMERT2021] and the pymsis interface [PYMSIS]; the SWPC Cycle 25 progression data [SWPC-CYCLE]; the GFZ Kp, Ap and F10.7 series [GFZ-KP]; the IADC guidelines [IADC-2025]; the ISED debris-mitigation decision SMSE-009-26 [ISED-SMSE-009-26]. Orbit determination, manoeuvre design and re-entry belong to S5, *Orbit Determination, Control and Propulsion*, and O3, *Space Situational Awareness Analysis*; this chapter supplies the environment side.

At 500 km the atmosphere is a few times 10⁻¹³ kg/m³, about fourteen orders of magnitude thinner than at sea level, and yet it decides how long EOSAT-1 stays in orbit, how much propellant it spends holding its altitude, how far its predicted position drifts after a storm, and whether its disposal plan satisfies the licence. The density at this height changes by a factor of fifteen between solar minimum and solar maximum and can triple within a day during a severe geomagnetic storm. Lifetime prediction is therefore a forecasting problem as much as an orbital-mechanics one, and the forecast of solar activity is the largest single uncertainty in it.

This chapter derives the decay of a circular orbit, integrates EOSAT-1's lifetime with NRLMSIS 2.1 under sustained activity cases and under the SWPC forecast, computes the drag make-up velocity, follows the satellite through the May 2024 storm, and checks the disposal plan in `subsystems/prop.yaml` against the five-year rule. The disposal check is the chapter's main finding: the planned 390 km perigee meets the rule only on the median forecast.

## Learning objectives

By the end of this chapter, you will be able to:

1. Derive the decay rate of a circular orbit and integrate a lifetime with a tabulated or modelled density.
2. Quantify lifetime uncertainty from solar-activity forecasting and from the choice of density model.
3. Compute drag make-up ΔV and its sensitivity to F10.7.
4. Check a disposal plan against the five-year (ISED, FCC) and 25-year (IADC) rules.
5. Explain storm-time density enhancement and its operational consequences.

---

## 14.1 Drag force and the ballistic coefficient

### 14.1.1 The drag force

A body moving at speed $v$ relative to a gas of density $\rho$ feels a drag force opposite to its relative velocity,

$$F_D = \tfrac12\rho v^2 C_D A$$

where $A$ is the area projected on the plane normal to the flow and $C_D$ the drag coefficient. In free-molecular flow, which holds above about 150 km, $C_D$ depends on how molecules are reflected from the surface and on the body's shape; 2.2 is the conventional value for a compact body with diffuse reflection, and it is the value EOSAT-1's configuration uses (`aocs.yaml`, `prop.yaml`). The relative speed is the orbital speed minus the co-rotating atmosphere's speed. For EOSAT-1's retrograde 97.39° orbit the atmosphere's rotation adds to the relative speed: along the 24-hour track the mean relative speed is 7 685 m/s against an inertial circular speed of 7 616 m/s (NUMBERS.md H1).

### 14.1.2 The ballistic coefficient

The drag acceleration is

$$a_D = \frac{F_D}{m} = \frac{\rho v^2}{2B}, \qquad B = \frac{m}{C_D A}$$

with $B$ the ballistic coefficient in kg/m². A larger $B$ means a denser body that decays more slowly. Some texts define the inverse quantity or omit $C_D$, so a value of $B$ must always be quoted with its definition.

EOSAT-1's configuration uses $B$ = 77.9 kg/m² (`prop.yaml` decay-method comment), which corresponds to the 12.0 kg dry mass, $C_D$ = 2.2 and $A$ = 0.070 m². That area is smaller than the body face that meets the flow. In NOMINAL the +X face (226 × 366 mm, 0.0827 m²) points along the velocity, and the two deployed wings (each two panels of 209 × 342 mm, 0.143 m² per wing) rotate about the orbit normal to track the Sun, so they sweep through the flow once per orbit. The series baseline records the resulting discrepancy as a design-review finding owned by S5 [EOSAT1_SERIES_BASELINE]: S5 computes an orbit-average projected area of about 0.265 m² with Sun-tracking wings, which gives $B$ ≈ 21 kg/m² at the 12.378 kg wet mass (the value S5 first computed at the former 12.40 kg is the same to two figures), and notes that even the body face alone gives $B$ = 68.2 kg/m². This chapter computes with the configured 77.9 kg/m², as the volumes agree to do until S5's value is ruled, and shows the 21 kg/m² case beside it wherever the difference changes a conclusion.

*[Source: geometry from `geometry.yaml`; $B$ from `prop.yaml`; area finding S5, *Orbit Determination, Control and Propulsion*, NUMBERS.md consistency finding 1.]*

### 14.1.3 The altitude that matters

Density falls by roughly a factor of e every 60 to 70 km at these heights, so a few kilometres of altitude matter. Chapter 1 explains why EOSAT-1's configured 513 km and its true mean altitude differ: the simulator measures altitude above a sphere-like surface with a 6371 km equatorial radius, while on the WGS-84 ellipsoid the TLE gives a mean geodetic altitude of 505.8 km, with 495.9 to 523.0 km over an orbit. The semi-major axis from the mean motion is 6871.9 km. NRLMSIS takes geodetic altitude, so this chapter evaluates density at 505.8 km and maps it to the orbit with an effective radius $R_\mathrm{eff} = a - \bar h$ = 6366.1 km. At F10.7 = 140 the global-mean density at 505.8 km is 1.115 times that at 513 km, and the lifetime from 513 km is 1.124 times that from 505.8 km. Results from both starting points are tabulated so that the difference stays visible.

---

## 14.2 Decay of a circular orbit

### 14.2.1 The decay rate

For a near-circular orbit the drag acts along the velocity, and Gauss's equation for the semi-major axis under a tangential acceleration $a_T$ is

$$\frac{da}{dt} = \frac{2a^2v}{\mu}a_T$$

With $a_T = -\rho v^2/(2B)$ and $v^2 = \mu/a$ this becomes

$$\frac{da}{dt} = -\frac{\rho\sqrt{\mu a}}{B}$$

which is the equation integrated throughout this chapter. The decay rate is proportional to density, so it follows the factor-of-fifteen solar-cycle swing directly. And the orbit loses energy while the speed increases: drag on a satellite raises its speed, because the satellite falls into a lower, faster orbit. The energy lost per orbit is $2\pi a F_D$, and the change in $a$ per revolution is $\Delta a_\mathrm{rev} = -2\pi\rho a^2/B$.

### 14.2.2 A closed-form lifetime

If density is exponential, $\rho = \rho_0 e^{-(h-h_0)/H}$, and $a$ changes little over the decay, separating variables gives

$$\tau \approx \frac{H B}{\rho_0\sqrt{\mu a}}$$

the time for the orbit to fall from $h_0$ to the dense lower atmosphere, which D1, *Concurrent Spacecraft Design*, uses for first estimates. The approximation ignores the shrinking scale height below 500 km, which shortens the real lifetime, and the growth of $\sqrt{a}$ as the orbit falls, which is small. At F10.7 = 140 and 505.8 km the local scale height of the NRLMSIS 2.1 global mean is 65.7 km, and the closed form gives 5.02 years against 4.70 years from the integration below, 6.7 % long.

### 14.2.3 The integration

The script `analysis/ch14_lifetime.py` integrates the decay equation with a fourth-order Runge–Kutta step limited to 0.5 km of altitude change, from the start altitude down to 120 km, beyond which re-entry follows within days. The density is the NRLMSIS 2.1 global mean (§14.3) as a function of altitude and F10.7, with Ap = 15, interpolated on the logarithm of density in both variables. The F10.7 history is either a constant (the activity cases of `[EXTENSION X-5]`) or a monthly series built from the SWPC forecast (§14.4).

The integrator is checked against the configuration's own method. Run with the CIRA-72 exponential table that `prop.yaml` records it used, from 513 km with the spherical radius convention of `prop.yaml`, it gives 4.955 years for mean activity, against the 5.0 years in `prop.yaml` and 4.95 years in NUMBERS.md H3.

*[Source: computed, `analysis/ch14_lifetime.py`; NUMBERS_ch14.]*

---

## 14.3 Density models and their uncertainty

### 14.3.1 Models

The thermosphere models in engineering use come from the NRL Mass Spectrometer and Incoherent Scatter models (MSISE-00 and its successors NRLMSIS 2.0 and 2.1), the Jacchia–Bowman models (JB2008), and the Drag Temperature Models (DTM). ECSS-E-ST-10-04 names the neutral-atmosphere models to use and the activity indices that drive them [ECSS-E-ST-10-04]. Chapter 10 describes NRLMSIS 2.1, which this volume uses through the pymsis package [PYMSIS, EMMERT2021]. Its inputs are date, position, the previous day's observed F10.7, the 81-day centred mean of F10.7 and a set of seven ap values describing the geomagnetic history.

For lifetime work, density at a point is less useful than density averaged over the orbit and over years. The script computes a **global mean**: NRLMSIS 2.1 on a 15° longitude by 5° latitude grid at the two equinoxes and two solstices, weighted by the cosine of latitude, at 10 km steps from 100 to 810 km. Table 14.1 gives the values at the two reference altitudes.

**Table 14.1** — NRLMSIS 2.1 global-mean density at EOSAT-1's altitude, Ap = 15, F10.7 daily equal to its 81-day mean.

| F10.7 (sfu) | at 513 km (kg/m³) | at 505.8 km (kg/m³) |
|---|---|---|
| 70 | 8.69 × 10⁻¹⁴ | 9.90 × 10⁻¹⁴ |
| 140 | 5.54 × 10⁻¹³ | 6.17 × 10⁻¹³ |
| 200 | 1.39 × 10⁻¹² | 1.53 × 10⁻¹² |

*[Source: computed, `analysis/ch14_lifetime.py`; NUMBERS_ch14.]*

Between F10.7 = 70 and 200 the density at 505.8 km rises by a factor of 15.5. No other input to the lifetime varies by as much.

### 14.3.2 Orbit average and global mean

A Sun-synchronous orbit with an ascending node near 10:00 local time samples the thermosphere only near 10:00 and 22:00 local time, so its orbit-average density differs from the global mean. Running NRLMSIS 2.1 on the EOSAT-1 track geometry with local solar time held fixed gives, at F10.7 = 140, ratios of orbit average to global mean of 1.134 (March equinox), 0.732 (June solstice), 0.976 (September equinox) and 0.953 (December solstice), a mean of 0.949. Over a year the global mean overstates EOSAT-1's density by about 5 %, which makes global-mean lifetimes slightly short, the conservative direction for lifetime and the unconservative one for disposal compliance. On the TLE epoch day itself the ratio is 0.759, and for that reason the along-track densities used for drag make-up in §14.6 are lower than the global means of Table 14.1.

### 14.3.3 Model-to-model spread

The second uncertainty is the model itself. At 505.8 km the NRLMSIS 2.1 global mean is 0.894 of the NRLMSISE-00 value at F10.7 = 140 and 0.893 at F10.7 = 70. Two generations of the same model family differ by 11 % at this altitude, and the differences between model families and between any model and measured densities have to be assumed to be at least of that order. For lifetime prediction this spread is smaller than the solar-cycle uncertainty by a wide margin, but it is not negligible for disposal compliance close to a limit, which is exactly EOSAT-1's case.

*[Source: computed, `analysis/ch14_lifetime.py` (pymsis version 0 for NRLMSISE-00, version 2.1 for NRLMSIS 2.1).]*

---

## 14.4 Lifetime prediction and solar-cycle forecasting

### 14.4.1 Sustained-activity cases

The simplest prediction holds F10.7 constant. Table 14.2 gives EOSAT-1's natural lifetime for the three design cases from both starting altitudes and for S5's ballistic coefficient.

**Table 14.2** — Natural lifetime of EOSAT-1 (years) under sustained solar activity, NRLMSIS 2.1 global mean, Ap = 15.

| Case | $B$ = 77.9 kg/m², from 513 km | $B$ = 77.9 kg/m², from 505.8 km | $B$ = 21 kg/m², from 505.8 km |
|---|---|---|---|
| F10.7 = 70 | 27.76 | 24.09 | 6.50 |
| F10.7 = 140 | 5.28 | 4.70 | 1.27 |
| F10.7 = 200 | 2.35 | 2.12 | 0.57 |

*[Source: computed, `analysis/ch14_lifetime.py`; NUMBERS_ch14.]*

The 513 km column reproduces NUMBERS.md H3 (27.7, 5.28 and 2.35 years). Chapter 1 notes that ECSS-E-ST-10-04 fixes its high case at 250 sfu rather than the series' 200 (finding D3-DR-01); at sustained F10.7 = 250 the global-mean density at 505.8 km is 2.53 × 10⁻¹² kg/m³ and the lifetime 1.36 years, and the make-up ΔV with the global mean rises from 18.3 m/s per year at 200 sfu to 30.3 m/s per year at 250 sfu. Neither changes a conclusion here, because no sustained high case drives EOSAT-1's design; the forecast does. The sustained-70 case is an upper bound, since solar minimum lasts two or three years, and the sustained-200 case is a lower bound for the same reason. The configuration's cross-check in `prop.yaml` quotes 4.7 years at F10.7 = 140 and 33 years at sustained F10.7 = 70; the first agrees with the 505.8 km column, the second with neither column, and `prop.yaml` does not record its averaging or Ap (PLAN Q2; §14.7.4).

### 14.4.2 Forecast-driven prediction

A realistic prediction follows the solar cycle. SWPC publishes monthly predicted sunspot number and F10.7 for Cycle 25 with quartile bands, ending in December 2030 [SWPC-CYCLE]. The forecast series in `analysis/ch14_lifetime.py` uses those monthly values from the TLE epoch to December 2030 and then, as a Cycle 26 analogue, the observed monthly mean F10.7 of Cycle 24 shifted forward by 22.0 years, which puts the Cycle 24 minimum of late 2008 at the end of 2030, within SWPC's expected start of Cycle 26 between 2029 and 2032 [SWPC-CYCLE]. The analogue is an assumption; a weak-cycle bound replaces it with F10.7 = 70 from January 2031. The same construction with the SWPC upper and lower quartile series (labelled high75 and low75 in the data) brackets the Cycle 25 part. Over EOSAT-1's two-year active phase the median forecast averages F10.7 = 109.0. Table 14.3 gives the lifetimes on each forecast.

**Table 14.3** — Natural lifetime of EOSAT-1 (years) from 20 August 2026 under the forecast, NRLMSIS 2.1 global mean.

| Forecast | $B$ = 77.9, from 513 km | $B$ = 77.9, from 505.8 km | $B$ = 21, from 505.8 km |
|---|---|---|---|
| SWPC median, then Cycle 24 analogue | 10.52 | 9.91 | 2.37 |
| SWPC upper quartile, then analogue | 9.80 | 9.17 | 1.51 |
| SWPC lower quartile, then analogue | 11.15 | 10.38 | 4.35 |
| SWPC median, then F10.7 = 70 | 22.71 | 19.15 | 2.37 |

*[Source: computed, `analysis/ch14_lifetime.py`; SWPC prediction file cached by the Chapter 1 scripts; Cycle 24 from the GFZ file.]*

The forecast lifetime is about twice the sustained-140 lifetime because EOSAT-1 launches on the declining side of Cycle 25: the density falls through 2027–2030 just as the orbit would otherwise be decaying fastest, and the satellite then sits through a solar minimum at high altitude. Figure 14.1 shows the trajectories. With the configured ballistic coefficient, EOSAT-1 does not re-enter naturally within five years under any forecast, and for that reason `prop.yaml` carries a disposal burn. With S5's $B$ = 21 kg/m² it re-enters within five years under every forecast except a weak-cycle tail combined with the lower quartile, and the disposal burn would be unnecessary.

![Figure 14.1](figures/out/fig_d3_14_1_decay.png)

**Figure 14.1** — EOSAT-1 mean altitude against time from 505.8 km, $B$ = 77.9 kg/m², NRLMSIS 2.1 global mean, for sustained F10.7 = 70, 140 and 200 and for the SWPC forecast continued with a Cycle 24 analogue or with F10.7 = 70. The forecast curves are flat through the Cycle 25–26 minimum and then fall quickly on the rise of Cycle 26.

*[Source: computed, `figures/scripts/fig_d3_14_1_decay.py` from `analysis/ch14_lifetime.py`.]*

### 14.4.3 Lifetime against altitude

Figure 14.2 generalises the result to other starting altitudes. On the forecast from August 2026, a satellite like EOSAT-1 re-enters within five years only from below about 450 km. The 25-year IADC guideline [IADC-2025] is met from 505.8 km at sustained F10.7 = 70 (24.1 years), and the altitude that gives exactly 25 years at that activity is 507.7 km, so EOSAT-1 sits on the edge of the 25-year guideline in the most pessimistic sustained case and well inside it on any forecast. The altitude giving five years at sustained F10.7 = 70 is 430.5 km, and at sustained F10.7 = 140 it is 509.6 km.

![Figure 14.2](figures/out/fig_d3_14_2_lifetime_alt.png)

**Figure 14.2** — Natural lifetime against initial mean geodetic altitude for $B$ = 77.9 kg/m², sustained F10.7 = 70, 140 and 200 and the forecast from August 2026, with the five-year rule and the 25-year guideline. The forecast curve has steps where a start altitude carries the decay into the next solar maximum.

*[Source: computed, `figures/scripts/fig_d3_14_2_lifetime_alt.py`.]*

### 14.4.4 What dominates the uncertainty

Ranking the inputs by their effect on EOSAT-1's lifetime from the tables above:

1. The ballistic coefficient: 77.9 against 21 kg/m² changes the forecast lifetime from 9.91 to 2.37 years, a factor of 4.2.
2. The strength of Cycle 26: analogue against weak cycle changes 9.91 to 19.15 years, a factor of 1.9.
3. The Cycle 25 quartile: 9.17 to 10.38 years, about ±6 %.
4. The altitude reference: 513 against 505.8 km, about 6–12 %.
5. The density model and the local-time averaging: about 5–11 % each.

The first item is a design fact that can be fixed by analysis and test (S5 owns it); the second is irreducible at the design stage and has to be carried as a scenario.

---

## 14.5 Storm-time drag

### 14.5.1 Mechanism

During a geomagnetic storm the solar wind deposits energy in the high-latitude thermosphere through Joule heating and particle precipitation. The thermosphere expands, and density at a fixed altitude rises within hours, first at high latitudes and then globally as the disturbance propagates towards the equator. NRLMSIS represents the response through its ap inputs: the daily Ap, the current and three previous 3-hour ap values, and the means of the eight 3-hour values from 12 to 33 hours and from 36 to 57 hours before the time of evaluation.

### 14.5.2 The May 2024 storm on EOSAT-1's orbit

The storm of 10–11 May 2024 reached Kp = 9 (G5) and a 3-hour ap of 400 in the GFZ record. The script `analysis/ch14_storm_drag.py` evaluates NRLMSIS 2.1 every three hours from 6 to 16 May 2024 with the observed indices (daily F10.7 of the previous day, 81-day centred mean 176.2 sfu, the seven-element ap history) on one orbit of EOSAT-1's geometry with the local solar time held at its TLE value, and averages the density over the orbit. Table 14.4 and Figure 14.3 give the result.

**Table 14.4** — Orbit-averaged NRLMSIS 2.1 density on EOSAT-1's orbit geometry during the May 2024 storm.

| Quantity | Value |
|---|---|
| Quiet reference, mean of 6–7 May | 1.08 × 10⁻¹² kg/m³ |
| Peak (11 May, 03 UTC) | 3.06 × 10⁻¹² kg/m³ |
| Peak / quiet | 2.83 |
| Mean over 24 h from storm onset (10 May, 15 UTC) | 2.65 × 10⁻¹² kg/m³ |
| Mean excess over 24 h | 1.57 × 10⁻¹² kg/m³ |

*[Source: computed, `analysis/ch14_storm_drag.py` with the GFZ indices [GFZ-KP]; NUMBERS_ch14.]*

![Figure 14.3](figures/out/fig_d3_14_3_storm.png)

**Figure 14.3** — Orbit-averaged NRLMSIS 2.1 density on EOSAT-1's orbit geometry from 6 to 16 May 2024 (upper) and the observed 3-hour Kp (lower). The density nearly triples within twelve hours of onset and takes several days to return.

*[Source: computed, `figures/scripts/fig_d3_14_3_storm.py` from `analysis/ch14_storm_drag.py`.]*

### 14.5.3 Along-track error from unmodelled drag

An orbit predicted with quiet-time density and flown through a storm falls behind its prediction. Let the unmodelled density excess $\delta\rho$ be constant over the interval. It adds a constant decay rate $\delta\dot a = \sqrt{\mu a}\,\delta\rho/B$, so the semi-major axis error grows as $\delta a = \delta\dot a\,t$. The mean motion changes by $\delta n = -\tfrac32(n/a)\,\delta a$, and integrating once more gives the along-track angle and distance:

$$\delta\lambda = -\frac{3}{4}\frac{n}{a}\,\delta\dot a\,t^2, \qquad \delta s = a\,\lvert\delta\lambda\rvert = \frac34\,n\,\delta\dot a\,t^2$$

The error grows with the square of time, so a storm that is not in the orbit model makes pass predictions and conjunction screening degrade quickly. For the May 2024 excess over the first 24 hours, EOSAT-1 with $B$ = 77.9 kg/m² loses 91 m of semi-major axis and falls 6.55 km behind its quiet-time prediction; with $B$ = 21 kg/m² it loses 338 m and falls 24.3 km behind. A numerical double integration of the same linear model agrees to the metre.

A 6.5 km along-track error corresponds to 0.85 s of timing at 7.7 km/s, invisible to a ground station with a beamwidth of a few degrees. It is not invisible to conjunction assessment, where the covariance of the predicted position is part of the collision probability (O3), and it grows to 26 km after two days if the storm persists. The operational response is to refresh the orbit determination after the storm, and §16.4 puts that in EOSAT-1's space-weather plan.

---

## 14.6 Drag make-up

### 14.6.1 The velocity budget

To hold its altitude a spacecraft must replace the energy drag removes. For a circular orbit the velocity increment per unit time equals the drag acceleration, so the yearly budget is

$$\Delta V_\mathrm{year} = a_D \times 1\ \mathrm{yr} = \frac{\rho v^2}{2B}\times 3.156\times10^7\ \mathrm{s}$$

The dimensions check: kg/m³ × m²/s² ÷ kg/m² = m/s², times seconds gives m/s. Table 14.5 gives the make-up ΔV for each case.

**Table 14.5** — Drag acceleration and make-up ΔV for EOSAT-1 at the start of the mission, orbit-average NRLMSIS 2.1 density along the TLE track on 20 August 2026, relative speed 7 685 m/s.

| F10.7 (sfu) | Orbit-average density (kg/m³) | Decay rate (km/yr) | $a_D$ (m/s²) | ΔV per year, $B$ = 77.9 (m/s) | ΔV per year, $B$ = 21 (m/s) |
|---|---|---|---|---|---|
| 70 | 7.62 × 10⁻¹⁴ | 1.62 | 2.89 × 10⁻⁸ | 0.91 | 3.38 |
| 140 | 4.69 × 10⁻¹³ | 9.94 | 1.78 × 10⁻⁷ | 5.61 | 20.81 |
| 200 | 1.11 × 10⁻¹² | 23.6 | 4.22 × 10⁻⁷ | 13.33 | 49.43 |

*[Source: computed, `analysis/ch14_lifetime.py`; NUMBERS_ch14.]*

### 14.6.2 Against the configuration's budget

`prop.yaml` budgets 15.1 m/s for drag make-up over the two-year active phase, from a design-case density of 6.45 × 10⁻¹³ kg/m³ at 7 605 m/s, which recomputes to 7.56 m/s per year. Over the same two years, the SWPC median forecast with the global-mean density at 505.8 km gives 7.50 m/s, and the SWPC upper quartile gives 10.65 m/s. On the configured ballistic coefficient the budget line therefore holds about twice what the forecast requires, a reserve of 7.6 m/s against the median and 4.4 m/s against the upper quartile. With S5's $B$ = 21 kg/m², the median forecast needs 27.8 m/s, nearly double the budget line, and the 2-year budget no longer closes (S5 reaches the same conclusion from its own geometry). Both readings feed the disposal finding in §14.7.

---

## 14.7 Disposal compliance

### 14.7.1 The rules

Several rules apply to a Canadian-licensed satellite in low Earth orbit. ISED's decision SMSE-009-26 requires LEO licensees to de-orbit no later than five years after the end of the satellite's operational life (decision D10), requires the probability of successful post-mission disposal to be at least 90 % (D11), and sets collision-probability limits of 0.001 for objects larger than 10 cm and 0.01 for smaller debris over the operational life (D6) [ISED-SMSE-009-26]. The US FCC's Second Report and Order 22-74 sets the same five-year limit for satellites it licenses or grants market access to [US-FCC-22-74]. The IADC guidelines keep the 25-year residual lifetime as an upper limit, with the instruction that it be as short as practicable [IADC-2025], and ECSS adopts ISO 24113 for European projects [ECSS-U-AS-10]. EOSAT-1 is assessed against the five-year rule, with the 25-year guideline as the backstop.

Three further decisions of SMSE-009-26 bear on design. A non-geostationary satellite whose apogee is above 600 km must carry active propulsion for collision avoidance and de-orbit (D15), so 600 km is a boundary set by rule as well as by the lifetime curves of §14.4. A LEO satellite must measure at least 10 cm in its smallest dimension with deployables excluded (D9), which a 1U CubeSat meets with nothing to spare. The updated debris conditions apply to satellites launched two years or more after the decision was published, from about April 2028 (D19). The decision also asks for an assessment of objects passing within a stated distance (D1) and for conjunction procedures (D8); L2, *Space Sustainability*, and O3, *Space Situational Awareness Analysis*, treat those. A platform built in several sizes meets these rules differently at each size and altitude, which is a reason to hold them as design rules from the start. The statements of regulation in this section give the author's reading at the date of writing and are subject to the Notice at the front of this book; the text of the decision governs.

*[Source: ISED decision SMSE-009-26, decisions D1, D6, D8 to D11, D15 and D19, as read for the GenCube licensing survey of December 2026; to be confirmed against the decision]*

### 14.7.2 The configured disposal plan

`prop.yaml` plans to lower the perigee from 513 km to 390 km with retrograde burns totalling 34.3 m/s at the end of the active phase, sized for re-entry within five years at solar minimum with about 20 % margin, and records residual lifetimes of 1.5 years (mean activity) and 4.2 years (solar minimum) by its CIRA-72 method, with an NRLMSIS cross-check of 7.2 years at sustained F10.7 = 70. The perigee-lowering ΔV recomputes to 34.32 m/s; 405 km would need 30.09 m/s and 360 km 42.81 m/s.

### 14.7.3 Eccentric decay

The disposal orbit is eccentric, so the decay integration needs both $a$ and $e$. Averaging Gauss's equations for a tangential drag acceleration over one orbit gives

$$\left\langle\frac{da}{dt}\right\rangle = \frac{1}{2\pi}\int_0^{2\pi}\frac{2a^2v}{\mu}a_T(1-e\cos E)\,dE$$

$$\left\langle\frac{de}{dt}\right\rangle = \frac{1}{2\pi}\int_0^{2\pi}\frac{2(e+\cos\nu)}{v}a_T(1-e\cos E)\,dE$$

with $a_T = -\rho(r)v^2/(2B)$, $r = a(1-e\cos E)$, $v^2 = \mu(2/r - 1/a)$ and $\cos\nu = (\cos E - e)/(1 - e\cos E)$. The factor $(1-e\cos E)$ converts the average over eccentric anomaly into the time average. Drag concentrated at perigee lowers the apogee first and circularises the orbit, after which the decay proceeds as in §14.2. The script `analysis/ch14_disposal.py` evaluates the integrals by 96-point quadrature and integrates until the apogee falls below 120 km.

As a check, with $e$ = 0 and the CIRA-72 table it gives 4.951 years from 513 km against 4.955 years from the circular integrator. The integrator also reproduces `prop.yaml`'s disposal lifetimes with the configuration's own method: 1.46 years at mean activity (1.5 in `prop.yaml`) and 4.17 years at solar minimum (4.2).

*[Source: computed, `analysis/ch14_disposal.py`; NUMBERS_ch14.]*

### 14.7.4 The NRLMSIS result

With NRLMSIS 2.1, the disposal orbit's residual lifetime is 6.30 years at sustained F10.7 = 70 and 1.63 years at sustained F10.7 = 140. The first is shorter than `prop.yaml`'s 7.2 years, again for unrecorded reasons of averaging (PLAN Q2), and both say the same thing: a sustained minimum would carry the disposal orbit past five years. The decision rests on how long the minimum lasts, so the forecast is the right basis. Table 14.6 gives the disposal lifetimes on each forecast.

**Table 14.6** — Residual lifetime (years) of the 513 × 390 km disposal orbit, $B$ = 77.9 kg/m², NRLMSIS 2.1 global mean, and the natural lifetime without the burn from the same date.

| Disposal epoch | Forecast | With 390 km perigee | Without burn |
|---|---|---|---|
| 20 Aug 2028 (end of active phase) | SWPC median, Cycle 24 analogue | 5.00 | 10.44 |
| 20 Aug 2028 | SWPC lower quartile, analogue | 5.19 | 10.79 |
| 20 Aug 2028 | SWPC median, then F10.7 = 70 | 5.81 | 27.13 |
| 20 Aug 2029 (end of design life) | SWPC median, Cycle 24 analogue | 4.42 | 10.21 |
| 20 Aug 2029 | SWPC lower quartile, analogue | 4.47 | 10.37 |
| 20 Aug 2029 | SWPC median, then F10.7 = 70 | 6.19 | 27.60 |

*[Source: computed, `analysis/ch14_disposal.py`; NUMBERS_ch14.]*

On the median forecast a burn at the end of the active phase gives a residual lifetime of 5.00 years, on the limit. The lower-quartile Cycle 25 gives 5.19 years and a weak Cycle 26 gives 5.81 years, both over it. If the apogee is taken as the 505.8 km WGS-84 mean instead of 513 km the median case shortens to 4.82 years, which shows how thin the margin is: the result moves across the limit with the altitude convention. Disposing a year later, at the end of the three-year design life, brings the median and lower-quartile cases to 4.4–4.5 years because the decay then coincides with the rise of Cycle 26, but leaves the weak-cycle case at 6.19 years.

### 14.7.5 What perigee would comply?

At sustained F10.7 = 70, a five-year residual lifetime needs a perigee of 374.5 km and 38.71 m/s, 4.4 m/s more than planned. To meet four years (a 20 % margin) from August 2028 with a weak Cycle 26 needs 366.9 km and 40.84 m/s, 6.5 m/s more. With the iodine thruster EOSAT-1 has carried since 4 December 2026 (`prop.yaml`: 354.3 m/s of capability against 65.76 m/s required), ΔV is no longer the constraint, and both perigees fit. The cost moves to the campaign. Flown as 20-minute arcs at an efficiency of 0.964 and 0.0776 m/s each, 38.71 m/s is 40.16/0.0776 = 518 arcs over 34.0 days and 40.84 m/s is 546 arcs over 35.8 days, against 459 arcs and 30.1 days for the 390 km plan, and both exceed the 500 starts that `prop.yaml` reserves for disposal (S5-DR-15, S5-DR-16). With the former monopropellant module the budget closed with only 1.7 m/s of margin against its blowdown-integrated capability of 65.8 m/s, so neither perigee fitted without taking ΔV from another line, and the drag make-up line was the obvious donor, since §14.6.2 found it holds 4.4 to 7.6 m/s more than the forecast needs.

---

## 14.8 Worked example: EOSAT-1 lifetime and disposal check

### 14.8.1 Inputs

- Ballistic coefficient $B$ = 77.9 kg/m² (`prop.yaml`); S5's 21 kg/m² as a sensitivity.
- Orbit: $a$ = 6871.9 km from the TLE mean motion; mean WGS-84 geodetic altitude 505.8 km; configured label 513 km.
- Density: NRLMSIS 2.1 global mean, Ap = 15 [EMMERT2021, PYMSIS].
- Activity: sustained F10.7 = 70, 140, 200 `[EXTENSION X-5]`; SWPC Cycle 25 forecast to December 2030 with a Cycle 24 analogue or F10.7 = 70 after [SWPC-CYCLE, GFZ-KP].
- Disposal: perigee lowered from 513 to 390 km, 34.3 m/s (`prop.yaml`), at 20 August 2028 or 2029.
- Rule: five years after the end of operational life [ISED-SMSE-009-26].

### 14.8.2 Method

1. Integrate $da/dt = -\rho\sqrt{\mu a}/B$ from 505.8 km (and 513 km) to 120 km for each activity history.
2. Integrate the orbit-averaged Gauss equations for $a$ and $e$ from the 513 × 390 km orbit at each disposal epoch.
3. Compute the make-up ΔV from the orbit-average density along the track.
4. Compare residual lifetimes with five years and ΔV with the `prop.yaml` budget.

### 14.8.3 Results

- Natural lifetime from 505.8 km: 4.70 years at sustained F10.7 = 140, 9.91 years on the median forecast, 19.15 years with a weak Cycle 26. Without a disposal burn EOSAT-1 does not meet the five-year rule.
- Drag make-up over the active phase: 7.50 m/s (median forecast) and 10.65 m/s (upper quartile), against 15.1 m/s budgeted.
- Disposal from August 2028: 5.00 years (median), 5.19 years (lower quartile), 5.81 years (weak Cycle 26).
- Perigee for five years at sustained minimum: 374.5 km, 38.71 m/s.

### 14.8.4 Sanity checks

- The integrator reproduces `prop.yaml`'s CIRA-72 results for natural decay (4.955 against 5.0 years) and disposal (1.46 and 4.17 against 1.5 and 4.2 years).
- The eccentric integrator at $e$ = 0 equals the circular integrator to 0.1 %.
- The D1 closed form at F10.7 = 140 is 6.7 % longer than the integration, in the direction expected from the shrinking scale height.
- The make-up ΔV recomputed from `prop.yaml`'s design density, 7.56 m/s per year, matches its 15.1 m/s over two years.
- Lifetime falls monotonically with F10.7 and rises with altitude in every table.

### 14.8.5 Design-review findings

**D3-DR-12: the 390 km disposal perigee meets the five-year rule only on the median forecast.** With NRLMSIS 2.1 and the SWPC forecast, the 513 × 390 km disposal orbit entered in August 2028 re-enters in 5.00 years on the median forecast, 5.19 years on the lower quartile and 5.81 years with a weak Cycle 26; the 4.2-year figure in `prop.yaml` rests on a CIRA-72 table scaled by 0.35 for solar minimum, which is shorter than the NRLMSIS sustained-minimum result (6.30 years). ISED D10 and D11 require re-entry within five years with a disposal success probability of at least 90 %, and a plan that complies only on the median does not demonstrate that. Options: (a) lower the perigee to about 367–375 km (38.7–40.8 m/s), funding the extra 4.4–6.5 m/s from the drag make-up line, which on the configured $B$ holds 4.4–7.6 m/s more than the forecast needs; (b) move the disposal burn to the end of the three-year design life, which helps the median and lower-quartile cases (4.4–4.5 years) but not the weak-cycle case (6.19 years); (c) keep 390 km and argue compliance probabilistically from the forecast quartiles, which the present analysis does not support; (d) resolve S5's drag-area finding first, since at $B$ = 21 kg/m² the natural lifetime on the median forecast is 2.37 years and the disposal burn becomes unnecessary while the drag make-up budget fails instead. Recommendation: (d) first, because it changes the question; on the configured $B$, (a) with a perigee chosen against the lower quartile plus weak-cycle tail, and a rerun with the S5 area and the WGS-84 altitude before CDR. Owner: S5 for the manoeuvre and ΔV; L1 and L2 for the compliance case.

**D3-DR-13: the NRLMSIS cross-checks recorded in `prop.yaml` are not reproducible.** `prop.yaml` quotes NRLMSIS 2.1 lifetimes of 4.7 years (F10.7 = 140), 33 years (sustained 70) and 7.2 years for the disposal orbit (sustained 70) without recording the averaging, the Ap or the altitude reference. This chapter's global mean gives 4.70, 24.09 and 6.30 years from 505.8 km (5.28, 27.76 years from 513 km). Options: (a) replace the comment with this chapter's values and state the averaging (global mean, four dates, Ap 15, WGS-84 mean altitude); (b) delete the cross-check and point to D3. Recommendation: (a), and make the same convention canonical in O1, D3 and O3 (PLAN Q2).

### 14.8.6 Requirements written from the analysis

- Lifetime and disposal analyses shall use NRLMSIS 2.1 with the SWPC Cycle 25 forecast (median and quartiles) and a weak-Cycle-26 scenario, from the WGS-84 mean geodetic altitude, and shall state the ballistic coefficient's definition and basis.
- The disposal manoeuvre shall leave a residual lifetime below five years in the lower-quartile forecast with a weak Cycle 26.
- Drag make-up ΔV shall be budgeted against the SWPC upper-quartile forecast over the active phase.
- Orbit determination shall be refreshed within 24 hours after any G3 or stronger geomagnetic storm (along-track prediction error of order 6.5 km per day of storm on the configured $B$).

---

## 14.9 Summary

Drag decelerates EOSAT-1 at 2.9 × 10⁻⁸ to 4.2 × 10⁻⁷ m/s² between solar minimum and maximum, because the density at its 505.8 km mean geodetic altitude varies by a factor of 15.5 over the cycle. The circular decay equation integrated with NRLMSIS 2.1 gives natural lifetimes of 2.1 to 24.1 years for sustained activity and 9.9 years on the SWPC forecast, which runs down the declining side of Cycle 25 into a minimum. The ballistic coefficient is the largest uncertainty: S5's corrected area would shorten the forecast lifetime to 2.4 years. The May 2024 storm nearly tripled the density on EOSAT-1's orbit and would have put it 6.5 km behind a quiet-time prediction within a day. The disposal burn to 390 km gives a residual lifetime of 5.0 years on the median forecast and more than five years on the lower quartile or a weak Cycle 26, so the disposal plan needs a lower perigee or a resolved drag area before it demonstrates compliance with the five-year rule.

---

## Problems

**14.1** Derive $da/dt = -\rho\sqrt{\mu a}/B$ for a circular orbit from Gauss's equation. Evaluate it for EOSAT-1 with the orbit-average density at F10.7 = 140 of Table 14.5.

**14.2** Recompute EOSAT-1's natural lifetime from 505.8 km at sustained F10.7 = 140 for $B$ = 50 and 120 kg/m². Is lifetime proportional to $B$?

**14.3** What drag make-up ΔV per year does EOSAT-1 need at F10.7 = 200 with the configured ballistic coefficient? How much of the `prop.yaml` budget line would two such years use?

**14.4** What disposal perigee, lowered from 513 km, gives a five-year residual lifetime at sustained F10.7 = 70, and what ΔV does it need?

**14.5** Using the May 2024 storm excess of Table 14.4, compute the along-track prediction error after 24 hours for $B$ = 77.9 and 21 kg/m². Why does the error grow with the square of time?

**14.6** Compare the NRLMSIS 2.1 and NRLMSISE-00 global-mean densities at 505.8 km and F10.7 = 140. What lifetime spread would the difference alone produce?

**14.7** Is the 390 km disposal perigee compliant with the five-year rule if Cycle 26 is weak (F10.7 = 70 from 2031) and the burn is made in August 2028?

**14.8** With S5's ballistic coefficient of 21 kg/m², what is EOSAT-1's natural lifetime on the median forecast? What does that imply for the disposal burn and for the drag make-up budget?

**Answers.** 14.1 9.94 km/yr. 14.2 3.02 and 7.25 years; proportional (for a fixed density history $da/dt \propto 1/B$, so lifetime ∝ $B$; 4.70 × 50/77.9 = 3.02). 14.3 13.33 m/s per year; 26.7 m/s over two years, 1.8 times the 15.1 m/s line. 14.4 374.5 km; 38.71 m/s. 14.5 6.55 km and 24.3 km; the semi-major-axis error grows linearly and the along-track error is its time integral through the mean-motion error. 14.6 Ratio 0.894; lifetime about 12 % longer with NRLMSIS 2.1 than with NRLMSISE-00, since lifetime scales as 1/ρ. 14.7 No: 5.81 years. 14.8 2.37 years; no disposal burn is needed for the five-year rule, but drag make-up over the active phase rises to about 27.8 m/s on the median forecast and the ΔV budget no longer closes.

*[Source: `analysis/ch14_problems.py`, NUMBERS_ch14 rows P14.1–P14.8.]*
