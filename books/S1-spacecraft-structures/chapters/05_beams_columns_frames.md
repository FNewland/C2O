# Chapter 5 — Beams, columns and frames: the primary load path

> **Recommended background.** Second-year mechanics of materials (bending, shear, torsion, Euler buckling), Chapter 2 for the EOSAT-1 limit loads and Chapter 4 for the factor chain. Open companions: ECSS-E-HB-32-24A *Buckling of structures* [ECSS-E-HB-32-24], NASA SP-8007 [NASA-SP-8007] and the MIT OpenCourseWare notes for 16.20 *Structural Mechanics* [MIT-16.20].

Every gram of EOSAT-1 reaches the launcher through four aluminium rails, 366 mm long, that slide along the guides of the dispenser. Between a unit and a rail the load passes through brackets, decks, side walls and ribs, and each of those members is a beam, a column, a shear web or a frame joint. This chapter gives the hand methods a structural engineer uses on them: bending and shear of thin-walled sections, torsion of open and closed sections, column buckling and local crippling, and the direct stiffness method for small frames. It then treats the stowed spacecraft as a single box beam on its rails and asks the questions a launcher and a reviewer ask at preliminary design review (PDR): does the frame carry 17 g sideways and 10 g along its axis with positive margins, and is its first mode above the 40 Hz launcher minimum and the 100 Hz goal of Chapter 2?

The worked examples find large strength margins and tight stability and stiffness ones. Bending stresses in the rails under the full lateral design load are a few per cent of the alloy's yield strength, while a rail that loses the bracing of its side walls buckles below its design load, and the shear flexibility of skeletonised walls halves the first frequency predicted by bending theory alone. The worked examples show each of these with EOSAT-1 numbers.

> **Computed for the former module.** The EOSAT-1 results of this chapter were computed before 4 December 2026 with the former monopropellant module (1.15 kg dry and 0.400 kg of propellant at z = +52 mm, 0.77 kg unallocated, 12.40 kg wet). The iodine unit of Table 1.1 is 0.82 kg dry with 0.378 kg of iodine at the same position, 1.10 kg is unallocated and the wet mass is 12.378 kg. The results concerned are WE 5.1 (module mount and its 462.5 Hz), WE 5.2 (box under 17 g lateral), WE 5.3 with Table 5.1 and the rail point of Figure 5.3, and WE 5.4 with Table 5.2. They have not been rerun for the iodine unit and are to be read as results for the former module (finding S1-DR-14, Appendix E).

## Learning objectives

By the end of this chapter you will be able to:

1. Compute bending, shear and torsional stresses in the thin-walled sections used in CubeSat frames (angles, channels, rail sections, tubes and closed boxes).
2. Predict column buckling with the Euler and Johnson formulas and check the local crippling of thin flanges.
3. Analyse a small frame by the direct stiffness method and check the result against a hand free-body solution.
4. Estimate the global stiffness and first lateral and torsional modes of the stowed spacecraft as a beam on its rail supports, including shear deformation.
5. Size EOSAT-1's rails and side-frame members against the 17 g lateral and 10 g axial cases with the Chapter 4 factors, and state the verification of each result.

---

## 5.1 Beam theory refresher in spacecraft notation

The spacecraft body frame of EOSAT-1 (`geometry.yaml`) puts the deployment axis along Z, the long dimension of the 6U body (0.366 m), with X across the 0.100 m dimension and Y across the 0.226 m dimension. A member of the primary structure that runs along Z is loaded by the quasi-static (QS) accelerations of Chapter 2 in two ways: lateral accelerations along X or Y bend it, and the axial acceleration along Z compresses or stretches it. This chapter writes $z$ for the coordinate along a member, $w(z)$ for its lateral deflection, $M$ for the bending moment and $V$ for the shear force, with the sign convention of most structural texts: $V = \mathrm{d}M/\mathrm{d}z$ and $M = EI\,\mathrm{d}^2w/\mathrm{d}z^2$ (sagging positive).

The Euler–Bernoulli beam assumes that plane sections stay plane and normal to the deflected axis. The axial stress at a distance $y$ from the neutral axis is then

$$\sigma_z = \frac{M y}{I}$$

and the deflection follows from the fourth-order equation for a beam carrying a distributed load $q(z)$:

$$EI\frac{\mathrm{d}^4 w}{\mathrm{d}z^4} = q(z)$$

Under an inertial load the distributed load is the mass per unit length times the acceleration, $q = \bar m\,n\,g_0$, where $n$ is the load factor and $g_0 = 9.80665$ m/s². For a uniform beam of length $L$ the two classical cases bound what a CubeSat structure does in its dispenser. Simply supported at both ends, the peak moment is $qL^2/8$ at mid-span and the peak shear $qL/2$ at the supports. Clamped at both ends, the peak moment drops to $qL^2/12$ at the supports. Which of these the real rails approach depends on how the dispenser holds them, the subject of §5.5.1.

The Euler–Bernoulli beam ignores shear deformation. That is acceptable for slender members (length more than about ten times the depth) and wrong for a 6U box, whose length-to-depth ratio is only 366/100 = 3.7 in its weak direction. The Timoshenko beam adds a shear strain $\gamma = V/(\kappa G A)$, where $\kappa A$ is the area that carries shear effectively (for a thin-walled box, the area of the two webs parallel to the load). Deflections then have a bending part and a shear part, and in dynamics the two flexibilities act in series. §5.5.2 shows that for EOSAT-1 the shear part dominates.

