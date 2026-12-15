# S8 — Sources

Volume S8, *Spacecraft Communications: Transceivers and Antennas*. Every entry below was looked up on 2026-12-01 with WebSearch/WebFetch and its title, identifier and date confirmed at the URL given, unless the "Status" column says otherwise. Open = free to read (ECSS after free registration). Closed = further reading only; no content, table or figure is drawn from it.

Format per entry: **key** — full citation. URL. Open/closed. Checked. What it supports in S8 (chapter numbers refer to PLAN.md).

Notes on the check:
- "Fetched" means the page or PDF itself was opened and the title, identifier and date read from it.
- "Listed" means the identifier, title and year were confirmed from an authoritative listing (the US Office of Space Commerce *Compendium of Commercial Space Industry Standards*, June 2024; the ECSS active-standards or active-handbooks pages; a SmallSat session page) without opening the document itself.
- Three entries carried a residual flagged [RECHECK] at drafting; the review pass of 2026-12-03 settled or bounded each (see the entries).

## A. CCSDS Recommended Standards and Informational Reports

| Key | Citation | URL | Access | Checked | Status | Supports |
|---|---|---|---|---|---|---|
| CCSDS401 | CCSDS, *Radio Frequency and Modulation Systems — Part 1: Earth Stations and Spacecraft*, CCSDS 401.0-B-32, Blue Book, Issue 32, October 2021. | https://ccsds.org/Pubs/401x0b32.pdf | Open | 2026-12-01 | Fetched | Ch 2 (2 GHz bands, channel plan §3.1.6B, turnaround ratio 221/240 §2.6.1), Ch 4 (suppressed-carrier BPSK/QPSK/OQPSK/GMSK §2.3.2, §2.4.17–2.4.23; modulator phase/amplitude imbalance §2.4.12), Ch 6 (frequency stability), Ch 13 (spurious emissions §2.4.16), polarisation §2.1.2/§2.3.5 for Ch 8. |
| CCSDS131 | CCSDS, *TM Synchronization and Channel Coding*, CCSDS 131.0-B-6, Blue Book, Issue 6, April 2026. | https://ccsds.org/wp-content/uploads/gravity_forms/5-448e85c647331d9cbaf66c096458bdd5/2026/06/131x0b6ec1.pdf | Open | 2026-12-01 | Fetched | Ch 5: convolutional r=1/2 K=7 and punctured rates, RS (E=16/E=8, interleaving), concatenation, turbo, LDPC (223/255 and AR4JA family), pseudo-randomiser now mandatory. |
| CCSDS130_1 | CCSDS, *TM Synchronization and Channel Coding — Summary of Concept and Rationale*, CCSDS 130.1-G-3, Green Book, Issue 3, June 2020. | https://public.ccsds.org/Pubs/130x1g3e1.pdf | Open | 2026-12-01 | Fetched | Ch 5: BER/FER curves for every CCSDS code family (benchmark for coding-gain numbers and for the C2O link tool validation). |
| CCSDS413 | CCSDS, *Bandwidth-Efficient Modulations — Summary of Definition, Implementation, and Performance*, CCSDS 413.0-G-3, Green Book, Issue 3. | https://public.ccsds.org/Pubs/413x0g3e1.pdf | Open | 2026-12-01 | Listed (standards.ie catalogue, Issue 3); PDF fetch blocked by robots | Ch 4: GMSK, filtered OQPSK, spectral efficiency, PA non-linearity. Review 2026-12-03: the standards.ie catalogue entry (fetched) gives Issue 3 with a date of 24 February 2014 and a withdrawal date of 4 March 2018, which suggests the catalogue mixes issues; the PDF could not be fetched (robots). Existence of Issue 3 confirmed; the text cites it by identifier and issue without a year. Was [RECHECK] publication year: the catalogue gives 2014 with a 2017 approval note; D1 cites 2018. Confirm from the PDF cover. |
| CCSDS231 | CCSDS, *TC Synchronization and Channel Coding*, CCSDS 231.0-B-4, Blue Book, Issue 4, July 2021. | https://public.ccsds.org/Pubs/231x0b4e1.pdf | Open | 2026-12-01 | Fetched | Ch 5 and Ch 6: on-board telecommand decoding; modified BCH(63,56) and LDPC (128,64)/(512,256). |
| CCSDS132 | CCSDS, *TM Space Data Link Protocol*, CCSDS 132.0-B-3, Blue Book, Issue 3, 2021. | https://ccsds.org/Pubs/132x0b3.pdf | Open | 2026-12-01 | Listed (Compendium 2024) | Ch 5: transfer-frame structure (EOSAT-1 1115-byte frame, VC0/1/7). |
| CCSDS232 | CCSDS, *TC Space Data Link Protocol*, CCSDS 232.0-B-4, Blue Book, Issue 4, 2021, with Technical Corrigendum 1 (October 2021). | https://ccsds.org/Pubs/232x0b4e1c1.pdf | Open | 2026-12-01 | Listed (Compendium 2024) | Ch 5–6: CLTU and the TC frame the on-board receiver hands to the computer. |
| CCSDS414_1 | CCSDS, *Pseudo-Noise (PN) Ranging Systems*, CCSDS 414.1-B-3, Blue Book, Issue 3, 2022. | https://ccsds.org/publications/bluebooks/ | Open | 2026-12-01 | Listed (Compendium 2024) | Ch 6: regenerative and transparent ranging in a coherent transponder. |

