# Chapter 1 — Structures in the life of a spacecraft

> **Recommended background.** *Concurrent Spacecraft Design* (D1), Chapter 12 §12.1 (CubeSat structure, rails, first margin of safety and fundamental frequency), Chapter 8 (budgets and Table 8.4 mass margins) and Chapter 14 (verification). Second-year mechanics of materials. The standards met most often in this chapter are ECSS-E-ST-32C Rev.1 (structural general requirements) and ECSS-E-ST-10-02C Rev.1 (verification), both free from ecss.nl after registration.

EOSAT-1 spends about three years in orbit and a few minutes on a rocket, and the structure is designed mostly for the few minutes. That imbalance shapes the structural engineer's job. The loads that size a CubeSat frame arrive during the climb to orbit, while the requirements that make the frame awkward to design (rail flatness, centre of gravity, the space left for harness, the paths that carry heat from the radio to a radiator) stay with the spacecraft for its whole life. A structure that survives launch but bends the imager out of alignment, or that blocks the wing hinge, or that cannot be opened again at the integration bench, has failed in a way no stress calculation shows.

This chapter sets out what the structure of a small spacecraft has to do, introduces EOSAT-1's structure as the example carried through the book, shows how structural requirements are written so that someone can verify them, and places the structural engineer's deliverables in the ECSS project phases. It ends by comparing a parametric mass estimate from the SpaceCDF design tool with the bottom-up breakdown that a real design produces, because the gap between them teaches what a parametric rule leaves out.

## Learning objectives

By the end of this chapter, you will be able to:

1. List the functions of primary structure, secondary structure and mechanisms on a 6U CubeSat and trace EOSAT-1's load paths from each unit to the rail ends
2. Write structural requirements (strength, stiffness, mass, envelope, centre of gravity, materials, interfaces) in verifiable form, each with a verification method
3. Place the structural deliverables (load cycles, analysis reports, test plan, correlation report) in ECSS phases A to D and at the reviews from SRR to AR
4. Explain the difference between design by test and design by analysis, and why CubeSat projects rely on a protoflight test
5. Compare a parametric (SpaceCDF) structure estimate with a bottom-up breakdown and explain the difference

---

## 1.1 What the structure does

### 1.1.1 Carry loads, provide stiffness, hold alignment

The first job of a spacecraft structure is to carry every load the spacecraft meets without breaking, yielding or losing a unit. For EOSAT-1 the loads come from the launcher (steady acceleration, low-frequency transients, random vibration transmitted through the dispenser, shock from separation events), from the dispenser itself (rail clamping, the push of the ejection spring), from the ground (lifting, transport, the vibration test) and, much more gently, from orbit (thermal gradients, the wing deployment, the thruster). Chapter 2 quantifies the launch and dispenser loads. The common feature is that each unit's inertia load must find its way, through brackets, fasteners and panels, to the points where the spacecraft touches the dispenser.

The second job is stiffness. A structure can be strong enough and still unacceptable because it is too flexible. The launcher's user's guide forbids elastic modes below 40 Hz in a fixed-base analysis of the payload, so that the payload does not couple with the launcher's own low-frequency dynamics [SPX-RPUG]. Inside the spacecraft, a flexible bracket amplifies the random vibration its unit feels; a 300 Hz imager mount with a dynamic amplification of ten sees a response ten times the input at resonance, and a flimsier mount at a lower frequency sees more. Stiffness requirements are therefore expressed as minimum natural frequencies, and they often size a CubeSat structure before strength does.

The third job is to hold geometry. EOSAT-1's imager must point within the attitude system's error budget, its star trackers must stay aligned with the imager boresight, and the thruster's line of action must pass close to the centre of gravity so that each burn does not tumble the spacecraft. The propulsion configuration gives the thrust offset as 5.0 mm, which produces a disturbance torque of 1.65 mN·m at beginning-of-life thrust (`prop.yaml`). That number is a structural requirement in disguise: the frame, the propulsion module mount and the mass distribution together set it.

### 1.1.2 Provide interfaces

Most of the decisions a structural engineer makes concern interfaces. The external interface is fixed by the CubeSat Design Specification (CDS) and by the dispenser: four rails along the deployment axis, a minimum rail-end contact area, rail material and surface treatment, and the envelope the spacecraft may occupy [CDS-14.1; EXOPOD-NOVA]. Internally, the structure provides the mounting faces for every unit, the routes and tie-down points for the harness, the thermal paths that carry dissipated power to the radiating faces, the access that integration needs, and the attachment points for the deployables and their hold-down devices.

Thermal interfaces deserve mention here because they are easy to forget. EOSAT-1's thermal model in `tcs.yaml` treats the 3.2 kg structure as one node with a heat capacity of 896 J/(kg·K), the specific heat of aluminium 6061, and every unit is coupled to it. Bolt preload, contact area and the choice of interface filler set those couplings. A structural change that alters a joint changes the thermal model too, which is one reason the structural and thermal engineers work from the same configuration (S2, *Spacecraft Thermal Control*).

### 1.1.3 Primary, secondary and tertiary structure; mechanisms

Engineers divide structure by the loads it carries.

- **Primary structure** carries the spacecraft's total inertia load to the launch interface. On EOSAT-1 this is the frame: four rails and the side members and end rings that tie them into a box. If the primary structure fails, the spacecraft is lost and may damage the dispenser and its neighbours.
- **Secondary structure** carries only its own load and that of the units mounted on it, and transfers that load to the primary structure: internal decks, unit brackets, the propulsion module's mounting plate, the body panels that carry solar cells.
- **Tertiary structure** is the small hardware: harness clamps, connector brackets, cable tie bases. Its failure rarely threatens the spacecraft but often produces the loose part that shorts a board or jams a mechanism.
- **Mechanisms** are structure that moves: EOSAT-1's two double-deployable solar wings with their hinges, the hold-down and release devices that keep them stowed, the burn-wire release of the UHF antenna, and the wing drive.

