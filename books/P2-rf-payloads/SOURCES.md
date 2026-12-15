# P2 — RF Payloads: sources

Every entry below was looked up on 2026-12-01 with WebSearch or WebFetch and its title, authors,
year and identifier confirmed against the publisher's or repository's own page (the page used is
the URL given). "Open" means a student can read the full text free of charge (registration allowed,
as for ECSS). Licence notes matter for a CC BY book: sources marked **NC** (non-commercial) or
**closed** may be cited and paraphrased but nothing is adapted from them.

Internal sources (not listed as references): `sim/configs/eosat1/` (orbit.yaml, geometry.yaml,
subsystems/ttc.yaml, eps.yaml, payload.yaml, rfsim.yaml, simulation.yaml), O1
`NUMBER_LOG.md`, D1 Chapter 11, O2 *Signals from Orbit* Appendix C (satlink-rx).

Count (after the review merge of 2026-12-03): 53 references: 48 open (including the five added from the
chapter notes in section I), 2 open but NC-licensed (SUN2021, STAELIN2003), and 2 closed or of unconfirmed
access (ZAVOROTNY2014, KURSINSKI1997), cited as further reading only with no content drawn from them.
UNWIN2016 was found in an open author copy at review.

## A. Regulations, ITU and national law

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| ITU-RR2024 | International Telecommunication Union, *Radio Regulations*, Edition of 2024. Geneva: ITU, 2024. | https://www.itu.int/pub/R-REG-RR-2024 | Open (free PDF for personal use) | 2026-12-01; footnote 5.340 band list checked 2026-12-03 against the reproduction of the RR footnote by ComReg: https://rfpi.comreg.ie/content-item/729,5340 | Allocations for maritime mobile (AIS), aeronautical (1090 MHz), EESS passive and active bands; receive-only vs transmitting payloads (Ch. 1, 8, 15); No. 5.340 (all emissions prohibited) lists 1400–1427 MHz, 23.6–24 GHz and 86–92 GHz (Ch. 9) |
| ITU-M1371 | ITU-R, Recommendation M.1371-5, *Technical characteristics for an automatic identification system using time division multiple access in the VHF maritime mobile frequency band*, 02/2014. | https://www.itu.int/rec/R-REC-M.1371-5-201402-I | Open (free ITU-R Recommendation) | 2026-12-01; review 2026-12-03 checked the slot facts against M.1371-6 (02/2026), which supersedes -5 with the same values: https://www.itu.int/dms_pubrec/itu-r/rec/m/R-REC-M.1371-6-202602-I!!PDF-E.pdf | AIS channels, GMSK modulation, 9600 bit/s, SOTDMA slot structure, message formats (Ch. 2, 6, App. B); GMSK BT 0.4 transmit, NRZI, HDLC, 24-bit training sequence, 2250 slots of 256 bits per minute, 24-bit buffer, message 27 on channels 75 (156.775 MHz) and 76 (156.825 MHz) only (verified in M.1371-6) |
| ITU-M2084 | ITU-R, Report M.2084, *Satellite detection of automatic identification system messages*, 2006 (PDF dated 2007). | https://www.itu.int/dms_pub/itu-r/opb/rep/R-REP-M.2084-2007-PDF-E.pdf | Open | 2026-12-01 | Satellite AIS link budget (950 km, 6 dBi peak / 1.6 dBi horizon, −111.7 dBm received, −120 dBm sensitivity), ship capacity ~1420 ships for 80 % detection, D/U 10 dB collision rule (Ch. 2, 6; benchmark for H1 and WE6.1) |
| ITU-M2169 | ITU-R, Report M.2169-0, *Improved satellite detection of AIS*, 12/2009. | https://www.itu.int/pub/R-REP-M.2169-2009 | Open | 2026-12-01 | Long-range AIS channels and message 27 for satellite detection (Ch. 6) |
| ITU-M2413 | ITU-R, Report M.2413-0, *Reception of automatic dependent surveillance broadcast via satellite and compatibility studies with incumbent systems in the frequency band 1 087.7-1 092.3 MHz*, 11/2017. | https://www.itu.int/dms_pub/itu-r/opb/rep/R-REP-M.2413-2017-PDF-E.pdf | Open | 2026-12-01 | Satellite ADS-B link budget: 400 K, 2.6 MHz, 11–21.5 dBi, C/N 25.7 dB at 500 km and 16.2 dB at 1500 km, required C/(N+I) 9 dB (Ch. 7; benchmark for H4) |
| ITU-RS515 | ITU-R, Recommendation RS.515-6, *Frequency bands and bandwidths used for satellite passive remote sensing*, 06/2026. | https://www.itu.int/rec/R-REC-RS.515/en | Open | 2026-12-01 | Passive sensing bands for radiometers (Ch. 9) |
| ITU-RS2017 | ITU-R, Recommendation RS.2017-0, *Performance and interference criteria for satellite passive remote sensing*, 08/2012. | https://www.itu.int/rec/R-REC-RS.2017/en | Open | 2026-12-01 | RFI protection criteria for radiometers (Ch. 9, L2 interface) |
| ITU-SMH2011 | ITU-R, *Handbook on Spectrum Monitoring*, Edition of 2011. Geneva: ITU, 2011. | https://www.itu.int/pub/R-HDB-23-2011/en | Open (free PDF) | 2026-12-01 | Spectrum monitoring measurements, direction finding and geolocation practice (Ch. 8) |
| RSSSA | Government of Canada, *Remote Sensing Space Systems Act*, S.C. 2005, c. 45. | https://laws-lois.justice.gc.ca/eng/acts/R-5.4/FullText.html | Open | 2026-12-01 | Definition of remote sensing satellite ("sensing the surface of the Earth through the use of electromagnetic waves"), which on its wording covers radar; licensing context (Ch. 1, 13, 15) |

