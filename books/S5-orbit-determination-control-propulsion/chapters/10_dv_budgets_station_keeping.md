# Chapter 10 — Δv budgets and station-keeping

The velocity-change budget is the propulsion engineer's equivalent of the mass budget. It lists every manoeuvre the mission will make, from commissioning to disposal, adds the margins and reserves that the project's maturity calls for, and compares the total with what the propellant on board can deliver. A budget that closes with a thin margin is a design decision with consequences for operations: it tells the flight dynamics team how much they may spend on drag make-up, what must be kept in reserve for disposal, and what happens if the Sun is more active than planned. This chapter builds EOSAT-1's budget line by line from `prop.yaml`, sizes its biggest variable line (drag make-up) and the control strategy that spends it, and then asks how sensitive the closure is. The answer is uncomfortable. The budget closes with 2.7 m/s of margin on the configured ballistic coefficient, but that coefficient rests on a drag area smaller than the spacecraft's own front face, and with the area the geometry gives the budget fails by more than 40 m/s. Section 10.5 presents this as a design-review finding with its options. Every number is computed by `analysis/ch10_budget.py`, `analysis/ch10_sensitivity.py`, `analysis/ch10_deadband.py` and `analysis/ch10_problems.py`, and recorded in `analysis/NUMBERS_ch10.md`.

## Learning outcomes

After working through this chapter you will be able to:

1. Build a Δv budget with deterministic lines, margins and reserves, and close it against the capability of a real propulsion system, including blowdown and unusable propellant.
2. Size drag make-up for a solar-activity scenario from the density and the ballistic coefficient.
3. Design an altitude or ground-track deadband strategy and compute its burn size, burn interval and operations load.
4. Assess the sensitivity of a budget, find the break-even values of its uncertain inputs, and lay out the options when the budget does not close.

---

## 10.1 Anatomy of a Δv budget

### 10.1.1 Lines, margins and reserves

A Δv budget has three layers. The **deterministic lines** are the manoeuvres the mission plan requires, each computed from a model: drag make-up from a density and a ballistic coefficient, a disposal burn from the target perigee, a calibration campaign from the number and size of burns. The **margin** covers the immaturity of those models and of the design; it is set by the project's margin policy, which shrinks as the design matures (D2, *Space Systems Engineering*, covers margin policy across budgets). The **reserve** covers operational events that cannot be planned individually: dispersions in burn execution, re-planning, an extra collision-avoidance event, a contingency trim. ECSS's propulsion general requirements standard frames the propellant budget as a design and verification item of the propulsion system [ECSS-E-35]; the percentages themselves come from the project's own margin policy.

EOSAT-1's configuration applies a 5 % margin to the deterministic subtotal, labelled an ECSS Phase-C margin in `prop.yaml`, and then a 10 % operations and dispersion reserve to the sum. The order matters a little: applied in sequence the two give a factor of $1.05 \times 1.10 = 1.155$, against 1.15 if both were applied to the subtotal. On a 40 m/s subtotal the difference is 0.2 m/s (Problem 10.2). Figure 10.1, in section 10.6, shows EOSAT-1's budget built this way.

Budgets are kept by mission phase, because phases have different owners and different risks. For EOSAT-1 the lines group naturally:

- **LEOP and commissioning:** calibration burns (1.0 m/s), flown early and used to measure thrust and specific impulse (Chapter 9, §9.5).
- **Routine operations:** drag make-up, semi-major-axis and LTAN biasing, eccentricity control and collision avoidance.
- **End of life:** the disposal burn, whose propellant is reserved from the first day (O1 Chapter 9 describes the operational rule that guards it).

### 10.1.2 Capability: rocket equation, blowdown and residuals

The capability side starts from the rocket equation (Chapter 12 derives it),

$$\Delta v = I_{sp} g_0 \ln \frac{m_0}{m_f}.$$

