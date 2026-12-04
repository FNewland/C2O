# Chapter 3 — The Link Budget from the Spacecraft Side

The link budget is where every unit of the RF chain meets the others. It is a sum of decibels, each line owned by a different engineer, and a reviewer reads it to find out whether the radio will work, how much it can lose before it stops working, and which line to worry about. D1, *Concurrent Spacecraft Design*, Chapter 11, introduces the budget for concept design; O2, *Signals from Orbit*, derives the ground-side lines in depth. This chapter works from the spacecraft side: the chain from PA output to radiated EIRP, the spacecraft's own receive figure of merit and sensitivity, the geometry that makes the low-elevation pass the worst case, the antenna pattern that turns one gain figure into a function of attitude, and the margin policy that turns a single number into a statement of confidence.

EOSAT-1's budgets close with tens of decibels to spare. That makes them a good teaching case rather than a dull one, because when power is plentiful the budget stops being a pass/fail check and becomes a tool for finding where the configuration's numbers disagree with each other.

## Learning outcomes

By the end of this chapter you will be able to:

1. Build the EIRP chain from PA output to radiated power, including feed, switch and mismatch losses.
2. Compute spacecraft G/T and receiver sensitivity from a noise-figure cascade and an antenna temperature.
3. Compute downlink and uplink margins against elevation and identify the worst case.
4. Replace a scalar antenna gain by a pattern and compute attitude-dependent margin.
5. Apply worst-case and statistical (RSS, Monte Carlo) margin methods and state when each is acceptable.

---

## 3.1 The budget in one line, and where O2 takes over

For a digital link the quantity that sets the bit error rate is the ratio of energy per bit to noise power spectral density, $E_b/N_0$. Its link form, in decibels, is

$$\frac{C}{N_0} = \mathrm{EIRP} - L_{fs} - L_a - L_p - L_i + \frac{G}{T} - 10\log_{10} k$$

$$\frac{E_b}{N_0} = \frac{C}{N_0} - 10\log_{10} R_b$$

$$M = \frac{E_b}{N_0} - \left(\frac{E_b}{N_0}\right)_{req}$$

where EIRP is the effective isotropic radiated power (dBW), $L_{fs}$ the free-space path loss, $L_a$ the atmospheric loss, $L_p$ the polarisation mismatch loss, $L_i$ the implementation loss (all dB), $G/T$ the receiver figure of merit (dB/K), $k$ Boltzmann's constant (10 log₁₀ k = −228.6 dBW/(K·Hz)), $R_b$ the information bit rate and $(E_b/N_0)_{req}$ the value needed for the target error rate with the coding in use. The margin $M$ can equally be written as the available $C/N_0$ minus the required $C/N_0$; the two routes must agree to machine precision, which makes a useful check on any spreadsheet.

The free-space path loss over a slant range $d$ at wavelength $\lambda$ is

$$L_{fs} = 20\log_{10}\frac{4\pi d}{\lambda}$$

which in engineering units becomes $32.45 + 20\log_{10} f_{\mathrm{MHz}} + 20\log_{10} d_{\mathrm{km}}$.

O2 derives these lines from first principles and treats everything on the ground side of the station's antenna flange: the station's noise temperature, its G/T, the demodulator's implementation loss and the decoder's threshold. This chapter takes the station's G/T from `planning/ground_stations.yaml` and concentrates on the lines the spacecraft engineer owns: the EIRP chain on the downlink, and the spacecraft's G/T and sensitivity on the uplink.

EOSAT-1's configuration books its losses in a particular way that the rest of this chapter follows. `ttc.yaml` gives the RF power at the antenna port as `eirp_dbw` (3.0 dBW at 2.0 W), adds the patch gain `sc_gain_dbi` (3.0 dBi) to make an EIRP of 6.0 dBW, and carries an `implementation_loss_db` of 2.0 dB in the loss column that, according to the file's own comments, includes the feed and cable losses as well as the modem's. Section 3.2 unpacks that bookkeeping.

*[Source: sim/configs/eosat1/subsystems/ttc.yaml (`eirp_dbw`, `pa_ref_power_w`, `sc_gain_dbi`, loss keys and their comments)]*

---

## 3.2 Transmit side

### 3.2.1 PA output, back-off and the EIRP chain

The EIRP is the power a lossless isotropic antenna would need to radiate to produce the same flux in the direction of interest:

$$\mathrm{EIRP} = P_{PA} - L_{feed} + G_t$$

with $P_{PA}$ the PA output power (dBW), $L_{feed}$ the loss of everything between the PA and the radiating element, and $G_t$ the antenna gain towards the receiver (dBi). Each term has an owner and a verification route: $P_{PA}$ is measured on the transceiver at unit test, $L_{feed}$ is measured on the assembled harness with a vector network analyser, and $G_t$ is measured in an antenna range (Chapter 14).

The PA output is not a free choice. Chapter 7 shows that a PA's efficiency is highest near saturation, but that a signal with a varying envelope (filtered QPSK, Chapter 4) spreads its spectrum when driven there. The operating point is therefore some back-off below saturation, chosen as a compromise between DC power, heat and spectral regrowth; the EIRP chain starts at the PA output at that operating point.

### 3.2.2 Feed and mismatch losses

Between the PA and the patch, EOSAT-1's chain has a coaxial cable with connectors, the RF switch that selects the zenith or nadir patch, and the impedance mismatch at the patch. The configuration gives no breakdown of these losses; extension E4 proposes one that sums to the configured 2.0 dB: 0.5 dB for the coaxial cable and two SMA connectors, 0.5 dB for the switch, 0.3 dB for mismatch, and 0.7 dB for the modem's implementation loss (filtering, phase noise and quantisation), which degrades the demodulated $E_b/N_0$ and removes no power from the signal.

The mismatch loss of a load with reflection coefficient $\Gamma$ is the fraction of incident power reflected back towards the source:

$$L_{mm} = -10\log_{10}\left(1 - |\Gamma|^2\right), \qquad |\Gamma| = \frac{\mathrm{VSWR} - 1}{\mathrm{VSWR} + 1}$$