Two other results from the refresher get used repeatedly. The parallel-axis theorem moves a second moment of area from a part's own centroid to the section's neutral axis, $I = I_0 + A d^2$, which is how the four corner rails become the flanges of a box. And the stiffness of a cantilever of length $L$ under a tip load is $3EI/L^3$, while a member fixed at one end and guided (free to translate but held against rotation) at the other has stiffness $12EI/L^3$. Struts between two stiff plates behave like the second case, which §5.4 uses.

*[Source: MIT-16.20, beam and torsion units, for the classical theory; cited only, with no content reproduced.]*

---

## 5.2 Thin-walled sections

CubeSat frames are machined from plate or extruded from thin sections, with walls of 1–2 mm. Figure 5.1 collects the section properties of the members this chapter uses. The members are thin-walled in the engineering sense: wall thickness much smaller than the other section dimensions, so that stresses can be taken as constant through the thickness and the section described by its mid-line.

### 5.2.1 Shear flow and shear centre

In a thin wall the shear stress caused by a transverse shear force runs along the wall. Its integral through the thickness is the shear flow $q = \tau t$ (N/m). For an open section bent about a principal axis, with the free edge as the origin of the arc length $s$, equilibrium of a slice of wall gives

$$q(s) = -\frac{V}{I}\int_0^s y\,t\,\mathrm{d}s$$

where $y$ is the distance from the neutral axis. In the flanges of a channel the integrand is constant, so the shear flow rises linearly from zero at the tips; in the web it adds a parabolic part and peaks at the neutral axis. Figure 5.2 shows the distribution in a channel and in an equal angle.

The shear flows in the two flanges of a channel are equal and opposite, so they form a couple. A transverse load applied through the web would twist the section. The point through which the load must pass to give bending without twist is the shear centre. For a channel of mid-line web height $h$, mid-line flange width $b$ and uniform thickness, taking moments of the flange shear flows about the web gives the shear-centre offset from the web mid-line, outside the section:

$$e = \frac{3b^2}{h + 6b}$$

An angle has both legs meeting at the heel, and the resultant of the shear flow in each leg passes through the heel, so the shear centre of an angle is at the heel itself. A closed tube has its shear centre at its centroid when it is doubly symmetric.

![Figure 5.1](figures/out/fig_s1_05_1_sections.png)

**Figure 5.1** — Section properties of the members used in this chapter: the EOSAT-1 corner rail (equal angle 8.5 × 8.5 × 2 mm), a 20 × 10 × 1.5 mm channel, the 8 × 1 mm strut tube of the propulsion-module mount, and the 6U box with the four rails acting as flanges. S marks the shear centre of the angle; the cross marks its centroid.

*[Source: values computed by `analysis/ch05_beams.py`, section properties block; NUMBERS_ch05 N5.1–N5.4.]*

![Figure 5.2](figures/out/fig_s1_05_2_shearflow.png)

**Figure 5.2** — Shear flow under a vertical shear force in a channel (linear in the flanges, parabolic in the web, shear centre outside the web) and in an equal angle (shear centre at the heel).

For the 20 × 10 × 1.5 mm channel of Problem 5.1, the mid-line dimensions are $h = 18.5$ mm and $b = 9.25$ mm, and the formula gives $e = 3.47$ mm. The script computes the same value by the second route $e = b^2h^2t/(4I)$ with the mid-line second moment $I = 3166$ mm⁴, which checks the algebra.

The design consequence is direct. A bracket made from a channel and loaded through its web twists unless the bracket is closed or its attachment resists the twist. CubeSat designers often hang a unit off a channel-section rib with two bolts in the web and then find a low torsional mode in the first vibration test. The remedy is to apply the load through the shear centre or to close the section.

### 5.2.2 Torsion of open and closed sections

Thin-walled sections resist torsion in two very different ways. An open section (angle, channel, slit tube) carries torque by shear stresses that circulate within the thickness of each wall. Its torsion constant is

$$J_{open} = \frac{1}{3}\sum b_i t_i^3$$

summed over the wall segments of length $b_i$ and thickness $t_i$. A closed section carries torque by a constant shear flow $q$ around the cell, and Bredt's formulas give

$$q = \frac{T}{2A_e}$$

$$J_{closed} = \frac{4A_e^2}{\oint \mathrm{d}s/t}$$

where $A_e$ is the area enclosed by the wall mid-line. Because $J_{open}$ goes with $t^3$ and $J_{closed}$ with $A_e^2 t$, closing a section raises its torsional stiffness by a factor of order $(r/t)^2$. For the 8 mm × 1 mm strut tube of §5.4, the exact closed-tube constant is 275 mm⁴ and the same tube slit along its length has $J = 2\pi r_m t^3/3 = 7.33$ mm⁴, a ratio of 37.5, equal to $3(r_m/t)^2$ with $r_m = 3.5$ mm.

The same contrast decides the torsional stiffness of the whole spacecraft. With side walls that form a closed box, EOSAT-1 behaves as one Bredt cell of about 94 × 220 mm. If the walls were left open (for example, a frame of four rails and end rings with removable panels that carry no shear), torsion would rely on the $t^3$ terms of the rails and walls. §5.5.2 puts numbers on the difference: the closed box has its first torsional mode at 567 Hz, and the same members without a closed cell would have one near 7 Hz.

