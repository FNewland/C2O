# REF-2: reference and provenance review, Chapters 6–10 (Nov 2026)

Scope: `chapters/06_functional_decomposition.md`, `07_orbit_and_environment.md`, `08_architecture_interfaces_budgets.md`, `09_power_and_thermal.md`, `10_aocs.md`. Every change is mirrored in `fr/chapters/` (same heading count and reference count: 22/21/22/31/28 headings; 9/13/8/17/13 references). Reference lists are now in the house format `N. Author/Org, *Title* (doc no.), Publisher, Year. [URL](URL)`. Nothing inside `<svg>` blocks or image lines was touched.

## A. Findings

| # | Location | Problem | Evidence / source | Action |
|---|---|---|---|---|
| 1 | Ch 6–10, every "SMAD4 / New SMAD" chapter citation | The chapter numbers cited for *The New SMAD* (Ch 2, 5–7, 8.1, 10–11, 11.1, 11.4, 11.5) are the numbers from **SMAD 3rd ed. (1999)**. New SMAD numbering: Ch 4 architecture, §6.2 budgets/flow-down, Ch 7 environment, Ch 8 geometry, Ch 9 orbits, Ch 10 orbit selection, Ch 13 cost reduction, Ch 14 spacecraft design and budgets, §19.1 ADCS, §21.2 power, §22.2 thermal | New SMAD TOC scan: https://external.dandelon.com/download/attachments/dandelon/ids/AT00282FC9BD73762C7F3C1257ED600334009.pdf ; SMAD3 TOC: https://d1li5256ypm7oi.cloudfront.net/tsti/2015/06/SMAD_Fronts.pdf | FIXED (all in-text and reference entries in my five chapters) |
| 2 | Ch 6–10 refs | New SMAD URL `https://www.space.com/smad` is dead (404) | curl 404 | REPLACED with WorldCat record (OCLC 747731146) |
| 3 | Ch 6 §6.4.2 + Problem 7 + ref 6 | **Made-up case**: "CAPSTONE coverage gap … led to SSR-AOCS-007". Neither the cited Advanced Space page nor any other source says this | https://advancedspace.com/capstone/ (no such content) | FIXED: rewritten around the real CAPSTONE spin event after the 8 Sep 2022 trajectory-correction manoeuvre (NASA blog), with SSR-AOCS-007 clearly labelled illustrative; ref replaced |
| 4 | Ch 6 §6.2.1 SuperDove | "pushbroom" (it is a frame imager), "on-board radiometric correction", "3.7 m GSD" not supported | https://docs.planet.com/data/imagery/planetscope/ ; X-band ~160–220 Mbit/s: https://digitalcommons.usu.edu/smallsat/2017/TS7AdvTech2/8/ | FIXED, sources added |
| 5 | Ch 6 §6.2.2 Astrocast | "UHF/S-band downlink", "message deduplication" not supported; 160 bytes confirmed (uplink data) | https://www.eoportal.org/satellite-missions/astrocast | FIXED; homepage ref replaced by eoPortal |
| 6 | Ch 6 §6.3.3 | "NASA SEH Sec. 4.3.3" does not exist (4.3 has 4.3.1, 4.3.2) | SEH Rev 2 PDF, TOC p. 62 | FIXED → §4.3.1.2 |
| 7 | Ch 6 ref 3 | INCOSE §2.3.5.3 is *System Requirements Definition*; functional architecture sits in §2.3.5.4 | https://www.oreilly.com/library/view/incose-systems-engineering/9781119814290/ | CORRECTED to §2.3.5.3–2.3.5.4, editors/publisher added |
| 8 | Ch 6 ref 5 | Pearson URL opens a different book (Nyhoff, *ADTs, Data Structures…*) | curl of old URL | REPLACED with the Pearson page for Blanchard & Fabrycky 5th ed.; year 2011 |
| 9 | Ch 7 §7.3.2 table | IADC row "(2021)": Rev 3 replaced by **IADC-02-01 Rev 4 (Jan 2025)**; 25 years is now a ceiling, "as short as practicable" | UN doc A/AC.105/C.1/2025/CRP.9 | FIXED (table, source line, ref 7) |
| 10 | Ch 7 §7.3.2 table | ECSS-U-AS-10C Rev.2 described as "IADC + ESA Zero Debris Charter": wrong. It is the adoption notice of ISO 24113:2023, dated **9 Feb 2024** (not 2023); old URL 404 | https://ecss.nl/standard/ecss-u-as-10c-rev-2-adoption-notice-of-iso-24113-space-systems-space-debris-mitigation-requirements-9-february-2024/ | FIXED |
| 11 | Ch 7 §7.3.2 table | "ISED: currently 25-year rule; tightening under review" is out of date. ISED **SMSE-009-26 (Apr 2026)** requires de-orbit within 5 years of end of life (LEO), for satellites launched from two years after the decision | https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/node/2486 | FIXED; ref 11 added |
| 12 | Ch 7 lifetime table | "> 700 km … ESA Zero Debris zone" is not a defined zone | — | FIXED (phrase removed) |
| 13 | Ch 7 §7.3 source line | "Wertz et al., *Reducing Space Mission Cost*, Ch. 3" was cited but not in the reference list | — | FIXED → SMAD4 Ch 10 and Ch 13 |
| 14 | Ch 7 §7.4 SuperDove example | "~200 SuperDoves", "~24 km swath" (that is the older Dove frame width) | Planet docs (32.5 × 19.6 km); USGS OFR 2021-1030-F (> 360 Doves launched, 474–524 km) | FIXED: 32.5 km → ≈ 81 orbits ≈ 5 days; orbit 475–525 km |
| 15 | Ch 8 §8.3 | **Made-up quotation** "Most system failures can be traced back to interface problems" attributed to NASA SEH; it is not in the SEH | SEH Rev 2 full text searched | FIXED: replaced with the real SEH §6.3 sentence "The definition, management, and control of interfaces are crucial to successful programs or projects." |
| 16 | Ch 8 §8.4, Table 8.3, refs 3 | Margin schedule attributed to **ECSS-E-HB-10-02A §5.2**: that handbook is *Verification guidelines* and gives no mass margins; old URL 404 | ECSS page for E-HB-10-02A (scope); ESA margin philosophy SRE-PA/2011.097 gives 5/10/20 % maturity + 20 % system margin; ECSS-E-ST-10C Rev.1 §5.4.1.2 leaves margins to customer–supplier agreement | FIXED: source line, caption and heading reworded; ref 3 replaced by ESA SRE-PA/2011.097; Phase B–D taper (15/10/5 %) labelled a book convention. Numbers unchanged |
| 17 | Ch 8 refs 2, 6 | ECSS-E-ST-10-24C (2015) replaced by **Rev.1 (15 Nov 2024)**; ECSS-E-ST-20C Rev.1 (2019) replaced by **Rev.2 (8 Apr 2022)** | ECSS active-standards list | CORRECTED |
| 18 | Ch 8 §8.3.5 | "Blue Canyon RWP100 uses RS-422": confirmed (RWp100: 0.1 N m s, RS-422); model name is RWp100 | BCT reaction-wheel datasheet 2025; BCT is now part of MDA Space (mdaspaceusa.com) | FIXED name; ref 8 added |
| 19 | Ch 8 §8.5 UniSat-1 | "CDS allocation 1330 g": CDS Rev 14.1 Table 1 gives **2.00 kg for 1U** (1.33 kg was Rev 13 and is still used by some deployers) | https://www.cubesat.org/s/CDS-REV14_1-2022-02-09.pdf | FIXED label → "Deployer allocation (1U; see Chapter 12)"; value unchanged (matches Ch 12 note) |
| 20 | Ch 9 §9.4.2, §9.4.5, hot-case example | Perihelion/aphelion flux 1414/1322 W/m² go with S ≈ 1367, not with the book's S = 1361 (Kopp & Lean). With S = 1361: **1408 / 1317 W/m²** (about ±3.4 %) | 1361/0.98329² and 1361/1.01671² | FIXED; recomputed Q_solar 40.7, Q_solar,thermal 28.7, Q_albedo 7.5, total 53.7 W; T_hot unchanged (364 K, +91 °C) |
| 21 | Ch 9 ref 10 + §9.6.1 | **Made-up reference** "Salas et al., SuperDove constellation, SSC 2021" (no such paper; the SSC 2021 Planet paper is about SkySat). Most of the SuperDove EPS table cannot be checked; "S-band downlink" is wrong (Doves use X-band) | Devaraj et al. SSC 2017; USGS OFR; Planet docs | REPLACED ref; FIXED table (3U ~5–6 kg, 475–525 km, X-band) and added a note that SA, battery, bus and thermal rows are illustrative estimates, not Planet data; §9.1.2, §9.2 and §9.3 comparisons reworded as estimates |
| 22 | Ch 9 ref 11 + §9.6.2 | **Made-up reference** "Advanced Space, CAPSTONE design overview, SSC 2022". Specific numbers (10-layer MLI, AZ-93, 5 W battery heaters, 12 h shadows, −20/+50 °C) have no source | eoPortal CAPSTONE; Advanced Space page | REPLACED; §9.6.2 rewritten from verified facts (12U, ~25 kg, Tyvak/Terran bus, NRHO ~1600 × 70 000 km, ~6.5-day period, hydrazine), with thermal points framed as design considerations |
| 23 | Ch 9 ref 7 | "Ratnakumar et al., *Lithium-Ion Batteries for Space*, NASA JPL, 2003": no such report could be found; URL goes to a generic JPL repository | — | REPLACED by NASA SoA Ch 3 (Power); cycle-life values now marked indicative (see Q3) |
| 24 | Ch 9 refs 2, 3, 5, 6 | E-ST-20C Rev.1 superseded by Rev.2 (2022); E-ST-31C "reissued 2020" is wrong (only the 2008 issue exists); Gilmore DOIs 10.2514/4.104503 / 4.104515 do not resolve; **Vol. II editor is Donabedian**, not Gilmore | ECSS pages; Crossref (10.2514/4.989117, 10.2514/4.989148) | CORRECTED |
| 25 | Ch 9 §9.4.11 | ECSS-E-ST-31C note (uncertainty < 10 K not applied before thermal balance test) and E-ST-10-03C ±5 °C acceptance/qualification margins: **confirmed**; GEVS protoflight +10 °C: confirmed. E-ST-10-03C is now Rev.1 (2022); neither standard was in the reference list | ECSS-E-ST-31C cl. 4.x NOTE; E-ST-10-03C Rev.1 Tables 5-2/5-4; GSFC-STD-7000B (2021) §2.6 | FIXED ("Rev.1"); refs 12–13 added |
| 26 | Ch 9 §9.1.2 / §9.2.1 | "ASTERIA confirmed 48 W BOL": the 48 W value is right (eoPortal); "dual deployable" incomplete (two panels plus top-panel cells) | https://www.eoportal.org/satellite-missions/asteria | FIXED; source line reworded |
| 27 | Ch 9 cell table source | Green et al. tables are mainly terrestrial (AM1.5) record cells, not AM0 space cells | Green v62, PiP 31(7) 651–663 | FIXED: source line clarified, SoA added |
| 28 | Ch 10 ref 8 + mission table + §10.4 | **Made-up paper title** "ASTERIA: Achieving 10-arcsecond pointing on a 6U CubeSat". The real paper is Pong, SSC 2018: requirement **5 arcsec RMS over 20 min**, achieved 0.5 arcsec; BCT XACT wheels + piezo stage (not "4 RW + fine guidance sensor") | https://digitalcommons.usu.edu/smallsat/2018/all2018/361 ; eoPortal | FIXED (ref, row, §10.4 sentence) |
| 29 | Ch 10 §10.3.4 | ISS CMGs "4600 kg, 3500 N m s" is wrong: about 272 kg (600 lb) each, **4760 N m s** (3510 ft·lbf·s, the "3500" is in imperial units), 100 kg flywheel at 6600 rpm | NTRS 20100021932; Spaceflight Now STS-129 | FIXED; ref 12 added |
| 30 | Ch 10 product tables | Wrong product names: "Sinclair SS-411" is a sun sensor, not a star tracker; "Blue Canyon RW210/RW400" are Hyperion names; "Hyperion RW-0.01" is a Sinclair/Rocket Lab name; "CubeSpace CubeMAG" (magnetometer) and "ISIS iMTQ" (board) listed as torquer rods; "NewSpace NMAG/NTQS", "ZARM MTC-1/MTQ-1" not found; "Hemisphere V200" is a marine GNSS antenna | BCT/MDA product page; NewSpace NCTR / NMRM-Bn25o485 product sheets | FIXED: verified names used or rows made generic ("10 mN m s class", "Custom"); unverified masses dropped |
| 31 | Ch 10 refs 1, 5, 9, 10 | New SMAD §19.1; SMAD3 publisher (Microcosm/Kluwer) and §11.1; BCT site redirects to MDA Space; CubeSpace catalogue URL generic | — | CORRECTED |
| 32 | Ch 10 mission table | Astrocast, SuperDove and CAPSTONE AOCS hardware, pointing and mass entries cannot be checked (CAPSTONE: wheels confirmed by NASA; thrusters do momentum unloading per eoPortal) | — | FIXED: source line now says these are indicative estimates; CAPSTONE row corrected |
| 33 | All five chapters (Task B) | Plagiarism check: no copied or closely paraphrased passages found (method in §C) | — | NO CHANGE |