A voltage standing-wave ratio (VSWR) of 1.5 gives $|\Gamma| = 0.2$ and a mismatch loss of 0.18 dB. The 0.3 dB in extension E4 corresponds to a VSWR of 1.70, or to two interfaces at 1.5; Chapter 12 derives the mismatch cascade and recommends recording E4's allowance as VSWR ≤ 1.7 at the patch port so that the number and its basis agree.

### Worked example 3.1 — EOSAT-1's EIRP chain

**Inputs.** `ttc.yaml`: `pa_ref_power_w` 2.0, `eirp_dbw` 3.0, `sc_gain_dbi` 3.0, `implementation_loss_db` 2.0; extension E4 breakdown. Script: `analysis/ch03_downlink_budget.py`.

**Method.** Follow the power from the PA output to the radiated field, subtracting each feed loss and adding the patch gain. Then compare with the configuration's bookkeeping, which takes the EIRP as 6.0 dBW and subtracts the whole 2.0 dB in the loss column.

**Result.** Figure 3.1. The PA delivers 3.01 dBW (33.01 dBm). After the cable and connectors the level is 2.51 dBW; after the switch 2.01 dBW; after the mismatch allowance 1.71 dBW enters the patch, and the radiated EIRP along a direction where the patch gives 3.0 dBi is 4.71 dBW. Subtracting the 0.7 dB modem loss gives a net 4.01 dBW-equivalent. The configuration's route gives 6.0 − 2.0 = 4.0 dBW. The two agree to 0.01 dB, which is the configuration's rounding of 10 log₁₀ 2.0.

![Figure 3.1](figures/out/fig_s8_03_1_eirp_waterfall.png)

**Figure 3.1** — EOSAT-1's EIRP chain at the nominal 2.0 W PA level with the E4 loss breakdown. The radiated EIRP is 4.71 dBW; the configuration books 6.0 dBW and carries the feed losses in its 2.0 dB implementation loss, which gives the same net result.

**Sanity check.** Two bookkeepings that move a loss between the EIRP line and the loss column must give the same margin, and they do. They do not give the same EIRP, and the difference matters outside the budget: the power flux-density at the Earth, which Chapter 15 computes for the licence, depends on the radiated EIRP of 4.71 dBW at 2.0 W. Using the configured 6.0 dBW there would overstate the flux by 1.3 dB, on the conservative side. Any interface document should state which EIRP it quotes.

---

## 3.3 Receive side on the spacecraft

### 3.3.1 Antenna temperature of an Earth-facing antenna

The noise an antenna delivers is set by what it looks at. Its antenna temperature is the brightness temperature of the scene weighted by the antenna's power pattern $G(\theta, \phi)$:

$$T_A = \frac{\int_{4\pi} G(\theta,\phi)\, T_B(\theta,\phi)\, d\Omega}{\int_{4\pi} G(\theta,\phi)\, d\Omega}$$

A ground station's antenna points at the cold sky and sees tens of kelvin. A spacecraft antenna that faces the Earth sees a body at roughly 290 K filling a large part of its beam. From 513 km the Earth's disc subtends a half-angle of

$$\rho = \arcsin\frac{R_E}{R_E + h} = 67.7°$$

so a nadir-facing patch, whose pattern extends to about 60° off boresight before falling steeply, sees the Earth over almost all of its main lobe.

### 3.3.2 Noise-figure cascade and T_sys

The system noise temperature combines the antenna temperature with the noise added by the receive chain. A passive loss $L$ (linear) at physical temperature $T_0 = 290$ K, followed by a receiver of noise figure $F$ (linear) and noise temperature $T_{rx} = T_0(F - 1)$, gives a system noise temperature referred to the receiver input of

$$T_{sys,in} = \frac{T_A}{L} + T_0\left(1 - \frac{1}{L}\right) + T_{rx}$$

and, referred to the antenna port,

$$T_{sys,port} = T_A + T_0(L - 1) + L\,T_{rx}$$

The two differ by the factor $L$. The figure of merit is the same at either reference plane, provided the gain is referred to the same plane: $G/T = G_{ant} - 10\log_{10} T_{sys,port} = (G_{ant} - L_{dB}) - 10\log_{10} T_{sys,in}$. Mixing planes, for example quoting the antenna gain at its port with a noise temperature at the receiver input, produces a G/T in error by the loss.

Inside the receiver, the noise figure of a chain of stages follows the Friis formula:

$$T_{rx} = T_1 + \frac{T_2}{G_1} + \frac{T_3}{G_1 G_2} + \cdots$$

where $T_n$ and $G_n$ are the noise temperature and gain of stage $n$. The first stage dominates if its gain is high. A passive loss ahead of the low-noise amplifier (a diplexer, a limiter, a switch) adds its full value in decibels to the noise figure when it sits at 290 K.

### Worked example 3.2 — EOSAT-1's spacecraft T_sys and G/T

**Inputs.** Extension E5: antenna temperature 290 K, front-end loss 0.5 dB, receiver noise figure 3.5 dB. Extension E2: patch pattern $G(\theta) = D_0 \cos^q\theta$ in the forward hemisphere with $D_0$ = 6.5 dBi and $q = D_0/2 - 1 = 1.23$, and a −10 dBi floor behind the ground plane. Earth brightness 290 K and cold-sky brightness 10 K [ASSUMPTION: rounded values for 2 GHz seen from orbit]. Flight manual §3.1: $T_{sys}$ = 800 K. Script: `analysis/ch03_tsys_cascade.py`.

**Method.** (a) Integrate the E2 pattern against the brightness of the Earth disc and the sky for each patch in the nominal nadir attitude. (b) Apply the cascade with E5's loss and noise figure at both reference planes. (c) Compare with the manual's 800 K. (d) Check what a 3.5 dB receiver noise figure implies about the chain inside the receiver.

**Result.**

(a) The nadir patch puts 84.2 % of its pattern-weighted solid angle on the Earth disc, giving $T_A$ = 245.8 K. The zenith patch puts 3.0 % there (through its back lobe) and has $T_A$ = 18.3 K. E5's 290 K is therefore conservative for the nadir patch by 44 K.

