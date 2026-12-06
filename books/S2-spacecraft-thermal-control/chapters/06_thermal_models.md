# Chapter 6 — Thermal mathematical models

> **Recommended background.** Chapters 2 to 5: the environment loads, surface properties, radiative couplings and conductances that a model is built from. ECSS-E-ST-31C [ECSS-E-ST-31C] sets the requirements on thermal analysis; ECSS-E-ST-31-04C [ECSS-E-ST-31-04C] governs how models are exchanged; the SciPy documentation [SCIPY-IVP] describes the stiff integrators used here. This chapter's solver is the one Chapters 7, 8, 9, 11 and 12 use for their EOSAT-1 cases.

A thermal mathematical model (TMM) turns a spacecraft into a set of nodes, each with one temperature and one capacitance, joined by conductive and radiative couplings and driven by absorbed environmental heat and internal dissipation. Every design temperature in a thermal design review comes from such a model, and so does every heater duty, every test prediction and every flight limit derived from them. The model is also where most thermal errors are made: a sign, a unit, a coupling counted twice, a time step that makes the solution oscillate, a node too coarse to show the temperature that matters.

This chapter writes the node equations and their matrix form, solves the steady problem by Newton–Raphson and the transient by explicit and implicit schemes, and derives the explicit stability limit that catches out every new modeller. It then treats model checking: energy closure, convergence with node count on a benchmark with an exact answer, and comparison of two independent solvers. It describes how the work is done in industry, with geometric and thermal models and standard exchange formats. It ends by building the full 16-node EOSAT-1 network in the book's own solver and comparing it, node by node, with the open simulator.

## Learning outcomes

By the end of this chapter you will be able to:

1. Write the node equations of a lumped-parameter thermal network and the matrix form of the steady and transient problems.
2. Solve the steady state by Newton–Raphson and the transient by explicit and implicit schemes, stating the explicit stability limit and the stiffness ratio of a network.
3. Choose a node breakdown and check a model by energy conservation, limiting cases and refinement.
4. Describe industrial practice (geometric and thermal models, ECSS-E-ST-31-04C data exchange, model reports) and build the EOSAT-1 model in a script.
5. Reproduce the simulator's node temperatures with an independent solver and explain the residual differences.

---

## 6.1 From spacecraft to nodes

### 6.1.1 Node equation and assumptions

A node is a region of the spacecraft treated as isothermal: a panel, a unit, a board stack, a section of structure. Its energy balance (Figure 6.1) is

$$C_i\frac{dT_i}{dt} = Q_{\mathrm{ext},i} - \varepsilon_i A_i\sigma T_i^4 + \sum_j G_{ij}(T_j - T_i) + \sum_j R_{ij}\,\sigma\,(T_j^4 - T_i^4) + P_i$$

with $C_i$ the capacitance (J/K), $Q_{\mathrm{ext},i}$ the absorbed solar, albedo and Earth-infrared heat on the node's external surfaces (W), $\varepsilon_i A_i$ the emitting area of those surfaces to space (m²), $G_{ij}$ the conductances (W/K), $R_{ij}$ the radiative couplings expressed as $(\varepsilon A)_{\mathrm{eff}}$ in m² (Chapter 4), and $P_i$ the electrical dissipation and heater power (W). This is the equation that the EOSAT-1 simulator integrates (`tcs.yaml network:` header; `docs/plan_2026-11/THERMAL_MODEL.md` §1), and the one industrial thermal analysers integrate, with more nodes.

![Figure 6.1](figures/out/fig_S2_06_1_node.png)

**Figure 6.1** — One node of a lumped-parameter network and every term of its energy balance: absorbed sun and albedo, absorbed Earth infrared, emission to space, conduction, internal radiation, and dissipation.

*[Source: node equation as in `docs/plan_2026-11/THERMAL_MODEL.md` §1; figure `figures/scripts/fig_S2_06_1_node.py`.]*

The equation carries assumptions, each of which the analyst should be able to state. The node is isothermal, so any gradient inside it is invisible (Chapter 5 tested this for a panel). The radiative couplings are grey and diffuse and are computed once for a fixed geometry. The capacitance and conductances are constant over the temperature range, or evaluated at a representative temperature. Space is a sink at 0 K, a good approximation against the 2.7 K background. External heat is computed for the attitude and orbit position at each instant (Chapter 2). The equation conserves energy exactly if every coupling appears once with opposite signs at its two ends, a property that becomes the first model check in Section 6.4.

Gathered over all $n$ nodes, the network is a system of ordinary differential equations,

$$\mathbf{C}\,\dot{\mathbf{T}} = \mathbf{f}(\mathbf{T}, t) = \mathbf{q}(t) + \mathbf{P}(t) - \mathbf{E}\,\sigma\mathbf{T}^4 - \mathbf{L}_G\,\mathbf{T} - \sigma\,\mathbf{L}_R\,\mathbf{T}^4$$

where $\mathbf{C}$ and $\mathbf{E}$ are diagonal matrices of capacitance and emitting area, $\mathbf{T}^4$ is taken element by element, and $\mathbf{L}_G$, $\mathbf{L}_R$ are the Laplacian matrices of the conductive and radiative couplings: off-diagonal entries $-G_{ij}$ (or $-R_{ij}$), diagonal entries the row sums. The conduction part is linear; radiation makes the system nonlinear.

