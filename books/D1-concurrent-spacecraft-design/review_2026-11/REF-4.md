# REF-4 — Reference integrity and provenance review

Chapters: 16, 17, 18, 19, 21, 22, 23, 24 (EN + FR mirrored). Reviewer: REF-4, 2026-11-27.
Method: every reference list entry and in-text source tag was checked against the publisher or standards body (ecss.nl active-standards list, ccsds.org Blue/Green Book index, NODIS, standards.nasa.gov, nasa.gov, esa.int, ised-isde.canada.ca, laws-lois, ITU, UNOOSA, IERS, creativecommons.org, mpeters.uqo.ca), and every URL was fetched with curl. Primary documents were downloaded where possible and the cited clause was located in them: ECSS-M-ST-10C Rev.1, ECSS-E-ST-70C, ECSS-E-ST-70-11C (2008 and Rev.1 2025), ECSS-E-ST-70-32C, ECSS-E-ST-10C Rev.1, ECSS-E-ST-50-05C Rev.2, NASA CEH v4.0 App. B/C/G, NASA-HDBK-1002, IERS TN36, CDS Rev 14.1, IADC-02-01 Rev.4, the New SMAD and SMAD3 tables of contents, and Rickman (TFAWS 2014).
Plagiarism check: (a) an 8-word n-gram overlap scan of all eight chapters against about 60 downloaded candidate sources (38 Wikipedia articles, NASA SEH §3.7/3.8/4.1/5.5/6.7/App. S, NASA CEH, NASA SST-SoA ground systems, CubeSat 101, ESA operations, PROBA-2 and simulation-campaign articles, ECSS 70-series texts, NASA FM handbook, UMD cost lecture, the CC deed, and a public cost-model skill repository that shares the USCM coefficients); (b) about 20 exact-phrase web searches on distinctive sentences from every major section. The shared web-search budget ran out before more phrase searches could be done (see Q12).
House format applied to every list: `N. Author/Org, *Title* (doc no.), Publisher, Year. [URL](URL)`. The 16 Part IV lists now use identical wording for repeated sources.

## A. Findings

