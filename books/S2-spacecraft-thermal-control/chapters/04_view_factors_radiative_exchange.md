# Chapter 4 — View factors and radiative exchange

> **Recommended background.** Chapter 2 (the flat-plate Earth view factor used to compute absorbed albedo and Earth infrared) and Chapter 3 (grey diffuse surfaces, Kirchhoff's law). The open sources are ECSS-E-HB-31-01 Part 1 on view factors, Howell's online catalogue of configuration factors, Rickman's TFAWS lectures for the Earth view factor, and the Fraunhofer EMI small-satellite thermal model paper (SSC18-Gulde) for numerical methods. Appendix B gives the longer derivations.

Radiation leaves a surface in all directions, and where it goes depends on geometry alone. The **view factor** (also called the configuration factor or shape factor) is the fraction of the diffuse radiation leaving one surface that arrives directly at another. With view factors and surface properties the engineer can compute how much heat two surfaces exchange, how much of the Earth a face sees, how much of a radiator's view is blocked by a solar array, and the radiative couplings that a thermal network needs between its nodes. This chapter defines the view factor, gives the algebra that makes catalogues useful, derives the Earth view factor that Chapter 2 used, solves radiative exchange in grey enclosures by two equivalent methods, shows how to compute view factors numerically by Monte Carlo ray tracing with a known error, and applies everything to two places where EOSAT-1's simulator approximates: the radiative couplings inside the body, which it sets by hand, and the exchange between the wings and the body, which it omits.

## Learning outcomes

By the end of this chapter you will be able to:

1. Define the configuration factor, apply reciprocity, summation and decomposition, and use a catalogue.
2. Derive the view factor from a differential plate to a sphere in its three regimes, and evaluate it numerically.
3. Solve grey-enclosure exchange by radiosity and by Gebhart factors, and reduce it to radiative couplings $(\varepsilon A)_{eff}$.
4. Compute view factors by Monte Carlo ray tracing and estimate their statistical error.
5. Judge when the simulator's direct $(\varepsilon A)_{eff}$ couplings are adequate.

---

## 4.1 Configuration factors

### 4.1.1 Definition and the double-area integral

Consider two surfaces $A_i$ and $A_j$ that emit and reflect diffusely, so that the radiance leaving each point is the same in every direction. The power leaving a small area $dA_i$ with radiosity $J_i$ (W/m², everything leaving it, emitted plus reflected) into the solid angle $d\Omega$ at angle $\theta_i$ from its normal is $(J_i/\pi) \cos\theta_i\, dA_i\, d\Omega$. A small area $dA_j$ at distance $s$, whose own normal makes angle $\theta_j$ with the line joining them, subtends $d\Omega = \cos\theta_j\, dA_j / s^2$. Integrating over both surfaces and dividing by the total power leaving $A_i$, $J_i A_i$, gives the **view factor** from $i$ to $j$:

$$
F_{ij} = \frac{1}{A_i} \int_{A_i} \int_{A_j} \frac{\cos\theta_i \cos\theta_j}{\pi s^2}\, dA_j\, dA_i
$$

with the integrand set to zero where the line of sight is blocked or where either cosine is negative. The view factor is purely geometric: it does not depend on temperature, emittance or wavelength, provided the surfaces are diffuse.

### 4.1.2 Reciprocity, summation, decomposition; catalogues

The integral yields the rules that make view-factor algebra possible [HB31-P1; HOWELL].

**Reciprocity.** The integrand is symmetric in $i$ and $j$, so

$$
A_i F_{ij} = A_j F_{ji}
$$

**Summation.** All the radiation leaving a surface inside a closed enclosure of $N$ surfaces lands somewhere in it:

$$
\sum_{j=1}^{N} F_{ij} = 1
$$

including $F_{ii}$, which is zero for a flat or convex surface and positive for a concave one. Outside an enclosure, the part that escapes is the view factor to space.

**Decomposition.** If $A_j$ is split into parts $A_{j1}$ and $A_{j2}$, then $F_{i,j} = F_{i,j1} + F_{i,j2}$, and by reciprocity $A_j F_{j,i} = A_{j1} F_{j1,i} + A_{j2} F_{j2,i}$.

With these rules a few closed-form cases go a long way, and catalogues collect the closed forms. Howell's catalogue, free to read online, lists several hundred [HOWELL]; ECSS-E-HB-31-01 Part 1 gives the algebra and a selection for spacecraft geometries [HB31-P1]. Two cases cover most of a CubeSat, which is a box with flat panels. For **directly opposed parallel rectangles** $a \times b$ separated by $c$, with $X = a/c$ and $Y = b/c$:

$$
F_{12} = \frac{2}{\pi X Y} \left[ \ln\sqrt{\frac{(1+X^2)(1+Y^2)}{1+X^2+Y^2}} + X\sqrt{1+Y^2}\arctan\frac{X}{\sqrt{1+Y^2}} + Y\sqrt{1+X^2}\arctan\frac{Y}{\sqrt{1+X^2}} - X\arctan X - Y\arctan Y \right]
$$

For **perpendicular rectangles sharing an edge** of length $l$, from the rectangle of width $w$ to the one of height $h$, with $W = w/l$ and $H = h/l$:

$$
F_{12} = \frac{1}{\pi W}\left[ W\arctan\frac{1}{W} + H\arctan\frac{1}{H} - \sqrt{H^2+W^2}\arctan\frac{1}{\sqrt{H^2+W^2}} + \frac{1}{4}\ln\left(q_1 q_2^{W^2} q_3^{H^2}\right) \right]
$$

with $q_1 = (1+W^2)(1+H^2)/(1+W^2+H^2)$, $q_2 = W^2(1+W^2+H^2)/((1+W^2)(W^2+H^2))$ and $q_3 = H^2(1+W^2+H^2)/((1+H^2)(W^2+H^2))$. Both are coded in `analysis/ch04_viewfactors.py` and checked three ways: two unit squares sharing an edge give 0.20004, the catalogue value; reciprocity holds exactly for a 1 × 1 square against a 1 × 2 rectangle sharing the unit edge ($1 \times 0.23285 = 2 \times 0.11643$); and one face of a cube sees the opposite face with 0.19982 and each of the four adjacent faces with 0.20004, which sum to 1.0000.

---

## 4.2 The Earth as seen from a plate

### 4.2.1 Full, partial and no view

The view factor that Chapter 2 used to compute albedo and Earth infrared is from a small plate (a differential area) to a sphere. Figure 4.1 shows the geometry: the plate is at distance $R + h$ from the Earth's centre, the Earth subtends an angular radius ρ = arcsin($R/(R+h)$) about nadir, and the plate's normal makes angle θ with nadir.

![Figure 4.1](figures/out/fig_S2_04_1_plate_sphere.png)

**Figure 4.1** — Geometry of the plate-to-sphere view factor at 513 km, drawn to scale: the Earth's angular radius seen from the spacecraft, ρ = 67.74°, and a plate whose normal is tilted θ from nadir.
*[Source: `figures/scripts/fig_S2_04_1_plate_sphere.py`.]*

For a differential area the double integral becomes a single integral over the directions that hit the Earth:

$$
F = \frac{1}{\pi}\int_{\Omega_E} \cos\gamma\, d\Omega
$$

where γ is the angle between a direction and the plate normal, and only directions in front of the plate (cos γ > 0) count. This is Nusselt's unit-sphere construction: project the Earth onto a unit hemisphere centred on the plate, then project that onto the plate's plane; the view factor is the projected area divided by π [TFAWS-2014].

**Full view.** When the whole Earth disc lies in front of the plate, θ ≤ 90° − ρ, the integral can be done by noting that $\cos\gamma = \hat{n}\cdot\hat{d}$ is linear in the direction $\hat{d}$, so its integral over a spherical cap is $\hat{n}$ dotted with the cap's vector integral, which points to the cap centre (nadir) with magnitude π sin²ρ. Hence

$$
F = \cos\theta \sin^2\rho = \cos\theta \left(\frac{R}{R+h}\right)^2
$$

At 513 km and the simulator's 6371 km radius, sin²ρ = 0.8565, the nadir value.

**No view.** When θ ≥ 90° + ρ the whole disc is behind the plate and $F$ = 0.

**Partial view.** Between the two limits the plate's plane cuts the Earth's disc and only the part in front counts. The integral then has the closed form coded in `tools/c2o_core` (`albedo_view_factor_plate`) and derived in Appendix B. With $H = (R+h)/R$ and $x = \sqrt{H^2-1}$,

$$
F = \frac{1}{2} - \frac{1}{\pi}\arcsin\frac{x}{H\sin\theta} + \frac{1}{\pi H^2}\left[\cos\theta \arccos\left(-x\cot\theta\right) - x\sqrt{1 - H^2\cos^2\theta}\right]
$$

which is continuous with the full-view form at θ = 90° − ρ and goes to zero at θ = 90° + ρ. For EOSAT-1 the full-view limit is 22.26° and the no-view limit 157.74°. A side-looking plate (θ = 90°) sees 0.2647, a plate tilted 45° sees 0.6322, and one tilted 60° sees 0.5086 (Worked example 4.1). Figure 2.5 in Chapter 2 plotted the three regimes.

### 4.2.2 Orientation average and the sphere

A tumbling plate, or the surface of a sphere, sees the Earth with the view factor averaged over all orientations of its normal. For each direction inside the Earth's disc, the factor cos γ / π contributes only when the normal lies within 90° of it, and the average of max(0, cos γ) over all normal directions is 1/4. The average view factor is therefore the Earth's solid angle divided by 4π:

$$
\bar{F} = \frac{\Omega_E}{4\pi} = \frac{2\pi(1-\cos\rho)}{4\pi} = \frac{1 - \cos\rho}{2}
$$

At 513 km this is 0.3106. It applies to the whole surface of a sphere, to a tumbling body after separation, and as an orientation average to any convex body, and the simulator's unit test checks the value 0.311 (`sim/tests/test_simulator/test_thermal_network.py`).

### 4.2.3 Worked example 4.1: EOSAT-1's Earth view factors

**Inputs.** $h$ = 513 km, $R$ = 6371 km (`orbit.yaml`). Script `analysis/ch04_viewfactors.py` (closed forms via `tools/c2o_core`) and the pass-0 baseline `analysis/00_baseline_check.py` (numerical quadrature).

**Method.** Evaluate the closed form at θ = 0°, 45°, 60° and 90°, and the orientation average; check each by quadrature, integrating cos γ over a fine grid of directions inside the Earth's disc, and check the average by averaging the closed form over uniformly distributed cos θ.

**Result.** Table 4.1.

**Table 4.1** — Earth view factors of a flat plate at 513 km.

| Orientation | Closed form | Quadrature | Regime |
|---|---|---|---|
| Nadir (θ = 0°), −Z face | 0.8565 | 0.8565 | full |
| Tilted 45° | 0.6322 | 0.6323 | partial |
| Tilted 60° | 0.5086 | 0.5088 | partial |
| Side (θ = 90°), ±X and ±Y faces | 0.2647 | 0.2650 | partial |
| Zenith (θ = 180°), +Z face | 0 | 0 | none |
| Orientation average (sphere, tumbling) | 0.3106 | 0.3106 | n/a |

*[Source: `analysis/ch04_viewfactors.py`; `analysis/00_baseline_check.py` (NUMBERS H2).]*

**Sanity check.** The quadrature agrees with the closed form to 3 × 10⁻⁴ or better, the residual being the quadrature grid. Using the WGS-84 equatorial radius of 6378.137 km instead of 6371 km changes the nadir value by 1 × 10⁻⁴ (NUMBERS H2), so the radius convention does not matter for thermal work. The side-plate value, 0.2647, sits just under the sphere average, 0.3106, because a side plate sees half the Earth disc at grazing angles.

---

## 4.3 Radiative exchange in enclosures

### 4.3.1 Radiosity network for grey diffuse surfaces

Inside a spacecraft, radiation leaving one surface bounces among many. Treat each surface $i$ of an enclosure as isothermal, grey and diffuse, with emittance $\varepsilon_i$, reflectance $\rho_i = 1 - \varepsilon_i$ (opaque surfaces) and blackbody emissive power $E_{b,i} = \sigma T_i^4$. Its radiosity is what it emits plus what it reflects of the irradiation $G_i$ arriving at it:

$$
J_i = \varepsilon_i E_{b,i} + \rho_i G_i, \qquad G_i = \sum_j F_{ij} J_j
$$

The second relation uses reciprocity: the power arriving at $A_i$ from $A_j$ is $A_j F_{ji} J_j = A_i F_{ij} J_j$. The net heat leaving surface $i$ is $Q_i = A_i (J_i - G_i)$, and eliminating $G_i$:

$$
Q_i = \frac{E_{b,i} - J_i}{(1 - \varepsilon_i)/(\varepsilon_i A_i)}
$$

while the net exchange between two surfaces' radiosities is $Q_{ij} = (J_i - J_j)/(1/(A_i F_{ij}))$. These two relations are Ohm's law in a network (Figure 4.2): each surface has a **surface resistance** $(1 - \varepsilon_i)/(\varepsilon_i A_i)$ between its blackbody potential and its radiosity, and each pair has a **space resistance** $1/(A_i F_{ij})$ between radiosities.

![Figure 4.2](figures/out/fig_S2_04_2_radiosity.png)

**Figure 4.2** — Radiosity network for a three-surface grey diffuse enclosure. Each surface connects its blackbody potential $E_b$ to its radiosity $J$ through a surface resistance; radiosities connect through space resistances.
*[Source: standard construction (e.g. HB31-P1); drawn by `figures/scripts/fig_S2_04_2_radiosity.py`.]*

The network reduces to closed forms in simple geometries. Two large **parallel plates** of equal area see only each other:

$$
Q_{12} = \frac{\sigma A (T_1^4 - T_2^4)}{1/\varepsilon_1 + 1/\varepsilon_2 - 1}
$$

and a **convex body $A_1$ fully enclosed** by a surface $A_2$ (so $F_{12}$ = 1):

$$
Q_{12} = \frac{\sigma A_1 (T_1^4 - T_2^4)}{1/\varepsilon_1 + (A_1/A_2)(1/\varepsilon_2 - 1)}
$$

When $A_1 \ll A_2$ this reduces to $\varepsilon_1 \sigma A_1 (T_1^4 - T_2^4)$, the exchange of a small body with large surroundings, which is how a spacecraft face radiates to space.

In matrix form the radiosities solve $(\mathbf{I} - \boldsymbol{\rho}\mathbf{F})\mathbf{J} = \boldsymbol{\varepsilon}\mathbf{E}_b$, with $\boldsymbol{\rho}$ and $\boldsymbol{\varepsilon}$ diagonal. For any set of temperatures the solution gives every net heat flow.

### 4.3.2 Gebhart factors and radiative conductors

A thermal network needs a coupling between each pair of nodes that it can use in the node equations, which radiosities do not provide directly. The **Gebhart factor** $B_{ij}$ is the fraction of the power emitted by surface $i$ that is eventually absorbed by surface $j$, directly or after any number of diffuse reflections. Following the emission: the fraction $F_{ij}$ goes directly to $j$ and $\varepsilon_j$ of it is absorbed; the fraction $F_{ik}$ goes to each surface $k$, where $\rho_k$ of it is reflected and then behaves like emission from $k$. Hence

$$
B_{ij} = F_{ij}\varepsilon_j + \sum_k F_{ik}\, \rho_k\, B_{kj}
$$

or in matrix form $\mathbf{B} = (\mathbf{I} - \mathbf{F}\boldsymbol{\rho})^{-1}\mathbf{F}\boldsymbol{\varepsilon}$. Each row of $\mathbf{B}$ sums to one in a closed enclosure, because everything emitted is eventually absorbed somewhere. The power emitted by $i$ and absorbed by $j$ is $\varepsilon_i A_i \sigma T_i^4 B_{ij}$, and reciprocity holds in the form $\varepsilon_i A_i B_{ij} = \varepsilon_j A_j B_{ji}$, so the net exchange is

$$
Q_{ij} = \sigma (\varepsilon A)_{ij} (T_i^4 - T_j^4), \qquad (\varepsilon A)_{ij} = \varepsilon_i A_i B_{ij}
$$

The quantity $(\varepsilon A)_{ij}$, with units of m², is the **radiative coupling** (also called the radiative conductor or radiative exchange factor) that thermal-analysis codes pass to the network solver; ECSS-E-ST-31-04C defines how such couplings are exchanged between tools [ECSS-E-ST-31-04C]. EOSAT-1's configuration gives its internal radiation as exactly such couplings (`tcs.yaml` `network.radiative`, column `ea_m2`), with the node equation term $\sum_j (\varepsilon A)_{ij}\sigma(T_j^4 - T_i^4)$.

The radiosity and Gebhart methods are algebraically equivalent: both solve the same linear system for the same physics. Computing both and comparing them is a useful check on a code, and Worked example 4.2 does so.

### 4.3.3 Linearised radiative conductance 4σεAT³

The node equations are non-linear because of the $T^4$ terms. For hand estimates and for time constants, the exchange can be linearised about a reference temperature:

$$
\sigma (\varepsilon A)(T_i^4 - T_j^4) = \sigma(\varepsilon A)(T_i^2 + T_j^2)(T_i + T_j)(T_i - T_j) \approx 4\sigma(\varepsilon A)\bar{T}^3 (T_i - T_j)
$$

so that radiation acts like a conductance $G_{rad} = 4\sigma(\varepsilon A)\bar{T}^3$. At 283 K that is 5.15 W/K per square metre of $(\varepsilon A)$; EOSAT-1's OBC, with an internal coupling of 0.01 m² to the structure, gains 0.05 W/K of radiative conductance next to its 0.6 W/K mount, which is why its heater authority is 6.1 K rather than the 6.7 K of conduction alone (NUMBERS H5).

The linearisation is exact when $\bar{T}$ is chosen as the cube root of $(T_i^2 + T_j^2)(T_i + T_j)/4$, and the arithmetic mean of the two temperatures is very close to that. Using a fixed reference far from the actual temperatures is not: for exchange between a surface at 250 K and one at 290 K, the conductance evaluated at 290 K overestimates the true secant value (4.489 W/(m² K)) by 23.2 %, while evaluating it at the mean, 270 K, underestimates it by 0.55 %. Between 330 K and 290 K the 290 K value underestimates by 18.5 % and the mean value by 0.41 % (`analysis/ch04_viewfactors.py`). Linearised couplings are therefore adequate for time constants and stability limits (Chapter 6) provided they are evaluated near the temperatures involved; the network solution itself keeps the $T^4$ form.

---

## 4.4 Numerical view factors

### 4.4.1 Monte Carlo ray tracing

Closed forms cover simple geometries. For anything with blocking, odd angles or many surfaces, view factors are computed numerically, and the most general method is Monte Carlo ray tracing. The idea follows the definition directly: emit many rays from surface $i$ with the statistics of diffuse emission, follow each to the first surface it hits, and count.

For a diffuse emitter, a ray leaves from a point chosen uniformly over the surface, in a direction drawn from the cosine distribution about the normal. With two uniform random numbers $u_1$ and $u_2$, the direction in the local frame (normal along $z$) is

$$
\hat{d} = \left(\sqrt{u_1}\cos 2\pi u_2,\ \sqrt{u_1}\sin 2\pi u_2,\ \sqrt{1-u_1}\right)
$$

which samples cos θ with the right weight. If $n_j$ of $N$ rays hit surface $j$ first, the estimate is $\hat{F}_{ij} = n_j / N$. Each ray is a Bernoulli trial with success probability $F_{ij}$, so the estimate is unbiased with standard error

$$
\sigma_F = \sqrt{\frac{F_{ij}(1 - F_{ij})}{N}}
$$

which falls as $1/\sqrt{N}$. To estimate $F$ within ±δ at 95 % confidence takes

$$
N = \left(\frac{1.96}{\delta}\right)^2 F(1-F)
$$

rays: 24 590 for $F$ = 0.2 and δ = 0.005, and at most 38 416 for the worst case $F$ = 0.5.

The script `analysis/ch04_viewfactors.py` implements the method for planar rectangles (each defined by a corner and two edge vectors), which is all a CubeSat needs. It tests each ray against every rectangle, keeps the nearest hit, and counts rays that hit nothing as going to space. The C2O view-factor tool proposed for this volume (`tools/viewfactor`, TOOLS.md) will package the same method with a mesh input; until it exists, the book's worked examples use the script.

**Worked check: perpendicular squares.** Figure 4.3 shows the root-mean-square error of the Monte Carlo estimate for two unit squares sharing an edge, against the closed form 0.20004, as the ray count grows from 100 to 10⁶ (twenty repeated runs at each count up to 10⁵, five above). The error follows the binomial standard error, within the scatter expected from so few repetitions: 0.033 at 100 rays (standard error 0.040), 0.0055 at 10⁴ (0.0040), 0.0012 at 10⁵ (0.0013) and 0.00029 at 10⁶ (0.00040).

![Figure 4.3](figures/out/fig_S2_04_3_mc_conv.png)

**Figure 4.3** — Monte Carlo convergence for perpendicular unit squares with a common edge: RMS error of repeated estimates against the closed form, the binomial standard error √(F(1−F)/N), and the ±0.005 at 95 % target.
*[Source: `analysis/ch04_viewfactors.py`.]*

The same script checks the other rules: parallel unit squares one unit apart give 0.20035 ± 0.00063 against the closed form 0.19982 (within one standard error); the factors between a 1 × 1 and a 1 × 2 rectangle computed by tracing from each surface separately give $A_1 F_{12}$ = 0.23296 and $A_2 F_{21}$ = 0.23342 against 0.23285, satisfying reciprocity within their errors; and rays from one inner face of a cube land on the other five faces with a total of exactly 1.0000 and none escaping, as summation requires.

### 4.4.2 Hemicube and other methods

Monte Carlo is simple and general but slow to converge: halving the error costs four times the rays. Other numerical methods trade generality for speed.

- **Contour integration.** Stokes' theorem turns the double area integral into a double contour integral, which is fast and accurate for polygonal surfaces without blocking.
- **Hemicube.** Developed in computer graphics, the hemicube places half a cube over a surface element, divides its faces into pixels with precomputed "delta form factors", and renders the scene onto them; each pixel's surface identity tells which surface it sees. Blocking is handled by depth buffering, and graphics hardware makes it fast. Gulde and colleagues at Fraunhofer EMI built a lightweight small-satellite thermal model on hemicube view factors and reported agreement within 1 K with commercial software [SSC18-Gulde].
- **Analytic catalogue plus decomposition.** For a CubeSat, almost every pair of surfaces is a pair of parallel or perpendicular rectangles, possibly offset, and the catalogue cases with the decomposition rule give exact factors. This is the fastest route when it applies, and the Monte Carlo script serves as its check.

Industrial thermal tools (geometric mathematical models, GMMs) use ray tracing with variance reduction, compute view factors, Gebhart factors and orbital fluxes together, and export the couplings and absorbed fluxes to the network solver (Chapter 6).

---

## 4.5 EOSAT-1's internal radiation and its wings

The simulator's network (`tcs.yaml`) takes two shortcuts with radiation. Inside the body, each panel is coupled to the structure node by a hand-set $(\varepsilon A)_{eff}$ (0.03 m² for each ±X panel, 0.015 for ±Y, 0.01 for +Z, 0.003 for the −Z radiator's low-emittance back, 0.01 for the OBC), and panels do not exchange radiation with each other. Outside, the wings and the body do not see each other: each body face radiates to space and receives the Earth's fluxes as if the wings were absent (THERMAL_MODEL.md §7). The two worked examples below quantify both.

