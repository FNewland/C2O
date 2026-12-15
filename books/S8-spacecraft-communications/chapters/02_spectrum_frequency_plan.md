# Chapter 2 — Spectrum: Bands, Allocations and the Frequency Plan

A radio that works on the bench is not yet a radio that may be used in orbit. Every emission from a spacecraft needs a frequency that the international Radio Regulations allocate to the right service, a licence from a national administration, and coordination with the other users of the band. Those rules arrive early and change late. A project that picks its frequencies after choosing a radio, or picks a radio for its price and then discovers what it emits, can lose a year to licensing or fly without permission.

This chapter covers who allocates spectrum, which bands small spacecraft use and for what, and how the RF engineer turns an allocation into a frequency plan: channels, the coherent turnaround ratio, Doppler, oscillator accuracy and occupied bandwidth. It ends with the technical data the licensing engineer needs, and with a check of EOSAT-1's own plan, which turns out to put both S-band carriers exactly on the lower edges of their allocations.

## Learning outcomes

By the end of this chapter you will be able to:

1. Identify the ITU services and allocations a small spacecraft uses (space operation, space research, Earth exploration-satellite, amateur-satellite) and the bands for each.
2. Decide whether a mission qualifies for amateur-satellite frequencies, using the definitions of the amateur and amateur-satellite services and the IARU coordination rules.
3. Build a frequency plan: channel choice, coherent turnaround ratio, Doppler and oscillator budget, occupied bandwidth against the allocation.
4. Compute the Doppler shift and Doppler rate for a LEO pass and size the receiver acquisition range.
5. Prepare the technical data the licensing engineer needs (volume L1, *Space Law, Licensing and Export*, takes it from there).

---

## 2.1 Who owns the spectrum

### 2.1.1 The ITU Radio Regulations: services, allocations, Article 5

The International Telecommunication Union (ITU) is the United Nations agency that maintains the Radio Regulations, an international treaty that the member states revise at World Radiocommunication Conferences [ITU_RR]. The 2024 edition incorporates the decisions of WRC-23. The parts that matter most to the spacecraft RF engineer are these.

**Article 1** defines the radiocommunication services. The ones a small spacecraft uses are the *space operation service* (radiocommunication concerned exclusively with operating spacecraft, in particular tracking, telemetry and telecommand), the *space research service*, the *Earth exploration-satellite service* (EESS, which carries the data of an Earth-observation mission and its TT&C if the administration so files it), and the *amateur-satellite service*. Article 1 also defines the bandwidth terms the licence uses. The *necessary bandwidth* is the width that just suffices for the information to be transmitted at the required rate and quality; the *occupied bandwidth* is the width outside which 0.5 % of the total mean power lies on each side, so that it contains 99 % of the power. Section 2.3.5 shows that the bandwidth figure in EOSAT-1's configuration matches neither definition exactly.

**Article 5** is the Table of Frequency Allocations. For each band it lists the services allocated, region by region (Region 1 is Europe, Africa, the Middle East and northern Asia; Region 2 the Americas; Region 3 the rest of Asia and Oceania), with a direction where it matters (Earth-to-space, written E-s; space-to-Earth, s-E; space-to-space, s-s) and a status. A *primary* service has priority; a *secondary* service may not cause harmful interference to a primary one and cannot claim protection from it. Footnotes, numbered 5.xxx, add conditions, extra allocations and limits.

**Article 21 and Article 22** set technical limits that protect other services, among them the power flux-density (PFD) limits at the Earth's surface that a space station must respect in bands shared with terrestrial services. Chapter 15 computes EOSAT-1's PFD against the limit; the series baseline records that the S-band PFD at nominal power is a finding owned jointly by S8 and L1 (EOSAT-1 series baseline).

Beyond the allocations, the Regulations set a procedure. A space network is filed with the ITU by its administration (Appendix 4 lists the data), coordinated with other networks that might be affected, and recorded in the Master International Frequency Register. The ITU's *Handbook on Small Satellites* walks through that procedure for small missions and the choice of service [ITU_HBSS]. Resolution 32 (WRC-19) introduced a simplified procedure for non-geostationary missions of short duration, which the ITU's small-satellite support page lists together with the reports written for small satellites [ITU_SMALLSAT]. Whether a given administration will file a mission that way is a question to put to that administration; ISED's procedure for space stations does not mention the resolution [TO BE CONFIRMED with ISED's satellite coordination group]. Report ITU-R SA.2312 sets out the characteristics and spectrum needs of nanosatellites and picosatellites [ITU_SA2312].

*[Source: ITU, Radio Regulations, Edition of 2024, Articles 1, 5, 21, 22 and Appendix 4]*

### 2.1.2 Regional and national administrations; ISED in Canada

The ITU does not license spacecraft. Each member state's administration does, and only the administration can file a network with the ITU. In Canada the administration is Innovation, Science and Economic Development Canada (ISED). Its client procedure CPC-2-6-02 sets out how an applicant obtains a spectrum licence for a space station and what technical data it must supply. On the international filing the work is shared: the operator prepares the filing and enters it in the ITU's electronic submission system under an account obtained through ISED, and ISED, as the administration, sends it to the ITU [ISED_CPC; TO BE CONFIRMED against CPC-2-6-02 Issue 7, section 5.2]. The applicant also needs licences for its ground stations, in each country where they sit; EOSAT-1's five stations are in Canada, Norway (Svalbard), and Antarctica (Troll, Norwegian; O'Higgins, operated by DLR on a Chilean base), so at least three administrations are involved before the first pass.

Two Canadian developments bear on an S-band plan such as EOSAT-1's, and both were unsettled when this edition was written. Since a framework decision of 2022, space stations in every satellite service receive spectrum licences, and that decision states that developmental licences are not available for TT&C spectrum; how ISED applies this to a university CubeSat whose only links are TT&C is not stated in the documents read [ISED_SMSE008; TO BE CONFIRMED with ISED]. In 2026 ISED consulted on a licensing framework for the 2025–2110 MHz and 2200–2290 MHz bands, the pair EOSAT-1 uses; comments closed on 4 November 2026 and a final framework was expected in spring 2027. A consultation on a possible Space Act, open until 21 December 2026, could move some conditions out of the spectrum licence [both known here from secondary reports only; TO BE CONFIRMED against the ISED consultation notices]. A team planning an S-band link should read the current state of both before fixing its frequency plan. L1, *Space Law, Licensing and Export*, treats the licensing route, and the notice at the front of this book applies to this section.

