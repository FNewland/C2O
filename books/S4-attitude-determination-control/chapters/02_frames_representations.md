# Chapter 2 — Reference frames, time and attitude representations

> **Recommended background.** Linear algebra (orthogonal matrices, eigenvectors) and the vector kinematics of a first dynamics course; MIT OpenCourseWare 16.07, Lectures 25 to 27, cover the rotation material at that level [MIT-1607-2009]. Solà's open tutorial on quaternion kinematics is the best free account of the conventions problem treated in Section 2.4 [SOLA-2017].

Every number an AOCS computes is a component of a vector in some frame, and every attitude is a rotation between two frames. Most of the sign errors that reach a spacecraft in orbit come from this chapter's subject: a quaternion published in one convention and read in another, a direction cosine matrix transposed by mistake, a sensor alignment matrix applied in the wrong direction, an Earth-fixed vector rotated with the wrong sense of the Earth's rotation. These errors are invisible in a simulation that makes the same mistake everywhere, and they surface only at the first polarity test or, worse, at the first attitude acquisition in orbit.

The chapter defines the frames used in attitude work and the time scales behind them, then treats the four representations an AOCS engineer meets daily (direction cosine matrix, Euler angles, quaternion and rotation vector) and the modified Rodrigues parameters used in some control laws. It defines the attitude error the controller and the estimator act on, and it ends by stating the EOSAT-1 quaternion convention completely, once, in the form every later chapter uses. The two worked examples compute EOSAT-1's nominal attitude quaternion at a given epoch by two independent routes and quantify the small-angle approximation of the attitude error.

## Learning objectives

By the end of this chapter, you will be able to:

1. Define the inertial, Earth-fixed, orbit (LVLH) and body frames used for a spacecraft in low Earth orbit and convert vectors between them.
2. Convert between direction cosine matrix, Euler angles, Euler axis and angle, quaternion, rotation vector and modified Rodrigues parameters, and state each one's singularities and computational cost.
3. State a quaternion convention completely (component order, product rule, active or passive meaning, frame mapping) and translate between conventions without sign errors.
4. Compute the attitude error between two attitudes, its small-angle vector and the error of that approximation.

---

## 2.1 Frames used in attitude work

A **frame** here means a right-handed set of three orthonormal unit vectors, together with an origin where position matters. Attitude work cares mostly about directions, so the origin rarely enters. A vector $\mathbf{v}$ has components $\mathbf{v}_A$ in frame $A$ and $\mathbf{v}_B$ in frame $B$, and the two sets are related by a $3\times3$ matrix, $\mathbf{v}_B=\mathbf{C}_{BA}\mathbf{v}_A$. The subscript order reads "to $B$ from $A$", and composition chains the subscripts: $\mathbf{C}_{CA}=\mathbf{C}_{CB}\mathbf{C}_{BA}$. This book uses that notation throughout.

### 2.1.1 Inertial frames and the time scales behind them

An inertial frame is one in which Newton's laws hold without fictitious forces. For attitude work near the Earth the practical inertial frame is the **Earth-centred inertial** (ECI) frame: origin at the Earth's centre, $z$ along the Earth's rotation axis, $x$ towards the vernal equinox. The precise realisations differ in how the axis and the equinox are defined. The J2000 frame uses the mean equator and equinox of 1 January 2000, 12:00 TT; the Geocentric Celestial Reference Frame (GCRF) is the modern realisation tied to distant radio sources and agrees with J2000 to well under an arcsecond. The **true equator, mean equinox** (TEME) frame is the frame in which the SGP4 orbit propagator returns its positions; it uses the equator of date, so it differs from J2000 by the precession and nutation accumulated since 2000, which amount to a fraction of a degree by 2026.

The difference between these frames matters for a star tracker, whose catalogue is given in the celestial frame and whose output is an attitude in that frame, and it matters for comparing an on-board attitude with a ground-computed one. It does not matter for nadir pointing, which depends only on the relative geometry of the orbit and the spacecraft. The EOSAT-1 simulator propagates its orbit with SGP4 and uses the TEME output directly as its ECI frame for every model, which keeps the simulation consistent at the cost of a fixed offset from J2000 that a real star-tracker interface would have to remove [EOSAT1-SIM]. This book follows the simulator and calls that frame ECI.

Time enters attitude work through the orbit, the Earth's rotation and the Sun's position. International Atomic Time (TAI) is a uniform atomic scale. Terrestrial Time (TT) is offset from TAI by a fixed amount and is the argument of planetary and solar ephemerides. Coordinated Universal Time (UTC) runs at the TAI rate but is kept close to the Earth's rotation by inserting leap seconds, so UTC differs from TAI by an integer number of seconds. UT1 is the time defined by the Earth's actual rotation angle and is the argument of sidereal time; it differs from UTC by less than a second. On board, the spacecraft clock is a further scale with its own drift, which the series baseline sets at 12 ppm, about 1.04 s per day [EOSAT1-BASELINE]. A one-second error in the time used to compute the Earth's rotation angle rotates every Earth-fixed vector by 15 arcseconds, the size of the configured star-tracker misalignment; the AOCS therefore needs its time to well under a second whenever it uses an Earth-fixed model.

### 2.1.2 The Earth-fixed frame and sidereal time

The **Earth-centred, Earth-fixed** (ECEF) frame rotates with the Earth: $z$ along the rotation axis, $x$ through the Greenwich meridian in the equatorial plane. The International Terrestrial Reference Frame (ITRF) is its precise realisation. Ground stations, the geomagnetic field model and the atmosphere model are all defined in ECEF, so the AOCS converts between ECEF and ECI continually. To the accuracy of an attitude model the conversion is a single rotation about $z$ by the Greenwich mean sidereal time angle $\theta_G$:

$$\mathbf{r}_{ECEF}=\mathbf{R}_3(\theta_G)\,\mathbf{r}_{ECI},$$

