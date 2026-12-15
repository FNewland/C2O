# Chapter 9 — Wire and Deployable Antennas

> **Recommended background.** Chapter 8 of this book (directivity, gain, polarisation, impedance and the far field); JPL's *Spaceborne Antennas for Planetary Exploration* [DESCANSO8] for the design practice of low-gain spacecraft antennas; the product descriptions of two open CubeSat antenna systems [ES_UHFANT, ISIS_ANT] for what flies today. The chapter feeds Chapter 11 (accommodation), Chapter 12 (matching networks and baluns) and Chapter 14 (deployment and pattern tests).

Almost every small spacecraft carries a wire antenna somewhere. At VHF and UHF a patch or a horn of useful gain would be larger than the spacecraft, so the radiator is a length of metal tape or wire, folded against the body for launch and released in orbit. These antennas are simple to draw and easy to get wrong. Their length is set by the wavelength, so a 437.5 MHz dipole is longer than the 226 mm face of a 6U it is mounted on; their impedance is set by everything within a tenth of a wavelength of them, which on a CubeSat means the whole spacecraft; and they have to deploy, once, after months in a dispenser, at the cold end of their temperature range. This chapter derives the dipole and the monopole, extends them to the turnstile, describes the balun and matching network that join a balanced antenna to an unbalanced radio, sets out how deployment mechanisms work and fail, and then puts the EOSAT-1 beacon dipole on the body with a moment-method model to see what the spacecraft does to its impedance and pattern.

## Learning outcomes

By the end of this chapter, you will be able to:

1. Design monopoles, dipoles and turnstiles for VHF and UHF: length, impedance, balun and pattern, and say when the closed-form results stop being trustworthy.
2. Explain tape-spring, burn-wire and thermal-knife deployment, list their failure modes and specify their verification.
3. Estimate the effect of the spacecraft body on a wire antenna's pattern and impedance with a thin-wire moment-method model, and check the model before believing it.
4. Choose between linear and circular polarisation for a beacon on a tumbling spacecraft from coverage statistics.

---

## 9.1 The half-wave dipole and the quarter-wave monopole

### 9.1.1 Current and far field

A centre-fed dipole is two collinear conductors of total length $L$ driven at a small gap. When the wire radius $a$ is much smaller than both $L$ and the wavelength $\lambda$, the current on it is close to a standing wave that vanishes at the tips:

$$I(z) = I_m \sin\left(k\left(\frac{L}{2} - |z|\right)\right)$$

with $k = 2\pi/\lambda$ and $z$ measured from the feed. Integrating the radiation from each current element $I(z)\,dz$ over the length gives the far field. For the half-wave case, $L = \lambda/2$, the integral closes neatly and the electric field at distance $r$ and angle $\theta$ from the wire axis is

$$E_\theta = j\eta_0 \frac{I_m e^{-jkr}}{2\pi r} \frac{\cos\left(\frac{\pi}{2}\cos\theta\right)}{\sin\theta}$$

with $\eta_0 \approx 376.7\ \Omega$ the impedance of free space. The pattern is a doughnut about the wire: maximum broadside ($\theta = 90°$), zero along the axis, linearly polarised along the wire. Integrating $|E_\theta|^2$ over the sphere gives the radiated power, and dividing the broadside intensity by the average gives the directivity, 1.64, or 2.15 dBi. The half-power beamwidth in any plane containing the wire is 78°; in the plane perpendicular to it the pattern is a circle.

### 9.1.2 Impedance by the induced-EMF method

The input impedance is what the radio sees, and it decides how much of the transmitter's power reaches the antenna. The induced-EMF method computes it by assuming the sinusoidal current above, finding the field that current produces on the wire's own surface, and integrating that field against the current. The result for a dipole of any length is a sum of sine and cosine integrals of $kL$; referred to the input terminals it gives, for $L = \lambda/2$,

$$Z_{in} = 73.1 + j42.5\ \Omega$$

the textbook figure, which `analysis/ch09_dipole.py` reproduces as 73.08 + j42.52 Ω. In practice the resistance is almost independent of radius, because it is set by the radiated power, which depends only on the current distribution. The reactance is positive at exactly half a wavelength, so a dipole that is to present a real impedance must be cut a few per cent shorter than $\lambda/2$; how much shorter depends on the radius, through the term in $\ln(L/a)$ that the induced-EMF reactance carries.

The method has a weakness the engineer should know about. It assumes the current shape instead of solving for it, so it is accurate for very thin wires and drifts as the wire gets thicker. A tape spring 5 mm wide is not very thin at the resolution that matters for matching. Section 9.5 solves for the current numerically, and Figure 9.1 compares the two.

### 9.1.3 The monopole and image theory

A quarter-wave conductor standing on a large conducting plane behaves, above the plane, exactly like one half of a half-wave dipole, because the plane's boundary condition is reproduced by a mirror-image current below it. The consequences follow at once. The monopole's input impedance is half the dipole's, 36.5 + j21.3 Ω; it radiates only into the half-space above the plane, so its directivity doubles to 3.28 (5.16 dBi); and it is unbalanced, with one terminal on the plane, which suits a coaxial feed.

On a CubeSat the plane is small. The image is exact for an infinite plane; for a plane a few tenths of a wavelength across, currents flow on the plane's edges and back faces, the pattern tilts and fills in, and the impedance moves. A 145.9 MHz monopole on the 100 × 100 mm end face of a 1U has a ground plane 0.05 wavelengths across: the "monopole" is then one arm of an asymmetric dipole whose other arm is the spacecraft. VHF CubeSat antennas are therefore often dipoles or turnstiles even when a monopole would be lighter, and any wire antenna on a small spacecraft needs the body model of Section 9.5.

*[Source: dipole theory as summarised in DESCANSO8 and YUEN82 Ch. 8; numbers from `analysis/ch09_dipole.py`]*

### 9.1.4 Bandwidth and the cost of a mismatch

A wire antenna's useful bandwidth is usually set by its impedance; its pattern changes much more slowly with frequency. For a resonant antenna of quality factor $Q$, the bandwidth within which the VSWR stays below $S$ about the resonant resistance is $(S-1)/(Q\sqrt{S})$ of the centre frequency. The EOSAT-1 dipole's 2:1 bandwidth is 52.5 MHz, 12 % of 437.5 MHz, which corresponds to a $Q$ of 5.9, against a channel a few kilohertz wide inside the 435–438 MHz band, so at UHF the design problem is the mismatch at the operating frequency. The fraction of available power that a mismatch reflects is $|\Gamma|^2$, with

