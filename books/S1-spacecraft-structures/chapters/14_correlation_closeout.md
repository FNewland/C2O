# Chapter 14 — Test–analysis correlation and the structural verification close-out

> **Recommended background.** Chapter 4 (the model factor $K_M$), Chapter 8 (modes and effective mass), Chapter 10 (the finite element model) and Chapter 13 (the test). ECSS-E-ST-32-11C for modal survey assessment and ECSS-E-ST-32-03C for finite element model checks; ECSS-E-ST-10-02C for verification close-out. O1, *Spacecraft Mission Operations*, receives the handover described at the end of the chapter.

After the shaker has stopped, the structural engineer holds two descriptions of the same spacecraft: the model that predicted the test, and the measurements the test produced. They never agree exactly. Correlation is the work of measuring how far apart they are, deciding whether the difference matters, and, where it does, changing the model until it describes the hardware that was tested. A correlated model earns two things. It allows the model factor of Chapter 4 to fall from 1.2 to 1.0, which raises every margin computed with it; and it becomes the model handed to everyone downstream, from the launcher's coupled loads analysis to the attitude engineers who need the deployed spacecraft's frequencies.

Then comes the close-out. Every structural requirement written in Chapter 1 has to be shown to be met, by the method promised, with evidence a reviewer can follow; the evidence goes into a verification report; and the facts that later phases need are handed over. This chapter correlates EOSAT-1's model against a synthetic test, recomputes the critical margins, closes the verification matrix as far as this book can, and writes the handover sheet for operations.

The test data in this chapter are synthetic. No EOSAT-1 has been built or shaken. The "test" is the analysis model with its joint stiffnesses changed by amounts the reader is not told until the end, plus measurement noise, which lets the chapter show the correlation and update methods with a known answer to check them against. The text says so wherever a synthetic number appears.

> **Computed for the former module.** The EOSAT-1 results of this chapter were computed before 4 December 2026 with the former monopropellant module (1.15 kg dry and 0.400 kg of propellant at z = +52 mm, 0.77 kg unallocated, 12.40 kg wet). The iodine unit of Table 1.1 is 0.82 kg dry with 0.378 kg of iodine at the same position, 1.10 kg is unallocated and the wet mass is 12.378 kg. The results concerned are WE 14.1 and WE 14.2 with Tables 14.2 and 14.3 and Figures 14.1 and 14.2, and the margins of Table 14.4 that WE 14.3 reads from Chapters 4 and 5. Rows STR-01 and STR-03 of Table 14.5 and the handover sheet of Table 14.6 already carry the iodine unit. They have not been rerun for the iodine unit and are to be read as results for the former module (finding S1-DR-14, Appendix E).

## Learning objectives

By the end of this chapter, you will be able to:

1. Compute frequency deviations, the modal assurance criterion and cross-orthogonality between test and analysis modes, and judge them against the ECSS-E-ST-32-11 criteria.
2. Update a model by adjusting uncertain parameters, recognise which parameters the test can and cannot identify, and judge whether the updated model is credible.
3. Recompute margins with the correlated model and the reduced model factor, and state what changed and why.
4. Close a structural verification matrix and write the structural content of the verification report and of the handover to AIT, launch and operations.

---

## 14.1 Why correlate

A finite element model is built from drawings and assumptions. The drawings are usually right; the assumptions are usually where the model is wrong. In a CubeSat the uncertain inputs are few and well known: the stiffness of bolted joints, the boundary condition at the rails, the stiffness of bonded or clamped panels, the effective mass and stiffness of units modelled as point masses on rigid spiders, and damping. Chapter 10's checks (ECSS-E-ST-32-03) show that a model is internally consistent: its mass is right, it has six rigid-body modes when free, it carries a unit load to its supports [ECSS-E-ST-32-03]. They cannot show that its joint stiffness is right. Only a test can.

Correlation matters first for the margins: ECSS-E-ST-32-10 applies a model factor $K_M$, typically 1.2 early in a project, to loads computed with an uncorrelated model, and allows it to fall to 1.0 when the model has been correlated with a test (Chapter 4) [ECSS-E-ST-32-10]. It matters next for the loads: the launcher's coupled loads analysis, where one is made, needs a model of the spacecraft that reproduces its interface dynamics, and a model whose fundamental frequency is 8 % off can put a resonance in the wrong place. And it matters for the record: once the flight unit flies, the correlated model is the only description of its structural dynamics that anyone has, and an anomaly in orbit is investigated with it.

---

## 14.2 Correlation metrics

### 14.2.1 Frequency deviation

The simplest comparison is frequency. For each paired mode,

$$\Delta f_r = \frac{f_{a,r} - f_{t,r}}{f_{t,r}}$$

with $f_a$ the analysis and $f_t$ the test frequency. Pairing is the step that needs care. Modes are paired by shape, because a model can predict two close modes in the wrong order and pairing by frequency rank would then compare unlike shapes. The shape comparison of 14.2.2 does the pairing.

### 14.2.2 MAC and cross-orthogonality

The modal assurance criterion compares two mode shapes $\boldsymbol{\phi}_a$ and $\boldsymbol{\phi}_t$ measured at the same degrees of freedom:

$$\mathrm{MAC}(\boldsymbol{\phi}_a, \boldsymbol{\phi}_t) = \frac{\left|\boldsymbol{\phi}_a^{\mathsf{T}}\boldsymbol{\phi}_t\right|^2}{\left(\boldsymbol{\phi}_a^{\mathsf{T}}\boldsymbol{\phi}_a\right)\left(\boldsymbol{\phi}_t^{\mathsf{T}}\boldsymbol{\phi}_t\right)}$$

It is the squared cosine of the angle between the two vectors: 1 for identical shapes, 0 for orthogonal ones, independent of scaling. It needs no model matrices, which is its strength and its weakness. Two shapes can be orthogonal as vectors of accelerometer readings without being orthogonal with respect to the structure's mass distribution, and a sparse accelerometer set can make different modes look alike.

Cross-orthogonality weights the comparison by the mass matrix. With the analysis mass matrix reduced to the measured degrees of freedom, $\mathbf{M}_r$, and both sets of shapes normalised so that $\boldsymbol{\phi}^{\mathsf{T}}\mathbf{M}_r\boldsymbol{\phi} = 1$,

$$\mathrm{XOR}_{ij} = \boldsymbol{\phi}_{t,i}^{\mathsf{T}}\,\mathbf{M}_r\,\boldsymbol{\phi}_{a,j}$$

A perfect correlation gives the identity matrix. The reduced mass matrix is usually obtained by static (Guyan) condensation of the full model to the accelerometer locations, which is exact for the static part of the motion and good for the low modes. Cross-orthogonality detects a problem that MAC can hide: two test modes that are both similar to the same analysis mode show up as a large off-diagonal term.

ECSS-E-ST-32-11 Table 5-3 gives example criteria, graded by the importance of the mode, which Table 14.1 lists [ECSS-E-ST-32-11].

**Table 14.1** — Example test–analysis correlation criteria of ECSS-E-ST-32-11C Table 5-3.

| Modes | Frequency deviation | MAC |
|---|---|---|
| Fundamental modes | < 3 % | > 0.90 |
| Modes with effective mass > 10 % | < 5 % | > 0.85 |
| Other modes | < 10 % | > 0.80 |
| Cross-orthogonality | diagonal terms > 0.90, off-diagonal terms < 0.10 | |

*[Source: ECSS-E-ST-32-11C, Table 5-3, as recorded in SOURCES.md.]*

The criteria are examples, which the project tailors in its verification plan; a CubeSat project usually adopts them as they stand.

### 14.2.3 Effective mass and interface forces

Effective mass (Appendix C.4) says how much of the spacecraft's mass each mode moves when the base shakes. In test it is measured as the ratio of the interface force to the base acceleration at resonance, when the fixture carries a force gauge or when the shaker armature current is calibrated as a force. Comparing measured and predicted effective masses, or the interface-force transfer functions directly, checks the part of the model that sets the loads, which a comparison of shapes at a few accelerometers does not. CubeSat tests rarely have force measurement; EOSAT-1's does not, and its correlation rests on frequencies and shapes.

---

## 14.3 EOSAT-1's correlation

**Worked example 14.1 — Correlating EOSAT-1's lateral model against a synthetic test**

*Inputs.* The analysis model is the lateral (X) model of Chapter 8, WE 8.1: a Timoshenko box beam with the section properties of Chapter 5 (EI = 1.93 × 10⁴ N·m², κGA = 2.04 × 10⁶ N), lumped unit masses from the E-10 layout, and oscillators for the two stowed wings (127.97 Hz, Chapter 6), the imager (300 Hz, E-13) and the propulsion module (462.5 Hz, Chapter 5, the former 1.55 kg module). Chapter 8 fixed the beam at its rail ends. Here the fixity is replaced by translational and rotational springs at each rail end, with nominal values of 5 × 10⁷ N/m and 2 × 10⁴ N·m/rad, the analyst's estimate of the rail and clamp contact in the test pod (an assumption). With the springs made rigid the model returns Chapter 8's frequencies, 122.46, 127.97, 268.79, 327.25 and 567.40 Hz, to all printed digits, which checks the implementation.

The synthetic test is the same model with four stiffnesses changed: the rail-end translational and rotational springs, the imager-bracket joint and the wing hold-downs. Its modes are "measured" at nine degrees of freedom, standing for accelerometers at five stations along the frame and on each wing, the imager and the propulsion module, with 2 % random noise on the shapes and 0.3 % on the frequencies.

*Method.* Frequency deviation, MAC and cross-orthogonality as in 14.2, with the analysis mass matrix condensed to the nine measured degrees of freedom (`analysis/ch14_correlation.py`).

*Result before update.* Table 14.2 compares the first five modes.

**Table 14.2** — EOSAT-1 lateral modes, analysis against synthetic test, before and after updating.

| Mode | Character | m_eff (%) | f test (Hz) | f analysis (Hz) | Δf (%) | MAC | Criterion | Pass | f updated (Hz) | Δf updated (%) | MAC updated |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Wings in phase with frame | 37.2 | 118.8 | 117.2 | −1.3 | 0.989 | 3 %, 0.90 | Yes | 118.9 | +0.11 | 0.999 |
| 2 | Wings in antiphase | 0.0 | 134.6 | 128.0 | −5.0 | 1.000 | 10 %, 0.80 | Yes | 134.6 | −0.06 | 1.000 |
| 3 | Frame bending | 49.8 | 202.7 | 219.2 | +8.1 | 0.977 | 5 %, 0.85 | **No** | 202.6 | −0.08 | 0.998 |
| 4 | Imager on bracket | 1.5 | 277.1 | 304.3 | +9.8 | 0.991 | 10 %, 0.80 | Yes | 277.2 | +0.02 | 0.999 |
| 5 | Propulsion module | 2.7 | 480.4 | 514.4 | +7.1 | 0.925 | 10 %, 0.80 | Yes | 480.5 | +0.02 | 0.998 |

