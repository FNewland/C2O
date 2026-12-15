# Chapter 6 — Plates, panels and sandwich structures

> **Recommended background.** Chapter 5 (beams and the box model of EOSAT-1) and Chapter 4 (factors). Open companions: A. W. Leissa, *Vibration of Plates*, NASA SP-160 [NASA-SP-160]; the ECSS structural materials handbook for sandwich construction [ECSS-E-HB-32-20] and the insert design handbook [ECSS-E-HB-32-22].

Chapter 5 found that the box of a 6U CubeSat is stiff and strong. The flat things attached to it are not. A stowed solar panel held at a few points, a deck that carries a kilogram of camera on four bolts, a printed circuit board on four standoffs: each is a plate with its own first mode, and on most small spacecraft one of them sets the first system frequency and the worst random-vibration response, with the frame's own modes higher. This chapter gives the plate theory a designer needs to size them: Kirchhoff plate bending, closed-form and numerical natural frequencies, sandwich panels and their failure modes, inserts, and circuit boards as plates. It applies the methods to three EOSAT-1 items: the stowed solar-wing panel, the −Z deck that carries the imager, and a board of the on-board computer (OBC) stack.

Some of the results are design-review findings against the EOSAT-1 baseline. The wing panels as specified cannot stow where the extension table puts them, and with the four hold-down points that table proposes, a stowed panel has a first mode of 14.0 Hz, far below the launcher's 40 Hz minimum. §6.5 states both findings with their options.

## Learning objectives

By the end of this chapter you will be able to:

1. Compute plate bending moments, stresses and deflections under distributed, patch and inertial loads for simply supported plates, using the Navier series.
2. Compute plate natural frequencies from closed-form solutions for simply supported edges, and numerically (finite differences and the Rayleigh–Ritz method) for clamped, free and point-supported plates, with convergence checks.
3. Analyse a sandwich panel for face stress, core shear, face wrinkling, intracell buckling and insert pull-out, and include transverse shear in its stiffness.
4. Size the hold-down pattern of a stowed panel to meet a frequency requirement.
5. Assess a printed circuit board as a structural plate under random vibration: frequency, 3σ acceleration, deflection and surface strain.

---

## 6.1 Kirchhoff plate theory for designers

A plate is a beam with a second in-plane dimension. Kirchhoff's theory makes the beam assumptions in both directions: the plate is thin (thickness $h$ small against its span), normals to the mid-surface stay straight and normal, and the deflection $w(x,y)$ is small. The bending stiffness per unit width is the flexural rigidity

$$D = \frac{E h^3}{12(1-\nu^2)}$$

which differs from the beam's $EI$ per unit width only by the factor $1/(1-\nu^2)$ that comes from the plate's inability to contract sideways as it bends. Equilibrium of a plate element under a transverse pressure $q$ gives the biharmonic equation

$$D\nabla^4 w = D\left(\frac{\partial^4 w}{\partial x^4} + 2\frac{\partial^4 w}{\partial x^2\partial y^2} + \frac{\partial^4 w}{\partial y^4}\right) = q$$

and the bending moments per unit width are

$$M_x = -D\left(\frac{\partial^2 w}{\partial x^2} + \nu\frac{\partial^2 w}{\partial y^2}\right),\qquad M_y = -D\left(\frac{\partial^2 w}{\partial y^2} + \nu\frac{\partial^2 w}{\partial x^2}\right)$$

with surface stress $\sigma = 6M/h^2$ for a solid plate. The transverse shear forces per unit width are $Q_x = -D\,\partial(\nabla^2 w)/\partial x$ and similarly for $Q_y$.

Edges are described by two conditions each. A simply supported edge has $w = 0$ and zero normal moment; a clamped edge has $w = 0$ and zero slope; a free edge has zero moment and zero effective shear. A point support imposes only $w = 0$ at one point. Most real panels are none of these exactly, and much of the craft of plate analysis is choosing idealisations that bound the real behaviour.

### 6.1.1 The Navier solution

For a rectangular plate $a \times b$ simply supported on all four edges, expanding the load in a double sine series

$$q(x,y) = \sum_{m}\sum_{n} q_{mn}\sin\frac{m\pi x}{a}\sin\frac{n\pi y}{b}$$

and substituting into the biharmonic equation gives each term of the deflection directly, because $\sin$ products satisfy the edge conditions term by term:

$$w_{mn} = \frac{q_{mn}}{\pi^4 D\left[(m/a)^2 + (n/b)^2\right]^2}$$

A uniform pressure $q_0$ over a rectangular patch $u \times v$ centred at $(x_0, y_0)$ has coefficients

$$q_{mn} = \frac{16 q_0}{\pi^2 m n}\sin\frac{m\pi x_0}{a}\sin\frac{n\pi y_0}{b}\sin\frac{m\pi u}{2a}\sin\frac{n\pi v}{2b}$$

so any set of patch loads (bolt feet, unit footprints) can be superposed. Moments follow by differentiating the series; they converge more slowly than deflections, and a true point load gives an infinite moment directly under it, which is why patch loads of the real foot size are used for stress. The method extends to a specially orthotropic plate, such as a ribbed deck, by replacing $D[(m/a)^2 + (n/b)^2]^2$ with $D_{11}(m/a)^4 + 2H(m/a)^2(n/b)^2 + D_{22}(n/b)^4$, and to a sandwich panel by adding a shear deflection term (§6.3.1). The scripts in this chapter sum 151 × 151 terms.

*[Source: classical plate theory as presented in MIT-16.20; cited only.]*

---

## 6.2 Plate frequencies