### 4.5.1 Worked example 4.2: the internal enclosure

**Inputs.** The 6U envelope, 100 × 226 × 366 mm (`geometry.yaml` `bus.size_m`). The inner face of each body panel is one surface. The internal hardware (frame, decks, avionics stack, units) is lumped into a central box separated from every wall by a gap $g$ = 10 mm [ASSUMPTION: a crowded 6U interior; 5 and 20 mm as sensitivity]. Inner panel and hardware emittance 0.85 [ASSUMPTION: black-anodised or solder-masked interiors], and 0.05 for the inner face of the −Z radiator, consistent with the vapour-deposited aluminium the configuration describes. Script `analysis/ch04_internal_exchange.py`.

**Method.** Compute the 7 × 7 view-factor matrix (six panel faces and the core) by Monte Carlo, 200 000 rays from each panel face, with the core's row from reciprocity. Solve the exchange twice, once by radiosity (unit blackbody potential on each surface in turn, absorbed power at every other) and once by Gebhart factors, and form the couplings $(\varepsilon A)_{ij}$. Compare each panel-to-core coupling with the configured panel-to-structure value, and find by bisection the interior emittance (panels and core equal) that would reproduce each configured value.

**Results.** Table 4.2.

**Table 4.2** — Internal radiative couplings of EOSAT-1 from the enclosure model (gap 10 mm, interior ε 0.85, −Z inner face 0.05) against the configured values.

