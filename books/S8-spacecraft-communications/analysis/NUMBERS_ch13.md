# S8 — Numbers, Chapter 13 (EMC, RFI and self-compatibility)

Scripts run 2026-12-01 (Python 3.11, numpy, scipy, PyYAML), reading `sim/configs/eosat1/` read-only. Output files: `ch13_desense.json/.out`, `ch13_spur_scan.json/.out`, `ch13_conducted_emission.json/.out`, `ch13_problems.json/.out`. Labels: C calculated, A assumed, X extension.

## Assumptions used in Chapter 13

| ID | Assumption | Value | Basis / what replaces it |
|---|---|---|---|
| A13-1 | Transmit-chain gain and noise figure, modulator to PA output | 50 dB, 6 dB | typical small-transceiver line-up; replace with supplier's measured output noise density at 2025 MHz |
| A13-2 | Transceiver DC/DC switching frequency | 500 kHz | common value for small converters; replace with supplier value |
| A13-3 | UHF dipole to S-band patch coupling at 2187.5 MHz (incl. dipole gain at the harmonic) | 30 dB | antennas on different faces; replace with Chapter 11 simulation or measurement |
| A13-4 | Out-of-band blocking criterion at LNA input | −60 dBm | 10 dB below E5 maximum input −50 dBm |
| A13-5 | Diplexer receive-arm rejection at 2187.5 MHz | 0 dB (worst) or 40 dB | bracketing cases; Chapter 12 filter class |
| A13-6 | Converter input ripple, peak-to-peak | 10 % of DC input current, triangular | typical; replace with supplier CE data |
| A13-7 | Differential-mode CE limit on `ttc_tx` at 500 kHz | 20 dBµA | placeholder until S3 allocates bus ripple |
| A13-8 | Bus source impedance at PCDU output | 0.05 Ω | placeholder; S3 owns |
| A13-9 | Noise bandwidth of TC channel | 4 kHz (= symbol rate) | BPSK 4 kBd |

## Results

