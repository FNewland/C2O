# NUMBERS — Chapter 3 (Standards, Tailoring and the Project's Plans)

Script: `analysis/ch03_tailoring.py` (run 2026-12-01). Inputs: applicability matrix and Appendix H decisions typed in the
script (D2 proposal); ECSS-E-ST-10C Rev.1 Table A-1 rows read by column position from the PDF text (typed in the script);
NPR 7123.1D SE-07…SE-23 (sections 3.2.2.1…3.2.18.1); `analysis/d2_extensions.yaml` (margins, ΔV lines, Isp);
`subsystems/prop.yaml` (masses, density, tank, pressures, interlocks). Labels: K config, C calculated, A assumption.

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| 3.1 | Applicability matrix entries; A / M / N | 32; 9 / 23 / 0 (rerun 2026-12-15; EEE components moved from N to M to agree with D4, owner ruling) | — | A→C | Table 3.1 [ASSUMPTION: D2 tailoring decisions] | by branch M 1A 4M; E 6A 11M; Q 8M; U 1A; launch 1A (sums 32) |
| 3.2 | NPR 7123.1D App. H process rows FC / T / NA | 7 / 10 / 0 | — | A→C | Table 3.2 | script asserts IDs SE-07…SE-23 in order (17) |
| 3.3 | Table A-1 rows (to CDR-start rows); documents expected at PDR; finalised at PDR | 29; 23; 10 | — | C | ECSS-E-ST-10C Rev.1 Table A-1 | finalised list matches rows whose last cross is PDR |
| 3.4 | EOSAT-1 project documents carrying the PDR set | 7 | — | A | EOSAT_DOC map | every PDR DRD mapped (asserted) |
| 3.5 | Compound allowance limiting cases: all-D Phase A; all-A Phase C | 44; 10.25 | % | C | 1.2×1.2, 1.05×1.05 | = D1 §8.4 text (44 %, ~10 %) |
| 3.6 | D2-DR-02 ΔV capability; required EOSAT-1 rule; ESA rule; margins | 66.9; 64.1; 74.0; +2.8 / −7.2 | m/s | C | prop.yaml; ESA-MARGIN | = NUMBERS.md 3.1–3.6; ESA by hand 40.84 + 33.2 |
| 3.7 | Option 2 propellant for 74.0 m/s; increment; volume; wet mass | 0.4436 kg; +44 g; 358 cm³ of 560 (now 323); 12.44 kg | — | C | rocket equation; density 1240 kg/m³ | 0.400/1240 = 323 cm³ (prop.yaml comment) |
| 3.8 | Option 2 ullage; end-of-blowdown pressure | 202 cm³; 7.95 bar (now 9.33; floor 6.0) | — | C | isothermal P·V = const, 22 bar BOL | now: 22 × 237/560 = 9.33 bar (prop.yaml) |
| 3.9 | Option 3 (405 km perigee, 30.1 m/s) ESA-rule requirement; margin | 69.6; −2.8 | m/s | C | prop.yaml comment 405 km / 30.1 m/s | (38.9 − 34.3 + 30.1) × 1.05 + 33.2 |
| 3.10 | Break-even margin on maintenance lines (5 % on calculated) | 57 | % | C | (66.9 − 40.84)/16.6 − 1 | — |
| P3.7 | Total allowance with 10.1 % equipment, system 20 / 10 / 5 % | 32.1 / 21.1 / 15.6 | % | C | NUMBERS.md 1.4 | 1.101 × 1.10 − 1 = 21.1 % by hand |
