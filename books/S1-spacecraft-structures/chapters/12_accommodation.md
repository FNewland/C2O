# Chapter 12 — Accommodation: pressurised hardware, mass properties, alignment and thermo-elastics

> **Recommended background.** Chapter 4 (factors of safety and margins), Chapter 5 (thin-walled members), Chapter 6 (plates) and Chapter 7 (joints). ECSS-E-ST-32-02C Rev.2 for pressurised hardware; CubeSat Design Specification Rev. 14.1, clauses 2.1.3 and 2.2.11. S5, *Orbit Determination, Control and Propulsion*, owns EOSAT-1's propulsion design and its Δv budget; S4, *Attitude Determination and Control*, owns the wheels; S2, *Spacecraft Thermal Control*, owns the temperatures used here.

Chapters 5 to 11 sized members, panels, joints and mechanisms against loads that come from outside: the launcher, the dispenser and the release of the wings. This chapter turns to structural questions that come from the units the structure carries. EOSAT-1 holds a propellant tank loaded to 22 bar, a single thruster whose line of action must pass close to the centre of gravity (CG), an imager whose boresight must stay put while the temperatures around it change, and a harness that has to be routed, tied down and reached during integration. None of these is a launch-load problem, and each can drive the structure as hard as one.

The chapter works through an EOSAT-1 example for each. The first takes the tank through the ECSS proof and burst logic and finds that a conventional pressure vessel of the configured volume does not fit the configured 1U module. The second computes mass properties from the unit list and confirms that the configured inertia tensor, labelled as deployed, is the stowed one. The third follows the thrust line and finds that a 5 mm CG offset, harmless as a torque, is far beyond what the wheels can absorb over a disposal burn. The fourth estimates the thermo-elastic tilt of the imager and compares it with one pixel. Three of the four end as design-review findings.

## Learning objectives

By the end of this chapter, you will be able to:

1. Apply the ECSS-E-ST-32-02 classification and its proof and burst factors to a propellant tank, its lines and its fittings, and size a membrane wall against them.
2. Compute the mass, CG and inertia tensor of a spacecraft from its unit list, check them against the CubeSat and dispenser limits, and follow the CG as propellant is used.
3. Turn a CG offset from the thrust line into a disturbance torque and an accumulated momentum, and set an alignment requirement from the momentum the wheels can store.
4. Build an alignment budget and estimate the thermo-elastic distortion of a mount against the pixel field of view.
5. Describe how a stack of bought PC/104 boards is held, trace its load path to the rails, and design a tray for a unit with its own bolt pattern.
6. Write harness routing, access and integration needs as structural requirements.

---

## 12.1 Pressurised hardware

> **EOSAT-1's propulsion since 4 December 2026.** EOSAT-1 now carries an NPT30-I2-class iodine gridded-ion thruster: 1.2 kg with its 0.378 kg of iodine, about 0.82 kg dry by estimate, 96 × 96 × 113 mm, 0.80 mN (`prop.yaml`; ThrustMe NPT30-I2 brochure). Its iodine is a solid whose vapour pressure is 12.1 kPa even at the 113.7 °C melting point, so the unit is not a pressure vessel (S5 Chapter 16). Section 12.1 therefore designs the former monopropellant module's 560 cm³ blowdown tank as a worked example, with its values held as constants in `analysis/ch12_tank.py`, and findings S1-DR-07 and S1-DR-09 are closed and kept as worked findings. **To rerun:** the finite-element results of Chapters 5 to 9 were computed with the former 12.40 kg wet mass; `analysis/ch05_common.py` now gives 12.378 kg, and the NX decks that use it are to be rerun before those numbers are quoted for the iodine baseline. The new unit raises its own accommodation question: its 113 mm length does not fit the 100 mm body-X dimension of the bus (finding S1-DR-11, §12.7).

### 12.1.1 What the standard asks

A propellant tank is a structure whose main load is internal pressure, and a failure of it is a hazard to the launcher, the co-passengers and the people who handle the spacecraft on the ground. For that reason pressurised hardware has its own standard in the ECSS structures family, ECSS-E-ST-32-02C Rev.2 (2025), with NASA-STD-5019 as the fracture-control counterpart on the NASA side [ECSS-E-ST-32-02; NASA-STD-5019]. The CubeSat Design Specification does not repeat the rules. Its clause 2.1.3 requires any propulsion system to be designed, integrated and tested to the range-safety manual named there, and clause 2.1.4 requires at least three inhibits against activation [CDS-14.1]. A CubeSat team therefore meets two sets of rules for its tank: the launcher's safety requirements, which decide whether the spacecraft may fly at all, and the structural standard, which says how to show that the tank will not burst.

The standard first sorts hardware into classes. A pressure vessel is a container that stores at least 19 310 J of energy, or holds a pressure of at least 0.69 MPa, or holds at least 0.10 MPa of a fluid whose release would be hazardous (clause 3.2.36). Below those thresholds, sealed containers and hazardous-fluid containers are treated with reduced factors through the fracture-control standard [ECSS-E-ST-32-02; ECSS-E-ST-32-01]. Pressurised structures, whose main job is to carry other loads, form another class; lines, fittings, valves and filters form a third, called pressure components.

The design pressure in ECSS is the maximum design pressure (MDP), the highest pressure the hardware can see including credible failures and the hottest temperature it can reach; NASA documents use maximum expected operating pressure (MEOP) for a similar quantity, and a team should state which it means. Proof pressure is MDP times the proof factor, and design burst pressure is MDP times the burst factor (clauses 3.2.41 and 3.2.14). Table 12.1 gives the minimum factors for unmanned hardware.

**Table 12.1** — Minimum proof and burst factors for unmanned metallic pressurised hardware, ECSS-E-ST-32-02C Rev.2 Table 4-1.

| Hardware | Proof factor | Burst factor |
|---|---|---|
| Metallic pressure vessel | 1.25 | 1.5 |
| Metallic pressurised structure | 1.1 | 1.25 |
| Lines and fittings, diameter < 38 mm | 1.5 | 4.0 |
| Lines and fittings, diameter ≥ 38 mm | 1.5 | 2.5 |
| Other metallic pressure components | 1.5 | 2.5 |
| Sealed containers, batteries without hazardous leakage | 1.25 | 1.5 |
| Hazardous-fluid containers, batteries with hazardous leakage | 1.5 | 2.5 |

*[Source: ECSS-E-ST-32-02C Rev.2, Table 4-1; values read 2026-12-01.]*

The large burst factor on small lines reflects how they fail. A 6 mm line is cheap to make thick, it is bent and brazed during integration, and it is often damaged by handling; a factor of 4 costs a few grams and covers workmanship that no analysis captures.

The verification logic is as distinctive as the factors. Every flight pressure vessel receives an acceptance sequence of non-destructive inspection, a proof test, a leak test and a final inspection that covers at least the welds (clause 4.3.2.3). The design itself is qualified on dedicated articles that are pressure-cycled and then taken to design burst pressure (clause 4.3.2.2), and the number of pressurisation cycles of each flight vessel is logged against the cycle count allowed by the safe-life analysis (clause 4.2.3.6). Fatigue analysis uses a scatter factor of 5. Leak-before-burst, the demonstration that a crack grows through the wall and leaks at MDP before it can burst, is a fracture-control argument that may replace a safe-life demonstration where the fracture-control plan allows it; the standard is explicit that it is no protection against over-pressure [ECSS-E-ST-32-02].

A CubeSat team almost never designs its own tank. It buys a propulsion module whose supplier has done this work, and the structural engineer's job is to read the supplier's qualification evidence against the standard, check the factors and the MDP the supplier used against the mission's own MDP, and verify the interfaces: the mounting loads, the thermal environment that sets MDP, and the stiffness of the module as a unit on the spacecraft.

### 12.1.2 The maximum design pressure of a blowdown tank

EOSAT-1's propulsion module is a blowdown system: the tank is loaded with 0.400 kg of an ADN-based green monopropellant and pressurised to 22.0 bar, and the pressure falls to 9.33 bar as the propellant is expelled (`prop.yaml`). Without a regulator, the highest pressure the tank ever holds occurs at the start of life and at the hottest temperature it reaches before the first burn.

When the tank warms, the pressure rises above the loading value because the ullage gas obeys the gas law and the liquid expands into the ullage. With a loading temperature $T_0$, a hot temperature $T_1$, an initial ullage $V_u$, a liquid volume $V_l$ and a volumetric expansion coefficient $\beta$ for the liquid,

