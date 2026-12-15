# Chapter 4 — Dispensers and Separation Systems

> **Recommended background.** Chapters 1 to 3 of this volume. Rigid-body dynamics (angular momentum, Euler's equations) and the B-dot detumble law at the level of S4, *Attitude Determination and Control*. Open references: the CubeSat Design Specification Rev. 14.1 [CDS14]; the EXOpod Nova user manual [EXONOVA]; the J-SSOD description from JAXA [JSSOD]; Hevner and colleagues on the 6U/12U standard and canisterized dispensers [HEVNER11]; NASA's survey of dispensers [SOA26 10.4].

For a CubeSat the launch vehicle is almost invisible. The spacecraft is bolted to nothing; it slides into a box, the box is closed, and the box is bolted to the launcher. The box, the dispenser, defines the mechanical interface, absorbs part of the launch environment, holds the spacecraft dormant by pressing its separation switches, and finally opens and pushes it out at a known speed and with a small, unwanted spin. Every number that the CubeSat team must meet for mass, length, CG, protrusions, rail finish and switch design comes from the dispenser's specification, and the spacecraft's first minutes in orbit depend on how the dispenser lets it go.

This chapter describes how dispensers hold and release CubeSats, then checks EOSAT-1 against them. It quantifies the ejection and the tip-off that sets the initial tumble, and closes with the fit check that proves a spacecraft and its dispenser agree before either leaves for the launch site.

## Learning objectives

By the end of this chapter you will be able to:

1. Explain how a rail dispenser and a tab dispenser hold and release a CubeSat, and what each requires of the spacecraft's structure.
2. Check a CubeSat's mass, CG, envelope and protrusions against a dispenser specification and state the margins.
3. Estimate ejection velocity, momentum and tip-off rate and their effect on detumble time.
4. Specify the deployment switches, remove-before-flight items and access ports a dispenser requires, and plan a fit check.

---

## 4.1 From P-POD to canisterized dispensers

The CubeSat standard began at California Polytechnic State University (Cal Poly) together with a dispenser for it, the Poly Picosatellite Orbital Deployer (P-POD), which held three 1U CubeSats (or one 3U) in a rectangular tube. The spacecraft rode on four corner rails, a spring-loaded pusher plate pressed them against a door, and when the door opened the spring pushed them out along the rails. The CubeSat Design Specification, still maintained by Cal Poly, grew from the need to define what a spacecraft must be to fit that tube; its current revision covers sizes from 1U to 12U [CDS14].

Larger spacecraft followed. In 2011 Hevner, Holemans, Puig-Suari and Twiggs proposed a 6U, 12U and 27U family and a different way of holding them: a canisterized dispenser that clamps the spacecraft by tabs along its length, with the 6U at 12 kg [HEVNER11]. The two families, rail dispensers and tab dispensers, coexist today, and NASA's survey lists the main products of each, including the canisterized satellite dispenser (CSD), the ISS's NanoRacks dispenser (NRCSD), Exolaunch's EXOpod Nova, ISISPACE's QuadPack and JAXA's J-SSOD [SOA26 Table 10-2]. Dispensers have grown with their spacecraft: modern rail dispensers clamp the rails to remove the rattle that early tubes allowed, accept 16U and larger formats, and allow masses well above the original CDS figures. Exolaunch states that EXOpod Nova accepts spacecraft up to 30 % heavier than the CDS limits [EXOPAGE].

---

## 4.2 Rail-type dispensers

### 4.2.1 How a rail dispenser holds and releases

A rail dispenser holds the CubeSat by its four corner rails, which run the full length of the spacecraft along the deployment axis. The rails are the structural interface: they slide on the dispenser's guides, carry lateral loads into them, and carry axial load through their ends into a pusher plate at the back and the closed door at the front. Release is a two-step event. The door is unlatched and swings open; then the compressed spring under the pusher plate drives the spacecraft along the guides and out.

EXOpod Nova shows the modern form [EXONOVA]. Its guides clamp the rails, two clamped rails for a 6U, so that the spacecraft is preloaded rather than free to rattle; the clamping force depends on the actual rail dimensions, from 1 431 N to 4 365 N over the tolerance band of a 6U (Chapter 3). The door is held by two magnetic locks, either of which can release it, and the deployment wagon that carries the spacecraft cannot move until the door has opened past 90° [EXONOVA 4.2.2]. The release signal is a 28 V pulse from the launch vehicle [EXONOVA 4.2.4]. Two reed switches per slot report the dispenser's own state to the vehicle: one closes when the door is fully open, the other when the wagon has reached the front of the slot with the spring fully extended [EXONOVA 5.1]. Those are the dispenser's telemetry switches; the spacecraft's separation switches are a separate set on the spacecraft itself (section 4.7).

### 4.2.2 What a rail dispenser asks of the spacecraft

Because the rails are the interface, the dispenser specification is mostly about rails.

- **Rail dimensions and tolerance.** EXOpod Nova's 6U slot accepts a rail section of 100.0 × 226.3 mm with a tolerance of ±0.1 mm, and a rail length of 340.5 mm for the slot Exolaunch calls 6U and 365.9 mm for the one it calls 6UXL, the latter with a length tolerance of ±0.5 mm [EXONOVA Table 1, 2.3]. The usable space between rails is 213.5 mm by 87.2 mm, so the rails stand 6.4 mm proud of the panels on each face.
- **Rail material and finish.** Aluminium alloys 7075, 6061, 5005 or 5052, hard anodised (Type III), edges and holes chamfered, surface roughness Ra ≤ 1.6 µm; other finishes need the dispenser provider's written approval, and the rules apply to engineering models and test units too [EXONOVA 2.3, 3.4]. Hard anodising prevents cold welding between the aluminium rails and the guides in vacuum and controls friction during ejection.
- **Mass and CG.** A mass limit per size and a CG box (section 4.5).
- **Protrusions.** Anything outside the rail section must stay within the usable envelope the dispenser defines [EXONOVA 2.3].
- **Switches and RBF.** Deployment switches that the pusher plate or guides can actuate, and a remove-before-flight (RBF) item reachable through the dispenser's access windows (section 4.7).

### 4.2.3 Other rail dispensers

The CDS defines the baseline that all rail dispensers start from and that a dispenser provider may relax by agreement [CDS14]. ISISPACE's QuadPack is a European rail dispenser for up to 12U [QUADPACK]. Their numbers differ in detail, and a spacecraft designed to the most restrictive set fits the most dispensers. Rail length shows how the names differ as well as the numbers. The drawings of CDS Rev. 14.1 give 366.0 mm as the rail length of a 6U and of a 12U, and 340.5 mm for a 3U [CDS14 Appendix B]. Exolaunch calls 340.5 mm the standard 6U and 12U length and 365.9 mm the XL length, and its manual says so beside the CDS figure [EXONOVA Table 1]. EOSAT-1's 366 mm body is therefore a standard 6U in the CDS's terms and a 6UXL in Exolaunch's, and a slot is ordered by the dispenser provider's name for it. With its mass above the CDS figure as well, EOSAT-1 fits fewer dispensers than a 340.5 mm, 12 kg design would: section 4.9 shows which.

---

## 4.3 Tab-type canisterized dispensers

A tab dispenser holds the spacecraft by two flat tabs that run along the length of its base, clamped between jaws in the dispenser [HEVNER11]. The clamp gives a stiff, preloaded, rattle-free mount, which raises the spacecraft's first frequency in the dispenser and reduces the vibration it sees, and leaves the spacecraft's other faces free of rails. When the door opens the jaws release the tabs and a pusher ejects the spacecraft.

The spacecraft must carry the tabs as part of its primary structure, with the flatness and finish the dispenser requires, and must take all its launch loads through them. A spacecraft built for rails does not fit a tab dispenser, and the reverse is equally true; the choice of dispenser family is made early, usually by the launch route (Chapter 1), and is one of the decisions a team should make knowingly. The CSD class is the common tab dispenser [SOA26 Table 10-2]. Its payload specification, in the revision its present owner publishes, gives the tab length along the ejection axis as 361 to 366 mm for the 3U, 6U and 12U sizes alike, and describes its payloads as up to one inch longer than standard CubeSats [CSDSPEC]. The 366 mm class of length therefore has a second origin beside the CDS drawing, and the specification uses no "XL" name for it. The rest of that document's tables, including its tab load limits, did not extract cleanly and are not used here.

---

## 4.4 ISS deployers

ISS deployers work like rail dispensers, with additions for crewed operation. JAXA's J-SSOD accepts 1U to 6U CubeSats, and a wider 6U format (W6U), at up to 1.33 kg per unit, with the W6U limited to 10.2 kg at a length of 340.5 mm and 10.8 kg at 366.0 mm [JSSOD-ICD 2.1.5]; it is passed out through the Japanese Experiment Module's airlock on the station's robotic arm and releases its spacecraft at 380–420 km and 51.6° [JSSOD]. NanoRacks' NRCSD is the other ISS dispenser in NASA's catalogue [SOA26 Table 10-2]. Because the spacecraft spends weeks inside crewed vehicles before release, the safety rules for batteries and pressure systems are stricter than on an uncrewed rideshare (Chapters 7 and 8). Chapter 1 showed that the orbit rules out ISS deployment for EOSAT-1; section 4.9 shows that the mass does too. Section 4.4.1 sets out what else changes for a team that does take this route.

### 4.4.1 ISS deployment as a variant

A spacecraft designed for a rideshare dispenser does not move to an ISS deployer by changing one row of its fit table. Parts of the ISS route are milder than a rideshare, and a design that meets the rideshare requirements covers them. Other parts are stricter in ways that no rideshare requirement contains, and those have to be designed in. Table 4.4 sets the two ISS deployers side by side, from Nanoracks' interface definition documents for its single-width and double-wide deployers and from JAXA's interface control document.

**Table 4.4** — ISS deployers: limits as read for this edition, to be confirmed against the documents before use. A dash means the item was not found in the part of the document read.

| Item | Nanoracks NRCSD | JAXA J-SSOD |
|---|---|---|
| Mass, 1U / 2U / 3U | 2.40 / 3.60 / 4.80 kg | 1.33 / 2.66 / 3.99 kg (0.13 to 1.33 kg per unit) |
| Mass, 6U of 2 × 3U form | 12.0 kg (double-wide deployer) | 10.2 kg at 340.5 mm; 10.8 kg at 366.0 mm |
| Rail length, 6U of 2 × 3U form | 366 mm, +0 / −65 mm | 340.5 or 366.0 mm, ± 0.3 mm |
| Ballistic number | sets the mass limits; no figure printed | at most 115 kg/m² |
| Rail edge radius | 0.5 ± 0.1 mm | – |
| Deployment switches | at least three, each on its own inhibit, one of them opening the battery's ground leg | fault tolerant to the station's safety requirements |
| Hold before deployables and RF | at least 30 min | at least 30 min |
| Random vibration test | 5.76 grms soft-stowed or 9.47 grms hard-mounted, 60 s per axis | 2.44 to 4.05 grms according to the cargo vehicle, 60 s per axis |
| Shock test | none required | – |
| Stowage before release | – | unpowered for up to a year |
| Batteries | JSC 20793 | JSC 20793 |
| Safety data packages | Phase 0/I, II and III at L-10, L-7 and L-4 months | Phase 0/I, II and III, reviewed by JAXA |

*[Source: [NRCSD-IDD], [NRDD-IDD], [JSSOD-ICD], [JSC20793]; read by text extraction for the GenCube research of December 2026, the double-wide document through a stored copy; the J-SSOD mass and length clauses read directly from the PDF]*

The launch itself is the milder part. The spacecraft rides as cargo, wrapped in foam inside a bag, and the soft-stowed random level is below EOSAT-1's 8.19 grms protoflight level; the thermal range inside the vehicle is close to room temperature, and no shock test is asked for. A spacecraft tested for a rideshare has margin against all of that, although the hard-mounted alternative, at 9.47 grms, is above the rideshare level and is the one to avoid.

The differences that cannot be enveloped come from the crewed vehicle and from the station's orbit.

- **Mass.** The limits follow from a ballistic-number rule that protects the station from a re-encounter, and from 2U upwards they are below the CDS figures. A spacecraft sized to a rideshare allowance is too heavy, and the limit is one of orbital safety, so it is not waived the way a dispenser allowance is negotiated. EOSAT-1 is 1.578 kg over the J-SSOD figure for its length (Table 4.2) and 0.378 kg over the Nanoracks double-wide figure.
- **Orbit.** About 400 km at 51.6°, with the short lifetime that goes with it (Chapter 1).
- **Inhibits.** Three deployment switches on independent inhibits, one of them in the battery's ground leg. A power system built with one or two switches in the positive line does not convert without rewiring. The series chain already has this form (Chapter 10, §10.2.3), which is one reason the series adopted it.
- **Rails.** Nanoracks asks for a rail edge radius of 0.5 ± 0.1 mm, where the CDS recommends at least 1 mm. The two do not overlap, so a set of rails is machined for one or for the other.
- **Battery.** JSC 20793 applies: acceptance testing of every flight battery, screening of the cell lot, and an evaluation of thermal-runaway propagation above 80 Wh, which EOSAT-1's pack exceeds. V1 Chapter 8 sets out the acceptance tests; Chapter 8 of this volume the evidence a provider expects.
- **Materials and crew safety.** Flammability, offgassing and toxicity are assessed for the time inside the pressurised volume, a full bill of materials is delivered, and sharp edges and touch temperatures are limited, none of which an uncrewed rideshare asks.
- **Review process and dormancy.** The safety data package matures through three phased reviews, at about ten, seven and four months before launch in Nanoracks' template, against the single range-safety declaration at L-6 months of the rideshare (Appendix B). The spacecraft may then wait unpowered for months, up to a year in the J-SSOD document, which the storage-drain budget of Chapter 8 has to carry.

A team that might fly either way designs to the stricter case in each line: the ISS mass and rail radius, three switches with a ground-leg inhibit, a battery below 80 Wh or with its propagation case made, and materials chosen for the crewed vehicle. EOSAT-1 does not take this route, and the table is here so that a reader's spacecraft can.

---

## 4.5 Envelope, mass and centre of gravity

### 4.5.1 Mass

The CDS gives typical maximum masses by size, 12.00 kg for 6U [CDS14 Table 1], and allows larger masses by agreement with the dispenser provider (CDS 2.2.10, as read by S1 extension E-01). Dispenser providers publish their own limits, qualified for the environments of the launchers they serve. EXOpod Nova's are 14.0 kg for 6U and 16.0 kg for 6UXL, 26.0 kg for 12U, qualified mainly against Falcon 9 environments and different for other launchers [EXONOVA Table 1].

The mass that matters is the launch mass, with propellant loaded and every flight item fitted, measured on the flight model (Chapter 11). A dispenser limit is a hard limit, and a team that plans to a limit without margin will find, at the final weighing, that harness, staking compound and thermal tape have used the margin it never had.

### 4.5.2 Envelope and protrusions

The rail section and length define the main envelope. Anything mounted on the faces between the rails, such as stowed solar panels, antennas, sun sensors or the heads of fasteners, must lie inside the volume the dispenser allows beyond the rail plane, which differs by face and by dispenser. EXOpod Nova tabulates a maximum protrusion from the rail and allows two "tuna can" protrusions on the end faces at a stated spacing [EXONOVA Table 1]. The manual's own note that 6UXL definitions vary between providers, and that customers should coordinate with Exolaunch, applies to every envelope dimension of the 366 mm class [EXONOVA Table 1].

### 4.5.3 Centre of gravity

The CG box limits how far the spacecraft's CG may lie from its geometric centre. An offset CG increases the local loads on the rails nearest to it and, during ejection, produces a moment about the CG that the guides must react and that may turn into tip-off rate as the spacecraft leaves (section 4.6). The CDS gives a 6U CG box of ±4.5 cm, ±2 cm and ±7 cm in its X, Y and Z axes [CDS14 Table 2]; EXOpod Nova gives ±45, ±20 and ±70 mm for 6U and 6UXL as a guideline and notes that larger offsets may be possible at the cost of higher local loads and tip-off rates [EXONOVA Table 2, 2.3]. The CDS X axis runs across the 226.3 mm width, which is EOSAT-1's Y axis, so in EOSAT-1's body frame both boxes become ±20 mm in X, ±45 mm in Y and ±70 mm in Z.

Figure 4.1 draws the box with EOSAT-1's wet and dry centres of gravity.

![Figure 4.1](figures/out/fig_v2_04_1_cg_box.png)

**Figure 4.1** — The CG box of CDS Rev. 14.1 (6U) and EXOpod Nova (6U, 6UXL), identical once mapped to EOSAT-1's body axes, with EOSAT-1's wet and dry CG from the unit layout of S1 extension E-10.

---

## 4.6 Ejection velocity and tip-off

### 4.6.1 Ejection

The dispenser's spring converts its stored energy into the spacecraft's kinetic energy, less friction and the energy left in the moving parts of the dispenser. The ejection velocity therefore falls with the spacecraft's mass. EXOpod Nova's manual plots ejection velocity against mass over a band of about 1.2 to 2.4 m/s, with the value for a particular spacecraft given in its mission ICD [EXONOVA Fig. 15, 2.4]. This volume assumes 1.5 m/s for EOSAT-1 [ASSUMPTION A5]. Then the spacecraft leaves with momentum and kinetic energy

$$p=mv=12.378\times1.5=18.57\ \mathrm{kg\,m/s}$$

$$E_k=\tfrac{1}{2}mv^2=13.93\ \mathrm{J}$$

and in the 120 s that the rideshare guide makes it wait before deploying anything [SXRPUG 3.3.4] it travels about 180 m from the dispenser, before orbital dynamics bend the relative path (Chapter 13 computes the relative motion; by the end of EOSAT-1's 30-minute timer it is about 5 km from the upper stage for an along-track release, against 2.7 km for a straight line).

### 4.6.2 Where tip-off comes from

Tip-off is the angular rate a spacecraft has when it leaves the dispenser. In an ideal dispenser the spring's force acts along a line through the CG and the spacecraft leaves without rotating. In a real one, three effects add rotation.

1. **CG offset.** If the CG is offset by a distance $e$ from the line of the pushing force, the force produces a moment $Fe$ about the CG.
2. **Friction and clamping asymmetry.** Unequal friction on the rails, or unequal clamping, adds a moment of the same kind.
3. **Release from the guides.** While the rails are inside the guides, the guides react any moment, so the spacecraft translates without rotating; as the rails leave the guides one end at a time, the remaining contact forces are no longer balanced.

A bound on the first effect follows from angular impulse. If the whole linear impulse $p=mv$ acted along a line offset by $e$ from the CG, with no guides, the spacecraft would leave with angular rate

$$\omega=\frac{mve}{I}$$

about the axis perpendicular to both the offset and the deployment direction. For EOSAT-1, with the CG 5.1 mm from the centre in the cross-section (S1 extension E-10) and the stowed moment of inertia about X of 0.18 kg m² (`aocs.yaml`), this bound is 30.1° per second. EXOpod Nova expects tip-off below 10° per second for all CubeSat types [EXONOVA 2.5], a third of the bound. The guides are the reason: they react the moment for most of the stroke, and only the part of the impulse that acts after the guides begin to release produces rotation. In this simple picture a 10° per second tip-off corresponds to about 33 % of the impulse acting unguided. The model is crude, but it shows the two levers a spacecraft team controls, the CG offset and the stiffness and finish of its rails, and why dispenser providers ask for a CG near the centre and for hard-anodised, smooth rails.

The direction of departure also varies. EXOpod Nova gives a separation half-cone angle of ±7.5° [EXONOVA 2.5], which Chapter 13 uses for the spread of relative trajectories.

### 4.6.3 From tip-off to detumble

Tip-off sets the initial condition for detumble, the first task of the attitude control system after separation. EOSAT-1 detumbles with magnetorquers under a B-dot law, $\mathbf{m}=-k\,\dot{\mathbf{B}}$, where $\mathbf{B}$ is the geomagnetic field measured in the body frame, $k$ = 5 × 10⁵ A m² per T/s and each rod saturates at 1.6 A m² (`aocs.yaml`). Two regimes govern the time it takes. At high rates the rods saturate and the torque is roughly constant, so the rate falls roughly linearly with time; at low rates the law is linear and the rate decays exponentially with a time constant $I/(kB^2)$. With the rms dipole field over a polar orbit at 513 km, the saturation boundary is near 4.7° per second and the time constant near 235 s; `aocs.yaml` quotes 400 s for a field of 30 µT. The detumble time therefore grows strongly with initial rate below a few degrees per second and more slowly above.

The simulator starts LEOP with random rates of 0.8 to 2.0° per second about each axis (`engine.py` `configure_separation_state`), a magnitude of at most 3.5° per second, which this volume takes as the expected case, and uses 10° per second, the dispenser's expectation, as the design case [EXTENSION X6]. The B-dot gain in `aocs.yaml` was tuned in a sweep from 14° per second, which envelopes both.

The angular momentum at 10° per second about X is $I\omega=0.18\times0.1745=0.0314$ N m s, close to the 0.037 N m s that EOSAT-1's four-wheel pyramid can store about each transverse axis (`aocs.yaml` comment). Detumble with the wheels would nearly saturate them at once; the magnetorquers, which exchange momentum with the Earth's field, are the right tool, and the configuration does not enable the wheels until commissioning.

---

## 4.7 Switches, access ports and RBF

### 4.7.1 Deployment switches

A CubeSat must be unpowered from integration into the dispenser until it leaves it. The CDS requires deployment switches that, while the spacecraft is in the dispenser, hold the power system disconnected, and it requires at least three independent inhibits on RF transmission, of which a timer may not count as one [CDS14 2.3.2, 2.3.7]. The rideshare guide adds that the shut-off must come from the mechanical separation signal rather than from software [SXRPUG 6.7.7].

The switches are usually plungers or roller levers on the rail ends or the rail faces, pressed by the pusher plate or the guides. Their design has four constraints.

- **Actuation by the dispenser.** The switch must be fully pressed by the dispenser's geometry with the spacecraft anywhere within its tolerance, and released as soon as the spacecraft leaves; the EXOpod Nova manual does not state a switch travel or force for the spacecraft's switches, so the mission ICD must.
- **Load path.** A plunger on a rail end is in the axial load path; it must take the pusher-plate load without being damaged, or sit beside the bearing area.
- **Bounce.** A switch may chatter during launch vibration or at release. The CDS asks that the spacecraft's timers restart if a switch is momentarily released (CDS 2.3.2; Chapter 10 designs the logic).
- **Independence.** Three inhibits that share a switch body or a harness are not independent.

EOSAT-1's switch architecture is extension X2: three separation switches on the −Z rail feet, two in series in the battery positive line and one in the return, with an RBF pin in series with all three [EXTENSION X2]. Chapter 10 counts the inhibits and their fault tolerance.

### 4.7.2 Remove-before-flight

The RBF item holds the spacecraft unpowered when it is out of the dispenser, during handling, test and integration. It must be removable after the spacecraft is inside the dispenser, which means its location must line up with an access window. EXOpod Nova has its own set of RBF items: a threaded pin for the door, removed last; a spring pin; a pin holding the deployment wagon during integration; and telemetry-toggler pins that simulate door-open and spring-deployed states for harness checks [EXONOVA 4.1.5, 5.2, 7.3].

### 4.7.3 Access ports

Once the spacecraft is inside the dispenser, the only way to reach it is through the dispenser's access windows: large windows on three sides and small ones on the end face, some of which may be blocked by the launch vehicle's harness near the connector [EXONOVA 4.2.5, 5.4]. EXOpod Nova provides no standard umbilical; custom connections are evaluated case by case [EXONOVA 5.4]. A spacecraft that needs a final charge, a software load or a check after integration must place its RBF pin, its charging connector and any test port where a window will be. That placement is fixed at the spacecraft's structural design review, long before the fit check reveals a mistake. Chapter 12 shows the consequences for the campaign and Problem 4.4 asks you to choose EOSAT-1's port locations.

---

## 4.8 Fit checks

A fit check puts the flight spacecraft, or a dimensionally identical model, into the flight dispenser or a test unit built to the same drawing, and shows that the two agree. EXOpod Nova offers TestPods for fit checks and testing and integration ground support equipment [EXONOVA 7]. A fit check confirms:

- rail dimensions and finish, measured before the check against the dispenser's tolerances;
- smooth insertion and ejection along the full length, without binding;
- full actuation of every separation switch with the spacecraft seated, and their release on removal, measured electrically;
- access to the RBF pin and to every port through the windows;
- clearance of every protrusion from the dispenser walls, door and window frames;
- the mass and, where the dispenser provider asks, the CG, from the mass-properties measurement (Chapter 11).

The fit check is often combined with a vibration test of the spacecraft inside a TestPod, which tests the spacecraft at the dispenser interface it will fly with and gives the inhibit-verification evidence the rideshare guide asks for during random vibration (Chapter 3).

---

## 4.9 Worked example: dispenser fit for EOSAT-1

**Inputs.** Table 4.1 lists them with their sources.

**Table 4.1** — Inputs to EOSAT-1's dispenser fit check.

| Input | Value | Source |
|---|---|---|
| Wet mass | 12.378 kg (12.0 kg dry + 0.378 kg of iodine) | `prop.yaml` |
| Envelope X × Y × Z | 100 × 226 × 366 mm | `geometry.yaml` `bus.size_m` |
| CG, wet and dry | (0.0, −5.1, +0.4) mm and (0.0, −5.3, −1.3) mm | S1 extension E-10 |
| Stowed wings | 10 mm stack on each ±Y face, centroid at y = ±123 mm | S1 extension E-10 |
| Stowed inertia | diag(0.180, 0.150, 0.060) kg m² | `aocs.yaml` `mass_properties` |
| Detumble parameters | B-dot k = 5 × 10⁵ A m²/(T/s), 1.6 A m² per rod, exit at 0.5°/s for 30 s | `aocs.yaml` |
| Separation rates | 0.8–2.0°/s per axis (expected); 10°/s (design) | `engine.py`; [EXONOVA 2.5]; X6 |
| Ejection velocity | 1.5 m/s | assumption A5, inside [EXONOVA Fig. 15] |
| Dispenser limits | CDS 6U 12.00 kg; EXOpod Nova 6U 14.0 kg, 6UXL 16.0 kg, rails 340.5/365.9 mm, section 100.0 × 226.3 mm; J-SSOD W6U 10.2 kg (340.5 mm) and 10.8 kg (366.0 mm), 1.33 kg/U | [CDS14], [EXONOVA], [JSSOD-ICD 2.1.5] |

**Method.** `analysis/ch04_dispenser_fit.py` compares each value with each limit and computes margins; `analysis/ch04_detumble.py` integrates a rigid-body B-dot model written for this book (centred dipole field, stowed inertia, saturating rods, no sensor noise) from initial rates of 2, 3.5, 5, 10 and 14° per second, each in eight random directions.

**Mass.** Table 4.2 sets the launch mass against each dispenser's limit.

**Table 4.2** — EOSAT-1 launch mass against dispenser limits (NUMBERS H1).

| Dispenser and size | Limit (kg) | Margin (kg) | Margin (% of limit) |
|---|---|---|---|
| CDS Rev. 14.1, 6U | 12.00 | −0.378 | −3.2 |
| EXOpod Nova 6U | 14.0 | +1.622 | +11.6 |
| EXOpod Nova 6UXL | 16.0 | +3.622 | +22.6 |
| J-SSOD W6U, 366.0 mm long | 10.8 | −1.578 | −14.6 |
| J-SSOD W6U, 340.5 mm long (shorter than EOSAT-1) | 10.2 | −2.178 | −21.4 |
| J-SSOD in-line 6U, 1.33 kg/U × 6 (a different form) | 7.98 | −4.398 | −55.1 |

The two W6U figures are one rule at two lengths. The J-SSOD document caps the ballistic number of the stowed satellite at 115 kg/m², computed with a drag coefficient of 2 and the mean of the three face areas; that gives 10.89 kg at 366.0 mm and 10.25 kg at 340.5 mm, which the clause states as 10.8 and 10.2 kg [JSSOD-ICD 2.1.5]. Earlier drafts of this volume used 6.8 kg for the W6U, a figure that appears in no revision of the document that could be read.

**Envelope.** EOSAT-1's 366 mm length is the 366.0 mm that CDS Rev. 14.1 draws for a 6U. Against Exolaunch's slots it is 25.5 mm longer than the 340.5 mm rail of the slot called 6U and 0.1 mm longer than the 365.9 mm rail of the 6UXL, inside that rail's ±0.5 mm tolerance. The 6UXL slot is the only EXOpod slot that takes it. The configured width of 226 mm is a rounded schematic value (`geometry.yaml` describes itself as schematic); the rail drawing must call up 226.3 ± 0.1 mm, because the clamping force and the fit depend on the real dimension.

The stowed wings are the item to watch. S1's layout places each wing stack 10 mm thick with its centroid at 123 mm from the centre plane, so its outer face is at 128 mm, 14.85 mm outboard of the rail plane at 113.15 mm. EXOpod Nova's Table 1 lists a maximum protrusion from the rail of 39.5 mm in its X direction, which is EOSAT-1's Y; if that figure applies to the ±Y faces, the wing stack fits with 24.65 mm to spare. The extracted manual text does not make the face assignment certain, and 6UXL definitions vary [EXONOVA Table 1].

**Design-review finding V2-DR-05: the stowed-wing protrusion must be confirmed against the dispenser envelope drawing.** The stowed solar wings (S1 E-10) lie 14.85 mm outboard of the ±Y rail planes. Options: (a) obtain the 6UXL usable-envelope drawing from Exolaunch and record the protrusion allowance for the ±Y faces in the ICD (expected outcome: compliant against the tabulated 39.5 mm); (b) if the allowance on those faces is smaller, recess the wing hinge line so the stack sits between the rails, which costs 6.4 mm of panel depth per side and moves S1's wing-panel analysis; (c) move to a dispenser that publishes a larger side allowance. The CDS, which would apply if the integrator flowed it down without relaxation, constrains protrusions more tightly than a dispenser with explicit side allowances; the ICD must name the governing document. Figure 4.2 shows the geometry.

![Figure 4.2](figures/out/fig_v2_04_2_envelope.png)

**Figure 4.2** — EOSAT-1's 226 × 366 mm body (grey) in an EXOpod Nova 6U slot (left, 340.5 mm rails) and 6UXL slot (right, 365.9 mm rails), to scale, with the stowed wing stacks of S1 extension E-10 (orange). The 6U slot is 25.5 mm too short.

**CG.** The wet CG at (0.0, −5.1, +0.4) mm lies inside the ±20, ±45, ±70 mm box, using 11.3 % of the Y allowance and 0.6 % of the Z allowance. Consuming the propellant, centred at z = +52 mm in S1's layout, moves the CG by −1.64 mm in Z (S1 NUMBERS H1b.2 gives −1.7 mm for the former 0.400 kg load), a negligible change for the dispenser but a reminder that the CG at launch is the wet one. Moving the 0.60 kg battery 30 mm would shift the CG by 1.45 mm (Problem 4.2).

**Inertia.** The configured inertia, diag(0.180, 0.150, 0.060) kg m², matches that of a uniform 12.0 kg box of EOSAT-1's dimensions, (0.185, 0.144, 0.061) kg m², within 5 %; it is a stowed inertia, as S1 extension E-15 notes, and is the right one for detumble before the wings deploy.

**Tip-off and detumble.** The unguided bound for EOSAT-1's 5.1 mm offset is 30.1° per second; the dispenser expects below 10° per second. Table 4.3 gives the detumble times.

**Table 4.3** — Time from separation rate to the DETUMBLE exit condition (|ω| < 0.5°/s for 30 s), independent B-dot model, eight rate directions per case (`ch04_detumble.py`). Orbit period 5 693 s.

| Initial rate (°/s) | Mean time (s) | Range (s) | Mean (orbits) |
|---|---|---|---|
| 2 | 1 207 | 617–1 712 | 0.21 |
| 3.5 (simulator maximum) | 2 141 | 1 831–2 576 | 0.38 |
| 5 | 2 575 | 2 389–2 860 | 0.45 |
| 10 (dispenser design case) | 3 248 | 2 934–3 751 | 0.57 |
| 14 (aocs.yaml sweep) | 3 936 | 3 645–4 299 | 0.69 |

Figure 4.3 plots the same detumble times against the initial rate.

![Figure 4.3](figures/out/fig_v2_04_3_detumble.png)

**Figure 4.3** — Detumble time against initial body rate from the independent B-dot model (mean and range over eight rate directions), with the simulator's own sweep from 14°/s recorded in `aocs.yaml` (4 322 s) and the dispenser's tip-off expectation.

From the design-case 10° per second EOSAT-1 detumbles in 3 248 s (54 min) on average and in 3 751 s (63 min) in the worst direction, within the first orbit. Because detumble starts only after the operators power the AOCS during the first contacts (LEOP-007), the detumble time adds to the LEOP timeline after the 30-minute silent period, and the energy for it comes from a battery that is roughly power-neutral while the stowed spacecraft tumbles (NUMBERS H3e; Chapter 8).

**Design-review finding V2-DR-04: EOSAT-1 depends on a dispenser-specific mass and length allowance.** EOSAT-1 exceeds the CDS 6U mass by 0.378 kg (3.2 %), and its 366 mm length, the CDS Rev. 14.1 length for a 6U, is 25.5 mm too long for the 340.5 mm rail that Exolaunch calls a 6U. It can fly only in a dispenser that publishes a slot of the 366 mm class, the 6UXL in Exolaunch's naming, with at least 12.378 kg plus margin. The series baseline teaches the mass exceedance as a real allocation case. Options: (a) the reference choice, an EXOpod Nova 6UXL slot (16.0 kg, 365.9 mm), with the allowance written into the ICD and a waiver against the CDS mass recorded if the integrator flows the CDS down (Chapter 11); (b) reduce the mass by 0.378 kg plus a margin to fit a CDS-compliant 6U, which still leaves the length problem; (c) redesign to 340.5 mm, which removes 25.5 mm of length from the propulsion and imager bays. Option (a) costs nothing in design but narrows the choice of dispenser and, with it, of flights; the trade of Chapter 1 assumed it.

**Design-review finding V2-DR-20: the iodine thruster's length (4 December 2026).** The NPT30-I2-class unit that replaced the monopropellant module is 96 × 96 × 113 mm (ThrustMe brochure), and `geometry.yaml` mounts it on the −X face firing along +X, where the bus is 100 mm deep. Unless it is turned to lie along body Y or Z, it protrudes about 13 mm beyond the −X face before brackets and connectors (S1 finding S1-DR-11). The EXOpod Nova user manual's protrusion allowance for that face has to be checked against the unit, and the ICD's envelope row updated, before the interface is frozen. Owner: V2 with S1.

**Sanity check.** The mass margins reproduce the volume's baseline (NUMBERS H1b, H1c, H1d) and S1 extension E-01. The CG check reproduces S1 NUMBERS H1b.3. The configured inertia agrees with the uniform-box formula. The detumble model's mean of 3 936 s from 14° per second, with a worst direction of 4 299 s, is 9 % and 0.5 % below the simulator's 4 322 s; the simulator includes magnetometer noise and a fuller field model, which slow convergence, so the independent model is expected to be slightly faster. And the detumble times grow with initial rate in the two regimes the analysis predicts: steeply below the 4.7° per second saturation boundary, nearly linearly above it.

---

## Summary

The dispenser is the CubeSat's launch interface. A rail dispenser holds the spacecraft by its four corner rails, preloads them in modern designs, and releases it by opening a door and letting a spring push it out; a tab dispenser clamps two tabs along the spacecraft's base. Each asks for a structure built for its own holding method, and the choice between them is made with the launch route.

The fit of a spacecraft to a dispenser is a set of table checks with margins: mass against the slot limit, rail length and section against the slot's tolerances, protrusions against the usable envelope, CG against the box. EOSAT-1 fits an EXOpod Nova 6UXL slot with 3.622 kg of mass margin and 0.1 mm on length within tolerance, and fits no CDS-limited 6U slot (V2-DR-04); its stowed wings must be confirmed against the dispenser's side envelope (V2-DR-05). The spring ejects it at about 1.5 m/s; tip-off, bounded at 30° per second for an unguided impulse through its CG offset and expected below 10° per second because the guides react most of the moment, leads to a detumble of under an hour with its magnetorquers. Separation switches, RBF items and access ports complete the interface, and a fit check proves it.

---

## Problems

**4.1** A 12U spacecraft has a launch mass of 24.0 kg and a CG at (10, 30, 40) mm from its geometric centre in the EXOpod frame (X across the 226.3 mm width). Check it against EXOpod Nova's 12U mass limit and CG guideline.
*Answer: mass margin +2.0 kg against 26.0 kg (7.7 %); CG within the 12U box of ±45, ±45, ±70 mm, using 22 %, 67 % and 57 % of the allowances.*

**4.2** EOSAT-1's 0.60 kg battery is moved 30 mm in −Y. By how much does the CG move, and what fraction of the Y allowance is then used?
*Answer: 1.45 mm; the CG moves from −5.1 to −6.55 mm, 14.6 % of the ±45 mm allowance.*

**4.3** A spacecraft of 12.378 kg is ejected at 1.5 m/s with its CG 5 mm off the line of the pushing force. Compute the unguided tip-off bound about EOSAT-1's X and Y axes, and the fraction of the impulse that may act unguided if tip-off must stay below 10°/s.
*Answer: 29.6°/s about X (I = 0.180 kg m²) and 35.5°/s about Y (I = 0.150 kg m²); about 34 % and 28 %.*

**4.4** Choose locations for EOSAT-1's RBF pin, charging connector and test port, given EXOpod Nova's large windows on three sides and small windows on the end face, the stowed wings on ±Y, the imager aperture on −Z and the star trackers on +Z. Justify each.
*Answer guide: place RBF and connectors on ±X (no wings, large windows on two sides), away from the connector end where the vehicle harness may block windows; keep −Z (imager) and +Z (trackers) clear; check each against the dispenser's window drawing at the fit check.*

**4.5** EOSAT-1 must fly in a 340.5 mm 6U slot. What must change, and which other volumes' analyses would be affected?
*Answer guide: remove 25.5 mm of length (propulsion bay or imager bay), keep mass ≤ 14.0 kg for EXOpod 6U (margin then 1.622 kg) or ≤ 12.00 kg for a CDS-limited slot (−0.378 kg); S1 (structure and modes), S2 (thermal nodes), S5 (tank volume and Δv budget), P1 (imager focal length 84.5 mm and baffle) would all change.*

**4.6** EXOpod Nova's slot telemetry has a door-status and a wagon-status reed switch, both normally open, closing when the door is fully open and when the wagon reaches the front respectively. Write the integration check that proves both switches and EOSAT-1's own three separation switches before close-out.
*Answer guide: with the spacecraft seated, measure continuity of each EOSAT-1 separation switch (open, power path broken) and of the RBF; with the dispenser's telemetry-toggler pins fitted, confirm the vehicle harness reads door-open and wagon-deployed states; remove togglers and confirm open circuits (> 1 MΩ, [EXONOVA Table 7]); record all readings in the close-out log.*

**4.7** Using Table 4.3, how long does EOSAT-1 take to detumble from the dispenser's 10°/s design case and from the simulator's expected maximum of 3.5°/s? Why does the time not scale in proportion to the initial rate?
*Answer: 3 248 s (0.57 orbit) and 2 141 s (0.38 orbit) on average. Above about 4.7°/s the rods saturate and the rate falls roughly linearly; below it the decay is exponential with a time constant near 235 s, so the last few degrees per second take a large share of the time.*

**4.8** Compute EOSAT-1's ejection momentum and kinetic energy at 1.5 m/s and its distance from the dispenser when the rideshare guide's 120 s waiting time ends. If the spring stored 20 J, what fraction went into the spacecraft's motion?
*Answer: 18.6 kg m/s; 13.93 J; 180 m; 70 % (13.93/20), the rest in friction and the dispenser's moving parts.*

---

## References

Keys refer to `SOURCES.md`.

- [CDS14] Johnstone, A. (The CubeSat Program, Cal Poly SLO), *CubeSat Design Specification (1U–12U)*, Rev. 14.1, CP-CDS-R14.1, February 2022.
- [EXONOVA] Exolaunch GmbH, *EXOpod Nova User Manual — Advanced Cubesat Deployment System*, Rev. 1.2, June 2024.
- [EXOPAGE] Exolaunch, "EXOpod" product page (EXOpod Nova; mass up to 30 % above CDS limits).
- [HEVNER11] Hevner, R., Holemans, W., Puig-Suari, J., Twiggs, R., "An Advanced Standard for CubeSats", 25th AIAA/USU Conference on Small Satellites, Logan UT, 2011 (slides SSC11-II-3).
- [CSDSPEC] Planetary Systems Corporation (Rocket Lab), *Canisterized Satellite Dispenser Payload Specification for 3U, 6U and 12U*, 2002367 Rev. F, 2018.
- [JSC20793] NASA Johnson Space Center, *Crewed Space Vehicle Battery Safety Requirements*, JSC 20793 Rev. D, March 2017.
- [JSSOD] JAXA Human Spaceflight Technology Directorate, "JEM Small Satellite Orbital Deployer (J-SSOD)" web page.
- [JSSOD-ICD] JAXA, *JEM Payload Accommodation Handbook, Vol. 8, Small Satellite Deployment Interface Control Document*, JX-ESPC-101133-E, Revision E, April 2023, clauses 2.1.2 and 2.1.5.
- [NRCSD-IDD] Nanoracks, *NanoRacks CubeSat Deployer (NRCSD) Interface Definition Document*, NR-NRCSD-S0003, 29 May 2018.
- [NRDD-IDD] Nanoracks, *NanoRacks DoubleWide Deployer (NRDD) Interface Definition Document*, NR-NRCSD-S0002 Rev. A, 20 September 2017.
- [QUADPACK] ISISPACE, "QuadPack CubeSat deployer" product page (12U European launch adapter).
- [SOA26] Weston, S. (ed.), *State-of-the-Art Small Spacecraft Technology*, NASA/TP-20260003140, NASA Ames Research Center Small Spacecraft Systems Virtual Institute, May 2026. Chapter 10 "Integration, Launch, Deployment, and Orbital Transport".
- [SXRPUG] Space Exploration Technologies Corp., *Rideshare Payload User's Guide*, Version 11, August 2026.
