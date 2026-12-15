# Chapter 4 — Radio Regulations for Spacecraft Engineers

> **Recommended background.** Link budgets as in *Concurrent Spacecraft Design* (D1) and the EOSAT-1 rate ladder of *Spacecraft Mission Operations* (O1) Chapter 10; the hierarchy of obligations in Chapter 1 of this volume. *Spacecraft Communications* (S8) designs the radios; this chapter covers the rules they must meet. Chapter 5 takes the numbers computed here into the ITU filing and the ISED application, and Chapter 6 deals with the amateur-satellite band.

Every transmitter on a spacecraft uses a frequency that someone else also uses, and the ITU Radio Regulations are the treaty-level rules that let them share it. For a small-satellite engineer the Regulations are a design input of the same kind as a thermal environment: they say which frequencies a mission may use for which purpose, on what terms, with how much power arriving at the ground, with what spectrum shape, and with what means of switching the transmitter off. A licence application in Canada has to demonstrate compliance with them in detail, with assumptions, methods and calculations [ISED-CPC-2-6-02, s. 5.1.4]. This chapter teaches how to read the Regulations for that purpose: the structure of the four volumes, the services and the Table of Frequency Allocations, the power flux-density limits of Article 21, the emission-cessation duty of Article 22, emission designators and necessary bandwidth, and the limits on unwanted emissions. The worked examples compute EOSAT-1's emission designators and test its S-band downlink against Article 21. The second example finds that, as configured, the downlink exceeds the Article 21 limit on every rung of its rate ladder, by 12.2 to 24.8 dB at nominal power, and works out the design responses.

All provisions are quoted from the 2024 edition of the Radio Regulations, which incorporates the decisions of WRC-23 and whose provisions mostly entered into force on 1 January 2025 [ITU-RR-24]. Statements about Canadian procedure are dated to 1 December 2026.

## Learning outcomes

By the end of this chapter, you will be able to:

1. Navigate the Radio Regulations: services, allocations and footnotes, and Articles 5, 9, 11, 21, 22 and 25 and Appendices 1 to 4
2. Determine whether a band can be used for a mission and on what status (primary, secondary, or on a non-interference basis)
3. Compute the power flux-density at the Earth's surface from a space station and compare it with Table 21-4
4. Derive a per-mode transmit power cap and its effect on link margin
5. Specify the emission-cessation function required by No. 22.1 as a verifiable design requirement

---

## 4.1 The ITU and the Radio Regulations

The International Telecommunication Union is the UN specialised agency for telecommunications. Its Radiocommunication Sector (ITU-R) has three parts an engineer meets: the World Radiocommunication Conferences (WRC), which revise the Radio Regulations, normally every three to four years; the Radiocommunication Bureau (BR), which examines and records frequency assignments; and the study groups, which produce ITU-R Recommendations and Reports. The Radio Regulations themselves complement the ITU Constitution and Convention and bind the Member States that have accepted them. A licensee in Canada is bound by them directly through ISED's standard conditions, which make the licensee's use of spectrum subject to the Regulations "as amended from time to time" [ISED-N2, condition 3].

The 2024 edition has four volumes [ITU-RR-24]:

- **Volume 1, Articles.** Definitions (Article 1), the Table of Frequency Allocations (Article 5), the coordination and notification procedures (Articles 9 and 11), and the provisions for services and stations (Articles 21, 22 and 25 among them).
- **Volume 2, Appendices.** Among them Appendix 1 (classification of emissions and necessary bandwidth), Appendix 2 (frequency tolerances), Appendix 3 (spurious emissions) and Appendix 4 (the data an administration supplies for advance publication, coordination and notification).
- **Volume 3, Resolutions and Recommendations** adopted by conferences, among them Resolution 32 on short-duration missions (Chapter 5).
- **Volume 4, ITU-R Recommendations incorporated by reference.**

Provisions are cited by number ("No. 21.16"), not by page, and the numbers survive across editions unless a conference renumbers them. A citation in a licence application should give the provision number and the edition, for example "RR (2024) No. 21.16, Table 21-4".

The ITU publishes the Regulations free of charge in electronic form for personal use. Every quotation in this chapter was checked against the 2024 English edition, which is the version a Canadian application cites until WRC-27's revision enters into force [ITU-RR-24].

---

## 4.2 Services and allocations

### 4.2.1 The services a small satellite uses

The Regulations allocate frequency bands to *radiocommunication services*, defined in Article 1. Four matter to an Earth-observation CubeSat.

- **Space operation service** (No. 1.23): concerned exclusively with the operation of spacecraft, in particular space tracking, space telemetry and space telecommand. A note to the definition adds that these functions will normally be provided within the service in which the space station is operating.
- **Earth exploration-satellite service (EESS)** (No. 1.51): between earth stations and space stations in which information on the characteristics of the Earth and its natural phenomena, including the state of the environment, is obtained by sensors on satellites, and may be distributed to earth stations within the system.
- **Space research service** (No. 1.55): spacecraft or other objects in space used for scientific or technological research.
- **Amateur-satellite service** (No. 1.57): space stations on Earth satellites used for the same purposes as the amateur service, which is defined as self-training, intercommunication and technical investigations by duly authorised persons "solely with a personal aim and without pecuniary interest" (No. 1.56).

A mission's links are each assigned to a service. EOSAT-1's S-band link carries housekeeping telemetry and telecommand (space operation) and ocean-colour image data (EESS); both services are allocated in the bands it uses (§4.2.2), so its filing can declare them both. Its UHF beacon is a different matter, taken up in Chapter 6: it sits in a band whose satellite use is limited to the amateur-satellite service, and an Earth-observation mission's telemetry beacon does not obviously meet the definition of No. 1.56.

*[Source: ITU-RR-24, Nos. 1.23, 1.51, 1.55, 1.56, 1.57]*

### 4.2.2 Reading the Table of Frequency Allocations