| # | Location | Problem | Evidence / source | Action |
|---|----------|---------|-------------------|--------|
| 1 | 16 §16.1.3 source + table header; Problem 1 | The CER set (157 M^0.83, 394 M^0.635, 545 M^0.761, 464 M^0.867, 17.8 M^0.75…) is the **USCM7 RDT&E** set from **SMAD 3rd ed. Table 20-4 (FY2000 $K)**. It was attributed to "SMAD4 Table 20-8, FY2010 $K". New SMAD Ch. 11 uses USCM8 in FY2010 $K. | Independent implementation of SMAD3 Table 20-4 (seakers/SpaDes `CostEstimation.py`, "FY00$k"); New SMAD TOC (cost = Ch. 11, no Ch. 20 cost) | FIXED (source, FY2000, "RDT&E"; ref 11 added). Coefficients of 3 rows → Q1 |
| 2 | 16 recommended background, §16.1 source, §16.3 source, ref 2; 21 Cost list | "SMAD4 Chapter 20 / §20.3 (Cost)". In New SMAD (= SMAD4 per front matter) cost is **Ch. 11**. Ch. 20 is on-board processing. | New SMAD TOC (dandelon PDF) | FIXED |
| 3 | 16 §16.1.4 | SSCM "calibrated for satellites below 500 kg", "available through Aerospace TOR" | aerospace.org/sscm: "post-1990 and up to 1000 kilograms"; SSCM19 (Dec 2019), free to eligible requesters | FIXED |
| 4 | 16 §16.2 source; ref 4 | "NPR 7120.5F Appendix G" for the WBS. App. G is the Program Plan template; the standard WBS is **App. H, Figure H-2**. The ref URL opened the NODIS landing page. | NODIS NPR 7120.5F (eff. 2021-08-03, w/ Change 4) | FIXED |
| 5 | 16 §16.4 source; ¶ after Fig. 16.3 | "CEH v4.0 §2.3" (cost risk is App. G). "CEH requires correlation to be modelled in a joint cost-and-schedule confidence analysis": correlation is required in App. G (simulation step 4); JCL is App. J | CEH App. G p. "Step 4—Quantify Correlation"; CEH index page | FIXED (reworded) |
| 6 | 16 §16.5 source, background, ref 8 | "ECSS-M-ST-10C Rev.1 §6 (Reviews)". The standard has no clause 6; reviews are in **§4.4** (project phasing). ECSS-M-ST-10-01C (reviews) was not cited. | ECSS-M-ST-10C Rev.1 PDF | FIXED; ECSS-M-ST-10-01C added (ref 10) |
| 7 | 16 §16.5 source, ref 7 | "NASA SEH Rev 2 §3.7 (Technical Reviews)". §3.7 is Phase D; technical assessment/reviews is **§6.7** | nasa.gov SEH section index | FIXED |
| 8 | 16 ref 1; 21 Cost list | NASA CEH URLs dead (404) | new CEH page verified | FIXED |
| 9 | 17 §17.2.3 table | "69° N (e.g. Kiruna)". Kiruna/Esrange is at about 67.9° N | geographic | FIXED → 68° N (EN+FR; no other occurrence) |
| 10 | 17 §17.3 source, ref 2 | CCSDS 131.0-B-4 superseded by **131.0-B-6 (April 2026)**; all public.ccsds.org PDF URLs 404 | ccsds.org Blue Book index | FIXED (also 133.0-B-2 → 133x0b2e2.pdf, 231.0-B-4 → 231x0b4e1.pdf) |
| 11 | 17 §17.4.3 table + ¶ "30-minute RF silence … launch-provider requirement (Ch. 3 §3.5.2)"; 19 §19.4.1 script (T+0/T+30/T+35 carrier) | CDS Rev 14.1 §2.4.4: deployables wait ≥ 30 min; **§2.4.5: no signal transmitted earlier than 45 min** after deployment. The book treats 30 min as the RF-silence limit. Also wrong in Ch. 3 table line 285 | CDS Rev 14.1 (2022-02-09) | PROPOSED → Q2 (cross-chapter) |
| 12 | 17 §17.3.1–17.3.2 | Technical (not provenance): AOS/TM SDLP placed at the "network" layer; the TM primary header has no frame-length field; TM has no retransmission | CCSDS 132.0-B-3 | NO CHANGE (outside remit) → Q6 |
| 13 | 18 §18.1.2 PROBA-2 ¶ + ref 7 | Cited "ESA PROBA-2 Operations Team, 'PROBA-2: Over a Decade of Operations', SpaceOps 2020". No such paper could be found, and SpaceOps 2020 was not held in person. The specific claims (5 modes, ~95 % automated, 4–6 passes/day from one station, 2–3 anomalies/yr) are unverifiable; ESA reports passes over **Redu and Svalbard** (32 453 in 10 years). | esa.int "Proba-2 operations" (2009); "A decade probing the Sun" (2019) | FIXED: paragraph rewritten from the verifiable ESA facts; ref REPLACED |
| 14 | 18 §18.3 source; background | "ECSS-E-ST-70-11C §5.3" for FDIR. §5.3 is Telemetry; on-board fault management is **§5.7.5** (2008 and Rev.1). The current issue is **Rev.1, 15 Oct 2025** | ecss.nl active list; both PDFs | FIXED (18, 19 refs and backgrounds) |
| 15 | 18/19 refs; 21 Ops | NASA-HDBK-1002 was cited as a 2012 handbook. It exists only as **Draft 2 (2 Apr 2012), "not approved"**; the standards.nasa.gov URL gave 404 | nasa.gov draft PDF cover | FIXED (labelled draft; URL) |
| 16 | 18 §18.1 source, ref 6 | IEEE 1362-1998 is **superseded by ISO/IEC/IEEE 29148** | standards.ieee.org | FIXED (noted; 29148:2018 added) |
| 17 | 18 §18.4.2 | Seven-part "procedure structure (ECSS-E-ST-70-32C)". 70-32C §5.1/Annex A defines preconditions, main, watchdog and confirmation bodies. The seven parts are an adaptation | ECSS-E-ST-70-32C PDF | FIXED ("after ECSS-E-ST-70-32C" + one mapping sentence) |
| 18 | 18 §18.5 source | "ESA anomaly review board procedures" (no traceable document) | ECSS-E-ST-70C §5.8.2.3 l (ARB "shall be established"), Annex H (OAR DRD) | FIXED |
| 19 | 18 §18.5.4 item 6 | "K2 … discovering 2 700+ exoplanet candidates": unsupported. NASA credits Kepler+K2 with >2 600 confirmed planets; K2 ran 2014 → fuel exhaustion 30 Oct 2018 | NASA retirement release; JPL K2 article | FIXED + ref 10 |
| 20 | 18/19 ECSS URLs | ECSS-E-ST-70-01C and 70-41C URLs gave 404 | ecss.nl | FIXED |
| 21 | 19 background, §19.1.1 | "ECSS-E-ST-70C §5 operations validation": the clauses are §5.5 (training incl. "realistic simulations, rehearsals") and §5.6 (operational validation). The ESA simulation-campaign description had no citation | 70C PDF; ESA "Is this the real launch…" (2020: "dozens of real-time nominal and contingency scenarios", simulation officers) | FIXED (source line added) |
| 22 | 19 ref 5 | GSFC-STD-1000 "current revision" | standards.nasa.gov: **Rev. I, 19 Aug 2025** | FIXED |
| 23 | 19 ref 6 | SEH "§5.5 (Transition to operations) and §6.4". §6.4 is Technical Risk Management (not relevant) | SEH index | FIXED (§5.5 Product Transition only) |
| 24 | 19 ref 7 | Generic ESA Operations landing page | — | REPLACED by the specific ESA article |
| 25 | 21 all 16 lists | Bare/undated entries, generic `ecss.nl/` links, and New SMAD chapter numbers that matched neither New SMAD nor SMAD3 (orbit selection Ch 9, payload Ch 9, power Ch 11, AOCS Ch 10, thermal Ch 12, cost Ch 20 + "Ch 23", ground Ch 14–15, SE Ch 2) | New SMAD TOC: 9–10 orbits, 11 cost, 15–17 payloads, 19 GNC, 21 TT&C/power, 22 structures/thermal, 28 ground, 29 ops | FIXED (renumbered; house format; consistent wording) |
| 26 | 21 Payload | "Cracknell, *Introduction to Remote Sensing* (3rd ed.)": no 3rd edition exists | Routledge: 2nd ed., CRC 2007 | CORRECTED |
| 27 | 21 Power | "Brown, *Spacecraft Propulsion and Power Subsystems*": no such book was found | Brown's books: *Elements of Spacecraft Design* (AIAA 2002), *Spacecraft Propulsion* (AIAA 1996) | REPLACED → *Elements of Spacecraft Design* |
| 28 | 21 Comms; 22 V.17 | "Pratt, Bostian and Allnutt, 3rd ed.". The 3rd ed. (Wiley 2019) is by Pratt & Allnutt only | Wiley/ISBN 9781119482178 listings | CORRECTED |
| 29 | 22 V.17 | "Larson and Wertz, *SMAD*, 4th ed.": there is no 4th edition (3rd ed. 1999; New SMAD 2011 is its successor) | SMAD3 front matter | CORRECTED |
| 30 | 21/22 | Gilmore "Vol. I and II": Vol. II (*Cryogenics*) is edited by Donabedian | publisher data | CORRECTED |
| 31 | 21 Compliance | ISED CPC-2-6-02 described as "licensing of space stations". Actual title: *Procedure for the Submission of Applications for Spectrum Licences for Space Stations*, **Issue 7, Apr 2026** | ised-isde.canada.ca node/164 | CORRECTED (EN + official FR title) |
| 32 | 21 Compliance | IADC guidelines undated. Current issue **IADC-02-01 Rev.4 (Jan 2025)**; the 25-year limit is retained ("as short as practicable and no more than 25 years") | UNOOSA A/AC.105/C.1/2025/CRP.9 | CORRECTED |
| 33 | 21 Compliance | ECSS-S-ST-00-02C "Tailoring" exists only as **Draft 1 (15 Jun 2020)** | ecss.nl active list | CORRECTED (labelled draft) → Q8 |
| 34 | 21 Structures | CDS "Rev 14" linked to a 2020 draft-announcement page | CDS **Rev 14.1, 9 Feb 2022** | CORRECTED |
| 35 | 21 Ground | "CCSDS Mission Operations and cross-support standards" (generic) | CCSDS 520.0-G-3 (2010), 521.0-B-3 (2024) | CORRECTED (made specific) |
| 36 | 22 V.1 | J2 source "Vallado §3.3" could not be checked | IERS TN36 Table 1.1: J2 = 1.0826359e-3 | FIXED (source → IERS) |
| 37 | 22 V.4 | "(Vallado eq. 9-37)": the equation number could not be checked | standard result: Vallado Ch. 9; Curtis 3rd ed. §4.7 | FIXED (chapter-level citation) |
| 38 | 22 V.5 | "(Wertz, *Mission Geometry*, eq. 5-24)": the equation number could not be checked | the same umbral eclipse-fraction derivation is in Rickman, NASA TFAWS 2014 | REPLACED (Rickman added to V.17) |
| 39 | 22 V.7 | "ECSS-E-ST-50-05C calls for at least 3 dB from Phase B onward". The standard says: margins on design parameters **should exceed 3 dB**; RSS worst-case and mean−3σ **> 0 dB**; no phase rule | ECSS-E-ST-50-05C Rev.2 §8.3.2 i | FIXED |
| 40 | 22 V.16 | "SMAD4 Table 9-2" (SSO table) could not be checked | — | FIXED (→ "Vallado; SMAD4 Ch. 10") |
| 41 | 22 refs | IERS TN36 URL gave 404 | iers-conventions.obspm.fr/content/tn36.pdf (μ, J2 verified) | FIXED |
| 42 | 24 Licence | The deed summary was reproduced near-verbatim (6 runs of 15–48 words) **without attribution**, and the Share clause dropped "for any purpose, even commercially" (current deed) | creativecommons.org/licenses/by/4.0 (EN) and deed.fr | FIXED (attribution sentence, current wording, legal-code URL; FR mirrored with the official FR deed wording) |
| 43 | 24 Third-party + AI acknowledgement | "AIG (Assisted by Generative AI)" is wrong. In Peters (2023) **AIG = "Artificial intelligence generated"**; AIA = "Artificial intelligence aided"; NAI = no AI. The title "Logos IA-EN" is a URL slug | Logos PDF (20241122_Logos_AI_EN.pdf, read as image); page: "© 2023 by Martine Peters … CC BY-NC-SA 4.0" | FIXED (definition, author, title, institution; FR page URL) → Q3 |
| 44 | 23 | Repository URL `github.com/FNewland/C2O/tree/main/design`: blocked to the proxy (403). The repo exists as FNewland/c2o, main contains `design/` with an MIT `LICENSE` | git ls-remote / ls-tree origin/main | NO CHANGE (GitHub is case-insensitive) |
| 45 | 16–24 prose (plagiarism) | No verbatim or near-verbatim copying found apart from #42. Matches were titles and standard formulae only (Friis, Tsiolkovsky, J2 terms). The definitions (WBS, CER, ConOps, FDIR, ground segment, design review) and the rehearsal, role and anomaly text read as original | n-gram scan + phrase searches | NO CHANGE |
| 46 | 16 §16.1.3 tables | No reproduced table carries "adapted from". The USCM table is a partial transcription of SMAD3 Table 20-4 and now names it in its source line | — | FIXED via #1 (source line names the table) |

