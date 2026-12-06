# Chapter 13 — Small-Satellite SAR

> **Recommended background.** Chapter 12 of this book (SAR geometry, resolution, the SAR radar equation, NESZ, PRF timing and minimum antenna area); D1, *Concurrent Spacecraft Design*, Chapter 8 (budgets and margins); S3, *Spacecraft Power Systems*, for battery models. This chapter takes the ICEYE-class radar that Chapter 12 analysed at EOSAT-1's altitude and asks whether the EOSAT-1 bus could carry it. The answer is worked out resource by resource from the simulator configuration, and the method applies to any small radar on any bus.

Synthetic aperture radar was for decades the preserve of satellites weighing a tonne or more, because the radar equation asks for a large antenna and a lot of power. Radars of about 100 kg now fly in commercial constellations [EOP-ICEYE], and the question a mission designer now meets is how far down the scale the idea goes. A radar on a 6U CubeSat is attractive: all-weather imaging, day and night, from a bus that costs a small fraction of a conventional SAR satellite. This chapter shows how to test that idea with numbers before anyone draws a mechanism.

The test has five parts, one per section: power and energy, antenna, data, thermal and electromagnetic hazards, and the comparison with what has flown. Each part is a budget with a resource on one side and a demand on the other. Section 13.7 puts the five together for EOSAT-1 and reaches a verdict.

## Learning objectives

By the end of this chapter, you will be able to:

1. Size the power, energy storage, antenna and data handling of a microsatellite SAR and identify which bus resource limits it.
2. Assess SAR feasibility on a given bus quantitatively: energy per take, power delivery through the battery's source resistance, thermal load, stored volume and downlink time.
3. Identify the hazards specific to SAR hardware (multipactor, high voltage, high current, self-interference) and name the ECSS standards that address them.
4. Compare flown small SARs from open sources and place a proposed design among them.

---

## 13.1 Why SAR moved to small satellites

### 13.1.1 What the radar equation lets a small radar trade

Chapter 12 derived the noise-equivalent sigma zero (NESZ), the backscatter coefficient whose image would have a signal-to-noise ratio of one after SAR processing. For a stripmap radar with average transmitted power $\bar{P}$, antenna gain $G$, wavelength $\lambda$, slant range $R$, platform speed $v$, incidence angle $\theta_i$, range bandwidth $B$, noise figure $F$, system loss $L_s$ and reference temperature $T_0$, it is

$$\mathrm{NESZ} = \frac{4 (4\pi)^3 R^3 k T_0 F L_s B v \sin\theta_i}{\bar{P} G^2 \lambda^3 c}$$

[MOREIRA2013]. With an aperture of area $A$ and efficiency $\eta_a$, the gain is $G = 4\pi\eta_a A/\lambda^2$, and substituting it shows how a designer can buy image quality:

$$\mathrm{NESZ} \propto \frac{R^3 \lambda B v \sin\theta_i}{\bar{P} \eta_a^2 A^2}$$

The equation shows which levers a small satellite can use. The range enters cubed, so a radar at 500 km has an advantage of 30 log(700/500) = 4.4 dB over the same radar at 700 km, which is where large SAR satellites such as Sentinel-1 fly [ESA-S1]. The antenna area enters squared, so halving the antenna costs 6 dB, which the designer must win back with power or range. The average power enters once, and average power is peak power times duty cycle. A small radar therefore flies low, uses as large a deployable antenna as the launch volume allows, and transmits a high peak power for a short duty within short imaging windows, recharging between them.

The wavelength enters once, in the numerator, which favours short wavelengths: at X-band (about 3 cm) a given NESZ needs less antenna than at C-band (about 5.5 cm) or L-band (about 24 cm). Short wavelengths also make the minimum antenna area smaller, because the ambiguity constraint of Chapter 12,

$$A_\mathrm{min} = \frac{4 v \lambda R \tan\theta_i}{c}$$

is proportional to $\lambda$. Both effects push small SAR towards X-band. The cost is that X-band penetrates vegetation and dry soil less than L-band [FLORES2019], so a small X-band radar serves applications such as ship detection, flood mapping and change detection better than biomass mapping.

### 13.1.2 The ICEYE-class radar as a reference

The open description of the ICEYE constellation gives a radar of about 85 kg on a satellite in a 500–600 km sun-synchronous orbit, with a 3.2 m × 0.4 m active phased array at 9.65 GHz and a peak RF power of 4 kW [EOP-ICEYE]. Chapter 12 used these values to compute the radar's performance from EOSAT-1's 513 km orbit: an NESZ of −17.8 dB at 30° incidence, a Doppler bandwidth of 4760 Hz, a selected PRF of 5520 Hz with a pulse length of 27.2 µs at a 15 % transmit duty, and a minimum antenna area of 1.07 m² against the 1.28 m² of the array. Those figures are the demand side of this chapter. Wherever this chapter quotes them it uses the values recorded by `analysis/ch12_sar.py`.

*[Source: EOP-ICEYE for the radar; Chapter 12 and `analysis/NUMBERS_ch12.md` for the computed values]*

EOP-ICEYE is a secondary source, written by ESA's eoPortal from public material. Its numbers are good enough for a feasibility study, which is all this chapter attempts, but a design that depended on them would need the manufacturer's own product documentation.

