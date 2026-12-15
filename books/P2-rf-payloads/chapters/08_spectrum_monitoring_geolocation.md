# Chapter 8 — Spectrum Monitoring and RF Geolocation

> **Recommended background.** Chapter 2 (noise, Doppler and the emitter-to-satellite budget), Chapter 5 (sampling, FFTs and surveys with an SDR) and Chapter 6 (the AIS record with its time and Doppler tags). The ITU *Handbook on Spectrum Monitoring* [ITU-SMH2011] describes terrestrial monitoring practice, and Barnes's AFIT thesis [BARNES2017] analyses geolocation from small-satellite clusters. S5, *Orbit Determination, Control and Propulsion*, supplies the orbit knowledge on which every geolocation result rests; O3, *Space Situational Awareness Analysis*, uses RF geolocation as an input.

A receiver in orbit hears every transmitter in its footprint. A spectrum-monitoring payload turns that into a map: which frequencies are in use, where, how strongly and when. Regulators use such maps to find interference that disrupts licensed services; satellite operators use them to locate a source jamming their uplink; maritime authorities use them to find ships whose AIS reports a position different from where the ship is. The two technical problems are detection (is a signal present in this band, at this time?) and geolocation (where is it?). Both are solved with the receiver hardware of Chapters 4 and 5; what differs is the processing and the geometry.

This chapter covers energy detection and surveys, the three geolocation measurements (angle, time difference and frequency difference of arrival), the Cramér–Rao bound that limits them, single-satellite Doppler positioning on an EOSAT-1 pass, and a two-satellite cluster. It ends with the legal and ethical limits on monitoring from space.

## Learning objectives

By the end of this chapter you will be able to:

1. Design an energy detector and a spectrum survey (resolution bandwidth, dwell, false-alarm rate, revisit) for a small satellite, and state the limit that noise uncertainty places on it.
2. Derive the AOA, TDOA and FDOA measurement equations and their Cramér–Rao bounds.
3. Compute geolocation error ellipses for single-satellite Doppler positioning and for a two-satellite cluster, and check them by Monte Carlo.
4. State the regulatory and ethical limits of RF monitoring from space.

---

## 8.1 Why monitor spectrum from orbit

Terrestrial monitoring stations measure frequency, field strength, occupancy and direction, and locate emitters by direction finding from several stations [ITU-SMH2011]. Their reach is a few tens of kilometres at VHF and UHF, and they cover populated areas well and the oceans, the Arctic and sparsely populated land not at all. A satellite covers all of these on every orbit, at the cost of a weaker signal, a moving platform and an observation lasting minutes.

Three classes of user drive small-satellite monitoring payloads. Spectrum regulators and operators need to find interference: a terrestrial transmitter radiating into a satellite uplink band, or a radar leaking into a passive band (Chapter 9). Maritime and security users need to locate emitters that do not report their position honestly or at all: a ship whose AIS is off or spoofed, a vessel fishing illegally, a distress beacon. Space situational awareness users characterise the RF behaviour of other satellites. Each needs detection and geolocation, with accuracies from tens of kilometres (which country, which sea area) to hundreds of metres (which ship).

---

## 8.2 Detection: energy detectors, CFAR and the ROC

### 8.2.1 The energy detector

A detector that knows nothing about the signal's waveform measures the energy in a band and compares it with a threshold. Let $x_n$, $n = 1 \dots M$, be complex baseband samples of bandwidth $B$ over a dwell $T$, with $M = BT$. Under the noise-only hypothesis $H_0$ the samples are complex Gaussian with variance $\sigma^2$; under $H_1$ a signal of power $S$ is added. The test statistic

$$\Lambda = \frac{2}{\sigma^2}\sum_{n=1}^{M} |x_n|^2$$

follows a central chi-square distribution with $2M$ degrees of freedom under $H_0$, and a non-central chi-square with $2M$ degrees of freedom and non-centrality $2M\gamma$ under $H_1$, where $\gamma = S/\sigma^2$ is the signal-to-noise ratio in the band. The threshold $\eta$ for a false-alarm probability $P_{fa}$ is the upper $P_{fa}$ quantile of $\chi^2_{2M}$, and the detection probability is the tail of the non-central distribution beyond it. For large $M$ both distributions are close to Gaussian, which gives the approximation