ECSS-E-ST-32 applies its requirements across all of these, and the factors of safety of Chapter 4 differ between them mainly through the local design factor for joints and the special treatment of pressurised hardware [ECSS-E-ST-32; ECSS-E-ST-32-10]. Mechanisms follow their own standard, ECSS-E-ST-33-01, which Chapter 11 uses [ECSS-E-ST-33-01].

---

## 1.2 EOSAT-1's structure

### 1.2.1 Envelope, mass and the unit layout

EOSAT-1 is a 6U CubeSat with a body of 100 × 226 × 366 mm in its X, Y and Z axes (`geometry.yaml`). The deployment axis, along which the rails run and the dispenser ejects the spacecraft, is body Z. In orbit, −Z points at the Earth and carries the imager aperture; +Z carries the star trackers, the GPS antenna and a patch antenna. The configured dry mass is 12.0 kg and the iodine load 0.378 kg, so the wet mass at beginning of life is 12.378 kg (`prop.yaml`; NUMBERS H1.1). Until 4 December 2026 EOSAT-1 carried an LMP-103S monopropellant module with 0.400 kg of propellant and a wet mass of 12.40 kg.

That wet mass exceeds the 12.00 kg the CDS gives as the typical maximum for a 6U by 0.378 kg (3.2 %). The CDS allows a larger mass by agreement with the dispenser provider [CDS-14.1, 2.2.10], so the book adopts a SpaceX rideshare in an Exolaunch EXOpod Nova slot fitted for 6UXL rails `[EXTENSION E-01]`. The EOSAT-1 body length of 366 mm matches the Nova 6UXL rail length of 365.9 mm, and the Nova manual allows 16.0 kg in that slot [EXOPOD-NOVA], so EOSAT-1 has a 22.6 % margin to its dispenser limit (16.0 − 12.378)/16.0 (22.5 % with the former module; NUMBERS H1.4). The series baseline treats the CDS exceedance as a waiver to be agreed with the launch provider and taught openly; Section 1.3 writes it into a requirement, and V2, *Launch Interfaces and Procurement*, owns the agreement.

The two documents name EOSAT-1's length differently. The drawings of the CDS give 366.0 mm as the rail length of every 6U and 12U CubeSat and 340.5 mm as that of a 3U, with a general tolerance of ±0.1 mm [CDS-14.1, Appendix B, drawings CDS-14-004, CDS-14-007 and CDS-14-008]. Exolaunch designates 340.5 mm as the standard rail length for 3U, 6U and 12U and 365.9 mm, with a tolerance of ±0.5 mm, as the XL length [EXOPOD-NOVA, Table 1]. EOSAT-1 at 366.0 mm is therefore a standard 6U in the CDS's terms and a 6UXL in its dispenser's, and other providers attach other lengths to "XL". An interface document gives the length in millimetres with its tolerance and names the document the figure comes from. Appendix D, Table D.2, sets the CDS and Nova figures side by side for each size.

The configuration fixes some positions and leaves others free. The imager sits on the −Z centreline (`geometry.yaml` payload position at z = −0.183 m, the −Z face). The thruster sits at the centre of the −X face and thrusts along +X. The star trackers are on +Z. Everything else is the structural designer's choice, and S1 places the units as in Table 1.1 `[EXTENSION E-10]`, which reproduces the configured thrust offset: the layout gives a centre of gravity at (0.0, −5.1, +0.4) mm wet, 5.2 mm from the thrust line against the 5.0 mm in `prop.yaml` (NUMBERS H1b.1, H1b.4).

**Table 1.1** — EOSAT-1 unit layout used throughout this book. Body frame origin at the geometric centre. Masses from `tcs.yaml` and `prop.yaml`; positions from E-10.

| Item | Mass (kg) | Centroid (x, y, z) mm | Reason for position |
|---|---|---|---|
| Structure (frame, decks, harness, fasteners) | 3.20 | (0, 0, 0) | Symmetric frame |
| Unallocated dry mass | 1.10 | (0, 0, 0) | Held at the centre until allocated (0.77 kg plus the 0.33 kg the iodine unit saves) |
| Body panels ±X, ±Y, +Z, −Z | 0.42, 0.42, 0.19, 0.19, 0.12, 0.15 | face centres | Cells on five faces, radiator on −Z |
| Solar wings, stowed (two) | 1.07 each | symmetric pair | See the finding in §1.2.2 |
| Imager | 1.10 | (0, 0, −95) | On the −Z centreline, 176 mm long |
| Propulsion unit (iodine thruster), dry + iodine | 0.82 + 0.378 | (0, 0, +52) | 96 × 96 × 113 mm unit above the imager; thrust axis +X, exit plane on −X (S1-DR-11) |
| Battery | 0.60 | (0, −75, −90) | Side bay beside the imager |
| OBC stack | 0.35 | (0, +75, −90) | Side bay beside the imager |
| TT&C | 0.30 | (0, +75, +100) | Near the zenith patch |
| AOCS suite | 0.90 | (0, −75, +100) | Wheels; trackers on +Z |

*[Source: `sim/configs/eosat1/subsystems/tcs.yaml`, `prop.yaml`, `geometry.yaml`; EOSAT1_EXTENSIONS.md E-10; NUMBERS H1b; iodine unit 1.2 kg wet (ThrustMe NPT30-I2 brochure, via S5), 0.82 kg dry by estimate]*