$$\Gamma = \frac{Z_{in} - Z_0}{Z_{in} + Z_0}$$

so the mismatch loss is $-10\log_{10}(1 - |\Gamma|^2)$ (Chapter 8). A half-wave dipole fed directly from 50 Ω coaxial cable presents a VSWR of 2.34 at 437.5 MHz with the radius used here and loses 0.76 dB; trimmed to resonance it presents 1.44 and loses 0.14 dB. On the body, as Section 9.6 shows, the numbers are much worse.

---

## 9.2 Turnstiles and circular polarisation from wires

### 9.2.1 Two dipoles in quadrature

Two half-wave dipoles crossed at right angles and fed with equal currents 90° apart form a turnstile. Along the axis perpendicular to both wires, the two fields are equal in amplitude, orthogonal in direction and in time quadrature, so the radiated wave is circularly polarised. In the plane of the wires the field is linear, because in any direction in that plane one dipole is seen end-on and contributes nothing. Between the axis and the plane the polarisation is elliptical, with axial ratio growing as the direction approaches the plane.

The total pattern fills the doughnut nulls of a single dipole. With the two dipoles uncoupled (crossed dipoles at a common centre have zero mutual impedance by symmetry), the radiated power doubles and the axial intensity doubles, so the directivity along the axis stays at 2.15 dBi, and in the plane of the wires it is 3 dB lower. `analysis/ch09_beacon_coverage.py` builds this pattern from the two dipole fields and finds a maximum of 2.15 dBi and no direction below −3 dBi.

### 9.2.2 Sense reverses on the far side

A turnstile radiates right-hand circular polarisation (RHCP) along one axis and left-hand (LHCP) along the opposite axis. The physical currents are the same for both directions; what changes is the direction of propagation, and handedness is defined relative to it. For a spacecraft that holds attitude this does not matter: the turnstile is mounted so that its RHCP hemisphere faces the Earth. For a tumbling spacecraft it matters a great deal, because a circularly polarised ground antenna of one sense receives very little from the other sense, and half the time the spacecraft presents its wrong side.

### 9.2.3 Linear or circular for a tumbling beacon

The question is quantitative. Let the station's direction be uniformly distributed over the spacecraft's body sphere, which is what a slow random tumble produces over a pass. A linear dipole received by a circular ground antenna loses 3.01 dB in every direction, the polarisation mismatch between linear and circular. The ionosphere rotates the plane of a linear wave by Faraday rotation, by an angle that scales as the electron content divided by the square of the frequency and changes along a pass, so that at UHF it can exceed a full turn [ITU_P531]; against a circular ground antenna that rotation costs nothing extra, which is why `ttc.yaml` carries 3.0 dB of polarisation loss on the beacon and why circular ground antennas are the norm at UHF. A turnstile delivers full gain into a co-polarised ground antenna on its good side and much less on its wrong side.

**Table 9.1** — Fraction of the sphere (equivalently, of random attitudes) in which the gain delivered to a circularly polarised ground antenna is at least the threshold. Half-wave dipole includes the 3.01 dB linear-to-circular loss; turnstile counts only the co-polarised component.

| Threshold | Dipole, total gain | Dipole into circular | Turnstile, total gain | Turnstile into circular |
|---|---|---|---|---|
| 0 dBi | 54.6 % | 0.0 % | 40.2 % | 17.2 % |
| −3 dBi | 77.0 % | 54.6 % | 100 % | 40.7 % |
| −6 dBi | 88.2 % | 77.0 % | 100 % | 59.8 % |
| −10 dBi | 95.2 % | 90.5 % | 100 % | 76.4 % |
| −15 dBi | 98.4 % | 96.9 % | 100 % | 87.6 % |

*[Source: `analysis/ch09_beacon_coverage.py`, closed-form patterns on a 0.25° grid]*

Table 9.1 answers the question for a beacon that must be heard whatever the attitude. Above −10 dBi the linear dipole covers 90.5 % of attitudes into a circular station and the turnstile 76.4 %, because the turnstile's wrong-sense hemisphere costs more than the dipole's axial nulls. The turnstile wins when the spacecraft points its good side at the Earth, or when the ground station can switch between RHCP and LHCP, as many amateur and university stations can. For EOSAT-1, whose beacon exists to be heard when everything else has failed, including attitude control, the simple dipole is the better choice; the configured 3.0 dB polarisation loss is the honest price of it.

---

## 9.3 Baluns and feed networks for wires

### 9.3.1 Why a dipole needs a balun

A dipole is balanced: its two terminals carry equal and opposite currents and neither is at ground potential. A coaxial cable is unbalanced: the inner conductor carries the signal current, and the return flows on the inside of the shield. Connect the cable straight to the dipole and the shield's outer surface becomes a third conductor attached to one arm. Current flows on it, the cable radiates, the pattern skews towards the cable side, and the impedance the radio sees depends on how the cable is routed through the spacecraft. On a CubeSat the "cable" may be a 30 mm trace on the antenna board followed by a coaxial run to the radio, and the common-mode current then flows on the board's ground and the structure as well.

A balun (balanced-to-unbalanced transformer) forces equal and opposite currents on the two arms and blocks common-mode current on the feed. Four families are used on small spacecraft:

- **Transmission-line baluns.** A quarter-wave sleeve (bazooka) or a folded quarter-wave stub presents a high impedance to common-mode current at one frequency. At 437.5 MHz a quarter wave in PTFE cable is about 0.11 m (Problem 9.2 computes the related phasing line), which is long for a CubeSat antenna board.
- **Ferrite-loaded transformers.** A current balun wound on a ferrite core chokes common-mode current over a wide band. Compact, but the ferrite's properties change with temperature and its outgassing must be checked.
- **Lumped LC baluns.** A lattice of two inductors and two capacitors gives ±90° phase shifts that produce balanced outputs at one frequency; small, printable on the antenna board, narrow-band, which suits a single beacon channel.
- **Integrated balun-hybrids.** Commercial CubeSat antenna systems combine the balun, the matching network and, for turnstiles, the phasing network on one board inside the deployer [ISIS_ANT].

