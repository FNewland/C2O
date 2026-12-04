# P2 Chapter 8 — number log

Script: `ch08_geoloc.py` (helper `ch05_orbit_util.py`; Monte Carlo arrays `ch08_doppler_mc.npy`, `ch08_tdoa_mc.npy`).
Output `ch08_geoloc.json`. Run 2026-12-01; seeds 8, 27, 3. Inputs: `orbit.yaml` TLE; H1 (C/N 19.3 dB at horizon, T_sys
344.7 K); AD9361 56 MHz bandwidth; BARNES2017 error levels (0.05°, 50 ns, 100 Hz); Ch 6 message success rates.
Assumptions: σ_f = 10 Hz per measurement; noise uncertainty ±0.5 dB; 80 % usable SDR bandwidth, 5 ms settle, 100 ms dwell
(choice); emitter 45° N 56° W (choice); twin 100 km behind (what-if); interferometer phase error 5°.

| Quantity | Value | Unit | Independent check |
|---|---|---|---|
| Min SNR, P_d 0.9, P_fa 10⁻⁶, 25 kHz: 26.7 ms / 100 ms / 10 s | −5.9 / −9.0 / −19.2 | dB | Gaussian approx −6.3 / −9.2 / −19.2 |
| Single sample (M = 1); gain of one burst | +13.2; 19.1 | dB | asymptotic 14.1 dB |
| SNR wall at ±0.5 dB | −6.4 | dB | ρ − 1/ρ |
| P_d at −10 dB, 100 ms, P_fa 10⁻³ | 0.956 | — | — |
| Horizon AIS excess over burst threshold / wall; 25 dB weaker power | 25.2 / 25.7 dB; 40 mW | — | — |
| Survey: tunings; revisit; bin width; data rate; looks per pass | 3; 0.315 s; 937.5 Hz; 1.25 MB/s; ~1800 | — | — |
| Noise per 1 kHz RBW | −143.2 | dBm | kTB |
| AOA σ, VHF 0.3 m / L-band 0.2 m (5° phase) | 4.9° (44 km) / 0.75° (6.7 km) | — | nadir 513 km; 0.05° → 0.45 km |
| Unambiguous baseline at 162 MHz | 0.93 | m | λ/2 |
| Doppler pass: max el; duration; measurements | 39.7°; 527 s; 264 | — | — |
| Doppler span; max rate | 7.35 kHz; 39.4 Hz/s | — | < 2 × 3.81 kHz |
| CRLB semi-axes; σ north / east; σ f0 | 0.54 × 0.35 km; 0.36 / 0.54 km; 0.93 Hz | — | MC (300): 0.40 / 0.54 km, 1.00 Hz (ratio 1.11 / 1.00) |
| MC median radial error | 0.57 | km | — |
| Mirror solution; RMS residual; Δχ² | 42.79° N 69.22° W; 10.9 Hz; 312 | — | cross-track offset 531 km |
| Major axis at σ_f 1 Hz | 54 | m | linear scaling |
| Bias from 0.01 ppm drift | 0.30 | km | — |
| AIS burst check: bursts all / Arctic; ellipses | 66 / 44; 1.08×0.70 / 1.34×0.84 km | — | √(264/66) = 2.0 |
| 10 km spoof offset in Arctic σ | 7.5 | — | — |
| N. Atlantic bursts surviving per pass | 1.7 | — | — |
| TDOA gradient under midpoint; range-difference per km | 663 ns/km; 199 m | — | — |
| Range-rate per 100 Hz at 162 MHz; 50 ns range error | 185 m/s; 15.0 m | — | — |
| Snapshot ellipse 50 ns/100 Hz @162 MHz; @1 GHz; 1 Hz | 164×0.088; 26.6×0.088; 1.64×0.088 | km | MC at 1 Hz: RSS 1.644 vs CRLB 1.643 km; frequency ratio 6.2 |
| 60 snapshots, both / TDOA only | 0.073×0.014 / 0.073×0.014 | km | — |
| GMSK RMS bandwidth; E/N0 of a burst | 1.91 kHz; 5.1×10⁴ | — | — |
| Burst timing σ one receiver / TDOA | 0.26 / 0.37 µs (7.3 × 50 ns) | — | — |
| FDOA error from 1 ppm at 162 MHz | 162 | Hz | — |