Chapters 4, 5, 8, 10, 13 and 14, and single values in Chapters 11 and 12, were computed with the former module in this position (1.15 kg dry plus 0.400 kg propellant, 0.77 kg unallocated, 12.40 kg wet). Each of them says so where the numbers appear, and finding S1-DR-14 (Appendix E) lists the tables and figures to be refreshed when the analyses are next run; the wet mass is 0.18 % lower now, and Chapter 12 already uses the iodine unit.

![Figure 1.1](figures/out/fig_s1_01_1_exploded.png)

**Figure 1.1** — EOSAT-1 structural schematic: four rails and three decks, the units at their E-10 centroids, and the two stowed wing stacks drawn exploded from the ±X faces. Unit boxes are schematic; their centroids are those of Table 1.1.

The 3.2 kg structure node of `tcs.yaml` is described in its comment as the 6U frame, rails, mounting decks, brackets and harness. Its mass is 26.7 % of the dry mass, of which the frame and rails alone are about 10.0 % (Section 1.2.4). The figure is high compared with a bare commercial 6U frame because the node also carries harness, fasteners and decks, which a catalogue frame mass leaves out.

### 1.2.2 A finding on the stowed wings

The layout extension E-10 places the stowed wings on the ±Y faces, offset 10 mm outward. Drawing Figure 1.1 shows a problem with that placement. Each wing panel is 209 × 342 mm (`geometry.yaml`, matching the EnduroSat 6U double-deployable array [ENDUROSAT-6UDSA]), while the ±Y faces of EOSAT-1 are 100 mm wide and 366 mm long. A 209 mm panel cannot lie flat on a 100 mm face. It fits the ±X faces, which are 226 × 366 mm, and the commercial array it is modelled on stows that way on a 6U: the wing hinges at the edge where an X face meets a Y face, the two panels fold flat over the X face, and on deployment they swing out to extend along ±Y as `geometry.yaml` describes.

The design-review consequence is limited for this chapter, because both placements are symmetric: the centre of gravity of Table 1.1 does not change when the stowed wings move from y = ±123 mm to x = ±55 mm. Other consequences matter later. The stowed stacks cover the cells on the ±X body panels, which carry 0.060 m² of cells each (`geometry.yaml`), so the power available before wing deployment is lower than the configured body-panel area suggests; that belongs to S3, *Spacecraft Power Systems*, and O1's LEOP chapter. The 10 mm stack thickness on the ±X faces must fit the protrusion envelope that the EXOpod Nova manual allows beyond the rail faces, which Chapter 11 checks. The stowed inertia tensor changes slightly (Chapter 12).

This is recorded as design-review finding **S1-DR-01** (register in Appendix E): *E-10 stowed-wing position is geometrically impossible on the ±Y faces; wings stow on ±X. Options: (a) amend E-10 to place the stacks on ±X, with no change to the centre of gravity; (b) keep ±Y and choose a narrower, three-fold wing, which changes the wing design of S3 and the deployed geometry. Recommended: (a).* This book uses option (a) from here on, and keeps Table 1.1's masses unchanged.

### 1.2.3 Load paths from units to rails

A load path is the chain of parts and joints through which a unit's inertia force reaches the launch interface. Tracing it is the first analysis any structural engineer does on a new layout, before any number is computed, because a missing link (a deck attached on only two edges, a bracket that relies on a connector to hold it) is a design error that no amount of later analysis repairs.

In a dispenser, EOSAT-1 touches the outside world only through its rails. Along the deployment axis the four rail ends bear on the dispenser door at one end and the pusher plate at the other, so axial load leaves the spacecraft as bearing stress on the 6.5 × 6.5 mm minimum rail-end areas [CDS-14.1]. Across the axis, the rails sit in the dispenser's guide rails, and the EXOpod Nova clamps them with a rail clamping force of 1 431 to 4 365 N for a 6U, which removes the gaps that would otherwise let the spacecraft rattle [EXOPOD-NOVA §4.2.1]. Chapter 2 explains how these contacts transmit the launch environment, and Chapter 5 how the rails behave as beams between them.