### 9.3.2 Phasing a turnstile

The quadrature feed of a turnstile can be made with a quarter-wave delay line in one arm or with a 90° hybrid coupler. The delay line is frequency-dependent and its phase drifts with temperature through the cable's dielectric; the hybrid also gives the second, opposite-sense port, which a dual-polarised design can use. Section 12.4 treats hybrids as feed components.

### 9.3.3 Matching

Even a resonant dipole on a balun does not present 50 Ω: free-space resonance gives about 72 Ω with the radius used here, and on the spacecraft the resistance can be far lower. A two-element L-section (one series reactance, one shunt reactance) matches any load resistance $R$ to $Z_0$ at one frequency. Its loaded quality factor is set by the transformation ratio,

$$Q = \sqrt{\frac{Z_0}{R} - 1}$$

and from $Q$ the series and shunt reactances follow directly: $X_s = QR - X$, where $X$ is the load reactance being absorbed, and $B_p = Q/Z_0$ on the 50 Ω side. A large ratio means a high $Q$, a narrow matched bandwidth and more loss in the components, because each component's loss resistance is in series with a larger circulating current. Section 9.6 designs the match for the EOSAT-1 dipole, and Chapter 12 generalises the method.

---

## 9.4 Deployment mechanisms and their failure modes

### 9.4.1 Tape springs

The radiating element of most CubeSat UHF and VHF antennas is a tape spring: a thin strip of spring steel or beryllium copper with a curved cross-section, like a carpenter's tape measure. Rolled or folded flat, it stores strain energy; released, it snaps straight and its curved section locks it rigid. It needs no hinge, no motor and no latch, and the element is its own spring. Commercial products stow two to four elements wound inside a frame on one face and release them together [ISIS_ANT, ES_UHFANT].

The tape's properties set three design parameters. Its length is the electrical length, trimmed after the body effect is known (Section 9.6). Its width and curvature set the stiffness of the deployed element and the equivalent wire radius: a thin flat strip of width $w$ behaves electrically like a round wire of radius $w/4$, which is the radius used for the EOSAT-1 model `[ASSUMPTION: tape width 5 mm, equivalent radius 1.25 mm]`. Its stored energy sets how violently it deploys and how much it can push through friction or a snag.

### 9.4.2 Hold-down and release

Something must hold the stowed elements against the launch loads and let them go on command. Three mechanisms dominate.

- **Burn wire.** A loop of high-strength polymer line (ultra-high-molecular-weight polyethylene is common) restrains the elements and is wrapped around a resistor or a nichrome wire. Current through the resistor melts the line. The EnduroSat UHF antenna uses this principle with three redundant burn-wire circuits and feedback switches [ES_UHFANT].
- **Thermal knife.** A heated element cuts the restraint line; ISIS's antenna system uses redundant heaters of this kind and states a deployment power of 2 W [ISIS_ANT]. As a purchased unit it also has a supply and a control bus of its own (3.3 V and I2C in its 2020 datasheet), listed with the radios in Chapter 6, Table 6.3.
- **Spring hinge and latch.** For rigid elements (a helix base, a patch panel, a boom) a torsion-spring hinge drives the deployment and a latch holds the end position. S1, *Spacecraft Structures*, sizes the spring torque with the motorisation factors of ECSS.

The release is electrically simple: a switched current through a resistor of a few ohms for some tens of seconds. With a 5 Ω heater `[ASSUMPTION]` and the 2 W of ISIS_ANT, the current is 0.63 A at 3.16 V.

### 9.4.3 How deployments fail

A deployment happens once, cannot be repaired, and is often the first irreversible act of the mission. The failure modes worth listing in the FMEA are these.

1. **The restraint does not part.** Heater open circuit, connector unmated, line wrapped so that the melted region does not separate, or too little energy at the cold case. Mitigation: two or more independent circuits, each able to cut the line alone; burn time sized at the coldest predicted temperature; continuity monitoring before launch and in orbit.
2. **Partial deployment.** An element snags on a fastener, a cable tie or the edge of a solar panel; the tape kinks; one of several elements stays wound. The antenna then radiates, but with a different impedance and pattern. Mitigation: keep-out zones along each element's deployment path (an S1 interface), deployment tests on the flight-representative structure.
3. **Premature release.** Vibration loosens the restraint, or a stray command fires the heater in the dispenser. The CubeSat Design Specification requires deployables to stay stowed until 30 minutes after the deployment switches are released [CDS], and a premature release inside a dispenser can jam the dispenser door. Mitigation: line preload checked after vibration; inhibits on the heater circuit (Chapter 14 and V2, *Launch Interfaces and Procurement*).
4. **Cold-welding and stiction.** Bare metal surfaces in contact for months in vacuum can stick; a tape held flat for a long storage period can relax. Mitigation: coatings at contact points, storage-duration qualification, deployment tests after the longest expected storage.
5. **Wrong deployment indication.** A microswitch that reports "deployed" when the element is caught, or "stowed" when it has gone. Mitigation: two independent indications (a switch and an RF observable, such as a change in receive level or a VSWR reading).

### 9.4.4 Telemetry and the EOSAT-1 sequence