| Panel | F to core | (εA) to core, m² | (εA) to other panels, m² | Configured (εA), m² | Configured / computed | Interior ε implied |
|---|---|---|---|---|---|---|
| +X | 0.861 | 0.0548 | 0.0127 | 0.03 | 0.55 | 0.567 |
| −X | 0.860 | 0.0547 | 0.0127 | 0.03 | 0.55 | 0.567 |
| +Y | 0.759 | 0.0219 | 0.0087 | 0.015 | 0.69 | 0.653 |
| −Y | 0.758 | 0.0218 | 0.0088 | 0.015 | 0.69 | 0.654 |
| +Z | 0.732 | 0.0129 | 0.0062 | 0.01 | 0.78 | 0.711 |
| −Z (low-e back) | 0.733 | 0.0008 | 0.0004 | 0.003 | 3.97 | 0.199 (inner face) |

*[Source: `analysis/ch04_internal_exchange.py`.]*

The gap matters but does not change the picture: with 5 mm the ±X coupling is 0.0584 m², with 20 mm 0.0472 m², bracketing the 10 mm value. In every case the configured couplings for ±X, ±Y and +Z are 55 to 78 % of what a black interior would give, equivalent to an interior emittance of 0.57 to 0.71. That is plausible for a real 6U interior, which mixes black-anodised frames with bare aluminium brackets and gold-plated connectors, so the configured values can stand as engineering estimates; the book's model gives them a geometric basis and a stated assumption, which the hand-set values lack.