(b) With $T_A$ = 290 K, $T_{rx}$ = 290(10^0.35 − 1) = 359.2 K. Referred to the receiver input, $T_{sys}$ = 649.2 K; referred to the antenna port, 728.4 K. The G/T is −25.62 dB/K at either plane, with the 3.0 dBi patch gain referred to its port. With the computed 245.8 K, $T_{sys}$ falls to 609.9 K (input) or 684.3 K (port) and G/T improves to −25.35 dB/K.

(c) The manual's 800 K, paired with the 3.0 dBi gain, gives −26.03 dB/K. It is 0.41 dB more pessimistic than E5 when both are read at the antenna port, or 0.91 dB if E5's 649 K is (wrongly) compared without accounting for its reference plane. The manual's figure is retained in the budgets below as the conservative value.

(d) A low-noise amplifier with 1.2 dB noise figure and 18 dB gain, followed by stages of 10 dB noise figure [ASSUMPTION], gives a cascade noise figure of 1.65 dB (133.7 K). E5's 3.5 dB therefore implies about 1.8 dB of passive loss ahead of the LNA inside the transceiver; a diplexer of 1.5 dB and a limiter of 0.3 dB [ASSUMPTION] give 3.45 dB. That is a plausible receiver for a small transceiver whose diplexer must reject a 2 W transmitter 175 MHz away (Chapter 12).

**Sanity check.** Two limiting cases. With no front-end loss the cascade gives $T_A + T_{rx}$ = 649.2 K at both planes, matching the expression. With the Earth filling the whole pattern the integral returns exactly 290 K. The pattern-weighted solid angle of the E2 model integrates to 1.05 times 4π, because the −10 dBi floor behind the ground plane adds power that a normalised pattern would not; the antenna temperature, which is a ratio, is unaffected.

### 3.3.3 Sensitivity and dynamic range

A receiver's sensitivity is the lowest input power at which it meets its error-rate requirement. At the receiver input, with noise temperature $T_{sys,in}$, bit rate $R_b$ and required $E_b/N_0$,

$$P_{sens} = 10\log_{10} k + 10\log_{10} T_{sys,in} + 10\log_{10} R_b + \left(\frac{E_b}{N_0}\right)_{req}$$

in dBW (add 30 for dBm). The dynamic range is the span from sensitivity to the largest input the receiver handles without degrading, set by compression of the front end and by the range of the automatic gain control. Chapter 6 specifies both; here they bound the uplink budget at its two ends: the weakest signal at the mask and the strongest overhead.

---

## 3.4 Geometry: slant range, elevation and the cosec law

For a spacecraft at altitude $h$ above a spherical Earth of radius $R_E$, seen from a station at elevation $e$, the slant range is

$$d = \sqrt{(R_E + h)^2 - R_E^2\cos^2 e} - R_E \sin e$$

At $e = 90°$ it equals $h$; at $e = 0°$ it equals $\sqrt{(R_E+h)^2 - R_E^2}$, the distance to the horizon. The angle between the spacecraft's nadir and the station direction, the nadir angle $\eta$, follows from the sine rule:

$$\sin\eta = \frac{R_E\cos e}{R_E + h}$$

At EOSAT-1's 513 km the slant range is 2110.8 km at the 5° mask, 1726.3 km at 10° and 513 km at zenith, so the path loss varies by 12.3 dB over a pass. The nadir angle at 5° is 67.2°, just inside the Earth's angular radius of 67.7°.

The atmosphere adds a loss that grows with the path length through it. For a flat, horizontally layered atmosphere the path length scales with the cosecant of the elevation, and ITU-R P.618 bases its slant-path methods on that dependence above a few degrees of elevation [ITU_P618]. EOSAT-1's configuration applies a constant 0.5 dB at S-band (0.2 dB at UHF) at every elevation of 30° and above, and below 30° scales that value by $\sin 30° / \sin e$, giving 1.44 dB at 10° and 2.87 dB at 5° at S-band. The configured figure is therefore the loss at 30°, although the comment in `ttc.yaml` calls it a zenith figure; a strict cosecant law anchored at zenith would give 0.25 dB at 30° and 5.74 dB at 5°. The clear-air gaseous attenuation that ITU-R P.676 computes at 2 GHz is a small part of that figure [ITU_P676]; the configured 0.5 dB is an allowance that also covers cloud and scintillation, and errs on the conservative side.

The configuration also de-rates the station's G/T at low elevation, by 1.5 dB below 10° and 0.5 dB below 30°, for the ground and atmospheric noise that the station antenna picks up near the horizon. The de-rate is a ground-side effect that O2 treats; here it appears as two steps in the margin curve.

*[Source: sim/configs/eosat1/subsystems/ttc.yaml (`atmospheric_loss_db`, `gt_derate_below_10deg_db`, `gt_derate_below_30deg_db`); ITU-R P.618-14]*

### Worked example 3.3 — Downlink margins per rung and station

**Inputs.** `ttc.yaml` (EIRP, losses, required $E_b/N_0$ 9.6 dB uncoded, coding gains per rung), `ground_stations.yaml` (G/T per station), `orbit.yaml` (513 km, $R_E$ 6371.0 km). Script: `analysis/ch03_downlink_budget.py`.

**Method.** Apply the budget of Section 3.1 at 5°, 10°, 30° and 90° for each rung and station; locate the minimum over elevation on a 0.05° grid.

**Result.** Table 3.1 gives the full design-control table for the worst case, HIGH at Troll at 5°; Table 3.2 the margins for every case; Figure 3.2 the margin against elevation.

**Table 3.1** — Downlink design-control table, HIGH rung (128 kbit/s QPSK, RS(255,223)), Troll, 5° elevation.