For free vibration the load is the inertia of the plate, $q = -\rho h\,\partial^2 w/\partial t^2$, where $\rho h$ is the mass per unit area (including anything smeared over the plate, such as solar cells). Harmonic motion at angular frequency $\omega$ turns the biharmonic equation into an eigenvalue problem,

$$D\nabla^4 w = \rho h\,\omega^2 w$$

### 6.2.1 Simply supported, clamped and free edges

For a simply supported rectangle the Navier modes $\sin(m\pi x/a)\sin(n\pi y/b)$ are exact eigenfunctions, and

$$f_{mn} = \frac{\pi}{2}\left[\left(\frac{m}{a}\right)^2 + \left(\frac{n}{b}\right)^2\right]\sqrt{\frac{D}{\rho h}}$$

Leissa's NASA SP-160 collects solutions and tabulated frequency parameters for plates with every combination of simply supported, clamped and free edges, and for many point-supported and cut-out cases, from the literature up to 1969 [NASA-SP-160]. A designer uses it the way a stress engineer uses a handbook of stress-concentration factors: to get a first number quickly and to check a numerical model.

Clamping all four edges roughly doubles the first frequency of a simply supported plate of moderate aspect ratio. Problem 6.1 shows this for a 200 × 300 × 2 mm aluminium plate: 175.3 Hz simply supported against 332.0 Hz clamped, a ratio of 1.89. Real bolted edges sit between the two. A panel screwed to a frame every 30 mm behaves close to clamped in the first mode; one held by a few screws behaves closer to simply supported, and between the screws the edge is partly free.

### 6.2.2 Point-supported plates and the Rayleigh–Ritz method

Stowed solar panels, circuit boards and many covers are held at points. Closed-form solutions for point supports exist only for a few cases, so a numerical method is needed. The Rayleigh–Ritz method writes the deflection as a sum of assumed functions with unknown coefficients,

$$w(x,y) = \sum_{i}\sum_{j} c_{ij}\,P_i(\xi)\,P_j(\eta),\qquad \xi = \frac{2x}{a}-1,\ \eta = \frac{2y}{b}-1$$

and makes the Rayleigh quotient stationary. The strain energy of the plate is

$$U = \frac{D}{2}\iint\left[w_{,xx}^2 + w_{,yy}^2 + 2\nu w_{,xx}w_{,yy} + 2(1-\nu)w_{,xy}^2\right]\mathrm{d}x\,\mathrm{d}y$$

and the kinetic energy amplitude is $T = \tfrac12\omega^2\iint\rho h\,w^2\,\mathrm{d}x\,\mathrm{d}y$ plus $\tfrac12\omega^2 m_k w(x_k,y_k)^2$ for any lumped mass $m_k$. Substituting the series gives stiffness and mass matrices $\mathbf{K}$ and $\mathbf{M}$, and the frequencies are the eigenvalues of $\mathbf{K}\mathbf{c} = \omega^2\mathbf{M}\mathbf{c}$.

The scripts in this chapter use Legendre polynomials $P_i$ up to degree 14 in each direction (225 terms) as the assumed functions. They impose no edge condition, so they describe a free plate; supports are added as linear constraints. A point support at $(x_k, y_k)$ requires $\boldsymbol\phi(x_k,y_k)^{\mathsf T}\mathbf{c} = 0$, where $\boldsymbol\phi$ is the row of basis values at that point, and a supported edge is imposed by such constraints at many points along it. Collecting the constraints in a matrix $\mathbf{C}$, any admissible coefficient vector lies in its null space, $\mathbf{c} = \mathbf{Z}\mathbf{a}$ with $\mathbf{C}\mathbf{Z} = \mathbf{0}$, and the reduced problem $\mathbf{Z}^{\mathsf T}\mathbf{K}\mathbf{Z}\,\mathbf{a} = \omega^2\mathbf{Z}^{\mathsf T}\mathbf{M}\mathbf{Z}\,\mathbf{a}$ satisfies the supports exactly. This is cleaner than modelling supports as stiff springs, which needs a stiffness large enough to act rigid and small enough not to spoil the conditioning.

The method is checked against known answers (`analysis/ch06_plates.py`, NUMBERS_ch06):

- With all four edges constrained it must reproduce the simply supported closed form. For the EOSAT-1 wing panel of §6.5 it gives 47.5726245 Hz against the closed-form 47.5726245 Hz.
- With no constraints it must return three rigid-body modes at zero frequency, which it does, followed by the first free-free elastic modes at 29.10, 31.71 and 70.45 Hz.
- With the four edges simply supported and one extra point support at the centre, it must agree with an independent finite-difference solution (§6.2.3). Ritz gives 86.38 Hz; finite differences give 85.64, 86.33 and 86.37 Hz on 21-, 41- and 81-point grids, extrapolating to 86.38 Hz.

A point support is a singularity in Kirchhoff theory (the deflection has a logarithmic term near the point), so polynomial series converge slowly for point-supported plates. For the six-point panel of Table 6.1 (§6.5.3) the first frequency falls from 39.28 Hz with degree 8 to 39.17, 39.05, 39.02 and 38.99 Hz with degrees 10, 12, 14 and 16. Degree 14 is within 0.1 % of degree 16, which is ample for design; the trend shows that the converged value is slightly lower, as it must be for a Ritz upper bound.

### 6.2.3 A finite-difference check of a plate eigenproblem

The finite-difference method replaces derivatives by differences on a grid of spacing $h_x, h_y$. The second-derivative operator at interior node $i$ is $(w_{i-1} - 2w_i + w_{i+1})/h^2$. For a simply supported plate, $w = 0$ on the edge and the zero-moment condition makes $\nabla^2 w = 0$ there too, so the biharmonic operator is the square of the Laplacian built with zero boundary values. That is exact to second order and lets the operator be assembled in three lines with sparse Kronecker products.

