# Chapter 9 — Manoeuvre design

Part III of this book moves the spacecraft. Chapters 6 to 8 established where EOSAT-1 is and how well that is known; this chapter turns a required change of orbit into a burn that the spacecraft can fly. The work has two halves. The first is orbital mechanics: how much velocity change a given change of semi-major axis, eccentricity, inclination or node costs, and where on the orbit to apply it. The second is the engineering of a real thruster on a real spacecraft: a burn takes time, the thrust vector is never exactly where it should be, the propulsion module needs twenty minutes of preheat, and the attitude control system must turn the spacecraft round before it can slow down. EOSAT-1 makes the second half unusually visible. It has one 0.33 N thruster fixed along its +X axis, a blowdown tank whose thrust falls to 0.14 N as it empties, and a set of arm interlocks that refuse a burn in eclipse, at low battery charge or with the attitude error above 2°. Every number in the chapter is computed by the scripts `analysis/ch09_impulsive.py`, `analysis/ch09_finite_burn.py`, `analysis/ch09_execution_error.py` and `analysis/ch09_problems.py`, and recorded in `analysis/NUMBERS_ch09.md`. The planned `tools/deltav` package (TOOLS.md §2.3) does not exist yet, so the scripts carry their own implementations; the tool will absorb them.

## Learning outcomes

After working through this chapter you will be able to:

1. Compute the impulsive velocity change for in-plane changes of semi-major axis and eccentricity and for out-of-plane changes of inclination and right ascension of the ascending node.
2. Use the Gauss variational equations to decide where on the orbit, and in which direction, a burn should be applied.
3. Model a finite burn, estimate its loss against the impulsive ideal, and size burn duration, attitude and timing constraints.
4. Estimate the velocity change of a low-thrust transfer with Edelbaum's approximation.
5. Build an execution-error budget for a burn and plan the calibration that shrinks it.

---

## 9.1 Impulsive manoeuvres

An impulsive manoeuvre changes the velocity instantaneously and leaves the position unchanged. No real thruster does that, but when the burn lasts a small fraction of an orbit the approximation is excellent (section 9.3 quantifies "small"), and it turns manoeuvre design into algebra on the orbital elements. The two-body relations used here are the ones of D1, *Concurrent Spacecraft Design*, Chapter 7; a CC BY refresher is Weber's open text [WEBER-OM].

Throughout this chapter the reference orbit is EOSAT-1's circular orbit in the radius convention of `prop.yaml`, which places the spacecraft at $r = R_E + 513\ \mathrm{km} = 6891.137\ \mathrm{km}$ with $R_E = 6378.137$ km (Chapter 1, §1.4.1, explains why this differs from the TLE's Kepler semi-major axis of 6871.9 km). The circular speed and mean motion there are

$$v = \sqrt{\mu / r} = 7605.4\ \mathrm{m/s},$$

$$n = \sqrt{\mu / r^3} = 1.1037 \times 10^{-3}\ \mathrm{rad/s}.$$

Using the TLE's mean motion instead (period 5669.3 s, 94.49 min) changes these by 0.14 %, which is below the accuracy of every budget in this chapter.

### 9.1.1 Tangential burns: semi-major axis and eccentricity

The vis-viva equation $v^2 = \mu(2/r - 1/a)$ links speed, radius and semi-major axis. Differentiating at fixed $r$ gives

$$\Delta a = \frac{2 a^2 v}{\mu} \Delta v,$$

which for a circular orbit ($v^2 = \mu/a$) reduces to

$$\Delta a = \frac{2a}{v} \Delta v = \frac{2}{n} \Delta v.$$

At EOSAT-1's radius one metre per second of tangential velocity changes the semi-major axis by $2a/v = 1812$ m. The same burn also changes the eccentricity. A prograde burn on a circular orbit raises the opposite side of the orbit and leaves the burn point as the new perigee, with

$$\Delta e = \frac{2 \Delta v}{v}.$$

A single tangential burn of $\Delta v$ therefore raises the semi-major axis by $\Delta a$ and the apogee by $2\Delta a$. To change a circular orbit into another circular orbit the classical answer is the two-burn Hohmann transfer: the first burn raises apogee to the target radius, the second, half an orbit later, circularises. For small changes each burn is half the total and the total equals the single-burn value of the linear formula.

**Worked example 9.1 — Raising EOSAT-1's semi-major axis by 1 km.**

*Inputs.* $r = 6891.137$ km (`orbit.yaml` altitude_km 513 with $R_E$ from Appendix A); $\mu = 398\,600.4418\ \mathrm{km^3/s^2}$; wet mass 12.40 kg; BOL thrust 0.33 N; blowdown 22.0 to 9.33 bar with $F \propto P$ (`prop.yaml`).

