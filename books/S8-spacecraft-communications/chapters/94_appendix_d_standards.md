# Appendix D — Standards Map

This appendix lists the standards, recommendations and regulations the book relies on, the parts of each that matter to a spacecraft radio engineer, and the chapters that use them. Every document is open: CCSDS and ITU-R publications are free downloads, ECSS standards are free after registration at ecss.nl, and the US documents are public. Full citations, URLs and the date each was checked are in the volume's SOURCES.md. Clause numbers are given where the chapters cite a clause; elsewhere the entry names the topic, and the reader should go to the current issue of the document for the clause, since numbering changes between issues.

## D.1 CCSDS (Consultative Committee for Space Data Systems)

**Table D.1** — CCSDS documents and their use in S8.

| Key | Document | What S8 uses | Chapters |
|---|---|---|---|
| CCSDS401 | 401.0-B-32, *Radio Frequency and Modulation Systems, Part 1* (2021) | 2 GHz band plan and channel recommendations; turnaround ratio 221/240 (§2.6.1); suppressed-carrier modulations BPSK, QPSK, OQPSK, GMSK; modulator phase and amplitude imbalance (§2.4.12); spurious emissions (§2.4.16); polarisation | 1, 2, 4, 6, 8, 13, 14 |
| CCSDS413 | 413.0-G-3, *Bandwidth-Efficient Modulations* (Green Book) | GMSK and filtered OQPSK spectra; behaviour through non-linear amplifiers | 4, 7 |
| CCSDS131 | 131.0-B-6, *TM Synchronization and Channel Coding* (2026) | convolutional, Reed–Solomon, concatenated, turbo and LDPC codes; attached sync marker; pseudo-randomiser | 5 |
| CCSDS130_1 | 130.1-G-3, *TM Synchronization and Channel Coding, Summary of Concept and Rationale* (2020) | error-rate curves for every code family; benchmark for coding gains | 5, App. C |
| CCSDS132 | 132.0-B-3, *TM Space Data Link Protocol* | transfer frame structure; virtual channels; frame error control field | 5 |
| CCSDS231 | 231.0-B-4, *TC Synchronization and Channel Coding* (2021) | BCH(63,56) and LDPC telecommand codes; CLTU | 5, 6 |
| CCSDS232 | 232.0-B-4, *TC Space Data Link Protocol* | TC frame delivered by the on-board receiver | 5, 6 |
| CCSDS414_1 | 414.1-B-3, *Pseudo-Noise (PN) Ranging Systems* | regenerative and transparent ranging in a coherent transponder | 6 |

## D.2 ECSS (European Cooperation for Space Standardization)

**Table D.2** — ECSS standards and handbooks and their use in S8.

| Key | Document | What S8 uses | Chapters |
|---|---|---|---|
| ECSS_E50 | ECSS-E-ST-50C Rev.2, *Communications* (2024) | communication-system engineering activities and requirements | 1, 14 |
| ECSS_HB50 | ECSS-E-HB-50A, *Communications guidelines* (2008) | guidance on link budgets and communication-system design | 1, 3 |
| ECSS_E50_05 | ECSS-E-ST-50-05C Rev.2, *Radio frequency and modulation* (2011) | frequency use, spectral occupation, RF power, modulation and acquisition requirements (European counterpart of CCSDS 401) | 2, 4, 6, 13 |
| ECSS_E50_02 | ECSS-E-ST-50-02C, *Ranging and Doppler tracking* (2008) | coherent transponder ranging and Doppler | 6 |
| ECSS_E10_02 | ECSS-E-ST-10-02C Rev.1, *Verification* (2018) | verification methods (test, analysis, review of design, inspection), levels and the verification matrix | 1, 14 |
| ECSS_E10_03 | ECSS-E-ST-10-03C Rev.1, *Testing* (2022) | functional and performance tests; protoflight test levels and sequence | 14 |
| ECSS_HB10_03 | ECSS-E-HB-10-03A, *Testing guidelines* (2022) | rationale for the test requirements | 14 |
| ECSS_E20 | ECSS-E-ST-20C Rev.2, *Electrical and electronic* (2022) | power interface of the transceiver; grounding and bonding; RF cabling | 7, 12, 13 |
| ECSS_E20_07 | ECSS-E-ST-20-07C Rev.2, *Electromagnetic compatibility* (2022) | EMC control plan; emission and susceptibility requirements; intra-system compatibility; interference safety margins | 13, 14 |
| ECSS_HB20_07 | ECSS-E-HB-20-07A, *EMC handbook* (2012) | explanation of the EMC requirements and limits | 13 |
| ECSS_E20_01 | ECSS-E-ST-20-01C, *Multipactor design and test* (2020) | multipactor screening of the S-band chain | 12, 14 |
| ECSS_HB20_01 | ECSS-E-HB-20-01A, *Multipactor handbook* (2020) | multipactor background | 12 |
| ECSS_Q30_11 | ECSS-Q-ST-30-11C Rev.2, *Derating, EEE components* (2021) | PA transistor junction temperature and RF power derating | 7 |

