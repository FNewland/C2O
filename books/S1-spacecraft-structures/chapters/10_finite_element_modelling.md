# Chapter 10 — Finite element modelling with open solvers

> **Recommended background.** Chapter 5 (the frame and its proposed parameters, EXTENSION S1-X5-01), Chapter 6 (plate frequencies, the stowed wing and the 12 mm ribbed −Z deck, S1-X6-01), Chapter 8 (lumped modal models, effective mass and the frequency allocation) and Chapter 9 (random response by modal superposition). ECSS-E-ST-32-03C for finite element model checks; the CalculiX CrunchiX User's Manual for keywords and element types; the Gmsh reference manual for scripted meshing.

Chapters 5 to 9 analysed EOSAT-1 by hand and with small models written for the purpose: a box beam, a plate, a twelve-degree-of-freedom chain, a single oscillator. Each answered one question and each rested on idealisations that a reviewer can see. A finite element (FE) model answers many questions at once, with fewer visible idealisations and more hidden ones. It is the main analysis tool of a structural engineer from Phase B onwards and the model that the test of Chapter 13 is correlated against in Chapter 14.

This chapter builds EOSAT-1's FE model with free software: Gmsh for geometry and mesh, CalculiX for the solution, and Python for everything around them. It does so in the order a careful analyst follows. The toolchain is benchmarked on problems with known answers before it is trusted. The model is built from stated idealisations, each traceable to an earlier chapter. It is checked the way ECSS-E-ST-32-03 requires before any result is used. Only then are modes, effective masses, random responses and stresses extracted, compared with the hand results and reported so that someone else can reproduce them.

> **Computed for the former module.** The EOSAT-1 results of this chapter were computed before 4 December 2026 with the former monopropellant module (1.15 kg dry and 0.400 kg of propellant at z = +52 mm, 0.77 kg unallocated, 12.40 kg wet). The iodine unit of Table 1.1 is 0.82 kg dry with 0.378 kg of iodine at the same position, 1.10 kg is unallocated and the wet mass is 12.378 kg. The results concerned are the oscillator of §10.2.2, the mass and centre-of-gravity checks of §10.4 with Figure 10.2, WE 10.2 to WE 10.4 with Tables 10.3 to 10.5 and Figure 10.5, the EOSAT-1 panel of Figure 10.3 and the EOSAT-1 rows of Table 10.6. They have not been rerun for the iodine unit and are to be read as results for the former module (finding S1-DR-14, Appendix E).

## Learning objectives

By the end of this chapter, you will be able to:

1. Choose element types, mesh density and idealisations (shells, beams, point masses, rigid elements, springs) for a CubeSat model, and say what each idealisation hides
2. Script geometry, mesh, input deck, solution and post-processing with free software
3. Perform and document the ECSS-E-ST-32-03 model checks and diagnose the errors they reveal
4. Run modal, unit-gravity and base-excited random analyses and extract effective masses, responses and stresses
5. Judge mesh convergence and compare FE results with the hand analyses of Chapters 5 to 9
6. Report an FE analysis so that another engineer can reproduce it

---

## 10.1 What an FE model is for in a CubeSat project

An FE model of a CubeSat serves four purposes, and each sets a different requirement on the model.

- **Frequencies and modal effective masses**, to show compliance with the launcher's minimum frequency and the frequency allocation (Chapter 8). The model needs correct mass distribution and correct stiffness of the primary load paths; local detail matters little.
- **Unit environments**, the accelerations at unit interfaces under random and sine input, to set unit test levels and to check unit qualification (Chapter 9). The model needs the units' own mounting stiffness, at least as an oscillator, and a credible damping value.
- **Stresses and margins** under the design loads (Chapter 4). The model needs enough mesh where stress is recovered, and the analyst needs to know which stresses are artefacts of idealisation.
- **Test prediction and correlation** (Chapters 13 and 14). The model needs the test boundary condition, and its uncertain parameters must be few and identifiable.

ECSS-E-ST-32 asks for the mathematical models used for verification to be validated, and ECSS-E-ST-32-03 sets out what an FE model must contain and which checks it must pass before it is delivered or used [ECSS-E-ST-32; ECSS-E-ST-32-03]. A CubeSat team rarely delivers its model to a launcher, since a dispensed CubeSat is qualified against envelope spectra and the dispenser supplier does not recommend coupled CubeSat–dispenser models (Chapter 2) [EXOPOD-NOVA, §3.6]. The checks still apply, because an unchecked model is a source of confident wrong numbers.

---

## 10.2 Idealisation

An FE model is a set of idealisations made explicit. For a 6U CubeSat the choices are well established.

### 10.2.1 Shells for panels and frames

The walls, decks and body panels are thin plates, so they are modelled with shell elements: four-node (S4) or eight-node (S8R) quadrilaterals in CalculiX, which expands them internally into one layer of three-dimensional elements [CCX-2.24]. Benchmark 1 of Section 10.6 shows the practical difference: on the stowed wing panel the eight-node element is within 0.72 % of the closed form with a 4 × 6 mesh, while the four-node element needs 32 × 52 elements to match it. This book uses S8R.

A machined frame with lightening windows behaves differently from a plate, and modelling it as one hides its true stiffness. Chapter 5 proposed a generic frame with 1.0 mm walls that keep 40 % of the stiffness of a solid wall (EXTENSION S1-X5-01). A uniform 1.0 mm shell with 40 % of the modulus reproduces that membrane stiffness, but its bending stiffness would be that of a 1 mm sheet, far below that of a windowed wall with machined lands, and the model would show spurious local wall modes from 56 Hz upwards carrying almost no mass (a free-free run with that wall gives its first elastic modes at 56.1, 59.4 and 63.7 Hz, against 127.8 Hz with the wall adopted below; `ch10_wall_variant.py`). This model therefore gives the walls a bending-equivalent thickness of 3.0 mm and a modulus of 9.56 GPa, chosen so that the product of modulus and thickness, the membrane stiffness, equals 40 % of a solid 1.0 mm 7075 wall [ASSUMPTION: the 3.0 mm bending-equivalent thickness represents a wall with lands and ribs; replace it by a model of the actual wall pattern once the frame is drawn]. The same device represents the 12 mm ribbed −Z deck of Chapter 6 as a 5.89 mm plate with the ribbed deck's flexural rigidity of 1316 N·m (S1-X6-01); stresses in the ribs are then recovered by hand from the shell's bending moments (Section 10.5.2).

