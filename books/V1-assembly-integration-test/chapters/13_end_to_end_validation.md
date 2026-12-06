# Chapter 13 — End-to-End and System Validation Tests

> **Recommended background.** Chapter 7 (EGSE and the open MCS used as check-out terminal), Chapter 8 (functional tests built from the commissioning cards) and Chapter 11 (RF self-compatibility) of this book. CCSDS 401.0-B-32 (RF and modulation) and ECSS-E-ST-70C clause 5.4 (validation of operations products). On the operations side, O1, *Spacecraft Mission Operations*, Chapters 12 to 14, describe the readiness reviews, the simulation campaigns and LEOP that this chapter prepares for.

The tests of Chapters 8 to 12 ask whether the spacecraft works. The tests of this chapter ask whether the mission works: whether a telecommand typed by an operator at a console reaches the flight spacecraft through the real ground chain, is executed, and comes back as telemetry that the operator's displays, archive and procedures understand. Each piece of that chain has been tested before. The radio was tested by its supplier, the flight software on the FlatSat, the database and the cards on the simulator, and the station by its operator. What has not been tested is the joins between them, and the joins are where a frequency entered with the wrong offset, a byte order reversed in one database field, or a report the archive was never told about will hide until the first pass. This chapter describes the three tests that close those joins on EOSAT-1 before it ships: the RF compatibility test with the ground segment, the system validation test in which the operations team flies its own LEOP cards against the protoflight model, and the mission simulations and software-upload rehearsal that follow. It ends with the list of things that only orbit can validate, which is the last document AIT hands to operations.

## Learning objectives

By the end of this chapter, you will be able to:

1. Plan an RF compatibility test between a spacecraft and its ground stations, choosing frequencies, rates, modulations, signal levels and Doppler conditions from the CCSDS RF standard and the mission's own link budget, and size the test time from a bit-error-rate demonstration.
2. Compute the maximum Doppler shift and Doppler rate seen by a station, by orbit propagation and by closed-form bounds, and turn them into test offsets.
3. Run a system validation test in which the operations team commands the flight spacecraft with its own database and procedures, and state which ORR checklist lines it closes.
4. Design mission simulations on flight hardware and on the simulator, and explain what each validates and what it cannot.
5. Plan a software-upload rehearsal with its timing, pass breaks, checks and abort criteria.
6. Write the list of functions that remain unvalidated at launch and map each to its first in-orbit check.

---

## 13.1 What end-to-end means

NASA Goddard's environmental verification standard defines an end-to-end test as one performed on the integrated ground and flight system, including all elements of the payload, its control, stimulation, communications and data processing, to show that the whole system meets the mission requirements [GEVS]. Its section 2.9 then splits the activity in two: compatibility tests, which exercise the whole chain of operations in all mission modes with the RF links, ground station operations and software functions fully exercised, and mission simulations, which follow once the data paths are proven and validate nominal and contingency procedures while training the operators. Appendix B, the CubeSat tailoring, keeps section 2.9 whole and remarks that compatibility testing and mission simulation are an inexpensive way to retire subtle design problems that otherwise appear in flight.

*[Source: GSFC-STD-7000B §1.8 definitions, §2.9.1, §2.9.2 and Appendix B §2.9]*

ECSS reaches the same place from the operations side. ECSS-E-ST-70C asks that the operations products (database, procedures, displays, on-board control procedures, flight dynamics products) be validated with test tools representative of the space segment, and notes that the strongest form of validation uses the flight spacecraft itself during integration. These are the system validation tests (SVTs): the operations team, sitting at its own control system, sends its own procedures to the spacecraft on the ground [ECSS-E-ST-70]. NASA's design rules ask for the same thing in their own words: an end-to-end test in the final flight configuration, from the instrument input through the spacecraft to the command and telemetry ground system, and a demonstration before flight of software uploads from the control centre for any software that might realistically change in flight [GSFC-STD-1000, rules 1.08 and 1.43].

The three tests differ in what is real and what stands in for reality (Table 13.1).

**Table 13.1** — The end-to-end tests of EOSAT-1 and what is real in each.

| Test | Spacecraft | RF path | Ground segment | Operators and products | Main question |
|---|---|---|---|---|---|
| RF compatibility test | PFM or flight radio | Real station receiver and modulator, or a station-representative RF test set; levels and Doppler set by the test | Station baseband; MCS may be a test client | Test engineers | Do the spacecraft radio and the station agree on frequency, modulation, coding, framing and acquisition, across the whole range of level and Doppler? |
| System validation test | PFM in the integration room | RF SCOE over coax, or umbilical | Flight MCS, flight database, `smo-link` gateway | Operations team with its own cards | Do the operations products work on the flight spacecraft? |
| Mission simulation on hardware | PFM | As SVT | As SVT, plus planning and flight dynamics products | Operations team on shift | Can the team run a realistic stretch of the mission, including anomalies? |

*[Source: GEVS §2.9; ECSS-E-ST-70 clause 5.4.2; this book, Chapter 7]*

Figure 13.1 shows the configuration EOSAT-1 uses. The PFM sits in the integration room on its umbilical, with the solar-array simulator standing in for the wings. Its S-band transceiver is connected by coax to the RF special check-out equipment (SCOE), which holds calibrated attenuators, a noise source and a frequency-offset generator so that any signal level and any Doppler offset can be set. The RF SCOE feeds the `smo-link` gateway, the same gateway that connects the mission control system (MCS) to the real stations in flight (Chapter 7). For the compatibility test with a real station, the radiating path in a shielded room, or a transportable test set from the station operator, replaces the coax. The simulator is kept on the same network as the software validation facility, so that any card that fails on the PFM can be run on the simulator a minute later to tell a spacecraft problem from a procedure problem.

![Figure 13.1](figures/out/fig_v1_13_1_e2e.png)

**Figure 13.1** — End-to-end test configuration for EOSAT-1. Solid lines are the system validation test path (coax to the RF SCOE, umbilical to the EGSE); dashed lines are the compatibility test with a real station over a radiating link in a shielded room; the simulator (dotted) runs the same database beside the PFM.

