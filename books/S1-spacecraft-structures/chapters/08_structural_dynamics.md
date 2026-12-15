# Chapter 8 — Structural dynamics: modes, effective mass and frequency requirements

> **Recommended background.** An introduction to vibration (single-degree-of-freedom systems), linear algebra (eigenvalues), and Chapters 5 and 6 for the stiffness of EOSAT-1's box, wings, deck and boards. Open companions: ECSS-E-ST-32-11C *Modal survey assessment* [ECSS-E-ST-32-11], ECSS-E-HB-32-26A *Spacecraft mechanical loads analysis handbook* [ECSS-E-HB-32-26] and NASA-STD-5002 *Load Analyses of Spacecraft and Payloads* [NASA-STD-5002].

Every launcher user's guide contains a sentence that sets a minimum natural frequency for the payload. For EOSAT-1 it is the SpaceX rideshare guide's requirement that no elastic mode fall below 40 Hz in a fixed-base modal analysis [SPX-RPUG], and this volume adds a 100 Hz design goal (E-07). This chapter explains where such requirements come from and how a structural engineer predicts whether a design meets them: the dynamics of a single oscillator under base excitation, the generalised eigenproblem of a multi-degree-of-freedom model, modal participation and effective mass, the quick estimates of Rayleigh and Dunkerley, and the allocation of frequency targets from the spacecraft down to its units. It then builds lumped modal models of the stowed EOSAT-1 from the stiffnesses found in Chapters 5 and 6, solves them, checks them, and uses them to set the frequency allocation that the unit suppliers will design to. A last example looks at the deployed wing, whose requirement comes from the attitude controller.

> **Computed for the former module.** The EOSAT-1 results of this chapter were computed before 4 December 2026 with the former monopropellant module (1.15 kg dry and 0.400 kg of propellant at z = +52 mm, 0.77 kg unallocated, 12.40 kg wet). The iodine unit of Table 1.1 is 0.82 kg dry with 0.378 kg of iodine at the same position, 1.10 kg is unallocated and the wet mass is 12.378 kg. The results concerned are WE 8.1 with Table 8.1 and Figures 8.2 to 8.4, WE 8.2, Tables 8.2 and 8.3 where they quote the modes of WE 8.1, and problems 8.5 and 8.6. They have not been rerun for the iodine unit and are to be read as results for the former module (finding S1-DR-14, Appendix E).

## Learning objectives

By the end of this chapter you will be able to:

1. Solve single- and multi-degree-of-freedom free and forced vibration problems, including base excitation, in matrix form.
2. Compute modal participation factors and effective masses, and use them to judge which modes matter for a base-driven structure.
3. Estimate EOSAT-1's first modes with lumped-mass models, Rayleigh's quotient and Dunkerley's formula, and check them against each other.
4. Explain dynamic coupling and the purpose of the frequency requirements in launcher and dispenser documents.
5. Specify a frequency allocation from system to unit level, using the octave rule and knowing its limits.

---

## 8.1 SDOF: free, damped and base-excited response

### 8.1.1 Free vibration and damping

A mass $m$ on a spring $k$ with a viscous damper $c$ obeys

$$m\ddot{x} + c\dot{x} + kx = F(t)$$

Its undamped natural frequency is $\omega_n = \sqrt{k/m}$, or $f_n = \omega_n/2\pi$ in hertz, and its damping is described by the damping ratio $\zeta = c/(2\sqrt{km})$ or by the amplification factor at resonance $Q = 1/(2\zeta)$. A lightly damped system released from a displacement oscillates at the damped frequency $\omega_d = \omega_n\sqrt{1-\zeta^2}$, which for $\zeta = 0.05$ differs from $\omega_n$ by 0.13 %, so structural engineers usually ignore the difference.

Spacecraft structures are lightly damped, and most of their damping comes from friction in joints, with a smaller part from material hysteresis. Joint friction is hard to predict, so the analysis uses an agreed value until test data exist. This volume uses $Q = 10$ ($\zeta = 0.05$) for response analysis (E-12). The SpaceX guide states that its environments cover payloads with $Q$ between 10 and 50 [SPX-RPUG]; a higher $Q$ gives higher responses, so Chapter 9 checks $Q = 25$ as a sensitivity.

### 8.1.2 Base excitation and transmissibility

A spacecraft on a launcher is driven at its base. For a base acceleration $\ddot{x}_b(t)$ and a mass whose absolute displacement is $x$, the relative displacement $z = x - x_b$ obeys

$$m\ddot{z} + c\dot{z} + kz = -m\ddot{x}_b$$

For harmonic input at frequency $\omega$, with $r = \omega/\omega_n$, the ratio of the mass's absolute acceleration to the base acceleration is the transmissibility

$$|T(r)| = \sqrt{\frac{1 + (2\zeta r)^2}{(1-r^2)^2 + (2\zeta r)^2}}$$

and the relative displacement per unit base acceleration is $|z/\ddot{x}_b| = 1/\left(\omega_n^2\sqrt{(1-r^2)^2 + (2\zeta r)^2}\right)$. Figure 8.1 plots the transmissibility for three values of $Q$.

