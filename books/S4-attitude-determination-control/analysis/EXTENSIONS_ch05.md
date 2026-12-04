# S4 Chapters 5–8 — EOSAT-1 extensions used or proposed (one file for the four chapters)

No new EOSAT-1 parameter values are proposed by Chapters 5–8. The chapters use the existing volume extensions and label them `[EXTENSION]` where they are the subject:

- **E4** (star-tracker Sun exclusion 45°, MDA-NST standard baffle): Chapter 5 WE5.3, Chapter 7 §7.4.4, Chapter 8 WE8.4 (21.5 min blind arc).
- **E5** (gyro bias as a datasheet quantity, 0.8 °/h): Chapter 5 WE5.4, Chapter 8 WE8.4 (modelled as a Gauss–Markov σ of 0.8 °/h with τ = 1800 s, an assumption stated in the text).
- **E6** (wheel imbalance) remains unsourced; Chapter 6 §6.1.3 and Problem 6.6 use an assumed 1 × 10⁻⁷ kg m as a problem input only, not as an EOSAT-1 value.

Assumptions used only inside worked examples or problems (not EOSAT-1 values): injected magnetometer bias (300, −200, 150) nT (WE5.1); Earth albedo 0.30 and lit fraction 0.25 (§5.3.2, P5.5); 2° per vector in the TRIAD illustrations (Table 7.1).

Recommendations that would become configuration or procedure values if the author accepts the findings (see CHANGES_ch05.md to CHANGES_ch08.md): magnetometer calibration arc of at least one day or with attitude variety (S4-DR-51); centre-of-mass to thrust-axis offset ≤ 0.4 mm for disposal burns (S4-DR-62).