---

## 5.3 Columns and crippling

Compressed members fail by instability long before their material yields if they are slender. The instabilities that matter in a CubeSat frame are overall (Euler) buckling of a column, inelastic buckling of a stocky column, and local buckling or crippling of the thin elements that form the section.

### 5.3.1 Euler and Johnson columns

A pin-ended column of length $L$, second moment $I$ and modulus $E$ buckles at

$$P_{cr} = \frac{\pi^2 E I}{L_e^2}$$

where the effective length $L_e$ is $L$ for pinned ends, $L/2$ for fixed ends and $2L$ for a cantilever. In terms of stress and slenderness $\lambda = L_e/r$, with $r = \sqrt{I/A}$ the radius of gyration about the weakest axis,

$$\sigma_{cr} = \frac{\pi^2 E}{\lambda^2}$$

This formula predicts stresses above yield for short columns, which cannot happen. The Johnson parabola replaces it below a transition slenderness:

$$\sigma_{cr} = \sigma_y - \frac{\sigma_y^2}{4\pi^2 E}\lambda^2$$

The two curves meet tangentially at $\lambda_t = \sqrt{2\pi^2 E/\sigma_y}$, where $\sigma_{cr} = \sigma_y/2$. For the typical properties used in this volume for 7075-T7351 ($E = 72.0$ GPa, $\sigma_y = 435$ MPa; these and the other material values of Chapters 5–8 are typical figures for teaching, and a flight analysis replaces them with allowables from a controlled source as ECSS-E-ST-32-08 requires [ECSS-E-ST-32-08]), the transition is at $\lambda_t = 57.2$. Figure 5.3 plots both curves.

![Figure 5.3](figures/out/fig_s1_05_3_column.png)

**Figure 5.3** — Euler and Johnson column curves for 7075-T7351 (typical properties) with the EOSAT-1 corner rail under the 10 g axial case: braced at the ribs every 122 mm, and unbraced over its full 366 mm. The dashed line is the critical stress required at Phase B (1.875 × limit).

ECSS-E-ST-32-10 treats buckling as its own failure mode: Table 4-5 gives an ultimate factor of 1.25 for satellite structure verified by test, applied with the design factor chain of Chapter 4, and the standard notes that these factors do not cover the knock-down factors used in buckling analysis, which come from ECSS-E-HB-32-24 [ECSS-E-ST-32-10; ECSS-E-HB-32-24]. For a Phase B column on EOSAT-1 the required critical load is therefore $1.875\times$ the limit load (KQ 1.25 × KP 1.0 × KM 1.2 × FOSU 1.25), with no knock-down because a machined aluminium column of compact section is insensitive to imperfections compared with a thin shell.

Thin cylinders are the opposite. Their measured buckling loads scatter far below the classical value $\sigma_{cl} = 0.605\,E t/R$, and NASA SP-8007 gives an empirical knock-down for unpressurised cylinders in axial compression,

$$\gamma = 1 - 0.901\left(1 - e^{-\phi}\right),\qquad \phi = \frac{1}{16}\sqrt{\frac{R}{t}}$$

so that a cylinder with $R/t = 200$ is designed to $\gamma = 0.471$ of its classical load [NASA-SP-8007]. A CubeSat rarely has such a member in its primary structure; the place it appears is a thin-walled tank or a deployable boom, and Problem 5.6 asks for its use on the propellant tank, which Chapter 12 treats as pressurised hardware.

### 5.3.2 Local buckling and crippling of flanges

A column made of thin plates can buckle locally before it buckles as a whole. The elastic buckling stress of a plate element of width $b$ and thickness $t$ is

$$\sigma_{cr} = k\frac{\pi^2 E}{12(1-\nu^2)}\left(\frac{t}{b}\right)^2$$

with $k = 4.0$ for an element supported on both long edges (a web between two flanges) and $k = 0.43$ for an outstanding flange with one edge supported and one free. After local buckling a section can still carry load until the corners, which stay straight, start to yield; the load at that point is the crippling load, and handbook methods based on test data estimate it [ECSS-E-HB-32-24].

For the EOSAT-1 corner rail, each leg is an outstanding flange with a mid-line width of 7.5 mm and a thickness of 2.0 mm, $b/t = 3.75$. The elastic local buckling stress with $k = 0.43$ and $\nu = 0.33$ is 2032 MPa, far above the yield strength, so the rail legs yield before they buckle locally and the column formulas of §5.3.1 govern. Crippling becomes a concern for formed sheet sections with $b/t$ above 10 or so. A 0.8 mm folded sheet-metal angle of the same 8.5 mm leg would have $b/t = 10.1$ and a local buckling stress of 279 MPa, below yield. That is one mechanical reason CubeSat rails are machined from solid.

Angles also have a torsional-flexural buckling mode, in which the section twists about its shear centre at the heel while it bends. For equal angles with stocky legs ($b/t$ below about 10) the flexural mode about the minor principal axis governs, and this chapter uses it. ECSS-E-HB-32-24 gives the coupled formula for thinner sections.

---

## 5.4 Frames and the direct stiffness method

Hand analysis of a single beam or column breaks down when members are joined into a frame: the moment carried by one member depends on the stiffness of the others. The direct stiffness method writes the equilibrium of every joint in terms of joint displacements and solves the resulting linear system. It is the method inside every finite element program (Chapter 10), and for frames of a few members it is quick enough to do in a short script and transparent enough to check by hand.