| Line | Value | Unit | Source |
|---|---|---|---|
| EIRP (3.0 dBW at port + 3.0 dBi) | 6.00 | dBW | `ttc.yaml` |
| Slant range | 2110.8 | km | geometry |
| Free-space path loss at 2200.0 MHz | −165.79 | dB | computed |
| Atmospheric loss (0.5 dB × sin 30°/sin 5°) | −2.87 | dB | `ttc.yaml` |
| Polarisation loss | −0.30 | dB | `ttc.yaml` |
| Implementation loss | −2.00 | dB | `ttc.yaml`, E4 |
| Station G/T (18.5 dB/K − 1.5 dB de-rate) | 17.00 | dB/K | `ground_stations.yaml`, `ttc.yaml` |
| −10 log₁₀ k | 228.60 | dB(K·Hz/W) | constant |
| $C/N_0$ | 80.65 | dB-Hz | computed |
| Bit rate 128 kbit/s | −51.07 | dB-Hz | `ttc.yaml` |
| $E_b/N_0$ available | 29.57 | dB | computed |
| $E_b/N_0$ required (9.6 − 6.0 dB coding gain) | 3.60 | dB | `ttc.yaml` |
| **Margin** | **25.97** | dB | computed |

*[Source: analysis/ch03_downlink_budget.py output]*

**Table 3.2** — Downlink margin (dB) per rung, station and elevation. Scalar spacecraft gain 3.0 dBi, nominal 2.0 W PA level.

| Station (G/T) | Rung | 5° | 10° | 30° | 90° |
|---|---|---|---|---|---|
| Troll (18.5 dB/K) | SAFE | 48.55 | 52.72 | 59.52 | 64.70 |
| | LOW | 36.51 | 40.68 | 47.48 | 52.66 |
| | HIGH | **25.97** | 30.15 | 36.95 | 42.13 |
| Iqaluit, O'Higgins (20.0 dB/K) | SAFE | 50.05 | 54.22 | 61.02 | 66.20 |
| | LOW | 38.01 | 42.18 | 48.98 | 54.16 |
| | HIGH | 27.47 | 31.65 | 38.45 | 43.63 |
| Svalbard (21.5 dB/K) | SAFE | 51.55 | 55.72 | 62.52 | 67.70 |
| | LOW | 39.51 | 43.68 | 50.48 | 55.66 |
| | HIGH | 28.97 | 33.15 | 39.95 | 45.13 |
| Inuvik (22.0 dB/K) | SAFE | 52.05 | 56.22 | 63.02 | 68.20 |
| | LOW | 40.01 | 44.18 | 50.98 | 56.16 |
| | HIGH | 29.47 | 33.65 | 40.45 | 45.63 |

*[Source: analysis/ch03_downlink_budget.py output]*

![Figure 3.2](figures/out/fig_s8_03_2_margin_elevation.png)

**Figure 3.2** — Downlink margin against elevation for the three rungs; each band spans the five stations from Troll (lowest G/T) to Inuvik (highest). The steps at 10° and 30° are the configured G/T de-rate. The dashed line is the HIGH rung at Troll with the E2 patch pattern in a nadir-pointed attitude (Section 3.5).

**Sanity checks.** (1) The $C/N_0$ route gives the same HIGH-at-Troll margin, 25.97 dB, to machine precision. (2) The path loss by the engineering formula is 165.79 dB, agreeing with the exact form to 0.003 dB. (3) The flight manual's tables give 26.0, 38.0 and 50.0 dB at 5° and 31.6 and 43.6 dB for HIGH at Iqaluit at 10° and zenith; the script reproduces all five to 0.05 dB, the residual being the manual tool's Earth radius of 6378.137 km against the 6371.0 km of `orbit.yaml`. (4) The minimum over elevation falls at the 5° mask: path loss, atmosphere and de-rate all grow as the elevation falls, so the margin is monotonic, with steps of 1.0 dB at 10° and 0.5 dB at 30° where the de-rate changes. (5) The rung differences at any station are 12.04 dB (SAFE to LOW) and 10.53 dB (LOW to HIGH: 9.03 dB of rate and 1.5 dB of coding), as Chapter 1 predicted.

**One inconsistency in the manual.** The manual quotes a free-space loss of 164.0 dB "at 10° elevation" in both its uplink table (§3.1) and its per-station table (§5.3). At 10° the slant range is 1726.3 km, which gives 164.04 dB at 2200 MHz but 163.32 dB at 2025 MHz. The uplink figure should read 163.3 dB; the error is small and on the conservative side.

---

## 3.5 Attitude-dependent margin

The configuration credits the spacecraft antenna with 3.0 dBi in every direction. Chapter 8 shows that 3.01 dBi is exactly the gain of an ideal antenna that radiates uniformly over a hemisphere and nothing behind it, so no real antenna can exceed it everywhere in its hemisphere. A real patch has more gain near its boresight and less towards the horizon of its face. Extension E2 models it with a $\cos^q$ power pattern of 6.5 dBi boresight gain, a representative value for a single S-band CubeSat patch that the selected part's datasheet will replace (DESCANSO Vol. 8 describes low-gain spacecraft antennas of this kind [DESCANSO8]); for that model the directivity of the forward hemisphere is $D_0 = 2(q + 1)$, so $q$ = 1.23, and the gain falls to 3.0 dBi at 58.6° off boresight.

In EOSAT-1's nominal attitude the −Z face points to nadir. Every ground station in view lies in the nadir hemisphere, so the nadir patch carries the whole pass and the zenith patch is idle; the switch of extension E3 selects the nadir patch. The station is seen at the nadir angle $\eta(e)$ of Section 3.4, and the patch gain towards it is $G(\eta)$.

### Worked example 3.4 — Margin over a nadir-pointed pass with the E2 pattern

**Inputs.** As Worked Example 3.3, with the scalar 3.0 dBi replaced by $G(\eta(e))$ from extension E2. Script: `analysis/ch03_pattern_margin.py`.

**Method.** For each elevation compute the nadir angle, the patch gain and the HIGH margin at Troll.

**Result.** Table 3.3 and the dashed line of Figure 3.2.

**Table 3.3** — HIGH rung at Troll over a nadir-pointed pass: patch gain and margin with the E2 pattern against the scalar budget.

