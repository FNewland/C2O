# REF-3 — Reference and provenance review, Chapters 11–15

Reviewer: REF-3. Date: 2026-11-27. Scope: `chapters/11_communications.md`, `12_structures_propulsion_obdh.md`, `13_equipment_and_bom.md`, `14_verification_validation.md`, `15_risk_interfaces_fmeca.md` and their `fr/chapters/` mirrors. All EN edits are mirrored in FR (heading and line counts still match: 29/36/31/26/24 headings). No `<svg>` blocks, image lines or figure captions were touched.

Reference lists are now in the house format `N. Author/Org, *Title* (doc no.), Publisher, Year. [URL](URL)`. Generic publisher home-page URLs that did not lead to the item (wiley.com, pearson.com, mhprofessional.com, ecss.nl root) were removed or replaced with a page for the item itself.

## 1. Findings (content and attribution)

| # | Location | Problem | Evidence / source | Action |
|---|----------|---------|-------------------|--------|
| 1 | Ch 11–13 recommended background, *[Source]* lines and references (SMAD) | The chapter numbers cited for "The New SMAD (2011)" are the numbers of **SMAD 3rd ed. (1999)**: Ch. 13 Communications, 11.3, 17 Propulsion, 20 Cost. In SMAD4, Ch. 16 is Communications payloads, §21.1 TT&C, Ch. 18 Propulsion, Ch. 20 On-board processing, §22.1 Structures, Ch. 11 Cost estimating | SMAD4 table of contents (dandelon.com TOC PDF); SMAD3 front matter (cloudfront SMAD_Fronts.pdf) | FIXED in all 5 chapters (EN+FR) |
| 2 | Ch 13 §13.2.2 | `f_risk = 10^{-(TRL-1)/3}` attributed to "SMAD4 Table 20-12". No such TRL table: SMAD4 Ch. 20 is on-board processing. The formula appears to be invented | SMAD4 TOC | FIXED: relabelled as the book's own illustrative heuristic, attribution removed |
| 3 | Ch 13 §13.6 "Think about it" | TRL 5 and 4 were said to carry "10 and 20 times" the TRL 9 risk factor. By the §13.2.2 formula the ratios are 21.5 and 46 | arithmetic | FIXED: now "roughly 20 and 45 times" |
| 4 | Ch 13 §13.2.3 MarCO | Invented details: TRL 6 and 5 "at selection", a reflectarray that was "last to reach TRL 6 for CDR", a "4-month delay", and "COTS reaction wheels". The cited SSC 2018 Klesh paper has been **withdrawn**; the SSC19 paper's title and number were wrong | digitalcommons.usu.edu/smallsat/2018/all2018/240 (withdrawn); SSC19-III-04 (core.ac.uk/download/224734886.pdf: no TRL or delay content; BCT XACT ADCS); JPL InSight press kit | FIXED: rewritten from verifiable facts (Iris, reflectarray, XACT, VACCO R-236fa; relayed InSight landing data); lesson kept |
| 5 | Ch 13 §13.4.5 BRITE | UniBRITE and BRITE-Austria are the **Austrian** satellites, not "the Canadian BRITE satellites"; the Canadian ones are BRITE-Toronto and BRITE-Montréal. The export-control specifics (TAAs, "~6 person-months") are not in any source found. The cited "Sarda et al., SSC 2014" paper could not be found | Weiss et al., PASP 126, 573 (2014), arXiv:1406.3778 (no export-control content) | FIXED: retitled "Illustrative example"; correct ownership; the generic requirements are framed as hypothetical; ref replaced |
| 6 | Ch 12 §12.4 Iridium NEXT | "Real mission example" trade table (Thales vs **Raytheon**, weights, outcome) is unsupported, and the weighted total for A was mis-added (true value 4.00, given as 3.95) | no source; arithmetic | FIXED: recast as a hypothetical example; totals corrected to 4.00 / 4.03 |
| 7 | Ch 15 §15.4.7 Hitomi | The sequence and root cause were wrong. It did not start from a star-tracker parameter, it was not a "unit conversion", and the thruster parameters were not mentioned | JAXA, *Hitomi Experience Report*, 24 May 2016 (global.jaxa.jp/projects/sat/astro_h/files/topics_20160524.pdf) | FIXED: STT reacquisition → IRU bias → phantom rotation → wheels → safe-mode thrusters with a sign-error parameter upload → break-up. Root cause per JAXA |
| 8 | Ch 15 §15.4.3 | The text said ECSS-Q-ST-30-02C uses "the severity categories above" and ranks failure modes "in the same order" as an RPN. In ECSS, loss of mission is Critical (2), Catastrophic is safety-anchored, and CN = SN × PN (1–16) with no RPN | ECSS-Q-ST-30-02C Tables 4-1, 5-1 to 5-3 | FIXED: sentence rewritten |
| 9 | Ch 12 §12.1.6 FoS table; Ch 14 §14.2.1 | 1.25 / 1.5 (and the composite and bonded values) were attributed to ECSS-E-ST-32-10C. ECSS Rev. 2 Table 4-3 for satellite metallic structure gives FOSY 1.1 / FOSU 1.25 with K_Q = 1.25, or 1.25 / 2.0 by analysis only | ECSS-E-ST-32-10C Rev. 2 Corr. 1 PDF | FIXED: numbers kept as "factors used in this book", with the ECSS values stated. Consistent with Ch 3 l.219, which already says this |
| 10 | Ch 14 l.3, l.100, l.167; ref 7 | **MIL-STD-1540E does not exist.** 1540D (1999) was cancelled in 2016; the successor is SMC-S-016 (2014). "§6.2.4" could not be verified | everyspec 1540 revision list; NTRL ADA619375 | REPLACED by SMC-S-016; the proto-flight citation now points to ECSS-E-ST-10-03C Rev. 1 Table 5-6 and GEVS Table 2.2-2 |
| 11 | Ch 14 §14.3.3 | "GEVS Table 2.4-1 sets proto-flight +3 dB, 1 min/axis". It is **Table 2.2-2**. The 2.4-4 workmanship profile was verified | GSFC-STD-7000B PDF | FIXED |
| 12 | Ch 14 §14.1 table | ECSS-E-ST-10-06C was listed as the "validation standard". ECSS-E-ST-10-02C §1 states that validation is achieved through verification and is not a separate process | ECSS-E-ST-10-02C Rev. 1, Scope | FIXED |
| 13 | Ch 14 l.152, SYS-005, US-COM-002, Problem 2(b) | "Deploy the antenna within 30 min of separation" conflicts with **CDS 2.4.4** (deployables shall wait ≥ 30 min). The book's requirements claim CDS conformance | CDS Rev. 14.1 §2.4.4 | FIXED: "no earlier than 30 min and within 60 min" (PROPOSED wording: author to confirm the upper bound) |
| 14 | Ch 12 Table §12.1.3, §12.6 table and note; Ch 13 §13.5.3 | Several statements attributed to the CDS were wrong: switches "on each accessible face (+X, −X)", CG "within 2 cm" for 3U (Z limit is ±7 cm), "no protrusions" (6.5 mm allowed), "8.5 × 8.5 mm contact area" (width ≥ 8.5 mm; ends ≥ 6.5 × 6.5 mm), RBF "removed at the launch pad", "2.0 kg ISIPOD limit" (CDS Table 1 gives a typical maximum, not a deployer limit), 3U length ±0.5 mm (it is ±0.3) | CDS Rev. 14.1 §2.1.7, 2.2.3–2.2.13, 2.3.2, 2.3.5, Tables 1–2, change log | FIXED |
| 15 | Ch 12 §12.2.3 warm gas | Busek BGT-X5 and NanoAvionics EPSS were listed as **butane** resistojets. Both are green monopropellant systems (ASCENT, 0.5 N, 220–225 s; ADN blend, 213 s) | busek.com/bgtx5; n-avionics.com EPSS; NASA SoA 2026 Table 4 | FIXED: moved to the monoprop list; real resistojets substituted (SSTL butane, Aurora ARM-A, Pale Blue) |
| 16 | Ch 12 FEEP missions | NovaSAR-1 does not carry an Enpulsion NANO; it has a xenon resistojet system. LISA Pathfinder did "drag-free control", not formation flying | eoPortal NovaSAR-1; NASA SoA 2022 (IFM Nano first flew on Planet Flock 3P, Jan 2018, then ICEYE-X2) | FIXED |
| 17 | Ch 12 Hall list | "Enpulsion MICRO (Hall thruster, iodine)" is wrong: it is an indium FEEP. "Busek BIT-3 (iodine Hall thruster)" is wrong: it is an RF gridded ion thruster. PPS-1350 is Safran, not Aerojet. BHT-200 has no GEO heritage | Enpulsion MICRO datasheet; busek.com RF ion; NASA SoA 2026 §4 (SMART-1, TacSat-2; BIT-3 on Lunar IceCube and LunaH-Map, not usable); Rafalskyi et al., Nature 2021 | FIXED |
| 18 | Ch 12 product specs | Wrong vendor numbers: ExoMG-nano 40 mN (actually ~1.5–2 mN, ≤ 50 W); NANO R3 Isp 1000–5000 s and 0.9 kg (actually ~2500 s at 350 µN, < 1.28 kg dry, 30–50 W); TILE 0.1 mN / 1500 s (TILE 3: 0.45 mN / 1650 s); MPS-130 "1 N, 235 s, 3 kg" (four 0.25–1 N thrusters, 1.7–2.8 kg); MiPS "4 thrusters, 0.3 kg"; ArgoMoon "Xe cold gas" (actually hybrid LMP-103S + R134a) | vendor datasheets; NASA SoA 2022/2026 tables | FIXED |
| 19 | Ch 12 §12.5.2 equipment list | Misnamed or misdescribed products. GomSpace **A3200 is an AVR32 MCU board** (FreeRTOS, 128 MB NOR, 24 g), not "Cortex-A, Linux, 4 GB NAND". **RW210 is AAC Clyde Space** (≤ 6 mN m s, 0.1 mN m), not Blue Canyon. **CubeMAG** is not a CubeSpace magnetorquer (their rods are the CR series). NFSS-411 is a 35 g digital fine sensor; the 5 g / analogue figures match NCSS-SA05. NST is 6″ cross-boresight (1σ) at 5 Hz | GomSpace A3200 datasheet; AAC RW210 datasheet; cubesatshop CubeSpace; NewSpace sun-sensor sheet; BCT NST sheet | FIXED: rows relabelled (generic where no matching product exists); **numbers left unchanged** (see Q3) |
| 20 | Ch 12 §12.1.4 | "Original PC/104 pinout carries I²C/SPI/UART": the original PC/104 carries the ISA bus. The 2 × 52-pin I²C/SPI pinout is the CubeSat Kit bus | general PC/104 / CubeSat Kit spec | FIXED |
| 21 | Ch 12 l.59 | The materials table was sourced to "MMPDS", but its values are ASM typical values; MMPDS design allowables are lower | MatWeb/ASM values match the table | FIXED (source note) |
| 22 | Ch 13 §13.1.4 | "Bradford SSOC-D60": the SSOC-D60 is made by Solar MEMS, and its accuracy is 0.3° (3σ), so it does not meet the example's 0.1° | Solar MEMS SSOC-D60 spec sheet | FIXED: "COTS fine sun sensor (representative)" |
| 23 | Ch 13 §13.3.2 | P31u example fields: part number "P31U-9-30" unverifiable, 94 g (datasheet 100 g), 0.5/0.2 W (datasheet 160 mW) | GomSpace P31u datasheet | FIXED |
| 24 | Ch 13 §13.4.1 | EAR was attributed to the "Export Administration Act"; the statutory basis is now the Export Control Reform Act of 2018 | — | FIXED |
| 25 | Ch 11 §11.2 | "Margin ≥ 3 dB per ECSS-E-ST-50-05C" was vague. §8.3.2i recommends > 3 dB on design values and > 0 dB on worst-case RSS and mean − 3σ | ECSS-E-ST-50-05C Rev. 2 PDF §8.3.2 | FIXED |
| 26 | Ch 11 §11.5 source | "ISED RSS-SAT" does not exist; space-station licensing is CPC-2-6-02 | ISED node/164 | FIXED; added as ref 13 |
| 27 | Ch 11 §11.3 | Starlink phased arrays were given as "Ka-band"; the user beams are Ku-band | — | FIXED |
| 28 | Ch 11 §11.7.1 source | "KSAT Lite pricing 2024; AWS pricing; SSC" — no public per-pass price lists exist. AWS publishes only the pricing structure | aws.amazon.com/ground-station/pricing | FIXED: values marked indicative; AWS page added as ref 14 |
| 29 | Ch 11 §11.6.3 | "Most COTS S-band transmitters support DVB-S2 or CCSDS LDPC natively" could not be verified | — | FIXED (softened to "many… confirm on datasheet") |
| 30 | Ch 12 l.307 in-text source | "Masse et al., GPIM…, AIAA 2019" and "Anflo et al., Flight Demonstration of LMP-103S" have the wrong title, year and authors | NTRS 20140012587 (Spores et al., JPC 2014); AIAA 2011-5832 (cited in NASA SoA) | FIXED |
| 31 | Ch 12 l.368 | "Icarus drag sail, 0.1 kg": the mass could not be verified | — | FIXED (mass removed) |