### 5.4.1 The frame element

In a plane frame each joint has three degrees of freedom: two translations $u, w$ and a rotation $\theta$. A prismatic member of length $L$, area $A$ and second moment $I$ relates its end forces to its end displacements, in its own axes, through the 6 × 6 matrix

$$\mathbf{k}_e = \begin{bmatrix} \frac{EA}{L} & 0 & 0 & -\frac{EA}{L} & 0 & 0\\ 0 & \frac{12EI}{L^3} & \frac{6EI}{L^2} & 0 & -\frac{12EI}{L^3} & \frac{6EI}{L^2}\\ 0 & \frac{6EI}{L^2} & \frac{4EI}{L} & 0 & -\frac{6EI}{L^2} & \frac{2EI}{L}\\ -\frac{EA}{L} & 0 & 0 & \frac{EA}{L} & 0 & 0\\ 0 & -\frac{12EI}{L^3} & -\frac{6EI}{L^2} & 0 & \frac{12EI}{L^3} & -\frac{6EI}{L^2}\\ 0 & \frac{6EI}{L^2} & \frac{2EI}{L} & 0 & -\frac{6EI}{L^2} & \frac{4EI}{L} \end{bmatrix}$$

Each entry is the force at one end caused by a unit displacement at one end with all others held at zero, which is a beam-theory result a reader can verify with the slope-deflection equations. A rotation matrix $\mathbf{T}$ takes the element to global axes, $\mathbf{K}_e = \mathbf{T}^{\mathsf{T}}\mathbf{k}_e\mathbf{T}$, and the global stiffness matrix is the sum of the element matrices placed at their joints' degrees of freedom. Supports remove rows and columns; the reduced system $\mathbf{K}\mathbf{u} = \mathbf{F}$ is solved for the joint displacements, and each element's end forces follow from $\mathbf{k}_e\mathbf{T}\mathbf{u}_e$.

### 5.4.2 Checking a stiffness solution

A few checks catch most errors in a stiffness model; they are the small-scale versions of the model checks ECSS-E-ST-32-03 requires of a finite element model (Chapter 10) [ECSS-E-ST-32-03]. The first is equilibrium: the support reactions must equal the applied loads. The second is a statically determinate sub-case solved by free-body diagrams: for a two-bar pin-jointed truss carrying 100 N at its apex, with one bar horizontal and one at 45°, the stiffness method in `analysis/ch05_beams.py` gives bar forces of +100.0 N (tension) and −141.4 N (compression), the same as resolving forces at the joint (Problem 5.4). The third is a limiting case: making one member very stiff must reproduce the closed-form result for the remaining members. WE 5.1 applies the third check.

### 5.4.3 Worked example 5.1: propulsion-module mount

This example was computed for EOSAT-1's former propulsion module, a 1U green-monopropellant unit of 1.15 kg dry plus 0.400 kg of propellant (the `prop.yaml` of that date; the iodine unit that replaced it is 1.2 kg with its iodine, S1-DR-14), placed above the imager with its centroid at $z = +0.052$ m (E-10). This volume mounts it on a 6061-T6 plate carried by four tubular struts to the deck below, which leaves room for the feed line, the heater harness and the nozzle path to the −X face [EXTENSION S1-X5-02, defined in this chapter: strut tube 8 mm outside diameter, 1.0 mm wall, 30 mm long, on a 70 mm square; module centroid 50 mm above the strut tops, an assumption to be replaced by the module's interface drawing].

**Inputs.** Module mass $m = 1.55$ kg (former module, former `prop.yaml`); lateral limit load factor 17 g (E-02); strut section $A = 22.0$ mm², $I = 137$ mm⁴ (Figure 5.1); 6061-T6 typical $E = 68.9$ GPa, $\sigma_y = 276$ MPa, $\sigma_u = 310$ MPa; Phase B multipliers 1.65 (yield) and 1.875 (ultimate) on limit load (NUMBERS H6.2).

**Method.** One plane of two struts carries half the module, $F = 1.55 \times 17 \times 9.80665/2 = 129.2$ N, applied at the module centroid. The plate and the post up to the centroid are modelled as members 10⁴ times stiffer than the struts. The script assembles the five-member frame, fixes the two strut bases, solves for the displacements and recovers the strut end forces. The hand comparison is the guided-strut formula: two struts with a rigid top and no axial strain have a sway stiffness of $2 \times 12EI/L^3$.

**Results.** The direct stiffness model gives a sway stiffness at the plate of $8.29 \times 10^6$ N/m per plane when the load is applied at plate level, against $8.42 \times 10^6$ N/m from the hand formula; the 1.5 % difference is the axial shortening of the struts, which lets the plate rotate slightly. With the load at the module centroid, the overturning moment adds axial force to the struts and the plate tilts, and the stiffness measured at the plate falls to $7.90 \times 10^6$ N/m. The worst strut carries an axial force of 119.4 N, a shear of 64.6 N and an end moment of 0.990 N·m. The bending stress at the outer fibre is $M c/I = 28.8$ MPa and the axial stress 5.43 MPa, a total of 34.2 MPa at limit load. The margins with the Phase B factors are

$$MoS_y = \frac{276}{1.65 \times 34.2} - 1 = 3.88$$

