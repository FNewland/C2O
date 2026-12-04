# Chapter 8 — Antenna Fundamentals for the Spacecraft Engineer

> **Recommended background.** JPL DESCANSO Vol. 8, *Spaceborne Antennas for Planetary Exploration*, the introductory chapters on antenna parameters; Chapter 8 "Spacecraft Antennas" of Yuen (ed.), *Deep Space Telecommunications Systems Engineering*; ITU-R P.531-16 on ionospheric propagation and Faraday rotation; CCSDS 401.0-B-32 on polarisation for the space links. Chapter 3 of this book, where the antenna gain enters the link budget as a single number. Chapters 9 to 11 build on this chapter for wire antennas, patches and other radiators, and their accommodation on the spacecraft body. Ground antennas and their G/T belong to O2, *Signals from Orbit*.

The link budget of Chapter 3 carries the spacecraft antenna as one number: 3.0 dBi for each of EOSAT-1's S-band patches and 0 dBi for the UHF dipole. That number stands for a three-dimensional pattern, a polarisation that varies across the pattern, an impedance that varies with frequency and a near-field region where none of the far-field quantities hold. This chapter defines those quantities, derives the relations an engineer uses to move between them, and applies them to the antennas EOSAT-1 flies. The rest of the book needs from it what 3.0 dBi means for an antenna that must cover a hemisphere; what polarisation loss the S-band and UHF budgets should carry; and whether the patch defined in extension E1 can serve both the 2025 MHz uplink and the 2200 MHz downlink.

## Learning outcomes

By the end of this chapter you will be able to:

1. Define and compute directivity, gain, radiation efficiency, effective aperture and beamwidth, and check one against another.
2. Describe polarisation states and axial ratio and compute the mismatch loss between two elliptical polarisations, including the effect of Faraday rotation.
3. Relate input impedance, reflection coefficient, VSWR, return loss, mismatch loss and impedance bandwidth.
4. Distinguish the reactive near field, the radiating near field and the far field, and state the distance at which an antenna can be measured as in the far field.
5. Explain what the spacecraft body adds to an antenna's behaviour and why a single gain number is a coverage statement.

---

## 8.1 Radiation in one page

A time-varying current radiates. For a short current element of length $\ell$ much smaller than the wavelength $\lambda$, carrying current $I$, the far-field electric field is proportional to $\sin\theta$, where $\theta$ is measured from the element's axis, and falls as $1/r$. The radiated power density therefore follows $\sin^2\theta$: none along the axis, a maximum broadside. The radiation intensity $U(\theta,\phi)$, power per unit solid angle, is independent of distance in the far field, and the total radiated power is its integral over the sphere:

$$P_{rad} = \int_0^{2\pi}\!\!\int_0^{\pi} U(\theta,\phi)\,\sin\theta\,d\theta\,d\phi$$

The current element radiates as though it were a resistance $R_r$ in the circuit, the radiation resistance, defined by $P_{rad} = \tfrac{1}{2} I^2 R_r$. For a short dipole it is $80\pi^2(\ell/\lambda)^2$ ohms: 7.90 Ω for a dipole one tenth of a wavelength long, which is why short antennas are hard to match and lose a large fraction of their power in conductor resistance. For the half-wave dipole, with its sinusoidal current distribution, the integral gives

$$R_r = \frac{\eta_0}{4\pi}\,\mathrm{Cin}(2\pi) = 73.08\ \Omega$$

where $\eta_0$ = 376.73 Ω is the impedance of free space and $\mathrm{Cin}(x) = \int_0^x (1-\cos t)/t\,dt$, which is 2.4377 at $2\pi$.

*[Source: `analysis/ch08_directivity.py`; the derivations are standard and set out in DESCANSO8 and YUEN82 Ch. 8.]*

Every antenna is reciprocal: its pattern, gain, polarisation and impedance are the same in transmission and reception, provided the materials in and around it are linear and passive. Reciprocity lets the patch's downlink pattern stand for its uplink pattern at the same frequency, and it lets a pattern be measured with the antenna under test receiving, which is how most ranges work. It does not make the pattern at 2025 MHz equal to the pattern at 2200 MHz; that is a question of bandwidth, treated in Section 8.5.

## 8.2 Directivity, gain and aperture

### 8.2.1 Directivity and gain

Directivity compares an antenna's peak radiation intensity with the intensity of an isotropic radiator that radiates the same total power:

$$D = \frac{4\pi\,U_{max}}{P_{rad}}$$

Gain includes the antenna's losses: $G = \eta_r D$, where the radiation efficiency $\eta_r$ is the fraction of the accepted power that is radiated. The realised gain also includes the impedance mismatch at the antenna terminals, $G_{real} = (1 - |\Gamma|^2)\,G$. When a link budget says "antenna gain", it should say which of the three it means; EOSAT-1's budget carries mismatch separately inside the implementation loss (extension E4), so its 3.0 dBi is a gain in the strict sense.