## 2. Reference check (one row per reference as it was before the review)

| Ch | # | Reference (before) | Status | Note |
|----|---|-------------------|--------|------|
| 11 | 1 | Wertz et al., New SMAD, Ch. 13, space.com/smad | CORRECTED | SMAD4 chapters (16, §21.1); dead URL replaced by WorldCat |
| 11 | 2 | ECSS-E-ST-50-05C Rev. 2, 2011 | CORRECTED | URL pointed to the 2008 issue |
| 11 | 3 | CCSDS 131.0-B-4, "2023" | REPLACED | B-4 was 2022 and its URL now 404s; current is **131.0-B-5 (Sept 2023)** |
| 11 | 4 | ITU RR 2020 | CORRECTED | **2024 edition** (published 28 Aug 2024); direct URL |
| 11 | 5 | Maral & Bousquet 6th ed. 2020 | CORRECTED | co-author Z. Sun; full title; URL |
| 11 | 6 | Roddy 4th ed. 2006 | CORRECTED | generic URL removed |
| 11 | 7 | Haykin 5th ed. 2009 | CORRECTED | co-author M. Moher; generic URL removed |
| 11 | 8 | Sklar 2nd ed. 2001 | OK | generic URL removed |
| 11 | 9 | IARU coordination "2023" | CORRECTED | web page; "accessed" date |
| 11 | 10 | Balanis 4th ed. 2016 | OK | — |
| 11 | 11 | ETSI EN 302 307, 2014 | CORRECTED | Part 1, full title, V1.4.1, direct PDF |
| 11 | 12 | Pratt, Bostian & Allnutt 3rd ed. 2019 | CORRECTED | 3rd ed. is by **Pratt & Allnutt** (Wiley, 2020) |
| 11 | — | (new) ISED CPC-2-6-02 | ADDED | replaces the non-existent "RSS-SAT" |
| 11 | — | (new) AWS Ground Station pricing | ADDED | — |
| 12 | 1 | CDS Rev 14.1 | CORRECTED | title; direct PDF |
| 12 | 2 | New SMAD Ch. 11.3, 17 | CORRECTED | SMAD4 Ch. 18, 20, §22.1 |
| 12 | 3 | ECSS-E-ST-32C Rev. 1, 2008 | OK | — |
| 12 | 4 | ECSS-E-ST-32-10C Rev. 2, 2019 | CORRECTED | Corr. 1; specific URL |
| 12 | 5 | ECSS-E-ST-35C, 2008 | CORRECTED | current is **Rev. 1 (6 Mar 2009)** |
| 12 | 6 | ECSS-E-ST-10-03C, 2012 | CORRECTED | superseded by **Rev. 1 (31 May 2022)**; table numbers re-checked |
| 12 | 7 | Sarafin, "Springer" 1995 | CORRECTED | Microcosm Press / Kluwer |
| 12 | 8 | Sutton & Biblarz 9th ed. 2017 | OK | URL removed |
| 12 | 9 | Goebel & Katz 2008 | OK | — |
| 12 | 10 | Masse et al., AIAA P&E Forum 2019 | CORRECTED | actually **SSC 2015** (Masse, Spores, Allen, Kimbrel, McLean) |
| 12 | 11 | Anflo & Crowe, AIAA JPC 2011 | CORRECTED | AIAA 2011-5832 added |
| 12 | 12 | Enpulsion NANO R3 datasheet 2023 | CORRECTED | URL 403; current datasheet |
| 12 | 13 | VACCO MiPS datasheet 2023 | CORRECTED | product page URL |
| 12 | 14 | GEVS GSFC-STD-7000B 2021 | CORRECTED | URL added |
| 12 | 15 | Gaisler / ST / Xilinx datasheets | CORRECTED | Frontgrade Gaisler; AMD Xilinx |
| 12 | — | (new) NASA SoA Small Spacecraft Technology 2026, Ch. 4 | ADDED | source for the corrected propulsion products |
| 12 | — | (new) Rafalskyi et al., Nature 599, 2021 | ADDED | iodine in-orbit first |
| 12 | — | (new) Spores et al., GPIM, JPC 2014 | ADDED | replaces the mis-cited in-text source |
| 12 | — | (new) SpaceX Falcon User's Guide 2025 | ADDED | in-text launcher guide |
| 13 | 1 | NASA TRL, NPR 7123.1D App. E | CORRECTED | NPR URL; Appendix E verified |
| 13 | 2 | ECSS-E-HB-11A 2017 | CORRECTED | URL |
| 13 | 3 | ECSS-Q-ST-20C Rev. 2, "2023" | CORRECTED | **1 Feb 2018**; the old URL 404s |
| 13 | 4 | ECSS-M-ST-10C Rev. 1 2009 | CORRECTED | URL |
| 13 | 5 | NASA SEH §6.8 | OK | — |
| 13 | 6 | DDTC (ITAR) | OK | title added |
| 13 | 7 | BIS (EAR) | CORRECTED | URL moved to bis.gov |
| 13 | 8 | Controlled Goods Program | CORRECTED | URL |
| 13 | 9 | CDS Rev 14.1 | OK | — |
| 13 | 10 | New SMAD Ch. 14, 20 | CORRECTED | Ch. 20 is on-board processing; cost is Ch. 11 |
| 13 | 11 | Klesh, "MarCO — Lessons Learned", SSC19-WKII-07 | CORRECTED | **"MarCO: Flight Review and Lessons Learned", SSC19-III-04** (Klesh, Baker, Krajewski) |
| 13 | — | in-text Klesh SSC 2018 "Early Operations" | REMOVED | paper withdrawn |
| 13 | 12 | Sarda et al., BRITE, SSC 2014 | REPLACED | not found; Weiss et al., PASP 126, 573 (2014) |
| 13 | — | in-text "SMAD4 Table 20-12" | REMOVED | non-existent |
| 13 | — | (new) JPL InSight press kit, MarCO | ADDED | — |
| 14 | 1 | ECSS-E-ST-10-02C Rev. 1 2018 | OK | URL; §5.2.2.1 methods verified |
| 14 | 2 | ECSS-E-ST-10-03C 2012 | CORRECTED | Rev. 1 2022 |
| 14 | 3 | ECSS-E-ST-10-06C 2009 | OK | its use as the "validation standard" corrected (F12) |
| 14 | 4 | ECSS-E-ST-32-10C Rev. 2 | CORRECTED | Corr. 1 |
| 14 | 5 | ECSS-E-ST-20-07C Rev. 2 2022 | OK | URL (3 Jan 2022) |
| 14 | 6 | NASA SEH §5.3–5.4 | OK | — |
| 14 | 7 | MIL-STD-1540E | REPLACED | does not exist; SMC-S-016 (2014) |
| 14 | 8 | MIL-STD-461G | CORRECTED | year 2015; URL (DLA ASSIST page rejects automated checks) |
| 14 | 9 | GEVS 2021 | CORRECTED | URL; table number in text |
| 14 | 10 | CDS Rev 14.1 | OK | — |
| 14 | 11 | SpaceX Rideshare guide "2024" | CORRECTED | **Version 11, Aug 2026**; direct PDF |
| 15 | 1 | ECSS-M-ST-80C 2008 | CORRECTED | URL 404 |
| 15 | 2 | ECSS-Q-ST-30-02C 2009 | CORRECTED | URL 404 |
| 15 | 3 | ECSS-Q-ST-30C Rev. 1 2017 | CORRECTED | URL pointed to the 2009 issue |
| 15 | 4 | ECSS-E-ST-10-24C 2015 | CORRECTED | **Rev. 1 (15 Nov 2024)** |
| 15 | 5 | NASA SEH §6.4 | OK | — |
| 15 | 6 | NPR 8000.4B 2017 | CORRECTED | superseded by **NPR 8000.4C (19 Apr 2022)**; intro line also updated |
| 15 | 7 | JAXA Hitomi report | CORRECTED | exact title; URL 404 replaced with the report PDF |
| 15 | 8 | MIL-HDBK-338B 1998 | OK | — |
| 15 | 9 | O'Connor & Kleyner 5th ed. 2012 | OK | — |

