# S1 — EOSAT-1 extensions

Values that *Spacecraft Structures* needs and that `sim/configs/eosat1/` and O1's `NUMBER_LOG.md` do not define. Each is
marked `[EXTENSION E-nn]` where first used in the text. They are proposals for the editor to reconcile across volumes;
none contradicts a configured value. Items E-14 to E-16 record consistency findings about the configs rather than new values,
recorded here so the editor sees them in one place.

| ID | Quantity | Proposed value | Status |
|---|---|---|---|
| E-01 | Launch vehicle and deployer | SpaceX Falcon 9 rideshare (Transporter-class SSO mission), Exolaunch EXOpod Nova 6U slot with 6UXL rails | Proposed |
| E-02 | Quasi-static limit load factors at the CG | 10 g axial (deployment axis, body Z), 17 g lateral (RSS), applied as limit loads | Proposed |
| E-03 | Random vibration: MPE and protoflight test level | MPE = RPUG Table 4-6 (5.57 g rms); protoflight = max(MPE + 3 dB, GEVS workmanship) = 8.19 g rms, 1 min/axis | Proposed; open question 2 |
| E-04 | Sine environment and survey level | MPE 1.4 g axial / 1.5 g lateral, 5–100 Hz (RPUG Table 4-2), used for teaching only; low-level signature survey 0.25 g, 5–2000 Hz, 2 oct/min | Proposed |
| E-05 | Shock | Interface SRS from RPUG Table 4-5 (Q = 10); no system shock test for EOSAT-1 (a decision not to run a test the guide advises, with unit qualifications and analysis as evidence; wording amended 2026-12-15, to be checked against RPUG §6.1 and Table 6-2) | Proposed |
| E-06 | Stowed wing panel construction | FR-4 substrate 1.6 mm, E = 20 GPa, ν = 0.13, 0.535 kg per panel; four hold-down points per wing plus edge snubbers | Proposed (assumed properties) |
| E-07 | Frequency requirements | Stowed spacecraft, fixed at the rails: f₁ ≥ 100 Hz (design goal), ≥ 40 Hz (launcher requirement). Stowed wing: f₁ ≥ 100 Hz. Deployed wing on hinge: f₁ ≥ 1 Hz | Proposed |
| E-08 | Structural mass breakdown of the 3.2 kg `structure` node, and the 0.77 kg unallocated | See below | Proposed; open question 5 |
| E-09 | Structural materials | Frame and rails Al 7075-T7351, rails hard anodised (Type III); decks and brackets Al 6061-T6; fasteners A286 stainless, M2.5/M3; inserts stainless helical coil | Proposed |
| E-10 | Unit layout for CG | Table below; CG (0.0, −5.1, +0.4) mm wet | Proposed |
| E-11 | Wing hinge and HDRM | Torsion-spring hinges (two per fold), nichrome burn-wire cutting an ultra-high-molecular-weight polyethylene tie line, one release per wing; deploy time 30 s (`eps.yaml`) | Proposed |
| E-12 | Damping for analysis | Q = 10 (ζ = 0.05) for all random and sine response analysis unless test data exist | Proposed |
| E-13 | Imager mount | Imager on a machined 6061-T6 bracket at the −Z deck, four M3 A286 fasteners; bracket first mode ≥ 300 Hz design target | Proposed |
| E-14 | Payload mass (finding; now design-review finding S1-DR-10) | Config 1.1 kg vs current TriScape100 datasheet 1.26 kg ±5 % | Editor ruling needed |
| E-15 | Inertia tensor (finding; formalised as S1-DR-08) | `aocs.yaml` tensor equals the stowed uniform box; deployed-wing estimate is 2.4× (Ixx) and 5.1× (Izz) larger | Editor / S4 ruling needed |
| E-16 | Separation rate (finding) | `aocs.yaml` B-dot sweep starts from 14 °/s; EXOpod Nova UM gives tip-off below 10 °/s | Note only: conservative, no change |

---

## E-01 Launch vehicle and deployer

**Proposed value.** SpaceX Falcon 9 rideshare to SSO; EOSAT-1 flies in an Exolaunch EXOpod Nova 6U slot configured for
6UXL rails (365.9 mm).

