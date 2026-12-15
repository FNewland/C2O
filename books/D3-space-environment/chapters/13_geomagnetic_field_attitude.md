# Chapter 13 — The Geomagnetic Field for Attitude Control

> **Recommended background.** Chapter 2 (the dipole, IGRF-14 and the South Atlantic Anomaly) and Chapter 1 (the Kp index and storm scales). Open references used throughout: the IGRF-14 coefficient set distributed by NOAA NCEI [NOAA-IGRF] and its formulation in the IGRF-13 paper [ALKEN2021]; the World Magnetic Model technical report [WMM2025]; the GFZ Kp series [GFZ-KP]. The attitude control design itself belongs to S4, *Attitude Determination and Control*; this chapter supplies the field that design works in.

A small spacecraft in low Earth orbit uses the geomagnetic field in three ways. It measures the field with a magnetometer and compares the measurement with a model to find its attitude. It pushes against the field with magnetorquers to damp its rates after separation and to unload the momentum its reaction wheels collect. And it suffers from the field, because any magnetic dipole left in the spacecraft by currents and magnetised parts turns into a disturbance torque. Each of these uses needs a field model of known accuracy along the orbit, expressed in the body frame. Chapter 2 built the field and its coordinates for the radiation models; this chapter turns the same field into the numbers an attitude engineer needs.

EOSAT-1's simulator represents the field as a tilted dipole. The chapter compares that dipole with IGRF-14 along the real orbit, sizes the magnetorquers and the residual-dipole disturbance against the IGRF field, and examines what geomagnetic storms do to a magnetometer-based attitude solution. The comparison exposes two properties of the simulator's field that a design review should know about, and the chapter records them as findings.

## Learning objectives

By the end of this chapter, you will be able to:

1. Compute body-frame field vectors along an orbit from IGRF-14 for magnetometer and magnetorquer design.
2. Quantify the error of a tilted-dipole model against IGRF and decide when it suffices.
3. Size magnetorquer authority and residual-dipole disturbance torque for a CubeSat.
4. Describe field disturbances during storms and their effect on magnetometer-based attitude determination.

---

## 13.1 Field vectors in orbit and body frames

### 13.1.1 From potential to field

Outside the sources, the main field is the gradient of a scalar potential, $\mathbf{B} = -\nabla V$, with $V$ expanded in spherical harmonics. IGRF writes the internal part as

$$V(r,\theta,\phi) = a\sum_{n=1}^{N}\left(\frac{a}{r}\right)^{n+1}\sum_{m=0}^{n}\left(g_n^m\cos m\phi + h_n^m\sin m\phi\right)P_n^m(\cos\theta)$$

where $a$ = 6371.2 km is the reference radius, $r$, $\theta$ and $\phi$ are geocentric radius, colatitude and east longitude, $P_n^m$ are Schmidt semi-normalised associated Legendre functions and $g_n^m$, $h_n^m$ are the Gauss coefficients in nanotesla [ALKEN2021]. IGRF-14 carries the main field to degree and order 13 for the 2025.0 epoch and a linear secular variation to degree 8 for 2025–2030 [NOAA-IGRF]. Differentiating gives the three spherical components:

$$B_r = \sum_{n,m}(n+1)\left(\frac{a}{r}\right)^{n+2}\left(g_n^m\cos m\phi + h_n^m\sin m\phi\right)P_n^m$$

$$B_\theta = -\sum_{n,m}\left(\frac{a}{r}\right)^{n+2}\left(g_n^m\cos m\phi + h_n^m\sin m\phi\right)\frac{dP_n^m}{d\theta}$$

$$B_\phi = \frac{1}{\sin\theta}\sum_{n,m}m\left(\frac{a}{r}\right)^{n+2}\left(g_n^m\sin m\phi - h_n^m\cos m\phi\right)P_n^m$$

Some details matter in practice. The coordinates are geocentric, so a geodetic position from a GPS receiver or an orbit propagator must be converted to a geocentric radius and colatitude before evaluation, and the north axis of the returned north-east-down field is geocentric north, which differs from geodetic north by up to about 0.2°. And the coefficients at a date $t$ are $g_n^m(t) = g_n^m(2025.0) + \dot g_n^m\,(t-2025.0)$, so an onboard model needs the date as well as the position.

*[Source: ALKEN2021 for the formulation; NOAA-IGRF for the IGRF-14 coefficients.]*

### 13.1.2 Frames

An attitude engineer wants the field in the body frame. For EOSAT-1 in its NOMINAL mode the body axes are fixed to the orbit: +Z points to zenith, −Z to nadir along the imager boresight, +Y along the orbit normal and +X completes the triad, close to the velocity vector (`geometry.yaml`, ruling Q4). The chain is

$$\mathbf{B}_\mathrm{body} = \mathbf{C}_{BO}\,\mathbf{C}_{OI}(t)\,\mathbf{C}_{IE}(t)\,\mathbf{B}_\mathrm{ECEF}$$

where $\mathbf{C}_{IE}$ rotates Earth-fixed to inertial axes by the Greenwich sidereal angle, $\mathbf{C}_{OI}$ rotates inertial to the orbit frame built from the position and velocity vectors, and $\mathbf{C}_{BO}$ is identity in NOMINAL and the commanded offset in other modes. The analysis script `analysis/ch13_igrf_vs_dipole.py` builds the orbit frame row by row as $\hat z = \hat r$, $\hat y = \hat h = (\mathbf r\times\mathbf v)/|\mathbf r\times\mathbf v|$, $\hat x = \hat y\times\hat z$, which is the definition the simulator's NOMINAL attitude law follows.

