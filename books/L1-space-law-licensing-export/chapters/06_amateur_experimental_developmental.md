# Chapter 6 — Amateur, Experimental and Developmental Routes

> **Recommended background.** Chapter 4 (services and allocations, the non-interference status of No. 5.282) and Chapter 5 (the ITU filing and the ISED licence, including the developmental licence of CPC-2-6-02 §7.4). O1 Chapter 10 (§10.6, volunteer ground networks) and Chapter 19 (end of emissions, card EOL-002) are the operations side of this chapter. *Spacecraft Communications* (S8) owns the link budgets and *Flight Software* (S7) the transmitter-control logic.

Many university satellites fly in the amateur-satellite service. The bands are familiar, transceivers for them are cheap and plentiful, thousands of licensed amateurs and volunteer ground stations can hear the satellite, and a filing in which every assignment is in the amateur-satellite service carries no ITU cost recovery. The route is open to a mission that meets the service's definition, and to no other. A satellite whose purpose is research for an employer, a commercial product or an Earth-observation data service is not an amateur station because it was built by students, and placing a non-amateur function in an amateur band creates a licensing problem that surfaces late, when the frequency coordinator or the regulator reads the mission description.

This chapter sets out the test a mission must pass to use the amateur-satellite service, the coordination the International Amateur Radio Union (IARU) performs, the alternatives (ISED's developmental licence and an administration-directed experimental assignment), and the transmitter-control requirements that every route shares: telecommand shut-down under No. 22.1 of the Radio Regulations, the IARU's positive-command rule, and the launch provider's inhibits and timers. The worked example is EOSAT-1's UHF beacon, which the configuration places at 437.5 MHz in the amateur-satellite segment while the mission's other links and its purpose are not amateur. The chapter ends with two further design-review findings on the beacon's transmitter control.

Every regulatory statement is dated to 1 December 2026 and cites its primary source. This chapter is an engineering guide and not legal advice; the service a mission may use is decided by its administration.

## Learning outcomes

By the end of this chapter, you will be able to:

1. Apply the Radio Regulations' definitions of the amateur and amateur-satellite services to a mission and decide whether it qualifies
2. Prepare an IARU frequency coordination request and state its prerequisites: a licensed amateur responsible for the station, published telemetry formats, and command stations sufficient under No. 25.11
3. Choose between the amateur-satellite service, an ISED developmental licence and a regular licence, and between an amateur band and a space-operation band for a beacon, with a documented trade
4. Specify transmitter-control requirements from No. 22.1, the IARU's guidance and the CubeSat Design Specification, and verify them on the simulator

---

## 6.1 The amateur services in the Radio Regulations

The Radio Regulations define the amateur service (No. 1.56) as a radiocommunication service for the purpose of self-training, intercommunication and technical investigations carried out by amateurs, that is, by duly authorised persons interested in radio technique solely with a personal aim and without pecuniary interest. The amateur-satellite service (No. 1.57) uses space stations on Earth satellites for the same purposes [ITU-RR-24, Nos. 1.56, 1.57]. Three elements of the definition do the work in practice.

- **Purpose.** Self-training, intercommunication and technical investigation. A satellite whose purpose is to deliver a data product to users, however worthy, is outside the purpose.
- **Persons.** Duly authorised amateurs, which in every administration means licensed amateur operators. A university mission team can include them; the station licence is held in the amateur's name or under the administration's arrangements for club and institutional stations.
- **No pecuniary interest.** No payment for the service, no commercial use of the data, no employer research contract carried on the link.

Two further provisions shape an amateur satellite's design. No. 25.11 requires the administration that authorises a space station in the amateur-satellite service to ensure that enough earth command stations are established before launch for any harmful interference caused by the station to be terminated at once [ITU-RR-24, No. 25.11]. And in the band 435–438 MHz, where most small-satellite UHF links sit, the amateur-satellite service is allocated under No. 5.282 on the condition that it causes no harmful interference to other services operating in accordance with the Table; it has no protection against them (Chapter 4) [ITU-RR-24, No. 5.282].

The ITU's report on nanosatellites and picosatellites, SA.2312, makes the same point from the other side. It notes that many such satellites have used amateur frequencies, that this is appropriate only where the mission meets the definition of the amateur-satellite service, and that every mission, amateur or not, needs an advance publication and a notification through its administration [ITU-SA2312].

*[Source: ITU-RR-24 (2024), Nos. 1.56, 1.57, 5.282, 25.11; ITU-SA2312 (2014)]*

---

## 6.2 IARU frequency coordination

### 6.2.1 What the IARU does

The IARU is the federation of national amateur radio societies. It does not license anything. Its Satellite Frequency Coordination Panel reviews proposed amateur satellites, checks that they meet the amateur criteria, and recommends frequencies within the amateur-satellite bands that minimise interference between amateur missions. The coordination is a service to administrations and operators; the legal authorisation remains the administration's licence and its ITU filing [IARU-INFO; IARU-COORD].

### 6.2.2 Criteria

The IARU's short information paper lists the criteria a mission must meet to be coordinated as amateur [IARU-INFO]:

1. No pecuniary interest, consistent with No. 1.56.
2. A licensed amateur responsible for the station, with the administration's authorisation.
3. Telemetry formats and decoding information published before launch, so that any amateur can receive and decode the transmissions.
4. For educational projects, an amateur component: something the amateur community can use or take part in.
5. No mixing of services: a mission whose other links are in non-amateur services may not place some of its links in amateur bands.

The paper adds that a non-amateur mission is coordinated in the amateur bands only where an administration has asked in writing for experimental use there, and it lists the amateur-satellite bands it coordinates, including 435–438 MHz [IARU-INFO].

### 6.2.3 Process and timing

A university applies through its national IARU member society using the coordination request form; on 1 December 2026 the IARU's satellite page specifies form version 40 and no other, and states that the panel meets every two to three weeks [IARU-COORD]. The ITU's small-satellite guidance asks operators to submit the advance publication through their administration before requesting IARU coordination, so that the Bureau and the IARU see the same mission description [ITU-SMALLSAT-WEB]. In practice the team prepares the IARU request and the API data together, agrees the frequencies informally with the coordinator, files the API, and then completes coordination; the order matters less than the consistency of the two descriptions.

The CubeSat Design Specification connects coordination to the launch. Its requirement 2.4.1 obliges the operator to obtain and provide documentation of proper licences for the radio frequencies it uses, and its note 2.4.1.1 asks for proof of IARU frequency coordination where amateur frequencies are used [CDS-14.1]. A launch provider working to the CDS will not integrate a satellite that cannot show both.

*[Source: IARU-INFO; IARU-COORD (read 1 December 2026); ITU-SMALLSAT-WEB; CDS-14.1, requirement 2.4.1 and note 2.4.1.1]*

---

## 6.3 When a university mission is not amateur

### 6.3.1 Pecuniary interest and data policy

The test of pecuniary interest applies to the mission as well as to the people. A mission funded by a research grant whose purpose is a scientific data set is not, for that reason, commercial; but neither is its purpose self-training or technical investigation in radio. The IARU's paper puts educational missions on the amateur side only if they include an amateur component [IARU-INFO]. A mission that sells data, or delivers it under contract to a funder or an agency, fails the pecuniary test outright.

EOSAT-1's data policy is open and earns no revenue [EXTENSION E-3, proposed]. That removes the pecuniary objection to its beacon. It does not make the beacon amateur, because the beacon's purpose is part of the mission's telemetry, tracking and command function, and the mission's purpose is ocean-colour observation (`mission.yaml` `target: ocean_current_monitoring`).

### 6.3.2 One service per link, no mixing

The IARU will not coordinate a mission that mixes amateur and non-amateur links [IARU-INFO], and the ITU's cost-recovery exemption applies only to filings in which every assignment is amateur-satellite (filings of the kind the Bureau marks "EA") [ITU-SMALLSAT-WEB]. A satellite whose prime telemetry and command link is in the space operation service, as EOSAT-1's S-band link is, therefore cannot place a second, amateur link alongside it unless that link carries a genuine amateur function of its own (a payload for the amateur community), filed and operated as amateur.

### 6.3.3 Experimental use in amateur bands, only on an administration's direction

The one door the IARU leaves open is a written request from an administration for experimental use of an amateur band by a non-amateur mission [IARU-INFO]. The request is made by the administration, and it is the administration that must then file the assignment in the appropriate service with the ITU and accept the consequences of a non-amateur station in a band where the amateur-satellite service itself has only non-interference status (No. 5.282). An operator who plans on this route needs ISED's agreement before design freeze.

---

## 6.4 ISED routes for experimental work

For a mission that is not amateur, ISED's space station procedure offers two kinds of licence (Chapter 5). The regular licence carries full standing. The developmental licence, under CPC-2-6-02 §7.4, is for research, experimentation or technology demonstration, carries no pecuniary interest and no revenue, and is issued on a no-interference, no-protection basis [ISED-CPC-2-6-02 §7.4]. A developmental licence is a licence in a band allocated to the service the station uses; it is not a licence to use an amateur band for non-amateur purposes. ISED's 2022 framework decision also says that developmental licences are not available for spectrum used for telemetry, tracking and command, which is most of what a CubeSat transmits; how ISED applies that to a university mission is to be confirmed with ISED, and Chapter 5 §5.3.3 gives the text and a public example [ISED-SMSE-008-22, para. 173].

For a mission that is amateur, the space station still needs ISED's authorisation and an ITU filing through ISED; the IARU coordination does not replace either [ITU-SA2312; ITU-SMALLSAT-WEB]. The authorisation is a space station spectrum licence, for which ISED's fees page lists a flat fee for frequencies in the amateur radio service ($327.13 in 2026–27) [ISED-FEES-26]. The ground station that commands the satellite is an earth station that must be licensed before it operates, even in an amateur band [ISED-CPC-2-6-01 §4.1]. What amateur certificate the person responsible for the station must hold is not stated in the documents read for this book and is to be confirmed with ISED. ISED publishes its own documents on amateur station certification and on amateur-satellite authorisation; this book has not verified them, so it states no Canadian amateur procedure beyond what CPC-2-6-02 and the ITU sources say, and a team should obtain the current documents from ISED before it plans an amateur mission.

The US draws the same lines in its own instruments. The FCC's 2022 debris order applies its five-year disposal rule to satellites authorised under its experimental rules (Part 5), its commercial satellite rules (Part 25) and its amateur rules (Part 97), which shows the three routes side by side in one jurisdiction [US-FCC-22-74]. Chapter 9 compares the regimes.

Figure 6.1 combines these tests into one decision tree.

![Figure 6.1](figures/out/fig_L1_06_1_route_tree.png)

**Figure 6.1** — Choosing a route: amateur-satellite service with IARU coordination, administration-directed experimental use, ISED developmental licence, or a regular licence. Every route shares the ITU filing, the Article 5, 21 and 22 obligations and the launch provider's RF requirements.

*[Source: ITU-RR-24 Nos. 1.56, 1.57, 25.11; IARU-INFO; ISED-CPC-2-6-02 §7.4; CDS-14.1. Drawn for this book.]*

---

## 6.5 Transmitter control and the positive-command rule

### 6.5.1 No. 22.1 and the IARU's guidance

No. 22.1 of the Radio Regulations requires space stations to be fitted with devices that ensure the immediate cessation of their radio emissions by telecommand whenever cessation is required [ITU-RR-24, No. 22.1]. The provision applies to every space station in every service, and CPC-2-6-02 requires the licence applicant to demonstrate compliance with Article 22 (Chapter 5).

The IARU's paper *Controlling Space Station Transmitters* (revision 27, August 2010) interprets the requirement for small satellites in two ways that a designer can verify [IARU-CTRL]:

- The telecommand that stops a transmitter must work independently of the functions that might be causing the problem; a transmitter that can be silenced only through the same software that has failed is not under control.
- A power reset, such as the battery recovering after an eclipse or a reboot of the on-board computer, should not re-enable a transmitter that the ground has turned off. Turning it back on should need a positive command from the ground.

O1 Chapter 19 explains why the second point matters at end of life. A satellite whose transmitters were switched off by the last command may still have working solar arrays; when the battery recovers in sunlight, the bus can come back up, and if the boot sequence turns a transmitter on, the "silent" satellite starts emitting again in a band where it no longer has an assignment.

### 6.5.2 Writing the requirements

These obligations become four requirements in EOSAT-1's register, each verifiable.

- *L1-REQ-RF-01.* Each transmitter shall cease emission on receipt of a dedicated telecommand. Verification: test on the engineering model and the simulator, per transmitter.
- *L1-REQ-RF-02.* The S-band transmitter shall have at least two independent means of cessation by telecommand. Verification: inspection of the design; test.
- *L1-REQ-RF-03.* A transmitter commanded off shall remain off after any power reset, watchdog reset or boot, until a telecommand turns it on. Verification: test (power-cycle with the transmitter commanded off, confirm no carrier).
- *L1-REQ-RF-04.* The spacecraft shall not emit until at least 45 minutes after deployment from the dispenser (CDS 2.4.5). Verification: test of the separation sequence; inspection of the timer value.

*[Source: ITU-RR-24 No. 22.1; IARU-CTRL Rev. 27; CDS-14.1 requirement 2.4.5]*

### 6.5.3 EOSAT-1's shut-down chain

EOSAT-1 has two independent transmitters (`ttc.yaml`, ruling R2 of 2026-08-12): the S-band prime chain, which carries everything, and a UHF beacon transmitter, which carries housekeeping structure SID 11 only and keeps running when the S-band power amplifier is off. Card EOL-002 (`procedures/nominal/eol_transmitter_shutdown.md`) silences them in order, verifying each step before the next (Figure 6.2).

1. `TTC_PA_OFF` (Service 8, function 67) switches off the S-band power amplifier; the station verifies loss of carrier within 10 s and the next beacon packet reports `ttc.pa_on` = 0.
2. `EPS_TRANSPONDER_TX` with `on` = 0 (function 18) is a second, independent inhibit on the S-band transmitter.
3. `TTC_BEACON_TX_OFF` (function 98) switches off the UHF beacon; no beacon packet should arrive within 60 s, two beacon periods.
4. The team listens at the next two passes and sends nothing.

The order is deliberate. The beacon is the only means of seeing the satellite once the S-band chain is off, so it is switched off last, and the card forbids Step 4 if any earlier step was not verified.

![Figure 6.2](figures/out/fig_L1_06_2_shutdown.png)

**Figure 6.2** — EOSAT-1 emission-cessation chain (card EOL-002), with the verification at each step. The S-band chain has two independent inhibits; the UHF beacon has one.

*[Source: `sim/configs/eosat1/procedures/nominal/eol_transmitter_shutdown.md`; `commands/tc_catalog.yaml`; `subsystems/ttc.yaml`. Drawn for this book.]*

The beacon's power arrangement deserves a second look. The configuration bills the beacon to the `ttc_rx` power line, which is non-switchable by design, so that "a lifeline beacon that an operator could accidentally de-energise with a power-line command is not a lifeline"; `TTC_BEACON_TX_OFF` can silence it, a power-line command cannot (`ttc.yaml` `beacon.eps_line`). That design choice protects the beacon during operations. It also means the beacon has a single means of cessation, the telecommand executed by the on-board software. Section 6.8 takes up what this implies.

---

## 6.6 Launch-provider RF requirements

The launch provider's requirements reach the radio design directly. A provider working to the CubeSat Design Specification, Revision 14.1 of February 2022, requires [CDS-14.1]:

- at least three independent RF inhibits to prevent inadvertent transmission, where a timer does not count as an independent inhibit (requirement 2.3.7 and note 2.3.7.2);
- the satellite's power to be off from delivery to the launch vehicle until on-orbit deployment (2.3.1), with at least one deployment switch actuated while the satellite is in the dispenser (2.3.2) and a remove-before-flight pin that cuts all power (2.3.5);
- deployables to wait at least 30 minutes after the deployment switches are activated (2.4.4);
- no signal to be generated or transmitted earlier than 45 minutes after on-orbit deployment (2.4.5), though the satellite may be powered on immediately (note 2.4.5.1);
- documentation of the frequency licences and, for amateur frequencies, of IARU coordination (2.4.1).

The CDS also gives 12.00 kg as the typical maximum mass of a 6U satellite and allows heavier satellites to be assessed mission by mission (2.2.10); EOSAT-1's 12.40 kg wet mass is the series' teaching case for that waiver (series baseline). V2 (*Launch Interfaces and Procurement*) owns the dispenser interface; this chapter is concerned with the RF items, because the licensing evidence package and the RF inhibit design are reviewed together.

EOSAT-1's separation timer is 1 800 s (`simulation.yaml` `phases.separation_timer_s`). In the separation scenario, the bootloader powers on when the 30-minute timer expires and begins transmitting the UHF beacon (`scenarios/separation_sequence.yaml`). That satisfies the 30-minute rule for deployables and breaks the 45-minute rule for transmission by 15 minutes; meeting CDS 2.4.5 needs a timer of at least 2 700 s or a separate transmit hold-off. The series baseline lists this as a V2/V1 finding (first transmission before the CDS 45-minute rule), which those volumes own; it is recorded here because it is also a licensing item, since the launch provider will ask for the evidence.

*[Source: CDS-14.1 (Rev. 14.1, 9 February 2022), requirements 2.2.10, 2.3.1, 2.3.2, 2.3.5, 2.3.7, 2.4.1, 2.4.4, 2.4.5; `analysis/ch06_beacon.py` section C6.4]*

---

## 6.7 Worked example: the UHF beacon problem

### 6.7.1 Inputs

- Beacon: 437.5 MHz, in the 435–438 MHz segment, 1.0 W RF into a 0 dBi deployable dipole, 1 000 bit/s with convolutional and Reed–Solomon coding, SID 11 every 30 s; the configuration describes the frequency as where "IARU-coordinated CubeSat beacons are actually flown" (`ttc.yaml` `beacon`).
- Ground: a university crossed-Yagi station, G/T = −8.0 dB/K (`ttc.yaml` `beacon.gs_g_t_db`).
- Mission: Earth observation for ocean-current monitoring (`mission.yaml`); S-band links in the space operation and EESS allocations (`ttc.yaml`, Chapter 5).
- Data policy: open, no revenue [EXTENSION E-3, proposed].

### 6.7.2 Method

Test the beacon against the definition of No. 1.56 and the IARU criteria; identify the options that would make it licensable; compute the link consequences of moving the frequency; then compare the options in a weighted trade.

### 6.7.3 The service test

Table 6.1 tests the beacon against each criterion.

**Table 6.1** — The EOSAT-1 UHF beacon against the amateur-satellite service criteria.

| Criterion | Source | EOSAT-1 beacon | Result |
|---|---|---|---|
| Purpose: self-training, intercommunication, technical investigation | RR No. 1.56 | Carries the bus health of an Earth-observation satellite, SID 11, as part of TT&C | Fails |
| No pecuniary interest | RR No. 1.56; IARU-INFO | Open data, no revenue (E-3) | Passes |
| Licensed amateur responsible | IARU-INFO | Not defined in the configuration | Not shown |
| Telemetry format published before launch | IARU-INFO | SID 11 structure is in the open simulator (`telemetry/hk_structures.yaml`) | Could pass |
| Amateur component for an educational project | IARU-INFO | None defined | Fails |
| No mixing of amateur and non-amateur links | IARU-INFO; ITU-SMALLSAT-WEB | Prime links are space operation and EESS | Fails |

As configured, the beacon is an integral telemetry function of a non-amateur mission, so it fails the amateur test on purpose and on mixing even though it passes on pecuniary interest. It could be coordinated in 435–438 MHz only if ISED asked the IARU in writing for experimental use [IARU-INFO], and ISED would then have to file it in a service the band supports.

### 6.7.4 Three options

- **Option A: keep 437.5 MHz under an administration-directed experimental assignment.** No hardware change; the beacon remains audible to amateur and volunteer stations. Depends on ISED agreeing to make the request and on the IARU agreeing to coordinate; the assignment would have non-interference status in a band where even the amateur-satellite service has no protection.
- **Option B: move the beacon to 400.15–402 MHz (space operation, space-to-Earth)**, for example 401.5 MHz, the value the configuration used before the S-band move. The allocation fits the function, and the beacon is filed with the S-band network in the same service, which avoids the mixing problem. The UHF transceiver and antenna must be retuned or replaced, and volunteer amateur stations would no longer be the natural receivers.
- **Option C: make the beacon a genuine amateur payload.** Give it an amateur purpose of its own (for example, published telemetry for education and a designated amateur control operator) and coordinate it as amateur. It would then have to be operated as an amateur station, with amateur command stations under No. 25.11, and could not double as the mission's TT&C lifeline without reintroducing the mixing problem.

### 6.7.5 Link consequences

The beacon budget follows the configuration's own method: EIRP = 0 dBW; free-space loss over the slant range at the beacon frequency; atmospheric loss 0.2 dB at zenith scaled by $0.5/\sin\varepsilon$ below 30°; polarisation loss 3.0 dB; implementation loss 2.0 dB; G/T −8.0 dB/K de-rated by 1.5 dB below 10° and 0.5 dB below 30°; a required $E_b/N_0$ of 9.6 dB less 7.5 dB of coding gain. The margin is

$$M = \mathrm{EIRP} - L_{fs} - L_{a} - L_{p} - L_{i} + \frac{G}{T} - 10\log_{10}k - 10\log_{10}R_b - \left(\frac{E_b}{N_0}\right)_{req}$$

with $10\log_{10}k = -228.6\ \mathrm{dBW/(K\,Hz)}$ and $R_b = 1\,000$ bit/s. The free-space loss is $L_{fs} = 20\log_{10}(4\pi d/\lambda)$.

Table 6.2 evaluates the margin at both frequencies over the range of elevations a pass covers.

**Table 6.2** — UHF beacon link margin at 437.5 MHz (configured) and 401.5 MHz (Option B) against elevation.

| Elevation | Slant range (km) | $L_{fs}$ 437.5 MHz (dB) | Margin 437.5 MHz (dB) | $L_{fs}$ 401.5 MHz (dB) | Margin 401.5 MHz (dB) |
|---|---|---|---|---|---|
| 5° | 2 111.7 | 151.76 | 29.09 | 151.01 | 29.84 |
| 10° | 1 726.8 | 150.01 | 32.41 | 149.27 | 33.16 |
| 30° | 931.3 | 144.65 | 38.65 | 143.90 | 39.40 |
| 90° | 513.0 | 139.47 | 43.83 | 138.72 | 44.58 |

*[Source: `analysis/ch06_beacon.py`, section C6.1; inputs from `subsystems/ttc.yaml` `beacon`]*

**Check.** The 5° margin at 437.5 MHz, 29.09 dB, reproduces the worked budget in `sim/docs/LINK_BUDGET_AND_RATES.md` §9.3 (29.09 dB); the script asserts the agreement. The difference in free-space loss is $20\log_{10}(437.5/401.5) = 0.75$ dB, the same at every elevation because range cancels, and the budget difference equals it. Moving to 401.5 MHz gains 0.75 dB with the same ground antenna gain, and costs nothing in link terms; a Yagi of the same gain is 1.09 times longer at the lower frequency (wavelength 0.747 m against 0.685 m).

The link is not the deciding factor. At 29–45 dB of margin, the beacon closes on either frequency with a station a university can build. What changes is who listens: in 435–438 MHz, the volunteer and amateur stations that O1 Chapter 10 describes are already tuned to the band; at 401.5 MHz, the mission must rely on its own and its contracted stations.

### 6.7.6 The trade

The criteria and weights below are the book's assumptions, recorded in `analysis/NUMBERS_ch06.md`; scores run from 1 (worst) to 5 (best).

**Table 6.3** — Weighted trade of the beacon options (weights and scores assumed; totals computed).

| Criterion | Weight | A: 437.5 MHz, directed | B: 401.5 MHz, space operation | C: amateur payload |
|---|---|---|---|---|
| Licensing risk | 0.35 | 2 | 4 | 3 |
| Schedule | 0.20 | 2 | 4 | 2 |
| Link margin | 0.10 | 4 | 4 | 4 |
| Ground network (volunteer reception, LEOP) | 0.20 | 5 | 2 | 5 |
| Design change | 0.15 | 5 | 3 | 2 |
| **Total** | 1.00 | **3.25** | **3.45** | **3.15** |

*[Source: `analysis/ch06_beacon.py`, section C6.5]*

Option B leads at the assumed weights. The result is sensitive to how much licensing risk matters: with the other weights rescaled in proportion, Option A overtakes B when the licensing-risk weight falls below 0.278, and at a weight of 0.15 A scores 3.63 against B's 3.28. A team that has a written assurance from ISED would lower that weight and keep 437.5 MHz; a team without one should not.

### 6.7.7 Design-review finding L1-DR-05: the beacon's service

**Finding.** The UHF beacon at 437.5 MHz is a TT&C function of a non-amateur Earth-observation mission whose other links are in the space operation and EESS services. It fails the amateur-satellite test on purpose and on mixing (Section 6.7.3), so it cannot be coordinated as amateur and would not attract the amateur cost-recovery exemption. The `ttc.yaml` comment that calls the frequency "IARU-coordinated" describes where such beacons are usually flown; EOSAT-1 could not obtain that coordination.

**Options.** A, B or C of Section 6.7.4.

**Recommendation for the author.** Option B (401.5 MHz, space operation) unless ISED gives written support for Option A before design freeze. Either way, correct the `ttc.yaml` comment. O1 Chapters 10 and 19, which quote the IARU framing, need a one-line review. This is the decision PLAN.md lists as author question Q3.

---

## 6.8 Two further findings on the beacon's transmitter control

### 6.8.1 L1-DR-06: a power reset re-enables the beacon

**Finding.** In EOSAT-1's design the bootloader is the state in which the UHF beacon is the only transmitter on the air (`sim/docs/LINK_BUDGET_AND_RATES.md` §9.5), and the satellite powers up in the bootloader (`mission.yaml` `start_in_bootloader: true`). Nothing in the configuration or the manuals records a beacon-off state that survives a loss of power: the simulator initialises the beacon from `beacon.enabled: true` when the model starts and keeps any later command only in model memory, and it does not model a complete brown-out. The design therefore leaves the behaviour after a total power loss undefined, and the documented bootloader state says the beacon comes up on. After EOL-002 has switched the beacon off and the battery has drained, a recovery of the bus in sunlight would bring the beacon back without a ground command. That is the case IARU-CTRL warns against, and it breaks L1-REQ-RF-03.

**Options.**

1. Store the beacon's commanded state in non-volatile memory and have the bootloader honour it; provide a ground command that sets it.
2. Add an end-of-life "permanent silence" command that disables both transmitters in hardware (for example by opening a latching relay or blowing a fuse in the transmitter supply), executed as the last step of EOL-002.
3. Keep the design and rely on battery passivation (EOL-001) to prevent the bus from restarting; this depends on a passivation that leaves no path from the arrays to the loads, which S3 (*Power Systems*) would have to show.

**Recommendation for the author.** Option 1 for operations and Option 2 for end of life; S7 owns the flight-software change and S3 the hardware path. The simulator could model a non-volatile beacon flag so that the failure can be shown in training.

### 6.8.2 L1-DR-07: one means of cessation for the beacon

**Finding.** The beacon is fed from the non-switchable `ttc_rx` line and has one means of cessation, `TTC_BEACON_TX_OFF`, executed by on-board software. If the on-board computer fails with the beacon keying, the ground has no telecommand path to stop it. No. 22.1 requires devices that ensure immediate cessation by telecommand; the IARU reads this as a shut-down that does not depend on the functions that may have failed [ITU-RR-24 No. 22.1; IARU-CTRL]. The design trades the regulatory requirement against the lifeline argument recorded in `ttc.yaml`.

**Options.** (1) A hardware command decoder in the receiver that can switch the beacon supply independently of the on-board computer; (2) a beacon watchdog that stops transmission if the computer stops refreshing it, so that a dead computer cannot leave the beacon keying; (3) accept and justify the single path in the ISED application, citing the beacon's 0.75 % duty cycle and its 1 W power.

**Recommendation for the author.** Option 2, which keeps the beacon independent of the S-band chain while ensuring that the failure the requirement guards against ends the emission. The duty cycle (0.224 s of transmission every 30 s, 0.75 %, an orbit-average draw of 0.013 W, from `analysis/ch06_beacon.py` C6.3) shows that the beacon is a small emitter, but a small emitter that cannot be stopped is still non-compliant.

---

## 6.9 How you know you are compliant

- **Service.** Verified by inspection: the filed service of each assignment matches the function of the link, and the IARU's coordination letter (for amateur assignments) or ISED's written direction (for experimental use of an amateur band) is on file.
- **No. 22.1 and IARU-CTRL.** Verified by test on the engineering model and in the simulator: each transmitter is commanded off and the carrier is confirmed absent; the bus is power-cycled with each transmitter commanded off and no carrier must appear; the shut-down card (EOL-002) is flown end to end in a rehearsal.
- **Launch-provider items.** Verified by inspection and test: the three RF inhibits traced in the electrical design; the separation timer value read from the flight software build and timed in a separation test; the licences and coordination letter delivered to the launch provider as a dated record.
- **Volunteer reception.** If the mission wants volunteer stations to hear it, the telemetry format is published before launch and the publication date is recorded.

---

## Summary

The amateur-satellite service is open to missions whose purpose is self-training, intercommunication or technical investigation by licensed amateurs without pecuniary interest (RR Nos. 1.56, 1.57). The IARU coordinates amateur missions that meet those criteria, publish their telemetry, include an amateur component when they are educational, and do not mix amateur with non-amateur links; it coordinates non-amateur missions in amateur bands only on an administration's written request. In 435–438 MHz the amateur-satellite service itself has only non-interference status (No. 5.282), and every mission, amateur or not, needs an ITU filing through its administration. ISED's developmental licence is a licence in a band allocated to the service used, on a no-interference, no-protection basis, with no revenue.

Every route shares the transmitter-control obligations: cessation by telecommand (No. 22.1), no re-enabling by a power reset (IARU-CTRL), three independent RF inhibits and no transmission within 45 minutes of deployment (CDS 2.3.7, 2.4.5).

EOSAT-1's UHF beacon fails the amateur test on purpose and on mixing. The link margins at 437.5 MHz and at 401.5 MHz differ by only 0.75 dB (29.09 against 29.84 dB at 5°), so the choice turns on licensing risk and ground coverage; at the book's assumed weights the space-operation band leads (3.45 against 3.25), with the ranking reversing below a licensing-risk weight of 0.278. Three findings are recorded: the beacon's service (L1-DR-05), its re-enabling by a power reset (L1-DR-06) and its single means of cessation (L1-DR-07), alongside the V2/V1 finding that the beacon first transmits 15 minutes before the CDS 45-minute limit.

---

## Problems

**6.1** Decide whether each mission qualifies for the amateur-satellite service and give the decisive criterion: (a) a 1U satellite built by a university radio club that relays amateur text messages and publishes its telemetry; (b) a 3U satellite testing a company's star tracker, built by students on a company-funded project; (c) EOSAT-1 with its beacon as configured; (d) a 2U satellite carrying a voice repeater for amateurs and a camera whose pictures are posted free on the club's website; (e) a 6U satellite delivering crop imagery to a provincial agency under contract.

**6.2** Fill in the main fields of an IARU coordination request for UniSat-1 (D1's 1U satellite: UHF only, no camera): mission purpose, amateur component, responsible licensed amateur, frequencies requested, emission, telemetry publication plan, command stations, planned launch and ITU filing status. State which fields need an ISED or ITU action before the request is sent.

**6.3** Compute the free-space loss difference between 401.5 MHz and 437.5 MHz and the 5° link margin at each for the EOSAT-1 beacon. Explain why the difference does not depend on elevation, and what happens to the link if the ground station keeps the same physical Yagi size instead of the same gain.

**6.4** Write the requirements that implement IARU-CTRL and No. 22.1 for EOSAT-1, and for each identify the simulator procedure or command that verifies it.

**6.5** Explain, with a failure scenario on EOSAT-1, why a power reset must not re-enable a transmitter. Include the sequence from EOL-002 to the event, and the regulatory consequence.

**6.6** EOSAT-1's separation timer is 1 800 s. Compute by how many minutes the first beacon transmission precedes the CDS 2.4.5 limit, and the minimum timer value that complies. Which CDS requirement does the 1 800 s value satisfy?

**6.7** Recompute the beacon trade (Table 6.3) with a licensing-risk weight of 0.15 and the other weights rescaled in proportion. Which option leads, and by how much? At what weight do Options A and B tie?

**6.8** Argue for or against keeping EOSAT-1's beacon in the amateur band, in no more than 300 words, citing at least three sources by key.

### Answers

**6.1** (a) Qualifies: amateur purpose, published telemetry, no pecuniary interest. (b) Fails: pecuniary interest (company-funded product test). (c) Fails: purpose (TT&C of an Earth-observation mission) and mixing. (d) Can qualify if the camera is part of the amateur purpose and no other link is non-amateur; the free posting does not create pecuniary interest. (e) Fails: pecuniary interest and purpose.

**6.2** Model answer: purpose "education and technical investigation in radio"; amateur component (published telemetry and a store-and-forward or beacon facility usable by amateurs); a named licensed amateur as control operator; frequencies in 435–438 MHz; emission and data rate; telemetry format published before launch; command stations sufficient under No. 25.11; launch window; API status. ISED actions: the station authorisation and the API filing through ISED (ITU-SMALLSAT-WEB asks for the API before coordination).

**6.3** 0.75 dB. Margin at 5°: 29.09 dB at 437.5 MHz, 29.84 dB at 401.5 MHz. Range appears in both losses identically and cancels in the difference. With the same physical aperture, the ground antenna gain falls by the same 0.75 dB at the lower frequency, and the net link change is zero.

**6.4** L1-REQ-RF-01 to -04 (§6.5.2). Verification: `TTC_PA_OFF` (func 67), `EPS_TRANSPONDER_TX` (func 18) and `TTC_BEACON_TX_OFF` (func 98) on the simulator with carrier loss observed (card EOL-002 Steps 2–4); power-cycle test with each transmitter off; separation scenario timed against 2 700 s.

**6.5** EOL-002 ends with the beacon off; EOL-001 has opened the charge path; the battery drains; in sunlight the arrays restart the bus; the computer boots into the bootloader with the beacon on. The satellite emits again without an assignment and without a ground command, contrary to IARU-CTRL and L1-REQ-RF-03, and after the licence has been closed (Chapter 13).

**6.6** 30 min against 45 min: 15 minutes early. Minimum timer 2 700 s (or a separate transmit hold-off). The 1 800 s value satisfies CDS 2.4.4, the 30-minute rule for deployables.

**6.7** A 3.63, B 3.28, C 3.20: Option A leads by 0.35. Tie at a licensing-risk weight of 0.278.

**6.8** Open answer; a good answer cites ITU-RR-24 (Nos. 1.56, 5.282), IARU-INFO (mixing and administration direction), ITU-SMALLSAT-WEB (cost-recovery exemption only for all-amateur filings) and the link result of Problem 6.3.