**Reasoning.** EOSAT-1's wet mass is 12.40 kg (`prop.yaml`: 12.0 + 0.400). CDS Rev 14.1 Table 1 gives 12.00 kg as the
typical 6U maximum and allows larger masses by agreement with the dispenser provider (2.2.10.1–2), so EOSAT-1 needs a
dispenser that publishes a higher limit. EXOpod Nova's user manual gives 14.0 kg for 6U and 16.0 kg for 6UXL. The body
length in `geometry.yaml` (Z = 0.366 m) is the CDS Rev 14 6U rail length, which Exolaunch designates 6UXL (365.9 mm), so
the 16.0 kg limit applies: margin 22.5 % (NUMBERS H1.4). A 513 km, 97.39° SSO (`orbit.yaml`) is the orbit class SpaceX's
Transporter rideshares serve, and the EXOpod Nova masses are qualified "primarily based on SpaceX Falcon 9 launch
environments" (UM Table 1 note).

**Sources.** CDS-14.1; EXOPOD-NOVA; SPX-RPUG.

**Consistency check.** Wet mass from configs; Z length from `geometry.yaml`; CG within EXOpod Table 2 and CDS Table 2
limits (NUMBERS H1b.3). No config value changes. O1 Ch. 14 assumes a separation timer of 1800 s
(`simulation.yaml`), which this choice does not affect. V2 (*Launch Interfaces and Procurement*) owns the launch-service
choice; S1 needs one baseline to derive loads and proposes this one.

## E-02 Quasi-static limit load factors

**Proposed value.** 10 g along the deployment axis (body Z) and 17 g lateral (RSS of body X and Y), as limit loads at
the EOSAT-1 CG, combined as two load cases (axial with 0 lateral; lateral with 0 axial) plus the combined case agreed in
Ch. 2.

**Reasoning.** RPUG v11 Table 4-1 gives these "combined loads" for integrated CubeSat dispenser assemblies with CubeSats,
applicable to assemblies of at least 20 kg meeting §4.1.1. An EXOpod Nova with EOSAT-1 exceeds 20 kg (EXOpod masses, UM
Table 4). Using the dispenser-assembly factors for the CubeSat inside it is conservative and is the only open,
published figure; Ch. 2 explains the difference between interface net-CG factors and component factors (RPUG warns its
factors are not for internal components).

**Sources.** SPX-RPUG Table 4-1; EXOPOD-NOVA Table 4.

**Consistency check.** The SpaceCDF parametric function `design/packages/spacecdf-common/src/spacecdf_common/physics/structures.py`
`launch_loads("falcon_9")` returns (6.0, 2.0) g for a primary payload. S1 explains why a dispensed CubeSat sees higher
factors; no change to SpaceCDF is made from this volume (TOOLS.md notes it for the editor).

## E-03 Random vibration levels

**Proposed value.** Maximum predicted environment (MPE) = RPUG Table 4-6 (20–2000 Hz, 5.57 g rms, all axes) at the
dispenser interface. EOSAT-1 protoflight test level = envelope of MPE + 3 dB and the GEVS Table 2.4-4 workmanship
spectrum, 1 minute per axis, 3 axes: 8.19 g rms (NUMBERS H3.5).

**Reasoning.** RPUG Table 6-2 allows a containerised CubeSat to be protoflight-tested at MPE, while ECSS-E-ST-10-03C Rev.1
Table 6-6 requires MPE + 3 dB for a protoflight element and GEVS Table 2.2-2 requires limit + 3 dB, never below
workmanship. The book uses the stricter envelope so that the proto-flight test also demonstrates margin, and shows the
SpaceX minimum alongside. D1 Ch. 14 uses GEVS workmanship + 3 dB (9.6 g rms) for EOSat-3U; S1 explains why EOSAT-1's level
differs (it is derived from a named launcher MPE).

**Sources.** SPX-RPUG; GEVS; ECSS-E-ST-10-03.

**Consistency check.** No config value involved. V1 (*Assembly, Integration and Test*) runs the test; the derivation is
shared through the `tools/testlevels/` tool (TOOLS.md).

## E-04 Sine environment and survey level

**Proposed value.** Sine MPE 1.4 g axial, 1.5 g lateral, 5–100 Hz (RPUG Table 4-2), used to teach sine qualification and
notching. EOSAT-1's actual test sequence uses a low-level signature sweep, 0.25 g, 5–2000 Hz, 2 oct/min, before and after
each random run, to detect frequency shifts.

**Reasoning.** RPUG Table 6-2 does not require sine testing of containerised CubeSats; the signature sweep is the standard
damage check. [ASSUMPTION: 0.25 g survey level, a common low-level choice; to be confirmed by V1.]

**Sources.** SPX-RPUG; GEVS §2.4.3; ECSS-E-ST-10-03.

**Consistency check.** No config value involved.