| Elevation (°) | Nadir angle (°) | Patch gain (dBi) | Margin, scalar 3.0 dBi (dB) | Margin, E2 pattern (dB) |
|---|---|---|---|---|
| 5 | 67.2 | 1.42 | 25.97 | 24.39 |
| 10 | 65.7 | 1.74 | 30.15 | 28.89 |
| 20 | 60.4 | 2.72 | 33.88 | 33.60 |
| 30 | 53.3 | 3.75 | 36.95 | 37.70 |
| 45 | 40.9 | 5.00 | 39.43 | 41.43 |
| 60 | 27.6 | 5.85 | 40.99 | 43.84 |
| 90 | 0.0 | 6.50 | 42.13 | 45.63 |

*[Source: analysis/ch03_pattern_margin.py output]*

**Sanity check.** At zenith the pattern gives 3.5 dB more than the scalar budget (6.5 against 3.0 dBi), and at 5° it gives 1.6 dB less; the crossover, where the pattern gain equals 3.0 dBi, lies between 20° and 30° elevation, at the 58.6° nadir angle of extension E2. The worst case remains at the mask, now 24.39 dB.

A nadir patch puts its gain where the range is shortest and withholds it where the range is longest. Over the pass the margin now varies by 21.2 dB, against 16.2 dB with the scalar gain. An antenna designed for a nadir-pointed LEO spacecraft would ideally do the opposite, shaping its pattern so that the gain rises towards the edge of the Earth to compensate the extra path loss; such *isoflux* antennas fly on Earth-observation satellites with high-rate downlinks. EOSAT-1 does not need one: even with the pattern the worst-case HIGH margin is 24.4 dB. A mission with a tighter link would.

### Margin over all attitudes

When the spacecraft is not nadir-pointed (in safe mode, during detumble, or after an attitude fault) the station can lie in any direction in the body frame. Figure 3.3 shows the gain of the switched pair against the angle between the station direction and the +Z axis, and the margin at Troll at 5° for each rung.

![Figure 3.3](figures/out/fig_s8_03_3_margin_sphere.png)

**Figure 3.3** — Left: gain of each patch and of the switched pair (best patch selected) against the angle of the station direction from +Z, with the E2 model. Right: margin at Troll, 5°, for each rung. The deep notch is the belt around the body's equator where both patches look edge-on.

Weighted by solid angle, the switched pair falls below the budget's 3.0 dBi over 52.1 % of the sphere and below 0 dBi over 29.7 %. Its minimum is the −10 dBi floor, near 90° from both boresights, where the HIGH margin at Troll and 5° is 12.97 dB, LOW 23.51 dB and SAFE 35.55 dB. Every rung therefore closes towards every direction with this model, even at the worst station and elevation. The HIGH rung would fail only where the spacecraft gain falls below −23.0 dBi, which an edge-on patch on a finite ground plane can reach in a narrow region; Chapter 11 replaces the floor with computed patterns of the patches on the 6U body and answers whether such nulls exist.

---

## 3.6 Margin philosophy: worst case, RSS, Monte Carlo

The margin of Table 3.1 is a single number computed from design values. Every input has an uncertainty, and the margin policy of Chapter 1 asks whether the link closes when every line takes its adverse value at once and whether it closes with the stated statistical confidence.

Three methods are in common use.

**Worst case.** Add all adverse tolerances to the design margin. The result is easy to audit and certainly conservative, but it describes an event in which every line is at its limit together, which is unlikely when the lines are independent. Applied to a tight link it can force unnecessary hardware.

**Root sum square (RSS).** If the tolerances are independent and each represents the same confidence level (say three standard deviations), the combined tolerance is the root sum of squares of the individual ones. RSS is simple, but it treats asymmetric tolerances poorly and hides the shape of each distribution.

**Statistical design-control table.** The method of JPL 82-76 gives each line a design value, a favourable and an adverse tolerance and a distribution (uniform, triangular or Gaussian), computes the mean and variance of each, and sums them [YUEN82]. For a uniform distribution between $a$ and $b$ the mean is $(a+b)/2$ and the variance $(b-a)^2/12$; for a triangular distribution with limits $a$, $b$ and mode $c$ the mean is $(a+b+c)/3$ and the variance $(a^2 + b^2 + c^2 - ab - ac - bc)/18$. The margin's mean and standard deviation are then

$$\mu_M = M_{design} + \sum_i \mu_i, \qquad \sigma_M = \sqrt{\sum_i \sigma_i^2}$$

and by the central limit theorem the margin is close to Gaussian. The criterion is $\mu_M - n\sigma_M > 0$, with $n$ = 2 for telemetry and 3 for command. A Monte Carlo simulation that draws each line from its distribution checks the analytic result and handles correlated lines, which the analytic sum cannot.

*[Source: Yuen (ed.), JPL Publication 82-76, Chapter 1, §1.3.2]*

### Worked example 3.5 — Worst-case, RSS and statistical margin for EOSAT-1

**Inputs.** Design margins from Worked Examples 3.3 (HIGH, Troll, 5°: 25.97 dB) and 3.6 (uplink at 5° with 800 K: 39.71 dB). Tolerances in Tables 3.4 and 3.5 [ASSUMPTION: values typical of a CubeSat S-band chain at preliminary design, to be replaced by measured spreads after unit test]. Script: `analysis/ch03_margin_statistics.py` (10⁶ Monte Carlo samples).

**Table 3.4** — Downlink tolerance table (contributions to margin, dB).

| Line | Favourable | Adverse | Distribution | Mean | Variance |
|---|---|---|---|---|---|
| PA output power (temperature, supply) | +0.5 | −1.0 | uniform | −0.25 | 0.188 |
| Feed and implementation loss | +0.3 | −0.5 | triangular | −0.067 | 0.027 |
| Spacecraft antenna gain toward station | +1.0 | −1.5 | uniform | −0.25 | 0.521 |
| Atmospheric and polarisation loss | +0.3 | −0.5 | triangular | −0.067 | 0.027 |
| Ground station G/T | +0.75 | −0.75 | Gaussian (±3σ) | 0 | 0.063 |
| Ground antenna pointing | 0 | −0.3 | uniform | −0.15 | 0.008 |
| Demodulator implementation (required $E_b/N_0$) | +0.3 | −0.7 | triangular | −0.133 | 0.042 |

