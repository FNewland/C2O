# Chapter 1 — The Spacecraft Radio: Functions, Requirements and the EOSAT-1 Baseline

A spacecraft that cannot be commanded is lost, and one that cannot report what it is doing is blind to its operators. The radio frequency (RF) subsystem carries both duties, and on a small spacecraft it often carries a third, tracking, for free. This chapter sets out what the radio does, how a mission need becomes a set of RF requirements that can be verified, and how EOSAT-1's two radios answer those requirements. The rest of the book takes each unit of the chain in turn; this chapter draws the map they hang on.

The reader is assumed to have met the link budget at the level of D1, *Concurrent Spacecraft Design*, Chapter 11, and the operations view of the radio in O1, *Spacecraft Mission Operations*, Chapter 10. Where those volumes stop at "the link closes", this one asks what has to be built, analysed and tested so that it does, and keeps doing so for three years in orbit.

## Learning outcomes

By the end of this chapter you will be able to:

1. List the telemetry, tracking and command (TT&C) functions and map each to a unit of the RF chain.
2. Write verifiable RF requirements (frequency, EIRP, G/T, sensitivity, data rate, bit error rate, occupied bandwidth, coverage) and assign a verification method to each.
3. Read the EOSAT-1 RF configuration (`ttc.yaml`, `rfsim.yaml`, `ground_stations.yaml`) and reconstruct its requirement set.
4. Explain why EOSAT-1 carries a second, independent UHF beacon chain, in terms of single points of failure.
5. Count the independent RF inhibits on each transmitter, and separate inhibits from timers and other controls.

---

## 1.1 What the radio does

### 1.1.1 Telecommand, telemetry and tracking

ECSS groups the space-to-ground radio functions under the communication system, whose engineering activities ECSS-E-ST-50 sets out for the whole link: the space segment, the ground segment and the data that cross between them [ECSS_E50]. The handbook ECSS-E-HB-50 gives the guidance that sits behind those requirements [ECSS_HB50]. NASA and the CCSDS use the same three functions under the name TT&C.

**Telecommand** (TC) is the uplink of instructions. A ground station modulates a carrier with coded command frames; the spacecraft receiver acquires the carrier, demodulates the symbols, decodes the frames and passes accepted commands to the on-board computer. The receiver is the one piece of RF hardware that must work before anything else on the spacecraft can be changed, which is why it is normally powered all the time.

**Telemetry** (TM) is the downlink of data: housekeeping parameters that tell the operators the state of every subsystem, stored data played back from memory, payload products, and the verification reports that confirm each command. On EOSAT-1 the same S-band downlink carries all four, at a rate chosen from a ladder of three.

**Tracking** is the measurement of the spacecraft's range, range rate and direction from the ground. A coherent transponder locks its downlink to the received uplink so that the ground can measure two-way Doppler, and turns around a ranging signal so that the ground can time it. A non-coherent transceiver offers only one-way Doppler against its own oscillator. Many small spacecraft carry a GPS receiver and send their position in telemetry, which makes RF tracking a cross-check rather than the primary orbit source. Chapter 2 shows that EOSAT-1's channel pair is not a coherent pair, and Chapter 6 treats transponders and ranging.

### 1.1.2 The RF chain from modem to aperture

Each function maps to units in a chain that runs from the computer interface to the antenna (Figure 1.1).

On the transmit side the **modem** takes transfer frames from the computer, applies the channel coding and pseudo-randomisation, and maps the coded symbols onto a modulated carrier (Chapters 4 and 5). The **power amplifier** (PA) raises the modulated carrier to the transmit power (Chapter 7). A **diplexer** lets transmitter and receiver share one antenna port at their two frequencies while keeping the transmitter's power out of the receiver (Chapter 12). Switches, hybrids, cables and connectors carry the signal to the **antenna**, which turns guided power into a radiated field with a pattern and a polarisation (Chapters 8 to 11).

On the receive side the chain runs backwards: antenna, feed, diplexer, low-noise amplifier, down-conversion, demodulator and decoder (Chapter 6). The receiver also reports what it sees: the received signal strength, the lock state of its carrier and symbol loops, and the count of decoded frames, which become telemetry the operators use to judge the uplink.

Each unit adds something to the link budget. The PA sets the transmit power; the feed takes a little of it away; the antenna gives it a direction. On receive the antenna gain is set against the system noise temperature, of which the first lossy element and the low-noise amplifier contribute most. Chapter 3 builds both budgets line by line from the spacecraft side.

![Figure 1.1](figures/out/fig_s8_01_1_rf_chain.png)

**Figure 1.1** — Functional block diagram of EOSAT-1's two radios. The S-band transceiver (one of a cold-redundant pair) carries telecommand, telemetry and all data through an RF switch to two patches on the ±Z faces; the UHF beacon transmitter carries health telemetry (SID 11) on its own PA and dipole. The receiver and the beacon are fed from the unswitchable `ttc_rx` line; the S-band transmitter and PA from the switchable `ttc_tx` line. Values are read from `subsystems/ttc.yaml` and `subsystems/eps.yaml` by the figure script.

*[Source: sim/configs/eosat1/subsystems/ttc.yaml (`ul_freq_mhz`, `dl_freq_mhz`, `tm_rate_tiers`, `beacon`, `sband_antennas`); subsystems/eps.yaml (`power_lines`, `transponder_*_power_w`); geometry.yaml (`antennas`)]*

### 1.1.3 The radio in the mission: power, data, attitude, thermal

The RF subsystem touches almost every other subsystem, and most of its design problems turn out to be interface problems.