$$\gamma_{min} \approx \frac{Q^{-1}(P_{fa}) - Q^{-1}(P_d)}{\sqrt{M}}$$

The required SNR falls as $1/\sqrt{M}$: quadrupling the dwell halves the SNR needed, a 1.5 dB gain per doubling. A matched filter's required SNR falls as $1/M$, 3 dB per doubling; the energy detector gets half of that gain because it does not use the waveform.

### 8.2.2 The receiver operating characteristic

Figure 8.1 shows the receiver operating characteristic (ROC), detection probability against false-alarm probability, for a 25 kHz band and two dwells: one AIS burst (26.7 ms, $M$ = 666) and 100 ms ($M$ = 2500). Table 8.1 gives the minimum SNR for $P_d$ = 0.9 at $P_{fa}$ = 10⁻⁶ from the exact chi-square distributions and from the Gaussian approximation.

**Table 8.1** — Minimum detectable SNR in 25 kHz for $P_d$ = 0.9, $P_{fa}$ = 10⁻⁶ (script `ch08_geoloc.py`, section A).

| Dwell | $M = BT$ | Exact (dB) | Gaussian approximation (dB) |
|---|---|---|---|
| 26.7 ms (one AIS slot) | 666 | −5.9 | −6.3 |
| 100 ms | 2500 | −9.0 | −9.2 |
| 10 s | 250 000 | −19.2 | −19.2 |

The approximation improves with $M$, as it should, and agrees with the exact result to 0.02 dB at 10 s. At 100 ms with $P_{fa}$ = 10⁻³ a signal at −10 dB is detected with probability 0.956.

![Figure 8.1](figures/out/fig_P2_8_1_roc.png)

**Figure 8.1** — ROC of the energy detector in a 25 kHz band, for one AIS slot (solid) and a 100 ms dwell (dashed) at in-band SNRs of −12, −9 and −6 dB.
*[Source: script `figures/scripts/fig_P2_8_1_roc.py`, exact chi-square statistics.]*

### 8.2.3 Noise uncertainty and the SNR wall

The detector assumes that $\sigma^2$ is known. In orbit it is not: the antenna temperature varies with what the antenna sees (Chapter 2: 290 K over the Earth, less over the limb), the receiver gain drifts with temperature, and interference raises the floor in some places. If the noise power is known only to within a factor $\rho$ (in decibels, $\pm\rho_{dB}$), a signal cannot be told from a noise floor that is higher than assumed unless

$$\gamma > \rho - \frac{1}{\rho}$$

however long the dwell. For a noise uncertainty of ±0.5 dB this wall is at −6.4 dB. The 10 s row of Table 8.1 is therefore unreachable with a fixed threshold: beyond a dwell of about one AIS slot, longer integration buys nothing unless the noise floor is measured as accurately as the signal.

### 8.2.4 CFAR

A constant-false-alarm-rate (CFAR) detector estimates the noise floor from the data around the cell under test, in neighbouring frequency bins or neighbouring time intervals, and sets the threshold as a multiple of that estimate. If $K$ reference cells are averaged, the estimate's own uncertainty is about $1/\sqrt{K}$ in relative terms, which costs a small CFAR loss but removes the bias that creates the SNR wall. In a spectrum survey with FFT bins, the bins on either side of a narrowband signal provide the reference. The payload's calibration mode (E7: CALIBRATE, internal noise source on) gives an absolute reference that the CFAR can be checked against (Chapter 14).

#### Worked Example 8.1 — Detecting an AIS burst at the edge of coverage

*Inputs.* AIS budget H1: C/N at the horizon 19.3 dB in 25 kHz with a 0 dBi antenna; one burst of 26.7 ms; $P_{fa}$ = 10⁻⁶; noise uncertainty ±0.5 dB.

*Method.* Table 8.1 and §8.2.3.

*Result.* A Class A AIS burst at the horizon exceeds the single-burst detection threshold (−5.9 dB) by 25.2 dB and the SNR wall (−6.4 dB) by 25.7 dB. A transmitter 25 dB weaker than a Class A ship at full power, such as a 40 mW device with the same antenna, is still detectable in one burst at the horizon.