The −Z value is different. A vapour-deposited aluminium back with ε near 0.03 to 0.05 gives 0.0005 to 0.0008 m², while the configured 0.003 m² corresponds to an inner emittance of about 0.20. The imager island's radiative leak to the bus is therefore four times what its stated "low-e (VDA) back" implies. In absolute terms the extra coupling is small next to the island's conduction: with the island 20 K colder than the structure, the configured 0.003 m² carries 0.28 W and the computed 0.0008 m² 0.07 W (structure at 283 K, island at 263 K), against 0.8 W conducted through the 0.04 W/K mount. This is recorded as design-review finding **S2-DR-04**, with two options: reduce the configured coupling to about 0.001 m² to match the stated finish, or describe the back as a partly covered or degraded surface with ε ≈ 0.2. Either is a small change to the FPA cooler's sink temperature (Chapters 8 and 10).

The model also shows that each panel exchanges 23 to 49 % as much with the other panels as with the core (for example 0.0127 against 0.0548 m² for +X), a path the simulator does not have. In a body whose panels run within a few kelvin of the structure this matters little, but between the Sun-side −Y panel and the cold +Y panel it is a direct path that a refined model would include.

**Sanity check.** The radiosity and Gebhart solutions agree to 5 × 10⁻⁵ m², which is the Monte Carlo noise in the reciprocity-derived core row. The rows of $\mathbf{F}$ sum to 1.0000 for the panels and 1.0005 for the core, and the rows of $\mathbf{B}$ to within 6 × 10⁻⁴ of one. A parallel-plate estimate for the +X panel facing the core across the gap, $A/(1/\varepsilon_1 + 1/\varepsilon_2 - 1)$ = 0.0611 m², is an upper bound on the computed 0.0548 m², as it must be, because the real panel sees 13.9 % of its view occupied by other panels rather than the core.