where $\mathbf{R}_3(\theta)$ is the elementary frame rotation of Section 2.2. Polar motion and the difference between mean and apparent sidereal time are below a few arcseconds and are neglected here. The EOSAT-1 propagator computes $\theta_G$ from the UT1 Julian date $J$ with the polynomial

$$\theta_G=280.46061837^\circ+360.98564736629^\circ\,(J-2451545.0)+0.000387933^\circ\,T^2-\frac{T^3}{38710000}{}^\circ,$$

where $T$ is the number of Julian centuries since J2000 [EOSAT1-SIM]. At the EOSAT-1 mission epoch, 20 August 2026 at 12:00 UTC, this gives $\theta_G=148.838225^\circ$, identical to the value computed by the open-source SGP4 library's own sidereal-time function [SGP4-PY]. The linear coefficient implies an Earth rotation rate of 0.004178075 ° s⁻¹ relative to the stars.

The simulator also recovers $\theta_G$ from a position and its longitude, through `gmst_from_position`: the right ascension of the sub-satellite point minus its east longitude. Longitude is the same in geocentric and geodetic coordinates, so the recovery is exact; repeated for every 30 s of the first orbit, the round trip from $\theta_G$ to longitude and back agrees to $8.9\times10^{-16}$ rad, which is rounding error (`analysis/ch02_frames_quaternions.py`).

### 2.1.3 Orbit frames: LVLH and the EOSAT-1 nominal frame

An Earth-pointing spacecraft is best described relative to a frame that follows its orbit. The **local vertical, local horizontal** (LVLH) frame, as defined in `smo_common.attitude.lvlh_dcm`, has its $z$ axis towards nadir, its $y$ axis along the negative orbit normal, and its $x$ axis completing the right-handed set [EOSAT1-SIM]:

$$\hat{\mathbf{z}}_L=-\frac{\mathbf{r}}{|\mathbf{r}|},\qquad \hat{\mathbf{y}}_L=-\frac{\mathbf{r}\times\mathbf{v}}{|\mathbf{r}\times\mathbf{v}|},\qquad \hat{\mathbf{x}}_L=\hat{\mathbf{y}}_L\times\hat{\mathbf{z}}_L.$$

In a circular orbit $\hat{\mathbf{x}}_L$ is exactly along the velocity; in EOSAT-1's near-circular orbit (eccentricity 0.00012) it is within a few hundredths of a degree of it. The rows of $\mathbf{C}_{LI}$ are the three unit vectors expressed in ECI. The LVLH frame rotates relative to ECI at the orbit rate $n$ about the orbit normal, which is $-\hat{\mathbf{y}}_L$; at 513 km $n=1.1037\times10^{-3}$ rad s⁻¹, or 0.0632 ° s⁻¹.

EOSAT-1's nominal attitude is not LVLH itself. The configuration ruling Q4 places the imager on −Z and the zenith star tracker, the body-mounted cells and the GPS antenna on +Z, and makes +Y the positive orbit normal so that the solar-array drive axis lies along it [EOSAT1-CFG]. The nominal body frame is therefore LVLH turned by 180° about $x$:

$$\mathbf{C}_{BI}^{nom}=\mathbf{C}_{BL}\,\mathbf{C}_{LI},\qquad \mathbf{C}_{BL}=\begin{bmatrix}1&0&0\\0&-1&0\\0&0&-1\end{bmatrix},$$

which is `BODY_FROM_LVLH` in `aocs_basic.py`. Figure 2.1 shows the two frames around the orbit. The code comment records that an earlier phase of the simulator used LVLH itself as the body target, which put the imager on the zenith side; the 180° turn is the correction.

![Figure 2.1](figures/out/fig_S4_02_1_frames.png)

**Figure 2.1** — The LVLH frame (orange) and the EOSAT-1 body frame in NOMINAL (blue) at six points of the orbit, drawn in the orbit plane with the altitude exaggerated. The two frames share the $x$ axis; the body $Z$ axis points to the zenith where LVLH $z$ points to nadir, and the body $Y$ axis (orbit normal) comes out of the page where LVLH $y$ goes into it. Both frames turn once per orbit relative to ECI.

*[Source: EOSAT1-SIM `smo_common.attitude.lvlh_dcm`, `aocs_basic.BODY_FROM_LVLH`]*

### 2.1.4 Body and unit frames, alignment matrices

The **body frame** is fixed to the spacecraft structure and defined on its drawings; for EOSAT-1 it is the frame of the 6U envelope with the axes of Section 2.1.3. Every sensor and actuator has its own **unit frame**, in which its measurements or commands are expressed, and an **alignment matrix** $\mathbf{C}_{UB}$ that maps body components to unit components. A star tracker reports the attitude of its own frame, whose $z$ axis is the boresight; a magnetometer reports the field along its three sensing axes; a wheel accepts a torque about its spin axis.

For ST2, whose boresight in the body frame is $(0, 0.7071, 0.7071)$, a tracker frame with $x$ along body $X$ gives

$$\mathbf{C}_{S_2B}=\begin{bmatrix}1&0&0\\0&0.7071&-0.7071\\0&0.7071&0.7071\end{bmatrix},$$

whose third row is the boresight and whose rows form a right-handed orthonormal set. The tracker's measured attitude is $\mathbf{C}_{S_2I}$, and the body attitude follows as $\mathbf{C}_{BI}=\mathbf{C}_{S_2B}^{T}\mathbf{C}_{S_2I}$. The nominal alignment matrices come from the drawings; the actual ones differ by the mounting misalignment, which `aocs.yaml` sets at 15″ for each tracker [EOSAT1-CFG], and are measured during integration and refined in orbit (Chapters 14 and 15). Applying an alignment matrix in the wrong direction (using $\mathbf{C}_{UB}$ where $\mathbf{C}_{BU}$ is needed) is invisible for a matrix close to the identity and catastrophic for a canted unit such as ST2, where it turns a +45° cant into a −45° one.

### 2.1.5 The Sun direction and the β angle