## D.3 ITU (International Telecommunication Union)

**Table D.3** — ITU Radio Regulations and ITU-R Recommendations, Reports and Handbooks used in S8.

| Key | Document | What S8 uses | Chapters |
|---|---|---|---|
| ITU_RR | *Radio Regulations*, Edition of 2024 | Article 1 Nos. 1.56–1.57 (amateur and amateur-satellite services); Article 5 allocations (2025–2110, 2200–2290, 435–438, 400.15–403 MHz); Article 21 No. 21.16 and Table 21-4 (PFD limits, 2200–2300 MHz); Appendix 1 (emission designators); Appendix 3 (spurious-domain limits for space stations); Appendix 4 (filing data) | 2, 7, 13, 15 |
| ITU_HBSS | *Handbook on Small Satellites* (2023) | filing procedures and service selection for small satellites | 2, 15 |
| ITU_SMALLSAT | ITU-R "Small Satellites Support" page | Resolution 32 (WRC-19) on short-duration missions; related Reports | 2, 15 |
| ITU_SA2312 | Report SA.2312-0 (2014) | characteristics and spectrum needs of nanosatellites and picosatellites | 2 |
| ITU_SM1541 | Recommendation SM.1541-7 (2024) | out-of-band emission masks | 4, 13, 14 |
| ITU_SM329 | Recommendation SM.329-13 (2024) | spurious-domain emission limits for space services; the space-station limit used in the book is quoted from RR Appendix 3 (43 + 10 log P or 60 dBc, 4 kHz) | 7, 13 |
| ITU_P676 | Recommendation P.676-13 (2022) | gaseous attenuation, check on the 0.5 dB and 0.2 dB zenith losses | 3, App. C |
| ITU_P618 | Recommendation P.618-14 (2023) | elevation dependence of Earth–space path effects | 3 |
| ITU_P531 | Recommendation P.531-16 (2025) | ionospheric effects; Faraday rotation at 437.5 MHz | 8, 9 |

## D.4 NASA, US government and national regulators

**Table D.4** — NASA, US and Canadian documents used in S8.

| Key | Document | What S8 uses | Chapters |
|---|---|---|---|
| YUEN82 | JPL Publication 82-76, *Deep Space Telecommunications Systems Engineering* (1982) | design control tables and statistical margin policy; spacecraft RF subsystem and antenna chapters | 1, 3, 6–10 |
| DESCANSO3, 8, 9, 13 | JPL DESCANSO monograph series | bandwidth-efficient modulation; spaceborne antennas; software-defined radio receivers; deep-space communications hardware | 4, 6–11 |
| DSN214 | DSN 810-005 Module 214 Rev. C (2023) | PN and regenerative ranging | 6 |
| NASA_SOA9 | *State-of-the-Art of Small Spacecraft Technology*, Ch 9 (2026 web edition) | bands, radios and antennas flown by small spacecraft | 1, 2, 6, 9, 10, 15 |
| GEVS | GSFC-STD-7000B (2021) | EMC and RF testing within the environmental verification programme | 13, 14 |
| MIL461G | MIL-STD-461G (2015) | CE102, CS101, CS114, CS116, RE102, RS103 test methods | 13, 14 |
| ISGPS200 | IS-GPS-200N (2022) | GPS L1 and L2 frequencies as victim bands | 13 |
| ISED_CPC | ISED CPC-2-6-02, Issue 7 (2026) | Canadian space-station licence procedure; ITU filing through ISED | 15 |
| CDS | *CubeSat Design Specification*, Rev. 14.1 (2022) | deployment and transmission timing rules | 9, 14, 15 |

## D.5 Using the map

A requirement in an EOSAT-1 specification should cite the clause it derives from. A design that departs from a clause should say so in its review data package, with the reason. The map above is the starting point for both: find the chapter that treats the topic, then the document and clause the chapter cites, then the current issue of the document. ECSS projects tailor each standard to the mission, and the EOSAT-1 tailoring is visible in the chapters: Chapter 13's tailored radiated-emission limit is the clearest example.
