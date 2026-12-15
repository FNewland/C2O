# Chapter 6 — Reaction wheels and magnetorquers

> **Recommended background.** Chapter 3 (gyrostat equations, total momentum) and Chapter 4 (disturbance torques and the momentum they accumulate). The headline disturbance numbers this chapter sizes against are those of Chapter 4: a worst-case sum of 1.12 µN m at 513 km, a secular accumulation bounded by 3.67 mN m s per orbit, and 1.30 mN m s per orbit from the aerodynamic term alone.

An AOCS can only point a spacecraft by exchanging angular momentum: between the body and a set of spinning wheels inside it, or between the spacecraft and the Earth's magnetic field, or by throwing mass overboard. Wheels give fast, precise, continuous torque but store momentum and saturate; magnetorquers remove momentum but can only push perpendicular to the local field; thrusters do both but spend propellant. This chapter models each actuator the way an AOCS engineer has to, from the wheel equation and its friction to the geometry of a four-wheel pyramid and the authority of a set of rods over an orbit, and works the EOSAT-1 cases that size them. It also shows, from a run of the EOSAT-1 simulator, what a degrading wheel bearing looks like in telemetry.

## Learning objectives

By the end of this chapter, you will be able to:

1. Model a reaction wheel (inertia, torque limit, motor lag, friction, speed limit) and its reaction on the body.
2. Compute the momentum and torque envelopes of a wheel cluster and allocate torque with the pseudo-inverse and the null space.
3. Size wheels and rods against a disturbance budget, a slew requirement and a dump time.
4. Model a magnetorquer and compute its authority about each body axis over an orbit.
5. Describe wheel failure modes (bearing degradation, zero-crossing friction, seizure) and their telemetry signatures.

Vendor products are named as representative examples with public datasheets; no endorsement is implied.

---

## 6.1 Reaction wheels

### 6.1.1 Construction and the wheel equation