## E-05 Shock

**Proposed value.** Interface SRS, Q = 10: RPUG Table 4-5 (30 g at 100 Hz rising to 1000 g at 1000–10 000 Hz for launch
vehicle and co-payload events). EOSAT-1 runs no system-level shock test: the dispenser attenuates
high-frequency shock (EXOpod UM §3.5 trend) and EOSAT-1's own release devices are burn-wire, which generate negligible
shock. The launcher's guide lists the test as advised for a containerised CubeSat and does not accept analysis alone or
similarity as qualification (RPUG §6.1 and Table 6-2; to be checked against the guide), so this is recorded as a decision
not to run an advised test, with the unit qualifications, the analysis of Chapter 9 and the evidence of S1-DR-02 behind it
(amended 2026-12-15).

**Sources.** SPX-RPUG; EXOPOD-NOVA; ECSS-E-HB-32-25; NASA-STD-7003.

**Consistency check.** CDS 3.3.1.1 notes that shock testing is typically not required for CubeSats.

## E-06 Stowed wing panel construction

**Proposed value.** Each wing (1.07 kg, `tcs.yaml`) has two panels 209 × 342 mm (`geometry.yaml`); substrate FR-4,
1.6 mm, E = 20 GPa, ν = 0.13 [ASSUMPTION: typical FR-4 laminate; replace with the chosen laminate's datasheet].
Areal density 7.48 kg/m² including cells and hardware share. Stowed, each wing is held at four points (one HDRM line plus
three snubbers) against the ±Y body panel.

**Reasoning.** An edge-supported panel has f₁ = 47.6 Hz (NUMBERS H4.5), only 19 % above the 40 Hz launcher minimum, and
a corner- or point-supported panel is lower. The design therefore needs intermediate hold-down points to reach the
E-07 target; Ch. 6 and Ch. 11 size them. The Endurosat datasheet confirms panel size and wing mass.

**Sources.** ENDUROSAT-6UDSA; NASA-SP-160; LISY-2023; FLORIO-2024.

**Consistency check.** Panel dimensions and wing mass equal the configs. Deployed cell area (0.120 m² per wing) is
unaffected.

## E-07 Frequency requirements

**Proposed value.** (a) Stowed EOSAT-1 in the dispenser, fixed at its rails: first elastic mode ≥ 100 Hz design goal and
≥ 40 Hz hard requirement. (b) Stowed wing: ≥ 100 Hz. (c) Deployed wing on its hinges: ≥ 1 Hz.

**Reasoning.** (a) RPUG §4.1.1 forbids elastic modes below 40 Hz in a fixed-base modal analysis; a 100 Hz goal keeps the
spacecraft above the dispenser's own first mode region, where EXOpod UM §3.5 reports local amplification. (b) Same logic
for the most flexible secondary structure. (c) The fastest closed-loop attitude mode in `aocs.yaml` has
ω_n = 0.08 rad/s (0.013 Hz, `integration` comment); 1 Hz gives roughly two decades of separation between wing flexibility
and the attitude controller. S4 (*Attitude Determination and Control*) owns (c) and may set a different value.

**Sources.** SPX-RPUG; EXOPOD-NOVA; `subsystems/aocs.yaml`.

**Consistency check.** No config value involved; SpaceCDF `estimate_structure_mass` returns 90 Hz as an empirical CubeSat
first frequency, which is the same order.

## E-08 Structural mass breakdown

**Proposed value.** The `structure` node of `tcs.yaml` (3.2 kg: "6U frame, rails, mounting decks, brackets, harness")
split as: frame and rails 1.20 kg; internal decks and brackets 0.80 kg; fasteners, inserts and standoffs 0.35 kg; harness
and connectors 0.60 kg; hinges, HDRMs and snubbers not already in the wing mass 0.10 kg; balance mass and miscellany
0.15 kg (total 3.20 kg). The further 0.77 kg of dry mass that no `tcs.yaml` node carries (NUMBERS H1.6) is shown in the
book as "unallocated (system margin)" until the editor rules.

**Reasoning.** NASA-SOA-6 Table 6-1 gives 0.916–1.94 kg for standard 6U structures; 1.20 kg sits in that range. Harness
of 5 % of dry mass and fasteners of about 3 % follow the SpaceCDF parametric rule (fasteners 3 % of dry mass in
`structures.py`).

**Sources.** NASA-SOA-6; `tcs.yaml`; `structures.py`.

**Consistency check.** Sum 3.20 kg equals the configured node. 3.20 + 8.03 (other nodes) + 0.77 = 12.0 kg dry.

## E-09 Structural materials

**Proposed value.** Frame and rails Al 7075-T7351 (rails hard anodised, CDS 2.2.13); decks, brackets and the imager
mount Al 6061-T6; body-panel substrates FR-4; fasteners A286 (M2.5 and M3); inserts stainless helical-coil in aluminium.

**Reasoning.** CDS 2.2.12 names 7075 and 6061 among the usual alloys. The T73-family temper is chosen over T6 for
stress-corrosion resistance (ECSS-Q-ST-70-36 classification, to be quoted when Ch. 3 is drafted). Properties in the book
are typical values from ECSS-E-HB-32-20 with the statement that design allowables come from a controlled source.

**Sources.** CDS-14.1; ECSS-Q-ST-70-36; ECSS-E-HB-32-20; ECSS-E-ST-32-08; NASA-RP-1228.

**Consistency check.** `tcs.yaml` uses Al 6061 cp = 896 J/kg/K for the structure node; unaffected by the choice of
7075 for rails (cp of the two alloys differs by a few percent).

## E-10 Unit layout for the CG

**Proposed value.** Unit centroids in the body frame (origin at the geometric centre; X 0.100 m, Y 0.226 m, Z 0.366 m):

| Item | Mass (kg) | Source of mass | Centroid (x, y, z) m | Reason for position |
|---|---|---|---|---|
| Structure | 3.20 | `tcs.yaml` | (0, 0, 0) | Symmetric frame |
| Unallocated | 0.77 | NUMBERS H1.6 | (0, 0, 0) | Held at centre |
| Body panels ±X, ±Y, +Z, −Z | 0.42, 0.42, 0.19, 0.19, 0.12, 0.15 | `tcs.yaml` | face centres | — |
| Wings (stowed) | 1.07 each | `tcs.yaml` | (0, ±0.123, 0) | 10 mm stowed stack on ±Y |
| Imager | 1.10 | `tcs.yaml`, `eps.yaml` | (0, 0, −0.095) | `geometry.yaml` payload on −Z centreline; 176 mm along Z |
| Propulsion module, dry + propellant | 1.15 + 0.40 | `prop.yaml`, `tcs.yaml` | (0, 0, +0.052) | 1U module above the imager; nozzle at its lower edge on −X near z = 0 (`geometry.yaml` thruster) |
| Battery | 0.60 | `tcs.yaml` | (0, −0.075, −0.090) | Side bay beside imager |
| OBC stack | 0.35 | `tcs.yaml` | (0, +0.075, −0.090) | Side bay beside imager |
| TT&C | 0.30 | `tcs.yaml` | (0, +0.075, +0.100) | Near zenith patch |
| AOCS suite | 0.90 | `tcs.yaml` | (0, −0.075, +0.100) | Wheels; trackers on +Z |

Result: CG (0.0, −5.1, +0.4) mm wet, (0.0, −5.3, −1.3) mm dry; offset from the thrust line 5.2 mm.

**Reasoning.** The layout respects every position the configs fix (imager on −Z centreline, thruster at the centre of
−X, star trackers and zenith patch on +Z) and places the remaining units where a 6U of this class usually carries them.

**Consistency check.** CDS Table 2 box (±20, ±45, ±70 mm in EOSAT-1 axes) satisfied. The offset from the thrust line
(5.2 mm) agrees with `prop.yaml` `thrust_offset_mm` = 5.0 mm, so the layout reproduces the configured disturbance
torque of 1.65 mN·m at BOL thrust within 4 %.

## E-11 Wing hinge and hold-down release

**Proposed value.** Two torsion-spring hinges per fold line; one nichrome burn-wire release per wing cutting a
polyethylene tie line that preloads the stack against the body; deployment completes in 30 s (`eps.yaml`
`wing_deploy_time_s`). Spring torque sized to the ECSS-E-ST-33-01 motorisation rule with theoretical uncertainty
factors (friction and harness factor 3, spring 1.2): T_min = 2 × (factored resistive torques).

**Reasoning.** `eps.yaml` describes the wing as "Burn wire release + spring deployment" and `ttc.yaml` describes the
antenna release as burn wire; NASA-SOA-6 lists burn wires and hinges among the common small-spacecraft mechanisms.
Numerical spring torques are set in Ch. 11 with stated assumptions.

**Sources.** ECSS-E-ST-33-01; NASA-SOA-6; NASA-CUBESAT101; FLORIO-2024.

**Consistency check.** Matches the simulator's deployment model (`eps_basic.py` wing deploy timer; `ttc_basic.py`
antenna deployment sensor with stowed/deployed/partial states).