> **Worked example 1.1 — Load path of the imager**
>
> **Inputs.** Imager mass 1.10 kg (`tcs.yaml` payload node). Quasi-static limit load factors 10 g along the deployment axis and 17 g lateral `[EXTENSION E-02]`, from the SpaceX rideshare guide's factors for dispensers carrying CubeSats [SPX-RPUG, Table 4-1]. The imager is mounted on a machined bracket fixed to the −Z deck by four M3 fasteners `[EXTENSION E-13]`. Wet mass 12.378 kg (12.40 kg with the former module). Phase B factor chain of Chapter 4: yield multiplier 1.65 and ultimate multiplier 1.875 on limit load (NUMBERS H6.2).
>
> **Method.** Draw a free-body diagram of each part in turn (Figure 1.2 shows the result for both cases), replace the unit by its inertia force $F = m\,n\,g_0$ applied at its centre of gravity, and follow the force through each joint to the rails. Treat the four fasteners as sharing the load equally (a first pass; Chapter 7 adds the overturning moment and the joint stiffness).
>
> **Axial case, 10 g along Z.**
>
> $$F_{ax} = m\,n_{ax}\,g_0 = 1.10 \times 10 \times 9.80665 = 107.9\ \mathrm{N}$$
>
> The bracket carries this force in compression or tension (depending on the sign of the load) to its four fasteners, 27.0 N each, which put it into the −Z deck as four point loads. The deck bends between its edge fasteners and passes the load to the frame side members, which carry it as shear to the four rails. The rails then deliver the whole spacecraft's axial load to the dispenser door or pusher plate through their ends:
>
> $$F_{sc,ax} = 12.378 \times 10 \times 9.80665 = 1\,213.9\ \mathrm{N}$$
>
> or 303.5 N on each rail end, a bearing stress of 7.18 MPa on 6.5 × 6.5 mm (1 216.0 N, 304.0 N and 7.20 MPa with the former 12.40 kg).
>
> **Lateral case, 17 g in the X-Y plane.**
>
> $$F_{lat} = 1.10 \times 17 \times 9.80665 = 183.4\ \mathrm{N}$$
>
> Now the four fasteners carry 45.8 N each in shear, plus a tension–compression couple from the moment of the force about the bracket foot, because the imager's centre of gravity stands about 88 mm above the deck. The deck carries the load in its own plane as shear to its edge fasteners and on to the frame. The rails bend between their supports and push sideways on the dispenser guide rails, 2 067.2 N for the whole spacecraft.
>
> **Design loads.** With the Phase B chain, the imager interface must be designed for 178.0 N axial and 302.6 N lateral at yield, and 202.3 N and 343.8 N at ultimate.
>
> **Sanity check.** The imager is 8.9 % of the wet mass, so its axial load should be 8.9 % of the spacecraft's 1 213.9 N, which it is (107.9 N). The rail-end stress with the former 12.40 kg, 7.20 MPa, equals NUMBERS H6.7, computed independently in the baseline script. The quasi-static loads are small for a part this size; Chapter 9 shows that random vibration gives the imager a 3σ equivalent load of 444 N (NUMBERS H5.4), 2.42 times the lateral limit load and 1.29 times the lateral design ultimate load computed here, so the quasi-static case does not size this joint.
>
> *[Source: analysis/ch01_mass_breakdown.py; NUMBERS_ch01 N1.6–N1.12]*

![Figure 1.2](figures/out/fig_s1_01_2_loadpath.png)

**Figure 1.2** — Load paths from the imager to the dispenser for the axial (left) and lateral (right) quasi-static cases, with the limit forces of Worked example 1.1.

Every joint crossed is a place where the load concentrates and where the model is least certain; the local design factor of Chapter 4 applies at joints for that reason, and Chapter 7 is devoted to them. The lateral path also runs through the deck in its own plane, where a thin plate is stiff, while the axial path bends the deck out of plane, where it is flexible. The −Z deck carrying a 1.1 kg imager is therefore a stiffness problem along Z, and Chapter 6 sizes it as a plate.

### 1.2.4 The structural mass breakdown

The configuration gives EOSAT-1's structure as one 3.2 kg node. A structural engineer needs it split into parts that can each be designed, weighed and tracked, and S1 proposes the split of Table 1.2 `[EXTENSION E-08]`.

**Table 1.2** — Structural mass breakdown of the 3.2 kg `structure` node `[EXTENSION E-08]`.

| Part | Mass (kg) | Basis |
|---|---|---|
| Frame and rails | 1.20 | Inside the 0.916–1.94 kg range for standard 6U structures [NASA-SOA-6, Table 6-1] |
| Internal decks and brackets | 0.80 | Three decks and unit brackets, machined 6061-T6 |
| Fasteners, inserts and standoffs | 0.35 | About 3 % of dry mass, the SpaceCDF parametric rule |
| Harness and connectors | 0.60 | 5 % of dry mass |
| Hinges, HDRMs and snubbers not in the wing mass | 0.10 | Allowance |
| Balance mass and miscellany | 0.15 | Allowance |
| **Total** | **3.20** | Equals the `tcs.yaml` node |

*[Source: EOSAT1_EXTENSIONS.md E-08; NASA-SOA-6; design/packages/spacecdf-common physics/structures.py]*

Adding the other nodes of `tcs.yaml` gives 11.23 kg against the configured dry mass of 12.0 kg, so 0.77 kg of dry mass is carried by no node (NUMBERS H1.5–H1.6). The comment on the structure node says it is the 12 kg budget minus every unit, which would make it 3.97 kg; the configured 3.2 kg contradicts that rule, so the gap is real. The series baseline asks every volume to show it as a mass-accounting finding, and this book shows it as "unallocated" in Figure 1.3. Chapter 4 asks whether 0.77 kg is enough to cover the mass margins a project at CDR should hold, and finds that it is not.

![Figure 1.3](figures/out/fig_s1_01_3_massbreakdown.png)

**Figure 1.3** — EOSAT-1 dry mass by item (left), with the 0.77 kg that no thermal node carries shown as unallocated, and the E-08 split of the 3.20 kg structure node (right).

---

## 1.3 Structural requirements

### 1.3.1 Where the requirements come from

A CubeSat's structural requirements come from four places, and the first three are customer documents that the team does not write.

- **The CubeSat Design Specification** sets the envelope, rail dimensions and material, rail-end contact, mass and centre-of-gravity limits for each form factor, outgassing limits and the requirement to test to the launch provider's levels [CDS-14.1].
- **The launcher's user's guide** sets the quasi-static load factors, the sine, random and shock environments, the minimum natural frequency and the test levels for the chosen launch [SPX-RPUG].
- **The dispenser manual** sets the rail length, the mass and centre-of-gravity limits in its slot, the clamping force, the tip-off rates and the dispenser's own advice on analysis and test [EXOPOD-NOVA].
- **The mission** adds what only this spacecraft needs: the imager alignment, the thrust-line offset, the wing deployment time, the stowed and deployed frequencies that the attitude system can live with.

Where two documents overlap, the stricter governs, unless the project agrees otherwise in writing with the document's owner. EOSAT-1's mass is the case in point: the CDS figure of 12.00 kg is exceeded and the dispenser figure of 16.0 kg is met, so the requirement is written against the dispenser and the CDS exceedance becomes a recorded agreement.

