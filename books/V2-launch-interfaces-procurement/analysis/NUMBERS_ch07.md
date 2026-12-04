# Numbers — Chapter 7 (Launch safety and the safety data package)

Script: `analysis/ch07_safety.py` (run 2026-12-03; output `ch07_results.json`). Imports `00_baseline_check.py` (H2).

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Battery energy full / at 90 % SoC | 360 / 324 | kJ | C | eps.yaml 100 Wh; simulation.yaml 90 % | 100 × 3600 J |
| Pressurant energy (N₂, isentropic) | 863 | J | C | H2d | bounds 1439 J (to vacuum), 1843 J (isothermal) |
| Battery / pressurant ratio | 375 | × | C | 324 kJ / 863 J | hand |
| Pressurant as % of 20 000 J threshold | 4.3 | % | C | [SXRPUG] Table 5-7 | hand |
| Fault tolerance RF path (in dispenser) | 2 | faults | C | X2: 3 switches in series | brute-force subset search agrees |
| Fault tolerance premature deployment | 2 | faults | C | X2 | brute-force agrees |
| Fault tolerance propellant, naive / X4 counting | 4 / 2 | faults | C | 5 series barriers; X4 paths {line, LV-A, FCV}, {line, LV-B, FCV} | brute-force agrees |
| Fault tolerance of TX after separation, before 45 min | 0 | faults | C | only software timer | by definition (timer not an inhibit, CDS 2.3.7.2) |
| S-band EIRP HIGH / NOM; UHF | 9.98 / 3.99; 1.0 | W | C | ttc.yaml 5 W, 2 W @ 3 dBi; 1 W @ 0 dBi | 10^(10.0/10) = 10.0 W |
| Power density at 1 m HIGH / NOM / UHF | 0.794 / 0.318 / 0.08 | W/m² | C | S = EIRP/(4πr²) | inverse-square check: ratio at 2 m = 0.25 |
| UHF wavelength / far-field distance | 0.686 / 0.34 | m | C | 437.5 MHz; [ASSUMPTION: dipole 0.34 m tip to tip] | 2D²/λ |
| P7.2 MEOP | 113.6 bar abs, 1634 psid | – | C | 100 bar × 333.15/293.15 | Charles' law by hand |
| P7.2 stored energy / upper bound | 10 518 / 14 206 | J | C | 0.5 L, γ 1.40 | isentropic < pV/(γ−1) |
| P7.6 density at 0.5 m (HIGH) | 3.18 | W/m² | C | — | 4 × 0.794 |
| P7.7 inhibits / FT | 3 / 2 | – | C | 2 switches + FET | brute force |
