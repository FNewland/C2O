# Appendix E — Register of design-review findings

Where the analysis of a chapter exposed a problem in EOSAT-1's baseline, the chapter presented it as a design-review finding, with the analysis behind it and the options open to the project, and did not correct the baseline in the text. This register collects every finding of the volume under its final identifier of the form S1-DR-nn, which the series baseline prescribes for cross-volume references. The chapters were drafted in parallel and first recorded their findings under provisional numbers. The final identifiers are now used throughout the chapters, and Table E.1 keeps the provisional numbers so that the drafting records (the per-chapter CHANGES files) can still be traced.

A finding is closed by a ruling of the editor (for findings against the shared baseline) or by the owning volume's design decision, recorded with its date. "Recommended" gives the option the chapter recommended; it is not a ruling.

## E.1 Identifier map

**Table E.1** — Provisional and final identifiers of S1's design-review findings.

| Final ID | Provisional ID(s) | Chapter(s) where recorded | Short title |
|---|---|---|---|
| S1-DR-01 | S1-DR-01 (Ch. 1); S1-DR-21 (Ch. 6) | 1, 6; used in 8, 10, 11, 12 | Stowed wings cannot lie on the ±Y faces |
| S1-DR-02 | S1-DR-02 | 2; 9, 13 | Dispenser shock attenuation not quantified |
| S1-DR-03 | S1-DR-03 | 4 | Configured dry mass holds less than the CDR mass margin |
| S1-DR-04 | S1-DR-22 | 6; 8, 9, 11, 14 | Four hold-down points leave the stowed wing at 14 Hz |
| S1-DR-05 | S1-DR-32 | 10 | AOCS unit mode below its frequency allocation |
| S1-DR-06 | S1-DR-31 | 11 | Fold-latch shock of the wing hinge |
| S1-DR-07 | S1-DR-12 | 12 | Tank volume does not fit the 1U propulsion module (former module; closed 2026-12-04) |
| S1-DR-08 | S1-DR-13 | 12; formalises E-15 | Configured inertia tensor is the stowed tensor |
| S1-DR-09 | S1-DR-14 | 12; 14 | Thrust-line offset exceeds the wheels' momentum authority over a burn (former module; closed 2026-12-04) |
| S1-DR-10 | E-14 (plan) | Plan; 1 and 4 (problems), 4 and 9 (text) | Imager mass in the configuration below the datasheet |
| S1-DR-11 | — (raised 2026-12-04) | 12; 11 | Iodine thruster (113 mm) longer than the 100 mm body X |
| S1-DR-12 | — (raised 2026-12-15) | 8; 6, 12 | Board frequency allocation rests on a centre standoff that a bought board cannot take |
| S1-DR-13 | — (raised 2026-12-15) | 1, 12; V2 Chapter 4 | V2's launch ICD carries the former module's centre of gravity |

*[Source: chapters 1–14 and `EOSAT1_EXTENSIONS.md`; provisional numbers as recorded in the per-chapter CHANGES files on 2026-12-01; final identifiers applied in the chapters at the review of 2026-12-03.]*

Two further consistency notes in `EOSAT1_EXTENSIONS.md` are not findings: E-16 (the simulator's 14 °/s separation rate against the dispenser's 10 °/s, conservative, no change; Chapter 11 computes both) and the series baseline's unallocated-mass item, which S1-DR-03 takes up.

## E.2 The findings

### S1-DR-01 — Stowed wings cannot lie on the ±Y faces

*Finding.* Extensions E-06 and E-10 place each stowed wing as a 10 mm stack on a ±Y face, which is 366 × 100 mm. Each panel is 209 × 342 mm (`geometry.yaml`, matching the commercial array the configuration cites), so it cannot lie flat on that face. It fits the 226 × 366 mm ±X faces, hinged at the edge where an X face meets a Y face, and deploys outward along ±Y as `geometry.yaml` describes.

*Analysis.* Geometry of the configured envelope and panel (Chapter 1 §1.2.2, Chapter 6 §6.5.2, Chapter 11 Figure 11.1). The CG is unchanged because both placements are symmetric; the stowed inertia changes (Chapter 12).