*[Source: this book, Chapter 7 (EGSE block diagram); TOOLS.md Part A (`smo-link`, `procedure_runner`, archive)]*

Rules from earlier chapters apply here in full. The configuration under test is the flight configuration: the flight software image that will fly, the database version that will fly and the limit set that will fly, apart from the AIT limit set where the test environment requires it (Chapter 7 and V1-X15). And RF radiation outside a shielded enclosure needs the spectrum authorisation that the licensing process grants (L1, *Space Law, Licensing and Export*); open-air RF checks at the launch site are forbidden by the launch provider in any case [SPX-RPUG §9.5.2].

## 13.2 RF compatibility with the ground segment

### 13.2.1 Test configuration and levels

An RF compatibility test proves that the spacecraft's radio and the ground station's equipment can talk to each other under every condition the mission will produce. It is distinct from the RF self-compatibility test of Chapter 11, which proves that the spacecraft does not interfere with itself. The parameters of the test come from three places: the CCSDS recommendation for RF and modulation systems [CCSDS-401] and its ECSS adoption [ECSS-E-ST-50-05], which fix the frequency bands, modulation and the tolerances a compatible pair must meet; the mission's frequency plan and rate ladder (`ttc.yaml`); and the link budget, which tells the test engineer what signal levels to set.

GEVS points to the procedure NASA's Near Earth Network uses for these tests (450-PROC-CTP/SN/NEN), which shows the agency practice: the station operator brings a test set that replicates the station's receiver, demodulator and modulator to the spacecraft, or the spacecraft's radio goes to the station, and a matrix of test points is run with the link attenuated to set levels [GEVS §1.7.1]. A university team can do the same with its own station or with a commercial network's transportable test set, provided the test set is configured with the station's own demodulator and decoder settings.

The test points are combinations of four quantities.

- **Frequency and modulation.** EOSAT-1 receives telecommands at 2025.0 MHz and transmits telemetry at 2200.0 MHz, inside the CCSDS near-Earth S-band allocations of 2025–2110 and 2200–2290 MHz (`ttc.yaml`). The downlink uses three rungs (SAFE, LOW, HIGH) with different modulation and coding; the uplink is a fixed 4000 bit/s.
- **Data rate and coding.** Every rung is tested, because each has its own symbol rate, coding and frame synchronisation, and a station configured for one rung does not lock to another.
- **Signal level.** Each rung is tested at the strongest level the mission will see, at the weakest operational level, at threshold plus a few decibels and at threshold. Threshold is the level at which the decoded bit error rate reaches the value the link budget assumes, here 10⁻⁵.
- **Doppler.** The carrier is offset by the largest Doppler shift of any pass, of both signs, and swept at the largest Doppler rate, so that the receiver's acquisition and tracking are shown to cope.

The level settings follow from the link equation used throughout the EOSAT-1 configuration and the simulator:

$$\frac{C}{N_0} = \mathrm{EIRP} + G_{sc} - L_{fs} - L_{atm}(\varepsilon) - L_{pol} - L_{impl} + \left(\frac{G}{T}\right)_{gs} - \Delta_{G/T}(\varepsilon) + 228.6$$

$$\frac{E_b}{N_0} = \frac{C}{N_0} - 10\log_{10} R_b, \qquad M = \frac{E_b}{N_0} - \left(\frac{E_b}{N_0}\right)_{req,uncoded} + G_c$$

where all terms are in decibels, $L_{fs} = 20\log_{10}(4\pi d f / c)$ is the free-space loss over slant range $d$, $L_{atm}$ is the clear-sky atmospheric loss scaled by the cosecant of the elevation $\varepsilon$ below 30°, $\Delta_{G/T}$ is the station's low-elevation G/T de-rate, 228.6 dB is the magnitude of Boltzmann's constant in dBW/(K·Hz), $R_b$ is the information bit rate and $G_c$ is the coding gain of the rung. The configured values are an antenna-port power of 3.0 dBW (2.0 W RF) with a 3.0 dBi patch, losses of 0.3 dB (polarisation) and 2.0 dB (implementation), 0.5 dB of zenith atmospheric loss, an uncoded requirement of 9.6 dB at 10⁻⁵ and coding gains of 7.5 dB (convolutional plus Reed–Solomon, SAFE and LOW) and 6.0 dB (Reed–Solomon only, HIGH).

*[Source: sim/configs/eosat1/subsystems/ttc.yaml; planning/ground_stations.yaml; sim/tools/link_budget_ladder.py]*

### 13.2.2 Rate ladder and modulation

The rate ladder matters to the test because each rung changes what the station's demodulator must do. SAFE is 1 kbit/s BPSK with convolutional and Reed–Solomon coding, the only rate the boot loader transmits; LOW is 16 kbit/s BPSK with the same coding, the routine rate; HIGH is 128 kbit/s QPSK with Reed–Solomon only, used for playback and image dumps and scheduled only above 10° elevation by ground policy (`ttc.yaml min_elevation_deg`). A test that runs only LOW, the rate that is on most of the time, leaves two of the three demodulator configurations unproven. SAFE is the one most often skipped because it is "only for emergencies", and it is the one LEOP-001 depends on for first contact (O1 Chapter 14).

The modulation change at the top rung deserves its own test points. QPSK has a phase ambiguity that the station resolves with the frame synchroniser, so a station set up for BPSK will appear to lock on carrier and then fail to find frames. The test catches this only if the HIGH points are run from a cold start, with the station reconfigured as the operations procedure says, rather than by changing the rate on a link that is already locked.

### 13.2.3 Doppler and acquisition

A spacecraft at 513 km passes over a station at about 7.6 km/s. The component of that velocity along the line of sight shifts the received frequency by

$$f_D = -\frac{f}{c}\,\dot{\rho}$$