For a near-polar orbit the body-frame field has a simple shape. Over the poles the field is nearly vertical and lies along ±Z. Near the magnetic equator it is horizontal and points north, which for a spacecraft heading north on the ascending pass is +X and for the descending pass is −X. The field therefore rotates through about two turns per orbit in the X–Z plane, and its component along the orbit normal (Y) stays small. That geometry decides where magnetorquers can and cannot produce torque (§13.3).

### 13.1.3 The IGRF evaluation used in this book

The IGRF synthesis in `analysis/ch13_orbitlib.py` is written from the equations above, with the 2025.0 coefficients and secular variation transcribed by script from the NOAA coefficient file into `analysis/ch13_igrf14_coeffs.py`. It was checked four ways before use (NUMBERS_ch13, rows C13.1–C13.4):

- against `ppigrf` 2.1, an independent open implementation fed by the same coefficient set, at four points including the SAA and Svalbard: largest component difference 0.11 nT;
- against the numerical gradient of the potential, computed separately by central differences: largest difference below 10⁻⁶ nT;
- for zero divergence, by finite differences: a residual of order 10⁻¹⁰ of $|B|/r$;
- with only degree 1 retained, against the closed-form centred dipole at the geomagnetic pole and equator at 506 km: 47 240.7 nT and 23 620.3 nT, equal to the closed form to all printed digits, the pole value exactly twice the equatorial one.

The track is the SGP4 propagation of the EOSAT-1 TLE from its epoch, 2026-08-20 12:00 UTC (decimal year 2026.634), sampled every 30 s for 24 hours, with WGS-84 geodetic altitude between 495.9 and 523.0 km (Chapter 1 explains why the mean is 505.8 km rather than the configured 513 km label).

*[Source: computed, `analysis/ch13_igrf_vs_dipole.py`; NUMBERS_ch13.]*

### 13.1.4 The field EOSAT-1 sees

Along that track IGRF-14 gives a field magnitude between 18.33 and 51.76 µT with a mean of 36.19 µT. The minimum lies over the South Atlantic at 24.2° S, 54.7° W, which is the SAA of Chapter 2 seen from the attitude side. The maximum occurs near the southern magnetic pole region, where the eccentric dipole term places the stronger polar field. These two numbers bound everything that follows: magnetorquer authority is proportional to $|B|$, so the weakest torque is available in the SAA, and the magnetometer's relative resolution is worst there too.

---

## 13.2 Model fidelity: dipole, IGRF, WMM

### 13.2.1 The models available

The field models used on small spacecraft fall into the families of Table 13.1.

**Table 13.1** — Geomagnetic field models used in attitude work.

| Model | Content | Validity | Typical use |
|---|---|---|---|
| Centred or tilted dipole | Degree 1 only: three coefficients ($g_1^0$, $g_1^1$, $h_1^1$) | Decades if refitted, but misses all higher-degree structure | Simulators, B-dot sizing, quick analysis |
| IGRF-14 | Degree 13 main field, degree 8 secular variation | Definitive for past epochs; 2025.0 model extrapolated to 2030 | Onboard reference model, ground analysis, radiation coordinates |
| WMM2025 | Degree 12 main field with secular variation | 2025.0 to the end of 2029, released December 2024 | Navigation, onboard models that follow military or aviation practice |

*[Sources: NOAA-IGRF, ALKEN2021, WMM2025.]*

IGRF and WMM differ in purpose more than in accuracy at satellite altitude. IGRF is the scientific reference agreed by the IAGA task force and revised every five years; WMM is produced by NOAA and the British Geological Survey for navigation and carries an error model. At 500 km both are dominated by degrees 1 to 8, and the differences between them are a few tens of nanotesla, small against the errors discussed below. The choice between them for an onboard model is therefore made on licensing, heritage and the validity window, and either is far better than a dipole.

Neither model contains the crustal field above degree 13 or any of the external fields generated by currents in the magnetosphere and ionosphere. At 500 km the crustal contribution is small. The external fields are not, during storms, and §13.5 treats them.

### 13.2.2 The simulator's tilted dipole

The EOSAT-1 simulator evaluates the field with a single function, `igrf_dipole_eci` in `smo_common/attitude.py`. It takes a fixed dipole axis through colatitude 9.41° and east longitude −72.7°, a surface equatorial field $B_0$ = 31.2 µT referred to the WGS-84 equatorial radius 6378.137 km, and the dipole formula

$$\mathbf B = B_0\left(\frac{R}{r}\right)^3\left[3(\hat{\mathbf m}\cdot\hat{\mathbf r})\hat{\mathbf r} - \hat{\mathbf m}\right]$$

with $\hat{\mathbf m}$ the unit vector of the axis. The magnetometer model adds a constant bias and 50 nT of white noise to this field rotated through the true attitude (`aocs_basic.py`). The simulator's attitude estimator and its control laws use the same field, so the simulated spacecraft is self-consistent.

The IGRF-14 degree-1 terms at the TLE epoch give a dipole of 29 706.9 nT at the IGRF reference radius, with the north geomagnetic pole at colatitude 9.14° and longitude −72.83°. Referred to the same 6371.2 km radius, the simulator's dipole is 31 302 nT, which is 5.37 % stronger than the IGRF dipole for 2026. The two axes are 0.27° apart, so the simulator's pole position is the IGRF one to within the secular drift of a few years, while its strength is closer to a mid-twentieth-century value (Chapter 2 tabulates the decline of the dipole moment).