A clamped edge needs a ghost node outside the plate. Zero slope at the edge node 0 means $w_{-1} = w_1$, so the fourth-difference row for the first interior node, $(w_{-1} - 4w_0 + 6w_1 - 4w_2 + w_3)/h^4$, becomes $(7w_1 - 4w_2 + w_3)/h^4$ with $w_0 = 0$. The simply supported edge has the odd reflection $w_{-1} = -w_1$, giving $(5w_1 - 4w_2 + w_3)/h^4$. Problem 6.4 asks for this derivation; the script uses it for the clamped plate of Problem 6.1.

Figure 6.1 shows the first four modes of the simply supported wing panel from this solver. Because the error is of order $h^2$, results on two grids $h$ and $h/2$ can be extrapolated: $f \approx (4f_{h/2} - f_h)/3$ (Richardson extrapolation). Figure 6.2 shows the error falling with slope 2 on a log–log plot, the signature of a correctly coded second-order scheme.

![Figure 6.1](figures/out/fig_s1_06_1_plate_modes.png)

**Figure 6.1** — First four modes of the stowed wing panel idealised as simply supported on all edges, from the finite-difference eigen-solve on a 40 × 65 grid. Black lines are nodal lines.

![Figure 6.2](figures/out/fig_s1_06_2_fd_convergence.png)

**Figure 6.2** — Convergence of the finite-difference first frequency with grid spacing for the wing panel, simply supported and simply supported with a centre support, against the closed form and the Rayleigh–Ritz result respectively. The dotted line has slope 2.

---

## 6.3 Sandwich panels

### 6.3.1 Stiffness and failure modes

A sandwich panel separates two thin stiff faces with a light core. The faces carry the bending moment as tension and compression; the core carries the transverse shear and keeps the faces apart. For faces of thickness $t_f$ and modulus $E_f$ whose mid-planes are $d = t_c + t_f$ apart, and a core much less stiff than the faces in its plane, the flexural rigidity is

$$D = \frac{E_f t_f d^2}{2(1-\nu_f^2)}$$

and the transverse shear stiffness per unit width is

$$S = \frac{G_c d^2}{t_c}$$

where $G_c$ is the core's transverse shear modulus in the direction of interest (honeycomb is stiffer in its ribbon direction L than across it, W; this chapter uses the weaker W value throughout). A sandwich gains bending stiffness with $d^2$ at almost no mass, but its shear stiffness is set by a core whose shear modulus is less than one per cent of aluminium's. Under concentrated loads, and in short spans, shear deformation therefore matters. In the Navier solution of §6.1.1 the shear deflection of each term is added to the bending deflection:

$$w_{mn} = \frac{q_{mn}}{\pi^4 D\left[(m/a)^2+(n/b)^2\right]^2} + \frac{q_{mn}}{\pi^2 S\left[(m/a)^2+(n/b)^2\right]}$$

The second term decays more slowly with mode number than the first, so it dominates the local deflection under a small patch load.

The failure modes a designer checks are drawn in Figure 6.3:

- **Face yield or fracture** under the bending moment: $\sigma_f = M/(t_f d)$.
- **Core shear failure**: $\tau_c = Q/d$ against the core's shear strength in the loaded direction.
- **Face wrinkling**, a short-wavelength buckle of the compressed face on the elastic core. A widely used estimate for a face on a thick core is $\sigma_{wr} = 0.5\,(E_f E_c G_c)^{1/3}$, with $E_c$ the core's flatwise compressive modulus.
- **Intracell buckling (dimpling)** of the face between honeycomb cell walls: $\sigma_{ic} = 2E_f/(1-\nu_f^2)\,(t_f/s)^2$ for cell size $s$.
- **Local crushing** of the core under a point load, and **insert pull-out** (§6.3.2).

ECSS-E-ST-32-10 Table 4-3 lists face wrinkling, intracell buckling and honeycomb shear under sandwich structure with an ultimate factor of 1.25 for test-verified satellite structure [ECSS-E-ST-32-10]. In the Phase B chain of Chapter 4 the multiplier on limit load is again 1.875. The ECSS structural materials handbook covers sandwich design in more depth [ECSS-E-HB-32-20].

![Figure 6.3](figures/out/fig_s1_06_3_sandwich_modes.png)

**Figure 6.3** — Failure modes of a sandwich panel (schematic): face failure in bending, core shear, face wrinkling, intracell buckling, local crushing under a point load, and insert pull-out.

### 6.3.2 Inserts

Loads enter a sandwich panel through inserts: metal bushes potted into the core with an adhesive filler, or bonded through the panel. An insert's strength depends on the potting diameter, the core density and height, the face thickness and the load direction, and it is established by test on representative coupons because the analytical methods carry large scatter. ECSS-E-HB-32-22 gives the design methods and the test approach [ECSS-E-HB-32-22]. ECSS-E-ST-32-10 clause 4.1.5.2 names a typical local design factor $K_{LD} = 1.2$ for satellite sandwich discontinuities, joints and inserts, applied in series with the factor of safety [ECSS-E-ST-32-10]. The insert check of WE 6.4 therefore multiplies the limit load by 1.875 × 1.2 = 2.25.

---

## 6.4 Printed circuit boards as plates

A printed circuit board (PCB) is a glass-epoxy plate with copper layers and components. To the structural engineer it is a point-supported plate with smeared mass. Under vibration, solder joints and leads crack in fatigue under board curvature and relative motion, and tall or heavy components overload their leads or pads. Both scale with the board's dynamic deflection and curvature, so the board's first frequency and its response at that frequency are the quantities to control.