$$MoS_u = \frac{310}{1.875 \times 34.2} - 1 = 3.83$$

The lateral stiffness at the module centroid, both planes acting, is $1.309 \times 10^7$ N/m, which gives a first lateral frequency of the module on its struts of

$$f = \frac{1}{2\pi}\sqrt{\frac{k}{m}} = \frac{1}{2\pi}\sqrt{\frac{1.309\times10^7}{1.55}} = 462.5\ \mathrm{Hz}$$

The hand formula, which ignores the tilt, would give 524.5 Hz, 13 % high. Under the 10 g axial case each strut carries 38.0 N in compression, three orders of magnitude below its Euler load.

**Sanity check.** Doubling the strut length would divide the sway stiffness by eight and the frequency by $\sqrt 8 = 2.83$; the 30 mm strut is short enough that the frame is stiff, and the joint at the strut ends (Chapter 7) will be the softer element in practice. The frequency sits more than an octave above the 100 Hz system goal, which the frequency allocation of Chapter 8 requires of a unit of this mass. The margin is large because the struts are sized by stiffness: a strut sized to MoS = 0 at ultimate would be lighter by a few grams and would bring the module mode down towards the spacecraft's own modes.

---

## 5.5 The 6U frame as a structure

### 5.5.1 Boundary conditions in a dispenser: rails, clamps and door

A dispensed CubeSat has no bolted interface. In the EXOpod Nova used for EOSAT-1 (E-01), the spacecraft rides on its four rails between a pusher plate at one end and the door at the other, and the dispenser clamps the rails laterally once the door is closed; the user manual quotes a rail clamping force of 1431–4365 N for a 6U [EXOPOD-NOVA]. Axial load goes into the rail ends at the pusher plate or the door depending on its sign, which is why the CubeSat Design Specification (CDS) sets a minimum contact area for the rail ends [CDS-14.1]. Lateral load goes into the rails through the clamped contact, and its distribution along the rail depends on the clamp design and on how tightly the rails fit.

![Figure 5.4](figures/out/fig_s1_05_4_rail_bc.png)

**Figure 5.4** — EOSAT-1 in the dispenser (schematic, not to scale): rails between the pusher plate and the door, rail clamping laterally, and the two beam idealisations used to bound the stowed spacecraft's lateral behaviour.

For analysis the two limiting idealisations are the box beam supported only at its rail ends, either pinned (free to rotate) or fixed (no rotation), with the lateral load spread along its length. Clamping along the whole rail length would make the spacecraft much stiffer than either; supporting only at the ends gives the lower bound on stiffness and the upper bound on bending moment. The SpaceX Rideshare Payload User's Guide states its frequency requirement for a fixed-base model, in which the interface does not move [SPX-RPUG]. The fixed-end beam is the closest one-dimensional analogue and the pinned-end beam the conservative one. EXOpod advises against building coupled CubeSat–dispenser finite element models and recommends test-derived transfer functions instead [EXOPOD-NOVA], so the real boundary condition is found in the vibration test (Chapter 13), and the analysis carries both bounds until then. Figure 5.4 shows the arrangement and the two idealisations.

### 5.5.2 Global bending and shear stiffness of the box

EOSAT-1's frame is not yet defined by the configs. This volume proposes a generic machined 6U frame described by a few parameters, so that every number can be reproduced without vendor drawings [EXTENSION S1-X5-01, defined in this chapter]:

- four corner rails, 7075-T7351, equal angles 8.5 × 8.5 × 2.0 mm, hard anodised on their contact faces (E-09);
- side walls 1.0 mm thick, machined with lightening windows, assumed to keep 40 % of the shear stiffness of a solid wall [ASSUMPTION: to be replaced by a shell finite element model of the actual wall pattern in Chapter 10];
- transverse ribs at the deck stations, every 122 mm (one third of the length, 1U pitch), tying the rails and walls together.

The bending stiffness of the box comes from the rails acting as flanges. Their own second moment about a parallel axis is 184.5 mm⁴ each and their area 30 mm² with the centroid 2.84 mm in from the outer faces, so for a lateral load along X (bending across the 100 mm dimension) the rail centroids sit $d = 47.16$ mm from the neutral axis and

$$I_y = 4\left(I_0 + A d^2\right) = 2.676\times10^{5}\ \mathrm{mm^4}$$

giving $EI = 19\,268$ N·m². Across the 226 mm dimension (load along Y), $d = 110.16$ mm and $EI = 104\,898$ N·m². The walls are left out of the bending stiffness, which is conservative; their windows make their axial contribution uncertain. The shear stiffness comes from the two walls parallel to the load, with web depth $2d$:

$$GA = G\cdot 2\,(2d)\,t_w\,\eta$$

where $t_w = 1.0$ mm and $\eta = 0.40$. With $G = 27.1$ GPa, $GA = 2.04$ MN for loads along X and 4.77 MN along Y.

---

## 5.6 Sizing EOSAT-1's rails and side frames

### 5.6.1 Worked example 5.2: the box under 17 g lateral

**Inputs.** Wet mass 12.40 kg (former module; `prop.yaml` and NUMBERS H1.1 now give 12.378 kg); lateral limit load factor 17 g (E-02); length $L = 0.366$ m (`geometry.yaml`); box properties of §5.5.2; Phase B multipliers 1.65 and 1.875 (H6.2); 7075-T7351 typical $\sigma_y = 435$ MPa, $\sigma_u = 505$ MPa.