**Table 3.5** — Uplink tolerance table (contributions to margin, dB).

| Line | Favourable | Adverse | Distribution |
|---|---|---|---|
| Ground EIRP (HPA setting, pointing) | +1.0 | −1.0 | Gaussian (±3σ) |
| Spacecraft antenna gain toward station | +1.0 | −1.5 | uniform |
| Feed loss and receiver noise temperature | +0.3 | −0.9 | triangular |
| Atmospheric and polarisation loss | +0.3 | −0.5 | triangular |
| Receiver implementation (required $E_b/N_0$) | +0.3 | −1.0 | triangular |

**Method.** Compute the worst-case stack, the RSS of the adverse tolerances, and the mean and standard deviation by the design-control-table formulas; check them with the Monte Carlo.

**Result.** Table 3.6 and Figure 3.4.

**Table 3.6** — Margin by method, EOSAT-1 (dB).

| Method | Downlink HIGH, Troll, 5° | Uplink, 5°, 800 K |
|---|---|---|
| Design value | 25.97 | 39.71 |
| Worst case (all adverse) | 20.72 | 34.81 |
| Design − RSS of adverse tolerances | 23.76 | 37.41 |
| Mean (analytic) | 25.06 | 38.96 |
| Standard deviation (analytic) | 0.94 | 0.90 |
| Mean − 2σ (telemetry criterion) | **23.18** | 37.17 |
| Mean − 3σ (command criterion) | 22.25 | **36.28** |
| Monte Carlo mean / σ | 25.06 / 0.94 | 38.96 / 0.90 |
| Monte Carlo 2.275th percentile | 23.25 | 37.24 |
| Monte Carlo 0.135th percentile | 22.60 | 36.56 |

*[Source: analysis/ch03_margin_statistics.py output]*

![Figure 3.4](figures/out/fig_s8_03_4_mc_margin.png)

**Figure 3.4** — Monte Carlo distribution of the HIGH-rung margin at Troll, 5° (10⁶ samples), with the design value, the mean, mean − 2σ and the worst-case stack.

**Sanity checks.** (1) The Monte Carlo mean and standard deviation agree with the analytic ones to 0.01 dB. (2) The Monte Carlo percentiles sit slightly above the Gaussian mean − nσ values (23.25 against 23.18 dB at 2σ), because the sum of uniform and triangular lines has thinner tails than a Gaussian; the analytic criterion is therefore slightly conservative here. (3) The mean lies 0.92 dB below the design value because most tolerance tables are asymmetric towards the adverse side, which is what happens when engineers state their worries honestly. (4) The worst case lies 5.25 dB below design, the sum of the adverse column, and well beyond the 1-in-10⁶ Monte Carlo minimum of 21.71 dB, which shows how unlikely the full stack is.

**Correlated lines.** The PA output and the feed loss both depend on the transceiver's temperature: a hot unit has less output and a lossier cable. Drawing both from one temperature variable, so that their adverse ends coincide, raises the standard deviation from 0.94 to 1.05 dB and lowers mean − 2σ from 23.18 to 22.92 dB. Correlation cannot be represented in the analytic sum without a covariance term; it is the main reason to run the Monte Carlo at all.

**When each method is acceptable.** For EOSAT-1 every method gives more than 20 dB, so the choice of method does not change a decision. On a tight link it would. Worst case suits a requirement that must hold without exception, such as a command link during a contingency, or a design with too few data to assign distributions. The statistical criterion suits a mature design whose tolerances have been measured, and it is what a reviewer should ask for when the worst case fails by a decibel or two. RSS is acceptable as a quick estimate when the tolerances are roughly symmetric and independent. In every case the tolerance table must be published alongside the result, because the margin is only as believable as the tolerances behind it.

---

## 3.7 EOSAT-1's budgets

### Worked example 3.6 — The telecommand uplink

**Inputs.** Flight manual §3.1: ground EIRP 53 dBW, spacecraft antenna gain 3 dBi, $T_{sys}$ 800 K, required $E_b/N_0$ 9.6 dB, claimed margin "> 6 dB at 5°". `ttc.yaml`: 2025.0 MHz, 4000 bit/s, the same atmospheric, polarisation and implementation losses as the downlink. Extension E5 for $T_{sys}$ (Worked Example 3.2), sensitivity and the −50 dBm maximum input. `ground_stations.yaml`: 9 m dish, 200 W HPA. `rfsim.yaml`: `tc_uplink_eb_n0_db` 25.0. Script: `analysis/ch03_uplink_budget.py`.

**Method.** Apply the budget at 5° and at zenith; compare the spacecraft's received power with its sensitivity and maximum input; check the 53 dBW ground EIRP against what a 9 m dish with a 200 W amplifier can produce.

**Result.** Table 3.7.

**Table 3.7** — Uplink budget, 2025.0 MHz, 4 kbit/s.

| Line | 5°, $T_{sys}$ 800 K | 5°, E5 $T_{sys}$ (728.4 K at port) | Zenith, 800 K |
|---|---|---|---|
| Ground EIRP (dBW) | 53.00 | 53.00 | 53.00 |
| Free-space path loss (dB) | −165.07 | −165.07 | −152.78 |
| Atmospheric + polarisation + implementation (dB) | −5.17 | −5.17 | −2.80 |
| Spacecraft G/T (dB/K) | −26.03 | −25.62 | −26.03 |
| $C/N_0$ (dB-Hz) | 85.34 | 85.74 | 99.99 |
| $E_b/N_0$ at 4 kbit/s (dB) | 49.31 | 49.72 | 63.97 |
| **Margin over 9.6 dB** (dB) | **39.71** | 40.12 | 54.37 |

*[Source: analysis/ch03_uplink_budget.py output]*