Figure 13.1 previews where the chapter ends. It sets each demand of this radar against the matching resource of the EOSAT-1 bus as a ratio; the sections that follow derive every bar.

![Figure 13.1](figures/out/fig_P2_13_1_needs_vs_bus.png)

**Figure 13.1** — Ratio of what an ICEYE-class SAR needs to what the EOSAT-1 bus provides, for six budgets (log scale). Only the stored energy per take fits; the peak and take powers fail through the battery's internal resistance, the antenna through the ambiguity limit, the data through the S-band downlink and the mass through the class of the spacecraft.
*[Source: `analysis/ch13_sar_feasibility.py`; radar from EOP-ICEYE and Chapter 12; bus from `subsystems/eps.yaml`, `simulation.yaml`, `subsystems/ttc.yaml`, the O1 number log and Chapter 5]*

---

## 13.2 Power and energy: peak, average, battery

### 13.2.1 From RF peak to DC

A radar's transmitter delivers a peak RF power $P_\mathrm{RF}$ during each pulse of length $\tau$, repeated at the pulse repetition frequency (PRF). The transmit duty cycle is $d = \tau \cdot \mathrm{PRF}$ and the average RF power during imaging is

$$\bar{P}_\mathrm{RF} = d \, P_\mathrm{RF}$$

The DC power drawn by the power amplifiers follows from their efficiency $\eta_\mathrm{PA}$, the ratio of RF output to DC input, which for solid-state X-band amplifiers in a phased array is a few tens of per cent. The peak and average DC powers are

$$P_\mathrm{DC,pk} = \frac{P_\mathrm{RF}}{\eta_\mathrm{PA}}, \qquad \bar{P}_\mathrm{DC} = \frac{d \, P_\mathrm{RF}}{\eta_\mathrm{PA}}$$

and the heat left in the amplifiers is the difference between DC input and RF output, $\bar{P}_\mathrm{DC}(1 - \eta_\mathrm{PA})$. The receiver, digitiser, data recorder and control electronics add a load $P_\mathrm{ovh}$ that runs throughout the imaging window, whether or not a pulse is being sent.

### 13.2.2 Energy per take

An imaging window, or take, of duration $T_\mathrm{take}$ draws

$$E_\mathrm{take} = (\bar{P}_\mathrm{DC} + P_\mathrm{ovh}) \, T_\mathrm{take}$$

from the bus. On a small satellite this energy comes almost entirely from the battery, because the solar array's output is a few tens of watts against a radar load of kilowatts. The battery must hold it above whatever state of charge the power system protects, and the array must put it back before the next take. With an orbit-average surplus $P_\mathrm{surplus}$ (generation minus the rest of the spacecraft's load) and a charge efficiency $\eta_\mathrm{ch}$, the recharge time is

$$t_\mathrm{rech} = \frac{E_\mathrm{take}}{\eta_\mathrm{ch} P_\mathrm{surplus}}$$

and the energy budget allows at most $N_\mathrm{orb} \eta_\mathrm{ch} P_\mathrm{surplus} T_\mathrm{orb} / E_\mathrm{take}$ takes per day, where $N_\mathrm{orb}$ is the number of orbits per day and $T_\mathrm{orb}$ the period. Every other load the mission wants (the imager, downlink passes, heaters in eclipse) comes out of the same surplus.

### 13.2.3 Delivering the power: source resistance

Energy is half the question. The battery must also deliver the power, and a battery is a voltage source with an internal resistance. A cell stack with open-circuit voltage $V_\mathrm{oc}$ and internal resistance $R_i$ that supplies a load power $P$ carries a current $I$ that satisfies $P = (V_\mathrm{oc} - I R_i) I$. The physical root of this quadratic is

$$I = \frac{V_\mathrm{oc} - \sqrt{V_\mathrm{oc}^2 - 4 R_i P}}{2 R_i}$$

and the bus voltage is $V_\mathrm{bus} = V_\mathrm{oc} - I R_i$. The square root is real only if $P \leq V_\mathrm{oc}^2 / (4 R_i)$. This is the maximum-power-transfer limit: no load, however it is designed, can draw more than $V_\mathrm{oc}^2/(4R_i)$ from the source, and at that limit the bus has fallen to half the open-circuit voltage. Long before that point the bus falls through the thresholds at which the power system sheds loads and the fault-protection system declares a safe mode. The cells also lose $I^2 R_i$ as heat, so the energy taken out of them exceeds the energy delivered to the loads.

The quantity to compare with the radar's needs therefore includes the power the battery can deliver while the bus stays above its lowest acceptable voltage, as well as the stored energy. Section 13.2.5 does this for EOSAT-1.

### 13.2.4 Pulse buffering

The peak DC power of a kilowatt-class radar is several times its average, and it is drawn for microseconds at a time. A capacitor bank next to the amplifiers supplies each pulse and is recharged between pulses at the average rate, so the battery and the harness see the average current. A capacitor charged to $V_1$ that may droop to $V_2$ during one pulse delivers $\frac{1}{2}C(V_1^2 - V_2^2)$, so the capacitance needed to supply a pulse energy $E_p = P_\mathrm{DC,pk}\,\tau$ is

$$C = \frac{2 E_p}{V_1^2 - V_2^2}$$

The buffer solves the peak problem only. It cannot lower the average power that the battery must deliver for the whole take.