### 4.5.2 Worked example 4.3: wing–body exchange

**Inputs.** The body box 100 × 226 × 366 mm centred on the origin. Each wing is two 209 × 342 mm panels in line, extending 418 mm outward along ±Y from the centre of the ±Y face, its 342 mm side along the in-plane direction $\hat{d}(a) = (-\sin a, 0, \cos a)$ for drive angle $a$, with the cell normal $\hat{n}(a) = (\cos a, 0, \sin a)$ as the EPS model defines it (`geometry.yaml` `array_drive`) [ASSUMPTION: no hinge stand-off]. Emittances: wing 0.85 both sides, +Y face 0.8626 (Table 3.1). The wing temperature trace around the orbit from Worked example 3.3 (nominal, β = −31.2°). Script `analysis/ch04_wing_body_vf.py`.

**Method.** Monte Carlo, 200 000 rays from each side of the +Y wing at drive angles from 0° to 180° in 15° steps, tallying hits on each body face; reciprocity gives the +Y face's view factor to the wing. A separate trace from the +Y face classifies rays that hit the wing and would otherwise have reached the Earth (within ρ of nadir). The orbit average uses the tracked drive angle: the front normal follows the Sun's projection on the orbit plane, so $a$ = 90° at orbit noon. The extra heat absorbed by the +Y face relative to the simulator's assumption is the wing's emission it intercepts, $\varepsilon_p A_p F_{pw}\, \varepsilon_w \sigma T_w^4$ (single-reflection approximation), less the Earth albedo and infrared that the wing hides, scaled from the face's orbit-average Earth load of 2.82 W (Table 2.3).