*Sanity check.* Limiting case: at $M$ = 1 the energy detector reduces to a single-sample threshold test, which needs +13.2 dB for the same $P_d$ and $P_{fa}$. Integrating one burst ($M$ = 666) lowers the requirement by 19.1 dB, more than the asymptotic $10\log_{10}\sqrt{666}$ = 14.1 dB, because at small $M$ the chi-square tail at $P_{fa}$ = 10⁻⁶ lies much farther out than the Gaussian approximation assumes.

*Interpretation.* For signals of the AIS class, detection is not the limit of a monitoring payload on EOSAT-1; geolocation is.

---

## 8.3 Spectrum surveys: RBW, dwell and revisit

A survey steps the receiver across a band in tunings of the SDR's instantaneous bandwidth, computes an FFT at each, and records power per bin. Three parameters fix its performance. The resolution bandwidth (RBW) sets the noise per bin, $kTB_{RBW}$, and therefore the weakest narrowband signal visible: at 344.7 K and 1 kHz RBW the noise per bin is −143.2 dBm. The dwell per tuning sets how many FFTs are averaged and how short a burst is caught. The revisit time, the time to return to a given frequency, is the number of tunings times the dwell plus the retune and settling time.

#### Worked Example 8.2 — Survey of a 100 MHz band with a 56 MHz SDR

*Inputs.* Band 100 MHz; AD9361 channel bandwidth up to 56 MHz [AD9361], of which 80 % is usable after filter roll-off [ASSUMPTION]; RBW 1 kHz; dwell 100 ms per tuning [design choice]; retune and settle 5 ms [ASSUMPTION]; ground speed of the sub-satellite point about 7 km/s.

*Method.* Number of tunings = ⌈100 / (0.8 × 56)⌉; revisit = tunings × (dwell + settle).

*Result.* Three tunings, a revisit of 0.315 s, during which the sub-satellite point moves 2.2 km. An FFT of 65 536 points at 61.44 MS/s gives a bin width of 937.5 Hz, close to the 1 kHz RBW, and 100 FFTs are averaged per dwell.

*Sanity check.* The revisit is short compared with the 9.4 min a ground point stays in view (Chapter 6), so a continuous emitter is measured more than 1700 times per pass; a bursty emitter that transmits 26.7 ms every few seconds is caught with probability of roughly the dwell fraction per tuning, one in three.

The survey's data volume is the next constraint: 65 536 bins of 2 bytes every 105 ms is 1.25 MB/s, far beyond the EOSAT-1 downlink (Chapter 5). A survey payload therefore reports detections (frequency, power, bandwidth, time and position) instead of spectra, and downlinks raw spectra only for selected bands and times.

---

## 8.4 Geolocation measurements

### 8.4.1 Angle of arrival with interferometers

Two antennas a distance $d$ apart receive a plane wave arriving at angle $\theta$ from the normal to the baseline with a phase difference

$$\Delta\phi = \frac{2\pi d}{\lambda}\sin\theta$$

Differentiating, a phase error $\sigma_\phi$ becomes an angle error

$$\sigma_\theta = \frac{\lambda\,\sigma_\phi}{2\pi d\cos\theta}$$

The phase difference is unambiguous only if $d \leq \lambda/2$, 0.93 m at 162 MHz. On a 6U at VHF the baseline is a fraction of a wavelength: with $d$ = 0.3 m and a 5° phase error, $\sigma_\theta$ = 4.9°, which projects to 44 km on the ground at nadir from 513 km. At 1.6 GHz with $d$ = 0.2 m the same phase error gives 0.75° and 6.7 km. Barnes's AOA scenarios assume angular errors of 0.05° [BARNES2017], 0.45 km at nadir from 513 km, which needs either long baselines or high frequencies. AOA from a single small satellite is a coarse tool at VHF and a useful one at L-band and above.

### 8.4.2 TDOA and the hyperbola

Two receivers at positions $\mathbf{r}_1$ and $\mathbf{r}_2$ record the arrival time of the same signal from an emitter at $\mathbf{e}$. The difference