*[Source: `analysis/ch14_correlation.py`. Test frequencies are synthetic.]*

The fundamental mode passes. The frame-bending mode, which carries half the effective mass, is 8.1 % stiff and fails the 5 % criterion. The imager mode is 9.8 % stiff, inside the 10 % allowed for a low-mass mode but only just. The largest off-diagonal cross-orthogonality term is 0.114, between modes 1 and 3, above the 0.10 limit. The model does not correlate.

The MAC values are all above 0.92 although three frequencies are 7–10 % off. MAC compares shapes, and changing a stiffness by tens of per cent changes a frequency much more than it changes a shape. A correlation judged on MAC alone would have accepted this model. Figure 14.1 shows the MAC matrices.

![Figure 14.1](figures/out/fig_s1_14_1_mac.png)

**Figure 14.1** — MAC between the synthetic test modes (T) and the analysis modes (A) of EOSAT-1's lateral model, before and after the update.

*[Source: `analysis/ch14_correlation.py`. Synthetic test data.]*

*Sanity check.* The five modes' effective masses sum to 91.3 % of the 12.40 kg (former module); the rest lies in higher modes. The pattern of deviations already points at the parameters. Modes 3, 4 and 5, which strain the rail ends and the imager joint, are 7–10 % high in the analysis, as a model with too stiff a boundary and too stiff a bracket would be. Modes 1 and 2, dominated by the wings, are low; mode 2, in which the wings move against each other with the frame still, is 5 % low, so the wing hold-downs are stiffer than modelled.

---

## 14.4 Model updating

### 14.4.1 The method

Updating changes the uncertain parameters of the model until its predictions match the test. The parameters are chosen before the update, from physical reasoning: only quantities the analyst did not know may be changed, and each change must stay within a physically credible range. Changing a material's modulus by 40 % to match a frequency produces a model that matches the test and is wrong.

With parameters $\mathbf{p}$ (here the logarithms of four stiffness scale factors, so that every factor stays positive) and measured frequencies $f_{t,r}$, a least-squares update minimises

$$J(\mathbf{p}) = \sum_r \left(\frac{f_{a,r}(\mathbf{p}) - f_{t,r}}{f_{t,r}}\right)^2$$

Mode shapes can be added to the objective, usually through $1 - \mathrm{MAC}$, but shapes measured at few points carry less information than frequencies, and the frequency-only form is standard for small structures. The sensitivity matrix $S_{rk} = \partial \ln f_r / \partial \ln p_k$, evaluated at the start, shows which parameters the measured modes can see. A column of near-zeros is a parameter the test cannot identify.

**Worked example 14.2 — Updating EOSAT-1's joint stiffnesses**

*Inputs.* The five test frequencies of Table 14.2; four parameters, the scale factors on the rail-end translational spring $k_r$, the rail-end rotational spring $k_\theta$, the imager-bracket joint $k_{im}$ and the wing hold-down $k_w$.

*Sensitivities.* Table 14.3 gives $S$ at the nominal model.

**Table 14.3** — Sensitivity of EOSAT-1's lateral frequencies to the four joint parameters, $\partial \ln f / \partial \ln k$, at the nominal model.

| Mode | $k_r$ | $k_\theta$ | $k_{im}$ | $k_w$ |
|---|---|---|---|---|
| 1 | 0.012 | 0.006 | 0.001 | 0.389 |
| 2 | 0.000 | 0.000 | 0.000 | 0.475 |
| 3 | 0.063 | 0.019 | 0.084 | 0.089 |
| 4 | 0.020 | 0.002 | 0.367 | 0.008 |
| 5 | 0.040 | 0.003 | 0.076 | 0.007 |

*[Source: `analysis/ch14_correlation.py`.]*

The wing hold-downs set modes 1 and 2, the imager joint sets mode 4, and the rail-end translational spring shares modes 3 and 5 with the imager joint. The rotational spring's largest sensitivity is 0.019: a 50 % error in $k_\theta$ moves no frequency by more than 1 %. The test cannot identify it.

*Update.* Least squares (`scipy.optimize.least_squares`) from the nominal model converges to scale factors of 0.470 on $k_r$, 0.161 on $k_\theta$, 0.803 on $k_{im}$ and 1.106 on $k_w$, with a root-mean-square frequency residual of 0.068 %. The updated model passes every criterion (Table 14.2): all deviations are below 0.12 %, every MAC is at least 0.998, and the largest off-diagonal cross-orthogonality term falls to 0.028 (Figure 14.2).

![Figure 14.2](figures/out/fig_s1_14_2_freq_corr.png)

**Figure 14.2** — Analysis against synthetic test frequencies for EOSAT-1's lateral modes, before and after the update, with the ±3, ±5 and ±10 % bands of Table 14.1.

