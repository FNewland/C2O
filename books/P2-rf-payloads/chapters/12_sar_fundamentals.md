# Chapter 12 — Synthetic Aperture Radar Fundamentals

> **Recommended background.** Chapter 2 (noise, kTB, matched filtering in outline) and Chapter 3 (gain, beamwidth and effective area of apertures). The SAR tutorial by Moreira and colleagues (*IEEE Geoscience and Remote Sensing Magazine*, 2013, open copy in the DLR repository) and NASA's *SAR Handbook* (open, NTRS) are the two companion texts. Chapter 13 applies this chapter's results to a SAR on a small-satellite bus.

Every payload in this book so far has listened. A synthetic aperture radar (SAR) transmits. It illuminates the ground with pulses of microwave energy and records the echoes, and from those echoes it forms an image whose resolution does not depend on range, on daylight or on cloud cover. A SAR at 513 km resolves the ground to a metre or two, through cloud, at night, at a resolution that an optical camera of the same mass could reach only in clear daylight. SAR has therefore become the second Earth-observation technology, after optical imaging, to move onto small satellites.

The physics is the same as for a weather radar, but a SAR adds two ideas that make fine resolution possible from orbit. In range, the radar transmits a long, frequency-swept pulse and compresses it on reception, so that resolution is set by bandwidth and is independent of pulse length. In azimuth, it records the phase of each echo as the satellite flies past a target and combines the echoes coherently, synthesising an antenna kilometres long from one a few metres long. This chapter derives both, writes the SAR radar equation and the noise-equivalent sigma zero (NESZ) that measures sensitivity, and works through the timing constraints that decide which pulse repetition frequencies (PRF) a SAR can use.

EOSAT-1 carries no radar. The worked examples place an ICEYE-class X-band radar, whose published parameters are open [EOP-ICEYE], in EOSAT-1's 513 km orbit, and check the method against the published geometry of Sentinel-1 [ESA-S1]. Whether such a radar could fly on the EOSAT-1 bus itself is the question of Chapter 13.

## Learning objectives

By the end of this chapter, you will be able to:

1. Derive range resolution from bandwidth and azimuth resolution from synthetic-aperture length, including the spaceborne correction.
2. Write the SAR radar equation for a distributed target and compute NESZ for a given power, antenna and geometry.
3. Select a PRF within the azimuth and range ambiguity limits and the transmit and nadir timing constraints, and compute the swath.
4. Explain the stripmap, ScanSAR, TOPS and spotlight modes, image formation by the range-Doppler algorithm, and interferometry and polarimetry in outline.

---

## 12.1 Radar basics: pulses, chirps and matched filtering

A monostatic radar transmits a pulse and measures the time $t$ until the echo returns. The slant range to the scatterer is $R = ct/2$. Two scatterers at ranges differing by $\Delta R$ produce echoes separated by $2\Delta R/c$; they can be resolved if their echoes do not overlap, which for a simple pulse of duration $\tau$ means $\Delta R > c\tau/2$. A 1 m resolution would need a 6.7 ns pulse, and a pulse that short carries little energy unless its peak power is enormous.

The solution is pulse compression. The radar transmits a long pulse whose frequency sweeps linearly over a bandwidth $B$ during its duration $\tau$, a **linear FM chirp**:

$$s(t) = \exp\left(j\pi K t^2\right), \qquad |t| \le \tau/2, \qquad K = B/\tau$$

On reception, the echo is correlated with a replica of the transmitted chirp, the **matched filter**. The output is a compressed pulse whose width is about $1/B$, independent of $\tau$, and whose peak signal-to-noise ratio is increased by the time-bandwidth product $\tau B$ relative to the uncompressed pulse. The matched filter maximises the output SNR for a known signal in white noise, which is why the same operation appears in AIS demodulation (Chapter 6), GNSS correlation (Chapters 10 and 11) and SAR processing.

---

Figure 12.1 sets out the geometry used in the rest of the chapter: the look and incidence angles and slant range across track, and the synthetic aperture along track.

![Figure 12.1](figures/out/fig_P2_12_1_sar_geometry.png)

