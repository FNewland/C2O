# Chapter 3 — Antennas for RF Payloads

> **Recommended background.** D1, *Concurrent Spacecraft Design*, Chapter 11 (antenna gain and beamwidth in the link equation); NASA, *State-of-the-Art of Small Spacecraft Technology*, Chapter 9, the antenna sections [NASA-SOA2026]. S8, *Spacecraft Communications*, covers the TT&C antennas of EOSAT-1 and their link budgets; S1, *Spacecraft Structures*, covers deployment mechanisms. This chapter treats the antenna as the first element of a payload's measurement chain: what it must see, how much gain it can have, how its pattern shapes the signals across a footprint, and where it can go on a 6U.

The antenna is where a payload meets the physics it cannot negotiate with. Gain is bounded by aperture, aperture by the size of the spacecraft and its deployables, and pattern by the shape of the body the antenna sits on. Chapter 2 used 0 dBi for the EOSAT-1/AIS antennas and showed that the received power varies by 14.12 dB across the footprint. This chapter asks what pattern the payload would ideally want, what two monopoles on a 6U actually give, and whether they fit without blinding a star tracker or coupling into the spacecraft's own transmitters.

## Learning objectives

By the end of this chapter, you will be able to:

1. Compute gain, beamwidth, effective area and pattern of monopoles, dipoles, patches, helices, arrays, horns and reflectors at payload frequencies from 150 MHz to 200 GHz.
2. Choose an antenna pattern that equalises received power across a footprint (shaped or isoflux coverage) and quantify the benefit.
3. Assess accommodation on a 6U: deployment, field-of-view conflicts, coupling to bus antennas and solar arrays.
4. Specify antenna verification (pattern measurement, return loss, deployment test) in ECSS terms.

---

## 3.1 Antenna parameters a payload engineer uses

### 3.1.1 Gain, directivity, efficiency, effective area

The **directivity** $D(\theta,\phi)$ of an antenna is the radiation intensity in a direction divided by the intensity an isotropic radiator of the same total power would produce. If the normalised power pattern is $P_n(\theta,\phi)$ with maximum 1, the peak directivity is

$$D_0 = \frac{4\pi}{\int_{4\pi} P_n(\theta,\phi)\,d\Omega} = \frac{4\pi}{\Omega_A}$$

where $\Omega_A$ is the beam solid angle. **Gain** is directivity times radiation efficiency, $G = e_r D$, and takes ohmic and dielectric losses into account; mismatch at the terminals is usually counted separately (Section 3.1.3). For a directive antenna with half-power beamwidths $\theta_1$ and $\theta_2$ in two orthogonal planes (in radians), $\Omega_A \approx \theta_1\theta_2$ gives the estimate $D_0 \approx 4\pi/(\theta_1\theta_2)$, which is how a beamwidth requirement turns into a gain.

The **effective area** connects gain to received power. An antenna of gain $G$ at wavelength $\lambda$ captures power from a wave of flux density $S$ as if it had area

$$A_e = \frac{G\lambda^2}{4\pi}$$

so $P_r = S A_e$. For an aperture antenna of physical area $A$, $A_e = e_{ap}A$ with aperture efficiency $e_{ap} \le 1$, which gives the **aperture limit** on gain:

$$G \le \frac{4\pi A}{\lambda^2}$$

The effective area of an antenna with 0 dBi at 162 MHz is 0.273 m², more than three times the largest face of EOSAT-1 (0.0827 m²). A 0 dBi wire antenna on a small satellite therefore collects as much power as a much larger aperture would at broadside, but in every direction at once. The effective area of EOSAT-1's 3 dBi S-band patch at 2200 MHz is 29.5 cm², a square 5.4 cm on a side.

### 3.1.2 Polarisation and axial ratio

The polarisation of a wave is the figure its electric-field vector traces in the plane perpendicular to propagation: a line (linear), a circle (circular, right- or left-hand) or in general an ellipse, described by its **axial ratio** (major over minor axis; 0 dB for circular, infinite for linear). The fraction of power an antenna extracts from a wave is the **polarisation efficiency**. Between two linear antennas at angle $\psi$ it is $\cos^2\psi$; between a linear antenna and a circularly polarised wave it is 1/2 for any orientation, a 3.01 dB loss.

At VHF the orientation $\psi$ between a ship's whip and a satellite monopole is effectively random, because the geometry changes across the footprint and the ionosphere rotates the plane of polarisation by Faraday rotation. Table 3.1 gives the statistics of the loss for $\psi$ uniformly distributed.