## B. ECSS standards and handbooks (free after registration)

| Key | Citation | URL | Access | Checked | Status | Supports |
|---|---|---|---|---|---|---|
| ECSS_E50_05 | ECSS, *Space engineering — Radio frequency and modulation*, ECSS-E-ST-50-05C Rev.2, 4 October 2011. | https://ecss.nl/standard/ecss-e-st-50-05c-rev2-radio-frequency-and-modulation-4-october-2011/ | Open | 2026-12-01 | Fetched | Ch 2, 4, 6, 13: European counterpart of CCSDS401 (frequency use, spectral occupation, RF power, modulation, acquisition, cross-support). |
| ECSS_E50 | ECSS, *Space engineering — Communications*, ECSS-E-ST-50C Rev.2, 5 December 2024. | https://ecss.nl/standard/ecss-e-st-50c-rev-1-communications-5-december-2024/ | Open | 2026-12-01 | Fetched (URL slug says rev-1; page title Rev.2) | Ch 1 (communication-system engineering activities and requirements), Ch 14 (AIT links). |
| ECSS_HB50 | ECSS, *Space engineering — Communications guidelines*, ECSS-E-HB-50A, 18 November 2008. | https://ecss.nl/hbstms/ecss-e-hb-50a-communications-guidelines/ | Open | 2026-12-01 | Listed (ECSS active handbooks) | Ch 1, 3. |
| ECSS_E50_02 | ECSS, *Space engineering — Ranging and Doppler tracking*, ECSS-E-ST-50-02C, 31 July 2008. | https://ecss.nl/standard/ecss-e-st-50-02c-ranging-and-doppler-tracking/ | Open | 2026-12-01 | Listed (ECSS active standards) | Ch 6: transponder ranging and coherent Doppler. |
| ECSS_E20_07 | ECSS, *Space engineering — Electromagnetic compatibility*, ECSS-E-ST-20-07C Rev.2, 3 January 2022. | https://ecss.nl/standard/ecss-e-st-20-07c-rev-2-electromagnetic-compatibility-3-january-2022/ | Open | 2026-12-01 | Listed (ECSS active standards; entry page itself was down at the time of the fetch) | Ch 13: EMC requirements, emission and susceptibility tests, intra-system margins. |
| ECSS_HB20_07 | ECSS, *Space engineering — Electromagnetic compatibility handbook*, ECSS-E-HB-20-07A, 5 September 2012. | https://ecss.nl/hbstms/ecss-e-hb-20-07a-electromagnetic-compatibility-handbook-5-september-2012/ | Open | 2026-12-01 | Listed | Ch 13. |
| ECSS_E20_01 | ECSS, *Space engineering — Multipactor design and test*, ECSS-E-ST-20-01C, 15 June 2020. | https://ecss.nl/standard/ecss-e-st-20-01c-multipactor-design-and-test-15-june-2020/ | Open | 2026-12-01 | Listed | Ch 12–13: multipactor screening of the 2 W S-band chain (why it is not a driver at this power). |
| ECSS_HB20_01 | ECSS, *Space engineering — Multipactor handbook*, ECSS-E-HB-20-01A, 15 June 2020. | https://ecss.nl/home/ecss-e-hb-20-01a-multipactor-handboon-15-june-2020/ | Open | 2026-12-01 | Listed | Ch 12–13. |
| ECSS_E10_03 | ECSS, *Space engineering — Testing*, ECSS-E-ST-10-03C Rev.1, 31 May 2022. | https://ecss.nl/standard/ecss-e-st-10-03c-rev-1-testing-31-may-2022/ | Open | 2026-12-01 | Listed | Ch 14: test levels and sequence for RF units (qualification, acceptance, proto-flight). |
| ECSS_HB10_03 | ECSS, *Space engineering — Testing guidelines*, ECSS-E-HB-10-03A, 31 May 2022. | https://ecss.nl/home/ecss-e-hb-10-03a-testing-guidelines-31-may-2022/ | Open | 2026-12-01 | Listed | Ch 14. |
| ECSS_E10_02 | ECSS, *Space engineering — Verification*, ECSS-E-ST-10-02C Rev.1, 1 February 2018. | https://ecss.nl/standard/ecss-e-st-10-02c-rev-1-verification-1-february-2018/ | Open | 2026-12-01 | Listed | Ch 1, 14: verification methods and the RF verification matrix. |
| ECSS_Q30_11 | ECSS, *Space product assurance — Derating — EEE components*, ECSS-Q-ST-30-11C Rev.2, 23 June 2021. | https://ecss.nl/standard/ecss-q-st-30-11c-rev-2-derating-eee-components-23-june-2021/ | Open | 2026-12-01 | Listed | Ch 7: PA transistor derating (junction temperature, RF power). |
| ECSS_E20 | ECSS, *Space engineering — Electrical and electronic*, ECSS-E-ST-20C Rev.2, 8 April 2022. | https://ecss.nl/standard/ecss-e-st-20c-rev-2-electrical-and-electronic-8-april-2022/ | Open | 2026-12-01 | Listed | Ch 7, 12: power interface of the transceiver, RF cabling and connectors. |