**Figure 12.1** — SAR geometry. Left, cross-track: look angle $\theta_l$ at the satellite, incidence angle $\theta_i$ at the ground, slant range $R$ and swath. Right, along-track: a point target stays in the beam from position A to position B, a distance equal to the real-aperture footprint $L_{sa} = \lambda R/L$, which becomes the synthetic aperture.

## 12.2 Range resolution and pulse compression

The compressed pulse of an unweighted linear FM chirp with $\tau B \gg 1$ has the shape of a sinc function in time. Its −3 dB width is $0.886/B$, so the slant-range resolution is

$$\delta_r = 0.886\,\frac{c}{2B} \approx \frac{c}{2B}$$

The factor 0.886 is often dropped; SAR documents quote $c/2B$ as the nominal resolution and then state the weighting used. A 100 MHz chirp gives $c/2B$ = 1.50 m in slant range. Projected onto the ground at incidence angle $\theta_i$, the ground-range resolution is

$$\delta_g = \frac{c}{2B\sin\theta_i}$$

which is 3.00 m at 30°. ICEYE's published stripmap figures, 1.5 m in slant range with 100 MHz and 3.0 m in ground range [EOP-ICEYE], follow these relations.

Ground-range resolution degrades towards nadir, where $\sin\theta_i \to 0$, and a radar looking straight down cannot distinguish scatterers on either side of its track. SARs therefore look sideways, typically at incidence angles of 15–50°.

Sidelobes of the sinc response are 13.3 dB below the peak. A bright scatterer, such as a ship on a calm sea, produces sidelobes that can hide weaker scatterers nearby. Weighting the matched filter (a Hamming or Taylor window) lowers the sidelobes at the cost of broadening the main lobe by 10–30 %.

### 12.2.1 A simulated chirp

`analysis/ch12_point_target.py` generates a 100 MHz chirp of 27.2 µs duration (the pulse length found in Worked Example 12.1, a time-bandwidth product of 2717), sampled at 120 MHz, and compresses it with the matched filter. The −3 dB width of the compressed pulse, measured on a 16-times upsampled output, is 1.328 m in slant range, against the theoretical $0.886\,c/2B$ = 1.328 m, and the first sidelobe is at −13.29 dB. Figure 12.2 (left) shows the response.

---

## 12.3 Azimuth resolution and the synthetic aperture

### 12.3.1 The real-aperture limit

An antenna of length $L$ in the flight direction has an azimuth beamwidth of about $\lambda/L$. At range $R$ its footprint is $\lambda R/L$ long. For a 3.2 m antenna at X-band (λ = 31.07 mm at 9.65 GHz) and 585 km, that is 5.68 km: a real-aperture radar from orbit would resolve the ground only to kilometres along track.

### 12.3.2 The synthetic aperture

A point on the ground stays inside the beam while the satellite travels the length of the footprint, $L_{sa} = \lambda R/L$. During that time the range to the point changes, first decreasing then increasing, and the echo's phase $\phi = -4\pi R(t)/\lambda$ changes with it. For a straight-line pass at speed $v$ with closest range $R_0$,

$$R(t) = \sqrt{R_0^2 + v^2t^2} \approx R_0 + \frac{v^2t^2}{2R_0}$$

so the azimuth phase history is itself a linear FM chirp, with Doppler rate $2v^2/(\lambda R_0)$. Its Doppler bandwidth over the illumination time $T = L_{sa}/v$ is

$$B_D = \frac{2v^2}{\lambda R_0}\,\frac{\lambda R_0}{Lv} = \frac{2v}{L}$$

Compressing the azimuth chirp with its matched filter, as in range, gives a resolution in time of $1/B_D$, or in distance of $v/B_D$:

$$\delta_a = \frac{v}{B_D} = \frac{L}{2}$$

This is the central result of SAR. The azimuth resolution is half the antenna length, independent of range and wavelength. A smaller antenna gives finer resolution because its wider beam illuminates each point for longer and so synthesises a longer aperture.

### 12.3.3 The spaceborne correction