| Quantity | Value | Unit | Label | Script | Inputs | Independent check |
|---|---|---|---|---|---|---|
| Receiver noise temperature $T_{rx}$ | 359.2 | K | C | ch13_desense | NF 3.5 dB (E5) | $T_0(F-1)$; Appendix A table |
| $T_{sys}$ at receiver input | 649.2 | K | C/X | ch13_desense | E5 | equals E5's 649 K; Ch 6 script gives 649.23 K |
| $T_{sys}$ at antenna port | 728.4 | K | C | ch13_desense | E5 | Ch 6 script 728.45 K |
| Noise density | −170.5 | dBm/Hz | C | ch13_desense | 649.2 K | $kT_0$ = −173.98 dBm/Hz closed form |
| Noise floor, 4 kHz | −134.5 | dBm | C | ch13_desense | A13-9 | Ch 6 script −134.46 dBm |
| Sensitivity, 4 kbit/s, 9.6 dB | −124.9 | dBm | C | ch13_desense | `required_eb_n0_db` | N3 route −228.6 + 10log649 + 30 + 9.6 + 36.0, agrees to 0.05 dB |
| Desense at I/N −10 / −6 / 0 dB | 0.41 / 0.97 / 3.01 | dB | C | ch13_desense | — | limiting cases: 0 at I/N → −∞; 3.01 at 0 dB |
| I/N for 0.1 / 0.5 / 1 / 3 dB desense | −16.3 / −9.1 / −5.9 / 0.0 | dB | C | ch13_desense | — | inverse function round-trips to 1e-9 |
| E11 criterion (corrected) | −144.5 | dBm in 4 kHz | C | ch13_desense | noise floor − 10 dB | — |
| E11 as quoted (−135 dBm): I/N, desense | −0.5, 2.7 | dB | C | ch13_desense | — | finding S8-DR-20 |
| Interference leaving 3 dB uplink margin | −97.8 (I/N 36.7 dB) | dBm | C | ch13_desense | 39.7 dB (N3) | — |
| PA output noise density | −118.0 | dBm/Hz | C/A | ch13_desense | A13-1 | dimensional: kT0 + NF + G |
| PA noise in 4 kHz | −82.0 | dBm | C | ch13_desense | A13-1 | — |
| TX-to-RX rejection needed at 2025 MHz | 62.5 | dB | C | ch13_desense | A13-1, criterion | Ch 6 blocking-isolation 63.0 dB is a different mechanism (2200 MHz) |
| Two-tone products, order ≤ 3/5/7/9 | 12/30/56/90 | — | C | ch13_spur_scan, ch13_problems | — | closed form $N^2+N$ |
| Products within ±15 MHz of 2025 MHz, L1, L2 (order ≤ 7) | 0 | — | C | ch13_spur_scan | ttc.yaml; IS-GPS-200N | NUMBERS S3 reproduced at order 5 |
| Nearest product to RX / L1 / L2 | 2187.5 (+162.5) / 1750.0 (+174.6) / 1312.5 (+84.9) | MHz | C | ch13_spur_scan | — | hand: 5×, 4×, 3× 437.5 |
| OBC clock harmonics nearest RX / L1 / L2 | 2000 (−25.0) / 1600 (+24.6) / 1200 (−27.6) | MHz | C | ch13_spur_scan | 80 MHz (S6 E1) | 2025/80 = 25.3 |
| Clock harmonic in preselector | 2080 (26th) | MHz | C | ch13_spur_scan | 2025–2110 MHz | — |
| 2200 − 2×80 product | 2040 (+15.0 from RX) | MHz | C | ch13_spur_scan | — | arithmetic |
| DC/DC sidebands on carrier | 2200 ± 0.5, 1.0, 1.5 | MHz | C | ch13_spur_scan | A13-2 | — |
| DC/DC harmonic order at 2025 MHz | 4050 | — | C | ch13_spur_scan | A13-2 | — |
| UHF H5 offset from RX / DL / preselector edge | +162.5 / −12.5 / +77.5 | MHz | C | ch13_spur_scan | — | arithmetic |
| UHF H5 suppression needed (0 / 40 dB preselector) | 60.0 / 20.0 | dBc | C | ch13_conducted_emission | A13-3..5 | level chain by hand |
| UHF H5 EIRP at 40 dBc | −40.0 | dBW | C | ch13_conducted_emission | 30 dBm, 0 dBi | — |
| `ttc_tx` current at 11 W / 5 W; `ttc_rx` at 1.5 W | 0.382 / 0.174; 0.052 | A | C | ch13_conducted_emission | eps.yaml, 28.8 V | P/V |
| Load step 5→11 W; off→11 W on 0.05 Ω | 10; 19 | mV | C | ch13_conducted_emission | A13-8 | — |
| Ripple p-p; fundamental rms | 38.2 mA; 10.9 mA (80.8 dBµA; 114.8 dBµV on 50 Ω) | — | C | ch13_conducted_emission | A13-6 | FFT 15.4796 mA peak = closed form 15.4796 mA |
| Filter attenuation at 500 kHz for 20 dBµA | 60.8 | dB | C | ch13_conducted_emission | A13-7 | reverse 40log(f/fc) returns 60.8 |
| LC corner: one / two sections | 15.1 / 86.9 | kHz | C | ch13_conducted_emission | — | — |

## Problem answers (ch13_problems.py)

13.1: I/N 4.5 dB, desense 5.8 dB, margin 33.9 dB. 13.2: GPS floor −108.9 dBm, criterion −118.9 dBm, suppression 108.9 dBc (assumptions in problem: NF 2 dB, 2.046 MHz). 13.3: 1325.0, 3075.0, 3962.5, 4837.5 MHz; 97.4 MHz from L2. 13.4: $A_e$ 3.48 × 10⁻³ m², −4.1 dBµV/m. 13.5: order 4050, roll-off 144.3 dB, −63.5 dBµA. 13.6: 44.5 dB. 13.7: FSPL 164.6 dB, I −107.6 dBm, I/N 26.9 dB, desense 26.9 dB, margin 12.8 dB. 13.8: 90 products, closed form 90, no hits.