### 6.1.2 Node breakdown and what a node hides

Choosing nodes is a modelling decision with consequences. Too few, and the model averages away the temperature that a requirement constrains: a hot component on a board, a battery cell nearest a cold wall, the centre of a panel. Too many, and the model becomes expensive to build, check and correlate, and acquires parameters that no test can identify (Chapter 14). Practical rules follow from Chapter 5.

- A node should be smaller than the distance over which its own conduction produces a temperature difference comparable to the prediction uncertainty. The fin analysis of Chapter 5 gives that distance for a panel.
- Each unit with its own temperature requirement needs at least one node of its own, at the location the requirement refers to (case, baseplate or interface).
- Each temperature sensor should sit on a node, so the model predicts what the sensor reads.
- A node should not straddle a high-resistance interface. The two sides of a bolted joint or an isolating mount belong in different nodes, joined by the joint conductance.

EOSAT-1's network has 16 nodes plus the controlled focal-plane node: the structure, six body panels, two wings, the OBC stack, the battery, the transponder, the imager, the AOCS units, the propulsion module and the catalyst bed (Figure 5.1). It is coarse by industrial standards. Each published thermistor (`param_ids` 0x0400–0x0409) has its own node, the unit-level requirements in extension X1 each map to a node, and the high-resistance interfaces (the imager island, the battery standoffs, the hinges) separate nodes. It hides the temperature distribution inside every node: the hottest board of the OBC stack, the cell-to-cell spread of the battery, the centre-to-rail difference of each panel. Where a requirement depends on one of those, the model must be refined there, and Chapter 12 does so for the OBC.

---

## 6.2 Steady state

### 6.2.1 Newton–Raphson with radiative Jacobian

At steady state $\mathbf{f}(\mathbf{T}) = \mathbf{0}$. Newton–Raphson linearises $\mathbf{f}$ about the current estimate and solves for the correction:

$$\mathbf{J}(\mathbf{T}^{(k)})\,\Delta\mathbf{T} = -\mathbf{f}(\mathbf{T}^{(k)}), \qquad \mathbf{T}^{(k+1)} = \mathbf{T}^{(k)} + \Delta\mathbf{T}$$

The Jacobian $J_{ij} = \partial f_i/\partial T_j$ follows term by term from the node equation:

$$J_{ij} = G_{ij} + 4\sigma R_{ij}T_j^3 \quad (i \ne j)$$

$$J_{ii} = -\sum_j G_{ij} - 4\sigma T_i^3\left(\sum_j R_{ij} + \varepsilon_i A_i\right)$$

It is symmetric when the radiative terms are evaluated at a common temperature, and it is negative definite for any network connected to space, so Newton converges from almost any positive starting temperature. Convergence is quadratic once the estimate is close: the number of correct digits roughly doubles at each step. Problem 6.2 shows this on a two-node radiator, where the step size falls from 38.7 K to 10.4 K, 0.68 K, 0.0028 K and $5\times10^{-8}$ K in five iterations. For the 16-node EOSAT-1 network from a uniform 290 K start, `analysis/ch06_network.py` converges to $10^{-9}$ K in five iterations.

The diagonal term contains the linearised radiative conductances of Chapter 4, $4\sigma\varepsilon A T^3$. This is the same quantity that appears in every node time constant (Chapter 5) and, below, in the explicit stability limit. One matrix therefore answers three questions: how the steady solution responds to a change (sensitivity), how fast each node responds (time constants), and how large a time step an explicit scheme can take.

### 6.2.2 Single-node and two-node closed forms as checks

Closed-form solutions of reduced problems are the cheapest check on a model, and every thermal analyst keeps a few.

*One isothermal radiating node* with absorbed heat $Q$ and dissipation $P$ has the equilibrium

$$T_{\mathrm{eq}} = \left(\frac{Q + P}{\sigma\,\varepsilon A}\right)^{1/4}$$

and its sensitivity to dissipation is $dT/dP = T/(4(Q + P))$.

**Worked example 6.1 — EOSAT-1 as one node.**

*Inputs.* Body capacitance 9013 J/K (all nodes except the wings) and emitting area $\sum \varepsilon A$ = 0.2470 m² over 0.2838 m² of faces (`tcs.yaml`); orbit-average absorbed environmental heat with the cells' electrical extraction removed, at the hot and cold β of Chapter 2 and the environment sets of extension X4; internal dissipation 41.6, 23.7 and 7.7 W for the hot (imaging all orbit), nominal (cooler off) and cold-season load-shed cases (`OBC_THERMAL_ANALYSIS.md` §8.1).

*Method.* $T_{\mathrm{eq}}$ from the formula; the transient integrated over eight orbits for the swing (`analysis/00_baseline_check.py`, NUMBERS H4).

*Results.* Orbit-average equilibria of +23.7 °C (hot), +7.1 °C (nominal) and −11.2 °C (cold), with orbit swings of about ±5 K (hot +18.1 to +28.7 °C).

*Sanity check.* The 16-node simulator puts its structure node at +27.7, +9.9 and −11.4 °C in the same cases, 0 to 4 K above the single node, as expected: the warm units in the network radiate to the structure, and the single node represents the area-weighted radiating body. The slope $dT/dP$ = 0.8 K/W at nominal matches the "about 1 K per watt" the simulator shows between modes.