Sun sensors, the star-tracker exclusion test, the solar-pressure torque and the safe attitude all need the Sun's direction in ECI. At the accuracy an attitude model needs, a low-precision series in the days $n=J-2451545.0$ since J2000 is enough. The EOSAT-1 propagator computes the Sun's mean longitude $L=280.460^\circ+0.9856474^\circ n$, its mean anomaly $g=357.528^\circ+0.9856003^\circ n$, the ecliptic longitude $\lambda=L+1.915^\circ\sin g+0.020^\circ\sin2g$ and the obliquity $\varepsilon=23.439^\circ-0.0000004^\circ n$, and from them the unit vector

$$\hat{\mathbf{s}}_{I}=\begin{bmatrix}\cos\lambda\\\sin\lambda\cos\varepsilon\\\sin\lambda\sin\varepsilon\end{bmatrix}$$

[EOSAT1-SIM]. This book's scripts use the same series so that their geometry matches the simulator's. The **β angle** is the elevation of the Sun above the orbit plane, $\beta=\arcsin(\hat{\mathbf{s}}\cdot\hat{\mathbf{h}})$ with $\hat{\mathbf{h}}$ the orbit normal. It sets the eclipse fraction, the sun angles on EOSAT-1's faces and the star trackers' sun geometry. For EOSAT-1 β is negative all year, between −20.8° and −31.2° [O1], so the Sun stays on the −Y side of the spacecraft in the nominal attitude, and ST2's cant towards +Y keeps it on the shaded side.

---

## 2.2 Direction cosine matrices

### 2.2.1 Properties and elementary rotations

The entries of $\mathbf{C}_{BA}$ are the cosines of the angles between the axes of the two frames: row $i$ is the $i$-th axis of $B$ expressed in $A$, and column $j$ is the $j$-th axis of $A$ expressed in $B$. The matrix is orthogonal with determinant +1:

$$\mathbf{C}\mathbf{C}^{T}=\mathbf{I},\qquad \det\mathbf{C}=+1,\qquad \mathbf{C}_{AB}=\mathbf{C}_{BA}^{-1}=\mathbf{C}_{BA}^{T}.$$

Nine numbers carry three degrees of freedom, so six constraints tie them together. A DCM is unambiguous, has no singularities and transforms a vector with nine multiplications, which makes it the representation of choice for applying an attitude. Its disadvantages are its size and the work needed to keep it orthogonal when it is integrated numerically.

The **elementary rotations** turn a frame by an angle $\theta$ about one of its own axes. In the passive form used in this book, which maps components in the old frame to components in the new one,

$$\mathbf{R}_1(\theta)=\begin{bmatrix}1&0&0\\0&\cos\theta&\sin\theta\\0&-\sin\theta&\cos\theta\end{bmatrix},\quad
\mathbf{R}_2(\theta)=\begin{bmatrix}\cos\theta&0&-\sin\theta\\0&1&0\\\sin\theta&0&\cos\theta\end{bmatrix},\quad
\mathbf{R}_3(\theta)=\begin{bmatrix}\cos\theta&\sin\theta&0\\-\sin\theta&\cos\theta&0\\0&0&1\end{bmatrix}.$$

These are the transposes of the "active" rotation matrices found in many mathematics texts, which rotate a vector within a fixed frame. Both conventions are correct; mixing them is the error. EOSAT-1's $\mathbf{C}_{BL}$ is $\mathbf{R}_1(180^\circ)$, as substitution confirms.

### 2.2.2 Composition and the order of rotations

Rotations do not commute. Turning a frame first about $z$ by $\psi$, then about the new $y$ by $\theta$, then about the newest $x$ by $\phi$, gives

$$\mathbf{C}=\mathbf{R}_1(\phi)\,\mathbf{R}_2(\theta)\,\mathbf{R}_3(\psi),$$

with the first rotation on the right. Reversing the order gives a different matrix unless the angles are small. The rule that follows is to compose DCMs by chaining subscripts, $\mathbf{C}_{CA}=\mathbf{C}_{CB}\mathbf{C}_{BA}$, and never by reasoning about which rotation "comes first", because the answer to that question depends on whether one thinks of rotating frames or vectors.

---

## 2.3 Euler angles

### 2.3.1 Sequences and gimbal lock

Any attitude can be produced by three successive rotations about coordinate axes, provided no two successive axes are the same. There are twelve such sequences: six that use three different axes (1-2-3, 3-2-1 and so on, sometimes called Tait–Bryan or Cardan angles) and six that repeat the first axis (3-1-3, 3-2-3 and so on, the classical Euler angles). The angles are intuitive, which is their value: a roll, pitch and yaw can be read on a display and set by hand.

Every three-angle set has a singularity. For the 3-2-1 sequence $(\psi,\theta,\phi)$ the angle rates follow from the body angular velocity $\boldsymbol{\omega}$ through

$$\begin{bmatrix}\dot\phi\\\dot\theta\\\dot\psi\end{bmatrix}=\frac{1}{\cos\theta}\begin{bmatrix}\cos\theta&\sin\phi\sin\theta&\cos\phi\sin\theta\\0&\cos\phi\cos\theta&-\sin\phi\cos\theta\\0&\sin\phi&\cos\phi\end{bmatrix}\boldsymbol{\omega},$$

which divides by $\cos\theta$. At $\theta=\pm90^\circ$ the first and third rotation axes coincide, only their sum or difference is defined, and a finite body rate demands infinite angle rates. This is **gimbal lock**, named after the mechanical gimbals of early inertial platforms, which physically lost a degree of freedom in the same configuration. Figure 2.2 shows how the angle rates grow as the pitch approaches 90°; above 80° they exceed six times the body rate. An AOCS that integrates Euler angles, or controls on them, must either keep away from the singularity or switch sequences, and both options add logic that a quaternion does not need.

![Figure 2.2](figures/out/fig_S4_02_2_gimbal_lock.png)