*Consequences.* The stowed stacks shade the ±X body cells until deployment (S3, O1); the −Y wing's stack covers the thruster and the UHF dipole on −X, so the antenna cannot deploy before the wing (Chapter 11 recommends making the order a flight-software constraint as well as a procedure constraint; S7, S8, O1); the hold-down points bear on the ±X walls, whose windows must leave solid lands (Chapter 6); the stack thickness must fit the dispenser's protrusion allowance (STR-04).

*Options.* (a) Amend E-10 to place the stacks on ±X, with no change to the CG; (b) keep ±Y and choose a narrower, three-fold wing, which changes S3's wing design and the deployed geometry.

*Recommended.* (a), adopted by this volume from Chapter 1 on (proposed amendment in `analysis/EXTENSIONS_ch01.md`). *Owner.* Editor (E-10); S3, S7, S8 and O1 for the consequences.

### S1-DR-02 — Dispenser shock attenuation not quantified

*Finding.* E-05 runs no system-level shock test, on the argument that the dispenser attenuates the launcher's interface shock. The open documents do not quantify that attenuation. The launcher's guide lists the test as advised for a containerised CubeSat and does not accept analysis alone or similarity as qualification [SPX-RPUG, §6.1 and Table 6-2; to be checked against the guide], so the decision not to test needs the evidence of the options below.

*Analysis.* At the imager's 300 Hz mode the unattenuated interface SRS (RPUG Table 4-5, Q = 10) is 159.9 g, giving 1 724 N on the 1.10 kg imager against its 444 N random 3σ load, a ratio of 3.88 (Chapter 2, WE 2.4; Chapter 9, WE 9.4).

*Options.* (a) Obtain the dispenser supplier's measured shock transfer data and show the attenuated SRS at the CubeSat rails below the random equivalent; (b) apply the distance-and-joint attenuation method of ECSS-E-HB-32-25 and document it as analysis; (c) size the imager bracket and fasteners for the unattenuated SRS with the ultimate factor; (d) require the imager supplier's unit-level shock qualification to envelope the interface SRS.

*Recommended.* (a), with (d) as the fallback. *Owner.* V2 (supplier data), S1.

### S1-DR-03 — Configured dry mass holds less than the CDR mass margin

*Finding.* The configured dry mass of 12.0 kg holds 0.77 kg above the summed thermal-node masses, against 1.794 kg of margin that the series mass policy (D1 Table 8.4) requires at CDR.

*Analysis.* With the margins, the predicted dry mass is 13.024 kg and the predicted wet mass 13.424 kg, 16.1 % below the 16.0 kg allocation of the EXOpod Nova 6UXL slot (15.0 % with S1-DR-10) (Chapter 4, WE 4.4).

*Options.* (a) State in the configuration that 12.0 kg is the current best estimate plus 0.77 kg unallocated, and hold the margins against the 15.6 kg dry allocation, with no change to any simulated value; (b) raise the configured dry mass to about 13.0 kg, which changes the Δv, inertia, power and thermal models across volumes; (c) reduce the current best estimate by design or by earlier measurement.

*Recommended.* (a), with the editor deciding whether the series baseline should state the margin policy against the dispenser allocation. *Owner.* Editor; D2.

### S1-DR-04 — Four hold-down points leave the stowed wing at 14 Hz

*Finding.* With the E-06 construction (1.6 mm FR-4, four hold-down points per wing) the stowed panel's first mode is 13.98 Hz, below the 40 Hz launcher minimum (RPUG §4.1.1) and the 100 Hz goal of E-07; in the system model the spacecraft's first mode is then 13.97 Hz.

*Analysis.* Plate frequencies by Rayleigh–Ritz with point constraints and by finite differences (Chapter 6, WE 6.3, Table 6.1); system modes (Chapter 8, WE 8.1).

*Options.* (a) FR-4 on twelve points in a 3 × 4 grid (127.97 Hz); (b) an aluminium honeycomb substrate (0.3 mm faces, 5 mm core) on six points (267.3 Hz); (c) thicker FR-4 (5.94 mm for four points); (d) a composite stack; (e) a waiver of the frequency goal, which the launcher minimum does not allow at 14 Hz.

*Recommended.* (a) or (b); the volume carries (a) as its baseline from Chapter 8 on (proposed amendment S1-X6-03, editor ruling needed). Chapter 11 designs the twelve-point hold-down (two hinges and ten snubbers per wing, laced tie line). *Owner.* S1, with S3 for the wing.

