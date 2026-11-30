# Prose rewrite change log: 10_aocs.md

Agent P1b, 2026-11-29. 34 changes, in document order. Each BEFORE/AFTER gives the full sentence(s) affected.

### 10.1 AOCS fundamentals
- BEFORE: The $\vec{\omega} \times (\mathbf{I} \vec{\omega})$ term is the gyroscopic coupling — it means that rotating about one axis can induce motion about other axes if the inertia tensor is not spherically symmetric.
- AFTER: The $\vec{\omega} \times (\mathbf{I} \vec{\omega})$ term is the gyroscopic coupling: rotating about one axis can induce motion about other axes if the inertia tensor is not spherically symmetric.

### 10.1 AOCS fundamentals
- BEFORE: a controller computes the torque needed to drive the error to zero, and actuators apply it to the spacecraft — while the disturbance torques of §10.2 push back.
- AFTER: a controller computes the torque needed to drive the error to zero, and actuators apply it to the spacecraft against the disturbance torques of §10.2.

### 10.1.1 Attitude sensors — how they work
- BEFORE: Vendor products named in this chapter are representative examples, not endorsements; prices are indicative (2026).
- AFTER: Vendor products named in this chapter are representative examples and are not endorsed; prices are indicative (2026).

### Star trackers
- BEFORE: When the attitude is unknown — at switch-on or after a loss of track — a "lost-in-space" search
- AFTER: When the attitude is unknown, at switch-on or after a loss of track, a "lost-in-space" search

### Star trackers
- BEFORE: **Why star trackers are the most accurate:** Other sensors measure vectors to specific objects (Sun, Earth, magnetic field) — each provides only 2 of the 3 attitude degrees of freedom (direction but not roll around that vector).
- AFTER: **Why star trackers are the most accurate:** Other sensors measure vectors to specific objects (Sun, Earth, magnetic field), and each provides only 2 of the 3 attitude degrees of freedom (direction but not roll around that vector).

### Star trackers
- BEFORE: The accuracy is limited by optical diffraction, centroiding noise, and catalogue accuracy — all of which are extremely well characterised.
- AFTER: The accuracy is limited by optical diffraction, centroiding noise, and catalogue accuracy, all of which are extremely well characterised.

### Magnetometers
- BEFORE: (IGRF — International Geomagnetic Reference Field)
- AFTER: (IGRF, the International Geomagnetic Reference Field)

### Gyroscopes (rate sensors)
- BEFORE: Star trackers provide absolute attitude corrections that reset this drift — the combination of star tracker (low rate, absolute) and gyroscope (high rate, relative) via a Kalman filter is the standard approach for high-performance attitude determination.
- AFTER: Star trackers provide absolute attitude corrections that reset this drift, and combining a star tracker (low rate, absolute) with a gyroscope (high rate, relative) in a Kalman filter is the standard approach for high-performance attitude determination.

### 10.2.1 Gravity-gradient torque
- BEFORE: **Physics:** A spacecraft in orbit experiences a non-uniform gravitational field — the side closer to Earth is pulled more strongly than the far side. For an elongated body, this differential pull creates a torque that tends to align the long axis with the local vertical (nadir direction). This is the principle behind gravity-gradient stabilisation.
- AFTER: **Physics:** A spacecraft in orbit experiences a non-uniform gravitational field: the side closer to Earth is pulled more strongly than the far side. For an elongated body, this differential pull creates a torque that tends to align the long axis with the local vertical (nadir direction), and gravity-gradient stabilisation relies on it.

### 10.2.1 Gravity-gradient torque
- BEFORE: For a body with $I_z \approx I_x$ (a cube), $T_{gg} \approx 0$ — this is why 1U CubeSats experience minimal gravity-gradient torque.
- AFTER: For a body with $I_z \approx I_x$ (a cube), $T_{gg} \approx 0$, so 1U CubeSats experience minimal gravity-gradient torque.

### 10.2.2 Aerodynamic torque
- BEFORE: - $\rho$ = atmospheric density (kg/m³) — varies by orders of magnitude
- AFTER: - $\rho$ = atmospheric density (kg/m³), which varies by orders of magnitude