The EOSAT-1 simulator models what operations sees of a deployment: a readiness flag (`ttc.antenna_deployment_ready`, 0x0535, false if the release circuit's continuity check fails), a sensor state (0x0536: 0 unknown, 1 stowed, 2 deployed, 3 partial or jammed) and the deployed flag 0x0520 that gates the HIGH rung. The LEOP manual commands the primary burn wire when the 30-minute separation timer expires, waits about 60 s, and fires the redundant circuit after a 60 s timeout if no deployment is seen; deployment is confirmed by microswitch telemetry or by an improvement in received level. With the antenna stowed, the simulator reduces the S-band link margin by 6 dB. Figure 9.2 draws the sequence against the CubeSat Design Specification's two clocks.

![Figure 9.2](figures/out/fig_s8_09_2_deploy_sequence.png)

**Figure 9.2** — EOSAT-1 antenna deployment after separation, drawn from the LEOP manual's timings: separation timer with the receiver on and the transmitter off, primary and redundant burn-wire attempts, the deployment-sensor transition and the first transmission, against the CDS limits of 30 minutes for deployables and 45 minutes for transmitters.

*[Source: `sim/configs/eosat1/manual/09_leop.md` §3.4 and the LEOP timeline; `ttc_basic` antenna sensor states; CDS]*

### 9.4.5 Verification of a deployable antenna

A deployment requirement is verified by test, and the tests are expensive in the one resource a deployment does not have: repeatability. The usual programme, which V1, *Assembly, Integration and Test*, places in the test flow, is:

- functional deployments of the engineering model at ambient, hot and cold temperature, in vacuum if the restraint's melting behaviour or the tape's stiffness depends on it, with high-speed video;
- deployment of the flight unit after the vibration test, to show that the launch loads have not disturbed the stowage, followed by re-stowing with a controlled procedure and an inspection;
- burn-circuit tests at the minimum bus voltage and the coldest temperature, to show that one circuit alone cuts the line with margin on time;
- a final continuity check before integration into the dispenser, with the heater circuit inhibited.

The pattern and impedance of the deployed antenna are verified separately, on a mock-up or the flight spacecraft, as Chapter 14 describes; CASTRO23 documents a full build-and-test sequence, including range measurements, for a small-satellite deployable UHF helix [CASTRO23].

---

## 9.5 The body as part of the antenna

### 9.5.1 Why the body matters at UHF

At 437.5 MHz a wavelength is 0.685 m and the 6U body is 0.366 m long: a little over half a wavelength. The body is therefore close to resonant itself, and any current the dipole induces on it radiates as efficiently as the dipole does. The dipole's arms, mounted on a face, are a few centimetres from that conductor. Two simple models bracket the outcome. If the face were an infinite plane, image theory would replace it by a reversed image dipole a distance $2h$ behind the real one; for a standoff $h$ of 15 mm, $2h/\lambda = 0.044$, and the dipole and its image would almost cancel, giving a radiation resistance of a few ohms. If the face were very small, the dipole would behave as in free space. The real face is 0.226 m wide across the dipole and 0.366 m long, neither small nor infinite, so the answer has to be computed.

### 9.5.2 A thin-wire moment method

The method of moments (MoM) solves for the currents directly. Approximate every conductor, wires and body alike, by straight thin-wire segments joined at nodes. A body surface becomes a wire grid; the equal-area rule sets the grid wire radius at the grid spacing divided by $2\pi$, so that the wires' surface area equals the plate's. Expand the unknown current as a set of pulses, each running from the centre of one segment, through a shared node, to the centre of a neighbouring segment; a node shared by $d$ segments carries $d-1$ such pulses, which enforces Kirchhoff's current law at every junction of the grid. The charge follows from continuity: a pulse of current $I_n$ leaving segment $a$ and entering segment $b$ leaves charge $-I_n/(j\omega)$ spread over segment $a$ and puts $+I_n/(j\omega)$ on segment $b$.

The scattered field of all the pulses is written from the vector potential $\mathbf{A}$ and the scalar potential $\Phi$,

$$\mathbf{E}^s = -j\omega\mathbf{A} - \nabla\Phi$$

with the thin-wire Green's function $G(R) = e^{-jkR}/(4\pi R)$ and the reduced kernel $R = \sqrt{d^2 + a^2}$, $d$ being the distance from the observation point to the source point on the wire axis. The boundary condition on a perfect conductor is that the total tangential electric field vanishes. Instead of imposing it everywhere, impose it in integral form along the path of each pulse $m$: the line integral of the scattered field along the path must cancel the impressed voltage $V_m$, which is the feed voltage for the pulse that crosses the feed gap and zero for all the others. Each pulse $n$ contributes to path $m$ through a vector-potential term and a charge term, which gives one row of a linear system

$$\sum_n Z_{mn} I_n = V_m$$

$$Z_{mn} = j\omega\mu_0 \sum_{h \in m}\sum_{h' \in n} (\boldsymbol{\Delta}_h\cdot\boldsymbol{\Delta}_{h'})\,\bar{G}_{h'}(\mathbf{r}_h) + \frac{1}{j\omega\varepsilon_0}\left[\bar{G}_{b_n}(\mathbf{c}_{b_m}) - \bar{G}_{a_n}(\mathbf{c}_{b_m}) - \bar{G}_{b_n}(\mathbf{c}_{a_m}) + \bar{G}_{a_n}(\mathbf{c}_{a_m})\right]$$

Here $h$ and $h'$ run over the two half-segments of each pulse path, $\boldsymbol{\Delta}$ is the vector along a half-segment in the direction of current flow, $\bar{G}_s(\mathbf{r})$ is the Green's function averaged over segment or half-segment $s$ and evaluated at $\mathbf{r}$, $\mathbf{c}$ are segment centres and $a_n$, $b_n$ are the segments where pulse $n$ starts and ends. The $1/R$ part of each average is integrated in closed form (an inverse hyperbolic sine) and the smooth remainder by eight-point Gauss–Legendre quadrature. Solving the system gives every current; the input impedance is $V/I$ at the feed, and the far field is the sum of the pulses' radiation with their phases. The solver is `analysis/ch09_mom.py`, about 200 lines of NumPy. Full-featured method-of-moments codes of the NEC family, freely available through front ends such as 4nec2 [NEC4], use refined current expansions on the same principle, and the openEMS finite-difference time-domain solver [OPENEMS] is the independent full-wave check for surfaces that a wire grid represents poorly.

### 9.5.3 Checking the solver before believing it

A home-made field solver is a hypothesis until it has passed tests whose answers are known. `analysis/ch09_dipole.py` runs four.

1. **Power balance.** The power radiated, found by integrating the computed far field over the sphere, must equal the input power $\frac{1}{2}\mathrm{Re}(VI^*)$ for a lossless structure. For the isolated dipole the ratio is 0.9998; for every body configuration in Section 9.6 it lies between 0.987 and 1.002.
2. **Limiting case.** A very short dipole must have directivity 1.5 (1.76 dBi). The solver gives 1.77 dBi.
3. **Second method.** The resonant length of the isolated dipole from the MoM, 0.3245 m, agrees with the induced-EMF result, 0.3251 m, within 0.6 mm. The two methods differ in resistance: at 0.343 m the MoM gives 87.8 + j44.2 Ω against the induced-EMF 73.1 + j42.5 Ω at $\lambda/2$, and at resonance 72.1 Ω against 62.5 Ω. The difference is the thickness of the tape ($L/a = 274$), which the induced-EMF method ignores and the MoM includes. Refining the dipole from 20 to 40 to 80 segments moves the MoM input resistance from 85.7 to 87.8 to 89.6 Ω; the 40-segment model is used, and the residual of about ±2 Ω is the stated discretisation uncertainty. As the segment length approaches the wire radius (160 and more segments here) the thin-wire kernel breaks down and the result diverges, which is the solver's validity limit.
4. **Published benchmark.** A two-element Yagi (driven element 0.47λ, reflector 0.50λ, spacing 0.15λ) must have a forward gain of about 6–7 dBi and a front-to-back ratio near 10 dB. The solver gives 6.4 dBi forward and −4.2 dBi backward, with the beam on the side away from the reflector. This test exercises the mutual coupling that the body model depends on.

For the body grid itself, the result is repeated with the grid spacing reduced from 0.030 m to 0.020 m (664 to 1412 segments). The input impedance moves by about 1 Ω, the directional gains by 0.2 dB or less. These checks do not make the wire-grid body exact. A grid represents a solid panel's surface currents well when the spacing is below about a tenth of a wavelength (here 0.069 m), but the antenna's 15 mm standoff is smaller than the grid spacing, which is the regime where wire grids are least reliable; the standoff sensitivity in Section 9.6 shows how much that matters. The model is good enough to show the size and direction of the body's effect and to size a matching network for test; the flight values come from measurement on the spacecraft (Section 9.6.4).

![Figure 9.1](figures/out/fig_s8_09_1_dipole_impedance.png)

**Figure 9.1** — Input impedance of an isolated centre-fed dipole at 437.5 MHz against length, from the thin-wire MoM (solid, tape equivalent radius 1.25 mm) and the induced-EMF closed form (dashed). The reactances agree and cross zero at 0.474λ; the MoM resistance is higher because it accounts for the conductor's thickness. The vertical line is EOSAT-1's configured length, 0.343 m tip to tip.

*[Source: `analysis/ch09_dipole.py`, `figures/scripts/fig_s8_09_1_dipole_impedance.py`]*

---

## 9.6 EOSAT-1's UHF beacon dipole

### 9.6.1 What the configuration says

`ttc.yaml` describes the beacon as a separate radio with its own antenna: 437.5 MHz, 1.0 W, a deployable tape-spring dipole of 0 dBi, linear polarisation, and 3.0 dB of polarisation loss against a circular ground antenna. `geometry.yaml` places the element at (−0.05, 0.00, 0.15) m on the −X face, with a length of 0.17 m. Extension E8 reads that length as one arm of a half-wave dipole. The configuration leaves the arm direction and the wing hinge open, and this chapter fixes both for the analysis: the arms deploy along ±Y, across the −X face, at a standoff of 15 mm from it `[EXTENSION]` X9-1; and the deployed solar wings, whose hinge position `geometry.yaml` does not give, are centred on the ±Y faces at x = 0 `[ASSUMPTION]`. The beacon's link budget at the 5° mask closes with 29.1 dB of margin (NUMBERS N4).

### 9.6.2 Worked example 9.1: dipole length and impedance

**Inputs.** Beacon frequency 437.5 MHz (`ttc.yaml` `beacon.dl_freq_mhz`); arm length 0.170 m (`geometry.yaml` `antennas[uhf_dipole].length_m`, read as an arm, E8); feed gap 3 mm, so 0.343 m tip to tip; tape width 5 mm, equivalent radius 1.25 mm `[ASSUMPTION]`; feed impedance 50 Ω.

**Method.** Wavelength $\lambda = c/f$; induced-EMF impedance at $\lambda/2$; thin-wire MoM sweep of length at 437.5 MHz with 40 segments; VSWR and mismatch loss against 50 Ω; 2:1 VSWR bandwidth of the resonant dipole about its own resonant resistance.

**Result.** The wavelength is 0.685 m, a quarter wave 0.171 m and a half wave 0.343 m, so the configured element is a half-wave dipole to within a millimetre. In free space it is slightly long: its input impedance is 87.8 + j44.2 Ω, VSWR 2.34 against 50 Ω, mismatch loss 0.76 dB, and it resonates at 414.2 MHz. Resonance at 437.5 MHz needs a length of 0.3245 m (0.474λ), a trim of 9.3 mm per arm, after which the impedance is 72.1 Ω, VSWR 1.44 and mismatch loss 0.14 dB. The resonant dipole's 2:1 bandwidth is 52.5 MHz. The directivity is 2.18 dBi.

**Sanity check.** The MoM shortening factor, 0.947, agrees with the induced-EMF resonance at 0.4744λ to within 0.6 mm of length, and the reactance slope matches the induced-EMF curve over the whole sweep (Figure 9.1). The directivity of 2.18 dBi sits just above the 2.15 dBi of an exact half-wave dipole, as it should for a length 0.1 % over $\lambda/2$.

**Verification.** By test: the element's impedance is measured with a vector network analyser on an engineering model mounted on a flight-representative structure, and the trim is set from that measurement (Section 9.6.4); this calculation gives the starting length.

### 9.6.3 Worked example 9.2: the dipole on the body

**Inputs.** As Worked example 9.1, plus the 6U body 0.100 × 0.226 × 0.366 m (`geometry.yaml` `bus.size_m`) as a wire grid of 0.030 m spacing; dipole along ±Y at 15 mm from the −X face, centred at z = 0.15 m (X9-1); optionally the two wings, 0.418 m outward along ±Y and 0.342 m long (`geometry.yaml` `wings`), centred on the face centres and joined to the body at the drive shaft, at drive angles 0°, 45° and 90° about body Y.

**Method.** The MoM of Section 9.5; directional gains read from the far field; coverage fractions by integration over the sphere; the margin along a nadir-pointed pass from the budget of `ttc.yaml`'s beacon block (cosec-scaled atmosphere below 30°, the G/T de-rate below 30° and 10°, as the flight model applies them), with the configured 0 dBi replaced by the worst gain over azimuth on the off-nadir cone that each elevation defines.

**Result.** Table 9.2 summarises the impedance and pattern. On the body, with the wings stowed, the input impedance collapses from 87.8 + j44.2 Ω to 10.3 − j5.1 Ω: the face acts as a partial image and cancels most of the dipole's radiation resistance. The resonance moves up from 414.2 MHz in free space to 441.5 MHz, so the configured length happens to sit close to resonance on the body, but at about 10 Ω instead of 72 Ω. Fed from 50 Ω without a match, the VSWR is 4.9 and the mismatch loss 2.5 dB.

**Table 9.2** — EOSAT-1 UHF dipole at 437.5 MHz, free and on the spacecraft (MoM, 15 mm standoff, 0.030 m grid). Gains in dBi; "into circular" subtracts the 3.01 dB linear-to-circular loss.

| Configuration | $Z_{in}$ (Ω) | Max gain | Gain to nadir (−Z) | Gain to −X | Sphere ≥ −10 dBi into circular | Mismatch loss, no match (dB) |
|---|---|---|---|---|---|---|
| Dipole alone | 87.8 + j44.2 | 2.19 | 2.2 (broadside) | 2.2 | 90.5 % | 0.76 |
| On body, wings stowed | 10.3 − j5.1 | 5.43 | 4.55 | −6.6 | 93.6 % | 2.50 |
| Wings deployed, drive 0° | 5.0 + j1.3 | 7.98 | −2.6 | 7.9 | 85.4 % | 4.81 |
| Wings deployed, drive 45° | 15.6 − j18.0 | 2.54 | −1.0 | 1.3 | 98.2 % | 1.71 |
| Wings deployed, drive 90° | 16.9 − j2.1 | 7.79 | −14.7 | 2.3 | 81.3 % | 1.23 |

*[Source: `analysis/ch09_body_dipole.py`, `analysis/ch09_beacon_coverage.py`, `analysis/ch09_body_match.py`]*

The pattern changes as much as the impedance (Figure 9.3). With the wings stowed the body pushes the beam away from the −X face, towards nadir (4.55 dBi) and +X. With the wings deployed in the Y–Z plane they form a reflector a metre wide 65 mm behind the dipole and the beam swings to −X at 7.9 dBi. With the wings turned to 90°, flat in the X–Y plane at z = 0, they shield the Earth-facing hemisphere and the gain towards nadir falls to −14.7 dBi. The array drive angle follows the Sun through every orbit (S3, *Spacecraft Power Systems*), so the beacon's pattern does too.

![Figure 9.3](figures/out/fig_s8_09_3_body_pattern.png)

**Figure 9.3** — Gain of the EOSAT-1 UHF dipole in two body planes: alone (dotted), on the body with the wings stowed, and with the wings deployed at array drive angles 0° and 90°. Computed with the thin-wire MoM of Section 9.5; wing hinge position assumed at the face centres.

*[Source: `analysis/ch09_body_dipole.py`, `figures/scripts/fig_s8_09_3_body_pattern.py`]*

What this does to the link is the question operations asks. In the nominal nadir attitude a station at elevation $e$ is seen from the spacecraft at an off-nadir angle $\eta$ with $\sin\eta = R_E\cos e/(R_E + h)$: 67.2° at the 5° mask, 53.3° at 30°, zero overhead. Taking the worst gain around each cone, Table 9.3 gives the beacon margin.

**Table 9.3** — UHF beacon margin (dB) in the nadir attitude, worst case over azimuth, against the configured 0 dBi budget.

| Elevation | Budget, 0 dBi | Body, wings stowed | Wings 0° | Wings 45° | Wings 90° |
|---|---|---|---|---|---|
| 5° | 29.1 | 21.3 | 14.9 | 20.0 | 22.5 |
| 10° | 32.4 | 25.3 | 17.8 | 24.0 | 25.6 |
| 30° | 38.7 | 33.9 | 21.9 | 35.7 | 29.4 |
| 60° | 42.7 | 44.4 | 30.3 | 38.3 | 28.0 |
| 90° | 43.8 | 48.4 | 41.2 | 42.8 | 29.1 |

*[Source: `analysis/ch09_beacon_coverage.py`]*

The worst entry is 14.9 dB, with the wings at 0° and the station at the mask. The beacon closes everywhere, by a wide margin, and the conclusion of the configured budget survives. Its wording does not: the beacon antenna is not "omnidirectional at 0 dBi" on this spacecraft. Its worst-case gain towards a station ranges from +4.6 dBi to −16.8 dBi depending on the wing angle and the elevation, and its input resistance from 5 to 17 Ω.

**Sanity check.** The wings-deployed case at 0° is a dipole 0.095λ in front of a reflector about 1.5λ wide. The same solver, applied by image theory to a resonant dipole 0.095λ over an infinite plane, gives 8.8 dBi broadside and 20.2 + j23.0 Ω; the finite wings give 7.9 dBi, about 1 dB less as a finite reflector should, and the body face 15 mm behind the dipole pulls the resistance lower still, to 5.0 Ω. The 90° case puts the reflector below the dipole, and the beam goes to zenith (7.6 dBi). Power balance holds within 1.3 % in every case. Refining the grid from 0.030 m to 0.020 m changes the impedance by 1.0 Ω and the gains by 0.2 dB. The weak point is the standoff: moving the dipole from 15 mm to 25 mm from the face moves the impedance from 10.3 − j5.1 Ω to 14.6 + j11.9 Ω and the gain to −X by 4 dB. The impedance is therefore known to a factor of about 1.5 from the model, and the pattern to a few decibels; both bound the design but neither replaces the measurement.

### 9.6.4 Worked example 9.3: matching on the body

**Inputs.** Body impedance 10.28 − j5.15 Ω at 437.5 MHz and its frequency sweep (Worked example 9.2, wings stowed); $Z_0$ = 50 Ω; inductor unloaded $Q$ of 50 `[ASSUMPTION]`.

**Method.** L-section of Section 9.3.3: series inductor at the antenna, shunt capacitor at the 50 Ω side. Matched input impedance computed twice, by direct series-parallel combination and by ABCD matrices; VSWR across 435–438 MHz; the same network evaluated against the impedances of the other configurations of Table 9.2.

**Result.** $Q$ = 1.97; series reactance +25.4 Ω, an inductor of 9.22 nH; shunt susceptance 39.3 mS, a capacitor of 14.3 pF. The two computations of the matched input both give 50.0 + j0.0 Ω. Across 435–438 MHz the VSWR stays below 1.40 (mismatch loss below 0.12 dB), and the 2:1 bandwidth is 10.3 MHz. With an inductor $Q$ of 50, the match dissipates about 0.21 dB. Seen by the other configurations, the same network gives a VSWR of 3.03 (1.27 dB loss) with the wings at 0°, 2.85 (1.14 dB) at 45°, 1.72 (0.32 dB) at 90°, and 3.79 (1.80 dB) if the standoff is 25 mm instead of 15 mm.

**Sanity check.** A low $Q$ of about 2 implies a bandwidth of roughly half the centre frequency for the network alone; the 10.3 MHz found is set by the antenna's own reactance slope, which corresponds to a $Q$ of 30 for the matched antenna on the body, five times the free dipole's 5.9: the price of the low resistance. The 1.3 dB worst-case loss when the wings move is inside the 14.9 dB worst margin of Table 9.3 and inside the beacon's 2.0 dB implementation-loss allocation.

**Verification.** The match is a test-tuned item. Its component values are set from a network-analyser measurement on a mock-up with the wings in place, at two or three drive angles, and are chosen to minimise the worst loss over the drive-angle range instead of matching perfectly in one configuration. The measurement is repeated on the flight spacecraft before closure (Chapter 14).

### 9.6.5 Worked example 9.4: deployment energy and timing

**Inputs.** Deployment power 2 W per circuit (ISIS_ANT class of release); about 60 s per attempt and a redundant circuit fired after a 60 s timeout (`manual/09_leop.md` §3.4); battery 100 Wh at 28.8 V nominal (`eps.yaml` `battery.capacity_wh`); wing deployment about 2 A for 30 s per wing (`manual/09_leop.md` §6A.1); separation timer 30 min; first transmission 1900 s after separation, the sum of the manual's state durations (1800 s timer, about 30 s power-up, about 60 s deployment, about 10 s to beacon start), as V2 counts it; CDS limits of 30 min for deployables and 45 min for transmitters [CDS].

**Method.** Energy $E = Pt$ for one and two attempts; comparison with the wing deployments and the battery; timeline arithmetic.

**Result.** One attempt uses 120 J and the worst case of two attempts 240 J, 0.067 Wh, or 0.067 % of the battery. The two wing deployments use 1728 J each, so the antenna release is 7 % of the energy of the wing releases. The deployment at T+30 min meets the CDS 30-minute rule with no margin; the first transmission at T+31.67 min is 13.33 minutes earlier than the CDS 45-minute rule allows.

**Sanity check.** A 2 W heater raising a few milligrams of polymer line to its melting point in seconds is plausible; the 60 s allowance is generous and covers the cold case. Energy is never the issue for a deployment; timing and inhibits are.

**Verification.** The timer values are verified by review of the flight software and by test on the integrated spacecraft with a shortened timer in a test build; the burn circuit's cold-case cut time is a unit test.

### 9.6.6 Design-review findings

The analysis exposes three issues in the baseline. They are listed here with options, as a design review would record them, under the identifiers of the register in Appendix F.

**S8-DR-11 — the beacon dipole needs a matching network tuned on the spacecraft.** On the body the dipole presents about 10 Ω, a VSWR of 4.9 and 2.5 dB of mismatch loss without a match (Worked example 9.2). Options: (a) an L-section match on the antenna board, tuned on a winged mock-up to minimise the worst loss across drive angles (recommended; Worked example 9.3); (b) increase the standoff, which raises the resistance but costs stowed volume; (c) accept the loss, since the beacon closes with 14.9 dB in the worst case, at the price of a transmitter working into a 4.9:1 load, which many PAs fold back from.

**S8-DR-12 — the beacon pattern depends on the array drive angle.** The configured "0 dBi, omnidirectional" gain does not hold on EOSAT-1: the gain towards a station varies by more than 20 dB with the wing angle and the geometry (Tables 9.2 and 9.3). The budget still closes with at least 14.9 dB. Options: (a) keep 0 dBi as a planning value and record the pattern-based worst case, 14.9 dB, as the verified margin (recommended); (b) move the dipole to the +Z face, away from the wing plane, and repeat the analysis; (c) define the wing hinge position in `geometry.yaml` (S1 and S3 interface), without which no pattern on the body can be closed.

**S8-DR-01 — which antenna does the burn wire release?** The configuration and the manual give EOSAT-1 one burn-wire step, `TTC_DEPLOY_ANTENNA` (flag 0x0520), and describe it as releasing the S-band patches, while `ttc.yaml` also describes the UHF element as a deployable tape spring. A tape spring needs a release; body-mounted patches do not. Options: (a) treat the burn wire as releasing the UHF dipole and keep 0x0520 as the HIGH-rung commissioning gate (the reading this chapter and Chapter 11 use for the physics; author question Q1); (b) keep deployable patches and add a second release and sensor for the UHF dipole; (c) model both releases separately in the simulator so that a partial deployment of either can be trained.

The early first transmission at T+31.67 min against the CDS 45-minute rule is a series-level finding owned by V2 (V2-DR-16) and recorded in the series baseline; this chapter uses V2's timeline and its 13.33-minute shortfall, and Chapter 1 (§1.3.5) sets it beside the inhibit count.

### 9.6.7 How the antenna is verified

The beacon antenna's requirements are verified by a mixture of methods. Length and trim, by inspection against the drawing after the impedance test. Impedance and match, by test with a vector network analyser on a winged mock-up and then on the flight spacecraft, deployed, in a low-reflection environment. Pattern, by analysis (this chapter's MoM, cross-checked by an independent NEC or openEMS model of the same geometry) and by a reduced set of measured cuts on the mock-up, because a full-sphere UHF measurement of a whole 6U with wings needs a large facility (Chapter 14 computes the range). Deployment, by test at temperature on the engineering model and by a post-vibration deployment of the flight unit. Margin, by analysis, using the measured impedance and the computed pattern in the budget of Table 9.3.