## E-12 Damping

**Proposed value.** Q = 10 (ζ = 0.05) for random and sine response analysis unless test data exist.

**Reasoning.** RPUG §4.1.1 states its environments cover payloads with Q between 10 and 50; GEVS §2.4.3.1.b recommends
Q = 10–20 for SRS-to-sine conversion and notes lower Q is more conservative there; NASA-STD-7003A uses Q = 10 for SRS.
For response analysis a higher Q is less conservative, so Ch. 9 runs Q = 10 and Q = 25 as a sensitivity.

**Sources.** SPX-RPUG; GEVS; NASA-STD-7003.

## E-13 Imager mount

**Proposed value.** Machined 6061-T6 bracket on the −Z deck; four M3 A286 fasteners; bracket-plus-imager first mode
≥ 300 Hz (design target) [ASSUMPTION used in NUMBERS H5].

**Reasoning.** 300 Hz sits above the stowed-spacecraft goal (100 Hz, E-07) by more than an octave, which keeps the imager
mode from coupling with the primary structure, and inside the 80–500 Hz workmanship plateau, which makes it a clear
Miles' example. Ch. 7 checks the four-bolt joint against the 444 N 3σ equivalent load (NUMBERS H5.4).

## E-14 Payload mass (consistency finding; design-review finding S1-DR-10)