## B. Space standards (ECSS, CCSDS, NASA, US DoD)

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| ECSS-E-50-05 | ECSS, ECSS-E-ST-50-05C Rev.2, *Space engineering — Radio frequency and modulation*, 4 October 2011. | https://ecss.nl/standards/active-standards/ | Open (free after registration) | 2026-12-01 (listing page) | RF and modulation terminology, link-margin policy (Ch. 2, 3, 14) |
| ECSS-E-50 | ECSS, ECSS-E-ST-50C Rev.2, *Space engineering — Communications*, 5 December 2024. | https://ecss.nl/standards/active-standards/ | Open (registration) | 2026-12-01 (listing page) | Communications system requirements framing payload data delivery (Ch. 5) — not cited in the chapters as written (kept as further reading; review 2026-12-03) |
| ECSS-E-50-02 | ECSS, ECSS-E-ST-50-02C, *Space engineering — Ranging and Doppler tracking*, 31 July 2008. | https://ecss.nl/standards/active-standards/ | Open (registration) | 2026-12-01 (listing page) | Doppler measurement terminology (Ch. 2, 8) — not cited in the chapters as written (kept as further reading; review 2026-12-03) |
| ECSS-E-20-07 | ECSS, ECSS-E-ST-20-07C Rev.2, *Space engineering — Electromagnetic compatibility*, 3 January 2022. | https://ecss.nl/standards/active-standards/ | Open (registration) | 2026-12-01 (listing page) | EMC requirements and tests for payloads and self-compatibility (Ch. 4, 13, 14) |
| ECSS-E-20-01 | ECSS, ECSS-E-ST-20-01C, *Space engineering — Multipactor design and test*, 15 June 2020. | https://ecss.nl/standards/active-standards/ | Open (registration) | 2026-12-01 (listing page) | Multipactor hazard in high-power SAR RF chains (Ch. 13) |
| ECSS-E-10-03 | ECSS, ECSS-E-ST-10-03C Rev.1, *Space engineering — Testing*, 31 May 2022. | https://ecss.nl/standards/active-standards/ | Open (registration) | 2026-12-01 (listing page) | Test levels and verification by test (Ch. 1, 14) |
| ECSS-Q-60-13 | ECSS, ECSS-Q-ST-60-13C Rev.2, *Space product assurance — Commercial electrical, electronic and electromechanical (EEE) components*, 30 April 2025. | https://ecss.nl/standards/active-standards/ | Open (registration) | 2026-12-01 (listing page) | Use of COTS RF ICs and LNAs (Ch. 4, 5) |
| ECSS-Q-60-15 | ECSS, ECSS-Q-ST-60-15C Rev.1, *Space product assurance — Radiation hardness assurance — EEE components*, 20 March 2025. | https://ecss.nl/standards/active-standards/ | Open (registration) | 2026-12-01 (listing page) | Radiation assurance of SDR parts (Ch. 4, 5) |
| CCSDS-401 | CCSDS, *Radio Frequency and Modulation Systems — Part 1: Earth Stations and Spacecraft*, CCSDS 401.0-B-32, Blue Book, October 2021. | https://ccsds.org/Pubs/401x0b32.pdf | Open | 2026-12-01 | S-band near-Earth allocations used by EOSAT-1's TT&C (2200–2290 MHz Category A), the downlink that carries payload data (Ch. 1, 5) — not cited in the chapters as written (kept as further reading; review 2026-12-03) |
| GEVS | NASA Goddard Space Flight Center, *General Environmental Verification Standard (GEVS) for GSFC Flight Programs and Projects*, GSFC-STD-7000B, 28 April 2021. | https://standards.nasa.gov/standard/GSFC/GSFC-STD-7000 | Open | 2026-12-01 | Environmental and EMC test levels; NASA equivalent of ECSS test terms (Ch. 14) |
| MIL-STD-461 | US Department of Defense, MIL-STD-461 Revision H, *Requirements for the Control of Electromagnetic Interference Characteristics of Subsystems and Equipment*, 17 April 2026. | https://quicksearch.dla.mil/qsDocDetails.aspx?ident_number=35789 | Open (public ASSIST download) | 2026-12-01 | Conducted/radiated emission and susceptibility test methods referenced by small-sat EMC practice (Ch. 14). Earlier revision G is what most CubeSat literature cites; state the revision used. |