## B. Reference-check table

Status: OK (verified as cited, format only) / CORRECTED / REPLACED / REMOVED / ADDED.

| Ch | # | Reference | Status | Note |
|----|---|-----------|--------|------|
| 16 | 1 | NASA Cost Estimating Handbook v4.0, 2015 | CORRECTED | dead URL → ocfo/ppc-corner CEH page |
| 16 | 2 | New SMAD, Ch. 20 (Cost) | CORRECTED | → Ch. 11 Cost Estimating |
| 16 | 3 | Aerospace SSCM | CORRECTED | SSCM19, 2019; aerospace.org/sscm |
| 16 | 4 | NPR 7120.5F, 2021 | CORRECTED | App. H Fig. H-2; document URL |
| 16 | 5 | ECSS-M-ST-60C, 2008 | OK | |
| 16 | 6 | NPR 7123.1D App. G, 2023 | OK | App. G title corrected; document URL |
| 16 | 7 | NASA SEH Rev 2 §3.7 | CORRECTED | → §6.7 |
| 16 | 8 | ECSS-M-ST-10C Rev.1 §6 | CORRECTED | → §4.4 |
| 16 | 9 | Wright 1936, JAS 3(4) 122–128 | OK | |
| 16 | 10 | ECSS-M-ST-10-01C, 2008 | ADDED | review procedures |
| 16 | 11 | SMAD 3rd ed., 1999, Table 20-4 | ADDED | true CER source |
| 17 | 1 | ECSS-E-ST-70C, 2008 | OK | |
| 17 | 2 | CCSDS 131.0-B-4, 2022 | CORRECTED | → 131.0-B-6, Apr 2026; dead URL |
| 17 | 3 | CCSDS 133.0-B-2, 2020 | OK | dead URL replaced |
| 17 | 4 | CCSDS 231.0-B-4, 2021 | OK | dead URL replaced |
| 17 | 5 | SatNOGS network | CORRECTED | Libre Space Foundation; official title |
| 17 | 6 | DSN 810-005 | OK | |
| 17 | 7 | Yamcs (Space Applications Services) | OK | AGPL noted |
| 17 | 8 | New SMAD Ch. 28–29 | OK | chapter titles corrected |
| 18 | 1 | ECSS-E-ST-70-11C, 2008 | CORRECTED | → Rev.1, 2025 |
| 18 | 2 | ECSS-E-ST-70-32C, 2008 | OK | |
| 18 | 3 | ECSS-E-ST-70-01C, 2010 | OK | dead URL replaced |
| 18 | 4 | ECSS-E-ST-70-41C, 2016 | OK | dead URL replaced (Rev.1 is still only a DIR draft) |
| 18 | 5 | NASA-HDBK-1002, 2012 | CORRECTED | Draft 2, not approved; URL |
| 18 | 6 | IEEE 1362-1998 | CORRECTED | superseded by ISO/IEC/IEEE 29148 |
| 18 | 7 | "PROBA-2: Over a Decade of Operations", SpaceOps 2020 | REPLACED | unverifiable; → ESA 2009 ops page |
| 18 | 8 | Howell et al. 2014, PASP 126(938) | OK | pages 398–408 added |
| 18 | 9–12 | ESA 2019; NASA 2018 Kepler release; ECSS-E-ST-70C; ISO/IEC/IEEE 29148:2018 | ADDED | |
| 19 | 1 | ECSS-E-ST-70C | OK | clauses §5.5–5.6 |
| 19 | 2 | ECSS-E-ST-70-11C | CORRECTED | Rev.1, 2025 |
| 19 | 3 | ECSS-E-ST-70-32C | OK | |
| 19 | 4 | NASA-HDBK-1002 | CORRECTED | draft status; URL |
| 19 | 5 | GSFC-STD-1000 | CORRECTED | Rev. I, 2025 |
| 19 | 6 | NASA SEH §5.5, §6.4 | CORRECTED | §6.4 dropped |
| 19 | 7 | ESA Operations landing page | REPLACED | ESA simulation-campaign article (2020) |
| 19 | 8 | SMAD 3rd ed. Ch. 14 | OK | |
| 19 | 9 | Squibb, Boden & Larson, 2nd ed., 2006 | OK | |
| 19 | 10 | New SMAD Ch. 29 | OK | |
| 21 | SE | NASA SEH; ECSS-M-ST-10C; ECSS-E-ST-10C; New SMAD Ch. 2; SMAD Ch. 1, 22 | CORRECTED | Rev.1 issues/years; New SMAD → Ch. 3 & 6; SMAD = 3rd ed. |
| 21 | PM | ECSS-M-ST-10C; NPR 7120.5F; PMBOK | CORRECTED | PMBOK 8th ed. (Q9) |
| 21 | MA | Curtis 3e; Vallado 4e; SMAD4 Ch. 9; Mission Geometry; GMAT | CORRECTED | New SMAD → Ch. 9–10; publishers/years |
| 21 | Payload | SMAD4 Ch. 9; Cracknell 3e; Rees 3e; Cumming & Wong; ECSS-E-ST-10-04C | CORRECTED | New SMAD → Ch. 15–17; Cracknell → 2nd ed. 2007; ECSS Rev.1 2020 |
| 21 | Power | ECSS-E-ST-20C; SMAD4 Ch. 11; Patel; Brown | CORRECTED/REPLACED | Rev.2 2022; → Ch. 21; Patel & Beik 2nd ed. 2024; Brown → *Elements of Spacecraft Design* |
| 21 | AOCS | ECSS-E-ST-60-20C; -60-10C; Markley & Crassidis; Sidi; SMAD4 Ch. 10 | CORRECTED | 60-20C Rev.2 2019; → Ch. 19 |
| 21 | Thermal | ECSS-E-ST-31C; Gilmore; SMAD4 Ch. 12 | CORRECTED | Gilmore vols; → Ch. 22 |
| 21 | Comms | ECSS-E-ST-50-05C; Pratt/Bostian/Allnutt; ITU-R | CORRECTED | Rev.2 2011; Pratt & Allnutt 2019 |
| 21 | Propulsion | Sutton & Biblarz 9e; ECSS-E-ST-35C; Goebel & Katz | OK | ECSS Rev.1 2009; years added |
| 21 | Structures | ECSS-E-ST-32C; Sarafin; CDS Rev 14; GEVS | CORRECTED | 32C Rev.1; CDS Rev 14.1 2022; GSFC-STD-7000B 2021 |
| 21 | Cost | NPR 7120.5F; "Wertz et al. Ch. 23"; SMAD4 Ch. 20; NASA CEH | CORRECTED/REMOVED | both SMAD entries → one New SMAD Ch. 11; CEH URL |
| 21 | Compliance | ECSS-S-ST-00-02C; CPC-2-6-02; RSSSA; ITU RR Art. 9; IADC | CORRECTED | draft status; CPC title/issue; S.C. 2005 c. 45; RR 2024; IADC Rev.4 |
| 21 | User Rep | SEH §4.1; ECSS-E-ST-10C §5.2; ISO 9241 | OK/CORRECTED | §5.2 verified; ISO 9241-210:2019 specified |
| 21 | Ops | ECSS-E-ST-70C; 70-32C; NASA-HDBK-1002; GSFC-STD-1000 | CORRECTED | draft/Rev. I |
| 21 | Ground | CCSDS MO generic; ECSS-E-ST-70C; SMAD4 Ch. 14–15 | CORRECTED | CCSDS 520.0-G-3/521.0-B-3; → New SMAD Ch. 28–29 |
| 21 | Software | ECSS-E-ST-70-41C; ECSS-E-ST-40C; ECSS-Q-ST-80C; CCSDS 133.0-B | CORRECTED | 40C Rev.1 2025, Q-80C Rev.2 2025, 133.0-B-2 |
| 22 | 1 | Vallado 4th ed. | OK | Microcosm 2013 |
| 22 | 2 | Curtis 3rd ed. | OK | 2014 |
| 22 | 3 | Wertz, Mission Geometry | OK | 2001 |
| 22 | 4 | New SMAD | OK | |
| 22 | 5 | Larson & Wertz, SMAD 4th ed. | CORRECTED | 3rd ed. 1999 |
| 22 | 6 | Pratt, Bostian, Allnutt 3rd ed. | CORRECTED | Pratt & Allnutt 2019 |
| 22 | 7 | Sutton & Biblarz 9th ed. | OK | 2017 |
| 22 | 8 | Gilmore Vol I & II | CORRECTED | Vol. II ed. Donabedian 2003 |
| 22 | 9 | Sarafin | OK | 1995 |
| 22 | 10 | Markley & Crassidis | OK | 2014 |
| 22 | 11 | Patel | CORRECTED | 2nd ed. 2024 with Beik |
| 22 | 12 | Kopp & Lean 2011 GRL 38 | OK | L01706, DOI added |
| 22 | 13 | NASA SEH | OK | |
| 22 | 14 | IERS Conventions 2010 | CORRECTED | dead URL; TN36 editors added |
| 22 | 15 | CODATA 2018 | OK | (σ, k_B exact; 2022 set now current) |
| 22 | 16 | ITU-R P.525 | OK | P.525-5 (11/2024) |
| 22 | 17 | NRLMSISE-00 (CCMC) | OK | |
| 22 | 18 | NASA GMAT GSC-17177-1 | OK | catalog entry is R2016a |
| 22 | 19 | Rickman, TFAWS 2014 | ADDED | eclipse-fraction source |
| 23 | — | C2O repository URL | OK | MIT licence present |
| 24 | — | CC BY 4.0 deed / legal code | CORRECTED | attribution + current deed wording; legalcode URL |
| 24 | — | Peters (2023) AIG logos | CORRECTED | AIG definition, title, author, FR URL |