![Figure 8.1](figures/out/fig_s1_08_1_transmissibility.png)

**Figure 8.1** — Transmissibility of a base-excited single-degree-of-freedom system for Q = 5, 10 and 25. Below resonance the mass follows the base; at resonance it amplifies by about Q; above $f/f_n = \sqrt2$ it is isolated.

Well below resonance the mass follows the base ($|T| \to 1$), so a stiff unit on a soft spacecraft sees the spacecraft's motion. Near resonance it amplifies; the peak is at

$$r_{pk} = \frac{\sqrt{\sqrt{1+8\zeta^2}-1}}{2\zeta}$$

slightly below $r = 1$, with a value slightly above $Q$. For $Q = 5$, 10 and 25 the script finds peaks of 5.12, 10.06 and 25.02 at $r = 0.9903$, 0.9975 and 0.9996, matching the closed-form location to seven figures; at $r = 1$ exactly the values are 5.10, 10.05 and 25.02. Above $r = \sqrt2$ the transmissibility drops below 1 and the mass is isolated from the base. Problem 8.1 asks for the derivation of the peak.

This curve is the reason for frequency requirements. If a unit's natural frequency equals the frequency of a mode of the structure it sits on, the unit sees a base motion that is already amplified by about $Q$ and amplifies it again by about $Q$. Separating the two by a factor of two or more puts the unit in the isolation region of its support's resonance, or the support in the "follows the base" region of the unit's resonance.

---

## 8.2 MDOF and the generalised eigenproblem

A structure discretised into $N$ degrees of freedom (a lumped model, a beam model, a finite element model) has a mass matrix $\mathbf{M}$ and a stiffness matrix $\mathbf{K}$, both symmetric, and under base excitation in one direction obeys

$$\mathbf{M}\ddot{\mathbf{z}} + \mathbf{C}\dot{\mathbf{z}} + \mathbf{K}\mathbf{z} = -\mathbf{M}\mathbf{r}\,\ddot{x}_b$$

where $\mathbf{z}$ is the displacement relative to the base and $\mathbf{r}$ the influence vector: the displacement of each degree of freedom when the base moves by a unit amount as a rigid body. For translational degrees of freedom in the direction of excitation, its entries are 1; for rotations and for translations at right angles they are 0 (for a model about the base point).

Free undamped vibration in the form $\mathbf{z} = \boldsymbol\phi e^{i\omega t}$ leads to the generalised eigenproblem

$$\mathbf{K}\boldsymbol\phi = \omega^2\mathbf{M}\boldsymbol\phi$$

whose $N$ solutions are the natural frequencies $\omega_i$ and mode shapes $\boldsymbol\phi_i$. Because $\mathbf{K}$ and $\mathbf{M}$ are symmetric and $\mathbf{M}$ is positive definite, the eigenvalues are real and non-negative and the modes are orthogonal with respect to both matrices: $\boldsymbol\phi_i^{\mathsf T}\mathbf{M}\boldsymbol\phi_j = 0$ and $\boldsymbol\phi_i^{\mathsf T}\mathbf{K}\boldsymbol\phi_j = 0$ for $i \neq j$. `scipy.linalg.eigh` solves exactly this symmetric-definite problem and returns modes normalised so that $\boldsymbol\phi_i^{\mathsf T}\mathbf{M}\boldsymbol\phi_i = 1$ [SCIPY-EIGH].

The modes uncouple the equations of motion. Writing $\mathbf{z} = \sum_i \boldsymbol\phi_i q_i(t)$ and assuming the damping is also diagonalised by the modes (modal damping, the usual assumption for light damping), each modal coordinate obeys a single-degree-of-freedom equation:

$$\ddot{q}_i + 2\zeta_i\omega_i\dot{q}_i + \omega_i^2 q_i = -\Gamma_i\,\ddot{x}_b$$

The response of the structure is the sum of the responses of independent oscillators, each driven by the base through its participation factor $\Gamma_i$. Chapter 9 uses this to compute random-vibration responses by modal superposition.

A model with massless degrees of freedom (beam rotations when the mass is lumped at translations only, for instance) makes $\mathbf{M}$ singular. Those degrees of freedom can be removed exactly by static condensation: partition $\mathbf{K}$ into retained (t) and condensed (r) sets and replace it by $\mathbf{K}_{tt} - \mathbf{K}_{tr}\mathbf{K}_{rr}^{-1}\mathbf{K}_{rt}$. With no mass on the condensed set this introduces no approximation. Applied to degrees of freedom that do carry mass, the same transformation is Guyan reduction, which is approximate; Chapter 10 discusses its use in finite element models.

---

## 8.3 Modal participation and effective mass

The participation factor of mode $i$ for base excitation along $\mathbf{r}$ is

$$\Gamma_i = \frac{\boldsymbol\phi_i^{\mathsf T}\mathbf{M}\mathbf{r}}{\boldsymbol\phi_i^{\mathsf T}\mathbf{M}\boldsymbol\phi_i}$$