With EOSAT-1's 12.0 kg dry mass and 0.400 kg of LMP-103S, and the arithmetic mean of the BOL and EOL specific impulses (220 s and 196 s, mean 208 s), it gives 66.9 m/s (NUMBERS H2a). A blowdown system does not deliver its propellant at the mean specific impulse. Thrust and specific impulse both fall with tank pressure, and the propellant is used more slowly, and therefore more of it is used, at the low-pressure end. Integrating the blowdown burn by burn gives 65.8 m/s (H2b). Chapter 12 shows that the mass-averaged specific impulse over the blowdown is 204.6 s, below the 208 s arithmetic mean, which accounts for the 1.1 m/s difference. The blowdown figure is the honest capability and the one `prop.yaml` quotes as conservative.

A third correction is easy to miss. Real systems cannot use all of their propellant: some is trapped in lines, valves and the tank outlet, some is lost to loading uncertainty, and some is held back by design. EOSAT-1 holds some back explicitly: the arm interlock `prop_min_g` refuses to arm with less than 5 g on board (Chapter 9, Table 9.5). Those 5 g are unusable and should not appear in the capability.

**Worked example 10.1 — EOSAT-1's capability with the unusable-propellant floor.**

*Inputs.* Dry mass 12.0 kg, propellant 0.400 kg, tank 560 cm³, 22.0 bar at BOL, isothermal blowdown, $F \propto P$, $I_{sp}$ linear in $P$ from 220 s to 196 s, interlock floor 5 g (`prop.yaml`).

*Method.* Integrate $d(\Delta v) = I_{sp}(P)\, g_0\, dm / m$ from 0.400 kg down to 0 kg and down to 0.005 kg.

*Result.* To zero propellant the blowdown capability is 65.79 m/s; to the 5 g floor it is 64.99 m/s. The floor costs 0.80 m/s.

*Sanity check.* The last 5 g are burnt at about 196 s on a 12.0 kg spacecraft: $196 \times 9.80665 \times \ln(12.005/12.000) = 0.80$ m/s.

*[Source: `analysis/ch10_budget.py`]*

`prop.yaml` quotes the blowdown capability without the floor. Section 10.6 shows what the floor does to the margin, and §10.5.3 records it as finding S5-DR-08.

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

The example shows the price of ground-track control: the Δv is the same as for altitude control, but the operations load is five to eight times higher. For a small mission with one thruster, a 20-minute preheat per burn and burns that need daylight and ground contact, 74 burns in two years is a real cost.

---

## 10.4 Station-keeping strategies: deadbands, burn frequency and operations load

EOSAT-1's mission needs altitude maintenance for a constant imaging geometry and predictable passes; it has no ground-track requirement. The simplest strategy is an altitude deadband: let the orbit decay through a band of ±$h$ about 513 km, then raise it back to the top of the band with a Hohmann pair, two tangential burns half an orbit apart, which also keeps the eccentricity small.

**Worked example 10.3 — An altitude deadband of ±1 km at 513 km.**

*Inputs.* Decay rate 37.5 m/day at design density, $B$ = 77.9 kg/m² (section 10.2); $v$ = 7605.4 m/s; BOL thrust 0.33 N, wet mass 12.40 kg.