**Power.** On a 6U spacecraft the transmitter is one of the largest switched loads. EOSAT-1's S-band transceiver draws 11 W of DC power while transmitting at its nominal 2.0 W of RF output, so 18.2 % of the DC input leaves as radio power and the rest becomes heat (Section 1.3.3 and Chapter 7). The receiver draws 1.5 W continuously, which over an orbit of 94.49 min is 2.36 Wh, and over a day 36.0 Wh, every day of the mission. Chapter 7 and volume S3, *Spacecraft Power Systems*, take these figures into the energy balance.

**Data.** The downlink rate decides how much of the stored data reaches the ground. EOSAT-1's eleven housekeeping structures generate 1759.4 bit/s of packets, which becomes 2026 bit/s on the channel after Reed–Solomon coding and frame overhead; the 16 kbit/s routine rate carries that at a 12.7 % duty and has the rest of each pass for playback. These are the figures of S7, *Flight Software*, computed from `telemetry/hk_structures.yaml`. The comment in `ttc.yaml` still quotes 1378.5 bit/s, 1588 bit/s and 9.9 %, values that predate the growth of the structures; the rate ladder they justified still holds.

**Attitude.** An antenna's gain depends on direction, so the link depends on where the spacecraft is pointing. A patch that gives 6.5 dBi along its boresight gives much less towards the horizon of its own face. Chapter 3 computes margin against attitude and Chapter 11 decides antenna placement from it; volume S4, *Attitude Determination and Control*, provides the attitude modes and tumble rates.

**Thermal.** Heat from the PA is the radio's main thermal load. At 2.0 W RF from 11 W DC, 9.0 W goes into the TT&C thermal node while the transmitter is on. EOSAT-1's thermal model bills 85 % of the `ttc_tx` line as heat, 9.35 W, within 0.35 W of that figure [EXTENSION E9]. Volume S2, *Spacecraft Thermal Control*, carries the node; Chapter 7 checks the junction temperature against derating rules.

**Software and operations.** The flight software owns the command-loss timer, the transmitter hold and the rate-ladder gates; the operations team owns the ground policies around them. Each RF design decision ends up as a software requirement (volume S7, *Flight Software*) or an operations procedure (O1).

---

## 1.2 From mission need to RF requirements

### 1.2.1 Requirement types and the communication-system activities of ECSS-E-ST-50

A requirement states what the system shall do, with a number, under stated conditions, in a form that can be shown to be met. A useful pattern is: subject, "shall", measurable criterion, condition. "The S-band receiver shall achieve a bit error rate of 10⁻⁵ or better at an input level of −120 dBm, at 4 kbit/s, over the qualification temperature range" can be tested on a bench. "The radio shall be reliable" cannot.

RF requirements fall into a small number of types, each tied to a different verification route.

- **Performance requirements** set a number that the link or a unit must meet: EIRP, G/T, receiver sensitivity, data rate, bit error rate at a stated Eb/N0, coverage over a set of attitudes.
- **Spectrum requirements** come from the licence and from the CCSDS and ITU recommendations: carrier frequency and its tolerance, occupied bandwidth, unwanted emissions, polarisation. These are set outside the project and cannot be traded away.
- **Interface requirements** cover the boundaries with other subsystems: DC power and its supply voltage range, the data interface with the computer, mechanical mounting, thermal interface, connectors.
- **Functional requirements** state behaviours: the receiver shall be powered whenever the spacecraft is; the transmitter shall stay off until a stated time after separation; the spacecraft shall switch to the redundant transceiver after a stated time without a valid command.
- **Environmental and product-assurance requirements** apply the launch, thermal-vacuum, radiation and electromagnetic-compatibility conditions that the unit must survive and still meet its performance.

ECSS-E-ST-50 places the communication-system engineering activities across the project phases: mission analysis of the link in Phase A, the definition of the space and ground link interfaces and their budgets in Phase B, design and verification in Phases C and D, and in-orbit verification at commissioning [ECSS_E50]. The RF engineer's first products are therefore a link budget, a frequency plan and a requirement set, long before any hardware is chosen.

Most RF requirements should be written at the link level first and then allocated. "The HIGH-rate downlink shall close with a positive margin at 10° elevation at every network station" is a link requirement; it allocates to an EIRP for the spacecraft, a G/T for the station, a coding gain for the modem and an elevation policy for operations. The allocation is where the trades happen, and where a single number such as EIRP becomes a chain of PA power, feed loss and antenna gain that different engineers own.

*[Source: ECSS-E-ST-50C Rev.2, Communications, 5 December 2024]*

### 1.2.2 Margin policy for RF budgets

A link budget is a prediction, and every line has an uncertainty. The margin is what remains when the predicted performance is set against the required performance, and the margin policy states how large it must be and how the uncertainties are combined.

The design-control-table method of JPL's *Deep Space Telecommunications Systems Engineering* is the clearest open statement of a statistical margin policy [YUEN82]. Each line of the budget carries a design value with a favourable and an adverse tolerance, which describe the probable uncertainty of that line (measurement error, manufacturing spread, temperature, ageing, modelling) and are not a hidden safety factor. Each line is given a probability distribution, the mean and variance of the margin are the sums of the line means and variances, and the criterion is that the mean margin exceed zero by a stated number of standard deviations: three for command links and two for telemetry and ranging links. Command links get the stricter criterion because a lost command can lose the spacecraft, while a lost telemetry frame is normally played back later.

*[Source: Yuen (ed.), JPL Publication 82-76, Chapter 1, §1.3.1–§1.3.2.3]*

Many small-spacecraft projects use a simpler policy: a fixed design margin, often 3 dB, after all adverse tolerances are stacked at once. A worst-case stack is easy to audit and conservative, sometimes very conservative, because every line rarely reaches its adverse limit together. Chapter 3 computes both for EOSAT-1 and shows how far apart they sit.