URL status after the edits: 46 unique link targets. 41 return 200 to curl. Five block automated clients or time out (WorldCat, JPL, NTRL, PSPC, ADS); all five were confirmed by fetching the page.

## 3. Plagiarism check (Task B)

Method. I read all five chapters in full. I built an 8-gram and 6-gram overlap index of every prose line (excluding SVG) against:
- 87 Wikipedia articles on the chapters' topics (plain-text API);
- NASA SE Handbook SP-2016-6105 Rev 2;
- NASA SoA Small Spacecraft Technology 2026 (NASA/TP−20260003140) and the 2022 propulsion chapter;
- GSFC-STD-7000B;
- CDS Rev 14.1;
- ECSS-E-ST-10-02C Rev. 1, ECSS-E-ST-50-05C Rev. 2 and ECSS-E-ST-50C Rev. 1;
- NPR 7123.1D;
- 12 vendor and tutorial pages (electronics-notes, Busek, Enpulsion, ESA, NASA TRL page, and others).

I also ran quoted-phrase web searches on distinctive sentences (link-budget, EIRP, G/T, parabolic-reflector and other definitions).

Result. No prose run of 9 or more words matches any of these sources. The only 6–10-word matches are titles inside reference entries and a standard's list of method names. The phrase searches returned only generic topic pages (Wikipedia, vendor blogs), and those pages are in the overlap corpus with no hits. **No passage needed rewriting.** No reproduced tables were found, so no "adapted from" labels were needed.