Article 5 divides the world into three Regions (Canada and the United States are in Region 2; Europe and Africa in Region 1) and allocates each band, Region by Region, to one or more services. Each entry in the Table lists services in capitals (primary) or in normal characters (secondary), followed by the numbers of footnotes that modify the allocation. Figure 4.1 redraws the entries around EOSAT-1's two downlinks.

![Figure 4.1](figures/out/fig_L1_04_1_allocation.png)

**Figure 4.1** — Allocations around EOSAT-1's downlinks, redrawn from RR (2024) Article 5. Top: 2 170 to 2 450 MHz; the 2 200 to 2 290 MHz band (shaded) is allocated in all three Regions to space operation, EESS and space research (space-to-Earth and space-to-space) on a primary basis, shared with the fixed and mobile services. Bottom: 430 to 440 MHz in Regions 1 and 2. In Region 2, which includes Canada, radiolocation is primary and the amateur service secondary; footnote No. 5.282 permits the amateur-satellite service in 435 to 438 MHz subject to not causing harmful interference. Footnotes not shown in full.

*[Source: ITU-RR-24, Art. 5; figure script `figures/scripts/fig_L1_04_1_allocation.py`]*

**2 200 to 2 290 MHz.** The band is allocated in all Regions to SPACE OPERATION (space-to-Earth)(space-to-space), EARTH EXPLORATION-SATELLITE (space-to-Earth)(space-to-space), FIXED, MOBILE (with footnote 5.391) and SPACE RESEARCH (space-to-Earth)(space-to-space), with footnote 5.392 [ITU-RR-24, Art. 5]. Five services share the band on equal primary terms. No. 5.391 asks administrations not to introduce high-density mobile systems in 2 025–2 110 and 2 200–2 290 MHz, and No. 5.392 urges measures to ensure that space-to-space transmissions do not constrain the Earth-to-space and space-to-Earth links. The companion uplink band 2 025–2 110 MHz is allocated to the same space services in the Earth-to-space direction. EOSAT-1's 2 200.0 MHz downlink and 2 025.0 MHz uplink (`ttc.yaml`) sit at the lower edges of these bands; the downlink is therefore on primary status for both of the services it carries.

In Canada the national rules for this band and for 2 025 to 2 110 MHz were under review on 15 December 2026: ISED consulted in 2026 on a policy and licensing framework for the two bands and intends it to take effect in spring 2027 (Chapter 5 §5.3.7) [ISED-SMSE-010-26]. The international allocation described here is not affected.

**435 to 438 MHz.** In Region 1 the band 432–438 MHz is allocated to the AMATEUR and RADIOLOCATION services on a primary basis and to Earth exploration-satellite (active) on a secondary basis; in Region 2 RADIOLOCATION is primary and Amateur secondary, with the same secondary EESS (active) entry [ITU-RR-24, Art. 5]. Footnote 5.282 adds that in 435–438 MHz (and several other bands) "the amateur-satellite service may operate subject to not causing harmful interference to other services operating in accordance with the Table", and requires administrations that authorise it to ensure that any harmful interference is immediately eliminated in accordance with No. 25.11. There is no allocation in this band to the space operation service. A satellite in the amateur-satellite service may therefore use 437.5 MHz in Canada on a non-interference basis, beneath a primary radiolocation service; a satellite in any other space service has no allocation here at all.

**Footnotes are part of the allocation.** CPC-2-6-02 asks an applicant to include the full text of every international and Canadian footnote relating to each band requested, or, for footnotes that are not relevant, the reference and a short explanation [ISED-CPC-2-6-02, s. 5.1.4]. An application that omits them is incomplete.

### 4.2.3 Primary, secondary and non-interference status

The Regulations give three levels of right, and an engineer must know which a link has before relying on it [ITU-RR-24, Nos. 5.23–5.32, 5.43, 4.4].

- A **primary** service has equal rights with the other primary services in the band; coordination between them follows the procedures of Article 9 where they apply.
- A station of a **secondary** service shall not cause harmful interference to stations of primary services, to which frequencies are already assigned or may be assigned later, and cannot claim protection from them; it can claim protection from other secondary stations assigned later (Nos. 5.28–5.31).
- A service permitted by a footnote "subject to not causing harmful interference" also cannot claim protection from the service it must not interfere with (No. 5.43). Amateur-satellite use of 435–438 MHz under No. 5.282 has this status.
- An assignment that **departs from the Table** altogether can be made by an administration only on the express condition that it causes no harmful interference to, and claims no protection from, stations operating in accordance with the Regulations (No. 4.4).

The practical meaning is about risk. A primary assignment is protected and must itself coordinate. A secondary or non-interference assignment works until a primary user complains, and then it must stop or move. EOSAT-1's S-band link is primary. Its beacon, if authorised as amateur-satellite, would be on a non-interference basis under a primary radiolocation allocation in Region 2; if authorised as space operation, it would be an assignment not in accordance with the Table, under No. 4.4 (Chapter 6 weighs these).

---

## 4.3 Power flux-density limits (Article 21, Section V)

### 4.3.1 No. 21.16 and Table 21-4

Bands shared between space services and terrestrial fixed and mobile services need a rule that protects the terrestrial receivers, which point near the horizon and cannot avoid a satellite's signal. Article 21, Section V supplies it:

> The power flux-density at the Earth's surface produced by emissions from a space station, including emissions from a reflecting satellite, for all conditions and for all methods of modulation, shall not exceed the limit given in Table 21-4. [ITU-RR-24, No. 21.16]

The provision continues that the limit relates to the power flux-density (PFD) obtained under assumed free-space propagation and applies to emissions of a space station of the service indicated "where the frequency bands are shared with equal rights with the fixed or mobile service". The 2 200–2 290 MHz band is shared on equal terms with the primary FIXED and MOBILE services (§4.2.2), so the limit applies to EOSAT-1's downlink. The relevant row of Table 21-4 covers 2 200–2 300 MHz for EESS, space research and space operation (space-to-Earth and space-to-space), and gives, in a reference bandwidth of 4 kHz, as a function of the angle of arrival $\delta$ above the horizontal plane [ITU-RR-24, Table 21-4]:

$$\mathrm{PFD_{lim}}(\delta) = -154\ \mathrm{dB(W/m^2)}, \quad 0^\circ \le \delta \le 5^\circ$$

$$\mathrm{PFD_{lim}}(\delta) = -154 + 0.5(\delta - 5)\ \mathrm{dB(W/m^2)}, \quad 5^\circ < \delta \le 25^\circ$$

$$\mathrm{PFD_{lim}}(\delta) = -144\ \mathrm{dB(W/m^2)}, \quad 25^\circ < \delta \le 90^\circ$$

The same values apply to 2 025–2 110 MHz space-to-space links and to several bands around 1.5 to 1.7 GHz. A footnote explains that they protect line-of-sight fixed links [ITU-RR-24, No. 21.16.3]. No. 21.17 allows the limits to be exceeded on the territory of a country whose administration has so agreed [ITU-RR-24, No. 21.17]. Table 21-4 has no row below 1 518 MHz, so the UHF beacon at 437.5 MHz is not subject to a PFD limit of this kind.

Canada asks for the demonstration explicitly. An applicant must identify, for each band, the applicable technical requirements "including limits of power flux density from space stations" and "demonstrate how those technical requirements will be met, including applicable assumptions, methodologies and calculations" [ISED-CPC-2-6-02, s. 5.1.4].

### 4.3.2 Derivation: EIRP, slant range and reference bandwidth

A space station radiating an EIRP $P_t G_t$ towards a point at slant range $d$ produces, in free space, a flux density

$$\Phi = \frac{P_t G_t}{4\pi d^2}\ \mathrm{W/m^2}.$$

In decibels, with EIRP in dBW and $d$ in metres,

$$\Phi_{\mathrm{dB}} = \mathrm{EIRP} - 10\log_{10}\left(4\pi d^2\right)\ \mathrm{dB(W/m^2)}.$$

The slant range to a point that sees the satellite at elevation $\delta$, for a satellite at height $h$ above a spherical Earth of radius $R_E$, follows from the triangle formed by the Earth's centre, the point and the satellite:

$$d(\delta) = -R_E\sin\delta + \sqrt{R_E^2\sin^2\delta + h(h + 2R_E)}.$$

At nadir ($\delta$ = 90°) it reduces to $d = h$, and at $\delta$ = 0 to $\sqrt{h(h+2R_E)}$, the distance to the horizon. For EOSAT-1 at 513 km it gives 2 111.7 km at 5°, 1 726.8 km at 10°, 1 055.9 km at 25°, 700.3 km at 45° and 513.0 km at 90° [NUMBERS H3].

The limit applies to the power in any 4 kHz of the spectrum. If $p(f)$ is the power spectral density normalised so that it integrates to 1, the fraction of the carrier's power in the worst 4 kHz window is

$$\eta_4 = \max_{f_0}\int_{f_0}^{f_0 + 4\,\mathrm{kHz}} p(f)\, df,$$

and the quantity compared with Table 21-4 is

$$\mathrm{PFD_{4\,kHz}}(\delta) = \mathrm{EIRP} - 10\log_{10}\left(4\pi d(\delta)^2\right) + 10\log_{10}\eta_4.$$

### 4.3.3 Spectrum shape and the worst 4 kHz

For a phase-shift-keyed carrier with root-raised-cosine filtering (roll-off $\alpha$) the transmitted power spectrum has a raised-cosine shape: flat over $|f| \le (1-\alpha)R_s/2$, rolling off to zero at $(1+\alpha)R_s/2$, where $R_s$ is the symbol rate. With the spectrum normalised to unit power, the flat top has density $1/R_s$. Two cases follow.

- If the flat top is wider than 4 kHz, $(1-\alpha)R_s \ge 4$ kHz, the worst window sits inside it and $\eta_4 = 4000/R_s$ exactly.
- If the whole occupied bandwidth $(1+\alpha)R_s$ is narrower than 4 kHz, the entire carrier fits in one window and $\eta_4 = 1$.

Between the two, $\eta_4$ must be integrated numerically. For EOSAT-1 the SAFE rung falls in the second case ($(1+\alpha)R_s$ = 3 110 Hz) and the LOW and HIGH rungs in the first ($(1-\alpha)R_s$ = 23 957 Hz and 47 913 Hz). The script `analysis/ch04_radio.py` integrates the raised-cosine spectrum to check this and obtains $\eta_4$ = 1.00000, 0.10853 and 0.05426, equal to $\min(1, 4000/R_s)$ to five decimals.

The second case contains a design trap. When $R_s$ < 4 kHz, the PFD in 4 kHz equals the total PFD and does not depend on the data rate. Lowering a beacon's bit rate to improve its link margin does nothing for its Article 21 compliance, and a low-rate mode of a radio that complies at its high rate can fail at the same transmit power. Problem 4.5 asks for the algebra.

The values of $\eta_4$ above assume random data. No. 21.16 applies "for all conditions and for all methods of modulation", which includes a carrier sent unmodulated (for acquisition or in a test mode) and a data stream with long repeated patterns, such as idle fill, which puts power into discrete spectral lines. An unmodulated carrier has $\eta_4 = 1$ whatever the rung, so at 2 W the LOW and HIGH rungs would show the SAFE rung's 24.8 dB excess. The radio design therefore needs two further rules: scramble the transmitted data (a pseudo-randomiser in the channel coding) so that the spectrum stays close to the shape assumed here, and either never radiate an unmodulated carrier or treat that mode as a rung of its own with its own power cap.

### 4.3.4 Design responses

The excess over the limit at any elevation is

$$\Delta(\delta) = \mathrm{PFD_{4\,kHz}}(\delta) - \mathrm{PFD_{lim}}(\delta),$$

and a design complies if $\max_\delta \Delta \le 0$. There are four ways to reduce it.