Directivity can be computed by integrating any pattern numerically, and the integral checks itself against closed forms. Table 8.1 gives the results for the patterns this book uses.

**Table 8.1** — Directivity of the reference patterns by numerical integration on a θ grid, against the closed forms.

| Pattern | $U(\theta)$ | Directivity, numerical | Closed form | dBi |
|---|---|---|---|---|
| Short dipole | $\sin^2\theta$ | 1.5000 | 3/2 | 1.76 |
| Half-wave dipole | $[\cos(\tfrac{\pi}{2}\cos\theta)/\sin\theta]^2$ | 1.6409 | $4/\mathrm{Cin}(2\pi)$ = 1.6409 | 2.15 |
| Uniform hemisphere | 1 for $\theta \le 90°$, 0 behind | 2.0000 | 2 | 3.01 |
| $\cos^q$ patch model, q = 1.23 | $\cos^q\theta$ forward, 0 behind | 4.46 (closed form) | $2(q+1)$ | 6.49 |
| Same, with −10 dBi back floor (E2) | as above, floor behind | 4.2476 | — | 6.28 |

*[Source: `analysis/ch08_directivity.py`.]*

The last two rows show a point that is easy to miss. Extension E2 describes the single patch by a $\cos^q$ forward pattern with a boresight value of 6.5 dBi and a −10 dBi floor behind the ground plane. A pattern is a distribution of a fixed amount of power, so power radiated behind the ground plane is taken from the front: adding the floor lowers the boresight directivity by 0.21 dB, to 6.28 dBi. A pattern model built by quoting a boresight gain and then adding a back lobe is not self-consistent unless it is renormalised, and Chapter 11's coverage statistics should use the renormalised pattern.

### 8.2.2 The hemisphere bound and what 3.0 dBi means

The uniform hemisphere gives the best gain that any antenna can provide everywhere over a hemisphere: if the power is spread evenly over $2\pi$ steradians and none goes behind, $D = 4\pi/2\pi = 2$, or 3.01 dBi. An antenna with more gain in some direction of the hemisphere must have less somewhere else. EOSAT-1's configuration gives each patch an "attitude-independent" 3.0 dBi (`ttc.yaml` `sc_gain_dbi`), the value of this bound.

Figure 8.1 sets the E2 patch model against the bound. The patch exceeds 3.0 dBi within 58.67° of its boresight, falls to 2.79 dBi at 60°, 0.76 dBi at 70°, −2.86 dBi at 80° and −6.54 dBi at 85°. The cone in which it delivers at least 3.0 dBi covers 48.0 % of its forward hemisphere by solid angle, and 24.0 % of the whole sphere. The configured 3.0 dBi is therefore a valid budget number inside each patch's 58.67° cone and an optimistic one outside it; with two patches on ±Z, the directions in which neither patch reaches 3.0 dBi form a belt around the spacecraft's equator, which Chapter 11 maps.

![Figure 8.1](figures/out/fig_s8_08_1_patch_vs_hemisphere.png)

**Figure 8.1** — Gain of the E2 single-patch model (cos^q, q = 1.23, 6.49 dBi peak) against angle from boresight, compared with the 3.01 dBi uniform-hemisphere bound. The patch exceeds the bound inside 58.7° and falls below it towards the horizon of its ground plane.

*[Source: `analysis/ch08_directivity.py`.]*

The large link margins of Chapter 3 put this in proportion. With 26.0 dB of worst-case HIGH margin (NUMBERS.md N2), the link still closes wherever the pattern exceeds 3.0 − 26.0 = −23 dBi, which for the $\cos^q$ model is out to 89.77° from boresight, essentially the whole forward hemisphere. The gap between 3.0 dBi and the real pattern matters for the accuracy of predicted margins and of the `link_margin` telemetry, and for the coverage requirement, more than for link closure.

### 8.2.3 Beamwidth

The half-power beamwidth is the angular width between the directions where the intensity falls to half its peak. For the $\cos^q$ pattern, $\cos^q\theta_{3dB} = 1/2$, so

$$\theta_{HPBW} = 2\arccos\left(2^{-1/q}\right)$$

which is 110.6° for q = 1.23. For narrow beams, directivity and beamwidth are related by Kraus's approximation $D \approx 41\,253/(\theta_E\,\theta_H)$ with beamwidths in degrees, which for the patch gives 3.37, 5.28 dBi, more than a decibel below the 6.49 dBi of the exact integral. The approximation assumes a pencil beam and fails for broad patterns, where the solid angle is not the product of two small angles. For a beam of 60° in both planes it gives 10.59 dBi against 10.66 dBi for a $\cos^q$ pattern with the same beamwidth (problem 8.6): good agreement once the beam is narrow. For any beam wider than about 60°, which includes every spacecraft low-gain antenna, the engineer should integrate the pattern.