Limitations. The shared web-search budget ran out after about 10 phrase searches, so the 4–6 searches per section the brief asks for were not all run; the offline n-gram comparison stands in for the rest. Paywalled texts could not be checked: SMAD3/4, Sutton & Biblarz, Sarafin, Maral, Pratt, Sklar, Haykin and the MMPDS/ASM handbooks.

## 4. Questions for the author

1. **SMAD numbering elsewhere.** The book cites SMAD4 using SMAD3 chapter numbers. Ch 16 ref 2 ("Chapter 20 (Cost)") and other chapters should be checked by their reviewers. In SMAD4, Cost is Ch. 11 and Ch. 20 is On-board processing.
2. **Factors of safety.** 1.25 / 1.5 (metallic), 1.5 / 2.0 (composite, bonded) are now labelled as the book's conservative values, alongside ECSS's 1.1 / 1.25 × K_Q 1.25 and 1.25 / 2.0 analysis-only. Is that the intended position? Ch 3 l.219 already says so.
3. **Equipment-list numbers vs named products** (labels fixed, numbers not changed, because they flow into Ch 8–10, 13 and 16):
   - BP4 is 43 Wh / 258–270 g, not 38 Wh / 0.20 kg.
   - P31u draws 0.16 W, not 0.5 W.
   - CubeSpace CR0002 is about 16.5 g, not 30 g.
   - A real Linux OBC (e.g. NanoMind Z7000) draws about 2.3 W, not 1.0 W.
   - The AX100 draws about 2.6 W DC in TX, not 0.5 W. The **UniSat-1 peak power budget (§12.6, 1.3 W) is therefore underestimated**.
   - NANO R3 dry mass is 1.28 kg, against the 0.9 kg generic FEEP mass in the §12.2.5 table.

   Re-baseline these, or keep them as generic?
