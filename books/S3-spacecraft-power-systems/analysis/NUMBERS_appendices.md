# S3 — Number log, appendices A–C

Pass 1, 2026-12-01. Rerun from `analysis/` after the chapter scripts:

    python3 A_derivations.py; python3 B_datasheet.py; python3 C_validation.py

Appendix B's table is `out/B_datasheet.md`, generated from the configuration and the chapter outputs and pasted
verbatim; Appendix C's table is `out/C_validation.md`. Appendices D (glossary) and E (findings register) contain no
new computed numbers; E quotes numbers from the chapter logs.

| ID | Quantity | Value | Unit | Label | Script / inputs | Independent check |
|---|---|---|---|---|---|---|
| NA.1 | Cylindrical eclipse fraction, β −30.66°: formula / point test | 0.357557 / 0.357555 | — | C | A_derivations.py, 400 000 points | sampling resolution |
| NA.2 | Same at β = 0 | 0.378596 / 0.378595 | — | C | — | — |
| NA.3 | Conical umbra / total; cylindrical | 0.355785 / 0.359325; 0.357557 | — | C | ch02_geometry.conical_shadow | bracket |
| NA.4 | Face-average closed form / quadrature, β −30.66° and −20.62° | 45.668843 / 45.668843; 47.711745 / 47.711745 | W | C | 200 000 points | relative 7e-12 |
| NA.5 | Lambert-W vs root finding, max difference | 2.5e-13 | A | C | 271 voltages, ch05 cell at 28 °C | — |
| NA.6 | Buck ripple at OP1: formula / simulation | 0.15966 / 0.15966 | A | C | Vout 29.98 V, D 0.767, L 291.7 µH, 150 kHz | ch09 N9.14 0.162 A with loss-adjusted duty |
| NA.7 | ECM step: Euler error dt 1 s / 10 s; final value | 0.039 / 0.398 mV; −0.3198 V | — | C | −0.8 A, 0.32 + 0.08 Ω, 300 s | analytic |
| NA.8 | Rainflow: sine 10 periods; hand sequence | 9.5 full cycles of range 10 (+ two halves of 5); 3 entries, full range 3 | — | C | — | by hand |
| NA.9 | EOSAT-1 nominal: cycles ≥ 1 point; mean range; damage per orbit | 4; 11.2 points; 2.65e-5 | — | C | ch13_sim_runs nominal trace | one 13.34 % cycle per orbit: 3.67e-5 (1/27 285, H5.5) |
| NA.10 | Worst (first 6 orbits): cycles; mean range; damage per orbit | 6; 22.0 points; 1.30e-4 | — | C | unshed worst trace | 4.9 × nominal |
| NB.1 | Appendix B table | 42 rows | — | R/C | B_datasheet.py | every row names its source |
| NC.1 | D1 EOSat-3U chain: P_EOL / P_BOL / A | 18.48 W / 21.45 W / 0.0704 m² | — | C | C_validation.py; D1 ch. 9 inputs | D1 prints 18.49 / 21.45 / 0.0704 |
| NC.2 | Cell MPP from the fit: Vmp / Jmp / Pmp | 2.411 V / 16.71 mA/cm² / 402.9 W/m² | — | C | ch05_cell_model | SoA2026 Table 3-1 |
| NC.3 | β analytic − simulator max; to day 330; eclipse fraction max difference | 0.54°; 0.48°; 0.0022 | — | C | ch13_validation rows | tolerance 0.5° / 0.01 |