### 8.2.4 Effective aperture

An antenna receiving a plane wave of power density $S$ delivers to a matched load a power $P = S\,A_e$, where the effective aperture is

$$A_e = \frac{\lambda^2}{4\pi}\,G$$

At 2200 MHz ($\lambda$ = 0.1363 m), the 3.0 dBi budget gain corresponds to 29.48 cm² and the 6.49 dBi patch boresight to 65.91 cm². At 437.5 MHz ($\lambda$ = 0.6852 m), the 0 dBi dipole has 373.66 cm². The UHF antenna collects 12.7 times as much power per unit flux density as the S-band budget value although its gain is lower, which is the aperture view of why free-space path loss rises with frequency for fixed-gain antennas: the loss term in the budget is really the shrinking capture area of a fixed-gain receiving antenna.

The patch's metallisation (45.2 × 35.8 mm, E1) has an area of 16.18 cm², and its boresight effective aperture is 4.07 times larger. An aperture efficiency above one shows that the radiating structure is larger than the metal patch: the fringing fields at the radiating edges, the substrate and the ground plane all take part. It is also a warning that the patch's pattern depends on the ground plane it is mounted on, which on EOSAT-1 is the 100 × 226 mm ±Z face.

## 8.3 Patterns and how to read them

A pattern is plotted as gain against angle on one or more cuts through the three-dimensional pattern. For a linearly polarised antenna the principal cuts are the E-plane, containing the electric field and the direction of maximum radiation, and the H-plane, perpendicular to it. Figure 8.2 shows the two dipoles: in the E-plane both have nulls along the wire and a broad maximum broadside; in the H-plane both are omnidirectional.

![Figure 8.2](figures/out/fig_s8_08_2_dipole_pattern.png)

**Figure 8.2** — E-plane and H-plane gain of the short dipole (1.76 dBi) and the half-wave dipole (2.15 dBi). The half-wave dipole's beam is slightly narrower in the E-plane, which accounts for its 0.39 dB of extra directivity.

*[Source: closed-form patterns; directivities from `analysis/ch08_directivity.py`.]*

Reading a spacecraft antenna pattern starts with the scale: patterns are given in dBi (relative to isotropic) or normalised to the peak; a plot in dB relative to peak says nothing about the gain unless the peak is stated. The polarisation comes next: a pattern for a circularly polarised antenna should be given as right-hand (co-polar) and left-hand (cross-polar) components, or as a co-polar gain with an axial-ratio plot, because a total-power pattern hides how much of the power is in the wrong polarisation. The measurement conditions matter too, since a pattern measured on a small test ground plane differs from one measured on the spacecraft, and both differ from the free-space pattern of a simulation. Finally, a pattern is useless in a coverage analysis until its axes are tied to the spacecraft body frame of `geometry.yaml`.

A pattern map over the whole sphere, plotted in a projection such as Mollweide's, replaces the cuts once the antenna is on the body; Chapter 11 uses that representation for EOSAT-1's two patches.

## 8.4 Polarisation and axial ratio

### 8.4.1 Polarisation states

The polarisation of a wave is the figure traced by the tip of its electric-field vector in a fixed plane perpendicular to the direction of propagation. In general it is an ellipse, described by its axial ratio (major axis over minor axis, $AR \ge 1$, often quoted in decibels as $20\log_{10} AR$), the tilt angle $\tau$ of the major axis, and the sense of rotation. Linear polarisation is the limit $AR \to \infty$ and circular the limit $AR = 1$ (0 dB). CCSDS401 assumes circular polarisation for the space-to-Earth links of the space research and space operation services, and right-hand circular is the usual choice [CCSDS401].

The polarisation of an antenna is that of the wave it transmits in a given direction. It varies across the pattern: a circularly polarised patch has its best axial ratio on boresight and becomes more elliptical towards the horizon of its ground plane. A single "axial ratio" in a datasheet is usually the boresight value.

### 8.4.2 Polarisation mismatch loss

The power a receiving antenna extracts from a wave is reduced by the polarisation loss factor (PLF), between 0 and 1. For a transmitting antenna with axial ratio $r_1$ and a receiving antenna with axial ratio $r_2$, the same sense, and an angle $\Delta\tau$ between their major axes,

$$\mathrm{PLF} = \frac{1}{2} + \frac{2 r_1 r_2}{(1+r_1^2)(1+r_2^2)} + \frac{(r_1^2-1)(r_2^2-1)\cos 2\Delta\tau}{2(1+r_1^2)(1+r_2^2)}$$

For opposite senses the second term changes sign. The formula is checked in the script by a second route: representing each polarisation by its Jones vector and computing the squared magnitude of their inner product. The two agree in every case.