## C. NASA, JPL and US government documents

| Key | Citation | URL | Access | Checked | Status | Supports |
|---|---|---|---|---|---|---|
| YUEN82 | Yuen, J. H. (ed.), *Deep Space Telecommunications Systems Engineering*, JPL Publication 82-76 (NASA-CR-170137), Jet Propulsion Laboratory, July 1982. | https://ntrs.nasa.gov/citations/19830013955 ; PDF https://descanso.jpl.nasa.gov/dstse/DSTSE.pdf | Open | 2026-12-01 | Fetched (both) | Ch 3 (design control tables), Ch 6–7 (Ch. 7 "Spacecraft Radio Frequency Subsystem"), Ch 8–10 (Ch. 8 "Spacecraft Antennas"), Ch 2 (Ch. 11 RF selection and interference). Benchmark cases for tool validation. |
| DESCANSO3 | Simon, M. K., *Bandwidth-Efficient Digital Modulation with Application to Deep-Space Communications*, JPL DESCANSO Series Vol. 3. | https://descanso.jpl.nasa.gov/monograph/mono.html | Open | 2026-12-01 | Listed (series index; year not shown on index) | Ch 4: GMSK, FQPSK, spectral containment. |
| DESCANSO8 | Imbriale, W. A. (ed.), *Spaceborne Antennas for Planetary Exploration*, JPL DESCANSO Series Vol. 8. | https://descanso.jpl.nasa.gov/monograph/mono.html | Open | 2026-12-01 | Listed (series index; year not shown) | Ch 8–11: spacecraft antenna design practice, low-gain antennas, patterns. |
| DESCANSO9 | Hamkins, J. & Simon, M. K. (eds.), *Autonomous Software-Defined Radio Receivers for Deep Space Applications*, JPL DESCANSO Series Vol. 9, 2006. | https://descanso.jpl.nasa.gov/monograph/series9_chapter.html | Open | 2026-12-01 | Listed (series index; year from O2's verified list) | Ch 6: SDR receiver architecture, on-board acquisition. |
| DESCANSO13 | Taylor, J. (ed.), *Deep Space Communications*, JPL DESCANSO Series Vol. 13. | https://descanso.jpl.nasa.gov/monograph/mono.html | Open | 2026-12-01 | Listed (series index) | Ch 6–7, 10: flight transponders and antennas as built. |
| DSN214 | Jet Propulsion Laboratory, *Pseudo-Noise and Regenerative Ranging*, DSN Telecommunications Link Design Handbook 810-005, Module 214, Rev. C, 3 August 2023. | https://deepspace.jpl.nasa.gov/dsndocs/810-005/214/214C.pdf | Open | 2026-12-01 | Fetched | Ch 6: ranging in the transponder and its link-budget cost. |
| NASA_SOA9 | NASA Small Spacecraft Technology Program / S3VI, *State-of-the-Art of Small Spacecraft Technology*, Chapter 9 "Communications" (web chapter dated 18 May 2026; PDF file "9-soa-comm-2025-final"). | https://www.nasa.gov/smallsat-institute/sst-soa/soa-communications/ | Open | 2026-12-01 | Fetched | Ch 1–2 (bands used by small spacecraft), Ch 6 (Table 9-3 radios incl. EnduroSat S-band Transceiver II 246 g, IQ spacecom SLINK-PHY, Syrlinks), Ch 9–10 (Table 9-2 antennas: patch, deployable helix/Yagi, reflectarray). |
| GEVS | NASA Goddard Space Flight Center, *General Environmental Verification Standard (GEVS) for GSFC Flight Programs and Projects*, GSFC-STD-7000, Revision B, 28 April 2021. | https://standards.nasa.gov/standard/GSFC/GSFC-STD-7000 | Open | 2026-12-01 | Fetched (landing page) | Ch 13–14: EMC test programme and RF testing within the environmental sequence. |
| MIL461G | US Department of Defense, *Requirements for the Control of Electromagnetic Interference Characteristics of Subsystems and Equipment*, MIL-STD-461G, 11 December 2015. | https://everyspec.com/MIL-STD/MIL-STD-0300-0499/MIL-STD-461G_53571/ | Open (public DoD standard) | 2026-12-01 | Fetched (EverySpec record) | Ch 13: CE/CS/RE/RS test methods (RE102, CE102) that small-spacecraft EMC plans borrow. |

## D. ITU, SFCG-adjacent and national regulation