*[Source: NUMBERS.md H4; `analysis/00_baseline_check.py`.]*

*Two nodes in series*, a unit dissipating $P$ through a conductance $G$ to a radiator of emitting area $\varepsilon A$ with no environment, have the closed form

$$T_r = \left(\frac{P}{\sigma\varepsilon A}\right)^{1/4}, \qquad T_u = T_r + \frac{P}{G}$$

which checks the conduction and emission terms together. The simulator's unit tests use the same check (`sim/tests/test_simulator/test_thermal_network.py`, two-node radiator), and Problem 6.2 uses it to verify Newton's answer.

---

## 6.3 Transient solution

### 6.3.1 Explicit Euler and its stability limit

The simplest transient scheme advances each temperature with its current rate of change:

$$\mathbf{T}^{(k+1)} = \mathbf{T}^{(k)} + \Delta t\,\mathbf{C}^{-1}\mathbf{f}(\mathbf{T}^{(k)}, t_k)$$

It needs no matrix solution and is easy to code, and the EOSAT-1 simulator uses it (`thermal_network.py`). Its weakness is conditional stability. Linearise the network about a state: a small perturbation $\boldsymbol{\delta}$ obeys $\dot{\boldsymbol{\delta}} = \mathbf{A}\boldsymbol{\delta}$ with $\mathbf{A} = \mathbf{C}^{-1}\mathbf{J}$. Because $\mathbf{J}$ is symmetric and negative definite and $\mathbf{C}$ is positive diagonal, $\mathbf{A}$ has real negative eigenvalues $-\lambda_m$. One explicit step multiplies each eigencomponent by $(1 - \lambda_m\Delta t)$, and the scheme is stable only if every such factor has magnitude below one:

$$\Delta t < \frac{2}{\lambda_{\max}}$$

For a single node on a fixed sink, $\lambda = 1/\tau$ and the limit is $\Delta t < 2\tau$. At exactly the limit, the factor is −1: the solution flips sign each step without growing or decaying. Above it, the oscillation grows without bound. Below it but above $\tau$, the solution is stable but oscillates around the true decay, which is why practical codes use a fraction of the limit.

Computing eigenvalues at every step is expensive, so codes use a bound. The Gershgorin circle theorem guarantees that every eigenvalue of $\mathbf{A}$ lies within $\max_i \sum_j |J_{ij}|/C_i$ of the origin, so $\Delta t < 2/\max_i(\sum_j |J_{ij}|/C_i)$ is always safe; for a network this is roughly $\Delta t < \min_i \tau_i$, the smallest node time constant. The EOSAT-1 simulator applies a stricter version of the same idea: it sub-steps at no more than 0.4 of the smallest node time constant, with the internal radiative sum counted twice for extra margin, and never more than 20 s (`tcs.yaml network.integration`).

**Worked example 6.2 — Explicit stability of the EOSAT-1 network.**

*Inputs.* The full network at 288.15 K (`analysis/ch06_stiffness.py`).

*Method.* Node time constants as in Chapter 5; the simulator's rule; the eigenvalues of $\mathbf{C}^{-1}\mathbf{J}$; the Gershgorin bound.