This book adopts the following policy for EOSAT-1 [EXTENSION, proposed in `analysis/EXTENSIONS_ch01.md`]:

1. Every link shall close with at least 3 dB of margin after the adverse tolerances of all lines are stacked, at the 5° elevation mask, at the station with the lowest G/T.
2. The telemetry links shall also meet mean − 2σ > 0 dB, and the telecommand link mean − 3σ > 0 dB, by the design-control-table method.
3. A rung that is used only above a ground-policy elevation (the HIGH rung above 10°) is assessed at that elevation for its operational margin and at 5° for information.

The operations team uses its own, simpler thresholds on live passes; O1 gives EOSAT-1's as 3 dB of predicted margin to start a pass activity and 2 dB to continue it (O1, Chapter 10). The design policy has to leave room for those operational thresholds after the uncertainties have been spent.

### 1.2.3 The RF verification matrix

ECSS-E-ST-10-02 defines four verification methods: test (which includes demonstration), analysis (which includes verification by similarity), review of design, and inspection [ECSS_E10_02]. Each requirement is assigned one or more methods and a level (unit, subsystem, spacecraft), and the assignment is recorded in a verification matrix before detailed design begins. NASA practice uses the same four methods with demonstration listed separately.

The method follows from the nature of the requirement and from what can be measured where. Figure 1.2 shows the flow for four of EOSAT-1's requirements.

- A **performance** requirement that a unit can meet on a bench is verified by **test** at unit level: PA output power with a power meter, receiver sensitivity with a calibrated signal generator and a bit-error-rate tester, occupied bandwidth and spurious emissions with a spectrum analyser.
- A **link** requirement, such as a margin at 5° elevation at a named station, cannot be tested in full on the ground: there is no 2111 km test range. It is verified by **analysis** (the budget), with each input to the analysis verified by test at unit level and the whole chain checked end to end by a system-level RF compatibility test with the ground station equipment (Chapter 14).
- A **coverage** requirement over attitudes is verified by **analysis** of patterns measured by **test** on the flight antenna, ideally mounted on a representative structure.
- An **architectural** requirement, such as "the beacon shall not share a PA, antenna or switched power line with the prime chain", is verified by **review of design** and **inspection** of drawings, harness and the failure-mode analysis.

![Figure 1.2](figures/out/fig_s8_01_2_rvm.png)

**Figure 1.2** — From mission need to verification for four EOSAT-1 RF requirements. The requirement column carries the number and the condition; the method column follows the ECSS-E-ST-10-02 methods; the level column names where the evidence is produced.

*[Source: ECSS-E-ST-10-02C Rev.1, Verification, 1 February 2018]*

A requirement that no method can verify is a defect in the requirement set, and the matrix is where it shows up first. "The antenna shall have no nulls" is a typical example: a measured pattern always has a deepest point, and the requirement does not say how deep is too deep or over which directions. The verifiable form states a gain floor over a stated fraction of the sphere, which is how Chapter 11 writes EOSAT-1's coverage requirement.

---

## 1.3 EOSAT-1's radios

### 1.3.1 The S-band prime chain and its rate ladder

EOSAT-1 flies a cold-redundant pair of S-band transceivers, only one of which is powered at a time. The uplink carrier is 2025.0 MHz and the downlink 2200.0 MHz, inside the 2025–2110 MHz Earth-to-space and 2200–2290 MHz space-to-Earth allocations that CCSDS 401 lists for near-Earth missions [CCSDS401]. The two carriers are 175.0 MHz apart, which is what the diplexer has to separate.

The telecommand uplink runs at a fixed 4 kbit/s. The downlink is a ladder of three rungs, each with its own modulation, coding and permission gates (Table 1.1).

**Table 1.1** — EOSAT-1's S-band telemetry rate ladder, from `subsystems/ttc.yaml` `tm_rate_tiers`. Coding gains are the configured values against uncoded BPSK at a bit error rate of 10⁻⁵ (9.6 dB).

| Rung | Information rate | Modulation | Coding | Coding gain | Use |
|---|---|---|---|---|---|
| SAFE | 1 kbit/s | BPSK | conv. r = ½, K = 7 + RS(255,223) | 7.5 dB | Boot-loader and contingency lifeline; not selectable by the rate command |
| LOW | 16 kbit/s | BPSK | conv. r = ½, K = 7 + RS(255,223) | 7.5 dB | Routine operations; safe-mode and FDIR fallback |
| HIGH | 128 kbit/s | QPSK | RS(255,223) | 6.0 dB | Playback and image dumps; needs antenna deployed and downlink mode set; ground policy ≥ 10° elevation |

*[Source: sim/configs/eosat1/subsystems/ttc.yaml `tm_rate_tiers`; manual/05_ttc.md §2.4]*

Each step up the ladder costs margin in proportion to the rate: 10 log₁₀(16) = 12.04 dB from SAFE to LOW and 10 log₁₀(8) = 9.03 dB from LOW to HIGH, plus the 1.5 dB difference in coding gain on the second step. The rates were derived from the data the spacecraft generates. The SAFE rung is below the 2026 bit/s housekeeping channel rate, so it cannot carry routine housekeeping at all; it exists to carry the 28-byte health packet SID 11 every 30 s, which is 7.47 bit/s, with 134 times headroom. LOW clears routine housekeeping at 12.7 % duty. HIGH sends one 4 MiB image in 262.1 s, a schedulable fraction of a pass.