| Key | Citation | URL | Access | Checked | Status | Supports |
|---|---|---|---|---|---|---|
| ITU_RR | ITU, *Radio Regulations*, Edition of 2024 (incorporating WRC-23 decisions). | https://www.itu.int/pub/R-REG-RR | Open (free PDF for personal use) | 2026-12-01 | Fetched | Ch 2: Article 1 service definitions (amateur 1.56/1.57), Article 5 allocations (2025–2110 / 2200–2290 MHz, 435–438 MHz), Article 22, Appendix 4 data. |
| ITU_HBSS | ITU-R, *Handbook on Small Satellites*, R-HDB-65-2023, 2023. | https://www.itu.int/en/publications/ITU-R/pages/publications.aspx?lang=en&media=electronic&parent=R-HDB-65-2023 | Open (free PDF) | 2026-12-01 | Fetched | Ch 2, 15: filing procedures, service selection for small satellites. |
| ITU_SMALLSAT | ITU-R, "Small Satellites Support" (page listing Resolution 32 (WRC-19) on short-duration missions, Resolution ITU-R 68, Reports SA.2312 and SA.2348). | http://www.itu.int/en/ITU-R/space/Pages/supportSmallSat.aspx | Open | 2026-12-01 | Fetched | Ch 2, 15. |
| ITU_SA2312 | ITU-R, *Characteristics, definitions and spectrum requirements of nanosatellites and picosatellites, as well as systems composed of such satellites*, Report SA.2312-0, 09/2014. | https://www.itu.int/pub/R-REP-SA.2312 | Open | 2026-12-01 | Fetched | Ch 2. |
| ITU_SM1541 | ITU-R, *Unwanted emissions in the out-of-band domain*, Recommendation SM.1541-7, 09/2024. | https://www.itu.int/rec/R-REC-SM.1541/en | Open | 2026-12-01 | Fetched | Ch 4, 13: out-of-band masks for the downlink. |
| ITU_SM329 | ITU-R, *Unwanted emissions in the spurious domain*, Recommendation SM.329-13, 09/2024. | https://www.itu.int/rec/R-REC-SM.329/en | Open | 2026-12-01 | Fetched | Ch 7, 13: spurious limits for space services (harmonics of the PA). Review 2026-12-03: no value is quoted from SM.329 itself; the space-station limit used in Ch 7 and Ch 13 (43 + 10 log P or 60 dBc, whichever is less stringent, in a 4 kHz reference bandwidth) is cited to [ITU_RR] Appendix 3, read from an extract of Appendix 3 published by the Romanian regulator ANCOM (https://ancom.ro/uploads/links_files/form_ram_extras_din_reglementari_internationale_UIT_RR_apendicele_3_engleza.pdf, fetched 2026-12-03); to be confirmed against the 2024 edition when the ITU site can be fetched. Was [RECHECK] |
| ITU_P676 | ITU-R, *Attenuation by atmospheric gases and related effects*, Recommendation P.676-13, 08/2022. | https://www.itu.int/rec/R-REC-P.676/en | Open | 2026-12-01 | Fetched | Ch 3: check on the 0.5 dB (S) and 0.2 dB (UHF) zenith gaseous loss. |
| ITU_P618 | ITU-R, *Propagation data and prediction methods required for the design of Earth-space telecommunication systems*, Recommendation P.618-14, 08/2023. | https://www.itu.int/rec/R-REC-P.618/en | Open | 2026-12-01 | Fetched | Ch 3: elevation dependence of path effects (basis of the cosec law). |
| ITU_P531 | ITU-R, *Ionospheric propagation data and prediction methods required for the design of satellite networks and systems*, Recommendation P.531-16, 09/2025. | https://www.itu.int/rec/R-REC-P.531/en | Open | 2026-12-01 | Fetched | Ch 8–9: Faraday rotation at 437.5 MHz and why the UHF budget carries 3 dB of polarisation loss. |
| ISED_CPC | Innovation, Science and Economic Development Canada, *CPC-2-6-02 — Procedure for the Submission of Applications for Spectrum Licences for Space Stations*, Issue 7, April 2026. | https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/node/164 | Open | 2026-12-01 | Fetched | Ch 15: Canadian licensing path, ITU e-Submission via ISED, technical data the RF engineer supplies. |
| IARU_SAT | International Amateur Radio Union, "Satellites" (coordination page: request form v40, panel process, links). | https://www.iaru.org/reference/satellites/ | Open | 2026-12-01 | Fetched | Ch 2, 15: amateur-satellite coordination path. |
| IARU_INFO | IARU, *Amateur Satellites Short Info Paper* (undated PDF). | https://www.iaru.org/wp-content/uploads/2019/12/short_info_paper.pdf | Open | 2026-12-01 | Fetched | Ch 2, 15: when a mission qualifies for amateur-satellite bands (RR 1.56/1.57); non-amateur missions only on written direction of an administration. Drives open question Q5. |
| CDS | Cal Poly CubeSat Program, *CubeSat Design Specification*, Rev. 14.1, February 2022. | https://www.cubesat.org/s/CDS-REV14_1-2022-02-09.pdf | Open | 2026-12-01 | Fetched (cubesat.org info page) | Ch 9 (deployment timing of antennas), Ch 14–15 (RF inhibit and transmission delay rules). |