**Method.** Spread the spacecraft's mass uniformly along the box (the E-10 layout puts the heavy units within ±0.1 m of the centre, so a uniform smear slightly overstates the moment for a fixed-end beam and is close for a simply supported one). Take the simply supported case for the moment, which bounds the fixed case. Treat the rails as the only flanges and the two walls parallel to the load as the only webs, with the idealised-box shear flow $q = V/(2h)$ in each web of depth $h$.

**Results.** The total lateral limit load is $W = 12.40 \times 17 \times 9.80665 = 2067$ N, a line load of 5648 N/m. The mid-span moment is 94.6 N·m (63.1 N·m at the ends if the rails were fully fixed) and the end shear 1034 N. For the load along X:

- rail stress $\sigma = M d/I = 16.7$ MPa at limit load;
- web shear flow $q = 5.48$ N/mm, which in a 1.0 mm wall with 40 % effective material is an average shear stress of 13.7 MPa;
- margins: rail $MoS_y = 14.8$ and $MoS_u = 15.2$; web $MoS_y = 10.1$ against $\tau_y = \sigma_y/\sqrt3$.

For the load along Y the rail stress is 7.15 MPa and $MoS_u = 36.7$. The 17 g lateral design load is an RSS value (E-02), so it can act in any direction in the XY plane, and X is the worst direction.

**Sanity check.** Problem 5.7 inverts the calculation: the rail wall that would bring the ultimate margin to zero in the X direction is 0.108 mm, about one twentieth of the 2 mm wall. The rails are not sized by global QS strength. The same conclusion follows from the rail-end bearing check of Chapter 4 (yield MoS 35.6 with 7075-T7351, Worked example 4.3) and from D1 Chapter 12, whose rail example also gives margins far above zero. What sizes the rails is the CDS envelope (their outer dimensions are fixed by the dispenser guides), their contact surface and wear behaviour (anodise, Chapter 3), their buckling resistance (WE 5.3) and the stiffness they give the box (WE 5.4).

### 5.6.2 Worked example 5.3: a corner rail as a column under 10 g axial

**Inputs.** Axial limit load factor 10 g (E-02); 12.40 kg (former module); corner rail section of Figure 5.1, $A = 30$ mm², $r_{min} = 1.66$ mm about its minor principal axis; 7075-T7351 typical properties; buckling ultimate factor 1.25 in the Phase B chain, total 1.875 on limit (ECSS-E-ST-32-10 Table 4-5).

**Method.** With rigid end frames each rail carries a quarter of the axial load, $P = 12.40 \times 10 \times 9.80665/4 = 304$ N, an axial stress of 10.1 MPa. Two effective lengths bracket the rail's bracing: pinned between ribs, $L_e = 122$ mm, which treats the walls between ribs as giving no support, and the full rail length, $L_e = 366$ mm, as if the walls were detached (a case that arises during integration, when the frame is assembled without its side panels, and in a failure analysis of a loose wall).

**Results.** Table 5.1 gives the two cases.

**Table 5.1** — Corner rail under the 10 g axial limit load (Phase B, required critical stress 1.875 × 10.1 = 19.0 MPa).

| Case | $L_e$ (mm) | $L_e/r_{min}$ | Regime | $\sigma_{cr}$ (MPa) | $P_{cr}$ (N) | MoS (buckling) |
|---|---|---|---|---|---|---|
| Braced at ribs | 122 | 73.5 | Euler | 131.7 | 3951 | +5.93 |
| Unbraced, full length | 366 | 220.4 | Euler | 14.6 | 439 | −0.23 |

*[Source: `analysis/ch05_beams.py`, WE 5.3; NUMBERS_ch05 N5.9–N5.15.]*

Braced at its ribs, the rail has a buckling margin of +5.93. Unbraced over its full length it buckles at 439 N, below the 570 N it must carry at ultimate, a negative margin of −0.23. The yield margin of the axial stress alone is 25.0.

**Sanity check.** The braced slenderness of 73.5 sits above the Johnson transition of 57.2, so the Euler formula applies; the Johnson value at that slenderness (75.8 MPa) would be lower, and using it for a column in the Euler range would be wrongly conservative. The rail legs have $b/t = 3.75$ and do not buckle locally (§5.3.2).

**Design consequence.** The rail is safe only because the side walls and ribs brace it. That turns the wall-to-rail joints into structural joints: the screws or the integral machining that tie wall to rail must carry the bracing force that keeps the rail straight, and their spacing must be short enough that the rail cannot buckle between them. It also creates an integration constraint. A frame assembled without its walls, or tested with a wall removed for access, must not see the 10 g axial load. The verification is by analysis at PDR (this example), by inspection of the wall attachment pattern at the critical design review (CDR), and by the frequency shift check of the protoflight vibration test (Chapter 13).

### 5.6.3 Worked example 5.4: global stiffness and first modes of the stowed spacecraft

**Inputs.** Box properties of §5.5.2 ($EI = 19\,268$ N·m² and $GA = 2.04$ MN for X; $EI = 104\,898$ N·m² and $GA = 4.77$ MN for Y); 12.40 kg (former module); the E-10 unit layout for the mass distribution; length 0.366 m; supports at the rail ends.

**Method.** Four routes are compared.

