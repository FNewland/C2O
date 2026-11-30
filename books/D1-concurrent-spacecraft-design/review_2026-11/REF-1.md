# REF-1: reference and plagiarism review, Chapters 0–5 (EN + FR)

Reviewer: REF-1 · 27 Nov 2026 · Files: `chapters/00…05_*.md`. Every change is mirrored in `fr/chapters/00…05_*.md`. EN and FR heading counts and reference counts match, and all table rows have the right number of cells. No `<svg>` blocks, image lines or `build_oer.py` were touched.

**Method.**
- **References.** I checked every reference and every in-text citation against the source itself: NODIS, the ecss.nl active and superseded lists and the standard PDFs, the CDS Rev 14.1 PDF, IADC-02-01 Rev. 4, A/74/20, the UNOOSA treaty status, the MCO MIB report, the ESA DISCOS statistics, laws-lois.justice.gc.ca, LEGISinfo, the CSA departmental plan and news releases, NASA SEH Rev 2 (full text) and Crossref. I re-checked every URL with curl after editing.
- **Plagiarism.** I ran an automated 6- and 8-word n-gram overlap test of all six chapters against a local corpus of about 90 source texts. The corpus held the full NASA SEH, ECSS-E-ST-10C, -10-02C, -10-06C, -32-10C, M-ST-10C, S-ST-00C and S-ST-00-02C, CDS 14.1, IADC, A/74/20, the RSSSA, the MCO MIB report, the Bandecchi CDF paper, NPR 7120.5F, NPR 7123.1D ch. 3, CubeSat 101, the ESA CDF, concurrent-engineering and dependability pages, the NASA SST-SOA comms chapter, the NASA spectrum guidance, ISED CPC-2-6-02, and about 45 Wikipedia articles (CSA, RSSSA, OST, CubeSat, space debris, AHP, V-model, SMART, ConOps, TRL, ITAR, Iridium, Planet, Gateway, …). I also ran 25 exact-phrase web searches on distinctive sentences.
- **Plagiarism result.** No passage of 7 or more words was shared with any source except titles, URLs and the CSA Act mandate, which is correctly quoted and attributed. The web searches returned no matching page. One limit: the shared web-search quota ran out near the end, so the last 4 planned phrase searches were not run.

## A. Findings

