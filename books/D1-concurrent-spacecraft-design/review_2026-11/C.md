# C — Copyright audit and Ch 16 cost model (follow-up pass, 27 Nov 2026)

Agent C. Scope: book-wide copyright audit (EN ch 00–24, the inline SVGs, every `fig_*.py`), the Ch 16 cost model, the cost S-curve. Every EN change is mirrored in `fr/chapters`.

**Licence checks (primary sources):**
- **ECSS**: "The European Space Agency, on behalf of the participating members, holds copyright for all ECSS documents. No ECSS document may be reproduced in any form without the explicit consent of ESA" (ECSS-P-00C clause 5.8, ecss.nl/license-agreement-disclaimer). Status: all rights reserved. Contact: ECSS Secretariat, ESA-ESTEC, ecss-secretariat@esa.int.
- **CCSDS Blue Books** (132.0-B-3 checked): the front matter has no reuse grant. The website says "Copyright © CCSDS … All rights reserved". So treat them as all rights reserved. Header and field layouts are functional facts.
- **Cal Poly CDS Rev 14.1**: the cover sheet marks "Document Classification: [X] Public Domain".
- **NASA** (NPR 7120.5F, NPR 7123.1D, SEH SP-2016-6105, CEH v4.0, GSFC-STD-7000B, PCEC): US federal works, so public domain in the US. PCEC is "General Public Release" (software.nasa.gov MFS-33187-2).
- **SMAD / New SMAD** (Microcosm), **IEEE**, **ISO**, **INCOSE**, textbooks: all rights reserved.
- **CC deed**: CC BY 4.0. **Peters (2023) AI logos**: CC BY-NC-SA 4.0.
- **Bank of Canada 2025 annual averages** (bankofcanada.ca annual-average-exchange-rates, fetched 27 Nov 2026): EUR 1.5782 CAD, USD 1.3978 CAD.

## A. Audit table

Remedy key: (a) OK as is (PD/open/facts in our own arrangement); (b) rebuild from facts; (c) replace with PD; (d) permission needed.