---

## Summary

A half-wave dipole has 2.15 dBi of directivity and about 73 + j42 Ω of input impedance in free space, and resonates a few per cent short of half a wavelength; a monopole halves the impedance and doubles the directivity only over a ground plane far larger than any CubeSat face. Two dipoles in quadrature give circular polarisation along their axis, but on a tumbling spacecraft the reversed sense on the far side costs more coverage than a linear dipole's 3 dB mismatch: above −10 dBi into a circular station the dipole covers 90.5 % of attitudes and the turnstile 76.4 %. A balanced antenna needs a balun, and on a small spacecraft it usually needs a matching network as well. Tape springs released by burn wires or thermal knives are the standard deployment, with redundant circuits, keep-out zones and deployment telemetry against their failure modes.

On EOSAT-1 the configured 0.170 m arm is a half-wave dipole that is 9.3 mm per arm too long in free space; on the body the wire-grid MoM moves its resonance to 441.5 MHz and its resistance down to about 10 Ω, so it needs a 9.2 nH and 14.3 pF match. The deployed wings change the beacon's pattern by more than 20 dB as the array turns, and the worst margin along a nadir-pointed pass falls from 29.1 dB to 14.9 dB: the beacon still closes everywhere. The deployment uses 0.067 % of the battery and meets the CDS 30-minute rule exactly. The design-review findings concern the match, the pattern's dependence on the wings, and which antenna the burn wire releases.