### 10.2.2 Beams, point masses and rigid elements for units

The corner rails are beams sharing nodes with the walls. The 8.5 × 8.5 × 2.0 mm angle of S1-X5-01 has an area of 30 mm²; the model uses a square section of the same area (B32 elements), which reproduces its axial stiffness, the property that matters when the rails act as flanges of the box, and underestimates its own bending stiffness, a minor term.

Units are point masses at their centroids (E-10) connected to the structure by rigid "spiders" (CalculiX `*RIGID BODY`) to the nodes at their fixing points. A spider transmits the unit's inertia to the right places, but it also makes the patch of structure it spans rigid, which stiffens the model locally and raises frequencies; the effect shrinks as the mesh is refined and the spider spans fewer elements (Section 10.6). A distributing coupling (CalculiX `*COUPLING` with `*DISTRIBUTING`, the RBE3 of other codes) avoids the stiffening but in CalculiX requires a facial surface, which is awkward on shell edges; the rigid spider is used here and its effect is shown by the convergence study.

Units whose own mounting is flexible are oscillators: the mass sits on a node joined to the spider's reference node by springs (`SPRING2` elements) tuned to the unit's frequency on a rigid base. EOSAT-1's model uses three, the same as Chapter 8's lumped model so that the two can be compared:

- each stowed wing, 1.07 kg, on a spring of 6.92 × 10⁵ N/m normal to its ±X face, the 127.97 Hz of the twelve-point panel (Chapter 6; WE 9.2 showed that this places the whole wing mass at the panel's lowest frequency, a conservative choice for the system's first mode);
- the imager, 1.10 kg, on springs of 6.43 × 10⁶ N/m in each direction, the 384.7 Hz bracket allocation of Chapter 6, so that the deck's flexibility comes from the model;
- the propulsion module (former module), 1.55 kg, on springs of 1.31 × 10⁷ N/m, its 462.5 Hz strut-frame frequency from Chapter 5.

### 10.2.3 Joints: rigid, spring or detailed

Bolted joints between walls, decks and rails are modelled as continuous (shared nodes). This is the largest single source of excess stiffness in a CubeSat model, because a bolted joint with a gap between fasteners is softer than a continuous seam. Spring elements at joints, with stiffness from Chapter 7's joint diagram, are the next level of detail; a detailed solid model of a joint is used only when a joint's stress is in question. Chapter 14 shows that the stiffness of the rail-end interface and of the imager bracket joint are the parameters a test most often corrects.

### 10.2.4 Boundary conditions in a dispenser

A dispensed CubeSat is held by its rails: clamped laterally along their length by the dispenser's rail clamps (1431–4365 N for a 6U in the EXOpod Nova) and axially between the pusher plate and the door [EXOPOD-NOVA, §4.2.1]. The SpaceX guide asks for the frequency requirement to be shown in a fixed-base modal analysis [SPX-RPUG, §4.1.1]. Two boundary conditions bracket the reality, and the model runs both:

- **BC A, rail ends:** the eight rail-end nodes fixed in translation, as Chapters 5 and 8 assumed ("fixed at the rail ends");
- **BC B, rails held:** every node along the four rails fixed laterally (X and Y), and the rail ends fixed axially, which represents the dispenser's clamps.

Each support node is connected to its own fixed "ground" node by stiff springs ($10^{12}$ N/m) and the reactions are read at the ground nodes. CalculiX reports reaction forces at expanded beam and shell nodes in a form that is easy to misread (a first attempt on a small cantilever returned reactions several times its weight, partly in the wrong direction); ground springs give clean reactions and are the device used here.

---

## 10.3 The open toolchain: Gmsh, CalculiX, code_aster, SALOME

Figure 10.1 shows the route. A Python script defines the geometry and every input from the configuration and the earlier chapters; Gmsh builds the geometry and a structured quadrilateral mesh through its Python interface [GMSH-4.15]; a short writer produces the CalculiX input deck; `ccx` solves it; and Python reads the `.dat` and `.frd` results, performs the checks and post-processing, and caches the results so that the book's figures and tables can be rebuilt without the solver.

![Figure 10.1](figures/out/fig_s1_10_1_toolchain.png)

**Figure 10.1** — The open FE route of this chapter. Every step is a script in `analysis/` (`ch10_fe_common.py` for the shared functions, `ch10_fe_benchmarks.py`, `ch10_eosat1_fe.py`, `ch10_eosat1_post.py`, `ch10_fe_modeshapes.py`).

CalculiX is a free three-dimensional structural FE program by Guido Dhondt and Klaus Wittig; its solver `ccx` reads an input format close to that of Abaqus and supports the shell, beam, mass, spring and rigid-body elements and the `*FREQUENCY` and `*STATIC` procedures used here [CALCULIX-SITE; CCX-2.24]. The analyses in this chapter were run with ccx 2.21 as packaged by Ubuntu, while the cited manual is for version 2.24; every keyword used is documented in both. code_aster, developed by EDF, is a second free solver with a long verification record, usually used with the SALOME platform for pre- and post-processing [CODE-ASTER; SALOME]. Its strength for a CubeSat project is as an independent cross-check of a CalculiX result (Problem 10.7); running two solvers on one geometry catches errors that come from a solver's conventions.

The planned series tool `fe_bridge` (tool T4 of `tools/TOOL_MAP.md`) will carry this route as a package with a YAML input and automatic checks. It is not yet built; the scripts of this chapter are its prototype.

---

## 10.4 Model checks (ECSS-E-ST-32-03)

