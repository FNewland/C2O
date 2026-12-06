# Chapter 9 — Manoeuvre design

Part III of this book moves the spacecraft. Chapters 6 to 8 established where EOSAT-1 is and how well that is known; this chapter turns a required change of orbit into a burn that the spacecraft can fly. The work has two halves. The first is orbital mechanics: how much velocity change a given change of semi-major axis, eccentricity, inclination or node costs, and where on the orbit to apply it. The second is the engineering of a real thruster on a real spacecraft: a burn takes time, the thrust vector is never exactly where it should be, the thruster needs a warm-up before it fires, and the attitude control system must turn the spacecraft round before it can slow down. EOSAT-1 makes the second half unusually visible. Since December 2026 it carries one iodine gridded-ion thruster of the NPT30-I2 class fixed along its +X axis, giving 0.80 mN at 60 W (`prop.yaml`), so a manoeuvre of a few metres per second is flown as dozens of 20-minute firing arcs, one per orbit, and each arc spreads its thrust over 76° of the orbit. A set of arm interlocks refuses an arc in eclipse, at low battery charge, with a cold iodine reservoir or with the attitude error above 2°. Until December 2026 the spacecraft carried a 0.33 N monopropellant thruster instead (Chapter 13, §13.6, explains why it changed); its burns lasted seconds to minutes, and the chapter keeps them as a worked comparison wherever the contrast teaches something. Every number in the chapter is computed by the scripts `analysis/ch09_impulsive.py`, `analysis/ch09_finite_burn.py`, `analysis/ch09_execution_error.py` and `analysis/ch09_problems.py`, and recorded in `analysis/NUMBERS_ch09.md`. The scripts carry their own implementations; `tools/dvbud` reproduces the arc-efficiency law (`finite_burn.perigee_lowering_loss_fraction`) and the electric-system budget of Chapter 10.

## Learning outcomes

After working through this chapter you will be able to:

1. Compute the impulsive velocity change for in-plane changes of semi-major axis and eccentricity and for out-of-plane changes of inclination and right ascension of the ascending node.
2. Use the Gauss variational equations to decide where on the orbit, and in which direction, a burn should be applied.
3. Model a finite burn or a low-thrust arc, compute its efficiency against the impulsive ideal, and size arc length, attitude and timing constraints.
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

*Inputs.* $r = 6891.137$ km (`orbit.yaml` altitude_km 513 with $R_E$ from Appendix A); $\mu = 398\,600.4418\ \mathrm{km^3/s^2}$; wet mass 12.378 kg (12.0 kg dry allocation plus 0.378 kg of iodine); thrust 0.80 mN in the thrust-locked N1 mode; one 20-minute arc per orbit (`prop.yaml`).

*Method.* Linear Gauss form $\Delta v = v\,\Delta a/(2a)$; exact vis-viva Hohmann transfer between circular orbits 1 km apart; firing time $t = m\,\Delta v / F$ at constant thrust. Because the thruster holds its thrust and specific impulse constant, the firing time needs no blowdown correction.

*Result.* The linear estimate is 0.5518 m/s. The exact Hohmann transfer needs 0.27589 m/s and 0.27588 m/s, a total of 0.5518 m/s, and a single tangential burn that gives $a = r + 1$ km (apogee raised by 2 km) needs 0.5517 m/s. At 0.80 mN on 12.378 kg the acceleration is $6.46 \times 10^{-5}$ m/s², so the firing time is $12.378 \times 0.5517 / 0.0008 = 8537$ s, 142 minutes, or 7.1 arcs of 20 minutes. Flown one arc per orbit the raise takes eight orbits, about half a day. The iodine used is $12.378\,(1 - e^{-0.5517/11\,425}) = 0.60$ g at the design specific impulse of 1165 s.

*Sanity check.* The three routes for $\Delta v$ agree to $2 \times 10^{-4}$ in relative terms, the size of the second-order terms the linear form drops. Each 20-minute arc delivers $6.46 \times 10^{-5} \times 1200 = 0.0776$ m/s and raises $a$ by $1812 \times 0.0776 = 141$ m, and 7.1 arcs of 141 m give 1.0 km. Tangential arcs lose nothing in semi-major axis if the attitude tracks the velocity (section 9.3.1).

*Former baseline.* The 0.33 N monopropellant thruster flew the same 0.5517 m/s in 20.7 s at beginning of life and 47.3 s near the end of its blowdown (0.140 N on 12.0 kg). The ratio of firing times between the two thrusters is 412. The blowdown model gave 20.8 s and 46.8 s, and the end-of-life burn was $2.358 \times 12.00/12.40 = 2.28$ times the beginning-of-life one because thrust fell with tank pressure from 22.0 to 9.33 bar.

*[Source: `analysis/ch09_impulsive.py`; `subsystems/prop.yaml`; former values from `analysis/ch09_common.py` (FORMER_MONOPROP)]*

The planner's default manoeuvre in `planning/activity_types.yaml` is one 20-minute arc, loaded as a 0.078 m/s prograde `PROP_SET_BURN` with a Δv cut-off. It raises the semi-major axis by 141 m. Commissioning, thruster calibration (section 9.5) and the simulator's tutorial scenarios fly it. The former baseline's default was a single 0.85 m/s burn of 32.2 s, which raised $a$ by 1540 m; the iodine thruster needs eleven arcs for the same change.

### 9.1.2 Normal burns: inclination and node

A burn along the orbit normal rotates the orbit plane. For a near-circular orbit at argument of latitude $u$ (measured from the ascending node), a normal impulse $\Delta v_W$ changes the inclination and node by

$$\Delta i = \frac{\Delta v_W \cos u}{v},$$

$$\Delta \Omega = \frac{\Delta v_W \sin u}{v \sin i}.$$

A pure inclination change is cheapest at a node ($u = 0$ or $180°$), and a pure node change is cheapest at the most northerly or southerly point ($u = \pm 90°$). For a finite plane change the exact cost of rotating the velocity vector by $\Delta i$ without changing its magnitude is

$$\Delta v = 2 v \sin \left( \frac{\Delta i}{2} \right).$$

Plane changes are expensive because the whole orbital speed has to be rotated. One degree of inclination at 513 km costs 132.7 m/s, 37 % of the 354 m/s that EOSAT-1's full iodine load could deliver and nearly twice the 66.9 m/s of the monopropellant module it replaced. In a Sun-synchronous orbit there is a second reason to care: the node drifts at a rate that depends on inclination, so an inclination error becomes a drift of the local time of the ascending node (LTAN), which is why Chapter 4 fixes EOSAT-1's inclination at 97.39° to the hundredth of a degree.