### 1.3.2 Writing verifiable structural requirements

A requirement is useful only if someone can show that it is met. The test of a well-written structural requirement is whether two engineers, given the requirement and the evidence, would agree on pass or fail. That needs a subject, a measurable criterion with units, the conditions under which it applies, and, attached to it, the verification method and level. ECSS-E-ST-10-02 recognises four methods: test, analysis, review of design and inspection, with demonstration counted within test in some programmes [ECSS-E-ST-10-02]. The letters ATIR (analysis, test, inspection, review of design) are used in this book and in D1.

Compare two versions of the same intent:

- *"The structure shall be stiff enough to survive launch."* Survive is undefined, stiff enough has no number and no boundary condition, and no test can show compliance.
- *"With the spacecraft fixed at its four rails, the first elastic natural frequency shall be at least 40 Hz. Verification: analysis (fixed-base modal analysis, Chapter 10) and test (low-level sine survey on the shaker, Chapter 13)."* Every term can be checked.

Common faults in structural requirements are a missing boundary condition (a frequency without saying how the spacecraft is held), a factor of safety stated without saying which load it multiplies, a material named instead of a property ("shall be made of 7075" when the need is a strength and a stress-corrosion class), and a requirement that is a design solution in disguise. Each of the problems at the end of this chapter asks you to repair one.

### 1.3.3 The EOSAT-1 structural requirement set and its verification matrix

> **Worked example 1.2 — EOSAT-1 structural requirements with verification methods**
>
> **Inputs.** CDS Rev. 14.1, SpaceX rideshare guide v11, EXOpod Nova manual Rev. 1.2, the EOSAT-1 configuration and the S1 extensions E-01 to E-13.
>
> **Method.** For each source clause that constrains the structure, write a requirement with a number, a condition and a verification method; assign the level (unit, subsystem, spacecraft) at which it is verified; note the current status from the analyses in this book.
>
> **Result.** Table 1.3.
>
> **Sanity check.** Every requirement has at least one method and every number traces to a source or an extension. Four requirements need a test that only the protoflight model can provide (STR-06, STR-08, STR-10 and STR-12), which is the case for the protoflight test of Section 1.4.3.

**Table 1.3** — EOSAT-1 structural requirements and verification matrix (A analysis, T test, I inspection, R review of design).

| ID | Requirement | Source | Method | Status in this book |
|---|---|---|---|---|
| STR-01 | Wet mass at launch ≤ 16.0 kg | EXOPOD-NOVA Table 1; E-01 | A (budget), T (weighing) | 12.378 kg, margin 22.6 % (H1.4: 12.40 kg, 22.5 % with the former module) |
| STR-02 | Wet mass above the CDS 6U typical maximum (12.00 kg) to be agreed in writing with the dispenser provider | CDS 2.2.10 | R | Open; owner V2 |
| STR-03 | Centre of gravity within ±20, ±45, ±70 mm of the geometric centre in X, Y, Z | CDS Table 2 mapped to body axes (H1b.3) | A, T (CG measurement) | (0.0, −5.2, −1.1) mm (Chapter 12; former module (0.0, −5.1, +0.4) mm, H1b.1) |
| STR-04 | Body envelope 100 × 226 × 366 mm; protrusions only within the dispenser's allowed envelope | CDS; EXOPOD-NOVA | I | Stowed wing stacks to be checked (S1-DR-01) |
| STR-05 | Rails of a CDS-listed aluminium alloy, hard anodised on contact faces; rail-end contact ≥ 6.5 × 6.5 mm | CDS 2.2.12, 2.2.13 | I, R | 7075-T7351, Type III anodise (E-09, Ch. 3) |
| STR-06 | First elastic mode, fixed at the rails, ≥ 40 Hz; design goal ≥ 100 Hz | SPX-RPUG §4.1.1; E-07 | A, T | Ch. 8, 10, 13 |
| STR-07 | Positive margin of safety at yield and ultimate under the quasi-static limit loads 10 g axial and 17 g lateral, with the factors of Chapter 4 | E-02; ECSS-E-ST-32-10 | A | Rail ends MoS 35.6 (Ch. 4) |
| STR-08 | No structural failure, loosening or change of natural frequency beyond the test-specification criterion after protoflight random vibration at 8.19 g rms, 1 min per axis, 3 axes | E-03 | T | Ch. 13, 14 |
| STR-09 | Non-metallic materials with TML ≤ 1.0 % and CVCM ≤ 0.1 % | CDS 2.1.7 | R, I | Ch. 3 |
| STR-10 | Each stowed wing, first mode ≥ 100 Hz | E-07 | A, T | Unsupported panel 47.6 Hz (H4.5); hold-downs sized in Ch. 6 |
| STR-11 | Deployables remain stowed until the separation timer (1 800 s) expires | `simulation.yaml`; CDS | R, T (functional) | Ch. 11 |
| STR-12 | Each wing deploys and latches within 30 s of the release command | `eps.yaml` `wing_deploy_time_s` | T | Ch. 11 |

*[Source: CDS-14.1; SPX-RPUG; EXOPOD-NOVA; EOSAT1_EXTENSIONS.md; NUMBERS H1, H1b, H4]*

The table is the seed of the structural verification matrix that Chapter 14 closes. It states margins where they are known and leaves the others open; at Phase B most lines should still be open, and a matrix marked compliant throughout at that stage has usually not been checked against any analysis.

---

## 1.4 The structural engineer in the project

### 1.4.1 The ECSS-E-ST-32 process through phases A to D