*[Source: computed, `analysis/ch13_igrf_vs_dipole.py`; constants read from `smo_common/attitude.py`.]*

### 13.2.3 The sign of the simulator's field

Earth's dipole moment points roughly towards geographic south: $g_1^0$ is negative, field lines leave the southern hemisphere and enter the northern one, and at the magnetic equator the field points north. In the dipole formula above this corresponds to $\hat{\mathbf m}$ pointing towards colatitude 170.86°, the antipode of the north geomagnetic pole. The simulator places $\hat{\mathbf m}$ at the north geomagnetic pole itself with a positive $B_0$, so its field has the right axis and the wrong sign.

The comparison along the track confirms it. The angle between the simulator's field vector and the IGRF-14 vector has a mean of 171.3° and never falls below 144.9° over the day. Every field vector in the simulator points the opposite way to the real one.

The consequences are narrower than the statement suggests. B-dot detumbling commands $\mathbf m = -k\dot{\mathbf B}$ and produces $\boldsymbol\tau = \mathbf m\times\mathbf B = -k\,\dot{\mathbf B}\times\mathbf B$, which is unchanged when $\mathbf B$ changes sign. The cross-product momentum dump $\mathbf m = k(\mathbf h\times\mathbf B)/|\mathbf B|^2$ gives a torque that is also even in $\mathbf B$, and TRIAD with a consistent reference is unaffected. The simulated control loops therefore behave as they would with the correct polarity. What differs is everything that touches a real field: the signs of magnetometer telemetry (`aocs.mag_x/y/z`, 0x020B–0x020D), any ground tool that compares telemetry with IGRF, a magnetometer calibration flown against a real model, hardware-in-the-loop work with a real sensor, and student exercises that check telemetry against the NOAA calculator. Each of those would see a field reversed in sign and should be told why.

### 13.2.4 How big is the dipole error?

With the sign corrected, the simulator's field can be compared with IGRF-14 as a model of the physical field. Table 13.2 summarises the day.

**Table 13.2** — Simulator tilted dipole and IGRF-14 degree-1 against full IGRF-14 along 24 hours of the EOSAT-1 track (2 880 samples, 30 s), sign of the simulator field reversed for the direction and vector comparisons.

| Quantity | Simulator dipole | IGRF-14 degree 1 |
|---|---|---|
| $\lvert B\rvert$ minimum / mean / maximum (µT) | 24.90 / 38.14 / 50.06 | — |
| Ratio to IGRF $\lvert B\rvert$, minimum / mean / maximum | 0.742 / 1.080 / 1.815 | — |
| Magnitude error, RMS / maximum (µT) | 6.34 / 18.19 | 5.93 RMS |
| Direction error, mean / RMS (deg) | 8.73 / 10.67 | 8.72 mean |
| Direction error, 95th percentile / maximum (deg) | 20.98 / 35.08 | 34.75 maximum |
| Vector error, RMS / maximum (µT) | 8.97 / 19.09 | — |

*[Source: computed, `analysis/ch13_igrf_vs_dipole.py`; NUMBERS_ch13.]*

Several readings follow from the table. First, the simulator's field and the IGRF-14 degree-1 dipole make almost the same direction errors (8.73° and 8.72° mean). The direction error therefore comes from truncating the field at degree 1, and refitting the dipole would not reduce it. Second, the largest relative error is in the SAA, where the dipole overestimates the field by up to 81 % (ratio 1.815) because it has no SAA at all (Figure 13.1); the largest absolute error, 18.19 µT, lies south-west of Africa, where Chapter 2 locates it. Third, the direction error reaches 35° at its worst, and exceeds 21° for 5 % of the time. Figure 13.2 shows the direction error along the track.

![Figure 13.1](figures/out/fig_d3_13_1_igrf_vs_dipole.png)

**Figure 13.1** — Field magnitude along the first orbit after the EOSAT-1 TLE epoch: IGRF-14 to degree 13, IGRF-14 degree 1 (centred dipole) and the simulator's tilted dipole. The dipoles follow the two-maxima-per-orbit pattern of a polar orbit but miss the South Atlantic Anomaly near minute 88 and the asymmetry between the two polar regions.

*[Source: computed, `figures/scripts/fig_d3_13_1_igrf_vs_dipole.py` from `analysis/ch13_igrf_vs_dipole.py`.]*

![Figure 13.2](figures/out/fig_d3_13_2_direction_error.png)

**Figure 13.2** — Direction error of the simulator dipole (sign reversed) and of the IGRF-14 degree-1 dipole against IGRF-14 over the first orbit, with the sub-satellite latitude for reference. The two dipoles share the error pattern, which is set by the higher-degree terms both omit.

*[Source: computed, `figures/scripts/fig_d3_13_2_direction_error.py`.]*

### 13.2.5 When does a dipole suffice?

The answer depends on what the field is for.

For **B-dot detumbling** the law uses only the rate of change of the measured field and no field model, so model error does not enter at all. The gain depends on $|B|^2$ (the rate time constant is $I/(k|B|^2)$, as the `aocs.yaml` comment derives), and the dipole predicts a time constant 5.5 % shorter than IGRF on average over the day and 3.3 times shorter in the SAA, where the ratio of the squared magnitudes reaches 3.29. The gain margin should therefore be checked with IGRF, but the law itself needs no onboard model.

For **momentum dumping** the onboard law uses the measured field, so again no model is needed for the control, but the dump time predicted from a dipole will be optimistic in the SAA.