**Table 3.1** — Polarisation loss between two linear antennas with random relative orientation.

| Statistic | Value |
|---|---|
| Mean power transfer | 0.5 (3.01 dB loss) |
| Median loss | 3.01 dB |
| Mean of the loss in decibels | 6.02 dB |
| Probability of a loss above 10 dB | 20.5 % |
| Probability of a loss above 20 dB | 6.4 % |
| Probability that both of two independent antennas lose more than 10 dB | 4.2 % |

*[Source: analysis/ch03_antennas.py; check: P(loss > 10 dB) = 1 − (2/π)·arccos(√0.1) = 20.5 % analytically]*

The 3 dB used in the link budgets of Chapter 2 is the mean power loss, which is the right figure for average received power. For the probability that a particular message is received, the tail matters more: one message in five arrives with 10 dB less than the budget assumes. Two antennas with independent polarisation reduce that to one in twenty-four if the receiver picks the better of the two. That is the polarisation half of the case for antenna diversity; the pattern half follows in Section 3.6.

### 3.1.3 Bandwidth and return loss

An antenna presents an impedance at its terminals. When that impedance differs from the reference $Z_0$ (normally 50 Ω), part of the incident power is reflected, with reflection coefficient $\Gamma$. Specifications state the mismatch as any of the **return loss** $\mathrm{RL} = -20\log_{10}|\Gamma|$, the voltage standing-wave ratio $\mathrm{VSWR} = (1+|\Gamma|)/(1-|\Gamma|)$, and the **mismatch loss**

$$L_\mathrm{mm} = -10\log_{10}(1 - |\Gamma|^2)$$

A return loss of 10 dB ($|\Gamma| = 0.316$, VSWR 1.92) costs 0.46 dB; 15 dB costs 0.14 dB; 6 dB costs 1.26 dB. The antenna's **bandwidth** is the frequency range over which the return loss stays above a stated value, typically 10 dB. AIS needs only 156.8–162.0 MHz (3.3 %), easy for a quarter-wave element. An antenna operating far from resonance has a large $|\Gamma|$, which is useful when the unwanted frequency is a nearby transmitter: Section 3.7.3 returns to this.

---

## 3.2 Wire antennas at VHF, UHF and L-band

### 3.2.1 Monopoles and dipoles on small bodies

A thin wire carrying a current radiates with a pattern set by its length. Closed forms cover most payload cases. A **short dipole** (length much less than a wavelength) has a power pattern $\sin^2\theta$, with $\theta$ measured from the wire, and directivity 1.5 (1.76 dBi). A **half-wave dipole** has the pattern

$$P_n(\theta) = \left[\frac{\cos\left(\frac{\pi}{2}\cos\theta\right)}{\sin\theta}\right]^2$$

and directivity 1.64 (2.15 dBi). Both have a null along the wire and a maximum broadside. Numerical integration of the patterns in `analysis/ch03_antennas.py` gives 1.7609 and 2.1509 dBi, matching the closed forms.

A **monopole** is half a dipole above a ground plane. On an infinite ground plane its image completes the dipole, and its directivity doubles (to 5.15 dBi for a quarter-wave monopole) because all the power goes into one half-space. A spacecraft is not an infinite ground plane. EOSAT-1's longest dimension is 0.366 m, 0.198 wavelengths at 162 MHz, so a quarter-wave monopole on it behaves like an asymmetric dipole whose second arm is the spacecraft body. Its pattern is close to a dipole's along the monopole axis, distorted by the currents on the body. This book models each EOSAT-1/AIS monopole as a half-wave-dipole pattern along its own axis, with a 2.15 dBi peak (an assumption, to be replaced by a numerical electromagnetic model of the body and antennas, Section 3.8). The budget figure of 0 dBi in Chapter 2 sits below that peak and allows for body effects.

### 3.2.2 Worked example WE3.1: sizing the AIS monopoles

**Inputs.** AIS 1 at 161.975 MHz [EXTENSION E1]; EOSAT-1's UHF beacon at 437.5 MHz (`subsystems/ttc.yaml` beacon.dl_freq_mhz) with a dipole element length of 0.17 m (`geometry.yaml` antennas, uhf_dipole length_m).

**Method.** Quarter-wave length $\lambda/4 = c/(4f)$; check the scaling against the configured UHF element.

