# Chapter 5 — Conduction and contact conductance

> **Recommended background.** Chapter 4 for radiative couplings and the linearised radiative conductance; Chapter 3 for surface properties. ECSS-E-HB-31-01 Part 4 [HB31-P4] treats conduction and joints in more depth; the thermal chapter of the NASA *State-of-the-Art Small Spacecraft Technology* report, 2026 edition [SOA-2026], gives the joint and filler data used here. The network built in this chapter is solved in Chapter 6 and carries the heater sizing of Chapter 9.

Radiation decides how much heat a spacecraft exchanges with its surroundings. Conduction decides where that heat goes once it is inside. On a CubeSat the conduction paths are short and made of the things the structural engineer chose for other reasons: aluminium frames, PCB stacks, standoffs, screws. Every one of those paths has to be turned into a number, a conductance in watts per kelvin, before a thermal model can say anything about a unit's temperature. Most of those numbers cannot be measured until the hardware exists, so the thermal engineer estimates them from geometry and material data, states how uncertain each estimate is, and later corrects the important ones against a test (Chapter 14).

This chapter teaches that estimation. It starts with Fourier's law and the conductance of bars, plates and printed circuit boards, then treats the panel that both conducts and radiates (the radiating fin) and asks when such a panel can be one node. It then turns to the interfaces where most of the temperature drop in a small spacecraft actually happens: bolted joints, contact conductance and the gap fillers that improve it, and the low-conductance mounts that isolate a unit on purpose. It then treats thermal capacitance and time constants and reads every conductance in the EOSAT-1 network joint by joint. It closes with the one conductance that does not survive that reading, the avionics stack's, and with a set of interface classes for checking a stack of bought boards.

## Learning outcomes

By the end of this chapter you will be able to:

1. Compute the conductance of bars, plates and printed circuit boards, in plane and through the thickness, and combine conductances in series and in parallel.
2. Compute the fin efficiency of a radiating panel and decide whether a panel can be modelled as one node.
3. Estimate the conductance of bolted joints and interfaces from per-fastener data and contact area, and quantify the effect of a gap filler.
4. Decompose a configured or measured conductance into joints and conduction paths, and test whether it is physically plausible.
5. Estimate the thermal capacitance and time constant of units and assemblies, and say what a time constant means for heating, cooling and testing.
6. Distinguish the parallel and series readings of a board stack, set handbook joint values beside measured ones, and assign a unit to a thermal interface class with its capacity and the measurement that would confirm it.

---

## 5.1 Fourier conduction in spacecraft structures

### 5.1.1 Conductance and resistance networks

Fourier's law states that the heat flux through a solid is proportional to the temperature gradient, $q = -k\,\nabla T$, with $k$ the thermal conductivity in W/(m·K). For a bar of uniform cross-section $A$ and length $L$ whose ends are held at $T_1$ and $T_2$, integrating along the bar gives the heat flow

$$Q = \frac{kA}{L}\,(T_1 - T_2) = G\,(T_1 - T_2)$$

and defines the conductance $G = kA/L$ in W/K, or its reciprocal, the resistance $R = 1/G$ in K/W. The analogy with Ohm's law is exact for steady conduction with constant $k$: temperature plays the part of voltage, heat flow the part of current. Conductances in parallel add, $G = G_1 + G_2 + \dots$; resistances in series add, so for a chain

$$G_{\mathrm{series}} = \left(\sum_i \frac{1}{G_i}\right)^{-1}$$

A screw, a standoff and a second screw in a line make a series chain; four such chains holding one unit make a parallel set. Almost every path in a small spacecraft reduces to these two rules, and the art lies in recognising which element of a chain is the weakest, because the series sum is dominated by its smallest conductance.

Conductivity changes with temperature. Over the range a spacecraft unit sees in operation (roughly −40 to +80 °C) the change for structural aluminium is a few per cent, and the thermal engineer normally evaluates $k$ at a representative temperature. The values used in this book come from the curve fits of the NIST cryogenic material property database, which cover 4 to 300 K and are free to use [NIST-CRYO]. Evaluated at 293 K by `analysis/ch05_conductance.py`, they give the conductivities of Table 5.1.

**Table 5.1** — Thermal conductivity of the materials used in this chapter, from the NIST curve fits evaluated at 293 K, with the 300 K value as a check on the fit's upper end.

| Material | $k$ at 293 K (W/(m·K)) | $k$ at 300 K (W/(m·K)) | Fit range and error (NIST) |
|---|---|---|---|
| Aluminium 6061-T6 | 154.4 | 155.3 | 1–300 K, 0.5 % |
| Titanium Ti-6Al-4V | 7.37 | 7.56 | 20–300 K, 2 % |
| Copper, OFHC, RRR 50 | 392.8 | 392.4 | 4–300 K, 2 % |
| G-10 CR glass-epoxy, normal to the cloth | 0.596 | 0.608 | 10–300 K, 5 % |
| G-10 CR glass-epoxy, in the cloth (warp) | 0.851 | 0.864 | 12–300 K, 5 % |

*[Source: NIST cryogenic material property fits for 6061-T6, Ti-6Al-4V, OFHC copper and G-10 CR, evaluated by `analysis/ch05_conductance.py`.]*

Most of what follows rests on the extremes of the table. Aluminium conducts 21.0 times better than titanium (154.4 against 7.37 W/(m·K)), and titanium is accordingly the standard material for a mount that must carry load without carrying heat. Glass-epoxy, through the cloth, conducts 259 times worse than aluminium, so in a printed circuit board almost all the in-plane heat travels in the copper. The G-10 values stand in for FR-4 board laminate; both are woven glass in epoxy, and the difference between them is smaller than the 5 % uncertainty of the fit for this purpose.

### 5.1.2 Plates, honeycomb and PCB copper planes

A flat plate conducts in plane and through its thickness, and the two directions are very different. Through the thickness of a 1 mm aluminium skin over an area of 0.01 m², $G = kA/t = 154.4 \times 0.01/0.001 = 1544$ W/K: so large that the skin is isothermal through its thickness for any heat flow a CubeSat produces. In plane, the same skin is a poor conductor because the area is the edge section and the length is the panel width. For in-plane conduction the useful quantity is the sheet conductance $kt$, in W/K, the conductance of one square of material of any size between two opposite edges. A strip of width $W$ and length $L$ then has $G = kt\,W/L$.

A printed circuit board is a laminate of copper planes and glass-epoxy. Its in-plane sheet conductance is the sum over layers,