## C. NASA, ESA and mission documentation

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| NASA-SOA2026 | B. D. Yost, B. C. Kempa, C. D. Burkhard, L. Santos Soto, D. E. Steinfeld, S. M. Pedrotty, G. F. Benavides, S. V. Weston (ed.), *State-of-the-Art Small Spacecraft Technology*, NASA/TP-20260003140, NASA Ames Research Center, May 2026. Chapter 9, Communications (from p. 244). | https://www.nasa.gov/smallsat-institute/sst-soa/ | Open | 2026-12-01 | Small-sat antennas and radios, SDRs, avionics context (Ch. 1, 3, 5, 13, 15) |
| ESA-S1 | European Space Agency, "S1 Mission", SentiWiki (Copernicus Sentinel-1 mission page). | https://sentiwiki.copernicus.eu/web/s1-mission | Open | 2026-12-01 | Sentinel-1 C-band 5.405 GHz, IW 250 km swath at 5 × 20 m, 693 km orbit (Ch. 12) |
| EOP-ICEYE | ESA eoPortal, "ICEYE Constellation" (mission description page). | https://www.eoportal.org/satellite-missions/iceye-constellation | Open | 2026-12-01 | ICEYE-class small SAR: ~85 kg, X-band 9.65 GHz, 3.2 × 0.4 m active array, 4 kW RF peak, 500–600 km SSO (Ch. 12, 13). Secondary source; cross-check with ICEYE's own product guide before quoting figures. |
| FLORES2019 | A. I. Flores-Anderson, K. E. Herndon, R. B. Thapa, E. Cherrington (eds.), *The SAR Handbook: Comprehensive Methodologies for Forest Monitoring and Biomass Estimation*, NASA SERVIR, 2019 (NTRS 20190002563). | https://ntrs.nasa.gov/citations/20190002563 | Open | 2026-12-01; chapter list checked 2026-12-03 at https://earthdata.nasa.gov/learn/earth-observation-data-basics/sar-handbook (Chapter 2 is the principles and processing chapter) | SAR principles, wavelength and penetration, basic processing and polarimetric data for users, all from Chapter 2 (Ch. 12, 13) |
| ISGPS200 | US Space Force, IS-GPS-200N, *NAVSTAR GPS Space Segment/Navigation User Segment Interfaces*, 1 August 2022. | https://www.gps.gov/technical/icwg/IS-GPS-200N.pdf | Open | 2026-12-01; full text checked 2026-12-03 (review) | L1 C/A chipping rate 1.023 Mchip/s, minimum received power −158.5 dBW (Ch. 10, 11, App. B); L2 1227.6 MHz; minimum power defined at the output of a 3 dBi linearly polarised antenna, satellite above 5° elevation, end of life (§3.3.1.6, Table 3-Va); 50 bit/s LNAV data |

