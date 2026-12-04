# P2 Chapter 4 — number log

Script: `ch04_front_end.py` (JSON alongside). Run 2026-12-01. Inputs: `ttc.yaml` (beacon 437.5 MHz, 1.0 W,
1000 bit/s, SID 11 28 B / 30 s; S-band 2200 MHz, 2.0 / 5.0 W; band 435–438 MHz), MC-PSA4 table and absolute
maxima, series baseline OBC clock 80 MHz, `obdh.yaml` 12 ppm, ch02 baseline T_sys 371.3 K.
[ASSUMPTION] isolation beacon→LNA 20 dB, S-band→LNA 30 dB; SAW stopband 40 dB; LPF passband loss 0.3 dB,
stopband capped at 50 dB; LO phase noise −100 dBc/Hz at 25 kHz (P4.1), −150 dBc/Hz far-out; TCXO ±2 ppm;
image-band signal −60 dBm; LNA-B (P4.3) NF 1.5 dB, G 15 dB, OIP3 40 dBm.

| Quantity | Value | Unit | Independent check |
|---|---|---|---|
| LNA @162 MHz: IP1dB / IIP3 | −3.6 / 7.8 | dBm | OP1dB−G+1; OIP3−G |
| LNA @437.5: gain / IP1dB | 22.3 / −2.0 | dB / dBm | — |
| LNA @2200: gain / IP1dB | 12.6 / 9.2 | dB / dBm | — |
| LNA @1090: NF / gain / OIP3 | 0.78 / 17.8 / 33.4 | — | — |
| Beacon key time / duty / keys per day / slots per key | 0.224 s / 0.75 % / 2880 / 8.4 (≤10) | — | 28×8/1000 |
| Beacon at LNA: level / over IP1dB / below abs max | +10.0 / +12.0 / 7.0 | dBm / dB / dB | — |
| S-band 2 W / 5 W at LNA, vs IP1dB | +3.0 (−6.2) / +7.0 (−2.3) | dBm (dB) | — |
| Isolation for 10 dB backoff: beacon / S-band 2 W / 5 W | 42.0 / 33.8 / 37.7 | dB | — |
| Pre-LNA rejection needed: beacon / S-band 5 W | 22.0 / 7.7 | dB | — |
| IM3 hand vs two-tone simulation (−60/−40/−30 dBm) | agree to 1×10⁻⁷ dB | — | numerical FFT of cubic amplifier |
| SFDR (25 kHz, floor −128.9 dBm) | 91.2 | dB | IM3 at Pin_SFDR = floor (0.0 dB) |
| Pin at SFDR / compression DR | −37.7 / 125.3 | dBm / dB | — |
| IM3 of two nadir ships | −303 (174 dB below floor) | dBm | — |
| IM product grid (gcd) | 12.5 | MHz | — |
| Spur hits order ≤7 in AIS/LR/ADS-B bands; within 25 MHz | 0; 0 | — | brute-force loop: 0 |
| Tunable-band hits (order ≤5, AIS 1/2) | 0 | — | — |
| Nearest grid points: 162.5 MHz (order 78), 1087.5 MHz (order 100) | 0.525 / −2.5 | MHz | Diophantine 35m+176n=k |
| OBC 2nd harmonic: to AIS 1 / AIS 2 / ch 76 | 1.975 / 2.025 / 3.175 (79 channels) | MHz | — |
| OBC 13th / 14th harmonic vs 1090 | −50 / +30 | MHz | — |
| P4.1 reciprocal mixing: rel / max blocker / nadir ship | −56.0 dB / −72.9 dBm / −151.9 dBm | — | — |
| P4.2 LO / image high; low | 172.675 / 183.375; 151.275 / 140.575 | MHz | f ± 2 IF |
| P4.2 rejection needed | 60.0 | dB | — |
| P4.3 PSA4: T_sys / floor / IIP3 / SFDR | 346.9 K / −109.0 / 15.6 / 83.1 | — | — |
| P4.3 LNA-B: T_sys / floor / IIP3 / SFDR | 409.6 K / −108.3 / 25.0 / 88.9; +0.72 dB | — | — |
| IRR 0.1 dB/0.5°; 0.2 dB/1°; 0.5 dB/3° | 42.8; 36.8; 28.2 | dB | small-error 4/(ε²+φ²): 36.7 dB |
| LPF (7th-order Butterworth, 230 MHz): att @162 / 437.5 / 2200 | 0.03 / 39.1 / 137 (cap 50) | dB | — |
| Order for 22 dB at beacon; its att @162 / @437.5 | 4; 0.26 / 22.4 | dB | — |
| With LPF: beacon at LNA / backoff | −29.1 / 27.1 | dBm / dB | — |
| With LPF: S-band 5 W at LNA / backoff | −43.0 / 52.3 | dBm / dB | — |
| With LPF: T_sys / penalty / horizon C/N / margin | 397.9 K / 0.30 dB / 18.6 / 8.6 | — | loss at T₀ costs its own value |
| P4.4 max LPF loss for 400 K / slope | 0.32 dB / 0.92 K per 0.01 dB | — | bisection |
| Level diagram beacon (no LPF): LNA in / out / RFIC | +9.7 / sat. 20.3 / −19.7 | dBm | crude saturation at P1dB+1 |
| Level diagram beacon (LPF): LNA in / out / RFIC | −29.4 / −7.1 / −47.1 | dBm | — |
| Reciprocal mixing of beacon (far-out −150 dBc/Hz): at RFIC / at antenna / below floor | −153.1 / −174.2 / 45.3 | dBm / dBm / dB | gain ahead 21.1 dB |
| TCXO ±2 ppm at 162 MHz; OBC 12 ppm at 162 MHz | 324 / 1944 | Hz | — |