4. **Prices and fees** could not be verified and look low: licensing $30–45K / $50–80K / $100K+; ground-station $/pass; "NanoRacks 1U deployment fee 15 kEUR" (Ch 13 §13.6). Confirm, or mark them more clearly as illustrative.
5. **Deployment timing.** Requirements were changed to "no earlier than 30 min, within 60 min" to respect CDS 2.4.4. Confirm the 60-min upper bound.
6. **TRL heuristic** (§13.2.2). Keep it as an illustrative formula, or delete it?
7. **TVAC profile** (§14.3.4). The 1–3 °C/min ramp, the 2 °C/min example and the ≥ 1 h dwell are faster and shorter than GEVS Table 2.6-1 (suggested ≤ 1 °C/min; 24 h plateaus at system level). Keep, or add a note?
8. For other agents and the lead:
   - The Figure 12.1 caption says "CG limit 2 cm". For a 3U, the CDS Z limit is ±7 cm (figure agent).
   - Ch 10 l.103 lists the NFSS-411 at 5–30 g; it is 35 g.
   - Ch 10 should cross-check its NST accuracy (datasheet: 6″ / 15″, 1σ).
9. §13.5.3 "Component stack height ≤ 83 mm internal width per U" is unclear and is not a CDS requirement. Please reword it or delete it.
10. The export-control claims in §13.4.3 were not re-verified against the current USML/CCL (e.g. that star trackers "< 1 arcsec" are ITAR, and the 9A515 scope).