*[Source: `analysis/ch14_correlation.py`. Synthetic test data.]*

*Check against the known answer.* The synthetic test was made with factors of 0.45, 0.40, 0.80 and 1.10. The update recovered three of the four to within 4.5 % of their true values. It returned 0.161 for the rotational spring, whose true factor is 0.40, and the frequencies cannot tell the difference, as Table 14.3 predicted.

### 14.4.2 Judging an update

Matching the test is necessary for an updated model, and three further questions decide whether to accept it.

**Are the changes physical?** A rail-end contact at half the analyst's estimate is credible: the rail-to-guide contact in a test pod is a preloaded line contact whose stiffness depends on the clamp force and the surface finish. An imager joint 20 % softer than assumed is credible for a bolted bracket with a coated faying surface. A wing hold-down 10 % stiffer than assumed is credible. None of the four changes asks a material property to move.

**Are the parameters identified?** The rotational spring was not. Its updated value is an artefact of the noise. With the other three factors held at their updated values, any factor from 0.05 to 0.4 matches every test frequency to within 0.33 %, about the 0.3 % scatter of the measurements, and even a factor of 2 stays within 2.2 %. The right response is to state that $k_\theta$ is unidentified, return it to its nominal value or bound it, and check that no result the model will be used for depends on it. For EOSAT-1 the stowed-spacecraft loads and frequencies do not, by Table 14.3; a model used to predict rail-end bending moments would, and would need a test that excites them.

**Does the updated model predict something it was not tuned to?** The cleanest check is a quantity left out of the update: the mode shapes (whose MAC improved from 0.925–0.991 to 0.998–1.000 without being in the objective), the cross-orthogonality, a sixth mode, or the response amplitudes in the random run. A model that matches only what it was fitted to has been curve-fitted.

The ECSS-E-ST-32-11 criteria apply to the updated model as they did to the original, and the correlation report records the original deviations, the parameters changed, their ranges, the result, and the checks of this section.

---

## 14.5 Final margins with the correlated model

With a correlated model, the model factor falls from 1.2 to 1.0, and the loads themselves may change because the frequencies did. For a margin of the form

$$MoS = \frac{A}{F\,L} - 1, \quad F = K_Q K_P K_M\, \mathrm{FOS}\,(K_{LD})$$

lowering $K_M$ from 1.2 to 1.0 and scaling the load by a ratio $r$ gives

$$MoS' = (1 + MoS)\,\frac{1.2}{r} - 1$$

The expression is exact for strength and buckling margins. For slip and separation margins, in which the preload enters unfactored, it is conservative: reducing the factored external load raises the available friction or the remaining clamp force as well as lowering the demand, so the true margin rises by more. Margins dominated by the maximum preload, such as the bolt-yield margin of the imager joint (Chapter 7), barely change, and are left at their Phase B values.

Elements loaded by the quasi-static factors keep $r = 1$. Elements loaded by the imager's random response change with the imager frequency. The update softened the imager joint by a factor of 0.803, so the imager's frequency on a rigid base falls from 300 Hz to 268.9 Hz; on the flat 0.04 g²/Hz plateau of the envelope, Miles' equation scales the response as $\sqrt{f_n}$, giving $r$ = 0.947.

**Worked example 14.3 — EOSAT-1's critical margins after correlation**

*Inputs.* The Phase B margins of Chapters 4 to 7 and 11, read from their scripts' outputs; $r$ from WE 14.2. The update stiffened the wing hold-downs by a factor of 1.106, which raises the stowed wing's frequency by 5.1 % and its random load by 2.5 % ($r$ = 1.025).

*Result.* Table 14.4.

**Table 14.4** — Margins of safety of EOSAT-1's critical structural elements at Phase B ($K_M$ = 1.2) and after correlation ($K_M$ = 1.0).

| Element | Source | Load | MoS, Phase B | Load ratio r | MoS, correlated |
|---|---|---|---|---|---|
| Rail-end bearing, 10 g axial (yield) | Ch. 4, WE 4.3 | QS | +35.64 | 1.000 | +42.97 |
| Rail bending, 17 g lateral X (yield) | Ch. 5, WE 5.2 | QS | +14.82 | 1.000 | +17.98 |
| Side-frame web shear, 17 g lateral X (yield) | Ch. 5, WE 5.2 | QS | +10.11 | 1.000 | +12.33 |
| Side-frame column between ribs, 10 g axial (buckling) | Ch. 5, WE 5.3 | QS | +5.93 | 1.000 | +7.32 |
| Propulsion-module strut, 10 g axial (yield) | Ch. 5, WE 5.1 | QS | +3.88 | 1.000 | +4.86 |
| −Z deck under the imager, ribbed 1.5 + 10.5 mm (yield) | Ch. 6, WE 6.4 | Imager random | +8.83 | 0.947 | +11.46 |
| Imager joint, lateral case (separation) | Ch. 7, WE 7.1 | Imager random | +1.23 | 0.947 | +1.83 (conservative) |
| Wing hinge-bracket screws, bare faying surfaces (slip) | Ch. 7, WE 7.3 | QS | +0.78 | 1.000 | +1.13 (conservative) |
| Wing hinge-bracket screws (shear, ultimate) | Ch. 7, WE 7.3 | QS | +18.60 | 1.000 | +22.52 |
| Capacitor staking bond | Ch. 7, WE 7.4 | Board random | +62.01 | 1.000 | +74.61 |
| Wing tie line, factor 2 on breaking load (no $K_M$) | Ch. 11, WE 11.2 | Wing random | +1.17 | 1.025 | +1.12 |