## E. Hardware data (publicly downloadable or public product pages)

| Key | Citation | URL | Access | Checked | Status | Supports |
|---|---|---|---|---|---|---|
| GS_AX100 | GomSpace, *NanoCom AX100 Datasheet*, DS 1013823, Rev. 3.7, 29 November 2019. | https://gomspace.com/wp-content/uploads/2025/09/gs-ds-nanocom-ax100.pdf | Open | 2026-12-01 | Fetched | Ch 6, 7: UHF transceiver example (430–440 MHz, 24–30 dBm, GFSK/GMSK 0.1–38.4 kbit/s, ~0.18 W RX, ~2.5–2.8 W TX, 24.5 g). |
| ES_SBAND | EnduroSat, "S-Band Transceiver" product page. | https://www.endurosat.com/products/s-band-transceiver/ | Open (page; datasheet behind request form) | 2026-12-01 | Fetched | Ch 6–7: TX 2200–2290 / RX 2025–2110 MHz, 24–33 dBm in 1 dB steps, GFSK, 10–125 kbit/s, 1.2 W RX / 11 W TX at 33 dBm. Drives open question Q3 (modulation and top rate differ from EOSAT-1). |
| ES_UHFANT | EnduroSat, "UHF Antenna" product page (UHF Antenna 2U). | https://www.endurosat.com/products/uhf-antenna/ | Open | 2026-12-01 | Fetched | Ch 9: >0 dBi, linear, omnidirectional, triple-redundant burn-wire release with feedback, 210 g. |
| ISIS_ANT | ISISPACE, "CubeSat Antenna System 1U/3U" product page. | https://www.isispace.nl/product/cubesat-antenna-system-1u-3u/ | Open | 2026-12-01 | Fetched | Ch 9: up to four tape-spring elements, phasing/balun network, 0 dBi, thermal-knife release with redundant heaters, <100 g, 2 W deployment power. |

## F. Open papers (SmallSat Conference, arXiv)

| Key | Citation | URL | Access | Checked | Status | Supports |
|---|---|---|---|---|---|---|
| DEVARAJ19 | Devaraj, K., Ligon, M., Blossom, E., Breu, J., Klofas, B., Colton, K. & Kingsbury, R., "Planet High Speed Radio: Crossing Gbps from a 3U CubeSat", 33rd AIAA/USU Conference on Small Satellites, Logan UT, 2019. | https://digitalcommons.usu.edu/smallsat/2019/all2019/106 | Open | 2026-12-01 | Fetched | Ch 4, 10: X-band DVB-S2 with ACM, dual-circular 15 dBi antenna, 50 W DC; contrast case for the EOSAT-1 S-band choice. |
| LEVEQUE19 | Leveque, K., Carleton, L., King, J., Cuseo, Z. & Babb, R., "Unlocking the Next Generation of Nano-Satellite Missions with 320 Mbps Ka-Band Downlink: On-Orbit Results", 33rd AIAA/USU Conference on Small Satellites, 2019. | https://digitalcommons.usu.edu/smallsat/2019/all2019/110 | Open | 2026-12-01 | Fetched | Ch 2, 10: Ka-band on 6U, pointing implications. |
| CASTRO23 | Castro, A., Sadowski, D., Obukhov, D., Hiser, R., Mozaffar, N. & Hill, B., "Design and Build Process of a Small Satellite Deployable UHF Antenna", 37th Annual Small Satellite Conference, 2023. | https://digitalcommons.usu.edu/smallsat/2023/all2023/106 | Open | 2026-12-01 | Fetched | Ch 9–10, 14: deployable RHCP helix (≈7 dBi, axial ratio <3 dB, ≈60° beamwidth), range testing. |
| SUDO23 | Sudo, J. et al., "Ka-Band Multi-Gbps High Speed Downlink With Electrically Steerable Beam", 37th Annual Small Satellite Conference, 2023. | https://digitalcommons.usu.edu/smallsat/2023/all2023/112 | Open | 2026-12-01 | Listed (session page) | Ch 10: electronically steered arrays on small spacecraft. |
| MAZINGUE22 | Mazingue, G., Mangenot, L., Sharshavina, K., Romier, M. & Capet, N., "Full-Metal Reflectarray for Space Applications", 36th Annual Small Satellite Conference, 2022. | https://digitalcommons.usu.edu/smallsat/2022/all2022/137 | Open | 2026-12-01 | Listed (session page) | Ch 10: reflectarrays. |
| CHANDRA22 | Chandra, A., Pat, T. & Walker, C., "CATSAT: A 6U Inflatable Antenna Technology Demonstration Mission", 36th Annual Small Satellite Conference, 2022. | https://digitalcommons.usu.edu/smallsat/2022/all2022/131 | Open | 2026-12-01 | Listed (session page) | Ch 10: deployable high-gain options on a 6U. |
| BALDI13 | Baldi, M., Bianchi, M., Chiaraluce, F., Garello, R., Aguilar Sanchez, I. & Cioni, S., "Advanced channel coding for space mission telecommand links", arXiv:1310.0744, 2013 (IEEE VTC-Fall 2013, DOI 10.1109/VTCFall.2013.6692087). | https://arxiv.org/abs/1310.0744 | Open | 2026-12-01 | Fetched | Ch 5: BCH vs LDPC telecommand performance (on-board decoder choice). |