For **attitude determination** the model is the reference vector. A direction error of 8.7° mean and 35° worst would by itself put the attitude error at the same level, which is acceptable for a coarse safe mode with a 15° threshold (the COARSE_SUN guard in `aocs.yaml`) but far too large for NOMINAL pointing at 0.020° (1σ). Any spacecraft that uses a magnetometer as an attitude reference outside safe modes needs IGRF or WMM onboard, and even then the magnetometer cannot reach star-tracker accuracy, for the reasons in §13.5.

For **disturbance analysis** a dipole gives the right order of magnitude for the residual-dipole torque and the correct pole/equator ratio, and is adequate for budgeting. For **radiation coordinates** it is not adequate at all, because the SAA is a higher-degree feature (Chapter 2).

### 13.2.6 Secular variation over the mission

The field changes slowly. Between the TLE epoch and the end of the three-year design life, the IGRF dipole term weakens by 48.5 nT (0.16 %) and the pole moves by 0.12° (Problem 13.8). Higher-degree terms change faster in relative terms, and the SAA continues its westward drift (Chapter 2). An onboard model loaded at launch with IGRF-14 coefficients and secular variation stays within its own accuracy until 2030, after which the extrapolation should be replaced by the next IGRF generation. EOSAT-1's design life ends before then.

---

## 13.3 Magnetorquer authority and momentum dumping

### 13.3.1 Torque from a dipole

A magnetorquer of dipole moment $\mathbf m$ in a field $\mathbf B$ feels the torque

$$\boldsymbol\tau = \mathbf m\times\mathbf B$$

whose magnitude is $|\mathbf m||\mathbf B|\sin\alpha$ with $\alpha$ the angle between them. With three orthogonal rods any dipole up to the rod limit can be commanded, and the largest torque is obtained with $\mathbf m\perp\mathbf B$: $\tau_\mathrm{max} = m_\mathrm{max}|\mathbf B|$. EOSAT-1 has three rods of 1.6 A·m² (`aocs.yaml`, NewSpace Systems NCTR-M016 class). Along the IGRF-14 track this gives a peak torque between 2.93 × 10⁻⁵ and 8.28 × 10⁻⁵ N·m, with a mean of 5.79 × 10⁻⁵ N·m. The configuration's own figure, 4.8 × 10⁻⁵ N·m at 30 µT, sits inside that range.

The torque is always perpendicular to $\mathbf B$. A rod set cannot produce any torque along the field, whatever dipole it commands. This single fact governs momentum dumping.

### 13.3.2 Dumping wheel momentum

Reaction wheels absorb disturbance torques and accumulate momentum $\mathbf h$; magnetorquers remove it. To remove $\mathbf h$ the rods must produce a torque along $-\mathbf h$, and the component of $-\mathbf h$ they can reach is the part perpendicular to $\mathbf B$. If $\psi$ is the angle between $\mathbf h$ and $\mathbf B$, the largest torque available against the stored momentum is

$$\tau_\mathrm{dump} = m_\mathrm{max}|\mathbf B|\sin\psi$$

When the field is parallel to the stored momentum, dumping stops. It resumes as the field rotates in the body frame. For a near-polar orbit with the body locked to the orbit frame, the field rotates in the X–Z plane, so the answer depends strongly on which body axis holds the momentum. Table 13.3 gives the result for each axis.

**Table 13.3** — Magnetorquer dump authority for momentum stored along each NOMINAL body axis, IGRF-14 field along 24 hours of the EOSAT-1 track, 1.6 A·m² rods.

| Momentum along | Mean $\sin\psi$ | Time with $\psi$ < 30° | Mean dump torque (N·m) | Minimum dump torque (N·m) | Ideal time to dump 0.020 N·m·s (min) |
|---|---|---|---|---|---|
| X (velocity) | 0.793 | 15.5 % | 4.83 × 10⁻⁵ | 6.1 × 10⁻⁷ | 6.9 |
| Y (orbit normal) | 0.987 | 0.0 % | 5.72 × 10⁻⁵ | 2.74 × 10⁻⁵ | 5.8 |
| Z (zenith) | 0.504 | 55.2 % | 2.58 × 10⁻⁵ | 1.6 × 10⁻⁶ | 12.9 |

*[Source: computed, `analysis/ch13_mtq_authority.py`; NUMBERS_ch13.]*

Momentum along the orbit normal is the easiest to remove because the field almost never lies along Y in this orbit. Momentum along zenith is the hardest: for more than half the day the field is within 30° of the Z axis, which happens over both polar caps. Figure 13.3 shows the available torque over one orbit.

![Figure 13.3](figures/out/fig_d3_13_3_mtq.png)

**Figure 13.3** — Largest magnetorquer torque available against momentum stored along each body axis over the first orbit (IGRF-14, NOMINAL attitude, 1.6 A·m²), with the maximum residual-dipole torque and the orbit-average aerodynamic torque at F10.7 = 200 for comparison. The dips are the moments when the field lies along the momentum axis.

*[Source: computed, `figures/scripts/fig_d3_13_3_mtq.py` from `analysis/ch13_mtq_authority.py`.]*

The "ideal" times in Table 13.3 divide the reference loading by the mean available torque. They are lower bounds. The configuration records the simulator's measured times for the same 0.020 N·m·s loading under its cross-product law: 25.4 minutes to reach 0.005 N·m·s and 47.6 minutes to reach 0.001 N·m·s (`aocs.yaml`, desaturation comment). The gap of a factor of four to eight against the ideal comes from the control law, which commands a dipole proportional to $\mathbf h\times\mathbf B$ with a finite gain and so uses only part of the rod capability while the momentum is small, and from the time spent near the null directions. The comment in `aocs.yaml` explains why a larger gain makes things worse by locking the momentum onto the field direction. Both numbers are useful: the ideal one tells the designer whether the rods are big enough, the measured one tells the operator how long a DESAT mode will take.