*[Source: `analysis/ch14_final_margins.py`; Phase B values from `analysis/out/ch04_factor_chain.json`, `ch05_beams.json`, `ch06_plates.json`, `ch07_joints.json`, `ch11_burnwire.json`.]*

*Sanity check.* Chapter 4 computed the rail-end margin with the correlated factor directly and obtained +42.97, the value in the table. Every margin computed with the ECSS chain rises. The tie line's margin falls a little, from +1.17 to +1.12, because its factor (2 on the breaking load) contains no model factor to release and the stiffer hold-downs raise its load; correlation can lower a margin as well as raise it. No margin changes sign, because none was negative at Phase B once the design decisions of Chapters 6, 7 and 11 (the twelve-point wing hold-down, the imager dowel pins, bare faying surfaces at the hinge brackets, the laced tie line) were taken.

Beyond the numbers, correlation raised most margins by a fixed 20 % of $(1 + MoS)$, which is large for the joints and irrelevant for the rails; a CubeSat's critical margins are in its joints and secondary structure, and those are where a correlated model pays. Chapter 13 also showed that the random run's interface force along Y exceeds the quasi-static strength-test force by 14 % at Q = 10. Applied to the rail in the Y case of Chapter 5, the random-derived load lowers its Phase B margin from +35.87 to +31.38, still large. For EOSAT-1's primary structure the conclusion holds whichever load governs; the point is that the verification report must name the governing load for each element and show both.

---

## 14.6 Closing the verification matrix

### 14.6.1 What closing means

A requirement is closed when the evidence promised by its verification method exists, has been reviewed, and shows compliance. ECSS-E-ST-10-02 calls the record of this the verification control document, in which each requirement has its method, the document that holds the evidence, and its status [ECSS-E-ST-10-02]. Closing by analysis means a reviewed analysis report with positive margins computed by the agreed method; closing by test means a test report whose pass criteria were met; by inspection, an inspection record; by review of design, a review record. A requirement verified by two methods closes when both are complete.

### 14.6.2 EOSAT-1's matrix

Chapter 1 wrote twelve structural requirements (STR-01 to STR-12). The accommodation analyses of Chapter 12 give rise to three more, STR-13 to STR-15, which this chapter adds to the matrix. Table 14.5 shows their status at the end of this book's analyses, and the evidence that will close the rest.

**Table 14.5** — EOSAT-1 structural verification matrix at the end of the analyses in this book.

| ID | Requirement (short form) | Method | Evidence in this book | Status | Closes with |
|---|---|---|---|---|---|
| STR-01 | Wet mass ≤ 16.0 kg | A, T | 12.378 kg, 22.6 % margin (Ch. 1; 12.40 kg and 22.5 % with the former module) | A closed; T open | Weighing of the protoflight model |
| STR-02 | CDS mass exceedance agreed with dispenser provider | R | Waiver case stated (Ch. 1) | Open | V2: written agreement |
| STR-03 | CG within ±20, ±45, ±70 mm | A, T | (0.00, −5.15, −1.07) mm; 11.4 % of Y allowance (Ch. 12 WE 12.2; (0.00, −5.14, +0.41) mm with the former module) | A closed; T open | CG measurement (Ch. 12 §12.2.5) |
| STR-04 | Envelope; protrusions within dispenser allowance | I | Wing stacks on ±X (S1-DR-01) | Open | Finding ruling; dimensional inspection |
| STR-05 | Rail alloy, hard anodise, rail-end contact | I, R | 7075-T7351, Type III (Ch. 3) | R closed; I open | Inspection and certificates at manufacture |
| STR-06 | f₁ ≥ 40 Hz; goal ≥ 100 Hz | A, T | 122.5 Hz fixed base (Ch. 8); 118.9 Hz correlated (synthetic) | A closed; T open | Protoflight survey |
| STR-07 | MoS ≥ 0 under 10 g / 17 g with Ch. 4 factors | A, T | Table 14.4, all positive; sine burst specified (Ch. 13) | A closed; T open | Sine burst at K_Q × limit |
| STR-08 | No failure or shift beyond criteria after 8.19 g rms | T | Specification and criteria (Ch. 13) | Open | Protoflight random campaign |
| STR-09 | TML ≤ 1.0 %, CVCM ≤ 0.1 % | R, I | Screening record template (Ch. 3) | Open | Database look-up per material; declared materials list |
| STR-10 | Stowed wing f₁ ≥ 100 Hz | A, T | 127.97 Hz with twelve hold-down points (Ch. 6, S1-DR-04) | A closed; T open | Protoflight survey (wing channel) |
| STR-11 | Deployables stowed until 1 800 s | R, T | Chapter 11 | Open | Functional test of the separation timer and inhibits |
| STR-12 | Wing deploys within 30 s | A, T | Mechanical deployment 0.69 s, burn-wire cut about 0.9 s (Ch. 11); fold-latch shock open (S1-DR-06) | A closed; T open | Deployment tests before and after vibration, with latch-shock measurement |
| STR-13 | Tank and lines meet ECSS-E-ST-32-02 at MDP 26.0 bar | R | Proof 32.5 / burst 39.0 bar; packaging finding (Ch. 12, S1-DR-07) | Open | Supplier qualification and acceptance data |
| STR-14 | Thrust-line offset within the allocation agreed with S4 and S5 | A | 5.16–5.47 mm vs 0.30–0.44 mm needed for wheels alone (Ch. 12, S1-DR-09) | Open, non-compliant | Layout change and burn concept; measured CG |
| STR-15 | Harness supported; connectors and RBF items accessible; alignment references provided | I | Requirements written (Ch. 12 §12.6) | Open | Inspection at integration readiness review |