*[Source: ISED, CPC-2-6-02, Procedure for the Submission of Applications for Spectrum Licences for Space Stations, Issue 7, April 2026; ISED Decision SMSE-008-22, May 2022; consultation dates from secondary reports, as marked]*

The engineer's job in this process is to supply correct technical data and to design a radio that stays within it. The legal procedure, the timelines and the export-control aspects of buying a radio belong to volume L1.

### 2.1.3 CCSDS and SFCG frequency guidance

Inside the ITU allocations, the space agencies coordinate their own use of the bands through the Space Frequency Coordination Group (SFCG), and publish technical recommendations for the radio link through the CCSDS. CCSDS 401.0-B, *Radio Frequency and Modulation Systems — Part 1*, is the reference for this book [CCSDS401]. It lists the bands for each mission category, recommends modulations and their filtering, sets limits on spurious emissions and modulator imbalance, and fixes the turnaround ratios of coherent transponders. ECSS-E-ST-50-05 is its European counterpart [ECSS_E50_05]. CCSDS 401 distinguishes Category A missions, within 2 million km of the Earth, from Category B missions in deep space; EOSAT-1 is Category A.

The SFCG publishes recommendations on spectral emission masks and channel use in the 2 and 8 GHz bands. This book does not quote them because their text could not be checked during drafting; the simulator's statement that an S-band mission may occupy 5.00 MHz of the 2200–2290 MHz band has the same status and is not used here (open question Q8 of the plan).

---

## 2.2 Bands for small spacecraft

NASA's survey of small-spacecraft communications reports that most CubeSats have flown UHF or VHF for TT&C, with S-band increasingly common for TT&C and moderate-rate data, and X-band and Ka-band for payload downlinks above a few megabits per second [NASA_SOA9]. Table 2.1 summarises the bands an RF engineer is likely to meet, and Figure 2.1 places EOSAT-1's channels in their allocations.

**Table 2.1** — Bands commonly used by small spacecraft, with the services and directions of the main allocations (simplified from ITU RR Article 5; regional differences and footnotes omitted).

| Band | Range (MHz) | Main space allocations | Typical small-spacecraft use |
|---|---|---|---|
| VHF | 137–138 | Space operation (s-E), met-satellite, space research | Low-rate telemetry |
| VHF | 144–146 | Amateur, amateur-satellite | Amateur and university missions |
| VHF | 148–150.05 | Space operation (E-s) | Telecommand |
| UHF | 400.15–401 | Space operation (s-E), met-satellite, space research | Telemetry, beacons |
| UHF | 401–403 | Space operation (s-E, 401–402), EESS (E-s), met-satellite (E-s) | TT&C |
| UHF | 435–438 | Amateur-satellite (secondary) | Amateur and university missions |
| S | 2025–2110 | Space operation, EESS, space research (E-s, s-s) | Telecommand |
| S | 2200–2290 | Space operation, EESS, space research (s-E, s-s) | Telemetry and data |
| S | 2400–2450 | Amateur-satellite | Amateur missions |
| X | 8025–8400 | EESS (s-E) | Payload data of Earth-observation missions |
| Ka | 25 500–27 000 | EESS, space research (s-E) | High-rate payload data |

*[Source: ITU Radio Regulations 2024, Article 5; NASA SOA Chapter 9]*

![Figure 2.1](figures/out/fig_s8_02_1_allocations.png)

**Figure 2.1** — EOSAT-1's channels in the ITU allocations (simplified from RR Article 5, 2024). The lower panel zooms on the downlink: a HIGH-rung carrier at exactly 2200.0 MHz puts half of its spectrum in the adjacent mobile-satellite band.

### 2.2.1 VHF and UHF

VHF and UHF are attractive for small spacecraft because path loss is low (it rises with the square of frequency, Chapter 3), wire antennas a few tenths of a metre long give near-omnidirectional coverage without pointing, radios are small and cheap, and ground stations are simple. The price is narrow allocations, crowded spectrum, interference from terrestrial users, ionospheric effects (Faraday rotation of the polarisation, Chapter 8), and data rates limited to tens of kilobits per second. The amateur-satellite segment at 435–438 MHz is the most crowded of all, and its coordination comes with conditions that Section 2.2.4 sets out.

The space-operation allocations near 400 MHz and in the VHF bands at 137–138 and 148–150.05 MHz serve missions that do not qualify for the amateur bands. They are narrower and less used by small spacecraft, which is a reason to choose them as well as a constraint.

### 2.2.2 S-band 2025–2110 / 2200–2290 MHz

The S-band pair is the classic TT&C band for near-Earth missions. The Earth-to-space band 2025–2110 MHz and the space-to-Earth band 2200–2290 MHz are allocated on a primary basis to the space operation, Earth exploration-satellite and space research services, shared with terrestrial fixed and mobile services. CCSDS 401 lists them as the Category A 2 GHz bands and pairs them with the 221/240 coherent ratio (Section 2.3.2) [CCSDS401 §2.6.1].

The bands either side belong to other services. Below the uplink band, 2010–2025 MHz is allocated to fixed and mobile services; below the downlink band, 2170–2200 MHz is a mobile-satellite downlink band. Above them, 2110–2120 MHz and 2290–2300 MHz are reserved for deep-space research. A mission that places its carriers near those edges must keep its emissions inside its own band, which is a point Section 2.5 returns to.

S-band costs about 14 dB more path loss than UHF at the same range (20 log₁₀(2200/437.5) = 14.0 dB), which a patch antenna or a ground dish recovers. A 9 m ground dish at 2.2 GHz has a gain of about 43 dBi (Chapter 3), which a UHF Yagi cannot approach. Professional ground networks, including all five of EOSAT-1's stations, support S-band, and the band is wide enough for hundreds of kilobits per second.

### 2.2.3 X- and Ka-band for payload data