### 10.2.4 Residual magnetic dipole torque
- BEFORE: The result is a residual dipole of 0.01–0.1 A m², which in a 30 µT field produces $3 \times 10^{-7}$ to $3 \times 10^{-6}$ N m — often larger than gravity-gradient or SRP torques.
- AFTER: The result is a residual dipole of 0.01–0.1 A m², which in a 30 µT field produces $3 \times 10^{-7}$ to $3 \times 10^{-6}$ N m, often larger than gravity-gradient or SRP torques.

### 10.2.4 Residual magnetic dipole torque
- BEFORE: **Key finding:** The residual magnetic dipole dominates for CubeSats because of COTS electronics and short wiring runs. **Magnetic cleanliness matters.** Reducing the residual dipole
- AFTER: The residual magnetic dipole dominates for CubeSats because of COTS electronics and short wiring runs, so **magnetic cleanliness** pays directly: reducing the residual dipole

### 10.3.1 Reaction wheels — physics of angular-momentum storage
- BEFORE: This is approximately 1.2 orbits — so the wheels would saturate after about one orbit without desaturation. This is why magnetorquers are essential companions to reaction wheels.
- AFTER: This is approximately 1.2 orbits, so the wheels would saturate after about one orbit without desaturation, and a reaction-wheel AOCS needs magnetorquers to unload them.

### 10.3.2 Reaction-wheel configurations
- BEFORE: $= 16.4°$/s — more than adequate for target-to-target slewing.
- AFTER: $= 16.4°$/s, more than adequate for target-to-target slewing.

### 10.3.2 Reaction-wheel configurations
- BEFORE: This is a very low torque requirement. The smallest available CubeSat wheel (0.23 mN m) exceeds it by 50×. The sizing driver is actually the slew rate and momentum storage, not the disturbance-rejection torque.
- AFTER: This is a very low torque requirement: the smallest available CubeSat wheel (0.23 mN m) exceeds it by 50×, so the wheel is sized by the slew rate and the momentum storage.

### 10.3.3 Magnetorquers — physics of magnetic torque generation
- BEFORE: This has a critical implication: **a magnetorquer cannot produce torque parallel to the local magnetic-field vector.** At any instant, only 2 of 3 axes can be torqued. Over a full orbit, as the field direction rotates, all 3 axes become accessible — but not simultaneously.
- AFTER: It follows that **a magnetorquer cannot produce torque parallel to the local magnetic-field vector.** At any instant, only 2 of 3 axes can be torqued. Over a full orbit, as the field direction rotates, all 3 axes become accessible, but not simultaneously.

### 10.3.3 Magnetorquers — physics of magnetic torque generation
- BEFORE: 3. Pointing control requires torque in any direction at any time — magnetorquers cannot provide this
- AFTER: 3. Pointing control requires torque in any direction at any time, which magnetorquers cannot provide

### 10.3.3 Magnetorquers — physics of magnetic torque generation
- BEFORE: Magnetorquers are excellent for:
- AFTER: Magnetorquers are used for:

### 10.3.3 Magnetorquers — physics of magnetic torque generation
- BEFORE: and no imaging is scheduled — in practice, well under one orbit.
- AFTER: and no imaging is scheduled, which in practice means well under one orbit.

### 10.3.3 Magnetorquers — physics of magnetic torque generation
- BEFORE: This is approximately 42 % of one orbit period. **Acceptable** — desaturation can be scheduled once per orbit during the non-imaging portion.
- AFTER: This is approximately 42 % of one orbit period. **Acceptable**: desaturation can be scheduled once per orbit during the non-imaging portion.

### 10.3.4 Control moment gyroscopes vs reaction wheels
- BEFORE: This is orders of magnitude more than a reaction wheel of similar mass. CMGs are "torque machines"; reaction wheels are "momentum machines."
- AFTER: This is orders of magnitude more than a reaction wheel of similar mass, so CMGs are chosen where large torque is needed and reaction wheels where momentum storage is the main need.