*Method.* The decay rate is taken as constant inside the band (the density changes by 3.2 % over 2 km at Chapter 5's 63.8 km scale height, which is ignored); the cycle time is the band width over the decay rate; each correction raises $a$ by the band width with $\Delta v = v\,\Delta a/(2a)$, split equally into two burns.

*Result.* A ±1 km band gives a 53.3-day cycle and a correction of 1.10 m/s (two burns of 0.552 m/s, each 20.7 s long at BOL). Two years need 13.7 corrections, 15.11 m/s in total. A ±0.5 km band halves the correction to 0.552 m/s and doubles the count to 27.4. At 1.5 times the design density the ±1 km cycle shortens to 35.6 days.

*Sanity check.* 13.7 × 1.10 m/s = 15.11 m/s, equal to the drag line.

*[Source: `analysis/ch10_deadband.py`]*

![Figure 10.3](figures/out/fig_s5_10_3_deadband.png)

**Figure 10.3** — EOSAT-1 mean altitude under ±1 km deadband control over two years, at the design density and at 1.5 times the design density.

*[Source: `figures/scripts/fig_s5_10_3_deadband.py`, data from `analysis/ch10_deadband.py`]*

Choosing the band is a trade between operations load and orbit stability, and Table 10.1 sets it out for EOSAT-1. Each correction costs two `orbit_manoeuvre` activities of 2100 s each, two passes for upload and post-burn checks, 8.0 W h of catalyst-bed preheat, and a post-burn orbit determination; it also blocks imaging for the activity duration (the activity conflicts with imaging passes in `activity_types.yaml`). Wider bands cost less in operations but let the altitude, and with it the ground sample distance of the imager and the pass timing, vary more; a ±1 km band changes the imager's slant range by ±0.2 %, below anything P1, *Optical Payloads*, would notice. The ±1 km band is the recommended baseline.

**Table 10.1** — Altitude deadband options for EOSAT-1 at design density over the two-year active phase.

| Band | Cycle (days) | Correction (m/s) | Corrections in 2 years | Burns in 2 years | Total Δv (m/s) |
|---|---|---|---|---|---|
| ±0.25 km | 13.3 | 0.276 | 54.8 | 110 | 15.11 |
| ±0.5 km | 26.7 | 0.552 | 27.4 | 55 | 15.11 |
| ±1 km | 53.3 | 1.10 | 13.7 | 27 | 15.11 |

*[Source: `analysis/ch10_deadband.py`, `analysis/ch10_problems.py`]*

Propulsive station-keeping has alternatives. Planet Labs phased the CubeSats of its constellation without propulsion, by changing their drag area through attitude (differential drag), and determined their orbits without GPS [FOSTER-2015]; Problem 10.7 shows the scale of the effect for two EOSAT-1-like spacecraft. A mission can also accept a decaying orbit and plan its imaging around it, which removes the drag line from the budget (option E of section 10.5 uses this). Finally, closed-loop autonomous orbit control on board, which `prop.yaml` lists as out of scope for the simulator, removes the ground from the loop and allows tight deadbands at low operations cost; it moves the cost into flight software (S7, *Flight Software*) and its verification.

---

## 10.5 Sensitivity, and what to do when the budget does not close

### 10.5.1 Break-even values

The drag line is the only large line whose input is uncertain by a factor of several. Writing the drag make-up as $k$ times the design value, where $k$ multiplies the density and divides the ballistic coefficient,

$$k = \frac{\rho}{\rho_{design}} \cdot \frac{77.9\ \mathrm{kg/m^2}}{B},$$

the required total is $(2 \times 7.557\,k + 6.1 + 34.32) \times 1.155$ m/s, and the budget closes as long as this stays below the capability. Solving for $k$ gives the break-even drag rate:

**Table 10.2** — Break-even drag for EOSAT-1's two-year budget, all other lines held.

| Capability used | Capability (m/s) | Largest drag make-up (m/s per year) | Largest $k$ | Smallest $B$ at design density (kg/m²) |
|---|---|---|---|---|
| Mean Isp | 66.88 | 8.74 | 1.157 | 67.3 |
| Blowdown | 65.79 | 8.27 | 1.094 | 71.2 |
| Blowdown with 5 g floor | 64.99 | 7.92 | 1.048 | 74.3 |

*[Source: `analysis/ch10_sensitivity.py`]*

The margin is thin. On the conservative capability the budget tolerates drag 4.8 % above the design case. At 1.5 times the design density the requirement becomes 72.87 m/s and the margin −6.0 m/s (mean Isp) or −7.1 m/s (blowdown). The configuration recognises this: `prop.yaml` notes that drag above the design case erodes the margin first, and sets the operational policy of keeping `prop.dv_remaining` (0x0B0C) at or above 38 m/s from mid-mission, which is the disposal burn plus 10 % (37.75 m/s, rounded up). In a high-activity year the mission would let the altitude sag and protect the disposal reserve.

![Figure 10.2](figures/out/fig_s5_10_2_sensitivity.png)

**Figure 10.2** — Margin of EOSAT-1's budget against the drag scale factor $k$, for the three capability definitions. Vertical lines mark the ballistic coefficients discussed in section 10.5.2 and the 1.5 times design density case.

*[Source: `figures/scripts/fig_s5_10_2_sensitivity.py`, data from `analysis/ch10_budget.py` and `analysis/ch10_sensitivity.py`]*

### 10.5.2 Design-review finding S5-DR-04: the drag area

The configured ballistic coefficient of 77.9 kg/m² implies, with the dry mass and $C_D$ = 2.2, a drag area of 0.070 m². EOSAT-1's bus measures 0.100 × 0.226 × 0.366 m (`geometry.yaml`), and in the nominal attitude its +X face, 0.226 × 0.366 m = 0.0827 m², faces the flow. The configured area is smaller than the bus's own front face. The two solar-array wings, four panels of 0.209 × 0.342 m with 0.286 m² in total, are on a single-axis drive about body Y, which in the nominal attitude is the orbit normal; tracking the Sun, the wing normal turns once per orbit relative to the velocity, and on average presents $2/\pi$ of the wing area to the flow. The orbit-mean projected area is then 0.265 m², and $B$ = 21.3 kg/m² on the wet mass (Chapter 5, §5.3.2, derives the area over the orbit and checks the $2/\pi$ by quadrature). The series baseline gives S5 ownership of the corrected value and its Δv consequence; this section is that consequence.

At $B$ = 21.3 kg/m² the drag make-up at design density is 27.6 m/s per year, 3.66 times the configured line. The budget's other inputs do not change. Natural lifetime changes as well: for circular orbit-averaged decay with a fixed density profile the decay rate is inversely proportional to $B$ (section 10.2), so lifetimes scale with $B$. Scaling `prop.yaml`'s 5.0 years (mean activity) and 14.2 years (solar minimum) from 513 km gives 1.37 and 3.88 years with Sun-tracking wings. Chapter 5's integration with the same density model gives 1.35 and 3.87 years, confirming the scaling. With mean solar activity and no drag make-up, EOSAT-1 would re-enter before the end of its two-year active phase.

Table 10.3 sets out the options a design review would consider. Totals include the 5 % margin and 10 % reserve; "drag maintained" means the ±1 km altitude deadband over the stated period.

**Table 10.3** — Options for finding S5-DR-04, at design density.

| Option | $B$ (kg/m²) | Drag make-up (m/s per year) | Disposal burn | Total required (m/s) | Margin, mean Isp (m/s) | Margin, blowdown (m/s) |
|---|---|---|---|---|---|---|
| A. As configured | 77.9 | 7.56 | 34.32 m/s | 64.14 | +2.7 | +1.6 |
| B. Geometry area, wings tracking, 2 years maintained | 21.3 | 27.65 | 34.32 m/s | 110.56 | −43.7 | −44.8 |
| C. As B, no disposal burn (passive decay after passivation) | 21.3 | 27.65 | none | 70.92 | −4.0 | −5.1 |
| D. Wings parked edge-on to the flow, body face only | 68.1 | 8.64 | 34.32 m/s | 66.64 | +0.2 | −0.9 |
| E. As B, 1 year maintained, then passive decay | 21.3 | 27.65 | none | 38.98 | +27.9 | +26.8 |

*[Source: `analysis/ch10_sensitivity.py`]*

Option A is the configuration as it stands, and it rests on an area the geometry contradicts. Option B is the configuration corrected and fails by more than 40 m/s. Option C drops the disposal burn because with the larger area the spacecraft decays passively fast enough: after passivation it tumbles, and a tumbling convex body presents a quarter of its surface area on average and a thin wing half its one-side area, which gives 0.214 m² and $B$ = 25.5 kg/m² on the dry mass. The lifetime scaling then gives 1.6 years at mean activity and 4.6 years at solar minimum, inside the five-year rule of Canada's licensing decision [ISED-SMSE-009-26] but with little margin, and only on the density scaling of `prop.yaml`; Chapter 15 tests it against NRLMSIS. Even without the disposal burn, two years of maintenance at the geometric area do not close. Option D parks the wings edge-on to the flow; the drive rotates the wings about the orbit normal, so the only edge-on position is with the wing normal radial (the drive's 90° position points the normal to +Z, zenith in the nominal attitude). The drag then comes from the body face alone and the budget closes on the mean-Isp capability by 0.2 m/s and fails on the blowdown capability by 0.9 m/s. A zenith-fixed wing collects about $1/\pi$ of the solar flux it would collect when tracking, against the tracking wing's sunlit fraction of 0.628 at the longest eclipse, so the generated power falls to about half; on the end-of-life worst-β figure of 45.1 W (O1 NUMBER_LOG) that is about 22.9 W against a nominal load of 22.9 W. This power estimate is indicative only; S3, *Spacecraft Power Systems*, owns the real figure. Option E keeps the geometric area, maintains altitude for one year and then lets the spacecraft decay, giving up the second year of the mission at 513 km.