For a board on standoffs at its corners the first mode is a dome between the four supports, and nearly all the board's mass moves in it. The response to a random base input follows from Miles' equation applied to that mode (Chapter 9 derives it), corrected by the modal participation factor

$$\Gamma = \frac{\iint \rho h\,\phi\,\mathrm{d}A}{\iint \rho h\,\phi^2\,\mathrm{d}A}$$

for a mode shape $\phi$ normalised to 1 at the response point, which converts the base input into the mode's response there. Strain follows the relative deflection, which for a lightly damped mode is $z \approx \ddot x/\omega_n^2$.

### 6.4.1 Worked example 6.1: an OBC board on four standoffs

**Inputs.** One board of the OBC stack (`tcs.yaml` OBC node 0.35 kg): PC/104 outline 90.17 × 95.89 mm, FR-4 1.6 mm with $E = 20$ GPa and $\nu = 0.13$ (the values of E-06), populated mass 0.100 kg smeared uniformly (11.57 kg/m²), pinned at the four mounting holes of a bought PC/104 board [ASSUMPTION: board mass; EXTENSION S1-X6-02]. With the origin at the corner away from the stack connector and $x$ along the 90.17 mm edge, the holes are at (5.08, 5.08), (85.09, 5.08), (8.89, 90.805) and (82.55, 90.805) mm, the coordinates of two open board designs, which the LibreCube board specification rounds to the nearest half millimetre [PC104-SPEC; LIBRECUBE-BOARD]. The pattern is asymmetric. The pair of holes at the connector end is 73.66 mm apart and the far pair 80.01 mm, so a board turned half a turn does not fit the same four rods. There is no hole at the centre. At 0.100 kg a board, the 0.35 kg node holds three and a half boards; S2 needs 4.7 boards of this kind to explain the node's configured conductance (S2 §5.5.3), and the two volumes record the difference in S2-DR-20. Input: the EOSAT-1 protoflight random envelope (E-03, 8.19 g rms) at the standoffs, damping Q = 10 (E-12).

**Method.** Rayleigh–Ritz with the four point constraints; participation factor and effective mass by Gauss quadrature of the Ritz mode shape; Miles' equation at the first mode with the envelope ASD at that frequency; 3σ values; surface strain from the mode's curvature at the response point, $\varepsilon = \kappa z h/2$.

**Results.** The first mode is 139.8 Hz, a dome with its largest amplitude at the board centre, carrying 82 % of the board's mass as effective mass. With $\Gamma = 1.398$ at the centre and an envelope ASD of 0.0400 g²/Hz at 139.8 Hz:

- Miles response of the mode: 9.37 g rms; 3σ acceleration at the centre $3\Gamma \times 9.37 = 39.3$ g;
- 3σ relative deflection at the centre 0.499 mm;
- 3σ surface strain at the centre 2.98 × 10⁻⁴ (298 microstrain).

A fifth support at the board centre raises the first frequency to 292.8 Hz. The three modes between 292.8 and 330.3 Hz carry 5 % of the board's mass or less, and the first mode with significant effective mass (78 %) is at 431.6 Hz. Its largest response is at the middle of the connector-end edge: 101.6 g at 3σ, a deflection of 0.136 mm and a strain of 230 microstrain. A bought PC/104 board cannot take that support. The PC/104 specification and ISO 17981 give the board four holes, each with a clear circle of 6.4 mm around it, and no hole at the centre [PC104-SPEC; ISO-17981], so the five-point case applies only to a board the project lays out itself, with a fifth hole and its keep-out designed in.

**Comparison with tests.** Published vibration tests of PC/104 boards held at their four corners report first modes between 270 and 500 Hz; one student campaign measured about 270 Hz on a populated board and 282.5 Hz on a single board on standoffs [BRUMMITT-2010; to be confirmed against the thesis for the board masses and the mounting]. The 139.8 Hz computed here is lower because of what the plate model leaves out. A real board is clamped between spacers over a pad about 6 mm across at each hole, where the model pins it at four points. A real stack board also carries the 104-pin stack connector along one edge, which ties that edge to its neighbours, where the model leaves the edge free. The pinned plate is therefore a lower bound on the frequency and an upper bound on the deflection, and the frequency of a bought board comes from its supplier's test or from a low-level survey at incoming inspection.