The received power at the receiver input, after the 0.5 dB front-end loss and without the implementation allowance (which degrades $E_b/N_0$ and leaves the power unchanged), is −82.73 dBm at 5° and −68.08 dBm at zenith. The receiver's sensitivity at 4 kbit/s with E5's 649.2 K at its input is −124.86 dBm, so at the mask the signal is 42.1 dB above sensitivity. The receiver's noise floor in a 4 kHz bandwidth is −134.46 dBm, the reference Chapter 13 uses for its self-compatibility criterion.

**Dish check.** A 9 m dish of aperture efficiency 0.55 [ASSUMPTION] has 43.02 dBi at 2025 MHz; driven by the full 200 W it would radiate 66.03 dBW. The manual's 53 dBW therefore implies 13.0 dB of back-off, or about 9.9 W into the dish. That is a conservative, plausible operating point; a station uplinking to a LEO spacecraft rarely needs its full power. At full power and zenith the spacecraft receiver would see −55.04 dBm, 5.0 dB below E5's −50 dBm maximum input, so the receiver's dynamic range suffices even then.

**Sanity check.** The margin by the $C/N_0$ route agrees; the received power exceeds sensitivity by 42.1 dB, which matches the 40.1 dB margin with E5's noise temperature plus the 2.0 dB implementation allowance that the power figure leaves out.

**S8-DR-05 — Uplink margin stated three ways.** The manual's own inputs give 39.7 dB of margin at 5°. The manual states "> 6 dB at 5°", and `rfsim.yaml` sets a fixed uplink $E_b/N_0$ of 25.0 dB, which would correspond to a margin of 15.4 dB. The three cannot all describe the same link. The 6 dB would follow from a ground EIRP of 19.3 dBW, about what a small portable station provides and 33.7 dB less than the manual's own 9 m dish figure.

Options:

1. Adopt the computed 39.7 dB as canonical and correct the manual's statement; set the RF simulator's uplink $E_b/N_0$ from the budget against elevation instead of a constant.
2. Keep "> 6 dB" as a requirement (a floor that a degraded station must still meet) and state it as such, with the 39.7 dB as the predicted value.
3. Reduce the ground EIRP in the configuration so that the predicted margin is closer to what the training scenarios want to show, and record the station's back-off explicitly.

Analysis behind the finding: Table 3.7 and the dish check. This book uses option 2 in its requirement set (RF-07 and RF-08 of Chapter 1) and the computed values in its budgets (open question Q6 of the plan).

### Worked example 3.7 — The UHF beacon, line by line against S-band

**Inputs.** `ttc.yaml` `beacon` block: 437.5 MHz, 1.0 W, 0 dBi, station G/T −8.0 dB/K, 1000 bit/s, conv + RS coding gain 7.5 dB, required $E_b/N_0$ 9.6 dB, atmospheric loss 0.2 dB at and above 30° (scaled as for S-band below), polarisation loss 3.0 dB, implementation loss 2.0 dB; the S-band G/T de-rate below 10° applied as the simulator applies it. Script: `analysis/ch03_downlink_budget.py`.

**Method.** Apply the budget at 5°; then rebuild the beacon margin from the S-band SAFE rung at Iqaluit, which has the same rate and coding, by differences.

**Result.** Table 3.8.

**Table 3.8** — UHF beacon at 5° and its differences from the S-band SAFE rung at Iqaluit.

| Line | UHF beacon | S-band SAFE, Iqaluit | Effect on beacon margin (dB) |
|---|---|---|---|
| EIRP (dBW) | 0.00 | 6.00 | −6.00 |
| Free-space path loss (dB) | 151.76 | 165.79 | +14.03 |
| Atmospheric loss (dB) | 1.15 | 2.87 | +1.72 |
| Polarisation loss (dB) | 3.00 | 0.30 | −2.70 |
| Station G/T after de-rate (dB/K) | −9.50 | 18.50 | −28.00 |
| Implementation loss, rate, coding | same | same | 0 |
| $C/N_0$ (dB-Hz) | 61.20 | 82.15 | — |
| **Margin** (dB) | **29.10** | 50.05 | −20.95 in total |

*[Source: analysis/ch03_downlink_budget.py output]*

**Sanity check.** The differences sum to −20.95 dB, and 50.05 − 20.95 = 29.10 dB, the directly computed beacon margin. Without the S-band G/T de-rate, which is arguably not the right model for a broad-beam UHF Yagi, the beacon margin is 30.60 dB.

The beacon gains 14.0 dB of path loss by being at a fifth of the frequency and 1.7 dB of atmosphere, and gives back 28.0 dB because its ground station is a Yagi rather than a 9 m dish, 6.0 dB of EIRP, and 2.7 dB of polarisation loss because a linear dipole on an uncontrolled spacecraft meets a circular ground antenna with a nominal 3 dB mismatch, where the S-band link pairs two circularly polarised antennas as CCSDS 401 recommends [CCSDS401 §2.3.5] (Chapter 8 adds Faraday rotation to that picture). The physics is the same on both links; the hardware and the stations make the difference.

A minor finding concerns the comments. The comment in `ttc.yaml` quotes about 27 dB for the beacon and about 46 dB for the S-band LOW rung. The computed values are 29.1 dB and 38.0 dB at Iqaluit; the LOW figure predates the November 2026 correction of the EIRP. This book uses the computed values; the comment is for the simulator owner to update (open question Q8 of the plan).

### Summary of the EOSAT-1 budgets

Every EOSAT-1 link closes at the 5° mask with margins between 24.4 dB (HIGH at Troll with the patch pattern) and 52.0 dB (SAFE at Inuvik), and every statistical criterion is met with more than 20 dB to spare. The link is not power-limited. Its numbers instead expose inconsistencies between configuration files and manuals: the meaning of the 3.0 dBi gain, the reference plane of the receiver noise temperature, the uplink margin stated three ways, an uplink path loss quoted at the downlink frequency, and two stale comments. None of them threatens the link; each would confuse a reviewer or a student reading the documents side by side, which is the case for writing a budget from one set of configured inputs with every line traced.

---

## 3.8 Verification of this chapter's results