None of the options keeps the present mission (two years at 513 km with a disposal burn) with the present propulsion module. The ways out are to change the mission (a shorter active phase, a higher orbit, or an accepted decay through the second year), to change the attitude policy (feathering the wings whenever the power budget allows, which S3 and S4 must analyse), or to change the propulsion (more propellant or higher specific impulse in the same volume; Chapters 13 and 14). The decision belongs to the author as system owner (PLAN.md open question 1); until it is taken this book keeps the configured $B$ = 77.9 kg/m² for every other calculation and flags the results that depend on it.

### 10.5.3 Finding S5-DR-08: unusable propellant in the capability

`prop.yaml`'s capability of 65.8 m/s (blowdown) counts every gram of the 0.400 kg load, while its own arm interlock refuses to burn the last 5 g. Taking the floor out of the capability reduces it to 65.0 m/s and the blowdown margin from 1.6 m/s to 0.84 m/s (section 10.6). The remedy costs nothing in hardware: carry the floor (and any trapped-propellant estimate from the module supplier) as an unusable-propellant line in the budget, or reduce the floor if the feed system qualification allows it.

**Table 10.4** — Design-review findings raised in this chapter.

| ID | Finding | Evidence | Options | Owner |
|---|---|---|---|---|
| S5-DR-04 | Configured drag area (0.070 m²) is below the bus ram face (0.0827 m²) and far below the orbit-mean area with Sun-tracking wings (0.265 m²); with the geometric area the two-year budget fails by 43.7 m/s (mean Isp) to 44.8 m/s (blowdown) | `analysis/ch10_sensitivity.py`; Chapter 5 §5.3.2 | Table 10.3: change mission duration or altitude, change attitude/array policy, change propulsion | Author (system), with S3, S4, D3, L2 |
| S5-DR-08 | Capability counts the 5 g below the arm-interlock floor | `analysis/ch10_budget.py` | Add an unusable-propellant line; or justify a lower floor | Propulsion (S5), with S7 for the interlock |