*[Source: Chapters 1, 3, 6, 8, 11, 12, 13 and this chapter; `analysis/ch14_final_margins.py`.]*

Figure 14.3 summarises the matrix by method and status.

![Figure 14.3](figures/out/fig_s1_14_3_vmatrix.png)

**Figure 14.3** — EOSAT-1 structural verification matrix: status of each requirement by verification method at the end of the analyses in this book.

*[Source: Table 14.5; `figures/scripts/fig_s1_14_3_vmatrix.py`.]*

At the end of the design phase most analysis lines are closed and every test line is open, which is the right state for a protoflight project before its campaign. Three lines are open on design-review findings (STR-04, STR-13, STR-14); one of them is non-compliant as the baseline stands. A matrix in which every line read "closed" at this point would deserve suspicion.

### 14.6.3 The structural verification report

The structural verification report is the document that a review board reads to accept the structure. Its content follows from the matrix: for each requirement, the method, the evidence and the result. In practice it holds:

- the design description: configuration, materials (the declared materials list), mass properties as measured;
- the load and test-level derivation (Chapters 2 and 13) and the factor set (Chapter 4);
- the model description, its checks (Chapter 10) and the correlation report (this chapter);
- the margin-of-safety table for every element with its load case, method, allowable source and factor, recomputed with the correlated model;
- the test report: specification, as-run levels against tolerance, response data, survey comparisons against the criteria, anomalies and their dispositions;
- the verification matrix with every line's evidence referenced;
- open items, waivers and findings with their owners.

For a CubeSat the report is often thirty to sixty pages, and much of it is tables generated by the analysis scripts. Generating the tables from the same scripts that produce the numbers, as this book does, keeps the report and the analysis from drifting apart.

---

## 14.7 Handover: what AIT, launch and operations need from structures

### 14.7.1 To AIT and launch

AIT receives the torque and locking specification of every joint (Chapter 7), the integration sequence constraints (Chapter 12), the handling loads and lifting points, the test specification and its pass criteria (Chapter 13), and the remove-before-flight list. The launch provider and the dispenser supplier receive the measured mass and CG, the fixed-base first frequency (from the protoflight survey), the materials list with outgassing data, the pressurised-system data package (Chapter 12), and the random and sine-burst test reports. V1 and V2 own those deliveries; structures supplies their content.

### 14.7.2 To operations

Operations needs less from structures than AIT does, but what it needs is easily lost, because it is spread across analyses that the operations team never reads. The handover sheet collects it.

**Worked example 14.4 — EOSAT-1 structural handover sheet for operations**

*Inputs.* Chapter 12 mass properties; Chapter 8 WE 8.4 deployed-wing frequency, with a latched hinge-line stiffness of 5 N·m/rad (an assumption of that chapter); `aocs.yaml` wheel data and mode bandwidth; Chapter 11 deployment results; `prop.yaml` and the Chapter 12 tank results.

*Structural limits for slews.* The wheels can produce at most 4.0 mN·m about Z, which on the deployed spacecraft ($I_{zz}$ = 0.315 kg·m²) is an angular acceleration of 0.0127 rad/s². A deployed wing, 1.07 kg spread from 113 to 531 mm from the centreline, then carries a root bending moment of

$$M_{root} = m' \alpha \int_{r_0}^{r_1} y\,(y - r_0)\, dy = 1.11\ \mathrm{mN\,m}$$

which deflects a 5 N·m/rad hinge line by 0.22 mrad. No slew the attitude system can command loads the wings significantly, and the handover states that there is no structural limit on slew rate or acceleration.

*Flexibility.* The deployed wing's first mode is 1.36 Hz (Chapter 8), two decades above the fastest attitude-control mode (0.013 Hz, `aocs.yaml`). The attitude controller and the wing do not interact. After a slew, the wing's residual vibration decays with a time constant $1/(\zeta\omega)$, 11.7 s for an assumed structural damping ratio of 0.01, so it has fallen to 5 % within about 35 s. That is a recommendation for the imaging planner and the S4 pointing-stability budget, to be confirmed by a deployed-wing damping measurement, which is rarely made on a CubeSat and should be stated as an assumption in the operations documentation.

*Result.* Table 14.6.

**Table 14.6** — EOSAT-1 structural handover sheet for operations.