$$\tau_{12} = \frac{|\mathbf{r}_1 - \mathbf{e}| - |\mathbf{r}_2 - \mathbf{e}|}{c}$$

is independent of the unknown transmit time, and the set of emitter positions with a given $\tau_{12}$ is one sheet of a hyperboloid with the receivers as foci, which intersects the Earth's surface in a curve. A timing error $\sigma_t$ becomes a range-difference error $c\sigma_t$: 15.0 m for the 50 ns of Barnes's scenarios [BARNES2017]. The position error depends on how fast $\tau_{12}$ changes across the ground, the gradient of the measurement. Directly under the midpoint of two satellites 100 km apart at 513 km, moving 1 km along the baseline changes the range difference by about 199 m and the TDOA by 663 ns, so a TDOA accuracy of 663 ns resolves 1 km there and 50 ns resolves 75 m. Away from the baseline direction the gradient falls, and the hyperbolae spread (Figure 8.2).

TDOA needs both receivers to sample the same signal with a common time reference. Each satellite's GNSS receiver provides time to tens of nanoseconds; the satellites must also record or exchange the signal itself, either as IQ snippets downlinked to a common processor or over an inter-satellite link. For bursty signals such as AIS, a snippet of each burst per satellite suffices.

The signal itself limits how well an arrival time can be measured. The Cramér–Rao bound for the delay of a known waveform is

$$\sigma_t = \frac{1}{2\pi\beta\sqrt{2E/N_0}}$$

where $\beta$ is the RMS bandwidth of the signal and $E/N_0$ the ratio of its energy to the noise density. GMSK with BT = 0.4 at 9600 bit/s has an RMS bandwidth of 1.91 kHz (computed from the simulated spectrum of Chapter 6). One AIS burst received at the horizon C/N of 19.3 dB in 25 kHz carries $E/N_0$ = 5.1 × 10⁴ over its 24.2 ms, so a single receiver times it to 0.26 µs and the difference between two receivers is known to 0.37 µs, 7.3 times the 50 ns that Barnes assumes. A narrowband signal such as AIS supports TDOA at the level of a few hundred nanoseconds per burst; the 50 ns class needs wider signals or the averaging of many bursts.

### 8.4.3 FDOA and the isodop

The two receivers also see different Doppler shifts, because their velocities relative to the emitter differ. The frequency difference of arrival,

$$f_{12} = -\frac{f_0}{c}\left(\dot{r}_1 - \dot{r}_2\right), \qquad \dot{r}_i = \frac{(\mathbf{r}_i - \mathbf{e})\cdot\mathbf{v}_i}{|\mathbf{r}_i - \mathbf{e}|}$$

is independent of the emitter's transmit frequency to first order, and its contours on the ground (isodops) cross the TDOA hyperbolae, so one TDOA and one FDOA measurement locate an emitter on the Earth's surface. FDOA scales with the carrier frequency $f_0$: at 162 MHz the range-rate difference corresponding to 100 Hz is 185 m/s, a large fraction of the range-rate differences that two satellites 100 km apart produce. FDOA is therefore weak at VHF and strong at microwave frequencies.

![Figure 8.2](figures/out/fig_P2_8_2_tdoa_fdoa.png)

**Figure 8.2** — TDOA hyperbolae (solid, microseconds) and FDOA isodops at 161.975 MHz (dashed, hertz) on the ground for EOSAT-1 and a twin 100 km behind it, at the midpoint of the pass of Worked Example 8.3. The emitter of Worked Example 8.5 is marked.
*[Source: script `figures/scripts/fig_P2_8_2_tdoa_fdoa.py`, geometry of `analysis/ch08_geoloc.py`, SGP4 from `orbit.yaml`.]*

---

## 8.5 Error bounds and geometry

### 8.5.1 The Cramér–Rao bound

Write the measurements as $\mathbf{y} = \mathbf{h}(\mathbf{x}) + \mathbf{n}$, with $\mathbf{x}$ the unknowns (emitter latitude and longitude, and any nuisance parameters such as an unknown transmit frequency), $\mathbf{h}$ the measurement model and $\mathbf{n}$ Gaussian noise of covariance $\mathbf{R}$. The Fisher information matrix is