### S1-DR-05 — AOCS unit mode below its frequency allocation

*Finding.* Chapter 8 allocates every unit carried by the box at least 200 Hz, an octave above the 100 Hz system goal. In the finite element model the AOCS unit (0.90 kg, including the wheels) on the 3 mm plain +Z deck and the −Y wall has its first mode at 191.5 Hz on the nx = 10 mesh and 184.9 Hz on the finest, carrying 0.97 kg of effective mass in Y.

*Analysis.* CalculiX modal analysis of the EOSAT-1 shell model with mesh convergence (Chapter 10, WE 10.3).

*Options.* (a) Make the +Z deck a ribbed plate like the −Z deck (Chapter 6 gives the 12 mm ribbed deck as 0.133 kg against 0.156 kg for a 3 mm plain plate); (b) add a strut from the unit's bracket to the +Y wall; (c) accept after a coupled random analysis shows the wheels' interface levels within their qualification.

*Recommended.* (a), applied to both plain decks, which also raises the TT&C and propulsion-module modes. *Owner.* S1, with S4 for the wheel qualification levels.

### S1-DR-06 — Fold-latch shock of the wing hinge

*Finding.* With springs sized to the ECSS-E-ST-33-01 motorisation rule, the outer fold of each wing reaches 25.6 rad/s and its latch absorbs 0.56 J, about six times the root latch's energy.

*Analysis.* Two-panel multibody deployment model checked by an energy balance and a closed form (Chapter 11, WE 11.3). With the 5 N·m/rad latched stiffness assumed in Chapter 8 the overtravel is 27°; with a 50 N·m/rad stop the peak latch torque is 7.5 N·m, a 1.5 kN contact force at a 5 mm latch radius.

*Options.* (a) Reduce the fold spring's stored energy at constant end torque; (b) add a damper at the fold; (c) a compliant stop with a positive lock, qualified by test; (d) release sequencing.

*Recommended.* (a) and (c), verified by the latch-shock measurement that ECSS-E-ST-33-01 requires. *Owner.* S1 (mechanisms), V1 (deployment tests).

### S1-DR-07 — Tank volume does not fit the 1U propulsion module

*Finding.* The configured 560 cm³ tank (`prop.yaml`) does not fit a conventional metallic pressure vessel inside the configured 1U propulsion module.

*Analysis.* A sphere of 560 cm³ is 102.3 mm in diameter, wider than the 100 mm spacecraft; in a clear envelope of about 90 × 90 × 80 mm the largest sphere holds 268 cm³ and the largest cylinder with hemispherical heads 318 cm³. A flat-walled conformal tank needs 3.20 mm titanium walls at the 39.0 bar design burst pressure (0.638 kg) unless its walls are tied by internal ligaments (Chapter 12, WE 12.1; MDP 26.0 bar, E-C12-1).

*Options.* (a) A conformal, additively manufactured titanium tank with internal ligaments, qualified by the supplier through ECSS-E-ST-32-02 clause 4.3.2.2; (b) grow the module to about 1.5U in Z and recheck the CG and the imager's accommodation; (c) reduce the propellant load, which the Δv budget cannot absorb.

*Recommended.* (a). *Owner.* S5, with S1 for the module interface.

### S1-DR-08 — Configured inertia tensor is the stowed tensor

*Finding.* The `aocs.yaml` tensor, diag(0.180, 0.150, 0.060) kg·m², labelled "with deployed wings", describes the stowed spacecraft. The deployed spacecraft has 2.46 times its $I_{xx}$ and 5.26 times its $I_{zz}$.

*Analysis.* Uniform-box comparison (NUMBERS H2.1, E-15) and a unit-level model whose shell and solid idealisations bracket the configured stowed values (Chapter 12, WE 12.2): stowed (0.197, 0.159, 0.077) and (0.174, 0.141, 0.064) kg·m²; deployed (0.442, 0.153, 0.315) kg·m².

*Options.* (a) Use the measured stowed tensor before launch and a computed deployed tensor after LEOP-004 (simulator change); (b) keep the configured tensor for training and state the difference in the operations documentation; (c) measure the stowed tensor on the protoflight model and decide then.