Limiting cases help. Two identical circular polarisations of the same sense give PLF = 1. A linear polarisation against a circular one gives PLF = 1/2 whatever the orientation, a loss of 3.01 dB. Two identical ellipses of opposite sense with orthogonal major axes give PLF = 0; with aligned axes, two 1 dB ellipses of opposite sense still give 18.8 dB of isolation, which is the limit on the cross-polar isolation of a dual-polarised link.

Figure 8.3 shows the loss against the spacecraft antenna's axial ratio for three ground-antenna axial ratios, at the worst and best relative tilt.

![Figure 8.3](figures/out/fig_s8_08_3_polarisation.png)

**Figure 8.3** — Left: polarisation ellipses with axial ratios of 0, 3 and 10 dB. Right: co-polar polarisation loss against the spacecraft antenna's axial ratio for ground antennas of 0.5, 1 and 3 dB axial ratio, at the worst relative tilt (solid) and the best (dashed). The loss for a linear antenna against an ideal circular one is 3.01 dB.

*[Source: `analysis/ch08_polarisation_loss.py`.]*

### 8.4.3 What EOSAT-1's budgets should carry

*S-band.* `ttc.yaml` carries 0.3 dB of polarisation loss. With a 1 dB ground axial ratio, the worst-case loss is 0.057 dB for a 1 dB spacecraft axial ratio, 0.225 dB for 3 dB and 0.637 dB for 6 dB. The 0.3 dB allowance covers a spacecraft axial ratio up to 3.64 dB against a 1 dB ground antenna at the worst tilt, or 2.30 dB on both ends. A well-designed RHCP patch meets this on and near boresight. Off boresight, where the axial ratio of a single-feed or dual-feed patch degrades, the loss rises; at the elevations where the patch pattern is already below 3.0 dBi it can exceed 0.6 dB. Since both effects grow together towards the patch horizon, the attitude-dependent margins of Chapter 11 should carry polarisation loss as a function of angle.

*UHF.* The beacon budget carries 3.0 dB (`ttc.yaml` `beacon.polarization_loss_db`), the linear-against-circular value of 3.01 dB, on the assumption that the ground station uses a circularly polarised crossed Yagi. With that assumption the loss is independent of the dipole's orientation, which is exactly the property a tumbling spacecraft needs. If a ground station receives with a single linear Yagi instead, the loss varies between zero and a deep null as the spacecraft rotates and the ionosphere rotates the plane of polarisation.

### 8.4.4 Faraday rotation

A linearly polarised wave crossing the ionosphere in the Earth's magnetic field has its plane of polarisation rotated by the Faraday effect. ITU-R P.531 gives the rotation as

$$\Omega = 2.36 \times 10^{4}\,\frac{B_{av}\,N_T}{f^2}\ \mathrm{rad}$$

with the average longitudinal field $B_{av}$ in tesla, the total electron content $N_T$ in electrons per square metre and $f$ in hertz [ITU_P531]. With $B_{av}$ = 5 × 10⁻⁵ T and a modest 10 TECU (10¹⁷ m⁻²) on a vertical path, the rotation is 35.3° at 437.5 MHz, 1.6° at 2025 MHz and 1.4° at 2200 MHz. At 100 TECU, a high value in solar maximum daytime, it is 353.2° at UHF and 16.5° and 14.0° at S-band. At a 5° elevation the slant path through a thin ionospheric shell at 350 km height is 3.04 times the vertical one, and the UHF rotation for 10 TECU becomes 107.4° (problem 8.7).

*[Source: `analysis/ch08_polarisation_loss.py` and `analysis/ch08_problems.py`, using the P.531 expression.]*

At UHF, the rotation is large, varies through a pass and with the time of day, and is not predictable to better than tens of degrees without a TEC measurement; a link between two linear antennas cannot rely on alignment, and a 35° misalignment alone costs 1.77 dB. Circular polarisation at one end removes the problem at a fixed 3 dB. At S-band the rotation is a few degrees and irrelevant for circularly polarised links, which is one reason CCSDS401 assumes circular polarisation for the 2 GHz band.

## 8.5 Impedance, matching and bandwidth

### 8.5.1 Reflection, VSWR, return loss and mismatch loss

An antenna presents an input impedance $Z_A$ to the line that feeds it, of characteristic impedance $Z_0$ (50 Ω in almost every spacecraft RF system). The voltage reflection coefficient is

$$\Gamma = \frac{Z_A - Z_0}{Z_A + Z_0}$$

and from it follow the voltage standing-wave ratio $\mathrm{VSWR} = (1+|\Gamma|)/(1-|\Gamma|)$, the return loss $RL = -20\log_{10}|\Gamma|$ and the mismatch loss $ML = -10\log_{10}(1-|\Gamma|^2)$, the fraction of the incident power that is reflected and not delivered. Table 8.2 gives the values an engineer meets most often.

**Table 8.2** — Reflection coefficient, return loss and mismatch loss for common VSWR values.