$$(kt)_{\mathrm{eff}} = \sum_{\mathrm{layers}} k_i\,t_i$$

and its through-thickness conductance per unit area is the series sum $\left(\sum t_i/k_i\right)^{-1}$. For a 1.6 mm board with two planes of 1 oz copper (35 µm each), the copper contributes $2 \times 392.8 \times 35\times10^{-6} = 0.0275$ W/K and the laminate $0.851 \times 1.53\times10^{-3} = 0.0013$ W/K, for $(kt)_{\mathrm{eff}} = 0.0288$ W/K. The copper carries 95 % of the in-plane heat. A board with four such planes doubles the sheet conductance to 0.0562 W/K. These are small numbers: a 1 mm aluminium skin has $kt = 0.154$ W/K, more than five times the two-plane board. The comparison matters when a designer hopes that a board will spread the heat of a hot component to its mounting points.

Honeycomb sandwich panels, common on larger spacecraft, conduct in plane mainly through their face sheets, so the same sheet-conductance rule applies to the two skins; through the thickness the core's thin foil walls give a low conductance that depends on core density and is taken from the core manufacturer's data or from [HB31-P4]. EOSAT-1's panels are thin aluminium walls carrying PCBs and cells; no honeycomb is assumed.

### 5.1.3 Spreading in a board: a worked calculation

An avionics board generates heat over its whole area and loses it at four corner standoffs. The board's own conductance from its mean temperature to the standoffs is a spreading conductance that no simple bar formula gives. It can be computed with a two-dimensional finite-difference model: divide the board into a grid of square cells, give each cell its share of the dissipation, connect neighbouring cells by $G = kt$ (a square cell between opposite edges), hold the corner patches at the sink temperature and solve the linear system. The resulting conductance scales exactly with $kt$, so one solution per geometry serves every copper weight.

For a PC/104 board (90.2 × 95.9 mm) with 6 mm square pads at the corners, `analysis/ch05_conductance.py` gives $G/kt = 4.57$, 4.71 and 4.79 on grids of 121, 181 and 241 points per side. The convergence is first order in the cell size because the pad corners are singular points of the temperature field, so Richardson extrapolation with $p = 1$ gives the grid-independent value $G/kt = 5.01$; the 181/241 pair extrapolates to the same 5.01. As a bound, a board cooled along two whole edges instead of at four points would have $G = 12\,kt\,W/L$ for uniform generation, 0.367 W/K for the two-plane board; corner cooling must give less, and it does: 0.144 W/K. Section 5.5 uses this number to test the OBC's configured conductance.

---

## 5.2 Radiating fins and panels

### 5.2.1 Fin equation and efficiency

A body panel of a CubeSat is fastened to the frame along its edges and radiates from its outer face. Heat absorbed on the panel, or conducted into it from the frame, must travel through the panel's plane while the panel radiates to space. This is the radiating fin, and its analysis decides whether a panel can be represented by one temperature.

Take a strip of panel of unit length along the rail, extending a distance $L$ from the rail at $x = 0$ to the panel centre line at $x = L$, where symmetry makes the gradient zero. An energy balance on a slice $dx$ with sheet conductance $kt$, outer-face emittance $\varepsilon$ and absorbed flux $q_a$ per unit area gives

$$kt\,\frac{d^2T}{dx^2} = \varepsilon\sigma T^4 - q_a$$

with $T(0) = T_b$ at the rail and $dT/dx = 0$ at $x = L$. The equation is nonlinear in $T$. Linearising the emission about the rail temperature, $\varepsilon\sigma T^4 \approx \varepsilon\sigma T_b^4 + h_r(T - T_b)$ with $h_r = 4\varepsilon\sigma T_b^3$, turns it into the classical fin equation $\theta'' = m^2\theta - m^2\theta_\infty$ with

$$m^2 = \frac{4\varepsilon\sigma T_b^3}{kt}$$

and $\theta_\infty = (q_a - \varepsilon\sigma T_b^4)/h_r$. With no absorbed flux, the heat a fin rejects compared with what it would reject if the whole fin were at the rail temperature is the fin efficiency, which in the linearised form is

$$\eta = \frac{\tanh(mL)}{mL}$$

Radiating fins are often characterised by the dimensionless parameter $N_c = \varepsilon\sigma T_b^3 L^2/(kt)$, which is $(mL)^2/4$. A fin with $N_c \ll 1$ is nearly isothermal; $N_c$ around 1 means the tip runs well below the base. With absorbed flux the same solution gives the centre-line temperature rise

$$T(L) - T_b = \theta_\infty\left(1 - \frac{1}{\cosh(mL)}\right)$$

*[Source: fin analysis as treated in ECSS-E-HB-31-01 Part 4 [HB31-P4] and Part 9 [HB31-P9]; derivation repeated in Appendix B.]*

The linearisation is a source of error when the fin's temperature range is large, because emission goes as $T^4$. The check is to solve the nonlinear equation numerically. `analysis/ch05_fin_panel.py` does so with SciPy's boundary-value solver and compares both forms over a wide range of $N_c$ (Figure 5.2). For $N_c$ below about 0.1 the two agree within 0.005 in $\eta$; at $N_c = 0.5$ the linearised form under-predicts the efficiency by 0.035.

![Figure 5.2](figures/out/fig_S2_05_2_fin.png)

**Figure 5.2** — Fin efficiency of a radiating panel against the radiating-fin parameter $N_c$, from the nonlinear fin equation solved numerically and from the linearised closed form, with EOSAT-1's +X panel marked for a 1 mm aluminium skin and for a PCB-only panel. Rail temperature +10 °C, outer emittance 0.869.

*[Source: `analysis/ch05_fin_panel.py`; figure `figures/scripts/fig_S2_05_2_fin.py`.]*

### 5.2.2 When is a panel isothermal?

The network of Chapter 6 gives each body face one node. The fin analysis tests that choice, and there are two separate questions. The first is whether the face's mean temperature, the quantity the node represents, is predicted correctly; the second is whether the spread of temperature across the face is small enough that a sensor or a component at one point sees the node temperature. A face can pass the first and fail the second.

**Worked example 5.3 — Is the EOSAT-1 +X panel one node?**