### 10.4.1 Error source definitions and physics
- BEFORE: | **Dominant** — shimmed to 1 arcmin |
- AFTER: | **Dominant**; shimmed to 1 arcmin |

### 10.4.1 Error source definitions and physics
- BEFORE: **Requirement:** 0.1° (3σ) — typical for a 5 m GSD imager at 500 km
- AFTER: **Requirement:** 0.1° (3σ), typical for a 5 m GSD imager at 500 km

### 10.4.1 Error source definitions and physics
- BEFORE: **Margin:** 0.1 − 0.023 = 0.077° (77 % margin) — **comfortable**.
- AFTER: **Margin:** 0.1 − 0.023 = 0.077° (77 % margin), which is **comfortable**.

### 10.4.1 Error source definitions and physics
- BEFORE: **Key insight:** Alignment knowledge (0.020° = 72 arcsec) dominates the budget at 74 % of the RSS variance. Improving the star-tracker accuracy from 10 to 3 arcsec would change the RSS total from 83 to 82.3 arcsec — a negligible improvement.
- AFTER: Alignment knowledge (0.020° = 72 arcsec) dominates the budget at 74 % of the RSS variance. Improving the star-tracker accuracy from 10 to 3 arcsec would change the RSS total only from 83 to 82.3 arcsec.

### 10.5 Momentum management and desaturation
- BEFORE: Without management, wheels saturate and lose control authority. Understanding this cycle is essential for AOCS design.
- AFTER: Without management, wheels saturate and lose control authority, so the AOCS design has to include the cycle below.

### 10.5 Momentum management and desaturation
- BEFORE: Bottom: the §10.2 disturbance torques — the residual magnetic dipole dominates by more than ten times, which is why the CubeSat case is magnetically rather than drag dominated.
- AFTER: Bottom: the §10.2 disturbance torques, in which the residual magnetic dipole dominates by more than ten times, making the CubeSat case magnetically rather than drag dominated.

### 10.5 Momentum management and desaturation
- BEFORE: Imaging should be inhibited during desaturation — a mode-transition rule that belongs in the ConOps (Chapter 18).
- AFTER: Imaging should be inhibited during desaturation; this mode-transition rule belongs in the ConOps (Chapter 18).

### 10.6 Worked example: UniSat-1 passive magnetic stabilisation
- BEFORE: Instead, it uses **passive magnetic stabilisation** — the simplest and cheapest attitude-control method, requiring zero power and minimal mass.
- AFTER: Instead, it uses **passive magnetic stabilisation**, the simplest and cheapest attitude-control method, which needs no power and very little mass.

### 10.6 Worked example: UniSat-1 passive magnetic stabilisation
- BEFORE: **How it works — physics:**
- AFTER: **How it works (physics):**

### 10.6 Worked example: UniSat-1 passive magnetic stabilisation
- BEFORE: **No pointing budget needed:** Since there is no payload pointing requirement — recall that the UniSat-1 function tree of Chapter 6 has no "point" function — there is no need for a pointing error budget. This eliminates the star tracker, reaction wheels, magnetorquers (as actuators), sun sensors, and gyroscopes — removing the most expensive and power-hungry subsystem from the design.
- AFTER: **No pointing budget needed:** UniSat-1 has no payload pointing requirement (its function tree in Chapter 6 has no "point" function), so it needs no pointing error budget. This eliminates the star tracker, reaction wheels, magnetorquers (as actuators), sun sensors and gyroscopes, and with them the most expensive and power-hungry subsystem in the design.

### 10.6 Worked example: UniSat-1 passive magnetic stabilisation
- BEFORE: | **Dominant** — this IS the control torque |
- AFTER: | **Dominant**; this is the control torque itself |

### 10.6 Worked example: UniSat-1 passive magnetic stabilisation
- BEFORE: For UniSat-1's magnetometer mission, this is not a limitation — it is a feature.
- AFTER: UniSat-1's magnetometer mission gains from the rotation, because it spreads the field measurements over many directions.
