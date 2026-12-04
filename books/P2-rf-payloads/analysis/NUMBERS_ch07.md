# P2 Chapter 7 — number log

Script: `ch07_adsb.py` (reads `ch05_adc_sdr.json` for the HIGH capacity). Output `ch07_adsb.json`. Run 2026-12-01;
seed 1090. Inputs: `orbit.yaml` (513.0 km, 6371.0 km); ITU-M2413 (400 K, 2.6 MHz, 11 dBi, 25.7 dB at 500 km, 16.2 dB at
1500 km, 9 dB required); example frames from SUN2021 / PYMODES; CRC generator 0x1FFF409; CPR NZ = 15.
Assumptions (what-if, not extensions): 3 dBi nadir patch; 6.2 transmissions/s per aircraft all treated as 120 µs frames;
2 position squitters/s; orbit-average 200 aircraft; 24-byte record.

| Quantity | Value | Unit | Independent check |
|---|---|---|---|
| Noise (400 K, 2.6 MHz) | −108.4 | dBm | published −108.4 |
| Implied aircraft EIRP | 53.45 (221 W) | dBm | — |
| C/N at 1500 km, 11 dBi | 16.16 | dB | published 16.2 |
| 500→1000 km | 6.02 | dB | inverse square |
| C/N at 2608 km, 11 / 21.5 dBi | 11.4 / 21.9 | dB | — |
| What-if C/N nadir / horizon (3 dBi) | 17.5 / 3.4 | dB | — |
| Usable slant range; nadir angle; elevation | 1361; 62.5; 16.6 | km; deg; deg | slant from elevation 1361.35 km (10⁻¹⁰) |
| Usable ground radius; area; fraction of horizon area | 1215; 4.62×10⁶; 24 % | km; km² | H4 |
| C/N at 1361 km with 11 dBi | 17.0 | dB | 8 dB above 3 dBi case |
| Gain needed at horizon | 8.65 | dBi | — |
| Doppler max; fraction of B; time-scale error per frame; range change per frame | 25.6 kHz; 2.0 %; 2.8 ns; 0.85 m | — | H3 |
| P_clean at 100/250/500/1000/2000 | 0.862/0.689/0.475/0.226/0.051 | — | small-load linear 0.98512 vs exact 0.98523 (10 aircraft) |
| Update ≤ 8 s at 1000 / 2000 | 0.983 / 0.567 | — | — |
| Aircraft for 95 % update in 8 s | 1188 | — | — |
| Density at capacity | one per 3890 km² | — | — |
| CRC remainders: 3 examples / one bit flipped | 0 / non-zero | — | single-error detection |
| Decoded example: ICAO / TC / call sign | 4840D6 / 4 / KLM1023 | — | published |
| CPR global decode (even newer) | 52.25720° N, 3.91937° E | — | published; odd-latitude variant 52.26578° |
| NL at 0/30/45/52/60/70/80/86/87° | 59/51/42/36/29/20/10/3/1 | — | — |
| CPR zone 6°; half zone; usable radius / half zone | 667; 334; 3.6 | km; km; — | — |
| AIS slot / ADS-B frame | 222 | — | — |
| Eb/N0 − C/N | 4.15 | dB | 10 log(2.6) |
| PPM frame success MC (3000) vs theory at 0/2/4/6 dB | 0.0023 vs 0.0021; 0.095 vs 0.091; 0.548 vs 0.551; 0.928 vs 0.930 | — | theory (1−Q(√Eb/N0))¹¹² |
| P_b and frame error at 9 dB | 2.8×10⁻⁶; 3.1×10⁻⁴ | — | — |
| Frames/day at 200 aircraft; volume; share of HIGH | 7.95×10⁷; 1909 MB; 9.7× | — | dimensional |
| Thinned (1 per 8 s): records; volume; share | 2.16×10⁶; 51.8 MB; 26 % | — | — |