## G. Open courseware and open-source software documentation

| Key | Citation | URL | Access | Checked | Status | Supports |
|---|---|---|---|---|---|---|
| MIT1636 | Modiano, E., *16.36 Communication Systems Engineering*, MIT OpenCourseWare, Spring 2009, CC BY-NC-SA 4.0. | https://ocw.mit.edu/courses/16-36-communication-systems-engineering-spring-2009/pages/syllabus/ | Open | 2026-12-01 | Fetched | Ch 3–5: background derivations (pointer only; NC licence means no reuse of material in a CC BY book). |
| OPENEMS | Liebig, T., *openEMS documentation* (FDTD field solver; Python and Octave interfaces; patch and wire antenna tutorials), version 0.37.0. | https://docs.openems.de/ | Open (software open source) | 2026-12-01 | Fetched | Ch 10–11: full-wave check of the EOSAT-1 patch and of the patch-on-body pattern; TOOLS.md validation. |
| SKRF | scikit-rf developers, *scikit-rf documentation* (BSD-licensed Python RF/microwave package: Touchstone, network cascades, VNA calibration). | https://scikit-rf.readthedocs.io/en/latest/ | Open | 2026-12-01 | Fetched | Ch 12, 14: S-parameter cascades of the feed chain, mismatch loss, VNA calibration in RF test. |
| NEC4 | 4nec2, "NEC2/4 based antenna modeler, analyzer and optimizer". | https://www.qsl.net/4nec2/ | Open (freeware page; licence not stated on page) | 2026-12-01 | Fetched | Ch 9: method-of-moments model of the UHF dipole on the 6U body. |
| GRSAT | Estévez, D., *gr-satellites documentation*, v5.10.0-git (GNU Radio out-of-tree telemetry decoders). | https://gr-satellites.readthedocs.io/en/latest/ | Open | 2026-12-01 | Fetched | Ch 14–15: decoding the EOSAT-1 UHF beacon in compatibility tests and LEOP (shared with O2). |

## H. Further reading (closed; no content drawn)

| Key | Citation | URL | Access | Checked | Status |
|---|---|---|---|---|---|
| BALANIS16 | Balanis, C. A., *Antenna Theory: Analysis and Design*, 4th ed., Wiley, 2016. | https://www.wiley.com/en-us/Antenna+Theory%3A+Analysis+and+Design%2C+4th+Edition-p-9781118642061 | Closed | 2026-12-01 | Listed in O2's verified reference list; not cited in any chapter (review 2026-12-03), so kept only as further reading |
| POZAR12 | Pozar, D. M., *Microwave Engineering*, 4th ed., Wiley, 2012. | https://www.wiley.com/en-us/Microwave+Engineering%2C+4th+Edition-p-9780470631553 | Closed | 2026-12-01 | Listed in O2's verified reference list (not re-fetched) |
| PRATT20 | Pratt, T. & Allnutt, J. E., *Satellite Communications*, 3rd ed., Wiley, 2020. | https://www.wiley.com/en-us/Satellite+Communications%2C+3rd+Edition-p-9781119482178 | Closed | 2026-12-01 | Listed in D1 and O2 reference lists (not re-fetched) |

## Not cited (could not be verified in this pass)

- SFCG Recommendation 21-2 (spectral emission mask for 2 and 8 GHz): the SFCG recommendations page returned an empty table. The simulator's "NASA S-band table: 5.00 MHz per mission in 2200–2290 MHz" claim (rfsim.yaml, link_budget_ladder.py) has no source traced yet. Both stay out of the text until found (open question Q8).
- CCSDS 412.0-G-1, *RF Spacecraft–Earth Station Compatibility Test Procedures*: named on the CCSDS RF & Modulation working-group charter page, issue date not confirmed. Needed for Ch 14; to be checked.
- FCC 47 CFR §25.122 (streamlined small-satellite licensing): eCFR fetch blocked. US licensing is in any case L1's subject; S8 cites ISED and the ITU.

Count: 59 verified entries (A 8, B 13, C 9, D 13, E 4, F 7, G 5) plus ISGPS200 (section I), 60 in all, and 3 closed further-reading entries. Review 2026-12-03: every key cited in the chapters is in this file; DESCANSO13, ECSS_HB20_01 and MIT1636 are listed but not cited in any chapter, and BALANIS16, POZAR12 and PRATT20 are further reading only.


