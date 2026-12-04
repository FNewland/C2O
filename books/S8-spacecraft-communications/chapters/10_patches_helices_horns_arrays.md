# Chapter 10 — Patches, Helices, Horns, Arrays and Reflectarrays

> **Recommended background.** Chapter 8 (gain, aperture, polarisation, impedance) and Chapter 9 (the dipole and the moment method). For flight practice: JPL's *Spaceborne Antennas for Planetary Exploration* [DESCANSO8] and Chapter 8 of *Deep Space Telecommunications Systems Engineering* [YUEN82]; for the small-spacecraft product range, Chapter 9 of NASA's *State-of-the-Art of Small Spacecraft Technology* [NASA_SOA9]. The openEMS documentation [OPENEMS] includes a patch-antenna tutorial that is the natural full-wave check of this chapter's numbers.

Above about 1 GHz a useful antenna fits on a spacecraft face, and the choice widens. A microstrip patch is a printed circuit a few millimetres thick that gives 5–7 dBi and circular polarisation, which is why it is the default S-band antenna of small spacecraft. A helix gives 10–15 dBi in a narrow cylinder. A horn gives clean, predictable patterns at X- and Ka-band in a size the spacecraft can carry. Arrays of patches give gain without depth, and can steer electronically. Above that, reflectarrays, meshes and inflatables trade stowed volume and mechanism risk for apertures larger than the spacecraft. This chapter derives the patch design equations and checks them by a second method on the EOSAT-1 patch, sizes a helix and a horn, works out array factor, grating lobes and scan loss for a small planar array, and compares the deployable high-gain options by what they ask of the rest of the spacecraft.

## Learning outcomes

By the end of this chapter, you will be able to:

1. Design a rectangular microstrip patch (dimensions, feed, circular polarisation) and predict its resonant frequency, bandwidth, efficiency and gain by two independent methods.
2. Size an axial-mode helix and a pyramidal horn for a given gain and judge when each is the right choice.
3. Compute array factor, grating lobes and scan loss for a small planar array, and the pointing an array asks of the attitude control system.
4. Compare deployable high-gain options (helix, reflectarray, mesh reflector, inflatable) for a 6U by gain, stowed volume and pointing demand.

---

## 10.1 The microstrip patch

### 10.1.1 Cavity model and design equations

A patch is a rectangle of copper of length $L$ and width $W$ on a dielectric substrate of relative permittivity $\varepsilon_r$ and thickness $h$, over a ground plane (Figure 10.1). The region under the patch is a thin cavity with electric walls top and bottom and, to a first approximation, magnetic walls around the edges, because the current on the patch must vanish normal to its edge. The lowest mode, TM$_{010}$, has a field that varies as a half cosine along $L$ and is uniform along $W$. It resonates when $L$ is half a wavelength in the dielectric:

$$f_{010} = \frac{c}{2L\sqrt{\varepsilon_r}}$$

Two corrections make this usable. Part of the field under the edges fringes into the air above, so the wave travels in a mixture of dielectric and air with an effective permittivity $\varepsilon_{eff}$ a little below $\varepsilon_r$. For a strip of width $W$ the Hammerstad expression is

$$\varepsilon_{eff} = \frac{\varepsilon_r + 1}{2} + \frac{\varepsilon_r - 1}{2}\left(1 + \frac{12h}{W}\right)^{-1/2}$$

and the fringing field makes the patch look electrically longer by $\Delta L$ at each edge,

$$\frac{\Delta L}{h} = 0.412\,\frac{(\varepsilon_{eff} + 0.3)(W/h + 0.264)}{(\varepsilon_{eff} - 0.258)(W/h + 0.8)}$$

so that the resonant length is

$$L = \frac{c}{2f\sqrt{\varepsilon_{eff}}} - 2\Delta L$$

The width is not set by resonance. A wider patch radiates more and has a lower edge resistance and a wider bandwidth; a common starting choice is

$$W = \frac{c}{2f}\sqrt{\frac{2}{\varepsilon_r + 1}}$$

which is the rule extension E1 used.

The two edges of length $W$ at $x = 0$ and $x = L$ carry fringing fields that point the same way in the plane of the ground and opposite ways normal to it (Figure 10.1, section). Seen from above, the two in-plane components add: the patch radiates like two slots of width $W$ and height $h$ spaced $L$ apart. The edges of length $L$ carry fields that cancel in the broadside direction and contribute little. This two-slot picture is the basis of the transmission-line model of Section 10.1.4 and of the patterns of Figure 10.2.

![Figure 10.1](figures/out/fig_s8_10_1_patch_geometry.png)