### 13.3.3 Sizing the rods

A magnetorquer is sized so that the orbit-average dump torque exceeds the orbit-average secular disturbance by a comfortable factor, and so that a full wheel can be emptied within an operational window. The disturbances that accumulate secularly in an Earth-pointing spacecraft are the aerodynamic torque (constant in the orbit frame when the centre of pressure is offset from the centre of mass) and any secular part of solar radiation pressure; the residual-dipole and gravity-gradient torques are mostly cyclic. Table 13.4 compares the torques.

**Table 13.4** — Disturbance torques on EOSAT-1 in NOMINAL against magnetorquer authority.

| Torque | Value (N·m) | Basis |
|---|---|---|
| Magnetorquer, mean available (1.6 A·m²) | 5.79 × 10⁻⁵ | IGRF-14 track mean |
| Residual dipole, maximum along track | 5.20 × 10⁻⁷ | $\lvert\mathbf m_\mathrm{res}\times\mathbf B\rvert$, `aocs.yaml` dipole |
| Aerodynamic, configured density 2.0 × 10⁻¹² kg/m³ | 2.34 × 10⁻⁷ | $\tfrac12\rho v^2 C_D A d$, $A$ 0.06 m², $d$ 0.03 m, $C_D$ 2.2 |
| Aerodynamic, NRLMSIS 2.1 F10.7 = 200 | 1.30 × 10⁻⁷ | orbit-average density 1.11 × 10⁻¹² kg/m³ |
| Aerodynamic, NRLMSIS 2.1 F10.7 = 140 | 5.48 × 10⁻⁸ | 4.69 × 10⁻¹³ kg/m³ |
| Aerodynamic, prop.yaml design density | 7.54 × 10⁻⁸ | 6.45 × 10⁻¹³ kg/m³ |
| Gravity gradient, 1° pitch error | 7.7 × 10⁻⁹ | $\tfrac{3\mu}{2r^3}\lvert I_x - I_z\rvert\sin 2\theta$ |
| Gravity gradient, 45° off-nadir slew | 2.21 × 10⁻⁷ | same, $\theta$ = 45° |

*[Source: computed, `analysis/ch13_mtq_authority.py`; inputs `aocs.yaml` (inertia, residual dipole, drag area, offset), relative speed 7 685 m/s from the track.]*

The rods exceed every disturbance by more than a factor of 100. At F10.7 = 200 the aerodynamic torque, if wholly secular, would add 7.4 × 10⁻⁴ N·m·s per orbit; one wheel's 0.030 N·m·s would fill in about 41 orbits, 2.7 days, and the rods can empty it in minutes. EOSAT-1's magnetorquers are generously sized for momentum management. That margin is spent in detumbling, where the rods work against the full separation tumble, and S4 treats the detumble design.

The aerodynamic rows deserve a remark. The configured disturbance density, 2.0 × 10⁻¹² kg/m³, dates from the retired 450 km orbit (the note at the top of `aocs.yaml` says so) and is 1.80 times the NRLMSIS 2.1 orbit average at F10.7 = 200. As a disturbance it is conservative, so the simulator overstates aerodynamic torque. EOSAT1_EXTENSIONS X-9 proposes replacing it; §13.6.3 records the finding.

---

## 13.4 Residual dipole and magnetic cleanliness

### 13.4.1 Where the residual dipole comes from

Every current loop on the spacecraft is a magnetic dipole: solar-array strings, battery cells and their wiring, harness loops, the reaction-wheel motors and any permanent magnets in relays, latch valves and connectors. Soft magnetic materials (nickel plating, some stainless steels, Kovar leads) add induced dipoles that depend on the ambient field. The sum, the residual dipole $\mathbf m_\mathrm{res}$, produces the torque

$$\boldsymbol\tau_\mathrm{res} = \mathbf m_\mathrm{res}\times\mathbf B$$

which rotates with the field and is therefore mostly cyclic at twice the orbital frequency in an Earth-pointing spacecraft. It disturbs the attitude, loads the wheels cyclically and biases the magnetometer if the sensor sits near a source.

EOSAT-1's configuration gives $\mathbf m_\mathrm{res}$ = [0.008, −0.005, 0.006] A·m², a magnitude of 0.0112 A·m² (`aocs.yaml`). Along the IGRF-14 track the torque it produces ranges from 4.2 × 10⁻⁸ to 5.20 × 10⁻⁷ N·m with an RMS of 3.42 × 10⁻⁷ N·m. The bound $|\mathbf m_\mathrm{res}||\mathbf B|$ lies between 2.05 × 10⁻⁷ and 5.79 × 10⁻⁷ N·m, and the configuration's comment, "about 5 × 10⁻⁷ N·m", agrees with the upper end. A residual dipole of 0.011 A·m² is low for a spacecraft built from catalogue units. Published measurements on two nanosatellites gave 142 and 80 mA·m² as delivered and 4 and 17 mA·m² after demagnetisation [INTA-MAG], so the configured value has been reached on measured units only after a demagnetisation step; whether EOSAT-1 needs one is to be confirmed by measurement (V1, *Assembly, Integration and Test*).

### 13.4.2 A residual-dipole budget

A residual-dipole requirement is usually set as a fraction of the magnetorquer capability or as an attitude-error budget allocation. Two simple rules are common in CubeSat practice:

1. The worst-case residual-dipole torque shall not exceed a small fraction (often 1 %) of the minimum magnetorquer torque, so that the residual does not mask commanded dipoles or saturate the dump law.
2. The magnetometer shall sit far enough from the main sources that its bias from the residual dipole is below its noise or is calibrated out.

Applying the first rule to EOSAT-1 with the IGRF-14 extremes gives an allowed residual of $0.01 \times 1.6 \times 18.33/51.76$ = 0.0057 A·m², about half the configured value (Problem 13.3). The configured dipole is a typical 6U value; it is the 1 % rule that is strict. Since the rods have more than a factor of 100 in hand over the residual torque (Table 13.4), a 2 % allocation would serve EOSAT-1 equally well, and the requirement in Appendix D is written that way.

The second rule needs the geometry. A dipole $m$ at distance $d$ produces a field of order $\mu_0 m/(2\pi d^3)$ on its axis; 0.0112 A·m² at 0.15 m gives 663 nT, thirteen times the simulator's 50 nT magnetometer noise. A magnetometer inside a 6U body will therefore see a bias of hundreds of nanotesla from the spacecraft itself and must be calibrated in flight (S4 describes the calibration) or placed on a boom.

### 13.4.3 Verifying magnetic cleanliness

Residual dipole is verified by test. The usual methods are a swing or rotation test in a Helmholtz coil facility, measuring the field around the spacecraft at several distances and fitting a dipole, and unit-level screening of wheels, batteries and valves before integration. Analysis contributes the current-loop budget: the area enclosed by each array string and its return, multiplied by its current, gives its dipole, and a back-wired array (return conductor routed under its own string) cancels most of it. For a CubeSat the swing test is cheap and the dominant uncertainty is the array, which is tested deployed. The verification line is in Chapter 16.

---

## 13.5 Storm-time field and magnetometer errors

### 13.5.1 External fields

The magnetosphere and ionosphere carry currents that add fields not in IGRF. Three matter at 500 km in a polar orbit:

- the **ring current**, a westward current of trapped ions at a few Earth radii, which during storms depresses the horizontal field at low latitudes (the depression is what the Dst index measures);
- **field-aligned currents** that connect the magnetosphere to the auroral ionosphere, which a satellite crossing the auroral oval records as a transverse field perturbation that grows with geomagnetic activity;
- **ionospheric currents**, above all the auroral electrojets, whose field ECSS-E-ST-10-04 puts at several hundred nanotesla at the ground or in low orbit during disturbed periods (Chapter 2) [ECSS-E-ST-10-04].

The polar orbit takes EOSAT-1 across the auroral zones 56 times a day (Chapter 9), so field-aligned current signatures are a routine feature of its magnetometer data. They grow with geomagnetic activity, and the Kp index is the quick measure of that activity (Chapter 1).

### 13.5.2 Effect on a magnetometer attitude solution

A field perturbation $\delta\mathbf B$ perpendicular to the model field rotates the measured vector by about $|\delta\mathbf B_\perp|/|\mathbf B|$ radians. For TRIAD with the magnetometer as one of the two vectors, the attitude error about the axis perpendicular to both vectors is of the same order. The same small-angle estimate applies to noise and to uncalibrated bias. Table 13.5 applies it to the error sources.

**Table 13.5** — Magnetometer-induced direction error at the extremes of the IGRF-14 field along the EOSAT-1 track.

| Perturbation | At $\lvert B\rvert_\mathrm{max}$ = 51.76 µT | At $\lvert B\rvert_\mathrm{min}$ = 18.33 µT |
|---|---|---|
| 50 nT (simulator magnetometer noise, 1σ) | 0.055° | 0.156° |
| 500 nT (storm-time perturbation, assumed) | 0.55° | 1.56° |

*[Source: computed, `analysis/ch13_mtq_authority.py`; 500 nT is an assumed perturbation for a disturbed auroral crossing, of the order of the several hundred nanotesla that ECSS-E-ST-10-04 gives for the electrojet field in disturbed periods (Chapter 2).]*

The storm row exceeds the noise row by a factor of ten, and both are far above the NOMINAL pointing requirement. The practical conclusions are that a magnetometer is a coarse sensor in a polar orbit whatever the model, that its attitude solutions in safe modes should be expected to wander by a degree or so during auroral crossings in disturbed conditions, and that FDIR checks comparing magnetometer and star-tracker attitude need thresholds of several degrees with persistence filters, or they will trip in every storm.

### 13.5.3 How often?

The GFZ Kp series gives the frequency. For an analogue of EOSAT-1's two-year active phase on the declining side of a solar cycle, the same phase of Cycle 24 (20 February 2016 to 20 February 2018, shifted by the 10.5 years between the Cycle 24 and Cycle 25 maxima), the record holds the counts in Table 13.6.

**Table 13.6** — Days with a maximum 3-hour Kp at or above each level, GFZ Kp series.

| Window | Days | Kp ≥ 5 (G1) | Kp ≥ 6 (G2) | Kp ≥ 7 (G3) | Kp ≥ 8 (G4) | Kp ≥ 9 (G5) |
|---|---|---|---|---|---|---|
| 2016-02-20 to 2018-02-20 (Cycle 24 analogue) | 731 | 74 | 17 | 3 | 1 | 0 |
| 1957–2025 | 25 202 | 3 809 | 1 427 | 523 | 175 | 20 |
| 2024 | 366 | 36 | 22 | 13 | 6 | 1 |