ECSS-E-ST-32-03 clause 5 lists the checks an FE model passes before use: geometry and topology checks, a rigid-body check of the mass matrix and the stiffness matrix, a unit-load check, and checks of mass and centre of gravity against the mass budget; typical acceptance values are a rigid-body strain energy of at most 10⁻³ J and residual forces of at most 0.1 N for unit rigid motion, and a residual work ratio of order 10⁻⁸ for the static solution [ECSS-E-ST-32-03]. The checks are cheap and they find real errors, as the first version of EOSAT-1's model showed.

### 10.4.1 Geometry and topology

The structured mesh from Gmsh has no free edges inside a face, and walls and decks share their edge nodes because Gmsh meshes the shared curves once. The topology check that matters most in this model is at the spiders: no node may belong to two rigid elements, and no spider may collapse onto fewer nodes than it was meant to have. The model's writer refuses to build a deck that violates either, a check added after the free-free run described next.

### 10.4.2 Rigid-body checks and free-free modes

A free-free model (no supports) must have exactly six modes at zero frequency, the rigid-body motions, and no more. Extra zero-frequency modes are mechanisms: parts connected by too few constraints. Fewer than six means a hidden constraint, usually a node fixed by mistake.

The first version of EOSAT-1's model had eight. The side-bay units (battery, OBC, TT&C, AOCS) were each attached to two decks by a spider, and the nearest-node search placed the battery's and the AOCS unit's spiders on the same nodes of the mid deck, and likewise the OBC's and the TT&C's. A node in two rigid bodies is over-constrained in CalculiX's formulation, and the solver produced one spurious zero-energy mode per shared pair. Removing the units one at a time located the fault, and attaching each side-bay unit to one deck and its adjacent side wall removed it. With the corrected model the free-free run gives six modes below 1.28 Hz, 1 % of the first elastic frequency (numerically zero; the largest is 0.001 Hz), and a first elastic mode at 127.8 Hz, the antiphase motion of the two wings.

The stiffness side of the rigid-body check imposes a rigid motion on a statically determinate set of three nodes (three, two and one constrained translations) and looks for strain energy and reaction forces, which should be zero. The motion is imposed directly on structural nodes: imposing it through the ground springs of Section 10.2.4, tried first, left the structure unmoved and the springs carrying the whole displacement, a reminder that each check needs its own small validation. For unit translations along X, Y and Z the largest strain energy is 7.6 × 10⁻¹⁶ J and the largest residual force 8.3 × 10⁻⁵ N; for a rotation about Z of 10⁻³ rad, scaled to 1 rad, they are 2.3 × 10⁻¹⁸ J and 5.7 × 10⁻⁶ N. Every unit reference node moves with the rigid motion to within 10⁻¹¹ m. The model passes with many orders of magnitude to spare, which is normal for a model without mechanisms or grounded springs.

### 10.4.3 Unit-load and residual checks

A unit gravity load (9.80665 m/s²) along each axis, with the model supported at the rail ends, must produce reactions equal to the model's mass times $g_0$, and the moments of the reactions locate the centre of gravity. The reactions are 121.602 N along each axis, which is 12.4000 kg in each direction. A first version of this check returned the right mass for X and nonsense for the centre of gravity, because CalculiX keeps a distributed load from one static step to the next unless the new step says otherwise (`*DLOAD, OP=NEW`); the three "unit" load cases had become X, X + Y and X + Y + Z. The same error had corrupted the deck stresses of the first run, which were discarded.

### 10.4.4 Mass and CG against the mass budget

The model's mass from the free-free run is 12.4002 kg against 12.40 kg in the budget (NUMBERS H1.1), 0.002 % apart; the difference is the rounding of the smeared densities. The centre of gravity from the reaction moments is (0.00, −5.14, +3.37) mm. The budget (NUMBERS H1b) gives (0.0, −5.1, +0.4) mm. X and Y agree. Z differs by 3.0 mm, more than the 1 mm tolerance this project sets itself for the check [ASSUMPTION: project tolerance].

A discrepancy of this kind is the check working. The budget lumps the 3.20 kg structure node at the geometric centre (E-10). The model distributes it, and its decks are not symmetric in mass: the −Z deck is the 0.133 kg ribbed plate chosen in Chapter 6, while the mid and +Z decks share the remaining 0.667 kg of the deck allocation. Moving 0.20 kg of deck from −Z to +Z, 183 mm from the centre, shifts the centre of gravity by +2.96 mm. With that shift applied to the budget, the budget gives (0.0, −5.1, +3.36) mm and the model agrees to 0.04 mm. The model is right and the budget's idealisation is incomplete; the CG still uses 5 % of the CDS allowance in Z (±70 mm, NUMBERS H1b.3). The remedy is to carry the deck masses at their stations in the mass budget, which Chapter 12 does. Figure 10.2 collects the results of these checks.

The free-free run also reports the model's inertia about the origin: 0.155, 0.124 and 0.064 kg·m² about X, Y and Z, against the configured (0.180, 0.150, 0.060) kg·m² (`aocs.yaml`). The model concentrates the unit masses near the centre and the smeared masses on the walls, while the configured tensor is that of a uniform box (NUMBERS H2.1); Chapter 12 builds the inertia from the unit list and reaches 0.197, 0.159 and 0.077 kg·m² with the structure spread as a shell. The three estimates bracket the configured values, which is as much as a stowed inertia tensor can be known before it is measured.

![Figure 10.2](figures/out/fig_s1_10_2_checks.png)

**Figure 10.2** — Model-check dashboard for the EOSAT-1 model (nx = 10). Thresholds are the typical values of ECSS-E-ST-32-03 clause 5 and, for the CG, this project's tolerance; the CG row is explained by the deck mass distribution, as the last row shows.

---

## 10.5 Analyses

### 10.5.1 Modal analysis and effective mass

