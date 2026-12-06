# Chapter 10 — Δv budgets and station-keeping

The velocity-change budget is the propulsion engineer's equivalent of the mass budget. It lists every manoeuvre the mission will make, from commissioning to disposal, adds the margins and reserves that the project's maturity calls for, and compares the total with what the propellant on board can deliver. A budget that closes with a thin margin is a design decision with consequences for operations: it tells the flight dynamics team how much they may spend on drag make-up, what must be kept in reserve for disposal, and what happens if the Sun is more active than planned. This chapter builds EOSAT-1's budget line by line from `prop.yaml`, sizes its biggest variable line (drag make-up) and the control strategy that spends it, and then asks how sensitive the closure is. Since December 2026 EOSAT-1 flies an iodine gridded-ion thruster, and the budget looks different from the one a chemical system produces. Δv closes with more than 250 m/s to spare, because 0.378 kg of iodine at 1165 s carries five times the velocity change of the former monopropellant load. The items that run short are the ones an electric thruster wears out: firing cycles, firing hours and the iodine lost on every start and cool-down. The configured ballistic coefficient rests on a drag area smaller than the spacecraft's own front face; with the area the geometry gives, the former module's budget failed by more than 40 m/s, while the iodine budget still closes on propellant and needs 1446 firing cycles against 109 in the thruster's published qualification. Section 10.5 presents this as a design-review finding with its options. The former monopropellant budget is kept alongside as a worked comparison. Every number is computed by `analysis/ch10_budget.py`, `analysis/ch10_sensitivity.py`, `analysis/ch10_deadband.py` and `analysis/ch10_problems.py`, and recorded in `analysis/NUMBERS_ch10.md`.

## Learning outcomes

After working through this chapter you will be able to:

1. Build a Δv budget with deterministic lines, arc efficiencies, margins and reserves, and close it against the capability of a real propulsion system, including unusable propellant, start-up losses and, for an electric thruster, firing hours and cycles.
2. Size drag make-up for a solar-activity scenario from the density and the ballistic coefficient.
3. Design an altitude or ground-track deadband strategy and compute its burn size, burn interval and operations load.
4. Assess the sensitivity of a budget, find the break-even values of its uncertain inputs, and lay out the options when the budget does not close.

---

## 10.1 Anatomy of a Δv budget

### 10.1.1 Lines, margins and reserves

A Δv budget has three layers. The **deterministic lines** are the manoeuvres the mission plan requires, each computed from a model: drag make-up from a density and a ballistic coefficient, a disposal burn from the target perigee, a calibration campaign from the number and size of burns. The **margin** covers the immaturity of those models and of the design; it is set by the project's margin policy, which shrinks as the design matures (D2, *Space Systems Engineering*, covers margin policy across budgets). The **reserve** covers operational events that cannot be planned individually: dispersions in burn execution, re-planning, an extra collision-avoidance event, a contingency trim. ECSS's propulsion general requirements standard frames the propellant budget as a design and verification item of the propulsion system [ECSS-E-35]; the percentages themselves come from the project's own margin policy.

EOSAT-1's configuration applies a 5 % margin to the deterministic subtotal, labelled an ECSS Phase-C margin in `prop.yaml`, and then a 10 % operations and dispersion reserve to the sum. The order matters a little: applied in sequence the two give a factor of $1.05 \times 1.10 = 1.155$, against 1.15 if both were applied to the subtotal. On a 40 m/s subtotal the difference is 0.2 m/s (Problem 10.2). Figure 10.1, in section 10.6, shows EOSAT-1's budget built this way.

Budgets are kept by mission phase, because phases have different owners and different risks. For EOSAT-1 the lines group naturally:

- **LEOP and commissioning:** calibration arcs (1.0 m/s, 13 arcs), flown early and used to measure thrust and specific impulse (Chapter 9, §9.5).
- **Routine operations:** drag make-up, semi-major-axis and LTAN biasing, eccentricity control and collision avoidance.
- **End of life:** the disposal campaign, whose Δv, firing hours and cycles are reserved from mid-mission (O1 Chapter 9 describes the operational rule that guards them).

### 10.1.2 Capability: rocket equation, residuals and the limits of an electric thruster

The capability side starts from the rocket equation (Chapter 12 derives it),

$$\Delta v = I_{sp} g_0 \ln \frac{m_0}{m_f}.$$

With EOSAT-1's 12.0 kg dry mass allocation, 0.378 kg of iodine and the design specific impulse of 1165 s, it gives $11\,425 \times \ln(12.378/12.0) = 354$ m/s. The thrust-locked N1 mode holds thrust and specific impulse constant (Chapter 14), so the order in which the manoeuvres are flown does not change the result, and no blowdown integration is needed.

Two corrections reduce the figure. Real systems cannot use all of their propellant: some is trapped, some is lost to loading uncertainty, and some is held back by design. EOSAT-1 holds back 19 g, 5 % of the load, as the unusable residual of iodine left in the porous matrix (`prop.yaml` residual_propellant_kg), and its arm interlock `prop_min_g` refuses to fire below that mass (Chapter 9, Table 9.5). An electric thruster also loses propellant that produces no thrust: Rafalskyi and colleagues measured about 12 mg of iodine lost before thrust on each start of the flight unit [RAFALSKYI-2021], and a budget of 848 arcs pays that loss 848 times.

**Worked example 10.1 — EOSAT-1's capability with the residual and start-up losses.**

*Inputs.* Dry mass allocation 12.0 kg, iodine 0.378 kg, specific impulse 1165 s, so $v_e = 1165 \times 9.80665 = 11\,425$ m/s; residual 19 g (`prop.yaml`); start-up loss 12 mg per firing [RAFALSKYI-2021]; 848 firings (section 10.6).

*Method.* Rocket equation from 12.378 kg down to 12.0 kg; then with the residual left aboard at the end (final mass 12.019 kg) and the start-up losses removed from the initial mass, since that iodine leaves without producing thrust.