and its effective mass is

$$m_{eff,i} = \frac{\left(\boldsymbol\phi_i^{\mathsf T}\mathbf{M}\mathbf{r}\right)^2}{\boldsymbol\phi_i^{\mathsf T}\mathbf{M}\boldsymbol\phi_i}$$

Both are independent of how the mode is scaled. The effective mass has a physical meaning that makes it the most useful single number in spacecraft dynamics: at the base of a structure excited at the frequency of mode $i$, the interface force is the force that a mass $m_{eff,i}$ would produce on a single oscillator with that frequency and damping. A mode with a large effective mass drives large interface forces and couples strongly with the launcher; a mode with a small one is local and matters only to the parts that move in it.

The effective masses of all modes sum to the total mass that the base excitation moves:

$$\sum_{i=1}^{N} m_{eff,i} = \mathbf{r}^{\mathsf T}\mathbf{M}\mathbf{r}$$

which follows from expanding $\mathbf{r}$ in the mass-orthonormal modes. In a fixed-base model, mass lumped at the constrained interface nodes does not appear in any mode; it goes directly into the interface force. The sum over modes then equals the free mass, and the free mass plus the interface mass equals the total. This identity is the first check on any modal model. ECSS-E-ST-32-11 defines effective masses for modal survey assessment and sets correlation criteria that are weighted by them, so that modes with more than 10 % effective mass are held to tighter frequency and mode-shape agreement than the rest (Chapter 14) [ECSS-E-ST-32-11]. Many projects also require the retained modes of a model to capture a stated fraction of the mass in each axis, commonly 90 %, before the model is used for loads.

The analogous effective inertias for rotational base motion, and the cross terms between axes, follow by using rotational rigid-body vectors for $\mathbf{r}$; a full six-by-six effective mass matrix per mode is what a coupled loads analysis exchanges with a launcher.

A check by hand helps to build intuition (Problem 8.2). Two masses $m_1 = 2$ kg and $m_2 = 1$ kg in a chain from the ground on two springs of $10^5$ N/m have modes at 27.24 Hz and 65.76 Hz with effective masses 2.914 kg and 0.086 kg. The sum is 3.000 kg, and 97 % of the mass is in the first mode.

---

## 8.4 Rayleigh's quotient and Dunkerley's estimate

Two classical estimates bracket the first frequency without solving the eigenproblem. Both are worth knowing because they check a computer result in a few lines and because they show which parts of a structure control its first mode.

### 8.4.1 Rayleigh's quotient

For any assumed displacement shape $\boldsymbol\psi$, the Rayleigh quotient

$$\omega_R^2 = \frac{\boldsymbol\psi^{\mathsf T}\mathbf{K}\boldsymbol\psi}{\boldsymbol\psi^{\mathsf T}\mathbf{M}\boldsymbol\psi}$$

is never below the true first eigenvalue and equals it when $\boldsymbol\psi$ is the first mode. Because the quotient is stationary at the eigenvectors, a shape with an error of order $\varepsilon$ gives a frequency with an error of order $\varepsilon^2$. A good shape to assume is the static deflection under the structure's own weight in the direction of interest, $\mathbf{u} = \mathbf{K}^{-1}\mathbf{M}\mathbf{r}g$. Substituting it gives the form used in the scripts:

$$\omega_R^2 = \frac{g\sum_j m_j u_j}{\sum_j m_j u_j^2}$$

For continuous systems the sums become integrals, and the method gives the classical results for beams and plates used in Chapters 5 and 6 (for example the point-mass correction of Problem 6.2).

### 8.4.2 Dunkerley's formula

Dunkerley's formula estimates the first frequency of a structure carrying several masses from the frequencies $f_j$ the structure would have with each mass alone on it:

$$\frac{1}{f_1^2} \approx \sum_j \frac{1}{f_j^2}$$

It follows from the trace of the flexibility-times-mass matrix: the sum of $1/\omega_i^2$ over all modes equals $\sum_j F_{jj}m_j$ for a lumped-mass model with flexibility matrix $\mathbf{F} = \mathbf{K}^{-1}$, and keeping only the first mode on the left gives a lower bound. Dunkerley is therefore conservative, and the more modes have frequencies close to the first, the more conservative it is. For a simply supported beam with three point masses (Problem 8.3) the eigen-solution gives 43.59 Hz and Dunkerley 42.44 Hz, 2.6 % low, because the second mode is at 212 Hz, far above the first.

The two estimates together give a bracket, Dunkerley below and Rayleigh above. If an eigen-solution falls outside it, the model has an error.

---

## 8.5 Frequency requirements and their logic

Launcher frequency requirements exist to avoid dynamic coupling between the payload and the launch vehicle. A launcher's own structure and propulsion system have low-frequency modes (longitudinal modes of the stack, lateral bending, pogo, transients at engine ignition and cut-off). A payload with a mode near one of them would be driven at its resonance by an input that is itself amplified, and the coupled system's loads would exceed those the launcher's load factors were derived for. Large spacecraft verify this through a coupled loads analysis: the launcher authority couples a reduced model of the spacecraft to its launcher model and computes the interface loads through the flight events. NASA-STD-5002 and ECSS-E-HB-32-26 describe that loads cycle [NASA-STD-5002; ECSS-E-HB-32-26].