`*FREQUENCY` solves the generalised eigenproblem with mass-normalised modes and reports, for each mode, the participation factors $\Gamma_i = \boldsymbol\phi_i^T\mathbf{M}\mathbf{r}$ and the effective masses $\Gamma_i^2$ for the six rigid-body directions [CCX-2.24]. Their sum over all modes, with the mass at the supports, equals the total mass (Chapter 8). The model asks for 60 modes, which reach 864 Hz with BC A and 980 Hz with BC B.

### 10.5.2 Quasi-static unit-g and design-load cases

The unit-g cases of Section 10.4.3 double as load cases. Because the analysis is linear, the stress under any quasi-static load is a combination of the three unit-g stress fields. The Phase B design yield load is 1.65 times the limit load (NUMBERS H6.2): 10 g axial, and 17 g lateral in any direction in the XY plane (E-02). The lateral case is evaluated by sweeping the direction of the 17 g load in 5° steps and taking the largest von Mises stress at any integration point.

Shell stresses are recovered at the integration points through the thickness of the expanded elements (`*EL PRINT`). For the bending-equivalent −Z deck, the shell's surface stress $\sigma_s$ corresponds to a bending moment per unit width $m = \sigma_s t_{eq}^2/6$, and the stress at the tip of a rib follows from the ribbed section's second moment per unit width $I_w$ and the distance $c$ from its neutral axis to the rib tip:

$$\sigma_{rib} = \frac{m\,c}{I_w} = \sigma_s\,\frac{t_{eq}^2\,c}{6\,I_w}$$

For Chapter 6's deck (1.5 mm skin, ribs 1.5 mm wide and 10.5 mm tall on a 30 mm grid) the neutral axis is 2.31 mm above the skin's outer face, $I_w$ = 19.1 mm³ and $c$ = 9.69 mm, so the rib stress is 2.93 times the equivalent shell's surface stress. The same section gives a flexural rigidity of 1477 N·m, 12 % above Chapter 6's smeared 1316 N·m, which used a more conservative smearing; the model uses Chapter 6's value.

### 10.5.3 Random response by modal superposition

The random response at a point uses the modal results directly, as Chapter 9 derived. For base excitation along axis $d$ and a response degree of freedom $j$,

$$H_{a,j}(f) = 1 + \sum_i \frac{\phi_{ji}\Gamma_{id}\,\Omega^2}{\omega_i^2 - \Omega^2 + 2i\zeta\omega_i\Omega}$$

with $\phi_{ji}$ read from the `.dat` file for the unit's mass node, $\Gamma_{id}$ from the participation table, $\zeta$ = 0.05 for every mode (E-12), and the response PSD $|H_{a,j}|^2 P_{in}$ integrated over 20–2000 Hz. CalculiX can also solve the base-excited response directly (`*MODAL DYNAMIC` or `*STEADY STATE DYNAMICS` with base motion); computing it in Python from the modal results keeps the damping, the input spectrum and the truncation check in view.

---

## 10.6 Convergence and verification against hand results

### 10.6.1 Worked example 10.1: benchmark first

**Inputs.** Benchmark 1: the stowed wing panel of NUMBERS H4, simply supported on all edges, 209 × 342 × 1.6 mm FR-4 with $E$ = 20 GPa, $\nu$ = 0.13 and 7.48 kg/m²; closed form (Leissa, NASA SP-160) 47.57 Hz for the first mode and 86.38 Hz for the second [NASA-SP-160]. Benchmark 2: an aluminium 7075 cantilever 366 × 10 × 2 mm, $E$ = 71.7 GPa, $\rho$ = 2810 kg/m³; Euler–Bernoulli closed forms: tip deflection 34.19 mm under 1 N, first two weak-axis bending frequencies 12.18 and 76.35 Hz, first stiff-axis frequency 60.92 Hz.

**Method.** Gmsh structured meshes; CalculiX `*FREQUENCY` and `*STATIC`; plates with S4 and S8R on four meshes; the cantilever with ten B32 beam elements and with a 20 × 2 S8R shell strip (`analysis/ch10_fe_benchmarks.py`).

**Results.** Tables 10.1 and 10.2 give the two benchmarks, and Figure 10.3 (left) plots the plate convergence.

**Table 10.1** — WE 10.1: first frequency of the SSSS wing panel against mesh and element type (closed form 47.57 Hz).

| Mesh (short × long) | Elements | S4 (Hz) | S4 error | S8R (Hz) | S8R error |
|---|---|---|---|---|---|
| 4 × 7 | 28 | 123.28 | +159 % | 47.23 | −0.72 % |
| 8 × 13 | 104 | 56.41 | +18.6 % | 47.42 | −0.33 % |
| 16 × 26 | 416 | 48.13 | +1.17 % | 47.45 | −0.26 % |
| 32 × 52 | 1664 | 47.57 | −0.007 % | 47.45 | −0.26 % |

*[Source: `analysis/ch10_fe_benchmarks.py`; NUMBERS_ch10 F10.1–F10.10.]*

**Table 10.2** — WE 10.1: cantilever benchmark.

| Quantity | Closed form | B32, 10 elements | S8R, 20 × 2 |
|---|---|---|---|
| Tip deflection, 1 N (mm) | 34.19 | 33.06 (−3.29 %) | 33.76 (−1.24 %) |
| First bending frequency (Hz) | 12.18 | 12.46 (+2.25 %) | 12.29 (+0.84 %) |
| Second bending frequency (Hz) | 76.35 | 79.05 (+3.54 %) | 76.99 (+0.84 %) |
| First stiff-axis frequency (Hz) | 60.92 | 61.35 | 60.96 |

*[Source: `analysis/ch10_fe_benchmarks.py`; NUMBERS_ch10 F10.11–F10.16.]*

![Figure 10.3](figures/out/fig_s1_10_3_convergence.png)

**Figure 10.3** — Left: convergence of the SSSS wing-panel benchmark for S4 and S8R shells against the closed form. Right: the EOSAT-1 model's first X, Y and Z modes with significant effective mass against the number of shell elements (BC A).

