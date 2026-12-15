# Chapter 15 — Licensing Interface and Hand-over to Operations

> **Recommended background.** ITU-R, *Handbook on Small Satellites* [ITU_HBSS], on filing procedures and service selection; ISED, CPC-2-6-02, *Procedure for the Submission of Applications for Spectrum Licences for Space Stations* [ISED_CPC]; the ITU Radio Regulations [ITU_RR], Article 21 (Section V) for power flux-density limits. Licensing procedure, filings and export control are the subject of L1, *Space Law, Licensing and Export*; operations are the subject of O1, *Spacecraft Mission Operations*. This chapter covers the RF engineer's side of both interfaces.

The statements about licensing, filing and spectrum rules in this chapter are covered by the notice at the front of this book: they give the author's understanding on the date of writing and must be checked with the authority concerned.

The radio engineer's last two customers are a regulator and an operations team. The regulator needs a small set of numbers describing what the spacecraft will radiate (where, how strongly, in what bandwidth and towards whom) and needs them to be true, because the licence that results is a legal authorisation of exactly those emissions. The operations team needs a different set: what the telemetry indicators mean, what values to expect on a normal pass, what thresholds signal trouble, and how to bring the radio into service after launch. Both sets come from the same design and test data, and both go wrong in the same way, when a number is copied by hand from one document into another and the two drift apart. This chapter assembles both data sets for EOSAT-1 from the configuration and the analysis of the previous chapters, computes the power flux-density the regulator will check, and finds three places where the operations data set and the configuration disagree.

## Learning outcomes

By the end of this chapter, you will be able to:

1. Assemble the RF technical data that a licence application and an ITU filing need: frequencies, necessary bandwidths, powers, antenna patterns, and power flux-density at the Earth's surface.
2. Compute power flux-density at the Earth's surface and compare it with the limit of RR Table 21-4.
3. Produce the RF section of the spacecraft user manual and the parameters operations needs: RSSI definition, margins, calibrations and FDIR thresholds.
4. Plan in-orbit RF commissioning and the first contact.

---

## 15.1 From design data to licence data

### 15.1.1 Who files what