## D. Small-satellite RF payload missions (open papers)

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| PRANAJAYA2009 | F. Pranajaya, R. Zee, J. Cain, R. Kolacz, "Nanosatellite Tracking Ships: From Concept to Launch in 7 Months", Proc. 23rd AIAA/USU Conference on Small Satellites, Logan, UT, 2009. | https://digitalcommons.usu.edu/smallsat/2009/all2009/28 | Open | 2026-12-01 | CanX-6/NTS: first Canadian AIS nanosatellite, COM DEV receiver (Ch. 1, 6) |
| NARHEIM2011 | B. Narheim, Ø. Helleren, Ø. Olsen, R. Olsen, H. Rosshaug, A. Beattie, D. Kekez, R. Zee, "AISSat-1 Early Results", Proc. 25th AIAA/USU Conference on Small Satellites, 2011. | https://digitalcommons.usu.edu/smallsat/2011/all2011/26 | Open | 2026-12-01 | AISSat-1 AIS nanosatellite for high-latitude Norwegian waters (Ch. 1, 6) |
| ERIKSEN2019 | T. Eriksen, Ø. Helleren, A. N. Skauen, F. A. S. Storesund, A. Bjørnevik, H. Åsheim, E. V. Blindheim, J. Harr, "In-orbit AIS performance of the Norwegian microsatellites NorSat-1 and NorSat-2", *CEAS Space Journal*, 2019, doi:10.1007/s12567-019-00289-1. | https://publications.ffi.no/en/component/jcar/asset/dspace:6476/1753297.pdf | Open (FFI repository copy) | 2026-12-01 | Antenna diversity (two monopoles), four-channel reception, message-27 gains, message/ship factors (Ch. 3, 6) |
| ALMINDE2014 | L. Alminde, K. Kaas, M. Bisgaard, J. Christiansen, D. Gerhardt, "GOMX-1 Flight Experience and Air Traffic Monitoring Results", Proc. 28th AIAA/USU Conference on Small Satellites, 2014. | https://digitalcommons.usu.edu/smallsat/2014/YearReview/5 | Open | 2026-12-01 | 2 kg ADS-B nanosatellite, deployable 1090 MHz helix, >3.5 million frames (Ch. 1, 3, 7) |
| DELOVSKI2014 | T. Delovski, K. Werner, T. Rawlik, J. Behrens, J. Bredemeyer, R. Wendel, "ADS-B over Satellite: The world's first ADS-B receiver in Space", Small Satellites Systems and Services Symposium (4S), Porto Petro, Majorca, 26–30 May 2014. | https://elib.dlr.de/91306/ | Open | 2026-12-01 | PROBA-V ADS-B in-orbit demonstration (Ch. 1, 7) |
| BLACKWELL2018 | W. J. Blackwell, S. Braun, B. Zavodsky, C. Velden, T. Greenwald, D. Herndon, R. Bennartz, M. DeMaria, G. Chirokova, R. Atlas, J. Dunion, F. Marks, R. Rogers, H. Christophersen, B. Annane, "Overview of the NASA TROPICS CubeSat constellation mission", Proc. SPIE 10769, *CubeSats and NanoSats for Remote Sensing II*, 2018, doi:10.1117/12.2320333 (NTRS 20190001684). | https://ntrs.nasa.gov/api/citations/20190001684/downloads/20190001684.pdf | Open (NTRS copy) | 2026-12-01 | 12-channel 90–206 GHz radiometer, ΔT_rms 0.6–1.0 K, noise-diode/cold-space calibration, scanning reflector (Ch. 1, 9, 14; benchmark WE9.1) |
| REISING2019 | S. C. Reising, T. C. Gaier, S. T. Brown, S. Padmanabhan, C. D. Kummerow, V. Chandrasekar, W. Berg, B. H. Lim et al., "Global Science-Quality Observations from a Passive Microwave Atmospheric Sounder on a CubeSat: TEMPEST-D", NASA Earth Science Technology Forum 2019, abstract. | https://esto.nasa.gov/forum/estf2019/abstracts/reising.htm | Open | 2026-12-01 | 6U millimetre-wave radiometer, 87–181 GHz, on-orbit intercalibration with GMI/MHS (Ch. 1, 9) |
| RUF2016 | C. S. Ruf, R. Atlas, P. S. Chang, M. P. Clarizia, J. L. Garrison, S. Gleason, S. J. Katzberg, Z. Jelenak, J. T. Johnson, S. J. Majumdar, A. O'Brien, D. J. Posselt, A. J. Ridley, R. J. Rose, V. U. Zavorotny, "New Ocean Winds Satellite Mission to Probe Hurricanes and Tropical Convection", *Bull. Amer. Meteor. Soc.*, 97(3), 385–395, 2016, doi:10.1175/BAMS-D-14-00218.1. | https://journals.ametsoc.org/view/journals/bams/97/3/bams-d-14-00218.1.xml | Open (full text retrieved) | 2026-12-01 | CYGNSS: 8 observatories, 35°/510 km, DDMI with zenith and two nadir antennas, 4 specular points, 1 s integration (Ch. 11) |
| ANTHES2008 | R. A. Anthes, P. A. Bernhardt, Y. Chen, L. Cucurull, K. F. Dymond et al., "The COSMIC/FORMOSAT-3 Mission: Early Results", *Bull. Amer. Meteor. Soc.*, 89(3), 313–334, 2008, doi:10.1175/BAMS-89-3-313. | https://journals.ametsoc.org/view/journals/bams/89/3/bams-89-3-313.xml (open author copy read at review: https://acomstaff.acom.ucar.edu/randel/COSMIC_BAMS.pdf) | Open | 2026-12-01; full text verified 2026-12-03 (review) | Launch 15 April 2006, final orbits ~800 km, open-loop tracking into the boundary layer, ~2000 soundings per day (Ch. 1, 10). The paper does not describe fore/aft limb antennas; the Ch. 10 text was amended at review |
| KURSINSKI1997 | E. R. Kursinski, G. A. Hajj, J. T. Schofield, R. P. Linfield, K. R. Hardy, "Observing Earth's atmosphere with radio occultation measurements using the Global Positioning System", *J. Geophys. Res.*, 102(D19), 23429–23465, 1997, doi:10.1029/97JD01569. | https://doi.org/10.1029/97JD01569 | Publisher copy; free access not confirmed — further reading only. The refractivity formula it was first cited for is now cited to ITU-P453 (review 2026-12-03) | 2026-12-01 | RO retrieval chain and error analysis (Ch. 10, further reading only; no content drawn) |
| ZAVOROTNY2014 | V. U. Zavorotny, S. Gleason, E. Cardellach, A. Camps, "Tutorial on Remote Sensing Using GNSS Bistatic Radar of Opportunity", *IEEE Geosci. Remote Sens. Mag.*, 2(4), 8–45, 2014, doi:10.1109/MGRS.2014.2374220. | https://doi.org/10.1109/MGRS.2014.2374220 | Closed — further reading only | 2026-12-01 | GNSS-R theory (Ch. 11, further reading) |
| UNWIN2016 | M. Unwin, P. Jales, J. Tye, C. Gommenginger, G. Foti, J. Rosello, "Spaceborne GNSS-Reflectometry on TechDemoSat-1: Early Mission Operations and Exploitation", *IEEE J. Sel. Topics Appl. Earth Observ. Remote Sens.*, 9(10), 4525–4539, 2016, doi:10.1109/JSTARS.2016.2603846. | https://doi.org/10.1109/JSTARS.2016.2603846 (open author copy: https://cygnss.engin.umich.edu/wp-content/uploads/sites/534/2021/06/Unwin-etal_TechDemoSat-Early-Mission-Ops_JSTARS_2016.pdf) | Open (author copy found at review) | 2026-12-01; full text verified 2026-12-03 (review) | TDS-1 launched 8 July 2014; SGR-ReSI; wind from DDMs validated against ASCAT; land (Sec. VII) and ice (Sec. VIII) reflections (Ch. 11) |
| MOREIRA2013 | A. Moreira, P. Prats-Iraola, M. Younis, G. Krieger, I. Hajnsek, K. P. Papathanassiou, "A Tutorial on Synthetic Aperture Radar", *IEEE Geosci. Remote Sens. Mag.*, 1(1), 6–43, 2013, doi:10.1109/MGRS.2013.2248301. | https://elib.dlr.de/82313/ | Open (DLR repository copy; IEEE copyright) | 2026-12-01 | SAR resolution, radar equation, ambiguities, modes, interferometry (Ch. 3, 12, 13) |
| BARNES2017 | D. R. Barnes, *An Analysis of Radio-Frequency Geolocation Techniques for Satellite Systems Design*, MS thesis AFIT-ENY-MS-17-M-241, Air Force Institute of Technology, March 2017. | https://core.ac.uk/download/389318694.pdf | Open | 2026-12-01 | AOA/TDOA/FDOA geolocation with 1–4 CubeSats, CRLB, sub-km accuracy at 0.05°/50 ns/100 Hz errors (Ch. 8; benchmark WE8.2) |