*Inputs.* The +X face is 366 × 226 mm (`tcs.yaml` surface area 0.0827 m²), covered 73 % by cells (α 0.91, ε 0.85) and 27 % by Z-93 white (α 0.17, ε 0.92), giving area-weighted α = 0.710 and ε = 0.869 (Chapter 3). The panel is fastened along its two 366 mm edges, so heat crosses the 226 mm width and $L = 113$ mm from each rail. In-plane conduction is carried by an aluminium skin assumed to be 1.0 mm thick ($kt = 0.154$ W/K): the configuration gives the panel's areal mass (about 5 kg/m², `tcs.yaml` node note) but not its build-up, so the thickness is an assumption, and a PCB-only panel ($kt = 0.0288$ W/K) is run for contrast. Rail temperature +10 °C, the orbit-average structure temperature of the nominal case in Chapter 6. Absorbed flux at normal sun with the cells loaded: α S minus the electrical extraction $K$ of the cell area (292 W/m² of cell × 0.726 cell fraction, `eps.yaml`), plus Earth IR through the side view factor 0.2647 (Chapter 4), totals 810 W/m². In eclipse only the Earth IR remains, 54.5 W/m².

*Method.* Solve the nonlinear fin equation for each case; check against the linearised closed form.

*Results.* For the 1 mm skin, $N_c = 0.0925$, $mL = 0.608$ and the fin efficiency is 0.897 (linearised 0.893). At normal sun the panel centre line runs 17.5 K above the rail (linearised 17.7 K), and the mean of the panel 11.7 K above it. In eclipse the centre runs 9.4 K below the rail (linearised 9.4 K). For a PCB-only panel the same cases give $N_c = 0.496$, η = 0.665 and centre-to-rail differences of +52.5 K in sun and −33.9 K in eclipse.

*Sanity check.* The two solution routes agree within 0.2 K for the aluminium panel, where the linearisation is good, and differ by up to 7 K for the PCB panel, where the temperature range is wide: the expected pattern. The sign of each difference is as it must be: absorbing more than it emits in sunlight, the panel is warmer at its centre; in eclipse, emitting with nothing absorbed, it is colder.

*Verdict.* With a 1 mm skin the face is a reasonable single node for its energy balance: the conduction from the rails is efficient (η ≈ 0.9) and the lumped conductance that represents the panel's own spreading can be computed (Section 5.5). It is a poor single point for measurement. A thermistor bonded near a rail and one at the panel centre would differ by up to 17.5 K at peak sun, more than the 10 K prediction uncertainty that ECSS applies before correlation (Chapter 1). The panel node's temperature should be read as a mean, its sensor placed and documented accordingly, and the correlation in Chapter 14 told where the sensor is. A panel without a metal skin should be split into several nodes.

*[Source: `analysis/ch05_fin_panel.py`, `analysis/NUMBERS_ch05.md` entries F1–F8.]*

---

## 5.3 Interfaces

### 5.3.1 Contact conductance: pressure, flatness, materials

Two machined metal surfaces pressed together touch only at the peaks of their roughness, over a small fraction of the nominal area. In vacuum there is no gas in the gaps to conduct, so heat must funnel through those micro-contacts. The result is a contact conductance per unit area, $h_c$ in W/(m²·K), that rises with contact pressure (more peaks deform and touch), falls with surface roughness and flatness error, rises with the conductivity and falls with the hardness of the materials (softer metals flatten into more contact). The contact conductance of a joint is

$$G_c = h_c\,A_c$$

where $A_c$ is the area actually under pressure, which for a bolted joint is an annulus around each fastener whose size depends on the stiffness of the parts. [SOA-2026 §7.2.3] states the relation $G_c = h_c A_c$ and notes that bolted-joint conductance depends on the screw size, torque and surface finish; ECSS-E-HB-31-01 Part 4 [HB31-P4] gives the theory and data in more depth.

The practical consequence for the analyst is that a contact coefficient taken from a handbook is uncertain by a factor of two or more for a particular joint, because pressure distribution and finish are rarely known at design time. For that reason small-spacecraft practice estimates a whole joint by the fastener rather than by $h_c$ and area.

### 5.3.2 Bolted joints and fillers

The NASA small-spacecraft state-of-the-art report tabulates the conductance per fastener of bolted joints for screw sizes from 2-56 to 1/4-28, for two cases: small stiff surfaces, where the clamping pressure spreads evenly, and large thin surfaces, where the parts deflect and contact is confined near the screw [SOA-2026 Table 7-6; Table 7-3 of the 2022 edition, with the same values]. For the 4-40 screw, the closest unified size to the M3 screws used on CubeSats, the table gives 0.26 W/K per fastener for small stiff surfaces and 0.132 W/K for large thin ones; for the smaller 2-56 it gives 0.21 and 0.105 W/K. These values sit inside the 0.1–0.5 W/K range that the EOSAT-1 design note quotes for bolted CubeSat joints (`docs/plan_2026-11/THERMAL_MODEL.md` §4), which is the first time that range has an open source behind it in this series. The table describes metal parts bolted to metal parts. Section 5.6 shows that a printed circuit board clamped between spacers conducts far less than the table suggests, and that the difference decides the temperature of EOSAT-1's avionics stack.

*[Source: SOA-2026 §7.2.3, Table 7-6, read 15 December 2026; the 2022 edition carried the same values in §7.2.4, Table 7-3.]*

A gap filler replaces the micro-contacts with a continuous soft layer and changes the joint completely. The same report describes two common classes: thick gap pads of roughly 1 to 5 mm with conductivity around 6 W/(m·K), and thin pads of roughly 0.13 to 0.5 mm with conductivity around 5 W/(m·K) [SOA-2026 §7.2.4; §7.2.5 of the 2022 edition]. The bulk conductance per unit area of a filler is $h = k/t$. A thin pad (5 W/(m·K), 0.25 mm) gives $h$ = 20 000 W/(m²·K), so a 30 × 30 mm pad has a bulk conductance of 18 W/K; a thick pad (6 W/(m·K), 2 mm) gives 3000 W/(m²·K) and 2.7 W/K over the same area. These bulk values neglect the contact resistance at the pad's two faces and assume the pad is compressed over its full area, so they are upper bounds; even so they are one to two orders of magnitude above a bare screw's 0.26 W/K. The 2026 report also tabulates recommended conductances per unit area for named products, which include the contact resistances; on the same 30 × 30 mm pad they give 1.0 to 4.9 W/K (Table 5.5 in Section 5.6.3), a factor of four to seventeen below the thin pad's bulk value and the better figure to design with. A filler under a high-dissipation unit is often the cheapest thermal change available late in a design. It also brings outgassing, creep and rework questions that the materials engineer must answer (Chapter 3 treats outgassing limits).

### 5.3.3 Isolating mounts