From orbit, the satellite and its beam footprint move at different speeds. The satellite moves at $v_s$; the footprint sweeps the ground at $v_g \approx v_s\,R_E\cos\gamma/(R_E + h)$, where $\gamma$ is the Earth central angle to the target (ignoring Earth rotation). The Doppler bandwidth is set by the satellite's motion, $B_D = 2v_s/L$, but the azimuth sample spacing on the ground by the footprint's, so

$$\delta_a = \frac{v_g}{B_D} = \frac{L}{2}\,\frac{v_g}{v_s}$$

For the X-band what-if at 513 km and 30° incidence, $v_s$ = 7616 m/s (from EOSAT-1's mean motion), $v_g$ = 7042 m/s and $\delta_a$ = 1.48 m, 7.5 % finer than the flat-Earth $L/2$ = 1.60 m. ICEYE quotes 2.5–3.0 m stripmap azimuth resolution [EOP-ICEYE], coarser than $L/2$; operational processors use only part of the Doppler bandwidth and weight it to suppress sidelobes and ambiguities, trading resolution for image quality.

### 12.3.4 A simulated synthetic aperture

The point-target script also builds the azimuth phase history of a point at 585.2 km for a straight-line pass at 7616 m/s, sampled at the PRF of 5520 Hz selected in Section 12.5, over a synthetic aperture of 5.68 km (4118 pulses), and compresses it with its matched filter. Because the straight-line model has $v_g = v_s$, the expected resolution is $0.886\,L/2$ = 1.418 m; the simulation gives 1.418 m, with first sidelobes at −13.29 dB. Figure 12.2 (right) shows the response.

![Figure 12.2](figures/out/fig_P2_12_2_point_target.png)

**Figure 12.2** — Point-target response of the what-if SAR. Left: range compression of a 100 MHz, 27.2 µs chirp (−3 dB width 1.33 m). Right: azimuth compression of a 5.68 km synthetic aperture at X-band for a 3.2 m antenna (−3 dB width 1.42 m). Both are unweighted, with −13.3 dB sidelobes. Computed by `analysis/ch12_point_target.py`.

*[Source: method after MOREIRA2013, Sections II–III]*

---

## 12.4 The SAR radar equation and NESZ

### 12.4.1 Derivation

For one pulse of peak power $P_t$, an antenna of gain $G$ used for both transmission and reception, wavelength $\lambda$ and slant range $R$, the power returned from a resolution cell of area $A$ on a surface of normalised radar cross-section $\sigma^0$ is given by the monostatic radar equation:

$$P_r = \frac{P_t\,G^2\,\lambda^2\,\sigma^0 A}{(4\pi)^3 R^4 L_s}$$

where $L_s$ collects system losses. The noise in the receiver bandwidth $B$ is $kT_0FB$, with $F$ the noise figure. The single-pulse SNR is the ratio of the two. Range compression multiplies it by the time-bandwidth product $\tau B$, and azimuth compression by the number of pulses $N_p = \mathrm{PRF}\times T_{ill}$ that illuminate the cell, where $T_{ill} = \lambda R/(Lv_g)$. Writing $P_t\tau\,\mathrm{PRF} = P_{avg}$, the average transmitted power:

$$\mathrm{SNR} = \frac{P_{avg}\,G^2\,\lambda^2\,\sigma^0\,(A\,T_{ill})}{(4\pi)^3 R^4\,k T_0 F L_s}$$

The cell area is $A = \delta_a\delta_g = (Lv_g/2v_s)\cdot c/(2B\sin\theta_i)$, so the product $A\,T_{ill} = \lambda R c/(4Bv_s\sin\theta_i)$ and the antenna length cancels:

$$\mathrm{SNR} = \frac{P_{avg}\,G^2\,\lambda^3\,\sigma^0\,c}{4\,(4\pi)^3 R^3\,k T_0 F L_s\,B\,v_s\sin\theta_i}$$

The **noise-equivalent sigma zero** is the value of $\sigma^0$ for which SNR = 1:

$$\mathrm{NESZ} = \frac{4\,(4\pi)^3 R^3\,k T_0 F L_s\,B\,v_s\sin\theta_i}{P_{avg}\,G^2\,\lambda^3\,c}$$

*[Source: derived here from the radar equation; the structure follows MOREIRA2013, Section II-C]*

Several dependences are worth reading off.

- NESZ depends on **average** power: a SAR can trade peak power against pulse length at constant duty.
- It grows as $R^3$, one power of range gentler than the single-pulse $R^4$, because the longer illumination at long range recovers one power of range.
- It improves as $G^2$, so a larger antenna area helps twice, through gain on transmit and on receive.
- It worsens with bandwidth: finer range resolution means smaller cells and less backscattered power per cell.
- It improves as $\lambda^3$ at fixed gain, but at fixed antenna area $G \propto 1/\lambda^2$, so NESZ scales as $\lambda$ at fixed area: shorter wavelengths do better for the same antenna.

Typical backscatter values span from below −20 dB for calm water and smooth tarmac to above 0 dB for urban areas and forests at X-band. An NESZ of about −20 dB lets a SAR image most land surfaces with good contrast; calm seas remain dark.

### 12.4.2 NESZ of the what-if radar

**Worked Example 12.1, part 1 — NESZ of an ICEYE-class radar at 513 km.**

*Inputs.* Frequency 9.65 GHz, antenna 3.2 × 0.4 m, peak power 4 kW, bandwidth 100 MHz [EOP-ICEYE]. Altitude 513.0 km (`orbit.yaml`); $v_s$ = 7616 m/s from the EOSAT-1 mean motion. Centre incidence 30° [ASSUMPTION, inside ICEYE's 10–30° stripmap range]. Transmit duty 15 %, aperture efficiency 0.7, noise figure 4 dB, system losses 3 dB, $T_0$ = 290 K [ASSUMPTIONS, recorded in `analysis/NUMBERS_ch12.md`].

*Method.* Gain $G = 4\pi\eta LW/\lambda^2$; slant range from spherical geometry; NESZ from the equation above, in `analysis/ch12_sar.py`.

*Result.* Gain 40.7 dBi; average power 600 W; slant range 585.2 km at 30° incidence (look angle 27.56°, ground distance 271 km). NESZ = −17.8 dB at 30°, improving to −22.0 dB at 15° and degrading to −16.6 dB at 35°. Halving the peak power at the same duty raises the NESZ by 3.01 dB.

*Checks.* (a) Second route: the script rebuilds the SNR from the single-pulse radar equation and the two compression gains, without the closed-form simplification, and obtains SNR = 1.000 at $\sigma^0$ = NESZ. (b) Benchmark: ICEYE publishes an NESZ better than −17 dB [EOP-ICEYE]; the −17.8 dB computed here with plausible assumptions sits at that value. The comparison checks the order of magnitude only, because ICEYE's duty, losses and noise figure are not published.

---

## 12.5 PRF, ambiguities and the timing diagram

### 12.5.1 Azimuth sampling

The radar samples the azimuth phase history once per pulse. To avoid aliasing the Doppler spectrum, the PRF must exceed the Doppler bandwidth, with some oversampling because the antenna pattern does not cut the spectrum off sharply:

$$\mathrm{PRF} \ge k_a B_D = k_a\,\frac{2v_s}{L}$$

For the what-if, $B_D$ = 4760 Hz. With $k_a$ = 1.15 [ASSUMPTION], PRF ≥ 5474 Hz. Energy from the antenna pattern's azimuth sidelobes that aliases into the processed band appears as **azimuth ambiguities**: ghost images displaced along track.

### 12.5.2 Range sampling

All echoes from one pulse must arrive before the next pulse's echoes begin, or they will be superimposed on the image as **range ambiguities**. The echo from a swath extending from slant range $R_n$ to $R_f$ lasts $2(R_f - R_n)/c$ plus one pulse length, so

$$\mathrm{PRF} \le \frac{1}{2(R_f - R_n)/c + 2\tau}$$

(the second $\tau$ allows for the transmit event inside the inter-pulse period). For a 30 km ground swath centred at 30° incidence, the nominal ICEYE stripmap swath [EOP-ICEYE], the slant ranges run from 577.8 to 592.8 km and the echo lasts 100.0 µs; with the 27.2 µs pulse of the selected PRF, PRF ≤ 6477 Hz. The usable PRF band is therefore 5474–6477 Hz before the timing constraints of the next subsection are applied.

### 12.5.3 The minimum antenna area

Combining the two constraints gives a classic condition on the antenna. Azimuth sampling needs $\mathrm{PRF} > 2v_s/L$; an unambiguous swath of the size illuminated by the elevation beam ($\lambda/W$) needs $\mathrm{PRF} < c/(2R(\lambda/W)\tan\theta_i)$. Both hold only if

$$L\,W > \frac{4\,v_s\,\lambda\,R\tan\theta_i}{c}$$

For the what-if the minimum is 1.07 m² against an antenna area of 1.28 m², a margin of 20 %. For Sentinel-1 (693 km, 5.405 GHz, 38° mid-swath) the minimum is 3.71 m² against an antenna of 12.3 × 0.821 m = 10.1 m² [ESA-S1]. The smaller margin of the small-satellite radar is the reason its swath is narrower than its elevation beam would allow and its PRF window is tight.

### 12.5.4 Transmit and nadir interference: the timing diagram

A monostatic radar cannot receive while it transmits, so an echo that would arrive during a transmit event is lost. The radar also receives a strong echo from directly below it, the **nadir return**, at a delay $2h/c$ after each pulse; if that return falls inside the echo window of the swath, it contaminates the image. Both constraints depend on PRF and range, and plotting them as forbidden regions in the PRF–incidence plane gives the **timing diagram**, or zebra diagram.

**Worked Example 12.1, part 2 — Timing diagram and PRF choice at 513 km.**

*Inputs.* As part 1; swath 30 km centred at 30° incidence; transmit duty 15 %; guard of 5 % of the inter-pulse period around each transmit event and 2.5 % around each nadir return [ASSUMPTION].

*Method.* For each PRF from 4 to 10 kHz in 5 Hz steps, test 60 slant ranges across the swath: reject the PRF if any echo arrives within a transmit window or a nadir-return window. `analysis/ch12_sar.py` also maps the forbidden regions over 10–50° incidence and 3–9 kHz for Figure 12.3.

*Result.* Between 4 and 10 kHz only two PRF windows keep the whole swath clear: 5245–5295 Hz and 5500–5545 Hz. The first lies below the azimuth floor of 5474 Hz. The design therefore uses the second window, centred at 5520 Hz, which gives an azimuth oversampling of 1.16 and a pulse length of 27.2 µs at 15 % duty. The elevation beam ($\lambda/W$ = 4.45°) would illuminate 52.5 km of ground from 27.5° to 32.5° incidence, but only the central 30 km, from 28.6° to 31.4°, fits between the forbidden zones at this PRF.

*Checks.* (a) Azimuth resolution from the Doppler bandwidth, $v_g/B_D$ = 1.48 m, equals $(L/2)(v_g/v_s)$, as it must. (b) The 52.5 km beam swath computed on a spherical Earth agrees with the flat approximation $R\theta_{el}/\cos\theta_i$ = 52.5 km within 0.1 %, as expected for so narrow a beam. (c) The selected PRF sits inside the 5474–6477 Hz band of Sections 12.5.1–12.5.2.

![Figure 12.3](figures/out/fig_P2_12_3_timing.png)

**Figure 12.3** — Timing diagram of the ICEYE-class what-if SAR at 513 km: incidence angles whose echoes arrive during transmission (blue) or coincide with the nadir return (orange), as a function of PRF, at 15 % duty. The dashed line is the azimuth floor (1.15 $B_D$ = 5474 Hz); the black bar is the 30 km swath at the selected 5520 Hz. Computed by `analysis/ch12_sar.py`.

The windows are narrow, about 45 Hz wide, and operations must allow for it. The PRF must be changed as the incidence angle changes, so a SAR carries a table of PRFs for its beams. And the orbit altitude, which varies between 503 and 530 km over an EOSAT-1 orbit (`orbit.yaml` comment), shifts the forbidden zones; a real radar updates its PRF or its receive-window timing around the orbit.

---

## 12.6 Modes: stripmap, ScanSAR, TOPS and spotlight

The stripmap geometry of Sections 12.2–12.5 points the beam at a fixed angle and images a continuous strip. Three other modes trade resolution against coverage by steering the beam.

**ScanSAR** switches the beam in elevation between several sub-swaths in bursts. Each sub-swath is illuminated for only part of the time, so its synthetic aperture is shorter and its azimuth resolution coarser by roughly the number of sub-swaths, but the total swath is several times wider. Sentinel-1's Extra Wide mode covers 410 km at 20 × 40 m.

**TOPS** (Terrain Observation with Progressive Scans) adds an azimuth sweep within each burst, from back to forward, so that every target is seen with the full antenna pattern. This removes the scalloping (periodic brightness modulation) of ScanSAR. Sentinel-1's Interferometric Wide mode uses TOPS with three sub-swaths to cover 250 km at 5 × 20 m, single look, over incidence angles of 29.1–46.0° [ESA-S1].

**Spotlight** steers the beam backwards in azimuth during the pass to keep a scene illuminated longer than the real beam would. The synthetic aperture is no longer limited to $\lambda R/L$; the resolution becomes $\delta_a \approx \lambda/(2\Delta\theta)$, where $\Delta\theta$ is the total angle over which the scene is observed. A 1° observation angle at X-band gives 0.89 m, finer than the 1.48 m stripmap limit of the what-if, at the cost of imaging a small, discontinuous scene. ICEYE's spotlight mode gives 1 m resolution over a nominal 5 km scene [EOP-ICEYE].

**Worked Example 12.2 — Sentinel-1 IW swath from its published geometry.**

*Inputs.* Orbit altitude 693 km; IW incidence angles 29.1° (near) to 46.0° (far); published swath 250 km [ESA-S1]. Spherical Earth, 6371.0 km.

*Method.* Convert each incidence angle to a look angle by $\sin\theta_l = R_E\sin\theta_i/(R_E + h)$, take the Earth central angle $\gamma = \theta_i - \theta_l$, and form the ground distance $R_E\Delta\gamma$.

*Result.* 274.3 km, 9.7 % more than the published 250 km. A flat-Earth calculation, $h(\tan\theta_f - \tan\theta_n)$, gives 331.9 km, which shows how much Earth curvature matters at these incidence angles.

*Sanity check.* The spherical result exceeds the published figure because the published swath is the processed product width; the incidence range quoted is that of the beams, which overlap at the sub-swath boundaries, and the ellipsoid radius at Sentinel-1's latitudes differs from the 6371 km sphere. A 10 % difference is the order expected from those effects; a factor-of-two error would point to a mistake in the geometry. The same method applied to Sentinel-1's Doppler bandwidth gives $2v/L$ = 1221 Hz for its 12.3 m antenna, consistent with its programmable PRF range of 1000–3000 Hz [ESA-S1].

---

## 12.7 Image formation in outline: the range-Doppler algorithm

A SAR's raw data are a two-dimensional array of complex echo samples: fast time (range) along each pulse, slow time (azimuth) from pulse to pulse. Forming an image is a two-dimensional matched filter, and the **range-Doppler algorithm** performs it in three steps.

1. **Range compression.** Each echo line is correlated with the transmitted chirp, by FFT, multiplication by the conjugate chirp spectrum and inverse FFT. Every scatterer is now compressed in range but still spread along azimuth on a curved trajectory.
2. **Range cell migration correction (RCMC).** As the satellite passes, the range to a target changes by $\sqrt{R_0^2 + (L_{sa}/2)^2} - R_0$ between the centre and the ends of the synthetic aperture. For the what-if this is 6.89 m, 4.6 slant-range resolution cells. The target's energy therefore migrates across several range bins and must be brought back into one before azimuth compression. In the range-Doppler domain (after an azimuth FFT) all targets at the same closest range follow the same migration curve, which is why the correction is done there.
3. **Azimuth compression.** Each range bin is correlated with the azimuth chirp for its range, whose Doppler rate $2v^2/(\lambda R_0)$ depends on $R_0$, and transformed back.

Other algorithms (chirp scaling, omega-k, back-projection) handle wider bandwidths, larger squint or irregular trajectories more accurately at higher cost. Back-projection, which computes every pixel by summing the echoes along its exact range history, is the reference against which the others are tested and is increasingly affordable on GPUs.

*[Source: MOREIRA2013, Section III; FLORES2019, Chapter 2]*

---

## 12.8 Interferometry and polarimetry in outline

### 12.8.1 Interferometry

A SAR image is complex. Its phase contains the two-way path to each resolution cell modulo the wavelength, plus a random contribution from the arrangement of scatterers within the cell. The random part is the same in two images acquired from nearly the same position, so their phase difference, the **interferogram**, depends only on geometry. Two applications follow.

- **Topography.** Two images taken from positions separated by a perpendicular baseline $B_\perp$ see each point from slightly different angles. The phase difference varies with terrain height, and one cycle of phase (a fringe) corresponds to the **height of ambiguity**, $h_a = \lambda R\sin\theta_i/(2B_\perp)$ for repeat-pass acquisitions. For the what-if at 585 km and 30°, a 200 m baseline gives 22.7 m per fringe.
- **Deformation.** Two images from the same position at different times measure any line-of-sight displacement of the ground. One fringe corresponds to a displacement of $\lambda/2$: 15.5 mm at 9.65 GHz and 27.7 mm at Sentinel-1's 5.405 GHz. Differential interferometry uses this to measure subsidence, volcanic inflation and earthquake deformation to millimetres.

Interferometry needs coherence between the images. Vegetation, snow and wind-blown water decorrelate quickly, especially at short wavelengths, which is one reason C- and L-band missions dominate deformation monitoring and X-band small satellites favour short revisit times.

### 12.8.2 Polarimetry

A radar can transmit and receive in horizontal (H) or vertical (V) linear polarisation. Single-polarisation radars, such as ICEYE (VV) [EOP-ICEYE], measure one channel. Dual-polarisation radars (VV+VH, as Sentinel-1) add the cross-polarised return, sensitive to volume scattering in vegetation. Fully polarimetric radars measure the four combinations with their relative phases and can decompose each pixel's scattering into surface, double-bounce and volume mechanisms, which helps classify crops, forests and sea ice. Each added channel costs data volume and, for full polarimetry, halves the effective PRF available per polarisation, which tightens the timing constraints of Section 12.5.

*[Source: MOREIRA2013, Sections IV–V; FLORES2019, Chapter 2]*

---

## 12.9 Data volume, in outline

A SAR produces raw data at a rate set by its sampling. Complex sampling at 1.2 times a 100 MHz bandwidth with 8-bit I and Q gives 1.92 Gbit/s while the receive window is open. If the window is open 20 % of the time, the average rate during imaging is 384 Mbit/s, which is 3000 times EOSAT-1's HIGH downlink rate of 128 kbit/s (`subsystems/ttc.yaml`). ICEYE downlinks at 140 Mbit/s in X-band [EOP-ICEYE]. Block-adaptive quantisation, on-board range compression and limited imaging time per orbit reduce the volume, and Chapter 13 works out whether any combination fits the EOSAT-1 bus.

---

## 12.10 Verification of a SAR, in outline

Table 12.1 sets each SAR performance parameter against the method that verifies it.

**Table 12.1** — SAR performance parameters and how they are verified (ECSS methods; NASA uses the same four).

| Parameter | Method | How |
|---|---|---|
| Range and azimuth resolution, PSLR, ISLR | Test (ground), demonstration (orbit) | Internal calibration loop with a delayed chirp replica on the ground; corner reflectors of known RCS in orbit |
| NESZ | Analysis, then in-orbit measurement | Radar equation with measured antenna gain, noise figure and losses; noise-only acquisitions over dark targets in orbit |
| Antenna pattern and pointing | Test, then in-orbit calibration | Near-field range measurement; transponders and rainforest (uniform γ⁰) scenes in orbit |
| Timing (PRF, receive window) | Analysis and test | Timing diagram (Figure 12.3) checked against the radar controller's tables in end-to-end tests |
| Radiometric calibration | In-orbit calibration | Corner reflectors and transponders of known RCS |
| Geolocation | In-orbit validation | Corner reflectors at surveyed positions |

The in-orbit items depend on calibration targets on the ground. Chapter 14 places them in the payload verification plan, and Chapter 13 adds the SAR-specific hazards (high voltage, multipactor, EMC) that a small-satellite SAR must also verify.

---

## Summary

A SAR resolves the ground in range by transmitting a chirp of bandwidth $B$ and compressing it, giving $c/2B$ in slant range (1.50 m at 100 MHz), and in azimuth by coherently combining echoes over a synthetic aperture $\lambda R/L$ long, giving $L/2$ on a flat Earth and $(L/2)(v_g/v_s)$ from orbit (1.48 m for a 3.2 m antenna at 513 km). Simulated point targets reproduce the unweighted resolutions, 1.328 m in range and 1.418 m in azimuth, to the millimetre, with −13.3 dB sidelobes. The SAR radar equation reduces to an NESZ proportional to $R^3B\,v_s\sin\theta_i/(P_{avg}G^2\lambda^3)$; an ICEYE-class radar at 513 km reaches −17.8 dB at 30° incidence with 600 W average power, matching the published "better than −17 dB". PRF must exceed the Doppler bandwidth (4760 Hz) and leave room for the swath echo; transmit and nadir timing then leave windows only about 45 Hz wide, and the design uses 5520 Hz for a 30 km swath. The minimum-antenna-area condition (1.07 m² against 1.28 m² for the what-if, 3.71 m² against 10.1 m² for Sentinel-1) explains why small SARs have narrow swaths and tight timing. The same geometry reproduces Sentinel-1's 250 km IW swath to within 10 %.

---

## Problems

**12.1** What chirp bandwidth gives 1 m slant-range resolution (nominal $c/2B$)? What ground-range resolution does it give at 30° incidence?
*Answer:* 149.9 MHz; 2.0 m.

**12.2** For the what-if radar (3.2 m antenna, 7616 m/s, 1.15 oversampling), give the lower PRF limit, and for a 30 km swath at 30° incidence (577.8–592.8 km slant range) with a 27.2 µs pulse, the upper limit from range ambiguity.
*Answer:* 5474 Hz; 6477 Hz.

**12.3** By how much does the NESZ change if the peak power is halved at constant pulse length and PRF? If instead the pulse length is doubled at half the peak power?
*Answer:* +3.01 dB; no change, because the average power is unchanged.

**12.4** Compare the azimuth resolution of the what-if radar in stripmap with spotlight observing a scene over 1° of azimuth angle at 9.65 GHz.
*Answer:* Stripmap 1.48 m; spotlight 0.89 m.

**12.5** A SAR samples 100 MHz complex at 1.2 times the bandwidth with 8-bit I and Q, with the receive window open 20 % of the time. Compute the rate during the window, the average rate, and the ratio to EOSAT-1's 128 kbit/s HIGH rate.
*Answer:* 1.92 Gbit/s; 384 Mbit/s; 3000.

**12.6** Compute the minimum antenna area for the what-if at 30° incidence and for Sentinel-1 at 38°. Which radar has more margin, and what does the margin buy?
*Answer:* 1.07 m² (antenna 1.28 m²) and 3.71 m² (antenna 10.1 m²). Sentinel-1 has far more margin, which it spends on wide swaths and low ambiguity levels.

**12.7** Compute the range cell migration over the synthetic aperture of the what-if (λ = 31.07 mm, $R_0$ = 585.2 km, $L$ = 3.2 m) and express it in slant-range resolution cells at 100 MHz.
*Answer:* 6.89 m; 4.6 cells.

**12.8** A repeat-pass X-band interferometric pair at 585 km and 30° incidence has a perpendicular baseline of 200 m. What is the height of ambiguity? What line-of-sight displacement does one fringe represent?
*Answer:* 22.7 m; 15.5 mm.

---

## Further reading

- A. Moreira et al., "A Tutorial on Synthetic Aperture Radar", *IEEE Geosci. Remote Sens. Mag.*, 2013 (open copy, DLR elib).
- A. I. Flores-Anderson et al. (eds.), *The SAR Handbook*, NASA SERVIR, 2019 (NTRS 20190002563).
- ESA SentiWiki, Sentinel-1 mission pages.