**Figure 10.1** — The EOSAT-1 S-band patch as recommended in Section 10.6: a 36.0 mm square on RO4003C over the −Z face panel, fed by two probes 13.3 mm in from adjacent edges through a 90° hybrid for right-hand circular polarisation (plan, at the nadir patch's position in `geometry.yaml`), and the fringing fields at its radiating edges (section, vertical scale exaggerated six times).

*[Source: `analysis/ch10_patch_design.py`; geometry from `sim/configs/eosat1/geometry.yaml`]*

### 10.1.2 Feeding

Three feeds are common on small spacecraft.

- **Microstrip inset feed.** A 50 Ω line printed on the same layer runs into a notch cut into the patch. The input resistance falls from its edge value $R_{edge}$ towards zero at the centre roughly as $R(y_0) = R_{edge}\cos^2(\pi y_0/L)$, so a notch depth $y_0$ can be chosen for 50 Ω. Simple, one layer, but the feed line radiates and the notch perturbs the pattern.
- **Coaxial probe.** The centre conductor of a connector passes up through the ground and substrate to a point inside the patch at distance $y_0$ from the edge, chosen by the same rule. The feed network sits behind the ground plane, out of the radiating field. This is the usual choice for a patch on a spacecraft face, with the connector or a short cable on the inner side of the panel.
- **Aperture or proximity coupling.** A line on a second layer below the ground couples through a slot. More layers, more bandwidth, and complete separation of the feed from the radiator.

### 10.1.3 Circular polarisation

A patch produces circular polarisation when two orthogonal modes, TM$_{010}$ along one side and TM$_{100}$ along the other, are excited with equal amplitude and 90° apart in phase. Two methods dominate.

- **Dual feed.** Two probes on adjacent sides, driven from the two outputs of a 90° hybrid coupler. The patch must be square, or very nearly, so that both modes resonate at the same frequency. The hybrid's fourth port, terminated in a load, absorbs much of the power that the patch reflects, which flattens the input match and widens the axial-ratio bandwidth at the cost of dissipating that power.
- **Single feed with perturbation.** A nearly square patch, or a square with two opposite corners truncated, fed at one point on a diagonal. The perturbation splits the two modes into frequencies $f_1$ and $f_2$ either side of the operating frequency; with the right split, each mode's phase is shifted 45° in opposite directions and the sum is circular. The split that does this is about $f_0/Q$, where $Q$ is the patch's quality factor (Problem 10.3). One feed and no hybrid, but the axial-ratio bandwidth is a fraction of the impedance bandwidth.

Either way, the polarisation's sense is set by which mode leads. CCSDS assumes circular polarisation on the space link [CCSDS401], and `ttc.yaml` carries 0.3 dB of polarisation loss, which is what two well-matched circular antennas of the same sense lose.

### 10.1.4 The transmission-line model: a second method

The closed-form equations give dimensions; a second, independent model should confirm them before anything is etched. The transmission-line model represents each radiating edge as a slot with admittance $G + jB$ and joins the two slots with a length $L$ of wide microstrip line of characteristic impedance $Z_c$ and propagation constant $\gamma = \alpha + j\beta$, $\beta = 2\pi\sqrt{\varepsilon_{eff}}/\lambda_0$.

The slot conductance comes from integrating the power radiated by a uniform slot of width $W$ over a half-space:

$$G_1 = \frac{1}{120\pi^2}\int_0^\pi \left[\frac{\sin\left(\frac{k_0 W}{2}\cos\theta\right)}{\cos\theta}\right]^2\sin^3\theta\, d\theta$$

which for a narrow slot tends to $(W/\lambda_0)^2/90$. The two slots couple; their mutual conductance is the same integral weighted by $J_0(k_0 L\sin\theta)$. The slot susceptance, which accounts for the fringing capacitance and therefore plays the role of $\Delta L$, is approximately

$$B_1 = \frac{W}{120\lambda_0}\left[1 - 0.636\ln(k_0 h)\right]$$

The input impedance at a feed point $y_0$ from one edge is the parallel combination of the near slot seen through a line of length $y_0$ and the far slot seen through $L - y_0$, each transformed by the standard line equation

$$Z_{in} = Z_c\frac{Z_L + Z_c\tanh(\gamma\ell)}{Z_c + Z_L\tanh(\gamma\ell)}$$

Losses enter through $\alpha$: dielectric loss, proportional to the substrate's loss tangent, and conductor loss, proportional to the copper's surface resistance $R_s = \sqrt{\pi f\mu_0/\sigma}$. The model then gives what the closed form cannot: the edge resistance, the inset depth for 50 Ω, the impedance bandwidth and the radiation efficiency (power delivered to the slot conductances divided by input power). It is implemented in `analysis/ch10_patch_design.py`.

### 10.1.5 Bandwidth, substrate and temperature

A patch is a resonant cavity with a high $Q$, so its bandwidth is narrow. Its total quality factor collects three loss mechanisms,

$$\frac{1}{Q_t} = \frac{1}{Q_{rad}} + \frac{1}{Q_d} + \frac{1}{Q_c}$$

with $Q_d = 1/\tan\delta$ for the dielectric and $Q_c = h\sqrt{\pi f\mu_0\sigma}$ for the conductor, and the radiation efficiency is the fraction of loss that is radiation,

$$e_{rad} = \frac{Q_t}{Q_{rad}} = 1 - \frac{Q_t}{Q_d} - \frac{Q_t}{Q_c}$$

The bandwidth within which the VSWR stays below $S$ is $(S - 1)/(Q_t\sqrt{S})$ of the centre frequency. Since $Q_{rad}$ falls roughly in proportion to $h/\lambda_0$, a thicker substrate gives more bandwidth; a lower permittivity gives a larger patch that radiates more easily, which also lowers $Q_{rad}$. The cost of thickness is surface-wave excitation, a larger probe inductance and a drift of the simple models away from reality.

Substrates for flight patches are low-loss microwave laminates with controlled permittivity, low outgassing and a thermal expansion matched to copper. E1 chose a ceramic-filled hydrocarbon laminate, Rogers RO4003C, with $\varepsilon_r$ = 3.55 and $h$ = 1.524 mm. Glass-epoxy FR-4 is cheaper and common on CubeSat boards, but its loss tangent is roughly ten times higher; Problem 10.1 shows that an FR-4 patch at 2.2 GHz wastes more than half its power as heat.

A patch's resonance moves with temperature, because the permittivity and the patch dimensions both change. To first order

$$\frac{\Delta f}{f} \approx -\frac{1}{2}\frac{\Delta\varepsilon_{eff}}{\varepsilon_{eff}} - \frac{\Delta L}{L}$$

A face panel in low Earth orbit swings by many tens of kelvin between sunlight and eclipse; S2, *Spacecraft Thermal Control*, predicts the panel temperatures. The design check is whether the drift over the predicted range stays well inside the impedance bandwidth.

---

## 10.2 Helices

A conducting helix of circumference $C$ close to one wavelength, wound over a ground plane, radiates a circularly polarised beam along its axis: the axial mode. Its sense follows the winding. The classical design relations for the axial mode, with pitch angle $\alpha$ between 12° and 14°, turn spacing $S = C\tan\alpha$ and $N$ turns, are

$$D \approx 15\left(\frac{C}{\lambda}\right)^2\frac{NS}{\lambda}$$

$$\theta_{HP} \approx \frac{52°}{(C/\lambda)\sqrt{NS/\lambda}}$$

with an input resistance near $140\,C/\lambda$ Ω. These relations are approximations from measurements on helices of about three turns and more, and they are known to be optimistic; the second check below uses a measured helix. The directivity grows linearly with axial length, so a helix buys gain with length: each doubling of length adds 3 dB.

A helix is narrow and deployable. A thin conductor wound on a flexible former or a self-supporting spring can be compressed flat for launch and released to its full length, which is how small spacecraft fly UHF and S-band helices longer than the spacecraft is deep. CASTRO23 describes the design, build and range test of such a deployable UHF helix for a small satellite, measuring about 7 dBi with an axial ratio under 3 dB and a beamwidth of about 60° [CASTRO23]. A helix's practical drawbacks are its mechanism, its feed (140 Ω has to be matched to 50 Ω, often by tapering the first turn), and its sensitivity to the ground plane, which on a small spacecraft is the face it stands on.

---

## 10.3 Horns

A horn flares a waveguide into an aperture. Because the field in the aperture is set by the waveguide mode and the flare, a horn's pattern is predictable from its geometry, its sidelobes are low, its bandwidth is wide and its efficiency is high, which is why horns are used as feeds for reflectors and as calibration standards. For a pyramidal horn with aperture $A \times B$ designed for maximum gain at a given length (an optimum horn), the gain is

$$G \approx 0.51\,\frac{4\pi AB}{\lambda^2}$$

and the optimum flare lengths are about $A^2/(3\lambda)$ and $B^2/(2\lambda)$ in the two planes. At S-band a 10 dBi horn needs an aperture of 194 × 149 mm, too large for a 6U face; at X-band a 15 dBi horn is 93 × 71 mm, and at Ka-band a 20 dBi horn 52 × 40 mm, both of which fit (Problem 10.8). Horns therefore appear on small spacecraft at X- and Ka-band, alone or as reflector feeds, and almost never at S-band and below.

---

## 10.4 Arrays and electronic steering

### 10.4.1 Array factor

An array of identical elements radiates the element pattern multiplied by the array factor, the sum of the elements' contributions with their positions and excitations. For a planar array of $N_x \times N_y$ elements spaced $d$ in both directions, with a progressive phase that steers the beam to $(\theta_0, \phi_0)$,

$$AF(\theta, \phi) = \sum_{m}\sum_{n} e^{jkd\left[m(u - u_0) + n(v - v_0)\right]}$$

with $u = \sin\theta\cos\phi$, $v = \sin\theta\sin\phi$ and $u_0$, $v_0$ the same for the steering direction. At broadside, with widely spaced elements and no coupling, the array's directivity approaches $N$ times the element's; the element patterns overlap when the spacing is small and the gain then falls short of that.

### 10.4.2 Grating lobes and scan loss

The array factor is periodic in $u$ and $v$ with period $\lambda/d$. When the spacing is too large, a second full-strength beam, a grating lobe, enters visible space. For a beam steered to $\theta_0$, grating lobes stay out of visible space if

$$\frac{d}{\lambda} < \frac{1}{1 + |\sin\theta_0|}$$

which is 0.586 for a 45° scan, 0.667 for 30° and 0.536 for 60°. Steering also costs gain. The projected aperture shrinks as $\cos\theta_0$, and the element's own pattern falls off; for the E2 cos$^q$ element with $q$ = 1.23, the element alone costs 1.86 dB at 45° and 3.71 dB at 60°. Mutual coupling, which this chapter does not model, adds an impedance mismatch that varies with scan angle and can produce scan blindness at particular angles in large arrays; it is the reason scanned arrays are always verified by full-wave analysis and measurement.

Figure 10.3 shows these effects for a 4 × 4 array of E2-type elements at 8.2 GHz. At broadside, a 0.7λ spacing gives 19.5 dBi against 17.1 dBi at 0.5λ, because the larger array is more directive. Scanned to 45°, the 0.5λ array keeps a clean beam with 1.03 dB of scan loss and no lobe above −5.5 dB; the 0.7λ array loses 3.69 dB and grows a grating lobe on the far side within 0.1 dB of the main beam. A grating lobe that strong sends half the power to the wrong place.

![Figure 10.3](figures/out/fig_s8_10_3_array_factor.png)

**Figure 10.3** — Directivity cuts of a 4 × 4 array of E2-type patch elements at 8.2 GHz, for element spacings of 0.5λ and 0.7λ, at broadside and scanned to 45°. The 0.7λ array has more broadside gain but grows a grating lobe at −45° when scanned.

*[Source: `analysis/ch10_array.py`, `figures/scripts/fig_s8_10_3_array_factor.py`]*

### 10.4.3 Electronic steering on small spacecraft

A phased array steers by setting each element's phase with a phase shifter or a beamforming chip, so the beam can follow a ground station without turning the spacecraft. On a small spacecraft this matters at Ka-band, where beams are narrow and slewing the whole spacecraft for every contact constrains the payload. SUDO23 reports a Ka-band multi-gigabit downlink with an electrically steerable beam for a small satellite [SUDO23]. The costs are DC power for the active electronics, heat in a small area, calibration of every element, and the scan loss above.

---

## 10.5 Reflectarrays, meshes and inflatables

When the gain needed exceeds what a face can give, the aperture must deploy. Figure 10.4 shows why: at a given aperture efficiency the gain grows with area divided by wavelength squared, so a ±Z face of 0.0226 m² gives 9.2 dBi at S-band and 20.7 dBi at X-band, a ±X face of 0.0827 m² gives 14.9 dBi and 26.3 dBi, and a 0.5 m reflector 18.6 dBi and 30.1 dBi, with η = 0.55 `[ASSUMPTION: aperture efficiency]` throughout. At UHF no face of a 6U is a useful aperture at all: the gain formula gives −4.8 dBi for the ±Z face, which only says that the low-gain antennas of Chapter 9 are the right tool there.

![Figure 10.4](figures/out/fig_s8_10_4_deployables.png)

**Figure 10.4** — Aperture-limited gain against area at UHF, S-, X- and Ka-band (aperture efficiency 0.55, assumed), with the areas of the 6U ±Z and ±X faces and of 0.5 m and 1 m reflectors marked, and two published small-spacecraft gains for reference: the 15 dBi X-band antenna of DEVARAJ19 and the measured UHF helix of CASTRO23.

*[Source: `analysis/ch10_apertures.py`, `figures/scripts/fig_s8_10_4_deployables.py`; DEVARAJ19; CASTRO23]*

Four families of deployable aperture are in use or under development for small spacecraft, and NASA's survey lists patch arrays, deployable helices and Yagis, reflectarrays and deployable reflectors among the antennas flown or offered [NASA_SOA9].

- **Reflectarrays.** A flat panel of printed or machined elements whose individual phase delays make the panel behave as a curved reflector, illuminated by a small feed. A reflectarray can fold like a solar panel, often on the back of one, and needs no curved surface. MAZINGUE22 describes a full-metal reflectarray for space applications [MAZINGUE22]. Bandwidth is limited by the elements' phase response, and the feed must be held at the focus after deployment.
- **Mesh reflectors.** A knitted metal mesh tensioned over ribs or a cable net, stowed folded. They give the largest apertures per stowed volume, but surface accuracy, deployment reliability and the mechanism's mass are the design drivers.
- **Inflatables.** A membrane reflector inflated in orbit. CHANDRA22 describes CATSAT, a 6U technology demonstration of an inflatable antenna [CHANDRA22]. Stowed volume is very small; surface accuracy, gas management and the reflector's long-term shape are the risks.
- **Deployable helices and Yagis.** At UHF and S-band, lengthwise deployment of a helix or a Yagi gives 7–15 dBi without a broad aperture (Section 10.2).

Every option above about 15 dBi has a beam a few tens of degrees wide or less, and it must be pointed. That shifts work to S4, *Attitude Determination and Control*, and to operations, which must plan an attitude for every contact. Ka-band systems also require it: LEVEQUE19 reports on-orbit results of a 320 Mbit/s Ka-band downlink from a nanosatellite, a data rate that only a pointed, high-gain link can deliver [LEVEQUE19].

---

## 10.6 EOSAT-1's S-band patch

### 10.6.1 Worked example 10.1: the patch by two methods

**Inputs.** Downlink frequency 2200.0 MHz and uplink 2025.0 MHz (`ttc.yaml` `dl_freq_mhz`, `ul_freq_mhz`); substrate RO4003C, $\varepsilon_r$ = 3.55, $h$ = 1.524 mm (E1); loss tangent 0.0027 `[ASSUMPTION: value typical of the laminate class; to be replaced by the datasheet value when cited]`; copper conductivity 5.8 × 10⁷ S/m; feed impedance 50 Ω; E2's single-patch pattern for comparison.

**Method.** (1) Closed-form design at 2200 MHz with the equations of Section 10.1.1. (2) Transmission-line model of Section 10.1.4 for the resonant frequency, edge resistance, probe inset, 2:1 VSWR bandwidth and radiation efficiency. (3) The efficiency recomputed by the $Q$ budget of Section 10.1.5 from the model's bandwidth. (4) The orthogonal mode's frequency, which decides whether a dual-feed circular polariser can work. (5) The input match at the uplink frequency. All in `analysis/ch10_patch_design.py`.

**Result.** The closed form reproduces E1: $W$ = 45.2 mm, $\varepsilon_{eff}$ = 3.35, $\Delta L$ = 0.73 mm per edge and $L$ = 35.8 mm, in a free-space wavelength of 136.3 mm and a guided wavelength of 74.4 mm. The transmission-line model places the resonance of that patch at 2222.2 MHz, 1.0 % above the closed-form design frequency, with an edge resistance of 226 Ω; the simple two-slot estimate $1/(2(G_1 + G_{12}))$ gives 289 Ω, with $G_1$ = 1.14 mS (narrow-slot limit 1.22 mS) and $G_{12}$ = 0.59 mS. A probe 12.2 mm in from the radiating edge gives 50 Ω (12.3 mm by the cos² rule). The 2:1 VSWR bandwidth is 26.7 MHz, 1.2 %. The radiation efficiency is 0.794 (−1.0 dB) by the line model and 0.787 by the $Q$ budget ($Q_t$ = 58.9, $Q_d$ = 370, $Q_c$ = 1087).

Two results do not fit the baseline. The orthogonal mode of a 45.2 × 35.8 mm patch, the one a second feed would excite, resonates at 1767 MHz, 433 MHz below the first. E1's rectangle therefore cannot produce circular polarisation from a dual feed; that needs a square patch, which the closed form puts at 36.0 mm a side ($\varepsilon_{eff}$ = 3.31). The square patch resonates at 2222.6 MHz in the line model, with a 331 Ω edge, a 13.3 mm probe inset, 22.8 MHz (1.0 %) of 2:1 bandwidth and an efficiency of 0.756. And the patch serves both directions of the link. At 2025 MHz, 8.3 % below 2200 MHz, the square patch tuned for the downlink presents a VSWR of 166 and a mismatch loss of 16.2 dB.

**Sanity check.** In the limit $\varepsilon_r \to 1$ the resonant length tends to $\lambda_0/2$ = 68.1 mm (NUMBERS N6), and $L/L_{air}$ = 0.525 is close to $1/\sqrt{\varepsilon_{eff}}$ = 0.546, the difference being the fringing extensions. The two design methods agree on the resonance within 1.0 %, which is the accuracy usually expected of the closed form; the two efficiency routes agree within 0.007. The 1.2 % bandwidth is what a 1.5 mm substrate gives at 2.2 GHz ($h/\lambda_0$ = 0.011), and the square patch's slightly narrower bandwidth follows from its smaller width.

**Verification.** By analysis with an independent full-wave model (the openEMS patch tutorial adapted to these dimensions [OPENEMS]), then by test: return loss of each feed port and of the hybrid's input with a vector network analyser, and pattern and axial ratio in an anechoic chamber (Chapter 14). The trim of the patch is set from the measured resonance; both models only fix the starting dimensions.

### 10.6.2 What the patch pattern gives the budget

The two-slot model over an infinite ground plane gives the square patch a directivity of 6.25 dBi at boresight, with half-power beamwidths of 131° in the E-plane and 84° in the H-plane (Figure 10.2). With the 0.756 efficiency, the realised boresight gain is about 5.0 dBic before the hybrid's loss. E2 assumes 6.5 dBic with a cos$^{1.23}$ pattern whose half-power beamwidth is 110°, between the model's E- and H-plane values. The E2 model is therefore a reasonable average pattern but about 1.5 dB optimistic at boresight. Because a cos$^q$ pattern with a lower peak is broader (the total radiated power is fixed), a 5.0 dBic version of E2 would reach the 3.0 dBi budget value at 63° from boresight instead of 58.6°; the cone inside which the budget value holds is not sensitive to the peak, and Chapter 11 keeps E2 as the volume's pattern model. The infinite ground plane flatters the E-plane: a 100 × 226 mm face panel is 0.73λ by 1.66λ, its edges diffract, and the real pattern drops faster towards the horizon and leaks behind the panel, which is the −10 dBi floor E2 adds.

![Figure 10.2](figures/out/fig_s8_10_2_patch_patterns.png)

**Figure 10.2** — E- and H-plane directivity of the 36.0 mm square patch from the two-slot model over an infinite ground plane, against the E2 model (6.5 dBic boresight, cos$^{1.23}\theta$, −10 dBi floor) and the 3.0 dBi value used in every budget.

*[Source: `analysis/ch10_patch_design.py`, `figures/scripts/fig_s8_10_2_patch_patterns.py`]*

### 10.6.3 Temperature drift

With a thermal coefficient of permittivity of +40 ppm/K and an in-plane expansion of 11 ppm/K `[ASSUMPTION: both of the order published for this laminate class; to be replaced by datasheet values]`, the square patch's resonance moves by −30 ppm/K: +4.0 MHz at −40 °C and −4.0 MHz at +80 °C relative to 20 °C `[ASSUMPTION: face-panel range −40 °C to +80 °C pending S2's prediction]`. That is 17 % of the 22.8 MHz bandwidth at the cold end. It is tolerable, but it uses up part of the bandwidth that the manufacturing tolerance on $\varepsilon_r$ and on the etched dimensions also needs, and it is one more reason to centre the patch from a measurement.

### 10.6.4 Worked example 10.2: a helix for S-band, and the UHF helix of CASTRO23

**Inputs.** Frequency 2200 MHz; axial-mode relations of Section 10.2 with $C = \lambda$ and $\alpha$ = 12.5°; target gain 7 dBi, the class of a single patch; CASTRO23's measured UHF helix, about 7 dBi and about 60° beamwidth.

**Method.** Solve the directivity relation for $N$; size the helix; compare with the patch; check the relations against CASTRO23 through the beamwidth bound $D \approx 41\,253/\theta_{HP}^2$.

**Result.** The relation returns $N$ = 1.5 turns for 7 dBi, below the three or so turns for which it was established, so it cannot be trusted there: an axial-mode helix short enough to give only 7 dBi does not form a proper axial beam. A three-turn S-band helix, the shortest well-behaved design, is 43.4 mm in diameter and 90.6 mm long with 30.2 mm pitch, and the relations give 10.0 dBi and a 64° beamwidth. Ten turns, 302 mm, give 15.2 dBi and 35°. The same three-turn design at 437.5 MHz is 218 mm in diameter and 456 mm long, which is why a UHF helix on a small spacecraft must deploy. For CASTRO23's measured 60° beamwidth, the beamwidth bound gives 10.6 dBi, 3.6 dB above the measured 7 dBi.

**Sanity check.** The beamwidth bound reproduces the relations' own 10.0 dBi for the three-turn helix (10.1 dBi), which only confirms that the two relations are consistent with each other. The independent check is CASTRO23, whose measured gain sits 3.6 dB below the bound for its beamwidth; losses, the axial ratio, the finite ground plane and the bound's own idealisation account for that, and it is a reminder to discount the classical relations by a few decibels in a first budget.

**Verification.** A helix's gain and axial ratio are verified on a range with the flight ground plane, as CASTRO23 did; its deployment as in Chapter 9.

For EOSAT-1 the comparison favours the patch: 5–6 dBic in 1.5 mm of thickness with no mechanism, against a 91 mm cylinder for a helix that gives 10 dBi on a link that already closes with 26 dB in its worst case. A helix would make sense only for a successor that needed 10–15 dBi at S-band and could point it.

### 10.6.5 Worked example 10.3: an X-band array for a payload-heavy successor

**Inputs.** Frequency 8.2 GHz, in the 8025–8400 MHz Earth exploration-satellite band; element: the E2 pattern; 2 × 2 and 4 × 4 arrays at 0.5λ and 0.7λ spacing; RF power 2 W, as the S-band reference; slant range 2110.8 km at 5° (NUMBERS N1); feed and mismatch loss 1.0 dB, clear-sky atmospheric loss 1.0 dB at 5°, ground G/T 30 dB/K, required $E_b/N_0$ 4.0 dB with a rate-½ LDPC-class code and 3 dB of margin `[ASSUMPTION: all five; an X-band station and code are not configured for EOSAT-1]`; polarisation loss 0.3 dB (`ttc.yaml`); AOCS nominal pointing σ 0.020° (`aocs.yaml`). DEVARAJ19 as the reference class: an X-band DVB-S2 radio with adaptive coding and modulation and a 15 dBi dual-circular antenna, drawing 50 W DC, on a 3U [DEVARAJ19].

**Method.** Array directivity by numerical integration (Section 10.4); pointing tolerance for 1 dB loss from the Gaussian-beam rule $L = 12(\phi/\theta_{HP})^2$ dB; budget $C/N_0 = EIRP - L_{fs} - L_{atm} - L_{pol} + G/T + 228.6$ dB; power-limited rate at the required $E_b/N_0$ plus margin; bandwidth-limited rate for QPSK with 0.35 roll-off and rate ½ in 375 MHz.

**Result.** A 2 × 2 array at 0.7λ gives 13.5 dBi with a 40° beam; a 4 × 4 array 19.5 dBi with 19°. The path loss at 5° is 177.2 dB. The 2 × 2 array's EIRP of 15.5 dBW gives $C/N_0$ = 95.6 dB-Hz and a power-limited rate of 730 Mbit/s; the 4 × 4 array's 21.6 dBW gives 101.6 dB-Hz and 2.9 Gbit/s. Neither rate is reachable in the band with a simple waveform: QPSK at rate ½ in 375 MHz carries 278 Mbit/s, so the successor's link would be bandwidth-limited, and higher-order modulation of the kind DEVARAJ19 flew is how such a link uses the power it has. The pointing needed for 1 dB of loss is 11.5° for the 2 × 2 array and 5.4° for the 4 × 4 array, far looser than EOSAT-1's 0.020° nominal pointing.

**Sanity check.** The 4 × 4 array's 19.5 dBi is 1.0 dB above $N$ times the element's 6.5 dBic, consistent with a 0.7λ spacing over a broad element; at 0.5λ it is 1.4 dB below. The X-band rate exceeds the S-band HIGH rung's 128 kbit/s by more than three orders of magnitude, which is the ratio of bandwidth and gain the change of band provides; DEVARAJ19 crossing a gigabit per second from a 3U with a 15 dBi antenna is the external benchmark for the order of magnitude.

**Verification.** For a successor, by analysis first (this budget with the real station's G/T), then by measured array patterns and a compatibility test with the station.

The pointing a fixed X-band array demands is easy for an attitude system that already points an imager to 0.02°; what it demands is the attitude itself. The array must face the station during the contact, while the imager wants nadir; on a successor, S4 and operations would have to schedule pointing for downlink, or the array would be scanned electronically. The DC power and heat of a radio of DEVARAJ19's class, 50 W while transmitting, are the larger constraint on a 6U (S3, *Spacecraft Power Systems*, and S2).

### 10.6.6 Design-review findings

**S8-DR-10 — one thin patch cannot serve both the uplink and the downlink.** EOSAT-1's two patches carry both 2025 MHz and 2200 MHz, an 8.3 % separation, but a single-layer patch on 1.524 mm RO4003C has about 1 % of 2:1 bandwidth. Tuned to the downlink, it presents a 16.2 dB mismatch at the uplink. Doubling and quadrupling the substrate thickness raises the bandwidth to 35.5 MHz and 65.4 MHz (patch centred between the two bands), still short of the 175 MHz separation. The uplink, with 39.7 dB of margin at 5° (NUMBERS N3), would still close after a 16 dB loss, which explains why the error is easy to miss in a budget. Options: (a) a stacked (two-layer) patch with one resonance per band, the usual dual-band solution, verified by full-wave analysis (recommended); (b) separate uplink and downlink patches on each face, at the cost of face area and a diplexer-free but doubled feed; (c) accept the uplink mismatch and record it as a loss in the uplink budget, which leaves the receiver behind a 166:1 mismatch and makes its noise figure depend on the diplexer's match. The analysis is in `analysis/ch10_patch_design.py`.

**S8-DR-13 — the E1 patch must be square for dual-feed circular polarisation.** E1's 45.2 × 35.8 mm rectangle has its second mode at 1767 MHz; a 90° hybrid dual feed needs both modes at the operating frequency. Options: (a) a 36.0 mm square, dual-fed through a 90° hybrid (recommended, and used in Figure 10.1); (b) keep the rectangle and use a single-feed nearly-square or truncated-corner design, which requires the side lengths to differ by only the small mode split of Problem 10.3, about 1.4 % (32 MHz), far less than the present 9 mm. The finding is resolved together with S8-DR-10, since a stacked patch fixes both dimensions anew.

### 10.6.7 How the antenna is verified

The patch's requirements map onto verification methods as follows: dimensions and substrate by inspection; resonant frequency, return loss and port isolation by test with a network analyser at ambient and at the predicted temperature extremes; gain, pattern and axial ratio by test in a chamber, first on an isolated patch with a representative ground plane, then on the face panel; efficiency by analysis (this chapter's two routes) and, if required, by a gain comparison against a standard horn; the coverage it gives on the spacecraft by analysis, in Chapter 11.

---

## Summary

A microstrip patch is a resonant cavity whose two radiating edges act as slots; its length sets the frequency, its width the resistance and bandwidth, and its substrate the size, loss and temperature drift. The closed-form design and the transmission-line model agree on EOSAT-1's patch within 1 %: 35.8 mm long, an edge resistance of 226–331 Ω matched by a probe 12–13 mm in from the edge, about 1 % of bandwidth and 76–79 % efficiency on RO4003C. The same numbers lead to two findings: E1's rectangle must become a 36.0 mm square to be dual-fed for circular polarisation, and no single thin patch covers both the 2025 MHz uplink and the 2200 MHz downlink, so EOSAT-1 needs a stacked patch or separate elements. A helix gives 10–15 dBi by length and is the natural deployable at UHF; a horn gives clean, efficient patterns and fits a 6U face only at X-band and above. Arrays add gain without depth, but spacing beyond $1/(1 + |\sin\theta_0|)$ wavelengths admits grating lobes, and scanning costs gain. For a payload-heavy successor, a 2 × 2 X-band array of 13.5 dBi would make the link bandwidth-limited at hundreds of megabits per second, and its cost to the spacecraft would be attitude scheduling, power and heat; the pointing accuracy it needs is already available.

---

## Problems

**10.1** Design a patch for 2200 MHz on FR-4 ($\varepsilon_r$ = 4.4, $\tan\delta$ = 0.02, $h$ = 1.6 mm) with the closed-form equations, and estimate its 2:1 bandwidth and radiation efficiency with the transmission-line model and the $Q$ budget. Compare with the RO4003C patch of Worked example 10.1 and state which you would fly.

**10.2** The square EOSAT-1 patch drifts by −30 ppm/K. Find the frequency shift between 20 °C and −40 °C and express it as a fraction of the patch's 22.8 MHz bandwidth. What else consumes that bandwidth?

**10.3** A single-feed, truncated-corner circularly polarised patch splits its two modes by about $f_0/Q$. For the square EOSAT-1 patch, find $Q$ from its bandwidth, the mode split and the two mode frequencies.

**10.4** How many turns does an axial-mode helix with $C = \lambda$ and $\alpha$ = 12.5° need for 10 dBi at 2.2 GHz by the classical relation, and how long is it? By how much would you discount the result in a first link budget, and why?

**10.5** Find the largest element spacing, in wavelengths, that keeps grating lobes out of visible space for a planar array scanned to 30° and to 60°.

**10.6** Find the scan loss contributed by the E2 element pattern at 45° and 60°. Why is the scan loss of the 0.5λ 4 × 4 array in Section 10.4.2 (1.03 dB at 45°) smaller than the element's?

**10.7** A successor needs 25 dBi at X-band from a 6U. Set up a trade between a deployable reflectarray on the back of a solar wing and a body-mounted patch array on the ±X face, using Figure 10.4 and Section 10.5, with criteria for gain, stowed volume, mechanism risk, pointing, thermal and verification. Which would you carry into Phase B?

**10.8** Size an optimum pyramidal horn for 20 dBi at 26 GHz with an aperture aspect ratio of 1.3, and state whether it fits on a ±Z face of EOSAT-1.

### Answers

10.1 $W$ = 41.5 mm, $L$ = 32.1 mm; 2:1 bandwidth 51.5 MHz; efficiency 0.36 (−4.5 dB). The wider bandwidth is mostly loss. Fly the RO4003C patch (0.76–0.79 efficiency).

10.2 +4.0 MHz, 17 % of the bandwidth. Manufacturing tolerance on $\varepsilon_r$ and etching, the probe's position tolerance, and the detuning by the ground plane and nearby structure also consume it.

10.3 $Q$ = 69; split 32.2 MHz; modes at 2206.5 MHz and 2238.7 MHz about the 2222.6 MHz centre.

10.4 3.0 turns, 90.6 mm. Discount by about 3–4 dB: CASTRO23's measured helix sits 3.6 dB below the beamwidth bound, and the relations are optimistic.

10.5 0.667λ at 30°; 0.536λ at 60°.

10.6 1.86 dB at 45°; 3.71 dB at 60°. The array's beam peak squints towards broadside (to 40.6°) where the element gain is higher, and the array factor's directivity normalisation partly compensates; the figure is read at the beam peak, which lies a few degrees short of 45°.

10.7 25 dBi at X-band needs about 0.06 m² at η = 0.55 (Figure 10.4): within a ±X face (26.3 dBi available) for a body-mounted array, so a reflectarray's mechanism is not needed for this gain. A body array then forces attitude scheduling for each contact; a reflectarray on a sun-tracking wing points wherever the wing points and needs its own pointing solution. Carry the body-mounted array into Phase B unless the face is needed for the payload or radiator.

10.8 51.9 × 39.9 mm aperture, flare lengths about 78 and 69 mm; it fits within the 100 × 226 mm face.

*[Source: `analysis/ch10_problems.py`, `analysis/ch10_helix.py`, `analysis/ch10_apertures.py`]*

## References

- [CASTRO23] Castro, A., Sadowski, D., Obukhov, D., Hiser, R., Mozaffar, N. & Hill, B., "Design and Build Process of a Small Satellite Deployable UHF Antenna", 37th Annual Small Satellite Conference, 2023.
- [CCSDS401] CCSDS, *Radio Frequency and Modulation Systems — Part 1: Earth Stations and Spacecraft*, CCSDS 401.0-B-32, Blue Book, Issue 32, October 2021.
- [CHANDRA22] Chandra, A., Pat, T. & Walker, C., "CATSAT: A 6U Inflatable Antenna Technology Demonstration Mission", 36th Annual Small Satellite Conference, 2022.
- [DESCANSO8] Imbriale, W. A. (ed.), *Spaceborne Antennas for Planetary Exploration*, JPL DESCANSO Series Vol. 8.
- [DEVARAJ19] Devaraj, K., Ligon, M., Blossom, E., Breu, J., Klofas, B., Colton, K. & Kingsbury, R., "Planet High Speed Radio: Crossing Gbps from a 3U CubeSat", 33rd AIAA/USU Conference on Small Satellites, Logan UT, 2019.
- [LEVEQUE19] Leveque, K., Carleton, L., King, J., Cuseo, Z. & Babb, R., "Unlocking the Next Generation of Nano-Satellite Missions with 320 Mbps Ka-Band Downlink: On-Orbit Results", 33rd AIAA/USU Conference on Small Satellites, 2019.
- [MAZINGUE22] Mazingue, G., Mangenot, L., Sharshavina, K., Romier, M. & Capet, N., "Full-Metal Reflectarray for Space Applications", 36th Annual Small Satellite Conference, 2022.
- [NASA_SOA9] NASA Small Spacecraft Technology Program / S3VI, *State-of-the-Art of Small Spacecraft Technology*, Chapter 9 "Communications" (web chapter dated 18 May 2026; PDF file "9-soa-comm-2025-final").
- [OPENEMS] Liebig, T., *openEMS documentation* (FDTD field solver; Python and Octave interfaces; patch and wire antenna tutorials), version 0.37.0.
- [SUDO23] Sudo, J. et al., "Ka-Band Multi-Gbps High Speed Downlink With Electrically Steerable Beam", 37th Annual Small Satellite Conference, 2023.
- [YUEN82] Yuen, J. H. (ed.), *Deep Space Telecommunications Systems Engineering*, JPL Publication 82-76 (NASA-CR-170137), Jet Propulsion Laboratory, July 1982.