The same rules work in reverse when a unit must be kept apart from the structure, as a cooled detector, a propellant line or a battery may need to be. Isolation comes from long, thin, low-conductivity load paths: titanium standoffs, glass-epoxy washers and spacers, and occasionally polyimide. The design rule is that the isolating element must be the weakest link of the series chain; a titanium standoff whose conductance is far below that of the screws at either end sets the path conductance almost by itself.

For a hollow standoff of outer diameter $D_o$, bore $D_i$ and length $L$,

$$G = \frac{k\,\pi\,(D_o^2 - D_i^2)}{4L}$$

A 15 mm titanium standoff of 5.0 mm outer diameter and 3.2 mm bore (11.59 mm² of section) conducts 0.00569 W/K; with a 4-40-class joint of 0.26 W/K at each end, the path is 0.00545 W/K, within 4 % of the standoff alone. The same standoff in aluminium conducts 0.119 W/K and its path 0.0622 W/K, 11.4 times the titanium path; in aluminium the joints, which were negligible, now take half the path's resistance.

Radiation can short-circuit a conductive isolation. A unit sitting 15 mm from a wall at room temperature exchanges about $4\sigma\varepsilon_{\mathrm{eff}} A T^3$ with it: for a 0.01 m² face with an effective emittance of 0.5 that is 0.0286 W/K, five times one titanium standoff. Isolating mounts therefore go with low-emittance finishes on the facing surfaces, and the back of EOSAT-1's imager radiator carries a low-emittance finish (vapour-deposited aluminium, 0.003 m² effective coupling in `tcs.yaml`).

---

## 5.4 Capacitance and time constants

A node's thermal capacitance is $C = \sum m_i c_{p,i}$ in J/K. For EOSAT-1 the configuration builds every capacitance from a mass and a specific heat: 896 J/(kg·K) for aluminium 6061 and 900 J/(kg·K) for units and the Li-ion battery, with explicit values for the battery (540 J/K, including its bracket), the propulsion module (1830 J/K, of which 800 J/K is 0.4 kg of propellant at 2000 J/(kg·K)) and the catalyst bed (50 J/K) (`tcs.yaml network.nodes`). The structure node is the largest at 2867 J/K; the body without the wings totals 9013 J/K (Chapter 6).

If a node is coupled to its surroundings by conductances $G_{ij}$, internal radiative couplings $R_{ij}$ (as $(\varepsilon A)_{\mathrm{eff}}$ in m²) and an external surface of $\varepsilon A$, and its neighbours are held fixed, a small departure from equilibrium decays as $e^{-t/\tau}$ with

$$\tau = \frac{C}{\sum_j G_{ij} + 4\sigma T^3\left(\sum_j R_{ij} + \varepsilon A\right)}$$

the radiative terms being the linearised conductances of Chapter 4. The time constant answers practical questions. How fast does a unit cool when its power is switched off? About 63 % of the way to its new equilibrium in one $\tau$, 95 % in three. How long does a heater take to bring it back? The same. How long does a thermal-vacuum plateau take to stabilise? Several $\tau$ of the slowest node (Chapter 13). Does a node follow the orbit's 94.5 min cycle or average over it? It follows if $\tau$ is much shorter than the orbit and averages if it is longer.

**Worked example 5.4 — EOSAT-1 node time constants.**

*Inputs.* Node capacitances, conductors and radiative couplings from `tcs.yaml network`; external $\varepsilon A$ from the surfaces; reference temperature 288.15 K.

*Method.* Evaluate the formula above for each node with `Model.taus` in `analysis/ch06_network.py`.

*Results.* Figure 5.3. The panels respond in one to three minutes: −Z panel 81 s, +Y 110 s, −Y 131 s, +Z 142 s, −X 161 s, +X 184 s. The structure and the units sit at five to fourteen minutes: structure 314 s, transponder 338 s, OBC 481 s, imager 651 s, wings 703 s, AOCS 810 s. The slow nodes are the catalyst bed (1199 s), the battery (1800 s) and the propulsion module (2467 s).

*Sanity check.* Two values are checked by hand. The battery has no radiative coupling in the configuration, so $\tau = 540/(0.25 + 0.05) = 1800$ s exactly. The OBC has 0.6 W/K of conduction and $(\varepsilon A)_{\mathrm{eff}} = 0.01$ m² to the structure, whose linearised conductance at 288 K is 0.0543 W/K, so $\tau = 315/0.654 = 481$ s. Both match the script and the pass-0 baseline (NUMBERS H5).

*Reading the result.* The panels follow the orbit: in the nominal case of Chapter 6, the five faces that see the Sun swing by 13 to 32 K over an orbit, while the −Z radiator, tied to the 990 J/K imager by 1.5 W/K, swings by only 3 K. The battery's 30 min time constant spans most of the 33–35 min eclipse, so it neither follows nor averages the orbit, and its thermostat cycles slowly. The structure's time constant of 314 s is a property of the node alone, with its neighbours held fixed; the time constant of the whole body as one radiating mass, which governs how fast the entire spacecraft drifts after a mode change, is much longer, about 2¼ h (8101 s), and is the slowest eigenvalue of the network in Chapter 6.

![Figure 5.3](figures/out/fig_S2_05_3_tau.png)

**Figure 5.3** — Time constants of the EOSAT-1 network nodes at 288 K, each with its neighbours held fixed. Nodes with an external surface in green. The dashed line marks one orbit period.

*[Source: `analysis/ch06_stiffness.py` (time constants from `ch06_network.Model.taus`); figure `figures/scripts/fig_S2_05_3_tau.py`.]*

---

## 5.5 EOSAT-1's conductances, joint by joint

The EOSAT-1 network has 18 conductors and 7 internal radiative couplings (`tcs.yaml network`), drawn in Figure 5.1. The design note states that they began as engineering estimates for bolted joints and were then adjusted until the simulator reproduced a set of design-intent temperatures (`THERMAL_MODEL.md` §5). A calibrated model of that kind can reproduce its targets with conductances no hardware could have. This section asks, for each important conductor, what hardware would give the configured value. The reasoning is recorded as extension X6 [EXTENSION X6], whose basis this chapter supplies; no configured value changes.

![Figure 5.1](figures/out/fig_S2_05_1_network_graph.png)

**Figure 5.1** — The EOSAT-1 conduction network (`tcs.yaml`), edge width proportional to conductance, labels in W/K. Orange edges are isolating or hinge conductors below 0.2 W/K; dashed grey edges are internal radiative couplings to the structure.