All numbers come from the `analysis/ch03_*.py` scripts, which read the configuration and import no simulator code; their outputs and checks are in `analysis/NUMBERS_ch03.md`. The downlink budget reproduces the flight manual's tables and the simulator's `link_budget_ladder.py` results to 0.05 dB, with the residual traced to the Earth radius. The noise cascade passes its limiting cases, the Monte Carlo agrees with the analytic statistics, and the beacon margin is rebuilt by differences from an independent S-band case. On the hardware, the budget is verified as Chapter 1 described: each input by unit test (PA power, feed loss with a network analyser, patch pattern in a range, receiver sensitivity and noise figure on the bench), the whole by analysis, and the end-to-end chain by the RF compatibility test with the station equipment (Chapter 14). In orbit, commissioning compares measured received power and $E_b/N_0$ against Figure 3.2 over many passes (Chapter 15).

## Summary

The link budget sums EIRP, path and other losses, receiver G/T and Boltzmann's constant to give $C/N_0$, and subtracts the bit rate and the required $E_b/N_0$ to give the margin. On the spacecraft side the EIRP chain runs from PA output through cable, switch and mismatch losses to the antenna gain, and two bookkeepings that move feed losses between the EIRP line and the loss column must agree on margin. The spacecraft's G/T depends on an antenna temperature that, for a nadir-facing antenna, is close to the Earth's 290 K, and on a noise-figure cascade whose reference plane must match the gain's. The worst case is the lowest elevation, because path loss, atmosphere and ground noise all grow there, and an antenna pattern that peaks at nadir makes it worse. Statistical margin methods give a more realistic picture than the worst-case stack, and Monte Carlo handles correlated lines.

For EOSAT-1 the worst downlink margin is 25.97 dB with the scalar gain (HIGH at Troll, 5°) and 24.39 dB with the patch pattern; the uplink margin is 39.71 dB; the beacon margin 29.10 dB. The statistical criteria are met with more than 20 dB to spare. The budget's main value on this mission is as a consistency check, and it found the uplink stated three ways (S8-DR-05) along with several smaller discrepancies.

## Problems

**3.1** A 3U CubeSat at 513 km transmits a UHF beacon at 437.0 MHz, 1 W, 0 dBi, 9600 bit/s uncoded GMSK, to a volunteer station of G/T −15 dB/K [assumed]. Take the atmospheric loss as 0.2 dB at 30° and above, scaled by $\sin 30° / \sin e$ below 30° as in EOSAT-1's configuration, polarisation loss 3.0 dB, implementation loss 2.0 dB and a required $E_b/N_0$ of 12.0 dB for non-coherent GMSK at 10⁻⁵ [assumed]. Compute the margin at 10° elevation. *Answer: slant range 1726.3 km; $C/N_0$ 58.02 dB-Hz; margin 6.20 dB.*

**3.2** A spacecraft receiver has a noise figure of 5 dB, no front-end loss, and sees an antenna temperature of 290 K. Compute its $T_{sys}$ and its sensitivity at 4 kbit/s for a required $E_b/N_0$ of 9.6 dB. *Answer: 917.1 K; −123.36 dBm.*

**3.3** An extra 1 dB of cable loss is found in EOSAT-1's feed chain, between the switch and the diplexer. By how much does it change the downlink margin, and the spacecraft's uplink G/T with E5's receiver? Repeat the G/T calculation for the zenith patch, whose antenna temperature is 18.3 K, and explain the difference. *Answer: −1.0 dB on the downlink; −1.0 dB of G/T with $T_A$ = 290 K; −1.50 dB with $T_A$ = 18.3 K, because a loss at 290 K adds proportionally more noise to a cold antenna.*

**3.4** Replace EOSAT-1's atmospheric model by a pure cosec law, 0.5 dB / sin e at all elevations, and remove the G/T de-rate. At what elevation is the HIGH margin at Troll smallest, and what is it? *Answer: at the 5° mask; 24.61 dB.*

**3.5** For the downlink tolerance table (Table 3.4), compute the worst-case stack and the RSS of the adverse tolerances, and explain why the RSS is smaller than the worst case and larger than the 2σ spread of the statistical method here. *Answer: worst case −5.25 dB; RSS 2.21 dB.*

**3.6** Using the E2 single-patch model alone (no second patch), what fraction of the sphere has a gain below 0 dBi, and below 3.0 dBi? What does that imply for a spacecraft with only a nadir patch in safe mode? *Answer: 64.8 % below 0 dBi, 76.0 % below 3.0 dBi.*

**3.7** The HIGH rung closes with 26.0 dB at 5°. Give three reasons, with numbers where you can, why the operations team keeps HIGH above 10°. *Answer outline: margin 30.15 dB (scalar) and 28.89 dB (pattern) at 10° against 25.97 and 24.39 dB at 5°; pass time below 10° is short and has the highest Doppler rate per unit of margin; the G/T de-rate and terrain masks at low elevation are uncertain; dumps need a stable link for 262 s.*

**3.8** A portable 2 m dish of efficiency 0.55 with a 20 W amplifier and 1 dB of feed loss is used to command EOSAT-1. Compute its EIRP and the uplink margin at 5° with the manual's 800 K. *Answer: 29.96 dBi; 41.97 dBW; 28.68 dB.*

**3.9** Rerun the Monte Carlo of Worked Example 3.5 with the PA output and feed loss driven by one common temperature variable, so that their adverse ends coincide. Compare the standard deviation and the mean − 2σ margin with the independent case, and explain the change. *Answer: σ 1.05 dB against 0.94 dB; mean − 2σ 22.92 dB against 23.18 dB.*

## References

[CCSDS401] CCSDS 401.0-B-32, *Radio Frequency and Modulation Systems — Part 1*, 2021.
[DESCANSO8] Imbriale (ed.), *Spaceborne Antennas for Planetary Exploration*, JPL DESCANSO Series Vol. 8.
[ITU_P618] ITU-R Recommendation P.618-14, 2023.
[ITU_P676] ITU-R Recommendation P.676-13, 2022.
[YUEN82] Yuen (ed.), *Deep Space Telecommunications Systems Engineering*, JPL Publication 82-76, 1982.