When the payload produces more data than an S-band link can carry, missions move it to X-band (EESS, 8025–8400 MHz) or Ka-band (25.5–27 GHz). Planet's high-speed radio on its 3U Doves crossed one gigabit per second at X-band using DVB-S2 with adaptive coding and modulation and a dual-circularly polarised antenna of about 15 dBi, at a DC power near 50 W [DEVARAJ19]. A Ka-band downlink of 320 Mbit/s has been demonstrated on a nanosatellite [LEVEQUE19]. Both need pointing: the spacecraft must aim a directive antenna at the station during the pass, which places requirements on the attitude subsystem that a TT&C link with a hemispherical patch does not. Chapter 10 sizes an X-band option for an EOSAT-1 successor.

### 2.2.4 Amateur-satellite bands and who may use them

The amateur service is defined in Article 1 as a service for self-training, intercommunication and technical investigation carried out by amateurs, that is, duly authorised persons interested in radio technique solely with a personal aim and without pecuniary interest; the amateur-satellite service uses space stations for the same purposes [ITU_RR]. The International Amateur Radio Union (IARU) coordinates frequencies for satellites in the amateur bands through its satellite advisory panel, using a request form and a published process [IARU_SAT].

The IARU's information paper states the consequence. A mission qualifies for amateur frequencies when its purpose fits the amateur service: education, amateur experimentation, open telemetry formats that amateurs can decode. A mission run by a company or an agency for its own operational or commercial purpose does not qualify, however small. The IARU coordinates a non-amateur mission in the amateur bands only when an administration directs it to in writing, and treats that as an exception [IARU_INFO].

*[Source: IARU, Amateur Satellites Short Info Paper; IARU Satellites coordination page]*

University CubeSats with an educational purpose and open data often meet the test. An Earth-observation mission with an operator, data users and a commercial or institutional purpose does not. Section 2.5 applies the test to EOSAT-1's beacon.

Three conditions come with the amateur route and are easy to miss. A licensed radio amateur is named as responsible for the station's transmissions, and the coordination request (version 40 of the IARU form at the time of writing) asks for that person. Signals are sent in clear, with telecommand as the exception, and the modulation and telemetry formats are published before launch, which bears on any plan to encrypt a downlink [IARU_INFO]. And coordination is not a licence: in Canada an amateur satellite still needs a space station spectrum licence from ISED, with its ITU filing, and its control stations need earth station licences even in amateur bands [TO BE CONFIRMED against ISED's fee schedule and CPC-2-6-01].

---

## 2.3 The frequency plan

A frequency plan states every carrier the spacecraft transmits or receives, with its tolerance and its bandwidth, and shows that each emission stays inside its allocation under all conditions: Doppler, oscillator error, temperature, ageing and every modulation mode. It also checks that the spacecraft's emitters do not fall in its own receivers' bands (Chapter 13 extends that check to harmonics and intermodulation).

### 2.3.1 Choosing channels inside an allocation

The steps are simple to list.

1. Choose the service and the band from the mission's purpose (Section 2.2).
2. Compute the bandwidth each mode occupies, from its symbol rate and pulse shaping (Section 2.3.5).
3. Add the frequency uncertainties: the spacecraft oscillator's tolerance for the downlink, and for the uplink the station's Doppler pre-compensation range if it applies one.
4. Place each carrier so that its occupied band, widened by those uncertainties, sits inside the allocation with a guard band to the edge.
5. If the transponder is coherent, choose the pair so that the downlink is the uplink times the turnaround ratio.
6. Check the plan against existing users of the band known to the administration, and adjust during coordination.

Step 4 is where a plan most often goes wrong, because the carrier frequency is a single number and the emission is a band. A carrier placed on an allocation edge puts half of its emission outside the allocation, whatever its bandwidth.

Step 6 can begin before the administration is involved. The ITU's Space Explorer, which replaced the older online network lists in December 2024, shows the filed satellite networks and their regulatory status. Its network lists are public without a login; the technical detail of a filing, such as its emissions, needs an ITU account [ITU_SPACEEXPLORER]. For the amateur bands the IARU publishes the status of every coordination request, and the community SatNOGS database lists transmitters that have been observed in orbit. None of these replaces coordination, but a team that looks before proposing a channel avoids proposing one that is plainly occupied.

### 2.3.2 Coherent and non-coherent transponders; the 221/240 ratio

A **coherent transponder** derives its downlink carrier from the received uplink carrier by a fixed frequency ratio. Because the downlink then carries the ground station's frequency reference, the station can measure two-way Doppler with the stability of its own hydrogen maser or rubidium standard, and can time a ranging signal turned around by the spacecraft. CCSDS 401 recommends a ratio of 221/240 for the 2 GHz bands, mapping uplinks in 2025–2120 MHz to downlinks in 2200–2300 MHz [CCSDS401 §2.6.1]:

$$f_{down} = \frac{240}{221} f_{up}$$

A **non-coherent transceiver** generates its downlink from its own oscillator. It is simpler and cheaper, and its downlink Doppler can still be measured one way against the spacecraft's oscillator, with that oscillator's error. Range must then come from elsewhere: GPS on board, or orbit determination from one-way Doppler and angles.

### Worked example 2.1 — Is EOSAT-1's channel pair coherent?

**Inputs.** `subsystems/ttc.yaml`: `ul_freq_mhz` 2025.0, `dl_freq_mhz` 2200.0. CCSDS 401 §2.6.1: ratio 240/221. Script: `analysis/ch02_frequency_plan.py`.

**Method.** Multiply the uplink by 240/221 and compare with the configured downlink; then divide the downlink by the same ratio to find the uplink a coherent transponder would need.

**Result.** 2025.0 × 240/221 = 2199.095 MHz, which is 905 kHz below the configured 2200.0 MHz. The configured ratio is 2200.0/2025.0 = 1.08642 against 240/221 = 1.08597. A coherent transponder with a 2200.0 MHz downlink would need an uplink of 2200.0 × 221/240 = 2025.833 MHz.

**Sanity check.** The offset of 905 kHz is far larger than any oscillator error (a ±2 ppm oscillator is ±4.4 kHz at 2200 MHz), so the mismatch cannot be a tolerance; the pair was chosen as two round numbers. Both computed frequencies fall inside the allocations, so a coherent pair near EOSAT-1's channels exists.