ECSS-E-ST-32 sets the general requirements for structures over the life cycle: the structural design must be shown to satisfy its requirements under all load cases, the verification approach must be defined early and agreed with the customer, models used for verification must themselves be checked, and test results must close the loop [ECSS-E-ST-32]. The standard does not prescribe a schedule; the project's phases do. Figure 1.4 maps the structural work onto the ECSS phases used by D1 and D2.

![Figure 1.4](figures/out/fig_s1_01_4_phases.png)

**Figure 1.4** — Structural deliverables across ECSS phases A to D and the reviews that close each phase (schematic).

In **Phase A** the structural engineer estimates the structure's mass, chooses the concept (machined frame, sheet-metal frame or a commercial frame) and flags any configuration that cannot meet the launcher's frequency requirement. The SpaceCDF estimate of Section 1.5 belongs here. The phase ends with the preliminary requirements review (PRR).

**Phase B** produces the first loads cycle: limit loads from the launcher guide, the factors of safety, the structural requirement specification and the verification approach, including the model philosophy. Preliminary analyses size the main members and check the frequencies with hand methods and a first finite element model. The system requirements review (SRR) freezes the requirements; the preliminary design review (PDR) checks that the design can meet them with margin.

**Phase C** refines everything. The finite element model grows to represent each unit and joint, the margins of safety are computed for every part and joint, and the test specification is written. A second loads cycle, using the updated model, confirms or revises the loads. The critical design review (CDR) releases the design for manufacture.

**Phase D** builds, tests and correlates. The protoflight model is vibration-tested, the test results are compared with predictions, the model is updated, and the final margins are reported against the correlated model. The qualification review (QR) and acceptance review (AR) close the verification and release the spacecraft for shipment. The structural engineer then hands to operations the facts operators will need: the deployment sequence and its constraints, the expected telemetry signatures, and the structural limits that apply in orbit, such as the maximum rate at which the wings may be driven (O1, *Spacecraft Mission Operations*, Chapter 14).

### 1.4.2 Reviews and deliverables

Each review asks the structural engineer for a defined set of documents, listed in Table 1.4. The names vary between organisations, while the content stays much the same.

**Table 1.4** — Structural deliverables by review for a CubeSat project (tailored from the ECSS process; a university team may combine documents).

| Review | Structural deliverables | Typical CubeSat form |
|---|---|---|
| PRR (end of Phase A) | Structure concept, mass estimate, launch options | Section of the feasibility report |
| SRR (Phase B) | Structural requirement specification with verification methods | Table 1.3 in the requirements document |
| PDR (end of Phase B) | Loads specification, factor set, preliminary analysis report, model philosophy, test plan outline | Analysis memo with hand calculations and a first FE model |
| CDR (end of Phase C) | Detailed analysis report with all margins, FE model and check report, test specification, mass properties report | Report plus model files and the MoS table |
| QR / AR (Phase D) | Test reports, test–analysis correlation report, final margins, verification close-out | Test report, correlation memo, completed matrix |

*[Source: ECSS-E-ST-32; ECSS-E-ST-10-02; D1 Chapter 16]*

The loads specification and the FE model check report are easy to underrate. The loads specification states, once, every load case and factor the analyses use, so that two analysts working on the same spacecraft cannot use different numbers. The FE model check report shows that the model passed the checks of ECSS-E-ST-32-03 (rigid-body modes, unit-load equilibrium, mass and centre of gravity) before anyone believed its results [ECSS-E-ST-32-03]; Chapter 10 performs them.

### 1.4.3 Model philosophy

The model philosophy is the decision about which physical models of the spacecraft are built and what each one is tested for. The common patterns are the following.

In the **qualification plus flight model** approach, a qualification model (QM) identical to the flight design is tested at qualification levels, which exceed the expected environment by a margin, and is then retired; the flight model is tested at acceptance levels, which equal the expected environment. The flight hardware never sees the higher levels, and the margin is demonstrated on hardware that will not fly.

In the **protoflight** approach, a single model is tested at qualification levels for acceptance durations and then flies. ECSS-E-ST-10-03 sets the protoflight levels for a space segment element as qualification amplitudes with reduced durations: for random vibration, the maximum predicted environment plus 3 dB for one minute per axis [ECSS-E-ST-10-03, Table 6-6]. GEVS takes the same position [GEVS, Table 2.2-2].

In **design by analysis** (also called analysis-only verification), no structural test is run, and the structure must carry much larger factors of safety, which Chapter 4 quantifies. ECSS and GEVS both allow it for hardware where a test is impractical, and both penalise it.

The series baseline adopts a protoflight model for EOSAT-1, with engineering models for the avionics and no separate QM. That is the choice almost every CubeSat project makes, because building and testing a second spacecraft costs as much as the first and the schedule rarely allows it. The cost of the choice is that the flight unit carries the test history, so any anomaly found in test is a flight concern, and that the test levels must be chosen so that the protoflight test demonstrates margin without fatiguing the flight unit. EOSAT-1's protoflight random level is the envelope of the maximum predicted environment plus 3 dB and the GEVS workmanship spectrum, 8.19 g rms (NUMBERS H3.5; `[EXTENSION E-03]`); Chapter 2 derives it and Chapter 13 turns it into a test.

The engineering model for the avionics allows board-level vibration tests to find workmanship faults before the boards go into the flight unit. A structural engineering model (a frame with mass dummies) is cheap, and many CubeSat teams find it the best money they spend: a mass-dummy vibration run tells you whether the frame's first mode is where the model says, a year before the flight hardware exists.

---

## 1.5 From parametric estimate to bottom-up design

