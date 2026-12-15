# NUMBERS — Chapter 8 (safety)

Script: `analysis/ch08_safety.py` (run 2026-12-01; numpy, PyYAML). Rerun: `python3 analysis/ch08_safety.py` (`--json`).

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Battery energy | 360 | kJ | [C] | 100 Wh | = H6 |
| Battery capacity | 3.47 | Ah | [C] | 100 Wh / 28.8 V | 18650-class cell (~3.5 Ah) |
| Energy per cell; cell voltages | 12.5 Wh; 3.60 V nom, 4.20 V max | – | [C] | 8S1P | Li-ion cell window |
| Short-circuit bound | 672 A; 22 579 W; full energy in 16 s | – | [C] | 33.6 V, 0.05 Ω (model) | upper bound only |
| Ullage BOL | 237.4 | cm³ | [C] | 560 − 400/1.24 | EOL check 9.33 bar = `prop.yaml` |
| p0·V0 | 522.3 | J | [C] | | dimensional check |
| Pneumatic BOL iso / adi (N₂) / adi (He) | 1608 / 764 / 555 | J | [C] | γ 1.4 (X7), 5/3 | adi < iso for γ > 1 |
| Pneumatic EOL iso / adi | 1160 / 613 | J | [C] | isothermal blowdown to 9.33 bar | both → 0 at 1 atm (limit computed 0.0) |
| Battery / tank isothermal | 224 | – | [C] | | – |
| 2 L at 10 bar: iso / adi He | 4579 / 1799 (pV 2000 J; 2.85 × EOSAT-1 iso) | J | [C] | Problem 8.3 | – |
| Inadvertent operation, q = 1e-3 [A] | 1e-3 / 1e-6 / 1e-9 (1, 2, 3 inhibits) | – | [C] | independent | – |
| With β = 0.05 [A] | 2: 5.09e-5; 3: 5.00e-5 | – | [C] | β-factor | common term βq = 5e-5 dominates |
| Independent hardware inhibits in dispenser | S-band TX 3 (4 listed); UHF beacon 3; deployables 3 (4 listed); propulsion 3 (6 listed). Rerun 2026-12-15 on the series chain of three separation switches, one in the return (before: beacon 2 with two switches) | – | [C] | eps.yaml, ttc.yaml, prop.yaml, X8 | CDS 2.3.7/2.3.8/2.1.4 require 3 |
| Separation timer vs CDS 2.4.5 | 30 vs 45 (shortfall 15) | min | [C] | `simulation.yaml` 1800 s | series-baseline finding (V1/V2) |