where $\dot{\rho}$ is the range rate. The shift is largest near the horizon, where the spacecraft is moving most directly towards or away from the station, and passes through zero at closest approach, where the rate of change of the shift is largest. Two closed-form bounds bracket the numbers before any propagation is done. For a circular orbit of radius $r = R + h$ over a spherical, non-rotating Earth of radius $R$, the orbital speed is $v = \sqrt{\mu / r}$ and no Doppler shift can exceed $f v / c$. For a pass directly overhead, the Earth-central angle $\theta$ between station and spacecraft sets the range through $\rho^2 = r^2 + R^2 - 2rR\cos\theta$; differentiating with $\dot{\theta} = \omega = v/r$ gives

$$\dot{\rho} = \frac{rR\,\omega\sin\theta}{\rho}, \qquad \ddot{\rho}\big|_{\theta = 0} = \frac{v^2 R}{r\,h}$$

so the largest Doppler rate, at closest approach of an overhead pass, is $f v^2 R / (c\, r\, h)$. Appendix D gives the full derivation.

**Worked example 13.1: RF compatibility test matrix for EOSAT-1**

*Inputs.* Downlink 2200.0 MHz, uplink 2025.0 MHz, three downlink rungs (SAFE 1 kbit/s BPSK, LOW 16 kbit/s BPSK, HIGH 128 kbit/s QPSK) and a 4000 bit/s uplink, EIRP and losses as above (`ttc.yaml`); station G/T from 18.5 dB/K (Troll) to 22.0 dB/K (Inuvik), 5° elevation mask (`planning/ground_stations.yaml`); orbit from the canonical TLE in `orbit.yaml`, configured altitude 513 km.

*Method.* (a) Propagate the TLE with SGP4 for 48 h, compute the topocentric range to each of the five stations at 1 s steps, differentiate twice, and take the largest Doppler shift and rate on any pass above the mask. (b) For each rung, compute the strongest level (zenith pass at the best station), the weakest operational level (5° at the poorest station; 10° for HIGH, its scheduling floor), threshold plus 3 dB and threshold. (c) Combine every level with four Doppler conditions: no offset, $+f_D$, $-f_D$, and a ramp at the maximum Doppler rate. (d) Size each test point by the number of bits needed to demonstrate the bit error rate. Scripts: `analysis/ch13_doppler.py` and `analysis/ch13_rf_test_matrix.py`.

*Result: Doppler.* Over 48 h the five stations see 103 passes above 5°. The largest downlink Doppler shift is 52.06 kHz (Iqaluit), the largest downlink Doppler rate 790.7 Hz/s (Svalbard, on its 85.6° pass); on the uplink the figures are 47.92 kHz and 727.8 Hz/s. The test offsets are rounded up to set-points: ±53 kHz and a ramp at 800 Hz/s on the downlink, ±48 kHz and 750 Hz/s on the uplink. Figure 13.2 shows the Doppler curve of the highest Svalbard pass against those set-points.

![Figure 13.2](figures/out/fig_v1_13_2_doppler.png)

**Figure 13.2** — Downlink Doppler shift (top) and Doppler rate (bottom) for the highest Svalbard pass in a 48-hour SGP4 propagation of the EOSAT-1 TLE (maximum elevation 85.6°, 9.2 min above the 5° mask), with the RF compatibility test offsets of ±53 kHz and the 800 Hz/s ramp.

*[Source: analysis/ch13_doppler.py, ch13_rf_test_matrix.py; orbit.yaml; planning/ground_stations.yaml]*

*Result: levels.* Table 13.2 gives the four levels for each rung. The weakest operational level still sits 30.1 dB (HIGH at Troll, 10°) to 48.5 dB (SAFE at Troll, 5°) above threshold, so a test run only at "worst-case pass" levels would never come near the region where an acquisition or decoding problem shows itself. The threshold points require the RF SCOE to add that much attenuation to the worst-case setting, and the test set's noise source to be calibrated in C/N0 rather than in received power.

**Table 13.2** — EOSAT-1 downlink and uplink test levels. C/N0 in dBHz with the implementation loss included (the simulator's convention), Eb/N0 and margin in dB; BER is the expected decoded bit error rate.

| Link, rung | Strongest (90°, Inuvik) C/N0 | Weakest operational C/N0 (margin) | Threshold + 3 dB C/N0 | Threshold C/N0 | BER at threshold + 3 dB | BER at threshold |
|---|---|---|---|---|---|---|
| DL SAFE, 1 kbit/s BPSK | 100.3 | 80.6 (48.5), 5° Troll | 35.1 | 32.1 | 8.06 × 10⁻¹⁰ | 9.74 × 10⁻⁶ |
| DL LOW, 16 kbit/s BPSK | 100.3 | 80.6 (36.5), 5° Troll | 47.1 | 44.1 | 8.06 × 10⁻¹⁰ | 9.74 × 10⁻⁶ |
| DL HIGH, 128 kbit/s QPSK | 100.3 | 84.8 (30.1), 10° Troll | 57.7 | 54.7 | 8.06 × 10⁻¹⁰ | 9.74 × 10⁻⁶ |
| UL TC, 4 kbit/s BPSK | 85.3 at 5° (Eb/N0 49.3, manual values; see V1-DR-16) | – | 48.6 | 45.6 | 8.06 × 10⁻¹⁰ | 9.74 × 10⁻⁶ |

*[Source: analysis/ch13_rf_test_matrix.py; ttc.yaml; manual/05_ttc.md §3.1]*

*Result: test matrix and time.* Three downlink rungs at four levels and four Doppler conditions give 48 downlink points; the uplink at three levels and four Doppler conditions gives 12 more, 60 in all. The zero-error demonstration of a bit error rate $p$ at confidence $CL$ needs $N = -\ln(1 - CL)/p$ bits (the Poisson bound, derived in Appendix D): 2.996 × 10⁵ bits for 10⁻⁵ at 95 %, which is 299.6 s at SAFE, 18.7 s at LOW, 2.3 s at HIGH and 74.9 s on the uplink. With an assumed 2 min of set-up and 1 min of recording per point, and 2 min more for each ramp, the matrix takes 5.2 h of test time, about one working day with breaks and re-runs.

*Sanity checks.* The orbital speed at the configured radius is 7609.4 m/s, so no shift can exceed 55.84 kHz at 2200 MHz; the propagated maximum, 52.06 kHz, is below it. The closed-form overhead pass gives 51.48 kHz at the 5° mask and 766.6 Hz/s at closest approach; the SGP4 results are 1.1 % and 3.1 % higher, which is the direction expected because the TLE's mean orbit radius in this propagation is 6873.4 km, about 11 km inside the configured 6884 km (the difference between the configured altitude and the TLE's mean altitude is explained once in D3, *Space Environment*). The uplink-to-downlink Doppler ratio equals the frequency ratio, 2025/2200. The link margins of the script agree with the simulator's own ladder tool, run as a separate process, to within 0.05 dB over 60 station, rung and elevation cases. The threshold bit error rate, 9.74 × 10⁻⁶, is the uncoded BPSK curve at the 9.6 dB the configuration takes as its 10⁻⁵ point; the exact binomial zero-error count agrees with the Poisson bound to four figures.