## E. Hardware datasheets and engineering notes

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| AD9361 | Analog Devices, *AD9361 RF Agile Transceiver*, product page and data sheet Rev. G. | https://www.analog.com/en/products/ad9361.html | Open | 2026-12-01 | RX 70 MHz–6 GHz, <200 kHz–56 MHz bandwidth, 12-bit ADC/DAC, NF 2 dB at 800 MHz (Ch. 2, 4, 5; E1) |
| MC-PSA4 | Mini-Circuits, *PSA4-5043+ ultra-low-noise MMIC amplifier, 50 MHz–4 GHz*, data sheet. | https://www.minicircuits.com/pdfs/PSA4-5043+.pdf | Open | 2026-12-01 | NF 0.73 dB at 50 MHz, 0.75 dB / 18.4 dB gain / OIP3 33.5 dBm at 1 GHz, 56 mA at 5 V (Ch. 2, 4; E3) |
| KESTER-MT003 | W. Kester, *Understand SINAD, ENOB, SNR, THD, THD + N, and SFDR so You Don't Get Lost in the Noise Floor*, Analog Devices Tutorial MT-003, Rev. A, 10/2008. | https://www.analog.com/media/en/training-seminars/tutorials/MT-003.pdf | Open | 2026-12-01 | ADC dynamic metrics, SNR = 6.02N + 1.76 dB, ENOB (Ch. 4, 5) |