*[Source: `sim/configs/eosat1/subsystems/tcs.yaml network:`; figure `figures/scripts/fig_S2_05_1_network_graph.py`.]*

### 5.5.1 Body panels

**Worked example 5.1 — Panel conductance budget.**

*Inputs.* Configured panel-to-structure conductances: ±X 1.5 W/K, ±Y 1.0 W/K, +Z 0.6 W/K (`tcs.yaml`). Face sizes 366 × 226, 366 × 100 and 226 × 100 mm. Per-fastener conductance of a 4-40-class screw, 0.26 W/K (small stiff surfaces) and 0.132 W/K (large thin surfaces) [SOA-2026 Table 7-6]. Panel spreading from WE5.3.

*Method.* First, count the fasteners that give the configured value if the joints were the only resistance, and convert the count to a pitch around the panel's perimeter. Second, put the panel's own in-plane conduction in series with the joints for the ±X face and see what the combination gives.

*Results (joints only).* Table 5.2.

**Table 5.2** — Fastener counts that reproduce the configured panel conductances, and the resulting pitch around the panel perimeter.

| Panel | $G$ configured (W/K) | Stiff (0.26 W/K): count, pitch | Thin (0.132 W/K): count, pitch |
|---|---|---|---|
| ±X (366 × 226 mm, perimeter 1184 mm) | 1.5 | 6 (5.77), 197 mm | 12 (11.36), 99 mm |
| ±Y (366 × 100 mm, perimeter 932 mm) | 1.0 | 4 (3.85), 233 mm | 8 (7.58), 117 mm |
| +Z (226 × 100 mm, perimeter 652 mm) | 0.6 | 3 (2.31), 217 mm | 5 (4.55), 130 mm |

*[Source: `analysis/ch05_conductance.py` WE5_1.]*

*Results (with the panel's own conduction).* For uniform heating of a fin strip, the mean temperature sits $q L^2/(3kt)$ above the rail, so the panel's own path from its mean temperature to one rail is a lumped conductance $3\,kt\,W/L$. For the ±X panel with a 1 mm skin ($kt$ = 0.154 W/K), two 366 mm rails and $L$ = 113 mm, the two rails together give 3.00 W/K. In series with twelve thin-surface joints (1.58 W/K) the panel-to-structure conductance is 1.04 W/K, below the configured 1.5 W/K. To reach 1.5 W/K with those joints the skin would need $kt$ = 1.46 W/K, about 9.4 mm of aluminium, which the panel's areal mass rules out. With twelve joints of the stiff-surface value (3.12 W/K) the series combination is 1.53 W/K, matching the configuration.

*Sanity check.* The pitches of Table 5.2 (about 100 to 230 mm) are typical of screw spacing on CubeSat panels, so the joint counts are plausible. The series calculation is checked by its limits: an infinitely conductive skin returns the joint value, and infinitely many joints return the skin value.

*Verdict.* The configured ±X value of 1.5 W/K is consistent with a 1 mm aluminium skin fastened by twelve M3 screws at about 100 mm pitch, provided the joints achieve the stiff-surface conductance of 0.26 W/K each, which calls for flat, well-torqued interfaces. If the joints behave like the thin-surface case, the realistic value is nearer 1.0 W/K. The ±X panels carry the largest solar loads, so this is the uncertainty the correlation of Chapter 14 should target first; it is also listed as a parameter in the Monte Carlo of Chapter 11. The ±Y and +Z values follow the same reading with fewer screws.

### 5.5.2 The imager island

**Worked example 5.2 — Isolating the imager and its radiator.**

*Inputs.* The −Z panel is the imager's radiator. It is joined to the imager by 1.5 W/K and isolated from the frame by 0.04 W/K, and the imager is isolated from the frame by 0.02 W/K (`tcs.yaml`, with the configuration's own note that these are titanium or G-10 mounts). Titanium standoffs of 5.0 mm outer diameter and 3.2 mm bore; G-10 washers of 8.0 mm outer diameter, 3.2 mm bore and 2.0 mm thickness, conducting through their thickness; 0.26 W/K screw joints at each end of each path. The standoff and washer dimensions are assumed, typical of M3 hardware.

*Method.* Series conductance of each path; count of paths to reach the configured value.

*Results.* One 15 mm titanium standoff path conducts 0.00545 W/K, so 0.04 W/K needs 7.3 such standoffs; eight give 0.0436 W/K, and four give 0.0218 W/K. Keeping four standoffs, a length of 7.9 mm gives 0.04 W/K exactly. One G-10 washer path conducts 0.0115 W/K (washer section 42.2 mm², washer alone 0.0126 W/K), so two washers give 0.023 W/K against the configured 0.02 W/K.

*Sanity check.* Each path is dominated by its isolating element (the joints change it by less than 9 %), so the result is insensitive to the joint values, which are the least certain input. Replacing the four titanium standoffs with aluminium ones would give 0.249 W/K, more than six times the configured island conductance: the island depends on the material choice.

*Consequence.* The two isolating conductances together (0.06 W/K plus the radiative 0.003 m²) are what let the imager run at its own temperature, set by its radiator and its own dissipation, while the bus runs 15 K warmer when the cooler is on. Chapter 8 computes the imager's temperatures in each mode from this island and shows the price: in the cold-season load shed the isolated imager also loses the bus's warmth.

### 5.5.3 Battery and avionics

**Battery.** The configured battery couplings are 0.25 W/K to the +Y wall and 0.05 W/K to the frame (`tcs.yaml`). Four aluminium standoffs of 10 mm length with the section above conduct 0.179 W/K each; each path with its two joints conducts 0.0753 W/K; four paths give 0.301 W/K, matching the configured total of 0.30 W/K. The battery's conductance is therefore what four ordinary aluminium standoffs provide; the split between wall and frame in the configuration represents where the standoffs land. Chapter 7 adds the battery's radiation, which the configuration leaves out.

The 0.26 W/K joint in that reading is the handbook value for metal bolted to metal, and it holds if the pack's metal frame sits on metal standoffs. A pack whose cells or board sit on spacers may be coupled much more weakly: the correlated model of one flown 3U CubeSat ended with 0.03 W/K between its battery board and cells and 0.02 W/K for other joints that were not plate to plate [MASON-MINXSS; to be confirmed against the paper]. The direction of the error matters more than its size here. At a fifth of the configured coupling, 0.06 W/K, the steady heater power to hold +5 °C against the −11.6 °C sink of Chapter 9 falls from 4.97 W to 0.06 × 16.6 = 1.0 W, which eases findings S2-DR-06 and S2-DR-09, and each watt the battery dissipates raises it 16.7 K above its sink where the configured coupling gives 3.3 K, which works against the +45 °C charge limit in the hot case. The battery joint is therefore a correlation target in both directions (Chapter 14).