The reference EIRP is 6.0 dBW: 3.0 dBW of RF power at the antenna port, which is 2.0 W rounded to the configuration's 0.1 dB resolution (10 log₁₀ 2.0 = 3.01 dBW), plus 3.0 dBi of patch gain. The PA has three commanded levels, 1.0, 2.0 and 5.0 W, and the simulator scales the EIRP with them, giving 2.99, 6.00 and 9.98 dBW. The 5.0 W level raises a question Chapter 7 answers: on an 11 W DC line it would need 45.5 % DC-to-RF efficiency, well above the 20–35 % the configuration file itself quotes for S-band solid-state amplifiers, and above the 2 W ceiling of the reference transceiver class. The budgets in this book therefore use the nominal 2.0 W level throughout [EXTENSION E9].

Two hemispherical patches, one on the zenith (+Z) face and one on the nadir (−Z) face, give quasi-omnidirectional coverage [CCSDS401 §2.3.5 recommends circular polarisation for the space-to-Earth link, and the patches are circularly polarised by EXTENSION E1]. The configuration credits each with 3.0 dBi in every direction. That value is the best any antenna can achieve uniformly over a hemisphere (Chapter 8), and a real patch exceeds it near its boresight and falls below it towards the edge of its face. Chapter 3 reads 3.0 dBi as the gain guaranteed inside a cone about 59° wide around each boresight [EXTENSION E2] and computes the margin outside that cone from a pattern. The configuration feeds the patches through an RF switch so that each radiates the full transmitter power when selected [EXTENSION E3]; Chapter 11 compares that choice with a splitter.

The ground network is five high-latitude S-band stations with figures of merit G/T from 18.5 dB/K (Troll) to 22.0 dB/K (Inuvik). Chapter 3 shows that every rung closes at the 5° mask at every station, the worst being HIGH at Troll with 26.0 dB of margin. A link with that much margin is not limited by power, so the design questions move elsewhere: to occupied bandwidth (Chapters 2 and 4), PA heat (Chapter 7), coverage in attitude (Chapter 11), electromagnetic compatibility (Chapter 13) and licensing (Chapter 15).

### 1.3.2 The UHF beacon and why it is a separate box

EOSAT-1 also carries a UHF beacon transmitter: a second radio at 437.5 MHz with its own 1.0 W PA, its own deployable tape-spring dipole of 0 dBi, and its own power path. It sends SID 11 at 1 kbit/s, coded with the same concatenated code as the SAFE rung, and nothing else. A university or amateur station with a crossed Yagi of G/T about −8 dB/K can receive it; Chapter 3 computes its margin at 5° as 29.1 dB.

The case for a second radio rests on single points of failure. A single point of failure is a component whose failure alone causes loss of a function. Listing the units a function needs, and asking which of them have no alternative, finds them (Table 1.2).

**Table 1.2** — Single-point-of-failure screen of EOSAT-1's downlink function, with and without the UHF beacon. "Shared" means the component is common to both transceivers of the cold-redundant pair.

| Element | Prime S-band chain | Covered by the cold-redundant pair? | Shared with the UHF beacon? |
|---|---|---|---|
| Modem, receiver, PA inside a transceiver | Needed | Yes (one per unit) | No |
| `ttc_tx` switched power line and its switch | Needed for downlink | No (shared) | No (beacon on `ttc_rx`) |
| RF switch, diplexer interconnect, coax | Needed | No (shared unless cross-strapped) | No |
| Patch antennas and their release | Needed | No (shared) | No (separate dipole) |
| Transmitter enable logic and auto-off hold | Needed | No (one software function) | No (separate beacon enable) |
| On-board computer producing SID 11 | Needed | No | Yes |
| `ttc_rx` unswitchable line | Needed for uplink | No | Yes |

*[Source: sim/configs/eosat1/subsystems/ttc.yaml (two-transmitter ruling R2, `beacon.eps_line`); subsystems/eps.yaml `power_lines`; manual/05_ttc.md §2.1–§2.3]*

Cold redundancy protects against a failure inside one transceiver, but not against the elements the two units share: the switched power line, the RF switch and cabling, the antennas, and the software that enables the transmitter. A failure in any of those silences the S-band downlink however many transceivers are fitted. The beacon shares none of them. Its remaining common elements with the prime chain are the computer, which must be alive for either radio to say anything useful, and the unswitchable line, which is protected by design because no command can switch it off.

NASA's survey of small-spacecraft communications describes UHF as the band most CubeSats use for low-rate TT&C, with a wide choice of flight radios and of ground stations able to receive them [NASA_SOA9]. The beacon also serves the first days of the mission. Before the operations team has a 9 m dish on a pass, a university station, an amateur or a volunteer network such as SatNOGS can hear a UHF beacon and confirm that the spacecraft is alive and roughly where the orbit prediction says it is.

The beacon brings its own questions. Its 437.5 MHz channel sits in the 435–438 MHz amateur-satellite segment, which an Earth-observation mission with a commercial or institutional operator does not normally qualify for; Chapter 2 treats the eligibility rule and the space-operation alternatives. Its first transmission, 31.67 minutes after separation in the simulator's sequence, comes 13.33 minutes earlier than the 45-minute wait of the CubeSat Design Specification allows [CDS]; O1 (Chapters 2 and 14) records that deviation, and volumes V1 and V2 own the finding as V2-DR-16 (Section 1.3.5). Both are recorded here because the RF engineer supplies the data the decisions need.

### 1.3.3 The power arrangement: always-on receiver, switched transmitter

The receiver is fed from `ttc_rx`, an unswitchable line that is on whenever the spacecraft has power. The transmitter and PA are fed from `ttc_tx`, a switchable line that is off by default and is commanded on after acquisition of signal. After the last accepted telecommand an auto-off hold of 300 s runs; if no further command arrives, the transmitter and PA are switched off to save energy while the receiver stays on. The beacon is billed to `ttc_rx` with a standby draw of 0.2 W and 1.8 W while keying.