$$p_1 = p_0 \frac{T_1}{T_0}\frac{V_u}{V_u - \beta V_l (T_1 - T_0)}$$

The configured tank holds 560 cm³; the propellant at 1240 kg/m³ occupies 322.6 cm³, leaving 237.4 cm³ of ullage, which matches the configuration comment. Loading at 20 °C and taking 50 °C as the hottest non-operating temperature of the module (an assumption until S2 sets the module's range), the gas term alone raises 22.0 bar to 24.25 bar. Adding a liquid expansion coefficient of 0.5 × 10⁻³ K⁻¹ (assumed for the water–methanol–ammonia blend) takes the ullage to 232.6 cm³ and the pressure to 24.76 bar.

The mission control system already carries a pressure envelope: the tank-pressure monitor raises a warning outside 6–24 bar and an alarm outside 4–26 bar (`monitoring/s12_definitions.yaml`). The structural MDP should be at least the highest pressure the operators treat as credible, so the book adopts **MDP = 26.0 bar** for EOSAT-1 [EXTENSION E-C12-1], which envelopes the 24.76 bar hot case with 5 % to spare. The calculation also shows something for the operations team: in the assumed 50 °C case the tank would sit above the 24 bar warning limit before any fault exists. A warning limit is an operations choice, and S2's temperature range will show whether it needs to move.

### 12.1.3 Classification, proof and burst

The ullage gas at 22 bar stores 764 J if it expands isentropically to one atmosphere (nitrogen pressurant assumed, γ = 1.4), and 914 J at MDP. That is far below the 19 310 J energy threshold, so the tank would escape the pressure-vessel class on energy. It does not escape on pressure: 2.6 MPa is well above 0.69 MPa, and the tank is a pressure vessel by clause 3.2.36. The fluid is also toxic, which by itself would put a lower-pressure container in the hazardous-fluid class.

**Worked example 12.1 — EOSAT-1 propellant tank and lines**

*Inputs.* MDP 26.0 bar (E-C12-1). Factors from Table 12.1: vessel 1.25 / 1.5; lines under 38 mm 1.5 / 4.0; other components 1.5 / 2.5. Tank volume 560 cm³ (`prop.yaml`). Ti-6Al-4V typical properties σ_y = 880 MPa, σ_u = 950 MPa, ρ = 4430 kg/m³ (Chapter 3, Appendix A); these are typical values, and a flight design uses allowables from a controlled source.

*Pressures.* Tank proof 1.25 × 26.0 = 32.5 bar; tank design burst 1.5 × 26.0 = 39.0 bar. Lines: proof 39.0 bar, burst 104.0 bar. Valves and filters: proof 39.0 bar, burst 65.0 bar. Figure 12.1 shows the ladder.

![Figure 12.1](figures/out/fig_s1_12_1_pressure_ladder.png)

**Figure 12.1** — EOSAT-1 tank pressure ladder: end-of-life blowdown pressure, loading pressure, the calculated 50 °C case, the adopted MDP, tank proof and burst, and the burst pressure of a small-bore line.

*[Source: `analysis/ch12_tank.py`; `prop.yaml`; ECSS-E-ST-32-02C Rev.2 Table 4-1.]*

*Sphere.* The most efficient vessel is a sphere. Its membrane stress is $\sigma = pr/2t$, so the wall that just reaches the ultimate strength at design burst pressure is

$$t = \frac{p_b\, r}{2\,\sigma_u}$$

A 560 cm³ sphere has radius 51.13 mm, and the burst-critical wall is 0.105 mm. The diameter, 102.3 mm, is larger than the whole spacecraft in body X (100 mm). A sphere is out before its wall is sized.

*Cylinder with hemispherical heads.* A cylinder of radius $r$ carries a hoop stress $pr/t$, twice the sphere's, and an axial stress $pr/2t$; the heads behave like half-spheres. With an 80 mm diameter, the 560 cm³ needs a 58.1 mm cylindrical section, for an overall length of 138.1 mm. The burst-critical wall is $p_b r/\sigma_u$ = 0.164 mm. No one machines or spins a titanium tank that thin, and the wall is set instead by manufacture and handling; the example takes 0.8 mm as a minimum gauge (an assumption). With that wall the hoop stress is 162.5 MPa at proof and 195.0 MPa at design burst, the margin of safety against ultimate at burst is

$$MoS_u = \frac{\sigma_u}{\sigma_{burst}} - 1 = \frac{950}{195.0} - 1 = 3.87$$

and the margin against yield at proof is 4.42. The shell weighs 0.123 kg. Pressure does not size this tank.

*Sanity check.* A dimensional check of $pr/t$ gives Pa·m/m = Pa. As a limiting case, the cylinder formula with the cylindrical length set to zero reduces to a sphere of radius 40 mm, whose volume is 268 cm³, as the script returns for the largest sphere that fits the module.

*Packaging.* The configuration calls the propulsion system a 1U module (`prop.yaml`). The E-10 layout places it above the imager, so the tank, thruster, catalyst bed, valves and their electronics share a cube of roughly 100 mm side. Allowing 10 mm for walls and brackets and 20 mm in Z for the thruster and valves, the clear envelope for the tank is about 90 × 90 × 80 mm, or 648 cm³ (an assumption that a module design would replace). The tank would have to fill 86.4 % of that box. The largest sphere that fits holds 268 cm³; the largest cylinder with hemispherical heads, lying in the 90 mm direction with an 80 mm diameter, holds 318 cm³. Neither reaches 560 cm³.

*Result.* A conventional metallic vessel of the configured volume does not fit the configured module. A tank that does fit must be conformal, a near-rectangular shell that follows the box, as additively manufactured tanks in small propulsion modules do.

### 12.1.4 Why flat walls are expensive

A conformal tank trades membrane action for bending. A flat wall of span $a$, clamped at its edges by the adjacent walls and loaded by pressure $p$, carries a bending moment at mid-edge of $M = \beta p a^2$ per unit length and a surface stress $6M/t^2$. The wall that reaches $\sigma_u$ at design burst pressure is

$$t = a\sqrt{\frac{6\,\beta\, p_b}{\sigma_u}}$$

The coefficient $\beta$ for a clamped square plate comes from the solution of $D\nabla^4 w = p$. The script `ch12_tank.py` solves it by finite differences, imposing $w = 0$ and zero slope at the edges with mirror nodes, on 21, 41 and 81 interior points per side: β = 0.05078, 0.05118 and 0.05129, which extrapolate to 0.05133. The grids converge monotonically at second order, as the stencil should; and a clamped strip, the limiting case of a very long plate, has an edge moment of $pa^2/12$ (β = 0.0833), which bounds the square from above, as it must, because the second pair of edges stiffens the plate.

For a 90 mm span at 39.0 bar the wall comes out at 3.20 mm, 19.5 times the cylinder's burst-critical wall. A plain titanium box of 90 × 90 × 80 mm with that wall weighs 0.638 kg, more than half of the 1.15 kg module dry mass. Real conformal tanks avoid this by tying opposite walls together with internal ligaments or lattices printed with the shell, so that each wall panel spans a few millimetres instead of 90 mm; they then cannot be analysed by hand to the confidence a flight vessel needs, and the standard's qualification burst test on dedicated articles carries the weight of the verification.

**Design-review finding S1-DR-07 (register in Appendix E; closed 4 December 2026, since the iodine unit has no pressurised tank; kept as a worked finding).** *The configured 560 cm³ tank does not fit a conventional metallic pressure vessel inside the configured 1U propulsion module.* A sphere of that volume is 102 mm across, wider than the spacecraft; the largest sphere and cylinder that fit a 90 × 90 × 80 mm clear envelope hold 268 and 318 cm³. Options: (a) specify a conformal, additively manufactured titanium tank with internal ligaments, qualified by the supplier through ECSS-E-ST-32-02 clause 4.3.2.2 (cycle, proof and design-burst tests on dedicated articles), and carry its mass at the supplier's figure; (b) grow the module to about 1.5U in Z, which moves 0.2–0.4 kg of propulsion mass along Z and must be rechecked against the CDS CG box (12.2) and the imager's accommodation; (c) reduce the propellant load, which the Δv budget in `prop.yaml` cannot absorb (margin +2.6 % on the conservative capability). Owner: S5, with S1 for the module interface. The analysis is `analysis/ch12_tank.py`.

### 12.1.5 What the structure engineer checks on a bought module

When the module arrives with its data package, the checks that fall to structures are:

- the MDP the supplier qualified to is at least the mission MDP, computed from the mission's own hot case and failure cases, and the factors used are at least those of Table 12.1;
- every flight vessel has its acceptance record (inspection, proof, leak, inspection) and its pressure-cycle log;
- the qualification burst test was run on articles representative of the flight build, including the welding or printing process;
- the mounting interface carries the module's quasi-static and random loads with margin (Chapters 5, 7 and 9), and the module's own first mode clears the spacecraft's frequency allocation (Chapter 8);
- the module's mass, CG and inertia are measured, because the propellant is the only mass on EOSAT-1 that moves during the mission.

The launch provider adds its own requirements on inhibits, loading, leak checking and the state in which a pressurised system may be integrated, and those decide the integration flow in V1, *Assembly, Integration and Test*.

---

## 12.2 Mass properties

### 12.2.1 Computing CG and inertia from the unit list

Mass properties are the mass $M$, the CG position $\mathbf{r}_G$ and the inertia tensor $\mathbf{I}_G$ about the CG. They are computed from a list of items, each with mass $m_i$, centroid $\mathbf{r}_i$ and its own inertia $\mathbf{I}_i$ about its centroid:

$$M = \sum_i m_i$$

$$\mathbf{r}_G = \frac{1}{M}\sum_i m_i \mathbf{r}_i$$

$$\mathbf{I}_G = \sum_i \left[\mathbf{I}_i + m_i\left(|\mathbf{d}_i|^2 \mathbf{1} - \mathbf{d}_i \mathbf{d}_i^{\mathsf{T}}\right)\right], \quad \mathbf{d}_i = \mathbf{r}_i - \mathbf{r}_G$$

The last line is the parallel-axis theorem in tensor form; its off-diagonal terms are the negative products of inertia used in the attitude equations. For a unit that is a uniform box of sides $d_x, d_y, d_z$, $I_{xx} = m(d_y^2 + d_z^2)/12$ and so on. A thin plate is a box with one side zero, and a thin closed shell can be built from its six faces.

The CG matters to the dispenser, to the CubeSat standard and to every subsystem that applies a force away from the CG. The inertia matters to attitude control, to the separation dynamics, to the sizing of the wheels and to the design of the test fixture, whose overturning moment depends on where the CG sits above the shaker.

### 12.2.2 The limits

CDS Rev. 14.1 Table 2 limits a 6U's CG to within 4.5 cm, 2 cm and 7 cm of the geometric centre along its X, Y and Z axes [CDS-14.1]. The CDS X axis runs along the 226.3 mm side, which is EOSAT-1's body Y, so in EOSAT-1 axes the box is ±20 mm in X, ±45 mm in Y and ±70 mm in Z (NUMBERS H1b.3). The EXOpod Nova manual gives its own CG table for each slot size, and the dispenser's limits govern where they are tighter [EXOPOD-NOVA]. A team checks both and reports the CG with its uncertainty, because a CG computed from a unit list can be several millimetres from the CG of the built spacecraft.

### 12.2.3 EOSAT-1's mass properties

**Worked example 12.2 — CG and inertia of EOSAT-1 from its unit list**

*Inputs.* Masses from `tcs.yaml` and `prop.yaml`; centroids from the E-10 layout (Chapter 1 and `EOSAT1_EXTENSIONS.md`); the 3.20 kg structure and the 1.10 kg unallocated mass (0.77 kg plus the 0.33 kg the iodine unit saves against the former 1.15 kg module, held as margin by `prop.yaml`) spread as a thin closed shell over the 100 × 226 × 366 mm envelope; body panels as plates on their faces; stowed wings as 10 mm stacks on the ±X faces, where Chapter 1 showed they must stow (S1-DR-01); the imager, iodine thruster (0.82 kg, 96 × 96 × 113 mm; its 0.378 kg of iodine as an 80 × 80 × 60 mm box at the same centroid, assumed), battery, OBC, TT&C and AOCS units as uniform boxes of assumed envelope (listed in the script). Configured inertia from `aocs.yaml`.

*Method.* The three equations of 12.2.1, evaluated in `analysis/ch12_mass_properties.py`.

*CG.* Wet, the CG is at (0.00, −5.15, −1.07) mm; dry, at (0.00, −5.31, −2.74) mm. The former module gave (0.00, −5.14, +0.41) and (0.00, −5.31, −1.31) mm (NUMBERS H1b.1–H1b.2); the lighter unit at z = +52 mm moves the CG 1.4 mm towards −Z. The largest use of the CDS box is still 11.4 % of the Y allowance (Figure 12.2). The −Y offset comes from the battery (0.60 kg) and the AOCS suite (0.90 kg), which sit on the −Y side of the centreline, against the OBC (0.35 kg) and TT&C (0.30 kg) on +Y.

![Figure 12.2](figures/out/fig_s1_12_2_cg_box.png)

**Figure 12.2** — EOSAT-1 CG, wet and dry, inside the CDS 6U CG box mapped to body axes. Left: Y–Z plane; right: X–Y plane. The two CGs differ by the 0.378 kg of iodine carried at z = +52 mm.

*[Source: `analysis/ch12_mass_properties.py`; CDS-14.1 Table 2; E-10.]*

*Inertia.* The stowed, dry tensor about the CG has diagonal (0.2026, 0.1633, 0.0790) kg·m² (former module: 0.1968, 0.1590, 0.0765) and one appreciable product, $I_{yz}$ = 0.0030 kg·m², from the unbalanced units. The configured tensor is diag(0.180, 0.150, 0.060) kg·m² with products of a few 10⁻³ kg·m², and a uniform 12.0 kg box of the envelope gives (0.185, 0.144, 0.061) kg·m² (H2.1). The unit model is 12.5 %, 8.9 % and 31.6 % above the configured values; moving 0.33 kg from the module into the wall-spread unallocated mass raises all three.

*Sanity check.* The largest modelling choice is the shell assumption for the 4.30 kg of structure and unallocated mass, which puts that mass at the walls. Replacing the shell by a uniform solid box gives (0.1778, 0.1438, 0.0654) kg·m², 1.2 % below, 4.1 % below and 9.0 % above the configured values. The two idealisations bracket the configured $I_{xx}$ and $I_{yy}$, and $I_{zz}$ lies just below both. A real frame, with its rails at the corners and its decks inside, sits between the two, so the configured tensor is a fair description of the stowed spacecraft within the accuracy of a unit-list model. Had the wings stowed on ±Y as first proposed in E-10, they would have added $2 \times 1.07 \times 0.123^2$ = 0.032 kg·m² to $I_{zz}$; on ±X they add 0.0065 kg·m².

*Deployed.* With both wings deployed (two panels spanning 113–531 mm from the centreline in the Y–Z plane), the dry tensor becomes diag(0.448, 0.157, 0.318) kg·m², 2.49, 1.05 and 5.30 times the configured values. The baseline's simpler model gave 2.37 and 5.05 (H2.2).

The baseline found that the configured tensor matches the stowed uniform box although its comment says "with deployed wings" (E-15). The unit-level model confirms it from the other direction: the configured tensor lies inside or within 7 % of the band of stowed estimates in every axis, and a factor of 2.5 ($I_{xx}$) to 5.3 ($I_{zz}$) below the deployed spacecraft.

**Design-review finding S1-DR-08.** *The configured inertia tensor (`aocs.yaml`), labelled "with deployed wings", is the stowed tensor; the deployed spacecraft has 2.46 times its $I_{xx}$ and 5.26 times its $I_{zz}$.* Consequences: the attitude controller's gains and the momentum-management analyses in `aocs.yaml` are tuned on an inertia the spacecraft no longer has after LEOP-004, and the separation and detumble analyses, which use the stowed spacecraft, are correct. Options: (a) replace the configured tensor by the measured stowed tensor before launch and a computed deployed tensor after LEOP-004 (requires a simulator change, S4 and the simulator owner); (b) keep the configured tensor for training and state the difference in the operations documentation; (c) measure the stowed tensor on the protoflight model (12.2.5) and decide then. This formalises E-15; owner S4, with S1 supplying the measured stowed values. Analysis: `analysis/ch12_mass_properties.py`.

### 12.2.4 Propellant use and CG migration

The propellant is the only mass that moves, and it moves from z = +52 mm (the unit's centroid in E-10) to nowhere. As a fraction $\phi$ of the 0.378 kg remains, the CG is

$$\mathbf{r}_G(\phi) = \frac{M_{dry}\,\mathbf{r}_{G,dry} + \phi\, m_p\, \mathbf{r}_p}{M_{dry} + \phi\, m_p}$$

which is not linear in $\phi$, although over this small range it is nearly so. Figure 12.3 shows the result. The z coordinate moves from −1.07 mm to −2.74 mm; y moves from −5.15 to −5.31 mm. In practice the iodine stays where it is, a solid in its matrix, and only its mass leaves; for the former module's liquid the centroid also moved within the tank: with no propellant management device holding it, the liquid sits wherever the last acceleration put it. In a 90 mm tank, a liquid that fills a fraction $\phi$ of the length can shift its centroid by $(1-\phi)\times 45$ mm, and the spacecraft CG moves most, about ±0.37 mm, when the tank is half full. EOSAT-1's simulator does not model slosh or CG migration (`prop.yaml`, out-of-scope list), so these effects appear in the structural analysis and in S5, and the training simulator leaves them out.

![Figure 12.3](figures/out/fig_s1_12_3_cg_migration.png)

**Figure 12.3** — EOSAT-1 CG coordinates and the CG offset from the thrust line as the propellant is used, with the propellant held at the module centroid.

*[Source: `analysis/ch12_mass_properties.py`.]*

### 12.2.5 Measuring mass properties

A computed CG is a prediction. The protoflight model is weighed and its CG measured before it is delivered, and the measured values replace the computed ones in the data package handed to launch and operations (Chapter 14).

Mass is measured on a calibrated scale. The CG is usually found by weighing the spacecraft on three load cells at known positions: the moment balance about two axes gives two CG coordinates, and a second weighing with the spacecraft rotated gives the third. Commercial mass-properties instruments measure the CG from the moment on a precision table and the inertia from the period of a torsion pendulum, with the spacecraft mounted on a fixture whose own properties are measured empty and subtracted. The errors to budget are the load-cell or moment accuracy, the position of the spacecraft on the fixture (its datum must be located to a fraction of a millimetre), the fixture tare and its repeatability, and the configuration of the spacecraft at measurement: harness ties, remove-before-flight items, the propellant state and the wing state. Propellant is rarely loaded for the measurement, so the wet CG is computed from the measured dry CG and the propellant's known mass and position.

Inertia is harder to measure than CG and less often done on CubeSats. It matters for EOSAT-1 because of S1-DR-08: a single torsion-pendulum measurement about three axes of the stowed protoflight model would settle the stowed tensor.

---

## 12.3 Thrust alignment and disturbance torque

### 12.3.1 Torque from an offset thrust line

A thruster of force $\mathbf{F}$ applied at $\mathbf{r}_T$ produces a torque about the CG

$$\boldsymbol{\tau} = (\mathbf{r}_T - \mathbf{r}_G) \times \mathbf{F}$$

EOSAT-1's single thruster sits at the centre of the −X face, at (−50, 0, 0) mm, and pushes along +X (`geometry.yaml`, `prop.yaml`). Only the CG's y and z coordinates create torque, and the offset of the thrust line is $\sqrt{y_G^2 + z_G^2}$, 5.26 mm wet and 5.98 mm dry with the E-10 layout and the iodine unit (5.16 and 5.47 mm with the former module). The configuration carries `thrust_offset_mm: 5.0` and a disturbance torque of 1.65 mN·m at the beginning-of-life thrust of 0.33 N, and the E-10 layout was set to reproduce it (H1b.4).

The torque has to be absorbed by the attitude control during the burn. A torque is tolerable when the actuators can produce it continuously; a torque that lasts is tolerable only when the actuators can also store the momentum it accumulates, $H = \int \tau\, dt$. Reaction wheels store momentum, and magnetorquers remove it slowly. Both limits apply.

### 12.3.2 What the wheels can absorb

EOSAT-1 carries four reaction wheels in a pyramid at 30° elevation, each storing 30 mN·m·s and producing 2 mN·m (`aocs.yaml`). The configuration comment gives the axis authority: about 0.037 N·m·s about X or Y and 0.060 N·m·s about Z, the Z authority being $4 h \sin 30°$. The torque authority about Z is $4 \times 2 \times \sin 30°$ = 4.0 mN·m.

**Worked example 12.3 — Thrust-line offset against the wheels**

*Iodine baseline.* With the 0.80 mN thruster the torque about the CG is about 4 µN·m, the wheels' 0.060 N·m·s Z authority lasts 14 100–14 600 s, about four hours, and a 20-minute arc (0.08 m/s) accumulates 0.0051 N·m·s, 8.5 % of it; the 1800 s watchdog arc accumulates 0.0074 N·m·s. Half the Z authority would allow an offset of 31 mm for a 1200 s arc (`analysis/ch12_mass_properties.py`). The thrust-line offset is no longer a sizing case. The worked example below is the former 0.33 N module, kept because it shows how quickly a chemical thruster's offset fills a wheel cluster.


*Inputs (former module).* CG from the former WE 12.2 layout; thruster at (−50, 0, 0) mm; thrust 0.33 N at 22.0 bar falling with tank pressure to 0.140 N at 9.33 bar ($F = F_0 p/p_0$, former `prop.yaml`); wheel data from `aocs.yaml`; the disposal burns, six of 5.72 m/s each at end-of-life thrust (`prop.yaml` comment); the former on-board burn-time limit of 300 s.

*Torque.* At beginning of life the torque about the CG is (0, −0.136, −1.697) mN·m; at end of life, with the dry CG and 0.140 N, it is (0, +0.183, −0.743) mN·m. The Y component changes sign because $z_G$ passes through zero (12.2.4). The Z component dominates and is within the 4.0 mN·m torque authority in both cases.

*Momentum.* From zero net wheel momentum, the Z authority of 0.060 N·m·s is used up in

$$t_{sat} = \frac{H_z}{\tau_z} = \frac{0.060}{1.697\times10^{-3}} = 35\ \mathrm{s}$$

at beginning of life and in 81 s at end of life. A disposal burn of 5.72 m/s at 0.140 N on a 12.0 kg spacecraft lasts $m\Delta v/F$ = 490 s and accumulates 0.365 N·m·s, 6.1 times the Z authority. A 300 s burn at beginning-of-life thrust accumulates 0.509 N·m·s. The magnetorquers produce about 4.8 × 10⁻⁵ N·m (`aocs.yaml`), less than 7 % of the end-of-life thrust torque, so they cannot keep up during the burn.

*Alignment requirement.* If the wheels may spend half their Z authority on the burn and keep the rest for control and bias, the allowable offset is

$$e_{max} = \frac{0.5\, H_z}{F\, t_{burn}}$$

which is 0.44 mm for the 490 s disposal burn and 0.30 mm for a 300 s burn at beginning of life. Each millimetre of offset costs 0.33 mN·m and, over 300 s, 0.099 N·m·s at beginning-of-life thrust, more than the wheels' whole Z authority.

*Sanity check.* Dimensions: N·m·s = (N·m) × s. Limiting case: zero offset gives zero momentum, and the allowable offset scales as 1/(F t), so halving the burn doubles it. A CG measured to ±0.5 mm on a good instrument cannot by itself demonstrate a 0.30 mm alignment, before counting the propellant migration of 12.2.4.

*Result.* The torque is acceptable; the momentum is not. With the configured 5 mm offset, the wheels saturate within 35–81 s of a burn that lasts 300–490 s.

The O1 operations book and the simulator abort a burn when the attitude error exceeds 2° (`prop.yaml` abort limits), and the burn-abort rule in the event-action table exists for this reason. In the simulator the coupling is intentional: the configuration states that the thrust-offset torque is fed to the attitude model. What the structural analysis adds is the size of the gap between what the configuration carries and what the wheels can hold.

**Design-review finding S1-DR-09 (closed 4 December 2026 with the former module; kept as a worked finding).** *The configured 5.0 mm CG offset from the thrust line accumulated 6–8 times the wheels' Z momentum authority over a single 300–490 s burn of the former 0.33 N thruster.* To hold attitude on wheels alone through such a burn, the offset must be held below about 0.3–0.4 mm, which no static balance can guarantee across the propellant-use range and which a CG measurement cannot demonstrate. Options: (a) split each burn into segments shorter than the saturation time (35 s at beginning of life, 81 s at end of life), with momentum dumping between them, which multiplies the number of operations and the disposal duration (owner S5 and O1); (b) rebalance the layout so the dry and wet CGs bracket the thrust line, for example by exchanging the battery and the OBC sides, then trim with the 0.15 kg balance allowance of E-08 (a 0.15 kg mass at y = +90 mm moves the CG 1.1 mm; nulling the 5.1 mm offset with balance mass alone would need 0.67 kg), and accept segmented burns for the residual; (c) add thrust-vector control or a second thruster, which the 1U module (S1-DR-07) does not have room for. Recommended: (b) to reduce the offset to the 1–2 mm a measured CG supports, plus (a) for the operations concept. Owners: S1 (layout and CG control), S4 (momentum management), S5 (burn plan). Analysis: `analysis/ch12_mass_properties.py`.

### 12.3.3 The alignment budget for the thrust line

Whatever the outcome of S1-DR-09, the thrust-line offset is budgeted like any alignment: a list of independent contributors, each with its source and its value, combined as a worst-case sum or, where the contributors are random and independent, as a root sum square. For EOSAT-1 the contributors are the computed CG offset (which the layout controls), the CG measurement uncertainty, the propellant migration (12.2.4), the thruster's mounting position relative to the spacecraft datum, the angular misalignment of the nozzle multiplied by the distance from nozzle to CG (50 mm here: a 0.5° nozzle misalignment adds 0.44 mm), and the thermo-elastic and launch-induced shifts of the module on its mount. The budget is closed against an allocation derived from the momentum the wheels may spend, as in WE 12.3, and owned jointly with S4 and S5.

---

## 12.4 Alignment budgets and thermo-elastic distortion

### 12.4.1 What has to stay aligned

An alignment budget states, for each line of sight or axis that matters, how far it may move relative to a reference, and from what causes. On EOSAT-1 the imager boresight relative to the star-tracker frame matters most, because the attitude system points the star trackers and the imager follows only as far as the structure between them is stable. The causes are commonly grouped by when they act:

- **assembly**, set once at integration and measured: machining tolerances, shim and bolt-up, alignment measurement error;
- **launch**, a one-off shift when the structure settles under vibration: joint slip, insert settling, gapping;
- **gravity release**, the difference between the 1 g shape on the ground and the 0 g shape in orbit;
- **moisture release**, the shrinkage of composites and adhesives as they dry in vacuum;
- **thermo-elastic**, the changing shape with temperature, both the soak between seasons and the gradient around an orbit.

Assembly, launch, gravity and moisture terms are largely biases. Once measured or calibrated in orbit, they can be removed by updating the alignment quaternion, which EOSAT-1's commissioning does with ground control points. The thermo-elastic term varies around the orbit and with the season, so it cannot be calibrated once and must be held small by design. That makes it the term structures can most usefully estimate.

### 12.4.2 Thermo-elastic distortion of a mount

A lateral gradient, where one side of a bracket is warmer than the other, lengthens one leg more than the other and tilts what the bracket carries. For a bracket of standoff height $H$ with its two bolt lines a distance $w$ apart and a temperature difference $\Delta T$ between them,

$$\theta = \frac{\alpha\, \Delta T\, H}{w}$$

A through-thickness gradient, where one face of a plate is warmer than the other, bends the plate into an arc of curvature $\kappa = \alpha \Delta T / t$, as a bimetal strip does. Over a span $L$ supported symmetrically, the slope at each end is $\kappa L/2$. A uniform soak tilts nothing if the structure is symmetric and made of one material; a soak tilts a mount when its legs differ in length or material.

The pixel instantaneous field of view (IFOV) is the scale against which these angles are judged:

$$\mathrm{IFOV} = \frac{p}{f} = \frac{5.5\ \mu\mathrm{m}}{84.5\ \mathrm{mm}} = 65.1\ \mu\mathrm{rad}$$

using EOSAT-1's pixel pitch and focal length (`payload.yaml`). At 513 km this is a ground sample distance of 33.4 m. The attitude system's FINE_POINT mode holds 0.007° 1σ, or 122.2 µrad (`aocs.yaml`).

**Worked example 12.4 — Thermo-elastic tilt of the imager mount**

*Inputs.* The imager sits on a machined 6061-T6 bracket on the −Z deck, clamped by four M3 bolts on a 70 mm square and located by two dowel pins (E-13; Chapter 7, WE 7.1). The −Z deck is the 12 mm ribbed plate of Chapter 6. The book assumes a 20 mm standoff between the deck and the imager's mounting face [EXTENSION E-C12-2]. CTE of 6061-T6, 23.6 × 10⁻⁶ K⁻¹ (Chapter 3). The temperature differences are assumptions until S2 supplies them: 10 K across the bracket (as in the volume plan), 1 K through the deck's 12 mm depth, and a 30 K seasonal soak. The thermal model in `tcs.yaml` isolates the imager from the structure (0.02 W/K) and couples it to the −Z panel (1.5 W/K), so the −Z side of the mount sees the radiator's temperature swings first.

*Method.* The two expressions of 12.4.2, in `analysis/ch12_thermoelastic.py`.

*Results.* Table 12.2 lists the three cases.

**Table 12.2** — Thermo-elastic tilt of the EOSAT-1 imager boresight for three temperature patterns.

| Case | Assumed temperature pattern | Tilt (µrad) | Pixels | Ground shift at 513 km (m) | Fraction of FINE_POINT 1σ |
|---|---|---|---|---|---|
| A | 10 K difference across the bracket (H = 20 mm, w = 70 mm) | 67.4 | 1.04 | 34.6 | 0.55 |
| B | 1 K through the 12 mm deck over a 70 mm span | 68.8 | 1.06 | 35.3 | 0.56 |
| C | 30 K soak, standoffs differing by 1 % in height | 2.02 | 0.03 | 1.0 | 0.02 |

*[Source: `analysis/ch12_thermoelastic.py`; `payload.yaml`; `aocs.yaml`; `orbit.yaml`.]*

Figure 12.4 shows case A as a function of the gradient and the standoff height: one pixel corresponds to a 9.7 K difference with a 20 mm standoff, and to half that with a 40 mm standoff.

![Figure 12.4](figures/out/fig_s1_12_4_thermoelastic.png)

**Figure 12.4** — Boresight tilt of the imager mount, in pixels, against the temperature difference across the bracket, for three standoff heights. The dot is case A of Table 12.2.

*[Source: `analysis/ch12_thermoelastic.py`.]*

*Sanity check.* Dimensions: K⁻¹ × K × m/m is dimensionless, as an angle must be. Limiting cases: with no gradient the tilt is zero; with H → 0 (the imager bolted flat to the deck) case A vanishes and case B is all that remains.

*Interpretation.* The lateral gradient of case A, which the plan expected to dominate, produces about one pixel, half the pointing noise; it would be visible in band-to-band and image-to-image registration but would not move an image off its target. The through-thickness gradient of case B produces the same tilt from one-tenth of the temperature difference, because the deck converts a small gradient into curvature over the bracket's span; on a 3 mm plain deck the same 1 K would give 275 µrad, 4.2 pixels, so the 12 mm depth of the ribbed deck of Chapter 6 buys a factor of four. A deck that carries the imager directly above a radiator panel, as EOSAT-1's −Z deck does, needs its two faces held within a fraction of a kelvin of each other, or a bracket on kinematic feet that does not follow the deck's curvature.

The example is not a design-review finding, because the temperature differences are assumptions. It becomes an input request to S2: the predicted lateral and through-thickness gradients across the imager mount for the hot and cold imaging cases, and their variation around an orbit. If the gradients turn out larger than assumed, the tilt scales linearly with them and the mount design changes. P1, *Optical Payloads*, owns the imager's own alignment budget and takes the mount's contribution from here.

### 12.4.3 Writing the alignment budget

A budget line names the contributor, its type (bias or variable), its value with its basis (measured, analysed, allocated), and the combination rule. Biases that are calibrated in orbit leave a residual equal to the calibration uncertainty; variables are combined as a root sum square if they are independent and as a sum if they are correlated, which thermo-elastic contributions driven by the same orbit usually are. The total is compared with the allocation from the payload's requirement, here a fraction of a pixel for registration and the swath geolocation requirement for absolute pointing. Structures owns the mount and deck lines; the payload, attitude and thermal disciplines own theirs.

---

## 12.5 Mounting a board stack and units without a common pattern

Most of a CubeSat's electronics arrive as bought boards in the PC/104 form, and the structure has to hold them. The CubeSat Design Specification is silent on the inside of the spacecraft. The board, its four holes and the hardware that passes through them are fixed by a commercial board specification, by ISO 17981 and by the practice of the structure vendors [PC104-SPEC; ISO-17981]. This section treats the stack as a structural assembly with its own load path, and then the units that do not fit it.

### 12.5.1 The board as a mechanical part

A PC/104 board is 90.17 × 95.89 mm (3.550 × 3.775 in) and 1.6 mm thick, with four mounting holes of 3.2 mm, each on a pad about 6.35 mm across. ISO 17981 keeps a circle of 6.4 mm clear of parts around each hole [PC104-SPEC; ISO-17981]. The hole coordinates are those of WE 6.1: (5.08, 5.08), (85.09, 5.08), (8.89, 90.805) and (82.55, 90.805) mm from the corner away from the stack connector. The pair of holes at the connector end is 73.66 mm apart and the far pair 80.01 mm, so the pattern has one orientation only. A board cannot be turned half a turn on its rods, and two stacks cannot be mounted back to back on shared rods. The orientation of each stack, given by the end that carries the connector, is therefore part of the layout and is written into the mechanical interface record.

The LibreCube open board specification rounds the same pattern to (5, 5), (85, 5), (9, 91) and (82.5, 91) mm on a 90 × 96 mm outline [LIBRECUBE-BOARD]. The rounding moves a hole by at most 0.22 mm, against a radial clearance of 0.1 mm for a 3.2 mm hole on a 3.0 mm rod, so a stack that mixes the two patterns is trial-fitted before it is committed to. One structure family also offers a separate symmetrical pattern for 94 × 94 mm boards, which shares nothing with the PC/104 holes [ISIS-STS-OPTIONS].

The pitch from one board to the next is a choice made for each stack. The PC/104 specification uses 15.24 mm (0.600 in) spacers; two widely used CubeSat families stack at 15 mm, and LibreCube at 16 mm [PC104-SPEC; PUMPKIN-CSK; ISIS-STS-OPTIONS; LIBRECUBE-BOARD]. With a 1.6 mm board these leave 13.4, 13.64 and 14.4 mm between board faces, shared between the parts on top of one board and those under the next. Published height limits differ accordingly: 8.5 mm above and 4.5 mm below the board at 16 mm pitch in the LibreCube specification, 7 mm and 4 mm in one kit's board specification, and a top-side limit of 11 mm in ISO 17981, which sends taller units to the top of the stack [LIBRECUBE-BOARD; PUMPKIN-CSK; ISO-17981]. The pitch also sets how far the pins of one board's stack connector enter the socket of the next, so a change of pitch is checked against the connector maker's insertion-depth range as well as against the part heights [to be confirmed against the connector drawing for the lead style fitted].

### 12.5.2 Holding the stack: rods, spacers and the path to the rails

Most stacks are held on rods. Four rods of 3 mm run the length of the stack with a loose spacer on each rod between neighbouring boards, and nuts at the rod ends clamp the pile of boards and spacers between two end members: ribs, rings or end plates that belong to the structure [GOMSPACE-6U-MK2; ISIS-STS-OPTIONS; LIBRECUBE-LC2101]. One vendor's manual gives the order of assembly: a spacer first, then board and spacer in turn, a spacer last, with a washer on each side of every board [GOMSPACE-6U-MK2]. The other method in use builds the stack up from a motherboard at the base as a chain of threaded standoffs through the same four holes, with standoffs at mid-height to tie it to the walls [PUMPKIN-CSK]. With rods, the only dimension a project has to control is the spacer length, which sets the pitch.

The stack connector is not part of the load path. ISO 17981 requires that a unit does not rely on its neighbours to hold itself and is fixed by poles through its holes or to the structure [ISO-17981, clause 5.1.1]. The published design qualification of a comparable board-to-board connector family was run at 7.56 g rms, below EOSAT-1's protoflight level of 8.19 g rms [SAMTEC-QUAL; to be confirmed for the connector family fitted]. The spacers carry the load and the connector carries the signals.

The load path of a board then reads as follows. The board's inertia load leaves it at the four clamped pads. Along the stack axis it passes through the spacers in compression to an end member. Across the axis it passes by friction between boards and spacers, which the rod tension maintains, and by bending of the rods where the clamp is lost. The end members take the load to the frame side members and those to the rails, as in the imager's path of WE 1.1. A rib, ring or standoff at mid-height that ties the rods to a wall shortens the rod span and adds a second path. The rods also give the heat of the boards its conductive path to the structure, a path that passes through every spacer between a board and the end member; S2 §5.5.3 and §5.6 size it and show that it conducts far less than a handbook joint value suggests.

Orientation follows from the cells of the frame. In a 3U the stack usually runs along the rails. In a 6U or a 12U the vendors use short stacks, one or two units high, in the 100 mm cells, joined by harness or a backplane, and the rings or ribs can turn a stack to face any body axis [GOMSPACE-6U-MK2; ISIS-STS-OPTIONS]. One tall stack along 366 mm is not used. The rod nuts fall under the locking rule of §7.6: a plain rod has no locking feature of its own, so the nuts take a thread-locking compound applied under a validated process.

**Worked example 12.5 — Load path of the OBC stack**

*Inputs.* OBC stack 0.35 kg (`tcs.yaml`); limit load factors 10 g axial and 17 g lateral (E-02); four M3 rods; friction coefficient 0.10 at the clamped faces, as for coated surfaces in WE 7.3 [ASSUMPTION]; nut factor 0.20, preload scatter 35 % and relaxation 5 %, as in WE 7.1; ultimate multiplier 1.875 (Chapter 4).

*Method.* Inertia forces from $F = m\,n\,g_0$. The stack is taken not to slip if the clamp force of the four rods times the friction coefficient exceeds the ultimate lateral load, with the whole stack counted on one slip plane, which is conservative. The nut torque follows from $P = T/(K d)$ (`analysis/ch12_stack_mount.py`).

*Results.* The limit loads are 34.3 N along body Z and 58.3 N laterally, 14.6 N per rod. The ultimate lateral load is 109.4 N, which needs a clamp force of 1094 N, 273.5 N per rod at minimum preload and 442.9 N nominal. That corresponds to a nut torque of 0.27 N·m.

*Sanity check.* Dimensions: kg × m/s² = N; N × m = N·m. The stack is 2.8 % of the wet mass, and 58.3 N is 2.8 % of the spacecraft's 2 067 N lateral load of Chapter 2.

*Interpretation.* The quasi-static case asks little of the rods: a vendor's M3 torque of 1.22 N·m is 4.6 times the torque needed against slip [GOMSPACE-6U-MK2]. The cases that govern a stack are dynamic ones, the mode of each board (WE 6.1, S1-DR-12) and the mode of the stack on its rods, and the second is left to the finite element model and the signature sweep.

### 12.5.3 Units with their own bolt patterns: the unit tray

Units that are not stack boards share no bolt pattern. Published interface data show, for example, a reaction wheel on four M2 screws, a star tracker on three M3 through-holes with two alignment pins, and a cold-gas thruster that reuses the four PC/104 holes with M3 screws [to be confirmed against each unit's interface document]. The structure therefore gives each such unit a tray: a plate that mounts on the PC/104 holes of a stack position, or on inserts in a deck, and is drilled for the unit it carries. A change of supplier then changes one plate and leaves the frame alone.

A tray is checked like any other bracket. Its first mode with the unit on it meets the unit's frequency allocation; its screws and inserts are checked as in Chapter 7; it carries the alignment reference if the unit is a sensor; and it is the unit's thermal path, which S2 §5.6 classifies. As a first sizing, a 6061-T6 plate of PC/104 outline, pinned at the four holes and carrying a 0.150 kg unit at its centre [ASSUMPTION: unit mass, for illustration], has its first mode at 124.7 Hz when 1.5 mm thick, 189.5 Hz at 2.0 mm and 339.5 Hz at 3.0 mm, for plate masses of 0.035, 0.047 and 0.070 kg (`analysis/ch12_stack_mount.py`, with the Rayleigh–Ritz solver of Chapter 6). Against the 200 Hz allocation of Table 8.3, a 2 mm plate falls just short and a 3 mm plate, or a ribbed 2 mm plate, meets it. As for the board of WE 6.1, pinned supports make these values lower bounds.

A later edition of this section will add the mode of a complete stack on its rods in the finite element model of Chapter 10, rod bending between ties under random vibration, Steinberg's deflection criterion for the parts on a board, and card cages with a backplane, of which OreSat is an open example. A second, buildable example built with GenCube is planned.

---

## 12.6 Harness, access and integration as structural constraints

The harness is structure's quietest customer and one of its largest. E-08 allots 0.60 kg of EOSAT-1's 3.20 kg structure node to harness and connectors, more than the decks and brackets together carry of any single unit except the imager. Harness affects the structure in ways that become requirements.

**Load path.** Bundles are tied to the structure at intervals short enough that a bundle's own mode stays above the frequency allocation of the panel it sits on; the tie points are hard points with inserts or lacing bars, and they appear in the structural drawing and the FE model as masses.

**Routing and bend radius.** A bundle needs a channel through decks and around units with its minimum bend radius respected at every turn, and a pass-through in a deck is a cut-out whose edges are reinforced and deburred. These are drawn into the structure at PDR, because cutting a deck later moves its frequencies and its stresses.

**Access.** Every connector that is mated after a unit is installed must be reachable with a hand and a torque tool; every remove-before-flight item, separation switch and test port must be reachable through the deployer's access windows or before the spacecraft enters the pod. EOSAT-1's integration sequence (V1) therefore constrains which panel closes last and which deck carries the umbilical.

**Integration sequence.** The order in which units go into the frame determines the stack-up of tolerances, the order in which fasteners are torqued and when the alignment is measured. A requirement such as "the imager shall be installed and aligned after the propulsion module is mounted and its lines are leak-checked" is a structural requirement because it sets the joints that are made last and the alignment that is measured last.

Written as verifiable requirements, the EOSAT-1 set reads, for example: harness bundles shall be supported at intervals not exceeding a length set by the bundle's frequency analysis, verified by inspection; every flight connector shall be accessible for mating and inspection in the final integrated configuration, verified by inspection at the integration readiness review; the structure shall provide a measurable alignment reference on the imager bracket and on each star-tracker mount, verified by inspection and by the alignment measurement. Chapter 14's verification matrix carries them.

---

## 12.7 EOSAT-1 accommodation: summary of the findings

Table 12.3 collects this chapter's results.

**Table 12.3** — EOSAT-1 accommodation results.

| Item | Result | Status |
|---|---|---|
| Tank MDP (former module) | 26.0 bar adopted (hot case 24.76 bar at 50 °C, assumed) | Extension E-C12-1 |
| Tank proof / burst | 32.5 / 39.0 bar; lines < 38 mm 39.0 / 104.0 bar | ECSS-E-ST-32-02 Table 4-1 |
| Tank class | Pressure vessel (2.6 MPa > 0.69 MPa; 914 J < 19 310 J) | Clause 3.2.36 |
| Cylindrical tank, 0.8 mm Ti | MoS at burst 3.87; mass 0.123 kg; 138 mm long | Does not fit the 1U module |
| Fit in 1U module (former module) | Largest sphere 268 cm³, largest cylinder 318 cm³ against 560 cm³ | S1-DR-07 closed |
| CG wet / dry | (0.00, −5.15, −1.07) / (0.00, −5.31, −2.74) mm; 11.4 % of CDS Y allowance | Compliant |
| Inertia, stowed / deployed dry | diag(0.203, 0.163, 0.079) / (0.448, 0.157, 0.318) kg·m² vs configured (0.180, 0.150, 0.060) | S1-DR-08 (formalises E-15) |
| Thrust-line offset | Iodine: 0.0051 N·m·s per 20-min arc vs 0.060 N·m·s (former module 0.365–0.509 N·m·s per burn) | S1-DR-09 closed |
| Iodine thruster envelope | 96 × 96 × 113 mm unit; bus body X is 100 mm; 13 mm through −X under the stowed −Y wing stack | S1-DR-11 |
| OBC stack on four M3 rods | 58.3 N lateral limit load; nut torque against slip 0.27 N·m | WE 12.5 |
| Unit tray, 6061-T6, 0.150 kg unit | 189.5 Hz at 2.0 mm; 339.5 Hz at 3.0 mm | Allocation 200 Hz (Table 8.3) |
| Imager tilt | 1.04 px (10 K lateral); 1.06 px (1 K through the 12 mm deck) | Input request to S2 |

*[Source: `analysis/ch12_tank.py`, `ch12_mass_properties.py`, `ch12_thermoelastic.py`, `ch12_stack_mount.py`; NUMBERS_ch12.md.]*

**Design-review finding S1-DR-11 (4 December 2026).** *The iodine thruster is 113 mm long and the bus is 100 mm in body X.* The NPT30-I2 envelope is 96 × 96 × 113 mm (ThrustMe brochure). Mounted on the −X face and firing along +X, as `geometry.yaml` places it, its 113 mm length runs along the 100 mm body-X dimension, which it exceeds by 13 mm before any bracket, connector or harness bend. The former module was configured as a 90 × 90 × 100 mm 1U box. Options: (a) mount the unit with its axis along body Z or Y, where 366 mm and 226 mm are available, and turn the thrust with the unit, which moves the thrust line and the CG offset of §12.3; (b) let the unit protrude through the −X panel into the dispenser's allowed protrusion volume, which V2 has to check against the dispenser's limits; (c) ask the supplier for a shorter configuration. Owner: S1 with V2 and S5.

Option (b) meets the stowed wing. Since S1-DR-01 the −Y wing's two panels are stowed as a 10 mm stack over the −X face (§11.3), the face through which the unit would protrude. The option therefore needs a further change. A cut-out in both stowed panels would let the unit pass through the stack, at the cost of cell area and of a new hold-down analysis for a panel with a hole in it, and the protrusion would stay at 13 mm. Raising the stack on taller snubbers to clear the unit would put its outer face 13 + 10 = 23 mm from the −X rail plane, which is 92 % of the 25.0 mm allowance used for MEC-08 before any bracket, harness bend or tolerance, and would move the hinge line outward by the same 13 mm. Chapter 11's statement that the 10 mm stack uses 40 % of the allowance holds only while nothing protrudes beneath it. Either change belongs to S3 and to Chapter 11 as much as to this chapter, so the finding stays open and the owners become S1 with S3, V2 and S5.

**Verification statement.** The tank's strength is verified by the supplier's qualification (proof, cycling and design burst on dedicated articles) and by the acceptance proof and leak test of the flight vessel, reviewed by structures against the mission MDP. Mass, CG and inertia are verified by measurement on the protoflight model, with the computed values of WE 12.2 as the prediction. The thrust-line alignment is verified by analysis, using the measured CG and the measured thruster position, against the allocation of 12.3.3. The imager mount's stability is verified by thermo-elastic analysis with S2's gradients and by the in-orbit alignment calibration during commissioning. Harness and access requirements are verified by inspection.

## Summary

- Pressurised hardware has its own factors and its own verification logic. Under ECSS-E-ST-32-02C Rev.2 a metallic pressure vessel needs proof 1.25 × MDP and burst 1.5 × MDP, small lines 1.5 and 4.0; every flight vessel is proof- and leak-tested, and the design is burst-tested on dedicated articles.
- EOSAT-1's blowdown tank reaches 24.76 bar in an assumed 50 °C case; the book adopts the operations alarm limit, 26.0 bar, as MDP. Its proof and burst pressures are 32.5 and 39.0 bar.
- Pressure does not size a small titanium tank: a cylindrical wall need only be 0.16 mm thick at burst and is set at 0.8 mm by manufacture. Packaging does size it. The configured 560 cm³ does not fit a sphere or a cylinder inside the configured 1U module, and a flat-walled conformal tank needs 3.2 mm walls or internal ligaments (S1-DR-07).
- Mass properties come from the unit list through the parallel-axis theorem. EOSAT-1's CG uses 11.4 % of the CDS allowance. The configured inertia tensor falls within the band of stowed unit-list estimates and is 2.5–5.3 times smaller than the deployed tensor in $I_{xx}$ and $I_{zz}$ (S1-DR-08, E-15).
- A thrust-line offset is judged by the momentum it accumulates as well as by its torque. The configured 5 mm offset saturates the wheels within 35–81 s of a 300–490 s burn; wheels alone would need an offset below about 0.3–0.4 mm (S1-DR-09).
- Thermo-elastic tilt is the alignment term that cannot be calibrated away. A 10 K lateral gradient across the imager bracket tilts the boresight by 1.04 pixels; 1 K through the 12 mm deck beneath it tilts it by 1.06 pixels.
- A bought PC/104 board mounts on four asymmetric holes and has no centre hole. A stack is held by four rods and spacers clamped between end members, the connector carries no load, and the quasi-static case needs a nut torque of only 0.27 N·m on EOSAT-1's OBC stack. Units with their own bolt patterns sit on trays, which are checked for frequency like any bracket.
- Harness routing, access and integration order are structural requirements and are designed into the structure at PDR.

## Problems

1. **Proof and burst.** A cold-gas tank has an MDP of 30 bar. Using Table 12.1, give its proof and design burst pressures, and those of its 1/8-inch lines. *Answer:* 37.5 and 45.0 bar; lines 45.0 and 120.0 bar.

2. **Hot case.** Repeat the MDP calculation of 12.1.2 for a maximum temperature of 40 °C, keeping the other inputs. Is the result above or below the 24 bar warning limit? *Answer:* gas term 23.50 bar; with liquid expansion the ullage falls to 234.2 cm³ and the pressure to 23.82 bar, just below the warning limit.

3. **Battery move.** Move EOSAT-1's battery (0.60 kg) from (0, −75, −90) mm to (0, −75, +150) mm, keeping everything else as in WE 12.2. Find the new wet CG and check it against the CDS box. *Answer (computed for the former module, 12.40 kg and a wet CG at z = +0.41 mm; not rerun, S1-DR-14):* z moves by 0.60 × 240 / 12.40 = 11.6 mm, to about +12.0 mm; y is unchanged at −5.1 mm; inside the box (17 % of the Z allowance).

4. **Half tank.** Find the CG offset from the thrust line with half the propellant remaining, and the beginning-of-life torque it would produce if the thrust were still 0.33 N. *Answer:* 5.24 mm; 1.73 mN·m.

5. **Burn momentum.** A 120 s burn at 0.25 N is flown with a 2.0 mm offset. Find the accumulated momentum and compare it with the Z authority. *Answer:* 0.060 N·m·s, equal to the whole Z authority; the burn would need to be split or the offset halved.

6. **Nozzle misalignment.** The nozzle of EOSAT-1's thruster is misaligned by 0.3° in the X–Y plane. Find the offset this adds to the thrust line at the CG. *Answer:* 50 mm × tan 0.3° = 0.26 mm.

7. **Bracket tilt.** For a 40 mm titanium (α = 8.6 × 10⁻⁶ K⁻¹) standoff bracket with bolt lines 80 mm apart, find the lateral temperature difference that produces one pixel of tilt, and compare it with an aluminium bracket of the same size. *Answer:* 15.1 K, against 5.5 K for a 40 mm aluminium bracket; titanium tolerates 2.7 times the gradient.

8. **Flat wall.** A conformal tank's walls are subdivided by internal ligaments into square panels of 15 mm side. Using β = 0.0513, find the burst-critical wall for EOSAT-1's 39.0 bar design burst with σ_u = 950 MPa. *Answer:* 0.53 mm, below the 0.8 mm minimum gauge.

9. **Mass-properties measurement.** Plan the measurement of EOSAT-1's dry CG and inertia on a commercial instrument. List the fixture, the configurations measured, the error sources, and the uncertainty you would quote for the CG to support the thrust-line budget. *Answer (outline):* fixture with a datum referenced to the rails; measure CG in two orientations and inertia about three axes plus one skew axis for products; errors from instrument accuracy, datum location, fixture tare, harness and wing configuration; a CG uncertainty of about ±0.5 mm, which by itself uses the whole 0.30 mm allocation of WE 12.3 and supports option (b) of S1-DR-09.

## References

- [CDS-14.1] The CubeSat Program, Cal Poly SLO, *CubeSat Design Specification*, Rev. 14.1, 9 February 2022, clauses 2.1.3, 2.1.4, 2.2.10, 2.2.11. https://www.cubesat.org/s/CDS-REV14_1-2022-02-09.pdf
- [ECSS-E-ST-32-01] ECSS, *Space engineering — Fracture control*, ECSS-E-ST-32-01C Rev.2, 30 July 2021. https://ecss.nl/standards/active-standards/engineering/
- [ECSS-E-ST-32-02] ECSS, *Space engineering — Structural design and verification of pressurized hardware*, ECSS-E-ST-32-02C Rev.2, 15 October 2025, clauses 3.2.14, 3.2.36, 3.2.41, 4.2.3.6, 4.3.2.2, 4.3.2.3 and Table 4-1. https://ecss.nl/standard/ecss-e-st-32-02c-rev-2-structural-design-and-verification-of-pressurized-hardware-15-november-2008/
- [EXOPOD-NOVA] Exolaunch GmbH, *EXOpod Nova User Manual*, Revision 1.2, June 2024, Table 2. https://exolaunch.com/documents/EXOpod_Nova_User_Manual_June_2024.pdf
- [GOMSPACE-6U-MK2] GomSpace, *NanoStructure 6U Mk2* manual (stack assembly, torque values of §7.1, locking). https://gomspace.com/wp-content/uploads/2026/01/gs-man-nanostructure-6u-Mk2-EXT.pdf
- [ISIS-STS-OPTIONS] ISISPACE, *Structure Family Option Sheet*, ISIS-STS-OS-0001, issue 02_00. https://www.isispace.nl/wp-content/uploads/2021/04/ISIS-STS-OS-0001-Structure_Family_Option_Sheet-02_00.pdf
- [ISO-17981] ISO, *Space systems — Cube satellite (CubeSat) interface*, ISO 17981:2024, read as the FDIS sample (clause 5.1.1 and the board envelope). https://cdn.standards.iteh.ai/samples/85136/be456e86ab2747efae0ff93f3372f622/ISO-FDIS-17981.pdf
- [LIBRECUBE-BOARD] LibreCube, *Board specification* (open; outline, holes, 16 mm pitch, part heights). https://librecube.codeberg.page/docs/standards/board_specification/
- [LIBRECUBE-LC2101] LibreCube, *LC2101 1U structure* (open hardware, CERN-OHL-W). https://codeberg.org/LibreCube-Components/LC2101
- [NASA-STD-5020] NASA, *Requirements for Threaded Fastening Systems in Spaceflight Hardware*, NASA-STD-5020B, 2021.
- [PC104-SPEC] PC/104 Consortium, *PC/104 Specification*, Version 2.6 (outline, 0.600 in spacers, hole size). https://pc104.org/wp-content/uploads/2015/02/PC104_Spec_v2_6.pdf
- [PUMPKIN-CSK] Pumpkin, Inc., *CubeSat Kit PCB Specification* and structure page (hole locations, part heights, standoff chain). https://www.cubesatkit.com/docs/CSK_PCB_Spec-A5.pdf ; https://www.cubesatkit.com/content/structure.html
- [SAMTEC-QUAL] Samtec, design qualification test report 114326 for the SQW/TMM connector family (random vibration 7.56 g rms). https://suddendocs.samtec.com/testreports/114326_report_rev_1_qua.pdf
- [NASA-STD-5019] NASA, *Fracture Control Requirements for Spaceflight Hardware*, NASA-STD-5019A w/Change 4, 2016 (Change 4, 12 July 2024). https://standards.nasa.gov/standard/NASA/NASA-STD-5019
- [CARDIN-2021] J. Cardin, J. Hsu and J. Sorathia, "Proto-Flight Testing of a Green Monopropellant Integrated Propulsion System", AIAA/USU Conference on Small Satellites, 2021 (further reading on the qualification of a module of this class). https://digitalcommons.usu.edu/smallsat/2021/all2021/210/
- EOSAT-1 configuration: `sim/configs/eosat1/subsystems/prop.yaml`, `aocs.yaml`, `payload.yaml`, `tcs.yaml`, `geometry.yaml`, `orbit.yaml`, `monitoring/s12_definitions.yaml`.