| # | Location | Issue | Evidence | Action |
|---|----------|-------|----------|--------|
| 1 | Ch1 §1.1.1 box | Boeing Phantom Works X-32 claim ("weeks to hours") has no source | no source found | FIXED: removed |
| 2 | Ch1 §1.1.1 box | Team X 1995 not sourced; "as little as one week" not confirmed | ntrs.nasa.gov/citations/20220003785 | FIXED: 1995 claim kept, cited [10]; "one week" removed |
| 3 | Ch1 §1.1.2 table | Team size 15–25, 3–4 h sessions, 3–6 weeks, "200+ studies (2018)", "1/5 time, 1/3 cost", "over 60 universities" were all unsupported or wrong | Bandecchi et al. EuSEC 2000 (swe.ssa.esa.int …cdf_paper.pdf): 20–25 specialists, ~5 weeks, 6–10 sessions, classical approach 6–9 months, no cost figure. ESA 2019 oral history: 4 h sessions twice a week, 4–8 weeks, 25–35 people, >250 studies, ~40 centres | FIXED: table rewritten with sourced values; cost ratio removed |
| 4 | Ch1 ref 6 | "Bandecchi, ESA Bulletin 107, 2001" (URL 404) does not exist in that form | the paper is in Proc. EuSEC 2000 | REPLACED |
| 5 | Ch1 §1.2.1, Fig 1.1 caption, §1.2.7 source; Ch5 §5.1 source | "NASA SEH §2.3 / Figure 2.3-1" V-model and "ECSS-E-ST-10C Fig 5-1" do not exist (SEH Rev 2 has no Vee figure; Fig 2.3-x does not exist) | SEH Rev 2 table of figures; NPR 7123.1D §3.1.6 and Fig 3-4 do show the engine as a Vee | FIXED: citations moved to NPR 7123.1D §3.1.6 / Fig 3-4 and SEH §2.1 |
| 6 | Ch1 Table §1.3.4 | Invented "NPR 7123.1D Section 3.10–3.16"; CM given as "NPR 7120.5F Ch 4"; NPR 8000.4B is cancelled | NODIS: processes are §3.2.2–3.2.18; 8000.4B cancelled, 8000.4C effective 19 Apr 2022 | FIXED: column now gives NPR 7123.1D §3.2.11–3.2.18 and SEH §6.1–6.8; ref 11 added |
| 7 | Ch1 JWST box | ">10,000 requirements" and "applied at five levels simultaneously" not verifiable | no source | FIXED: relabelled "Illustration"; count removed |
| 8 | Ch1 §1.4.2 KDP | JCL claim correct, but no section given | NPR 7120.5F §2.4.3.2 | FIXED: section added |
| 9 | Ch1 §1.4.3 | ECSS phasing cited as "§5.3"; "ECSS splits into B1 (system) and B2 (detailed)" is wrong | ECSS-M-ST-10C Rev.1 §4.4; B1/B2 appear only as contractual sub-phases (§4.4.2) | FIXED |
| 10 | Ch1 RADARSAT-2 box | "6-year development, CDR 400 items, 50 reviewers, 3 weeks" not verifiable | no source | FIXED: invented figures removed; launch date, 7-year design life and >15 years of operation kept |
| 11 | Ch1 §1.7, Ch5 MR-002, Ch4 §4.9 table | "1U 1.33 kg (CDS Rev 14)" is wrong: 1.33/2.66/4.0 kg are the Rev 13 limits; Rev 14 gives 2.00/4.00/6.00 kg | CDS Rev 14.1 Table 1 and change log | FIXED: attribution changed to "common deployer limit; CDS Rev 14 allows 2.00 kg" (matches Ch12 note). **The 1.33 kg design value is unchanged** |
| 12 | Ch1 §1.2.6 source | "Planet Imagery Product Specifications 2023" does not support the illustrative requirements | docs.planet.com; USGS OFR 2021-1030-F | FIXED: marked as illustrative; refs 9 and 12 updated or added |
| 13 | Ch1/Ch4 refs | NPR 7123.1D dated 2020; ECSS-M-ST-10C Rev.1 given the wrong title "Space Project Management" (URL 404) | NODIS: effective 5 Jul 2023. ecss.nl: "Project planning and implementation" | CORRECTED |
| 14 | Ch1 Problem 3 | Problem relied on the removed "1/3 cost" claim | — | FIXED: now worded "if its cost is assumed to be…" |
| 15 | Ch2 §2.1.2 | Three priorities, "eHealth" and an unsourced CASTOR entry | CSA Departmental Plan 2026–27 | FIXED: aligned with the DP priorities; CASTOR marked "(proposed)" |
| 16 | Ch2 §2.1.3 | "$2.05B over 24 years" was attributed to the strategy itself; the five numbered priorities were not the strategy's | PM release 28 Feb 2019 ($2.05B/24 yr; LEAP $150M/5 yr); CSA release Mar 2019 (commitments) | FIXED: rewritten from the sources; refs 14–15 added |
| 17 | Ch2 §2.2.1 table | Revenue-share column has no source | — | FIXED: labelled "indicative teaching estimates" (see Q4) |
| 18 | Ch2 §2.2.2 table | "Only commercial GHG constellation", "top university lab globally", OLA credited to ABB/Honeywell | OLA was built by MDA | FIXED |
| 19 | Ch2 GHGSat box | "CSA-funded demonstrator", "12+ satellites", "canonical model" not verified | GHGSat-D launched 22 Jun 2016 (Wikipedia/eoPortal) | FIXED: unverified specifics removed |
| 20 | Ch2 §2.3 table | CSA ~$300M and ~670 staff are wrong; ESA staff ~2,300 and budget €7.5B are out of date | CSA DP 2026–27: $913.9M, 1,032.5 FTE. ESA: €7.68B (2025), ~3,000 staff | FIXED; refs 16–17 added |
| 21 | Ch2 §2.4.1 | "Copernicus (ESA) data access agreement" is inaccurate | Sentinel data are free and open to all; Canada has an ESA Cooperation Agreement | FIXED |
| 22 | Ch2 §2.4.2 | "Highest leverage ratio of any ISS partner" is invented | no source | FIXED: labelled an illustrative teaching device |
| 23 | Ch2 §2.5 table | Bill C-28 status out of date | LEGISinfo 45-1 C-28: introduced 21 Apr 2026; 2nd reading and committee referral 26 Nov 2026 | FIXED; ref 18 added |
| 24 | Ch2 §2.6.2 | RSSSA scope stated as "Canadian soil" only | RSSSA s.5 (licence required) and s.6 (Canadians abroad) | FIXED |
| 25 | Ch2 §2.6.3 | "Interoperability Arrangements" given as a licence category; not in the Act | RSSSA full text | FIXED: replaced with licence conditions on data distribution |
| 26 | Ch2 Haiti box | "Govt exercised priority access … within hours" not supported | MundoGEO 2 Feb 2010: imaged from 14 Jan 2010 via the International Charter | FIXED; ref 19 added |
| 27 | Ch2 Kepler box | "Store-and-forward IoT", "took over 2 years" not verified | Kepler Wikipedia (Ku-band on KIPP/CASE, built by AAC) | FIXED: unverified specifics removed |
| 28 | Ch2 §2.8 | DPSA wrongly cited as the source of EAR exemptions; "ITAR Technology Transfer Agreement" is not an ITAR instrument; MDA RADARSAT-2 18-month export story not verifiable | 22 CFR 126.5 (Canadian exemption); ITAR uses licences and TAAs | FIXED |
| 29 | Ch2 refs 1, 6, 7, 8 | CSA Act URL pointed to the CATSA Act (c-11.2); ITU RR Edition 2020 superseded; strategy URL 404; State of Sector report out of date | laws-lois C-23.2; ITU RR Edition of 2024; State of the Canadian Space Sector Report 2025 ($5B, >28,000 jobs) | CORRECTED |
| 30 | Ch3 MCO box | "$327.6M loss" and "directly led to Process 12 in NPR 7123.1D" are wrong (NPR 7123.1 dates from 2006) | MIB Phase I report (57 km vs 226 km; lbf·s vs N·s); JPL press kit: $235.9M for orbiter + lander, excluding launch | FIXED; refs 16–17 added |
| 31 | Ch3 §3.1.2 | "144 standards + 56 handbooks" and "ISO ~40" not supported | ecss.nl active list: ~142 ST/AS | FIXED |
| 32 | Ch3 §3.2.4 | "ECSS-S-ST-00C defines three tailoring levels" is mis-attributed | S-ST-00C Rev.2: 7-step process → EARM; S-ST-00-02C draft: A/M/D/N per requirement | FIXED; ref 24 added |
| 33 | Ch3 §3.2.4 equation | "Observed in ESA studies" is invented | no source | FIXED: relabelled as an author's illustrative heuristic |
| 34 | Ch3 §3.3.1 | "ECSS requires an RSD" is wrong | ECSS-E-ST-10-06C defines the TS | FIXED |
| 35 | Ch3 §3.3.2 / §3.4 | NASA "equivalents" wrong: thermal given as NASA-STD-5001B; NASA-STD-4003A called "EEE"; NASA-HDBK-4001 called "EEE parts"; NPR 7120.5F Ch 4 given for CM | standards.nasa.gov titles | FIXED (bonding, grounding, GEVS, NPR 7150.2) |
| 36 | Ch3 §3.3.3 table | FoS 1.25/1.5 attributed to ECSS-E-ST-32C; the actual ECSS satellite metallic values differ | ECSS-E-ST-32-10C Rev.2 Corr.1 Table 4-3: FOSY 1.1 / FOSU 1.25 (test-verified), 1.25 / 2.0 (analysis only); KQ 1.25 | FIXED: ECSS values given; a note says the book's examples use 1.25/1.5 (see Q1) |
| 37 | Ch3 §3.5.2 CDS table | Six rows wrong: mass waiver 2.66 kg; "separation springs prohibited"; RF silence "30 min" (actually 45 min; 30 min applies to deployables); "1 switch per deployable"; "no toxic propellants"; CG "within 2 cm" | CDS Rev 14.1 §§2.1.4, 2.2.3, 2.2.10–14, 2.3.2–2.3.8, 2.4.4–2.4.5 | FIXED; 16U flagged as outside CDS |
| 38 | Ch3 §3.5.4 | Vega-C rideshare listed as ASAP-S | Vega-C uses the SSMS dispenser | FIXED |
| 39 | Ch3 SuperDove box | "150+ satellites", "3U-plus custom deployer", "2+/week" not verified | USGS OFR 2021-1030-F: >360 Doves launched, ~5.8 kg, ~3 m GSD, 474–524 km | FIXED |
| 40 | Ch3 §3.6.1 | Debris numbers out of date (2023 values) | ESA DISCOS "by the numbers", 17 Nov 2026: ~47,420 tracked; 68,450 >10 cm; 1.5 M 1–10 cm; 230 M 1 mm–1 cm | FIXED; ref 18 added |
| 41 | Ch3 §3.6.2–3 | IADC Rev 3 superseded; NASA-STD-8719.14A superseded; FCC CFR cite inexact; "ESA/ADMIN/IPOL(2023)2 Clean Space" wrong; "IADC collision <10⁻⁴/yr" invented | IADC-02-01 Rev. 4 (Jan 2025: 25 yr, ≥90 % PMD, 10⁻⁴ casualty, collision "estimate and limit"); NASA-STD-8719.14C (2021); FCC 22-74, launched after 29 Sep 2024; ESA/ADMIN/IPOL(2023)1 + ESSB-ST-U-007 | FIXED |
| 42 | Ch3 OneWeb box | "Perigee <300 km, 3 months per satellite, collision-avoidance propellant" not verified | eoPortal: 648 sats, ~1,200 km, xenon EP, ~450 km injection | FIXED |
| 43 | Ch3 §3.7.1 | Treaty party counts out of date | A/AC.105/C.2/2025/CRP.9/Corr.1 (1 Jan 2025): 116/100/100/76/17 | FIXED; ref 19 added |
| 44 | Ch3 §3.7.2 | "CSA maintains the Canadian registry" not supported | UN ST/SG/SER.E filings are made via Canada's Permanent Mission in Vienna | FIXED: wording neutralised (see Q6) |
| 45 | Ch3 §3.7.3 | LTS guideline counts (7/4/4/6) wrong | A/74/20 Annex II: A=5, B=10, C=4, D=2 | FIXED |
| 46 | Ch3 refs 1, 2, 4, 5, 6, 7, 9, 13, 14 | Wrong title, superseded issue, or dead URL (detail in §B) | ecss.nl, iso.org/standard/83494, sdup.esoc.esa.int | CORRECTED |
| 47 | Ch4 §4.1.1 | Quotation "Clearly define the problem before solving it" (SEH §4.1.1) does not exist | SEH Rev 2 full-text search | FIXED: replaced with a verbatim short quote from SEH App. C ("WHAT is needed, NOT HOW … state the problem") |
| 48 | Ch4 §4.2.1 | Quoted stakeholder definition ("legitimate interest…", SEH §4.1.2) does not exist | SEH App. B glossary | FIXED: replaced with the real glossary definition |
| 49 | Ch4 §4.3.3 source; recommended background | SEH §4.1.4, §4.2.4, §6.7.3 and NPR 7123.1D §3.2.1/3.2.4/3.5.8 are wrong section numbers | SEH §4.1.1.2.5, §4.2.1.2.5, §6.7; NPR 7123.1D §3.2.2/3.2.5/3.2.18 | FIXED |
| 50 | Ch4 Iridium box | Invented trade study (12 criteria, ±30 %); "6 spares" wrong | Iridium release 11 Jan 2019: 75 launched, 66 operational + 9 in-orbit spares | FIXED: relabelled illustrative, real facts given; ref 7 added |
| 51 | Ch4 §4.7 box | Canadian Hydrographic Service SAR trade study ($100M saved, 8×11 criteria) appears fabricated | no source | FIXED: replaced with a clearly hypothetical example |
| 52 | Ch4 RCM box | "Over 20 stakeholder groups" not verified | — | FIXED: relabelled illustration; count removed |
| 53 | Ch4 §4.6.4 | "0.85 for Planet's SuperDove" not sourced | — | FIXED: made generic |
| 54 | Ch4 ref 6 | Saaty 1980 book paired with the DOI of the 1990 EJOR paper | Crossref | CORRECTED: cites the 1990 paper (DOI matches) and notes the 1980 book |
| 55 | Ch5 §5.2 sources | "SEH Appendix C, Table C-1" does not exist; ECSS-E-ST-10-06C clause numbers wrong | E-ST-10-06C §6.2 (requirement types), §8.2 (characteristics); SEH Fig 4.2-2 | FIXED |
| 56 | Ch5 recommended background | ECSS-E-ST-10C §5.5 is Verification, not requirements | E-ST-10C Rev.1 §5.2 is Requirement engineering | FIXED |
| 57 | Ch5 §5.3.1 item 6 | "No TBDs — every threshold must have a value" misstates SEH | SEH App. C: "use of TBD values should be minimized … best estimate" | FIXED |
| 58 | Ch0 | ECSS designations without revisions; NPR 7123.1D undated; Vallado 4th ed. now superseded | ecss.nl; Vallado 5th ed. 2022 | CORRECTED |