1. **Reduce the radiated power** by $\max_\delta \Delta$ for each mode. This costs link margin dB for dB, and a mission with large margins can afford it.
2. **Spread the spectrum** so that less power falls in each 4 kHz: a higher symbol rate, or direct-sequence spreading at chip rate $R_c$, reduces $\eta_4$ to $4000/R_c$. This costs bandwidth, which in 2 200–2 290 MHz is limited by the assignment, and receiver complexity.
3. **Shape the antenna pattern** so that the gain towards the elevations where the excess is largest is lower. Because the limit is flat above 25° and the range is shortest at nadir, the excess for a nadir-pointing antenna with a constant or peaked pattern is largest at nadir; a pattern with reduced gain at nadir (an isoflux shape) moves the PFD towards the limit's shape.
4. **Seek an agreement under No. 21.17** with the administrations on whose territory the limit would be exceeded. For a sun-synchronous satellite that passes over most of the Earth this is not practical.

Options 1 and 2 are the practical ones for a small satellite. Report ITU-R SA.2312 notes that nanosatellite transmitters are typically around 1 W and rarely above 5 W, and warns that even at these powers the power spectral density can be high [ITU-SA2312]; a narrow-band carrier from a small satellite can exceed a PFD limit written with large satellites' spread signals in mind.

---

## 4.4 Article 22: cessation of emissions

Article 22, Section I, contains one sentence that every spacecraft must implement:

> Space stations shall be fitted with devices to ensure immediate cessation of their radio emissions by telecommand, whenever such cessation is required under the provisions of these Regulations. [ITU-RR-24, No. 22.1]

The provision states a design requirement and leaves its implementation to the designer. Its engineering content comes from asking what could prevent cessation and designing against each case.

- **Every transmitter, independently.** A spacecraft with two radios must be able to silence each. EOSAT-1 flies an S-band prime chain and a physically separate UHF beacon with its own power amplifier and antenna (`ttc.yaml`). The telecommand catalogue provides `TTC_PA_OFF` (S8 function 67) for the S-band power amplifier, `EPS_TRANSPONDER_TX` (S8 function 18, argument 0) to remove power from the S-band transmit line, and `TTC_BEACON_TX_OFF` (S8 function 98) for the beacon (`commands/tc_catalog.yaml`).
- **No automatic re-enabling.** A command to cease emissions is undone if a reset, a watchdog, an eclipse power cycle or an FDIR rule switches the transmitter back on. The IARU's guidance on controlling amateur space station transmitters makes the same point: an independent telecommand shut-down is required, and a power reset after eclipse should not re-enable a transmitter [IARU-CTRL]. EOSAT-1's FDIR includes a rule that commands transmit power HIGH after an uplink-lock dropout (`ttc.yaml`, rule ea 4001); a design review must confirm that no such rule acts on a transmitter that has been commanded off.
- **Reachability.** Cessation "by telecommand" needs a working command receiver. The receiver must remain powered when the transmitters are off, and the end-of-life sequence must silence the transmitters before it removes the receiver's power.
- **Telecommand protection.** A shut-down command that anyone can send is a vulnerability, and an authentication or protection scheme that locks out the legitimate operator after a fault defeats No. 22.1. The RSSSA asks for a command protection plan (Chapter 7); the two requirements must be designed together.

Written as a requirement for EOSAT-1:

- REG-ITU-01: The space segment shall cease all radio emissions from the S-band transmitter and, separately, from the UHF beacon transmitter, within one telecommand execution cycle of receiving the corresponding command, and shall not resume emission from either transmitter except on a separate telecommand that enables it. *Verification:* test at system level in the AIT campaign (each transmitter commanded off, absence of emission measured; reset, eclipse and FDIR cases exercised and emission confirmed absent); in-orbit demonstration at end of life by procedure EOL-002 (final transmitter shut-down). *Gates:* QR and ELR.

The requirement's second clause is the one most often missed, and it is the one a failure-mode analysis of the power and FDIR designs has to support. Chapter 6 develops the beacon side, including the launch provider's RF inhibits.

Article 22 also contains, in later sections, the equivalent power flux-density limits that protect geostationary networks from non-geostationary systems in certain bands. CPC-2-6-02 asks applicants to demonstrate compliance with Article 22 by ITU software output or manual calculation [ISED-CPC-2-6-02, s. 5.1.4]; those limits apply to fixed-satellite and broadcasting-satellite bands and not to EOSAT-1's S-band and UHF assignments, which the application should state.

---

## 4.5 Emission designators and necessary bandwidth (Appendix 1)

Every frequency assignment is filed with an emission designator: four characters for the necessary bandwidth and three (optionally five) for the class of emission [ITU-RR-24, Appendix 1].

**Necessary bandwidth.** The necessary bandwidth is "the width of the frequency band which is just sufficient to ensure the transmission of information at the rate and with the quality required under specified conditions" (No. 1.152). It is distinct from the occupied bandwidth (No. 1.153), defined as the band outside which the mean power is 0.5 % of the total on each side, so 99 % of the power lies within it. Appendix 1 asks for the necessary bandwidth to be determined from the formulae and examples of Recommendation ITU-R SM.1138-3, by computation under other ITU-R Recommendations, or by measurement [ITU-RR-24, Appendix 1, §2(3)].

**Format.** The bandwidth is written as three numerals and a letter in the position of the decimal point, the letter giving the unit: H for hertz, K for kilohertz, M for megahertz, G for gigahertz; the first character may be neither zero nor a letter. Appendix 1 prints examples: 400 Hz is 400H, 2.4 kHz is 2K40, 12.5 kHz is 12K5, 180.4 kHz is 180K, 180.5 kHz is 181K, 1.25 MHz is 1M25 [ITU-RR-24, Appendix 1, §2, footnote 1].

**Class.** The first symbol gives the modulation of the main carrier (G for phase modulation, F for frequency modulation, among others); the second the nature of the modulating signal (1 for a single channel of quantized or digital information without a modulating subcarrier); the third the type of information (D for data transmission, telemetry and telecommand). A BPSK or QPSK telemetry carrier is G1D; a GMSK or FSK carrier is F1D.

### 4.5.1 Worked example 1: EOSAT-1's emission designators