**Results.** Figure 4.4 shows the view factors against drive angle.

![Figure 4.4](figures/out/fig_S2_04_4_wing_body.png)

**Figure 4.4** — EOSAT-1 wing–body view factors against the solar-array drive angle (Monte Carlo): the +Y face's view of the wing, the part of the +Y face's Earth view that the wing hides, and the wing front's view of the +Y and +X faces.
*[Source: `analysis/ch04_wing_body_vf.py`.]*

The +Y face sees the wing with a view factor between 0.327 (at $a$ = 90°, wing horizontal) and 0.402 (at 0° and 180°, wing vertical), 0.356 averaged over the orbit. More than a third of the face's hemisphere, which the simulator treats as open to space and Earth, is occupied by the wing. Each side of the wing sees the +Y face with only 0.041 to 0.051, because the wing is 3.9 times larger than the face, and sees the +X face with up to 0.008 when it swings over it; the +Z face cannot see it. The wing hides 0.097 to 0.122 of the face's Earth view of 0.2645. By reciprocity check, a direct trace from the +Y face gives 0.3978 at $a$ = 0° and 0.3261 at 90°, against 0.4020 and 0.3274 from the wing-side traces, within the combined statistical error.

Around the orbit the wing swings between about −45 and +55 °C (Worked example 3.3), and the +Y face absorbs 4.06 W on average from the wing's emission. The wing hides 1.14 W of the face's Earth load. The net change against the simulator's model is **+2.92 W** on the +Y panel, orbit-averaged. The net radiative exchange between the wing and a +Y panel at 0 °C swings from −1.62 W in eclipse, when the cold wing draws heat from the panel, to +3.14 W in sunlight.