*[Source: computed, `analysis/ch13_mtq_authority.py` from the GFZ Kp file [GFZ-KP]; G-levels mapped from Kp as in the NOAA scales [SWPC-SCALES]; Kp thresholds applied to the 5o, 6o, ... values.]*

On the analogue, EOSAT-1 should expect a G1-or-greater day about once every ten days, a handful of G3 days and perhaps one G4 day in its active phase. The 2024 row shows how much a single year near maximum can exceed that: 13 days at G3 or above, including the G5 storm of May 2024 that Chapter 14 uses for drag.

### 13.5.4 Storms and the magnetorquers

Storm-time perturbations of a few hundred nanotesla change the magnetorquer torque by about 1 % and do not affect momentum management. B-dot detumbling is equally insensitive. The magnetic storm matters to EOSAT-1's attitude through the sensor, through the atmosphere it heats (Chapter 14, larger aerodynamic torque and drag) and through the energetic particles that sometimes accompany it (Chapters 4 and 7). It does not matter through the actuators.

---

## 13.6 Worked example: EOSAT-1 magnetic torques

### 13.6.1 Inputs

- Orbit: the EOSAT-1 TLE (`orbit.yaml`), epoch 2026-08-20 12:00 UTC, propagated with SGP4 for 24 hours at 30 s.
- Field: IGRF-14 to degree 13 with secular variation, at decimal year 2026.634 [NOAA-IGRF]; the simulator's dipole ($B_0$ 31.2 µT at 6378.137 km, pole at colatitude 9.41°, longitude −72.7°, `smo_common/attitude.py`).
- Attitude: NOMINAL, body frame locked to the orbit frame (`geometry.yaml`).
- Actuators and disturbances (`aocs.yaml`): three magnetorquers of 1.6 A·m²; residual dipole [0.008, −0.005, 0.006] A·m²; drag area 0.06 m², centre-of-pressure offset 0.03 m, $C_D$ 2.2, configured density 2.0 × 10⁻¹² kg/m³; inertia diagonal 0.180, 0.150, 0.060 kg·m².
- Density for comparison: NRLMSIS 2.1 along the track for F10.7 = 70, 140 and 200 sfu with Ap = 15 `[EXTENSION X-5]`.

### 13.6.2 Method and results

**Step 1: field along the track.** IGRF-14 gives $|B|$ from 18.33 to 51.76 µT. The simulator's dipole gives 24.90 to 50.06 µT. The simulator field is reversed in sign everywhere (mean angle to IGRF 171.3°).

**Step 2: model error.** With the sign corrected, the dipole's direction error is 8.73° mean, 10.67° RMS and 35.08° worst; its magnitude error is 6.34 µT RMS and 18.19 µT worst, and its relative error is largest in the SAA (ratio 1.815).

**Step 3: magnetorquer authority.** $\tau_\mathrm{max} = 1.6|B|$ ranges from 2.93 × 10⁻⁵ to 8.28 × 10⁻⁵ N·m. For momentum along Z the mean available dump torque falls to 2.58 × 10⁻⁵ N·m, and the field lies within 30° of Z for 55.2 % of the day.

**Step 4: residual-dipole torque.** $|\mathbf m_\mathrm{res}\times\mathbf B|$ ranges from 4.2 × 10⁻⁸ to 5.20 × 10⁻⁷ N·m.

**Step 5: comparison.** The minimum rod torque exceeds the maximum residual-dipole torque by a factor of 56, and the mean rod torque exceeds the largest aerodynamic estimate (2.34 × 10⁻⁷ N·m at the configured density) by a factor of 248.

### 13.6.3 Sanity checks

- The pole/equator ratio of the degree-1 field is exactly 2 at equal radius (47 240.7 / 23 620.3 nT), as the dipole formula requires.
- The residual torque maximum, 5.20 × 10⁻⁷ N·m, matches the `aocs.yaml` comment (≈ 5 × 10⁻⁷ N·m) and lies below the bound $|\mathbf m||\mathbf B|_\mathrm{max}$ = 5.79 × 10⁻⁷ N·m, as it must.
- The rod torque at 30 µT, 4.8 × 10⁻⁵ N·m, matches `aocs.yaml` and lies inside the computed range.
- The dipole's direction error equals that of the IGRF-14 degree-1 term to within 0.01°, which shows the error comes from truncating the field at degree 1; the simulator's constants are fitted correctly.
- The independent IGRF code (`ppigrf`) agrees with the book's synthesis to 0.11 nT.

### 13.6.4 Design-review findings

**D3-DR-10: the simulator's geomagnetic field has the opposite sign to Earth's, and its dipole is 5.4 % strong.** `smo_common.attitude.igrf_dipole_eci` uses a dipole axis through the north geomagnetic pole with positive strength. Every simulated field vector is reversed relative to IGRF-14 (171.3° mean angle along the day), and the dipole strength corresponds to 31 302 nT at the IGRF reference radius against 29 706.9 nT for 2026. Simulated control is unaffected because B-dot, the cross-product dump and a self-consistent TRIAD are all even in $\mathbf B$; magnetometer telemetry signs, ground comparisons with IGRF and any hardware-in-the-loop work are affected. Options: (a) reverse the sign of the dipole (or of $B_0$) and set $B_0$ to the IGRF-14 value at the configured epoch, a two-line change with no effect on the control loops; (b) replace the dipole with IGRF-14, which also gives the simulator its SAA and makes the magnetometer and the radiation models of Chapters 2–3 consistent (PLAN Q7); (c) keep the model and document the reversal in the AOCS manual and in every exercise that uses magnetometer telemetry. Recommendation: (a) at once and (b) in the next simulator release. Owner: simulator (editor), with S4 informed.