## F. Open-source software and open courseware

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| GNURADIO | GNU Radio project, *GNU Radio* (free software signal-processing toolkit, GPL-3.0-or-later), project wiki. | https://wiki.gnuradio.org/index.php/Main_Page | Open | 2026-12-01 | SDR labs and flowgraphs (Ch. 5, 6, 8, App. D) |
| AISCATCHER | jvde-github, *AIS-catcher: a dual-channel AIS receiver* (GPL-3.0), software repository. | https://github.com/jvde-github/AIS-catcher | Open | 2026-12-01 | AIS decoding lab with RTL-SDR and other SDRs (Ch. 6, App. D) |
| PYMODES | J. Sun et al., *pyModeS: decoder for Mode-S and ADS-B messages* (GPL-3.0), software repository, TU Delft. | https://github.com/junzis/pyModeS | Open | 2026-12-01 | 1090ES decoding lab (Ch. 7, App. D) |
| SATNOGS | Libre Space Foundation, *SatNOGS documentation* (open-source global ground-station network). | https://docs.satnogs.org/en/stable/ | Open | 2026-12-01 | Open recordings of satellite signals for labs (App. D) |
| SUN2021 | J. Sun, *The 1090 Megahertz Riddle: A Guide to Decoding Mode S and ADS-B Signals*, TU Delft OPEN Books, 2021, ISBN 978-94-6366-402-8, doi:10.34641/mg.11. | https://books.open.tudelft.nl/home/catalog/book/11 | Open, **NC** (CC BY-NC-SA 4.0): cite and paraphrase only | 2026-12-01 | Mode S/ADS-B message structure, CPR decoding (Ch. 7, App. B) |
| STAELIN2003 | D. Staelin, *6.661 Receivers, Antennas, and Signals*, MIT OpenCourseWare, Spring 2003. | https://ocw.mit.edu/courses/6-661-receivers-antennas-and-signals-spring-2003/ | Open, **NC** (CC BY-NC-SA 4.0): cite and paraphrase only | 2026-12-01 | Radiometers, antennas, matched filters (Ch. 2, 9, further reading) |

## G. Looked up and rejected

| Item | Reason |
|---|---|
| Sarda, CaJacob, Orr, Zee, "Making the Invisible Visible: Precision RF-Emitter Geolocation from Space by the HawkEye 360 Pathfinder Mission", SmallSat 2018 | Listed on DigitalCommons@USU as withdrawn; no text. Not cited. |
| ITU-R Handbook on small satellites (guessed identifier R-HDB-64-2023) | Identifier did not resolve; not cited until found. |
| ISED CPC-2-6-02 (licensing of space stations) | ISED page not retrievable on 2026-12-01; to be verified in the next pass before citing. |

## H. Still to find (next research pass)

A public datasheet for a flight AIS receiver or a flight SDR board; an open Spire or other commercial
CubeSat RO paper; an open MicroMAS-2 or IceCube radiometer paper on NTRS; an open GNSS-R tutorial
(author copy of ZAVOROTNY2014); an open small-SAR paper (Capella or ICEYE on DigitalCommons@USU);
NASA's *Spectrum Guidance for Small Satellite Missions*; ITU-R Resolution 659 / small-satellite
guidance; ISED licensing circulars. The session's web-search allowance ran out during this pass;
these items were not searched for and none is cited.

## I. Added from the per-chapter source notes (merged at review, 2026-12-03)

New keys from `analysis/SOURCES_ch01.md`, `SOURCES_ch02.md` and `SOURCES_ch04.md`, and one key added at review. The per-chapter files are kept in place.

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| ECSS-E-10-02 | ECSS, ECSS-E-ST-10-02C Rev.1, *Space engineering — Verification*, 1 February 2018. | https://ecss.nl/standards/active-standards/ | Open (registration) | 2026-12-01 (listing page) | Verification methods test, analysis, review of design, inspection (Ch. 1 WE1.2, Ch. 3 §3.8) |
| ECSS-E-10-24 | ECSS, ECSS-E-ST-10-24C Rev.1, *Space engineering — Interface management*, 15 November 2024. | https://ecss.nl/standards/active-standards/ | Open (registration) | 2026-12-01 (listing page) | Interface management and ICDs for the hosted payload (Ch. 1 §1.3) |
| ITU-P372 | ITU-R, Recommendation P.372-18, *Radio noise*, 09/2026. | https://www.itu.int/rec/R-REC-P.372/en | Open (free ITU-R Recommendation, as the other ITU-R Recommendations in SOURCES.md; the page fetched lists version, title and status but not the price, so confirm free download at merge) | 2026-12-01 (WebFetch of the Recommendation page) | Categories of natural and man-made radio noise versus frequency; used qualitatively only, no curve values quoted (Ch. 2 §2.1.2–2.1.3) |
| ECSS-Q-30-11 | ECSS, ECSS-Q-ST-30-11C Rev.2, *Space product assurance — Derating – EEE components*, 23 June 2021. | https://ecss.nl/standards/active-standards/ | Open (registration) | 2026-12-01 (listing page, WebFetch) | Derating of RF parts, input power (Ch. 4 §4.8). No derating fraction is quoted from it. |
| ITU-P453 | ITU-R, Recommendation P.453-14, *The radio refractive index: its formula and refractivity data*, 08/2019. | https://www.itu.int/rec/R-REC-P.453-14-201908-I | Open (free download) | 2026-12-03 (review; formula read in P.453-13 PDF, https://www.itu.int/dms_pubrec/itu-r/rec/p/R-REC-P.453-13-201712-S!!PDF-E.pdf) | Refractivity $N = 77.6\,P/T + 3.73 \times 10^5\,e/T^2$, the simplified form (equation 7, $77.6\,(P + 4810\,e/T)/T$) (Ch. 10) |