**Results.** At 161.975 MHz, $\lambda = 1.851$ m and $\lambda/4 = 0.4627$ m; this is the 0.463 m of extension E2. At 437.5 MHz, $\lambda/4 = 0.1713$ m, which reproduces the configured 0.17 m UHF element within 0.8 % (the configured length is rounded). The AIS monopole is 0.675 wavelengths long at the beacon frequency and 3.40 wavelengths at S-band.

**Checks.** The UHF element check is the independent route: the same formula applied to a frequency for which the configuration gives a physical length. A tape-spring element is usually trimmed a few per cent shorter than $\lambda/4$ to allow for its width and end effects; the trim is set by measuring return loss on the flight-representative body (Section 3.8).

**Interpretation.** At 0.675 λ the AIS monopole is far from resonance at 437.5 MHz, so it presents a poor match to the beacon's frequency and reflects much of what it picks up there. That helps the isolation between the beacon and the AIS receiver, though not enough on its own (Chapter 4).

### 3.2.3 Helices

A helix whose circumference is about one wavelength radiates in **axial mode**: a beam along its axis with circular polarisation. It behaves as an end-fire array of turns, and for a long uniform end-fire array of length $L$ the directivity is approximately

$$D_0 \approx \frac{4L}{\lambda}$$

so 10 dBi requires about 2.5 wavelengths of length, 0.688 m at 1090 MHz. GOMX-1 used a deployable helix at 1090 MHz for its ADS-B experiment on a 2U CubeSat [ALMINDE2014]. The helix suits a payload that wants moderate gain, circular polarisation (immune to Faraday rotation and orientation) and a single beam, and that can tolerate a deployable that stows in a few centimetres and extends to most of a metre. Chapter 7 uses it in the ADS-B what-if.

### 3.2.4 Diversity: two antennas instead of one

Two antennas whose signals fade independently, combined by selecting the better or by adding them coherently, reduce the probability that both are weak at once. Diversity can be in polarisation (orthogonal antennas), in space (antennas separated by more than about half a wavelength) or in pattern (antennas pointing at different parts of the coverage). For AIS from orbit all three matter. NorSat-1 flew two orthogonal monopoles and reported in orbit that two antennas roughly doubled the number of ships detected in a busy area compared with one [ERIKSEN2019]. EOSAT-1/AIS adopts two orthogonal monopoles for the same reason [EXTENSION E2], and Section 3.6 quantifies the pattern benefit.

---

## 3.3 Patches and arrays from L-band to X-band

A **microstrip patch** is a resonant metal rectangle about half a wavelength in the dielectric long, $\ell \approx \lambda/(2\sqrt{\varepsilon_r})$, above a ground plane. It radiates a broad beam normal to the ground plane, can be fed for linear or circular polarisation, and is flat, which makes it the default antenna on CubeSat faces. EOSAT-1's two S-band patches are of this kind: hemispherical 3 dBi patches on the zenith and nadir faces whose combined coverage is quasi-omnidirectional (`subsystems/ttc.yaml` sband_antennas).

An **array** of $N$ identical elements with a progressive phase shift steers and narrows the beam. In the ideal case the array directivity approaches $N$ times the element directivity, but it is also bounded by the aperture law: an array cannot exceed $4\pi A/\lambda^2$ for the area it occupies. To avoid grating lobes when steering, elements are spaced at no more than about half a wavelength.

The aperture limit decides what fits on EOSAT-1. At GPS L1 (1575.42 MHz) half a wavelength is 95.1 mm, so a 2 × 2 array spans about 190 mm by 190 mm and does not fit the 100 mm width of the zenith or nadir face, whose area limits any aperture there to 8.9 dBi. The ±X faces (226 × 366 mm) would hold the array and could reach 14.6 dBi as an upper bound, but they carry body-mounted cells (Problem 3.1). At X-band the same face is many wavelengths across and arrays become practical; at VHF, nothing directive fits at all (Figure 3.1).

![Figure 3.1](figures/out/fig_P2_3_1_gain_aperture.png)

**Figure 3.1** — Aperture-limited gain at 60 % efficiency versus aperture area for the frequencies of this book, with EOSAT-1's faces and two example apertures marked. Wire antennas sit below the aperture law, at 0–2 dBi whatever their size.

---

## 3.4 Horns and reflectors for radiometers

Radiometers want narrow beams with high **beam efficiency**: the fraction of the received power that comes from the main beam. Power arriving through sidelobes from a warm Earth or a cold sky biases the brightness temperature, so radiometer antennas are designed for low sidelobes, which means tapered illumination and some loss of aperture efficiency (Chapter 9).