**Consequence.** EOSAT-1's transceiver, as configured, cannot provide coherent two-way Doppler. It can still be ranged. The configuration carries a ranging function (the telecommands `TTC_RANGING_START` and `TTC_RANGING_STOP`, the status `ranging_status` 0x0508, and the flight manual's ranging for orbit determination), and a ranging signal can be turned around without a coherent carrier (Chapter 6). This book therefore treats EOSAT-1 as a non-coherent transceiver with a ranging channel, which is also what S5 assumes in its orbit-determination examples [EXTENSION E6]. The slant range `range_km` 0x0509 is the ground's product, as the parameter list marks it. The finding is recorded as S8-DR-03 in Section 2.5.

### 2.3.3 Doppler and Doppler rate in LEO

The received frequency differs from the transmitted one by the Doppler shift, proportional to the rate of change of the range ρ between spacecraft and station:

$$f_D = -\frac{\dot{\rho}}{c} f_0$$

with $f_0$ the carrier frequency and $c$ the speed of light. The sign convention makes the received frequency high while the spacecraft approaches ($\dot\rho < 0$) and low while it recedes.

For a closed-form bound, take a circular orbit of radius $r = R_E + h$ and speed $v = \sqrt{\mu/r}$, a non-rotating spherical Earth, and a pass directly overhead. At elevation $e$ the line of sight makes an angle with the velocity whose cosine gives

$$\dot{\rho}_{max}(e) = v \frac{R_E \cos e}{R_E + h}$$

At the horizon this approaches $v R_E/(R_E+h)$, which is always below the orbital speed. The Doppler rate is largest at closest approach. Differentiating the range twice for the same overhead geometry gives the range acceleration at the zenith:

$$\ddot{\rho}_{TCA} = \frac{v^2 R_E}{(R_E + h)\,h}$$

which tends to the flat-Earth result $v^2/h$ as $R_E \to \infty$. The Doppler rate is $\dot f_D = -\ddot\rho f_0 / c$.