**Inputs.** From `ttc.yaml`: the three S-band rungs (SAFE 1 kbit/s BPSK with convolutional rate 1/2 and Reed–Solomon (255,223) coding; LOW 16 kbit/s BPSK with the same coding; HIGH 128 kbit/s QPSK with Reed–Solomon only); the TM frame overhead 1115/1107 and the root-raised-cosine roll-off $\alpha$ = 0.35 stated in the configuration comment. For the UHF beacon (1 kbit/s, coding gain 7.5 dB) the coding chain of the SAFE rung is assumed, because the configuration gives the beacon the same coding gain (an assumption, NUMBERS.md H2).

**Method.** The symbol rate follows from the information bit rate $R_b$ through each layer of overhead:

$$R_s = \frac{R_b}{k}\cdot\frac{1115}{1107}\cdot\frac{255}{223}\cdot\frac{1}{r},$$

where $k$ is the number of bits per symbol (1 for BPSK, 2 for QPSK) and $r$ the convolutional code rate (1/2 where used, 1 otherwise). The necessary bandwidth is taken as the full raised-cosine support $(1+\alpha)R_s$, which contains all of the transmitted power of an ideally filtered signal and is therefore conservative. The designator is formatted to Appendix 1, with rounding half up as its examples show; the formatting code is tested against all eight printed examples.

**Results.**

**Table 4.1** — EOSAT-1 emission designators (`analysis/ch04_radio.py`, cross-checked against `analysis/00_baseline_check.json`).

| Link | $R_b$ (bit/s) | $R_s$ (symbol/s) | $(1+\alpha)R_s$ (Hz) | 99 % power bandwidth (Hz) | Designator |
|---|---|---|---|---|---|
| S-band SAFE | 1 000 | 2 303.5 | 3 110 | 2 687 | 3K11G1D |
| S-band LOW | 16 000 | 36 856.4 | 49 756 | 42 999 | 49K8G1D |
| S-band HIGH | 128 000 | 73 712.7 | 99 512 | 85 997 | 99K5G1D |
| UHF beacon | 1 000 | 2 303.5 | 3 110 | 2 687 | 3K11G1D (coding assumed) |

*[Source: `ttc.yaml`; ITU-RR-24, Appendix 1; NUMBERS H2]*

**Checks.** The configuration comment quotes occupied bandwidths of 3.1, 50 and 100 kHz, which the table reproduces. The 99 % power bandwidth, integrated numerically from the raised-cosine spectrum, is 1.167$R_s$, 86.4 % of $(1+\alpha)R_s$; it must be smaller, because the full support holds 100 % of the power. The designator code reproduces each Appendix 1 example (2K40, 6K00, 12K5, 180K, 181K, 1M25, 400H, 25H3), including the rounding of 180.5 kHz to 181K.

The filing (Chapter 5) still needs judgement on two points. Filing $(1+\alpha)R_s$ rather than the 99 % bandwidth gives a slightly wider assignment and is the safer choice, since an emission measured wider than its filed necessary bandwidth is a non-compliance. And a designator should be filed for every mode the transmitter can enter, including SAFE, which the spacecraft enters autonomously from the bootloader; omitting it would leave the most-used contingency mode outside the authorisation.

---

## 4.6 Interference and the protection of others

Beyond the allocation and the PFD limit, the Regulations constrain where a transmitter's energy goes.

**Frequency tolerance (Appendix 2).** Space stations transmitting between 470 MHz and 2 450 MHz must hold their frequency within 20 parts in 10⁶ [ITU-RR-24, Appendix 2]. At 2 200 MHz this is ±44.0 kHz, 0.884 times the LOW rung's occupied bandwidth. The tolerance applies to the transmitter's own carrier frequency; Doppler shift, which at LEO speeds is of similar size, comes on top of it (S8 and O1 Chapter 10 treat it), and the licence application gives both so that the assignment's width can be set.

**Unwanted emissions (Appendix 3).** Spurious emissions from space stations must be attenuated below the carrier's power $P$ (in watts) by $43 + 10\log_{10}P$ dB or 60 dBc, whichever is less stringent [ITU-RR-24, Appendix 3]. For EOSAT-1's 1, 2 and 5 W levels this gives 43.0, 46.0 and 50.0 dBc, which all correspond to the same absolute level of −43.0 dBW (50 µW) in the reference bandwidth; the $43 + 10\log_{10}P$ form is built to give a fixed absolute limit until the 60 dBc term takes over. Out-of-band emissions, just outside the necessary bandwidth, are covered by ITU-R Recommendations that the licence application must address where ISED invokes them.

**Harmful interference.** The Regulations define harmful interference as interference that endangers the functioning of a radionavigation or safety service or seriously degrades, obstructs or repeatedly interrupts a service operating in accordance with them (No. 1.169). An operator receiving a report of harmful interference caused by its satellite must be able to identify the transmitter, change its emission or cease it. This is where No. 22.1 and the operational records meet: the shut-down capability and the knowledge of which mode was active at the time.

*[Source: ITU-RR-24, Appendices 2 and 3, No. 1.169; values from `analysis/ch04_radio.py`]*

---

## 4.7 Worked example 2: EOSAT-1's S-band downlink against Article 21

### 4.7.1 Inputs

- **Radio.** `ttc.yaml`: downlink at 2 200.0 MHz; power amplifier levels 1.0, 2.0 and 5.0 W RF (LOW, NOMINAL, HIGH), NOMINAL being the reference; spacecraft antenna gain 3.0 dBi, modelled as attitude-independent because two hemispherical patches (zenith and nadir) make the spacecraft quasi-omnidirectional.
- **Rungs.** Table 4.1: symbol rates 2 303.5, 36 856.4 and 73 712.7 symbol/s.
- **Orbit.** 513 km (`orbit.yaml`), $R_E$ = 6 378.137 km.
- **Limit.** RR (2024) Table 21-4, 2 200–2 300 MHz, 4 kHz reference bandwidth (§4.3.1).
- **Link margins.** From the simulator's own link model, `sim/tools/link_budget_ladder.py`, which uses the same `TTCBasicModel.link_margin_for` as the simulator, run at 5° elevation for each rung and station.
- **Assumption.** The 3.0 dBi gain applies at every angle of arrival. For an ideal hemispherical antenna this is exact, since a pattern uniform over a hemisphere has a directivity of 2, or 3.0 dBi; §4.7.4 tests real patterns.