**Figure 2.2** — Euler-angle rates of a 3-2-1 sequence per unit body rate about the body $z$ axis, at zero roll, as a function of pitch. The yaw rate grows as $1/\cos\theta$ and the roll rate as $\tan\theta$; both are unbounded at 90°.

*[Source: derived in the text; drawn by `figures/scripts/fig_S4_02_2_gimbal_lock.py`]*

### 2.3.2 Roll, pitch and yaw for a nadir pointer

For an Earth-pointing spacecraft, roll, pitch and yaw are conventionally the 3-2-1 angles of the body frame relative to the orbit frame: roll about the velocity axis, pitch about the orbit normal, yaw about the local vertical. Measured from LVLH, EOSAT-1's nominal attitude has a roll of 180° and zero pitch and yaw, because $\mathbf{C}_{BL}=\mathbf{R}_1(180^\circ)$. That is an awkward place to put a set of small-angle error coordinates, so the natural reference for EOSAT-1's roll, pitch and yaw errors is the nominal body frame itself, in which the nominal attitude is the origin and a pitch error is a rotation about body $Y$, the orbit normal. Chapter 3 linearises the attitude dynamics in these coordinates, and Chapter 11 uses them for the pointing budget. The pitch singularity at ±90° is far from any EOSAT-1 operating point except a large slew, which is handled with quaternions.

---

## 2.4 Euler axis, quaternions and the rotation vector

### 2.4.1 Euler's theorem and the axis–angle pair

Euler's rotation theorem states that any change of orientation of a rigid body with one point fixed is a single rotation about some axis through that point. Any DCM can therefore be written in terms of a unit vector $\hat{\mathbf{e}}$ (the Euler axis, which has the same components in both frames because it is the one direction the rotation leaves unchanged) and an angle $\Phi$:

$$\mathbf{C}=\cos\Phi\,\mathbf{I}+(1-\cos\Phi)\,\hat{\mathbf{e}}\hat{\mathbf{e}}^{T}-\sin\Phi\,[\hat{\mathbf{e}}\times],$$

where $[\hat{\mathbf{e}}\times]$ is the skew-symmetric matrix that forms a cross product. The axis is the eigenvector of $\mathbf{C}$ with eigenvalue 1, and the angle follows from the trace, $\cos\Phi=(\mathrm{tr}\,\mathbf{C}-1)/2$. The **rotation vector** $\boldsymbol{\phi}=\Phi\hat{\mathbf{e}}$ packs the pair into three numbers. It is singular at $\Phi=2\pi$ (and ambiguous for $\Phi$ near $\pi$), but it is the natural description of a small rotation and of the rotation accumulated over one integration step.

### 2.4.2 Quaternion algebra and the two product conventions

The **attitude quaternion** packs the axis and angle into four numbers with one constraint. In EOSAT-1's scalar-last order,

$$\mathbf{q}=\begin{bmatrix}\mathbf{q}_v\\q_w\end{bmatrix}=\begin{bmatrix}\hat{\mathbf{e}}\sin(\Phi/2)\\\cos(\Phi/2)\end{bmatrix},\qquad |\mathbf{q}|=1.$$

The half angle has a consequence that confuses newcomers: $\mathbf{q}$ and $-\mathbf{q}$ describe the same attitude, because changing $\Phi$ by $2\pi$ changes the sign of every component. The set of unit quaternions covers the set of attitudes twice. In terms of the components, the DCM is

$$\mathbf{C}(\mathbf{q})=(q_w^2-\mathbf{q}_v^{T}\mathbf{q}_v)\,\mathbf{I}+2\,\mathbf{q}_v\mathbf{q}_v^{T}-2q_w[\mathbf{q}_v\times],$$

which is quadratic in $\mathbf{q}$ and therefore the same for $\mathbf{q}$ and $-\mathbf{q}$. This is EOSAT-1's `quat_to_dcm`, which maps ECI components to body components [EOSAT1-SIM].

Quaternions compose by a product. Writing $\mathbf{p}=[\mathbf{p}_v;p_w]$, the **Hamilton product** is

$$\mathbf{p}\otimes\mathbf{q}=\begin{bmatrix}p_w\mathbf{q}_v+q_w\mathbf{p}_v+\mathbf{p}_v\times\mathbf{q}_v\\p_wq_w-\mathbf{p}_v^{T}\mathbf{q}_v\end{bmatrix},$$

which follows from Hamilton's rule $ij=k$ for the imaginary units. The alternative product, used in the JPL and Shuster convention, changes the sign of the cross-product term, which is equivalent to Hamilton's product with the operands swapped: $\mathbf{p}\otimes_{JPL}\mathbf{q}=\mathbf{q}\otimes\mathbf{p}$. Solà gives a careful account of the history of the two conventions and of the errors that arise from mixing them [SOLA-2017].

The product rule and the meaning of $\mathbf{C}(\mathbf{q})$ together fix the composition rule. With the Hamilton product and the passive DCM above,

$$\mathbf{C}(\mathbf{p}\otimes\mathbf{q})=\mathbf{C}(\mathbf{q})\,\mathbf{C}(\mathbf{p}),$$

so the order of quaternions in a product is the reverse of the order of the corresponding DCMs. For EOSAT-1's nominal attitude, $\mathbf{C}_{BI}=\mathbf{C}_{BL}\mathbf{C}_{LI}$ corresponds to $\mathbf{q}_{BI}=\mathbf{q}_{LI}\otimes\mathbf{q}_{BL}$. With the JPL product the two orders agree, $\mathbf{C}(\mathbf{p}\otimes_{JPL}\mathbf{q})=\mathbf{C}(\mathbf{p})\mathbf{C}(\mathbf{q})$, a property that made the convention attractive to the JPL and NASA Goddard attitude community. Neither choice is wrong. The script `analysis/ch02_frames_quaternions.py` confirms the EOSAT-1 rule numerically for two arbitrary quaternions (residual $2\times10^{-16}$) and confirms that the simulator's `quat_mult` is the Hamilton product (residual $1.3\times10^{-16}$).