## C. Questions for the author

1. **USCM table (16 §16.1.3, Problem 1).** Three rows could not be traced to SMAD3 Table 20-4: I&T "10.4 M^0.907", PM "12.3 %" and SE "14.2 %". The independent SMAD3 implementation gives IA&T RDT&E = 989 + 0.215 × (S/C RDT&E), recurring IA&T = 10.4 × M (linear), and program level = 1.963 × NR^0.841. Should the rows be corrected, or should the table be replaced with the New SMAD USCM8 (FY2010) set? The FY2000 basis also affects the kEUR column of §16.1.5.
2. **RF silence (Ch. 3 Table line 285; 17 §17.4.3 and the ¶ after it; 19 §19.4.1).** CDS Rev 14.1 says no transmission before **45 min** (deployables ≥ 30 min). The LEOP table and the rehearsal script (T+30 deploy, T+35 carrier) need re-timing. This is cross-chapter, so it is left for the lead.
3. **AIG label.** In Peters' scheme AIG means *AI-generated*, and AIA (*AI-aided*) is the label for work done with AI assistance under human responsibility. The acknowledgement describes the second. Keep AIG or switch to AIA? The logo itself is still not placed in the book (OER_PROOFREAD #15).
4. PROBA-2 paragraph (18 §18.1.2) was rewritten from ESA sources. Please confirm the new wording, or supply the paper you intended to cite.
5. ECSS-E-ST-70-11C Rev.1 (15 Oct 2025) is now the current issue. Other chapters citing the 2008 issue should be aligned. CCSDS 131.0-B-5 in Ch. 11 ref 3 is superseded by B-6 (April 2026). Ch. 1 ref 2 gives NPR 7123.1D as 2020; it is 2023. All three are for the lead.
6. 17 §17.3.1–17.3.2 have technical issues (layer placement, TM header fields, retransmission). These are outside a reference review.
7. 21 Comms pitfall: the "±55 kHz Doppler at the horizon" figure uses the full 7.5 km/s. The line-of-sight component at 0° elevation is lower (about 6.5–7 km/s, so about ±48–52 kHz). This is an engineering number, so it is not changed.
8. ECSS-S-ST-00-02C is only a draft (2020). It is cited as the tailoring standard here and in Ch. 3 §3.2.
9. PMBOK 8th ed.: PMI announced it in 2025, but the print edition is dated Jan 2026. It is cited as 2025.
10. NASA-HDBK-1002 was never approved. Keep it as "Draft 2", or cite an approved alternative?
11. Ch. 23 gives the repository as `FNewland/C2O`; the remote is `FNewland/c2o` (it works either way). Please confirm the repository is public before publication.
12. The plagiarism phrase-search budget ran out after about 20 exact-phrase searches. The n-gram scan covered about 60 sources. No paywalled textbooks (SMAD, Gilmore and so on) could be compared in full text.