### 4.7.2 Method

For each rung and power level, the script `analysis/ch04_radio.py` evaluates $\mathrm{PFD_{4\,kHz}}(\delta)$ from §4.3.2 with $\eta_4 = \min(1, 4000/R_s)$ at 0.1° steps from 5° to 90°, subtracts the limit, and records the largest excess and the angle at which it occurs. It then computes, for each rung, the power reduction from NOMINAL that removes the excess, the margin left at 5° at the worst station, and two alternative responses: whole-decibel attenuator steps, and the spreading rate that would make the full NOMINAL power comply.

### 4.7.3 Results

**Table 4.2** — Largest excess of EOSAT-1's S-band PFD over RR Table 21-4, by rung and PA level (dB; positive means non-compliant). The largest excess occurs at nadir ($\delta$ = 90°) in every case.

| Rung | PA LOW, 1 W | PA NOMINAL, 2 W | PA HIGH, 5 W | Excess at $\delta$ = 5°, NOMINAL |
|---|---|---|---|---|
| SAFE (1 kbit/s) | +21.8 | **+24.8** | +28.8 | +22.5 |
| LOW (16 kbit/s) | +12.2 | **+15.2** | +19.2 | +12.9 |
| HIGH (128 kbit/s) | +9.2 | **+12.2** | +16.1 | +9.9 |

*[Source: `analysis/ch04_radio.py`; NUMBERS H3]*

![Figure 4.2](figures/out/fig_L1_04_2_pfd.png)

**Figure 4.2** — PFD in the worst 4 kHz versus angle of arrival for EOSAT-1's three S-band rungs at NOMINAL power (2 W, 3 dBi), against the Table 21-4 mask for 2 200–2 300 MHz. Dashed: each rung reduced by its own worst excess; the three reduced curves coincide because the reduction removes the only difference between them, their power in 4 kHz. Data from `analysis/ch04_radio.py`.

*[Source: ITU-RR-24, Table 21-4; `ttc.yaml`]*

As configured, the downlink exceeds the Article 21 limit on every rung at every power level, at every angle of arrival from 5° to 90°. The worst case is the SAFE rung at the 5 W level, 28.8 dB over the limit at nadir. The excess is largest at nadir because the limit is flat above 25° while the slant range keeps shrinking; at nadir the spreading loss is 125.19 dB, so the SAFE rung at 2 W produces 3.01 + 3.0 − 125.19 = −119.18 dB(W/m²), all of it inside one 4 kHz window, against a limit of −144.

**Table 4.3** — Compliant power per rung, the margin left at 5° at the worst station, and two implementations.

| Rung | Worst excess at NOMINAL (dB) | Power cap (mW) | Margin at 5°, NOMINAL, worst station (dB) | Whole-dB step (dB) | Power after step (mW) | Margin at 5° after step (dB) |
|---|---|---|---|---|---|---|
| SAFE | 24.8 | 6.6 | 48.5 | 25 | 6.3 | 23.5 |
| LOW | 15.2 | 60.4 | 36.5 | 16 | 50.2 | 20.5 |
| HIGH | 12.2 | 120.5 | 26.0 | 13 | 100.2 | 13.0 |

*[Source: `analysis/ch04_radio.py`; margins from `sim/tools/link_budget_ladder.py`, worst station Troll (G/T 18.5 dB/K)]*

The link can afford the reduction. The worst-case margin at NOMINAL is 26.0 dB (HIGH rung, Troll, 5°), and after the HIGH rung is reduced to its compliant power it is still 13.8 dB with the exact cap, or 13.0 dB with a 13 dB attenuator step. The SAFE and LOW rungs keep more than 20 dB. The large margins in the link budget, which allowed O1 a simple fixed-power design, are what make compliance cheap.

**Spreading as the alternative.** To make the full NOMINAL power comply without reducing it, the power in any 4 kHz must fall by the nadir excess of the most concentrated signal. The script finds the minimum chip rate $R_c$ = 1.212 Mchip/s, set at nadir. With the same roll-off this occupies 1 637 kHz, 32.7 % of the 5 MHz per-mission assignment the configuration assumes in 2 200–2 290 MHz, and gives the SAFE rung a processing gain of 27.2 dB over its unspread symbol rate. It would keep the full link margin at the cost of a spread-spectrum transmitter and receiver and a wider filed bandwidth.

### 4.7.4 The antenna-pattern assumption

The configuration's attitude-independent 3 dBi is exact for an ideal hemispherical pattern, but real patches are more directive. To test the sensitivity, the script replaces the constant gain with ideal nadir-pointed patterns $G(\theta) = 2(n+1)\cos^n\theta$, whose directivity is $2(n+1)$, with $\theta$ the off-nadir angle. At $\delta$ = 5° a satellite at 513 km sees the ground station at $\theta$ = 67.2° from nadir.

**Table 4.4** — SAFE-rung worst excess at NOMINAL power for three antenna patterns.

| Pattern | Gain at nadir (dBi) | Gain towards $\delta$ = 5° (dBi) | Worst excess (dB), at nadir | Excess at $\delta$ = 5° (dB) |
|---|---|---|---|---|
| $n$ = 0 (configured) | 3.0 | 3.0 | +24.8 | +22.5 |
| $n$ = 1 | 6.0 | 1.9 | +27.8 | +21.4 |
| $n$ = 2 | 7.8 | −0.5 | +29.6 | +19.1 |

*[Source: `analysis/ch04_radio.py`]*

![Figure 4.3](figures/out/fig_L1_04_3_pfd_pattern.png)