*Result.* The full load gives 354.3 m/s. Above the 19 g residual it gives $11\,425 \times \ln(12.378/12.019) = 336.3$ m/s; the simulator's `prop.dv_remaining` (0x0B0C) reads 336.6 m/s at load, a 0.1 % difference from rounding of the specific impulse. Removing also $848 \times 12\ \mathrm{mg} = 10.2$ g of start-up losses leaves 326.9 m/s.

*Sanity check.* The residual is 5 % of the load and sits at the dry end of the logarithm, so it should cost slightly more than 5 % of the capability: 18.1 m/s is 5.1 %. The start-up losses cost about $v_e\,\Delta m/m = 11\,425 \times 0.0102/12.35 = 9.4$ m/s, the difference between 336.3 and 326.9 m/s.

*[Source: `analysis/ch10_budget.py`]*

With this much Δv in hand the capability stops being the constraint. The published ratings of the thruster take over: a total impulse of up to 5500 N s [THRUSTME-NPT30], about 1500 hours of firing, two neutraliser filaments rated at 3600 hours each, and a ground qualification of 120 hours over 109 on–off cycles [RAFALSKYI-2021]. Section 10.6 books the budget against each of them.

*Former baseline.* The LMP-103S module EOSAT-1 carried until December 2026 had 0.400 kg of propellant whose specific impulse fell from 220 s to 196 s as its tank blew down from 22.0 to 9.33 bar. At the mean specific impulse of 208 s it gave 66.9 m/s (NUMBERS H2a); integrated over the blowdown, with the propellant used more slowly and therefore more of it at the low-pressure end, it gave 65.8 m/s (H2b), and with its own 5 g interlock floor taken out, 65.0 m/s. Chapter 12 shows that the mass-averaged specific impulse over that blowdown was 204.6 s. Every one of those corrections mattered, because the former budget closed with less than 2 m/s to spare.

*[Source: `analysis/ch10_budget.py`, key `former`]*

---

## 10.2 Drag make-up and altitude maintenance

Atmospheric drag removes orbital energy continuously. For a circular orbit, drag acts against the velocity with acceleration

$$a_D = \frac{\rho v^2}{2B}, \qquad B = \frac{m}{C_D A},$$

where $\rho$ is the density, $B$ the ballistic coefficient, $C_D$ the drag coefficient and $A$ the projected area (Chapter 5 derives these and discusses each input). The tangential Gauss equation of Chapter 9 turns this into a decay rate,

$$\frac{da}{dt} = -\frac{2a}{v} a_D = -\frac{\rho v a}{B}.$$

Restoring the orbit with tangential burns costs the same velocity as drag removes, because a tangential impulse changes $a$ by the same $2a/v$ per metre per second that drag does. Drag make-up per unit time therefore equals the drag acceleration:

$$\frac{\Delta v}{\Delta t} = a_D = \frac{\rho v^2}{2B}.$$

The total is the same whether the burns are frequent and small or rare and large; the deadband strategy of section 10.4 sets the operations load and the altitude history.

For EOSAT-1's design case `prop.yaml` takes $\rho = 6.45 \times 10^{-13}$ kg/m³ at 513 km (1.136 times its exponential-model mean density, for solar activity with F10.7 near 150) and $B$ = 77.9 kg/m². With $v$ = 7605.4 m/s this gives $a_D = 2.39 \times 10^{-7}$ m/s² and a drag make-up of 7.557 m/s per year, 15.11 m/s over the two-year active phase (NUMBERS H3a, checked there by numerical integration). The decay rate it replaces is 37.5 m per day, 13.7 km per year.

Solar activity drives the density by more than an order of magnitude at this altitude (Chapter 5). The series uses three activity cases, F10.7 = 70, 140 and 200 (series baseline, D3). Chapter 5's NRLMSIS 2.1 densities at 513 km for those cases scale the design line to 0.96, 6.26 and 15.86 m/s per year with the configured $B$. Across a solar cycle the drag line is therefore set by the years of high activity, and a mission launched near solar maximum spends its drag allocation faster than one launched at minimum. The design-case density of `prop.yaml` sits between the F10.7 = 140 and 200 cases, close to the former; a 1.5 times higher density, which lies within the spread of the cases, is the sensitivity case of section 10.5 and Figure 10.2.

*[Source: `analysis/ch10_budget.py`, `analysis/ch10_sensitivity.py`; densities from `analysis/ch05_lifetime.py` output]*

---

## 10.3 Ground-track and LTAN maintenance

### 10.3.1 LTAN

In a Sun-synchronous orbit the local time of the ascending node stays fixed only if the J₂ node rate equals the Sun's mean motion, 0.98565 °/day. The balance is upset by an inclination error (Chapter 4; 0.05° drifts LTAN by 9.7 minutes per year, Chapter 9), and a change of semi-major axis. The node rate varies as $a^{-7/2}$, so

$$\frac{\partial \dot\Omega}{\partial a} = -\frac{7}{2} \frac{\dot\Omega}{a}.$$

At EOSAT-1's radius a 1367 m change of semi-major axis changes the LTAN drift by one minute per year. If EOSAT-1 were left to decay without drag make-up, the falling semi-major axis would speed up the node, and the LTAN would drift by

$$\Delta\Omega = \frac{7}{2} \frac{\dot\Omega}{a} \left| \dot a \right| \frac{t^2}{2},$$

which for the design-case decay (13.7 km per year) is 20.0 minutes of LTAN after two years. Conversely, a deliberate bias of semi-major axis can cancel a small LTAN drift from an inclination error. The budget's 3.0 m/s line for semi-major-axis and LTAN biasing buys a 5.44 km bias between circular orbits, which changes the LTAN drift rate by 4.0 minutes per year. That is enough to trim EOSAT-1's residual drift of −0.15 minutes per year (NUMBERS H1d) many times over, but it would not cancel the drift of a launch-injection inclination error of a tenth of a degree, which at 9.7 minutes per year per 0.05° is 19 minutes per year. Inclination is set at launch; the biasing line is for fine trimming.