**What it does to temperatures.** Applied to the +Y panel through its local conductance (1.0 W/K to the structure, 0.25 W/K to the battery, and its linearised internal and external radiation, 1.47 W/K in total), 2.92 W raises the panel by 2.0 K. The panel passes the heat on to the structure, so the right estimate for the body is the single-node slope: with the same effect on −Y from the −Y wing, the body would run 4.7 K warmer (`analysis/ch04_wing_body_vf.py`, using εA = 0.2470 m² and 7.1 °C). The battery, mounted on the +Y wall, would follow.

This is design-review finding **S2-DR-05**: the simulator's omission of wing–body radiation makes its body about 2 K (+Y panel, locally) to 5 K (whole body) colder than a model with the exchange, in the nominal case. The direction is consistent with the pass-0 observation that the single-node body runs 0 to 4 K below the simulator's structure node (NUMBERS H4), and with the simulator's lower wing minimum (Chapter 3), but the size is comparable with the 5 K post-correlation uncertainty and larger than several margins in Table 1.1. Options: (a) add the wing–body couplings to the simulator as a drive-angle-dependent $(\varepsilon A)_{eff}$ and a blocked fraction of each face's Earth view; (b) keep the simulator as it is and carry the effect in the book's analyses as a known bias; (c) correlate it away in a test (Chapter 14), which is possible only if the test reproduces the wing geometry. The book takes (b) in Chapters 6 to 12 and returns the question to the author as open question 7 of PLAN.md.