# Per-chapter source notes (merged from `analysis/SOURCES_chNN.md`, review pass 2026-12-03)

## S8 Chapters 1–4 — Source notes (no new references)

No new reference was added in Chapters 1–4; every citation uses a key already verified in `SOURCES.md`. Two existing entries were re-opened on 2026-12-01 to confirm clause-level content used in the text:

| Key | What was confirmed (fetched 2026-12-01) | Used in |
|---|---|---|
| YUEN82 | Ch. 1 §1.3.1 (design control tables: design value with favourable and adverse tolerances, which represent probable uncertainties, not hidden margin); §1.3.2.2 steps 1–6 (distributions uniform/triangular/Gaussian, sum of means and variances, Gaussian approximation by the central limit theorem); §1.3.2.3 (criterion mean − nσ, n typically 3 for command, 2 for telemetry and ranging). PDF https://descanso.jpl.nasa.gov/dstse/DSTSE.pdf | Ch 1 §1.2.2, Ch 3 §3.6 |
| CCSDS401 | §2.4.12A (Category A suppressed-carrier modulator: phase imbalance ≤ 5°, amplitude imbalance ≤ 0.5 dB); §2.4.13B (Category B subcarrier modulator 2°, 0.2 dB); §2.6.1 (221/240 ratio, 2025–2120 → 2200–2300 MHz); §2.3.2 (suppressed carrier when residual carrier exceeds PFD limits; filtered BPSK/QPSK/OQPSK/GMSK, preference for filtered OQPSK or GMSK; rate limits 2 Msym/s at 2 and 8 GHz); §2.2.7, §2.2.8 (TC: PCM/PM below 2 Msym/s; BPSK up to 2.048 Msym/s); §2.4.16 (spurious −60 dBc); §2.4.19 (telemetry coded symbol rate offset ±100 ppm); §2.1.2 (circular polarisation Earth-to-space). The body text of §2.4.17A and §2.3.5 was truncated in the fetch: the text cites §2.4.17A only for "GMSK among the high-rate formats" and §2.3.5 only for circular polarisation (RCP or LCP), without a BT value. | Ch 2, Ch 4 |

Residual: CCSDS413 is still flagged [RECHECK] in SOURCES.md for its publication year; Ch 4 cites it by identifier and issue only.

## S8 — Sources added by Chapters 13–15 (for the editor to merge into SOURCES.md)

Format as SOURCES.md.

| Key | Citation | URL | Access | Checked | Status | Supports |
|---|---|---|---|---|---|---|
| ISGPS200 | US Space Force, *NAVSTAR GPS Space Segment/Navigation User Segment Interfaces*, IS-GPS-200N, 1 August 2022. | https://www.gps.gov/technical/icwg/IS-GPS-200N.pdf | Open | 2026-12-01 | Listed: entry verified in S5's SOURCES.md (same key, same date); not re-fetched here to save the shared search quota | Ch 13: GPS L1 1575.42 MHz and L2 1227.60 MHz as victim bands in the spur screen. |

Re-confirmations made in this pass (no new key):

- **MIL461G** — the title, revision letter G, date 11 December 2015 and "supersedes MIL-STD-461F, 10 December 2007" were read from a public copy of the standard at https://www.atecorp.com/getmedia/0299237b-bfe3-4d45-be0c-a02d027b5e97/mil-std-461g.pdf on 2026-12-01. The CE102 and RE102 limit curves are plotted figures and were not transcribed; Chapter 13 quotes no limit value from MIL-STD-461G.
- **ITU_RR, Table 21-4** — the limit values used in Chapter 15 were read from the 2024 Radio Regulations by L1 (L1 SOURCES.md, ITU-RR-24, "downloaded and searched"); S8 cites the same text under its key ITU_RR.

Not cited (could not be verified within the remaining search quota):

- MIL-STD-461G CE102 and RE102 limit values (figures, not text).
- The ECSS-E-ST-20-07 numerical value of the EMISM; Chapter 13 names the concept and does not quote a value.
- CCSDS 412.0-G-1 (compatibility-test procedures), as in SOURCES.md.

## I. Added during drafting (Chapters 13–15)

| Key | Citation | URL | Access | Checked | Status | Supports |
|---|---|---|---|---|---|---|
| ISGPS200 | US Space Force, *NAVSTAR GPS Space Segment/Navigation User Segment Interfaces*, IS-GPS-200N, 1 August 2022. | https://www.gps.gov/technical/icwg/IS-GPS-200N.pdf | Open | 2026-12-01 | Listed (entry verified in S5's SOURCES.md) | Ch 13: GPS L1 1575.42 MHz and L2 1227.60 MHz as victim bands. |

## J. Added in the review of 15 December 2026

Status **GenCube note** means: taken on 2026-12-15 from the research notes of the author's GenCube project (note 02, Canadian licensing and ITU; note 03, launch packages; note 07, radios, antennas and other units; note 11, grounding and EMC), which opened the page or document on the date shown and marked the value confirmed. The documents were not re-opened for this volume. Statements resting on them carry a to-be-confirmed marker in the text where the note itself marked them unconfirmed or secondary.