`eps.yaml` and `tcs.yaml` give the imager 1.1 kg, citing the Simera Sense TriScape100 as the mass and envelope analogue.
The current TriScape100 product page gives 1.26 kg (±5 %) and 176.5 × 98.3 × 98.3 mm. The difference (0.16 kg) would
consume about 20 % of the 0.77 kg unallocated mass. S1 keeps 1.1 kg (configs win) and asks the editor to rule.

## E-15 Inertia tensor (consistency finding; design-review finding S1-DR-08)

`aocs.yaml` gives diag(0.180, 0.150, 0.060) kg·m² with the comment "with deployed wings". A uniform 12.0 kg box of the
`geometry.yaml` size gives diag(0.185, 0.144, 0.061) kg·m², within 4.2 % (NUMBERS H2.1), while adding the two
1.07 kg wings deployed outboard gives about diag(0.426, 0.139, 0.303) kg·m² (H2.2). The configured tensor therefore
describes the stowed spacecraft. S1 uses the stowed tensor for launch, test fixtures and separation dynamics, where it is
the right one. Whether the simulator's attitude dynamics should use a deployed tensor after LEOP-004 is for S4 and the
editor.

## E-16 Separation rate (note)

The B-dot gain sweep in `aocs.yaml` starts from a 14 °/s separation tumble (also quoted in O1 Ch. 14). EXOpod Nova UM §2.5
expects tip-off rates below 10 °/s. The simulator's value is conservative for the detumble analysis; no change proposed.
S1 Ch. 11 uses the EXOpod figure for the separation-dynamics example and states the difference.

---

## Extensions proposed while drafting the chapters (merged at review, 2026-12-03)

The per-chapter files in `analysis/EXTENSIONS_ch*.md` are kept; their content is merged here by chapter. Amendments that need an editor ruling (E-10 stowage on ±X for S1-DR-01; S1-X6-03 twelve hold-down points for S1-DR-04) are listed in Appendix E.

### Extensions — Chapter 1 (`analysis/EXTENSIONS_ch01.md`)

### S1 — Extension amendments proposed by Chapter 1 (for the editor)

#### E-10 amendment: stowed wing position (finding S1-DR-01)

**Current E-10 text.** Wings (stowed) 1.07 kg each at (0, ±0.123, 0) m, "10 mm stowed stack on ±Y".

**Proposed.** Each stowed wing stack (two 209 × 342 mm panels, 10 mm stack per ENDUROSAT-6UDSA) lies flat on a ±X face
(226 × 366 mm), centroid (±0.055, 0, 0) m, hinged at the edge shared with the ±Y face so that on deployment the
panels swing out to extend along ±Y as `geometry.yaml` describes.

**Reasoning.** The ±Y faces are 100 mm wide (`geometry.yaml` bus 0.100 × 0.226 × 0.366 m), narrower than the 209 mm
panel, so the E-10 placement is geometrically impossible. The ±X faces are the only faces wide enough; the commercial
array the configs cite stows this way on a 6U.