**Sanity check.** The intercepted irradiation is consistent with a simple bound: the orbit mean of $\sigma T_w^4$ is 424.8 W/m², and $\varepsilon_p A_p \bar{F}_{pw} \varepsilon_w \times 424.8$ = 0.8626 × 0.0366 × 0.356 × 0.85 × 424.8 = 4.06 W from the orbit means, the value the orbit integration gives (4.06 W). The single-reflection approximation neglects the share of the panel's emission reflected back from the wing (15 % reflectance) and the sunlight reflected from the cell face, each of order a few per cent of the result; the conclusion that the effect exceeds 1 K on the +Y panel does not depend on them.

---

## Summary

The view factor $F_{ij}$ is the fraction of diffuse radiation leaving surface $i$ that reaches surface $j$ directly; it is pure geometry. Reciprocity, summation and decomposition let a few closed forms (parallel and perpendicular rectangles, plate to sphere) cover a CubeSat. The Earth view factor of a flat plate has full-view, partial-view and no-view regimes; at 513 km it is 0.8565 for the nadir face, 0.2647 for a side face and 0.3106 averaged over orientations. Radiative exchange among grey diffuse surfaces is solved by a radiosity network or, equivalently, by Gebhart factors, whose product $\varepsilon_i A_i B_{ij}$ is the radiative coupling a thermal network uses; linearising it as $4\sigma(\varepsilon A)\bar{T}^3$ is accurate to better than 1 % when evaluated at the mean temperature and wrong by about 20 % when evaluated 40 K away. Monte Carlo ray tracing computes any view factor with an error that falls as $1/\sqrt{N}$, about 25 000 rays for ±0.005 at 95 %. Applied to EOSAT-1, an enclosure model supports the simulator's hand-set panel couplings as equivalent to an interior emittance of 0.57 to 0.71, finds the imager radiator's internal coupling four times larger than its stated finish implies (S2-DR-04), and shows that the wings occupy about a third of the ±Y faces' view, an exchange the simulator omits that would warm the body by up to about 5 K (S2-DR-05).

---

## Problems

**4.1** A hemispherical cavity of radius $r$ is open at its flat face. Use reciprocity and summation to find the view factor from the inside of the hemisphere to the opening.

**4.2** Compute the view factor between two directly opposed unit squares one unit apart from the catalogue formula, and estimate it by Monte Carlo with 400 000 rays. Is the difference consistent with the standard error?

**4.3** The inside of the hemispherical cavity of Problem 4.1 is isothermal and grey with ε = 0.85. Show that its apparent emittance seen through the opening is ε / (ε + (1 − ε) $F_{12}$), with $F_{12}$ the factor from the cavity wall to the opening, and evaluate it.

**4.4** A unit cube has a top face of ε = 0.9, a bottom face of ε = 0.1 and four side faces of ε = 0.5 treated as one surface. Using the closed forms (opposite faces 0.19982, adjacent faces 0.20004), compute the Gebhart factors and the radiative coupling $(\varepsilon A)$ between the top and the bottom. Check the row sums.

**4.5** Compute the error of the linearised radiative conductance $4\sigma\bar{T}^3$ (per unit εA) for exchange between surfaces at 250 K and 290 K, and between 330 K and 290 K, when $\bar{T}$ is taken as 290 K and when it is taken as the arithmetic mean.

**4.6** Does the exchange with the +Y wing change EOSAT-1's +Y panel temperature by more than 1 K in the nominal case? State the orbit-average net heat and the local temperature rise.

**4.7** How many Monte Carlo rays are needed to estimate a view factor of about 0.2 within ±0.005 at 95 % confidence? How many in the worst case?

**4.8** Find the Earth view factor of a plate tilted 60° from nadir at 513 km and identify the regime. At what tilt does the plate begin to lose part of the Earth disc?

### Answers

4.1 $F_{21}$ = 1 from the opening to the cavity, so $F_{12} = A_2/A_1 = \pi r^2/(2\pi r^2)$ = 0.5.
4.2 0.19982 (formula); 0.20035 ± 0.00063 (Monte Carlo); the difference, 0.00053, is within one standard error.
4.3 0.85/(0.85 + 0.15 × 0.5) = 0.919.
4.4 With rows ordered top, bottom, sides: $B_{top,bottom}$ = 0.0358, $B_{bottom,top}$ = 0.3220; $(\varepsilon A)_{top,bottom} = 0.9 \times 1 \times 0.0358 = 0.1 \times 1 \times 0.3220$ = 0.0322 m²; all rows of B sum to 1.0000.
4.5 At 250 K: +23.2 % (290 K reference), −0.55 % (mean). At 330 K: −18.5 % (290 K reference), −0.41 % (mean).
4.6 Yes: +2.92 W orbit-average net, 2.0 K local rise; about 4.7 K for the body if both wings are included.
4.7 24 590 rays for F = 0.2; 38 416 in the worst case F = 0.5.
4.8 0.5086, partial view; full view ends at θ = 90° − ρ = 22.26°.