In Phase A there is no design to weigh, so the structure's mass is estimated from rules derived from previous spacecraft. The SpaceCDF design tool used with D1 implements such a rule for CubeSats in `estimate_structure_mass`: a catalogue mass for a commercial frame of the right form factor, plus 3 % of dry mass for fasteners and standoffs, plus a small allowance per deployable panel. For larger spacecraft it uses a structure fraction instead.

> **Worked example 1.3 — Parametric estimate against the bottom-up breakdown**
>
> **Inputs.** EOSAT-1 dry mass 12.0 kg (`prop.yaml`), class "nano", two deployable panels. SpaceCDF function `estimate_structure_mass` in `design/packages/spacecdf-common/src/spacecdf_common/physics/structures.py`, imported and run by `analysis/ch01_mass_breakdown.py`. Bottom-up breakdown of Table 1.2.
>
> **Method.** Run the function and compare its parts with the corresponding parts of Table 1.2.
>
> **Result.** The function selects a 6U frame and returns frame 0.70 kg, fasteners 0.36 kg and mechanisms 0.08 kg, total 1.14 kg, a structure fraction of 9.5 %. It also returns an empirical first natural frequency of 90 Hz for a spacecraft below 20 kg. The `structure` node of the configuration carries 3.20 kg, 2.81 times the parametric total.
>
> The comparison has to be like for like. The parametric total covers the frame, fasteners and mechanisms; the matching bottom-up parts (frame and rails 1.20 kg, fasteners 0.35 kg, hinges and snubbers 0.10 kg) sum to 1.65 kg. The remaining 1.55 kg of the structure node (decks and brackets, harness and connectors, balance mass) has no counterpart in the parametric rule.
>
> **Sanity check.** The fastener terms agree closely (0.36 kg parametric, 0.35 kg bottom-up) because E-08 adopted the same 3 % rule. The frame terms differ by 0.50 kg: the rule uses 0.70 kg for a catalogue 6U frame, while E-08 uses 1.20 kg, inside the 0.916–1.94 kg range NASA's State of the Art report gives for standard 6U structures [NASA-SOA-6]. A catalogue frame mass of 0.70 kg sits below that range.
>
> *[Source: analysis/ch01_mass_breakdown.py; NUMBERS_ch01 N1.13–N1.18]*

A parametric rule is only as good as the definition of what it covers, and this one covers a bare frame. Harness alone is 0.60 kg on EOSAT-1, half a frame. Decks and brackets are 0.80 kg. A team that carried 1.14 kg into Phase B would discover 1.5 kg of growth at PDR and would blame the designers for it. The fix is to state, beside the estimate, the list of items it excludes and to carry an explicit allowance for each, which is what the maturity margins of D1 Table 8.4 are for when applied honestly.

The same function hides a second scope question. SpaceCDF's `launch_loads("falcon_9")` returns 6.0 g axial and 2.0 g lateral, which are load factors of the kind a primary payload sees at its separation plane. A CubeSat in a dispenser on a rideshare plate sees much higher quasi-static factors, 10 g and 17 g in the SpaceX guide [SPX-RPUG, Table 4-1], because the plate and dispenser amplify the launcher's motion. Chapter 2 explains why. In Phase A, a parametric tool's defaults encode an assumption about the mission, and the structural engineer must check that assumption before using its output.

---

## 1.6 Verification statement for this chapter

The results of this chapter are verified as follows. The mass and centre-of-gravity figures are verified by analysis now (the scripts named in each worked example, with the independent checks of NUMBERS_ch01) and will be verified by test when the protoflight model is weighed and its centre of gravity measured (STR-01, STR-03). The load paths are verified by review of design at PDR, using free-body diagrams of each part, and later by the finite element model's unit-load check, which must show every unit's load arriving at the rails (Chapter 10). The requirement set is verified by review at SRR. Finding S1-DR-01 is closed by an editor's ruling on E-10.

---

## Summary

The structure of a small spacecraft carries loads, provides stiffness and holds geometry, and it supplies every mechanical, thermal and electrical mounting interface. Primary structure carries the whole spacecraft's load to the launch interface; secondary structure carries units to the primary structure; mechanisms are structure that moves. On EOSAT-1 the primary structure is a 6U frame whose four rails are the only contact with the dispenser: axial load leaves through 6.5 mm rail ends and lateral load through the clamped rail faces.

EOSAT-1's wet mass of 12.378 kg exceeds the CDS 6U typical figure and fits an EXOpod Nova 6UXL slot with 22.6 % margin. Its structure node is 3.20 kg, split in this book into frame, decks, fasteners, harness and allowances; 1.10 kg of dry mass is carried by no node and is shown as unallocated. Drawing the stowed configuration showed that the 209 mm wing panels can stow only on the 226 mm ±X faces (S1-DR-01).

Structural requirements come from the CDS, the launcher guide, the dispenser manual and the mission, and each must carry a measurable criterion, a condition and a verification method. The structural engineer's deliverables follow the ECSS phases from a Phase A estimate to the Phase D correlation report. CubeSats use a protoflight model because a second spacecraft is unaffordable, which makes the choice of test levels a design decision. A parametric mass rule is useful in Phase A only with a clear statement of what it excludes; SpaceCDF's rule covers 1.14 kg of EOSAT-1's 3.20 kg structure node.

---

## Problems

1. **Battery load path.** The battery (0.60 kg, Table 1.1) sits in the side bay at (0, −75, −90) mm on a bracket with four fasteners. For the 17 g lateral case, compute the limit inertia force and the shear per fastener assuming equal sharing, then list in order every part and joint the load crosses before it reaches the dispenser. Which joint would you expect to have the largest uncertainty, and why?
   *Answer: 100.0 N; 25.0 N per fastener; bracket fasteners, side-bay deck, deck edge fasteners, frame side member, rails, rail faces to guide rails. The deck edge joints, whose stiffness and load sharing depend on preload and fit.*

