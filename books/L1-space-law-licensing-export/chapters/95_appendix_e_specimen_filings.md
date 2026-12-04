# Appendix E — Specimen Filings

> **Teaching specimens.** The two documents below are built for a fictional operator, the EOSAT-1 Mission of a Canadian university (EOSAT1_EXTENSIONS E-2), from the EOSAT-1 configuration and the analyses of this book. They show what information a filing carries and where each value comes from. They are not forms issued by the ITU, ISED or Global Affairs Canada, they do not follow any official layout, and they must not be submitted. A real filing is prepared on the authority's current forms and software (for the ITU, through ISED's satellite coordination group and the ITU's capture and validation tools) and checked by the people who will sign it.

## E.1 Advance publication information (API) data sheet

The API for a non-geostationary network not subject to coordination is filed under RR No. 9.1, through the administration, with the data of RR Appendix 4 that apply to it (Chapter 5). Table E.1 lists the main items for EOSAT-1, with the value, its source and a note on how the book derived it. Values marked "per E-5" assume the Article 21 power cap that Chapter 4 shows is needed; the configuration as it stands would file a power that exceeds Table 21-4.

**Table E.1** — EOSAT-1 API data sheet (teaching specimen; values as of 1 December 2026).

| Item | Value | Source |
|---|---|---|
| Notifying administration | Canada | E-2 |
| Network name | EOSAT-1 (specimen) | — |
| Procedure | API under No. 9.1, bands not subject to Section II of Article 9 (CR/420) | Chapter 5; ITU-CR420 |
| Date of bringing into use (planned) | 2026-08-20 | orbit.yaml `t0_epoch` |
| Number of satellites; orbital planes | 1; 1 | mission.yaml |
| Inclination | 97.39° | orbit.yaml |
| Altitude range filed (perigee, apogee) | 503 km, 530 km (geodetic range over an orbit) | orbit.yaml comment; analysis/ch05_filing.json C5.1 |
| Period | 94.49 min (from the TLE mean motion, 15.24 rev/day) | analysis/ch05_filing.json |
| Space-to-Earth assignment | 2 200.0 MHz, in 2 200–2 290 MHz (space operation, EESS) | ttc.yaml `dl_freq_mhz` |
| Emissions, space-to-Earth | 3K11G1D (SAFE, 1 kbit/s), 49K8G1D (LOW, 16 kbit/s), 99K5G1D (HIGH, 128 kbit/s) | NUMBERS.md H2 |
| Maximum EIRP as configured (PA NOMINAL, 3 dBi) | 6.0 dBW | NUMBERS.md H3 |
| Maximum EIRP per E-5 (SAFE / LOW / HIGH) | −18.8 / −9.2 / −6.2 dBW | analysis/ch14_compliance_case.py |
| Maximum PFD at the Earth's surface, as configured | −119.2 dB(W/m²) in 4 kHz (SAFE, nadir), which exceeds Table 21-4 | NUMBERS.md H3 |
| Maximum PFD per E-5 | at or below −154, −154 + 0.5(δ − 5), −144 dB(W/m²) in 4 kHz | RR Table 21-4 |
| Earth-to-space assignment | 2 025.0 MHz, in 2 025–2 110 MHz | ttc.yaml `ul_freq_mhz` |
| Spacecraft antenna | Single 3 dBi antenna (configuration's attitude-independent gain) | ttc.yaml `sc_gain_dbi` |
| Associated earth stations | Iqaluit 63.747° N, 68.518° W; Inuvik 68.3195° N, 133.5495° W; Svalbard 78.2297° N, 15.3975° E; Troll 72.012° S, 2.535° E; O'Higgins 63.3211° S, 57.9008° W; minimum elevation 5° | orbit.yaml `ground_stations` |
| UHF beacon | 437.5 MHz, 1 W, 3K11G1D; service status open (Chapter 6) | ttc.yaml `beacon`; NUMBERS.md H2 |
| Cessation of emissions | By telecommand (TTC_PA_OFF, EPS_TRANSPONDER_TX, TTC_BEACON_TX_OFF) | RR No. 22.1; tc_catalog.yaml |

*[Source: as listed per row; ITU-RR-24; ITU-NGSO; ITU-CR420]*

Two notes. **Specific data.** CR/420 advises giving the specific frequencies and bandwidths in the API rather than the whole 2 200–2 290 MHz band, to avoid comments under No. 9.3 [ITU-CR420]. **Two altitude conventions.** The ITU sheet gives the geodetic altitude range the spacecraft actually flies (503–530 km), which bounds the PFD and visibility calculations. The UN registration record of Chapter 3 gives apogee and perigee heights from the TLE mean motion by Kepler's third law (495 km and 493 km above the equatorial radius), because the Registration Convention asks for basic orbital parameters that a reader can reproduce from the published element set. The two are consistent descriptions of the same orbit for different purposes, and the compliance file should say so, because a reviewer who compares them will see 35 km between the apogees.

## E.2 RSSSA operating-licence application outline

The Global Affairs Canada application guide (version 2.1) and Schedule 1 of the Regulations list what an application contains (Chapter 7). Table E.2 is an outline for EOSAT-1, with the content each heading would hold and the chapter of this book that produces it.

**Table E.2** — Outline of an RSSSA operating-licence application for EOSAT-1 (teaching specimen).

| Section | Content for EOSAT-1 | Produced in |
|---|---|---|
| 1. Applicant | The EOSAT-1 Mission of a Canadian university; corporate status; control; contact person with Government of Canada security clearance (RSSSR s. 12(a)) | Chapter 7; E-2 |
| 2. System description | One satellite, 513 km SSO, i = 97.39°, LTAN about 10:00; mission: ocean-current monitoring | mission.yaml; orbit.yaml |
| 3. Sensor | Multispectral imager, four bands 443, 560, 665, 865 nm; 8 192 pixels across track, 5.5 µm pitch, 84.5 mm focal length, aperture 30 mm (E-1) | payload.yaml; mission.yaml; E-1 |
| 4. Spatial resolution and method (Sch. 1 item 13(f)) | Nadir GSD 33.39 m by similar triangles (h·p/f), checked by IFOV × range; swath 274.3 km on a spherical Earth | NUMBERS.md H1; Chapter 7 |
| 5. Ground segment | Mission control centre in Ottawa; stations at Iqaluit, Inuvik, Svalbard, Troll, O'Higgins; data flows and which stations receive raw data | orbit.yaml; Chapter 7 |
| 6. System participants | Agreements with each station provider (FAQ 17) | Chapter 7 |
| 7. Command protection plan | Telecommand authentication and encryption, key management, command origination only from Ottawa (FR-3) | Chapters 7, 13 |
| 8. Data protection plan | Raw-data handling, storage (20 000 MB on board), distribution under E-3 (open products within 24 h), retention per RSSSR ss. 16–17 | Chapters 7, 13; E-3 |
| 9. System disposal plan (Sch. 1 item 12) | Method and reliability; duration (1.46 / 4.17 yr); casualty probability and method; surviving debris; impact-area bounds (82.6° S to 82.6° N); hazardous materials; disposal orbit 513 × 390 km; debris from normal operations | Chapter 12, Table 12.3 |
| 10. Design review reports | PDR and CDR reports, or their summaries, for the whole system | D2 review schedule; Chapter 7 |
| 11. ITU and ISED status | Copy of the ITU filing and the ISED licence or application reference | Chapter 5 |
| 12. Launch | Launch arrangement (US rideshare, E-2), window, provider | Chapters 9, 13 |

*[Source: GAC-RSSSA-GUIDE (v2.1); CA-RSSSR ss. 12, 16, 17 and Schedule 1 items 12 and 13; analyses named per row]*

The outline makes one dependency visible: the disposal plan (section 9) needs the casualty analysis that L2 owns and the reliability analysis of finding L1-DR-16, and the design review reports (section 10) need a CDR. The complete application is due by 2025-12-23 for a decision before the licence is needed (NUMBERS.md H5), nine months after EOSAT-1's CDR, which is where Chapter 14 places the critical path.