| VSWR | $|\Gamma|$ | Return loss (dB) | Mismatch loss (dB) |
|---|---|---|---|
| 1.2 | 0.091 | 20.83 | 0.036 |
| 1.5 | 0.200 | 13.98 | 0.177 |
| 1.73 | 0.267 | 11.46 | 0.322 |
| 2.0 | 0.333 | 9.54 | 0.512 |
| 3.0 | 0.500 | 6.02 | 1.249 |

*[Source: `analysis/ch08_polarisation_loss.py`.]*

Extension E4 books 0.3 dB of mismatch loss "VSWR 1.5:1 at each patch". A VSWR of 1.5 gives 0.177 dB; 0.3 dB corresponds to a VSWR of 1.70. If two VSWR 1.5 mismatches in series (patch and switch, say) add in the worst phase, the combined reflection gives 0.695 dB. The E4 allocation therefore holds for a single interface at VSWR up to 1.70 and is short for two interfaces at 1.5 in worst-case phasing; Chapter 12, which owns the feed-chain breakdown, should state which case it means.

The Smith chart (Figure 8.4) maps the impedance plane onto the unit circle of $\Gamma$. Circles of constant VSWR are centred on the origin, and the impedance of an antenna traces a locus as the frequency changes. A match at one frequency is a point near the centre; the impedance bandwidth is the frequency range over which the locus stays inside the VSWR circle the specification allows, commonly 2.0 for a radiator alone and 1.5 for an assembled feed.

### 8.5.2 The E1 patch: one resonance, two channels

A microstrip patch is a resonator. Its impedance bandwidth is set mainly by the substrate thickness relative to the wavelength and by the permittivity, and for thin substrates it is a few per cent at most. Chapter 10 designs patches in detail; here the question is narrower: can the E1 patch, a single-layer patch of 45.2 × 35.8 mm on 1.524 mm Rogers RO4003C ($\varepsilon_r$ 3.55), serve as EOSAT-1's S-band antenna?

The S-band chain uses each patch for both directions: telecommand at 2025.0 MHz and telemetry at 2200.0 MHz, through the transceiver's diplexer. The two channels are 175 MHz apart, a fractional span of 8.28 % about their centre. The script analyses the E1 patch with the transmission-line model, in which the patch is a wide microstrip line (here $Z_0$ = 6.18 Ω, $\varepsilon_{eff}$ = 3.351, the value N6 used) loaded at each end by a radiating slot of conductance $G = W/(120\lambda_0)[1 - (k_0h)^2/24]$ and susceptance $B = W/(120\lambda_0)[1 - 0.636\ln(k_0 h)]$. With the feed matched to the resonant resistance (an inset or probe position chosen for 50 Ω at resonance), the results are:

- resonance at 2219.96 MHz, 0.91 % above the 2200 MHz design frequency of the closed-form sizing; the edge resistance is 179.3 Ω, a typical value that an inset feed transforms to 50 Ω;
- impedance bandwidth (VSWR ≤ 2) of 34.6 MHz, 1.56 %;
- at 2200.0 MHz, VSWR 2.23 and mismatch loss 0.68 dB, because the resonance has landed slightly high;
- at 2025.0 MHz, VSWR 73.4 and mismatch loss 12.75 dB.

![Figure 8.4](figures/out/fig_s8_08_4_smith.png)

**Figure 8.4** — Smith chart with VSWR 1.5 and 2.0 circles and the impedance locus of the E1 patch from 1950 to 2450 MHz (transmission-line model, normalised to its resonant resistance). The 2025 MHz uplink lies near the edge of the chart, far outside any usable match.

*[Source: `analysis/ch08_patch_bandwidth.py`.]*

The check on the model is its behaviour with thickness. Keeping the resonance at 2200 MHz by adjusting the length, the bandwidth grows nearly in proportion to the substrate thickness: 1.54 % at 1.524 mm, 2.91 % at 3.048 mm, 3.02 % at 3.175 mm and 5.48 % at 6.35 mm, the expected near-linear dependence for thin patches. Even the thickest of these single-layer designs falls short of the 8.28 % span. Chapter 10's fuller model of the same patch, which adds the mutual conductance between the two slots and the substrate and conductor losses, gives a narrower bandwidth of 1.2 % and a mismatch of 15.0 dB at 2025 MHz (`analysis/ch10_patch_design.py`); the two models differ in detail and agree on the conclusion. The 0.9 % offset of the resonance from its design frequency is typical of the difference between closed-form sizing models and shows why a patch is always trimmed after a full-wave simulation (OPENEMS) and a measurement.

### 8.5.3 Design-review finding S8-DR-10: the S-band patch bandwidth

*Finding.* The E1 patch, as defined, is a narrow-band 2200 MHz radiator with an impedance bandwidth of about 1.6 %. EOSAT-1's configuration uses each patch for both the 2025.0 MHz uplink and the 2200.0 MHz downlink, which needs 8.28 %. At 2025.0 MHz the patch is mismatched by 12.75 dB.