**Consistency.** CG unchanged (both placements symmetric; ch01 N1.27). Stowed inertia changes slightly (Ch. 12 already
uses ±X stacks). Consequences flagged to other volumes: body cells on ±X (0.060 m² each) are covered until deployment
(S3, O1 LEOP); the 10 mm stack must fit the EXOpod Nova protrusion envelope (Ch. 11, V2). No config value changes.

### Extensions — Chapter 5 (`analysis/EXTENSIONS_ch05.md`)

### S1 Chapter 5 — proposed EOSAT-1 extensions

For the editor to merge into `EOSAT1_EXTENSIONS.md`. Marked `[EXTENSION S1-X5-nn]` in the chapter. None contradicts a
configured value.

| ID | Quantity | Proposed value | Reasoning | Status |
|---|---|---|---|---|
| S1-X5-01 | Generic 6U frame (answers PLAN open question 6 provisionally with an open parametric model) | Four corner rails, Al 7075-T7351 equal angles 8.5 × 8.5 × 2.0 mm, hard anodised contact faces (E-09); skeletonised side walls 1.0 mm, 40 % effective shear stiffness; transverse ribs at the deck stations every 122 mm (1U pitch) | Needs no vendor drawing; reproduces a first lateral box mode of 290.5 Hz fixed / 209.8 Hz pinned (NUMBERS_ch05 N5.20), consistent with E-07; rail outer size consistent with the CDS envelope and the 6.5 × 6.5 mm rail-end contact of H6.7. The 40 % wall shear effectiveness is an assumption that Chapter 10's shell model should replace | Proposed |
| S1-X5-02 | Propulsion-module mount | 6061-T6 mounting plate on four tubular struts, 8 mm OD × 1.0 mm wall, 30 mm long, on a 70 mm square; module centroid 50 mm above the strut tops | Gives 462.5 Hz lateral (N5.36), more than an octave above the 100 Hz goal, MoS_y +3.88 at 17 g; leaves space for feed line and nozzle path to −X (`geometry.yaml` thruster). Replace with the module supplier's interface drawing when available | Proposed |

Materials note (Chapters 5–8): the scripts use typical room-temperature properties held in `analysis/ch05_common.py`
(7075-T7351 435/505 MPa; 6061-T6 276/310 MPa; A286 class 1100 MPa with 880 MPa typical yield; FR-4 per E-06; 5052
honeycomb 3.2 mm cell, about 50 kg/m³, G_c 0.15 GPa, τ 0.90 MPa, E_c 0.60 GPa). NUMBERS H6.7 used 503 MPa for 7075-T6. The
editor should reconcile these with Appendix A (Chapter 3 agent) so the volume uses one table.

### Extensions — Chapter 6 (`analysis/EXTENSIONS_ch06.md`)

### S1 Chapter 6 — proposed EOSAT-1 extensions and amendments

| ID | Quantity | Proposed value | Reasoning | Status |
|---|---|---|---|---|
| S1-X6-01 | −Z deck and imager bracket interface | Machined 6061-T6 ribbed deck, 1.5 mm skin with 1.5 × 10.5 mm ribs on a 30 mm grid (12 mm deep), 0.133 kg, clear span 210 × 92 mm; bracket fixed by four bolts on a 70 mm square with 8 × 8 mm feet; bracket alone (rigid base) ≥ 384.7 Hz | Only construction of four studied whose imager rocking mode (479.3 Hz) exceeds the E-13 300 Hz target (NUMBERS_ch06 N6.36); Dunkerley gives the bracket allocation (N6.45). Navier model omits the optical aperture: Chapter 10 to confirm | Proposed |
| S1-X6-02 | OBC board for structural analysis | PC/104 outline 90.17 × 95.89 mm, FR-4 1.6 mm (E-06 properties), populated mass 0.100 kg, pinned at the four PC/104 mounting holes (5.08, 5.08), (85.09, 5.08), (8.89, 90.805), (82.55, 90.805) mm; no centre hole on a bought board (amended 2026-12-15) | Board share of the 0.35 kg `tcs.yaml` OBC node (3.5 boards at this mass); first mode 139.8 Hz, 3σ deflection 0.499 mm; a centre support, possible only on a project-designed board, gives 431.6 Hz dominant and 0.136 mm (N6.51–N6.53). Finding S1-DR-12. S6 to confirm board count and masses | Proposed |
| S1-X6-03 | Amendment to E-06 (with S1-DR-04) | Stowed wing panels either (a) FR-4 1.6 mm on twelve hold-down points (3 × 4 grid), f1 127.97 Hz, or (b) aluminium honeycomb substrate 0.3/5/0.3 mm (6061 faces, 5052 core) on six points, f1 267.3 Hz. Chapter 8 baseline: (a) | E-06's four points give 13.98 Hz < 40 Hz RPUG minimum (N6.13); options in Chapter 6 §6.5.3 | Editor ruling needed |