**Sanity check.** The deflection of 0.50 mm is a small fraction of the 15.24 mm PC/104 stack pitch, so adjacent boards and their components do not touch. The pitch is a choice made for each stack: 15.24 mm is the PC/104 figure, and 15 mm and 16 mm stacks are also flown (§12.5.1), so the value belongs in the mechanical interface record of the stack. The 39.3 g peak is close to the 41.2 g of the imager example in NUMBERS H5, as expected for two modes on the flat 0.04 g²/Hz plateau of the envelope at similar Q. The centre support illustrates a trade that recurs in random-vibration design: on a flat input spectrum, a stiffer board sees a higher acceleration (Miles' response grows with $\sqrt{f_n}$) and a smaller deflection (which falls with $f_n^{-1.5}$). Solder-joint life depends on deflection and curvature, so the stiffer board is the better board even though its accelerometer reading is higher. Chapter 7 uses the 39.3 g figure to size the staking of a tall component.

---

## 6.5 EOSAT-1's stowed wing panel

Each EOSAT-1 wing has two panels of 209 × 342 mm (`geometry.yaml`) and a mass of 1.07 kg (`tcs.yaml`), confirmed by the EnduroSat 6U double-deployable datasheet, which gives the same panel size and 1065 g per wing [ENDUROSAT-6UDSA]. E-06 assumes an FR-4 substrate 1.6 mm thick ($E = 20$ GPa, $\nu = 0.13$), which with half the wing mass per panel gives $D = 6.94$ N·m and an areal density of 7.48 kg/m² including cells and hardware.

### 6.5.1 Worked example 6.2: the edge-supported panel

**Inputs.** As above; all four edges simply supported (the idealisation of NUMBERS H4).

**Method.** Closed form of §6.2.1; finite differences on 20-, 40- and 80-point grids with Richardson extrapolation; Rayleigh–Ritz with edge constraints.

**Results.**

$$f_{11} = \frac{\pi}{2}\left(\frac{1}{0.209^2}+\frac{1}{0.342^2}\right)\sqrt{\frac{6.94}{7.48}} = 47.57\ \mathrm{Hz}$$

The finite-difference values are 47.50, 47.55 and 47.57 Hz on the three grids, extrapolating to 47.572 Hz; Rayleigh–Ritz reproduces the closed form to nine figures. The margin over the RPUG 40 Hz fixed-base minimum is 19 %. Figure 6.1 shows this mode and the next three, computed with the finite-difference solver.

**Sanity check.** The answer is also the upper bound on what a stowed panel can achieve without supports inside its area, because a continuous simple support along every edge is stiffer than any practical arrangement of hold-downs on the edges. A panel that only just clears 40 Hz with ideal edge support will not clear it with real hold-downs. The next example quantifies that.

### 6.5.2 Where the panels stow: design-review finding S1-DR-01

E-06 and the E-10 layout place each stowed wing as a 10 mm stack against the ±Y body face, at $y = \pm 0.123$ m. The ±Y faces of the EOSAT-1 body are 366 × 100 mm (`geometry.yaml`, which lists the ±X faces as 366 × 226 mm and the ±Y faces as 366 × 100 mm). A panel 209 mm wide cannot lie flat against a 100 mm face. The 209 × 342 mm panel fits the 226 × 366 mm ±X faces, which is where double-deployable 6U wings of this size stow on the spacecraft they are sold for.

**Finding S1-DR-01 (first recorded in Chapter 1; register in Appendix E).** The stowed-wing geometry in E-06/E-10 is not physically realisable; the wings must fold over the ±X faces, hinged along the ±Y edges with the hinge axis along body Z (consistent with the deployed geometry in `geometry.yaml`, where the panels run outward along ±Y).

**Consequences and options.**

1. *Mass properties.* With wing +Y folded over +X and wing −Y over −X, the two stowed stacks remain symmetric about the body centre, so the CG of H1b is unchanged. The stowed inertia tensor changes (the wing mass moves from the ±Y faces to the ±X faces); Chapter 12 recomputes it, and S4 should note it for separation dynamics.
2. *Coverage of the −X face.* The thruster is at the centre of the −X face and the UHF tape-spring dipole is on −X near $z = +0.15$ m (`geometry.yaml`). A stowed wing over −X covers both until deployment. The UHF antenna release must either happen after wing deployment or have its own opening in the stowed panel; O1's LEOP sequence and S8 should check the order. The thruster cannot fire before deployment, which LEOP does not ask it to do.
3. *Body-mounted cells.* The ±X faces carry 0.060 m² of cells each (`eps.yaml`); stowed wings shade them until deployment, so pre-deployment power comes from the outward-facing cells of the stowed panels and the ±Y and +Z faces. S3 owns the consequence.
4. *Structural consequence for this chapter.* The panel's hold-down points bear on the ±X walls of the frame, whose windows must leave solid lands at those points.

Chapter 1 proposes the corresponding amendment to E-10; this chapter's analysis assumes the ±X stowage and adds the structural consequence in item 4.

### 6.5.3 Worked example 6.3: hold-down points and design-review finding S1-DR-04

**Inputs.** Panel as in WE 6.2, now with free edges held only at discrete points 10 mm in from the edges [ASSUMPTION: inset]. Each panel of the two-panel stack is treated on its own, which is conservative: the hold-down tie line clamps both panels and any spacers between them, and a stack that acts compositely is stiffer. Patterns from four corner points to a 3 × 4 grid of twelve points; also a hinge-line idealisation, with one long edge simply supported and points along the far edge.

**Method.** Rayleigh–Ritz, degree 14, point constraints by null-space projection (§6.2.2).

**Results.** Table 6.1 lists the first three frequencies for each pattern, and Figure 6.4 plots the first against the number of points.

**Table 6.1** — First three frequencies of a stowed wing panel (FR-4 1.6 mm, 7.48 kg/m²) against the hold-down pattern.

| Supports | $f_1$ (Hz) | $f_2$ (Hz) | $f_3$ (Hz) |
|---|---|---|---|
| 4 corners (E-06) | 13.98 | 36.93 | 46.24 |
| 4 corners + centre | 36.93 | 46.24 | 55.48 |
| 6, grid 2 × 3 | 39.02 | 46.24 | 85.67 |
| 7, grid 2 × 3 + centre | 46.24 | 58.91 | 85.67 |
| 8, grid 2 × 4 | 41.59 | 54.42 | 86.49 |
| 9, grid 3 × 3 | 57.67 | 86.55 | 87.89 |
| 12, grid 3 × 4 | 127.97 | 151.40 | 152.10 |
| Hinge edge + 2 points | 21.24 | 46.96 | — |
| Hinge edge + 3 points | 36.87 | 46.96 | — |
| Hinge edge + 3 points + centre | 46.96 | 55.48 | — |

*[Source: `analysis/ch06_plates.py`, WE 6.3; NUMBERS_ch06 N6.12–N6.24.]*

![Figure 6.4](figures/out/fig_s1_06_4_holddowns.png)

**Figure 6.4** — First frequency of a stowed wing panel against the number and pattern of point supports, for the E-06 FR-4 substrate (bars) and for an aluminium honeycomb substrate 0.3/5/0.3 mm at the same areal density (diamonds). Dashed lines: 40 Hz launcher minimum and 100 Hz goal.

With the four hold-down points of E-06, the stowed panel's first mode is 13.98 Hz, a plate flapping between its corners. Adding supports helps unevenly. A pattern whose support points sit on the nodal lines of the next mode leaves that mode untouched, which is why the frequency 46.24 Hz recurs in several rows: it is a mode with nodal lines along the panel's centrelines, unaffected by supports placed on them. A 3 × 3 grid reaches 57.67 Hz. Only the twelve-point 3 × 4 grid passes the 100 Hz goal of E-07, at 127.97 Hz.

**Finding S1-DR-04 (register in Appendix E).** With the E-06 construction (FR-4 1.6 mm, four hold-down points per wing), the stowed panel's first mode is 13.98 Hz, below the 40 Hz launcher minimum of RPUG §4.1.1 and far below the 100 Hz goal of E-07 [SPX-RPUG]. The baseline does not close.

**Options.**

1. *More hold-down points on the FR-4 panel.* Twelve points in a 3 × 4 grid give 127.97 Hz. One burn-wire release can serve several points if the tie line runs through snubbers at each, as several published low-cost wing releases do [FLORIO-2024; LISY-2023], but every point adds a cup-and-cone or snubber, a load path into the ±X wall and a way for the line to snag at deployment (Chapter 11).
2. *A stiffer substrate.* The flexural rigidity needed for 100 Hz at the same areal density is 355.5 N·m with four corner points, 45.6 N·m with the 2 × 3 grid and 20.9 N·m with the 3 × 3 grid. An FR-4 board would need to be 5.94 mm thick for four points, adding mass. An aluminium honeycomb substrate with 0.3 mm 6061 faces on a 5 mm core has $D = 325.8$ N·m and an areal density of 2.17 kg/m² against 2.96 kg/m² for 1.6 mm FR-4. At the same total areal density (a conservative assumption, since the substrate is lighter) it gives 95.7 Hz on four corner points, 267.3 Hz on six and 395.0 Hz on nine.
3. *Composite stack.* Spacers between the two panels of a wing, clamped by the hold-down preload, make the stack act partly as one sandwich. The gain depends on the friction and preload at the spacers and is best established by test on the engineering model.
4. *Waiver.* Accepting a first mode between 40 and 100 Hz would need the launcher's agreement under RPUG §4.1.1 and a coupled check that the panel mode does not amplify the dispenser input; it is not recommended for a panel that carries brittle cells.

**Recommendation.** Option 2 with six hold-down points (honeycomb substrate, 267.3 Hz), or option 1 with twelve (127.97 Hz) if the FR-4 substrate is retained for cost. Chapter 8 carries the twelve-point FR-4 panel as the baseline for the system model (it is the less stiff of the two closed options) and the honeycomb panel as a sensitivity; Chapter 11 designs the release for whichever the editor confirms. The proposed amendment to E-06 is recorded as EXTENSION S1-X6-03.

**Verification.** By analysis at PDR (this example); by a modal survey of the stowed engineering-model wing on a fixture representing the ±X wall, with the hold-down preload set as in flight, before CDR; and by the low-level signature sweep in the protoflight vibration test, where a shift of the wing mode after the random run is the signature of a loosened tie line, the failure NASA's CubeSat 101 warns about [NASA-CUBESAT101].

---

## 6.6 EOSAT-1's −Z deck carrying the imager

The imager (1.10 kg, `tcs.yaml`, with a 176 mm length along Z) sits on the −Z centreline and points through the −Z face (`geometry.yaml`). E-13 puts it on a machined 6061-T6 bracket fixed by four M3 A286 bolts to the −Z deck, with a first-mode target of 300 Hz for the imager on its mount. The deck is the plate between the bracket and the frame.

### 6.6.1 Worked example 6.4: plain, ribbed or sandwich deck

**Inputs.** Deck clear span 210 mm (along body Y) by 92 mm (along body X), simply supported at its edges by the frame ribs and walls [ASSUMPTION: span inside the frame members; simple support is the lower-stiffness bound]. Bracket feet: four 8 × 8 mm patches on a 70 mm square centred on the deck [EXTENSION S1-X6-01]. Imager CG 88 mm above the deck (half its length). Loads: the 3σ random interface force of NUMBERS H5.4, 444 N, as a limit load; Phase B multiplier 1.875 on ultimate and 1.65 on yield; inserts with $K_{LD} = 1.2$. Materials: 6061-T6 typical; aluminium honeycomb 5052, 3.2 mm cell, about 50 kg/m³, with $G_c = 0.15$ GPa, shear strength 0.90 MPa and flatwise compressive modulus 0.60 GPa in its weaker direction [ASSUMPTION: typical values for a honeycomb of this density; replace with the supplier's certified data]; film adhesive 0.15 kg/m² per face [ASSUMPTION].

Four constructions are compared:

- plain plate, 3.0 mm;
- ribbed plate, 1.5 mm skin with ribs 1.5 mm wide and 6.5 mm tall on a 30 mm grid in both directions (total depth 8 mm);
- ribbed plate as above with ribs 10.5 mm tall (total depth 12 mm);
- sandwich, 0.5 mm 6061 faces on an 8 mm core (total 9 mm).

**Method.** Navier series (151 × 151 terms) for each construction: isotropic for the plain plate, specially orthotropic with smeared rib stiffness for the ribbed plates (the twisting stiffness taken as that of the skin alone, which is conservative), and with the shear term of §6.3.1 for the sandwich. Three quantities:

1. The translation stiffness of the four-patch pattern, $k = 4P/w_b$, and the frequency of the imager translating on the deck, using the Rayleigh quotient with the deck's static deflected shape so that the deck's own mass is included.
2. The rocking stiffness: equal and opposite loads on the two pairs of patches produce a rotation $\theta = \Delta w/s$, giving $k_\theta = M/\theta$. The imager rocks about the deck with its moment of inertia about the deck surface, $I = m h_{cg}^2 + I_{cg}$, where $I_{cg} = m(L^2 + W^2)/12$ for a 176 × 98.3 mm block. Rocking about body X (tilting along the 210 mm span) and about body Y (tilting across the 92 mm span) are computed separately.
3. Stresses under the design ultimate load of 208.3 N per patch, with moments and shears recovered from the series at the patches and at the deck centre.

**Results.** Table 6.2 compares the four constructions.

**Table 6.2** — The −Z deck under the imager: stiffness, frequencies and strength (Phase B, 444 N 3σ limit load).

| Construction | Deck mass (kg) | Translation $f$ (Hz) | Rocking about Y (Hz) | Rocking about X (Hz) | Strength MoS (ultimate) |
|---|---|---|---|---|---|
| Plain 3.0 mm | 0.156 | 487.6 | 290.1 | 229.1 | +7.57 |
| Ribbed, 8 mm deep | 0.112 | 648.3 | 384.0 | 265.8 | +3.37 |
| Ribbed, 12 mm deep | 0.133 | 1164.0 | 697.6 | 479.3 | +8.72 |
| Sandwich 0.5/8/0.5 | 0.066 | 556.4 | 202.1 | 194.8 | core shear +3.29 |

*[Source: `analysis/ch06_plates.py`, WE 6.4; NUMBERS_ch06 N6.27–N6.48.]*

For the sandwich the other checks are: face stress 12.8 MPa at ultimate (MoS +23.3); face wrinkling stress 919 MPa (MoS +71); intracell buckling stress 3775 MPa (MoS +295); insert load at ultimate including $K_{LD}$, 249.9 N against an assumed potted-insert allowable of 1000 N (MoS +3.00) [ASSUMPTION: allowable to be established by coupon test per ECSS-E-HB-32-22].

**Interpretation.** Every construction is strong enough. The design driver is the imager's rocking mode, which is the lowest mode of the imager on its deck in every case. Only the 12 mm ribbed deck puts it above the 300 Hz target, at 479.3 Hz. The plain plate reaches 229.1 Hz, and the shallower ribbed deck 265.8 Hz.

The sandwich is the instructive case. Its bending rigidity (1397 N·m) is about the same as the 12 mm ribbed deck's (1316 N·m), yet its rocking frequency is 194.8 Hz against 479.3 Hz. The difference is transverse shear: under 8 mm patches the core shears locally, and the shear term of the Navier series dominates the deflection at the patches. A sandwich deck would need large potted inserts or a doubler plate under the bracket feet to spread the load, which adds back much of the mass it saves. For a small, heavily loaded deck with concentrated loads, a machined ribbed plate is the better structure. It also has no bonded joints to inspect (Chapter 7).

**Bracket allocation.** The deck and the bracket act in series. If the imager on its bracket, with the bracket fixed to a rigid base, has frequency $f_{br}$, Dunkerley's rule (Chapter 8) gives the combined value $1/f^2 \approx 1/f_{br}^2 + 1/f_{deck}^2$. For a combined 300 Hz on the 12 mm ribbed deck, whose lowest mode is 479.3 Hz, the bracket alone must reach 384.7 Hz. That number goes into the bracket specification.

**Sanity check.** Deflections at the feet are 14 to 80 nanometres per newton of imager load (14 nm/N for the 12 mm ribbed deck, 80 nm/N for the plain plate), consistent with an aluminium plate a few millimetres deep spanning 92 mm. The rocking frequencies are lower than the translation frequencies by factors of 2.1 to 2.9, as expected for a mass whose centre of gravity sits 88 mm above a 70 mm bolt pattern: the lever arm amplifies the rotational compliance. The strength margins are large because the deck is sized by stiffness.

**Design decision.** EOSAT-1's −Z deck is the 12 mm ribbed plate, 0.133 kg [EXTENSION S1-X6-01]; the bracket must reach 384.7 Hz on a rigid base. Chapter 7 sizes the bolts that join them, and Chapter 10 checks the deck with a shell finite element model that includes the aperture for the imager's optics, which the Navier model leaves out.

---

## Summary

Plates set many of a small spacecraft's first modes and worst responses. The flexural rigidity $D$, the Navier series for simply supported plates and the closed-form frequency $f_{11}$ give quick answers; finite differences with Richardson extrapolation and the Rayleigh–Ritz method with exactly imposed point constraints handle clamped, free and point-supported plates and check each other. Sandwich panels add bending stiffness for little mass but are shear-flexible under concentrated loads, and they bring five more failure modes and inserts with large scatter. On EOSAT-1, the stowed wing panel reaches 47.57 Hz only with ideal edge support. The baseline's four hold-down points give 13.98 Hz, below the launcher minimum, and the baseline's stowage on the ±Y faces does not fit; both are recorded as design-review findings with options, of which a honeycomb panel on six points (267.3 Hz) or the FR-4 panel on twelve (127.97 Hz) closes. The imager's −Z deck is governed by the imager's rocking mode, which only a 12 mm ribbed plate lifts above 300 Hz. An OBC board pinned at the four holes of the PC/104 pattern has its first mode at 139.8 Hz and a 3σ centre deflection of 0.50 mm, a lower bound beside the 270 to 500 Hz measured on such boards. A centre support cuts the deflection by a factor of 3.7, and only a board the project designs itself can have one.

---

## Problems

**6.1** Compute $f_{11}$ of a 6061 aluminium plate 200 × 300 × 2 mm simply supported on all edges, and its first frequency with all edges clamped (finite differences with Richardson extrapolation). Compare.
*Answer:* SSSS 175.3 Hz (closed form); CCCC 329.0, 331.2, 331.8 Hz on 20, 40, 80-point grids, extrapolated 332.0 Hz; ratio 1.89.

**6.2** The stowed wing panel of WE 6.2 (edge-supported) carries a 0.2 kg unit at its centre. Estimate $f_1$ by Rayleigh's method with the panel's modal mass at the centre, $\rho h a b/4$, and compare with a Ritz solution that includes the point mass.
*Answer:* modal mass 0.134 kg; Rayleigh 30.1 Hz; Ritz 29.1 Hz. The Rayleigh estimate keeps the unloaded mode shape and is 3 % high.

**6.3** A sandwich panel with 6061 faces and $d = 8.5$ mm carries a limit bending moment of 50 N·m/m at an insert. Size the face thickness for ultimate with FOSU 1.25 in the Phase B chain and $K_{LD} = 1.2$.
*Answer:* factor 2.25; required $t_f = 2.25 \times 50/(0.0085 \times 310\ \mathrm{MPa}) = 0.043$ mm; minimum gauge, handling, wrinkling and insert strength govern instead.

**6.4** Write the finite-difference fourth-derivative row for the first interior node next to a clamped edge, and for a simply supported edge. Test the clamped operator on Problem 6.1.
*Answer:* clamped $(7w_1 - 4w_2 + w_3)/h^4$; simply supported $(5w_1 - 4w_2 + w_3)/h^4$; see Problem 6.1 for the test.

**6.5** Explain why the edge-supported value of WE 6.2 (47.57 Hz) is optimistic for a stowed panel held at discrete points, and describe a stowed configuration for which a simple-support idealisation would be pessimistic.
*Answer:* discrete points leave the edges between them free (Table 6.1: 13.98–127.97 Hz depending on pattern). A panel bonded or screwed along its full perimeter to a stiff frame, or clamped between spacers over its area, is stiffer than simply supported.

**6.6** For WE 6.1, how much does a central standoff raise the frequency of the first mode with significant effective mass, and what happens to the 3σ acceleration and deflection?
*Answer:* from 139.8 Hz to 431.6 Hz (the three modes between 292.8 and 330.3 Hz carry 5 % of the mass or less); 3σ acceleration rises from 39.3 g to 101.6 g, deflection falls from 0.499 mm to 0.136 mm, strain from 298 to 230 microstrain. A bought PC/104 board has no centre hole, so the result applies to a board the project designs.

**6.7** Compute the intracell buckling stress of a 0.3 mm 6061 face on honeycomb with a 6.4 mm cell, and compare it with the face yield stress.
*Answer:* $\sigma_{ic} = 340$ MPa, above the typical 276 MPa yield: the face yields first; with a 9.5 mm cell $\sigma_{ic} = 154$ MPa and the face dimples before it yields.

**6.8** In WE 6.4, the sandwich deck has nearly the same $D$ as the 12 mm ribbed deck but rocks at 194.8 Hz against 479.3 Hz. Identify the term of the Navier series responsible and propose two design changes that would raise the sandwich's rocking frequency.
*Answer:* the shear term $q_{mn}/(\pi^2 S[(m/a)^2+(n/b)^2])$; spread the patch loads (large potted inserts or a doubler), use a denser core (higher $G_c$), or a thicker core (S grows with $d^2/t_c$).

---

## References

Sources are listed in full in `SOURCES.md`; keys used in this chapter:

- [BRUMMITT-2010] M. Brummitt, master's thesis on CubeSat vibration testing, California Polytechnic State University, San Luis Obispo, 2010 (read second-hand; title and test conditions to be confirmed).
- [ECSS-E-HB-32-20] ECSS, *Structural materials handbook*, ECSS-E-HB-32-20 Parts 1A–8A, 2011.
- [ECSS-E-HB-32-22] ECSS, *Insert design handbook*, ECSS-E-HB-32-22A, 2011.
- [ECSS-E-ST-32-10] ECSS, *Structural factors of safety for spaceflight hardware*, ECSS-E-ST-32-10C Rev.2 Corr.1, 2019.
- [ENDUROSAT-6UDSA] EnduroSat, *6U Deployable Solar Array* product page and datasheet.
- [FLORIO-2024] A. Florio, "Low-Cost Hold-Down and Release Mechanism for Small Satellite Deployable Solar Wings", SmallSat 2024.
- [ISO-17981] ISO, *Space systems — Cube satellite (CubeSat) interface*, ISO 17981:2024 (read as the FDIS sample).
- [LIBRECUBE-BOARD] LibreCube, *Board specification* (open).
- [LISY-2023] C. Lisy et al., "The Design, Analysis and Testing of Low Cost Dual Deployable Solar Panels for Small Satellite Missions", SmallSat 2023.
- [MIT-16.20] P. A. Lagace, *16.20 Structural Mechanics*, MIT OpenCourseWare, 2002.
- [NASA-CUBESAT101] NASA CSLI, *CubeSat 101*, 2017.
- [NASA-SP-160] A. W. Leissa, *Vibration of Plates*, NASA SP-160, 1969.
- [PC104-SPEC] PC/104 Consortium, *PC/104 Specification*, Version 2.6.
- [SPX-RPUG] SpaceX, *Rideshare Payload User's Guide*, Version 11, 2026.