---

## Problems

**9.1** A 1U CubeSat carries a VHF monopole on its 100 × 100 mm end face for a 145.9 MHz uplink. (a) Find the free-space wavelength and the quarter-wave length. (b) Using the shortening factor that the EOSAT-1 MoM gives for a tape of similar slenderness (resonance at 0.4735λ for a dipole), estimate the resonant element length. (c) Explain why the end face does not behave as a ground plane at this frequency and what the "other arm" of the antenna really is.

**9.2** A turnstile at 437.5 MHz is phased with a quarter-wave delay line in coaxial cable of velocity factor 0.66. Find the physical length of the line, and the phase error it introduces at 435 MHz and 438 MHz.

**9.3** A burn-wire release has an independent probability of 0.02 that any one circuit fails to cut the line. Find the probability that the antenna deploys with two circuits and with three circuits, and name one failure mode that redundancy of circuits does not protect against.

**9.4** The EOSAT-1 beacon match of Worked example 9.3 (series 9.22 nH, shunt 14.3 pF, designed for 10.28 − j5.15 Ω) sees the wings-deployed impedance of 5.00 + j1.33 Ω at 437.5 MHz. Find the VSWR at the 50 Ω port and the mismatch loss.

**9.5** A beacon uses a short dipole, whose directivity is $1.5\sin^2\theta$. What fraction of random attitudes gives a gain of at least −3 dBi? Check your answer against the half-wave dipole's 77.0 % in Table 9.1 and explain the difference.

