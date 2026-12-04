# S8 Chapter 4 — Numbers

Scripts (run 2026-12-01; outputs `*.out`): `ch04_occupied_bw.py` (independent numpy modulator: SRRC α 0.35 span 16 symbols, 16 samples/symbol, 40 000 symbols, GMSK BT 0.5 h 0.5; Welch PSD nperseg 4096, no detrend; spectra `ch04_psd.npz`), `ch04_pa_regrowth.py` (Rapp p = 2 [ASSUMPTION]; series `ch04_regrowth.npz`), `ch04_iq_imbalance.py`, `ch04_problems.py`. No simulator code imported.

## Envelopes and bandwidth (Table 4.2)

| Modulation | PAPR 99.99 % (dB) | Min envelope / rms | 99 % BW / Rs | Label |
|---|---|---|---|---|
| BPSK NRZ | 0.00 | 1.00 | 20.3 (closed-form sinc²; Welch capped at 11.1 by ±8 Rs sample band) | C |
| BPSK SRRC | 3.98 | 0.00 | 1.164 | C |
| QPSK SRRC | 3.75 | 0.00 | 1.164 | C |
| OQPSK SRRC | 3.41 | 0.43 | 1.164 | C |
| GMSK BT 0.5 | 0.00 | 1.00 | 1.03 (per bit rate) | C |

Checks: SRRC Welch 1.164 vs analytic raised-cosine 1.167 (0.3 %); GMSK envelope constant to machine precision.

Rungs: SAFE/LOW/HIGH (1+α)Rs 3.11/49.76/99.51 kHz; 99 % analytic 2.69/43.00/86.00 kHz (Welch 2.68/42.90/85.81); HIGH as BPSK 199.02 kHz; HIGH as GMSK 99 % 152.0 kHz; occupied Hz per bit/s 3.11 (SAFE, LOW), 0.78 (HIGH). 99 % bandwidth BPSK at 1e-5: required Eb/N0 9.59 dB.

PCM/PM (Table 4.1): β 0.8/1.0/1.1/1.2/1.3 rad → carrier −3.14/−5.35/−6.87/−8.82/−11.45 dB, data −2.89/−1.50/−1.00/−0.61/−0.32 dB (cos²β, sin²β).

PAPR → peak power for 2.0 W mean QPSK: 4.74 W.

## Spectral regrowth (Table 4.4)

| Point | QPSK ACPR | OQPSK ACPR | GMSK ACPR | Out-of-band power Q/OQ/G |
|---|---|---|---|---|
| IBO 20 (OBO 20.0) | −49.7 | −49.7 | −33.7 | 0.00/0.00/0.08 % |
| IBO 3 (OBO 3.68/3.66) | −33.8 | −33.0 | −33.7 | 0.08/0.10/0.08 % |
| IBO 0 (OBO 1.85/1.78) | −26.6 | −26.1 | −33.7 | 0.44/0.49/0.08 % |
| OBO 1.0 (IBO −2.35/−1.95) | −22.8 | −23.1 | −33.7 | 1.04/0.96/0.08 % |
| Hard limiter | −16.6 | −19.1 | −33.7 | 5.68/2.41/0.08 % |

ACPR ≤ −30 dB [ASSUMPTION criterion]: QPSK OBO 2.73 dB (IBO 1.6), OQPSK OBO 2.88 dB (IBO 1.9). E9 point (rating 33 dBm = 1 dB below saturation [ASSUMPTION]): output 31.27 dBm = 1.34 W; cost 1.74 dB; HIGH Troll 5° margin 25.97 → 24.24 dB. Checks: linear-limit ACPR equals unamplified waveform (−49.7 dB); GMSK invariant under AM/AM; hard-limit ordering QPSK > OQPSK > GMSK.

## I/Q imbalance (Table 4.5)

| Case | IRR (dB) | Small-angle IRR | EVM QPSK (%) | Loss QPSK / BPSK (dB) |
|---|---|---|---|---|
| 0.5 dB, 0° | 30.82 | 30.57 | 2.88 | 0.07 / 0.00 |
| 0 dB, 5° | 27.20 | 27.20 | 4.37 | 0.15 / 0.01 |
| 0.5 dB, 2° (rfsim example) | 29.46 | 29.27 | 3.37 | 0.09 / < 0.01 |
| 0.5 dB, 5° (CCSDS 401 §2.4.12A limit) | 25.63 | 25.56 | 5.23 | 0.22 / 0.01 |
| 1.0 dB, 2° | 24.42 | 23.95 | 6.01 | 0.28 / < 0.01 |

Checks: zero imbalance → infinite IRR and zero loss; ideal required Eb/N0 9.59 dB (= configured 9.6 dB). Modem allowance 0.7 dB (E4) − 0.22 dB = 0.48 dB left.

## Problem answers (`ch04_problems.py`)

4.1: 9.9 kHz. 4.2: 3.75 dB, 0, OQPSK 0.43. 4.4: 24.42 dB. 4.6: −6.87 / −1.00 dB. 4.7: 8PSK 44.4 Msym/s, 60.0 MHz; QPSK 66.7 Msym/s, 90.0 MHz; 12.97 vs 9.59 dB (penalty 3.38 dB).
