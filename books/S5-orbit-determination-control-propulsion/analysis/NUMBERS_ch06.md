# S5 Chapter 6 — numbers

Run 2026-12-01, `python3 -I`. Sources of published values: [GPS-SPS-PS] Tables 3.4-1/3.4-2 (read 2026-12-01).

| Quantity | Value | Unit | Label | Script (item) | Inputs | Independent check |
|---|---|---|---|---|---|---|
| SIS URE 1σ (all AOD global 7.0 m 95 %) | 3.57 | m | C | ch06_gps_error_budget.py G1 | Gaussian, ÷1.96 | zero AOD 1.94 m, any AOD 4.95 m (ch06_problems.py T) |
| Ionosphere / multipath / receiver noise | 1.0 / 0.5 / 0.8 | m | A | G1 | stated assumptions | – |
| UERE (RSS) | 3.83 | m | C | G1 | – | – |
| Iono delay per TECU at L1 / 2025 / 2200 MHz | 0.1624 / 0.0983 / 0.0833 | m | C | G2 | 40.3 TEC/f² | dimensional check |
| PDOP over one orbit, 0° mask: min / median / max; in view | 1.12 / 1.52 / 2.41; 7–11 (median 9) | – | C | G3 | Walker 24/6/1 i 55°, a 26 559.7 km [A]; SGP4 EOSAT-1 | – |
| PDOP 10° mask: median / max; in view | 2.06 / 10.53; 4–10 | – | C | G3 | – | worst-case ratio 4.37 |
| Per-axis σ budget vs simulator at PDOP 1.8 / 1.2 / 1.52 | 3.98 vs 9.0 / 2.65 vs 6.0 / 3.37 vs 7.62 | m | C | G4 | UERE×PDOP/√3; sim 5 m×PDOP | ratio 2.26 |
| Tone ambiguity 100 / 500 kHz / 20 kHz | 1499 / 300 / 7490 | m | C | G5, P6.3 | c/(2f) | – |
| Passes in 48 h; per day; per station | 103; 51.5; 13.0/11.0/10.5/9.0/8.0 | – | C | ch06_tracking_geometry.py T1 | sim OrbitPropagator.contact_windows, 10 s | O1 NUMBER_LOG identical |
| Mean pass duration | 7.49 | min | C | T1 | – | O1 7.5 min |
| Range samples per day at 10 s | 2313 | – | C | T2 | X2 | Ch 7 numerical/WGS-84 model 2297 |
| Time in contact; longest / median gap | 0.231; 78.5 / 33.8 min | – | C | T3 | – | O1 79 min / 33 min (window edges) |
| Min |sub-satellite lat| in contact; fraction > 50° | 45.3°; 0.982 | – | C | T4 | – | – |
| Slant range in contact; max range rate | 514–2153 km; 7.08 km/s | – | C | T5 | – | O1 Ch 9 7.1 km/s, 2100 km |
| Round trip at 2153 km; motion | 14.4 ms; 109 m | – | C | ch06_problems.py T | – | – |
| Doppler one-way 2200 MHz / two-way 2025 MHz at 7.08 km/s | 52.0 / 95.6 | kHz | C | P6.4 | – | O1 Ch 9 ±52 kHz |
| 1 ppm oscillator → range-rate error | 299.8 | m/s | C | P6.4 | – | – |
| Ionosphere 20 TECU, 10° el.: mapping; one-way 2025/2200; two-way range | 2.79; 5.48 / 4.64 m; 5.06 m | – | C | P6.5 | thin shell 350 km | – |
| PDOP zenith + 3 at 30° / 0° | 2.67 / 1.63 (TDOP 1.53 / 0.58, GDOP 3.07 / 1.73) | – | C | P6.2 | – | – |
| Clock 12 ppm over 60 s / 1 orbit / 1 day | 0.72 / 68.03 / 1036.80 ms (5 / 517 / 7885 m) | – | C | P6.7 | baseline 12 ppm | – |