$$\mathbf{F} = \mathbf{J}^T \mathbf{R}^{-1} \mathbf{J}, \qquad \mathbf{J} = \frac{\partial \mathbf{h}}{\partial \mathbf{x}}$$

and the covariance of any unbiased estimator is bounded below by $\mathbf{F}^{-1}$, the Cramér–Rao lower bound (CRLB). Its square roots on the diagonal are the smallest achievable standard deviations of each unknown, and its eigenvalues and eigenvectors give the axes of the error ellipse. A maximum-likelihood estimator, which for Gaussian noise is nonlinear least squares, reaches the bound when the noise is small enough that the measurement model is close to linear over the error region.

### 8.5.2 Geometry and dilution of precision

The CRLB separates measurement quality ($\mathbf{R}$) from geometry ($\mathbf{J}$). With equal, independent errors $\sigma$, $\mathbf{F}^{-1} = \sigma^2 (\mathbf{J}^T\mathbf{J})^{-1}$, and the factor $\sqrt{\mathrm{tr}(\mathbf{J}^T\mathbf{J})^{-1}}$, the geometric dilution of precision (GDOP), converts measurement error into position error. GDOP is large when the measurement contours are nearly parallel at the emitter, so that a small measurement error moves the solution a long way along them. Figure 8.2 shows that near the emitter of Worked Example 8.5, the isodops and hyperbolae cross at a shallow angle, which foreshadows that example's result.

---

## 8.6 Single satellite: Doppler-curve positioning

A single satellite passing a fixed emitter of unknown position and unknown carrier frequency $f_0$ measures a Doppler curve: the received frequency falls from $f_0(1 + \dot{r}_{max}/c)$ at acquisition through $f_0$ at closest approach to $f_0(1 - \dot{r}_{max}/c)$ at loss of signal. The time of the zero crossing gives the along-track position of the emitter; the slope at the zero crossing, steepest for an overhead pass and gentler for a distant one, gives the cross-track distance. This is the principle of the Argos and Cospas-Sarsat Doppler systems. Its weaknesses are an ambiguity, since an emitter at the mirror point on the other side of the ground track gives almost the same curve, and a sensitivity to the stability of the emitter's oscillator during the pass.

#### Worked Example 8.3 — Doppler positioning of a VHF emitter from one EOSAT-1 pass