2. **Repair the requirements.** Rewrite each in verifiable form, with a verification method: (a) "The frame shall be light." (b) "The spacecraft shall be stiff." (c) "Bolts shall have a factor of safety of 1.5." (d) "The rails shall be made of 7075-T6." (e) "The wings shall deploy reliably."
   *Answer guide: (a) a mass allocation in kg with the margin policy; (b) a minimum first frequency with the boundary condition; (c) the load the factor multiplies and the standard; (d) a property and a stress-corrosion class, with 7075-T6 rejected on stress-corrosion grounds (Chapter 3); (e) a deployment time, a latch-confirmation telemetry and a test count.*

3. **Inspection only.** Which requirements of Table 1.3 can be verified by inspection alone? Justify each and say what record the inspection produces.
   *Answer: STR-04 and the rail part of STR-05 (dimensional inspection, anodise certificate); none of the strength, stiffness or deployment requirements.*

4. **Imager mass finding.** Recompute EOSAT-1's wet mass, centre of gravity and margin to the 6UXL limit if the imager has the datasheet mass of 1.26 kg instead of 1.10 kg (S1-DR-10), keeping its centroid. Is the CDS centre-of-gravity box still met? What fraction of the 0.77 kg unallocated mass does the change consume?
   *Answer: 12.56 kg; CG (0.0, −5.1, −0.8) mm, inside the box (Z uses 1.1 % of its ±70 mm allowance); margin 21.5 %; 20.8 % of the unallocated mass.*

5. **Parametric rule at 12U.** Run `estimate_structure_mass(24.0, "nano")` and list its terms. Using the like-for-like comparison of Worked example 1.3, which items would you add to make the estimate a credible Phase A structure mass for a 24 kg 12U with propulsion and two wings?
   *Answer: frame 1.20 kg, fasteners 0.72 kg, mechanisms 0.08 kg, total 2.00 kg; add decks and brackets, harness (about 5 % of dry mass), balance mass and any propulsion mounting.*

6. **Model philosophy for a university team.** A team has one flight unit, money for one vibration campaign and an avionics engineering model. Draw the model philosophy, name the test each model sees and the level, and state what risk the team accepts. How would a mass-dummy frame change the plan?
   *Answer guide: protoflight model at MPE + 3 dB enveloped by workmanship (EOSAT-1: 8.19 g rms), EM boards at workmanship level; risk of flight-unit damage or test-induced fatigue accepted; a mass-dummy frame run early measures the first mode and de-risks the protoflight test.*

7. **The −Z deck.** List three structural functions of EOSAT-1's −Z deck beyond carrying the imager's load.
   *Answer guide: it ties the rails together at that station and stiffens the frame in shear; it provides the thermal path from the imager to the −Z radiator panel; it holds the alignment of the imager to the frame and so to the star trackers on +Z.*

8. **Thrust-line offset.** The thrust offset of 5.0 mm in `prop.yaml` gives a disturbance torque of 1.65 mN·m at 0.33 N. What offset would double the torque, and through which structural tolerances (name three) could a build reach it?
   *Answer: 10.0 mm; thruster mounting position, propulsion-module bracket position, and unit mass and position errors that move the centre of gravity.*

---

## References

1. ECSS, *Space engineering — Structural general requirements*, ECSS-E-ST-32C Rev.1, ECSS Secretariat, ESA-ESTEC, 15 November 2008. [ECSS-E-ST-32]
2. ECSS, *Space engineering — Structural factors of safety for spaceflight hardware*, ECSS-E-ST-32-10C Rev.2 Corr.1, 1 August 2019. [ECSS-E-ST-32-10]
3. ECSS, *Space engineering — Structural finite element models*, ECSS-E-ST-32-03C, 31 July 2008. [ECSS-E-ST-32-03]
4. ECSS, *Space engineering — Mechanisms*, ECSS-E-ST-33-01C Rev.2, 1 March 2019. [ECSS-E-ST-33-01]
5. ECSS, *Space engineering — Verification*, ECSS-E-ST-10-02C Rev.1, 1 February 2018. [ECSS-E-ST-10-02]
6. ECSS, *Space engineering — Testing*, ECSS-E-ST-10-03C Rev.1, 31 May 2022. [ECSS-E-ST-10-03]
7. NASA Goddard Space Flight Center, *General Environmental Verification Standard (GEVS)*, GSFC-STD-7000B, 28 April 2021. [GEVS]
8. The CubeSat Program, Cal Poly SLO, *CubeSat Design Specification*, Rev. 14.1, 9 February 2022. [CDS-14.1]
9. Space Exploration Technologies Corp., *Rideshare Payload User's Guide*, Version 11, August 2026. [SPX-RPUG]
10. Exolaunch GmbH, *EXOpod Nova User Manual*, Revision 1.2, June 2024. [EXOPOD-NOVA]
11. NASA Small Spacecraft Systems Virtual Institute, *State-of-the-Art of Small Spacecraft Technology*, Chapter 6 "Structures, Materials, and Mechanisms", 2026 edition. [NASA-SOA-6]
12. EnduroSat, *6U Deployable Solar Array*, product page and datasheet, accessed 2026-12-01. [ENDUROSAT-6UDSA]
13. D. Miller and J. Keesee, *16.851 Satellite Engineering*, MIT OpenCourseWare, Fall 2003 (cited for context only). [MIT-16.851]
14. Further reading (closed): T. P. Sarafin (ed.), *Spacecraft Structures and Mechanisms: From Concept to Launch*, Microcosm/Kluwer. No content drawn. [SARAFIN-SSM]