**Figure 4.3** — SAFE-rung PFD for ideal nadir-pointed $\cos^n$ patterns at NOMINAL power. A more directive patch lowers the PFD near the horizon and raises it at nadir, where the excess is already largest. Data from `analysis/ch04_radio.py`.

*[Source: ITU-RR-24, Table 21-4; pattern model as stated, an idealisation]*

A real patch therefore makes the problem worse, by up to about 5 dB for a $\cos^2$ pattern, because it puts more gain where the satellite is closest to the ground. The compliance analysis in a licence application should use the measured pattern of the flight antenna and the operational attitude (nadir pointing for EOSAT-1), and the power caps of Table 4.3 should be recomputed with it. The configuration's constant gain is adequate for link budgets at 5° and optimistic for Article 21 at nadir.

### 4.7.5 Checks

- *Hand calculation.* Nadir, SAFE rung, 2 W: 3.01 + 3.0 − 10 log₁₀(4π × 513 000²) = 6.01 − 125.19 = −119.18 dB(W/m²); the script gives the same.
- *Limiting case.* With $R_s$ < 4 kHz for SAFE and $R_s$ > 4 kHz for LOW, the difference in excess at equal EIRP and elevation must be $10\log_{10}(R_{s,\mathrm{LOW}}/4000)$ = 9.6 dB, and the script gives 24.8 − 15.2 = 9.6 dB.
- *Slant range.* The quadratic form of §4.3.2 and the law of cosines with the Earth-central angle give 2 111.7 km at 5°; the simulator's link tool, with its own geometry, prints the same range.
- *Dimensions.* dBW − dB(m²) = dB(W/m²).
- *Consistency.* The continuous sweep reproduces the five-point values of NUMBERS H3 to 0.05 dB, and the 5° margins from the simulator's tool reproduce O1's worst case of 26.0 dB (both asserted in the script).
- *Reference.* ITU-R SA.2312's warning that nanosatellite power spectral density can be high despite low transmitter power [ITU-SA2312] is borne out: a 2 W narrow-band carrier exceeds the limit by 24.8 dB.

### 4.7.6 Design-review finding

**Design-review finding L1-DR-03: S-band downlink exceeds RR Article 21 PFD limits.** (Recorded in the series baseline as a shared finding owned by L1 and S8.)

- *Finding.* At NOMINAL power the downlink exceeds RR (2024) Table 21-4 by 24.8 dB (SAFE), 15.2 dB (LOW) and 12.2 dB (HIGH) at nadir, and by 28.8 dB on the SAFE rung at the 5 W level. A licence application under CPC-2-6-02 must demonstrate compliance with Article 21, so EOSAT-1 as configured could not be licensed without a waiver, which ISED considers case by case only where no harmful interference would result [ISED-CPC-2-6-02, ss. 5.1.4, 5.1.9]. The configured 3 dBi constant gain understates the nadir excess for any real patch (Table 4.4).
- *Options.*
  (a) A per-rung power table: SAFE ≤ 6.3 mW, LOW ≤ 50.2 mW, HIGH ≤ 100.2 mW (25, 16 and 13 dB below NOMINAL), implemented by attenuator steps or PA bias settings selected with the rung; margins at 5° of 23.5, 20.5 and 13.0 dB.
  (b) A single attenuator of 25 dB on all rungs: simplest hardware, but the HIGH rung's margin at 5° falls to 1.0 dB, below the 3 dB the simulator's tool requires.
  (c) Spreading at ≥1.212 Mchip/s with the full 2 W, occupying 1.64 MHz of the assignment; keeps every margin but needs a spread-spectrum radio and ground receivers, which the commodity S-band transceivers named in `ttc.yaml` do not provide.
  (d) Redesign the antenna for an isoflux pattern; reduces the nadir excess but cannot remove 25 dB on its own.
- *Recommendation.* Option (a), with the caps recomputed from the measured flight-antenna pattern before the application is filed, and with the SAFE rung's power set by the bootloader as well as the application software, since the bootloader selects that rung autonomously. The power levels belong in the PDR radio baseline of finding L1-DR-01 (Chapter 1).
- *Consequences.* S8 owns the radio design and the link-budget update; O1's cards that select PA levels (and the FDIR rule that commands TX power HIGH after an uplink dropout) need review, because commanding HIGH on any rung would breach the cap. The configuration's 5 W level is already flagged in `ttc.yaml` as unrealistic for the named part; this finding gives a second reason to remove it.
- *Status.* Open; author question PLAN Q2; proposed extension E-5 unchanged.

---

## 4.8 How you know you are compliant

The radio-regulatory requirements of this chapter are verified by four kinds of evidence. **Allocation and status** are verified by inspection of RR (2024) Article 5 and the Canadian Table of Frequency Allocations, with every footnote's text or a justified omission included in the application. **PFD compliance** is verified by analysis (the method of §4.7 with the measured antenna pattern and the flight power table) and then by test: the transmitted power and spectrum of each mode are measured on the flight model in the AIT campaign and compared with the values in the analysis, because the analysis is only as good as its inputs. **Emission designators, frequency tolerance and spurious emissions** are verified by test, measuring occupied bandwidth, carrier frequency over temperature and spurious levels against the filed values and Appendices 2 and 3. **Emission cessation** (No. 22.1) is verified by system test before launch, including the reset and FDIR cases, and demonstrated in orbit at end of life.

---

## Summary

The ITU Radio Regulations (2024 edition, incorporating WRC-23) bind a Canadian licensee directly through ISED's N2 condition 3. Article 5 allocates bands to services on a primary or secondary basis, with footnotes that are part of the allocation. EOSAT-1's S-band downlink at 2 200 MHz has primary status for both space operation and EESS, shared with fixed and mobile services; its 437.5 MHz beacon sits in a band where Canada's Region 2 gives radiolocation primary status and permits the amateur-satellite service only on a non-interference basis (No. 5.282), with no space operation allocation.