**OBC stack.** The OBC node is a 0.35 kg avionics stack conducting 0.6 W/K to the frame. A single PC/104 board with two 1 oz planes has the spreading conductance of Section 5.1.3, 0.144 W/K; with its four corner joints at the handbook value (4 × 0.26 = 1.04 W/K together) in series, one board conducts 0.127 W/K to its standoffs. The configured 0.6 W/K therefore corresponds to 4.7 such boards in parallel, each with its own corner joints to the frame, or to 2.7 boards with four copper planes (0.222 W/K each). A single board could not reach 0.6 W/K through corner standoffs alone. The reading does not close on the node's own mass. S1 takes a populated PC/104 board as 0.100 kg (S1 WE 6.1), so 4.7 boards weigh 0.47 kg, and the 0.35 kg node holds three and a half boards, which conduct 0.443 W/K on the same assumptions. The 0.127 W/K also assumes that a board on spacers reaches the handbook joint value and that every board has its own path to the frame. Section 5.6 tests both, against published measurements and against the way a stack is built, and records the result as design-review finding S2-DR-20. The configured value is not changed. If the dissipation is concentrated on one board, the node's single temperature hides that board's rise above the stack, a limitation Chapter 12 returns to.

**OBC self-heating.** The OBC dissipates 3 W of the 6 W OBC line (`tcs.yaml` dissipation map). Its rise above the structure is $P/(G + G_{\mathrm{rad}}) = 3/(0.6 + 0.0543) = 4.59$ K, which the simulator reproduces (4.5–4.6 K, `OBC_THERMAL_ANALYSIS.md` §8.1). A gap filler under the stack that doubled the conduction to 1.2 W/K would halve the rise to 2.39 K. With the configured value the rise is small and no filler is needed. Table 5.3 in Section 5.6 repeats the calculation for the other readings of the stack, where the rise lies between 6 K and 36 K.

### 5.5.4 What the joint-by-joint reading tells the reviewer

Each configured conductance now has a hardware reading that a reviewer can inspect: screw counts and pitches for the panels, standoff materials and counts for the island, standoffs for the battery, board count and copper weight for the OBC. The ±X panel and OBC readings carry conditions. The panel value needs stiff-surface joints. The OBC value needs handbook joints at every spacer, a separate path to the frame for each board and more boards than the node's mass holds, and Section 5.6 finds that a stack on rods meets none of these. Conditions of this kind become requirements on the mechanical design (flatness and torque for the panels; a mounting scheme, board count and copper weight for the stack) or, if the mechanical design cannot meet them, inputs to a revised thermal prediction. That transfer from analysis to a mechanical requirement is the reason to do the decomposition at all. The remaining conductors (transponder 0.8, AOCS 1.0, propulsion module 0.4 and 0.3, catalyst bed 0.0417, wing hinges 0.05 W/K) can be read the same way and are left as problems.

## 5.6 Thermal interface classes for a stack, and the 0.6 W/K gap

### 5.6.1 Configured, handbook and measured values of the stack joint

The 1.04 W/K behind the reading of Section 5.5.3 has a short chain of sources. The NASA table gives 0.26 W/K for a 4-40 screw joining small stiff metal surfaces [SOA-2026 Table 7-6]. This book takes an M3 screw as a 4-40, 3.0 mm against 2.84 mm, which is an assumption. A modelling guide for small satellites from the US Air Force Research Laboratory applies the same figure to a board on four standoffs, 4 × 0.26 = 1.04 W/K [AFRL-STMG Table 3.22; to be confirmed against the guide]. No link of the chain is a measurement of a board on spacers.

The published measurements of that joint found for this edition are far lower. A vacuum test of a two-board stack at TU Delft gave 0.04 W/K for the four spacers and the stack connector together, inside a range of 0.01 to 0.1 W/K. The thesis adopts 0.05 W/K in its model, 0.0125 W/K per spacer, and reports no visible effect of the spacer torque [PATADIA-TUD]. The thermal model of the MinXSS-1 CubeSat, correlated against its thermal balance test and against flight data, ended with 0.05 W/K from the motherboard to a structure panel and 0.011 W/K through a board-to-board connector. It kept 0.26 W/K only for the bolts that join one metal plate to another [MASON-MINXSS]. Both sets of values are to be confirmed against the primary documents. On them, a corner joint of a board on spacers conducts about a twentieth of the handbook figure.

The other assumption is the arrangement. The reading of Section 5.5.3 gives every board its own four joints to the frame. That describes boards in card guides, or a stack in which each board has a tie to a wall. In a stack on four rods with loose spacers, the arrangement most CubeSat structures use (S1 §12.5.2), the heat of a board leaves through the spacers above and below it and crosses every spacer and every contact between that board and an end member. The boards are in series along the rods. `analysis/ch05_conductance.py` solves that ladder for four boards sharing 3 W, each with its spreading conductance of 0.144 W/K and its share of the node's radiative coupling. The spacer is an aluminium tube of the 5.0/3.2 mm section used above, 13.64 mm long, which conducts 0.131 W/K [ASSUMPTION: spacer section], in series with one contact at each level.

**Table 5.3** — Readings of the OBC stack's conductance to the frame, and the rise of the stack above the structure at 3 W with the configured radiative coupling of 0.0543 W/K. For the series readings the rise is the mean over the four boards, with the hottest board in brackets.

| Reading | Arrangement it assumes | Conduction (W/K) | Rise at 3 W (K) |
|---|---|---|---|
| Configured (`tcs.yaml`) | not stated | 0.600 | 4.59 |
| Handbook joints, 4.7 boards in parallel | every board with its own path; 0.47 kg of boards | 0.600 | 4.59 |
| Handbook joints, 3.5 boards in parallel | every board with its own path; the node's 0.35 kg | 0.443 | 6.03 |
| Measured board path of 0.05 W/K, 3.5 boards in parallel | every board with its own path | 0.130 | 16.3 |
| Handbook contacts, four boards in series | rod stack tied to the structure at both ends | 0.284 | 8.9 (9.7) |
| Handbook contacts, four boards in series | rod stack tied at one end | 0.143 | 15.2 (18.5) |
| Measured contacts of 0.0125 W/K per spacer, four boards in series | rod stack tied at both ends | 0.072 | 23.8 (27.3) |
| Measured contacts, four boards in series | rod stack tied at one end | 0.029 | 36.1 (44.1) |