This arrangement buys commandability at a fixed energy cost. The receiver line's 1.5 W, which the power sizing splits into 1.2 W for the S-band receiver and about 0.3 W for the UHF radio's standby, costs 36.0 Wh per day whether or not a station is in view. The transmitter, at 5 W (LOW and SAFE, reduced PA level) or 11 W (nominal PA level), costs energy only while it is on. The beacon's keying is short: a 28-byte packet at 1 kbit/s is a 0.224 s burst every 30 s, a duty of 0.747 %, so the beacon averages 0.212 W including its 0.2 W standby draw.

The arrangement also has a failure mode. Because the receiver can never be switched off by command, a receiver that latches up or babbles on the unswitchable line can be cleared only by a power cycle the spacecraft performs on its own (an over-current trip or a watchdog-driven reset). Chapter 6 discusses the protection a receiver on such a line needs, and volume S3 the line's over-current protection.

The cold-redundant pair adds one more piece of logic. If the spacecraft accepts no valid telecommand for 24 h, the on-board command-loss timer switches to the other transceiver, and keeps switching every 24 h until a command is accepted. The timer protects against a failed receiver that the ground cannot otherwise diagnose, at the cost of up to a day of silence before it acts.

### Worked example 1.1 — Reconstructing EOSAT-1's RF requirement set

**Task.** Write EOSAT-1's top-level RF requirements from the configuration, and assign a verification method and level to each.

**Inputs.** `subsystems/ttc.yaml`: `ul_freq_mhz` 2025.0, `dl_freq_mhz` 2200.0, `tm_rate_tiers` (Table 1.1), `tc_uplink_rate_bps` 4000, `eirp_dbw` 3.0, `pa_ref_power_w` 2.0, `sc_gain_dbi` 3.0, `required_eb_n0_db` 9.6, `cmd_loss_switch_timeout_s` 86 400, `beacon` block; `subsystems/eps.yaml`: `transponder_power_w` 5, `transponder_hi_power_w` 11, `transponder_rx_power_w` 1.5, `power_lines`; `rfsim.yaml`: `rrc_rolloff` 0.35; `planning/ground_stations.yaml`: station G/T; manual/05_ttc.md §2.2 (300 s transmitter hold) and §3.1 (uplink figures). Script: `analysis/ch01_requirements_table.py`.

**Method.** Each configured value is read as the design response to a requirement. For each, write the requirement in the form subject–shall–number–condition, using the configured value as the requirement where it is a spectrum or interface constraint, and a rounded, achievable bound where it is a performance figure that carries margin. Assign the ECSS-E-ST-10-02 method by asking whether the quantity can be measured on the unit, only on the assembled spacecraft, or only by computation.

**Result.** Table 1.3.

**Table 1.3** — EOSAT-1 top-level RF requirements reconstructed from the configuration. Methods: T test, A analysis, R review of design, I inspection. Levels: U unit, S spacecraft.

| ID | Requirement | Basis in the configuration | Method | Level |
|---|---|---|---|---|
| RF-01 | The S-band downlink carrier shall be 2200.0 MHz, within the licensed tolerance. | `dl_freq_mhz` | T | U, S |
| RF-02 | The S-band uplink receiver shall operate at 2025.0 MHz. | `ul_freq_mhz` | T | U |
| RF-03 | The downlink shall provide 1, 16 and 128 kbit/s rungs with the modulation and coding of Table 1.1. | `tm_rate_tiers` | T, R | U, S |
| RF-04 | The telecommand receiver shall decode 4 kbit/s commands. | `tc_uplink_rate_bps` | T | U, S |
| RF-05 | The PA shall deliver 2.0 W (33 dBm) ± the licensed tolerance at its nominal level, at the transceiver output port. | `pa_ref_power_w`, `eirp_dbw` | T | U |
| RF-06 | The spacecraft EIRP at the nominal PA level shall be at least 6.0 dBW within the coverage cone of each patch. | `eirp_dbw` + `sc_gain_dbi` | A (from T of PA, feed and pattern) | S |
| RF-07 | Each downlink rung shall close with the margin of the policy in §1.2.2 at the 5° mask at every network station. | `required_eb_n0_db`, coding gains, station G/T | A | S |
| RF-08 | The receiver shall achieve BER ≤ 10⁻⁵ at 4 kbit/s at an input level of −120 dBm or lower. | manual §3.1 uplink figures; Chapter 3 | T | U |
| RF-09 | The occupied bandwidth of each rung shall not exceed the value in the licence (3.11 / 49.76 / 99.51 kHz for SRRC α = 0.35). | `rrc_rolloff`, rung rates | T | U, S |
| RF-10 | Spurious emissions shall be at least 60 dB below the carrier. | CCSDS 401 §2.4.16 | T | U, S |
| RF-11 | The receiver shall be powered from the unswitchable `ttc_rx` line whenever the spacecraft is powered. | `power_lines.ttc_rx: true` | R, I, T | S |
| RF-12 | The transmitter shall be switched off 300 s after the last accepted telecommand unless re-enabled. | manual §2.2 | T | S |
| RF-13 | The spacecraft shall switch to the other transceiver after 24 h without a valid telecommand, and every 24 h thereafter. | `cmd_loss_switch_timeout_s` | T | S |
| RF-14 | Transceiver DC power shall not exceed 1.5 W receiving and 11 W transmitting at the nominal level. | `eps.yaml` | T | U |
| RF-15 | The UHF beacon shall transmit SID 11 at 437.5 MHz, 1 kbit/s, 1.0 W, from a PA, antenna and power path not shared with the S-band chain. | `beacon` block | T, R, I | U, S |
| RF-16 | The beacon link shall close with the margin of §1.2.2 at the 5° mask to a station of G/T −8 dB/K. | `beacon.gs_g_t_db` | A | S |