A spacecraft's radio frequencies are authorised twice. Nationally, the administration of the country responsible for the spacecraft issues a licence for the space station to transmit; in Canada that is Innovation, Science and Economic Development Canada (ISED), following the procedure of CPC-2-6-02 [ISED_CPC]. Internationally, the same administration files the frequency assignments with the ITU Radiocommunication Bureau, so that they are recorded in the Master International Frequency Register and other administrations can coordinate with them [ITU_RR, ITU_HBSS]. Only the administration can file. Under ISED's procedure the operator prepares the filing and enters it in the ITU's electronic submission system, under an account obtained through ISED, and ISED sends it to the ITU; the filing may precede the licence application by up to six months, and the applicant bears the ITU's cost-recovery charge once the filing has been sent [ISED_CPC; TO BE CONFIRMED against CPC-2-6-02 Issue 7, section 5.2]. The ITU's small-satellite pages collect the provisions written for short missions, including Resolution 32 (WRC-19) on short-duration missions [ITU_SMALLSAT]; ISED's procedure does not mention that resolution, so whether a Canadian mission can be filed that way is a question for ISED [TO BE CONFIRMED with ISED's satellite coordination group]. L1 treats the sequence, the timelines and the legal content; this section lists what the RF engineer supplies.

*[Source: ISED CPC-2-6-02 Issue 7; ITU-R Handbook on Small Satellites, 2023]*

### 15.1.2 The RF technical data

The data a filing needs follow the characteristics listed in Appendix 4 of the Radio Regulations, and an administration's application form asks for the same items in its own layout [ITU_RR, ISED_CPC]. For each transmitter and receiver on the spacecraft:

1. **Frequencies**: assigned centre frequency of each channel, and the band in which it lies.
2. **Necessary bandwidth and class of emission**: the emission designator of RR Appendix 1, whose first four characters encode the necessary bandwidth (3K11 for 3.11 kHz, 49K8 for 49.8 kHz, 99K5 for 99.5 kHz) and whose remaining characters describe the modulation and the information carried. L1 derives the full designators for EOSAT-1 as 3K11G1D, 49K8G1D and 99K5G1D, filing the full raised-cosine width $(1+\alpha)R_s$ as the conservative choice; the 99 % power bandwidths of Chapter 2 are 2.69, 43.0 and 86.0 kHz.
3. **Power**: the maximum power supplied to the antenna, and the maximum power density (in W/Hz, averaged over the worst 4 kHz for the space services below 15 GHz), for each emission.
4. **Antenna**: maximum gain, the radiation pattern or a reference pattern, polarisation, and pointing.
5. **Orbit**: altitude, inclination, number of spacecraft, and the period during which transmissions occur.
6. **Earth stations**: the stations that will communicate with the spacecraft, their locations, antenna gain and receiving system noise temperature.
7. **Compliance data**: the power flux-density at the Earth's surface, compared with Article 21, and coordination information where required.

The RF engineer owns items 1 to 4 and 7. They are already in the design: the frequencies in `ttc.yaml`, the necessary bandwidths in Chapter 4 (3.11, 49.76 and 99.51 kHz, NUMBERS S1), the power in `ttc.yaml` and the PA levels of Chapter 7, the pattern in Chapters 10 and 11. The point of this section is that they should flow into the application from the same source as everything else.

### 15.1.3 One source for every copy

Figure 15.1 shows the flow this book proposes. The configuration files are the single source of truth; the RF data sheet of Appendix B is generated from them by a script (`analysis/b_datasheet.py`), and the licence data, the user manual and the mission control system's database are generated or checked against that data sheet. A changed frequency, power or rate then changes every document at once. The alternative, a licence application typed from a design report, a user manual typed from the licence, and an MCS database typed from the manual, produces the drift that Section 15.3 finds in EOSAT-1's own operations data.

![Figure 15.1](figures/out/fig_s8_15_1_dataflow.png)

**Figure 15.1** — Data flow from the RF configuration and test results, through the generated RF data sheet, to the licence data, the operations data set and the mission control system.

*[Source: schematic, `figures/scripts/fig_s8_15_1_dataflow.py`]*

---

## 15.2 Power flux-density at the Earth

### 15.2.1 Why there is a limit

The bands EOSAT-1 uses for its downlink, 2200–2290 MHz, are shared with terrestrial fixed and mobile services. A terrestrial receiver's antenna points at the horizon, and a spacecraft passing overhead illuminates it through its sidelobes, from many directions, every orbit. To protect terrestrial services, Article 21 of the Radio Regulations limits the power flux-density (PFD) that a space station may produce at the Earth's surface, as a function of the angle of arrival above the horizontal plane. For 2200–2300 MHz, Table 21-4 sets the limit, in a 4 kHz reference bandwidth, at −154 dB(W/m²) for angles of arrival up to 5°, rising by 0.5 dB per degree to −144 dB(W/m²) at 25°, and −144 dB(W/m²) above 25° [ITU_RR, No. 21.16 and Table 21-4]. The limit is lower at low angles because that is where terrestrial antennas look.

*[Source: ITU Radio Regulations, Edition of 2024, Article 21, No. 21.16 and Table 21-4, as verified in L1's SOURCES (ITU-RR-24)]*

### 15.2.2 The calculation

A spacecraft with EIRP $P_{EIRP}$ at slant range $d$ produces a flux density $P_{EIRP}/(4\pi d^2)$ at the ground, spread over its occupied bandwidth. For a signal with a square-root raised-cosine spectrum, the flat top of the power spectral density has the value $P/R_s$ per hertz, where $R_s$ is the channel symbol rate. The power in the worst 4 kHz is therefore the total power if the occupied bandwidth is under 4 kHz, and $P \times 4000/R_s$ otherwise:

$$PFD_{4\,kHz} = P_{EIRP} - 10\log_{10}(4\pi d^2) + 10\log_{10}\left(\min\left(1, \frac{4000}{R_s}\right)\right)\ \mathrm{dB(W/m^2)}$$

The spreading term $10\log_{10}(4\pi d^2)$ is 125.19 dB at nadir ($d$ = 513 km) and 137.48 dB at 5° elevation ($d$ = 2110.8 km). The elevation angle of the spacecraft seen from the ground is the angle of arrival in Table 21-4. The PFD falls as the spacecraft descends towards the horizon, while the limit falls faster below 25°; the worst case therefore has to be found by sweeping the elevation.

### 15.2.3 Worked example 15.1: EOSAT-1's PFD against Table 21-4

**Inputs.** EIRP 6.0 dBW at NOMINAL 2.0 W RF (`ttc.yaml` `eirp_dbw` 3.0 + `sc_gain_dbi` 3.0, with `pa_ref_power_w` 2.0); EIRP at the other PA levels 3.0 dBW (1.0 W) and 10.0 dBW (5.0 W); coded channel symbol rates 2304, 36 856 and 73 713 sym/s (NUMBERS S1 method); altitude 513 km, spherical Earth of 6371 km (`orbit.yaml`); Table 21-4 as above.

**Method.** Compute $PFD_{4\,kHz}$ from 5° to 90° in 0.5° steps for each rung, subtract the limit, and find the largest excess. The power cap that brings each rung into compliance is the NOMINAL power reduced by that excess. Compare with L1's independent computation (L1 NUMBERS H3). Script: `analysis/ch15_pfd.py`.

**Result.** Table 15.1 and Figure 15.2.

**Table 15.1** — EOSAT-1 S-band downlink PFD at NOMINAL 2.0 W against RR Table 21-4 (4 kHz reference bandwidth).

| Rung | PFD at nadir (dBW/m²) | PFD at 5° (dBW/m²) | Worst excess over limit (dB) | Excess at 5° (dB) | Compliant RF power | Excess at 5.0 W (dB) |
|---|---|---|---|---|---|---|
| SAFE (1 kbit/s) | −119.2 | −131.5 | 24.8 at nadir | 22.5 | 6.6 mW (8.2 dBm) | 28.8 |
| LOW (16 kbit/s) | −128.8 | −141.1 | 15.2 at nadir | 12.9 | 60.8 mW (17.8 dBm) | 19.2 |
| HIGH (128 kbit/s) | −131.8 | −144.1 | 12.2 at nadir | 9.9 | 121.6 mW (20.8 dBm) | 16.1 |

*[Source: `analysis/ch15_pfd.py`]*

![Figure 15.2](figures/out/fig_s8_15_2_pfd.png)

**Figure 15.2** — PFD in the worst 4 kHz against elevation for the three rungs at NOMINAL power, with the RR Table 21-4 limit. Every rung exceeds the limit at every elevation.

*[Source: `analysis/ch15_pfd.py`; figure `figures/scripts/fig_s8_15_2_pfd.py`]*

As configured, the S-band downlink exceeds the Article 21 limit on every rung, by 12.2 dB on HIGH, 15.2 dB on LOW and 24.8 dB on SAFE, with the worst excess at nadir where the limit is −144 dB(W/m²) and the range is shortest. The SAFE rung is the worst because its whole power falls inside 4 kHz; the higher rungs spread theirs over a wider bandwidth, so less of it falls in any 4 kHz. At the 5.0 W level the worst excess is 28.8 dB. In the 1 MHz reference bandwidth used for other purposes the PFD at nadir is −119.2 dB(W/m²) for every rung, because all three occupied bandwidths are narrower than 1 MHz.

**Sanity check.** By hand at nadir: $6.0 - 125.19 = -119.2$ dB(W/m²) for SAFE, against −144, an excess of 24.8 dB; for LOW, add $10\log_{10}(4000/36\,856) = -9.6$ dB. The $R_s < 4$ kHz limiting case (SAFE) correctly applies no bandwidth reduction. L1's independent calculation gives 12.2, 15.2 and 24.8 dB (L1 NUMBERS H3), agreeing to 0.03 dB; its LOW cap of 60.4 mW differs from this chapter's 60.8 mW only by the rounding of the excess to 0.1 dB before the cap was computed.

**Design-review finding S8-DR-21 (shared with L1, E-5; register in Appendix F).** EOSAT-1's S-band downlink exceeds RR Table 21-4 at NOMINAL power on all three rungs, by up to 24.8 dB, and by up to 28.8 dB at the 5.0 W level. An ISED application must show compliance with Article 21 [ISED_CPC], so the configuration as it stands could not be licensed. The series baseline lists this finding with L1 and S8 as owners. The link is so far from power-limited that compliance costs no capability. Options:

- **(a) Power cap per rung.** Limit the RF power to 6.6 mW on SAFE, 60.8 mW on LOW and 121.6 mW on HIGH. The worst-case margins at Troll and 5° fall to 23.7, 21.3 and 13.8 dB, all still large. This is L1's proposed extension E-5. Its hardware consequence is a PA that can go that low: the EnduroSat reference part is adjustable from 24 to 33 dBm in 1 dB steps [ES_SBAND], so its lowest setting, 251 mW, is still 15.8 dB above the SAFE cap, 6.2 dB above the LOW cap and 3.2 dB above the HIGH cap. A switched attenuator of about 16 dB after the PA, or a radio with a wider control range, is needed.
- **(b) Spread the low rungs.** Raise the channel symbol rate of SAFE and LOW (a lower code rate, or direct-sequence spreading) so that the power falls over a wider bandwidth. Spreading SAFE to the channel symbol rate of HIGH (73 713 sym/s) would remove 12.7 dB of its 24.8 dB excess at no cost in power, at the price of a ground modem configuration the five stations may not all offer.
- **(c) Both**, with the cap set per rung after spreading.

Two other findings reduce the HIGH rung's margin and should be counted before the cap is fixed: Chapter 5's corrected Reed–Solomon coding gain (3.43 dB instead of the configured 6.0 dB, S8-DR-07) takes 2.56 dB, leaving 11.3 dB at Troll and 5° after the cap, and the diplexer loss missing from E4 (S8-DR-17) takes about another 0.9 dB. The link still closes with about 10 dB. The recommendation is (a) with a fixed attenuator step, because it changes neither the waveform nor the ground segment; the margins it leaves are larger than most CubeSat links ever have. The 5.0 W level should be withdrawn in any case (Chapter 7, S8-DR-08). The author's ruling is needed jointly with L1 (L1 open question Q2).

**Verification.** The PFD is verified by analysis from the measured EIRP (Chapter 14) and the measured pattern, at every PA level and rung the flight software allows. The flight software's parameter table must not allow a level above the cap; that is checked by review of design and in the end-to-end test.

### 15.2.4 The UHF beacon

The beacon's PFD at nadir is −125.2 dB(W/m²) for 1 W into 0 dBi, all within 4 kHz since its coded rate is 2.3 ksym/s (Problem 15.1). Table 21-4 contains no limit for 435–438 MHz, and the band is allocated to the amateur-satellite service on the conditions discussed under the beacon-band finding (E12, Chapter 2). Whether the beacon belongs in that band at all is the more important question for the licence, and it is L1's to answer.

---

## 15.3 The RF user manual and the operations data set

### 15.3.1 What operations needs

O1 describes how an operations team uses link indicators: lock states, received signal strength, $E_b/N_0$, margin and bit error rate, each judged against a predicted profile rather than a fixed number. The RF engineer provides the predictions and the definitions. A minimum RF operations data set contains:

1. the definition of every RF telemetry parameter: what is measured, where, in what units, with what calibration and accuracy;
2. predicted values against elevation for each station and rung, at each PA level the operators may command;
3. limits and thresholds, each with its reason, and the on-board or ground rule that uses it;
4. station configuration for each rung (symbol rate, modulation, coding, frame length, polarisation, Doppler pre-compensation);
5. the commissioning tests and their expected results.

For EOSAT-1, items 1 to 3 live in `ttc.yaml`, `rfsim.yaml`, `mcs/limits.yaml`, manual 05 and the commissioning card COM-006. The rest of this section checks them against each other.

### 15.3.2 What RSSI means

The received signal strength indicator (RSSI) is the most quoted and least defined number in small-spacecraft operations. It can mean the power at the receiver's input connector, the power at the antenna terminals, the output of a detector somewhere in the IF chain calibrated to read input power, or something else again. A threshold on RSSI is meaningful only with a definition.

The EOSAT-1 simulator computes RSSI (parameter 0x0502) as $P_{EIRP} - L_{FS} + 30$ dBm (`ttc_basic.py`): the EIRP minus free-space loss, with no receiving antenna gain. That is the power an isotropic 0 dBi antenna would deliver at the station, not the power at the station's receiver input. At NOMINAL power it is −117.5 dBm at zenith, −122.7 dBm at 30° and −129.8 dBm at 5°, which reproduces O1 Table 10.5 (about −118, −123 and −130 dBm). A 9 m dish has 43.7 dBi at 2200 MHz (aperture efficiency 0.55 `[ASSUMPTION]`), so the power at its LNA input is −73.8 dBm at zenith and −86.0 dBm at 5°, some 44 dB higher. The ground's AGC reading (0x051A) is defined in `rfsim.yaml` as RSSI + 60 dB.

**Design-review finding S8-DR-22.** The thresholds in the EOSAT-1 data set were written for a different definition of RSSI from the one the telemetry carries. Three thresholds are affected (Figure 15.3):

- `ttc.yaml` `cmd_loss_rssi_threshold_dbm` = −105 dBm, the "RSSI degradation" rule of manual 05 §8, is 12.5 dB above the strongest RSSI any pass can produce (−117.5 dBm at zenith), so the condition "rssi < −105 dBm" is true on every pass. The file notes that no on-board rule uses the threshold, but the manual's failure table tells operators to switch to the low rate when it is crossed.
- Manual 05 §7 calls RSSI below −100 dBm "marginal". Every nominal pass is below it.
- `rfsim.yaml` sets the AGC yellow-low limit at −66 dB with the comment "weaker than any nominal pass at NOMINAL power". With AGC = RSSI + 60, −66 dB corresponds to an RSSI of −126 dBm, which a nominal pass crosses below 16.5° elevation. Every pass therefore goes yellow near its start and end, and the red-low limit of −70 dB sits 0.2 dB below the nominal 5° value, inside the 0.5 dB noise the simulator adds to RSSI.

Options: (a) keep the isotropic definition, which is station-independent and convenient for planning, and rewrite the thresholds in its terms: a degradation threshold set a stated number of decibels below the predicted profile, rather than at a fixed level, and AGC limits set below the 5° prediction (−69.8 dB) with a margin for noise; (b) redefine RSSI as the power at the station's LNA input, which matches the −100 and −105 dBm figures' magnitude but makes it station-dependent (the 7.3 m Troll antenna and the 13 m Inuvik antenna differ by 5 dB) and puts a station parameter into a spacecraft telemetry definition. The recommendation is (a), together with the change O1 already practises: judge RSSI against the predicted profile instead of a fixed floor. Analysis: `analysis/ch15_ops_dataset.py`.

![Figure 15.3](figures/out/fig_s8_15_3_rssi_agc.png)

**Figure 15.3** — RSSI against elevation as the EOSAT-1 telemetry defines it (EIRP − FSPL + 30 dBm, NOMINAL power), with the thresholds of `ttc.yaml`, manual 05 and `rfsim.yaml`. The −105 and −100 dBm thresholds lie above every nominal value; the AGC yellow-low limit is crossed below 16.5°.

*[Source: `analysis/ch15_ops_dataset.py`; figure `figures/scripts/fig_s8_15_3_rssi_agc.py`]*

### 15.3.3 Predicted margins

The margins operators read come from the link budget of Chapter 3, evaluated per station, rung and elevation. Table 15.2 gives them for the five stations at the four elevations the operations cards use.

**Table 15.2** — Downlink margin (dB) at NOMINAL 2.0 W, by station, rung and elevation.

| Station | SAFE 5° | SAFE 90° | LOW 5° | LOW 10° | LOW 30° | LOW 90° | HIGH 5° | HIGH 10° | HIGH 30° | HIGH 90° |
|---|---|---|---|---|---|---|---|---|---|---|
| Iqaluit | 50.1 | 66.2 | 38.0 | 42.2 | 49.0 | 54.2 | 27.5 | 31.7 | 38.5 | 43.6 |
| Troll | 48.6 | 64.7 | 36.5 | 40.7 | 47.5 | 52.7 | 26.0 | 30.2 | 37.0 | 42.1 |
| Svalbard | 51.6 | 67.7 | 39.5 | 43.7 | 50.5 | 55.7 | 29.0 | 33.2 | 40.0 | 45.1 |
| Inuvik | 52.1 | 68.2 | 40.0 | 44.2 | 51.0 | 56.2 | 29.5 | 33.7 | 40.5 | 45.6 |
| O'Higgins | 50.1 | 66.2 | 38.0 | 42.2 | 49.0 | 54.2 | 27.5 | 31.7 | 38.5 | 43.6 |

*[Source: `analysis/ch15_ops_dataset.py`; inputs `ttc.yaml`, `planning/ground_stations.yaml`, `orbit.yaml`]*

The 5° values reproduce NUMBERS N2 and manual 05 §3.2; the HIGH values at 10° reproduce manual 05 §5.3 (for example 31.6 dB at Iqaluit and 30.1 dB at Troll, against 31.7 and 30.2 dB here, the 0.1 dB difference being the 6378 km Earth radius the simulator's tool uses). The 26.0 dB worst case is HIGH at Troll at 5°. The table uses the configured coding gains; with Chapter 5's corrected Reed–Solomon gain (S8-DR-07) every HIGH entry is 2.56 dB lower, and the operations data set should carry whichever value the author rules.

**Design-review finding S8-DR-23.** The margin table printed in commissioning card COM-006 ("re-measured 2026-07-29") is 0.7 to 1.2 dB higher than Table 15.2 and manual 05 at every point compared: HIGH at Troll reads 26.7, 38.0 and 43.3 dB at 5°, 30° and 90°, against 26.0, 37.0 and 42.1 dB computed; SAFE at Troll reads 49.3 and 65.8 dB against 48.6 and 64.7 dB. The card's header says the table was produced by the simulator's own link-budget tool against the shipped `ttc.yaml`, so it was most probably generated before a later configuration change (the card mentions the 2026-11-28 EIRP correction in its text but not in its table). The difference is far below anything that would affect a GO/NO-GO decision, since the card's thresholds are 3 and 6 dB against margins of tens of decibels, but a commissioning card whose baselines disagree with the manual by a decibel invites a false anomaly report on the first pass. Options: (a) regenerate the card's table from `tools/link_budget_ladder.py` at the current configuration, and add a test that fails when the two diverge; (b) replace the printed table with a reference to the generated operations data set. The recommendation is (a) now and (b) at the next card revision.

### 15.3.4 Calibration and accuracy

Each RF telemetry value has an accuracy the operator should know. The transmitter's output power telemetry is usually a detector reading calibrated at one temperature, accurate to a decibel or two; the PA temperature is a thermistor near, not on, the transistor; the receiver's RSSI on board (if the radio reports one) is an AGC voltage converted through a calibration curve measured in the sensitivity test of Chapter 14. The data set states, for each, the calibration source (the test report and its date) and the accuracy, so that an operator seeing a 1 dB change can tell whether it is a measurement or a symptom.

---

## 15.4 First contact and RF commissioning

### 15.4.1 Before launch

The RF items in the launch readiness checklist are: the licence and filing in place with the as-built data; the station configuration files for the SAFE and LOW rungs loaded and tested in the compatibility test of Chapter 14; the UHF beacon frequency, modulation and a recorded SID 11 file published to the amateur community; predicted Doppler profiles for the first passes from the launch provider's injection state; and the RF inhibits and timers verified by the tests of Chapter 14 (§14.4.4), with three independent inhibits counted on each transmitter (Chapter 1, §1.3.5; finding S8-DR-25 for the beacon after separation). The CubeSat Design Specification sets waits of 30 minutes for deployables and 45 minutes for the first RF transmission after deployment [CDS]. The series baseline records that EOSAT-1's first transmission, 31.67 min after separation as configured, comes 13.33 min before that wait ends, finding V2-DR-16, owned by V2, *Launch Interfaces and Procurement*, and V1 (EOSAT1_SERIES_BASELINE.md).

The launch provider's guide has to be read beside the specification, because it can be the stricter of the two for an S-band emitter. The rideshare guide of the series baseline launch tabulates a minimum turn-on delay against EIRP and separation velocity, forbids transmission while the spacecraft is attached, and keeps transmitters centred in six windows between 2206.0 and 2387.5 MHz off until the end of the upper stage's mission, usually at least an hour after the first deployment. V2 Chapter 10 works these for EOSAT-1: the table gives delays of seconds, so the 45-minute wait binds, and the 2200.0 MHz carrier lies below the lowest window. The second result depends on the frequency plan. A downlink moved inside the band to cure finding S8-DR-02, to 2205.0 MHz for example, sits less than 1 MHz below the first window and has to be rechecked against the guide before the plan is filed [TO BE CONFIRMED against the SpaceX Rideshare Payload User's Guide, current version, transmitter turn-on tables].

### 15.4.2 The first contact

O1's card LEOP-001 flies the first acquisition. The spacecraft wakes in its bootloader with only the computer and the always-on receiver powered (`ttc_rx`), and the S-band transmitter off. The first uplink is sent blind into the predicted window; the spacecraft answers on the SAFE rung, 1 kbit/s BPSK, so the station's demodulator is configured for 1 kBd before AOS. After the application image boots and beacon mode is cleared, the card steps to LOW and the demodulator is reconfigured to 16 kBd (manual 05 §7). The RF engineer's contribution to this card is the station configuration for both rungs and the predicted levels: at the 5° start of a Troll pass, SAFE closes with 48.6 dB at NOMINAL power.

The first contact is also when the spacecraft is most likely to be in an unplanned attitude, with antennas not yet in their final state. Manual 05 §2.3 describes the patches as deployable by burn wire, and the HIGH rung is gated on deployment; Chapter 9 and finding S8-DR-01 discuss whether the burn wire belongs to the UHF dipole instead. If the patches were stowed with a gain of −10 dBi in the station direction `[ASSUMPTION]`, 13 dB below the 3 dBi budget value, the margins at Troll and 5° would still be 35.6 dB on SAFE, 23.5 dB on LOW and 13.0 dB on HIGH (Problem 15.4). The UHF beacon, independent of the S-band chain, is heard by any station in view; its 29.1 dB of margin (NUMBERS N4) is the reason university and amateur stations can confirm the spacecraft is alive before a 9 m dish has had a pass.

### 15.4.3 RF commissioning

O1's commissioning card COM-006 verifies the S-band link on both transponders through two stations, deploys the antenna, steps the ladder to HIGH and compares measured margins with predictions. From the RF side the commissioning tests are the in-orbit counterparts of Chapter 14's ground tests:

1. **Frequency.** The station measures the downlink carrier frequency against its Doppler prediction from the orbit; the residual after Doppler removal is the oscillator's in-orbit offset, to compare with the ±2 ppm specification.
2. **EIRP.** The station's received power against the predicted profile, over several passes and attitudes, gives an in-orbit EIRP and, with attitude data, a coarse pattern check of both patches.
3. **Uplink threshold.** Commanding at reduced station EIRP until the frame acceptance rate falls gives an in-orbit sensitivity estimate, if the station can control its EIRP finely enough; most missions skip this test because the margin is large and the test costs passes.
4. **Rate ladder.** Each rung acquired and decoded, with $E_b/N_0$ reported by the station modem compared with Table 15.2's predicted margins.
5. **Redundancy.** The redundant transponder switched in and verified, then switched back.
6. **Patch switching.** Telemetry received through each patch in turn, confirming the switch logic of E3 and the attitude-dependent coverage of Chapter 11.

Each measured value goes into the operations data set as the in-orbit baseline that replaces the prediction, and the predictions that were wrong by more than their uncertainty are investigated, because a model that was wrong once will be wrong again in a contingency.

---

## 15.5 Lessons from flight

The open literature on small-spacecraft radios in orbit is thinner than one would like, and much of what is known circulates as conference talks rather than papers. Three themes connect the findings of this book with the reports that are published and with the survey of small-spacecraft communications that NASA maintains [NASA_SOA9].

The first is configuration agreement between spacecraft and ground, which Chapter 14's compatibility test exists to check. A spacecraft that transmits correctly but is received by a station configured for the wrong randomiser or frame length looks, from the ground, exactly like a dead spacecraft. The independent UHF beacon, decodable with open software [GRSAT], is the cheapest defence against that ambiguity.

The second is antenna deployment. A deployable that stays stowed changes every pattern and every margin in this book, so EOSAT-1 carries the usual countermeasures: deployment telemetry, a second release circuit, and a commissioning check that distinguishes stowed from deployed (the RSSI improvement manual 05 asks operators to look for).

The third is margin. EOSAT-1 flies far more margin than it needs, and Section 15.2 shows that excess turning into a regulatory problem, and potentially an interference problem for other users, before it turns into a benefit. On-orbit results from high-rate small-spacecraft downlinks, such as the Ka-band nanosatellite link reported by LEVEQUE19 and the X-band link of DEVARAJ19, show the opposite end: links designed close to their limits, with adaptive coding and modulation used to recover margin pass by pass [LEVEQUE19, DEVARAJ19]. EOSAT-1's three-rung ladder is a manual version of the same idea.

---

## 15.6 EOSAT-1 hand-over

### 15.6.1 Worked example 15.2: the RF data sheet for the licence application

**Inputs.** `ttc.yaml`, `rfsim.yaml`, `planning/ground_stations.yaml`, `orbit.yaml`; necessary bandwidths from Chapter 4; PFD from Worked example 15.1; antenna pattern from `[EXTENSION]` E2 and Chapter 11.

**Method.** Extract every licence-relevant value from the configuration; derive the necessary-bandwidth codes; attach the PFD compliance result; mark values that depend on an open design-review finding. The full data sheet is Appendix B, generated by `analysis/b_datasheet.py`.

**Result.** Table 15.3 is the licence extract.

**Table 15.3** — EOSAT-1 RF data for the licence application (extract; full sheet in Appendix B).

| Item | S-band downlink | S-band uplink (receive) | UHF beacon |
|---|---|---|---|
| Centre frequency | 2200.0 MHz | 2025.0 MHz | 437.5 MHz |
| Band (RR Art. 5) | 2200–2290 MHz (carrier on the lower edge, S8-DR-02) | 2025–2110 MHz (same) | 435–438 MHz (E12 open) |
| Modulation / rates | BPSK 1 and 16 kbit/s; QPSK 128 kbit/s | BPSK 4 kbit/s | 1 kbit/s, conv + RS |
| Necessary bandwidth code | 3K11, 49K8, 99K5 | 4 kBd channel | 3K11 class (coded 2.3 ksym/s) |
| Max power to antenna | 2.0 W at NOMINAL (1.0 / 5.0 W levels); caps per S8-DR-21 | — | 1.0 W |
| Max antenna gain | 3.0 dBi budget value; 6.5 dBic boresight (E2) | 3.0 dBi | 0 dBi |
| Polarisation | RHCP (E1) | RHCP (E1) | linear |
| Max EIRP | 6.0 dBW at NOMINAL (9.5 dBW boresight, E2) | — | 0 dBW |
| PFD at nadir, worst 4 kHz | −119.2 (SAFE) / −128.8 / −131.8 dB(W/m²) at 2.0 W | — | −125.2 dB(W/m²) |
| Table 21-4 compliance | not compliant at 2.0 W; compliant with caps 6.6 / 60.8 / 121.6 mW | — | no Table 21-4 limit |
| Receiving system noise temperature | — | 800 K (manual); 649 K (E5) | — |
| Earth stations | Iqaluit, Troll, Svalbard, Inuvik, O'Higgins; G/T 18.5–22.0 dB/K | same; 200 W HPA | university/amateur stations |

*[Source: `analysis/ch15_pfd.py`, `sim/configs/eosat1/`, EOSAT1_EXTENSIONS.md E1, E2, E5, E12]*

Two rows of the table carry open findings besides the PFD. Chapter 2 found that both S-band carriers sit on the lower edges of their allocations, so that half of each emission, 49.8 kHz of the HIGH rung's spectrum, falls below 2200 MHz (S8-DR-02); an application with the configured frequencies would declare an emission partly outside the band it claims, and the channels must move inside before filing. And the beacon's band depends on the eligibility ruling of S8-DR-04. The boresight EIRP in the table is the one a regulator should see: the 3.0 dBi budget value is the gain guaranteed inside each patch's 58.6° cone (E2), but the patch's peak gain is 6.5 dBic, so the maximum EIRP towards the ground is 2.0 W into 6.5 dBi, or 9.5 dBW. The PFD of Worked example 15.1 used the 3.0 dBi budget value, as L1 did. With the peak gain the excess grows by 3.5 dB where the patch boresight points at the ground, which for a nadir-pointing spacecraft is the nadir direction where the excess is already largest. The caps of S8-DR-21 should therefore be computed on the boresight gain, 3.5 dB lower again (Problem 15.6 asks for the recomputation in principle; the finding records it).

**Sanity check.** Every value in the table traces to a configuration key, an extension or a script output. The necessary bandwidths agree with manual 05 §2.4 to 0.05 kHz (NUMBERS S1).

**Verification.** The data sheet is reviewed against the test results of Chapter 14 before submission (review of design, Table 14.2), and re-generated after any configuration change.

### 15.6.2 Worked example 15.3: the operations data set

**Inputs.** Configuration as above; `mcs/limits.yaml`; `rfsim.yaml` `ground_limits`; O1 Table 10.5; COM-006.

**Method.** Compute the predicted RSSI, AGC and margin profiles (`analysis/ch15_ops_dataset.py`), compare with every threshold in the data set, and list disagreements.

**Result.** The RSSI profile runs from −129.8 dBm at 5° to −117.5 dBm at zenith; the AGC profile from −69.8 to −57.5 dB; the margins are those of Table 15.2. The comparison produces findings S8-DR-22 (RSSI and AGC thresholds) and S8-DR-23 (COM-006 table). The data set handed to operations contains Table 15.2, the RSSI and AGC profiles with the definition of Section 15.3.2, the station configurations of Table 14.1, and the thresholds rewritten as offsets below the predicted profile once the author rules on S8-DR-22.

**Sanity check.** The RSSI profile reproduces O1 Table 10.5 to 0.5 dB; the 9 m dish gain of 43.7 dBi at 2200 MHz agrees with the 43.0 dBi at 2025 MHz of NUMBERS N3 once the 0.72 dB frequency ratio ($20\log_{10}(2200/2025)$) is applied.

**Verification.** The operations data set is checked by flying the commissioning cards on the simulator with the new thresholds before launch, and replaced by in-orbit baselines during commissioning.

### 15.6.3 Worked example 15.4: commissioning sequence

**Inputs.** O1 LEOP and commissioning cards (LEOP-001, LEOP-002, LEOP-003, COM-006); the predictions of this chapter.

**Method.** Map each RF commissioning test of Section 15.4.3 to the card that performs it and the prediction it is compared with.

**Result.** Table 15.4.

**Table 15.4** — EOSAT-1 RF commissioning tests, cards and predictions.

| Test | Card | Prediction compared |
|---|---|---|
| First acquisition, SAFE rung | LEOP-001 | SAFE margin 48.6 dB (Troll, 5°) to 68.2 dB (Inuvik, zenith) |
| Move to LOW, demodulator to 16 kBd | LEOP-001 Step 5a | LOW margin 36.5 dB worst; symbol rate 16 kBd on telemetry 0x053B |
| Downlink frequency offset | LEOP-003 (range and Doppler data) | ±2 ppm, ±4.40 kHz at 2200 MHz after Doppler removal |
| Antenna deployment and RSSI improvement | COM-006 | RSSI profile of Figure 15.3; improvement equal to the stowed-to-deployed gain change |
| HIGH rung, DOWNLINK mode, above 10° | COM-006 | HIGH margin 30.2 dB (Troll, 10°) and above |
| Redundant transponder | COM-006 | same margins within 1 dB |
| Patch switching | COM-006 (with S4 attitude) | gain ≥ 3.0 dBi inside each 58.6° cone (E2) |

*[Source: O1 procedures in `sim/configs/eosat1/procedures/`; predictions from `analysis/ch15_ops_dataset.py`]*

**Sanity check.** Each test has a prediction with a number, and each prediction comes from the generated data set rather than from a hand-copied table, which is the lesson of S8-DR-23.

**Verification.** The commissioning report records each measured value against its prediction and closes the RF in-orbit verification items of the verification control document.

---

## Summary

The RF engineer supplies the regulator with frequencies, necessary bandwidths (3K11, 49K8, 99K5 for EOSAT-1's rungs), powers, antenna data and the PFD at the Earth's surface, and supplies operations with definitions, predicted profiles, thresholds and commissioning tests. Both data sets should be generated from the configuration through one RF data sheet. EOSAT-1's S-band downlink exceeds the Article 21 limit of RR Table 21-4 at NOMINAL power on every rung, by 12.2 to 24.8 dB, worst at nadir; power caps of 6.6, 60.8 and 121.6 mW restore compliance and leave at least 13.8 dB of margin, but the reference radio cannot go that low without an attenuator step. The telemetry's RSSI is an isotropic received level (−117.5 dBm at zenith), and the −105 dBm, −100 dBm and AGC thresholds written for another definition trip on every nominal pass. COM-006's margin baselines are 0.7 to 1.2 dB above the manual's. First contact on the SAFE rung closes even with stowed antennas, and the commissioning tests replace each prediction with an in-orbit baseline.

## Problems

**15.1** Compute the PFD at nadir of the 1 W, 0 dBi UHF beacon at 513 km. Its coded symbol rate is 2.3 ksym/s; how much of its power falls in 4 kHz? Does Table 21-4 apply?

**15.2** Write the necessary-bandwidth part of the RR Appendix 1 emission designator for each EOSAT-1 rung from the occupied bandwidths of NUMBERS S1.

**15.3** The telemetry RSSI is −117.5 dBm at zenith. What is the power at the LNA input of a 9 m dish (43.7 dBi)? What isotropic RSSI corresponds to −105 dBm at that LNA input? Can the −105 dBm threshold of `ttc.yaml` ever be met under the simulator's definition?

**15.4** At first contact the S-band patches present −10 dBi towards Troll at 5° elevation. Compute the margin on each rung at NOMINAL power.

**15.5** Compute the HIGH-rung margin at Troll at 30° and compare it with COM-006's 38.0 dB. What is the difference, and is it significant for the card's 3 dB and 6 dB thresholds?

**15.6** An administration questions EOSAT-1's SAFE-rung PFD. What back-off from 2.0 W brings the rung into compliance with Table 21-4 on the 3.0 dBi budget gain, what RF power is that, and what margin remains at Troll at 5°? Explain qualitatively how the answer changes if the regulator uses the 6.5 dBic boresight gain.

### Answers

15.1: −125.2 dB(W/m²); all of it (coded symbol rate below 4 kHz); Table 21-4 has no entry for 435–438 MHz.
15.2: 3K11 (SAFE), 49K8 (LOW), 99K5 (HIGH).
15.3: −73.8 dBm; −148.7 dBm isotropic; no, the isotropic RSSI never exceeds −117.5 dBm, so "rssi < −105 dBm" holds on every pass.
15.4: SAFE 35.6 dB, LOW 23.5 dB, HIGH 13.0 dB.
15.5: 37.0 dB computed; COM-006 is 1.05 dB higher; insignificant against 3 and 6 dB thresholds, but enough to raise a false discrepancy.
15.6: 24.8 dB back-off; 6.6 mW; 23.7 dB margin left. With the boresight gain a further 3.5 dB back-off is needed where boresight points at nadir.

*[Source: `analysis/ch15_problems.py`]*

## References

[CDS] Cal Poly CubeSat Program, *CubeSat Design Specification*, Rev. 14.1, February 2022.
[DEVARAJ19] Devaraj, K. et al., "Planet High Speed Radio: Crossing Gbps from a 3U CubeSat", 33rd AIAA/USU Conference on Small Satellites, 2019.
[ES_SBAND] EnduroSat, "S-Band Transceiver" product page.
[GRSAT] Estévez, D., *gr-satellites documentation*, v5.10.0-git.
[ISED_CPC] ISED, *CPC-2-6-02 — Procedure for the Submission of Applications for Spectrum Licences for Space Stations*, Issue 7, April 2026.
[ITU_HBSS] ITU-R, *Handbook on Small Satellites*, R-HDB-65-2023.
[ITU_RR] ITU, *Radio Regulations*, Edition of 2024.
[ITU_SMALLSAT] ITU-R, "Small Satellites Support" web page.
From this series: V2, *Launch Interfaces and Procurement*, Chapter 10 (rideshare guide turn-on table and blocked windows, finding V2-DR-16).
[LEVEQUE19] Leveque, K. et al., "Unlocking the Next Generation of Nano-Satellite Missions with 320 Mbps Ka-Band Downlink: On-Orbit Results", 33rd AIAA/USU Conference on Small Satellites, 2019.
[NASA_SOA9] NASA S3VI, *State-of-the-Art of Small Spacecraft Technology*, Chapter 9 "Communications", 2026 web edition.