*Consequence.* The uplink still closes: the 39.7 dB margin at 5° (NUMBERS.md N3) falls to 26.9 dB. But the pattern, gain and polarisation of a patch driven far from resonance are not those of E2, so the 3.0 dBi and 0.3 dB the uplink budget carries are no longer supported by any analysis; and the 2200 MHz match, at VSWR 2.23 before trimming, already exceeds what E4 allows.

*Options.* (a) Replace E1 with a broadband or dual-band radiator: a stacked patch (a driven patch with a parasitic patch above it), a patch on a thick low-permittivity foam substrate, or a dual-resonant patch, designed to cover 2025–2110 and 2200–2290 MHz with VSWR ≤ 1.5; Chapter 10 owns the design. This is the recommended option. (b) Fly separate receive and transmit patches on each face (four patches), each a narrow-band single-layer patch, at the cost of face area, a second feed network and a more complex coverage analysis. (c) Accept the mismatch on the uplink on the strength of the 26.9 dB that remains, and verify the off-resonance uplink pattern by test; this is the cheapest and weakest option, because it leaves the uplink coverage resting on a measurement of an antenna operated outside its design band. The finding is recorded as S8-DR-10 and is flagged for the authors of Chapters 10 to 12.

## 8.6 Near field, far field and reciprocity

### 8.6.1 The three regions

Close to an antenna the fields contain reactive components that store energy without radiating, and the field configuration depends strongly on distance. This reactive near field extends to about $0.62\sqrt{D^3/\lambda}$ from an antenna of largest dimension $D$. Beyond it, in the radiating near field, the angular distribution of the field still changes with distance, because the paths from different parts of the antenna to the observation point differ in phase by a significant fraction of a cycle. In the far field the pattern no longer depends on distance and the field falls as $1/r$.

The conventional far-field boundary is the Fraunhofer distance

$$R_{ff} = \frac{2D^2}{\lambda}$$