The inverse of a unit quaternion is its conjugate, $\mathbf{q}^{-1}=[-\mathbf{q}_v;q_w]$, and the quaternion of a rotation by $\Phi$ about a coordinate axis has only that axis's vector component and the scalar. A Hamilton product costs 16 multiplications and 12 additions against 27 and 18 for a DCM product, and a quaternion is renormalised by one division by its norm, against the Gram–Schmidt work needed to re-orthogonalise a DCM. For these reasons, and because a unit quaternion has no singularity, the quaternion is the representation EOSAT-1 integrates, estimates and controls.

### 2.4.3 From quaternion to DCM and back

The DCM of a quaternion is the formula of Section 2.4.2. The inverse is less direct, because four quaternion components have to be extracted from nine matrix entries and the obvious formulas divide by a component that may be small. From the diagonal and the trace,

$$4q_w^2=1+\mathrm{tr}\,\mathbf{C},\qquad 4q_x^2=1+2C_{11}-\mathrm{tr}\,\mathbf{C},\qquad 4q_y^2=1+2C_{22}-\mathrm{tr}\,\mathbf{C},\qquad 4q_z^2=1+2C_{33}-\mathrm{tr}\,\mathbf{C},$$

and from the off-diagonal terms, with the passive convention of this book,

$$4q_wq_x=C_{23}-C_{32},\quad 4q_wq_y=C_{31}-C_{13},\quad 4q_wq_z=C_{12}-C_{21},$$

$$4q_xq_y=C_{12}+C_{21},\quad 4q_xq_z=C_{13}+C_{31},\quad 4q_yq_z=C_{23}+C_{32}.$$

**Shepperd's method** computes all four squares, takes the square root of the largest, and recovers the other three components from the off-diagonal products by dividing by four times that largest component. The divisor is never smaller than 1/2, so the method is accurate for every attitude. The simulator's `dcm_to_quat` uses a common variant that takes the trace branch whenever the trace is positive (which guarantees $q_w\ge1/2$) and otherwise picks the largest diagonal term; its accuracy is the same [EOSAT1-SIM].

### 2.4.4 Modified Rodrigues parameters and shadow sets

The **modified Rodrigues parameters** (MRPs) map the quaternion to three numbers by a stereographic projection:

$$\boldsymbol{\sigma}=\frac{\mathbf{q}_v}{1+q_w}=\hat{\mathbf{e}}\tan\frac{\Phi}{4}.$$

They are singular only at $\Phi=\pm360^\circ$, and since $\mathbf{q}$ and $-\mathbf{q}$ map to different MRP sets the singularity can always be avoided. The **shadow set** $\boldsymbol{\sigma}^S=-\boldsymbol{\sigma}/|\boldsymbol{\sigma}|^2$ describes the same attitude through $-\mathbf{q}$. Switching to the shadow set whenever $|\boldsymbol{\sigma}|>1$ keeps $|\boldsymbol{\sigma}|\le1$, which corresponds to $|\Phi|\le180^\circ$, the shortest rotation. A rotation of 270° about $z$, for example, has $\sigma_z=\tan67.5^\circ=2.414$; its shadow set is $\sigma_z^S=-0.414=\tan(-22.5^\circ)$, the equivalent rotation of −90°. MRPs are used in some feedback laws because three parameters with a bounded, smooth domain make a convenient error signal; Basilisk's attitude control modules, which Chapter 13 uses for cross-checks, are written in MRPs [BASILISK].

### 2.4.5 The exponential map

The quaternion of a rotation vector $\boldsymbol{\phi}$ is its exponential,

$$\mathbf{q}(\boldsymbol{\phi})=\exp\!\left(\tfrac12\boldsymbol{\phi}\right)=\begin{bmatrix}\hat{\boldsymbol{\phi}}\sin(|\boldsymbol{\phi}|/2)\\\cos(|\boldsymbol{\phi}|/2)\end{bmatrix},$$

and the rotation vector of a quaternion is its logarithm, $\boldsymbol{\phi}=2\,\mathrm{atan2}(|\mathbf{q}_v|,q_w)\,\mathbf{q}_v/|\mathbf{q}_v|$. The pair matters because a body turning at a constant angular velocity $\boldsymbol{\omega}$ for a time $h$ rotates through exactly $\boldsymbol{\phi}=\boldsymbol{\omega}h$, so the attitude update over one step is $\mathbf{q}_{k+1}=\mathbf{q}_k\otimes\exp(\tfrac12\boldsymbol{\omega}h)$ with EOSAT-1's composition rule. The result is a unit quaternion to rounding error whatever the step size, which Chapter 3 compares with Runge–Kutta integration, and the same map turns the three-component error state of the MEKF in Chapter 8 into a quaternion correction. For small angles $\exp(\tfrac12\boldsymbol{\phi})\approx[\tfrac12\boldsymbol{\phi};1]$, the approximation of Section 2.5.

---

### Worked example 2.1 — EOSAT-1's nominal attitude quaternion at t₀ + 600 s

**Inputs.** The two-line element set in `orbit.yaml` (mean motion 15.24 rev per day, inclination 97.39°, epoch day 26232.5) and the mission epoch $t_0$ = 2026-08-20T12:00:00Z; the nominal attitude $\mathbf{C}_{BI}=\mathbf{C}_{BL}\mathbf{C}_{LI}$ with `BODY_FROM_LVLH` = diag(1, −1, −1); the convention of `geometry.yaml` (`quaternion: order xyzw, maps eci_to_body`) [EOSAT1-CFG].

**Method.** Propagate the TLE with SGP4 [SGP4-PY] to $t_0+600$ s; build $\mathbf{C}_{LI}$ from the position and velocity; apply $\mathbf{C}_{BL}$; convert to a quaternion twice, with the simulator's `dcm_to_quat` and with an independent implementation of Shepperd's method; check orthogonality and the round trip back to the DCM. The script is `analysis/ch02_frames_quaternions.py`.

