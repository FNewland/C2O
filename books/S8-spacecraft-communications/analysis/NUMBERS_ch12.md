# NUMBERS — Chapter 12 (Feeds)

Run 2026-12-01. [A] = assumption pending datasheets (E10).

| Value | Unit | Label | Script | Inputs | Independent check |
|---|---|---|---|---|---|
| Patch mismatch 0.18 dB (VSWR 1.5); 0.3 dB ↔ VSWR 1.70 | dB | C | ch12_feed_cascade.py | E4 | closed form |
| Mismatch uncertainty source 1.3 / patch 1.5: −0.23 / +0.22 dB | dB | C | ch12_feed_cascade.py | [A: source VSWR 1.3] | |
| Dissipative 1.0 dB (coax 0.3 m × 1.0 dB/m [A], 2 SMA × 0.1 [A], switch 0.5) | dB | C | ch12_feed_cascade.py | E4, E10 | reference cascade 1.000 |
| T vs ABCD cascade difference 2 × 10⁻¹⁶ | — | C | ch12_feed_cascade.py | | second method |
| Monte Carlo (20 000): mean 1.31, p95 1.72, max 2.13, min 1.02 dB; 44 % > 1.3 dB | dB | C | ch12_feed_cascade.py | [A: switch 1.2, SMA 1.05] | min ≥ dissipative |
| Feed noise 75 K at 290 K | K | C | ch12_feed_cascade.py | | |
| Cable phase 1149°, 3.83°/mm | deg | C | ch12_feed_cascade.py | [A: εr 2.1] | |
| 50 Ω microstrip 3.44 mm (εeff 2.78); 128.5 Ω 0.42 mm (2.47), quarter wave 21.7 mm | mm | C | ch12_matching.py | RO4003C | synthesis re-analysed to 10⁻⁹ Ω |
| Closed-form square patch: TL res 2222.6 MHz, RL 4.85 dB, 1.72 dB loss at 2200 | | C | ch12_matching.py | | |
| Retuned side 36.35 mm (+0.37), R_edge 330 Ω, probe 13.4 mm | | C | ch12_matching.py | | |
| L-section 0.52 pF shunt, 8.56 nH series, Q 2.37 | | C | ch12_matching.py | | |
| BW RL10: 20.6/20.8/21.4 MHz; VSWR2 22.2/22.0/22.6 MHz (QW/L/probe) | MHz | C | ch12_matching.py | | ABCD vs line formula 7 × 10⁻¹⁵ dB |
| RX rejection 93 dB; TX noise −82.0 dBm/4 kHz; TX rejection 62.5 dB | dB | C | ch12_diplexer_isolation.py | Ch 13: −60 dBm, −118 dBm/Hz, −144.5 dBm | |
| Fixed channel N 4/3, IL 8.80/6.14 (Qu 500), 2.20/1.53 (Qu 2000); full band N 8/6, 2.73/1.93, 0.68/0.48 | dB | C | ch12_diplexer_isolation.py | [A: Qu 500, 2000] | g(N=3) = 1.0316, 1.1474 tabulated |
| Front-end 1.68 dB → −123.7 dBm (cavity); 3.73 dB → −121.7 dBm (ceramic) | | C | ch12_diplexer_isolation.py | E5 | |
| Multipactor coax gap 0.826 mm (b/a 2.30, Ø 2.92), fd 1.82 GHz·mm, Vmin 199 V (φ 32.5°), 236 V (0°), 76 eV; patch edge 1.524 mm, 3.35 GHz·mm, 678 V, 259 eV | | C | ch12_multipactor.py | 2.2 GHz | numerical transit = 1.000 half period; ratio 3.40 = (d ratio)² |
| V peak 14.1 / 17.0 V; patch edge 25.7 V; margins 21.4 / 28.4 dB; threshold power 275 W | | C | ch12_multipactor.py | 2 W, VSWR 1.5 | |
| Problems: 0.91–1.03 dB; 70.7 Ω, 1.86 mm, 20.9 mm; N 7, 0.58 dB; 2.81 dB; 3.83°/mm; 0.3 mm gap 26.3 V, 10 eV, 3.8 dB | | C | ch12_problems.py | | |