### 13.2.5 Worked example WE13.1: energy and power of a SAR take on EOSAT-1

**Inputs.**

- Battery: 100 Wh, open-circuit voltage linear in state of charge from 24.0 V (0 %) to 33.6 V (100 %), internal resistance 0.05 Ω, charge efficiency 0.94 (`subsystems/eps.yaml` battery block). The configuration names the part as a GomSpace NanoPower BPX in 8S-1P form.
- Bus protection: load shed at 28.4 V, EPS safe mode at 27.7 V, AOCS safe mode at 26.1 V, fault-propagation cascade at 25.9 V (`simulation.yaml` eps.bus_protection).
- Power at end of life, nominal profile at the worst-generation beta angle: generation 45.1 W, load 22.9 W, surplus 22.2 W, minimum state of charge 86.9 % (O1 number log). The nominal imaging profile has a load of 26.5 W.
- Orbit period 5669 s from the TLE mean motion of 15.24 rev/day (`orbit.yaml`).
- Radar: 4 kW peak RF [EOP-ICEYE]; 15 % transmit duty, PRF 5520 Hz and pulse length 27.2 µs (Chapter 12).
- Assumed for this what-if: amplifier efficiency 30 %; a 60 s take; 50 W for the receiver, digitiser and recorder during the take; take starting at the nominal minimum state of charge of 86.9 %.

**Method.** Compute the DC powers and the energy of the take (Sections 13.2.1–13.2.2). Then step the battery through the take at 0.5 s intervals: at each step solve the current from the quadratic of Section 13.2.3 for the spacecraft's nominal load plus the take load, take $V_\mathrm{oc} I \Delta t$ out of the cells, and record the bus voltage and the times at which it crosses each protection threshold. After the take, recharge at the orbit-average surplus. The script is `analysis/ch13_sar_feasibility.py`; its results are in `analysis/NUMBERS_ch13.md`.

**Results.** Table 13.1 gives the energy budget and Table 13.2 the power delivery.

**Table 13.1** — Energy budget of one 60 s ICEYE-class take on the EOSAT-1 bus (WE13.1).