*[Source: analysis/ch13_doppler.py checks; analysis/ch13_rf_test_matrix.py checks; NUMBERS_ch13.md]*

The test is also where acquisition behaviour is shown, as distinct from steady-state decoding. For each rung the procedure starts with the station's receiver searching, the spacecraft carrier off, and the offset at $+f_D$; the carrier is switched on and the time to carrier lock, symbol lock and frame lock is recorded. This is the first-contact situation of O1 Chapter 14: the station opens its receiver over a wide window around the predicted Doppler, and the time to frame lock decides how much of a short first pass is usable. A team that has measured it knows whether a missed lock in LEOP points to the spacecraft or to the station's search settings.

**Design-review finding V1-DR-16: the uplink has four baselines that disagree by 35.5 dB.** The downlink levels of Table 13.2 follow from one set of configured values. The uplink levels do not, because the subsystem configuration (`ttc.yaml`) holds no spacecraft receiver noise temperature and no ground transmit EIRP, and the values that exist elsewhere do not agree. Computed with the configured losses at 5° elevation (including the cosecant-scaled atmospheric loss of 2.87 dB) and the 4000 bit/s rate, they give: an Eb/N0 of 49.3 dB (margin 39.7 dB) from the TT&C manual's ground EIRP of 53 dBW and system noise temperature of 800 K (`manual/05_ttc.md` §3.1); 50.2 dB with S8's noise temperature of 649 K; 60.5 dB from the planning file's 200 W transmitter on the smallest (7.3 m) dish at an assumed 55 % aperture efficiency, an EIRP of 64.2 dBW (`planning/ground_stations.yaml`); and 25.0 dB, the fixed constant with which the simulator models the uplink (`rfsim.yaml`). Chapter 11 obtains the same 39.7 dB from the manual's values with the cosecant atmospheric rule that the configuration applies to the downlink, which agrees with S8's own figure. For the test, the uplink "nominal" level depends on which source is believed, and the simulator on which the cards are validated runs the uplink 24.3 dB weaker than the manual's own budget. Options: (1) S8, *Spacecraft Communications*, fixes one uplink budget, with the receiver noise temperature in `ttc.yaml` and a ground EIRP consistent with `ground_stations.yaml`, and the simulator's uplink constant is derived from it; (2) the RF compatibility test measures the receiver threshold directly (Chapter 11 §11.3 describes the method) and the measured value becomes the uplink baseline; (3) both. Recommended: (3), because the measured threshold replaces the assumed one in any case, and a single predicted value is needed to judge whether the measurement is plausible. Owner S8, with the simulator owner for `rfsim.yaml`; V1 supplies the measurement. Table 13.2 uses the manual's values for the nominal uplink level, pending the decision.

## 13.3 System validation tests with the operations team

### 13.3.1 What an SVT validates

In an SVT the operations team is in charge, and the AIT team supports it. It sits at the flight MCS with the flight database, configures the ground chain as it will for a pass, and flies its cards against the PFM. The AIT team's role is to keep the spacecraft safe, to provide the stimuli (solar-array simulator, RF SCOE settings, GPS signal simulator) and to watch for any command that the test configuration cannot tolerate. The products under validation are those of O1 Chapter 13 §13.2: the database, the procedures, the displays, the on-board control procedures, the planning rules and the ground's knowledge of the on-board fault protection.

ECSS-E-ST-70C makes the SVT the strongest form of operations validation because it removes the last model in the chain. A card validated on the simulator is validated against the simulator's model of the spacecraft, which is only as good as the information put into it. A card validated on the PFM is validated against the spacecraft's own flight software, its own telemetry calibrations as built and its own timing. Some differences only show here: a verification window too short for the real response time, a parameter that the flight software publishes on demand only while the simulator publishes it periodically, a calibration curve that was updated after the database was frozen.

### 13.3.2 Planning the SVT

An SVT is a test like any other in this book. It has a specification (which cards, which configuration, which pass criteria), a procedure (the cards themselves, with an AIT wrapper that sets up the spacecraft and the stimuli and returns them to a safe state), a test readiness review and a report (Chapter 14). Four planning decisions shape it.

- **Which cards.** The LEOP cards first, because LEOP is flown once and its cards cannot be corrected between attempts. Then the commissioning cards (which Chapter 8 already ran as system functional tests, so the SVT reruns them from the operations console rather than the AIT procedure runner), then a sample of nominal and contingency cards chosen by risk.
- **In what configuration.** Flight software image, database and limit set as for flight. Mission-phase counter, clock and deployment state as the card's entry state requires, set by the AIT wrapper and recorded.
- **With which stimuli.** Each card step that depends on the space environment needs a stimulus or cannot be validated here (§13.3.3).
- **What may not be done.** Irreversible commands (burn-wire firing, propulsion valve opening, the phase declaration) are either sent into a dummy load, inhibited by a ground-support-equipment plug, or sent and then reverted under an AIT procedure. Every such case is written in the test specification before the test.

**Worked example 13.2: system validation test of the EOSAT-1 LEOP cards**