Note: the ±X stowage of the wings (finding S1-DR-01) is proposed in `EXTENSIONS_ch01.md`; Chapter 6 adopts it and adds that the hold-down points need solid lands in the ±X walls.

### Extensions — Chapter 7 (`analysis/EXTENSIONS_ch07.md`)

### S1 Chapter 7 — proposed EOSAT-1 extensions

| ID | Quantity | Proposed value | Reasoning | Status |
|---|---|---|---|---|
| S1-X7-01 | Imager bracket joint | Bracket foot 6061-T6, 4.0 mm, 0.5 mm A286 washer; four M3 A286 (class 1100 MPa) into stainless helical-coil inserts (4.5 mm engagement) on a 70 mm square; installation torque 1.2 N·m dry (K 0.20 assumed); two Ø3 mm dowel pins carry shear and locate the imager | Bolts: separation +1.24, tension at ultimate +0.91; without pins the joint slips under the lateral 3σ load (−0.57 at μ 0.10, −0.14 at μ 0.20); pins: 70.7 MPa shear at ultimate (NUMBERS_ch07 N7.12–N7.19) | Proposed |
| S1-X7-02 | Wing hinge-bracket fasteners | Two brackets per root hinge line, two M2.5 A286 each, 0.50 N·m dry; faying surfaces masked from conversion coating (bare, cleaned: μ 0.20) | Slip margin −0.11 with coated faces, +0.78 bare (N7.26); bonding resistance across the bare faying surface checked at integration | Proposed |

### Extensions — Chapter 8 (`analysis/EXTENSIONS_ch08.md`)

### S1 Chapter 8 — proposed EOSAT-1 extensions

| ID | Quantity | Proposed value | Reasoning | Status |
|---|---|---|---|---|
| S1-X8-01 | Deployed wing hinge-line stiffness (latched) | 5 N·m/rad per hinge line (root and mid-wing), to be measured on the engineering model | Gives deployed wing modes of 1.36 and 9.04 Hz (cantilever from a fixed body), above the E-07(c) 1 Hz goal; 2.71 N·m/rad would give exactly 1 Hz (NUMBERS_ch08 N8.31–N8.32). S4 owns the requirement; Chapter 11 designs the latch | Proposed |
| S1-X8-02 | Frequency allocation (stowed, fixed base) | Spacecraft ≥ 40 Hz req., ≥ 100 Hz goal (E-07); bare box ≥ 200 Hz; stowed wing ≥ 100 Hz; imager on bracket and deck ≥ 300 Hz (bracket alone ≥ 384.7 Hz); propulsion module ≥ 200 Hz; OBC boards ≥ 200 Hz (requirement on the bought board as mounted; centre standoff only on a project-designed board; S1-DR-12) | Octave rule applied to the 100 Hz goal, with the wing given its own allocation justified by the coupled model (first mode 122.5 Hz) | Proposed |

### Extensions — Chapter 10 (`analysis/EXTENSIONS_ch10.md`)

### EXTENSIONS_ch10 — values Chapter 10 adds to EOSAT-1

| ID | Quantity | Proposed value | Reasoning | Status |
|---|---|---|---|---|
| S1-X10-01 | FE idealisation of the S1-X5-01 windowed walls | Shell 3.0 mm thick, E = 9.56 GPa (membrane stiffness 40 % of a solid 1.0 mm 7075 wall, as S1-X5-01; bending of a wall with machined lands) | A literal 1.0 mm / 40 % shell gives spurious wall modes from 56 Hz carrying no mass (`ch10_wall_variant.py`); the 3.0 mm bending equivalence is an assumption to be replaced by a model of the drawn wall pattern | Proposed, [ASSUMPTION] |
| S1-X10-02 | Mid and +Z decks | 3.0 mm 6061 plates, 0.3335 kg each including brackets (the 0.80 kg E-08 deck share less the 0.133 kg −Z deck of S1-X6-01) | Needed to place the deck mass; plain plates give the AOCS unit 185–192 Hz (S1-DR-05); option (a) of S1-DR-05 would replace them by ribbed plates | Proposed; see S1-DR-05 |
| S1-X10-03 | Mass budget note | The deck masses at their stations move the wet CG to (0.0, −5.1, +3.4) mm from H1b's (0.0, −5.1, +0.4) mm | Budget lumps the structure node at the centre; FE reactions agree with the split budget to 0.04 mm | For Ch. 12 / editor |