*Results.* The smallest node time constant belongs to the −Z panel, 80.9 s (80.1 s by the simulator's definition), so the simulator's rule allows 32.1 s, capped at 20 s: 284 steps per orbit. The exact explicit limit from the largest eigenvalue ($\lambda_{\max}$ = 0.01374 s⁻¹) is 146 s; the Gershgorin bound gives 83.7 s. The slowest eigenvalue, 1.234 × 10⁻⁴ s⁻¹, corresponds to a time constant of 8101 s, the whole body drifting as one radiating mass. The network's stiffness ratio $\lambda_{\max}/\lambda_{\min}$ is 111; the ratio of the largest to smallest node time constant is 30.5.

*Sanity check.* The ordering must be exact limit > Gershgorin bound > simulator rule, and it is (146 > 83.7 > 32.1 s). The single-node limit $2\tau$ is recovered by the eigenvalue formula for one node (`single_node_check` in the script). The fastest eigenmode, 72.8 s, is shorter than any single node's time constant because the −Z panel and the imager exchange heat through 1.5 W/K faster than either relaxes alone.

*Reading the result.* The simulator's step is about seven times smaller than the stability limit. That margin buys accuracy as well as stability: the explicit scheme's error is proportional to the step, and at 20 s it is small against the 81 s panel response. It also protects the simulator against conditions the analysis at 288 K does not cover: hotter nodes have larger radiative conductances and smaller time constants.

*[Source: `analysis/ch06_stiffness.py`, `analysis/NUMBERS_ch06.md` entries S1–S10.]*

Figure 6.2 shows the instability on the smallest useful case, the +Z panel (108 J/K, radiating) on the structure. Its exact limit is 276 s. At 0.9 times the limit the explicit solution oscillates about the true decay and settles; at the limit it oscillates with constant amplitude; at 1.1 times it diverges.

![Figure 6.2](figures/out/fig_S2_06_2_stability.png)

**Figure 6.2** — Explicit Euler on a two-node problem (+Z panel on the structure, radiation linearised at 288 K) at 0.9, 1.0 and 1.1 times its exact stability limit of 276 s, against the exact solution. The panel starts 10 K above equilibrium.

*[Source: `analysis/ch06_stiffness.py`; figure `figures/scripts/fig_S2_06_2_stability.py`.]*

### 6.3.2 Implicit methods for stiff networks

A network is stiff when its fastest and slowest time scales differ greatly. EOSAT-1's ratio of 111 is modest; an industrial model with thin foils, small electronic components and a massive structure can exceed $10^5$. An explicit scheme is then forced to the step of the fastest node while the interesting behaviour happens on the time scale of the slowest. Implicit schemes remove the restriction by evaluating the rate of change at the end of the step. Backward (implicit) Euler is

$$\mathbf{C}\,\frac{\mathbf{T}^{(k+1)} - \mathbf{T}^{(k)}}{\Delta t} = \mathbf{f}(\mathbf{T}^{(k+1)}, t_{k+1})$$

Each step is a nonlinear system for $\mathbf{T}^{(k+1)}$, solved by Newton with the iteration matrix $\mathbf{C}/\Delta t - \mathbf{J}$. For a linear decay the step multiplies each eigencomponent by $1/(1 + \lambda\Delta t)$, which lies between 0 and 1 for any positive step: the scheme is unconditionally stable. Its accuracy is limited, because backward Euler is first order: its error grows with the step, and a large step smears fast transients such as the panel cooling at eclipse entry.

Higher-order implicit methods keep the stability with better accuracy. The SciPy library provides two, Radau (an implicit Runge–Kutta method of order five) and BDF (backward differentiation formulas of variable order), both recommended for stiff problems and both accepting an analytic Jacobian [SCIPY-IVP]. The book's solver uses backward Euler with a full Newton iteration for its orbit runs, because thermostats switch at discrete instants and a fixed step makes their logic simple, and checks it against Radau.

The trade between the schemes on EOSAT-1 is worth seeing in numbers (Problem 6.7). One orbit takes 284 explicit steps at 20 s and 95 implicit steps at 60 s. In Python with dense 16 × 16 matrix solves, the explicit orbit runs several times faster than the implicit one (by factors of 7 and 9 in two runs made while drafting). Against a backward-Euler reference at 1 s, the explicit end-of-orbit state is within 0.34 K and the 60 s implicit state within 1.13 K, because a 60 s backward-Euler step smears the eclipse transients. For a network this small, explicit integration at a fraction of its limit is both cheaper and more accurate. Implicit methods pay off as the stiffness ratio grows, as the network grows (sparse solvers then make each implicit step cheap), and when the analyst wants to take steps much longer than the fastest time constant, as in a long cold-soak or a thermal-vacuum test prediction.

### 6.3.3 Periodic orbital steady state

Design cases are usually run to the periodic steady state: the orbit after which every node repeats its temperature history. The direct method integrates orbit after orbit until the temperatures at the start of successive orbits agree to a tolerance. The number of orbits needed is set by the slowest eigenvalue: errors decay by a factor $e^{-P_{\mathrm{orb}}\lambda_{\min}}$ per orbit, 0.50 for EOSAT-1 (orbit 5669 s against 8101 s), so each orbit halves the error and about ten orbits reduce a 1 K starting error below 0.001 K. Starting from the orbit-average steady state, computed by Newton with the orbit-mean loads, removes most of the initial error. `analysis/ch06_network.py` converges the nominal case to 0.001 K in nine orbits and the hot case in ten.

The orbit-average steady state is a useful start but a biased answer. Because emission goes as $T^4$, a node whose temperature swings radiates more on average than a node held at its mean temperature, so the mean of the periodic solution lies below the steady solution with orbit-average loads. For EOSAT-1's bus nodes the difference is 0.3 to 0.9 K; for the wings, which swing by about 100 K, it is 5.6 K. A steady orbit-average analysis is therefore acceptable for well-coupled bus units and wrong for deployables, a distinction the analyst should state when quoting one.

---

## 6.4 Model checking

A model can be checked before any test. The three checks below are routine in industry and are applied to every EOSAT-1 run in this book.

### 6.4.1 Energy closure

Over any interval, the change in stored energy must equal the time integral of what came in minus what was radiated:

$$\sum_i C_i\left[T_i(t_2) - T_i(t_1)\right] = \int_{t_1}^{t_2}\left(\sum_i Q_{\mathrm{ext},i} + P_i - \varepsilon_i A_i\sigma T_i^4\right)dt$$

Internal couplings cancel in pairs and do not appear. A model that fails this check has a coupling entered at only one end, a dissipation applied twice, a heater whose power is billed but not applied (or the reverse), or a unit error. The check must be computed with the same integration rule as the solver; with backward Euler, the radiated term is evaluated at the end of each step. For the EOSAT-1 nominal case the closure over the last orbit is 2.3 × 10⁻⁹ J against a throughput of 1.68 MJ, which is round-off. The simulator records the same check over 3 h windows, with mismatches below 1 J on 2.7–3.7 MJ (`OBC_THERMAL_ANALYSIS.md` §8.3). An orbit-average version of the same test is a quick review tool: absorbed plus dissipated must equal radiated at the periodic steady state (Problem 6.4).

### 6.4.2 Discretisation convergence (slab benchmark)

A lumped model replaces a continuous temperature field by a few values, and the error that introduces can be measured on a problem with an exact solution. Take a slab of thickness $L$, adiabatic at one face, initially uniform, whose other face is suddenly held at a fixed temperature. In terms of $\theta = (T - T_s)/(T_0 - T_s)$ and the Fourier number $\mathrm{Fo} = at/L^2$ (with $a = k/(\rho c_p)$), separation of variables gives

$$\theta(x, \mathrm{Fo}) = \sum_{n=0}^{\infty}\frac{2(-1)^n}{\lambda_n}\cos\!\left(\lambda_n\frac{x}{L}\right)e^{-\lambda_n^2\mathrm{Fo}}, \qquad \lambda_n = \frac{(2n+1)\pi}{2}$$

A $k$-node model divides the slab into equal nodes with conductances $kA/\Delta x$ between centres and $kA/(\Delta x/2)$ from the last node to the face. `analysis/ch06_slab_benchmark.py` integrates the lumped model exactly in time with the matrix exponential, so the only error is the spatial one. The maximum error in θ at the first node over 0.05 ≤ Fo ≤ 1.5 is 0.120 with one node, 0.034 with two, 0.0091 with four and 0.0015 with ten (Figure 6.3). The error falls as $k^{-1.99}$, the second order expected of central differences, and four nodes are the fewest that bring it under 1 %. The one-node model reproduces the closed form $\theta = e^{-2\,\mathrm{Fo}}$ to machine precision, which checks the benchmark code itself.

![Figure 6.3](figures/out/fig_S2_06_3_slab.png)

**Figure 6.3** — Slab benchmark. Left: the adiabatic-face temperature against Fourier number, exact series and models of 1, 2, 4 and 10 nodes. Right: maximum error at the first node against node count, with a slope of −2 for reference and the 1 % line.

*[Source: `analysis/ch06_slab_benchmark.py`; figure `figures/scripts/fig_S2_06_3_slab.py`.]*

The Fourier number turns the benchmark into practical guidance. A 10 mm aluminium plate reaches Fo = 1 in 1.55 s, so through its thickness it is one node for any orbital transient. A 1.6 mm glass-epoxy board, taking its through-thickness conductivity as 0.6 W/(m·K), reaches Fo = 1 in 8.7 s, still fast against an orbit, so a board is one node through its thickness and needs splitting only in plane, as Chapter 5 found. The rule generalises: a body is one node for a transient of duration $t$ if $at/L^2 \gg 1$ along its longest conduction path.

### 6.4.3 Comparing two solvers

The strongest check short of a test is to solve the same problem with an independent implementation. The two codes should share nothing but the input data, so that an error in one is unlikely to be repeated in the other. Agreement then tests the equations, the coupling assembly, the flux calculation and the integrator together. A difference localises an error: if the steady states agree and the transients do not, the integrator is suspect; if a single node disagrees, its couplings are.

Industrial practice does the same when a subcontractor delivers a reduced model to a prime: the prime runs it in its own software and compares with the subcontractor's results before accepting it. The open literature has small-satellite examples: a Fraunhofer EMI group built a lightweight thermal model with hemicube view factors and reported agreement within 1 K with commercial software [SSC18-Gulde]. Section 6.6 applies the check to EOSAT-1.

---

## 6.5 Industrial practice: GMM/TMM, data exchange, model reports

Industrial thermal analysis separates two models. The geometric mathematical model (GMM) describes surfaces, their optical properties and their positions; ray tracing on it produces view factors, radiative couplings and absorbed orbital fluxes for each attitude and orbit position. The thermal mathematical model (TMM) contains the nodes, capacitances, conductances, dissipations and heaters, takes the radiative couplings and fluxes from the GMM, and is solved for temperatures. European projects commonly use ESATAN-TMS; NASA and US industry commonly use Thermal Desktop with SINDA/FLUINT. Both are commercial. The book's scripts implement the TMM side for EOSAT-1 and use closed-form view factors (Chapter 4) in place of a GMM, which is adequate for a box-shaped spacecraft and inadequate for one with complex shadowing.

Models are exchanged between organisations constantly: unit suppliers deliver reduced unit models to the spacecraft prime, the prime delivers the spacecraft model to the launcher authority for coupled analysis, and models move between software packages. ECSS-E-ST-31-04C sets the requirements for exchanging thermal analysis data, based on the STEP-TAS (thermal analysis for space) format, so that a model can move without being rebuilt by hand [ECSS-E-ST-31-04C]. ECSS-E-ST-31C sets the general thermal control requirements, including what thermal analyses must cover and how the uncertainty of predictions is treated [ECSS-E-ST-31C]. A thermal model is accompanied by a model report that lists every node with its capacitance and the basis of that value, every conductor and radiative coupling with its source, the dissipation per mode, the heaters and their logic, the external surfaces and properties, the check results (energy closure, mesh studies, comparison with any reduced or alternative model), and the model's known limitations. Appendix D is that report for EOSAT-1; the simulator's design note (`THERMAL_MODEL.md`) plays the same part for the simulator.

The reduced model deserves a word. A unit supplier's detailed model may have thousands of nodes; the spacecraft model needs a few per unit. Reduction merges nodes while preserving the unit's interface conductance, capacitance and the temperature at its reference point, and it is verified by running both models on the same boundary conditions. Problem 6.5 performs a reduction on EOSAT-1 by merging the four side panels into the structure and shows what is lost.

---

## 6.6 The EOSAT-1 network in the book's solver

The C2O thermal network tool proposed in TOOLS.md (`tools/thermnet`) does not yet exist. The book's reference implementation is the analysis script `analysis/ch06_network.py`, written to the same specification so that the tool can adopt it: it reads the `network:` block of `tcs.yaml` directly, computes orbital fluxes with the closed-form flat-plate Earth view factor (Chapter 4, reused from `analysis/00_baseline_check.py`), solves steady states by Newton and transients by backward Euler with thermostats, and checks itself against SciPy's Radau integrator. It imports nothing from the simulator except in the comparison function, which drives the simulator's own solver for the second route.

**Worked example 6.3 — Full network, independent solver.**

*Inputs.* The whole `tcs.yaml network:` block: 16 nodes, 18 conductors, 7 internal radiative couplings and 10 external surfaces including both faces of each wing; cell areas and the array constant $K$ = 292 W/m² from `eps.yaml`. Orbit: 513 km, β −30.44° (the epoch of the simulator runs in `network_summary.json`), cylindrical shadow, nadir attitude with the wings tracking the Sun about the body Y axis. Environment: nominal (1361 W/m², albedo 0.30, OLR 237 W/m²) and hot (1414 W/m², 0.35, 261 W/m²). Node dissipation built from the EPS lines and the configuration's dissipation map: the 6 W OBC line split equally between the OBC and the structure; the 1.5 W receiver and the 5 W transmitter at 85 % on the transponder (5.75 W); 9 W of AOCS on its node; the payload at 2.4 W (standby, nominal case) or 5.5 W (imaging, hot case); and in the hot case the cooler's 15 W on the structure. Battery heater 8 W, thermostat +5/+10 °C; OBC heater 4 W, −10/−5 °C (`tcs.yaml heaters`). Total 23.15 W nominal and 41.25 W hot, against 23.65 and 41.64 W measured in the simulator engine. The FPA is left out: in the simulator its exchange with the imager is only its own $C\,dT/dt$, which averages to zero over a periodic orbit (Chapter 8 examines that model).

*Method.* Three comparisons, in increasing order of what they test.
1. The book's backward-Euler solution against SciPy's Radau on the same network and loads, without heaters: tests the time integration.
2. The book's solver against the simulator's `NetworkSolver` and `absorbed_flux`, driven with identical geometry, loads and thermostat logic: tests the flux calculation, the coupling assembly and the integration together, with only the input data shared. Target 0.5 K on every node's orbit mean, minimum and maximum.
3. The book's solver against the full simulator engine runs (`network_summary.json`), whose loads come from the live EPS model: tests the load allocation, end to end.

*Results.*
1. Radau and backward Euler (step 7.87 s, 720 steps per orbit) agree within 0.19 K on every node over the orbit; the largest difference is on a wing, whose temperature changes fastest at eclipse entry.
2. Against the simulator's solver with identical inputs, the largest difference on any node's orbit mean, minimum or maximum is 0.26 K, on the wings; every body node agrees within 0.07 K. The battery heater duty is 9.0 % in both (9.2 % on the former network). The target is met.
3. Against the engine (Table 6.1, engine run on the former network), the body nodes other than the propulsion node agree within 0.3 to 0.9 K in the nominal case, with the AOCS node 1.6 K warm and the battery 0.7 K cool, and within 0.6 K in the hot case apart from the AOCS node (0.8 K warm) and the battery.

**Table 6.1** — EOSAT-1 orbit-average node temperatures (°C, with orbit minimum and maximum) from the book's solver on the iodine-thruster network of `tcs.yaml` (rerun 4 December 2026) and the simulator engine, nominal case with the cooler off and hot case imaging all orbit, β −30.44°, no thruster firing. The engine columns are the November 2026 run on the former network (propulsion node 1830 J/K, catalyst bed 50 J/K) and are to be rerun.

| Node | Nominal, book | Nominal, engine | Hot, book | Hot, engine |
|---|---|---|---|---|
| structure | +10.7 [+3.3, +16.6] | +9.9 [+2.1, +16.3] | +27.6 [+20.0, +33.7] | +27.7 [+19.5, +34.3] |
| panel_px | +6.7 [−5.4, +21.9] | +6.4 [−6.5, +21.2] | +21.1 [+8.8, +36.3] | +21.6 [+8.3, +36.5] |
| panel_py | +4.7 [−3.1, +9.3] | +4.2 [−4.2, +9.2] | +18.9 [+11.2, +23.7] | +19.5 [+10.8, +24.8] |
| panel_my | +11.6 [−4.4, +21.0] | +11.2 [−5.6, +20.8] | +26.3 [+10.0, +35.6] | +26.8 [+9.4, +36.4] |
| panel_mz | +9.6 [+8.4, +11.5] | +9.3 [+8.1, +11.1] | +34.5 [+33.1, +36.4] | +34.4 [+32.9, +36.3] |
| wing_py | +15.9 [−44.7, +56.2] | +14.2 [−49.4, +55.9] | +20.6 [−41.4, +63.0] | +19.4 [−46.3, +63.4] |
| obc | +15.2 [+9.6, +20.3] | +14.4 [+8.4, +20.1] | +32.1 [+26.2, +37.4] | +32.0 [+25.8, +38.0] |
| battery | +8.1 [+5.0, +10.1] | +8.8 [+5.0, +10.0] | +20.4 [+17.6, +23.0] | +24.1 [+20.6, +26.9] |
| ttc | +17.8 [+11.6, +23.2] | +17.0 [+10.4, +23.0] | +34.8 [+28.3, +40.4] | +34.7 [+27.8, +41.0] |
| payload | +11.2 [+10.4, +12.0] | +10.9 [+10.1, +11.7] | +38.0 [+37.1, +38.9] | +37.9 [+37.0, +38.9] |
| aocs | +19.7 [+15.2, +24.0] | +18.1 [+13.1, +23.3] | +36.6 [+31.9, +41.0] | +35.8 [+30.6, +41.3] |
| prop | +8.2 [−0.2, +21.2] | +8.3 [+5.8, +11.8] | +23.5 [+15.0, +36.8] | +24.9 [+22.3, +28.7] |
| thruster (iodine reservoir) | +8.2 [+6.0, +10.6] | — | +23.5 [+21.3, +26.0] | — |

*[Source: `analysis/ch06_network.py` and `analysis/ch06_network.json`; engine values from `docs/plan_2026-11/obc_thermal/network_summary.json` (cases `nominal_nocooler` and `hot`).]*

*Sanity check.* Energy closes to round-off (1.4 × 10⁻⁹ J on 1.68 MJ per orbit). The periodic solution converges in nine orbits, as the slowest eigenvalue predicts. The book's orbit-average absorbed heat on the body and wings, after electrical extraction, is 272.1 W nominal; the electrical extraction is 50.1 W.

*The propulsion nodes.* The iodine thruster changed two nodes: the module body is now 600 J/K, linked to the −X panel at 1.0 W/K through a doubler, and the reservoir 200 J/K behind a 0.057 W/K link with its own 20 W heater. With the lighter body node and the stronger link to the −X radiator, the module follows the panel much more closely: its nominal orbit range widens from 6.5–12.5 °C to −0.2 to +21.2 °C, while the reservoir, insulated from it, swings only 6.0 to 10.6 °C. The other nodes of Table 6.1 moved by 0.3 K or less (the −X panel, not in the table, by up to 1.2 K at its maximum), so the comparisons with the former engine run still test the solver for them. The firing case, in which the module reaches 50.6 °C against its +50 °C limit, is Chapter 9's and finding S2-DR-19's.

*Explaining the end-to-end residuals.* The residuals of comparison 3 have identifiable causes, and a modeller should be able to name them before trusting either result.
- *Load allocation.* The book's loads total 0.5 W less than the engine's in the nominal case, yet the book's bus is warmer by up to 0.9 K. The engine's EPS bills the AOCS line from the live wheel and sensor states, and its array model curtails generation when the battery is full; the book uses the 9 W default AOCS load and full extraction at every sunlit instant. The AOCS node sits 9.0 K above the structure in the book and 8.2 K in the engine; across its 1.0 W/K mount that is 0.8 W less AOCS dissipation in the engine than the default.
- *Battery heat.* The hot-case battery is 3.7 K cooler in the book because the book applies no battery self-heating; the engine adds $I^2R$ and the charge inefficiency (6 % of the charge power) from its EPS model (`tcs.yaml battery_heat`). At 0.30 W/K, 3.7 K corresponds to 1.1 W of battery heat, a plausible orbit-average for a pack recharged every orbit.
- *Shadow and wing geometry.* The book uses a cylindrical shadow at one altitude; the engine propagates the orbit and uses a conical umbra and penumbra. The wing minimum differs by about 5 K because the engine's wing drive and eclipse geometry are not exactly the book's tracking law.

Comparison 2 has already excluded a solver error. They are model-input differences, and each one is the kind of discrepancy a correlation would examine (Chapter 14). The book's solver is now validated for use in the following chapters, with the input conventions stated here.

![Figure 6.4](figures/out/fig_S2_06_4_vs_sim.png)

**Figure 6.4** — EOSAT-1 node temperatures over one orbit, nominal case with the cooler off, β −30.44°: the book's implicit solver (solid) and the simulator's explicit solver driven with identical inputs (dashed overlay). The curves coincide within 0.07 K on every body node.

*[Source: `analysis/ch06_network.py`; figure `figures/scripts/fig_S2_06_4_vs_sim.py`.]*

The figure shows the behaviour the rest of the book builds on. The sunlit −Y panel cools by 26 K through eclipse and recovers through the following sunlit arc; the anti-sun +Y panel, which carries the battery, swings by 13 K; the structure lags both and swings by 14 K; the OBC and AOCS sit 4 to 9 K above the structure because of their own dissipation; the imager, on its island, barely moves. The battery touches its +5 °C thermostat at the end of eclipse and the heater runs for 9 % of the orbit.

---

## Summary

A lumped-parameter thermal network is a system of ordinary differential equations in which conduction is linear and radiation is quartic. Its steady state is found by Newton–Raphson with an analytic Jacobian whose diagonal holds each node's linearised conductances, and it converges in a handful of iterations. Explicit Euler is stable only for steps below $2/\lambda_{\max}$ (twice the time constant for a single node); EOSAT-1's limit is 146 s and the simulator uses 20 s. Implicit schemes are unconditionally stable but first-order implicit Euler loses accuracy at long steps; for a network as small and mildly stiff as EOSAT-1's (stiffness ratio 111), explicit integration is cheaper. A periodic orbital steady state takes about ten orbits for EOSAT-1, and its mean lies below the steady orbit-average solution by up to 0.9 K for bus nodes and 5.6 K for the wings. Every model is checked by energy closure, by convergence on a benchmark (the slab needs four nodes for 1 %) and by an independent solver: the book's solver reproduces the simulator's solver within 0.26 K on every node with identical inputs, and the engine's results within about 1 K with independently built loads, the remaining differences being traceable to load allocation, battery heat and shadow geometry.

---

## Problems

1. **Explicit limit for one node.** Derive the explicit Euler stability limit for a single node of capacitance $C$ coupled by a total linearised conductance $G$ to a fixed sink. Evaluate it for EOSAT-1's −Z panel ($\tau$ = 80.9 s).
2. **Newton by hand.** A unit dissipating 10 W is joined by $G$ = 0.5 W/K to a radiator of 0.05 m² with ε = 0.90 that sees only deep space. Starting from 300 K for both nodes, perform Newton iterations until the correction is below 0.01 K. Check the result against the closed form.
3. **Slab convergence.** Using the slab benchmark, find the fewest nodes that keep the first-node error below 1 % over 0.05 ≤ Fo ≤ 1.5. Explain why the error falls as $k^{-2}$.
4. **Energy closure with a planted error.** A model's periodic-orbit report gives absorbed environmental heat 272.1 W, dissipation 23.15 W, heater power 0.73 W and radiated power 291.0 W. Compute the imbalance and its fraction of the throughput. List three model errors that could produce it and how you would find each.
5. **Merging nodes.** Merge the four ±X and ±Y panels into the structure by setting their conductances to 1000 W/K, and run the nominal case. What happens to the structure's mean and swing, to the OBC and to the battery heater? What has the reduced model lost?
6. **The cooler's effect on the bus.** Run the nominal case with the payload cooler's 15 W added to the structure. By how much do the structure, OBC and battery warm? Express the result in kelvin per watt and compare it with Worked example 6.1.
7. **Explicit against implicit.** For one orbit of the nominal case, compare the number of steps and the run time of explicit Euler at the simulator's step and backward Euler at 60 s. Which is more accurate, and why?

### Answers

1. $\Delta t < 2C/G = 2\tau$; 162 s for the −Z panel.
2. Iterates (unit, radiator, in K): (281.29, 261.29), (270.89, 250.89), (270.21, 250.21), (270.204, 250.204); converged after four iterations with corrections 38.7, 10.4, 0.68 and 0.0028 K. Closed form: radiator 250.20 K, unit 270.20 K.
3. Four nodes (error 0.0091). The lumped model is a second-order central-difference discretisation of the heat equation, so its error scales with $\Delta x^2 \propto k^{-2}$; the fitted slope is −1.99.
4. 296.0 W in, 291.0 W out: an imbalance of 5.0 W, 1.7 % of the throughput. Candidates: a coupling entered at one end only (check that $\mathbf{L}_G$ and $\mathbf{L}_R$ have zero row sums); a dissipation or heater counted in the report but not applied to a node (compare the dissipation table with the node power vector); an emitting area or emittance entered differently in the flux and emission calculations (compare $\sum\varepsilon A$ in both).
5. The structure's mean falls from +10.7 to +7.6 °C and its range from +3.0…+16.8 °C to −1.4…+15.2 °C; the OBC falls from +15.3 to +12.2 °C; the battery heater no longer cycles (duty 0 %, battery +5.0…+11.8 °C). The merged model has lost the panel swings (the +X panel's −5.8…+22.0 °C becomes −1.4…+15.2 °C) and the anti-sun +Y wall that makes the battery cold.
6. Structure +10.7 → +23.5 °C (12.8 K, 0.85 K/W), OBC +15.3 → +28.0 °C, battery +8.1 → +16.5 °C with the heater idle. The slope is close to the single-node 0.8 K/W; the network value is slightly higher because the heat enters at the structure rather than spread over the radiating body. The engine's own cooler-on case gives +23.1 °C for the structure.
7. 284 explicit steps (20 s) against 95 implicit steps (60 s); the explicit orbit runs several times faster in Python (the factor depends on the machine). The explicit solution is the more accurate here: against a 1 s backward-Euler reference its end-of-orbit error is 0.34 K, against 1.13 K for backward Euler at 60 s, because backward Euler is first order and a 60 s step smears the eclipse transients.

*[Source: answers from `analysis/ch06_problems.py`, `analysis/ch06_stiffness.py` and `analysis/ch06_slab_benchmark.py`; see `analysis/NUMBERS_ch06.md`.]*