**9.6** A 0.15 m tip-to-tip dipole is used at 145.9 MHz on a 1U, with 2 Ω of loss resistance in the elements, balun and matching network. Using the short-dipole radiation resistance $20\pi^2(L/\lambda)^2$, find the radiation resistance, the radiation efficiency and the efficiency in decibels.

**9.7** Design the deployment telemetry for a two-element UHF dipole with two burn-wire circuits. List the measurements, their sampling during the deployment, the states operations must be able to distinguish, and the observable that would detect a partial deployment if both microswitches fail. Then compute how much longer EOSAT-1's beacon would have to wait after the antenna deployment for its first transmission to meet the CDS 45-minute rule.

### Answers

9.1 (a) λ = 2.055 m, λ/4 = 0.514 m. (b) About 0.486 m. (c) The face is 0.05λ across; currents flow over the whole body, which forms the second arm of an asymmetric dipole.

9.2 0.113 m. The phase of a fixed line scales with frequency: 90° × 435/437.5 = 89.5° and 90° × 438/437.5 = 90.1°, errors of −0.5° and +0.1°.

9.3 0.9996 with two circuits; 0.99999 with three. Redundant circuits do not protect against a snag of the element on the structure, a jammed tape, or a common-cause error such as a restraint line wrapped so that cutting it does not free the element.