*Method.* Linear Gauss form $\Delta v = v\,\Delta a/(2a)$; exact vis-viva Hohmann transfer between circular orbits 1 km apart; burn time $t = m\,\Delta v / F$ at constant thrust, checked by integrating the blowdown model of `prop.yaml` (the same model the simulator's `prop_basic` uses).

*Result.* The linear estimate is 0.5518 m/s. The exact Hohmann transfer needs 0.27589 m/s and 0.27588 m/s, a total of 0.5518 m/s, and a single tangential burn that gives $a = r + 1$ km (apogee raised by 2 km) needs 0.5517 m/s. At BOL thrust and wet mass the burn lasts 20.7 s at constant thrust and 20.8 s with the blowdown, which lets the thrust sag slightly as the tank pressure falls during the burn. Near the end of life, with 0.140 N and 12.0 kg, the same burn takes 47.3 s at constant thrust and 46.8 s in the blowdown model with 10 g of propellant left (the residual mass makes the difference).

*Sanity check.* The three routes agree to $2 \times 10^{-4}$ in relative terms, the size of the second-order terms the linear form drops. The burn time scales as $m/F$; $F$ falls by the pressure ratio 22.0/9.33 = 2.358 while $m$ falls from 12.40 to 12.00 kg, so the EOL burn should be 2.358 × 12.00/12.40 = 2.28 times longer, which is what the two constant-thrust times give (47.3/20.7).

*[Source: `analysis/ch09_impulsive.py`; `subsystems/prop.yaml`]*

The planner's default manoeuvre in `planning/activity_types.yaml` is a 0.85 m/s prograde burn. At BOL it lasts 32.2 s in the blowdown model and raises the semi-major axis by 1540 m. It is the burn used for commissioning and thruster calibration (section 9.5) and the one the simulator's tutorial scenarios fly.

### 9.1.2 Normal burns: inclination and node

A burn along the orbit normal rotates the orbit plane. For a near-circular orbit at argument of latitude $u$ (measured from the ascending node), a normal impulse $\Delta v_W$ changes the inclination and node by

$$\Delta i = \frac{\Delta v_W \cos u}{v},$$

$$\Delta \Omega = \frac{\Delta v_W \sin u}{v \sin i}.$$

A pure inclination change is cheapest at a node ($u = 0$ or $180°$), and a pure node change is cheapest at the most northerly or southerly point ($u = \pm 90°$). For a finite plane change the exact cost of rotating the velocity vector by $\Delta i$ without changing its magnitude is

$$\Delta v = 2 v \sin \left( \frac{\Delta i}{2} \right).$$

Plane changes are expensive because the whole orbital speed has to be rotated. One degree of inclination at 513 km costs 132.7 m/s, 1.98 times EOSAT-1's entire 66.9 m/s capability. In a Sun-synchronous orbit there is a second reason to care: the node drifts at a rate that depends on inclination, so an inclination error becomes a drift of the local time of the ascending node (LTAN), which is why Chapter 4 fixes EOSAT-1's inclination at 97.39° to the hundredth of a degree.

**Worked example 9.2 — What a 0.05° inclination change would cost.**

*Inputs.* $v = 7605.4$ m/s; $\Delta i = 0.05°$; capability 66.9 m/s at mean Isp 208 s (NUMBERS H2a); $i = 97.39°$ (`orbit.yaml`); Sun rate 0.98565 °/day.

*Method.* $\Delta v = 2v\sin(\Delta i/2)$; propellant from the rocket equation at mean Isp; the LTAN effect from the J₂ node rate $\dot\Omega = k \cos i$, whose derivative is $\partial \dot\Omega / \partial i = -\dot\Omega \tan i$.

*Result.* $\Delta v = 6.64$ m/s, 9.9 % of the 66.9 m/s capability, and 40.3 g of the 400 g propellant load. A 0.05° inclination error changes the node rate by 0.00663 °/day, which drifts LTAN by 9.7 minutes per year.

*Sanity check.* The small-angle form $v\,\Delta i$ gives 6.637 m/s, equal to the exact value to six figures, as it should for a 0.05° rotation. The LTAN figure is consistent with Chapter 4's statement that the retired 98.0° inclination drifted LTAN by about 2 hours per year: 0.61° of error at 9.69 min per 0.05° per year gives 118 minutes per year.

*[Source: `analysis/ch09_impulsive.py`]*

EOSAT-1 cannot make this burn in any case. Its thruster points along +X, which is the velocity direction in the nominal nadir attitude; a normal burn needs a 90° yaw, and the `prop.yaml` model lists plane changes as out of scope. The example shows why a small mission controls its inclination through the choice of orbit at launch, leaving its own propulsion for in-plane work.

### 9.1.3 Combined manoeuvres

When a plane change and a speed change are needed at the same point, doing them in one burn is cheaper than doing them separately. The velocity triangle gives

$$\Delta v = \sqrt{v_1^2 + v_2^2 - 2 v_1 v_2 \cos \Delta i},$$

where $v_1$ and $v_2$ are the speeds before and after. For the 1 km raise of Worked example 9.1 combined with the 0.05° plane change of Worked example 9.2 the combined burn costs 6.66 m/s against 7.19 m/s for the two separately. The saving is the reason launch vehicles and geostationary transfer orbits make plane changes at apogee, where the speed is lowest, and combine them with the circularisation burn.

---

## 9.2 Where to burn: the Gauss equations as a design tool

Chapter 3 derived the Gauss variational equations, which give the rates of change of the orbital elements under any perturbing acceleration resolved in the RSW frame (R radial, S along-track in the orbit plane, W along the orbit normal; Figure 9.1). For manoeuvre design they are read the other way round: given the element to change, they say which component of thrust to use and where. For a near-circular orbit, writing the eccentricity as a vector $(e_x, e_y) = (e\cos\omega, e\sin\omega)$ to avoid the undefined argument of perigee, the equations reduce to

$$\frac{da}{dt} = \frac{2}{n} a_S,$$

$$\frac{de_x}{dt} = \frac{1}{v} \left( a_R \sin u + 2 a_S \cos u \right),$$

$$\frac{de_y}{dt} = \frac{1}{v} \left( -a_R \cos u + 2 a_S \sin u \right),$$

$$\frac{di}{dt} = \frac{\cos u}{v} a_W,$$

$$\frac{d\Omega}{dt} = \frac{\sin u}{v \sin i} a_W.$$

Integrated over an impulse, the eccentricity equations say that a tangential burn at argument of latitude $u$ moves the eccentricity vector by $2\Delta v_S / v$ in the direction of $u$ (the burn point), while a radial burn moves it by $\Delta v_R / v$ in the perpendicular direction and leaves the semi-major axis alone. A tangential burn is twice as effective on eccentricity as a radial one and also changes $a$; a pair of equal and opposite tangential burns half an orbit apart changes $e$ by $4\Delta v / v$ and leaves $a$ unchanged.

![Figure 9.1](figures/out/fig_s5_09_1_burn_geometry.png)

**Figure 9.1** — Burn directions in the RSW frame and the elements each one changes. EOSAT-1's thruster acts along body +X, which is the S direction in the nominal nadir attitude; a retrograde burn needs a 180° yaw, and radial or normal burns need other attitudes that the simulator does not model.

*[Source: schematic, `figures/scripts/fig_s5_09_1_burn_geometry.py`]*

Table 9.1 collects the design rules for EOSAT-1's orbit. The sensitivities are per metre per second of velocity change.

**Table 9.1** — Where to burn for each element change, with EOSAT-1 sensitivities at $r = 6891.137$ km.

| Element | Best component | Best location | Sensitivity per 1 m/s | EOSAT-1 can fly it? |
|---|---|---|---|---|
| Semi-major axis $a$ | S (tangential) | anywhere | 1812 m | yes (prograde, or retrograde after a 180° yaw) |
| Eccentricity $e$ | S, in pairs half an orbit apart | at the new perigee (prograde) or apogee (retrograde) | $\Delta e = 2.63 \times 10^{-4}$ per burn | yes |
| Perigee radius (disposal) | S, retrograde | at the point that becomes apogee | 3.62 km lowering | yes |
| Inclination $i$ | W (normal) | at a node | $7.53 \times 10^{-3}$ ° | no (needs a 90° yaw) |
| Node $\Omega$ | W | at the northern or southern apex | $7.60 \times 10^{-3}$ ° | no |
| Along-track position | S, small, with time to drift | anywhere, one or more orbits ahead | 17.0 m per mm/s per orbit of lead (Ch 11) | yes |

*[Source: `analysis/ch09_impulsive.py` and the Gauss equations above; along-track figure from Chapter 11 ($3\Delta v\, T$ with $T$ = 5669.3 s)]*

The sensitivities in Table 9.1 are first-order and exact for impulses: 1812 m is $2a/v$; the eccentricity entry is $2/v$; the perigee entry is $4a/v$, because a retrograde tangential burn on a circular orbit lowers the semi-major axis by $2a\Delta v/v$ and raises the eccentricity by $2\Delta v/v$, so the radius at the far side drops by twice the change of $a$. The inclination entry is $1/v$ in degrees; the node entry divides by $\sin i = 0.9917$.

EOSAT-1's eccentricity budget line (1.5 m/s for eccentricity control in `prop.yaml`) uses these relations. A balanced pair of burns of $\Delta v$ each changes $e$ by $4\Delta v/v$, so the line's 1.5 m/s in total (two burns of 0.75 m/s) corrects an eccentricity change of $3.9 \times 10^{-4}$, more than three times the TLE's 0.00012.

---

## 9.3 Finite burns

### 9.3.1 Arc losses and the impulsive approximation

A real burn spreads its velocity change over an arc of orbit. In launch-vehicle work the corresponding inefficiency is called gravity loss; for a manoeuvre in orbit the loss comes from the thrust direction and the burn location drifting away from their ideal values during the arc. How large it is depends on how the thrust is pointed.

Consider a burn of duration $\Delta t$ centred on the reference point of a circular orbit, so that it sweeps an arc $\theta = n\,\Delta t$. If the attitude holds the thrust fixed in inertial space along the velocity at the mid-point (EOSAT-1's INERTIAL mode, which the arm interlock accepts), the thrust at angle $\alpha$ from the mid-point has a tangential component $\cos\alpha$ and a radial component $\sin\alpha$. The radial parts cancel in pairs about the mid-point, and the tangential part averages to

$$\eta_a = \frac{1}{\theta} \int_{-\theta/2}^{\theta/2} \cos \alpha \, d\alpha = \frac{\sin(\theta/2)}{\theta/2} \approx 1 - \frac{\theta^2}{24},$$

so the semi-major-axis change falls short of the impulsive value by the fraction $1 - \eta_a$. If instead the attitude follows the velocity vector (EOSAT-1's NOMINAL mode, in which +X stays along the velocity), every element of the burn is tangential and the change of $a$ is fully efficient: the semi-major-axis equation contains only $a_S$ and does not depend on $u$. The eccentricity equations do depend on $u$. Each element of a tracking burn moves the eccentricity vector by $2\,dv/v$ towards its own burn point, and adding these over the arc shortens the resultant by the same factor $\sin(\theta/2)/(\theta/2)$.

For a perigee-lowering burn, which is what EOSAT-1's disposal is (Chapter 15), both effects matter. A retrograde burn on a circular orbit lowers the far-side radius by $\Delta r_p = \Delta a - a\,\Delta e$. With a tracking attitude, $\Delta a$ is unaffected and the $\Delta e$ term is reduced by the sinc factor, so

$$\Delta r_p = -\frac{2 a \Delta v}{v} \left( 1 + \frac{\sin(\theta/2)}{\theta/2} \right),$$

and the fractional loss against the impulsive value (the bracket equal to 2) is $(1 - \eta_a)/2 \approx \theta^2 / 48$.

**Worked example 9.3 — Finite-burn loss for EOSAT-1, verified by integration.**

*Inputs.* BOL thrust 0.33 N, Isp 220 s, wet mass 12.40 kg (`prop.yaml`); the circular reference orbit of section 9.1.

*Method.* The closed forms above, and an independent Cowell integration of the two-body equations with thrust and mass flow ($\dot m = F/(I_{sp} g_0)$), using a DOP853 integrator at relative tolerance $10^{-12}$. The osculating semi-major axis and eccentricity vector after each burn are compared with an impulse of the same total $\Delta v$ applied at the burn mid-point. Two thrust laws are run: inertially fixed and velocity-tracking.

*Result.* Table 9.2 gives the losses for burn durations from 32 s to 30 minutes. The planner's 0.85 m/s burn, 32.2 s long, sweeps 2.04° of orbit; its semi-major-axis loss with inertially fixed thrust is 0.0053 % in the integration and 0.0053 % in closed form. `prop.yaml` quotes 0.005 % for a 32 s burn, which matches the inertially fixed case. With velocity tracking the integrated loss in $a$ is $1.2 \times 10^{-6}$ %, numerically zero.

*Sanity check.* The closed form and the integration agree within 0.03 % of the loss itself at 32 s, 0.4 % at 480 s and 1.1 % at 1800 s, where the burn sweeps 114° and the mass flow (and the radial thrust component acting on an orbit that is no longer circular) start to matter. The leading-order term $\theta^2/24$ is within 0.1 % of the exact sinc result up to 120 s.

*[Source: `analysis/ch09_finite_burn.py`]*

**Table 9.2** — Finite-burn losses at BOL thrust (0.33 N) on EOSAT-1's orbit. "Inertial" holds the thrust fixed along the mid-point velocity; "tracking" keeps it along the instantaneous velocity.

| Burn duration (s) | Arc (deg) | $\Delta v$ (m/s) | Loss in $a$, inertial, integrated (%) | Loss in $a$, inertial, closed form (%) | Loss in $a$, tracking, integrated (%) |
|---|---|---|---|---|---|
| 32.2 | 2.04 | 0.857 | 0.0053 | 0.0053 | 0.0000012 |
| 120 | 7.59 | 3.20 | 0.0731 | 0.0731 | 0.000061 |
| 300 | 18.97 | 8.00 | 0.457 | 0.456 | 0.00096 |
| 480 | 30.35 | 12.81 | 1.170 | 1.165 | 0.0039 |
| 900 | 56.91 | 24.09 | 4.09 | 4.06 | 0.025 |
| 1800 | 113.82 | 48.44 | 15.8 | 15.7 | 0.18 |

*[Source: `analysis/ch09_finite_burn.py`]*

![Figure 9.2](figures/out/fig_s5_09_2_finite_burn.png)

**Figure 9.2** — Finite-burn loss against burn arc. The blue line is the semi-major-axis loss for inertially fixed thrust, the orange line the perigee-lowering loss for velocity-tracking thrust; markers are the numerical integrations.

*[Source: `figures/scripts/fig_s5_09_2_finite_burn.py`, data from `analysis/ch09_finite_burn.py`]*

The practical rule for EOSAT-1 follows from the table. Routine burns of up to about 1 m/s last tens of seconds, sweep a few degrees and can be treated as impulses whatever the attitude. The simulator relies on this: it integrates each burn at sub-steps of at most 1 s but applies the result to the SGP4 orbit as a single impulse at the burn mid-point (`prop.yaml`, burn convention; Chapter 8 describes the TLE re-fit that follows). Disposal burns are a different matter, because they are long.

### 9.3.2 The disposal burns as finite burns

`prop.yaml` sizes the end-of-life disposal as a lowering of perigee from 513 km to 390 km, a velocity change of 34.32 m/s (NUMBERS H4a, reproduced by `analysis/ch09_impulsive.py`; the small-burn formula $v\,\Delta r/(4a)$ gives 33.94 m/s, 1.1 % low, as expected for a linearisation over 123 km). The flight software caps a single commanded burn at 20 m/s, so the disposal is flown as six burns of 5.72 m/s, each at the same orbital position, which becomes the apogee of the disposal orbit.

Table 9.3 lists the six burns as the blowdown model predicts them, starting from the propellant left after the active phase (0.145 kg used, `prop.yaml` propellant check, reproduced in Chapter 10).

**Table 9.3** — EOSAT-1's six disposal burns of 5.72 m/s in the blowdown model, in mission order.

| Burn | Tank pressure at start (bar) | Thrust at start (N) | Isp at start (s) | Duration (s) | Propellant before / after (kg) |
|---|---|---|---|---|---|
| 1 | 14.74 | 0.221 | 206.2 | 329.1 | 0.2550 / 0.2202 |
| 2 | 13.66 | 0.205 | 204.2 | 353.2 | 0.2202 / 0.1852 |
| 3 | 12.72 | 0.191 | 202.4 | 377.4 | 0.1852 / 0.1500 |
| 4 | 11.90 | 0.178 | 200.9 | 401.5 | 0.1500 / 0.1146 |
| 5 | 11.17 | 0.168 | 199.5 | 425.5 | 0.1146 / 0.0792 |
| 6 | 10.53 | 0.158 | 198.3 | 449.5 | 0.0792 / 0.0436 |

*[Source: `analysis/ch09_finite_burn.py`, blowdown model of `prop.yaml`]*

The durations, 329 s to 450 s, agree with the 320–480 s that `prop.yaml` quotes, and the 0.0436 kg left after the sixth burn reproduces its 0.044 kg. The burn lengths have consequences for the procedure, the budget and the timing.

First, every burn is longer than the 300 s default of the on-board abort threshold `abort.t_burn_max_s`, so the disposal procedure must raise it with `PROP_SET_LIMITS` before the first burn, as the `prop.yaml` notes record. A procedure that forgets this step aborts every disposal burn at 300 s, and each abort still changes the orbit, so post-burn orbit determination is needed even then.

Second, the longest burn sweeps 28.4° of orbit. Flown with a tracking attitude after the 180° yaw, its perigee-lowering loss is 0.51 % by the closed form and 0.51 % by integration: equivalent to about 0.03 m/s per burn and 0.18 m/s over all six. That is small against the budget's margins (Chapter 10) but not negligible against the 1.6 m/s blowdown margin, so a careful budget carries it.

Third, the six burns cannot all be flown on one orbit; with preheat, yaw, burn, cool-down and post-burn orbit determination they are spread over days. Once the first burn has made the orbit eccentric, J₂ turns the line of apsides. For the final 513 × 390 km orbit ($a$ = 6829.6 km, $e$ = 0.0090) the apsidal rate is

$$\dot\omega = \frac{3}{4} n J_2 \left( \frac{R_E}{p} \right)^2 \left( 5 \cos^2 i - 1 \right) = -3.60\ \mathrm{°/day},$$

so the apogee moves backwards by 3.6° of argument of latitude per day. Each burn is therefore timed to the current apogee from the latest orbit solution; a burn repeated at a fixed interval after the first would drift off the apsis. After the first burn the eccentricity is only 0.0015, and the apogee is poorly defined to an orbit-determination solution with metre-level noise; the second burn's placement is the one that needs most care.

*[Source: `analysis/ch09_impulsive.py`, `analysis/ch09_finite_burn.py`]*

### 9.3.3 Attitude during the burn

The thrust vector passes 5 mm from the centre of mass (`prop.yaml` thrust_offset_mm), which at BOL thrust is a disturbance torque of 1.65 mN m about an axis perpendicular to +X. The reaction wheels absorb it, and S4, *Attitude Determination and Control*, sizes the momentum this adds over a 450 s disposal burn. The attitude controller's residual error is the second contribution to thrust-direction error after the mechanical misalignment of section 9.5, and the on-board abort threshold of 2.0° bounds it: a burn that reaches 2° of attitude error stops. Inside that bound the worst case is a burn flown at 1.99° off: it puts 3.5 % of its velocity change out of plane and loses 0.061 % of the in-plane component. On a 5.72 m/s disposal burn the out-of-plane part is up to 0.200 m/s, which tilts the orbit by at most 0.0015°, and the in-plane loss is 3.5 mm/s.

---

## 9.4 Low-thrust manoeuvres and Edelbaum's approximation

Electric propulsion delivers millinewtons or less, so a transfer takes weeks of nearly continuous thrust and the impulsive model fails completely. For the commonest case, a transfer between circular orbits, the spacecraft spirals slowly, staying nearly circular at every instant. The orbital energy of a circular orbit is $\mathcal{E} = -v^2/2$, and tangential thrust adds energy at the rate $F v / m$; equating $d\mathcal{E}/dt = -v\,dv/dt$ to $F v / m$ shows that the circular speed falls by exactly the velocity increment delivered. The total velocity change of a slow coplanar spiral is therefore

$$\Delta v = \left| v_1 - v_2 \right|,$$

the difference of the two circular speeds. For small radius changes this equals the Hohmann total, but for large ones it is higher, because the low-thrust spacecraft does work against gravity all the way out and has no coast arcs.

Edelbaum extended the result to transfers that also change inclination, with thrust kept at constant magnitude and its out-of-plane angle switched sign at the nodes [EDELBAUM-1961, further reading]. His approximation for circular orbits is

$$\Delta v = \sqrt{v_1^2 + v_2^2 - 2 v_1 v_2 \cos\left( \frac{\pi}{2} \Delta i \right)},$$

which reduces to $|v_1 - v_2|$ when $\Delta i = 0$, and to $(\pi/2) v \Delta i$ for a pure plane change at constant radius. The factor $\pi/2$ against the impulsive $v\Delta i$ is the price of spreading the plane change over the whole orbit; the impulsive manoeuvre concentrates it at the nodes. MIT's open course on space propulsion treats the derivation in its low-thrust lecture [MIT-16.522]; its licence is non-commercial, so this book points to it without adapting it.

A what-if makes the scale concrete. Suppose EOSAT-1 carried an indium FEEP thruster of the ENPULSION NANO R3 class (350 µN at a specific impulse of 2500 s, 30–50 W [ENPULSION-NANO]) and had to lower itself from 513 km to a circular 390 km orbit at the end of its mission. Edelbaum's coplanar result gives 68.8 m/s, about twice the 34.32 m/s chemical perigee-lowering burn (which only lowers one side of the orbit and lets drag do the rest). At 350 µN continuous thrust on 12.4 kg the spiral takes 28.2 days and uses 34.7 g of propellant, against 211 g of LMP-103S for the chemical disposal. Adding a 0.05° plane change raises the low-thrust figure to 69.6 m/s; the plane change alone would cost 10.4 m/s, against 6.64 m/s impulsively. The figures assume continuous thrust: EOSAT-1's orbit-average power margin at worst β is 22.2 W at end of life in the nominal profile (O1 NUMBER_LOG), less than the thruster's 30 W minimum, so in practice a FEEP unit on this bus would thrust in sunlit arcs only and the transfer would take at least twice as long. Chapter 14 returns to electric propulsion as a design trade.

*[Source: `analysis/ch09_impulsive.py`; [ENPULSION-NANO] for thrust, Isp and power]*

---

## 9.5 Execution errors and calibration

A burn never delivers exactly the commanded velocity change in exactly the commanded direction. The flight dynamics team needs an error budget for two reasons: to know how far the achieved orbit may be from the target (and so how soon a trim burn will be needed), and to set realistic covariance on the predicted post-burn orbit that goes to the screening service (Chapter 11). The error sources group into magnitude, direction and timing.

**Magnitude.** Thrust and specific impulse differ from their nominal values because of manufacturing scatter, catalyst-bed temperature, tank pressure knowledge and valve response. EOSAT-1's flight software ends a burn on accumulated velocity change (the "dv cut-off" mode of `PROP_SET_BURN` in the planner's command sequence), so the magnitude error depends on how the on-board estimate of thrust is calibrated. If the thrust model were uncalibrated and wrong by 5 % [ASSUMPTION: representative pre-flight uncertainty], the 0.85 m/s planner burn would be in error by 42.5 mm/s, which is 77 m of semi-major axis.

**Direction.** The thrust axis is misaligned from the body +X axis by mechanical and thermal tolerances; this volume takes 0.5° (3σ) as EOSAT-1's thrust-vector misalignment [EXTENSION X4], in addition to the 5 mm offset of `prop.yaml`. The attitude controller's error during the burn adds to it, bounded by the 2° abort.

**Timing.** A burn executed early or late is applied at the wrong argument of latitude. For changes of $a$ timing does not matter; for eccentricity and perigee control it does, and for collision avoidance the lead time sets the along-track displacement (Chapter 11). EOSAT-1's on-board clock is disciplined by GPS (`obdh.yaml`), so timing errors come from the planning; the clock contributes little.

**Worked example 9.4 — Out-of-plane error of a disposal burn.**

*Inputs.* Disposal part $\Delta v$ = 5.72 m/s, six parts (`prop.yaml`); thrust-vector misalignment 0.5° (3σ) [EXTENSION X4]; $v$ = 7605.4 m/s.

*Method.* The normal component of each burn is $\Delta v \sin\delta$ for a misalignment angle $\delta$. The worst inclination change of one burn is the normal component divided by $v$ (burn at a node). For six burns the linear worst case adds the normal components; if the misalignment in each burn is an independent random draw, the root sum square (RSS) applies. A Monte Carlo run with 200 000 sets of six Gaussian misalignments (per-axis σ = 0.5°/3) checks the RSS.

*Result.* One part carries up to 49.9 mm/s out of plane (3σ), which changes the inclination by at most $3.8 \times 10^{-4}$ ° (3σ). Over six parts the linear worst case is 0.299 m/s and the RSS value 0.122 m/s; the Monte Carlo 99.73rd percentile is 0.122 m/s, confirming the RSS. The corresponding inclination error is $9.2 \times 10^{-4}$ ° (3σ, RSS). The in-plane magnitude loss from a 0.5° misalignment is a fraction $3.8 \times 10^{-5}$ of the burn, 1.3 mm/s over the whole disposal.

*Sanity check.* $\sin(0.5°) = 8.7 \times 10^{-3}$, so 5.72 m/s × 0.0087 ≈ 0.050 m/s per burn, as computed; the RSS of six equal terms is $\sqrt{6}$ = 2.45 times one term. In practice the misalignment is a fixed property of the hardware, so the six errors are correlated and the linear sum is the honest worst case until in-flight calibration measures the bias.

*[Source: `analysis/ch09_execution_error.py`]*

For a disposal burn none of this matters much: a thousandth of a degree of inclination changes nothing about the re-entry. For routine burns the out-of-plane error is equally harmless. What the example shows is the order of magnitude that a single-thruster spacecraft can expect, and why the post-burn orbit determination that follows every burn (NOM-013 in O1) is the real control loop.

**Calibration.** The commissioning line of the Δv budget (1.0 m/s in `prop.yaml`) pays for calibration burns. The method is to fly a burn of known command, determine the orbit before and after from GPS (Chapter 7), and compare the measured change of semi-major axis with the prediction. For the 0.85 m/s planner burn the predicted $\Delta a$ is 1540 m. If each orbit solution determines the mean semi-major axis to 5 m (1σ) [ASSUMPTION: to be replaced by Chapter 7's covariance analysis], the difference of two solutions is known to 7.1 m, and the thrust scale factor is calibrated to 0.46 % (1σ), equivalent to 3.9 mm/s on that burn. Repeating the calibration at several tank pressures maps the thrust and specific impulse against the blowdown curve, which matters because both fall by factors of 2.36 and 1.12 over life. Chapter 7 (§7.7.3) works the estimation side of the same problem.

**Impulse bit.** The smallest velocity change the thruster can deliver sets a floor on fine corrections and on collision-avoidance burns. With a minimum valve on-time of 0.10 s [EXTENSION X4], the impulse bit is 0.033 N s at BOL, 2.66 mm/s on 12.4 kg, and 0.0140 N s at the end of the blowdown, 1.17 mm/s on 12.0 kg. The Bradford ECAPS 1 N HPGP unit, the nearest catalogue LMP-103S thruster, specifies a minimum impulse bit of at most 70 mN s [ECAPS-1N]. The 29 mm/s collision-avoidance burn of Chapter 11 is therefore 11 impulse bits at BOL, resolved finely enough.

Table 9.4 collects EOSAT-1's execution-error budget for a routine burn.

**Table 9.4** — Execution-error budget for EOSAT-1's 0.85 m/s planner burn (1σ unless stated).

| Source | Basis | Effect on the burn | Effect on the orbit |
|---|---|---|---|
| Thrust scale factor, after calibration | 0.46 % from two OD solutions with 5 m σ on $a$ [ASSUMPTION] | 3.9 mm/s | 7.1 m in $a$ |
| Thrust scale factor, uncalibrated | 5 % [ASSUMPTION] | 42.5 mm/s | 77 m in $a$ |
| Misalignment | 0.5° (3σ) [EXTENSION X4], so 0.167° 1σ per axis | 2.47 mm/s normal, 2.47 mm/s radial | $1.9 \times 10^{-5}$ ° in $i$ (at a node); $3.3 \times 10^{-7}$ in $e$ |
| Attitude error | ≤ 2° (abort threshold, worst case) | ≤ 29.7 mm/s normal | ≤ $2.2 \times 10^{-4}$ ° in $i$ |
| Impulse bit | 0.10 s minimum on-time [EXTENSION X4] | quantisation 2.66 mm/s (BOL) | 4.8 m in $a$ |

*[Source: `analysis/ch09_execution_error.py`, `analysis/ch09_problems.py`]*

The attitude row is computed as $0.85\ \mathrm{m/s} \times \sin 2°$; it is the bound set by the abort threshold. In nominal pointing (0.020° in NOMINAL mode, `aocs.yaml`) the attitude contribution is negligible. Calibration is therefore what controls EOSAT-1's manoeuvre accuracy.

---

## 9.6 EOSAT-1's manoeuvre constraints

### 9.6.1 One thruster along +X and the 180° yaw

EOSAT-1 has one thruster, mounted on the −X face and thrusting along +X (`geometry.yaml` thrusters; `prop.yaml` thrust_axis). In the nominal nadir-pointing attitude +X is along the velocity, so every burn the spacecraft can fly without changing attitude is prograde: it raises the orbit. Drag make-up, semi-major-axis biasing and calibration are prograde and fly in NOMINAL mode. Lowering burns (disposal, and half of the eccentricity-control pairs) need the spacecraft turned so that +X points against the velocity, a 180° yaw about the nadir axis, which the configuration describes as a deliberate coupling between the propulsion and attitude systems. The arm interlock accepts NOMINAL, FINE_POINT and INERTIAL modes (modes 4, 5 and 9), and the INERTIAL mode with yaw hold is the one a retrograde burn uses. During the yaw the imager points away from its targets and the star trackers see a different sky, so the yaw is scheduled outside imaging and with S4's attention to star-tracker blinding.

Collision-avoidance burns can be either sign (Chapter 11), and Figure 11.4 shows that in some geometries the retrograde option is the one that works; the yaw then becomes part of the response time.

### 9.6.2 Preheat, daylight, charge and attitude interlocks

The propulsion model refuses to arm unless all of the interlocks in Table 9.5 hold. Each failure returns its own error code and sets a bit in `prop.arm_inhibit_mask` (0x0B15), so the operator can see which condition stopped the burn.

**Table 9.5** — EOSAT-1 arm interlocks (`prop.yaml` interlocks) and what each protects.

| Interlock | Value | Protects against |
|---|---|---|
| Catalyst-bed temperature | ≥ 180 °C (`tcs.temp_thruster`) | cold start of the catalyst bed, which degrades it and gives poor ignition |
| Tank pressure | 6–24 bar | firing outside the qualified feed-pressure range |
| Propellant remaining | ≥ 5 g | running the feed dry; the 5 g floor is unusable propellant (Chapter 10) |
| Attitude mode | NOMINAL, FINE_POINT or INERTIAL | firing while the attitude is uncontrolled or in a power-saving mode |
| Attitude error | ≤ 2.0° | thrust in the wrong direction |
| Battery state of charge | ≥ 45 % | catalyst-bed heater and valve power drawing the battery below a safe level |
| Spacecraft phase | ≥ NOMINAL (6) | burns during LEOP or safe mode |
| Eclipse | burns refused in eclipse (`allow_eclipse_burn: false`) | power and attitude-sensor limits in eclipse |

*[Source: `subsystems/prop.yaml`]*

The catalyst bed of an LMP-103S thruster must be preheated before firing. EOSAT-1's preheat is 12 W for about 20 minutes on the TCS thruster heater circuit; the ECAPS 1 N unit specifies a regulated preheat of 8–10 W [ECAPS-1N]. Preheat energy is 4.0 W h per burn, which S3, *Spacecraft Power Systems*, carries in its manoeuvre power profile. The daylight interlock applies to the moment of the burn itself, which is later than the activity start. EOSAT-1's eclipse lasts 33.2 to 35.2 minutes per orbit over the year (O1 NUMBER_LOG), so the sunlit arc is at least 59.3 minutes.

### 9.6.3 The planner's manoeuvre activity and the burn cards in O1

The simulator's planner models a burn as the `orbit_manoeuvre` activity of `planning/activity_types.yaml` (Figure 9.3). Its command sequence switches on the propulsion power line, commands NOMINAL mode, opens both latch valves, starts the 1200 s preheat (watched with four status requests, which also keep the transmitter's 300 s hold-down alive), waits for the bed to pass 180 °C, re-asserts the attitude mode, loads the burn, arms with the two-step code, executes, waits for the burn to end (complete or aborted), disarms, closes the valves and switches the heater off. The configuration records three defects found when this sequence was first flown against the simulator (no latch-valve opening, no attitude-mode command, an equality test on a temperature), each of which the interlock mask would have rejected; they are a useful lesson in how procedures and interlocks test each other.

![Figure 9.3](figures/out/fig_s5_09_3_timeline.png)

**Figure 9.3** — EOSAT-1 `orbit_manoeuvre` activity timeline. The burn starts 1230 s after the activity starts (`timing.lead_time_s`); daylight and ground contact are needed from that point. The 2100 s activity duration covers a catalyst-bed wait of up to 600 s.

*[Source: `figures/scripts/fig_s5_09_3_timeline.py`, data from `planning/activity_types.yaml`]*

The activity's timing ties it to the orbit geometry. The burn occurs 1230 s into the activity, so the planner checks daylight at that offset (`daylight_required_at_offset_s`). With a worst-case sunlit arc of 59.3 minutes, a 1230 s lead and a 32.2 s burn, the activity can start anywhere in a window of 38.3 minutes per orbit and still burn in sunlight. The activity also requires a ground contact, because the execution card (NOM-013) flies the burn over a station. In the operations volume, O1, *Spacecraft Mission Operations*, the planning card NOM-004 sizes and authorises the burn, NOM-013 executes it and NOM-014 flies the disposal; this chapter provides the engineering numbers those cards use.

---

## Verification note

The velocity changes of this chapter are verified by analysis with two independent routes for each: the linear Gauss forms against exact vis-viva, and the closed-form finite-burn losses against numerical integration with thrust and mass flow. An independent check by a second tool would run Worked examples 9.1 and 9.3 in GMAT [GMAT-SW] with a finite-burn model; Appendix C lists that as a validation case for the future `tools/orbitdyn`. In flight, each burn is verified by orbit determination before and after (NOM-013 step 6), which measures the achieved $\Delta a$ and calibrates the thrust model. On the ground, the burn sequence and its interlocks are verified by test on the simulator: the configuration notes show that the activity sequence was flown end to end against a real `SimulationEngine` and that its first version failed three interlocks. Thruster performance (thrust, specific impulse, impulse bit, misalignment) is verified by hot-fire test at acceptance, and the misalignment by measurement of the thruster axis at integration; Chapter 16 covers both.

## Summary

A tangential impulse of 1 m/s changes EOSAT-1's semi-major axis by 1812 m and its eccentricity by $2.6 \times 10^{-4}$; raising the orbit by 1 km costs 0.552 m/s and takes 21 s at BOL and 47 s at EOL. Plane changes cost the full orbital speed times the angle, 6.64 m/s for 0.05°, and EOSAT-1 neither needs nor can fly them. The Gauss equations say which thrust component changes which element and where; for EOSAT-1, with one thruster along +X, every manoeuvre is tangential, prograde in the nominal attitude and retrograde after a 180° yaw. Routine burns sweep a few degrees of orbit and behave as impulses (0.005 % loss for a 32 s burn with inertially fixed thrust, none with velocity tracking), while the six 329–450 s disposal burns lose about 0.5 % each and must be re-timed to an apogee that drifts by 3.6° per day. Low-thrust spirals cost the difference of circular speeds, twice the chemical perigee-lowering for EOSAT-1's disposal. Execution errors are dominated by thrust calibration; misalignment and attitude errors move the orbit plane by thousandths of a degree. Burns are constrained by a 20-minute preheat, daylight, ground contact and the arm interlocks of `prop.yaml`, which Chapter 10 turns into a budget and Chapter 11 into a response time.

## Problems

**9.1** *Tangential burn.* EOSAT-1 fires 0.20 m/s prograde at BOL. Compute the change of semi-major axis and the burn duration at 0.33 N and 12.40 kg.

**9.2** *Eccentricity correction.* An orbit determination shows EOSAT-1's eccentricity has grown to 0.0012. Design a pair of tangential burns that reduces it to 0.0002 without changing the semi-major axis, state where each is applied, and compute the total velocity change.

**9.3** *Plane change at the node.* Compute the velocity change for a 0.02° inclination change at a node. If the same normal impulse were applied at an argument of latitude of 45°, what inclination and node changes would result?

**9.4** *Edelbaum transfer.* A 12.0 kg 6U with a 350 µN, 2500 s FEEP thruster is released at 450 km and must climb to a circular 513 km orbit. Compute the velocity change, the continuous-thrust duration and the propellant mass.

**9.5** *Gravity loss for a long burn.* A burn of one hour is flown on EOSAT-1's orbit with the thrust held inertially fixed along the mid-point velocity. Compute the burn arc and the fractional loss in semi-major axis. What would the loss be with velocity tracking?

**9.6** *Misalignment error ellipse.* For the 0.85 m/s planner burn and a thrust-vector misalignment of 0.5° (3σ) modelled as independent Gaussian errors about two axes, compute the 1σ out-of-plane and radial velocity errors, the maximum 1σ inclination error and the 1σ eccentricity error from the radial component.

**9.7** *The 180° yaw and the 2° abort.* A 5.72 m/s retrograde disposal burn is flown with an attitude error just below the 2° abort threshold. Compute the largest out-of-plane velocity component, the largest inclination change and the in-plane loss.

**9.8** *Six disposal burns.* Using the blowdown model of `prop.yaml` and starting from 0.255 kg of propellant, compute the duration of each of the six 5.72 m/s burns, their total, and the propellant they use. Explain why each burn must be placed at the current apogee and compute the apsidal drift rate of the final disposal orbit.

**9.9** *Daylight-window scheduling.* With the `orbit_manoeuvre` lead time of 1230 s, a 32.2 s burn and the longest eclipse of the year, compute the length of the window per orbit in which the activity can start and still burn in sunlight.

## Answers

**9.1** $\Delta a$ = 362.4 m; burn 7.5 s.

**9.2** Two burns of 1.90 m/s each, half an orbit apart: a retrograde burn at the current perigee direction and a prograde burn at the current apogee direction, both reducing the eccentricity vector; total 3.80 m/s.

**9.3** 2.65 m/s. At $u$ = 45°: $\Delta i$ = 0.0141°, $\Delta\Omega$ = 0.0143°.

**9.4** 35.0 m/s; 13.9 days of continuous thrust; 17.1 g.

**9.5** Arc 228.6°; loss 54.3 % with inertially fixed thrust; essentially zero in $a$ with velocity tracking (the loss moves to the eccentricity vector).

**9.6** 2.47 mm/s out of plane and 2.47 mm/s radial (1σ); maximum 1σ $\Delta i = 1.86 \times 10^{-5}$ °; 1σ $\Delta e = 3.3 \times 10^{-7}$.

**9.7** 0.200 m/s; 0.0015°; 3.5 mm/s.

**9.8** Durations 329.1, 353.2, 377.4, 401.5, 425.5 and 449.5 s; total 2336 s; propellant 0.211 kg. Apsidal drift −3.60 °/day.

**9.9** Sunlit arc 59.3 min; start window 38.3 min per orbit.

*[Source: `analysis/ch09_problems.py`]*

## References

- [ECAPS-1N] Bradford ECAPS, *1N HPGP Thruster*, product page, checked 2026-12-01.
- [EDELBAUM-1961] Edelbaum, T. N., "Propulsion Requirements for Controllable Satellites", *ARS Journal* 31(8), 1079–1089, 1961, DOI 10.2514/8.5723 (closed; further reading only; see `SOURCES.md`).
- [ENPULSION-NANO] ENPULSION, *NANO R3 datasheet*, DAT-00007_1.00, 2026.
- [GMAT-SW] NASA, *General Mission Analysis Tool (GMAT)*, open-source software, repository nasa/GMAT.
- [MIT-16.522] Martinez-Sanchez, M. and Lozano, P., *16.522 Space Propulsion*, MIT OpenCourseWare, Spring 2015 (CC BY-NC-SA 4.0).
- [WEBER-OM] Weber, B., *Orbital Mechanics & Astrodynamics*, open textbook (CC BY 4.0).
- EOSAT-1 configuration: `sim/configs/eosat1/subsystems/prop.yaml`, `orbit.yaml`, `geometry.yaml`, `planning/activity_types.yaml`; O1 `NUMBER_LOG.md`.