1. Closed-form bending frequency of a uniform beam, $f = (\beta L)^2/(2\pi)\sqrt{EI/(\bar m L^4)}$, with $(\beta L)^2 = 22.373$ for fixed ends and $\pi^2$ for pinned ends.
2. Closed-form shear-beam frequency. A beam that deforms only in shear obeys the wave equation, like a string, so its first frequency is $f_s = (1/2L)\sqrt{GA/\bar m}$ for either end condition (the end rotation does not enter a shear beam).
3. A combination of the two in series by Dunkerley's rule (Chapter 8), $1/f^2 = 1/f_b^2 + 1/f_s^2$, which is exact for a single-mode system and a good approximation here.
4. A Timoshenko beam finite element model: 122 two-node elements, translational masses lumped at the nodes, rotations condensed out because they carry no mass, eigenvalues from `scipy.linalg.eigh` [SCIPY-EIGH]. It is run with the uniform mass and with the E-10 layout (units as point masses at their $z$ positions), for fixed and pinned ends, and checked by the Rayleigh quotient of its own static deflection under a 1 g load.

**Results.** Table 5.2 compares the four routes.

**Table 5.2** — First lateral frequency of the stowed EOSAT-1 box on its rail ends.

| Route | X fixed (Hz) | X pinned (Hz) | Y fixed (Hz) | Y pinned (Hz) |
|---|---|---|---|---|
| Bending only, closed form | 633.9 | 279.6 | 1479.1 | 652.5 |
| Shear only, closed form | 335.4 | 335.4 | 512.6 | 512.6 |
| Bending and shear in series | 296.5 | 214.8 | 484.4 | 403.1 |
| Timoshenko FE, uniform mass | 297.1 | 214.8 | 485.0 | 403.1 |
| Timoshenko FE, E-10 layout | 290.5 | 209.8 | 472.5 | 392.9 |
| Rayleigh quotient, E-10 layout | 291.5 | 210.1 | 473.9 | 393.7 |

*[Source: `analysis/ch05_beams.py`, WE 5.4; NUMBERS_ch05 N5.16–N5.30.]*

The first lateral mode of the stowed box is 290.5 Hz along X with the rail ends fixed and 209.8 Hz with them pinned. Along Y the values are 472.5 Hz and 392.9 Hz. The closed box has its first torsional mode at 567 Hz (fixed ends, Bredt constant $J = 1.098\times10^6$ mm⁴ with the same 0.4 mm effective wall, mass polar moment 0.0631 kg·m² for the stowed box). The same members without a closed cell, with the rails and walls each twisting on their own, would give 7.1 Hz.

**Checks.** The finite element model with very stiff shear reproduces the bending-only closed form to five figures (633.92 Hz), and with very stiff bending it reproduces the shear-beam value (335.41 Hz), so the element is coded correctly in both limits. The E-10 layout lowers the frequency by 2 % against the uniform smear because the propulsion module and the AOCS units sit near mid-span. The layout model converges with mesh: 289.4 Hz with 6 elements, 290.6 Hz with 12 and 290.5 Hz with 122. The Rayleigh quotient sits 0.3 % above the eigenvalue, as it must for an upper bound computed with an approximate shape.

**Interpretation.** Shear governs. For the weak direction the bending-only frequency with fixed ends is more than twice the combined value: the skeletonised walls, at 40 % shear effectiveness, are the soft element. A designer who wants a stiffer box gains more from closing the wall windows near the rail ends, where the shear is highest, than from thicker rails.

Against the requirements of E-07, the bare box has a margin of 110 % on the 100 Hz goal even with pinned ends, and more than a factor of five on the RPUG 40 Hz minimum. EOSAT-1's first mode is therefore set by the items attached to the box: the stowed solar wings, the imager on its deck and the propulsion module, each with its own local mode. Chapter 6 finds the wing panels and the deck, and Chapter 8 couples them to this box in a lumped model.

**Sanity check.** The bending-only and shear-only limits bracket the combined value, and the Rayleigh quotient bounds it from above, so the 290.5 Hz figure is consistent within the model. What the model cannot check is its boundary condition. The EXOpod manual reports local amplification of the input around the dispenser's own first modes and recommends test-derived transfer functions over coupled models [EXOPOD-NOVA], and dispenser transmissibility is itself a research topic [PIGNATELLI-2018]. The pinned-end value is therefore the one to carry, and the coupled lumped model of Chapter 8 brings the system's first mode lower still.

### 5.6.4 Verification of the frame

The structural verification matrix of Chapter 1 assigns the frame's strength to analysis (WE 5.2, WE 5.3) backed by the protoflight random test, and its stiffness to analysis (WE 5.4, then the finite element model of Chapter 10) and to test (the low-level signature sweep of E-04, which measures the first modes in the test fixture before and after each random run). The test fixture clamps the rails differently from the dispenser, so Chapter 14 correlates the model against the fixture boundary condition and then re-runs it with the dispenser idealisations of §5.5.1.

---

## Summary