*[Source: `analysis/ch05_conductance.py`, section WE5.2d; board mass from S1 WE 6.1; measured values from PATADIA-TUD and MASON-MINXSS as read on 15 December 2026. Checks: with rigid levels the ladder returns four boards in parallel on their spreading conductance, and one board with one level returns the series formula.]*

Only the configured value and the reading that needs 0.47 kg of boards give the 4.59 K the simulator reproduces. With measured joints, 0.6 W/K would need sixteen boards. As a first-order estimate, a rise of 16.3 K in place of 4.59 K would lift the OBC's hot-case maximum of Table 11.1 from +40.0 °C to about +52 °C before the 10 K uncertainty is added, against a rating of +65 °C. In the series readings the conduction falls towards the radiative coupling, and the answer then depends on what the boards see, which the one-node model cannot say.

This is recorded as design-review finding **S2-DR-20**: *the configured OBC-to-structure conductance of 0.6 W/K assumes handbook joint values for boards on spacers, a separate path to the frame for every board, and more boards than the node's 0.35 kg holds. With the node's mass and handbook joints the reading gives 0.443 W/K; with the measured board path of 0.05 W/K it gives 0.130 W/K and a rise of 16.3 K against 4.59 K; read in series along the rods it gives 0.03 to 0.28 W/K. Options: (a) measure the stack joint of the flight design once in vacuum and correlate the conductor to it (Chapter 14); (b) give the dissipating board its own path to a wall by a bracket or strap, class T1 below; (c) keep 0.6 W/K as a requirement on the mechanical design and have the stack design show how it is met; (d) until a measurement exists, carry 0.03 to 0.6 W/K as the conductor's range in the hot-case margins of Chapter 11. Recommended: (a), with (d) meanwhile.* The configuration keeps 0.6 W/K. By a ruling of 15 December 2026 the series design tools keep that value for EOSAT-1 and give a new design the measured range by default, with a warning.

### 5.6.2 Interface classes T0 to T4

A project that assembles bought boards needs a quicker check than a new network model for each configuration. One way is to sort every unit by the path its heat takes and to give each path a capacity in watts. The classes of Table 5.4 come from the GenCube study of a vendor-independent CubeSat line. Their capacities are estimates: arithmetic on the measured joint values above and on one analysed 3U case, with the structure at +35 °C in the hot case and a board limit of +60 °C less 5 K of margin, so an allowed rise of 20 K. None has been measured on flight hardware. Each is to be replaced by a measured value before it is used to clear a design.

**Table 5.4** — Thermal interface classes. Every capacity is an estimate to be measured.

| Class | Unit and path | Capacity (estimate) | Basis of the estimate | Measurement that confirms it |
|---|---|---|---|---|
| T0 | Board in a stack; rods, spacers and radiation only | About 1 W orbit-average per board; no single part above 0.5 W without a spreading check | (0.05 + 0.025) W/K × 20 K = 1.5 W, divided by 1.5; about 15 K/W from a part at the board centre to the corners | Conductance of one stack joint as built, in vacuum |
| T1 | Board or small unit with one bracket or strap to a panel | About 4 W continuous with a bracket; about 2 W with a small graphite strap | Bracket with a pad at each end 0.14 W/K, with the stack path 0.21 W/K, × 20 K | Conductance of one bracket with its pads, in vacuum |
| T2 | Unit bolted to a radiating face through an interface material | About 4 W continuous per 1U of face at 40 °C; bursts limited by heat capacity | 0.01 m² × 0.85 × σT⁴ = 4.6 W, less about 0.6 W of absorbed Earth infrared, face out of the Sun | Thermal balance test of the face |
| T3 | Battery with heater | Heater power at least the loss conductance times the temperature difference to the cold sink, divided by 0.7 | GEVS duty rule; about 2 W for a small pack at 0.07 W/K | Heater duty in the cold balance case |
| T4 | Everything else | None | n/a | Full analysis and thermal balance test |

*[Source: GenCube research notes of 15 December 2026 (synthesis, not measurement); GEVS for the duty rule; σT⁴ at 313.15 K = 545 W/m².]*

### 5.6.3 EOSAT-1 by class

The OBC stack is class T0. Its 3 W is 0.86 W per board if it is spread evenly over three and a half boards, inside the 1 W estimate, and three times the estimate if it sits on one board, which is how an onboard computer usually dissipates. Table 5.3 says the same in kelvin. The transponder, at 1.5 W in receive and about 9.4 W of heat while transmitting, is T1 on its orbit average and T2 during a pass, where its heat capacity carries the burst. The AOCS units at 9 W continuous are T2 and need more than two units of radiating face by the estimate. The battery is T3, and the rule reproduces Chapter 9: 0.30 W/K × 16.6 K / 0.7 = 7.1 W against the configured 8 W. The imager with its cooler and the thruster, which keeps about 41 W while firing, are T4 and have their own chapters. EOSAT-1's hot-case structure reaches +36.3 °C (Table 11.1), close to the +35 °C behind the capacities, so the estimates apply to it as well as they apply anywhere.

Measuring in vacuum the conductance of one stack joint of the flight design, with its spacer, plating, washers and torque as built, and that of one bracket with its pads, would turn the T0 and T1 capacities into data. Both are small development tests that Chapter 13 can place ahead of the thermal balance test. A second, buildable example built with GenCube is planned.

A unit in class T1 or T2 depends on its interface material. Table 5.5 gives the per-area conductances the 2026 report recommends, converted to SI, with the conductance of a 30 × 30 mm pad and the outgassing data found. A strap in a T1 path carries the efficiency factors of Section 8.2.

**Table 5.5** — Interface materials: recommended conductance per unit area, the conductance of a 30 × 30 mm pad, and outgassing where retrieved.

| Material | W/(in²·°C) | W/(cm²·K) | 30 × 30 mm pad (W/K) | TML / CVCM (%) |
|---|---|---|---|---|
| NuSil CV-2946 | 3.5 | 0.54 | 4.9 | not retrieved |
| NeoGraf eGraf HT-C3200 | 2.5 | 0.39 | 3.5 | not retrieved |
| NeoGraf eGraf HT-1210 | 2.0 | 0.31 | 2.8 | not retrieved |
| Carbice Space Pad | 1.94 | 0.30 | 2.7 | not retrieved |
| Laird T-PLI 220 | 1.5 | 0.23 | 2.1 | not retrieved |
| Henkel Gap Pad 300 | 1.25 | 0.19 | 1.7 | not retrieved |
| Therm-A-Gap 579 | 0.9 | 0.14 | 1.3 | 0.15 / 0.07 (G579) |
| Indium foil, 0.005 in | 0.9 | 0.14 | 1.3 | metal |
| Cho-Therm 1671 | 0.75 | 0.12 | 1.0 | 0.03–0.76 / 0.01–0.08 (ten test records) |