*Inputs.* The seven LEOP cards in flight order, LEOP-001, 002, 004, 007, 005, 006 and 003 (`procedures/leop/`, O1 Table 14.1); the silent-pass rule of O1 Chapter 14 §14.2.3 (the S-band transmitter is off until the first accepted telecommand and stays on for 300 s after each, `simulation.yaml ttc.auto_tx_hold_s`); the ORR checklist of O1 Table 12.4.

*Method.* Parse each card into steps, telecommands and verifications; classify every step by what the SVT can show on the PFM: **G**, validated exactly as it will be flown; **S**, validated only with a stimulus standing in for the space environment; **O**, not validated on the ground, first validated in orbit. Then plan the run: the cards are flown in order through the MCS, the `smo-link` gateway and the RF SCOE, starting from the post-separation state set up by the AIT wrapper (boot loader running, S-band transmitter off, all switchable lines off, clock unset). Script: `analysis/ch13_svt_coverage.py`.

*Result.* Table 13.3 gives the counts. The seven cards hold 50 steps, 63 telecommands and 119 verifications. Of the steps, 30 (60 %) are validated exactly as flown, 17 (34 %) need a stimulus, and 3 (6 %) cannot be validated on the PFM: the rate damping, the Sun hold and the generation in the hold of LEOP-005, which need a free-floating spacecraft in a real magnetic field and real sunlight.

**Table 13.3** — SVT coverage of the EOSAT-1 LEOP cards by step. G: as flown; S: with a stimulus; O: orbit only.

| Card | Steps | TCs | Verifications | G | S | O | Stimuli needed |
|---|---|---|---|---|---|---|---|
| LEOP-001 First acquisition and boot | 9 | 9 | 25 | 7 | 2 | 0 | RF SCOE with Doppler |
| LEOP-002 Initial health check | 6 | 4 | 16 | 6 | 0 | 0 | – |
| LEOP-004 Solar wing deployment | 8 | 9 | 14 | 2 | 6 | 0 | Burn-wire dummy load, deployment-switch harness, solar-array simulator |
| LEOP-007 Sequential power-on | 6 | 11 | 19 | 5 | 1 | 0 | Laboratory field (DETUMBLE on a static spacecraft) |
| LEOP-005 Sun acquisition | 6 | 5 | 16 | 1 | 2 | 3 | Lamp on the Sun sensors |
| LEOP-006 Time synchronisation | 8 | 13 | 18 | 7 | 1 | 0 | GPS signal simulator |
| LEOP-003 Orbit determination, end of LEOP | 7 | 12 | 11 | 2 | 5 | 0 | GPS signal simulator |
| **Total** | **50** | **63** | **119** | **30** | **17** | **3** | |