*[Source: analysis/ch01_requirements_table.py output; sim/configs/eosat1/subsystems/ttc.yaml, eps.yaml, rfsim.yaml; manual/05_ttc.md]*

**Sanity check.** Three tests catch most errors in such a table. First, every requirement should name a number and a condition; RF-06 initially read "EIRP shall be 6.0 dBW", which is true only inside the coverage cone, so the condition was added. Second, every number should be traceable to one source: the occupied bandwidths in RF-09 are recomputed in Chapter 2 from the rung rates and match the manual's 3.1, 49.8 and 99.5 kHz. Third, every requirement should have a method that can produce evidence: RF-07 cannot be tested in full on the ground, so it is verified by analysis whose inputs (RF-05, RF-06, the pattern, the coding gains) are each verified by test. A margin requirement with no tested inputs would be an unsupported analysis.

Writing the requirements also surfaced four items that the configuration leaves open. The meaning of 3.0 dBi needed a coverage condition (RF-06; finding S8-DR-15). The 5.0 W PA level has no requirement, because no 2 W-class transceiver can meet it on 11 W (Chapter 7, finding S8-DR-08). The receiver sensitivity in RF-08 is not configured at all and comes from the uplink analysis in Chapter 3. And the antenna release step needs its own requirement, which the next paragraph discusses.

### 1.3.4 Design-review finding: what does the burn wire release?

The flight manual describes both S-band patches as stowed for launch and released by a burn wire after the 30-minute separation timer, with deployment confirmed by an RSSI improvement and microswitch telemetry; the HIGH rung is gated on the deployment flag (`antenna_deployed`). The geometry file places the patches on the ±Z face panels at z = ±0.183 m, the faces of the 0.366 m long axis of the bus, and treats them as hemispherical radiators on those faces.

**S8-DR-01 — Deployable S-band patches.** Body-mounted patches are the usual practice on CubeSats because a patch needs its ground plane, which the face panel provides, and has nothing to unfold. The deployable element on a CubeSat is normally the UHF wire antenna, which is stowed around the body and released by a burn wire or thermal knife (Chapter 9) [ES_UHFANT; ISIS_ANT]. A deployable patch adds a hinge, a release mechanism and a failure mode to the prime chain, and puts a single point of failure in front of the HIGH rung.

Options:

1. Keep deployable patches as configured, and add requirements for the release mechanism, its redundancy and its verification (deployment test, release margin) to the RF requirement set.
2. Treat the patches as body-mounted and the burn wire as releasing the UHF dipole; keep `antenna_deployed` as the flag that the beacon antenna is out, and gate HIGH on a commissioning flag set after the first successful dump test.
3. As option 2, but remove the HIGH gate on deployment altogether, since body-mounted patches need no release.

Analysis behind the finding: the link does not need deployment to close. Chapter 3 shows 26.0 dB of HIGH margin at the worst station and elevation with the configured gain, and 13.0 dB even towards the body's equatorial belt with the extension E2 pattern model; Chapter 11 examines that belt with patterns computed on the 6U body. This book follows option 2 in the antenna chapters, and states it wherever it matters; the decision rests with the author and is open question Q1 of the plan.

### 1.3.5 RF inhibits and silence timers

A transmitter that radiates inside a dispenser or beside a launch vehicle is a hazard to the launcher and to the other passengers, so the launch interface constrains the radio before it constrains anything else. The RF engineer does not own the inhibit design (V2, *Launch Interfaces and Procurement*, does, with S3 for the switches), but supplies the list of emitters, their power and their power paths, and must be able to count the inhibits on each.

**The rules.** The CubeSat Design Specification asks for three independent RF inhibits, defines an inhibit as a physical device between a power source and a hazard, and states that a timer is not an independent inhibit [CDS]. It also sets two waits after deployment from the dispenser: 30 minutes before any deployable is released and 45 minutes before any RF transmission. The launch provider's user guide adds its own turn-on table, a minimum delay that depends on the transmitter's EIRP and the separation velocity, and forbids any transmission while the spacecraft is integrated to launch-vehicle hardware. V2 Chapter 10 works both documents for EOSAT-1; where two documents bind the same behaviour, the stricter governs.

**Counting for EOSAT-1.** The series inhibit chain has three separation switches on the −Z rail feet, actuated by the dispenser: SW-A and SW-B in series in the positive line downstream of the junction of battery and array, SW-C in the common return, and the remove-before-flight pin in series with all three (series baseline; V2 extension X2 as corrected by finding V2-DR-12). Both transmitters draw from the bus behind those switches. Table 1.4 counts what stands between the power sources and each emitter.

**Table 1.4** — What holds each EOSAT-1 transmitter silent, before and after separation. Only physical devices between a power source and the emitter count as inhibits; software-commanded switches and timers are controls.

| | S-band transmitter and PA | UHF beacon |
|---|---|---|
| Power line | `ttc_tx`, switchable, off by default | `ttc_rx`, unswitchable |
| Inhibits while in the dispenser | SW-A, SW-B, SW-C | SW-A, SW-B, SW-C |
| Independent inhibits (counting rule) | 3 | 3 |
| Controls after the switches close | `ttc_tx` line switch (commanded on by the on-board computer); PA enable; separation timer | separation timer and beacon enable in the boot loader |
| Physical switch still open between separation and first transmission | one, software-commanded | none |