*[Source: SOA-2026 Table 7-7, read 15 December 2026; conversion 1 in² = 6.4516 cm²; outgassing from the maker's list of NASA test data, PARKER-OUTGAS, to be confirmed. The limits are TML 1.0 % and CVCM 0.1 % (Chapter 3).]*

---

## Summary

Conductance is $kA/L$ for a bar and $kt\,W/L$ for a sheet; series resistances add, parallel conductances add, and the weakest element of a chain sets its value. Printed circuit boards conduct in plane almost entirely through their copper (95 % for a two-plane board), and a board cooled at its corners has a spreading conductance of about five times its sheet conductance. A radiating panel is characterised by its fin parameter; EOSAT-1's +X panel with a 1 mm skin has a fin efficiency of 0.90 and can be one node for its energy balance, but its centre runs up to 17.5 K away from its rails, so sensor position matters. Bolted joints are best estimated per fastener (0.26 and 0.132 W/K for 4-40-class screws on stiff and thin parts), fillers raise a joint's conductance by one to two orders of magnitude, and titanium and glass-epoxy mounts isolate a unit by being the weakest link. Time constants $C/G_{\mathrm{total}}$ say which nodes follow the orbit and which average it. Most EOSAT-1 conductances have a plausible hardware reading, and the ±X panel joints carry a condition that becomes a mechanical requirement. The OBC stack's 0.6 W/K is the exception. With the node's mass and handbook joints the reading gives 0.443 W/K, with measured joints 0.130 W/K, and read in series along the rods less still, which is finding S2-DR-20. Interface classes T0 to T4 sort units by the path their heat takes and give each path a capacity in watts; the capacities are estimates until the stack joint and the bracket have been measured in vacuum.

---

## Problems

1. **Titanium standoff.** An M3 titanium (Ti-6Al-4V) standoff is 10 mm long with a 5.0 mm outer diameter and a 2.5 mm tapped core. Compute its conductance at 293 K, and the conductance of the path including a 0.26 W/K joint at each end.
2. **Copper planes.** A PC/104 board (90.2 × 95.9 mm, 1.6 mm thick) carries two planes of 2 oz copper (70 µm each). Compute its in-plane sheet conductance and its spreading conductance to four 6 mm corner pads, using $G/kt = 5.01$ from Section 5.1.3.
3. **Battery bracket.** Using the aluminium standoff path of Section 5.5.3 (0.0753 W/K per path), how many standoffs give at least 0.25 W/K? What conductance does that number give?
4. **Wing fin efficiency.** A deployed EOSAT-1 wing panel is 342 mm long from its hinge and radiates from both faces with ε = 0.85. Assuming its in-plane conduction is that of 1 mm of aluminium, compute its fin efficiency from the hinge at its cold extreme of −45 °C. What does the result say about heat conducted into the wing through the hinge?
5. **Filler under the OBC.** The OBC dissipates 3 W, conducts 0.6 W/K to the structure and has a linearised radiative coupling of 0.0543 W/K. Compute its self-heating rise, and the rise if a gap filler doubled the conduction.
6. **Iodine reservoir.** The iodine reservoir has $C$ = 200 J/K and a single conductor of 0.057 W/K to the propulsion module (`tcs.yaml`). Compute its time constant and the authority $P/G$ of its 20 W heater. With the module at +10 °C, how long does the heater take to bring the reservoir from +10 °C to the 80 °C arm threshold? What does this imply for planning a manoeuvre (Chapter 9, Chapter 15)?
7. **Three-path mount.** A unit is held by three paths to the frame: (a) a 15 mm titanium standoff (path conductance as in WE5.2), (b) a 2 mm G-10 washer (as in WE5.2), and (c) an aluminium 6061 bracket 30 mm wide, 2 mm thick and 40 mm long with a 0.26 W/K joint at each end. Compute each path's conductance and the total. Which path should be changed to isolate the unit, and by how much would the total fall if it were removed?
8. **Measured joints.** Replace the four corner joints of the two-plane board of Section 5.5.3 by the measured board path of 0.05 W/K (Section 5.6.1). Compute the conductance of one board to the frame, the number of such boards in parallel that 0.6 W/K would need, and the rise at 3 W of the three and a half boards the OBC node's mass allows, with the radiative coupling of 0.0543 W/K.

### Answers

1. 0.0108 W/K for the standoff (section 14.73 mm², $k$ = 7.37 W/(m·K)); 0.0100 W/K for the path.
2. $kt$ = 0.0562 W/K; spreading conductance 0.282 W/K.
3. 3.32 paths are needed, so four standoffs; four give 0.301 W/K.
4. $h_r$ (both faces) = 4.58 W/(m²·K), $m$ = 5.45 m⁻¹, $mL$ = 1.86, η = 0.51. Only about half the wing is effective as a radiator for heat entering at the hinge, and the 0.05 W/K hinge conductance limits that heat in any case: the wing's temperature is set by its own radiation balance, as the simulator's −49…+56 °C wing swing in the nominal case shows (Chapter 6).
5. 4.59 K; with the filler 2.39 K.
6. τ = 200/0.057 = 3509 s; authority 20/0.057 = 351 K; $t = -3509\ln(1 - 70/350.9) = 781$ s, about 13 min (the former catalyst bed needed 1178 s to 190 °C). An arc plan must start the warm-up at least 13 min before ignition, and longer if the module is cold, and switch the heater off at the end of the arc.
7. (a) 0.00545, (b) 0.0115, (c) 0.0833 W/K; total 0.100 W/K. The aluminium bracket carries 83 % of the heat; replacing it with an isolating element is the change that matters, and removing it would cut the total to 0.0169 W/K.
8. 0.0371 W/K per board; 16.2 boards; 0.130 W/K and 16.3 K, against 4.59 K for the configured value (finding S2-DR-20).

*[Source: answers computed by `analysis/ch05_conductance.py` and `analysis/ch05_fin_panel.py`; see `analysis/NUMBERS_ch05.md`.]*