**Result.** At $t_0+600$ s the position is $\mathbf{r}=(-2236.796,\ 4960.904,\ 4191.183)$ km, $|\mathbf{r}|$ = 6868.758 km, and the velocity is $\mathbf{v}=(3016.479,\ -3681.268,\ 5949.843)$ m s⁻¹. The nominal attitude matrix is

$$\mathbf{C}_{BI}=\begin{bmatrix}0.395455&-0.482156&0.781755\\0.858818&0.495876&-0.128601\\-0.325648&0.722242&0.610181\end{bmatrix}.$$

Its trace is 1.501512, the largest of the four candidates, so Shepperd's method starts from $q_w$:

$$q_w=\tfrac12\sqrt{1+1.501512}=0.790808,$$

$$q_x=\frac{C_{23}-C_{32}}{4q_w}=\frac{-0.128601-0.722242}{3.163232}=-0.268979,$$

$$q_y=\frac{C_{31}-C_{13}}{4q_w}=\frac{-0.325648-0.781755}{3.163232}=-0.350086,$$

$$q_z=\frac{C_{12}-C_{21}}{4q_w}=\frac{-0.482156-0.858818}{3.163232}=-0.423925.$$

The nominal attitude quaternion is $\mathbf{q}_{BI}=[-0.268979,\ -0.350086,\ -0.423925,\ 0.790808]$, a rotation of 75.4778° about the axis $(-0.43946,\ -0.57198,\ -0.69262)$. The simulator's `dcm_to_quat` returns the same four numbers; the difference between the two is zero to the printed precision of the double-precision result.

**Sanity check.** $\|\mathbf{C}\mathbf{C}^{T}-\mathbf{I}\|=3.2\times10^{-16}$ and $\det\mathbf{C}=1.000000000000$. Converting the quaternion back with the formula of Section 2.4.2 reproduces $\mathbf{C}_{BI}$ to $2.0\times10^{-16}$, and the simulator's `quat_to_dcm` gives the identical matrix. The third row of $\mathbf{C}_{BI}$, the body $Z$ axis in ECI, has a dot product of 1.0 with $\mathbf{r}/|\mathbf{r}|$: +Z points to the zenith, as the convention requires. The β angle at this time is −30.49°, inside the yearly range of −20.8° to −31.2° given in O1 [O1]. The two quaternions agree far better than the 10⁻¹² the plan asked for.

*[Source: EOSAT1-CFG `orbit.yaml`, `geometry.yaml`; EOSAT1-SIM `aocs_basic.nominal_body_dcm`, `smo_common.attitude.dcm_to_quat`; computed in `analysis/ch02_frames_quaternions.py`]*

---

## 2.5 Attitude errors

### 2.5.1 Error quaternion and small-angle vector

The controller and the estimator both act on the difference between two attitudes: the estimate and the reference for the controller, the truth and the estimate for an error analysis. The difference is itself a rotation, best expressed as an **error quaternion**. With EOSAT-1's convention the rotation that takes the estimated body frame to the reference body frame is

$$\delta\mathbf{q}=\mathbf{q}_{est}^{-1}\otimes\mathbf{q}_{ref},$$

whose DCM, by the composition rule, is $\mathbf{C}(\mathbf{q}_{ref})\mathbf{C}(\mathbf{q}_{est})^{T}=\mathbf{C}_{B_{ref}B_{est}}$, a matrix that maps components in the estimated body frame into the reference body frame. Its vector part is expressed in body axes, which is what a controller needs. Because $\mathbf{q}$ and $-\mathbf{q}$ are the same attitude, the error is taken with $\delta q_w\ge0$ by flipping its sign when necessary, which selects the shortest rotation.

For a small error the error quaternion is close to $[\mathbf{0};1]$ and its vector part is half the rotation vector:

$$\delta\mathbf{q}\approx\begin{bmatrix}\tfrac12\delta\boldsymbol{\theta}\\1\end{bmatrix},\qquad \delta\boldsymbol{\theta}\approx2\,\delta\mathbf{q}_v.$$

The three components of $\delta\boldsymbol{\theta}$ are the roll, pitch and yaw errors about the body axes to first order. This is the quantity the simulator's `quat_error_vec` returns, and the error vector the MEKF of Chapter 8 estimates [EOSAT1-SIM].

### 2.5.2 Distance between attitudes

The full angle between two attitudes is

$$\Theta=2\,\mathrm{atan2}\!\left(|\delta\mathbf{q}_v|,\ |\delta q_w|\right),$$

which is well conditioned for both small and large angles. The more common $2\arccos|\delta q_w|$ is mathematically equal but loses precision near zero, where the arccosine is flat. The simulator's `quat_angle_deg` uses the arccosine form; for the angles that matter in pointing work the two agree to better than $10^{-12}$ rad, as Worked example 2.2 shows.

---

### Worked example 2.2 — The small-angle error and its limit

**Inputs.** The nominal quaternion of Worked example 2.1 as the reference; an estimated attitude obtained by turning the reference through an angle $\Theta$ about the fixed body axis $(0.3, -0.5, 0.81)$ (normalised), for eight values of $\Theta$ from 0.01° to 90°.

**Method.** Compute $\delta\mathbf{q}$, the small-angle magnitude $|2\delta\mathbf{q}_v|$ and the full angle by the atan2 formula; compare the error vector with the simulator's `quat_error_vec` and the angle with `quat_angle_deg`. Since $|2\delta\mathbf{q}_v|=2\sin(\Theta/2)$, the small-angle error is

$$\Theta-2\sin\frac{\Theta}{2}\approx\frac{\Theta^3}{24},$$

which gives an analytic check. The script is `analysis/ch02_frames_quaternions.py`.

**Table 2.1** — Small-angle attitude error against the full angle (`analysis/ch02_frames_quaternions.py`).