**Worked example 9.2 — What a 0.05° inclination change would cost.**

*Inputs.* $v = 7605.4$ m/s; $\Delta i = 0.05°$; wet mass 12.378 kg, specific impulse 1165 s, full-load capability 354 m/s (Chapter 10); $i = 97.39°$ (`orbit.yaml`); Sun rate 0.98565 °/day.

*Method.* $\Delta v = 2v\sin(\Delta i/2)$; propellant from the rocket equation; the LTAN effect from the J₂ node rate $\dot\Omega = k \cos i$, whose derivative is $\partial \dot\Omega / \partial i = -\dot\Omega \tan i$.

*Result.* $\Delta v = 6.64$ m/s, 1.9 % of the 354 m/s capability, 7.2 g of the 378 g iodine load and 86 arcs of 20 minutes. A 0.05° inclination error changes the node rate by 0.00663 °/day, which drifts LTAN by 9.7 minutes per year. On the former monopropellant module the same burn would have taken 9.9 % of its 66.9 m/s and 40.3 g of its 400 g load.

*Sanity check.* The small-angle form $v\,\Delta i$ gives 6.637 m/s, equal to the exact value to six figures, as it should for a 0.05° rotation. The LTAN figure is consistent with Chapter 4's statement that the retired 98.0° inclination drifted LTAN by about 2 hours per year: 0.61° of error at 9.69 min per 0.05° per year gives 118 minutes per year.

*[Source: `analysis/ch09_impulsive.py`]*

EOSAT-1 cannot make this burn in any case. Its thruster points along +X, which is the velocity direction in the nominal nadir attitude; a normal burn needs a 90° yaw held for 86 arcs, and the `prop.yaml` model lists thrust-vector steering and plane changes as out of scope. With iodine the limit is attitude and operations time, since the propellant would cover the burn easily. The example shows why a small mission controls its inclination through the choice of orbit at launch, leaving its own propulsion for in-plane work.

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

EOSAT-1's eccentricity budget line uses these relations. A balanced pair of impulses of $\Delta v$ each changes $e$ by $4\Delta v/v$, so the line's 1.5 m/s of impulsive velocity change (two burns of 0.75 m/s) corrects an eccentricity change of $3.9 \times 10^{-4}$, more than three times the TLE's 0.00012. Flown as 20-minute arcs the same correction needs 1.62 m/s, because each arc moves the eccentricity vector by only 0.928 of an impulse of the same size (section 9.3.1); Chapter 10 carries the larger figure.

---

## 9.3 Finite burns and low-thrust arcs

### 9.3.1 Arc losses and the impulsive approximation

A real burn spreads its velocity change over an arc of orbit. In launch-vehicle work the corresponding inefficiency is called gravity loss; for a manoeuvre in orbit the loss comes from the thrust direction and the burn location drifting away from their ideal values during the arc. How large it is depends on how the thrust is pointed. For a chemical thruster the arc is a few degrees and the loss is a correction; for EOSAT-1's iodine thruster the arc is a design variable, chosen with the power budget, and its efficiency enters every budget line that changes the shape of the orbit.