A circular aperture of diameter $D$ has gain $G = e_{ap}(\pi D/\lambda)^2$. A uniformly illuminated aperture has a half-power beamwidth of $1.02\lambda/D$ radians, about $58\lambda/D$ in degrees; the tapered illumination radiometers use broadens it to roughly $70\lambda/D$. A **feed horn** illuminates a reflector or serves directly as the antenna at millimetre wavelengths, where a horn a few centimetres long already has 20 dBi or more.

As an example at the 183.31 GHz water-vapour line used by humidity sounders, a 0.10 m reflector with 60 % efficiency gives 43.5 dBi and a half-power beamwidth of 1.14°, so from 513 km its nadir footprint is 10.3 km across. TROPICS uses a rotating reflector to scan its beam across track with noise-diode and cold-space calibration in each scan [BLACKWELL2018]. The radiometer what-if on EOSAT-1 in Chapter 9 starts from these numbers.

---

## 3.5 SAR antennas: deployable panels and phased arrays

A SAR antenna sets the radar's swath, its azimuth resolution and much of its power budget. For a rectangular aperture of length $L_a$ along track and height $W_a$, the beamwidths are about $\lambda/L_a$ in azimuth and $\lambda/W_a$ in elevation, and the stripmap azimuth resolution is $L_a/2$ [MOREIRA2013]. The ICEYE-class panel of 3.2 × 0.4 m at 9.65 GHz [EOP-ICEYE] has an ideal gain of 42.2 dBi and beamwidths of 0.556° in azimuth and 4.45° in elevation; the beam-solid-angle estimate $4\pi/(\theta_\mathrm{az}\theta_\mathrm{el})$ gives the same 42.2 dBi, a useful check that the two expressions describe the same aperture.

An active phased array of that size at half-wavelength spacing (15.5 mm at 9.65 GHz) would hold about 5300 elements if it were fully populated; practical designs group elements into subarrays fed by fewer transmit–receive modules. Either way the panel is ten times the length of a 6U and must deploy. Chapter 13 asks whether any SAR antenna could be accommodated on EOSAT-1; the aperture law alone says that the answer depends on deployables.

---

## 3.6 Shaping coverage for a footprint

### 3.6.1 The isoflux requirement

A receiver of opportunity hears emitters from nadir to the horizon, and free-space loss makes the horizon emitters 14.12 dB weaker (Chapter 2). An antenna whose gain rises with nadir angle exactly as the path loss does would deliver the same power from every point of the footprint. This **isoflux** pattern requires a gain, relative to its nadir value, of

$$G(\eta) - G(0) = 20\log_{10}\frac{d(\eta)}{h}$$

where $d(\eta)$ is the slant range to the ground point at nadir angle $\eta$. At 513 km it rises slowly at first and then steeply near the limb, reaching 14.12 dB at $\eta$ = 67.7° (Figure 3.2a). Isoflux antennas are used on navigation and some TT&C payloads at L- and S-band, where a shaped horn or array can produce the pattern. At VHF, with no room for an aperture, the payload must make do with wire patterns.

### 3.6.2 Worked example WE3.2: what two monopoles give across the footprint

**Inputs.** The H1 link model of Chapter 2 (Class A ship, EIRP 37.97 dBm, polarisation loss 3 dB, 161.975 MHz, 513 km). Monopole X along +X and monopole Z along +Z [EXTENSION E2], each modelled as a half-wave-dipole pattern with 2.15 dBi peak along its own axis (assumption, Section 3.2.1). Body frame of `geometry.yaml`: +X near the velocity direction, −Z nadir.

**Method.** For each ground point at nadir angle $\eta$ and azimuth $\phi$ (measured from +X), form the unit vector from the spacecraft, compute the angle from each monopole axis and the gain, and add it to the 0 dBi budget. Selection diversity takes the better of the two antennas at each point. A 400 × 361 grid covers the footprint to 0.99999 of the horizon nadir angle; area fractions are weighted by ground area. Script `analysis/ch03_antennas.py`.

**Results.** Figure 3.3 maps the gain towards each ground point, and Figure 3.2 shows the along-track cut, which is the worst case for the +X monopole. Table 3.2 summarises the received power for each antenna and for selection diversity.

![Figure 3.2](figures/out/fig_P2_3_2_isoflux.png)

**Figure 3.2** — (a) Gain an antenna would need, relative to nadir, to equalise received power across the footprint, compared with the +Z monopole's gain. (b) Received power from a Class A ship along the along-track cut with each antenna, with selection diversity, and with diversity plus a vertical half-wave-dipole pattern on the ship.