| Item | Value | Source | Use in operations |
|---|---|---|---|
| Mass, wet / dry | 12.378 / 12.00 kg (to be replaced by measured values) | `prop.yaml`; Ch. 12 | Flight dynamics, Δv, `prop.sc_mass` |
| CG, wet / dry | (0.00, −5.14, +0.41) / (0.00, −5.31, −1.31) mm | Ch. 12 WE 12.2 | Thrust-offset torque, burn planning |
| Inertia, stowed | diag(0.180, 0.150, 0.060) kg·m² configured; unit model within 3–28 % | `aocs.yaml`; Ch. 12 | Separation and detumble (LEOP-005) |
| Inertia, deployed | diag(0.442, 0.153, 0.315) kg·m² | Ch. 12; S1-DR-08 | Attitude control after LEOP-004 |
| Deployed-wing first mode | 1.36 Hz; settles to 5 % in about 35 s (ζ = 0.01 assumed) | Ch. 8 WE 8.4; this chapter | Wait before imaging after a slew |
| Slew limits from structure | None | This chapter | — |
| Wing deployment | Within 30 s of the release command; per-wing status bit, string currents and symmetry as evidence | `eps.yaml`; Ch. 11; O1 LEOP-004 | LEOP-004 checks; CTG-024 if a wing fails |
| Tank | MDP 26.0 bar; proof 32.5 bar; 6–24 bar warning, 4–26 bar alarm | Ch. 12; `s12_definitions.yaml` | Hot-case pressure may exceed the warning band (Ch. 12 §12.1.2) |
| Thrust-line offset | 5.16 mm wet to 5.47 mm dry; wheels saturate in 35–81 s of burn | Ch. 12; S1-DR-09 | Burn segmentation and momentum dumps |
| Protoflight test history | 8.19 g rms, 1 min per axis; sine burst 12.5 g axial, 21.25 g lateral | Ch. 13 | Anomaly investigation baseline |

*[Source: `analysis/ch14_handover.py`, `ch12_mass_properties.py`, `ch12_tank.py`; Chapters 8, 11, 12, 13.]*

*Sanity check.* The root moment scales as $\alpha$ times the wing's first moment about its root; doubling the wheel torque doubles it, and the wing's inertia about the spacecraft's Z axis, 0.127 kg·m², times 0.0127 rad/s² gives 1.61 mN·m, the torque needed to carry the wing round with the body, which is of the same order as the root moment and larger, as it must be, because it uses the full radius instead of the distance from the root. The settling time scales as $1/(\zeta f)$: at ζ = 0.005 it would double to about 70 s.

The operations book takes the sheet into its LEOP and routine-operations procedures. O1's wing-deployment card already confirms deployment from several pieces of evidence (status bits, string currents, generation against prediction, symmetry between wings), which matches the failure modes Chapter 11 found; what structures adds is the reason behind each check and the deployed-spacecraft properties that the attitude team needs once the wings are out.

---

## 14.8 EOSAT-1's close-out

EOSAT-1's structure leaves this book with every analysis margin positive after correlation, its test specification written, its pre-test predictions made, and fourteen design-review findings recorded against its baseline, twelve of them open. Chapter 12 found three: the propellant tank does not fit the configured module (S1-DR-07), the configured inertia tensor is the stowed one (S1-DR-08), and the thrust-line offset is beyond what the wheels can hold through a burn (S1-DR-09). The earlier chapters found the stowed-wing geometry (S1-DR-01), the unquantified dispenser shock attenuation (S1-DR-02), the mass-margin policy (S1-DR-03), the stowed-wing hold-downs (S1-DR-04), the AOCS unit's frequency below its allocation (S1-DR-05) and the fold-latch shock (S1-DR-06); the imager-mass discrepancy carried from the plan is S1-DR-10. S1-DR-07 and S1-DR-09 were closed on 4 December 2026 by the change to iodine propulsion and are kept as worked findings. December 2026 also brought S1-DR-11, the iodine thruster that is longer than body X and, if it protrudes, meets the stowed wing, and S1-DR-12, the frequency allocation of the OBC boards, which cannot rest on a centre standoff when the boards are bought. Two entries of 15 December 2026 record work that the change of module left behind: S1-DR-13, the centre of gravity that V2's launch ICD still carries, and S1-DR-14, the analyses of Chapters 4 to 14 that were computed for the former module and have not been rerun. Appendix E collects them with their options and owners.

**Verification statement.** The correlation method of this chapter is verified against a known answer: the update recovers the three identifiable parameters of the synthetic test to within 4.5 % and reproduces Chapter 8's fixed-base frequencies exactly when the rail-end springs are made rigid. The final margins are verified by recomputing the rail-end margin, which Chapter 4 computed independently with the correlated factor. The verification matrix is verified by review: every line traces to a requirement in Chapter 1 or 12 and to evidence named in the table. The handover sheet is verified by review with O1 and S4 at the operations readiness review.

## Summary

- Correlation compares a model with a test and, where they differ, updates the model; it allows the model factor to fall from 1.2 to 1.0 and gives later phases a model that describes the hardware.
- ECSS-E-ST-32-11 grades its criteria by mode importance: fundamental modes within 3 % and MAC above 0.90; modes above 10 % effective mass within 5 % and above 0.85; others within 10 % and above 0.80; cross-orthogonality above 0.90 on the diagonal and below 0.10 off it.
- MAC is insensitive to stiffness errors that move frequencies by 10 %; cross-orthogonality, which needs the mass matrix, caught EOSAT-1's coupled-mode error where MAC did not.
- Updating EOSAT-1's lateral model against a synthetic test recovered the rail-contact, imager-joint and wing hold-down stiffnesses to within 4.5 % and left the rail-end rotational stiffness unidentified, as the sensitivity matrix predicted. An unidentified parameter is reported as such.
- With the correlated model and $K_M$ = 1.0, every margin computed with the ECSS chain rises by about 20 % of $(1 + MoS)$, which matters most for the joints; a margin whose factor contains no model factor, such as the tie line's, can fall when the update raises its load.
- EOSAT-1's verification matrix at the end of design has its analysis lines closed, its test lines open, and three lines open on findings, one of them non-compliant.
- The handover to operations records the measured mass properties, the deployed-wing frequency and settling time, the absence of structural slew limits, the deployment evidence and the propulsion-related structural facts.