*[Source: `analysis/ch10_deadband.py`]*

### 10.3.2 Ground track

Missions that need their ground track to repeat within a tolerance control the track directly. Sentinel-2 keeps its ground track within ±2 km of the reference [S2-MISSION]. EOSAT-1 has no repeat-track requirement, but its orbit serves well to show how the strategy works.

Drag lowers the semi-major axis at the rate $\dot a$, and a semi-major axis offset $\Delta a$ from the reference makes the spacecraft drift along track at $-\tfrac{3}{2}(n/a)\Delta a$ radians per second. Its equator crossing therefore arrives early or late, and the Earth's rotation turns that time error into a ground-track offset. The offset of the equator crossing is

$$g(t) = k \left( \Delta a_0 t + \frac{\dot a\, t^2}{2} \right), \qquad k = \frac{3 R_E \omega_E}{2a},$$

a parabola in time. The classical strategy starts each cycle with the semi-major axis raised by $\Delta a_0$ above the reference, with the ground track at one edge of the deadband. The track drifts across the band, turns as drag brings $\Delta a$ through zero, and returns to the starting edge when $\Delta a = -\Delta a_0$, at which point a burn raises the orbit by $2\Delta a_0$ and the cycle repeats. For a band of ±D, the apex of the parabola must just touch the far edge, which gives

$$\Delta a_0 = \sqrt{\frac{4 D \left| \dot a \right|}{k}},$$

$$T_c = \frac{2 \Delta a_0}{\left| \dot a \right|}.$$

**Worked example 10.2 — A ±2 km ground-track deadband for EOSAT-1.**

*Inputs.* Design-case decay rate $\dot a$ = −37.5 m/day (section 10.2); $D$ = 2 km (the Sentinel-2 value [S2-MISSION]); $R_E$ = 6378.137 km, $\omega_E = 7.292115 \times 10^{-5}$ rad/s; $a$ = 6891.137 km.

*Method.* The two relations above, with the parabola evaluated numerically over one cycle to confirm that it touches +D and returns to −D.

*Result.* $\Delta a_0$ = 185 m, a cycle of 9.88 days, and a correction of 0.204 m/s per cycle. Over two years that is 74 corrections totalling 15.11 m/s. A ±1 km band halves nothing in Δv and shortens the cycle to 6.98 days (105 corrections in two years).

*Sanity check.* The total equals the drag make-up line of section 10.2 to five figures, as it must, since the strategy only decides when the velocity is spent. The numerical parabola peaks at +2000.0 m and ends at −2000.0 m.

*[Source: `analysis/ch10_deadband.py`]*

The example shows the price of ground-track control: the Δv is the same as for altitude control, but the corrections come five to eight times more often. With the iodine thruster each 0.204 m/s correction is 2.6 arcs, so 74 corrections still add up to the 195 arcs of the drag line; what changes is the planning load of 74 separate campaigns, each with a reservoir warm-up, daylight and a ground contact for the execution card.

---

## 10.4 Station-keeping strategies: deadbands, burn frequency and operations load

EOSAT-1's mission needs altitude maintenance for a constant imaging geometry and predictable passes; it has no ground-track requirement. The simplest strategy is an altitude deadband: let the orbit decay through a band of ±$h$ about 513 km, then raise it back to the top of the band with a Hohmann pair, two tangential burns half an orbit apart, which also keeps the eccentricity small.

**Worked example 10.3 — An altitude deadband of ±1 km at 513 km.**

*Inputs.* Decay rate 37.5 m/day at design density, $B$ = 77.9 kg/m² (section 10.2); $v$ = 7605.4 m/s; one 20-minute arc delivers 0.0776 m/s (0.80 mN on 12.378 kg, Chapter 9).