**Sanity check and interpretation.** The four-node element is far too stiff on coarse meshes, a known property of low-order elements in bending, and converges from above to within 0.007 % on the finest mesh. The eight-node element is within 0.72 % on a 4 × 7 mesh and converges to 0.26 % below the closed form. That residual offset does not change with refinement, so it comes from the element formulation (one layer of three-dimensional elements, with transverse shear and through-thickness effects that Kirchhoff theory leaves out); it is small, and it lies in the conservative direction for a frequency requirement. The beam benchmark shows the expanded B32 beam about 3 % stiff for this thin strip, and the shell strip 1 % stiff; the rails of EOSAT-1 contribute mainly through their axial stiffness, where the beam representation is exact, so the B32 offset is acceptable for them. The plan for this chapter named the cantilever example of the CalculiX manual (§5.1) as a benchmark; the Euler–Bernoulli closed form serves the same purpose and is used instead, because it does not depend on reproducing that example's inputs.

### 10.6.2 Convergence of the EOSAT-1 model

The EOSAT-1 model was run on three meshes (Figure 10.3, right), with 5, 10 and 15 elements across the 100 mm face (741, 3066 and 6822 S8R elements; 2194, 9135 and 20 371 nodes). The first X mode, which carries 3.1–3.2 kg of effective mass, is 123.86, 123.54 and 123.44 Hz. Richardson extrapolation from the three meshes gives 123.27 Hz with an observed order of 1.15, so the nx = 10 model is 0.22 % stiff for this mode. The first Z mode is 271.1, 265.6 and 265.5 Hz. The first Y mode with more than 0.5 kg of effective mass falls from 198.2 to 191.5 and then 184.9 Hz, and on the finest mesh it is a different mode (the fifth instead of the seventh). That mode is the AOCS unit on its spider (Section 10.7), and its frequency falls with refinement because each spider spans less structure on a finer mesh and stiffens it less. The observed order of 1.15, well below the theoretical order of an eight-node element, has the same cause: the spiders and the point loads they introduce converge slowly.

The practical consequence is that the model's global modes are converged at nx = 10, while frequencies of units on spiders are upper estimates that a finer mesh, or a distributing coupling, would lower by a few per cent.

---

## 10.7 The EOSAT-1 model

### 10.7.1 Worked example 10.2: building and checking the model

**Inputs.**

- Envelope 100 × 226 × 366 mm (`geometry.yaml`); masses from `tcs.yaml` and the former `prop.yaml`, 12.40 kg wet (NUMBERS H1.1 now gives 12.378 kg); unit centroids from E-10 with the stowed wings over the ±X faces at $x$ = ±55 mm (S1-DR-01).
- Frame (S1-X5-01): rails as 30 mm² 7075 beams, 0.123 kg; walls 7075, membrane stiffness 40 % of a solid 1.0 mm wall, bending-equivalent thickness 3.0 mm [ASSUMPTION]; together with the walls' lands and ribs, the 1.20 kg frame-and-rails share of E-08.
- Decks: −Z deck the 12 mm ribbed plate, 0.133 kg, as a 5.89 mm equivalent shell (S1-X6-01); mid and +Z decks 3.0 mm 6061 plates carrying 0.3335 kg each, the rest of the 0.80 kg deck-and-bracket share [ASSUMPTION: plate thickness].
- Smeared masses: fasteners, harness, hinges and balance mass (1.20 kg, E-08) and the 0.77 kg unallocated mass (NUMBERS H1.6) uniformly on the walls; body panels (`tcs.yaml`) on their faces.
- Units: battery, OBC, TT&C and AOCS as point masses on rigid spiders to one deck and the adjacent side wall; wings, imager and propulsion module as the oscillators of Section 10.2.2.
- Materials: typical 7075 and 6061 properties (Appendix A).

**Method.** As Sections 10.2 to 10.4 (`analysis/ch10_eosat1_fe.py`, `ch10_eosat1_post.py`). Figure 10.4 shows the mesh.

![Figure 10.4](figures/out/fig_s1_10_4_mesh.png)

**Figure 10.4** — EOSAT-1 shell mesh, nx = 10 (3066 S8R elements on the four walls and three decks, 144 B32 rail elements), with the unit centroids (dots).

**Results.** Figure 10.2 and Section 10.4 give the checks: six rigid-body modes, rigid-body strain energy below 10⁻¹⁵ J, unit-g reactions equal to 12.4000 kg on each axis, mass 12.4002 kg, and a centre of gravity that agrees with the budget once the deck masses are placed at their stations.

**Interpretation.** The model is fit for use. Two of its checks found errors in the first version (shared spider nodes, carried-over loads), and one found an incompleteness in the mass budget (the deck distribution). That ratio is common in practice. The checks take minutes to run; skipping them would have produced a model with two spurious mechanisms and wrong stresses.

### 10.7.2 Worked example 10.3: modes and effective masses

**Inputs.** The checked model, nx = 10; BC A and BC B.

**Method.** `*FREQUENCY`, 60 modes; effective masses from the participation table; the share of each mode's kinetic energy carried by each unit, $m_j|\boldsymbol\phi_j|^2$ for mass-normalised modes, to name the modes (`ch10_fe_modeshapes.py`).

**Results.** Table 10.3 lists the modes that carry significant effective mass, and Figure 10.5 draws three of them.

**Table 10.3** — WE 10.3: modes of the EOSAT-1 FE model with significant effective mass (12.40 kg wet; computed for the former module, S1-DR-14).