9.4 VSWR 3.03, mismatch loss 1.27 dB.

9.5 81.6 % (the gain is at least −3 dBi wherever $|\cos\theta| \le \sqrt{2/3}$). The short dipole's broader main lobe and lower peak put more of the sphere above −3 dBi than the half-wave dipole's 77.0 %.

9.6 $R_{rad}$ = 1.05 Ω; efficiency 34.5 %, −4.6 dB.

9.7 Measurements: release-circuit continuity (before and after), heater current per circuit, microswitch state per element, deployment-sensor state (stowed, deployed, partial), time stamps, and RF observables (beacon received level, S-band receive level). States: not fired, firing primary, firing redundant, deployed, partial or jammed, unknown. A partial deployment shows as a step in received level or a change in reflected power (VSWR) at the transmitter. Extra wait: 13.33 min.

*[Source: `analysis/ch09_problems.py`]*

## References

- [CASTRO23] Castro, A., Sadowski, D., Obukhov, D., Hiser, R., Mozaffar, N. & Hill, B., "Design and Build Process of a Small Satellite Deployable UHF Antenna", 37th Annual Small Satellite Conference, 2023.
- [CDS] Cal Poly CubeSat Program, *CubeSat Design Specification*, Rev. 14.1, February 2022.
- [DESCANSO8] Imbriale, W. A. (ed.), *Spaceborne Antennas for Planetary Exploration*, JPL DESCANSO Series Vol. 8.
- [ES_UHFANT] EnduroSat, "UHF Antenna" product page (UHF Antenna 2U).
- [ISIS_ANT] ISISPACE, "CubeSat Antenna System 1U/3U" product page.
- [ITU_P531] ITU-R, *Ionospheric propagation data and prediction methods required for the design of satellite networks and systems*, Recommendation P.531-16, 09/2025.
- [NEC4] 4nec2, "NEC2/4 based antenna modeler, analyzer and optimizer".
- [OPENEMS] Liebig, T., *openEMS documentation* (FDTD field solver; Python and Octave interfaces; patch and wire antenna tutorials), version 0.37.0.