*Recommended.* (c), then (a). *Owner.* S4 and the simulator owner; S1 supplies the measured stowed values.

### S1-DR-09 — Thrust-line offset exceeds the wheels' momentum authority over a burn

*Finding.* The configured 5.0 mm CG offset from the thrust line (`prop.yaml`; 5.16–5.47 mm with the E-10 layout) accumulates 6–8 times the wheels' Z momentum authority over a single burn.

*Analysis.* Torque 1.70 mN·m at beginning of life and 0.74 mN·m at end of life, within the 4.0 mN·m torque authority; Z momentum authority 0.060 N·m·s, saturated in 35 s (BOL) to 81 s (EOL); a 490 s disposal burn accumulates 0.365 N·m·s and a 300 s BOL burn 0.509 N·m·s. Holding attitude on wheels alone needs an offset below about 0.30–0.44 mm, which a CG measurement cannot demonstrate (Chapter 12, WE 12.3).

*Options.* (a) Segment each burn below the saturation time, with momentum dumps between segments; (b) rebalance the layout so the wet and dry CGs bracket the thrust line (for example by exchanging the battery and OBC sides), trim with the 0.15 kg balance allowance of E-08, and accept segmented burns for the residual; (c) thrust-vector control or a second thruster, for which the 1U module (S1-DR-07) has no room.

*Recommended.* (b) to reduce the offset to the 1–2 mm a measured CG supports, with (a) as the operations concept. *Owner.* S1 (layout and CG control), S4 (momentum management), S5 (burn plan), O1 (procedures).

### S1-DR-10 — Imager mass in the configuration below the datasheet

*Finding.* `eps.yaml` and `tcs.yaml` give the imager 1.1 kg, citing the Simera Sense TriScape100 as its mass and envelope analogue; the current product page gives 1.26 kg (±5 %) [SIMERA-TRISCAPE100].

*Analysis.* The 0.16 kg difference would consume about a fifth of the 0.77 kg unallocated mass, lower the margin to the 6UXL allocation from 22.5 % to 21.5 % before margins and from 16.1 % to 15.0 % with them (Chapter 4), and raise the imager's random interface load in proportion to its mass (Chapter 9).

*Options.* (a) Keep 1.1 kg and record the imager as an analogue whose mass is a requirement on the payload supplier; (b) update the configuration to 1.26 kg and rerun the dependent numbers across volumes.

*Recommended.* The plan kept 1.1 kg (configuration wins) and asked for a ruling. *Owner.* Editor; P1.


### S1-DR-11 — Iodine thruster longer than the bus in body X

*Finding (4 December 2026).* The NPT30-I2-class unit that replaced the LMP-103S module is 96 × 96 × 113 mm (ThrustMe brochure); mounted on the −X face and firing along +X, its 113 mm runs along the 100 mm body-X dimension. *Options.* (a) Mount along body Z or Y and turn the thrust line with it; (b) protrude through −X into the dispenser's allowed volume, checked by V2; (c) a shorter configuration from the supplier.

*Addition (15 December 2026).* Option (b) meets the stowed −Y wing, whose 10 mm stack lies over the −X face (S1-DR-01; Chapter 11 §11.3). It needs either a cut-out in both stowed panels, with a new hold-down analysis and less cell area, or a stack raised over the unit, whose outer face is then 13 + 10 = 23 mm from the −X rail plane, 92 % of the 25.0 mm protrusion allowance used for MEC-08 before brackets and tolerances.

*Status.* Open; Chapter 12 §12.7. *Owner.* S1, with S3 (wing), V2 (dispenser) and S5 (thruster).

### S1-DR-12 — Board frequency allocation rests on a centre standoff that a bought board cannot take

*Finding (15 December 2026).* Chapter 8 allocates the OBC boards at least 200 Hz and first met the allocation with a centre standoff. A bought PC/104 board has four asymmetric mounting holes and no centre hole (PC/104 specification; ISO 17981), so the centre support exists only on a board the project lays out itself.

*Analysis.* A 0.100 kg board of PC/104 outline pinned at its four holes has its first mode at 139.8 Hz with a 3σ centre deflection of 0.499 mm; with a fifth support the dominant mode is at 431.6 Hz (Chapter 6, WE 6.1). The pinned plate is a lower bound: it leaves out the clamping at the spacers and the stack connector along one edge. Published tests of such boards report 270 to 500 Hz [BRUMMITT-2010; second-hand, to be confirmed]. No test value exists for the boards EOSAT-1 will buy.