---

## 10.6 EOSAT-1's budget, line by line

Table 10.5 reproduces the budget of `prop.yaml` from its inputs, with each line's basis.

**Table 10.5** — EOSAT-1 Δv budget, two-year active phase plus disposal, configured $B$ = 77.9 kg/m².

| Line | Δv (m/s) | Basis |
|---|---|---|
| Drag make-up, 2 years | 15.11 | $\rho v^2/(2B)$ × 2 years; $\rho = 6.45 \times 10^{-13}$ kg/m³, $B$ = 77.9 kg/m² (section 10.2) |
| SMA and LTAN biasing | 3.0 | allocation; buys a 5.44 km bias, 4.0 min/yr of LTAN rate (section 10.3) |
| Collision avoidance, 6 events | 0.6 | allocation; 100 mm/s per event, 1.7 times a 29.4 mm/s burn plus its return (Chapter 11) |
| Commissioning and calibration | 1.0 | allocation; one 0.85 m/s calibration burn plus trims (Chapter 9) |
| Eccentricity control | 1.5 | allocation; corrects $3.9 \times 10^{-4}$ of eccentricity (Chapter 9) |
| End-of-life disposal, 513 → 390 km perigee | 34.32 | vis-viva, NUMBERS H4a; six burns of 5.72 m/s |
| Deterministic subtotal | 55.53 | |
| Margin, 5 % of subtotal | 2.78 | `prop.yaml` margin policy |
| Reserve, 10 % of the sum | 5.83 | `prop.yaml` operations and dispersion reserve |
| **Total required** | **64.14** | |
| Capability, mean Isp | 66.88 | rocket equation, 208 s |
| Capability, blowdown | 65.79 | integrated |
| Capability, blowdown, 5 g floor | 64.99 | Worked example 10.1 |
| Margin (mean / blowdown / floor) | +2.74 / +1.64 / +0.84 | +4.3 % / +2.6 % / +1.3 % of the requirement |