Additions to the "Supports" column of existing keys, from the per-chapter notes:

- **AD9361** (SOURCES_ch05.md): Data sheet Rev. G (11/26/2024): Table 5 receive currents at 800 MHz (2RX 5 MHz 265 mA on 1.3 V); IIP3 −18 dBm at 800 MHz, max gain; RX gain range 0–74.5 dB at 800 MHz, 1 dB steps; RSSI range 100 dB; CMOS data clock max 61.44 MHz; −40 to +85 °C (Ch. 5)
- **ERIKSEN2019** (SOURCES_ch05.md): Table 3 (6 Aug 2017: NorSat-1 1 472 273 messages, 50 864 MMSIs); Table 4 one/two-antenna and long-range factors (Mediterranean messages 1383→2525→5053, ships 649→983→1580; N. Atlantic ships 491→496→497.5); long-range ≈5 % of messages, ≈20 % more ships; four-channel ASR x50; 590–630 km SSO (Ch. 5, 6)
- **ITU-M2084** (SOURCES_ch05.md): Capacity model details: Class A only, ΔT ≈ 7 s, τ 26.7 ms, k ≈ 1.6, 818 s visibility at 40° N, 950 km / 82.5°, footprint radius 3281 km, 1420 ships at 80 % (Table 8), 738 at 99.9 % (Ch. 6)
- **ITU-RS2017** (SOURCES_ch09.md): English PDF: https://www.itu.int/dms_pubrec/itu-r/rec/rs/R-REC-RS.2017-0-201208-I!!PDF-E.pdf . Table 2 values used in Table 9.2 (reference bandwidths, ΔTe, max interference levels −174/−166/−169/−163/−189 dBW, exceedance 0.01/0.1/1 %); the 20 % of k ΔTe B rule; area definitions 2 000 000 km² (0.01 %), 10 000 000 km² (0.1 %), 24 h (1 %, limb).
- **BLACKWELL2018** (SOURCES_ch09.md): Table 2 (12 channels 91.655–204.8 GHz, bandwidths, beamwidths, ΔT_rms 0.6–1.0 K, calibration accuracy 1.0–2.0 K); Table 3 (nadir footprints 27.7/23.1/16.1/15.6 km); 3U, six satellites, ~30° inclination, median revisit ~60 min; rotating offset reflector spinning about the velocity vector; noise diodes against cold sky once per revolution (~2 s); 81 footprints per scan; two total-power radiometers (W, G). The paper does not give reflector diameter, integration time, altitude, mass or power, and the chapter says so.
- **REISING2019** (SOURCES_ch09.md): Used only for: 6U, 87–181 GHz, intercalibration with GMI and MHS (the abstract's content as recorded in SOURCES.md).
- **ITU-RR2024** (SOURCES_ch09.md): Footnote 5.340 (all emissions prohibited) cited for 1400–1427 MHz, 23.6–24 GHz and 86–92 GHz. Footnote number and these band entries should be confirmed against the 2024 edition text at the editor's pass (not re-fetched in this pass).
- **ANTHES2008** (SOURCES_ch10.md): FORMOSAT-3/COSMIC: six microsatellites launched 2006, final orbits near 800 km, fore and aft limb antennas, open-loop tracking used to reach the lower troposphere; "thousands of profiles a day"
- **KURSINSKI1997** (SOURCES_ch10.md): Refractivity relation N = 77.6 P/T + 3.73e5 e/T²; general RO error discussion
- **ISGPS200** (SOURCES_ch10.md): L1 1575.42 MHz, L2 1227.60 MHz, C/A 1.023 Mchip/s, minimum −158.5 dBW for a 3 dBi linear antenna above 5°
- **NASA-SOA2026** (SOURCES_ch10.md): Cited only for small-satellite radio context; no specific figure drawn from it.
- **EOP-ICEYE** (SOURCES_ch12.md): ~85 kg; 9.65 GHz (page also says 9.75 GHz in its summary; chapter uses the table value); 3.2 × 0.4 m antenna; 4 kW peak; 40–300 MHz chirp; PRF 2–10 kHz; stripmap 1.5 m slant (100 MHz), 2.5–3.0 m azimuth, 3.0 m ground range, 30 km swath, 10–30° incidence; spotlight 1 m, 5 km; VV; NESZ better than −17 dB; X-band downlink 140 Mbit/s. Secondary source, as SOURCES.md notes.
- **ESA-S1** (SOURCES_ch12.md): 5.405 GHz; antenna 12.3 × 0.821 m; 693 km, 98.18°; IW 250 km, 5 × 20 m, 29.1–46.0°; EW 410 km, 20 × 40 m; PRF 1000–3000 Hz; range bandwidth up to 100 MHz; NESZ −22 dB or better.
- **MOREIRA2013** (SOURCES_ch12.md): Cited for method (resolution, radar equation structure, ambiguities, modes, range-Doppler processing, interferometry, polarimetry). The NESZ expression in Section 12.4 is derived in the chapter and checked numerically; the editor may compare its constant factor with Moreira's Section II-C.
- **FLORES2019** (SOURCES_ch12.md): Cited for user-level SAR processing and polarimetry context (Chapters 2–3 of the handbook); chapter numbers to be confirmed against the NTRS PDF.
- **MC-PSA4** (SOURCES_ch04.md): typical OP1dB and OIP3 at 50/500/1000/2000 MHz; absolute maximum RF input 17 dBm continuous and 23 dBm for 5 min; −40 °C to +85 °C (Ch. 4).

Items the chapter notes asked the editor to confirm, and how they were closed at review (2026-12-03):

- ITU-M1371 slot facts: confirmed in M.1371-6 (row above).
- ITU-RR2024 No. 5.340 bands: confirmed (row above).
- ANTHES2008: open author copy read; launch date, ~800 km orbits, open-loop tracking and ~2000 soundings/day confirmed. The paper does not describe fore and aft limb antennas, so Chapter 10 no longer says so.
- KURSINSKI1997: open status still unconfirmed; the refractivity formula is now cited to ITU-P453 and KURSINSKI1997 is further reading only.
- ISGPS200: L2 frequency and the 3 dBi / 5° condition confirmed (row above).
- UNWIN2016: open author copy found; TDS-1 launch (July 2014) and SGR-ReSI confirmed. Chapter 11's land-and-ice paragraph now cites UNWIN2016; the altimetry remark drawn from closed ZAVOROTNY2014 was removed.
- FLORES2019: the handbook's principles chapter is Chapter 2; Chapter 12's citation of "Chapters 2–3" was corrected to Chapter 2.
- ITU-P372: the Recommendation page was fetched by the chapter author; ITU-R Recommendations are free downloads (as P.453 above). Used qualitatively only.
- ECSS listing-page checks (ECSS-E-10-02, -10-24, -Q-30-11 and the B-section ECSS keys) were not repeated at review.

## J. Additions of 2026-12-15 (GenCube review, findings P2-101 to P2-107)

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| CA-RADIOCOM-ACT | *Radiocommunication Act*, R.S.C. 1985, c. R-2 (Canada), consolidation current to 2026-11-12, last amended 2026-11-01. | https://laws-lois.justice.gc.ca/eng/acts/R-2/FullText.html | Open | 2026-12-15 (stored copy of 2026-12-09); ss. 2, 4(1), 9(1.1), 9(2), 9(3) read | Definitions of radiocommunication and broadcasting; radio authorisation and its exception for apparatus capable only of receiving broadcasting; interception with use or divulging, and the broadcasting exception (Ch. 1 §1.4.3, App. D). The *Radiocommunication Regulations* (exemptions under s. 6(1)(m)) were not read: their effect on receive-only apparatus is marked to be confirmed. |

Not read on 2026-12-15 and marked "to be confirmed" in the text: Appendix 4 of the Radio Regulations (items for receiving assignments and passive sensors; ITU-RR2024 is the source to read); ISED's practice on receive-only payload bands in a licence application; the application of ss. 4 and 9 of the Act to AIS and ADS-B received on the ground or in orbit. The lead times in Ch. 1 §1.4.4 (126 days, 180 days, 186 to 547 days) and the export entries in Ch. 10 §10.5.4 are cited through L1, which records their primary sources. The stack-pin example in Ch. 5 §5.5.1 rests on the review's reading of one vendor datasheet by text extraction; it is described without the vendor's name or pin numbers and is not confirmed.