*[Source: series baseline, inhibit chain; V2 Chapter 10 (minimal cut sets of the RF path); `subsystems/eps.yaml` `power_lines`; `subsystems/ttc.yaml` `beacon.eps_line`]*

In the dispenser both emitters sit behind the same three switches, so the count is three for each and the specification is met. The difference appears when the switches close. From that moment the S-band transmitter is still behind a line switch that is off until commanded, while the beacon sits on a line that no command can switch. Between separation and the end of the wait, the beacon's silence rests on the boot loader's timer and enable logic and on nothing else.

**S8-DR-25 — The beacon's silence after separation rests on software alone.** The beacon is billed to the unswitchable `ttc_rx` line so that no command can silence the lifeline (Section 1.3.2). The same choice means that no physical switch stands between the bus and the beacon's PA once the separation switches have closed. The counting rule is satisfied, because the three inhibits it counts are those that hold while the spacecraft is in the dispenser. The exposure is the period after separation: a software fault or a reset that keyed the beacon early would defeat the 45-minute wait with a single failure. The configured sequence already transmits early by design (finding V2-DR-16, below), so the wait is not met in the nominal case either.

Options:

1. Accept the arrangement. State in the launch interface control document that the three inhibits protect the integrated and ascent phases, and that the post-separation wait is held by a timer, which is a control. Show the launch provider the turn-on table result (4.5 s for the 1.0 W beacon at 1.5 m/s, from the turn-on table in V2 Chapter 10) so that the consequence of an early key-up is known.
2. Feed the beacon's PA, and only its PA, through a latching switch that the timer closes once and that no later command opens. The beacon keeps its immunity to being commanded off, and its silence after separation gains a physical device.
3. Hold the beacon PA off with a hardware delay started by the separation switches, independent of the on-board computer.

No option is chosen here. The decision belongs to V2 and S3 with the author; this book supplies the emitter data of Table 1.4 and Appendix B, and Chapter 14 lists the tests that verify whichever arrangement is flown.

**The timing as configured.** The simulator's separation sequence runs an 1800 s timer, releases the antenna, and starts the beacon after the sequence's power-up, deployment and confirmation steps: 1800 + 30 + 60 + 10 = 1900 s, 31.67 min after separation (V2 NUMBERS H4b, from the state durations of `manual/09_leop.md` §3.1). The release at 30 min meets the 30-minute rule with no margin. The first transmission comes 13.33 min before the 45-minute rule allows. The series treats this as design-review finding V2-DR-16, owned by V2 and V1 and taught from the operations side in O1; this volume uses V2's figure and does not restate the finding under an S8 identifier. Chapter 9 computes the deployment energy on the same timeline, and Chapter 15 carries the item into the launch readiness checklist.

---

## 1.4 Reading the rest of the book

The book follows the RF chain and the project lifecycle together.

**Part I (Chapters 1–3)** sets the frame: requirements (this chapter), spectrum and the frequency plan (Chapter 2), and the link budget from the spacecraft side (Chapter 3). These are Phase A and B products.

**Part II (Chapters 4–7)** works through the transceiver: modulation (Chapter 4), channel coding and framing as on-board functions (Chapter 5), receiver and transceiver architectures including software-defined radios (Chapter 6), and the power amplifier with its heat (Chapter 7).

**Part III (Chapters 8–11)** treats antennas: fundamentals (Chapter 8), wire and deployable antennas (Chapter 9), patches, helices, horns, arrays and reflectarrays (Chapter 10), and accommodation on the body, where coverage is decided (Chapter 11).

**Part IV (Chapters 12–15)** completes the chain and hands it over: feeds and matching (Chapter 12), electromagnetic compatibility (Chapter 13), RF verification from unit to compatibility test (Chapter 14), and the licensing interface and hand-over to operations (Chapter 15).

Each chapter works at least one example on EOSAT-1 with inputs traced to `sim/configs/eosat1/` or to the volume's extensions file, and every computed number comes from a script in the volume's `analysis/` folder. Where the analysis finds a problem in the baseline, the chapter presents it as a design-review finding, as Section 1.3.4 did, with the options and the analysis behind it, and leaves the configured value unchanged. The ground-side physics (noise at the station, demodulation, synchronisation and decoding) belongs to O2, *Signals from Orbit*; this book stops at the spacecraft's antenna aperture on the downlink and starts there on the uplink.

---

## 1.5 Verification of this chapter's results

The numbers in this chapter are read from the configuration or derived from it by `analysis/ch01_requirements_table.py`, which imports no simulator code. Each derived number has an independent check, recorded in `analysis/NUMBERS_ch01.md`: the housekeeping generation of 1759.4 bit/s, summed from `hk_structures.yaml`, reproduces S7's figure by the same method, and the 1588 bit/s of the `ttc.yaml` comment is reproduced from that comment's own 1378.5 bit/s and recorded as stale; the beacon's 0.0134 W keying average reproduces the comment's 0.013 W; the 262.1 s image dump reproduces the comment's 262.1 s; the configured EIRP of 6.0 dBW differs from the exact 10 log₁₀ 2.0 + 3.0 by 0.010 dB, which is the configuration's rounding; and the TLE period of 94.49 min sits 0.25 min below the 94.74 min of a circular orbit at 513 km on a spherical Earth, the difference D3 explains between the mean geodetic altitude and the Brouwer semi-major axis. The requirement table itself is verified by review: each line names its source key, and Chapter 14 turns it into the test plan.

## Summary