*[Source: `analysis/ch10_budget.py`; lines from `subsystems/prop.yaml`]*

The figures reproduce `prop.yaml` to its quoted precision. The configuration's margins of +2.8 m/s (+4.4 %) and +1.7 m/s (+2.6 %) come from rounding the lines before subtracting; unrounded, they are +2.74 m/s (+4.3 %) and +1.64 m/s (+2.6 %).

![Figure 10.1](figures/out/fig_s5_10_1_waterfall.png)

**Figure 10.1** — EOSAT-1 Δv budget waterfall against the three capability definitions.

*[Source: `figures/scripts/fig_s5_10_1_waterfall.py`, data from `analysis/ch10_budget.py`]*

Closing the Δv budget is the first test. The second is that the propellant must also last when the burns are flown in mission order, because a blowdown system's specific impulse is lower at the end, when the disposal burn happens. The propellant check flies the active-phase lines with their share of margin and reserve first (21.21 m/s × 1.155 = 24.50 m/s), then the disposal.

**Worked example 10.4 — Propellant check in mission order.**

*Inputs.* As Worked example 10.1; active-phase Δv 24.50 m/s including margins; disposal 34.32 m/s; disposal share of margins 5.32 m/s.

*Method.* Burn the blowdown model forward: active phase, then the six disposal burns, then the disposal share of margins.

*Result.* The active phase uses 0.145 kg and leaves the tank at 14.74 bar. The disposal uses 0.211 kg, leaving 0.0434 kg at 9.95 bar. After the disposal's share of the margins, 0.0103 kg remains. Subtracting the 5 g interlock floor leaves 5.3 g of usable propellant at the end of a mission flown exactly to budget.

*Sanity check.* `prop.yaml` quotes 0.145 kg, 14.7 bar, 0.211 kg, 0.044 kg and 0.011 kg; all are reproduced. The 0.400 kg load occupies 323 cm³ of the 560 cm³ tank, leaving 237 cm³ of ullage at 22 bar, as the configuration states.

*[Source: `analysis/ch10_budget.py`]*

The policy of keeping 38 m/s for disposal can be read against these figures. Of the 65.8 m/s blowdown capability, 27.8 m/s is available for the active phase if 38 m/s is held back; the plan uses 24.5 m/s, which leaves 3.3 m/s for the unexpected (Problem 10.5).

---

## Verification note

The budget is verified by analysis: each line is recomputed from its inputs and the roll-up reproduced (Table 10.5), and the capability is computed by two routes, the mean-Isp rocket equation and the integrated blowdown, which bracket the result for the reason Chapter 12 explains. The deadband results are checked by the identity that the total of the corrections equals the drag line, and the ground-track parabola by direct evaluation. The future `tools/deltav` will carry these calculations with the `prop.yaml` budget as its first validation case (Appendix C). In flight, the budget is verified continuously: every burn's achieved Δv (from post-burn orbit determination) and its propellant use (from tank pressure and temperature, `prop.propellant_mass` 0x0B02) are booked against the lines, and the remaining capability (`prop.dv_remaining` 0x0B0C) is compared with what the remaining lines need. Finding S5-DR-04 is a review item: its resolution needs the author's decision and, whichever option is chosen, an updated `prop.yaml` budget and S3/S4 analyses of the attitude and array policy.

## Summary

A Δv budget has deterministic lines, a margin for model immaturity and a reserve for operations; EOSAT-1 applies 5 % and then 10 %, a factor of 1.155. Its capability is 66.9 m/s at mean specific impulse, 65.8 m/s integrated over the blowdown and 65.0 m/s once the 5 g interlock floor is taken out. Drag make-up equals the drag acceleration integrated over time, 7.56 m/s per year at the design density and configured ballistic coefficient; the deadband strategy changes the burn count and the operations load but not the total. A ±1 km altitude band needs a 1.10 m/s correction every 53 days; a ±2 km ground-track band would need 74 corrections in two years for the same Δv. The budget closes at 64.1 m/s with margins of 2.7, 1.6 or 0.8 m/s depending on the capability definition, and tolerates drag at most 5 % to 16 % above the design case. With the projected area that EOSAT-1's own geometry gives, drag make-up rises to 27.6 m/s per year and no option keeps the present mission with the present module; finding S5-DR-04 sets out the choices.

