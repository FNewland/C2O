# P2 Chapter 5 — number log

Script: `ch05_adc_sdr.py` (helper `ch05_orbit_util.py`: SGP4 from `orbit.yaml` TLE, GMST rotation, WGS-84 sites).
Output `ch05_adc_sdr.json`. Run 2026-12-01. Inputs: `orbit.yaml` (TLE, five stations, 5° masks); `subsystems/ttc.yaml`
(LOW 16 000, HIGH 128 000 bit/s, HIGH min elevation 10°, HK 1378.5 bit/s user / 1588 bit/s channel from the file's comment,
TC 4000 bit/s); `subsystems/payload.yaml` (20 000 MB, 8 segments); EXT E1, E4, E5, E7; NUMBERS H1, H3; AD9361 data sheet
Rev. G Table 5 (265 mA on 1.3 V, 2RX 5 MHz, 800 MHz); MC-PSA4 (56 mA at 5 V).

Assumptions: [ASSUMPTION A4] 10⁶ messages/day; headroom 12 dB; ENOB 10 for the non-ideal rows; RFIC interface 0.05 W;
FPGA 1.5 W active, 0.5 W idle; memory/TCXO/MCU 0.3 W; conversion efficiency 85 %; SEU: 30 Mbit configuration, 10 %
essential, 10⁻⁷ upsets/bit/day (D3 owns the physical value); 80 % usable SDR bandwidth (Ch 8 only).

## A. Contacts and downlink capacity (WE5.1)

| Quantity | Value | Unit | Independent check |
|---|---|---|---|
| Passes per day, 5° masks | 51.5 | /day | O1 log 51.5; per-station counts equal O1 log exactly |
| Passes with max elevation ≥ 10° | 42.0 | /day | O1 log 42.5 (10 s step, window ends) |
| Mean pass | 7.38 | min | O1 log 7.5 |
| Sum of pass durations | 22 790 | s/day | — |
| Union contact ≥ 5° / ≥ 10° | 19 775 (22.9 %) / 14 320 (16.6 %) | s/day | overlap 3015 s/day = sum − union |
| Frame efficiency η | 0.868 | — | 1378.5/1588 |
| Payload user rate LOW / HIGH | 12.5 / 109.7 | kbit/s | ηR − 1378.5 |
| Capacity LOW (all contact) / HIGH (≥ 10°) | 30.9 / 196.4 | MB/day | per-pass route reproduces H5 370.8 MB upper bound |
| Data ladder: decoded / soft bits / snippets / continuous IQ | 48 / 256 / 5120 / 33 178 | MB/day | dimensional |
| Decoded share of LOW / HIGH | 155 / 24.4 | % | — |
| Soft bits / snippets / IQ share of HIGH | 130 % / 26× / 169× | — | — |
| IQ per orbit; orbits to fill 20 000 MB | 2177; 9.19 | MB; orbits | = H5 |
| Segment 2500 MB holds decoded AIS | 52.1 days / 794 orbits | — | 2500/48 |
| IQ seconds/day in 20 % of HIGH; duty | 102; 0.12 % | s; — | — |
| Snippet fraction affordable after decoded | 2.9 | % | — |
| Decoded duty fitting LOW | 64 | % | 30.9/48 |
| Image 4 MiB at 128 kbit/s / at user rate | 262.1 / 306 | s | config comment 262.1 s |
| AIS day in image equivalents | 11.4 | images | — |
| 32-byte record share of HIGH | 16.3 | % | — |
| 4 MB bitstream uplink; passes | 8000; 18.1 | s; passes | — |

## B. Sampling and ADC (WE5.2)

| Quantity | Value | Unit | Check |
|---|---|---|---|
| Min complex / real rate, AIS 1+2 with Doppler | 82.6 / 165.2 | kS/s | 50 + 2(12.5+3.81) kHz |
| Bandpass windows (156–163 MHz): n=2, 3, 8, 21, 23 | 163–312; 108.67–156.0; 40.75–44.57; 15.52–15.60; 14.17–14.18 | MS/s | n_max = 23 |
| n=23 window width; half-width fraction | 7.9 kHz; 0.028 % | — | — |
| Chosen fs; aliases AIS1/AIS2/ch75/ch76 | 42.66; 8.668/8.618/13.868/13.818 | MS/s; MHz | direct aliasing |
| Sampled band edges; zone-7 / zone-9 overlay bands | 7.64–14.64; 135.6–142.6 / 178.3–185.3 | MHz | aliasing of overlay edges returns 7.64/14.64 MHz |
| Jitter-limited SNR at 162 MHz, 1 ps / 10 ps | 59.8 / 39.8 | dB | −20 log(2πfσ) |
| Noise in 25 kHz (344.7 K) | −129.2 | dBm | H1 |
| Strongest signal (nadir + 2.15 dBi); in-band spread | −93.75; 16.25 | dBm; dB | — |
| Required ADC SNR in 25 kHz | 57.5 | dB | limiting case 35.5 dB without headroom/margin |
| ADC SNR in 25 kHz: ideal 12b @61.44, ENOB10 @61.44, ENOB10 @1.92, ideal 8b @1.92, ideal 16b @10 | 104.9, 92.9, 77.8, 65.8, 121.1 | dB | 6.02N+1.76 = 74.0 dB for 12 bit |
| Processing gain 61.44 MS/s → 48 kS/s | 31.1 | dB | — |
| Min ENOB at 1.92 MS/s | 6.6 | bits | — |
| Noise rise, ADC 10 dB below | 0.41 | dB | 10 log 1.1 |

## C. DDC, processing, power, SEU

| Quantity | Value | Unit | Check |
|---|---|---|---|
| CIC R=10, N=4 at 1.92 MS/s: droop at 12.5 kHz | −0.24 | dB | DTFT of 37-tap impulse response: equal to 2×10⁻¹⁵ dB |
| CIC worst alias band attenuation (179.5 kHz) | −92.3 | dB | — |
| CIC bit growth | 13.3 | bits | N log2 R |
| MAC/s per channel; 4 ch; 8 ch | 18.7 M; 74.9 M; 149.8 M | MAC/s | itemised sum |
| Power: LNAs / RFIC / IO / FPGA / mem | 0.56 / 0.34 / 0.05 / 1.50 / 0.30 | W | — |
| Sum; from EPS line at 85 % | 2.75; 3.24 | W | inside E1 class estimate |
| Margin to E1 3.5 W | 0.26 (8.0 %) | W | — |
| FPGA power reaching 3.5 W | 1.72 | W | — |
| STANDBY power | 0.94 | W | — |
| Upsets/day; essential/day; MTBF essential | 3; 0.3; 80 | /day; /day; h | — |
| Fraction corrupted, 60 s scrub; messages lost/day | 1.04×10⁻⁴; 104 | —; /day | λT/2 |
| Scrub read rate | 0.5 | Mbit/s | 30 Mbit/60 s |