**Plagiarism (Task B):** no copied or closely paraphrased passages found, so no plagiarism rewrites were needed. The rewrites above were made for accuracy. The tables that follow a source are either cited ("after NPR 7123.1D") or are the book's own synthesis: Table 1.2 (NASA phases, cites NPR 7120.5F), the ECSS phase table (cites M-ST-10C §4.4) and the CDS table (cites [7]).

## B. Reference check

| Ch | # | Reference | Status | Note |
|----|---|-----------|--------|------|
| 0 | — | NASA SEH SP-2016-6105 Rev 2 | OK | URL 200 |
| 0 | — | NPR 7123.1D | CORRECTED | 2023 added; deep link |
| 0 | — | NASA CubeSat 101 | OK | URL 200; title verified |
| 0 | — | SMAD4 (Wertz, Everett, Puschell 2011) | OK | — |
| 0 | — | ECSS (E-ST-10C, M-ST-10C, E-ST-10-02C) | CORRECTED | Rev.1 designations; M-ST-10 title |
| 0 | — | Vallado 4th ed. | CORRECTED | date and publisher; 5th ed. (2022) noted |
| 1 | 1 | NASA SEH Rev 2 | OK | — |
| 1 | 2 | NPR 7123.1D | CORRECTED | 2020 → 2023 |
| 1 | 3 | NPR 7120.5F (2021) | OK | effective 3 Aug 2021 |
| 1 | 4 | ECSS-M-ST-10C Rev.1 | CORRECTED | title; URL (old one 404) |
| 1 | 5 | INCOSE SEH 4th ed. 2015 | OK | URL blocks bots (403) |
| 1 | 6 | Bandecchi et al. | REPLACED | EuSEC 2000 paper (real, URL 200) |
| 1 | 7 | ESA "20 years of CDF" | CORRECTED | 2019 oral history; correct URL |
| 1 | 8 | SMAD4 | OK | microcosminc.com returns 525 (site error) |
| 1 | 9 | Planet product specs 2023 | REPLACED | Planet PlanetScope docs |
| 1 | 10–12 | Murphy 2021 (Team-X); NPR 8000.4C; USGS SuperDove | NEW | — |
| 2 | 1 | CSA Act | CORRECTED | URL was the CATSA Act |
| 2 | 2–4 | RSSSA; Radiocommunication Act; EIPA | OK | titles and citations verified |
| 2 | 5 | ISED SMT | OK | redirects to ised-isde.canada.ca |
| 2 | 6 | ITU RR | CORRECTED | Edition of 2024 |
| 2 | 7 | Space Strategy 2019 | CORRECTED | URL |
| 2 | 8 | State of the Sector | CORRECTED | 2025 report (published 2026) |
| 2 | 9, 10 | ITAR, EAR (eCFR) | OK | eCFR is bot-gated; parts verified |
| 2 | 11 | NASA SEH | OK | — |
| 2 | 12 | NASA release 24 Mar 2026 | OK | "pause Gateway in its current form" verified |
| 2 | 13 | MDA 6 Aug 2026 | OK | verified |
| 2 | 14–19 | PM 2019; CSA 2019; CSA DP 2026–27; ESA; LEGISinfo C-28; MundoGEO | NEW | — |
| 3 | 1 | ECSS-S-ST-00C | CORRECTED | title was wrong; now Rev.2 (21 Nov 2025) |
| 3 | 2 | ECSS-E-ST-10C | CORRECTED | superseded by Rev.1 (2017) |
| 3 | 3 | ECSS-E-ST-32C Rev.1 (2008) | OK | — |
| 3 | 4 | ECSS-U-AS-10C Rev.2 | CORRECTED | date 9 Feb 2024; full title |
| 3 | 5 | ISO 24113:2023 | CORRECTED | URL 82450 → 83494 |
| 3 | 6 | IADC-02-01 | CORRECTED | Rev 3 → Rev. 4 (Jan 2025); public URL |
| 3 | 7 | CDS Rev 14 | CORRECTED | Rev 14.1 (2022) PDF |
| 3 | 8 | NASA SEH | OK | — |
| 3 | 9 | NASA-STD-8719.14A | CORRECTED | → 14C (2021); URL (old one 404) |
| 3 | 10–12 | A/74/20; OST; LTS guidelines | OK | — |
| 3 | 13 | ESSB-HB-U-002 | CORRECTED | Issue 3 (2025); URL (old one 404) |
| 3 | 14 | FCC 47 CFR | CORRECTED | Part 25 + FCC 22-74 |
| 3 | 15–24 | E-ST-32-10C; MCO MIB; JPL press kit; ESA DISCOS; UN treaty status; ESA policy; ESSB-ST-U-007; USGS; eoPortal; S-ST-00-02C | NEW | — |
| 4 | 1 | NASA SEH | OK | sections verified |
| 4 | 2 | NPR 7123.1D | CORRECTED | date and section numbers |
| 4 | 3 | ECSS-E-ST-10C §5.1 | CORRECTED | Rev.1, §4.3 and Annex B |
| 4 | 4 | ECSS-M-ST-10C Rev.1 §5.3 | CORRECTED | title, URL, §4.4 |
| 4 | 5 | SMAD4 Ch 1–3, 14 | OK | chapters not checked (Q7) |
| 4 | 6 | Saaty | CORRECTED | DOI and citation now match |
| 4 | 7 | Iridium 2019 release | NEW | — |
| 5 | 1 | NASA SEH | OK | — |
| 5 | 2 | ECSS-E-ST-10-06C | CORRECTED | §6 and §8 |
| 5 | 3 | ECSS-E-ST-10C Rev.1 §5.2 | OK | — |
| 5 | 4 | ECSS-E-ST-10-02C Rev.1 §5.2.2 | OK | wording of the 4 methods verified |
| 5 | 5 | SMAD4 Ch 3–4 | OK | chapters not checked (Q7) |
| 5 | 6 | INCOSE SEH 5th ed. §2.3.5 | OK | section not checked (no access) |