The spacecraft radio receives commands, transmits telemetry and, if coherent, supports tracking. Each function maps to units in a chain from modem to aperture, and each unit contributes a line to the link budget. RF requirements are written at link level and allocated to units; performance, spectrum, interface, functional and environmental requirements each have their natural verification method, and a margin requirement is verified by an analysis whose inputs are verified by test.

EOSAT-1 flies a cold-redundant S-band transceiver pair at 2025.0/2200.0 MHz with a three-rung downlink ladder (1, 16 and 128 kbit/s) and a separate 437.5 MHz UHF beacon. The beacon shares no power switch, PA, antenna or transmitter-enable logic with the prime chain, so it survives the failures that cold redundancy cannot cover. Writing the requirement set from the configuration exposed the meaning of the 3.0 dBi gain, the unachievable 5.0 W PA level, the missing receiver sensitivity and the question of what the burn wire releases (S8-DR-01). Both transmitters sit behind the three separation switches of the series inhibit chain; after separation the beacon, on its unswitchable line, is held silent by a timer alone (S8-DR-25), and the configured sequence transmits 13.33 minutes before the 45-minute wait ends (V2-DR-16).

## Problems

**1.1** A 3U CubeSat will carry a UHF transceiver at 436 MHz, 9.6 kbit/s GMSK, 1 W, to a university station with G/T −10 dB/K. Write three RF requirements for it (one performance, one spectrum, one functional) in subject–shall–number–condition form, and give the verification method and level of each. *Answer: for example "The transmitter shall deliver 30 dBm ± 1 dB at the antenna port over −20 to +50 °C" (T, unit); "The occupied bandwidth shall not exceed 20 kHz" (T, unit); "The transmitter shall remain off for at least 45 min after separation" (T and R, spacecraft).*

**1.2** Identify the requirement that cannot be verified in this list, and rewrite it: (a) the receiver shall achieve BER 10⁻⁵ at −118 dBm; (b) the downlink shall have adequate margin; (c) the PA shall deliver 33 dBm ± 0.5 dB; (d) spurious emissions shall be at least 60 dB below the carrier. *Answer: (b); for example "the downlink shall close with ≥ 3 dB of worst-case margin at 5° elevation at the station of lowest G/T".*

**1.3** A 6U mission has one S-band transceiver feeding one nadir patch, with no beacon. List its single points of failure for the downlink function, and state which ones a second transceiver in cold redundancy removes. *Answer: transceiver (removed by redundancy), switched power line, coax, patch, transmitter-enable logic, computer (not removed).*

**1.4** Redo Table 1.3 for the UHF beacon alone: write at least five requirements with their basis in the `beacon:` block of `ttc.yaml` and their methods. Compute the beacon's keying duty and its orbit-average DC power. *Answer: duty 0.747 %; average 0.212 W including the 0.2 W standby.*

**1.5** Classify the verification method (T, A, R, I) for: (a) the beacon dipole's length; (b) EIRP towards a station at 5° elevation; (c) receiver sensitivity; (d) the receiver's power line being unswitchable; (e) the margin of the HIGH rung at Troll at 10°. *Answer: (a) I; (b) A from T of inputs; (c) T; (d) R and I, with a T of the line state; (e) A.*

**1.6** For each of the O1 cards CTG-003 (TTC link loss recovery), CTG-014 (BER anomaly), CTG-019 (no telemetry at pass start), CTG-020 (ground station antenna failure) and EMG-004 (loss of communication), name the spacecraft RF unit or units whose failure the card exercises, and the unit the card rules out first. *Answer: CTG-019 and CTG-020 rule out the ground first; CTG-003 exercises the transmitter enable and power line; CTG-014 the modem, coding and link margin; EMG-004 the receiver, the command-loss timer and the redundant transceiver.*

**1.7** The receiver draws 1.5 W continuously. Compute the energy per orbit (94.49 min) and per day, and the fraction of a 100 Wh battery that one orbit's receiver energy represents. *Answer: 2.36 Wh per orbit, 36.0 Wh per day; 2.4 % of the battery per orbit.*

**1.8** The PA's three commanded levels are 1.0, 2.0 and 5.0 W. Compute the EIRP at each level with the 3.0 dBi patch, and the DC-to-RF efficiency each implies if the transmitter draws 11 W DC. Which level is not credible for a solid-state S-band PA, and why? *Answer: 2.99, 6.00 and 9.98 dBW; 9.1, 18.2 and 45.5 %; the 5.0 W level, which exceeds the 20–35 % efficiency range of S-band SSPAs and the 2 W rating of the reference transceiver class.*

## References

[CCSDS401] CCSDS 401.0-B-32, *Radio Frequency and Modulation Systems — Part 1*, 2021.
[CDS] Cal Poly, *CubeSat Design Specification*, Rev. 14.1, 2022.
[ECSS_E10_02] ECSS-E-ST-10-02C Rev.1, *Verification*, 2018.
[ECSS_E50] ECSS-E-ST-50C Rev.2, *Communications*, 2024.
[ECSS_HB50] ECSS-E-HB-50A, *Communications guidelines*, 2008.
[ES_UHFANT] EnduroSat, UHF Antenna product page.
[ISIS_ANT] ISISPACE, CubeSat Antenna System product page.
[NASA_SOA9] NASA, *State-of-the-Art of Small Spacecraft Technology*, Chapter 9, Communications.
[YUEN82] Yuen (ed.), *Deep Space Telecommunications Systems Engineering*, JPL Publication 82-76, 1982.
From this series: V2, *Launch Interfaces and Procurement*, Chapter 10 (inhibit count, findings V2-DR-12 and V2-DR-16, NUMBERS H4b); S7, *Flight Software*, Chapter 1 (housekeeping generation rate); the EOSAT-1 series baseline (inhibit chain).
