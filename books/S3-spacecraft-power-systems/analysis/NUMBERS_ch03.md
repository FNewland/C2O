# NUMBERS — Chapter 3 (Solar cells)

Script: `analysis/ch03_cell.py`. Run 2026-12-01; output `analysis/out/ch03_cell.log` and `.json`.
Cell inputs: EXT-S3-01 (SoA2026 Table 3-1), area 30.18 cm² [ASSUMPTION EXT-S3-02], Rsh = 1e5 Ω cm² [ASSUMPTION].

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Isc / Imp | 0.5191 / 0.5043 | A | C | J × area | — |
| Fitted Iph / I0 / n / Rs | 0.5191 A / 8.26e-19 A / 2.539 / 0.102 Ω (3.07 Ω cm²) | — | C | 4 conditions, nested root search | residual 4e-16; model reproduces Voc, Isc, Vmp, Imp to rounding |
| Rsh sweep n (Rs) | 331 Ω: 1.321 (0.286); 500 Ω: 1.771 (0.214); 3313 Ω: 2.539 (0.102); 3.3 MΩ: 2.677 (0.083) | — | C | same fit | trend physical: n → ideal-diode value as Rsh → ∞ |
| Pmp per cell; FF | 1.216 W; 0.868 | — | C | Vmp Imp; FF formula | SoA Pmp 403 W/m² vs 402.9 |
| Efficiency at 1361 W/m² | 29.6 | % | C | 402.9/1361 | — |
| Datasheet reference irradiance | 1366.1 | W/m² | C | 403/0.295 | — |
| Config cell power density | 401.5 | W/m² | C | 1361 × 0.295 | 0.37 % below datasheet |
| Newton vs Lambert-W max difference | 2.5e-15 | A | C | 271 voltages | second method |
| Voc from diode equation | 2.700 (2.7001 without shunt) | V | C | fitted parameters | equals datasheet |
| ΔVoc at half sun | 18.0 mV/junction (n = 1); 45.7 mV (fitted stack) | V | C | nVt ln 2 | — |
| Imp/Isc, Vmp/Voc: data vs ideal n = 3 | 0.9715 vs 0.9690; 0.8930 vs 0.8999 | — | C | ideal diode, no resistances | explains n < 3 |
| Pmp change: Rsh −10 % / Rsh ÷ 10 / Rs × 2 | −0.016 / −1.30 / −2.13 | % | C | fitted model | — |
| Current at −5 V | 0.521 | A | C | no breakdown term | — |
| Config power factor 65 °C | 0.926 | — | C | — | — |
| Vmp, Jmp at 65 °C (EXT-S3-02) | 2.182 V; 17.08 mA/cm² | — | C | linear | power ratio 0.925 |
| Implied power coefficient | −0.00197 | 1/K | C | dVmp/Vmp + dJmp/Jmp | config −0.0020 (1.4 %) |
| Ideal dVoc/dT (γ = 3, n_i = 1) | −4.93 (−4.15 without T³) | mV/K | C | ΣEg 3.95 eV [ASSUMPTION nominal gaps] | 0.82 × EXT-S3-09 (−6.0) |
| Diode model at 65 °C (dVoc −6.0 mV/K) | Voc 2.478, Vmp 2.175 V, Pmp 1.113 W; coefficient −0.00228 /K; dVmp/dT −6.38 mV/K | — | C | translated model | brackets config with ideal case −0.00183 /K; dVmp within 3 % of EXT −6.2 |
| Diode model at −60 °C | Voc 3.228, Vmp 2.985 V, Pmp 1.445 W | — | C | translated model | +19 % power vs 28 °C |
| 18-cell string: cold Voc / hot Vmp | 58.1 / 39.3 | V | C | 18 × cell values | (computed in ch04 script) |
| Temperature for −10 % Pmp | 78 | °C | C | 28 + 0.10/0.0020 | — |
| AM0 table integral (0.205–2.95 µm) | 1342.9 | W/m² | C | Anspaugh 1996 Table 3-1 | table's own running integral reproduced to 0.012 mW/cm² |
| Junction cut-offs | 667 / 873 / 1851 | nm | C | hc/Eg | — |
| Ideal band currents top / middle / Ge | 23.8 / 14.6 / 42.0 | mA/cm² | C | QE = 1, spectrum scaled to 1361 | real Jsc 17.2 lies between middle and matched values |
| Matched current; top fraction x | 19.2; 0.806 | — | C | x J_top = (1−x) J_top + J_mid | Jsc/matched = 0.897 |
| Stack current: blue −5 % / +5 % | −5.0 / +1.2 | % | C | matched stack | limiting: asymmetric by construction |
| SoA fill factors | 3G30-Adv 0.868, XTJ-Prime 0.846, ZTJ 0.838; TJ range 0.828–0.868; Si 0.797 | — | C | SoA Table 3-1 | — |
| SoA implied reference irradiances | mostly 1346–1368; Z4J 1301; TASC inconsistent | W/m² | C | VmpJmp/η | — |
| 1U face, 80 % packing: Si / TJ | 1.83 / 3.22 | W | C | SoA Pmp | — |