at which the path from the edge of the aperture differs from the path from its centre by $\lambda/16$, a phase error of 22.5°. The script checks this from the exact geometry: at $2D^2/\lambda$ the computed phase error is 20.8° to 22.5° for the apertures below, approaching 22.5° as the distance grows relative to $D$. For electrically small antennas $2D^2/\lambda$ can be smaller than a wavelength, where the reactive fields still dominate, so a measurement distance must also satisfy conditions on $\lambda$ and on $D$. This book uses the practical rule $R \ge \max(2D^2/\lambda,\ 10\lambda,\ 10D)$ [ASSUMPTION: the book's test rule, combining the phase criterion with the usual allowances for reactive coupling and amplitude taper across the antenna].

### 8.6.2 The antenna, its ground plane and the spacecraft

What counts as "the antenna" for $D$ depends on what radiates. A patch alone is small; mounted on its face it excites currents on the whole face, and on the spacecraft on the whole body. Table 8.3 evaluates the cases EOSAT-1's test campaign will meet.

**Table 8.3** — Near-field and far-field distances for EOSAT-1 antenna measurements.

| Radiating structure | $D$ (m) | $\lambda$ (m) | Reactive NF (m) | $2D^2/\lambda$ (m) | Practical far field (m) | Governing term |
|---|---|---|---|---|---|---|
| S-band patch alone | 0.058 | 0.136 | 0.023 | 0.049 | 1.36 | $10\lambda$ |
| S-band patch on its ±Z face | 0.247 | 0.136 | 0.206 | 0.896 | 2.47 | $10D$ |
| S-band patch on the whole 6U | 0.442 | 0.136 | 0.493 | 2.862 | 4.42 | $10D$ |
| UHF dipole, tip to tip | 0.340 | 0.685 | 0.148 | 0.337 | 6.85 | $10\lambda$ |
| UHF dipole on the whole 6U | 0.442 | 0.685 | 0.220 | 0.569 | 6.85 | $10\lambda$ |

*[Source: `analysis/ch08_far_field.py`; body dimensions from `geometry.yaml` `bus.size_m`, dipole arm from `antennas[uhf_dipole].length_m` (E8).]*

The S-band patch measured on the flight-representative face needs about 2.5 m, and on the spacecraft about 4.4 m, both within the quiet zone of a modest anechoic chamber. The UHF dipole needs about 7 m whatever it is mounted on, because at 437.5 MHz the wavelength dominates; chamber absorbers are also less effective at UHF, so UHF patterns of small spacecraft are often measured outdoors or with a compact range or near-field scanner. Chapter 14 sizes the chamber.

### 8.6.3 Reciprocity in a test argument

Reciprocity lets the test engineer measure an antenna in whichever direction is convenient and apply the result in the other. The structure must be linear and passive: a switch, a ferrite or an active device in the antenna path can break it, and a measurement of the patch through the flight RF switch is a measurement of patch and switch together. The frequencies must also be the same: a pattern measured at 2200 MHz says nothing about 2025 MHz for an antenna whose impedance and currents change across that span, which for the E1 patch is the point of finding S8-DR-10. The radiation efficiency, which reciprocity also carries across, is set by the ratio of radiation resistance to total resistance; a half-wave dipole with 2 Ω of conductor and contact loss is 97.3 % efficient and loses 0.12 dB (problem 8.8), and a short monopole with the same loss would lose far more.

## 8.7 What a spacecraft adds: the body, the ground plane and coverage

The antenna on a spacecraft is never alone. The ground plane of a patch is a finite face whose edges diffract and spread the pattern towards the sides and back; the E2 floor of −10 dBi behind the face is a placeholder for this diffraction, and the real value depends on the face size in wavelengths (0.73 λ by 1.66 λ at 2200 MHz for EOSAT-1's 100 × 226 mm face). Deployed solar wings, booms and the other patch reflect and block. A wire antenna's impedance shifts when it is mounted near conducting panels, and its pattern acquires ripples from the currents it induces on the body (Chapter 9). Two antennas fed together interfere where their patterns overlap (Chapter 11).

The single gain number in a budget is therefore a coverage statement: a value that the antenna, on the spacecraft, guarantees over a stated set of directions, with a stated probability if the attitude is uncertain. EOSAT-1's 3.0 dBi is guaranteed by the E2 pattern inside 58.67° of each patch's boresight. A coverage requirement written this way can be verified, by analysis on a pattern and by measurement of the antenna on a representative structure; a requirement written as "3 dBi, attitude-independent" cannot.

## 8.8 Worked examples

### Worked Example 8.1 — What 3.0 dBi means

*Inputs.* `ttc.yaml` `sc_gain_dbi` 3.0; E2 pattern ($\cos^q$, q = 1.23, 6.5 dBi boresight, −10 dBi floor).

*Method.* Section 8.2.2: hemisphere bound by integration; angle at which the pattern crosses 3.0 dBi; solid-angle fraction.

*Result.* Uniform hemisphere 3.01 dBi. Patch boresight 6.49 dBi from $2(q+1)$; the pattern crosses 3.0 dBi at 58.67°; the cone covers 48.0 % of the forward hemisphere. Adding the −10 dBi floor lowers the boresight to 6.28 dBi.

*Sanity check.* For q = 0 the closed form returns 2 (3.01 dBi), the uniform hemisphere. Numerical and closed-form directivities agree for the dipoles and the hemisphere to four decimal places (Table 8.1).

### Worked Example 8.2 — Polarisation losses for S-band and UHF

*Inputs.* `ttc.yaml` `polarization_loss_db` 0.3 (S-band) and `beacon.polarization_loss_db` 3.0 (UHF); ground axial ratio 1 dB [ASSUMPTION]; $B_{av}$ = 5 × 10⁻⁵ T, TEC 10 and 100 TECU; ITU-R P.531.

*Method.* Section 8.4.2 with two routes (closed form and Jones vectors); P.531 for Faraday rotation.

*Result.* Linear against circular: 3.01 dB, independent of orientation, which confirms the UHF allowance for a circular ground antenna. S-band: 0.3 dB covers a spacecraft axial ratio up to 3.64 dB at the worst tilt against a 1 dB ground antenna. Faraday rotation at 437.5 MHz: 35.3° at 10 TECU vertical, 107.4° at 5° elevation, 353.2° at 100 TECU; at 2200 MHz, 1.4° and 14.0°.

*Sanity check.* The rotation scales as $1/f^2$: (2200/437.5)² = 25.3, and 35.3°/1.4° agrees. Identical circular polarisations give zero loss in both routes.

### Worked Example 8.3 — Far-field distances for the test range

*Inputs.* Patch 45.2 × 35.8 mm (E1); ±Z face 100 × 226 mm and body 0.100 × 0.226 × 0.366 m (`geometry.yaml`); dipole arm 0.170 m (`geometry.yaml`, E8); 2200 and 437.5 MHz.

*Method.* Section 8.6 with the practical rule.

*Result.* Table 8.3: 1.36 m for the patch alone, 2.47 m on its face, 4.42 m on the 6U; 6.85 m for the UHF dipole alone or on the body.

*Sanity check.* The phase error at $2D^2/\lambda$, computed from the exact path difference, is 20.8° to 22.5°, close to the 22.5° that defines the criterion and approaching it as $R/D$ grows.

## 8.9 Verification

The antenna parameters in this chapter are verified by a combination of analysis and test. Directivity and pattern are analysed by numerical integration of the modelled pattern, as in Table 8.1, and by full-wave simulation (OPENEMS for the patch, NEC4 for the dipole), then measured in an anechoic chamber or near-field range on a representative ground plane and finally on the spacecraft or a mechanical mock-up. Gain is measured by substitution against a calibrated standard-gain antenna. Polarisation is measured with a rotating linear source antenna, giving the axial ratio and tilt across the pattern, or by measuring the co-polar and cross-polar components with circular standards. Impedance and bandwidth are measured with a calibrated vector network analyser (SKRF supports the data handling) at the antenna port, on the representative face, over the full uplink and downlink bands with margin; for EOSAT-1 that measurement is the one that would confirm or close finding S8-DR-10.

## Summary

The gain number in a budget stands for a pattern, a polarisation and an impedance. For EOSAT-1, the configured 3.0 dBi equals the uniform-hemisphere bound of 3.01 dBi; the E2 patch exceeds it within 58.67° of boresight (48.0 % of its forward hemisphere) and falls below it towards the horizon, so the value is a coverage statement valid inside that cone. The S-band budget's 0.3 dB polarisation loss holds for spacecraft axial ratios up to 3.64 dB against a 1 dB ground antenna, and the UHF budget's 3.0 dB is the orientation-independent loss of a linear dipole against a circular ground antenna, which is the right design choice given Faraday rotations of 35° to 353° at 437.5 MHz. A patch measured on its face needs a test distance of about 2.5 m, and the UHF dipole about 7 m.

The impedance analysis exposes a problem with extension E1: a single-layer patch on 1.524 mm RO4003C has an impedance bandwidth of about 1.6 %, while EOSAT-1 uses each patch for channels 8.28 % apart. At 2025 MHz the E1 patch is mismatched by 12.75 dB. The uplink still closes with 26.9 dB, but the budget's gain and polarisation values lose their basis; a broadband or dual-band radiator is recommended (S8-DR-10). E4's 0.3 dB mismatch allocation corresponds to VSWR 1.70 at a single interface.

## Problems

1. **Gain from a pattern.** A patch has a $\cos^2\theta$ pattern over its forward hemisphere and nothing behind. What is its directivity in linear terms and in dBi, and what is its gain if its radiation efficiency is 0.85?
2. **Aperture.** What is the effective aperture of a 6.5 dBi patch at 2.2 GHz?
3. **Mismatch.** An antenna has a VSWR of 2.0. What are its return loss and mismatch loss?
4. **Axial ratio.** A spacecraft patch has a 3 dB axial ratio and the ground antenna 1 dB, both right-hand. What are the worst-case and best-case polarisation losses?
5. **Far field at X-band.** A 0.3 m patch array operates at 8.4 GHz. What is its Fraunhofer distance, and what measurement distance does the book's practical rule require?
6. **Beamwidth and gain.** Estimate the directivity of an antenna with 60° half-power beamwidths in both planes using Kraus's approximation, and compare with a $\cos^q$ pattern of the same beamwidth: what is q and what directivity does it give?
7. **Faraday rotation through a pass.** With 10 TECU vertical TEC and $B_{av}$ = 5 × 10⁻⁵ T, what is the Faraday rotation at 437.5 MHz at zenith, and at 5° elevation if the ionosphere is treated as a thin shell at 350 km? Use the obliquity factor $1/\sqrt{1 - (R\cos e/(R + h_i))^2}$ with R = 6371 km.
8. **Radiation efficiency.** A half-wave dipole ($R_r$ = 73.08 Ω) has 2 Ω of conductor and contact loss resistance. What is its radiation efficiency, and what loss in decibels does this add to the budget?

### Answers

1. 6.0 (7.78 dBi); 7.08 dBi.
2. 66.0 cm².
3. 9.54 dB; 0.51 dB.
4. 0.225 dB worst, 0.055 dB best.
5. 5.04 m; 5.04 m (the Fraunhofer term governs; 10λ is 0.36 m and 10D is 3.0 m).
6. Kraus 10.59 dBi; q = 4.82, 10.66 dBi.
7. 35.3° at zenith; obliquity 3.04, 107.4° at 5°.
8. 97.3 %; 0.12 dB.

*[Source: `analysis/ch08_problems.py`.]*

## References

- [CCSDS401] CCSDS 401.0-B-32, *Radio Frequency and Modulation Systems — Part 1*, 2021.
- [DESCANSO8] Imbriale, W. A. (ed.), *Spaceborne Antennas for Planetary Exploration*, JPL DESCANSO Vol. 8.
- [ITU_P531] ITU-R P.531-16, *Ionospheric propagation data and prediction methods required for the design of satellite networks and systems*, 2025.
- [NEC4] 4nec2, NEC2/4 based antenna modeler.
- [OPENEMS] Liebig, T., *openEMS documentation*, v0.37.0.
- [SKRF] scikit-rf developers, *scikit-rf documentation*.
- [YUEN82] Yuen, J. H. (ed.), *Deep Space Telecommunications Systems Engineering*, JPL Publication 82-76, 1982.
