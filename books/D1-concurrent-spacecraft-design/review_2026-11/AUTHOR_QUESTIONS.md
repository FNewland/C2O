# Author decisions — status after the 27 Nov 2026 follow-up pass

The 25 questions of the first pass were ruled on by Franz on 27 Nov 2026 (see DECISIONS.md) and implemented by agents E, C, R1, R2 and F (reports E.md, C.md, R1.md, R2.md, F.md). What remains open:

## A. The running example no longer closes (agent E)
With the equipment re-baselined to current datasheets, **EOSat-3U is red on three budgets**:
- **Mass:** CBE 4.06 kg; margin 2.6 % (uniform margins) / 9.9 % (item-by-item) against the 3U limit.
- **Power:** imaging mode needs 16.6 W against an 8 W allocation; downlink 20.5 W against 10 W (S-band 2 W RF needs ≈ 11 W DC). The array (31 W BOL needed vs 42 W wings, 20 % margin, amber) and battery (43 Wh vs ≥ 23 Wh, green) still close.
- **Cost:** hardware ≈ 494 kCAD against a 505 kCAD ceiling (2 %).
UniSat-1 closes (CBE 651 g; peak 3.3 W covered by the battery in passes; orbit-average margin 69 %).
**Decision:** keep EOSat-3U red as a teaching point (the book already uses a "red line" in Ch 12 §12.5.3 to show a CDF iteration), or re-select lighter / lower-power equipment so the baseline closes? And should Ch 8 Table 8.4 (pre-selection power allocation) be re-baselined to the equipment values, or stay as the allocation the equipment is checked against?

## B. Cost model (agent C)
The Ch 16 CER table is now the book's own illustrative set (form cited to the public-domain NASA Cost Estimating Handbook; USCM/SSCM/PCEC named but not reproduced). Acceptable, or seek permission to reproduce a published set?

## C. Small confirmations
1. JAXA headcount: official only to March 2018 (1 525); text says ~1 500–1 600. OK? (R1)
2. NASA/TM-20250006822's low-LEO dose case is 550 km at 6° inclination; cited as published. (R1)
3. RADARSAT-2 "still operating in late 2026" rests on GCAT's TOp "*" (operational to date). Confirm. (R1)
4. Fig 7.1 uses an exaggerated eccentricity to show ω on the SSO example. OK? (R1)
5. Ch 21 keeps the S-band Doppler (±52 kHz) in brackets beside the corrected UHF ±10.3 kHz. Keep or drop? (R2)
6. Reaction-wheel values come from a listing site because the Rocket Lab datasheet page could not be fetched; FEEP thruster and ISIS 1U frame masses unchecked. (E)

## D. Limits of the plagiarism check
Chapters were compared by word-sequence against freely available sources (about 90 for Ch 0–5, 60 for Ch 16–24, plus NASA/ECSS/CCSDS/GEVS/CDS/Wikipedia/vendor pages for Ch 6–15) and several dozen exact-phrase web searches; only the CC deed text (now attributed) was found copied. Paywalled textbooks (SMAD, Gilmore, Sutton, Wertz ADCS, Vallado) could not be compared in full text — run an iThenticate/Turnitin check through uOttawa before publication.