| Angle | Full angle (rad) | $\lvert 2\delta\mathbf{q}_v\rvert$ (rad) | Difference (rad) | Relative difference |
|---|---|---|---|---|
| 0.01° | 1.745329252 × 10⁻⁴ | 1.745329250 × 10⁻⁴ | 2.2 × 10⁻¹³ | 0.0000 % |
| 0.1° | 1.745329252 × 10⁻³ | 1.745329030 × 10⁻³ | 2.2 × 10⁻¹⁰ | 0.0000 % |
| 1° | 1.745329252 × 10⁻² | 1.745307100 × 10⁻² | 2.2 × 10⁻⁷ | 0.0013 % |
| 5° | 8.726646260 × 10⁻² | 8.723877473 × 10⁻² | 2.8 × 10⁻⁵ | 0.0317 % |
| 10° | 0.1745329252 | 0.1743114855 | 2.2 × 10⁻⁴ | 0.1269 % |
| 30° | 0.5235987756 | 0.5176380902 | 6.0 × 10⁻³ | 1.1384 % |
| 90° | 1.570796327 | 1.414213562 | 0.157 | 9.9684 % |

**Result.** Below 1° the small-angle vector equals the full angle to better than $2.3\times10^{-7}$ rad; the difference first exceeds $10^{-6}$ rad at 1.66°. At 1° the computed difference, $2.215\times10^{-7}$ rad, equals $\Theta^3/24$ to four figures. The simulator's error vector agrees with this chapter's to better than $10^{-16}$ rad at every angle, and its angle function to $1.1\times10^{-12}$ rad at 0.01°, where the arccosine form loses its last digits. For any error inside FINE_POINT's 0.021° (3σ) the small-angle vector is exact for all practical purposes; for the 5° attitude-error threshold at which FDIR demotes the spacecraft to COARSE_SUN it is still within 0.03 %, and only for large slews does the full angle have to be used.

**Sanity check.** At 90° the ratio of the two quantities is $2\sin45^\circ/(\pi/2)=0.9003$, which is the tabulated relative difference of 9.97 % expressed the other way. The difference is the same in every row whether the turn is applied about a body or a reference axis, because the rotation angle is frame-independent.

*[Source: computed in `analysis/ch02_frames_quaternions.py`; EOSAT1-SIM `smo_common.attitude.quat_error_vec`, `quat_angle_deg`]*

---

## 2.6 The EOSAT-1 convention, stated once

Every attitude EOSAT-1 publishes (the attitude in telemetry 0x0200 to 0x0203, the estimate in 0x02A0 to 0x02A3, the reference in 0x02AB to 0x02AE) and every attitude in this book uses one convention, declared in `geometry.yaml` and implemented in `smo_common/attitude.py` [EOSAT1-CFG; EOSAT1-SIM]:

1. **Component order.** Scalar last, $\mathbf{q}=[q_x,\ q_y,\ q_z,\ q_w]$.
2. **Product.** Hamilton, $ij=k$, as in Section 2.4.2.
3. **Meaning.** Passive: $\mathbf{C}(\mathbf{q})$ maps ECI components to body components, $\mathbf{v}_B=\mathbf{C}(\mathbf{q})\mathbf{v}_I$.
4. **Composition.** $\mathbf{C}(\mathbf{p}\otimes\mathbf{q})=\mathbf{C}(\mathbf{q})\mathbf{C}(\mathbf{p})$; a chain $\mathbf{C}_{CA}=\mathbf{C}_{CB}\mathbf{C}_{BA}$ is $\mathbf{q}_{CA}=\mathbf{q}_{BA}\otimes\mathbf{q}_{CB}$.
5. **Kinematics.** $\dot{\mathbf{q}}=\tfrac12\,\mathbf{q}\otimes[\boldsymbol{\omega};0]$ with $\boldsymbol{\omega}$ the body angular velocity relative to ECI in body axes (Chapter 3 derives it).
6. **Error.** $\delta\mathbf{q}=\mathbf{q}_{est}^{-1}\otimes\mathbf{q}_{ref}$ with $\delta q_w\ge0$; small-angle error vector $2\delta\mathbf{q}_v$ in body axes.
7. **Sign.** The published quaternion is not forced to $q_w\ge0$; $\mathbf{q}$ and $-\mathbf{q}$ are the same attitude and comparisons use the error quaternion.

Figure 2.3 compares this convention with the two others a reader will meet: the Hamilton active convention with the scalar first, common in robotics and computer graphics and the one Solà adopts [SOLA-2017], and the JPL convention used in much of the spacecraft attitude literature. The figure's last row is the practical one. A quaternion from a JPL-convention source describes the same attitude with the same four numbers as EOSAT-1's, because the passive DCM formula is the same; only the product rule differs, so products must be reordered. A quaternion from a Hamilton active, scalar-first source that rotates the reference axes into the body axes has the same components in a different order. A quaternion from any source that maps body to reference instead of reference to body must be conjugated.

![Figure 2.3](figures/out/fig_S4_02_3_conventions.png)

**Figure 2.3** — Three quaternion conventions side by side: EOSAT-1 (as the simulator implements it), Hamilton active with the scalar first, and JPL. Read across a row to translate. $\mathbf{R}(\mathbf{q})$ is the active rotation matrix and $\mathbf{C}=\mathbf{R}^{T}$ the passive one.

*[Source: EOSAT1-SIM `smo_common/attitude.py`; SOLA-2017]*

A vendor interface control document must be read against all four items of the convention before any number in it is used. The safe procedure is to ask the vendor for one test case, an attitude and the vector components it produces, and to reproduce it with the EOSAT-1 functions before integration; Chapter 14 makes the same check part of the polarity test.

---

## Summary

Attitude work uses an inertial frame (the simulator's ECI is SGP4's TEME frame), the Earth-fixed frame related to it by the sidereal angle (148.838225° at the EOSAT-1 epoch), the LVLH orbit frame, and body and unit frames tied together by alignment matrices. EOSAT-1's nominal attitude is LVLH turned by 180° about the velocity axis, so that +Z points to the zenith and +Y along the orbit normal.