| Mode (BC A) | $f$ BC A (Hz) | $m_{eff}$ X / Y / Z (kg) | Unit carrying most kinetic energy | $f$ BC B (Hz) |
|---|---|---|---|---|
| 1 | 123.5 | 3.163 / 0 / 0 | Stowed wings in phase (98 %) | 127.4 (2.218 kg X) |
| 2 | 127.8 | 0 / 0 / 0 | Stowed wings in antiphase | 127.8 |
| 3, 4, 6 | 150.9, 157.3, 186.8 | each < 0.11 | Wall and deck local modes (structure 91–99 %) | 151.0–187.3 |
| 5 | 180.1 | 1.900 / 0 / 0 | Structure with the propulsion module | 187.3 (1.317 kg X) |
| 7 | 191.5 | 0 / 0.967 / 0.182 | AOCS unit (76 %) | 193.7 (0.813 kg Y) |
| 8 | 239.0 | 1.642 / 0 / 0 | Propulsion module (90 %) | 255.8 (1.614 kg X) |
| 9 | 265.6 | 0 / 0.022 / 2.180 | Propulsion module (77 %) | 265.9 (2.160 kg Z) |
| 10 | 281.8 | 0 / 0.080 / 0.027 | Imager (72 %), battery | 283.4 |
| 11 | 283.4 | 0 / 2.104 / 0.006 | TT&C, structure, propulsion module | 289.9 |
| 13 | 307.3 | — | Imager (98 %), X | 309.1 |
| 14 | 316.5 | — | Imager (50 %) with battery, Z | 319.7 |
| Sum, 60 modes | to 864 Hz | 10.99 / 11.41 / 5.83 | | to 980 Hz: 6.75 / 5.33 / 11.10 |

*[Source: `analysis/ch10_eosat1_fe.py`, `ch10_fe_modeshapes.py`; NUMBERS_ch10 F10.20–F10.40.]*

![Figure 10.5](figures/out/fig_s1_10_5_fe_modes.png)

**Figure 10.5** — Three fixed-base modes of the EOSAT-1 model (BC A): the stowed wings in phase at 123.5 Hz, the AOCS unit at 191.5 Hz and the imager at 307.3 Hz. Shell mid-surface coloured by displacement and scaled to the largest shell displacement of each mode; the unit masses, which carry most of the energy, are not drawn.

**Comparison with Chapter 8.** The first mode, the stowed wings in phase with the box following, is 123.5 Hz with 3.163 kg of effective mass; Chapter 8's lumped model gives 122.5 Hz and 3.157 kg. The antiphase wing mode is 127.8 Hz in both. Agreement to 0.8 % on the mode that governs the frequency requirement, from two models that share the wing oscillator but nothing else, is the strongest check this chapter has on the box's stiffness. The FE model differs where its extra detail matters. Chapter 8 mounts the AOCS unit rigidly on the beam; the FE model puts it on a 3 mm deck and the side wall and finds it at 191.5 Hz. The propulsion module's 462.5 Hz strut frame, on a flexible 3 mm mid deck, appears at 239.0 Hz (X) and 265.6 Hz (Z). The imager, on its 384.7 Hz bracket on the ribbed deck, is at 307.3 Hz along X, 7 Hz above E-13's 300 Hz target that Chapter 6's Dunkerley estimate was built to meet.

**Sanity check.** The effective masses of the first twelve modes along X sum to 6.71 kg and over 60 modes to 10.99 kg of 12.40 kg; the remainder sits at the supports and in higher modes. Along Z with BC A only 5.83 kg appears in 60 modes, because with the rail ends fixed the axial direction is stiff and much of the mass moves with the supports until modes well above 864 Hz; with BC B, whose lateral constraint along the rails takes up lateral mass instead, 11.10 kg of Z mass appears in the same number of modes. BC B raises the first mode from 123.5 to 127.4 Hz and lowers its effective mass to 2.218 kg, because holding the rails along their length suppresses the box bending that the wing mode drives; the antiphase mode, which does not bend the box, does not change.

**Design-review finding.** Chapter 8's allocation asks every unit carried by the box to be an octave above the 100 Hz system goal, at 200 Hz or more (Table 8.3). The AOCS unit, 0.90 kg including the reaction wheels, is at 191.5 Hz on the nx = 10 mesh and 184.9 Hz on the finest, below its allocation, and the mode carries 0.97 kg of effective mass in Y. This is recorded as design-review finding **S1-DR-05** (register in Appendix E): *the AOCS unit on a 3 mm plain +Z deck and the −Y wall has its first mode at 185–192 Hz in the FE model, below the 200 Hz allocation of Chapter 8. Options: (a) make the +Z deck a ribbed plate like the −Z deck (Chapter 6's Table 6.2 gives the 12 mm ribbed deck as 0.133 kg against 0.156 kg for a 3 mm plain plate); (b) add a strut from the unit's bracket to the +Y wall; (c) accept after a coupled random analysis shows the wheels' interface levels within their qualification. Recommended: (a), which also raises the TT&C and propulsion module modes.* The same deck carries the TT&C unit and the propulsion module couples with the mid deck, so option (a) is worth applying to both plain decks.

### 10.7.3 Worked example 10.4: random response at the imager and deck stresses

**Inputs.** The modes of WE 10.3 (60 modes); damping $\zeta$ = 0.05 in every mode (E-12); input the protoflight envelope along each axis in turn (E-03); for stresses, the unit-g stress fields of the −Z and mid decks under BC B and the Phase B yield multiplier 1.65 (NUMBERS H6.2); 6061-T6 yield strength 241 MPa [ASSUMPTION: typical minimum value, to be replaced by a design allowable].

**Method.** Section 10.5.3 at the imager's mass node; Section 10.5.2 with rib-stress recovery for the −Z deck (`ch10_eosat1_fe.py`).

**Results.** Table 10.4 gives the imager's response and Table 10.5 the deck stresses.

**Table 10.4** — WE 10.4: random response of the imager in the assembled spacecraft (protoflight envelope, Q = 10), against the single-oscillator estimate of WE 9.1 (13.73 g rms at 300 Hz).

| Input axis | BC A (g rms) | Dominant mode | Peak $\lvert H\rvert$ | BC B (g rms) |
|---|---|---|---|---|
| X | 13.44 | 13, 307.3 Hz | 9.58 at 307.1 Hz | 13.38 |
| Y | 10.10 | 10, 281.8 Hz | 4.18 at 277.5 Hz | 9.63 |
| Z | 13.20 | 14, 316.5 Hz | 6.16 at 313.7 Hz | 13.84 |