These closed forms give the scale. A real pass is shorter and lower than an overhead pass, the Earth rotates under the orbit (adding up to about 0.46 km/s at the equator, much less at EOSAT-1's high-latitude stations), and the orbit is not exactly circular. A propagated orbit settles the numbers.

### Worked example 2.2 — Doppler profile of EOSAT-1 passes

**Inputs.** `orbit.yaml`: TLE (epoch 2026-08-20 12:00 UTC, mean motion 15.24 rev/day, inclination 97.39°), `altitude_km` 513.0, `earth_radius_km` 6371.0; `planning/ground_stations.yaml`: station coordinates and 5° masks; carriers 2025.0, 2200.0 and 437.5 MHz. Script: `analysis/ch02_doppler.py`, which propagates the TLE with SGP4 for 48 h at 2 s steps, rotates the TEME state to an Earth-fixed frame by Greenwich mean sidereal time, and computes range rate at each station.

**Method.** Find every complete pass above the 5° mask in the 48 h (there are 103 across the five stations). Take the highest pass and the pass whose maximum elevation is closest to 10°. For each, compute the Doppler at the three carriers from the range rate, and the Doppler rate by differentiating it.

**Result.** Table 2.2 and Figure 2.2.

**Table 2.2** — Doppler of two EOSAT-1 passes from the propagated TLE, against the closed-form overhead bound at 513 km.

| Quantity | Svalbard, max el. 85.5° | Inuvik, max el. 10.1° | Closed form, overhead, 5° |
|---|---|---|---|
| Pass duration above 5° (s) | 548 | 326 | — |
| Minimum range (km) | 507.1 | 1706.3 | 513.0 |
| Maximum range rate (m/s) | 7087 | 4249 | 7016 |
| Maximum Doppler at 2025.0 MHz (kHz) | ±47.9 | ±28.7 | ±47.4 |
| Maximum Doppler at 2200.0 MHz (kHz) | ±52.0 | ±31.2 | ±51.5 |
| Maximum Doppler at 437.5 MHz (kHz) | ±10.3 | ±6.2 | ±10.2 |
| Maximum Doppler rate at 2200.0 MHz (Hz/s) | 790 | 235 | 767 (overhead, at zenith) |
| Maximum Doppler rate at 2025.0 MHz (Hz/s) | 728 | 217 | — |

*[Source: analysis/ch02_doppler.py output (SGP4, 48 h from TLE epoch, 2 s step)]*

![Figure 2.2](figures/out/fig_s8_02_2_doppler.png)

**Figure 2.2** — Doppler shift at the three EOSAT-1 carriers (left) and Doppler rate at 2200 MHz (right) for the highest pass in 48 h (Svalbard, 85.5°) and a pass peaking at 10.1° (Inuvik). The high pass sweeps ±52 kHz at S-band, with most of the sweep in the two minutes around closest approach.

**Sanity checks.** (1) The maximum range rate over all 103 passes is 7094 m/s, below the orbital speed of 7609 m/s at 513 km, as it must be. (2) The propagated value exceeds the closed-form 7016 m/s by 1 %. Two effects account for it: the TLE's mean geodetic altitude is about 506 km rather than 513 km (EOSAT-1 series baseline; D3 explains the difference), which raises the speed and lowers the horizon range; and the station's motion with the Earth's rotation adds a small component. (3) The Doppler rate of the 85.5° pass, 790 Hz/s, sits close to the overhead closed form of 767 Hz/s at 513 km; the propagated pass reaches a minimum range of 507 km, and the closed form evaluated at that altitude would rise by the ratio of the altitudes, about 1 %. The remaining difference comes from the Earth's rotation. (4) The ratio of Doppler between carriers equals the ratio of frequencies: 52.0/47.9 = 2200/2025 within the rounding.

For design, the downlink receiver at the station must search ±52 kHz plus the spacecraft oscillator error to acquire, and its carrier loop must track a rate of nearly 800 Hz/s at the top of a high pass. The spacecraft receiver sees ±47.9 kHz on the uplink unless the station pre-compensates. These figures size the acquisition range and loop bandwidth in Chapter 6, and they are why the UHF beacon, at a fifth of the Doppler, is the easier signal to find on a first pass with an uncertain orbit.

### 2.3.4 Oscillator accuracy, drift and the acquisition window

A spacecraft radio derives its carriers from a reference oscillator, usually a temperature-compensated crystal oscillator (TCXO) in a small transceiver, or an oven-controlled one (OCXO) where stability matters more than power. The oscillator error is stated in parts per million (ppm) and has three parts: the initial setting tolerance, the variation with temperature over the operating range, and the ageing over the mission. A frequency error of $\epsilon$ ppm at carrier $f_0$ is $\epsilon \times 10^{-6} f_0$.

On the downlink, the oscillator error shifts the transmitted carrier, and the station must search for it on top of the Doppler. On the uplink, the spacecraft's receiver measures the received carrier against its own reference, so its own oscillator error adds to the uplink Doppler in the receiver's search. The acquisition window of the receiver must cover the sum with margin, at the end of the mission as well as at the start.

The oscillator that matters here is the radio's own reference. EOSAT-1's on-board computer clock has a drift of 12 ppm in the configuration (EOSAT-1 series baseline), which governs onboard time and has nothing to do with the RF carriers. Confusing the two produces a frequency budget six times too wide.

### Worked example 2.3 — Oscillator and acquisition budget

**Inputs.** Receiver acquisition range ±60 kHz and reference TCXO ±2 ppm including temperature [EXTENSION E5]; TCXO ageing 1 ppm per year [ASSUMPTION: typical first-years ageing of a small TCXO, to be replaced by the selected part's datasheet]; design life 3 years (`eps.yaml` `design_life_years`, EOSAT-1 series baseline); maximum Doppler from Worked Example 2.2. Script: `analysis/ch02_frequency_plan.py`.

**Method.** Add the maximum Doppler and the oscillator error at the start and end of life, for the spacecraft receiver (uplink, no pre-compensation) and for the station receiver (downlink).

**Result.** Table 2.3.

**Table 2.3** — Frequency uncertainty that each receiver must acquire, EOSAT-1.

| Item | Spacecraft receiver, 2025.0 MHz | Station receiver, 2200.0 MHz |
|---|---|---|
| Maximum Doppler | ±47.9 kHz | ±52.0 kHz |
| TCXO, initial and temperature (±2 ppm) | ±4.05 kHz | ±4.40 kHz |
| Total, beginning of life | ±51.9 kHz | ±56.4 kHz |
| Ageing to end of life (3 ppm) | ±6.08 kHz | ±6.60 kHz |
| Total, end of life | ±58.0 kHz | ±63.0 kHz |
| Spacecraft acquisition range (E5) | ±60 kHz | — |
| Margin, beginning / end of life | 8.1 / 2.0 kHz | — |

*[Source: analysis/ch02_frequency_plan.py output]*

**Sanity check.** At the start of life the receiver has 8.1 kHz of acquisition margin, about 13 % of its range. Ageing consumes three quarters of it, leaving 2.0 kHz at the end of a three-year mission if the TCXO ages at the assumed rate. The ±60 kHz of extension E5 is therefore adequate, with little to spare at the end of life. Three remedies are available at no cost to the spacecraft: the station pre-compensates the uplink for the predicted Doppler, which removes most of the 47.9 kHz; the operations team measures the spacecraft's downlink offset on every pass and tracks the ageing, as O1 recommends for frequency trending; or the station sweeps its uplink across the window, which CCSDS 401 provides for with its acquisition sweep recommendations [CCSDS401]. The station side has no fixed window; its receiver must simply be configured to search ±63 kHz by the end of life.

### 2.3.5 Occupied bandwidth and unwanted emissions

The bandwidth a digital signal occupies follows from its channel symbol rate and its pulse shaping. For a phase-shift-keyed carrier shaped by a square-root raised-cosine (SRRC) filter of roll-off α, the spectrum is confined to

$$B = (1 + \alpha) R_s$$

where $R_s$ is the channel symbol rate. The symbol rate in turn follows from the information rate $R_b$, the code rates and the number of bits each symbol carries:

$$R_s = \frac{R_b}{r_{code}\, \log_2 M}$$

For EOSAT-1 the code rate combines the Reed–Solomon RS(255,223) code (rate 223/255), the frame overhead factor the configuration quotes (1107/1115) and, on the SAFE and LOW rungs, the rate-½ convolutional code. BPSK carries one bit per symbol and QPSK two.

The (1 + α)$R_s$ figure is the edge of the spectrum, where an ideal SRRC-shaped signal falls to zero. The ITU's *occupied bandwidth*, the band containing 99 % of the power, is narrower because the raised-cosine skirts carry little power. Integrating the raised-cosine power spectrum numerically for α = 0.35 places the 99 % points at 0.864 times (1 + α)$R_s$. Either figure may be the one a licence asks for, so the engineer states which is meant.

Outside the necessary bandwidth, the Regulations distinguish two domains of unwanted emission. The *out-of-band domain*, close to the carrier, contains emissions caused by the modulation itself; Recommendation ITU-R SM.1541 sets limits for it [ITU_SM1541]. Beyond it, the *spurious domain* contains harmonics, parasitic emissions, intermodulation and frequency-conversion products; Recommendation ITU-R SM.329 sets limits for them [ITU_SM329]. The boundary between the two lies, in general, at 250 % of the necessary bandwidth from the centre frequency. CCSDS 401 recommends that spurious emissions from a spacecraft be at least 60 dB below the unmodulated carrier [CCSDS401 §2.4.16]. Chapter 4 computes how pulse shaping and PA non-linearity set the out-of-band emission, and Chapters 7 and 13 the harmonics.

### Worked example 2.4 — Occupied bandwidth of the three rungs

**Inputs.** `ttc.yaml` `tm_rate_tiers` (rates, modulation, coding); `rfsim.yaml` `rrc_rolloff` 0.35, `tc_symbol_rate` 4000; frame factor 1115/1107 from the `ttc.yaml` comment. Script: `analysis/ch02_frequency_plan.py`.

**Method.** Compute the channel symbol rate of each rung, then the spectrum width (1 + α)$R_s$ and the 99 % power bandwidth.

**Result.** Table 2.4 and Figure 2.3.

**Table 2.4** — Channel symbol rate and bandwidth of EOSAT-1's rungs and of the telecommand uplink.

| Mode | Coded symbol rate (sym/s) | (1 + α)$R_s$ (kHz) | 99 % power bandwidth (kHz) | Information rate per hertz of (1 + α)$R_s$ (bit/s/Hz) |
|---|---|---|---|---|
| SAFE, 1 kbit/s BPSK, conv + RS | 2304 | 3.11 | 2.69 | 0.32 |
| LOW, 16 kbit/s BPSK, conv + RS | 36 856 | 49.76 | 43.00 | 0.32 |
| HIGH, 128 kbit/s QPSK, RS | 73 713 | 99.51 | 86.00 | 1.29 |
| TC uplink, 4000 sym/s BPSK | 4000 | 5.40 | 4.67 | — |

*[Source: analysis/ch02_frequency_plan.py output; the TC line assumes the same SRRC 0.35 shaping as the downlink, which the configuration does not state]*

![Figure 2.3](figures/out/fig_s8_02_3_rung_spectra.png)

**Figure 2.3** — Power spectra of the three rungs at equal total power. Each step up the ladder spreads the same power over a wider band; the HIGH rung is only twice as wide as LOW for eight times the information rate, because it drops the rate-½ convolutional code and carries two bits per symbol.

**Sanity check.** The (1 + α)$R_s$ values agree with the flight manual's 3.1, 49.8 and 99.5 kHz to within 0.05 kHz. The manual's column headed "symbol rate" gives 1, 16 and 64 kBd, which are the information rates divided by the bits per symbol before coding; the channel symbol rates after coding are 2.30, 36.86 and 73.71 ksym/s, and the bandwidths follow from those. The ratio of the HIGH to LOW bandwidths, 2.0, equals 8 (rate) × ½ (QPSK) × ½ (no convolutional code) × 1.0 (same RS and frame), as it should.

Every rung occupies less than 0.11 % of the 90 MHz downlink allocation, so EOSAT-1 is not short of spectrum. The spectral efficiency of the two BPSK rungs is low (0.32 bit/s per hertz) because the concatenated code more than doubles the symbol rate; that is the price of 7.5 dB of coding gain on a link that does not need it (Chapter 3 finds 36.5 dB of LOW margin at the worst station). Chapter 4 asks whether the modulation choices are right for the PA, and Chapter 5 whether the codes are right for the rungs.

---

## 2.4 What the RF engineer gives the licensing engineer

The licensing engineer assembles the application and the ITU filing; the RF engineer supplies the technical content and is answerable for its accuracy. For each emission, and for each receiver that needs protection, the application needs:

1. **Frequencies and tolerance.** Each carrier, with the maximum frequency error from the oscillator budget (Table 2.3), stated separately from Doppler.
2. **Bandwidth and emission designator.** The necessary bandwidth of each mode and the class of emission. The ITU designator combines the necessary bandwidth with three characters for the modulation of the main carrier, the nature of the modulating signal and the type of information; a 49.8 kHz BPSK telemetry carrier, for example, is written 49K8G1D in that scheme (G for phase modulation, 1 for a single channel of digital information without a subcarrier, D for data). The administration's form decides which bandwidth figure it wants; the engineer gives both definitions of Section 2.3.5 where in doubt.
3. **Power.** The maximum power at the antenna input for each mode and PA level, and the peak EIRP. For EOSAT-1 that means stating the 5.0 W PA level as well as the 2.0 W nominal level, because the licence must cover the highest power the spacecraft can command.
4. **Antenna characteristics.** Gain, pattern (or a reference pattern), polarisation, and for a spacecraft without pointing, the statement that the antenna is not steered.
5. **Power flux-density at the Earth's surface.** Computed from the peak EIRP and the slant range against elevation, per reference bandwidth, for comparison with the Article 21 limits. Chapter 15 does this for EOSAT-1.
6. **Orbit and operating period.** Orbital elements, the number of spacecraft, the planned start and duration of operations, and the end-of-life disposal.
7. **Ground stations.** Location, antenna diameter and gain, G/T, transmit power and EIRP, minimum elevation.
8. **Receiver data.** Noise temperature and the protection criterion of each spacecraft receiver, which other operators use in coordination.
9. **Measured confirmation.** After the unit tests (Chapter 14), the measured spectrum, power and frequency, so that the licence describes the flight hardware and not a datasheet.

The data change as the design matures. A frequency plan fixed at the preliminary design review may move at coordination; a PA level added late may need an amended filing. Keeping one configuration-controlled RF data sheet, from which both the licence data and the operations database are generated, is the practice Chapter 15 recommends and that Appendix B implements for EOSAT-1.

*[Source: ITU Handbook on Small Satellites (2023); ISED CPC-2-6-02 Issue 7]*

---

## 2.5 EOSAT-1's frequency plan, checked

Table 2.5 lists EOSAT-1's emissions and receivers with their allocations, and the checks of this chapter.

**Table 2.5** — EOSAT-1 frequency plan as configured, with the checks of Chapter 2.

| Carrier | Frequency | Allocation used | Bandwidth, widest mode | Check | Result |
|---|---|---|---|---|---|
| S-band downlink | 2200.0 MHz | 2200–2290 MHz, space operation / EESS (s-E) | 99.51 kHz (HIGH) | Inside allocation incl. ±4.4 kHz TCXO | **Fails**: emission extends 54.2 kHz below 2200 MHz |
| S-band uplink | 2025.0 MHz | 2025–2110 MHz, space operation / EESS (E-s) | 5.40 kHz (TC) | Inside allocation incl. station Doppler pre-compensation | **Fails**: emission extends 2.7 kHz below 2025 MHz, 50.6 kHz with pre-compensation |
| Coherent turnaround | 2025.0 / 2200.0 MHz | CCSDS 221/240 | — | 240/221 ratio | Not coherent (905 kHz offset) |
| UHF beacon | 437.5 MHz | 435–438 MHz, amateur-satellite (secondary) | 3.11 kHz | Inside allocation incl. TCXO | Passes (497.6 kHz to the upper edge) |
| UHF beacon | 437.5 MHz | as above | — | Eligibility for amateur-satellite service | Does not meet the amateur-service definition |
| Spacecraft receiver acquisition | ±60 kHz (E5) | — | — | Doppler + TCXO + ageing | Passes with 2.0 kHz at end of life |

*[Source: analysis/ch02_frequency_plan.py output; sim/configs/eosat1/subsystems/ttc.yaml; ITU RR Article 5; IARU short info paper]*

The checks lead to design-review findings, each recorded with options; the configuration is left unchanged.

**S8-DR-02 — Both S-band carriers sit on the lower edges of their allocations.** The downlink carrier at 2200.0 MHz is the lower edge of the 2200–2290 MHz band, so half of the downlink power, in every mode, falls in 2170–2200 MHz, a mobile-satellite downlink band. On the HIGH rung the emission extends 49.8 kHz below the edge, or 54.2 kHz with the TCXO tolerance. The uplink carrier at 2025.0 MHz is the lower edge of the 2025–2110 MHz band; the telecommand emission extends 2.7 kHz into the fixed and mobile band below, and 50.6 kHz once the station pre-compensates the uplink Doppler, which shifts its transmitted frequency down by up to 47.9 kHz while the spacecraft approaches. No administration would license either carrier as configured.

Options:

1. Move both carriers inside their bands with a coherent pair, for example a downlink at 2205.0 MHz and an uplink at 2205.0 × 221/240 = 2030.4375 MHz. The downlink emission then clears the edge by 4946 kHz and the uplink, with pre-compensation, by 5387 kHz, and the transceiver gains the option of coherent operation. Path loss rises by 0.020 dB on the downlink and 0.023 dB on the uplink, which no budget notices.
2. Move both carriers inward by any amount larger than half the widest bandwidth plus the frequency uncertainties, keeping a non-coherent pair (for example 2201.0/2026.0 MHz), and accept that the pair remains non-coherent.
3. Keep the round-number frequencies for teaching in the simulator, and state in every chapter that uses them that a flight plan would move them.

Analysis behind the finding: Worked Examples 2.1, 2.3 and 2.4, and Table 2.5. The choice of channel inside the band is finally the administration's at coordination; the engineer's job is to propose a plan that stays inside the band in every mode. This book uses option 3 in its numbers, because a 5 MHz shift changes no budget at the 0.1 dB level, and recommends option 1 for a flight plan.

**S8-DR-03 — Non-coherent pair with a ranging function.** Worked Example 2.1 shows that 2025.0/2200.0 MHz is not a 221/240 pair, yet the configuration commands ranging, reports a ranging status and lists a slant range. Options: (1) treat EOSAT-1 as non-coherent with no ranging, and compute range on the ground from GPS-based orbit determination; (2) keep the non-coherent pair and give the transceiver a ranging channel that turns the ranging signal around, which yields two-way range and no two-way Doppler, with the transponder delay calibrated before launch [EXTENSION E6]; (3) adopt a coherent pair (option 1 of S8-DR-02 gives one) and a coherent transponder, which adds two-way Doppler at the cost of a different radio class (Chapter 6). The first edition of this volume followed option 1. It now follows option 2, because the configuration provides the ranging commands and S5, *Orbit Determination, Control and Propulsion*, builds its GPS-denied examples on two-way range from the five stations with no range-rate (S5 extension X2). The range accuracy S5 assumes, 10 m of noise and a 5 m station bias, is S5's assumption and still has to be supported by a transponder delay budget from this volume (open question Q4 of the plan).

**S8-DR-04 — UHF beacon in the amateur-satellite band.** The beacon's 437.5 MHz carrier lies in the 435–438 MHz amateur-satellite segment, where the configuration states it is "IARU-coordinated". Technically the beacon fits the band comfortably: its 3.11 kHz emission clears the upper edge by 497.6 kHz with the oscillator tolerance. EOSAT-1, however, is an Earth-observation mission with an operator and data users, and its purpose does not meet the amateur-service definition. Under the IARU's rules it would be coordinated in the amateur band only on the written direction of its administration [IARU_INFO].

Options:

1. Keep 437.5 MHz, publish the beacon format so that amateurs can decode it, and seek an administration's written direction for IARU coordination, accepting that it may be refused.
2. Move the beacon to a space-operation allocation near 400 MHz (for example 400.15–401 MHz, space-to-Earth), licensed with the S-band chain under the mission's own filing. The path loss falls by 20 log₁₀(437.5/400.5) = 0.77 dB at 400.5 MHz, or 0.75 dB at 401.5 MHz, so the beacon margin of Chapter 3 rises slightly; the dipole length scales with wavelength (Chapter 9), and the ground stations listening for it need a receiver for the new band.
3. Keep 437.5 MHz in the simulator for teaching, with this caveat stated wherever the beacon band matters.

Analysis behind the finding: Section 2.2.4 and the eligibility test it describes. The decision is shared with volume L1, which owns the licensing route; this book uses option 3 in its numbers and recommends option 2 for a flight mission (open question Q5 of the plan; EXTENSION E12). The EOSAT-1 series baseline lists the beacon band among the shared findings for L1 and S8.

---

## 2.6 Verification of this chapter's results

The coherent check, the bandwidths, the edge clearances and the oscillator budget are computed by `analysis/ch02_frequency_plan.py`; the Doppler figures by `analysis/ch02_doppler.py`, which propagates the configured TLE with the SGP4 library and imports no simulator code. Independent checks are recorded in `analysis/NUMBERS_ch02.md`: the propagated range rates stay below orbital speed and within 1 % of the closed-form overhead bound; the propagated Doppler rate matches the closed-form zenith value within 3 %, with the residual explained by altitude and Earth rotation; the bandwidths match the flight manual; the 99 % bandwidth of the numerical integration matches the analytic raised-cosine integral; and the frequency ratios check by hand. On the hardware, every number in Table 2.5 becomes a unit test in Chapter 14: carrier frequency and its drift over temperature in thermal vacuum, occupied bandwidth and spurious emissions on a spectrum analyser, and receiver acquisition with a swept, Doppler-profiled uplink from a signal generator.

## Summary

Spectrum is allocated by the ITU Radio Regulations to services, by band and direction, and licensed by national administrations; in Canada that is ISED under CPC-2-6-02. Small spacecraft use space-operation, space-research and Earth exploration-satellite allocations at VHF, UHF and S-band for TT&C, X- and Ka-band for payload data, and the amateur-satellite bands only when their purpose fits the amateur service. A frequency plan places each emission, widened by oscillator error and, on the uplink, by Doppler pre-compensation, inside its allocation with a guard band; it checks coherent ratios if the transponder is coherent, and sizes receiver acquisition from Doppler, oscillator tolerance and ageing.

For EOSAT-1, the propagated orbit gives ±52.0 kHz of downlink Doppler and up to 790 Hz/s of Doppler rate; the ±60 kHz receiver window covers the uplink with 2.0 kHz to spare at end of life. The rungs occupy 3.11, 49.76 and 99.51 kHz by the configuration's definition, 2.69, 43.00 and 86.00 kHz by the ITU's 99 % definition. The checks produced findings for the design review: both S-band carriers sit on the lower edges of their bands (S8-DR-02), the pair is not coherent though the configuration commands ranging, which a non-coherent ranging channel can provide (S8-DR-03), and the beacon uses an amateur band the mission does not qualify for (S8-DR-04).

## Problems

**2.1** Classify each mission by the ITU service its TT&C would most likely be filed under, and say whether the amateur-satellite bands are open to it: (a) a university 1U with open telemetry built by students; (b) a commercial 6U imaging constellation; (c) an agency 12U science mission; (d) a 3U technology demonstration by a company, with open telemetry; (e) EOSAT-1. *Answer: (a) amateur-satellite, eligible; (b) EESS or space operation, not eligible; (c) space research or space operation, not eligible; (d) space operation, not eligible (commercial purpose) unless an administration directs otherwise; (e) EESS or space operation, not eligible.*

**2.2** A 6U spacecraft at 513 km carries an X-band payload transmitter at 8200 MHz. Compute the maximum Doppler shift at a 5° elevation for an overhead pass, using the closed form of Section 2.3.3 with EOSAT-1's orbit, and the Doppler rate at zenith. *Answer: ±192 kHz; 2.86 kHz/s.*

**2.3** A UHF transceiver at 437.5 MHz uses a TCXO of ±2 ppm. What frequency range must its ground receiver search on EOSAT-1's orbit, beginning of life, if the Doppler is the 10.3 kHz of Table 2.2? *Answer: ±11.2 kHz (10.3 kHz Doppler + 0.875 kHz oscillator).*

**2.4** Choose a coherent uplink for a downlink at 2245.0 MHz with the CCSDS 221/240 ratio, and check that both carriers are inside their allocations. *Answer: 2067.2708 MHz; both inside.*

**2.5** Compute the channel symbol rate, (1 + α)$R_s$ bandwidth and 99 % bandwidth of a 1 Mbit/s QPSK downlink with a rate-½ LDPC code and SRRC α = 0.35 (ignore frame overhead). *Answer: 1.0 Msym/s; 1.35 MHz; 1.17 MHz.*

**2.6** A university team proposes a 3U with a 145.9 MHz amateur beacon and a 2.4 GHz amateur downlink for an educational Earth-imaging experiment whose images will be published openly. A company offers to buy the images for a fee after launch. Discuss the team's amateur-band eligibility before and after the offer, citing the definitions of Section 2.2.4. *Answer outline: before the offer, the radio links may qualify only if the mission's use of the amateur bands serves the amateur service (open formats, amateur stations taking part, technical investigation of radio technique); the imaging purpose itself is not an amateur purpose, so IARU coordination is uncertain. After the offer the operator has a pecuniary interest, which RR 1.56 excludes: the downlink must move to a non-amateur allocation (space research or EESS), or the sale must be dropped.*

**2.7** List the licensing data of Section 2.4 for EOSAT-1's HIGH rung, with values from this chapter and Chapter 1 where available, and mark which items need Chapters 3, 11 and 15. *Answer outline: 2200.0 MHz (to be moved, S8-DR-02), ±4.4 kHz; 99.5 kHz necessary bandwidth (86.0 kHz at 99 %), emission class G1D; 2.0 W nominal and 5.0 W maximum at the antenna port; patch pattern from Chapter 11; PFD from Chapter 15.*

**2.8** Draft a frequency plan for a two-radio 3U: a UHF TT&C transceiver at 9.6 kbit/s GMSK and an S-band downlink at 256 kbit/s QPSK with a rate-½ code, in a space-operation filing. Choose the bands and carriers, compute the bandwidths, state the oscillator tolerance you assume, and show the edge clearances. *Answer: depends on choices; a correct plan keeps every emission, widened by tolerance and Doppler pre-compensation, inside its allocation with a stated guard.*

## References

[CCSDS401] CCSDS 401.0-B-32, *Radio Frequency and Modulation Systems — Part 1*, 2021.
[DEVARAJ19] Devaraj et al., "Planet High Speed Radio: Crossing Gbps from a 3U CubeSat", SmallSat 2019.
[ECSS_E50_05] ECSS-E-ST-50-05C Rev.2, *Radio frequency and modulation*, 2011.
[IARU_INFO] IARU, *Amateur Satellites Short Info Paper*.
[IARU_SAT] IARU, "Satellites" coordination page.
[ISED_CPC] ISED, CPC-2-6-02, Issue 7, 2026.
[ISED_SMSE008] ISED, Decision SMSE-008-22, licensing and fee framework for earth and space stations, 2022.
[ITU_HBSS] ITU-R, *Handbook on Small Satellites*, 2023.
[ITU_RR] ITU, *Radio Regulations*, Edition of 2024.
[ITU_SA2312] ITU-R Report SA.2312-0, 2014.
[ITU_SM1541] ITU-R Recommendation SM.1541-7, 2024.
[ITU_SM329] ITU-R Recommendation SM.329-13, 2024.
[ITU_SMALLSAT] ITU-R, "Small Satellites Support" page.
[ITU_SPACEEXPLORER] ITU-R, *Space Explorer* (filed satellite networks).
[LEVEQUE19] Leveque et al., "Unlocking the Next Generation of Nano-Satellite Missions with 320 Mbps Ka-Band Downlink", SmallSat 2019.
[NASA_SOA9] NASA, *State-of-the-Art of Small Spacecraft Technology*, Chapter 9, Communications.