*[Source: analysis/ch13_svt_coverage.py; sim/configs/eosat1/procedures/leop/*.md]*

The run itself starts with the most instructive minute of the whole campaign. The AIT wrapper puts the PFM in its post-separation state and the operations team begins LEOP-001 as it will in orbit, with the station receiver searching. Nothing is heard on S-band, because the transmitter is off, and the team must send the connection test blind, as O1 Chapter 14 says it will. If the team has not written the silent pass into its plan, it finds out here, in a room with the spacecraft on the bench, rather than at three in the morning on the first real pass. The UHF beacon, which carries only the beacon housekeeping report, is checked at the same time through the shielded room's UHF antenna.

*Checks.* The step, telecommand and verification counts were derived twice, by two independent parsers, and agree. ORR line 2 (every LEOP and commissioning card flown end to end, in order, with the real ground segment) is closed for the 30 G steps by the SVT record and for the 17 S steps by the SVT record plus the stimulus configuration record; the 3 O steps go on the list of §13.6 with their first in-orbit check, which is LEOP-005 itself. ORR line 5 (end-to-end data flow from the spacecraft through the station to the archive) is closed only partly by the SVT, because the RF SCOE replaces the station; the RF compatibility test of §13.2 closes the station part, and the two records together answer the line.

*[Source: O1 Table 12.4 lines 2 and 5; analysis/ch13_svt_coverage.py]*

### 13.3.3 Stimuli and their limits

Every S step depends on a piece of support equipment that pretends to be space, and every one of them can make a test pass that would fail in orbit. The solar-array simulator produces the current the card expects but not the variation of a tumbling spacecraft in partial sunlight. The GPS signal simulator produces a clean fix for a scenario that the test engineer chose, so it validates the card's logic and the telemetry path but not the receiver's cold-start time in orbit. A lamp on the Sun sensors steps the mode logic but does not exercise the control loop. The SVT report must therefore name the stimulus used for each S step, its configuration and its version, so that the reviewer can judge what the green tick means. If a GPS signal simulator is not available, the five GPS-dependent steps of LEOP-003 and step 6a of LEOP-006 move from S to O, and the share of LEOP steps first validated in orbit rises from 6 % to 18 % (9 of 50 steps).

*[Source: analysis/ch13_svt_coverage.py variant]*

### 13.3.4 What the SVT finds

Agencies report the same kinds of SVT finding in every programme, and the EOSAT-1 configuration has examples of each kind already recorded in O1 and the simulator history.

- **Timing.** A verification window shorter than the spacecraft's real response. LEOP-007 step 3 notes that the AOCS housekeeping report begins only after one 4 s structure interval; a card that verified within 2 s would fail on hardware and might pass on a fast simulator.
- **On-demand parameters.** Telemetry the flight software publishes only on request. LEOP-007 records that `aocs.wheels_enabled` cannot be read while the AOCS is off, because the on-demand request is refused; a card that read it in step 3 would fail on the spacecraft.
- **Configuration at power-up.** The housekeeping structures enabled at boot (`simulation.yaml default_enabled_sids: [1, 11]`) decide what the first verification can see. A card written against a simulator started with all structures enabled would pass there and fail on the PFM.
- **Ground configuration.** Demodulator settings, frame lengths, spacecraft identifiers and virtual channels that differ between the station, the gateway and the database.

Each finding is raised as an anomaly report against the product that is wrong (Chapter 14): a card change, a database change or a ground configuration change. None is fixed in the room by editing the card and rerunning; the change goes through configuration control and the card is rerun under its new version.

## 13.4 Mission simulations on hardware

Once the SVT has shown that the cards work one at a time, mission simulations show that the team can fly a stretch of the mission with them. GEVS makes these the responsibility of the mission operations manager and asks that operators take part from the early stages [GEVS §2.9.2]. O1 Chapter 13 §13.4 describes simulation campaigns on the software simulator: their kinds, the simulation team, the design of scenarios and the handling of findings. This section is about the few simulations that are worth running on the PFM.

A simulation on the PFM costs integration-room time, keeps the flight hardware powered for hours and cannot inject most failures, so it is reserved for questions only the hardware can answer. Three are worth the cost on EOSAT-1.

1. **A day in the life.** Twenty-four hours of routine operations compressed into a working day: the planning products for a day are generated, uplinked as time-tagged commands at pass times taken from the real pass predictions, and executed by the PFM between simulated passes, with the playback of stored telemetry at the next pass. This is the only test that checks the on-board schedule, the storage and playback, and the ground's accounting of what was stored, together, on the flight software.
2. **LEOP in real time.** The LEOP cards flown in order with real pass gaps, the team on its LEOP rota, and the transmitter-hold rule in force. This repeats part of the SVT but tests the team's rhythm, handovers and voice loops (O1 Chapter 5) rather than the cards.
3. **Selected contingencies.** The contingencies whose detection depends on real hardware behaviour and that can be triggered safely: a transponder switch-over after the command-loss timer (shortened under an AIT configuration for the test), a reboot of the on-board computer, a load shed triggered by lowering the solar-array simulator output. Failures that would stress flight hardware (an over-current, a battery cell short) stay on the simulator.

The software simulator carries the rest of the campaign. It runs the same database and command routing and can inject any of the failures in its catalogue (`failure_manager`), so every contingency card is exercised there at least once (O1 Table 12.4 line 3). The difference between the two kinds of simulation is what they validate: the simulator validates the team and the cards against a model; the PFM validates them against the spacecraft. A campaign that uses only the simulator leaves the model's errors in place; one that uses only the PFM cannot afford enough scenarios.

## 13.5 Software-upload rehearsal

Flight software that might change in flight must have its upload demonstrated from the control centre before flight [GSFC-STD-1000, rule 1.43]. On EOSAT-1 that means the application image: the memory map gives the on-board computer two application slots, `app_a` (active) and `app_b` (redundant and upload target), each 512 KiB, and the boot ROMs are read-only (`memory/memory_map.yaml`). The image is loaded with the memory-load telecommand (TC[6,2], `MEM_LOAD`), checked with the memory-check telecommand (TC[6,9], `MEM_CHECK`), and selected at the next boot. S7, *Flight Software*, owns the flight software's verification and the load procedure; V1 owns the rehearsal on the PFM.

The rehearsal starts with arithmetic, because a full image upload on a 4000 bit/s uplink is not a one-pass activity. Each memory-load packet carries a block of image data plus the packet header (6 bytes), the PUS telecommand secondary header (5 bytes), the memory identifier and start address (5 bytes, from the command definition) and the packet error control field (2 bytes). The packet travels in a TC transfer frame with 7 bytes of overhead (header and frame error control), and the frame is encoded into a communications link transmission unit (CLTU): a 16-bit start sequence, BCH codewords that each carry 7 bytes of frame in 8 bytes, and a 64-bit tail sequence [CCSDS-231].

**Worked example 13.3: how long is a full image upload?**

*Inputs.* Image slot 524 288 bytes (512 KiB, `memory_map.yaml app_b`); TC rate 4000 bit/s (`ttc.yaml tc_uplink_rate_bps`); 200 bytes of image data per packet `[ASSUMPTION]`; overheads as above; pass durations from the 48 h propagation of Worked example 13.1; 80 % of each pass usable for upload `[ASSUMPTION: acquisition, verification and margin take the rest]`.

*Method.* Packet = 200 + 18 = 218 bytes; frame = 218 + 7 = 225 bytes; codewords = ⌈225/7⌉ = 33; CLTU = 2 + 33 × 8 + 8 = 274 bytes. Efficiency = 200/274. Number of packets = ⌈524 288/200⌉. Upload time = packets × 274 × 8 / 4000. Script: `analysis/ch13_upload.py`.

*Result.* The efficiency is 0.730; 2622 packets take 1437 s, 23.95 min of continuous uplink. The mean pass over all five stations is 441.9 s, of which 353.5 s is usable, so the upload spans 4.07 passes' worth of usable time, which means five passes in practice. Raising the data block to 400 bytes per packet improves the efficiency to 0.803 and cuts the upload to 1306 s, 3.69 passes, which is still four passes.

*Checks.* The efficiency was computed as a byte ratio and as the product of the per-layer ratios, and the two agree. The mean pass length from the propagation, 441.9 s, agrees with the 448 s quoted in `ttc.yaml` from the simulator's longer contact statistics to within 1.5 %.

*[Source: analysis/ch13_upload.py; memory/memory_map.yaml; commands/tc_catalog.yaml MEM_LOAD, MEM_CHECK; CCSDS 231.0-B-4 §5.2]*

The arithmetic decides the shape of the rehearsal. The upload must be resumable across passes, so the procedure loads in segments, each followed by a memory check, and records the last verified address at the end of every pass. The memory-check command carries a 16-bit length field, so a single check can cover at most 65 535 bytes; a natural segment is 32 KiB, giving 16 checks over the slot. The rehearsal therefore includes at least one deliberate pass break mid-segment, so that the resumption is shown, and one deliberately corrupted segment (sent with a wrong block, not a fault in the spacecraft), so that the check failure and the re-send are shown.

The abort criteria are written before the rehearsal: stop if a memory check fails twice on the same segment, if any load is acknowledged with an error report, if the active slot `app_a` is addressed by any load (the procedure must make this impossible, and the rehearsal shows the MCS refuses it), or if the bus voltage or temperature limits of the AIT limit set are crossed. The rehearsal ends with a boot into the uploaded image, a check that the reported image identifier and checksum match the ground's, and a boot back into the original image, so that the spacecraft ships with the image the AIT campaign tested.

## 13.6 What only orbit can validate

Some things cannot be validated before launch, however good the test programme. AIT owes operations a written list of them, each with the reason it could not be validated on the ground and the first in-orbit activity that validates it. O1 Chapter 13 §13.2.3 names three classes for the simulator: the radio link with a real station, long-term thermal and power behaviour, and unit behaviour outside the data sheet. The hardware tests of this book narrow each class but do not remove it. Table 13.4 is the EOSAT-1 list as AIT closes.

**Table 13.4** — What remains unvalidated at EOSAT-1's launch, why, and its first in-orbit check.

| Item | Why it cannot be validated on the ground | Ground evidence that bounds it | First in-orbit check (O1 card) |
|---|---|---|---|
| Rate damping and Sun hold | Needs free rotation in the real geomagnetic field and real sunlight | Magnetometer and magnetorquer polarity tests (Ch. 11); mode logic stepped in SVT; simulator runs | LEOP-005 |
| Wing deployment in zero g at orbital temperature | Off-loading rig is an approximation; one cold deployment at most | Ambient deployments before and after environment (Ch. 12) | LEOP-004 |
| Real RF link with real Doppler, pointing and interference | Compatibility test uses set levels and synthetic Doppler | RF compatibility test (§13.2); link budget | LEOP-001 first pass; COM-006 link verification |
| GPS cold start and orbit solution | GPS signal simulator replaces the sky | SVT with simulator scenario | LEOP-006 step 6a, LEOP-003 |
| Thermal behaviour over many orbits | TVAC and thermal balance cover set cases, not the orbit sequence | Thermal balance correlation (Ch. 10, S2) | COM-002; routine trending |
| Power generation and battery behaviour over the year | Ground tests use a simulator for the array | Array I–V and illumination tests; power budget | LEOP-004 margin estimate; COM-001 |
| Star tracker in real sky, imager first light, cooler settling in orbit | No representative sky or scene; cooler in TVAC only at plateau temperatures | Unit tests, TVAC functional tests | COM-003, COM-010, COM-012 |
| Propulsion thrust and specific impulse | No firing of the integrated thruster, which would need an iodine-compatible vacuum facility | Supplier acceptance firing (S5); on the spacecraft, reservoir heater, power-unit housekeeping and neutraliser selection with the grids off | First arcs in commissioning (NOM-013, NOM-004) |
| Residual magnetic dipole in orbit | Ground measurement in a quiet site, not on orbit | Dipole measurement (Ch. 11) | AOCS commissioning residuals |
| The three LEOP-005 steps classed O | As above | SVT for the rest of the card | LEOP-005 |

*[Source: O1 Chapter 13 §13.2.3; this book, Chapters 10 to 12; analysis/ch13_svt_coverage.py]*

The list is part of the hand-over package of Chapter 15. Its value to the operations team is practical: every line is a place where the first in-orbit execution of a card is also the final step of a verification, and the team should fly it with that in mind, with the ground evidence at hand for comparison.

---

## Summary

| Topic | Key points |
|---|---|
| End-to-end tests | Compatibility tests and mission simulations (GEVS §2.9); SVTs in which operations fly their own products on the flight spacecraft (ECSS-E-ST-70C) |
| RF compatibility | Every rung, four levels from strongest to threshold, Doppler offsets of both signs and a ramp; acquisition timed from a cold start |
| EOSAT-1 Doppler | 52.06 kHz and 790.7 Hz/s on the downlink, 47.92 kHz and 727.8 Hz/s on the uplink; test set-points ±53 kHz, 800 Hz/s and ±48 kHz, 750 Hz/s |
| EOSAT-1 levels | Weakest operational levels 30.1 to 48.5 dB above threshold, so threshold points need deliberate attenuation; 60 test points, 5.2 h |
| BER demonstration | Zero errors in −ln(1 − CL)/p bits; 2.996 × 10⁵ bits for 10⁻⁵ at 95 % |
| SVT of LEOP cards | 50 steps: 30 as flown, 17 with stimuli, 3 orbit only; closes ORR line 2, and line 5 together with the compatibility test |
| Software upload | 512 KiB image at 4000 bit/s takes 23.95 min, five passes; segmented, resumable, checked in 32 KiB blocks |
| Finding | V1-DR-16: four uplink baselines (manual, S8, planning file, simulator constant) spread over 35.5 dB; one budget and a measured receiver threshold needed |
| Orbit only | A written list, each item with its ground evidence and first in-orbit card, handed to operations |

---

## Problems

1. **Doppler at Svalbard.** Using the EOSAT-1 TLE and the Svalbard station of `ground_stations.yaml`, compute the largest Doppler shift and Doppler rate on the 2200 MHz downlink over 48 h. Compare with the closed-form overhead-pass values at the 5° mask and at closest approach, and explain the sign of the difference.

2. **Uplink offsets.** Without propagating again, derive the uplink Doppler maximum from the downlink result of Problem 1 and the two frequencies. What uplink test offset would you set, rounded up to the next kilohertz?

3. **The HIGH rung at 10°.** Design the test points that show the 128 kbit/s rung closes at 10° elevation at the poorest station. Give the C/N0 at that geometry, the threshold C/N0, and the attenuation the RF SCOE must add to go from the first to the second.

4. **Demonstration time.** How many bits, and how many seconds at LOW, are needed to demonstrate a decoded bit error rate of 10⁻⁶ with 95 % confidence and no errors? Check your answer with the exact binomial expression.

5. **Upload with larger packets.** Repeat Worked example 13.3 with 400 bytes of image data per packet. Give the CLTU length, the efficiency, the upload time and the number of passes. What limits a further increase in packet size?

6. **Closed form.** Derive $\ddot{\rho} = v^2 R/(r h)$ at closest approach of an overhead pass and evaluate the Doppler rate at 2200 MHz for EOSAT-1's configured orbit.

7. **No GPS simulator.** A team has no GPS signal simulator for its SVT. Recount Table 13.3 and give the percentage of LEOP steps first validated in orbit. Which ORR line is affected, and what would you put in the hand-over list?

8. **What end-to-end finds.** O1 Chapter 13 §13.2.2 gives three kinds of fault that an end-to-end test finds and unit tests do not. For each, describe how it would show itself in the EOSAT-1 SVT, which product would be changed, and which test record would show the change was effective.

9. **Upload rehearsal plan.** Write the outline of the EOSAT-1 software-upload rehearsal: segments, checks, the planned pass break, the corrupted segment, the abort criteria and the final configuration. Justify the segment size.

### Answers to numerical problems

1. 52.02 kHz and 790.7 Hz/s at Svalbard (overall maximum shift 52.06 kHz at Iqaluit); closed form 51.48 kHz and 766.6 Hz/s; the propagated values are higher because the TLE's mean orbit radius (6873.4 km) is below the configured 6884 km.
2. 52.06 kHz × 2025/2200 = 47.92 kHz; set ±48 kHz.
3. 84.8 dBHz at 10° at Troll; threshold 54.7 dBHz; 30.1 dB of added attenuation.
4. 2.996 × 10⁶ bits; 187.2 s at 16 kbit/s.
5. CLTU 498 bytes; efficiency 0.803; 1306 s; 3.69 passes of usable time, four passes.
6. 766.6 Hz/s.
7. 9 of 50 steps, 18 %.

**Answer outlines for the discussion problems.**

8. O1 §13.2.2 names a frequency entered with the wrong offset, a database field whose byte order differs from the flight software's, and a report that the archive drops because it was never declared. In the SVT the first appears as a failure to acquire or lock at the expected frequency (fix the station configuration; evidence: the RF compatibility test rerun with the corrected value); the second as a parameter with an absurd value or a command rejected by the flight software (fix the database; evidence: the card step rerun and the database change record); the third as a gap in the archive or a missing trend after the pass (fix the archive declaration; evidence: the archive record for a repeated pass).
9. Segments of 32 KiB (the largest power-of-two block the uint16 length of the memory check covers), so 16 segments for 512 KiB, each followed by a memory check and a recorded checkpoint; a planned pass break inside a segment to show the resumption; one deliberately corrupted segment to show the check failure and the re-send; abort criteria (repeated check failure of a segment, loss of the boot image's integrity, battery below the LEOP threshold); final configuration: image checksum verified against the as-built list, boot pointer unchanged until the switch-over is commanded, and the switch-over and fallback demonstrated. The segment size balances the number of checks against the data lost when a pass ends mid-segment.


---

## References

1. NASA Goddard Space Flight Center, *General Environmental Verification Standard (GEVS) for GSFC Flight Programs and Projects*, GSFC-STD-7000B, 28 April 2021, §1.7.1, §1.8, §2.9 and Appendix B. [https://standards.nasa.gov/sites/default/files/standards/GSFC/B/0/gsfc-std-7000b_signature_cycle_04_28_2021_fixed_links.pdf](https://standards.nasa.gov/sites/default/files/standards/GSFC/B/0/gsfc-std-7000b_signature_cycle_04_28_2021_fixed_links.pdf)
2. NASA Goddard Space Flight Center, *Rules for the Design, Development, Verification, and Operation of Flight Systems*, GSFC-STD-1000 Rev. I, 19 August 2025, rules 1.08 and 1.43. [https://standards.nasa.gov/standard/GSFC/GSFC-STD-1000](https://standards.nasa.gov/standard/GSFC/GSFC-STD-1000)
3. ECSS, *Space engineering — Ground systems and operations*, ECSS-E-ST-70C, 31 July 2008, clause 5.4. [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
4. ECSS, *Space engineering — Radio frequency and modulation*, ECSS-E-ST-50-05C Rev.2, 4 October 2011. [https://ecss.nl/standard/ecss-e-st-50-05c-rev2-radio-frequency-and-modulation-4-october-2011/](https://ecss.nl/standard/ecss-e-st-50-05c-rev2-radio-frequency-and-modulation-4-october-2011/)
5. CCSDS, *Radio Frequency and Modulation Systems — Part 1: Earth Stations and Spacecraft*, CCSDS 401.0-B-32, October 2021. [https://ccsds.org/wp-content/uploads/gravity_forms/5-448e85c647331d9cbaf66c096458bdd5/2025/01//401x0b32.pdf](https://ccsds.org/wp-content/uploads/gravity_forms/5-448e85c647331d9cbaf66c096458bdd5/2025/01//401x0b32.pdf)
6. CCSDS, *TM Space Data Link Protocol*, CCSDS 132.0-B-3, October 2021. [https://ccsds.org/Pubs/132x0b3.pdf](https://ccsds.org/Pubs/132x0b3.pdf)
7. CCSDS, *Space Packet Protocol*, CCSDS 133.0-B-2, June 2020. [https://ccsds.org/Pubs/133x0b2e2.pdf](https://ccsds.org/Pubs/133x0b2e2.pdf)
8. CCSDS, *TC Synchronization and Channel Coding*, CCSDS 231.0-B-4, July 2021, §5.2. [https://public.ccsds.org/Pubs/231x0b4e1.pdf](https://public.ccsds.org/Pubs/231x0b4e1.pdf)
9. Space Exploration Technologies Corp., *Rideshare Payload User's Guide*, Version 11, August 2026, §9.5.2. [https://storage.googleapis.com/rideshare-static/Rideshare_Payload_Users_Guide.pdf](https://storage.googleapis.com/rideshare-static/Rideshare_Payload_Users_Guide.pdf)
10. EnduroSat, *S-Band Transceiver* (product page). [https://www.endurosat.com/products/s-band-transceiver/](https://www.endurosat.com/products/s-band-transceiver/)
11. Newland, F., *Spacecraft Mission Operations*, open textbook (CC BY 4.0), 2027, Chapters 12–14.