## B. Reference check (one row per original reference; added references listed after)

| Ch | # | Reference (original) | Result | Note |
|---|---|---|---|---|
| 6 | 1 | NASA SEH SP-2016-6105 Rev 2, §4.3 | OK | format only |
| 6 | 2 | ECSS-E-ST-10C Rev.1, §5.3 | CORRECTED | §5.3.1 + Annex H (function tree); dated URL |
| 6 | 3 | INCOSE SEH 5th ed., §2.3.5.3 | CORRECTED | §2.3.5.3–2.3.5.4; Wiley; URL |
| 6 | 4 | New SMAD, Ch 2 | CORRECTED | Ch 4 and §6.2; URL |
| 6 | 5 | Blanchard & Fabrycky 5th ed., 2010 | CORRECTED | 2011; URL pointed to another book |
| 6 | 6 | Advanced Space, CAPSTONE Mission Overview | REPLACED | NASA CAPSTONE blog 7 Oct 2022 |
| 6 | 7 | Astrocast, Network Overview (homepage) | REPLACED | eoPortal Astrocast |
| 7 | 1 | Vallado 4th ed. 2013 | CORRECTED | Microcosm; 5th ed. (2022) noted |
| 7 | 2 | New SMAD Ch 5–7 | CORRECTED | Ch 7–10, 13 |
| 7 | 3 | Curtis 4th ed. 2020 | OK | Elsevier URL updated (5th ed. due 2027) |
| 7 | 4 | NASA SEH §4.4 | OK | doc no. added |
| 7 | 5 | ECSS-E-ST-10-04C Rev.1 (2020) | OK | |
| 7 | 6 | ECSS-U-AS-10C Rev.2, 2023 | CORRECTED | 9 Feb 2024; real title; URL was 404 |
| 7 | 7 | IADC-02-01 Rev 3, 2021 | CORRECTED | Rev 4, 2025 |
| 7 | 8 | FCC 22-74 | CORRECTED | full title, dockets; URL to FCC PDF |
| 7 | 9 | Wertz, *Mission Geometry*, 2001, "eq. 5.24", springer.com | CORRECTED | publisher; equation number could not be checked and was removed; Open Library URL |
| 7 | 10 | Picone et al. 2002 NRLMSISE-00 | CORRECTED | full title, 107(A12), 1468 |
| 8 | 1 | NASA SEH §4.4 / §6.3 | OK | "Process 12" wording dropped |
| 8 | 2 | ECSS-E-ST-10-24C, 2015 | CORRECTED | Rev.1, 2024 |
| 8 | 3 | ECSS-E-HB-10-02A §5.2 (Mass Margins) | REPLACED | mis-attributed; ESA SRE-PA/2011.097 |
| 8 | 4 | ECSS-E-ST-10-02C Rev.1 (2018) | OK | |
| 8 | 5 | New SMAD Ch 10–11 | CORRECTED | §4.1, §6.2, Ch 14 |
| 8 | 6 | ECSS-E-ST-20C Rev.1, 2019 | CORRECTED | Rev.2, 2022 |
| 8 | 7 | ECSS-E-ST-10C Rev.1 §5.4 | OK | §5.4.1.2 noted |
| 9 | 1 | New SMAD Ch 11.4/11.5 | CORRECTED | §21.2 / §22.2 |
| 9 | 2 | ECSS-E-ST-20C Rev.1 | CORRECTED | Rev.2, 2022 |
| 9 | 3 | ECSS-E-ST-31C, "reissued 2020" | CORRECTED | 2008 only; full title |
| 9 | 4 | Patel, CRC 2005 | CORRECTED | 2004 (©2005); DOI |
| 9 | 5 | Gilmore Vol. 1, 2nd ed. | CORRECTED | DOI 10.2514/4.989117 |
| 9 | 6 | Gilmore Vol. 2 Cryogenics | CORRECTED | editor Donabedian; DOI 10.2514/4.989148 |
| 9 | 7 | Ratnakumar et al., JPL 2003 | REPLACED | could not be found → NASA SoA Ch 3/7 |
| 9 | 8 | Kopp & Lean 2011 | OK | full title, L01706 |
| 9 | 9 | Green et al. v62 | OK | 31(7) 651–663 |
| 9 | 10 | Salas et al., SuperDove, SSC 2021 | REPLACED | made up → USGS OFR 2021-1030-F (+ Planet docs, Devaraj 2017) |
| 9 | 11 | Advanced Space, CAPSTONE design overview, SSC 2022 | REPLACED | made up → eoPortal CAPSTONE (+ Advanced Space page) |
| 10 | 1 | New SMAD Ch 11.1 | CORRECTED | §19.1 |
| 10 | 2 | Markley & Crassidis 2014 | OK | DOI link |
| 10 | 3 | Sidi 1997 | OK | subtitle; DOI 10.1017/CBO9780511815652 (old URL 500) |
| 10 | 4 | Hughes 1986 / Dover 2004 | OK | |
| 10 | 5 | Wertz & Larson SMAD 3rd ed. 1999 Ch 11 | CORRECTED | publisher, §11.1, Open Library URL |
| 10 | 6 | ECSS-E-ST-60-10C (2008) | OK | APE/MPE/RPE definitions checked |
| 10 | 7 | ECSS-E-ST-60-20C Rev.2 (2019) | OK | |
| 10 | 8 | Pong et al., "ASTERIA: Achieving 10-arcsecond…" | REPLACED | real title/URL (Pong, SSC 2018) |
| 10 | 9 | BCT XACT/RW datasheets 2023 | CORRECTED | BCT now MDA Space; URL |
| 10 | 10 | CubeSpace ADCS catalogue 2023 | CORRECTED | products page |