A dispensed CubeSat is not coupled-loads analysed individually. The rideshare guide's quasi-static factors and random spectra are envelopes that the provider states are valid for payloads that meet its stiffness requirement, so the frequency requirement is the condition that makes the envelopes apply. The SpaceX guide states its requirement for a fixed-base modal analysis [SPX-RPUG]. Fixing the base removes the interface stiffness from the question, so the requirement is a property of the payload alone and can be verified without a model of the dispenser; Problem 8.4 asks why that matters.

The dispenser adds its own dynamics. EXOpod's manual reports local amplification of the input around the dispenser's first modes and recommends test-derived transfer functions over coupled CubeSat–dispenser models [EXOPOD-NOVA]. E-07's 100 Hz goal keeps EOSAT-1's first mode well above that region and gives margin for the stiffness lost at joints and boundary conditions between analysis and test.

### 8.5.1 The octave rule and its limits

Within a spacecraft, frequency requirements are allocated downwards. The usual rule is that a unit's first mode on its mounting should be at least an octave (a factor of two) above the first mode of the structure it sits on. Transmissibility explains the factor: at $r = 2$ a $Q = 10$ oscillator transmits $|T| = 0.34$ of its base motion, compared with 10 at $r = 1$, so a unit an octave above the spacecraft mode is not driven at its own resonance by that mode, and the spacecraft mode is not loaded by a resonating unit.

The rule has limits that a designer should know:

- It protects against coupling between two modes; it does nothing about a unit's response to the broadband random input, which excites every mode. A unit at 300 Hz on a 0.04 g²/Hz plateau still sees the Miles response of Chapter 9.
- A factor of two is a convention. With $Q = 25$ the transmissibility at $r = 2$ is 0.33, almost the same, but the region of strong amplification is narrower, so a smaller separation might be acceptable; with heavier damping the reverse. The rule is a starting point for allocation, verified afterwards by the coupled model.
- It is about effective mass as well as frequency. A light unit (a few per cent of the spacecraft's effective mass in the relevant mode) can sit near a spacecraft mode with little effect on the spacecraft, although the unit itself will see amplified input. A heavy unit near a spacecraft mode splits it into two coupled modes, one below and one above both original frequencies, with the effective mass shared between them.
- Allocating every unit an octave above a 100 Hz system goal puts all units at 200 Hz or more, which is cheap for small electronics boxes and expensive for large flexible items such as stowed solar panels. Those items are often given their own allocation and analysed in the coupled model instead.

---

## 8.6 EOSAT-1's modal model

### 8.6.1 Worked example 8.1: lumped models of the stowed spacecraft

**Inputs.**

- Box beam: the Timoshenko properties of Chapter 5 (X: $EI = 19\,268$ N·m², $GA = 2.04$ MN; Y: $EI = 104\,898$ N·m², $GA = 4.77$ MN), six elements at 1U spacing (61 mm), fixed at both rail ends.
- Masses: the E-10 layout with the former module, 12.40 kg wet. The frame, the unallocated mass and the body panels are spread uniformly; battery, OBC, TT&C and AOCS units are lumped at the nodes either side of their centroids by the lever rule; the ±Z panels sit at the supports.
- Oscillators: items whose own mounting is flexible are attached through springs tuned to their local frequency on a rigid base:
  - stowed wings, 1.07 kg each at $z = 0$, at 127.97 Hz, the twelve-point FR-4 panel of Chapter 6 (the baseline adopted after finding S1-DR-04; the wings fold over the ±X faces after finding S1-DR-01, so their out-of-plane direction is X, and in the Y model they are rigid in their plane);
  - imager, 1.10 kg at $z = -0.095$ m, at 300 Hz, the E-13 target that Chapter 6 showed the 12 mm ribbed deck can support;
  - propulsion module (former module), 1.55 kg at $z = +0.052$ m, at 462.5 Hz from the strut frame of Chapter 5.

Figure 8.2 shows the X model. It has 14 free degrees of freedom (five beam nodes with a translation and a rotation each, and four oscillators); condensing the five massless rotations leaves 9. The Y model has 12 free degrees of freedom (no wing oscillators), condensed to 7.

![Figure 8.2](figures/out/fig_s1_08_2_lumped_model.png)

**Figure 8.2** — The X-direction lumped model of the stowed EOSAT-1: box beam fixed at the rail ends, the other masses lumped at the 1U nodes, and oscillators for the two stowed wings, the imager and the propulsion module.

**Method.** Assemble $\mathbf{K}$ from Timoshenko beam elements and oscillator springs (each spring connects its mass to the beam at its attachment point, interpolated between the two adjacent nodes), condense the rotations, solve $\mathbf{K}\boldsymbol\phi = \omega^2\mathbf{M}\boldsymbol\phi$ with `scipy.linalg.eigh`, and compute participation factors and effective masses with $\mathbf{r} = \mathbf{1}$ (`analysis/ch08_dynamics.py`).

**Results.** Table 8.1 lists the modes with their effective masses, and Figure 8.3 draws the first three X modes that carry significant effective mass.

**Table 8.1** — Modes of the stowed EOSAT-1 lumped models (fixed at the rail ends, 12.40 kg wet; computed for the former module, S1-DR-14).

| Axis | Mode | $f$ (Hz) | $m_{eff}$ (kg) | % of 12.40 kg | Description |
|---|---|---|---|---|---|
| X | 1 | 122.5 | 3.157 | 25.5 | both wings in phase, box following |
| X | 2 | 128.0 | 0.000 | 0.0 | wings in antiphase |
| X | 3 | 268.8 | 4.702 | 37.9 | imager with box bending |
| X | 4 | 327.3 | 1.887 | 15.2 | propulsion module against imager and box |
| X | 5 | 567.4 | 0.949 | 7.6 | box bending, units following |
| Y | 1 | 290.8 | 2.379 | 19.2 | imager |
| Y | 2 | 391.6 | 4.411 | 35.6 | propulsion module with box |
| Y | 3 | 649.2 | 3.501 | 28.2 | box bending |

*[Source: `analysis/ch08_dynamics.py`, WE 8.1; NUMBERS_ch08 N8.5–N8.24.]*

![Figure 8.3](figures/out/fig_s1_08_3_modes.png)

**Figure 8.3** — The first three modes of the X model with significant effective mass: box-beam displacement along Z and the displacements of the attached items, each normalised to its largest component.

**Checks.**

- *Mass.* The X model's effective masses sum to 11.265 kg, equal to its free mass; 1.135 kg sits at the rail-end supports (half an element's distributed mass at each end, plus the ±Z panels). Free plus support mass is 12.40 kg. For Y the figures are 10.908 kg free and 1.492 kg at the supports (the wings' distributed mass is in the beam in this model, so more of it falls on the end nodes).
- *Cumulative mass.* Figure 8.4 plots the effective mass accumulated with frequency. The first five X modes hold 10.695 kg, 86 % of the spacecraft's mass; the remainder is in high modes and at the supports.
- *Antiphase mode.* Two identical oscillators at the same attachment point must have one mode in which they move in opposite directions and the beam does not move. Mode 2 of the X model is exactly that: it sits at the wings' own frequency, 127.97 Hz, and its effective mass is zero to machine precision.
- *Bounds.* Rayleigh's quotient with the 1 g static deflection gives 140.1 Hz for X and 348.2 Hz for Y, above the eigenvalues as it must be. Dunkerley gives 79.7 Hz and 210.4 Hz, below them (WE 8.2).
- *Consistency with Chapter 5.* The beam discretisation is the one whose mesh study Chapter 5 reported: with all masses rigidly on the beam, six elements give 289.4 Hz against 290.5 Hz converged, a 0.4 % discretisation error.

![Figure 8.4](figures/out/fig_s1_08_4_effmass.png)

**Figure 8.4** — Cumulative effective mass against frequency for the X and Y models, as a percentage of 12.40 kg (former module). Dotted lines mark each model's free mass; the difference to 100 % sits at the rail-end supports.

**Interpretation.** EOSAT-1's first mode is 122.5 Hz along X, a mode of the stowed wings in which the box takes part. It clears the RPUG 40 Hz minimum and the 100 Hz goal of E-07. Its effective mass, 3.157 kg, exceeds the wings' own 2.14 kg because the box moves with them (by 8 % of the wing amplitude at mid-length), and a mode's effective mass counts all the mass that moves in phase.

The coupled first mode is 4 % below the wings' local frequency of 127.97 Hz, a small drop because the bare box's own mode (290.5 Hz) is more than twice the wings' frequency. The imager and the propulsion module couple with box bending in modes 3 and 4, and together those carry 53 % of the mass. The bare box's bending mode moves up to 567.4 Hz once the imager and module are on springs, because they no longer load it rigidly at those frequencies.

Table 8.2 shows how much the wings control the answer.

**Table 8.2** — First X modes for three wing constructions.

| Wing construction (Chapter 6) | Local $f$ (Hz) | Mode 1 (Hz) | $m_{eff}$ mode 1 (kg) |
|---|---|---|---|
| E-06 baseline: FR-4, four corner points | 13.98 | 13.97 | 2.150 |
| FR-4, twelve points (adopted) | 127.97 | 122.5 | 3.157 |
| Al honeycomb 0.3/5/0.3, six points | 267.3 | 209.7 | 7.586 |

*[Source: `analysis/ch08_dynamics.py`, WE 8.1 sensitivity; NUMBERS_ch08 N8.25–N8.27.]*

With the E-06 baseline the spacecraft's first mode in the fixed-base analysis is 13.97 Hz, which violates the RPUG requirement and confirms finding S1-DR-04 at system level. With the honeycomb wing on six points the first mode is 209.7 Hz and carries 7.586 kg, because the wing and imager modes now sit close together and the box couples them into one large-mass mode.

**Sanity check.** A 12.40 kg spacecraft with its first mode at 122.5 Hz has a modal stiffness of the order $m_{eff}\omega^2 = 3.157 \times (2\pi \times 122.5)^2 \approx 1.9$ MN/m in that mode. That is softer than the box alone (the bare box's 12.40 kg at 290.5 Hz corresponds to about 41 MN/m), as expected for a mode that lives mostly in the wings' hold-downs.

### 8.6.2 Worked example 8.2: Dunkerley and Rayleigh against the eigen-solution

**Inputs.** The X and Y models of WE 8.1.

**Method.** Dunkerley: the flexibility matrix $\mathbf{F} = \mathbf{K}^{-1}$ gives the frequency of each mass alone, $f_j = 1/(2\pi\sqrt{F_{jj}m_j})$; sum $1/f_j^2$. Rayleigh: §8.4.1 with the 1 g static deflection.

**Results.** For the X model the single-mass frequencies are 125.5 Hz for each wing, 283.6 Hz for the imager, 363.4 Hz for the propulsion module and between 612 and 829 Hz for the masses lumped on the beam nodes. Dunkerley's sum gives 79.7 Hz, 35 % below the eigenvalue of 122.5 Hz. Rayleigh gives 140.1 Hz, 14 % above. For Y, Dunkerley gives 210.4 Hz and Rayleigh 348.2 Hz against 290.8 Hz.

**Interpretation.** Both estimates are further from the eigen-solution than in the beam problem of §8.4.2, and for an instructive reason. Dunkerley's formula adds the flexibility contributions of all masses as if they all moved together in the first mode. In EOSAT-1 several items have local modes between 125 and 360 Hz that do not move together, so the sum over-counts the flexibility. The two wings alone, each counted separately at 125.5 Hz, already give $125.5/\sqrt2 = 88.7$ Hz. Rayleigh's static-deflection shape is dominated by the item with the largest static deflection, so it describes the first mode well only if that item dominates the first mode, which is true in X (the wings) and less true in Y, where the imager and module deflect similar amounts under 1 g. The bracket still contains the answer in both axes, and the width of the bracket is itself a warning that the first mode is a coupled mode of local items.

### 8.6.3 Worked example 8.3: frequency allocation

**Inputs.** System requirements of E-07 (≥ 40 Hz launcher, ≥ 100 Hz goal, fixed base); the results of Chapters 5 and 6 and WE 8.1.

**Method.** Apply the octave rule to the system goal for units carried by the box, give the large flexible items their own allocation, and check the result in the coupled model.

**Results.** Table 8.3 sets out the allocation and its status.

**Table 8.3** — EOSAT-1 frequency allocation (stowed, fixed at the rail ends) and status after Chapters 5–8.

| Item | Allocation | Basis | Predicted | Status |
|---|---|---|---|---|
| Spacecraft, coupled first mode | ≥ 40 Hz (requirement), ≥ 100 Hz (goal) | RPUG §4.1.1; E-07 | 122.5 Hz (X), 290.8 Hz (Y) | Met |
| Bare box (frame with all masses rigid) | ≥ 200 Hz | Octave above the goal | 290.5 Hz (X, fixed ends), 209.8 Hz (X, pinned) | Met; pinned case close |
| Stowed wing panel, local | ≥ 100 Hz | E-07(b) | 127.97 Hz (12-point FR-4) | Met after S1-DR-04 |
| Imager on bracket and deck | ≥ 300 Hz | E-13 | Deck 479.3 Hz; bracket specified ≥ 384.7 Hz | Met if bracket meets its specification |
| Propulsion module on struts | ≥ 200 Hz | Octave above the goal | 462.5 Hz | Met |
| OBC boards on standoffs | ≥ 200 Hz | Octave above the goal | 139.8 Hz as a plate pinned at the four PC/104 holes (lower bound); 270–500 Hz in published tests of such boards; 431.6 Hz dominant with a centre support, on a project-designed board only | Open for a bought board (S1-DR-12) |
| Deployed wing on hinges | ≥ 1 Hz | E-07(c), attitude control | WE 8.4 | Met with latched hinges |

*[Source: `analysis/ch08_dynamics.py`, WE 8.3, with inputs from `ch05_beams.py` and `ch06_plates.py`.]*

**Interpretation.** The wing allocation is below an octave above the system goal, which the rule would forbid. The coupled model shows why it is acceptable here: the wings are 17 % of the spacecraft's mass, their mode moves the box by only 8 % of their amplitude, and the box's own modes are more than an octave above the wing mode. The OBC board, at 139.8 Hz as a plate pinned at its four holes, sits only 14 % above the 122.5 Hz wing mode. The box barely moves in that mode and drives the board only weakly, and the allocation table would still have to carry a waiver at that value. On a board the project lays out itself, the centre support of Chapter 6 removes the issue and cuts the board's deflection by a factor of 3.7. A bought PC/104 board has four holes and no centre hole, so the requirement EOSAT-1 can place on it is a frequency: at least 200 Hz with the board mounted as in flight, shown by the supplier's test or by a low-level survey at incoming inspection. Published tests put such boards between 270 and 500 Hz (§6.4.1), which suggests the requirement can be met, and nothing yet shows it for the boards EOSAT-1 will buy.

This is recorded as design-review finding **S1-DR-12** (register in Appendix E): *the frequency allocation for the OBC boards (at least 200 Hz) was first met by a centre standoff, which a bought PC/104 board cannot take; the pinned-plate bound for a 0.100 kg board on its four holes is 139.8 Hz, and no test value exists for the boards EOSAT-1 will buy. Options: (a) require at least 200 Hz of the board supplier, mounted as in flight, and verify it at incoming inspection; (b) a stiffener frame carried on the four holes; (c) a waiver against the measured mode, with tall parts staked as in WE 7.4; (d) a centre support or an equivalent stiffener, on a board the project designs itself. Recommended: (a), with (c) as the fallback.* A mid-stack tie to the wall (§12.5.2) shortens the span of the rods and does nothing for the board's own mode, so it is not among the options.

**Verification.** The allocation flows into unit specifications as requirements verified by analysis at unit level and by unit-level sine surveys where units are tested before integration (V1). At system level it is verified by the low-level signature sweep of the protoflight test (E-04), which identifies the first modes in the test fixture, and by the correlation of Chapter 14.

### 8.6.4 Worked example 8.4: the deployed wing on its hinges

Once deployed, the wings become the most flexible part of EOSAT-1 and the attitude controller sees their modes. E-07(c) sets a goal of at least 1 Hz for the deployed wing, which keeps it about two decades above the fastest closed-loop attitude mode in `aocs.yaml` ($\omega_n = 0.08$ rad/s in FINE_POINT, 0.0127 Hz). S4, *Attitude Determination and Control*, owns this requirement and may refine it.

**Inputs.** Each wing: two panels of 0.535 kg and 209 mm span (`geometry.yaml`, `tcs.yaml`), treated as rigid (their own plate modes are tens of hertz or more, Chapter 6) and hinged in a chain from the body: a root hinge line at the body edge and a hinge line between the panels. Each hinge line, latched in the deployed position, has a rotational stiffness of 5 N·m/rad [ASSUMPTION: a latched torsion-spring hinge pair; EXTENSION S1-X8-01, to be measured on the engineering model]. The body is taken as fixed, which gives a lower bound because in orbit the body's own inertia participates.

**Method.** Two degrees of freedom: the rotation $q_1$ of the inner panel about the root and $q_2$ of the outer panel about the middle hinge. With panel mass $m$, span $L$ and moment of inertia about its own hinge $I_0 = mL^2/3$ (0.00779 kg·m²), the kinetic energy gives the mass matrix

$$\mathbf{M} = \begin{bmatrix} I_0 + mL^2 & mL^2/2 \\ mL^2/2 & I_0 \end{bmatrix}$$

(the outer panel's hinge translates by $Lq_1$), and the hinge springs give

$$\mathbf{K} = \begin{bmatrix} k_r + k_m & -k_m \\ -k_m & k_m \end{bmatrix}$$

**Results.** With 5 N·m/rad on both hinge lines the deployed wing's first two out-of-plane modes are 1.36 Hz and 9.04 Hz. The first is 107 times the attitude controller's fastest mode, meeting the 1 Hz goal. The stiffness that would put the first mode exactly at 1 Hz is 2.71 N·m/rad per hinge line (Problem 8.7).

**Check.** Making the middle hinge rigid turns the wing into one rigid 0.418 m, 1.07 kg plate on the root spring, whose frequency in closed form is $\frac{1}{2\pi}\sqrt{k/(m_w L_w^2/3)} = 1.43$ Hz. The two-degree-of-freedom model with a very stiff middle hinge gives the same 1.43 Hz.

**Interpretation.** The deployment springs of a torsion-spring hinge are soft, because they are sized to overcome friction and harness stiffness during deployment with the motorisation margins of ECSS-E-ST-33-01 (Chapter 11) and no more [ECSS-E-ST-33-01]. A wing held only by its deployment springs could have a stiffness well below 2.71 N·m/rad and a first mode below 1 Hz. A latch or a preloaded hard stop raises the stiffness to the value assumed here as long as the moment on the hinge stays below the preload, which it does for the small torques of attitude manoeuvres. The single-axis solar array drive of EOSAT-1 (`eps.yaml`, drive about body Y) adds its own torsional compliance about the wing's span axis, a different mode that S4 should include.

---

## Summary

A base-excited oscillator amplifies its input by about Q at resonance and isolates above $\sqrt2$ times its natural frequency; that single curve explains why launchers set minimum frequencies and why units are allocated frequencies an octave above their supports. Multi-degree-of-freedom models are solved as a generalised symmetric eigenproblem; their modes uncouple the equations of motion into oscillators driven through participation factors, and effective masses, which sum to the free mass, tell which modes carry interface load. Rayleigh's quotient bounds the first frequency from above and Dunkerley's formula from below. For EOSAT-1, lumped models built from the Chapter 5 and 6 stiffnesses give a first mode of 122.5 Hz along X, a wing mode with 3.157 kg of effective mass, and 290.8 Hz along Y, an imager mode. With the E-06 wing as specified, the first mode would be 13.97 Hz, below the launcher's 40 Hz minimum. The frequency allocation that follows asks for OBC boards of at least 200 Hz as mounted, which a bought PC/104 board has yet to show (S1-DR-12), and an imager bracket of at least 384.7 Hz. Latched hinges with 5 N·m/rad per hinge line put the deployed wing at 1.36 Hz, above the 1 Hz goal set by the attitude controller.

---

## Problems

**8.1** Derive the transmissibility of a base-excited SDOF system and find the frequency ratio and value of its peak for Q = 10.
*Answer:* $|T|$ as in §8.1.2; $r_{pk} = \sqrt{\sqrt{1+8\zeta^2}-1}/(2\zeta) = 0.9975$, $|T|_{pk} = 10.06$ (10.05 at $r = 1$).

**8.2** Two masses $m_1 = 2$ kg (next to the ground) and $m_2 = 1$ kg on springs $k_1 = k_2 = 10^5$ N/m in a chain. Compute the modes and effective masses by hand and check the sum.
*Answer:* 27.24 Hz and 65.76 Hz; 2.914 kg and 0.086 kg; sum 3.000 kg.

**8.3** A simply supported beam, $EI = 500$ N·m², $L = 0.6$ m, carries point masses of 0.5, 1.0 and 0.5 kg at 0.15, 0.30 and 0.45 m (beam mass neglected). Estimate $f_1$ with Dunkerley and compare with an eigen-solution.
*Answer:* Dunkerley 42.44 Hz; eigen-solution 43.59 Hz (higher modes 212.2 and 390.5 Hz); Dunkerley 2.6 % low.

**8.4** Explain why the launcher's 40 Hz requirement is stated for a fixed-base model, and what the analyst must do about the real dispenser interface.
*Answer:* fixing the base removes the uncertain interface stiffness, so the requirement depends on the payload alone and is verifiable by the payload team; the real interface is softer, so the analyst carries a margin (E-07's 100 Hz goal), bounds the boundary condition (Chapter 5, pinned and fixed) and identifies it in test.

**8.5** Allocate frequencies to five units (battery 0.60 kg, OBC 0.35 kg, TT&C 0.30 kg, AOCS 0.90 kg, propulsion 1.55 kg, the former module) under a 100 Hz system goal using the octave rule. Which allocation would you relax first, and on what evidence?
*Answer:* all at ≥ 200 Hz. Relax the lightest items first only with coupled-model evidence that their effective mass near the system mode is small and that their own random response is acceptable (Chapter 9); do not relax the propulsion module, whose mass couples strongly with the box (WE 8.1 mode 4).

**8.6** How do the modes of WE 8.1 (X) change when the propellant is spent (0.400 kg removed from the former propulsion module)?
*Answer:* the wing modes stay at 122.5 and 128.0 Hz; the coupled imager and module modes rise from 268.8 and 327.3 Hz to 271.2 and 339.5 Hz; the box mode falls from 567.4 to 554.5 Hz; the effective masses sum to 10.865 kg (free mass less 0.400 kg).

**8.7** For WE 8.4, what hinge-line stiffness gives exactly 1 Hz?
*Answer:* 2.71 N·m/rad on each hinge line.

**8.8** In WE 8.1, a supplier proposes a lighter OBC bracket that would lower the four-standoff board to 115 Hz. Using the transmissibility curve, explain the risk relative to the X model's first mode, and state what analysis you would ask for.
*Answer:* the board would sit 6 % below the 122.5 Hz mode, inside the amplification band of a Q = 10 resonance on both sides ($|T| > 2$ for $0.8 < r < 1.2$ roughly), so the board could be driven at its resonance by a base already amplified. Ask for the board to be added to the coupled model as an oscillator and its response to the random input computed by modal superposition (Chapter 9).

---

## References

Sources are listed in full in `SOURCES.md`; keys used in this chapter:

- [ECSS-E-HB-32-26] ECSS, *Spacecraft mechanical loads analysis handbook*, ECSS-E-HB-32-26A, 2013.
- [ECSS-E-ST-32-11] ECSS, *Modal survey assessment*, ECSS-E-ST-32-11C, 2008.
- [ECSS-E-ST-33-01] ECSS, *Mechanisms*, ECSS-E-ST-33-01C Rev.2, 2019.
- [EXOPOD-NOVA] Exolaunch, *EXOpod Nova User Manual*, Rev. 1.2, 2024.
- [NASA-STD-5002] NASA, *Load Analyses of Spacecraft and Payloads*, NASA-STD-5002 Rev. B, 2026.
- [SCIPY-EIGH] SciPy developers, `scipy.linalg.eigh` reference.
- [SPX-RPUG] SpaceX, *Rideshare Payload User's Guide*, Version 11, 2026.