| # | Location | Content / source | Licence | Remedy | Status |
|---|----------|------------------|---------|--------|--------|
| 1 | 16 §16.1.3 CER table; Problem 1 | USCM7 RDT&E CERs transcribed from SMAD 3rd ed. Table 20-4. Three rows were untraceable | Microcosm, ARR | (b) replaced by a CER set of the book's own, clearly labelled illustrative (CER form cited to NASA CEH App C, PD). USCM, SSCM and PCEC are named and cited, but nothing is reproduced from them | FIXED |
| 2 | 16 §16.1.5 table | CER column could not be traced to any mass (e.g. AOCS 66 implies 0.1 kg) | — | recomputed from #1 at the Ch 12 §12.5.2 masses | FIXED |
| 3 | 16 §16.1.1 methods table, Fig 16.1 funnel | own; method concepts as in CEH App C | PD / own | (a) | OK |
| 4 | 16 §16.2.1 WBS, fig_wbs_tree | own ten-element WBS; NPR 7120.5F App H cited | PD / own | (a) | OK |
| 5 | 16 §16.2.2 cost-by-phase table | no source (AI-drafted?) | — | labelled "this book's indicative values, not survey data" | FIXED |
| 6 | 16 §16.4.1 uncertainty table | source "JPL parametric estimation practice" cannot be traced | — | source line → CEH App G (method, PD) + "book's teaching values"; 1σ convention stated (ruling 5) | FIXED |
| 7 | 16 §16.5.1–16.5.2 gate criteria; §16.6 | own selection, in own words, from NPR 7123.1D App G | PD / own | (a) | OK |
| 8 | 01 Table 1.2, §1.3 process tables, Fig 1.4, fig_seh_processes | NPR 7120.5F / 7123.1D / NASA SEH | PD | (a) | OK |
| 9 | 01 §1.4.3 ECSS phase table; fig_lifecycle ECSS row | ECSS-M-ST-10C phase and review names, in the book's own table | facts from ARR source | (a) | OK |
| 10 | 01 §1.1.2 ESA CDF table | facts from Bandecchi et al. and ESA web pages, cited | facts | (a) | OK |
| 11 | 03 Fig 3.1 (SVG), §3.2.2–3.2.4 tables | ECSS branch and document-type facts; own drawing | facts | (a) | OK |
| 12 | 03 §3.3.3 FoS table; 12 §12.1.6 | ECSS-E-ST-32-10C values stated as facts, cited (ruling 1) | facts | (a) | OK |
| 13 | 03 §3.5.2–3.5.3; 12 §12.1.1/12.1.3; 13 §13.5.3; fig_cds_envelope | CDS Rev 14.1 | Cal Poly "Public Domain" | (a) + licence note added to the 03 source line (EN+FR) | FIXED |
| 14 | 03 §3.6–3.7 tables (IADC, treaties, LTS counts) | UN/IADC facts | facts | (a) | OK |
| 15 | 05 §5.3.1 checklist | NASA SEH App C | PD | (a) + "public domain" in source line (EN+FR) | FIXED |
| 16 | 07 §7.6.1 TID table; fig_tid_altitude (docstring cites "SMAD Ch. 8.1") | provenance unclear | ARR? | (b)/(c) under ruling 7 | OPEN — R1 |
| 17 | 08 Table 8.3 | 5/10/20 % from ESA SRE-PA/2011.097, stated as facts in the book's own table | facts from ESA doc | (a); value alignment under ruling 11 | OPEN — E |
| 18 | 09 §9.3.1 battery table; fig_battery_dod | cycle-life data | — | ruling 6 (open dataset) | OPEN — E |
| 19 | 09 §9.4.6 coatings table | no source line. Typical α/ε values of the kind tabulated in Gilmore (ARR) and NASA RP-1121 (Henninger 1984, PD). Spot check: RP-1121 gives Chemglaze Z306 α 0.96 / ε 0.91; the table gives 0.95 / 0.89 | facts | (a) facts, but a source line is needed: check the values against RP-1121 and cite it | PROPOSED — E |
| 20 | 09 §9.4.11 thermal margins | already labelled as the book's convention | own | (a) | OK |
| 21 | 09 §9.1.1 solar-cell table | datasheets + Green et al. efficiency tables (facts) | facts | (a) | OK |
| 22 | 10 §10.4 APE/RPE/MPE | ECSS-E-ST-60-10C terms, own definitions | facts | (a) | OK |
| 23 | 11 band, FEC and modulation tables | ITU RR / CCSDS 131.0 facts, own arrangement | facts | (a) | OK |
| 24 | 12 §12.1.5 and 14 §14.3.3 random-vibration PSD | GSFC-STD-7000B Table 2.4-4, reproduced | PD | (a) + "a NASA work, public domain" in the 12 heading (EN+FR); 14 already names the table | FIXED |
| 25 | 14 §14.2.2 Q/A/PF table; §14.3.4 | ECSS-E-ST-10-03C and GEVS values in the book's own arrangement | facts | (a) | OK |
| 26 | 14 §14.3.5 EMC | MIL-STD-461G test names | PD (US DoD) | (a) | OK |
| 27 | 13 §13.2.1 TRL table; fig_trl | NPR 7123.1D App E definitions | PD | (a) + licence note in source line; ECSS-E-HB-11A now "see also" (EN+FR) | FIXED |
| 28 | 15 §15.2 "Figure 15.1 shows it in the ECSS-M-ST-80C form"; image alt; fig_risk_matrix title | the book's L×C scheme was presented as ECSS's. Checked against ECSS-M-ST-80C Figs 5-3 to 5-6: ECSS uses likelihood A–E and very-low to very-high ratings | own scheme, misattributed | text rewritten: ECSS asks each project to define its own scheme (§5.2.1.2 e–f), and the scheme here is the book's own (EN+FR) | FIXED (text); fig/alt PROPOSED (§B.1) |
| 29 | 15 §15.4.3 criticality categories | four-level severity, common to MIL-STD-1629A (PD) and ECSS-Q-ST-30-02C; own definitions; differences explained in text | facts | (a) | OK |
| 30 | 17 §17.3.1–17.3.2 layer table, TM frame diagram | CCSDS field layouts; own rendering | functional facts | (a); content correction under ruling 20 | OK (R2) |
| 31 | 18 §18.1.1 ConOps outline | differs from the IEEE 1362 outline; own | own | (a) | OK |
| 32 | 18 §18.4.2 heading "(after ECSS-E-ST-70-32C)" | seven-part structure is the book's own; ECSS has 4 bodies | own | heading → "(mapped to ECSS-E-ST-70-32C)" (EN+FR) | FIXED |
| 33 | 21 "tailoring matrix … after ECSS-S-ST-00-02C" | concept only; draft standard | facts | (a); draft label under ruling 15 | OK (R2) |
| 34 | 24 licence summary | CC deed | CC BY 4.0 | (a); attribution present (REF-4 #42) | OK |
| 35 | 24 / credits: Peters (2023) AI logo | Peters | CC BY-NC-SA 4.0 | (a) only as separately licensed, marked third-party content. It cannot be relicensed CC BY, so keep the existing marking next to the logo on the credits page | OK — note for lead |
| 36 | 02 tables | Government of Canada facts (Crown copyright pages, facts only) | facts | (a) | OK |
| 37 | All other fig_*.py (≈ 45) and the other 8 inline SVGs | computed from the book's own equations and data, or own schematics | own | (a) | OK |

Counts: 37 items audited. 9 FIXED (#1, 2, 5, 6, 13, 15, 24, 27, 32), plus #28 fixed in text with the figure part proposed. 1 PROPOSED (#19). 3 OPEN under existing rulings (#16 R1, #17–18 E). 0 need permission. 0 tables in other agents' chapters need a rebuild. No table or figure in the book carries an "adapted from" line. Apart from #1, no reproduction of an all-rights-reserved table was found.

## B. Proposed changes for other owners (EN + FR text)

1. **F / lead, fig_risk_matrix + Ch 15 image line.**
   - Title: `"5×5 risk matrix (ECSS-M-ST-80C)\nwith the risks of §15.2.4"` → `"5×5 risk matrix (this book's scheme)\nwith the risks of §15.2.4"`. FR: `"Matrice des risques 5 × 5 (schéma de cet ouvrage)\navec les risques du §15.2.4"`.
   - Docstring "ECSS-M-ST-80C style" → "L × C scheme of Ch 15 §15.2.3".
   - Alt text, EN: `![5×5 risk matrix with the CubeSat risks of §15.2.4.](…)`. FR: `![Matrice des risques 5 × 5 avec les risques CubeSat du §15.2.4.](…)`.
2. **E, Ch 9 §9.4.6.**
   - Add under the table: `*[Source: typical values; see NASA RP-1121 (Henninger, 1984, a US government work) and Gilmore, Spacecraft Thermal Control Handbook, Vol. I]*`.
   - FR: `*[Source : valeurs typiques ; voir NASA RP-1121 (Henninger, 1984, œuvre du gouvernement des États-Unis) et Gilmore, Spacecraft Thermal Control Handbook, vol. I]*`.
   - Only after checking the rows against RP-1121.
3. **R2, Ch 00 Conventions (ruling 18)**: append the sentences below.
   - EN: "Costs are given in Canadian dollars (CAD), converted from euro prices at the Bank of Canada 2025 annual average of 1.5782 CAD/EUR and rounded; they are illustrative for 2026."
   - FR: « Les coûts sont exprimés en dollars canadiens (\$ CA), convertis à partir de prix en euros au taux moyen annuel 2025 de la Banque du Canada (1,5782 \$ CA/EUR) puis arrondis ; ils sont donnés à titre illustratif pour 2026. »
4. **R2, Ch 24 Third-party material**: add after the first sentence.
   - EN: "Tables that reproduce US government works (NASA and GSFC standards and handbooks, the NASA TRL definitions) and the CubeSat Design Specification, which Cal Poly classifies as public domain, are marked as such at the point of use; no table or figure has been reproduced or adapted from an all-rights-reserved source."
   - FR: « Les tableaux qui reproduisent des œuvres du gouvernement des États-Unis (normes et manuels de la NASA et du GSFC, définitions des TRL de la NASA) et la CubeSat Design Specification, que Cal Poly classe dans le domaine public, sont signalés comme tels à l'endroit où ils sont utilisés ; aucun tableau ni aucune figure n'a été reproduit ou adapté d'une source dont tous les droits sont réservés. »
5. **Knock-on CAD values for E (ch 12, 13) and R1 (ch 04).** I did not edit these (single-number edits):
   - 13 §13.6: total ~85 kEUR → ~134 kCAD; hardware ~44 → ~69 kCAD; "≈ 170 kEUR with a COTS imager (§16.1.6)" → ≈ 254 kCAD (bottom-up hardware subtotal); "≈ 313 kEUR" → ≈ 494 kCAD; EOSat-3U total ~490 kEUR → ~777 kCAD (§16.1.6 parametric total).
   - 12 §12.5.2–12.5.3: 313 kEUR → 494 kCAD; 150 kEUR telescope → 237 kCAD.
   - 04 §4.9 table: 200–800 kEUR → 315–1 260 kCAD.
   - Ch 02, 10, 13 still contain EUR prices for their owners to convert.

## C. Ch 16 cost recomputation log

Script: `/tmp/c_work/cost_calc.py` (agent scratch, not in the repo). FX = 1.5782 CAD/EUR. Output:

```
== A. Book-own illustrative CER set (kCAD 2025, M in kg)
  Structure          M=100.0 kg ->      7962 kCAD
  Thermal control    M= 15.0 kg ->      2907 kCAD
  EPS                M= 80.0 kg ->     14511 kCAD
  TT&C               M= 25.0 kg ->     13416 kCAD
  OBDH               M= 20.0 kg ->     11349 kCAD
  AOCS               M= 40.0 kg ->     20701 kCAD
  Propulsion         M= 30.0 kg ->      5127 kCAD
  Payload (optical)  M=100.0 kg ->     62797 kCAD
  hardware 138771 kCAD; +I&T 12% +PM/SE/MA 13% -> 173464 kCAD (dry mass 410 kg)

== B. Sec 16.1.5: COTS price vs CER at EOSat-3U masses
  EPS                M=0.75  COTS 15 kEUR = 23.7 -> 24 kCAD  CER 274.1 -> 270.0 kCAD  ratio 11.4
  AOCS               M=0.69  COTS 40 kEUR = 63.1 -> 63 kCAD  CER 656.5 -> 660.0 kCAD  ratio 10.4
  TT&C               M=0.12  COTS 20 kEUR = 31.6 -> 32 kCAD  CER 244.7 -> 240.0 kCAD  ratio 7.6
  OBDH               M=0.08  COTS 10 kEUR = 15.8 -> 16 kCAD  CER 180.5 -> 180.0 kCAD  ratio 11.3
  Structure          M=0.30  COTS 8 kEUR = 12.6 -> 13 kCAD  CER 76.3 -> 76 kCAD  ratio 5.9
  Payload (optical)  M=1.50  COTS 50 kEUR = 78.9 -> 79 kCAD  CER 3320.5 -> 3320.0 kCAD  ratio 42.0

== C. Problem 1 (6U: struct 1.2, EPS 1.5, TT&C 0.4, AOCS 1.1 kg)
  Structure    231.4 kCAD
  EPS          494.0 kCAD
  TT&C         603.6 kCAD
  AOCS         975.9 kCAD
  hardware 2304.9; +PM/SE/MA 13% = 2604.6; +I&T 12% too = 2881.2
  COTS (16.1.5 prices) {'Structure': 13, 'EPS': 24, 'TT&C': 32, 'AOCS': 63} sum 132; x1.13 = 149.2; ratio CER/COTS = 17.5
  share of difference: {'Structure': 10, 'EPS': 22, 'TT&C': 26, 'AOCS': 42}

== D. Sec 16.1.6 conversion
  Structure     8 ->   13      8.5 ->   13.4
  EPS          18 ->   28     16.2 ->   25.6
  OBC          12 ->   19     10.0 ->   15.8
  AOCS         45 ->   71     42.0 ->   66.3
  TT&C         22 ->   35     20.5 ->   32.4
  Thermal       5 ->    8      3.0 ->    4.7
  Payload      65 ->  103     58.0 ->   91.5
  Harness       3 ->    5      2.5 ->    3.9
  HW 282 | 253.6; I&T 34 | 30.4; SW 23 | 20.3; PM 37 | 33.0; launch 316 | 307.7; ground 14 | 12.7; ops 71 | 63.1
  TOTAL 777 | 720.8; param/bottom-up = +7.8%
  bus hw (excl payload) bottom-up = 162.1

== E. Learning curve, C1 = 1260 kCAD (800 kEUR = 1263)
  unit 1: 1260
  unit 2: 1134
  unit 4: 1021
  unit 8: 919
  unit 16: 827
  N=1: sum=1.000 avg=1260 total=1260  cont=1486
  N=5: sum=4.339 avg=1093 total=5467  cont=5817
  N=10: sum=7.994 avg=1007 total=10073  cont=10471
  N=20: sum=14.608 avg=920 total=18406  cont=18847
  spares 21,22: factors 0.630,0.625 -> 1581
  launch 6300, ground 1580.0, ops 1420.0, PM 2929, TOTAL 32215
  no-learning 22 units 27720; saving 7733
  L=0.95: b=-0.074 10th unit 84%
  L=0.9: b=-0.152 10th unit 70%
  L=0.85: b=-0.234 10th unit 58%

== F. UniSat-1 (Sec 16.4.3)
  1.0 PM             4 ->   6       5 ->   8
  2.0 SE             3 ->   5       3 ->   5
  3.0 MA             1 ->   2       1 ->   2
  4.0 Payload        8 ->  13       8 ->  13
  5.1 Structure      4 ->   6       4 ->   6
  5.2 EPS           20 ->  32    19.5 ->  31
  5.3 AOCS           1 ->   2       1 ->   2
  5.4 Comms         11 ->  17    10.5 ->  17
  5.5 OBC            3 ->   5       3 ->   5
  6.0 I&T            8 ->  13       8 ->  13
  7.0 SW             5 ->   8       5 ->   8
  8.0 Launch        15 ->  24      15 ->  24
  9.0 Ground         5 ->   8       5 ->   8
  10.0 Ops           3 ->   5       3 ->   5
  bus 62 | 61; total 146 | 147; P80 x1.3 = 190 | 191
  85 kEUR -> 134; 91 -> 144; 36-44 -> 57-69; 8 -> 13; 50-150 -> 79-237; 15 -> 24; 200 -> 316; 50 EUR/h -> 79; 100-200 -> 158-316; 10-50 -> 16-79; 21 -> 33; 5 -> 8; 40-50 -> 63-79
  repeat builds (hw 69, recurring labour 33, launch 24 + ground 8 fixed):
   UniSat-1: hw 69  total 134
   UniSat-2: hw 62  total 124
   UniSat-4: hw 56  total 115
   UniSat-8: hw 50  total 106
  share launch: 1U 16% (of 147), 3U 41% (of 777)

== G. Problems: 320->505 60->95 250->395 1.2M->1.89 M 500->789 650->1026
```

**What changed in Ch 16 (EN + FR):**
- Currency statement added once, at the chapter head, with ref 13 (Bank of Canada). Every kEUR/EUR became kCAD/CAD, and every table total was re-added from the displayed (rounded) rows.
- §16.1.3: the USCM table is replaced by the illustrative set of the book's own (table + paragraph). The SMAD3 ref keeps "not reproduced", and PCEC is added as ref 12.
- §16.1.5: the table is rebuilt (mass column; ratios 6–42×). The SSCM bullet "2–6×" (unsourced) became "an order of magnitude for the illustrative set".
- §16.1.6: converted (parametric 777 / bottom-up 720.8 kCAD, +8 %; it was 7 % before rounding). The "parametric" column is now described as catalogue-calibrated.
- §16.3: C1 = 1 260 kCAD; Σ for N = 10 corrected 8.00 → 7.99; constellation total ≈ 32.2 MCAD, saving 7.7 MCAD.
- §16.4: 1σ convention text; Fig 16.3 caption P50 725, P70 756, P80 775 kCAD, reserve 51 kCAD (7 %), CBE at P47; rule-of-thumb example 800 → 1 040 kCAD; UniSat-1 tables and observations converted.
- Problems 1–6 updated. Problem 1 key: CER hardware 2 305 kCAD (+13 % = 2 605) against COTS 132 kCAD (149). The CER over-predicts about 17×, and AOCS (42 %) and TT&C (26 %) account for most of the gap.

**S-curve (fig_cost_scurve.py).** Ruling 5: each element's ± x % is its standard deviation.
- normal: sd = x·CBE
- lognormal: median = CBE and sd = x·CBE, so σ_ln = √ln((1+√(1+4x²))/2)
- symmetric triangular: half-width x√6
- uniform: half-width x√3

The elements are the §16.1.6 bottom-up kCAD lines (bus 162.1, payload 91.5, I&T 30.4, SW 20.3, PM 33.0, launch 307.7, ground 12.7, ops 63.1).

Regenerated with `python3 make_all.py cost_scurve` (EN + FR, 2/2 OK); both PNGs checked by eye. The FR strings in `i18n_fr_strings.py` (fig_cost_scurve block) were replaced and use "k\$ CA". Output:
```
CBE=720.8  P50=724.6  P70=756.1  P80=775.2  P70/P50=1.043  P80/P50=1.070  P(cost<=CBE)=0.474
```
fig_cost_funnel: not affected (no currency; already ±1σ), so it was not regenerated.

## D. For the author

1. The §16.1.3 CER coefficients are the book's own illustrative values, not fitted to data. Confirm that this is acceptable, or supply licensed or PD CERs (PCEC CERs could be requested from NASA and quoted with citation).
2. The §16.1.6 bottom-up uses a COTS imager (91.5 kCAD), while Ch 12 §12.5.2 uses a custom telescope (237 kCAD). Ch 13 §13.6 already explains the difference. Agent E's re-baselining (ruling 3) may change Ch 12 masses and prices. §16.1.5 uses Ch 12 masses, so check it after E finishes.
3. The Peters logo is CC BY-NC-SA. It can sit in a CC BY book only as marked third-party content, and it makes commercial reuse of the credits page conditional.