A reaction wheel is a flywheel on a bearing, driven by a brushless DC motor, with drive electronics that close a speed or torque loop. The flywheel is a rim-heavy rotor (steel in the 30 mN m s class EOSAT-1's configuration anchors on), the bearings are preloaded angular-contact ball bearings with a small charge of oil, and the whole is often sealed in a housing at reduced pressure to cut windage. The quantity the AOCS commands is the motor torque; the quantity it relies on is the wheel's angular momentum about its spin axis $\hat{\mathbf{a}}$,

$$h = I_w\,(\omega_w + \hat{\mathbf{a}}\cdot\boldsymbol{\omega})$$

where $I_w$ is the rotor's axial inertia, $\omega_w$ its speed relative to the body and $\boldsymbol{\omega}$ the body rate. The body rate term is negligible for an Earth-pointing spacecraft (0.063 ° s⁻¹ against wheel speeds of thousands of revolutions per minute), and the wheel equation is

$$\dot h = \tau_m - \tau_f(\omega_w)$$

with $\tau_m$ the motor torque and $\tau_f$ bearing and windage friction. The body feels the reaction: a cluster with axes $\hat{\mathbf{a}}_i$ stacked as the columns of a $3\times N$ distribution matrix $\mathbf{A}$ adds $\mathbf{h}_w = \mathbf{A}\mathbf{h}$ to the body momentum, and the gyrostat equation of Chapter 3,

$$\mathbf{I}\dot{\boldsymbol{\omega}} = \boldsymbol{\tau}_{\mathrm{ext}} - \mathbf{A}\dot{\mathbf{h}} - \boldsymbol{\omega}\times(\mathbf{I}\boldsymbol{\omega} + \mathbf{A}\mathbf{h})$$

shows that the control torque is $-\mathbf{A}\dot{\mathbf{h}}$. The EOSAT-1 simulator integrates exactly this equation in `aocs_basic._rk4_step`, with $\mathbf{A}\mathbf{h}$ entering the gyroscopic term.

EOSAT-1's configuration defines each wheel by six numbers (`aocs.yaml reaction_wheels`): rotor inertia 5.2 × 10⁻⁵ kg m², maximum speed 5500 rpm, peak torque 2 mN m, motor time constant 0.05 s, Coulomb friction 2.0 × 10⁻⁶ N m and viscous friction 1.0 × 10⁻⁸ N m per rad s⁻¹. The capacity is $I_w\omega_{\max}$ = 29.95 mN m s, the configuration's 30 mN m s anchor; at the 1200 rpm bias speed each wheel carries 6.53 mN m s.

Figure 6.1 draws the model as the simulator implements it in `aocs_basic._apply_wheel_torque`. A commanded body torque is allocated to the wheels, a null-space term regulates the bias speeds, the per-wheel commands are scaled down together if any exceeds 2 mN m (preserving the torque direction), and a first-order motor lag, integrated exactly, delays the response. The wheel driver adds the nominal friction torque to its command, so a healthy wheel sees the momentum rate it was asked for; only friction above the nominal value, which a degraded bearing produces, leaks through to the body.

![Figure 6.1](figures/out/fig_S4_06_1_wheel_model.png)

**Figure 6.1** — Reaction-wheel model of the EOSAT-1 simulator (`aocs_basic._apply_wheel_torque`), from body-torque command to body reaction.

### 6.1.2 Friction, stiction and zero crossings

Bearing friction has a speed-independent part (Coulomb friction from the rolling elements and the lubricant film) and a part that grows with speed (viscous drag in the lubricant and windage). EOSAT-1's configured law, $\tau_f = (c + v|\omega_w|)\,\mathrm{sgn}\,\omega_w$, gives 3.26 µN m at the 1200 rpm bias, 6.19 µN m at 4000 rpm and 7.76 µN m at the 5500 rpm limit; the two parts are equal at 1910 rpm (Figure 6.2). The mechanical power lost to friction is $\tau_f\omega_w$: 0.409 mW at 1200 rpm and 2.592 mW at 4000 rpm. These are small next to the 9 W the configuration bills for the AOCS suite in NOMINAL (`control.modes.NOMINAL.power_w`), which is dominated by electronics; the friction torque is a control quantity and its power is negligible.

![Figure 6.2](figures/out/fig_S4_06_2_friction.png)

**Figure 6.2** — Configured wheel friction torque against speed for a healthy bearing and for a degraded bearing (d = 0.5), with the zero-crossing band and the bias speeds.

The control problem is at zero speed. As a wheel's speed passes through zero, the friction torque reverses sign abruptly, the lubricant film breaks down at low speed and the friction rises (stiction), and the wheel's torque response becomes non-linear for a moment. The body sees a torque step of twice the Coulomb value, and on a pointing-sensitive spacecraft that step shows as a pointing transient. The simulator sets friction to zero below 10⁻³ rad s⁻¹ and models the reversal; it does not model the stiction rise. The remedy, in the simulator and in flight software generally, is to keep the wheels away from zero with bias speeds held in the null space of the cluster (§6.2.3). Frese and colleagues report the friction behaviour and in-orbit experience of TU Berlin's small-satellite wheels, including zero-crossing effects [FRESE-2019].

### 6.1.3 Imbalance and jitter

A rotor whose centre of mass sits a distance $\varepsilon$ off the spin axis has a static imbalance $U_s = m_r\varepsilon$ and exerts a rotating force $U_s\omega_w^2$ on its mount; a rotor whose principal axis is tilted from the spin axis has a dynamic imbalance and exerts a rotating torque. Both appear at the wheel speed and its harmonics, and both are excited across the speed range as the wheels move with momentum. For EOSAT-1 the bias speed of 1200 rpm puts the fundamental at 20 Hz.

The configuration models no imbalance, and no public datasheet for the 30 mN m s class was verified for this volume, so extension E6 stays open and the jitter line of the Chapter 11 budget carries an assumed value. As an order of magnitude, an assumed static imbalance of 1 × 10⁻⁷ kg m at 20 Hz produces a force of 1.58 × 10⁻³ N; acting 0.1 m from the centre of mass, its torque of 1.58 × 10⁻⁴ N m drives a rigid-body angular oscillation of $\tau/(I\omega^2)$ = 0.0138″ about body Y, three orders below the proposed 6.7″ RPE requirement (E2). The risk lies in structural amplification: if a deployed-wing mode sits near 20 Hz, the rigid-body figure is wrong by the mode's dynamic amplification, which can be tens. That interface belongs to S1, *Spacecraft Structures*, which owns the wing modes.

### 6.1.4 Bearings, lubricants and life

Wheel life is bearing life, and bearing life is lubricant life. Ball bearings in vacuum depend on a thin oil film fed from a reservoir; the film degrades by creep away from the contact, by evaporation, and by chemical breakdown under contact stress, and when it fails, friction and its noise rise, temperature rises, and the bearing finally seizes. The International Space Station's control moment gyroscopes, much larger momentum devices with the same kind of bearing, provide a well-documented record: Gurrisi and colleagues review their bearing failures and the telemetry that preceded them, including rises in motor current and bearing temperature [GURRISI-2010]. Those are the same two signatures the EOSAT-1 simulator produces in Worked example 6.4.

---

## 6.2 Wheel clusters

### 6.2.1 Distribution matrix and envelopes

EOSAT-1 flies four wheels in a pyramid: axes at azimuths 45°, 135°, 225° and 315° around body Z, each elevated 30° out of the X–Y plane (`aocs_basic._pyramid_axes`). Column $i$ of the distribution matrix is

$$\hat{\mathbf{a}}_i = (\cos e\cos\alpha_i,\ \cos e\sin\alpha_i,\ \sin e)^T$$

The set of body momenta the cluster can store with every wheel inside $|h_i| \le h_{\max}$ is a zonotope, the image of the four-dimensional box of wheel momenta under $\mathbf{A}$. Along a direction $\hat{\mathbf{d}}$, the largest storable momentum is the solution of a small linear programme: maximise $t$ subject to $\mathbf{A}\mathbf{h} = t\hat{\mathbf{d}}$ and $|h_i| \le h_{\max}$. Along the body axes, symmetry gives closed forms. For body Z every wheel contributes $h_{\max}\sin e$, so $H_Z = 4h_{\max}\sin e$. For body X the wheels at 45° and 315° contribute $+h_{\max}\cos e\cos 45°$ each and the wheels at 135° and 225° the same with their momentum reversed, so $H_X = 4h_{\max}\cos e\cos 45°$, with the Y and Z components cancelling in pairs.

### Worked example 6.1 — EOSAT-1's momentum envelope

*Inputs.* $h_{\max}$ = 29.95 mN m s, peak torque 2 mN m per wheel, pyramid azimuths and 30° elevation (`aocs.yaml reaction_wheels`, `aocs_basic._pyramid_axes`); the simulator's desaturation trigger, which fires when the most-loaded wheel exceeds 70 % of $h_{\max}$ (`aocs_basic._h_env_frac`); bias speeds +1200, −1200, +1200, −1200 rpm.

*Method.* Linear programme along the three body axes and along 4000 random directions; closed forms along the axes. For the trigger, the simulator's pseudo-inverse allocation $\mathbf{h} = \mathbf{h}_{\mathrm{bias}} - \mathbf{A}^{+}\mathbf{H}$ and a bisection on the body momentum $\mathbf{H}$ at which the largest $|h_i|$ reaches $0.7h_{\max}$.

*Result* (`analysis/ch06_actuators.py`, Figure 6.3).

**Table 6.1** — Momentum and torque envelopes of the EOSAT-1 pyramid, and the body momentum at which the simulator's 70 % trigger fires.

| Direction | Envelope (mN m s) | Torque envelope (mN m) | 70 % trigger, no bias (mN m s) | 70 % trigger, with bias (mN m s) |
|---|---|---|---|---|
| Body X | 73.4 | 4.90 | 51.4 | 35.3 |
| Body Y | 73.4 | 4.90 | 51.4 | 35.3 |
| Body Z | 59.9 | 4.00 | 41.9 | 28.9 |
| Worst direction | 46.4 | — | — | 18.9 |

![Figure 6.3](figures/out/fig_S4_06_3_envelope.png)

**Figure 6.3** — Momentum envelope of the EOSAT-1 pyramid in the body X–Y and X–Z planes, with the simulator's 70 % single-wheel trigger for zero bias and for the 1200 rpm bias.

*Sanity check.* The linear programme and the closed forms agree to the first decimal along all three axes: $4 \times 29.95 \times \cos 30° \cos 45°$ = 73.4 and $4 \times 29.95 \times \sin 30°$ = 59.9 mN m s. The `aocs.yaml` comment gives 37 mN m s for X and Y, half the correct value, because it counts two wheels instead of four (configuration finding B1). The worst direction found, 46.4 mN m s, lies near (0.62, 0.01, 0.78), between the body X and Z axes, where the zonotope has its faces closest to the centre; that is the guaranteed capacity in any direction, which is the figure a sizing argument should use.

The trigger column is the finding. The simulator's desaturation logic watches individual wheels, and the pseudo-inverse spreads a body momentum over all four wheels unevenly while the bias already sits on them. With the bias, the worst-direction trigger fires at 18.9 mN m s of body momentum, 26 % of the X envelope. The plan's headline (H4) divided 70 % of the 59.9 mN m s Z envelope by the 3.67 mN m s per orbit worst-case bound to give 11.4 orbits between dumps; with the trigger as coded, the same bound gives 7.9 orbits for momentum along Z and 5.1 orbits in the worst direction, and the aerodynamic secular rate alone (1.30 mN m s per orbit) gives 14.5 orbits in the worst direction. The planner books one dump per day (15.2 orbits); against the worst-case bound, the autonomous trigger would fire about three times a day. This is finding **S4-DR-09**, with options in §6.5.

### 6.2.2 Pseudo-inverse allocation and the null space

A commanded body torque $\boldsymbol{\tau}_c$ is a demand on three axes; four wheels have four momentum rates to choose from. The minimum-norm choice is the pseudo-inverse,

$$\dot{\mathbf{h}}_c = -\mathbf{A}^{+}\boldsymbol{\tau}_c, \qquad \mathbf{A}^{+} = \mathbf{A}^T(\mathbf{A}\mathbf{A}^T)^{-1}$$

which minimises $\sum\dot h_i^2$, and with it the peak wheel torque for most demands and the electrical power. Any vector $\mathbf{n}$ in the null space of $\mathbf{A}$ ($\mathbf{A}\mathbf{n} = \mathbf{0}$) can be added without changing the body torque. For EOSAT-1's pyramid,

$$\mathbf{n} = \tfrac{1}{2}(1, -1, 1, -1)^T$$

which the script confirms ($|\mathbf{A}\mathbf{n}| = 1.2 \times 10^{-16}$). Driving the wheels along $\mathbf{n}$ spins wheels 1 and 3 up and wheels 2 and 4 down, or the reverse, with no effect on the body. The singular values of $\mathbf{A}$ are 1.225, 1.225 and 1.000 ($\sqrt{4\cos^2 e/2}$ for the two transverse axes and $\sqrt{4\sin^2 e}$ for Z), so its condition number is 1.225: the four-wheel pyramid is close to equally capable in every direction, which is part of the reason the arrangement is common.

### 6.2.3 Bias speeds and zero-crossing avoidance

The configured bias, +1200, −1200, +1200, −1200 rpm, is $2h_b\mathbf{n}$ with $h_b$ = 6.53 mN m s: it lies in the null space and adds no body momentum. The simulator holds it with a proportional term on the null-space component of the momentum error, active only when all four wheels are enabled (`_apply_wheel_torque`). With the wheels at ±1200 rpm, a body momentum must exceed about 6.5 mN m s along an unfavourable direction before any wheel crosses zero, so the routine disturbance cycle of an orbit (cyclic dipole term 0.25 mN m s, Chapter 4) never takes a wheel through the zero-crossing band of Figure 6.2. The cost is the one Worked example 6.1 found: the bias uses up capacity on two of the four wheels, and the trigger watches the most-loaded wheel.

The configuration sets a separate target of 200 rpm for desaturation (`desaturation_speed_rpm`); the manual's procedure tells operators to watch the wheels converge towards it (manual `02_aocs.md` §6.1). Chapter 9 covers the dump.

### 6.2.4 Operating on three of four wheels

A pyramid is flown four-of-four so that any three wheels still span three dimensions. Removing any one wheel leaves a $3\times 3$ matrix with singular values 1.225, 1.088 and 0.563, condition number 2.175, the same for all four subsets by symmetry; the configuration's own derivation quotes 2.175 (`aocs.yaml`, note R3), and the script reproduces it.

**Table 6.2** — Three-wheel capability of the EOSAT-1 pyramid (any one wheel removed; all four subsets identical).

| Quantity | Body X | Body Y | Body Z | Worst direction |
|---|---|---|---|---|
| Momentum envelope (mN m s) | 36.7 | 36.7 | 29.9 | 23.2 |
| Torque envelope (mN m) | 2.45 | 2.45 | 2.00 | — |

Three wheels keep half the momentum envelope along the axes and half the torque. The configuration's measurement of FINE_POINT on three wheels found 0.0188° mean pointing error against 0.0208° on four, with a peak wheel torque of 4.4 µN m against the 2 mN m limit (`aocs.yaml`, R3), so torque authority is not the issue. What three wheels lose is the null space: with no redundant direction, bias regulation stops, and the wheels drift through zero as momentum accumulates. The simulator flags a three-wheel FINE_POINT as degraded and relaxes its control deadband by a factor of four for this reason.

---

## 6.3 Magnetorquers

### 6.3.1 Air-core coils and ferromagnetic rods

A magnetorquer is a coil whose current produces a magnetic dipole $\mathbf{m}$; in the Earth's field $\mathbf{B}$ it feels a torque

$$\boldsymbol{\tau} = \mathbf{m}\times\mathbf{B}$$

An air-core coil, often wound into or around a solar panel, gives $m = NIA$ for $N$ turns of area $A$ carrying current $I$. A rod wound on a ferromagnetic core multiplies the dipole by the core's effective permeability, which for a long thin rod is set mainly by its length-to-diameter ratio, so a rod gives several times the dipole of an air coil of the same mass. Rods are the usual choice on CubeSats; NewSpace Systems' rods are one product family with flight heritage since 2014 [NSS-MTQ], although their public page carries no model data and the configuration's 1.6 A m² figure for its NCTR-M016 anchor still lacks a downloadable datasheet (PLAN open question 4).

A magnetorquer needs no moving parts and no propellant and lasts as long as its driver, and most small spacecraft that can afford the mass carry them, both for rate damping after separation and for momentum dumping. NASA's design criteria for magnetic torques cover magnetic control together with the disturbance side (§5.2.2) [NASA-SP-8018].

### 6.3.2 Authority, saturation and residual moment

The cross product carries the whole difficulty of magnetic control: the torque is always perpendicular to $\mathbf{B}$. At any instant, the component of a desired torque along the field cannot be produced, whatever dipole is commanded. Written per body axis with rods along X, Y and Z, each limited to $|m_i| \le m_{\max}$,

$$\tau_x = m_yB_z - m_zB_y$$

so the largest torque about X is $m_{\max}(|B_y| + |B_z|)$, and it vanishes when the field lies along X. A single rod perpendicular to the field gives $m_{\max}|\mathbf{B}|$; two rods together can give up to $\sqrt{2}$ times that about an axis at 45° to both.

Rods with ferromagnetic cores keep a small residual moment when switched off, and at full current the core approaches saturation and the dipole stops growing in proportion to current. The simulator models a hard clip at ±1.6 A m² per rod and per-rod failure (`aocs_basic._mtq_dipole_torque`); it does not model hysteresis. The 1.6 A m² figure itself still needs its datasheet: the supplier's rod sheet read for this edition lists models of 0.2 and 1.19 A m² and no 1.6 A m² row, and another supplier's largest catalogue rod is 1.90 A m² [NSS-MTQ; CUBESPACE-G1] `[to be confirmed against the current NewSpace Systems rod datasheet; the configured value is kept]`.

### Worked example 6.2 — Rod authority over an EOSAT-1 orbit

*Inputs.* Three rods of 1.6 A m² along the body axes (`aocs.yaml magnetorquers.max_dipole_am2`); the simulator's tilted-dipole field along the orbit of `analysis/ch05_env.py`; nadir attitude; one orbit sampled every 10 s.

*Method.* At each sample, the field in body axes; the largest torque about each body axis, $m_{\max}$ times the sum of the two perpendicular field components; and the angle between the field and each axis.

*Result* (`analysis/ch06_actuators.py`, Figure 6.4). One rod perpendicular to the field gives 39.6 to 79.1 µN m over the orbit, as the field magnitude varies from 24.7 to 49.5 µT (headline H5). Per body axis:

**Table 6.3** — Magnetorquer torque available about each body axis over one nadir orbit.

| Axis | Minimum (µN m) | Mean (µN m) | Fraction of orbit with B within 20° of the axis |
|---|---|---|---|
| X (≈ velocity) | 1.6 | 51.9 | 11.3 % |
| Y (orbit normal) | 39.6 | 75.5 | 0.0 % |
| Z (zenith) | 1.1 | 26.9 | 39.7 % |

![Figure 6.4](figures/out/fig_S4_06_4_rod_authority.png)

**Figure 6.4** — Largest magnetorquer torque available about each body axis over one nadir-pointing orbit, with the worst-case disturbance sum for scale.

*Sanity check.* About Y the authority never drops below the single-rod minimum, because in a near-polar orbit the field lies close to the orbit plane and therefore always nearly perpendicular to the orbit normal. About Z it collapses over the magnetic poles, where the field is close to vertical and so close to the zenith axis; the 39.7 % figure is large because a dipole field is within 20° of vertical wherever its inclination $I$ exceeds 70°, and $\tan I = 2\tan\lambda$ puts that boundary at a magnetic latitude of only 54°. The units check: 1.6 A m² × 49.5 µT = 79.2 × 10⁻⁶ N m.

The mean authority is 24 to 67 times the worst-case disturbance sum, so the rods can always dump momentum on average. At instants the torque about X or Z falls to about 1 µN m, the size of the disturbance itself, so the rods cannot hold attitude alone against disturbances at those instants. COARSE_SUN on rods alone (Chapter 9) relies on the field rotating through the body over the orbit.

### 6.3.3 Interaction with the magnetometer

A rod at full dipole produces a field of 11.9 µT on its axis 0.3 m away, a quarter to a half of the Earth's field at 513 km. A magnetometer that samples while the rods are driven measures the rods. The standard remedy is to time-share: drive the rods for most of each control cycle and switch them off long enough for the field to decay before the magnetometer is sampled. The simulator does not model the rods' field at the magnetometer, so its B-dot and desaturation laws see a clean measurement; a flight implementation pays for time-sharing with a duty cycle below 100 %, which lengthens detumble and dump times in proportion.

---

## 6.4 Thrusters for attitude: a short note

Small spacecraft rarely use thrusters for attitude control, but most that carry propulsion meet thrusters as an attitude **disturbance**. A thruster whose line of action misses the centre of mass by a distance $d$ produces a torque $Fd$ for as long as it fires. EOSAT-1's single thruster on the −X face thrusts along +X. Since 4 December 2026 it is an iodine ion thruster of 0.80 mN firing in 20-minute arcs, whose 5 mm offset gives 4.0 µN m and 4.8 mN m s per arc (`prop.yaml`; Section 4.6.1). The analysis that follows is for the former monopropellant thruster, a blowdown from 0.33 to 0.14 N whose disposal was flown as burns of 5.72 m/s each, because it shows how a misalignment can exceed a wheel cluster's capacity. At the start of disposal the spacecraft carries 12.255 kg (Section 4.6.1), so the impulse of one burn is $m\Delta v$ = 12.255 kg × 5.72 m/s = 70.1 N s whatever the thrust, and the angular momentum the wheels must absorb is

$$H = m\,\Delta v\,d$$

which for the former module's 5.72 m s⁻¹ disposal burns was 70.1 mN m s per millimetre of offset per burn, independent of thrust level, and for one 0.0776 m s⁻¹ iodine arc is 0.96 mN m s per millimetre. The simulator applies the misalignment torque about body Y. Against the Y envelope of 73.4 mN m s, the offset must be below 1.05 mm for one burn to fit at all (0.85 mm if the offset lay along Y and the torque about Z); against the 70 % trigger with bias, below 0.50 mm about Y and 0.41 mm about Z. The rods cannot help much during a burn: their best torque, 79.1 µN m, is 0.57 times the thrust torque of a 1 mm offset at end-of-life thrust (140 µN m) and less at the start of life (330 µN m). A centre of mass located to better than half a millimetre on a 6U spacecraft that empties 0.4 kg of propellant during its life is a demanding requirement. Section 4.6.1 introduces the case with the configured 5 mm offset; this section adds the per-wheel trigger limit to finding **S4-DR-05**, whose options follow.

---

## 6.5 Sizing the EOSAT-1 actuators

### 6.5.1 Momentum

The sizing sequence that D1, *Concurrent Spacecraft Design*, uses at concept level is to integrate the disturbance torque over the time between dumps and require the wheel envelope to hold it with margin. Done with the per-wheel trigger, as §6.2 showed it must be, EOSAT-1's 30 mN m s wheels at a 1200 rpm bias give 18.9 mN m s in the worst direction before the simulator dumps. Larger wheels change that directly. Using the MDA Space wheel family's public figures (0.015, 0.050 and 0.100 N m s per wheel, 0.13, 0.24 and 0.33 kg) [MDA-RW] in the same pyramid:

**Table 6.4** — Momentum sizing of the EOSAT-1 pyramid with alternative wheel classes (Z envelope; orbits to 70 % of it at the 3.67 mN m s per orbit bound; mass of four wheels).

| Wheel | Z envelope (mN m s) | Orbits to 70 % of Z envelope | Mass of four wheels (kg) |
|---|---|---|---|
| Configured, 30 mN m s | 59.9 | 11.4 | 0.74 |
| RWp015 | 30.0 | 5.7 | 0.52 |
| RWp050 | 100.0 | 19.1 | 0.96 |
| RWp100 | 200.0 | 38.1 | 1.32 |

The configured wheel's 0.74 kg uses the 185 g mass given in the `aocs.yaml` anchor comment. The 50 mN m s class would take EOSAT-1 past one dump per day even with the trigger as coded, for 0.22 kg more mass.

### 6.5.2 Torque and slew

Torque is not a sizing driver for EOSAT-1. The NOMINAL controller's proportional gain about Y is $2I_{yy}\omega_n^2$ = 1.08 × 10⁻³ N m per radian for the SLEW mode's $\omega_n$ = 0.060 rad s⁻¹ (`control.modes.SLEW`), with derivative gain $2\zeta I_{yy}\omega_n$ = 1.62 × 10⁻² N m s per radian; a 0.5 ° s⁻¹ slew rate needs 1.31 mN m s, and the 4.90 mN m torque envelope about Y supplies it in 0.27 s.

### Worked example 6.3 — A 30° slew on the EOSAT-1 model

*Inputs.* The EOSAT-1 AOCS model (`AOCSBasicModel`) configured from `aocs.yaml`, settled in NOMINAL for 1200 s on the orbit of `analysis/ch05_env.py` (4 April, minimum |β|), then commanded `slew_to_quaternion` to a target 30° about body Y from the current attitude at 0.5 ° s⁻¹, as the simulator's own test does (`test_slew_30deg_completes_and_resumes_nominal`).

*Method.* Run at 1 s steps for 400 s, recording mode, error to target, body rate and wheel states (`analysis/ch06_actuators.py`).

*Result.* The model accepted the command, completed the slew and returned to NOMINAL after 59 s, with 0.094° error to target at completion. The peak wheel torque was 0.064 mN m, 3.2 % of the 2 mN m limit; the largest change of any wheel's momentum was 0.59 mN m s; the peak body rate was 0.590 ° s⁻¹.

*Sanity check.* A 30° slew at 0.5 ° s⁻¹ takes 60 s kinematically, and the run took 59 s to mode change; the profile's ramps are fast compared with the cruise. The peak body rate exceeds 0.5 ° s⁻¹ by about the orbit rate (0.063 ° s⁻¹) plus a small overshoot, since the rate cap applies to the slew relative to the reference. The momentum change of a single wheel, 0.59 mN m s, is less than the body's 1.31 mN m s because four wheels share it.

### 6.5.3 Wheel failure signatures

### Worked example 6.4 — A degrading bearing on the EOSAT-1 model

*Inputs.* The EOSAT-1 AOCS model settled in NOMINAL as in Worked example 6.3; at t = 600 s the simulator's `rw_bearing` failure is injected on RW1 with magnitude 0.5, which multiplies that wheel's Coulomb friction by $1 + 10 \times 0.5 = 6$ (`_apply_wheel_torque`); run for one orbit.

*Method.* Record wheel speeds, currents and temperatures and the published attitude error; compare with an analytic prediction.

*Result* (`analysis/ch06_actuators.py`, Figure 6.5). RW1's current rose from 0.083 A to 0.228 A within one tick and stayed there; its temperature rose from 27.7 °C to 44.0 °C by the end of the orbit while RW2 stayed at 26.2 °C; RW1's speed fell by 268 rpm as the attitude loop redistributed momentum. The attitude error rose from 0.023° to a peak of 2.022° in the first 300 s and settled at a mean of 1.748°.

![Figure 6.5](figures/out/fig_S4_06_5_bearing_fault.png)

**Figure 6.5** — Telemetry signature of a bearing degradation (RW1, d = 0.5) injected at t = 600 s in NOMINAL, from a run of the EOSAT-1 AOCS model: wheel speeds, currents of RW1 and RW2, temperatures, and attitude error.

*Sanity check.* The excess friction is $10 \times 0.5 \times 2.0 \times 10^{-6}$ = 1.0 × 10⁻⁵ N m, nine times the worst-case environmental disturbance sum. The wheel driver compensates only the nominal friction, so the excess reacts on the body as a constant torque along RW1's axis. NOMINAL runs a proportional–derivative law with no integral term (`aocs_basic._pd_torque`; FINE_POINT adds one), and a PD loop holds a constant disturbance torque with a steady offset $\boldsymbol{\theta} = \mathbf{K}_p^{-1}\boldsymbol{\tau}$, $\mathbf{K}_p = 2\mathbf{I}\omega_n^2$. With $\omega_n$ = 0.040 rad s⁻¹ this predicts offsets of 0.63°, 0.71° and 1.51° about X, Y and Z, magnitude 1.78°, against the 1.748° the model settled to. The prediction and the run agree to 2 %.

This example teaches more than the current and temperature rise that a ground team trends. A 10 µN m internal friction torque, far inside every actuator's capability, moves the pointing by 1.75° because the loop that should reject it has no integrator in NOMINAL. That offset is above the manual's 1° yellow limit and below the 5° FDIR threshold (`02_aocs.md` §5), and the imaging gate of 0.05° would refuse every capture. An integral term in NOMINAL, as FINE_POINT already has, would remove it; Chapter 10 designs that loop. It is recorded as finding **S4-DR-10**.

Wheel seizure is the abrupt end state of the same failure. The simulator's `rw_seizure` failure stops the wheel and dumps its momentum into the body. At 5000 rpm, near the manual's yellow limit, a wheel holds 27.23 mN m s; about RW1's axis the body's inertia is $\hat{\mathbf{a}}_1^T\mathbf{I}\hat{\mathbf{a}}_1$ = 0.1390 kg m², so uncontrolled the body would spin up to 11.22 ° s⁻¹, which is above the 2 ° s⁻¹ emergency threshold and would put the spacecraft back into DETUMBLE. The three remaining wheels can absorb the momentum, at the cost of carrying up to 27.23 mN m s on one of them (Problem 6.7).

### 6.5.4 Design-review findings

**S4-DR-09 — Desaturation trigger against the momentum envelope.** *Finding.* The simulator's 70 % trigger watches the most-loaded wheel, with pseudo-inverse allocation and the 1200 rpm bias on the wheels. It fires at 18.9 mN m s of body momentum in the worst direction (28.9 along Z), so the worst-case accumulation bound reaches it in 5.1 orbits; a body-envelope calculation gives 11.4. *Options.* (a) Size and plan with the per-wheel trigger, accepting up to three autonomous dumps a day at the worst-case bound (the aerodynamic secular term alone gives 14.5 orbits, about one a day); (b) re-bias the wheels lower, or let the null-space controller move the bias away from the loaded wheel before testing the trigger; (c) define the trigger on the body momentum against the inscribed envelope (46.4 mN m s); (d) move to the 50 mN m s wheel class for 0.22 kg. *Analysis.* Worked example 6.1, Table 6.4; Chapter 9 (dump time).

**S4-DR-05 — Thrust-axis alignment for disposal burns (continued from Section 4.6.1; closed 2026-12-04 with the former module, kept as a worked finding).** *Finding.* Each 5.72 m/s burn delivers 70.1 mN m s of angular momentum per millimetre of offset between the thrust line and the centre of mass. The full Y envelope allows 1.05 mm; the 70 % per-wheel trigger allows 0.50 mm about Y and 0.41 mm about Z. *Options.* (a) Split burns further, with a desaturation between them; (b) specify and measure the centre of mass to ±0.4 mm across the propellant load, with a balance mass; (c) plan in-burn wheel unloading by pulsing the thruster off-axis (not possible with one fixed thruster); (d) accept attitude excursions during the burn and verify the burn-attitude tolerance. *Analysis.* Section 6.4; S5, *Orbit Determination, Orbit Control and Propulsion*, owns the burn plan and S1 the mass properties. Chapter 13 (Worked example 13.5) shows that the control law cannot hold the burn attitude in any case (S4-DR-25).

**S4-DR-10 — No integral action in NOMINAL.** *Finding.* A constant internal torque of 10 µN m from a degraded bearing produces a 1.75° pointing offset in NOMINAL because the PD law carries constant disturbances as an offset $\tau/K_p$. *Options.* Add the FINE_POINT integral term to NOMINAL with anti-windup; or raise the NOMINAL bandwidth; or add a wheel-friction observer. *Analysis.* Worked example 6.4; Chapter 10.

## 6.6 Attitude-control units as purchased items

Chapters 5 and 6 have described each sensor and actuator by what it measures or produces. A project buys them as catalogue items, and a bought unit brings a supply range, a data interface, a mounting pattern and a set of documents that the vendor has already fixed. This section sets out what those are for the unit types EOSAT-1 carries, what the buyer has to check, and how a unit's performance can decide whether it may be bought at all. The values come from public datasheets and interface documents `[read by text extraction in a survey of December 2026; to be confirmed against each vendor's current documents before use]`. Headline values only are given; connector pin assignments are the vendors' and are not reproduced.

### 6.6.1 What is sold

**Table 6.5** — Attitude-control units as catalogue items: supply, data interface and how much of the protocol is public. Examples are from public documents and are not a market survey.

| Unit type | Supply, as published | Data interface | Protocol documentation |
|---|---|---|---|
| Integrated unit (computer, sensors, wheels and rods in one stack or box) | 3.3 V and 5 V with a battery rail for the wheels [CUBESPACE-CFG]; 5 V class [AAC-IADCS]; 12 V or 28 V for one boxed unit [BCT-XACT] | CAN with UART or RS-485 options; I2C, with RS-422, RS-485, UART or CAN as options; RS-422 | Command sets are in the vendor's interface control document, supplied to customers; none was found in public |
| Reaction wheel | 3.5 to 6.0 V for the 30 mN m s class EOSAT-1 is anchored on, 5.0 to 8.8 V for its smallest relative [RL-RW-ICD]; 3.3 V logic with a 6.4 to 16.8 V motor rail [CUBESPACE-G2]; 5 V [GS-GSW600]; 28 V unregulated for wheels above the CubeSat class | UART or I2C; SPI or I2C; CAN, UART or RS-485 | One supplier publishes its interface document with the packet protocol and framing; one publishes the bus settings in its datasheet; the rest on request |
| Magnetorquer rod | 5 V, under 1 W, two wires | None: driven directly by the ADCS electronics | Not applicable |
| Magnetometer | 5 V for one boom-class unit; not clearly stated for others | RS-485; CAN, UART or RS-485 | Settings and commands on request |
| Sun sensor | 3.3 V for digital heads; analogue heads are passive | UART, I2C or SPI, fixed at purchase; analogue currents or voltages | One supplier's public specification lists its commands [SOLARMEMS-NSD60]; analogue heads need none |
| Star tracker | 3.3 to 6 V or 9 to 34 V builds of one unit [RL-ST16-ICD]; 3.6 to 34 V [AAC-ST200]; 5 V | RS-485 or RS-422; CAN on some | One public interface document with the full command list; others on request |
| GNSS receiver | 3.3 V | UART at logic levels, CAN at logic level (transceiver to be added), pulse per second | Command reference public for one widely used board [NOVATEL-OEM719] |

*[Source: vendor documents as cited; research survey of December 2026 for the series' design tools]*

Supply voltages cluster at 3.3 V and 5 V, with a battery rail of up to about 17 V for wheel motors; a few trackers accept a wide input that reaches a 28 V-class bus. There is no common data interface: I2C, UART, RS-485, RS-422, CAN and SPI all appear, sometimes as order options on one unit. And the documents that an integrator needs most are the ones least often public. For an integrated unit the vendor writes the determination and control software and the customer commands modes and reads estimates, so the command set, the telemetry list and the tuning parameters are the product, and they come with the purchase. LibreCube and OreSat publish their board designs and software openly, and they are worth study for that reason.

### 6.6.2 What the buyer checks

*Supply range against the bus.* A wheel of EOSAT-1's anchored class takes 3.5 to 6.0 V with an absolute maximum of 7 V [RL-RW-ICD]. EOSAT-1's AOCS line delivers 24.0–33.6 V, so a converter stands between them, and its efficiency, its input capacitance and its failure modes belong to the AOCS line (S3, *Spacecraft Power Systems*, Chapter 8 §8.4.4 and Chapter 10). The FINE_POINT mode power of 15 W billed at the bus becomes 13.2 W, 2.64 A, at 5 V after a converter of 0.88 efficiency (S3's EXT-S3-08), and that current sizes the low-voltage wiring.

*Data interface and the driver.* Each unit needs a port of the right electrical kind on the computer, a driver, and a place in the bus plan: an address, a bit rate, a termination. Where the protocol is public the driver can be written and tested against a simulator before the unit arrives; where it is on request, the purchase order asks for the interface document, the test software and a statement of what may be shared with students. S6, *On-board Computers*, and S7, *Flight Software*, carry the port count and the drivers.

*Heat at the feet.* A wheel has no radiator of its own. The interface document of the anchored class gives a maximum heat load of 1.0 W, carried out through four conversion-coated feet with a total contact area of 130 mm² [RL-RW-ICD], which is 7.7 kW m⁻² across the joint. The temperature rise across such a joint depends on a contact conductance that has to be measured or taken from S2, *Spacecraft Thermal Control*, Chapter 5; the wheel temperatures of Worked example 6.4 assume the simulator's thermal node and say nothing about the joint.

*Grounding at the feet.* The same feet are the unit's electrical bond. The anchored wheel class ties its chassis to its electronics ground through four 10 nF capacitors in parallel with 1 MΩ by default, with full isolation or a direct tie on request; another supplier leaves its wheel housings unconnected by default [RL-RW-ICD; CUBESPACE-CFG]. Four wheels of the first kind put 250 kΩ and 160 nF between the power return and the structure, which the grounding plan has to expect (S3, Chapter 10 §10.4.4).

*Mounting.* Wheels offer threaded holes on several faces and trackers a few through-holes, sometimes with alignment pins. No two vendors share a pattern, so each unit needs a bracket or tray, and for a tracker that bracket is part of the alignment budget of Chapter 11 (S1, *Spacecraft Structures*, Chapter 12).

*Magnetic behaviour.* The residual moment of rod cores, the rod-to-magnetometer timing of §6.3.3 and any supplier statement about a wheel's stray dipole are checked against the dipole budget of Chapter 4 and measured in the test of Chapter 14 §14.3.2.

*The option sheet.* Vendors configure a unit to the order: bus type, address, termination resistors, connector variant, grounding of the mounting holes, baffle. The completed option sheet is a configuration record. It is kept with the unit's serial number, it is the reference for incoming inspection, and a spare ordered later against a different sheet is a different part.

### 6.6.3 Performance, export and availability

Some AOCS units are listed in export-control regulations by their performance, so the number that makes a unit attractive can also decide whether and how quickly it can be bought. Table 6.6 lists what this volume can state for EOSAT-1's units. Each statement rests on a published headline value and on the text of a control list as it was read for this edition; none is a classification. The notice in the front matter applies to this section in full, and L1, *Space Law, Licensing and Export Control*, Chapter 8, owns the subject (its Table 8.1 and finding L1-DR-11).

**Table 6.6** — EOSAT-1's AOCS units and the export questions each raises.

| Unit | Published value that matters | What the lists say, as read | Status |
|---|---|---|---|
| Star tracker (anchor: nano star tracker, 6″ across and 40″ about the boresight, 1σ [MDA-NST]) | Accuracy | Star trackers with a specified azimuth accuracy of 20″ or better, with their optical heads, baffles and processing units, are a dual-use entry: 7A004 in the list shared by many states, item 1-7.A.4 in the Guide to Canada's Export Control List [GAC-ECL-GUIDE; EU-2021-821]. The anchor's 6″ is inside the figure and its 40″ outside | The entry and its 20″ figure: confirmed as read. Whether the entry applies to this unit depends on how its maker specifies azimuth accuracy (L1-DR-11): open. The anchor is supplied from the United States, so United States export and re-export rules apply as well; its classification under them was not found: unconfirmed, to be obtained from the supplier |
| GNSS receiver | Operation at orbital speed and altitude | Listed receivers are those with government decryption or adaptive antennas; a separate entry covers launch-vehicle and fast airborne receivers (§5.6.3) | Entries confirmed as read. Status in Canada of a civil receiver with its limits removed: unconfirmed |
| Reaction wheels, magnetorquer rods, sun sensors, magnetometer, gyros | None found | No dedicated dual-use entry with a performance figure was found for these. A unit could still be caught as part of an on-board attitude and orbit control system of a spacecraft, or as a specially designed spacecraft part where it is of United States origin | Unconfirmed in both directions; ask each supplier for its classification in writing |
| Any unit of United States origin | Origin | Canada's list has an item for United States-origin goods and technology, and United States rules follow the item on re-export | Confirmed at that level from the Canadian handbook, as read |

*[Source: control-list entries as read by text extraction for the research survey of December 2026, the Canadian Guide in an archived January 2024 edition; unit values from the sources cited; L1 Chapter 8 reads the January 2026 Guide]*

In practice, a supplier's written statement of classification, with its date, belongs in the unit's procurement file beside the option sheet. The export question is asked at the trade (Chapter 1, Worked example 1.2), when a coarser tracker can still be chosen, and Problem 11.9 shows that the knowledge budget leaves that choice open. And what a project may publish about a listed unit is limited to what its maker already publishes, which is the reason this book prints headline values and no interface detail.

### 6.6.4 A mass check on the bought units

The same reading of datasheets gives a mass. Two trackers at 0.35 kg [MDA-NST] and four wheels at 185 g (the `aocs.yaml` anchor comment) are 0.70 + 0.74 = 1.44 kg. The thermal configuration carries the whole AOCS suite, wheels, trackers, inertial unit and rod electronics, as one node of 0.9 kg (`tcs.yaml`), and S1's mass table uses the same 0.90 kg.

**S4-DR-30 — AOCS mass in the configuration against the anchored units.** *Finding.* Trackers and wheels alone exceed the configured AOCS node by 0.54 kg, 60 %, before the rods, gyros, magnetometer and boom, sun-sensor heads, receiver, harness and brackets are added. *Options.* (a) Raise the AOCS entry of the mass budget to a bottom-up sum of the anchored units and take the difference from the unallocated mass that S1 holds; (b) keep 0.90 kg and re-anchor on lighter units, which changes the tracker or wheel class and with it Chapters 5, 6 and 11; (c) keep the node as a thermal lumped mass only and say that it is not a mass-budget entry. *Analysis.* This section; S1, *Spacecraft Structures*, owns the mass budget and its findings S1-DR-03 and S1-DR-10, and S2 the thermal node. *Status.* Open; the configuration is not changed.

---

## Summary

A reaction wheel stores momentum up to $I_w\omega_{\max}$ and exerts torque through its motor; EOSAT-1's 30 mN m s wheels in a 30° pyramid give 73.4 mN m s along body X and Y, 59.9 along Z and 46.4 in the worst direction, with a torque envelope of 4.0 to 4.9 mN m. The null-space vector (1, −1, 1, −1)/2 carries the bias speeds that keep wheels away from zero, and any three wheels still span three dimensions with condition number 2.175 at half the capacity. The simulator's desaturation trigger watches the most-loaded wheel, which with the bias makes the usable envelope 18.9 mN m s in the worst direction. Magnetorquers give 39.6 to 79.1 µN m from one rod perpendicular to the field, but their torque about the zenith axis vanishes over the magnetic poles for 40 % of a nadir orbit. Thruster misalignment is a larger momentum load than any environmental torque: 70.1 mN m s per millimetre per disposal burn. A degraded bearing shows as a current and temperature rise, and on EOSAT-1 also as a 1.75° pointing offset, because NOMINAL has no integral action. Bought units fix their own supply range, data interface, mounting and grounding, and publish their protocols unevenly; the anchored wheel needs a converter from EOSAT-1's bus, the anchored tracker's 6″ lies inside a 20″ export-list figure, and the anchored trackers and wheels together weigh 1.44 kg against a configured AOCS node of 0.90 kg (S4-DR-30).

---

## Problems

**6.1 Pyramid elevation.** Compute the momentum envelope along body X and Z and in the worst direction for pyramids with 20° and 45° elevation and the configured wheels. At what elevation are the X and Z envelopes equal? Which elevation would you choose for EOSAT-1, given that the aerodynamic secular momentum in nadir pointing builds up about body Y?

**6.2 Null space.** Show that $\mathbf{n} = (1, -1, 1, -1)/2$ is in the null space of the configured pyramid and that the configured bias lies along it. What is the body momentum produced by the bias?

**6.3 Spin-up.** A wheel is spun from rest to 1200 rpm at the full 2 mN m. How long does it take, and what body rate results about the wheel's axis if the other wheels do nothing? Use the configured inertia tensor.

**6.4 Wheel power.** From the configured friction law, find the friction torque and the mechanical power dissipated at 200, 1200, 4000 and 5500 rpm.

**6.5 Rod sizing.** Size a rod dipole that would dump 20 mN m s in one orbit if the dump were effective for half the orbit at a mean field of 30 µT. Compare it with the configured 1.6 A m² and explain why Chapter 9 finds dumps taking 25–48 min.

**6.6 Jitter.** A wheel has an assumed static imbalance of 1 × 10⁻⁷ kg m and runs at 1200 rpm. Find the disturbance frequency, the force on the mount, the torque if it acts 0.1 m from the centre of mass, the resulting rigid-body angular amplitude about body Y and the linear displacement amplitude of the 12 kg spacecraft. What would change if a structural mode sat at that frequency?

**6.7 Wheel failure.** RW1 seizes at 5000 rpm. Find the momentum it dumps, the body rate about its axis if the other wheels do nothing, and the largest momentum any of the other three wheels must hold to absorb it.

**6.8 Wheel class.** Compare the MDA RWp015, RWp050 and RWp100 for EOSAT-1 on the Z envelope, orbits to 70 % of that envelope at 3.67 mN m s per orbit, and mass of four wheels. Repeat the comparison with the per-wheel trigger of Worked example 6.1 in mind.

**6.9 A bought wheel on EOSAT-1.** A wheel of the anchored class takes 3.5 to 6.0 V, rejects up to 1.0 W through feet with 130 mm² of contact, and ties its chassis to electronics ground through 1 MΩ. (a) What is the heat flux through the feet at the maximum load? (b) The FINE_POINT power of 15 W is billed at the bus; with a converter of 0.88 efficiency, what current flows at 5 V? (c) What resistance do four such wheels put between the power return and the structure?

### Answers

6.1 20°: X 79.6, Z 41.0, worst 36.4 mN m s; 45°: X 59.9, Z 84.7, worst 42.4 mN m s; equal at 35.3°. The Y and X envelopes are the larger at 30°, which suits a Y-dominated secular load. 6.2 $\mathbf{A}\mathbf{n}$ = 0 to machine precision (1.2 × 10⁻¹⁶); bias = $2h_b\mathbf{n}$, zero body momentum. 6.3 3.27 s; axis inertia 0.1390 kg m², body rate 2.69 ° s⁻¹. 6.4 2.21 µN m and 0.046 mW; 3.26 µN m and 0.409 mW; 6.19 µN m and 2.592 mW; 7.76 µN m and 4.469 mW. 6.5 0.235 A m²; the cross product leaves the component along B for later, so the effective fraction of the orbit is far below one half for the parallel component. 6.6 20 Hz; 1.579 × 10⁻³ N; 1.579 × 10⁻⁴ N m; 0.0138″; 8.33 × 10⁻⁹ m; amplification by the mode's quality factor. 6.7 27.23 mN m s; 11.22 ° s⁻¹; 27.23 mN m s on one wheel. 6.8 30.0, 100.0, 200.0 mN m s; 5.7, 19.1, 38.1 orbits; 0.52, 0.96, 1.32 kg (configured: 0.74 kg); with the per-wheel trigger and the same 1200 rpm bias, scale the trigger values of Table 6.1 by the capacity ratio after subtracting the bias. 6.9 (a) 1.0 W / 130 mm² = 7.7 kW m⁻²; (b) 15 × 0.88 / 5 = 2.64 A; (c) 1 MΩ / 4 = 250 kΩ.

---

## References

Inline keys refer to the volume's `SOURCES.md`.

- [AAC-IADCS] AAC Clyde Space, iADCS-200 and iADCS-400 datasheets. [AAC-ST200] AAC Clyde Space, *ST200 Star Tracker* datasheet, 15 November 2021.
- [BCT-XACT] Blue Canyon Technologies, attitude control systems data sheet, rev. 1/2025.
- [CUBESPACE] CubeSpace Satellite Systems, product range. [CUBESPACE-CFG] *CubeADCS 3-Axis Hardware Configuration Sheet*, v3.17, 2020. [CUBESPACE-G1], [CUBESPACE-G2] Generation 1 and Generation 2 sensor and actuator brochures, 2023.
- [GAC-ECL-GUIDE] Global Affairs Canada, *A Guide to Canada's Export Control List*. [EU-2021-821] Regulation (EU) 2021/821, Annex I.
- [GS-GSW600] GomSpace A/S, *NanoTorque GSW-600 Datasheet*, rev. 2.5. [NOVATEL-OEM719] NovAtel, OEM7 manual, OEM719 specifications.
- [RL-RW-ICD] Rocket Lab, *RW-0.01 / RW-0.03 Mechanical and Electrical ICD*, rev. 2.0, 2021. [RL-ST16-ICD] Rocket Lab, *ST-16RT2 ICD*, rev. 1.32, 2021.
- [SOLARMEMS-NSD60] Solar MEMS Technologies, *nanoSSOC-D60 Technical Specification, Interfaces and Operation*, v1.16, 2021.
- [MDA-NST] MDA Space, Nano Star Tracker product page and data sheet.
- L1, *Space Law, Licensing and Export Control*, Chapter 8; S1, S2, S3, S6 and S7 as cited.
- [FRESE-2019] Frese et al., "Design and On-Orbit Experience of Reaction Wheels for Small Satellites", SmallSat 2019.
- [GURRISI-2010] Gurrisi et al., "Space Station Control Moment Gyroscope Lessons Learned", 40th Aerospace Mechanisms Symposium, NASA (2010).
- [MDA-RW] MDA Space, Reaction Wheels product page and data sheet.
- [NASA-SP-8018] NASA, *Spacecraft Magnetic Torques*, SP-8018 (1969).
- [NSS-MTQ] NewSpace Systems, Magnetorquer rods product page.
- D1, *Concurrent Spacecraft Design*, Chapter 10; EOSAT-1 configuration and simulator source [EOSAT1-CFG], [EOSAT1-SIM].