*[Source: `analysis/ch10_eosat1_fe.py`; NUMBERS_ch10 F10.41–F10.48.]*

**Table 10.5** — WE 10.4: deck stresses under the Phase B design yield loads (BC B).

| Deck | Limit von Mises, 10 g axial / 17 g lateral (MPa) | Recovery | Design yield stress (MPa) | MoS (yield) |
|---|---|---|---|---|
| −Z, ribbed (equivalent shell) | 2.89 / 5.42 (shell surface) | × 2.93 (rib tip) | 26.2 | +8.19 |
| Mid, 3 mm plate | 3.89 / 13.57 | — | 22.4 | +9.76 |

*[Source: `analysis/ch10_eosat1_fe.py`; NUMBERS_ch10 F10.49–F10.54.]*

**Sanity check.** The imager's X response, 13.44 g rms, is 2.1 % below the WE 9.1 estimate, as expected from a mode at 307 Hz instead of 300 Hz on the same plateau (a higher frequency raises the response as $\sqrt{f_n}$) partly offset by the imager mode's peak transmissibility of 9.58 against 10.05 for a pure oscillator, because 2 % of the mode's energy is in the structure and the other units. The Y response is lower because the imager's Y mode shares its energy with the battery and its transmissibility peaks at 4.18. The −Z deck stresses are small, consistent with Chapter 6, which found the ribbed deck's ultimate margin under the imager's 444 N random load to be +8.72: the deck is sized by stiffness and its strength margins are large.

**Interpretation.** The assembled spacecraft confirms the single-oscillator load of Chapter 9 for the imager to within 4 % along X and Z under both boundary conditions (from 13.20 to 13.84 g rms against 13.73 g rms), so the 444 N interface load and the bracket and joint designs that rest on it stand. The deck margins under the quasi-static design loads are large. The stresses need care in two respects. They are the largest at any integration point, and the largest are next to the spiders, where a rigid patch meets flexible shell; those peaks are artefacts of the idealisation and conservative for a bolted foot, and a small margin would call for a detailed model of the bracket foot. The imager's bracket and fasteners are set by the random loads of Chapter 9, which exceed the quasi-static factors; a random stress analysis of the deck would combine the 3σ responses of WE 10.4 with the stress modes, and is the natural next step if the deck design changes.

---

## 10.8 Writing the FE analysis report

An FE analysis that cannot be reproduced cannot be reviewed. The report that accompanies EOSAT-1's model, and that Chapter 14 updates after correlation, follows a fixed outline:

1. **Purpose and scope**: which requirements the analysis verifies (here STR-06 frequency, STR-07 margins, the unit environments of Chapter 9).
2. **Software and versions**: Gmsh 4.15.2, CalculiX ccx 2.21, Python with NumPy and SciPy, and the scripts and their repository revision.
3. **Model description**: geometry source, element types and counts, materials, every idealisation with its basis and its expected effect (stiffer or softer, by how much), the mass breakdown against the budget, boundary conditions, units and their attachments.
4. **Model checks**: the ECSS-E-ST-32-03 checks with criteria and results (Figure 10.2), including the ones that failed and what was done.
5. **Load cases and analyses**: each case with its inputs and source (spectra, factors, damping).
6. **Results**: frequencies and effective masses, responses, stresses and margins, each with its location and the load case that produces it.
7. **Convergence and comparison with hand methods**: mesh study, the hand and lumped estimates and the explanation of each difference.
8. **Findings and open items**: design-review findings, assumptions to be replaced, and what the test must measure.

For one load case the results section reads, in the form this book uses:

> *Case DL-3, lateral 17 g limit in the XY plane, direction swept in 5° steps, Phase B yield multiplier 1.65, BC B. Largest von Mises stress in the mid deck 13.57 MPa at limit, 22.4 MPa at design yield, at an integration point next to the propulsion module's spider. Allowable 241 MPa (6061-T6, typical minimum, to be replaced by the project allowable). MoS = 241/22.4 − 1 = +9.76. The peak is adjacent to a rigid spider and is conservative for a bolted foot. Script `ch10_eosat1_fe.py`, results `out/ch10_eosat1_fe.json`.*

**Verification.** The model is verified by the ECSS-E-ST-32-03 checks (Section 10.4), by benchmarks of the solver and elements against closed forms (WE 10.1), by convergence (Section 10.6.2), and by comparison with the independent lumped model of Chapter 8 (first mode within 0.8 %) and the single-oscillator estimate of Chapter 9 (imager within 4 %). It is validated by test: the low-level surveys of the protoflight test (Chapter 13) measure the frequencies and transmissibilities, and Chapter 14 correlates the model with them under the test fixture's boundary condition before it is used for any verification claim at CDR.

---

## Summary

Table 10.6 summarises the chapter.

**Table 10.6** — Summary of Chapter 10.

| Topic | Key results |
|---|---|
| Purpose | Frequencies and effective masses, unit environments, stresses and margins, test prediction and correlation |
| Idealisation | S8R shells; bending-equivalent shells for windowed walls and the ribbed deck; beams of equal area for rails; point masses on rigid spiders; oscillators for wings (127.97 Hz), imager bracket (384.7 Hz) and propulsion module (462.5 Hz); BC A rail ends and BC B rails held |
| Toolchain | Gmsh 4.15 → Python deck writer → CalculiX ccx → Python checks and post-processing; results cached |
| Benchmarks | SSSS panel: S8R within 0.72 % on 28 elements, converges to −0.26 %; S4 needs 1664 elements; cantilever B32 within 3.5 %, S8R within 1.3 % |
| Model checks | Six rigid modes; strain energy 7.6 × 10⁻¹⁶ J; residual force 8.3 × 10⁻⁵ N; reactions 12.4000 kg; mass 12.4002 kg; CG within 0.04 mm of the budget with the decks at their stations (3.0 mm in Z without) |
| Errors found by checks | Shared spider nodes (two spurious mechanisms); distributed loads carried between steps; deck masses missing from the CG budget |
| Modes | First mode 123.5 Hz, wings in phase, 3.163 kg (Chapter 8: 122.5 Hz, 3.157 kg); converged to 0.22 %; AOCS unit 191.5 Hz below its 200 Hz allocation (S1-DR-05); imager 307.3 Hz |
| Random and stress | Imager 13.44 / 10.10 / 13.20 g rms (WE 9.1: 13.73); deck MoS +8.19 (−Z ribbed) and +9.76 (mid) at design yield |
| Report | Purpose, software, model, checks, cases, results, convergence and comparison, findings |