The DCM is unambiguous and singularity-free but large; Euler angles are readable but singular at a pitch of ±90° for the 3-2-1 sequence; the quaternion is compact, singularity-free and cheap to compose and renormalise, at the price of a double cover and a convention that must be stated in full. Shepperd's method converts a DCM to a quaternion accurately for every attitude, and MRPs with shadow-set switching give a bounded three-parameter error.

EOSAT-1's quaternion is scalar-last, uses the Hamilton product and maps ECI to body passively, so $\mathbf{C}(\mathbf{p}\otimes\mathbf{q})=\mathbf{C}(\mathbf{q})\mathbf{C}(\mathbf{p})$. Its nominal quaternion at $t_0+600$ s is $[-0.268979,\ -0.350086,\ -0.423925,\ 0.790808]$, identical from the simulator and from an independent Shepperd conversion. The small-angle error vector $2\delta\mathbf{q}_v$ equals the full error angle to better than $10^{-6}$ rad up to 1.66°, and its error grows as $\Theta^3/24$.

---

## Problems

**2.1** A 3-2-1 Euler set has yaw 30°, pitch 20° and roll 10°. Find the quaternion (EOSAT-1 convention) by building the DCM and applying Shepperd's method, and again as the product of the three elementary quaternions. In which order must the elementary quaternions be multiplied?
*Answer:* $\mathbf{q}=[0.038135,\ 0.189308,\ 0.239298,\ 0.951549]$ both ways; $\mathbf{q}=\mathbf{q}_{yaw}\otimes\mathbf{q}_{pitch}\otimes\mathbf{q}_{roll}$, the reverse of the DCM order $\mathbf{R}_1\mathbf{R}_2\mathbf{R}_3$.

**2.2** Show from the formula for $\mathbf{C}(\mathbf{q})$ that $\mathbf{q}$ and $-\mathbf{q}$ give the same DCM, and find the rotation angle described by $-\mathbf{q}$ when $\mathbf{q}$ describes 75.4778° about $\hat{\mathbf{e}}$.
*Answer:* Every term is quadratic in the components; $-\mathbf{q}$ describes 284.5222° about $\hat{\mathbf{e}}$ (equivalently 75.4778° about the same axis).

**2.3** At orbit noon with β = −20.8°, through what angle must EOSAT-1 turn to go from its nominal attitude to the COARSE_SUN attitude (+X at the Sun, $Y$ along $\hat{\mathbf{s}}\times$nadir, as `sun_frame_dcm` defines it)? Give the Sun direction in the nominal body frame.
*Answer:* 108.81°; Sun direction in body axes $(0,\ -0.3551,\ 0.9348)$.

**2.4** A star-tracker vendor reports attitude as a Hamilton, scalar-first quaternion that actively rotates the ECI axes into the tracker axes, and gives $[0.790808,\ -0.268979,\ -0.350086,\ -0.423925]$ for a case in which the tracker frame coincides with EOSAT-1's body frame. What is the EOSAT-1 quaternion? What would it be if the vendor's quaternion mapped tracker to ECI passively instead?
*Answer:* $[-0.268979,\ -0.350086,\ -0.423925,\ 0.790808]$ (reorder only); for the second case, the conjugate, $[0.268979,\ 0.350086,\ 0.423925,\ 0.790808]$.

**2.5** Derive the MRP shadow set and the switching rule. Apply it to a rotation of 270° about body $z$ and give the MRP before and after switching.
*Answer:* $\boldsymbol{\sigma}^S=-\boldsymbol{\sigma}/|\boldsymbol{\sigma}|^2$, switch when $|\boldsymbol{\sigma}|>1$; $\sigma_z=2.414$ becomes $\sigma_z^S=-0.414$ (a rotation of −90°).

**2.6** Count the multiplications and additions needed to compose two DCMs and two quaternions, and to rotate one vector with each representation.
*Answer:* Composition: 27 multiplications and 18 additions for DCMs, 16 and 12 for quaternions. Rotating a vector: 9 and 6 with a DCM; with a quaternion, two Hamilton products cost 32 and 24, or 18 and 12 with the form $\mathbf{t}=2\,\mathbf{q}_v\times\mathbf{v}$, $\mathbf{v}'=\mathbf{v}\pm q_w\mathbf{t}+\mathbf{q}_v\times\mathbf{t}$ (sign set by the convention), so the DCM is cheaper for rotating many vectors.

**2.7** Recover GMST from an ECI position and its longitude as `gmst_from_position` does, over one EOSAT-1 orbit at 30 s steps, and give the largest error against the polynomial value. What would a 1 s timing error do to an Earth-fixed vector?
*Answer:* $8.9\times10^{-16}$ rad (rounding only); a 1 s error rotates it by about 15″ about the polar axis.

---

## References

Sources are listed in full in the volume's `SOURCES.md` (and `analysis/SOURCES_ch04.md` for the software added in this pass); the keys used in this chapter are:

- [BASILISK] University of Colorado AVS Lab and LASP, *Basilisk astrodynamics simulation framework*, documentation for Basilisk 2.4.0.
- [EOSAT1-BASELINE] Editor's series baseline, `books/kit/EOSAT1_SERIES_BASELINE.md`, 1 December 2026.
- [EOSAT1-CFG] EOSAT-1 simulator configuration, `sim/configs/eosat1/`.
- [EOSAT1-SIM] EOSAT-1 simulator source, `smo_common/attitude.py`, `aocs_basic.py`, `smo_common/orbit/propagator.py`.
- [MIT-1607-2009] Widnall, S., Deyst, J. and Greitzer, E., *16.07 Dynamics*, MIT OpenCourseWare, Fall 2009.
- [O1] Newland, F., *Spacecraft Mission Operations*, open space book series volume O1, CC BY 4.0.
- [SGP4-PY] Rhodes, B., *sgp4* Python package, version 2.27, MIT licence (Python port of Vallado's SGP4 reference code).
- [SOLA-2017] Solà, J., "Quaternion kinematics for the error-state Kalman filter", arXiv:1711.02508, 2017.