| Key | Citation | URL | Access | Checked | Status | Supports |
|---|---|---|---|---|---|---|
| GC_UNITS | GenCube project (F. Newland), research note 07, *Non-core COTS units: ADCS, sensors, GNSS, radios, antennas, cameras, propulsion, deployables*, 15 December 2026, §4.1 and §4.2. Cites for Table 6.3: AAC Clyde Space Pulsar STX datasheet, 6 August 2021; GomSpace NanoCom AX2150 datasheet 1078085 rev 3.0, 20 January 2026; EnduroSat S-band transceiver product page; CubeCom XTX listing on satsearch; IQ Spacecom XLink-X datasheet 09-2022; ISISPACE antenna system datasheet ISIS-ANTS-DSH-0001 issue 4.0, 23 December 2020; Anywaves S-band TT&C antenna listing on satnow. | held with the GenCube project files; vendor URLs listed in the note | Not yet published (vendor documents open, except the EnduroSat datasheet, behind a form) | 2026-12-15 | GenCube note | Ch 6 Table 6.3 and §6.7; Ch 9 antenna unit supply and bus; S8-DR-24 (11 to 28 V, also in the `eps.yaml` comment) |
| ISED_SMSE008 | ISED, Decision SMSE-008-22, *Decision on the licensing and fee framework for earth stations and space stations in Canada*, May 2022 (D7: spectrum licences for space stations; D17: developmental licences not available for TT&C spectrum). | https://ised-isde.canada.ca/site/spectrum-management-telecommunications/sites/default/files/attachments/2022/SMSE-008-22-2022-05EN.pdf | Open | 2026-12-15 | GenCube note | Ch 2 §2.1.2 |
| ITU_SPACEEXPLORER | ITU-R, *Space Explorer* (replaced SNL online and SNS online in December 2024): public network lists; technical detail with an ITU account. | https://www.itu.int/itur/space/apps/public/spaceexplorer/networksexplorer/list-view | Open (lists); account for detail | 2026-12-15 | GenCube note | Ch 2 §2.3.1 |
| GSFC_8007 | NASA GSFC, *CubeSat mission success handbook*, GSFC-HDBK-8007, 2019, revalidated 2024, §2.5 and Table 3. | https://s3vi.ndc.nasa.gov/ssri-kb/static/resources/gsfc-hdbk-8007.pdf | Open | 2026-12-15 | GenCube note | Ch 13 §13.2.2 reduced EMC test set |
| NASA_HDBK4001 | NASA, *Electrical Grounding Architecture for Unmanned Spacecraft*, NASA-HDBK-4001A, July 2025, §4.1, §5.1, §5.2.5. | https://standards.nasa.gov/system/files/tmp/NASA-HDBK-4001A_Final_07152025_0.pdf | Open | 2026-12-15 | GenCube note | Ch 13 §13.5.1 RF multi-point grounding |
| SUNSAT_RFI | Milne, G. et al., paper on radio-frequency interference in the SUNSAT microsatellite (University of Stellenbosch). Full title and year to be completed when the paper is re-opened. | https://research.ee.sun.ac.za/sunsat/sspapers/rfi.pdf | Open | 2026-12-15 | GenCube note | Ch 13 §13.2.2 regulator harmonics in a VHF receiver band, 18 to 19 dB of sensitivity loss |
| RAX_GPS | Spangelo, S. et al., paper on the RAX CubeSat reporting GPS interference from the spacecraft's own electronics. Full title and year to be completed when the paper is re-opened. | https://core.ac.uk/download/357320444.pdf | Open | 2026-12-15 | GenCube note | Ch 13 §13.2.2 |

Used without a new key: the SpaceX Rideshare Payload User's Guide v11 (transmitter turn-on tables and blocked S-band windows) is cited through V2 Chapter 10, which owns it; ISED CPC-2-6-02 Issue 7 §5.2 (who prepares and who sends the ITU filing, the six-month window, cost recovery) and the IARU information paper (signals in clear, published formats, responsible amateur) are existing keys ISED_CPC and IARU_INFO, re-read by GenCube note 02 and not by this volume.

To be confirmed, as marked in the text: CPC-2-6-02 §5.2 wording (Ch 2 §2.1.2, Ch 15 §15.1.1); Resolution 32 route with ISED (Ch 2 §2.1.1, Ch 15 §15.1.1); application of SMSE-008-22 D17 to a university CubeSat, and the two 2026 consultations, known from secondary reports (Ch 2 §2.1.2); amateur satellite licensing in Canada (Ch 2 §2.2.4); the reference transceiver's datasheet for its absolute maximum input and for a ranging channel (Ch 6 §6.4.1, §6.7.2); the thruster supplier's emission data (Ch 13 §13.7.2); the rideshare guide's current turn-on tables (Ch 15 §15.4.1).