---

## Problems

1. **Element choice.** Model the WE 6.2 wing panel (SSSS) in CalculiX with S4 and S8R elements on 4, 8, 16 and 32 elements across the short side. Tabulate the first frequency against the closed form and explain why the S8R result does not converge to it exactly.
   *Answer:* Table 10.1: S4 123.28, 56.41, 48.13, 47.57 Hz; S8R 47.23, 47.42, 47.45, 47.45 Hz against 47.57 Hz; the S8R offset of −0.26 % comes from the expanded-brick formulation (transverse shear and through-thickness effects) and stays the same as the mesh is refined.

2. **A hidden constraint.** In the EOSAT-1 deck, a node of the −Z deck is fixed in Z by mistake. Which ECSS-E-ST-32-03 checks catch it, and what does each show?
   *Answer guide:* the free-free run shows five rigid-body modes instead of six (the Z translation is lost, or a rotation, depending on the node); the rigid-body check shows strain energy and a reaction at that node under a Z translation; the unit-g Z reaction sum at the ground nodes falls short of 121.60 N by the force the stray constraint carries.

3. **Spider or spring.** The imager's bracket is modelled as a 384.7 Hz oscillator on the deck, and the FE model gives the imager mode at 307.3 Hz. Infer the deck's effective frequency by Dunkerley's rule and predict the imager mode if a cheaper bracket of 300 Hz were used.
   *Answer:* deck 511.0 Hz; with a 300 Hz bracket the combined mode is 258.7 Hz, below the 300 Hz target of E-13.

4. **Reaction discrepancy.** A unit-g check returns reactions 2 % below the model's mass times $g_0$. What mass does that represent, and what are the usual causes?
   *Answer:* 0.248 kg; mass elements left out of the element set that carries the gravity load, a density given in the wrong units for one material, or loads carried over from a previous step with the wrong sign.

5. **FE against hand.** Compare the FE first mode with the lumped model of Chapter 8 and with the bare-box frequency of Chapters 5 and 8, and explain the differences.
   *Answer:* 123.5 Hz against 122.5 Hz (+0.8 %) for the wing-dominated mode; the bare box with all masses rigid is 290.5 Hz, much higher, because the first mode lives mostly in the wings' hold-downs.

6. **Reporting.** Write the results paragraph for the 10 g axial case on the −Z deck in the format of Section 10.8.
   *Answer guide:* case, factor 1.65, BC B, limit 2.89 MPa shell surface, × 2.93 rib recovery, design yield 1.65 × 2.89 × 2.93 = 14.0 MPa, allowable 241 MPa, MoS +16.2 (16.25 unrounded), location near the imager's spider, script and result file.

7. **Second solver.** Rebuild the nx = 10 model in code_aster with the same mesh (exported from Gmsh in MED format) and compare the first five frequencies. What agreement would you accept, and what would you investigate first if the first mode differed by 5 %?
   *Answer guide:* agreement within about 1 % on global modes; investigate the shell formulation and offsets, the rigid-element formulation, the spring elements and units of density before suspecting either solver.

8. **Convergence.** From the first X mode on the three meshes (123.86, 123.54 and 123.44 Hz for 5, 10 and 15 elements across the 100 mm face), estimate the converged frequency and the observed order by Richardson extrapolation, and the error of the nx = 10 model.
   *Answer:* order 1.15; extrapolated 123.27 Hz; nx = 10 is 0.22 % high.

9. **Imager environment.** Compare the imager's rms response in the FE model with WE 9.1 for each axis and state whether the bracket design load of Chapter 9 stands.
   *Answer:* 13.44, 10.10 and 13.20 g rms (BC A) against 13.73 g rms; X is 2.1 % lower; the 444 N design load stands, with the Z response under BC B (13.84 g rms) 0.8 % above the single-oscillator value and inside the margin of the factors.

---

## References

1. ECSS, *Space engineering — Structural finite element models*, ECSS-E-ST-32-03C, 31 July 2008, clause 5. [ECSS-E-ST-32-03]
2. ECSS, *Space engineering — Structural general requirements*, ECSS-E-ST-32C Rev.1, 15 November 2008. [ECSS-E-ST-32]
3. ECSS, *Space engineering — Modal survey assessment*, ECSS-E-ST-32-11C, 31 July 2008. [ECSS-E-ST-32-11]
4. G. Dhondt, *CalculiX CrunchiX User's Manual*, version 2.24, 2026. [CCX-2.24]
5. G. Dhondt and K. Wittig, *CalculiX: A Free Software Three-Dimensional Structural Finite Element Program*, project site. [CALCULIX-SITE]
6. EDF, *code_aster*, project site and documentation. [CODE-ASTER]
7. C. Geuzaine and J.-F. Remacle, *Gmsh Reference Manual*, Gmsh 4.15.2. [GMSH-4.15]
8. SALOME platform, project site. [SALOME]
9. A. W. Leissa, *Vibration of Plates*, NASA SP-160, 1969. [NASA-SP-160]
10. Exolaunch GmbH, *EXOpod Nova User Manual*, Revision 1.2, June 2024, §3.6 and §4.2.1. [EXOPOD-NOVA]
11. Space Exploration Technologies Corp., *Rideshare Payload User's Guide*, Version 11, August 2026, §4.1.1. [SPX-RPUG]