*Inputs.* EOSAT-1 TLE (`orbit.yaml`), propagated with SGP4 and rotated to Earth-fixed coordinates with Earth rotation included; emitter on the sea surface at 45° N, 56° W, south of Newfoundland [choice], transmitting a continuous carrier near 161.975 MHz with unknown exact frequency; the first pass with maximum elevation between 30° and 60° (39.7°, 527 s above 5°); frequency measurements every 2 s, 264 in all, with independent Gaussian errors of 10 Hz [ASSUMPTION: per-measurement frequency error of a burst-by-burst estimator, including the satellite oscillator's short-term noise].

*Method.* The measurement model is $f_k = f_0 (1 - \dot{r}_k/c)$ with $\dot{r}_k$ from the Earth-fixed position and velocity of the satellite and the emitter's position. The unknowns are latitude, longitude and $f_0$. The CRLB is computed from the numerical Jacobian at the true position. A Gauss–Newton least-squares solver is run 300 times on noisy measurements (seeded random numbers), starting 0.3° and 200 Hz from the truth, and the scatter of the solutions is compared with the CRLB. The mirror ambiguity is tested by reflecting the emitter through the orbit plane at closest approach and solving from there.

*Result.* The Doppler span over the pass is 7.35 kHz and the largest Doppler rate 39.4 Hz/s. The CRLB error ellipse has semi-axes of 0.54 km and 0.35 km (1σ), with standard deviations of 0.36 km north and 0.54 km east, and 0.93 Hz in $f_0$. The Monte Carlo gives 0.40 km north, 0.54 km east and 1.00 Hz, with a median radial error of 0.57 km (Figure 8.3). The mirror solution lies at 42.79° N, 69.22° W, 531 km on the other side of the track, and fits noise-free data with an RMS residual of 10.9 Hz. With 264 measurements at 10 Hz that residual raises the chi-square of the fit by 312, so the true and mirror solutions are separated decisively by Earth rotation, which breaks the symmetry of the two sides.

![Figure 8.3](figures/out/fig_P2_8_3_crlb.png)

**Figure 8.3** — Single-pass Doppler positioning of a fixed VHF emitter from EOSAT-1: 300 Monte Carlo solutions and the CRLB 1σ and 3σ ellipses.
*[Source: script `figures/scripts/fig_P2_8_3_crlb.py`, data `analysis/ch08_geoloc.py`.]*

*Sanity checks.* (a) Second method: the Monte Carlo RMS agrees with the CRLB to within 0.01 % east and 11 % north; the excess north is the nonlinearity of the model at a 0.4 km error and the scatter of 300 trials. (b) Scaling: the CRLB is linear in $\sigma_f$, so 1 Hz measurements give a 54 m major axis. (c) Doppler span: the largest range rate at 39.7° maximum elevation is below the 7.05 km/s horizon-pass maximum of H3, and the measured span (7.35 kHz) is below twice the 3.81 kHz maximum, as it must be.

*Interpretation.* With 10 Hz measurements a single pass locates a continuous VHF emitter to about half a kilometre. The limiting assumption is oscillator stability. An unmodelled linear drift of 0.01 ppm (1.6 Hz) over the pass shifts the solution by 0.30 km, comparable with the noise-driven error, so the method needs an emitter oscillator stable to about 10⁻⁸ over ten minutes, or a drift term in the model at a cost in precision. A ship's AIS transmitter is not designed to that stability; a distress beacon is.

### 8.6.1 Checking AIS positions with burst Doppler

The same method applies to a ship that reports its own position by AIS. Each decoded burst carries a Doppler estimate in its record (E5), so a pass yields a Doppler curve sampled at the ship's reporting times, and the payload's ground segment can test whether the reported position is consistent with it. A ship whose AIS claims a position several kilometres from where its Doppler places it is either faulty or spoofing.

#### Worked Example 8.4 — Consistency check of a reported AIS position

*Inputs.* The pass geometry and 10 Hz per-burst frequency error of Worked Example 8.3; one burst every 7 s on the two channels combined (the M.2084 mean interval, Chapter 6); single-message success 0.688 for the Canadian Arctic scenario and 0.026 for the North Atlantic scenario (Chapter 6, Table 6.1); a spoofed report offset by 10 km [illustration].

*Method.* CRLB of Worked Example 8.3 restricted to the burst times, all bursts and a random subset kept with the Arctic success probability (seeded).

*Result.* With every burst decoded (66 over the pass) the ellipse is 1.08 km by 0.70 km. With the Arctic success rate, 44 bursts survive and the ellipse grows to 1.34 km by 0.84 km; a 10 km offset between the reported and the Doppler position is then 7.5 times the major axis, a clear detection. In the North Atlantic scenario only 1.7 bursts per pass are expected to survive, fewer than the three unknowns, so the check is impossible from one pass there.

*Sanity check.* The CRLB scales as the inverse square root of the number of measurements: from 264 measurements (0.54 km) to 66 (1.08 km) is a factor of 2.0, equal to $\sqrt{264/66}$.

*Interpretation.* Doppler checking of AIS positions works where traffic is light, which is where an independent check is most needed: the Arctic and remote oceans, where no coastal station or radar can confirm a ship's report. In busy areas the collision limit of Chapter 6 removes the measurements, and the long-range channels (P2-DR-08) or a second satellite are needed.

---

## 8.7 Clusters and formation flying

A second satellite adds TDOA and FDOA, which locate an emitter from a single burst instead of a whole pass. Barnes analysed clusters of one to four CubeSats and found sub-kilometre accuracy achievable with AOA, TDOA and FDOA errors below 0.05°, 50 ns and 100 Hz in his scenarios [BARNES2017]. Worked Example 8.5 applies the same error levels to EOSAT-1 and a twin.

#### Worked Example 8.5 — What-if: EOSAT-1 and a trailing twin, TDOA and FDOA

*Inputs.* EOSAT-1 at the midpoint of the pass of Worked Example 8.3; a twin on the same orbit 100 km behind, 13.0 s later [what-if, not an extension]; emitter 300 km cross-track (east) of the cluster's sub-satellite point, at 44.06° N, 58.86° W; carrier 161.975 MHz; errors $\sigma_t$ = 50 ns and $\sigma_f$ = 100 Hz [BARNES2017 levels].

*Method.* CRLB for one snapshot (one TDOA and one FDOA measurement), and for 60 snapshots at 2 s spacing over 120 s while both satellites see the emitter; Monte Carlo of the single-snapshot solution at $\sigma_f$ = 1 Hz, where the problem is well enough conditioned for Gauss–Newton to converge from the truth.

*Result.* Table 8.2.

**Table 8.2** — Error ellipse semi-axes for a two-satellite cluster (script `ch08_geoloc.py`, section D).

| Case | Major axis (km) | Minor axis (km) |
|---|---|---|
| One snapshot, 50 ns, 100 Hz at 162 MHz | 164 | 0.088 |
| One snapshot, 50 ns, 100 Hz at 1 GHz | 26.6 | 0.088 |
| One snapshot, 50 ns, 1 Hz at 162 MHz | 1.64 | 0.088 |
| 60 snapshots over 120 s, 50 ns, 100 Hz at 162 MHz | 0.073 | 0.014 |
| 60 snapshots, TDOA only | 0.073 | 0.014 |

*Sanity checks.* (a) The Monte Carlo RSS error of the single snapshot at 1 Hz, 1.644 km, agrees with the CRLB's 1.643 km. (b) The minor axis (88 m) equals the 15 m range-difference error divided by the TDOA gradient at that position, independent of the FDOA error, as the table shows. (c) Moving from 162 MHz to 1 GHz shrinks the FDOA-limited axis by the frequency ratio, 6.2 times (164 to 26.6 km), as the FDOA equation predicts.

*Interpretation.* At VHF, one snapshot from two satellites 100 km apart fixes the emitter's along-track position to 88 m and leaves its cross-track position almost undetermined, because 100 Hz of FDOA error is too large at 162 MHz. The geometry over a pass fixes it: as the cluster moves, the TDOA hyperbolae rotate, and 60 TDOA measurements over two minutes locate a continuous emitter to 73 m by 14 m without any FDOA at all. This reproduces the character of Barnes's result, sub-kilometre accuracy at his error levels, through the time diversity of the geometry instead of the FDOA term. For AIS bursts the per-burst TDOA precision of §8.4.2 is 0.37 µs, which scales every TDOA-limited axis in Table 8.2 up by a factor of 7.3 unless many bursts are combined. For a bursty emitter that transmits a few times, the cross-track error lies between the single-snapshot and multi-snapshot values, and the Doppler curve of Worked Example 8.3, measured by both satellites, supplies the missing direction.

---

## 8.8 Law, ethics and data handling

The Radio Regulations require administrations to prevent the unauthorised interception of radiocommunications not intended for the general use of the public and to prohibit the divulging of their contents [ITU-RR2024]. A spectrum monitor measures the presence, frequency, power, bandwidth and location of emissions; it need not, and in most cases may not, demodulate or record the content of communications that are not addressed to the public. AIS and ADS-B are broadcast for safety and intended to be received by all; the content of private radio links is not. National law decides what may be done with either, and Chapter 1 §1.4.3 sets out the Canadian provisions and what remains to be confirmed. A monitoring payload's design should reflect this: detections and geolocations are kept, content is discarded on board, and IQ snippets kept for geolocation are short, time-limited and handled under the operator's licence conditions.

Three further limits apply. Geolocation of emitters can reveal the location of individuals or private vessels; the data policy of the mission decides who may receive it (Chapter 15, and L1, *Space Law, Licensing and Export*). A satellite whose purpose includes sensing the Earth's surface may fall under national remote-sensing legislation; in Canada the Remote Sensing Space Systems Act defines a remote sensing satellite in terms of sensing the surface of the Earth with electromagnetic waves [RSSSA], and whether a passive RF monitor falls under that definition is a question for L1 and the licensing authority. Finally, the export of geolocation algorithms and SDR hardware may be controlled (L1).

---

## 8.9 Verifying a monitoring and geolocation payload

Detection is verified on the bench by injecting signals at stepped SNR into the receiver with a calibrated noise floor and measuring detection and false-alarm rates against the ROC of Figure 8.1; a noise-only run of known duration measures $P_{fa}$ directly. The CFAR is tested by stepping the noise floor (the CALIBRATE mode of E7 provides the step in orbit) and checking that the false-alarm rate stays constant. Geolocation is verified first by analysis, with the CRLB as the target and Monte Carlo as the check, and then in orbit against emitters at known positions: a calibration transmitter at a ground station, or ships whose AIS positions are trusted. The geolocation error measured on such references, compared with the CRLB for the same pass, is the in-orbit acceptance figure. The orbit knowledge enters every result: an along-track ephemeris error of 100 m maps almost directly into the along-track position of the emitter, so S5's orbit-determination accuracy is a requirement on the geolocation payload.

---

## Summary

An energy detector in 25 kHz detects an AIS-class burst at −5.9 dB SNR in one slot, and longer dwells help only until noise uncertainty sets a wall (−6.4 dB for ±0.5 dB), which a CFAR removes by measuring the floor. A 100 MHz survey with a 56 MHz SDR revisits each frequency every 0.315 s and must report detections, with raw spectra kept for selected bands only. AOA from a 6U is coarse at VHF (4.9° and 44 km for a 0.3 m baseline) and useful at L-band. Single-pass Doppler positioning from EOSAT-1 locates a continuous VHF emitter to about 0.5 km with 10 Hz measurements, Earth rotation resolves the mirror ambiguity, and the emitter's oscillator must be stable to about 10⁻⁸ over the pass. Applied to AIS bursts, the same method checks a ship's reported position to about 1.3 km in Arctic traffic, and fails in busy seas where too few bursts survive collisions. A twin 100 km behind gives 88 m along-track from one TDOA snapshot, while FDOA at 100 Hz is too weak at 162 MHz to fix the cross-track position; the changing geometry over two minutes reaches 73 m by 14 m with TDOA alone. Monitoring from space is bounded by the secrecy of radiocommunications, data-protection policy and national remote-sensing law.

---

## Problems

**8.1** What TDOA accuracy resolves 1 km along the baseline for an emitter under the midpoint of two satellites 100 km apart at 513 km? *Answer: about 663 ns.*

**8.2** What FDOA error does a 1 ppm frequency offset in one receiver's oscillator create at 162 MHz? *Answer: 162 Hz.*

**8.3** Find the minimum detectable SNR in 25 kHz for a 10 s dwell, $P_d$ = 0.9, $P_{fa}$ = 10⁻⁶. Can it be reached with a noise floor known to ±0.5 dB? *Answer: −19.2 dB; no, the SNR wall is −6.4 dB.*

**8.4** How many tunings and what revisit time does a survey of 100 MHz with a 56 MHz SDR need, with 80 % usable bandwidth, 100 ms dwell and 5 ms settling? *Answer: 3 tunings; 0.315 s.*

**8.5** A monitoring payload decodes the content of a private radio link while geolocating it. Argue from the Radio Regulations what it may and may not do with that content. *Answer: open; the content may not be recorded or divulged, the technical parameters and location may be kept.*

**8.6** Compute the angle error of a two-antenna interferometer with a 0.3 m baseline and 5° phase error at 162 MHz, and the ground error at nadir from 513 km. Repeat at 1.6 GHz with 0.2 m. *Answer: 4.9°, 44 km; 0.75°, 6.7 km.*

**8.7** In Worked Example 8.3, what major axis would 1 Hz frequency measurements give? *Answer: 54 m.*

**8.8** What position bias does an unmodelled linear drift of 0.01 ppm over the pass cause in Worked Example 8.3? *Answer: 0.30 km.*

**8.9** In Worked Example 8.4, how many bursts per pass survive in the North Atlantic scenario, and why does the Doppler check fail there? *Answer: about 1.7; fewer measurements than the three unknowns (latitude, longitude, carrier frequency).*

**8.10** Using the delay CRLB with an RMS bandwidth of 1.91 kHz, compute the timing precision of one AIS burst at C/N = 19.3 dB in 25 kHz over 24.2 ms, and the TDOA precision between two receivers. *Answer: 0.26 µs; 0.37 µs.*