Consider a burn of duration $\Delta t$ centred on the reference point of a circular orbit, so that it sweeps an arc $\theta = n\,\Delta t$. If the attitude holds the thrust fixed in inertial space along the velocity at the mid-point (EOSAT-1's INERTIAL mode, which the arm interlock accepts), the thrust at angle $\alpha$ from the mid-point has a tangential component $\cos\alpha$ and a radial component $\sin\alpha$. The radial parts cancel in pairs about the mid-point, and the tangential part averages to

$$\eta_a = \frac{1}{\theta} \int_{-\theta/2}^{\theta/2} \cos \alpha \, d\alpha = \frac{\sin(\theta/2)}{\theta/2} \approx 1 - \frac{\theta^2}{24},$$

so the semi-major-axis change falls short of the impulsive value by the fraction $1 - \eta_a$. If instead the attitude follows the velocity vector (EOSAT-1's NOMINAL mode, in which +X stays along the velocity), every element of the burn is tangential and the change of $a$ is fully efficient: the semi-major-axis equation contains only $a_S$ and does not depend on $u$. The eccentricity equations do depend on $u$. Each element of a tracking burn moves the eccentricity vector by $2\,dv/v$ towards its own burn point, and adding these over the arc shortens the resultant by the same factor. Writing $\phi = \theta/2$ for the half-angle of the arc, the eccentricity efficiency is

$$\eta_e = \frac{\sin\phi}{\phi}.$$

For a perigee-lowering burn, which is what EOSAT-1's disposal is (Chapter 15), both effects matter. A retrograde burn on a circular orbit lowers the far-side radius by $\Delta r_p = \Delta a - a\,\Delta e$. With a tracking attitude, $\Delta a$ is unaffected and the $\Delta e$ term is reduced by the sinc factor, so

$$\Delta r_p = -\frac{2 a \Delta v}{v} \left( 1 + \frac{\sin\phi}{\phi} \right),$$

and the apsis efficiency against the impulsive value (the bracket equal to 2) is

$$\eta_{apsis} = \frac{1}{2} \left( 1 + \frac{\sin\phi}{\phi} \right),$$

a loss of $(1 - \eta_e)/2 \approx \theta^2 / 48$. The same law is coded in `tools/dvbud` as `finite_burn.perigee_lowering_loss_fraction`.

**Worked example 9.3 — Efficiency of a 20-minute arc, verified by integration.**

*Inputs.* Thrust 0.80 mN, specific impulse 1165 s, wet mass 12.378 kg (`prop.yaml`); arc 1200 s; orbit period 5669.3 s from the TLE mean motion of 15.24 rev/day; the circular reference orbit of section 9.1.

*Method.* The closed forms above, and an independent Cowell integration of the two-body equations with thrust and mass flow ($\dot m = F/(I_{sp} g_0)$), using a DOP853 integrator at relative tolerance $10^{-12}$. The osculating semi-major axis and eccentricity vector after each arc are compared with an impulse of the same total $\Delta v$ applied at the arc mid-point. Two thrust laws are run, inertially fixed and velocity-tracking, and a retrograde tracking arc is run to measure the apsis efficiency directly.

*Result.* One arc delivers 0.0776 m/s and spans $\theta = 2\pi \times 1200 / 5669.3 = 76.2°$, so $\phi = 38.1°$ and $\sin\phi/\phi = 0.6170/0.6650 = 0.928$. The eccentricity efficiency is therefore 0.928 and the apsis efficiency $(1 + 0.928)/2 = 0.964$. Flown with the thrust held inertially fixed, the same arc would lose 7.1 % of its semi-major-axis change; with velocity tracking it loses $1.4 \times 10^{-4}$ %, numerically zero. Table 9.2 gives the losses for arcs from 5 minutes to one hour.

*Sanity check.* The integration at the `prop.yaml` radius (period 5694 s, arc 75.9°) gives an apsis efficiency of 0.964252 against 0.964251 in closed form and an eccentricity efficiency of 0.928502 against 0.928503: agreement to $10^{-6}$, because a 0.0776 m/s arc perturbs the orbit so little that the circular-orbit assumptions hold. The leading-order term $\theta^2/24$ overstates the inertial loss by 2 % at 76° and by 22 % at 228°, where only the exact sinc form will do.

*[Source: `analysis/ch09_finite_burn.py`, `analysis/ch09_impulsive.py`]*

**Table 9.2** — Arc losses for EOSAT-1's iodine thruster (0.80 mN on 12.378 kg). "Inertial" holds the thrust fixed along the mid-point velocity; "tracking" keeps it along the instantaneous velocity. The eccentricity efficiency applies to either law.

| Arc duration (s) | Arc (deg) | $\Delta v$ (m/s) | Loss in $a$, inertial, integrated (%) | Loss in $a$, inertial, closed form (%) | Loss in $a$, tracking, integrated (%) | $\eta_e$ |
|---|---|---|---|---|---|---|
| 300 | 19.0 | 0.0194 | 0.456 | 0.456 | 0.000002 | 0.995 |
| 600 | 37.9 | 0.0388 | 1.82 | 1.82 | 0.000018 | 0.982 |
| 1200 (baseline arc) | 75.9 | 0.0776 | 7.15 | 7.15 | 0.00014 | 0.929 |
| 1290 (power limit, 21.5 min) | 81.6 | 0.0834 | 8.23 | 8.23 | 0.00017 | 0.918 |
| 1800 (firing watchdog) | 113.8 | 0.1163 | 15.65 | 15.65 | 0.00044 | 0.843 |
| 3600 | 227.6 | 0.2327 | 53.95 | 53.95 | 0.0024 | 0.461 |

*[Source: `analysis/ch09_finite_burn.py`; arc angles at the `prop.yaml` radius]*

![Figure 9.2](figures/out/fig_s5_09_2_finite_burn.png)

**Figure 9.2** — Arc loss against arc angle. The blue line is the semi-major-axis loss for inertially fixed thrust, the orange line the perigee-lowering loss for velocity-tracking thrust; markers are the numerical integrations, including one 20-minute retrograde disposal arc and, for comparison, the former baseline's 32 s chemical burn.

*[Source: `figures/scripts/fig_s5_09_2_finite_burn.py`, data from `analysis/ch09_finite_burn.py`]*

The table sets EOSAT-1's practice. Changes of semi-major axis (drag make-up, biasing, calibration) are flown with the velocity-tracking NOMINAL attitude and lose nothing, however long the arc. Changes of eccentricity and of one apsis pay 7.2 % and 3.6 % respectively at 20 minutes, and the budget of Chapter 10 divides those lines by 0.928 and 0.964. Arcs flown in the inertially fixed attitude should be short, because the semi-major-axis loss grows as $\theta^2$. The former monopropellant thruster, whose 0.85 m/s planner burn lasted 32.2 s and swept 2.0°, lost 0.0053 % with inertially fixed thrust; for it the impulsive model was exact to the precision of any budget.

The simulator applies each arc to the SGP4 orbit as a sequence of impulses of at most 300 s along the local velocity, each followed by a TLE re-fit that bumps `orbit_epoch_version` (`prop.yaml`, burn convention; Chapter 8 describes the re-fit). Four segments per 20-minute arc reproduce the tracking law closely enough for training; the design note of the propulsion change records that `tools/gnc_lab` still applies an arc as one impulse at its mid-point, so a plan sized there under-delivers by 3.6 % on an apsis unless the hand-off to `tools/dvbud` applies the arc efficiency.

### 9.3.2 The disposal as a campaign of arcs

`prop.yaml` sizes the end-of-life disposal as a lowering of perigee from 513 km to 390 km, an impulsive velocity change of 34.32 m/s (NUMBERS H4a, reproduced by `analysis/ch09_impulsive.py`; the small-burn formula $v\,\Delta r/(4a)$ gives 33.94 m/s, 1.1 % low, as expected for a linearisation over 123 km). The iodine thruster flies it as retrograde 20-minute arcs, one per orbit, each centred on the point that is to become the apogee of the disposal orbit. Divided by the apsis efficiency, the requirement becomes $34.32 / 0.964 = 35.60$ m/s, which at 0.0776 m/s per arc is 459 arcs and 153 hours of firing. At 15.24 orbits per day the campaign lasts 30.1 days.

The campaign is long enough for the orbit to turn under it. Once the first arcs have made the orbit eccentric, J₂ rotates the line of apsides at

$$\dot\omega = \frac{3}{4} n J_2 \left( \frac{R_E}{p} \right)^2 \left( 5 \cos^2 i - 1 \right),$$

which is −3.49 °/day at the start (circular 513 km) and −3.60 °/day for the final 513 × 390 km orbit ($a$ = 6829.6 km, $e$ = 0.0090). Over 30.1 days the apogee moves through 105°, and the campaign can be flown with a tracked or a fixed burn centre.

- **Tracked burn centre (baseline).** Each day's arcs are centred on the current apogee from the latest orbit solution, moving the centre by about 3.5° per day. The firing arc of 76° fits inside the sunlit arc of about 232° (eclipse fraction 0.356 at worst β), which leaves 156° for the centre to move through before the arc would have to cross into eclipse; 105° of drift fits. Δv is 35.60 m/s.
- **Fixed burn centre.** If every arc is flown at the same argument of latitude, the eccentricity built up early in the campaign rotates away from the burn point, and the effective efficiency becomes $\eta = (1 + \mathrm{sinc}\,\phi \cdot \mathrm{sinc}(\dot\omega T_c/2))/2 = 0.902$ for a campaign of length $T_c$. Δv rises to 38.06 m/s.

The first arcs need the most care in placement. After ten arcs the eccentricity is only $2 \times 0.776 \times 0.928/7605 = 1.9 \times 10^{-4}$ and the apogee is poorly defined to an orbit solution with metre-level noise; until it settles, the operators centre the arcs on a planned argument of latitude and let the solution catch up. Chapter 15 sets out the campaign plan, its power and its passivation.

*[Source: `analysis/ch09_impulsive.py`, `analysis/ch09_finite_burn.py`]*

**Worked example 9.4 — Former baseline: the disposal as six blowdown burns.**

*Inputs.* Former monopropellant module (`analysis/ch09_common.py`, FORMER_MONOPROP, from `prop.yaml` before December 2026): 0.400 kg of LMP-103S in a 560 cm³ tank at 22.0 bar, thrust 0.33 N and specific impulse 220 s at that pressure, falling in proportion to pressure (thrust) and linearly to 196 s at 9.33 bar (Isp); flight-software cap of 20 m/s per commanded burn; 0.255 kg left after the active phase (Chapter 10's former propellant check).

*Method.* Integrate the isothermal blowdown burn by burn for six burns of 34.32/6 = 5.72 m/s, each at the point that becomes the apogee.

*Result.* Table 9.3 lists the six burns. The durations run from 329 s to 450 s, 2336 s in total, and the disposal used 0.211 kg, leaving 0.0436 kg. The longest burn swept 28.4° of orbit and lost 0.51 % of its perigee lowering, about 0.03 m/s per burn. Every burn was longer than the 300 s on-board firing watchdog of the former module, so the disposal procedure had to raise the limit with `PROP_SET_LIMITS` first.

*Sanity check.* The sum of the six durations equals the propellant used divided by the mean mass flow: $0.211\ \mathrm{kg} / (0.19\ \mathrm{N} / (202 \times 9.807\ \mathrm{m/s^2})) \approx 2200$ s, within the accuracy of taking mid-campaign thrust and Isp.

*[Source: `analysis/ch09_finite_burn.py`, blowdown model of the former module]*

**Table 9.3** — Former baseline: EOSAT-1's six disposal burns of 5.72 m/s in the blowdown model, in mission order.

| Burn | Tank pressure at start (bar) | Thrust at start (N) | Isp at start (s) | Duration (s) | Propellant before / after (kg) |
|---|---|---|---|---|---|
| 1 | 14.74 | 0.221 | 206.2 | 329.1 | 0.2550 / 0.2202 |
| 2 | 13.66 | 0.205 | 204.2 | 353.2 | 0.2202 / 0.1852 |
| 3 | 12.72 | 0.191 | 202.4 | 377.4 | 0.1852 / 0.1500 |
| 4 | 11.90 | 0.178 | 200.9 | 401.5 | 0.1500 / 0.1146 |
| 5 | 11.17 | 0.168 | 199.5 | 425.5 | 0.1146 / 0.0792 |
| 6 | 10.53 | 0.158 | 198.3 | 449.5 | 0.0792 / 0.0436 |

*[Source: `analysis/ch09_finite_burn.py`]*

Set side by side, the two disposals differ in kind. Six burns of five to eight minutes became 459 arcs of twenty minutes; a disposal flown over a few days of operations became a month-long campaign with a planner template per day; and the J₂ drift of the apsides, a placement detail for six burns, became a steering law for the whole campaign.

### 9.3.3 Attitude during an arc

The thrust vector passes 5 mm from the centre of mass (`prop.yaml` thrust_offset_mm), which at 0.80 mN is a disturbance torque of $0.80 \times 10^{-3} \times 0.005 = 4.0\ \mu$N m about an axis perpendicular to +X. Over a 20-minute arc that stores 4.8 mN m s, 16 % of one 30 mN m s reaction wheel, and the magnetorquers dump it between arcs; S4, *Attitude Determination and Control*, carries the figure (the former module's 0.33 N gave 1.65 mN m, four hundred times more). The attitude controller's residual error is the second contribution to thrust-direction error after the mechanical misalignment of section 9.5, and the on-board abort threshold of 2.0° bounds it: an arc that reaches 2° of attitude error stops. Inside that bound the worst case is an arc flown at 1.99° off: it puts 3.5 % of its velocity change out of plane and loses 0.061 % of the in-plane component. On one 0.0776 m/s arc the out-of-plane part is up to 2.7 mm/s, which tilts the orbit by at most $2.0 \times 10^{-5}$°.

---

## 9.4 Low-thrust manoeuvres and Edelbaum's approximation

Electric propulsion delivers millinewtons or less, so a transfer takes weeks of nearly continuous thrust and the impulsive model fails completely. For the commonest case, a transfer between circular orbits, the spacecraft spirals slowly, staying nearly circular at every instant. The orbital energy of a circular orbit is $\mathcal{E} = -v^2/2$, and tangential thrust adds energy at the rate $F v / m$; equating $d\mathcal{E}/dt = -v\,dv/dt$ to $F v / m$ shows that the circular speed falls by exactly the velocity increment delivered. The total velocity change of a slow coplanar spiral is therefore

$$\Delta v = \left| v_1 - v_2 \right|,$$

the difference of the two circular speeds. For small radius changes this equals the Hohmann total, but for large ones it is higher, because the low-thrust spacecraft does work against gravity all the way out and has no coast arcs.

Edelbaum extended the result to transfers that also change inclination, with thrust kept at constant magnitude and its out-of-plane angle switched sign at the nodes [EDELBAUM-1961, further reading]. His approximation for circular orbits is

$$\Delta v = \sqrt{v_1^2 + v_2^2 - 2 v_1 v_2 \cos\left( \frac{\pi}{2} \Delta i \right)},$$

which reduces to $|v_1 - v_2|$ when $\Delta i = 0$, and to $(\pi/2) v \Delta i$ for a pure plane change at constant radius. The factor $\pi/2$ against the impulsive $v\Delta i$ is the price of spreading the plane change over the whole orbit; the impulsive manoeuvre concentrates it at the nodes. MIT's open course on space propulsion treats the derivation in its low-thrust lecture [MIT-16.522]; its licence is non-commercial, so this book points to it without adapting it.

EOSAT-1's own thruster makes the scale concrete. Suppose that instead of lowering only its perigee the spacecraft spiralled down from 513 km to a circular 390 km orbit. Edelbaum's coplanar result gives 68.8 m/s, 1.93 times the 35.60 m/s of the perigee-lowering campaign of section 9.3.2, which lowers one side of the orbit and lets drag do the rest. At 0.80 mN of continuous thrust on 12.378 kg the spiral would take 12.3 days and use 74 g of iodine. EOSAT-1 cannot thrust continuously: its power budget allows one 20-minute arc per orbit (Chapter 14, §14.8), a duty cycle of 21 %, so the spiral would become 887 arcs over 58 days. Adding a 0.05° plane change raises the low-thrust figure to 69.6 m/s; the plane change alone would cost 10.4 m/s, against 6.64 m/s impulsively. An indium FEEP thruster of the ENPULSION NANO R3 class (350 µN at 2500 s, 30–50 W [ENPULSION-NANO]) would need 28.2 days of continuous thrust and 34.7 g of propellant for the same coplanar spiral; Chapter 14 compares the two technologies.

*[Source: `analysis/ch09_impulsive.py`; [ENPULSION-NANO] for the FEEP thrust, Isp and power]*

---

## 9.5 Execution errors and calibration

An arc never delivers exactly the commanded velocity change in exactly the commanded direction. The flight dynamics team needs an error budget for two reasons: to know how far the achieved orbit may be from the target (and so how soon a trim will be needed), and to set realistic covariance on the predicted post-manoeuvre orbit that goes to the screening service (Chapter 11). The error sources group into magnitude, direction and timing.

**Magnitude.** Thrust and specific impulse differ from their nominal values because of manufacturing scatter, reservoir temperature (which sets the iodine flow), grid voltage and beam current, and the mass utilisation of the discharge. EOSAT-1's flight software ends an arc on accumulated velocity change (the "dv cut-off" mode of `PROP_SET_BURN`) or on its timer, so the magnitude error depends on how the on-board thrust estimate (0x0B09) is calibrated. If the thrust model were uncalibrated and wrong by 5 % [ASSUMPTION: representative pre-flight uncertainty], one 0.0776 m/s arc would be in error by 3.9 mm/s, which is 7.0 m of semi-major axis, and the disposal campaign would fall 1.78 m/s short, about 23 arcs.

**Direction.** The thrust axis is misaligned from the body +X axis by mechanical and thermal tolerances and by the beam's own pointing. The design note of the propulsion change lists a thrust-vector accuracy better than 1° for the NPT30-I2 [EOSAT1-IODINE, §2.1], a figure this book could not find in the brochure or the satsearch listing read on 4 December 2026; it takes 1° as a 3σ bound [EXTENSION X4], in addition to the 5 mm offset of `prop.yaml`, until the supplier confirms a value. The attitude controller's error during the arc adds to it, bounded by the 2° abort.

**Timing.** An arc centred early or late is applied at the wrong argument of latitude. For changes of $a$ timing does not matter; for eccentricity and perigee control it does, and for collision avoidance the lead time sets the along-track displacement (Chapter 11). EOSAT-1's on-board clock is disciplined by GPS (`obdh.yaml`), so timing errors come from the planning; the clock contributes little. The cut-off itself is resolved to one integration sub-step of at most 1 s, which at $6.46 \times 10^{-5}$ m/s² is 0.065 mm/s.

**Worked example 9.5 — Out-of-plane error of the disposal campaign.**

*Inputs.* 459 arcs of 0.0776 m/s, 35.60 m/s in total (section 9.3.2); thrust-vector misalignment 1° (3σ) [EXTENSION X4]; $v$ = 7605.4 m/s.

*Method.* The normal component of each arc is $\Delta v \sin\delta$ for a misalignment angle $\delta$. The worst inclination change is the normal component divided by $v$ (all of it at a node). If the misalignment is a fixed bias of the hardware, the normal components of all arcs add (linear sum); if it were an independent random draw per arc, the root sum square (RSS) would apply. A Monte Carlo run with 20 000 campaigns of 459 Gaussian draws (σ = 1°/3) checks the RSS.

*Result.* One arc carries up to 1.35 mm/s out of plane (3σ). Over the campaign the linear sum is 0.621 m/s, which changes the inclination by at most 0.0047°, and the RSS value is 0.0290 m/s; the Monte Carlo 99.73rd percentile is 0.0290 m/s, confirming the RSS. The in-plane loss from a 1° misalignment is a fraction $1.5 \times 10^{-4}$, 5.4 mm/s over the whole disposal.

*Sanity check.* $\sin(1°) = 0.01745$, so 35.60 m/s × 0.01745 = 0.621 m/s; the RSS of 459 equal terms is $\sqrt{459} = 21.4$ times one term, and 21.4 × 1.35 mm/s = 29.0 mm/s. A misalignment is a property of the mounted unit, so the linear sum is the honest worst case until in-flight calibration measures the bias. Because the arcs are centred on an apogee that moves through 105° of argument of latitude during the campaign, part of the normal component averages out in practice; the bound does not count on it.

*[Source: `analysis/ch09_execution_error.py`]*

For a disposal none of this matters much: five thousandths of a degree of inclination changes nothing about the re-entry. What the example shows is that a small error repeated 459 times is a bias, and that the post-manoeuvre orbit determination that follows each day of arcs (NOM-013 in O1) is the real control loop.

**Calibration.** The commissioning line of the Δv budget (1.0 m/s, 13 arcs) pays for calibration. The method is to fly arcs of known command, determine the orbit before and after from GPS (Chapter 7), and compare the measured change of semi-major axis with the prediction. If each orbit solution determines the mean semi-major axis to 5 m (1σ) [ASSUMPTION: to be replaced by Chapter 7's covariance analysis], the difference of two solutions is known to 7.1 m. Around one arc ($\Delta a$ = 141 m) that calibrates the thrust scale factor to 5.0 % (1σ), no better than the uncalibrated assumption; around the thirteen arcs of the commissioning line ($\Delta a$ = 1827 m) it calibrates it to 0.39 %. Low thrust therefore changes the calibration plan: the unit of calibration becomes a block of arcs between two orbit solutions. Because the thrust-locked N1 mode holds thrust and specific impulse constant, one calibration serves the whole mission unless grid erosion or a change of reservoir behaviour shows up as a drift in the per-block results. The former blowdown module needed calibrations at several tank pressures, because its thrust fell by a factor of 2.36 over life. Chapter 7 (§7.7.3) works the estimation side of the same problem.

Table 9.4 collects EOSAT-1's execution-error budget for one arc.

**Table 9.4** — Execution-error budget for one 20-minute arc of 0.0776 m/s (1σ unless stated).

| Source | Basis | Effect on the arc | Effect on the orbit |
|---|---|---|---|
| Thrust scale factor, calibrated over 13 arcs | 0.39 % from two OD solutions with 5 m σ on $a$ [ASSUMPTION] | 0.30 mm/s | 0.55 m in $a$ |
| Thrust scale factor, uncalibrated | 5 % [ASSUMPTION] | 3.9 mm/s | 7.0 m in $a$ |
| Misalignment | 1° (3σ) [EXTENSION X4], so 0.333° 1σ per axis | 0.45 mm/s normal, 0.45 mm/s radial | $3.4 \times 10^{-6}$ ° in $i$ (at a node); $5.9 \times 10^{-8}$ in $e$ |
| Attitude error | ≤ 2° (abort threshold, worst case) | ≤ 2.7 mm/s normal | ≤ $2.0 \times 10^{-5}$ ° in $i$ |
| Cut-off resolution | one 1 s sub-step | 0.065 mm/s | 0.12 m in $a$ |

*[Source: `analysis/ch09_execution_error.py`, `analysis/ch09_problems.py`]*

The attitude row is computed as $0.0776\ \mathrm{m/s} \times \sin 2°$; it is the bound set by the abort threshold. In nominal pointing (0.020° in NOMINAL mode, `aocs.yaml`) the attitude contribution is negligible. Calibration therefore controls EOSAT-1's manoeuvre accuracy, as it did with the former module, whose 0.10 s minimum valve on-time gave an impulse bit of 2.66 mm/s at beginning of life; the iodine thruster has no impulse bit in that sense, because it is never pulsed.

---

## 9.6 EOSAT-1's manoeuvre constraints

### 9.6.1 One thruster along +X and the 180° yaw

EOSAT-1 has one thruster, mounted on the −X face and thrusting along +X (`geometry.yaml` thrusters; `prop.yaml` thrust_axis). In the nominal nadir-pointing attitude +X is along the velocity, so every arc the spacecraft can fly without changing attitude is prograde: it raises the orbit. Drag make-up, semi-major-axis biasing and calibration are prograde and fly in NOMINAL mode, which tracks the velocity and so loses nothing in $a$ (section 9.3.1). Lowering arcs (the disposal, and half of the eccentricity corrections) need the spacecraft turned so that +X points against the velocity, a 180° yaw about the nadir axis, which the configuration describes as a deliberate coupling between the propulsion and attitude systems. The solar-array drive turns about the orbit normal in both attitudes, so generation is the same after the yaw. The arm interlock accepts NOMINAL, FINE_POINT and INERTIAL modes (modes 4, 5 and 9), and the configuration names INERTIAL with yaw hold as the mode a retrograde arc uses.

That choice costs efficiency on a 20-minute arc. An inertially fixed retrograde arc lowers the far-side radius with an efficiency of 0.931 in the integration of `analysis/ch09_finite_burn.py`, against 0.964 for a velocity-tracking arc in the yawed attitude; over the disposal that is 36.87 m/s against 35.60 m/s, about 16 more arcs. The tracking value assumes a yaw-flipped nadir mode that EOSAT-1's attitude modes do not yet provide, and the attitude simulations of `tools/gnc_lab` do not yet hold the yawed attitude for 20 minutes against the 4.0 µN m offset torque. Finding S5-DR-17 records both.

**Design-review finding S5-DR-17. Retrograde arcs need a velocity-tracking attitude after the 180° yaw, which the configured attitude modes do not provide.**

*Observation.* `prop.yaml` names INERTIAL with yaw hold as the mode for a retrograde arc. Over a 20-minute arc of 76° an inertially fixed thrust direction lowers the far-side radius with an efficiency of 0.931 (integration), against 0.964 for velocity-tracking thrust. The attitude simulations of `tools/gnc_lab` do not yet hold the yawed attitude for 20 minutes against the 4.0 µN m offset torque.

*Consequence.* With INERTIAL arcs the disposal needs 36.87 m/s and about 475 arcs, 1.27 m/s and 16 arcs more than the 35.60 m/s and 459 arcs of the budget; the eccentricity-control arcs lose in proportion.

*Options.* (a) Add a yaw-flipped nadir-tracking mode (NOMINAL with +X against the velocity) to the arm interlock's accepted modes, and verify it in S4's simulations over a full arc. (b) Keep INERTIAL and carry the 0.931 efficiency in the budget, which propellant allows. (c) Shorten retrograde arcs, which raises the cycle count. *Owner:* S4, *Attitude Determination and Control*, with S5 and S7.

During the yaw the imager points away from its targets and the star trackers see a different sky, so the yaw is scheduled outside imaging and with S4's attention to star-tracker blinding.

Collision-avoidance manoeuvres can be either sign (Chapter 11), and Figure 11.4 shows that in some geometries the retrograde option is the one that works; the yaw then becomes part of the response time.

### 9.6.2 Warm-up, daylight, charge and attitude interlocks

The propulsion model refuses to arm unless all of the interlocks in Table 9.5 hold. Each failure returns its own error code and sets a bit in `prop.arm_inhibit_mask` (0x0B15), so the operator can see which condition stopped the arc.

**Table 9.5** — EOSAT-1 arm interlocks (`prop.yaml` interlocks) and what each protects.

| Interlock | Value | Protects against |
|---|---|---|
| Iodine reservoir temperature, minimum | ≥ 80 °C (`tcs.temp_thruster`, 0x0409) | too little iodine vapour (below about 2 kPa) to hold the discharge in the N1 mode |
| Iodine reservoir temperature, maximum | ≤ 110 °C | melting the iodine (melting point 113.7 °C) in the porous matrix |
| Iodine remaining | ≥ 19 g | firing into the unusable residual, 5 % of the load (Chapter 10) |
| Neutraliser | a healthy filament selected (`PROP_NEUT_SELECT`) | a positive beam without electron emission, which would charge the spacecraft |
| Attitude mode | NOMINAL, FINE_POINT or INERTIAL | firing while the attitude is uncontrolled or in a power-saving mode |
| Attitude error | ≤ 2.0° | thrust in the wrong direction |
| Battery state of charge | ≥ 45 % | a 60 W firing load drawing the battery below a safe level |
| Spacecraft phase | ≥ NOMINAL (6) | firing during LEOP or safe mode |
| Eclipse | arcs refused in eclipse (`allow_eclipse_burn: false`) | a 20-minute arc on battery alone (about 29 W h) and attitude-sensor limits in eclipse |

*[Source: `subsystems/prop.yaml`; design note `docs/compliance/EOSAT1_IODINE_BASELINE.md` §8.4]*

The iodine must be warmed before the thruster can fire. The reservoir heater on the TCS thruster circuit gives 20 W; the simulator takes 800 s (13.3 minutes) to bring the reservoir from 15 °C to 80 °C, inside the 10 to 20 minutes from cold start to thrust that Rafalskyi and colleagues report for the flight unit [RAFALSKYI-2021]. The heater then hands over to an 85/95 °C thermostat, because 20 W left on would take the reservoir past the 110 °C abort limit within the arc. Ignition (neutraliser filament, RF discharge, grid high voltage) takes 60 s at 35 W, and about 12 mg of iodine leaves as vapour before the beam forms [RAFALSKYI-2021]. At the end of the arc the procedure switches the reservoir heater off, because a hot reservoir without a discharge keeps losing iodine (Chapter 14, §14.8). Warm-up energy is $20 \times 800/3600 = 4.4$ W h per arc, with 20 W h for the firing itself; S3, *Spacecraft Power Systems*, carries the arc profile. The daylight interlock applies from the moment of arming to the end of the arc. EOSAT-1's eclipse lasts 33.2 to 35.2 minutes per orbit over the year (O1 NUMBER_LOG), so the sunlit arc is at least 59.3 minutes.

### 9.6.3 The planner's manoeuvre activity and the burn cards in O1

The simulator's planner models one firing arc as the `orbit_manoeuvre` activity of `planning/activity_types.yaml` (Figure 9.3). Its command sequence switches on the propulsion power line, commands NOMINAL mode, switches on the reservoir heater, watches the warm-up with three status requests (which also keep the transmitter's 300 s hold-down alive), waits for the reservoir to pass 80 °C, hands the heater to its thermostat, re-asserts the attitude mode, loads the 0.078 m/s arc, arms with the two-step code, executes, waits for the arc to end (complete or aborted), disarms and switches the reservoir heater off. Two lessons from the former monopropellant sequence are kept in the configuration: command the attitude mode instead of assuming it, and wait on a temperature with a threshold, never an equality. When that earlier sequence was first flown against the simulator, each of its three defects (no latch-valve opening, no attitude-mode command, an equality test on a temperature) was caught by the interlock mask, a useful lesson in how procedures and interlocks test each other.

![Figure 9.3](figures/out/fig_s5_09_3_timeline.png)

**Figure 9.3** — EOSAT-1 `orbit_manoeuvre` activity timeline on the iodine baseline. The thruster is armed 1080 s after the activity starts (`timing.lead_time_s`); daylight is needed from that point to the end of the arc at about 2350 s (`daylight_required_at_offset_s`). The 2700 s activity duration covers the reservoir and burn-status waits.

*[Source: `figures/scripts/fig_s5_09_3_timeline.py`, data from `planning/activity_types.yaml`]*

The activity's timing ties it to the orbit geometry. The arm, the 60 s ignition and the 1200 s arc span 21.0 minutes that must lie in sunlight; with a worst-case sunlit arc of 59.3 minutes the activity can start anywhere in a window of 38.3 minutes per orbit, provided the warm-up may begin in eclipse. The activity also requires a ground contact, because the execution card (NOM-013) flies the arc over a station; for the 459-arc disposal that rule is relaxed to one contact check a day with a planner template per day (Chapter 15). In the operations volume, O1, *Spacecraft Mission Operations*, the planning card NOM-004 sizes and authorises the manoeuvre, NOM-013 executes it and NOM-014 flies the disposal; this chapter provides the engineering numbers those cards use.

---

## Verification note

The velocity changes of this chapter are verified by analysis with two independent routes for each: the linear Gauss forms against exact vis-viva, and the closed-form arc efficiencies against numerical integration with thrust and mass flow, which agree to $10^{-6}$ for a 20-minute iodine arc. An independent check by a second tool would run Worked examples 9.1 and 9.3 in GMAT [GMAT-SW] with a finite-burn model; Appendix C lists that as a validation case. In flight, each block of arcs is verified by orbit determination before and after (NOM-013 step 6), which measures the achieved $\Delta a$ and calibrates the thrust model. On the ground, the arc sequence and its interlocks are verified by test on the simulator: the configuration notes show that the activity sequence was flown end to end against a real `SimulationEngine`. Thruster performance (thrust, specific impulse, power, thrust-vector accuracy) is verified by firing in vacuum at acceptance, cycle life by a life test, and the thrust axis by measurement at integration; Chapter 16 covers all three.

## Summary

A tangential impulse of 1 m/s changes EOSAT-1's semi-major axis by 1812 m and its eccentricity by $2.6 \times 10^{-4}$; raising the orbit by 1 km costs 0.552 m/s, which the 0.80 mN iodine thruster delivers in 142 minutes of firing, 7.1 arcs of 20 minutes. Plane changes cost the full orbital speed times the angle, 6.64 m/s for 0.05°, and EOSAT-1 neither needs nor can fly them. The Gauss equations say which thrust component changes which element and where; for EOSAT-1, with one thruster along +X, every manoeuvre is tangential, prograde in the nominal attitude and retrograde after a 180° yaw. A 20-minute arc spans 76° of orbit: it loses nothing in semi-major axis when the attitude tracks the velocity, 7.2 % of an eccentricity change and 3.6 % of an apsis change, so the disposal's 34.32 m/s becomes 35.60 m/s flown as 459 arcs over 30 days, with the burn centre following an apogee that turns by 3.5° per day. Low-thrust spirals cost the difference of circular speeds, about twice the perigee-lowering campaign for EOSAT-1's disposal. Execution errors are dominated by thrust calibration, which needs a block of arcs between two orbit solutions; misalignment and attitude errors move the orbit plane by thousandths of a degree over the whole disposal. Arcs are constrained by a reservoir warm-up of about 13 minutes, daylight from arming to cut-off, battery charge and the arm interlocks of `prop.yaml`, which Chapter 10 turns into a budget and Chapter 11 into a response time. The former 0.33 N monopropellant module, kept as a worked comparison, flew the same disposal as six burns of five to eight minutes.

## Problems

**9.1** *Tangential manoeuvre.* EOSAT-1 needs 0.20 m/s prograde. Compute the change of semi-major axis, the firing time at 0.80 mN on 12.378 kg, and the number of 20-minute arcs.

**9.2** *Eccentricity correction.* An orbit determination shows EOSAT-1's eccentricity has grown to 0.0012. Design a pair of tangential impulses that reduces it to 0.0002 without changing the semi-major axis, state where each is applied, and compute the total velocity change. How does the total change when each impulse is flown as 20-minute arcs?

**9.3** *Plane change at the node.* Compute the velocity change for a 0.02° inclination change at a node. If the same normal impulse were applied at an argument of latitude of 45°, what inclination and node changes would result?

**9.4** *Edelbaum transfer.* A 12.0 kg 6U with a 350 µN, 2500 s FEEP thruster is released at 450 km and must climb to a circular 513 km orbit. Compute the velocity change, the continuous-thrust duration and the propellant mass.

**9.5** *Loss for a long arc.* An arc of one hour is flown on EOSAT-1's orbit with the thrust held inertially fixed along the mid-point velocity. Compute the arc angle and the fractional loss in semi-major axis. What would the loss be with velocity tracking?

**9.6** *Misalignment error ellipse.* For one 20-minute arc and a thrust-vector misalignment of 1° (3σ) modelled as independent Gaussian errors about two axes, compute the arc's Δv, the 1σ out-of-plane and radial velocity errors, the maximum 1σ inclination error and the 1σ eccentricity error from the radial component.

**9.7** *The 180° yaw and the 2° abort.* A 20-minute retrograde disposal arc is flown with an attitude error just below the 2° abort threshold. Compute the largest out-of-plane velocity component, the largest inclination change and the in-plane loss.

**9.8** *The disposal campaign.* Compute the Δv of one 20-minute arc, its apsis efficiency, the number of arcs needed to lower the perigee from 513 km to 390 km with the burn centre tracking the apogee, and the campaign length at one arc per orbit. Compute the J₂ apsidal rate at the start and end of the campaign, the rotation of the apsides over the campaign, and the Δv if every arc were flown at a fixed argument of latitude.

**9.9** *Daylight-window scheduling.* With the `orbit_manoeuvre` arming time of 1080 s after the activity start, a 60 s ignition, a 1200 s arc and the longest eclipse of the year, compute the length of the window per orbit in which the activity can start and still fly the whole arc in sunlight, assuming the warm-up may begin in eclipse.

**9.10** *Former baseline: six disposal burns.* Using the blowdown model of the former monopropellant module (`analysis/ch09_common.py`, FORMER_MONOPROP) and starting from 0.255 kg of propellant, compute the duration of each of the six 5.72 m/s burns, their total, and the propellant they use.

## Answers

**9.1** $\Delta a$ = 362.4 m; 3095 s of firing, 2.6 arcs, so three arcs with the last one cut off by the Δv command.

**9.2** Two impulses of 1.90 m/s each, half an orbit apart: a retrograde impulse at the current perigee direction and a prograde impulse at the current apogee direction, both reducing the eccentricity vector; total 3.80 m/s. As 20-minute arcs each eccentricity change is flown at 0.928 efficiency, so the total becomes 4.10 m/s (53 arcs).

**9.3** 2.65 m/s. At $u$ = 45°: $\Delta i$ = 0.0141°, $\Delta\Omega$ = 0.0143°.

**9.4** 35.0 m/s; 13.9 days of continuous thrust; 17.1 g.

**9.5** Arc 228.6°; loss 54.3 % with inertially fixed thrust; essentially zero in $a$ with velocity tracking (the loss moves to the eccentricity vector).

**9.6** 0.0776 m/s; 0.45 mm/s out of plane and 0.45 mm/s radial (1σ); maximum 1σ $\Delta i = 3.4 \times 10^{-6}$ °; 1σ $\Delta e = 5.9 \times 10^{-8}$.

**9.7** 2.7 mm/s; $2.0 \times 10^{-5}$ °; 0.047 mm/s.

**9.8** 0.0776 m/s; 0.964; 35.60 m/s, 459 arcs; 30.1 days. −3.49 °/day at the start and −3.60 °/day at the end; 105°; 38.06 m/s with a fixed centre.

**9.9** Sunlit arc 59.3 min; the arm-to-cut-off span is 21.0 min; start window 38.3 min per orbit.

**9.10** Durations 329.1, 353.2, 377.4, 401.5, 425.5 and 449.5 s; total 2336 s; propellant 0.211 kg.

*[Source: `analysis/ch09_problems.py`]*

## References

- [EDELBAUM-1961] Edelbaum, T. N., "Propulsion Requirements for Controllable Satellites", *ARS Journal* 31(8), 1079–1089, 1961, DOI 10.2514/8.5723 (closed; further reading only; see `SOURCES.md`).
- [ENPULSION-NANO] ENPULSION, *NANO R3 datasheet*, DAT-00007_1.00, 2026.
- [EOSAT1-IODINE] *EOSAT-1 propulsion baseline: iodine gridded-ion thruster*, design note, `docs/compliance/EOSAT1_IODINE_BASELINE.md`, 4 December 2026.
- [GMAT-SW] NASA, *General Mission Analysis Tool (GMAT)*, open-source software, repository nasa/GMAT.
- [RAFALSKYI-2021] Rafalskyi, D., Martínez Martínez, J., Habl, L., Zorzoli Rossi, E., Proynov, P., Boré, A., Baret, T., Poyet, A., Lafleur, T., Dudin, S. and Aanesland, A., "In-orbit demonstration of an iodine electric propulsion system", *Nature* 599, 411–415, 2021, DOI 10.1038/s41586-021-04015-y (open access, CC BY 4.0).
- [THRUSTME-NPT30] ThrustMe, *NPT30-I2: Smart Iodine Electric Propulsion System*, product brochure, © 2021, thrustme.fr, read 2026-12-04.
- [MIT-16.522] Martinez-Sanchez, M. and Lozano, P., *16.522 Space Propulsion*, MIT OpenCourseWare, Spring 2015 (CC BY-NC-SA 4.0).
- [WEBER-OM] Weber, B., *Orbital Mechanics & Astrodynamics*, open textbook (CC BY 4.0).
- EOSAT-1 configuration: `sim/configs/eosat1/subsystems/prop.yaml`, `orbit.yaml`, `geometry.yaml`, `planning/activity_types.yaml`; O1 `NUMBER_LOG.md`.