![Figure 3.3](figures/out/fig_P2_3_3_monopole_patterns.png)

**Figure 3.3** — Gain of the EOSAT-1/AIS monopoles towards points of the 513 km footprint. Radius is ground range from the sub-satellite point; angle is azimuth from the velocity (+X) direction. The +X monopole nulls along track towards the limb; the +Z monopole nulls at nadir; selection diversity fills both nulls.

**Table 3.2** — Received power across the footprint for the EOSAT-1/AIS antennas (WE3.2).

| Antenna | Gain at nadir (dBi) | Gain at the limb (dBi) | Minimum received power (dBm) | Spread across footprint (dB) | Area receiving at least the 0 dBi horizon level |
|---|---|---|---|---|---|
| 0 dBi reference (H1) | 0 | 0 | −109.9 | 14.1 | 100 % |
| Monopole along +X | 2.15 | −8.07 along track, 2.15 cross track | −118.0 | 24.3 | 65.2 % |
| Monopole along +Z | null | 1.19 | null at nadir | — | 99.8 % |
| Selection diversity | 2.15 | 1.19 or better | −108.7 | 15.0 | 100 % |

*[Source: analysis/ch03_antennas.py. The reference row's minimum is at the grid edge (0.99999 of the horizon nadir angle); the exact horizon value is −110.0 dBm (Chapter 2).]*

**Checks.** The 0 dBi reference reproduces the H1 nadir value (−95.87 dBm) at the grid centre and the H1 horizon value to within the grid truncation. The +Z gain at the limb follows from the pattern by hand: the limb is at 180° − 67.74° = 112.26° from the +Z axis, where the half-wave pattern is −0.97 dB below its peak, giving 2.15 − 0.97 = 1.19 dBi. The +X gain at the along-track limb, 22.26° from the axis, is −8.07 dBi by the same formula.

**Interpretation.** Neither monopole alone covers the footprint. The +X monopole has its null along the velocity direction, so ships ahead of and behind the spacecraft near the horizon arrive 8 dB below the budget value; only 65 % of the footprint area sees at least the 0 dBi horizon level. The +Z monopole has its null at nadir, where ships are closest, and its maximum towards the limb, which is roughly what the isoflux requirement asks for in shape though 13 dB short in depth. Together, with selection of the better signal, the pair delivers at least the budget's horizon power everywhere: the worst point (the along-track limb) is 1.19 dB above the 0 dBi horizon value, and the spread is 15.0 dB, close to the 14.1 dB of an isotropic antenna. The lowest diversity gain anywhere is −1.89 dBi, at 45° nadir angle along track (536 km ground range), where both monopoles are 45° off their broadside; 95.3 % of the footprint area sees a diversity gain of at least 0 dBi. The budget's 0 dBi is therefore conservative for the pair, which is what extension E2 claims.

The ship's antenna matters as much as the spacecraft's. A vertical half-wave whip on a ship has its own null at zenith: its gain towards the satellite is 1.96 dBi at 10° elevation, 0.39 dBi at 30° and −5.43 dBi at 60°, and it falls to nothing directly overhead. Applied to the diversity case, it moves the weakest signals from the horizon to the region near nadir (Figure 3.2b, dashed): ships almost directly below are now the hardest to hear, while horizon ships gain about 2 dB. The baseline budget keeps the conservative 0 dBi on the ship side (assumption A1), but the effect makes ships directly under the track harder to detect than geometry alone suggests, and it compresses the near–far spread that Chapter 4's front end must handle.

---

## 3.7 Accommodation on EOSAT-1

### 3.7.1 Where the faces are already spoken for

Chapter 1 (Table 1.2) listed EOSAT-1's faces and their occupants. For a VHF payload the choice is between deployable elements on the long faces, where they would share space with body-mounted cells, and elements on the end faces, which host the trackers, the imager and the S-band patches. Extension E2 places one monopole root near the nadir end of the +X face (0.05, 0.0, −0.15) m, deploying along +X, and one on the zenith face at (−0.04, 0.09, 0.183) m, deploying along +Z.

### 3.7.2 Deployment and stowage

Tape-spring monopoles stow wound or folded against the body and are held by a restraint released by a burn wire or a resettable actuator. The deployment adds requirements to the payload's interface set (Table 1.5). It must happen in a defined order: the E2 sequence releases the AIS monopoles after the UHF beacon dipole in LEOP, so that a failure of either does not prevent the other. It must respect the dispenser rules: the series baseline records a finding that EOSAT-1's first transmission currently falls before the CubeSat Design Specification's 45-minute rule (V2 and V1 own it), and deployables are bound by the same timer. And it must be verified in the environment, including at the cold and hot limits, because tape springs and burn-wire restraints change behaviour with temperature (Section 3.8). Deployment loads and the stowed envelope are S1's to confirm.

### 3.7.3 Worked example WE3.3: field-of-view clearance and coupling checks

**Inputs.**

- Star trackers (`geometry.yaml`): st1 at (0.025, −0.06, 0.183) m looking at +Z; st2 at (0.025, 0.06, 0.183) m canted 45° towards +Y; full field of view 12.0°; baffle Earth-exclusion half-angle 25° (`star_tracker_earth_exclusion_deg`, a display constraint in the simulator) and Sun exclusion 15°.
- Imager at (0, 0, −0.183) m looking at −Z, full field of view 29.856°.
- S-band patches and UHF dipole as in `geometry.yaml`.
- Monopoles as in E2, length 0.4627 m.

**Method.** For each sensor and monopole, the minimum angle between the sensor boresight and the line from the sensor to any point of the monopole, by dense sampling (4001 points) and independently by a golden-section search along the segment, which is valid because the angle is unimodal along a straight line. Layout alternatives for the zenith monopole: other root positions on the +Z face and tilts towards −X. Distances between monopoles and the other antennas. Script `analysis/ch03_fov_clearance.py`.

**Results.** Table 3.3 gives the minimum angles.

**Table 3.3** — Minimum angle between sensor boresights and the E2 monopoles.

| Monopole | Sensor | Minimum angle (°) | Half field of view (°) | Inside the 25° baffle cone? |
|---|---|---|---|---|
| +X | st1 / st2 / imager | 124.1 / 117.9 / 93.7 | 6.0 / 6.0 / 14.9 | No |
| +Z | st1 | 19.5 | 6.0 | Yes |
| +Z | st2 | 39.9 | 6.0 | No |
| +Z | imager | 164.9 | 14.9 | — |

*[Source: analysis/ch03_fov_clearance.py; reproduces NUMBERS S1 from analysis/00_baseline_check.py]*

**Checks.** The sampled and golden-section minima agree to 10⁻⁷ degrees. By hand, the tip of the +Z monopole is 0.163 m laterally from st1 and 0.463 m above it, so $\arctan(0.163/0.463) = 19.46°$, the tabulated value.

**Interpretation.** Neither monopole enters a sensor's field of view, so requirement IR-MEC-03 is met as written. The +Z monopole, however, comes within 19.5° of st1's boresight, inside the 25° cone that the tracker's baffle is designed to keep bright objects out of. Its top 0.112 m (from 0.351 m along its length) lies inside that cone (Figure 3.4). A sunlit tape spring is a bright object; scattered light from it would raise the tracker's background and could cause false star detections. That leads to a finding.

![Figure 3.4](figures/out/fig_P2_3_4_fov.png)

**Figure 3.4** — Angle from each star-tracker boresight to points along the zenith monopole, for the E2 vertical layout and for the same root tilted 12° towards +Y (option (c) of P2-DR-03), against the tracker half field of view (6°) and the 25° baffle exclusion cone.

> **Design-review finding P2-DR-03 (zenith monopole and star tracker st1).** The E2 zenith monopole stays outside st1's field of view (19.5° against a 6° half-angle) but enters the 25° baffle exclusion cone over its top 0.112 m, so sunlight scattered from it can reach the tracker's optics. *Options:* (a) move the root on the +Z face: no position works for a vertical element, because clearing 25° at the tip needs a lateral offset of 0.216 m from st1 and the farthest point of the face is 0.189 m away; (b) tilt the monopole towards −X, away from both trackers: 10.6° just clears the cone and 20° gives 31.7° (st1) and 47.8° (st2), but the tilt moves the +Z monopole's null off nadir into the along-track region where the +X monopole is also weak, so with a 20° tilt the diversity pair's worst point falls 1.39 dB below the 0 dBi horizon level and only 71 % of the footprint sees a diversity gain of at least 0 dBi; (c) tilt the monopole towards +Y: 6.8° just clears the cone, and 12° gives 29.4° (st1) and 29.8° (st2) while keeping the diversity worst point 0.16 dB above the 0 dBi horizon level, the minimum gain at −1.89 dBi and 93.6 % of the area at or above 0 dBi; the tilted element passes 0.123 m outside the volume swept by the +Y solar wing; (d) keep the layout and blacken the tape spring, then verify by stray-light analysis (S4 owns the tracker); (e) deploy the second monopole downward from the nadir face: this enters the imager's field of view (12.0° against a 14.9° half-angle) and is rejected. *Recommendation:* option (c) with a 12° tilt towards +Y, which leaves at least 4.4° of margin to the cone for both trackers at no cost in coverage, confirmed by a stray-light check as in (d). The change is to E2 and is recorded for the editor.

Coupling to the other antennas is the second part of the check. The zenith monopole's root is 0.091 m from the zenith S-band patch, 0.67 wavelengths at 2200 MHz. A 0.463 m conductor (3.4 wavelengths at S-band) that close to a hemispherical patch will scatter part of its radiation and put ripples in its pattern; how deep they are needs a numerical model of patch, monopole and body, and the result belongs to S8, whose link budget assumes the patch's 3 dBi is attitude-independent. The UHF beacon dipole passes within 0.096 m of the zenith monopole, which is 0.14 wavelengths at 437.5 MHz and inside the reactive near field of the dipole (the region within about $\lambda/2\pi$ = 0.109 m). The two are orthogonal (the dipole along −X, the monopole along +Z), which reduces their direct coupling, but in the near field, with currents flowing on the shared body, orthogonality is not a reliable isolation. The +X monopole is parallel to the UHF dipole and 0.316 m from it (0.46 wavelengths at 437.5 MHz). Chapter 4 carries an assumed 20 dB of isolation from the beacon to the AIS input and shows what follows; the assumption must be replaced by measurement (Section 3.8).

---

## 3.8 Verifying payload antennas

An antenna's requirements are verified at the level of the element (return loss and pattern), the antenna on the spacecraft (installed pattern and coupling) and the deployment mechanism (function in the environment). ECSS-E-ST-10-02C provides the verification methods [ECSS-E-10-02] and ECSS-E-ST-10-03C the test requirements [ECSS-E-10-03]; GSFC-STD-7000B gives NASA's equivalent environmental test levels [GEVS]. Table 3.4 lists the antenna items for EOSAT-1/AIS.

**Table 3.4** — Antenna verification for EOSAT-1/AIS (T test, A analysis, R review of design, I inspection).

| Item | Method | How |
|---|---|---|
| Return loss ≥ 10 dB over 156.7–162.1 MHz, each monopole | T | Vector network analyser at the antenna port, monopole deployed on a flight-representative structure; trim length to centre the resonance |
| Installed pattern (gain versus direction) | A, T | Numerical model of the full spacecraft with both monopoles, the UHF dipole and the solar wings; validated by a pattern measurement on a full-size mock-up. At 1.85 m wavelength the body is part of the antenna, so a scale model needs scaled frequency and conductivity, and a bare element on a test fixture says little |
| Polarisation diversity | A | From the installed model: correlation of the two monopoles' responses over the footprint |
| Isolation from the UHF beacon and S-band antennas | T, A | Coupling measured between antenna ports on the mock-up or the flight model (S-parameters at 437.5 and 2200 MHz); analysis for deployed geometry not reproduced on the ground |
| Field-of-view clearance (IR-MEC-03) | A, I | Geometry analysis (WE3.3); inspection of stowed and deployed configurations against the drawings |
| Deployment at temperature extremes | T | Release in thermal vacuum at the cold and hot operating limits, with deployed angle measured; repeated for the number of cycles the qualification plan sets |
| Stray light from the zenith monopole (P2-DR-03) | A | Stray-light analysis of st1 with the monopole sunlit at the worst Sun angles |

The installed pattern is the item with the largest gap between analysis and test. Measuring a VHF pattern needs a far-field range several wavelengths long, or a near-field scanner large enough to enclose a spacecraft with half-metre whips, and few CubeSat programmes have either. Open numerical tools such as NEC-2 models of wire structures make the analysis route practical (TOOL_MAP lists a wire-antenna route for the shared `sclink` tool), but the model must be validated against at least one measurement on the real configuration before it can close a requirement. Chapter 14 places these tests in the verification campaign.

---

## Summary

Antenna gain is bounded by aperture, $G \le 4\pi A/\lambda^2$. At 162 MHz nothing directive fits on a 6U; the effective area of a 0 dBi antenna (0.273 m²) already exceeds the largest face. Wire antennas give 1.76 dBi (short dipole) to 2.15 dBi (half-wave), and a monopole on a body 0.2 wavelengths across behaves like an asymmetric dipole. Patches and arrays become useful from L-band upward, but at GPS L1 a 2 × 2 array does not fit EOSAT-1's end faces. Reflectors and horns give radiometers narrow beams (43.5 dBi and 1.14° for a 0.10 m reflector at 183 GHz), and SAR needs metre-scale deployable panels (42.2 dBi for 3.2 × 0.4 m at X-band).

Linear antennas at VHF suffer random polarisation loss: 3 dB on average, but more than 10 dB one time in five. Two orthogonal antennas with selection diversity cut that to one in twenty-four. An isoflux pattern would equalise the footprint by rising 14.12 dB towards the limb; the EOSAT-1/AIS monopoles cannot do that, but as a diversity pair they deliver at least the budget's horizon power everywhere, with a spread of 15.0 dB and a worst gain of −1.89 dBi. The ship's whip, with its zenith null, makes ships directly below the hardest to hear.

The E2 layout keeps every sensor field of view clear, but the zenith monopole enters st1's baffle cone; a 12° tilt towards +Y resolves it without losing coverage, whereas a tilt towards −X costs coverage along track (P2-DR-03). The zenith monopole also sits within 0.1 m of the zenith S-band patch and the UHF dipole, close enough that pattern ripple and coupling must be modelled and measured. Chapter 4 takes that coupling into the front end.

---

## Problems

**3.1** Estimate the gain of a 2 × 2 patch array at 1575.42 MHz with half-wavelength spacing. Will it fit on EOSAT-1's +Z face? Give the aperture-limited gain of the +Z face and of a ±X face at this frequency.

**3.2** A ship uses a circularly polarised AIS antenna (hypothetically) and EOSAT-1 a linear monopole. What is the polarisation loss, and how does its distribution differ from that of two linear antennas?

**3.3** Using $D_0 \approx 4L/\lambda$, find the length of an axial-mode helix with 10 dBi at 1090 MHz, in metres and wavelengths.

**3.4** Compute the effective area of a 0 dBi antenna at 161.975 MHz and of EOSAT-1's 3 dBi S-band patch at 2200 MHz. Compare each with the area of the face that carries it.

**3.5** A radiometer what-if uses a 0.10 m reflector at 183.31 GHz with 60 % aperture efficiency and a half-power beamwidth of $70\lambda/D$. Compute the gain, the beamwidth and the nadir footprint diameter from 513 km.

**3.6** The UHF beacon dipole passes within 0.096 m of the zenith monopole. Express this distance in wavelengths at 437.5 MHz and compare it with $\lambda/2\pi$. Explain why orthogonal orientation is not a reliable isolation in this region, and what Chapter 4 must assume.

**3.7** An AIS monopole is specified for a return loss of at least 10 dB. What mismatch loss does that allow? What would a return loss of 6 dB cost?

**3.8** Find the smallest tilt of the zenith monopole about its E2 root, first towards −X and then towards +Y, that keeps every point of it outside both star trackers' 25° baffle cones.

**3.9** With two linear antennas of independent random orientation and selection of the better one, what is the probability that the selected antenna still loses more than 10 dB to polarisation? More than 20 dB?

**3.10** For the ICEYE-class panel (3.2 × 0.4 m, 9.65 GHz) compute the ideal gain, the azimuth and elevation beamwidths, and the number of elements a fully populated half-wavelength array would need.

### Answers

3.1 A 2 × 2 array spans about 0.19 m; the +Z face is 0.100 m wide, so it does not fit. Aperture limits: +Z face 8.9 dBi, ±X face 14.6 dBi.
3.2 3.01 dB for every orientation; because the loss is the same for all orientations, it has no 10 dB tail.
3.3 0.688 m, 2.5 wavelengths.
3.4 0.273 m² against the 0.0827 m² ±X face (3.3 times larger); 29.5 cm² against the 226 cm² +Z face.
3.5 43.5 dBi, 1.14°, 10.3 km.
3.6 0.14 λ, inside λ/2π = 0.109 m (0.16 λ); in the reactive near field, body currents couple the antennas regardless of their orientation, so Chapter 4 carries an assumed isolation (20 dB) to be replaced by measurement.
3.7 0.46 dB at 10 dB return loss; 1.26 dB at 6 dB.
3.8 10.6° towards −X; 6.8° towards +Y.
3.9 4.2 % for 10 dB; 0.41 % for 20 dB (0.0638²).
3.10 42.2 dBi; 0.556° azimuth, 4.45° elevation; about 5300 elements at 15.5 mm spacing.