The primary load path of a 6U CubeSat is a short box of four corner rails tied by walls and ribs and supported at its rail ends by the dispenser. Thin-walled section theory gives the shear flow, the shear centre and the torsion constants that decide how brackets and walls behave; the Euler and Johnson formulas decide when a compressed rail buckles; the direct stiffness method handles small frames such as the propulsion-module struts and checks against free-body solutions. On EOSAT-1, global bending stresses under the 17 g lateral case are about 17 MPa in the rails, margins exceed 14, and a 0.11 mm wall would be enough for strength. A rail braced at its ribs has a buckling margin of +5.93, and the same rail without its walls has −0.23, which makes the wall-to-rail joints structural. The stowed box's first lateral mode is 290.5 Hz with fixed rail ends and 209.8 Hz with pinned ends, set more by the shear flexibility of the skeletonised walls than by the rails' bending stiffness. The box alone clears the 40 Hz requirement and the 100 Hz goal with a wide margin; the attached items set EOSAT-1's first modes.

---

## Problems

**5.1** Find the shear centre of a channel 20 × 10 × 1.5 mm (outside dimensions, web 20 mm). Use the mid-line idealisation and check your answer by the alternative formula $e = b^2h^2t/(4I)$.
*Answer:* $e = 3.47$ mm from the web mid-line, outside the section; $I = 3166$ mm⁴ about the mid-line neutral axis.

**5.2** Compute the torsion constant of an 8 mm outside-diameter tube with a 1 mm wall, closed and slit along its length. Comment on the ratio.
*Answer:* $J_{closed} = 275$ mm⁴ (exact; thin-wall formula 269 mm⁴), $J_{slit} = 7.33$ mm⁴, ratio 37.5 $= 3(r_m/t)^2$.

**5.3** A 300 mm 6061-T6 strut, 8 mm tube with a 1 mm wall, pinned at both ends: does Euler or Johnson apply? Compute $P_{cr}$.
*Answer:* $L/r = 120$, above the 6061 transition of 70.2: Euler; $\sigma_{cr} = 47.2$ MPa, $P_{cr} = 1038$ N.

**5.4** A two-bar pin-jointed truss has supports at (0, 0) and (0, −100 mm) and its apex at (100 mm, 0); both bars have $A = 10$ mm², $E = 70$ GPa. A 100 N load acts downwards at the apex. Solve by the stiffness method and by statics.
*Answer:* horizontal bar +100.0 N (tension), inclined bar −141.4 N (compression), both routes; apex displacement 0.0143 mm horizontally and 0.0547 mm downwards.

**5.5** For WE 5.4, how does the first lateral frequency along X change if the rail ends are pinned instead of fixed? Which value would you quote at PDR, and why?
*Answer:* from 290.5 Hz to 209.8 Hz (−28 %); quote the pinned value as the conservative bound until a test identifies the boundary condition.

**5.6** Estimate the SP-8007 knock-down for a thin unpressurised cylinder with $R/t = 200$ in axial compression, and discuss whether it applies to EOSAT-1's propellant tank.
*Answer:* $\phi = 0.884$, $\gamma = 0.471$; design stress $0.471 \times 0.605\,E t/R = 1.43\times10^{-3}E$. A pressurised tank carries axial load with internal pressure stabilising its wall, and its sizing case is pressure (Chapter 12); the knock-down applies to the tank's unpressurised state during ground handling and to its launch case only if it is launched unpressurised or at low pressure.

**5.7** Size the minimum rail wall (same 8.5 mm legs) that gives $MoS_u \geq 0$ at Phase B for the 17 g lateral case along X, rails only. What actually sets the rail wall?
*Answer:* 0.108 mm. The CDS envelope, rail-end contact and wear, buckling resistance under the axial case (WE 5.3) and the box stiffness (WE 5.4) set it.

**5.8** Repeat WE 5.1 with the struts lengthened to 45 mm (all else equal) using the guided-strut hand formula for four struts. Does the module still satisfy an octave above the 100 Hz goal?
*Answer:* the guided-strut formula gives 285.5 Hz (stiffness scales with $1/L^3$, frequency with $L^{-1.5}$); the direct stiffness frame with the load at the module centroid gives 265.3 Hz. Still above 200 Hz, with a smaller margin that the joints will erode.

---

## References

Sources are listed in full in `SOURCES.md`; keys used in this chapter:

- [CDS-14.1] The CubeSat Program, *CubeSat Design Specification*, Rev. 14.1, 2022.
- [ECSS-E-HB-32-24] ECSS, *Buckling of structures*, ECSS-E-HB-32-24A, 2010.
- [ECSS-E-ST-32-03] ECSS, *Structural finite element models*, ECSS-E-ST-32-03C, 2008.
- [ECSS-E-ST-32-08] ECSS, *Materials*, ECSS-E-ST-32-08C Rev.1, 2014.
- [ECSS-E-ST-32-10] ECSS, *Structural factors of safety for spaceflight hardware*, ECSS-E-ST-32-10C Rev.2 Corr.1, 2019.
- [EXOPOD-NOVA] Exolaunch, *EXOpod Nova User Manual*, Rev. 1.2, 2024.
- [MIT-16.20] P. A. Lagace, *16.20 Structural Mechanics*, MIT OpenCourseWare, 2002.
- [NASA-SP-8007] V. I. Weingarten, P. Seide and J. P. Peterson, *Buckling of Thin-Walled Circular Cylinders*, NASA SP-8007, 1968.
- [PIGNATELLI-2018] D. Pignatelli et al., "Update on Improving Launch Vibration Environments for CubeSats", SmallSat 2018.
- [SCIPY-EIGH] SciPy developers, `scipy.linalg.eigh` reference.
- [SPX-RPUG] SpaceX, *Rideshare Payload User's Guide*, Version 11, 2026.