**D3-DR-11: the configured aerodynamic-torque density belongs to the retired 450 km orbit.** `aocs.yaml disturbances.rho_kgm3` = 2.0 × 10⁻¹² kg/m³ is 1.80 times the NRLMSIS 2.1 orbit average at F10.7 = 200 and about four times the average at F10.7 = 140. The simulator overstates aerodynamic torque, which is conservative for wheel loading and does not change any design decision here, because the rods exceed the larger torque by a factor of 248. Options: (a) keep the value as a deliberate conservative bound and say so in the comment; (b) set it to the high case, 1.4 × 10⁻¹² kg/m³ (the global mean at F10.7 = 200 at 513 km, EOSAT1_EXTENSIONS X-9), with a note; (c) make it follow the solar-activity case of the scenario. Recommendation: (b), with S4 owning the value. The drag area in the same block (0.06 m²) differs from the orbit model's 0.07 m², and both are below the body ram face; S5 owns that finding (EOSAT1_SERIES_BASELINE) and Chapter 14 shows its effect on drag.

### 13.6.5 Requirements written from the analysis

The analysis gives four lines for the environment specification (Appendix D):

- The geomagnetic field for attitude analysis shall be IGRF-14 to degree 13 with its 2025–2030 secular variation; the field magnitude along the EOSAT-1 orbit lies between 18.3 and 51.8 µT.
- Any onboard field model used as an attitude reference in modes finer than COARSE_SUN shall be IGRF-14 or WMM2025 to at least degree 10.
- The residual magnetic dipole of the spacecraft in flight configuration shall not exceed 2 % of the magnetorquer capability scaled by the field ratio, 0.011 A·m², verified by swing test.
- Magnetometer-based FDIR consistency checks shall tolerate direction differences of at least 2° for up to one auroral crossing (about 20 minutes) without action.

---

## 13.7 Summary

IGRF-14 gives the field EOSAT-1 flies through: 18.3 to 51.8 µT along the orbit, weakest in the South Atlantic Anomaly, rotating in the body X–Z plane about twice per orbit. The simulator's tilted dipole reproduces the gross pattern but has its sign reversed, is 5.4 % strong, misses the SAA and errs in direction by 8.7° on average and 35° at worst; the direction error is the truncation error of any dipole. The 1.6 A·m² magnetorquers provide 2.9 × 10⁻⁵ to 8.3 × 10⁻⁵ N·m, more than a hundred times every disturbance, but cannot dump momentum stored along the field, which in this orbit makes zenith-axis momentum the slowest to remove. The residual dipole of 0.011 A·m² produces up to 5.2 × 10⁻⁷ N·m and biases an internal magnetometer by hundreds of nanotesla. Storm-time field perturbations degrade magnetometer attitude by up to about 1.6° in the weak-field regions and should be expected about once every ten days on the declining side of the cycle. The design review receives findings on the simulator's field sign and strength and on its outdated aerodynamic density.

---

## Problems

**13.1** A single 1.6 A·m² magnetorquer is perpendicular to the field at the geomagnetic equator at 506 km altitude. Using the IGRF-14 degree-1 field for 2026, find the field and the torque.

**13.2** From the data of `analysis/ch13_igrf_vs_dipole.py`, state the RMS vector, magnitude and direction errors of the simulator dipole (sign corrected) against IGRF-14 over one day. Which of the three matters most for (a) magnetometer-based attitude determination and (b) magnetorquer sizing?

**13.3** A residual-dipole requirement states that the worst-case residual torque shall not exceed 1 % of the minimum magnetorquer torque along the orbit. Using the IGRF-14 field extremes, find the allowed residual dipole for EOSAT-1 and compare it with the configured value.

**13.4** During an auroral crossing in a G3 storm the magnetometer sees an unmodelled 500 nT field perpendicular to the IGRF vector. Estimate the TRIAD attitude error at the strongest and weakest fields on the EOSAT-1 track.

**13.5** Explain why momentum dumping is weakest when the field is parallel to the stored momentum. For each EOSAT-1 body axis, what fraction of the day does the field lie within 30° of that axis?

**13.6** Compare the configured aerodynamic-torque density with the NRLMSIS 2.1 orbit average at F10.7 = 200. If the aerodynamic torque at F10.7 = 200 were entirely secular, how many orbits and days would it take to load one 0.030 N·m·s wheel?

**13.7** The simulator's magnetometer has 50 nT (1σ) white noise. What is the 1σ direction error it produces at the weakest field on the track?

**13.8** Using the IGRF-14 secular variation, find the change in the dipole field strength and the movement of the geomagnetic pole between the TLE epoch (2026.634) and the end of the three-year design life (2029.634).

**Answers.** 13.1 23.62 µT; 3.78 × 10⁻⁵ N·m. 13.2 Vector 8.97 µT, magnitude 6.34 µT, direction 10.67° RMS; (a) the direction error, (b) the magnitude error (torque scales with $|B|$). 13.3 0.0057 A·m²; the configured 0.0112 A·m² is 1.97 times the allowance. 13.4 0.55° at 51.76 µT, 1.56° at 18.33 µT. 13.5 The torque $\mathbf m\times\mathbf B$ has no component along $\mathbf B$; X 15.5 %, Y 0 %, Z 55.2 %. 13.6 1.80 times; 41 orbits, 2.7 days. 13.7 0.16°. 13.8 −48.5 nT (−0.16 %); 0.12°.

*[Source: `analysis/ch13_problems.py`, NUMBERS_ch13 rows P13.1–P13.8.]*