Totals: OK 26 · CORRECTED 28 · REPLACED 2 · REMOVED 0 · NEW 24 (counting each NEW range as its listed references).

## C. Items in other chapters (not edited; for the lead)

- Ch12 §12.1.6 and Ch14 l.75 attribute FoS 1.25/1.5 to ECSS-E-ST-32C/-32-10C. The actual ECSS satellite metallic values are 1.1/1.25 (test) and 1.25/2.0 (analysis only).
- Ch7 l.193 and ref 7 cite IADC-02-01 Rev 3, now superseded by Rev. 4 (2025); the 25-year rule is unchanged.
- Ch15 ref 6 cites NPR 8000.4B, which is cancelled; NPR 8000.4C (2022) replaces it.
- Ch14 US-SYS-001 and Ch12 Problem 10 use 1.33 kg: consistent with the new "deployer limit" wording.
- CDS RF silence is 45 min, not 30. A grep found no "30 min" in any other chapter.

## D. Author questions

1. **FoS.** Keep the book's design factors of 1.25 (yield) and 1.5 (ultimate) as "conservative house values", or align Ch3 Problem 4 and Ch12 with the ECSS-E-ST-32-10C satellite values?
2. **UniSat-1 1U mass.** Keep 1.33 kg as a deployer limit (now worded so), or move to the CDS Rev 14 value of 2.00 kg? The second option would change the Ch4 §4.9 trade table.
3. **Ch2 Table 2.2.2 star trackers row** ("NGC Aerospace/Honeywell"). I could not verify it. The likely Canadian star-tracker maker is Sinclair Interplanetary (now Rocket Lab); NGC Aerospace is a GNC software company.
4. **Ch2 tier revenue shares** (60/25/10/5 %). Keep them as labelled teaching estimates, or drop the column?
5. **Ch2 §2.3.** Please check the NASA staff figure (~18,000 before the 2025 departures, ~14,000 after?) and the JAXA figures; I did not verify them.
6. **Canada's registry of space objects.** Which department keeps it (GAC or CSA)? I neutralised the wording because I could not confirm.
7. **SMAD4 chapter numbers** (Ch4: "Ch 1–3, 14", "Ch 11"; Ch5: "Ch 3–4"). I could not check them; please confirm against your copy.
8. **RADARSAT-2 seven-year design life** and **CSA as an ECSS "partial" adopter.** Both are from general knowledge, not from a fetched source.