## Problems

**10.1** *A 3U with cold gas.* A 4.0 kg 3U carries a VACCO MiPS with 250 N s of total impulse at 40 s [VACCO-MIPS]. Its budget lines are collision avoidance 1.0 m/s, commissioning 0.5 m/s and drag make-up 5.0 m/s, with EOSAT-1's margin policy. Compute the propellant mass, the capability, the requirement and the margin. What does the propellant mass tell you about the volume the module occupies?

**10.2** *Margin application.* A deterministic subtotal of 40 m/s receives a 5 % margin and then a 10 % reserve. Compare with a single 15 % margin on the subtotal.

**10.3** *Drag across a solar cycle.* Over three years the density at 513 km averages 0.5, 1.0 and 2.0 times EOSAT-1's design value. Compute the drag make-up with the configured $B$.

**10.4** *Deadband sizing.* Compute the cycle, correction size and number of corrections in two years for a ±0.25 km altitude band at design density.

**10.5** *The 38 m/s policy.* With the blowdown capability, how much Δv is available for the active phase if 38 m/s is reserved for disposal? Compare with the active-phase lines including margins.

**10.6** *Trading propellant for lifetime.* If drag make-up stopped after the first year and the saved Δv (with its margins) were added to the disposal, what would the new disposal Δv be and how low could the perigee go?

**10.7** *Differential drag.* Two EOSAT-1 spacecraft fly together at 513 km; one tracks the Sun with its wings ($B$ = 21.3 kg/m²), the other parks them edge-on ($B$ = 68.1 kg/m²). At design density, compute the difference of their decay rates and the time to build up 100 km of along-track separation, using $s = \tfrac{3}{4} n\, \Delta\dot a\, t^2$.

**10.8** *A 12U at 450 km.* A 24 kg 12U with a mean drag area of 0.30 m² and $C_D$ = 2.2 flies at 450 km, where `prop.yaml`'s retired design density was $1.8 \times 10^{-12}$ kg/m³. Compute its ballistic coefficient, drag make-up per year, and the three-year drag line with EOSAT-1's margin policy.

## Answers

**10.1** Propellant 0.637 kg; capability 68.1 m/s; requirement 7.51 m/s; margin 60.6 m/s. At about 1.2 g/cm³ the R134a alone occupies more than half a litre, so the module takes a large share of a 3U; the generous Δv margin comes at a volume cost (Chapter 12, Problem 10.4).

**10.2** 46.20 m/s against 46.00 m/s; the sequential roll-up is 0.2 m/s larger.

**10.3** 26.4 m/s.

**10.4** Cycle 13.3 days; correction 0.276 m/s; 54.8 corrections.

**10.5** 27.8 m/s available; 24.5 m/s planned.

**10.6** 8.73 m/s saved; disposal 43.05 m/s; perigee 359 km.

**10.7** Difference 94.3 m/day; 100 km in 3.85 days.

**10.8** $B$ = 36.4 kg/m²; 45.6 m/s per year; 158 m/s over three years with margins.

*[Source: `analysis/ch10_problems.py`]*

## References

- [ECSS-E-35] ECSS, *Space engineering — Propulsion general requirements*, ECSS-E-ST-35C Rev.1, 6 March 2009.
- [FOSTER-2015] Foster, C., Hallam, H. and Mason, J., "Orbit Determination and Differential-drag Control of Planet Labs Cubesat Constellations", arXiv:1509.03270, 2015.
- [ISED-SMSE-009-26] ISED, *Decision on Changes to Licensing Requirements and Conditions of Licence for Space Debris Mitigation*, SMSE-009-26, April 2026.
- [S2-MISSION] ESA/Copernicus, *Sentinel-2 Mission* (SentiWiki).
- [VACCO-MIPS] VACCO Industries, *Standard Micro-Propulsion System (MiPS)*.
- EOSAT-1 configuration: `sim/configs/eosat1/subsystems/prop.yaml`, `geometry.yaml`, `planning/activity_types.yaml`; O1 `NUMBER_LOG.md`; series baseline `books/kit/EOSAT1_SERIES_BASELINE.md`.