## Problems

1. **MAC.** Compute the MAC between $\boldsymbol{\phi}_a = (1, 2, 3)$ and $\boldsymbol{\phi}_t = (1.1, 1.9, 3.2)$, and between $\boldsymbol{\phi}_a$ and $(1, 0, -1/3)$. *Answer:* 0.997 and 0.000.

2. **Why the mass matrix.** Explain why cross-orthogonality needs the mass matrix and MAC does not, and give a situation in which MAC is above 0.9 for two different test modes against the same analysis mode. *Answer (outline):* MAC is a geometric cosine of measured vectors; true modes are orthogonal only through M; with few accelerometers, two modes whose motion differs mainly at unmeasured points look alike, and XOR's off-diagonal term exposes it.

3. **Two-degree-of-freedom update.** A 10 kg mass on a spring $k_1$ carries 1.1 kg on a spring of 3.9 × 10⁶ N/m. The model uses $k_1$ = 4.0 × 10⁷ N/m; the test measures a first mode of 250.0 Hz. Find the updated $k_1$. *Answer:* the model gives 262.4 Hz; the updated $k_1$ is 3.36 × 10⁷ N/m (scale 0.840).

4. **Criteria.** A mode with 22 % effective mass correlates with MAC 0.82 and a frequency deviation of 6 %. Does it meet Table 14.1? What would you do next? *Answer:* no on both counts (0.85 and 5 % required); check the pairing with cross-orthogonality, look for a local joint or boundary parameter that the mode is sensitive to, update, and if the shape still disagrees, add accelerometers or a targeted test.

5. **Margin with K_M = 1.0.** A bracket has a Phase B ultimate margin of +0.15 with $K_M$ = 1.2 under quasi-static load. Recompute it with the correlated model if the loads do not change, and if the correlated model raises the bracket's load by 8 %. *Answer:* +0.38; +0.28.

6. **Identifiability.** In WE 14.2 the rotational spring was not identified. Propose a measurement during the protoflight campaign that would identify it, and explain why. *Answer (outline):* a pair of accelerometers near each rail end, measuring rotation through differential translation in the frame-bending mode, or a fixture survey with a different rail preload; either adds data sensitive to $k_\theta$.

7. **Acceptance data package.** Draft the structural section of EOSAT-1's acceptance data package: list the documents, the measured values, and the open items. *Answer (outline):* as §14.6.3 and Table 14.6, with STR-02, -04, -13 and -14 as open items with owners.

8. **Settling.** The measured damping of the deployed wing turns out to be ζ = 0.004. Recompute the time for the wing's residual vibration to fall to 5 % after a slew. *Answer:* 1/(0.004 × 2π × 1.36) = 29.3 s time constant; 3 time constants about 88 s.

## References

- [ECSS-E-ST-10-02] ECSS, *Space engineering — Verification*, ECSS-E-ST-10-02C Rev.1, 1 February 2018. https://ecss.nl/standards/active-standards/engineering/
- [ECSS-E-ST-32] ECSS, *Space engineering — Structural general requirements*, ECSS-E-ST-32C Rev.1, 15 November 2008. https://ecss.nl/standard/ecss-e-st-32c-rev-1-structural-general-requirements/
- [ECSS-E-ST-32-03] ECSS, *Space engineering — Structural finite element models*, ECSS-E-ST-32-03C, 31 July 2008. https://ecss.nl/wp-content/uploads/standards/ecss-e/ECSS-E-ST-32-03C31July2008.pdf
- [ECSS-E-ST-32-10] ECSS, *Space engineering — Structural factors of safety for spaceflight hardware*, ECSS-E-ST-32-10C Rev.2 Corr.1, 1 August 2019, clause 4.1.4.2. https://ecss.nl/wp-content/uploads/2019/09/ECSS-E-ST-32-10C_Rev.2-Corr.1(1August2019).pdf
- [ECSS-E-ST-32-11] ECSS, *Space engineering — Modal survey assessment*, ECSS-E-ST-32-11C, 31 July 2008, Table 5-3. https://ecss.nl/wp-content/uploads/standards/ecss-e/ECSS-E-ST-32-11C31July2008.pdf
- [GEVS] NASA GSFC, *General Environmental Verification Standard*, GSFC-STD-7000B, 28 April 2021. https://standards.nasa.gov/sites/default/files/standards/GSFC/B/0/gsfc-std-7000b_signature_cycle_04_28_2021_fixed_links.pdf
- [SCIPY-EIGH] SciPy developers, `scipy.linalg.eigh`, SciPy v1.18.0 manual. https://docs.scipy.org/doc/scipy/reference/generated/scipy.linalg.eigh.html