*Options.* (a) Require at least 200 Hz of the board supplier, mounted as in flight, and verify it by a low-level survey at incoming inspection; (b) a stiffener frame carried on the four holes; (c) a waiver against the measured mode, with tall parts staked (Chapter 7, WE 7.4); (d) a centre support or equivalent stiffener, on a board the project designs itself.

*Recommended.* (a), with (c) as the fallback. *Owner.* S1, with S6 (board procurement) and V1 (incoming inspection).

### S1-DR-13 — V2's launch ICD carries the former module's centre of gravity

*Finding (15 December 2026).* This volume's wet centre of gravity is (0.0, −5.2, −1.1) mm since the iodine unit (NUMBERS H1b.1; requirement STR-03 in Chapter 1). V2 fills its launch ICD, its Chapter 4 and its Figure 4.1 with (0.0, −5.1, +0.4) mm, the value of extension E-10 for the former module. The layout table of E-10 in `EOSAT1_EXTENSIONS.md` still lists that module (1.15 kg dry, 0.40 kg of propellant) and gives the same former result. V2 records the disagreement as V2-DR-23.

*Analysis.* The two values differ by 0.1 mm in Y and 1.5 mm in Z, against allowances of ±45 mm and ±70 mm, so the centre of gravity stays inside the box with either. No new calculation was made for this entry.

*Options.* (a) Bring the E-10 table to the iodine unit and pass the current values to V2; (b) leave both until the mass and centre of gravity close (S1-DR-10) and pass one value then.

*Status.* Open; neither volume's text has been changed. *Owner.* S1 (value), V2 (ICD line).

## E.3 Status summary

Table E.2 gives the status of each finding, the requirement it affects and the activity it blocks.

**Table E.2** — Status of S1's design-review findings at the end of drafting.

| Final ID | Status | Affected requirement (Ch. 1, 12, 14) | Blocks |
|---|---|---|---|
| S1-DR-01 | Adopted in this volume; editor ruling on E-10 pending | STR-04 | Envelope inspection |
| S1-DR-02 | Open | — (E-05) | Decision not to run the advised shock test |
| S1-DR-03 | Open | STR-01 | Mass margin statement at CDR |
| S1-DR-04 | Design adopted (twelve points); editor ruling on S1-X6-03 pending | STR-10, MEC-02 | Stowed-wing survey criteria |
| S1-DR-05 | Open | STR-06 (allocation) | +Z deck design |
| S1-DR-06 | Open | STR-12, MEC-06 | Latch design and deployment test |
| S1-DR-07 | Closed 2026-12-04 (iodine unit has no tank) | STR-13 | Propulsion module procurement |
| S1-DR-08 | Open | — (handover to O1, S4) | Attitude control after LEOP-004 |
| S1-DR-09 | Closed 2026-12-04 (0.0051 N·m·s per arc) | STR-14 | Burn concept, layout |
| S1-DR-10 | Open | STR-01, STR-03 | Mass and CG closure |
| S1-DR-11 | Open | STR-13, MEC-08 | Thruster mounting, dispenser protrusion (V2), stowed-wing stack (S3) |
| S1-DR-12 | Open | STR-06 (allocation) | Board procurement specification; incoming inspection |
| S1-DR-13 | Open | STR-03 | Centre-of-gravity line of the launch ICD (V2) |

*[Source: this appendix; Table 14.5.]*

## References

Sources are listed in full in `SOURCES.md`; keys used in this appendix:

- [BRUMMITT-2010] M. Brummitt, master's thesis on CubeSat vibration testing, California Polytechnic State University, San Luis Obispo, 2010 (read second-hand; title and test conditions to be confirmed). https://core.ac.uk/download/19142918.pdf
- [SPX-RPUG] SpaceX, *Rideshare Payload User's Guide*, Version 11, August 2026, §6.1 and Table 6-2.
- [SIMERA-TRISCAPE100] Simera Sense, *TriScape100* product page (xScape100 family), accessed 1 December 2026. https://simera-sense.com/products/triscape100/