*Method.* The decay rate is taken as constant inside the band (the density changes by 3.2 % over 2 km at Chapter 5's 63.8 km scale height, which is ignored); the cycle time is the band width over the decay rate; each correction raises $a$ by the band width with $\Delta v = v\,\Delta a/(2a)$, flown as tangential arcs on consecutive orbits with their centres alternating by half an orbit so that the eccentricity is not disturbed.

*Result.* A ±1 km band gives a 53.3-day cycle and a correction of 1.10 m/s, which is 14.2 arcs, about one day of firing at one arc per orbit. Two years need 13.7 corrections, 15.11 m/s and 195 arcs in total. A ±0.5 km band halves the correction to 0.552 m/s (7.1 arcs) and doubles the count to 27.4. At 1.5 times the design density the ±1 km cycle shortens to 35.6 days.

*Sanity check.* 13.7 × 1.10 m/s = 15.11 m/s, equal to the drag line, and 13.7 × 14.2 = 195 arcs, equal to 15.11/0.0776. Tangential arcs flown in the velocity-tracking attitude lose nothing in $a$ (Chapter 9, Table 9.2), so no arc efficiency enters.

*[Source: `analysis/ch10_deadband.py`]*

![Figure 10.3](figures/out/fig_s5_10_3_deadband.png)

**Figure 10.3** — EOSAT-1 mean altitude under ±1 km deadband control over two years, at the design density and at 1.5 times the design density.

*[Source: `figures/scripts/fig_s5_10_3_deadband.py`, data from `analysis/ch10_deadband.py`]*

Choosing the band is a trade between operations load and orbit stability, and Table 10.1 sets it out for EOSAT-1. With a low-thrust system the trade has a feature a chemical system lacks: the number of arcs, 195 over two years, is fixed by the Δv whatever the band, so the band decides only how the arcs are grouped. Each arc is one `orbit_manoeuvre` activity of 2700 s with 4.4 W h of reservoir warm-up and 20 W h of firing, it blocks imaging for the activity (the activity conflicts with imaging passes in `activity_types.yaml`), and each group of arcs ends with a post-manoeuvre orbit determination. A narrow band spreads the arcs at about two a week; a wide band gathers them into a one-day campaign every 53 days, which one planner template and one orbit determination can serve. Wider bands let the altitude, and with it the ground sample distance of the imager and the pass timing, vary more; a ±1 km band changes the imager's slant range by ±0.2 %, below anything P1, *Optical Payloads*, would notice. The ±1 km band is the recommended baseline. With the former chemical thruster each correction was a Hohmann pair of two burns of about 21 s.

**Table 10.1** — Altitude deadband options for EOSAT-1 at design density over the two-year active phase.

| Band | Cycle (days) | Correction (m/s) | Arcs per correction | Corrections in 2 years | Arcs in 2 years | Total Δv (m/s) |
|---|---|---|---|---|---|---|
| ±0.25 km | 13.3 | 0.276 | 3.6 | 54.8 | 195 | 15.11 |
| ±0.5 km | 26.7 | 0.552 | 7.1 | 27.4 | 195 | 15.11 |
| ±1 km | 53.3 | 1.10 | 14.2 | 13.7 | 195 | 15.11 |

*[Source: `analysis/ch10_deadband.py`, `analysis/ch10_problems.py`]*

Propulsive station-keeping has alternatives. Planet Labs phased the CubeSats of its constellation without propulsion, by changing their drag area through attitude (differential drag), and determined their orbits without GPS [FOSTER-2015]; Problem 10.7 shows the scale of the effect for two EOSAT-1-like spacecraft. A mission can also accept a decaying orbit and plan its imaging around it, which removes the drag line from the budget (option E of section 10.5 uses this). Finally, closed-loop autonomous orbit control on board, which `prop.yaml` lists as out of scope for the simulator, removes the ground from the loop and allows tight deadbands at low operations cost; it moves the cost into flight software (S7, *Flight Software*) and its verification.

---

## 10.5 Sensitivity, and what to do when the budget does not close

### 10.5.1 Break-even values

The drag line is the only large line whose input is uncertain by a factor of several. Writing the drag make-up as $k$ times the design value, where $k$ multiplies the density and divides the ballistic coefficient,

$$k = \frac{\rho}{\rho_{design}} \cdot \frac{77.9\ \mathrm{kg/m^2}}{B},$$

the required total on the iodine baseline is $(2 \times 7.557\,k + 6.22 + 35.60) \times 1.155$ m/s, where 6.22 m/s is the sum of the four small lines (with eccentricity control at its arc value of 1.62 m/s) and 35.60 m/s is the disposal flown as arcs. Each limit of the propulsion system can be turned into a largest total and so into a largest $k$.

**Table 10.2** — Break-even drag for EOSAT-1's two-year budget on the iodine baseline, all other lines held.

| Limit | Largest total (m/s) | Largest drag make-up (m/s per year) | Largest $k$ | Smallest $B$ at design density (kg/m²) |
|---|---|---|---|---|
| Iodine at the simulator's 213 mg per arc (1685 arcs above the residual) | 130.7 | 35.7 | 4.72 | 16.5 |
| Capability after residual and start-up losses | 326.9 | 120.6 | 15.96 | 4.9 |
| Rated firing time, 1500 h | 349.0 | 130.2 | 17.23 | 4.5 |
| Rated total impulse, 5500 N s | 444.3 | 171.4 | 22.69 | 3.4 |

*[Source: `analysis/ch10_sensitivity.py`]*

The binding limit is the iodine itself once the losses of the real thruster are counted. The simulator's propulsion model loses iodine as vapour whenever the reservoir is hot without a discharge, and measures 213 mg per 20-minute arc from all causes, against 84 mg of propellant that produces thrust (design note §11.1 [SIM]). That model is conservative: the flight unit lets the iodine re-solidify in the feed path when the heater is off [RAFALSKYI-2021], so the flight figure should lie between the two. Even on the conservative figure the budget tolerates drag 4.7 times the design case. At 1.5 times the design density the requirement becomes 74.49 m/s, 960 arcs, 320 hours of firing and 224 g of iodine at the simulator's rate, all inside the ratings. The propulsion engineer's concern lies outside Table 10.2, in the cycle count: 848 firings at the design density, 960 at 1.5 times it, against 109 in the thruster's published ground qualification (section 10.6).

The former monopropellant budget had no such slack. Its break-even values were $k$ = 1.157 on the mean-Isp capability, 1.094 on the blowdown capability and 1.048 with the 5 g floor, so drag only 4.8 % above the design case removed the conservative margin, and at 1.5 times the design density it was short by 6.0 to 7.1 m/s.

The configuration's operational policy changes with the propulsion. `prop.yaml` now keeps, from mid-mission, 40 m/s of Δv (`prop.dv_remaining`, 0x0B0C), 170 hours of rated firing life and 500 firing cycles in reserve for disposal: the 35.60 m/s disposal plus 10 % is 39.16 m/s, and its 153 hours plus 10 % is 168.3 hours. The same rule applied to the 459 disposal arcs gives 505 cycles, so the configured 500 is 1 % short of its own basis; this book reports it to the author with finding S5-DR-15 (Table 10.4) and uses 505 in its own reserve arithmetic. In a high-activity year the mission would let the altitude sag to protect those reserves.

![Figure 10.2](figures/out/fig_s5_10_2_sensitivity.png)

**Figure 10.2** — Firing arcs (cycles) needed for EOSAT-1's two-year mission against the drag scale factor $k$, iodine baseline. Horizontal lines mark the iodine limit at the simulator's loss rate, the 109 cycles of the published ground qualification and the 1272-cycle life test this book requires (Chapter 16); vertical lines mark the ballistic coefficients discussed in section 10.5.2.

*[Source: `figures/scripts/fig_s5_10_2_sensitivity.py`, data from `analysis/ch10_budget.py` and `analysis/ch10_sensitivity.py`]*

### 10.5.2 Design-review finding S5-DR-04: the drag area

The configured ballistic coefficient of 77.9 kg/m² implies, with the dry mass and $C_D$ = 2.2, a drag area of 0.070 m². EOSAT-1's bus measures 0.100 × 0.226 × 0.366 m (`geometry.yaml`), and in the nominal attitude its +X face, 0.226 × 0.366 m = 0.0827 m², faces the flow. The configured area is smaller than the bus's own front face. The two solar-array wings, four panels of 0.209 × 0.342 m with 0.286 m² in total, are on a single-axis drive about body Y, which in the nominal attitude is the orbit normal; tracking the Sun, the wing normal turns once per orbit relative to the velocity, and on average presents $2/\pi$ of the wing area to the flow. The orbit-mean projected area is then 0.265 m², and $B$ = 21.3 kg/m² on the 12.4 kg mass the coefficient was defined with (Chapter 5, §5.3.2, derives the area over the orbit and checks the $2/\pi$ by quadrature). The series baseline gives S5 ownership of the corrected value and its Δv consequence; this section is that consequence. The propulsion change keeps the 12.0 kg dry allocation, so $B$ and every decay figure in the series are unchanged by it.

At $B$ = 21.3 kg/m² the drag make-up at design density is 27.6 m/s per year, 3.66 times the configured line. The budget's other inputs do not change. Natural lifetime changes as well: for circular orbit-averaged decay with a fixed density profile the decay rate is inversely proportional to $B$ (section 10.2), so lifetimes scale with $B$. Scaling `prop.yaml`'s 5.0 years (mean activity) and 14.2 years (solar minimum) from 513 km gives 1.37 and 3.88 years with Sun-tracking wings. Chapter 5's integration with the same density model gives 1.35 and 3.87 years, confirming the scaling. With mean solar activity and no drag make-up, EOSAT-1 would re-enter before the end of its two-year active phase.

Table 10.3 sets out the options a design review would consider. Totals include the 5 % margin and 10 % reserve and use the arc values of the eccentricity and disposal lines; "drag maintained" means the ±1 km altitude deadband over the stated period. The last column gives the former monopropellant budget's margin for the same option, to show how the finding has moved.

**Table 10.3** — Options for finding S5-DR-04, at design density, iodine baseline.

| Option | $B$ (kg/m²) | Drag make-up (m/s per year) | Disposal | Total required (m/s) | Arcs (cycles) | Firing (h) | Iodine at 213 mg per arc, with residual (g) | Former margin, blowdown (m/s) |
|---|---|---|---|---|---|---|---|---|
| A. As configured | 77.9 | 7.56 | 459 arcs | 65.76 | 848 | 283 | 200 | +1.6 |
| B. Geometry area, wings tracking, 2 years maintained | 21.3 | 27.65 | 459 arcs | 112.17 | 1446 | 482 | 327 | −44.8 |
| C. As B, no disposal (passive decay after passivation) | 21.3 | 27.65 | none | 71.05 | 916 | 305 | 214 | −5.1 |
| D. Wings parked edge-on to the flow, body face only | 68.1 | 8.64 | 459 arcs | 68.26 | 880 | 293 | 206 | −0.9 |
| E. As B, 1 year maintained, then passive decay | 21.3 | 27.65 | none | 39.12 | 504 | 168 | 126 | +26.8 |

*[Source: `analysis/ch10_sensitivity.py`; iodine loaded 378 g]*

Option A is the configuration as it stands, and it rests on an area the geometry contradicts. Option B is the configuration corrected. With the former module it failed by 44.8 m/s; with iodine it closes on Δv (112 m/s against 327 m/s), on iodine (327 g of 378 g even at the simulator's conservative loss rate), on firing time (32 % of the 1500 h rating) and on total impulse (25 % of 5500 N s). It needs 1446 firing cycles, 13 times the published qualification, and a life test to 1.5 times that, about 2170 cycles, instead of the 1272 that the configured case needs; it also fires about one arc a day for two years, which the imaging plan has to accommodate. Option C drops the disposal because with the larger area the spacecraft decays passively fast enough: after passivation it tumbles, and a tumbling convex body presents a quarter of its surface area on average and a thin wing half its one-side area, which gives 0.214 m² and $B$ = 25.5 kg/m² on the dry mass. The lifetime scaling then gives 1.6 years at mean activity and 4.6 years at solar minimum, inside the five-year rule of Canada's licensing decision [ISED-SMSE-009-26] but with little margin, and only on the density scaling of `prop.yaml`; Chapter 15 tests it against NRLMSIS. Option D parks the wings edge-on to the flow; the drive rotates the wings about the orbit normal, so the only edge-on position is with the wing normal radial (the drive's 90° position points the normal to +Z, zenith in the nominal attitude). A zenith-fixed wing collects about $1/\pi$ of the solar flux it would collect when tracking, against the tracking wing's sunlit fraction of 0.628 at the longest eclipse, so the generated power falls to about half; on the end-of-life worst-β figure of 45.1 W (O1 NUMBER_LOG) that is about 22.9 W against a nominal load of 22.9 W, which leaves nothing for a 60 W thruster. This power estimate is indicative only; S3, *Spacecraft Power Systems*, owns the real figure. Option E keeps the geometric area, maintains altitude for one year and then lets the spacecraft decay, giving up the second year of the mission at 513 km.

The propulsion change turns this finding from a hardware problem into a qualification problem. With the former module no option kept the present mission (two years at 513 km with a disposal burn). With the iodine thruster, option B keeps it if the thruster's cycle life can be shown for about 2200 starts and if the operations plan can carry about one arc a day. The decision belongs to the author as system owner (PLAN.md open question 1); until it is taken this book keeps the configured $B$ = 77.9 kg/m² for every other calculation and flags the results that depend on it.

### 10.5.3 Finding S5-DR-08: unusable propellant in the capability (closed)

On the former baseline, `prop.yaml`'s capability of 65.8 m/s (blowdown) counted every gram of the 0.400 kg load while its own arm interlock refused to burn the last 5 g; taking the floor out reduced the capability to 65.0 m/s and the blowdown margin from 1.6 m/s to 0.84 m/s. The iodine baseline carries the residual as its own configuration value (`residual_propellant_kg`, 19 g), its arm interlock uses the same 19 g, and the design note books it in the propellant budget. This book closes the finding; Worked example 10.1 shows the remedy in use.

**Table 10.4** — Design-review findings raised or changed in this chapter.

| ID | Finding | Evidence | Options | Owner |
|---|---|---|---|---|
| S5-DR-04 | Configured drag area (0.070 m²) is below the bus ram face (0.0827 m²) and far below the orbit-mean area with Sun-tracking wings (0.265 m²). On the iodine baseline the corrected two-year budget (112.2 m/s) closes on Δv, iodine, firing time and impulse but needs 1446 firing cycles (13 × the published qualification) | `analysis/ch10_sensitivity.py`; Chapter 5 §5.3.2 | Table 10.3: re-baseline $B$ and qualify about 2200 cycles; or shorter maintenance then passive decay; or change attitude/array policy | Author (system), with S3, S4, D3, L2 |
| S5-DR-08 | Capability counted the 5 g below the arm-interlock floor (former baseline) | `analysis/ch10_budget.py`, key `former` | Closed: the iodine baseline carries the 19 g residual as a configured value and a budget line | Propulsion (S5) |
| S5-DR-15 | The configured disposal reserve of 500 cycles is below its basis, 1.1 × 459 = 505 arcs | `analysis/ch10_budget.py` | Raise the cycle reserve to 505 (or 510) in `prop.yaml` and NOM-014; or state a different basis | Author, with O1 |

---

## 10.6 EOSAT-1's budget, line by line

Table 10.5 reproduces the budget of `prop.yaml` from its inputs, with each line's basis, its impulsive value and the value flown as 20-minute arcs.

**Table 10.5** — EOSAT-1 Δv budget, two-year active phase plus disposal, configured $B$ = 77.9 kg/m², iodine baseline.

| Line | Impulsive Δv (m/s) | Arc efficiency | Flown as arcs (m/s) | Basis |
|---|---|---|---|---|
| Drag make-up, 2 years | 15.11 | 1.00 | 15.11 | $\rho v^2/(2B)$ × 2 years; $\rho = 6.45 \times 10^{-13}$ kg/m³, $B$ = 77.9 kg/m² (section 10.2) |
| SMA and LTAN biasing | 3.00 | 1.00 | 3.00 | allocation; buys a 5.44 km bias, 4.0 min/yr of LTAN rate (section 10.3) |
| Collision avoidance, 6 events | 0.60 | 1.00 | 0.60 | allocation; 100 mm/s per event, 1.7 times a 29.4 mm/s manoeuvre plus its return (Chapter 11) |
| Commissioning and calibration | 1.00 | 1.00 | 1.00 | allocation; 13 calibration arcs (Chapter 9) |
| Eccentricity control | 1.50 | 0.928 | 1.62 | allocation; corrects $3.9 \times 10^{-4}$ of eccentricity (Chapter 9) |
| End-of-life disposal, 513 → 390 km perigee | 34.32 | 0.964 | 35.60 | vis-viva, NUMBERS H4a; 459 arcs with the burn centre tracking the apogee (Chapter 9, §9.3.2) |
| Deterministic subtotal | 55.53 | | 56.93 | |
| Margin, 5 % of subtotal | 2.78 | | 2.85 | `prop.yaml` margin policy |
| Reserve, 10 % of the sum | 5.83 | | 5.98 | `prop.yaml` operations and dispersion reserve |
| **Total required** | **64.14** | | **65.76** | |
| Capability, full load | | | 354.3 | rocket equation, 1165 s, 12.378 → 12.0 kg |
| Capability above the 19 g residual, after 848 × 12 mg start-up losses | | | 326.9 | Worked example 10.1 |
| Margin on Δv | | | +261.1 | the load is about five times what the Δv needs |

*[Source: `analysis/ch10_budget.py`; lines from `subsystems/prop.yaml`]*

The arc efficiencies add 1.62 m/s to the requirement, almost all of it in the disposal. The figures reproduce the design note of the propulsion change [EOSAT1-IODINE] and `prop.yaml` to their quoted precision.

Because the Δv closes so easily, the budget that matters is the one in Table 10.6, which books the same mission against the thruster's ratings.

**Table 10.6** — EOSAT-1's mission booked against the NPT30-I2-class ratings.

| Quantity | Mission need | Rating or loaded | Fraction used | Basis |
|---|---|---|---|---|
| Iodine for 65.76 m/s (rocket equation) | 71.0 g | 378 g loaded | | $12.378\,(1 - e^{-65.76/11\,425})$ |
| Start-up losses, 848 × 12 mg | 10.2 g | | | [RAFALSKYI-2021] |
| Residual | 19 g | | | `prop.yaml` |
| Iodine required (model) | 100.2 g | 378 g | 26.5 % (load 3.8 × need) | sum of the three lines above |
| Iodine required at the simulator's 213 mg per arc | 199.6 g | 378 g | 52.8 % (load 1.9 × need) | design note §11.1 [SIM] |
| Total impulse | 814 N s | 5500 N s | 14.8 % | $12.378 \times 65.76$ [THRUSTME-NPT30] |
| Firing time | 283 h | 1500 h | 18.8 % | $814 / 0.80 \times 10^{-3}$ s [RAFALSKYI-2021] |
| Neutraliser filament hours | 283 h | 3600 h per filament | 7.9 % | [RAFALSKYI-2021] |
| Firing cycles (20-minute arcs) | 848 | 109 in the published ground qualification | 7.8 × | 65.76 / 0.0776 [RAFALSKYI-2021] |
| Firing hours against the qualification | 283 h | 120 h | 2.4 × | [RAFALSKYI-2021] |
| Firing energy | 17.0 kW h | | | 60 W × 283 h |

*[Source: `analysis/ch10_budget.py`]*

Every line closes except the cycles. The published ground qualification of the flight unit covered 120 hours in 109 on–off cycles, and ThrustMe's 2021 conference paper reports 150 hours over 126 cycles across its test units; the in-orbit demonstration fired for 80 to 90 minutes at a time [RAFALSKYI-2021]. The rated 1500 hours and the long firings are consistent with EOSAT-1's need, but no published test covers 848 on–off cycles. The smallest fix is a verification requirement: a cycle-life test to 1.5 × 848 ≈ 1272 cycles, with current life-test data requested from the supplier (Chapter 16, §16.3.2). If the test fails, longer arcs reduce the count: the power budget allows arcs up to 21.5 minutes (790 cycles), and shedding the payload's standby load during campaigns allows about 24 minutes (700 cycles). Finding S5-DR-16 (Chapter 16) records it.

Table 10.7 breaks the mission down by manoeuvre.

**Table 10.7** — Arcs and firing time per manoeuvre, one 20-minute arc per orbit.

| Manoeuvre | Δv (m/s) | Impulse (N s) | Firing (h) | Arcs | Days at one arc per orbit |
|---|---|---|---|---|---|
| Drag make-up, 2 years | 15.11 | 187 | 65.0 | 195 | 12.8 in total, spread over two years (about 2 arcs a week) |
| SMA/LTAN biasing | 3.00 | 37 | 12.9 | 39 | 2.5 |
| Collision avoidance, per event | 0.10 | 1.2 | 0.43 | 1.3 | one arc of 26 min (Chapter 11) |
| Commissioning and calibration | 1.00 | 12 | 4.3 | 13 | 0.8 |
| Eccentricity control | 1.62 | 20 | 6.9 | 21 | 1.4 |
| Disposal | 35.60 | 441 | 153.0 | 459 | 30.1 |

*[Source: `analysis/ch10_budget.py`]*

The second check of a budget is that the propellant lasts when the manoeuvres are flown in mission order. For the former blowdown module that check mattered, because its specific impulse was lowest at the end, when the disposal happened. For the iodine thruster thrust and specific impulse are constant, and the check that matters is the propellant lost outside firing.

**Worked example 10.4 — Iodine check with the simulator's measured loss per arc.**

*Inputs.* 848 arcs for the whole mission (Table 10.6); 213 mg of iodine per 20-minute arc from all causes, measured in the simulator (firing about 84 mg, start-up 13.7 mg, cool-down after the arc 114.6 mg; design note §11.1 [SIM]); residual 19 g; load 378 g.

*Method.* Multiply the per-arc use by the number of arcs and add the residual.

*Result.* $848 \times 0.213 = 181$ g, plus 19 g of residual, is 200 g, 53 % of the 378 g load: the load is 1.9 times the need, against 3.8 times on the rocket-equation model.

*Sanity check.* The firing part alone is $0.07$ mg/s × 1200 s = 84 mg, which over 848 arcs is 71 g, the rocket-equation figure of Table 10.6. The rest is loss without thrust, dominated by the cool-down of a hot reservoir. The procedures therefore switch the reservoir heater off at the end of every arc (Chapter 9, §9.6.2); on board, S19 rule 8003 switches it off only if the reservoir passes 110 °C, and rule 8004 sets the propulsion inhibit when a loss outside firing is detected (Chapter 16, §16.5).

*[Source: `analysis/ch10_budget.py`; design note §11.1]*

*Former baseline.* The monopropellant check flew the active-phase lines with their margins first (24.50 m/s), which used 0.145 kg and left the tank at 14.74 bar; the six disposal burns then used 0.211 kg, leaving 0.0434 kg at 9.95 bar, and after the disposal's share of the margins 0.0103 kg remained, 5.3 g above the interlock floor at the end of a mission flown exactly to budget.

*[Source: `analysis/ch10_budget.py`, key `former`]*

---

## Verification note

The budget is verified by analysis: each line is recomputed from its inputs and the roll-up reproduced (Table 10.5), the arc efficiencies are checked by numerical integration (Chapter 9, Worked example 9.3), and the capability is computed by the rocket equation with the residual and start-up losses booked separately (Worked example 10.1). The iodine need is computed by two independent routes, the rocket equation with the published start-up loss and the simulator's measured use per arc, which bracket the flight value. The deadband results are checked by the identity that the total of the corrections equals the drag line, and the ground-track parabola by direct evaluation. `tools/dvbud` carries the electric-system budget with arc losses as its EOSAT-1 example, and the former monopropellant cases as `s5_former_monoprop_*.yaml` (Appendix C). In flight, the budget is verified continuously: every block of arcs' achieved Δv (from orbit determination) and its iodine use (`prop.propellant_mass` 0x0B02) are booked against the lines, the remaining capability (`prop.dv_remaining` 0x0B0C) is compared with what the remaining lines need, and the burn counter (0x0B12) and total on-time (0x0B13) are compared with the cycle and hour reserves. Finding S5-DR-04 is a review item: its resolution needs the author's decision and, whichever option is chosen, an updated `prop.yaml` budget, S3/S4 analyses of the attitude and array policy, and a cycle-life test sized to the chosen option.

## Summary

A Δv budget has deterministic lines, a margin for model immaturity and a reserve for operations; EOSAT-1 applies 5 % and then 10 %, a factor of 1.155. Flown as 20-minute arcs of an iodine ion thruster, the eccentricity and disposal lines are divided by their arc efficiencies of 0.928 and 0.964, so the requirement grows from 64.14 m/s impulsive to 65.76 m/s. The 0.378 kg iodine load at 1165 s gives 354 m/s, or 326.9 m/s above the 19 g residual and after 12 mg of start-up loss on each of 848 firings, so propellant no longer limits. The thruster's ratings take over: 814 N s of 5500 N s, 283 h of about 1500 h, and 848 on–off cycles against 109 in the published ground qualification, which makes a 1272-cycle life test a verification requirement. The simulator's measured iodine use of 213 mg per arc, mostly vapour lost as the reservoir cools, halves the propellant margin to a factor of 1.9. Drag make-up equals the drag acceleration integrated over time, 7.56 m/s per year at the design density and configured ballistic coefficient, 195 arcs over two years whatever the deadband; a ±1 km band gathers them into a one-day campaign every 53 days. With the projected area that EOSAT-1's own geometry gives, drag make-up rises to 27.6 m/s per year; the former monopropellant budget then failed by 45 m/s, while the iodine budget closes on propellant and needs 1446 cycles, so finding S5-DR-04 becomes a question of cycle qualification and operations load.

## Problems

**10.1** *A 3U with cold gas.* A 4.0 kg 3U carries a VACCO MiPS with 250 N s of total impulse at 40 s [VACCO-MIPS]. Its budget lines are collision avoidance 1.0 m/s, commissioning 0.5 m/s and drag make-up 5.0 m/s, with EOSAT-1's margin policy. Compute the propellant mass, the capability, the requirement and the margin. What does the propellant mass tell you about the volume the module occupies?

**10.2** *Margin application.* A deterministic subtotal of 40 m/s receives a 5 % margin and then a 10 % reserve. Compare with a single 15 % margin on the subtotal.

**10.3** *Drag across a solar cycle.* Over three years the density at 513 km averages 0.5, 1.0 and 2.0 times EOSAT-1's design value. Compute the drag make-up with the configured $B$.

**10.4** *Deadband sizing.* Compute the cycle, correction size, arcs per correction and number of corrections in two years for a ±0.25 km altitude band at design density.

**10.5** *The disposal reserve.* The active phase is the budget without the disposal line, with its share of margin and reserve. Compute its Δv, arcs and firing hours on the iodine baseline, and compare with what remains of the capability, of the 1500 h rating and of a 1272-cycle life test once 40 m/s, 170 h and 500 cycles are held for disposal.

**10.6** *Trading drag make-up for a lower perigee.* If drag make-up stopped after the first year and the saved Δv (with its margins) were added to the disposal campaign, what would the new disposal Δv be (impulsive and as arcs), how many arcs would it take, and how low could the perigee go?

**10.7** *Differential drag.* Two EOSAT-1 spacecraft fly together at 513 km; one tracks the Sun with its wings ($B$ = 21.3 kg/m²), the other parks them edge-on ($B$ = 68.1 kg/m²). At design density, compute the difference of their decay rates and the time to build up 100 km of along-track separation, using $s = \tfrac{3}{4} n\, \Delta\dot a\, t^2$.

**10.8** *A 12U at 450 km.* A 24 kg 12U with a mean drag area of 0.30 m² and $C_D$ = 2.2 flies at 450 km, where `prop.yaml`'s retired design density was $1.8 \times 10^{-12}$ kg/m³. Compute its ballistic coefficient, drag make-up per year, and the three-year drag line with EOSAT-1's margin policy.

## Answers

**10.1** Propellant 0.637 kg; capability 68.1 m/s; requirement 7.51 m/s; margin 60.6 m/s. At about 1.2 g/cm³ the R134a alone occupies more than half a litre, so the module takes a large share of a 3U; the generous Δv margin comes at a volume cost (Chapter 12).

**10.2** 46.20 m/s against 46.00 m/s; the sequential roll-up is 0.2 m/s larger.

**10.3** 26.4 m/s.

**10.4** Cycle 13.3 days; correction 0.276 m/s, 3.6 arcs; 54.8 corrections.

**10.5** Active phase 24.64 m/s, 318 arcs, 106 h. Remaining after the reserves: 286.9 m/s of capability, 1330 h of the rating and 772 cycles of a 1272-cycle test; each covers the active phase, the cycles by a factor of 2.4.

**10.6** 8.73 m/s saved; disposal 42.73 m/s impulsive, 44.33 m/s as 572 arcs; perigee 360 km.

**10.7** Difference 94.3 m/day; 100 km in 3.85 days.

**10.8** $B$ = 36.4 kg/m²; 45.6 m/s per year; 158 m/s over three years with margins.

*[Source: `analysis/ch10_problems.py`]*

## References

- [EOSAT1-IODINE] *EOSAT-1 propulsion baseline: iodine gridded-ion thruster*, design note, `docs/compliance/EOSAT1_IODINE_BASELINE.md`, 4 December 2026, with `eosat1_iodine_sizing.py`.
- [ECSS-E-35] ECSS, *Space engineering — Propulsion general requirements*, ECSS-E-ST-35C Rev.1, 6 March 2009.
- [FOSTER-2015] Foster, C., Hallam, H. and Mason, J., "Orbit Determination and Differential-drag Control of Planet Labs Cubesat Constellations", arXiv:1509.03270, 2015.
- [RAFALSKYI-2021] Rafalskyi, D. et al., "In-orbit demonstration of an iodine electric propulsion system", *Nature* 599, 411–415, 2021, DOI 10.1038/s41586-021-04015-y (open access).
- [THRUSTME-NPT30] ThrustMe, *NPT30-I2: Smart Iodine Electric Propulsion System*, product brochure, © 2021, read 2026-12-04.
- [ISED-SMSE-009-26] ISED, *Decision on Changes to Licensing Requirements and Conditions of Licence for Space Debris Mitigation*, SMSE-009-26, April 2026.
- [S2-MISSION] ESA/Copernicus, *Sentinel-2 Mission* (SentiWiki).
- [VACCO-MIPS] VACCO Industries, *Standard Micro-Propulsion System (MiPS)*.
- EOSAT-1 configuration: `sim/configs/eosat1/subsystems/prop.yaml`, `geometry.yaml`, `planning/activity_types.yaml`; O1 `NUMBER_LOG.md`; series baseline `books/kit/EOSAT1_SERIES_BASELINE.md`.