### Extensions — Chapter 11 (`analysis/EXTENSIONS_ch11.md`)

### EXTENSIONS_ch11 — values Chapter 11 adds to EOSAT-1

All are design values with stated assumptions, consistent with E-06, E-11 and the Chapter 6 hold-down grid; none
changes a configured value.

| ID | Quantity | Proposed value | Reasoning | Status |
|---|---|---|---|---|
| S1-X11-01 | Wing hinge springs | Two helical torsion springs per hinge line, 302 stainless, d 1.0 mm, D 8 mm; root N = 8 with 50° preload; fold N = 16 with 80° preload; travel 90° root, 180° fold | ECSS-E-ST-33-01 motorisation with theoretical factors: margins +0.20 / +0.16; wire stress MoS +0.10 / +0.19 (WE 11.1). Resistive torques assumed; replace by EM measurements | Proposed |
| S1-X11-02 | Hold-down | Twelve points per wing (Ch. 6 grid): two hinges, ten snubbers on a laced UHMWPE line; clamp ≥ 103.9 N per snubber (164.6 N if Q = 25) | Random 3σ point loads of WE 9.2 govern over 17 g QS (WE 11.2) | Proposed |
| S1-X11-03 | Burn-wire release | Two Ni80Cr20 heaters per line, 0.25 mm × 10 mm (0.224 Ω), independent constant-current drivers at 1.5 A, firing pulse 5 s; predicted cut 0.87 s at 250 °C | ECSS-E-ST-33-01 4.7.5.4.12 redundancy; current limiting required (bus would drive 107–150 A) | Proposed; cut temperature and time to be confirmed in vacuum |
| S1-X11-04 | Fold latch | Design open: fold latch absorbs 0.56 J; Ch. 8's 5 N·m/rad latched stiffness gives 27° overtravel | S1-DR-06 | Open |

### Extensions — Chapter 12 (`analysis/EXTENSIONS_ch12.md`)

### S1 — EOSAT-1 extensions proposed in Chapter 12

For the editor to merge into `EOSAT1_EXTENSIONS.md` (IDs provisional; the editor assigns the next E-nn).

| ID | Quantity | Proposed value | Status |
|---|---|---|---|
| E-C12-1 | Maximum design pressure (MDP) of the propellant tank | 26.0 bar | Proposed |
| E-C12-2 | Imager bracket standoff for thermo-elastic estimates | 20 mm standoff between the −Z deck and the imager mounting face | Proposed (assumed) |

#### E-C12-1 Tank MDP

**Proposed value.** MDP = 26.0 bar for the EOSAT-1 propellant tank and its pressurised lines.

**Reasoning.** The tank is a blowdown tank with no regulator (`prop.yaml`), so its highest pressure is the loaded tank at
its hottest. Loading at 20 °C and a 50 °C maximum non-operating temperature [ASSUMPTION, S2 to confirm] give 24.25 bar
(gas only) and 24.76 bar with a liquid expansion coefficient of 0.5 × 10⁻³ K⁻¹ [ASSUMPTION]. The mission control system's
alarm band on `prop.tank_pressure` (0x0B01) is 4–26 bar (`monitoring/s12_definitions.yaml`), so the operators already treat
26 bar as the upper credible value; the MDP is set equal to it and envelopes the hot case by 5 %.

**Consequences.** Proof 32.5 bar, design burst 39.0 bar (ECSS-E-ST-32-02C Rev.2 Table 4-1, metallic PV 1.25/1.5); lines
under 38 mm 39.0/104.0 bar. The 24 bar warning limit lies below the 50 °C hot case; S2 and O1 to confirm.

**Sources.** ECSS-E-ST-32-02; `prop.yaml`; `monitoring/s12_definitions.yaml`.

#### E-C12-2 Imager bracket standoff

**Proposed value.** 20 mm between the top of the −Z deck and the imager's mounting face.

**Reasoning.** E-13 fixes the material (6061-T6) and the fasteners, Chapter 7 the 70 mm bolt square and the two dowel pins
(S1-X7-01), and Chapter 6 the 12 mm ribbed deck; none fixes the bracket's height, which Chapter 12 needs for the
thermo-elastic tilt. 20 mm leaves room for the dowel pins and the bolt heads under the imager flange.