| Quantity | Value |
|---|---|
| Average RF power during the take | 600 W |
| Peak DC power of the amplifiers | 13.3 kW |
| Average DC power of the amplifiers | 2000 W |
| Take load including 50 W of electronics | 2050 W |
| Energy delivered to the radar per take | 34.2 Wh (34 % of the battery's 100 Wh) |
| Same at zero transmit duty (electronics only) | 0.83 Wh |
| Energy added per orbit by the imaging profile | 5.67 Wh (the take is 6.0 times this) |
| Orbit-average surplus energy per orbit | 35.0 Wh |
| Recharge time, energy only | 1.04 orbits |
| Takes per day allowed by energy alone | 14.7 |
| Stored energy between 86.9 % and the 28.4 V load-shed level | 41.1 Wh |

**Table 13.2** — Power delivery through the battery's 0.05 Ω internal resistance during the take (WE13.1).

| Quantity | Value |
|---|---|
| Open-circuit voltage at the start (86.9 %) | 32.34 V |
| Maximum power transfer $V_\mathrm{oc}^2/4R_i$ at the start / at the load-shed state of charge | 5.23 kW / 4.03 kW |
| Battery current at the start of the take | 72.1 A (about 21 C on the 3.47 Ah pack) |
| Bus voltage at the start of the take | 28.74 V |
| Bus crosses 28.4 V (load shed) | 5.0 s into the take |
| Bus crosses 27.7 V (EPS safe) / 26.1 V (AOCS safe) / 25.9 V (cascade) | 14.5 s / 36.5 s / 39.0 s |
| Bus voltage at the end of the take, if nothing intervened | 24.3 V |
| Energy taken from the cells / delivered to loads / lost as $I^2R$ | 39.7 / 34.5 / 5.1 Wh |
| Recharge time including the $I^2R$ loss | 1.21 orbits |
| Highest constant take load that keeps the bus above 28.4 V for 60 s | 1116 W (a transmit duty of 8.0 %) |
| Longest take at 15 % duty with the bus above 28.4 V | 4.9 s |
| Internal resistance that would keep the bus above 28.4 V for the full take | 0.0078 Ω |

Figure 13.2 shows the bus voltage during the take and the state of charge over the following two orbits.

![Figure 13.2](figures/out/fig_P2_13_2_energy.png)

**Figure 13.2** — A 60 s ICEYE-class take on the EOSAT-1 battery. Left: bus voltage through the battery's 0.05 Ω internal resistance against the configured protection thresholds; the bus falls through the load-shed level 5 s into the take. Right: state of charge, recharged at the orbit-average surplus of 22.2 W with 94 % charge efficiency (eclipse structure not modelled).
*[Source: `analysis/ch13_sar_feasibility.py`; battery and thresholds from `subsystems/eps.yaml` and `simulation.yaml`; surplus from the O1 number log]*

**Sanity checks.** (a) Energy closure: the energy removed from the cells (39.7 Wh) equals the energy delivered to the loads (34.5 Wh, take plus the 22.9 W bus load) plus the integrated $I^2R$ loss (5.1 Wh) to the last digit, which checks the time-stepping. (b) Limiting case: at zero transmit duty the take costs 0.83 Wh, the electronics alone, and the bus barely moves. (c) The analytic recharge time (1.04 orbits) is shorter than the time-stepped one (1.21 orbits) by the ratio of the energy delivered to the energy drawn, as it should be, because the analytic formula ignores the $I^2R$ loss. (d) The take energy is 6.0 times the energy the imaging profile adds per orbit; a radar is a different class of load from an optical payload, and the comparison says so in the bus's own units.

**Interpretation.** On energy alone the take is affordable: it uses a third of the battery, stays inside the stored energy above the load-shed level, and is replaced in a little over one orbit. A reader who stopped at Table 13.1 would conclude that EOSAT-1 could make about fourteen takes a day.

Table 13.2 reverses that conclusion. The battery's internal resistance turns a 2 kW load into a 3.6 V drop at the start of the take, and as the state of charge falls the open-circuit voltage falls with it. The bus reaches the load-shed level after 5 seconds, the EPS safe-mode level after 14.5 seconds and the AOCS safe-mode level after 36.5 seconds. On the real spacecraft the load-shed function would have switched off the payload line long before the end of the take, so the take would have been cut short at about 5 s. The peak power is beyond reach altogether: 13.3 kW is 2.5 times the most the battery can transfer to any load, so a pulse buffer is not optional.

The usable take is therefore set by the battery's internal resistance and not by its capacity. Keeping the bus above 28.4 V for a 60 s take limits the transmit duty to 8.0 %, which by the NESZ equation costs 10 log(15/8.0) = 2.7 dB and moves the NESZ from −17.8 dB to −15.1 dB. Alternatively the full 15 % duty is possible for 4.9 s, which images 34.5 km of ground track. A radar designed for this bus would carry its own energy store (a high-power battery or a supercapacitor bank sized for the take) charged slowly from the bus, which is the arrangement that removes the problem and adds mass and volume that a 6U does not have.

The internal resistance in the configuration describes the whole 8S-1P pack, and the current of 72 A is about 21 times the pack's ampere-hour rating. The configuration does not give the pack's maximum discharge current; a study that went further would read it from the datasheet and expect it to rule out the take before the voltage thresholds do.

---

## 13.3 Antennas: deployable panels, reflectors, phased arrays

### 13.3.1 The area the physics asks for

The minimum-area relation of Section 13.1.1 comes from two ambiguity limits (Chapter 12). The antenna's length $L$ sets the Doppler bandwidth $2v/L$, which the PRF must exceed; the antenna's height $W$ sets the elevation beamwidth and so the swath, whose echo must fit between pulses, which caps the PRF. Requiring both at once gives $L W \geq 4 v \lambda R \tan\theta_i / c$. The relation has no power in it. A radar with unlimited power still needs this area, or it images ambiguities: ghosts of bright targets folded in from neighbouring Doppler or range intervals.

For the ICEYE-class radar at 513 km and 30° incidence, $A_\mathrm{min}$ = 1.07 m² (Chapter 12). The largest face of EOSAT-1's 6U body measures 0.366 m × 0.226 m = 0.0827 m², so the minimum area is 12.9 face areas and the ICEYE array is 15.5. Two ways of shrinking the requirement until it fits a face are open in principle. Reducing the incidence angle reduces $\tan\theta_i$ and $R$; the minimum area equals one face only at 2.9° incidence, where the radar looks almost straight down and ground-range resolution, which scales as $1/\sin\theta_i$, is lost. Raising the frequency reduces $\lambda$; at 30° the area equals one face at about 124 GHz, where the atmosphere absorbs strongly and no imaging SAR allocation or component base exists. Neither is a design. A SAR on a small bus needs a deployable antenna of about a square metre at X-band, and more at lower frequencies.

### 13.3.2 Deployable panels

The ICEYE array is a set of flat panels hinged together and folded against the body for launch [EOP-ICEYE]. Panels carry radiating elements on the front face and transmit/receive (T/R) modules and their power and control distribution on the back, so the antenna is also the transmitter. The mechanical requirements are those of any deployable (S1, *Spacecraft Structures*): stowed stiffness and release, deployment reliability, and deployed flatness. Flatness is set by the phase errors the beam can tolerate. A surface error $\varepsilon$ along the boresight adds a phase error of $2\pi\varepsilon/\lambda$ on transmission and the same on reception for a planar array fed in phase; random errors with standard deviation $\sigma_\phi$ in radians reduce the gain by a factor of about $\exp(-\sigma_\phi^2)$. At 9.65 GHz a random surface error of 1 mm gives $\sigma_\phi$ = 0.20 rad and a gain loss of 0.18 dB each way, so the deployed panels must be flat to about a millimetre over 3.2 m.

### 13.3.3 Reflectors and phased arrays compared

A reflector with a single feed concentrates the transmitter in one place and gives a large aperture for little mass, but it steers its beam only by pointing the spacecraft. A phased array distributes the transmitter over hundreds of T/R modules, each a few watts to a few tens of watts, and steers electronically, which allows scan modes, beam shaping in elevation to equalise NESZ across the swath, and graceful degradation when modules fail [MOREIRA2013]. For a small satellite the phased array has two further advantages that matter in Section 13.5: the heat is spread over the whole panel area, and no single RF line carries the full peak power.

### 13.3.4 What the antenna does to the bus

A 1.3 m² deployed panel changes the spacecraft's other budgets. Its area dominates the drag area and therefore the orbit lifetime and the Δv for station keeping (S5, *Orbit Determination, Control and Propulsion*). Its mass sits far from the centre of mass, which raises the moments of inertia and the momentum needed to slew (S4, *Attitude Determination and Control*). It shadows or competes with the solar arrays for the same faces. On EOSAT-1 the ±Y faces carry the deployable wings on a solar array drive, the −Z face carries the imager and its radiator, and the +Z face the zenith S-band patch and the star trackers (`geometry.yaml`); a SAR panel would need its own face and would have to look to one side of the ground track, which the nominal nadir-pointing attitude does not provide.

---

## 13.4 Data: raw rates, on-board compression, X-band downlink

### 13.4.1 The raw rate

A SAR digitiser samples the complex echo at a rate $f_s$ a little above the range bandwidth, typically $f_s \approx 1.2B$, with $b$ bits per sample for I and Q together. It runs only while echoes from the swath are arriving, which is a fraction of each pulse repetition interval. For a swath whose echoes spread over $\Delta t_e$ and a pulse of length $\tau$, the receive window is about $\Delta t_e + \tau$, and the average raw data rate during a take is

$$\bar{R}_\mathrm{raw} = f_s \, b \, (\Delta t_e + \tau) \, \mathrm{PRF}$$

The rate during the window, $f_s b$, sets the speed of the digitiser and the recorder interface; the average rate sets the volume stored per second of imaging.

### 13.4.2 On-board compression

Raw SAR samples look like Gaussian noise: each echo is the sum of returns from many scatterers, and the image only appears after processing. Lossless compression therefore gains little. Block-adaptive quantisation (BAQ) is the standard lossy step: the samples are divided into blocks, each block's standard deviation is estimated, and the samples are requantised to fewer bits relative to that local scale, typically from 8 bits to 3 or 4 [MOREIRA2013]. The resulting quantisation noise adds to the thermal noise and raises the effective NESZ slightly. On-board image formation would compress far more, because a detected image at the final resolution is smaller than the raw data, but it needs processing power and memory of a different class from a payload SDR (Chapter 5) and gives up the ground's ability to reprocess.

### 13.4.3 Worked example WE13.2: one SAR scene against the EOSAT-1 downlink

**Inputs.**

- Radar timing from Chapter 12: 100 MHz range bandwidth, PRF 5520 Hz, pulse 27.2 µs, echo spread of the 30 km swath 100.0 µs; footprint ground speed 7042 m/s.
- Assumed for this what-if: complex sampling at 1.2 times the bandwidth with 8 bits for I and 8 for Q; BAQ from 8 to 4 bits (a factor of two); a scene of 10 s of data.
- EOSAT-1 downlink: HIGH rung 128 kbit/s (`subsystems/ttc.yaml`); payload user rate 109.7 kbit/s after framing and real-time housekeeping, and payload capacity at HIGH of 196.4 MB/day above 10° elevation (Chapter 5, Worked Example 5.1); time with a station above 10° 14 320 s/day and above 5° 19 775 s/day (Chapter 5).
- Time to dump one 4 MB optical image at HIGH: 262.1 s (O1 number log).
- Payload store 20 000 MB (`subsystems/payload.yaml`).

**Method.** Compute the receive window and the average raw rate (Section 13.4.1), the volume of one scene before and after BAQ, and the time to downlink it at the HIGH rung and at the payload user rate. Then compute the downlink rate a dedicated X-band transmitter would need to return 20 scenes a day through EOSAT-1's station network.

**Results.** The receive window is 127.2 µs, 70 % of the 181 µs pulse repetition interval. The digitiser produces 1.92 Gbit/s during the window and 1.35 Gbit/s on average over a take, or 0.674 Gbit/s after BAQ. Table 13.3 gives the volumes and times.

**Table 13.3** — One ICEYE-class scene (10 s of data, 70.4 km of ground track) against the EOSAT-1 downlink and store (WE13.2).

| Quantity | Value |
|---|---|
| Raw scene volume | 13.5 Gbit |
| Scene volume after BAQ (8 to 4 bits) | 6.74 Gbit (843 MB) |
| One 60 s take after BAQ | 5.06 GB, 25 % of the 20 000 MB store |
| Downlink time at 128 kbit/s | 52 667 s (14.6 h) |
| Downlink time at the 109.7 kbit/s payload user rate | 61 434 s (17.1 h) |
| Days of the whole HIGH payload capacity (196.4 MB/day) per scene | 4.29 |
| Ratio to the 262.1 s dump of one optical image | 201 |
| X-band rate for 20 scenes/day, contact above 10° | 9.4 Mbit/s |
| X-band rate for 20 scenes/day, contact above 5° | 6.8 Mbit/s |

**Sanity checks.** (a) The optical-image dump time recomputed from 4 × 2²⁰ × 8 bit at 128 kbit/s is 262.1 s, the O1 value, so the comparison uses the same convention. (b) Dimensional check of the raw rate: samples/s × bit/sample × (s/pulse × pulses/s) = bit/s. (c) Chapter 12's problem 12.5 assumed a 20 % receive window and obtained 384 Mbit/s; the window computed from the 30 km swath's own echo spread is 70 %, and the ratio of the two rates (1.35 Gbit/s against 384 Mbit/s) is the ratio of the window fractions, 0.70/0.20. A narrower swath or a lower PRF would bring the window down.

**Interpretation.** One 10 s scene would occupy EOSAT-1's whole HIGH payload capacity for more than four days. The S-band TT&C chain, designed to return housekeeping and a few megabyte-scale optical images a day, is three orders of magnitude too slow for a SAR. A SAR mission needs a dedicated high-rate downlink. At 20 scenes a day through the five-station network, an X-band transmitter of about 10 Mbit/s would suffice, which is a modest rate for X-band; the difficulty for EOSAT-1 is that its stations, its frequency assignment and its radios are for S-band TT&C and a UHF beacon only (`subsystems/ttc.yaml`), so the downlink is a second communication system with its own antenna, transmitter, power and licence (S8, *Spacecraft Communications*).

---

## 13.5 Thermal and EMC; multipactor

### 13.5.1 Heat

The amplifiers turn $(1 - \eta_\mathrm{PA})$ of their DC input into heat. During the WE13.1 take this is 2000 W − 600 W = 1400 W, plus 50 W from the electronics, for 60 s: 84 kJ from the amplifiers. The thermal design has to bound the temperature rise during the take, set by the heat capacity close to the amplifiers, and show that the spacecraft rejects the heat before the next take, which depends on radiator area and orbit-average dissipation.

If the 84 kJ went into 2 kg of aluminium-equivalent structure (specific heat about 900 J/(kg K)) with no time to conduct away, the temperature would rise by 46.7 K. The amplifiers' junctions see more than this, because the heat must cross their packages before it reaches the structure. Averaged over one orbit the same energy is 14.8 W, comparable with EOSAT-1's whole nominal load of 22.9 W, and a radiator must reject it at the panel temperatures the electronics allow (S2, *Spacecraft Thermal Control*). A phased array spreads this heat over its whole area; a single high-power amplifier would concentrate it in one box. Either way the radar's thermal design is a transient problem: a short, intense pulse of heat stored in thermal mass and released slowly.

### 13.5.2 Self-compatibility

A SAR transmitter at kilowatt peak power sits on the same small structure as receivers that work at levels near −130 dBm: the TT&C receivers, the GPS receiver, and on EOSAT-1/AIS the VHF payload. The radar's in-band power at 9.65 GHz is far from these bands, but its harmonics, spurious emissions, switching transients of the pulse-forming network and the magnetic fields of 70 A supply currents are not. ECSS-E-ST-20-07C sets the electromagnetic-compatibility requirements and the tests (conducted and radiated emissions and susceptibility, and the system-level self-compatibility demonstration) that show that every unit works while every other unit, including the radar, is operating [ECSS-E-20-07]. Chapter 4's method for the AIS receiver (enumerate the interferers, compute their levels at the victim, compare with blocking and desensitisation limits) applies to a SAR payload with the radar as the dominant interferer.

### 13.5.3 Multipactor

Multipactor is a resonant electron discharge in vacuum between two surfaces carrying an RF field. An electron released from one surface is accelerated across the gap by the field; if it arrives at the opposite surface when the field has reversed, and if its impact releases more than one secondary electron, the electron population grows on every half-cycle until it detunes the circuit, heats the surfaces, raises noise and can destroy the component. The resonance condition links the transit time across a gap $d$ to the RF period, so the susceptibility of a given geometry is usually expressed as a function of the frequency–gap product $f \cdot d$, and the threshold voltage depends on that product and on the secondary-emission properties of the surface [ECSS-E-20-01].

ECSS-E-ST-20-01C sets the design rules and the margins that a component must show between its operating RF voltage and its multipactor threshold, by analysis and by test, with the margin depending on the component type and on how the threshold was established [ECSS-E-20-01]. For a radar the relevant operating voltage is the peak, because multipactor builds up within microseconds. The architecture changes the problem by an order of magnitude. If the full 4 kW peak passed through one 50 Ω line, the peak RF voltage would be $\sqrt{2 P R}$ = 632 V. Divided among 64 T/R modules, each module's output carries 62.5 W and 79 V. At 9.65 GHz a gap of 1 mm gives an $f \cdot d$ product of 9.65 GHz·mm, and gaps of that order are common in connectors, filters and the radiating elements of a compact array. A distributed array does not remove the hazard; it lowers the voltage that each component must withstand and makes the margin easier to demonstrate.

### 13.5.4 High voltage and high current

Solid-state X-band amplifiers run at tens of volts, so a small SAR avoids the kilovolt supplies of tube amplifiers and most of the corona and partial-discharge hazards that come with them. It trades them for high current. WE13.1's 72 A from a 28.8 V bus needs conductors, connectors and switches rated for it, and fault protection that tells a short circuit from a take. EOSAT-1's configured overcurrent threshold for the whole payload line is 2.5 A (`simulation.yaml` eps.overcurrent), against a take current of 72 A; a radar would need its own power distribution, with its own protection philosophy, from the battery or from a dedicated energy store.

---

## 13.6 Missions from open sources

Two radars appear in this book's verified sources. Sentinel-1 is the large reference: a C-band radar at 5.405 GHz in a 693 km orbit, imaging a 250 km swath at 5 m × 20 m resolution in its interferometric wide-swath mode [ESA-S1]. Its antenna, 12.3 m × 0.821 m (Chapter 12), is 2.7 times the minimum area that Chapter 12 computed for its geometry. The ICEYE constellation is the small reference: about 85 kg, X-band at 9.65 GHz, a 3.2 m × 0.4 m active array, 4 kW peak, in 500–600 km sun-synchronous orbits [EOP-ICEYE]. Chapter 12 found that its array exceeds the minimum area at 513 km by 20 %, and that its published NESZ of better than −17 dB is consistent with the radar equation for reasonable assumptions about noise figure and losses.

*[Source: ESA-S1; EOP-ICEYE; Chapter 12 and `analysis/NUMBERS_ch12.md`]*

The comparison shows where the small radar saved and where it could not. It uses a quarter of the wavelength of Sentinel-1, which cuts the minimum area in proportion, and flies lower, which cuts the slant range and therefore the power needed for a given NESZ. It accepts a narrower swath and images in short takes. It does not escape the ambiguity limit, which is why its antenna, while far smaller than Sentinel-1's, is still more than a square metre.

The NASA small-spacecraft state-of-the-art report surveys the communication and avionics technologies that small radars depend on (high-rate downlinks, deployables, power systems) [NASA-SOA2026]. A reader extending this section should add open mission papers for other small SARs, which this volume's verified source list does not yet contain, and should treat company product sheets as claims to be checked against the radar equation, as Chapter 12 did for ICEYE.

---

## 13.7 Can EOSAT-1 fly SAR? Energy, antenna and data checks

### 13.7.1 The verdict, resource by resource

Figure 13.1, introduced in Section 13.1.2, sets the demand of the ICEYE-class radar against the resource EOSAT-1 provides, as a ratio for each budget. A ratio below one fits; above one it does not. Table 13.4 lists the checks with their results.

**Table 13.4** — Feasibility of an ICEYE-class SAR on the EOSAT-1 bus.

| Budget | Demand | EOSAT-1 provides | Verdict |
|---|---|---|---|
| Mass | about 85 kg spacecraft class | 12.378 kg wet | Does not fit |
| Antenna area | 1.07 m² minimum (1.28 m² flown) | 0.0827 m² largest face | Needs a deployable of 13–15 face areas |
| Peak DC power | 13.3 kW | 5.23 kW maximum transfer | Pulse buffer required (4.6 mF at 10 % droop) |
| Take power, 60 s | 2050 W | 1116 W with the bus above 28.4 V | Bus sheds loads after 5 s |
| Energy per take | 34.2 Wh | 41.1 Wh above the load-shed level | Fits; recharged in 1.2 orbits |
| Heat per take | 84 kJ in 60 s | No radiator or thermal mass allocated | New thermal design |
| Data per scene | 843 MB after BAQ | 196.4 MB/day at HIGH | 4.3 days per scene; needs X-band |
| Licence | Active sensing at X-band; RSSSA applies | Receive-only and S-band TT&C licences | New filings (Section 13.7.3) |

The table separates two kinds of failure. The energy, heat and peak-power problems are engineering problems that a radar unit with its own energy store and thermal mass could solve, at a cost in mass and volume. The antenna area and the data volume follow from physics and from the bus's communication system, and no change inside the radar unit removes them. A SAR on a 6U-class bus is therefore a different spacecraft: a deployable antenna larger than the bus, a dedicated high-rate downlink and an energy store sized for the take. That is the configuration the flown small SARs adopted, at about seven times EOSAT-1's mass.

### 13.7.2 What a bus-compatible radar would give up

It is instructive to ask what radar the EOSAT-1 bus could support if the antenna and downlink problems were set aside. The bus can carry a constant take load of 1116 W for 60 s with the bus above 28.4 V, which at 30 % efficiency and 50 W of electronics allows a transmit duty of 8.0 %. The NESZ worsens by 2.7 dB to −15.1 dB. At the full 15 % duty, the battery supports 4.9 s of imaging, 34.5 km along track. Either way one take per orbit at most is possible before the recharge, and every take spends 4.3 days of the HIGH downlink. The result of the study is a list of requirements for a SAR bus (a take-sized energy store with low source resistance, a deployable antenna mount, an X-band chain and a radiator sized for the take) and the confirmation that EOSAT-1 has none of them.

### 13.7.3 Licensing a radar

A SAR transmits, so unlike every other payload in this book it needs a frequency assignment for the radar itself in a band allocated to the Earth exploration-satellite service (active), coordinated under the Radio Regulations [ITU-RR2024]. In Canada it also falls under the Remote Sensing Space Systems Act, whose definition of a remote sensing satellite covers sensing the surface of the Earth by electromagnetic waves, which on its wording includes radar [RSSSA]. The licence conditions that follow (control of the system, handling of raw data, restrictions on distribution of imagery) are the subject of L1, *Space Law, Licensing and Export*. For a feasibility study the practical point is schedule: the licence and the frequency filing take longer than the engineering of a small payload, and they must start at the same time.

---

## Summary

The SAR radar equation rewards a small satellite for flying low and penalises it for a small antenna. With the gain written in terms of aperture area, NESZ scales as $R^3\lambda / (\bar{P} A^2)$, so small radars fly at about 500 km, use X-band, deploy as large an antenna as the launcher allows, and transmit kilowatts of peak power at a low duty within short takes. The ambiguity limit $A_\mathrm{min} = 4v\lambda R\tan\theta_i/c$ sets a floor on antenna area that power cannot buy down: 1.07 m² for the ICEYE-class radar at EOSAT-1's altitude, 12.9 times the largest face of a 6U body.

On the EOSAT-1 bus, one 60 s ICEYE-class take uses 34.2 Wh, a third of the battery, and is recharged in 1.2 orbits, so energy is not the limit. Power delivery is: through the battery's 0.05 Ω internal resistance the 2 kW take load drives the bus below the 28.4 V load-shed level in 5 s and below the AOCS safe-mode level in 36.5 s, and the 13.3 kW peak is 2.5 times the most the battery can transfer to any load. Keeping the bus up limits the duty to 8.0 % (NESZ −15.1 dB) or the take to 4.9 s. One scene of 843 MB after BAQ takes 4.3 days of the HIGH payload capacity; 20 scenes a day need an X-band link of about 10 Mbit/s. The take deposits 84 kJ of heat. Multipactor margins, high current and self-compatibility are governed by ECSS-E-ST-20-01C and ECSS-E-ST-20-07C, and a distributed phased array reduces the peak RF voltage per component from 632 V to 79 V.

EOSAT-1 cannot fly SAR. The analysis turns that answer into requirements for a bus that could: a take-sized energy store with low source resistance, a deployable antenna of about a square metre, a dedicated high-rate downlink, a radiator sized for a transient heat load, and a licence for an active sensor.

---

## Problems

**13.1** What is the smallest battery capacity for which one WE13.1 take (34.2 Wh) stays within (a) a 60 % depth of discharge, the yellow limit on EOSAT-1's `eps.bat_dod`, and (b) the energy between full charge and the open-circuit voltage of the 28.4 V load-shed level (45.8 % state of charge)? Ignore the internal resistance.

**13.2** An X-band radar with the ICEYE-class parameters of Chapter 12 (9.65 GHz, 600 W average, 100 MHz, aperture efficiency 0.7, noise figure 4 dB, losses 3 dB, 30° incidence) flies at 500 km. Compute its NESZ with the 1.28 m² array, and the antenna area needed for an NESZ of −20 dB. Give the dimensions for a length-to-height ratio of 8.

**13.3** A SAR mission wants 20 scenes per day of the size in WE13.2, downlinked through EOSAT-1's five stations. Compute the X-band rate needed if downlink is possible above 10° elevation and above 5°. What does BAQ to 3 bits instead of 4 change?

**13.4** Explain, with reference to the resonance condition, why multipactor susceptibility is expressed in terms of the frequency–gap product. Compute the peak RF voltage on a 50 Ω line for the full 4 kW and for one of 64 T/R modules, and say which components of a phased-array SAR you would analyse first under ECSS-E-ST-20-01C.

**13.5** A Canadian company proposes a 16U CubeSat carrying an X-band SAR. Using the definition in the Remote Sensing Space Systems Act, argue whether the satellite needs a licence under the Act. What other filings does a transmitting payload need that a receive-only AIS payload does not?

**13.6** Using the battery model of WE13.1, what is the longest take at 15 % duty for which the bus stays above 28.4 V, and how much ground track does it image at the footprint speed of 7042 m/s?

**13.7** What internal resistance would the battery need for the full 60 s take at 15 % duty to keep the bus above 28.4 V? Compare it with the configured 0.05 Ω and suggest two ways of achieving it.

**13.8** Repeat the energy budget of WE13.1 with an amplifier efficiency of 45 %. Does the improvement change the verdict on power delivery? Explain using the maximum-power-transfer limit.

### Answers

13.1 (a) 34.2/0.60 = 56.9 Wh; (b) 34.2/(1 − 0.458) = 63.1 Wh. Both are below the configured 100 Wh, which confirms that capacity is not the binding constraint.
13.2 NESZ −18.1 dB at 500 km with 1.28 m²; NESZ scales as $A^{-2}$, so −20 dB needs 1.59 m², about 3.56 m × 0.445 m.
13.3 9.4 Mbit/s above 10° (14 320 s/day) and 6.8 Mbit/s above 5° (19 775 s/day). BAQ to 3 bits reduces the volume and the rates by a further factor of 4/3, at a cost in quantisation noise that raises the effective NESZ.
13.4 Transit time across the gap must match an odd number of half RF periods, so for a given surface the resonance depends on $f \cdot d$. 632 V for 4 kW; 79 V per module at 62.5 W. Analyse first the components that carry the highest voltage in the smallest gaps: the T/R module output stages, circulators, filters, connectors and the radiating elements' feeds.
13.5 Open; the Act's definition covers sensing the Earth's surface by electromagnetic waves, which includes radar. A transmitting payload also needs a frequency assignment in an EESS (active) allocation and international coordination under the Radio Regulations.
13.6 4.9 s; 34.5 km.
13.7 0.0078 Ω, about one-sixth of the configured value. Options: a parallel string of cells (8S-2P or more), a dedicated high-power battery or supercapacitor bank for the radar charged from the bus between takes.
13.8 Take energy 23.1 Wh. The average DC load falls to 1383 W, still above the 1116 W that keeps the bus above 28.4 V for 60 s, and the peak DC power (8.9 kW) still exceeds the 5.23 kW maximum transfer; the verdict on power delivery does not change.