Added: Ch 6 refs 8–9 (Planet docs; Devaraj 2017); Ch 7 refs 11–13 (ISED SMSE-009-26; Planet docs; USGS OFR); Ch 8 ref 8 (BCT/MDA RW data); Ch 9 refs 12–17 (ECSS-E-ST-10-03C Rev.1; GSFC-STD-7000B; eoPortal ASTERIA; Planet docs; Devaraj 2017; Advanced Space); Ch 10 refs 11–13 (eoPortal ASTERIA; Gurrisi et al. 2010 ISS CMG; NASA CAPSTONE blog). URL check after edits: all resolve, or (DOIs, WorldCat, O'Reilly, MDA) block automated clients but were confirmed through Crossref or WebFetch.

## C. Plagiarism check (Task B) — method and result
- Automated: 6- and 8-word overlap of all chapter prose (outside SVG) against ~90 downloaded texts: NASA SEH Rev 2 (full), ECSS-E-ST-10C Rev.1 (full), NASA SoA GNC 2021 PDF plus the current SoA Power/Thermal/GNC/Structures chapters, ~70 Wikipedia articles (star tracker, sun sensor, magnetorquer, reaction wheel, CMG, MLI, heat pipe, solar cell, multi-junction cell, Li-ion, MPPT, SSO, orbital elements, Hohmann, SAA, Van Allen, orbital decay, beta angle, N2 chart, functional decomposition, CubeSat…), Hawaii EPET302 OER chapters, Stanford SSI wiki. Result: only stock phrases ("right ascension of the ascending node", "from the valence band to the conduction band", "proportional to the cosine of"); no copied sentences.
- Manual: 24 exact-phrase web searches of distinctive sentences (at least 4 per chapter, covering every major section: e.g. "Functional decomposition answers one question", "requirements not explicitly stated by stakeholders…", "The orbit is the single most impactful early design decision", "trapped protons from the inner Van Allen belt dip to lower altitudes", "Engineering budgets are the quantitative backbone…", "The EPS is the utility company…", "MLI blankets are the most common thermal insulation…", "passive two-phase heat-transfer devices…", "A star tracker is the most accurate attitude sensor available", "Sun sensors are the only sensor guaranteed…", "CMGs are torque machines…", "Disturbance torques cause angular momentum to accumulate…"). No source reproduces them.
- No reproduced tables found, so no "adapted from" notes were needed. The only quotation (SEH §6.3, finding 15) is short, in quotation marks and attributed.
- Limits: SMAD3/New SMAD, Gilmore, Patel and Markley & Crassidis are not freely available and could not be text-matched; the web-search budget for this session ran out near the end, so a few product names (finding 30) and the open questions below were not checked further.

## D. Changes other agents' chapters need (not edited, listed for the lead)
- New SMAD chapter numbers are SMAD3 numbers elsewhere too: ch04 l.438 ("SMAD4, Chapter 11" → §21.2), ch11 ("Ch. 13" → Ch 16/§21.1), ch16 and ch13 ("Chapter 20 (Cost)", "Table 20-8/20-12", "§20.3" → New SMAD cost is **Ch 11**), ch21 (Ch 9→10 orbit selection, Ch 11→§21.2 power, Ch 10/12/20). The New SMAD URLs space.com/smad (404) and microcosminc.com (525) are dead in ch01, ch04, ch05, ch11, ch12.
- "1.33 kg (CDS Rev 14)" in ch01 l.394/399, ch05 l.247, ch14 l.335: Rev 14/14.1 gives 2.00 kg for 1U (ch12 l.614 has it right).
- IADC-02-01 Rev 3 (ch03 ref 6) → Rev 4 (2025). ISED now has a 5-year rule (SMSE-009-26, 2026): check ch02/ch03 statements on Canadian debris rules.
- Figure `fig_thermal_schematic.py` l.105 and `i18n_fr_strings.py` l.949/951: "S = 1414 W/m² (perihelion)" → 1408 W/m².
- ECSS-E-ST-10-24C Rev.1 (2024) and ECSS-E-ST-20C Rev.2 (2022) supersede the issues cited in other chapters.

## E. Author questions
1. **Battery cycle-life data (Ch 9 §9.3.1 chemistry table, §9.3.2 DoD table, Fig 9.4):** these values (e.g. LCO 18650 ~10 000 cycles at 30 % DoD, LFP ~50 000) have no verifiable source now that the JPL reference has been removed. Please supply a dataset or datasheet (or accept the "indicative" label). The worked example depends on them (≈ 20 000 cycles at 25 % DoD).
2. **TID table (Ch 7 §7.6.1):** 2–5 krad/yr behind 2 mm Al at ISS altitude looks high compared with the doses usually quoted for low-inclination LEO. Please confirm against a SPENVIS/SHIELDOSE run or cite a source (it is attributed to ECSS-E-ST-10-04C/SMAD, which give models, not this table).
3. **SuperDove EPS table (Ch 9 §9.6.1):** keep it as a labelled illustrative estimate, or drop the table?
4. **Margin taper (Table 8.3):** the B/C/D system margins (15/10/5 %) are now labelled a book convention. If you have a source (e.g. a project SEP or AIAA S-120A), it can be cited instead.
5. Not checked (no search budget left): Anik F2 still in service; Pléiades Neo using CMGs; the sun-sensor product names in Ch 10 (NCSS-SA05, NFSS-411, nanoSSOC-A60/D60, TNO mDSS); Patel 2nd edition (if it exists, cite it).
6. Blue Canyon Technologies now redirects to MDA Space (the MDA site says the acquisition is complete). Given the book's Canadian context, do you want to mention this?
