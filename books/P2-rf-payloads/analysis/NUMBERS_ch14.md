# P2 — Chapter 14 number log (calibration, test and verification)

Scripts `analysis/ch14_yfactor.py` (JSON `ch14_yfactor.json`; uses `tools/testlevels` for TVAC ranges) and
`analysis/ch14_per_curve.py` (JSON `ch14_per_curve.json`, seeded), run 2026-12-03. Inputs: ch02 cascade
T_sys 371.3 K (`ch02_cascade.json`), ch04 T_sys with LPF 397.9 K (`ch04_front_end.json`); T_ant 290 K (E3);
IR-RF-01 400 K, IR-THM-01 −20..+50 °C operating, −30..+60 °C non-operating (Ch. 1 Table 1.5); NUMBERS H3 Doppler
3.81 kHz; ch02 Doppler rate 56.5 Hz/s; ch04 TCXO 324 Hz, IQ imbalance 0.2 dB / 1°; ITU-M1371 framing as in Ch. 6
(BT 0.4). [ASSUMPTION] ENR 15 dB ± 0.2 dB; cold source 296 K case; 1 s per state in 25 kHz; spectrum analyser NF
25 dB; Gaussian pre-detection BT 0.5; 1500 packets per point; 1 m and 0.5 m trihedrals; VHF D = 0.829 m.

| Quantity | Value | Unit | Independent check |
|---|---|---|---|
| T_e baseline / with LPF | 81.3 / 107.9 | K | inverse formula round trip exact |
| NF baseline / with LPF | 1.07 / 1.37 | dB | — |
| Y baseline / with LPF (ENR 15 dB) | 25.70 (14.10 dB) / 24.05 (13.81 dB) | — | — |
| NF for ENR error −0.2 / +0.2 dB | 1.57 / 1.17 | dB | slope 1.00 dB/dB (large-Y limit) |
| T_sys range for ±0.2 / ±0.1 dB ENR | 380.0–416.6 / 388.8–407.1 | K | 91.6 K per dB |
| Margin to 400 K; ENR uncertainty to show it | 2.13 K; 0.023 dB | — | — |
| Margin to 420 K | 22.1 | K | — |
| NF with 296 K source treated as 290 K | 1.44 (+0.07) | dB | corrected 1.37 |
| NF std, 1 s per state, 25 kHz | 0.0405 | dB | Monte Carlo 200 000 = linear propagation |
| Y at ENR 6 / 25 dB (LPF) | 5.91 / 23.65 | dB | — |
| Second stage: SA NF 25 dB behind 23.7 dB; with +20 dB preamp | 390 / 4.6 | K | Friis |
| Noise floor 25 kHz baseline / LPF | −128.9 / −128.6 | dBm | — |
| Cal source ENR 5 dB: floor rise | 5.19 | dB | — |
| Floor rise for T_ant 1000 K | 4.45 | dB | — |
| P14.1 T_e at NF 1.5 dB; Y at ENR 6 dB | 119.6 K; 3.82 (5.82 dB) | — | — |
| VHF far field: 2D²/λ; 10 λ | 0.74; 18.5 | m | — |
| 1:5 scale model frequency; monopole | 810 MHz; 92.5 mm | — | — |
| Trihedral RCS a = 1 m / 0.5 m at 9.65 GHz | 4340 m² (36.4 dBsm) / 24.3 dBsm | — | — |
| TVAC (tools/testlevels): GEVS protoflight / qual / acceptance | −30..+60 / −35..+65 / −25..+55 | °C | ECSS route protoflight −30..+60 (same) |
| Protoflight margin to non-operating limits | 0 / 0 | K | GEVS and ECSS |
| GEVS cycles system / total minimum; dwell system | 4 / 12; 24 h | — | ECSS cycles flagged [TO CONFIRM] by the tool |
| One unit TVAC cycle (90 K, 1 K/min, 2 h dwell + 1 h test) | 9 | h | — |
| C/N for PER 20 %: impaired diff / clean diff / coherent MSK ref | 9.87 / 9.98 / 2.34 | dB | — |
| C/N for PER 10 % / 1 % (impaired diff) | 10.76 / 12.37 | dB | — |
| E_b/N_0 − C/N | 4.16 | dB | 10 log(25000/9600) |
| Freq-estimate RMS error at C/N 10 dB | 23.2 | Hz | — |
| Sensitivity PER 20 % / 1 % (LPF floor) | −118.8 / −116.2 | dBm | vs ITU-M2084 −120 dBm: +1.2 dB |
| Horizon margin over PER 20 % | 8.7 | dB | Ch. 4 margin 8.6 dB with assumed 10 dB |
| Check CRC-16/X.25("123456789") | 0x906E | — | published check value |
| Check MSK decision error at Eb/N0 2/4/6/8 dB vs Q(√(2Eb/N0)) | 0.0377/0.0125/0.0023/0.00017 vs 0.0375/0.0125/0.0024/0.00019 | — | closed form |
| Check PER at 10 dB: measured / BER independent / BER paired | 0.182 / 0.331 / 0.182 | — | paired-error model |

The result closes NUMBERS assumption **A3** (required C/N 10 dB): 9.9 dB at 20 % PER for a one-bit differential
demodulator with impairments.