Article 21 limits the PFD at the Earth's surface in bands shared with terrestrial services; in 2 200–2 300 MHz the limit is −154 to −144 dB(W/m²) in 4 kHz depending on elevation. The PFD in the worst 4 kHz is the EIRP less the spreading loss $10\log_{10}(4\pi d^2)$, plus $10\log_{10}\eta_4$, where $\eta_4$ = 1 for a carrier narrower than 4 kHz and $4000/R_s$ for a wide one; a low-rate mode does not benefit from its low rate. EOSAT-1's downlink exceeds the limit at nadir by 24.8, 15.2 and 12.2 dB on its three rungs at 2 W, and real patch patterns make the excess larger; per-rung power caps of 6.3, 50.2 and 100.2 mW comply and leave at least 13.0 dB of margin at 5° (finding L1-DR-03). The designators are 3K11G1D, 49K8G1D and 99K5G1D. No. 22.1 requires every transmitter to cease emission on telecommand; for EOSAT-1 the requirement covers both transmitters independently and forbids any automatic re-enabling.

---

## Problems

**4.1** Look up the allocations in 8 025–8 400 MHz in RR (2024) Article 5 and decide whether an X-band payload downlink for EOSAT-1 is possible, for which service and on what status. Find the Table 21-4 row that would apply and state how many decibels more PFD it allows than the 2 200–2 300 MHz row at every elevation. By how much is the free-space loss at 8 200 MHz greater than at 2 200 MHz?

**4.2** Compute the PFD at nadir and at 5° elevation of a 1 W, 0 dBi UHF beacon at 437.5 MHz from 513 km, assuming its 3.1 kHz carrier lies inside one 4 kHz window. Does Article 21 limit this emission? What other provision governs the beacon's interference to others?

**4.3** Find the minimum symbol (or chip) rate at which a 2 W carrier with a 3 dBi antenna at 513 km meets −144 dB(W/m²) in 4 kHz at nadir. Check whether nadir or 5° elevation sets the requirement.

**4.4** A UHF transceiver sends 9.6 kbit/s GMSK, and its measured occupied bandwidth is 14.5 kHz. Write its emission designator, explaining each character.

**4.5** Show algebraically that for a carrier whose whole spectrum lies within 4 kHz the PFD excess over Table 21-4 does not depend on the bit rate, and that for two flat-topped carriers wider than 4 kHz at the same EIRP the difference in excess is $10\log_{10}(R_{s,2}/R_{s,1})$. Verify with the SAFE and LOW rungs of EOSAT-1, and state the design consequence for a beacon mode.

**4.6** EOSAT-1's LOW rung is fitted with a fixed 16 dB attenuator step from NOMINAL. Compute the remaining excess over Table 21-4 and the margin at 5° at the worst station, using Table 4.3. Is the step sufficient?

**4.7** Write the No. 22.1 requirement for EOSAT-1 in full, list the telecommands from the EOSAT-1 catalogue that implement it, and describe the AIT test cases that verify the clause "shall not resume emission except on a separate telecommand".

**4.8** The 5 W PA level is removed from EOSAT-1's design. Using Table 4.2, compute by how much the worst-case Article 21 excess over all rungs and levels falls, and explain why removing it does not by itself make the design compliant.

### Answers

**4.1** 8 025–8 400 MHz is allocated to EARTH EXPLORATION-SATELLITE (space-to-Earth) on a primary basis (with FIXED, FIXED-SATELLITE (Earth-to-space) and MOBILE), so an EESS payload downlink is possible on primary status; footnote 5.462A concerns geostationary EESS in Regions 1 and 3. The Table 21-4 row for 8 025–8 500 MHz gives −150 / −150 + 0.5(δ − 5) / −140 dB(W/m²) in 4 kHz, 4.0 dB above the S-band row. The free-space loss at 8 200 MHz is 11.4 dB greater than at 2 200 MHz.

**4.2** −125.19 dB(W/m²) at nadir and −137.48 dB(W/m²) at 5°. Table 21-4 has no row below 1 518 MHz, so Article 21 does not limit it. Its protection of others rests on the allocation status: as amateur-satellite under No. 5.282 it must not cause harmful interference and must be stopped at once under No. 25.11 if it does.

**4.3** 1.212 Msymbol/s, set at nadir (the requirement at 5° is lower because the limit there is only 10 dB stricter while the spreading loss is 12.3 dB greater).

**4.4** 14K5F1D: 14.5 kHz necessary bandwidth (14K5); F, frequency modulation of the main carrier (GMSK); 1, single channel of digital information without a modulating subcarrier; D, data transmission, telemetry and telecommand.

**4.5** For $(1+\alpha)R_s$ < 4 kHz, $\eta_4$ = 1 and $\mathrm{PFD_{4\,kHz}}$ = EIRP − 10 log₁₀(4π$d^2$), with no $R_s$ term. For flat tops wider than 4 kHz, $\eta_4 = 4000/R_s$, so excesses differ by $10\log_{10}(R_{s,2}/R_{s,1})$. EOSAT-1: SAFE excess − LOW excess = 24.8 − 15.2 = 9.6 dB = 10 log₁₀(36 856.4/4 000). A beacon mode must have its power set for Article 21 independently of its rate.

**4.6** Remaining excess −0.8 dB (compliant by 0.8 dB); margin at 5° at Troll 20.5 dB. The step is sufficient.

**4.7** As REG-ITU-01 (§4.4). Commands: `TTC_PA_OFF` (S8 func 67), `EPS_TRANSPONDER_TX` with argument 0 (S8 func 18), `TTC_BEACON_TX_OFF` (S8 func 98). Test cases: command each transmitter off and measure no emission; then, with each off, exercise an OBC reset, a simulated eclipse power cycle, a watchdog reset, a bootloader entry and the uplink-dropout FDIR rule (ea 4001), and confirm by spectrum measurement that no emission resumes; finally confirm that the enable command restores emission.

**4.8** The worst case falls from +28.8 dB (SAFE at 5 W) to +24.8 dB (SAFE at 2 W), a reduction of 4.0 dB; every rung still exceeds the limit at 1 W and 2 W (Table 4.2), so per-rung caps are still needed.
