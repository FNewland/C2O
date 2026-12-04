# P2 — Chapter 11 number log (GNSS reflectometry)

Every computed number in `chapters/11_gnss_reflectometry.md` comes from the scripts below, run on 2026-12-01
(C2O working tree, sim configuration as in `NUMBERS.md`). Inputs: **config** = `sim/configs/eosat1/`;
**[ASSUMPTION]** = chosen for the what-if and stated in the chapter text; source keys as in `SOURCES.md`.
The text quotes these values rounded as shown. Rerun: `python3 analysis/<script>`.

## Script `analysis/ch11_gnssr.py`

Inputs: config `orbit.yaml` TLE, altitude_km 513.0, earth_radius_km 6371.0; SGP4 one orbit (5669 s) at 10 s; GPS constellation as Chapter 10 [ASSUMPTION]; L1 1575.42 MHz, 1.023 Mchip/s (ISGPS200); P_inc −158.5 dBW (ISGPS200 minimum); [ASSUMPTION] nadir gain 6 dBi, |R|² 0.65, mss 0.02 (0.01, 0.03), T_coh 1 ms, 1000 looks (RUF2016 1 s), T_sys 344.7 K (H1); DDM grid 0.5 km over ±90 km, 0.25-chip and 250 Hz bins; DDM product 17 × 11 × 4 B × 4 SP at 1 Hz; CYGNSS 14 dBi, 510 km (RUF2016).

| Quantity | Value | Unit | Inputs | Independent check |
|---|---|---|---|---|
| C/A chip length | 293.05 | m | c/1.023 MHz |  |
| Despreading gain, 1 ms | 30.1 | dB | 10 log 1023 |  |
| Max |θ_tx − θ_rx| at solved specular points | 0.0003 | deg |  | Snell check over 1 orbit |
| Zenith-GPS limiting case: offset from sub-satellite point | 0.02 | m |  | expected 0 |
| Mean SPs, incidence < 30° | 1.51 | — |  | analytic 1.52 |
| Mean SPs, incidence < 45° | 3.34 | — |  | analytic 3.52 |
| Mean SPs, incidence < 60° | 6.39 | — |  | analytic 6.55 |
| Min SPs < 45° | 2 | — |  |  |
| Max SPs < 45° | 5 | — |  |  |
| Analytic, < 30° | 1.52 | — | cap (1−cos(γ+ψ))/2 |  |
| Analytic, < 45° | 3.52 | — |  |  |
| Analytic, < 60° | 6.55 | — |  |  |
| SP ground distance, 30° | 271 | km |  |  |
| Off-nadir, 30° | 27.6 | deg |  |  |
| SP ground distance, 45° | 459 | km |  |  |
| Off-nadir, 45° | 40.9 | deg |  |  |
| SP ground distance, 60° | 748 | km |  |  |
| Off-nadir, 60° | 53.3 | deg |  |  |
| 1-chip iso-delay radius, flat | 17.34 | km |  | closed form √(2hδ+δ²) identical |
| 1-chip iso-delay radius, sphere | 16.09 | km |  |  |
| Area inside 1-chip contour (sphere) | 814 | km² |  |  |
| Ellipse semi-axes at 30° | 20.0, 17.3 | km | flat |  |
| Ellipse semi-axes at 60° | 34.7, 17.3 | km | flat |  |
| Glistening radius (1/e), mss 0.02 | 145 | km | 2h√mss |  |
| Equivalent GPS EIRP (zenith, 20 189 km) | 24.0 | dBW |  |  |
| Receiver speed | 7616 | m/s | TLE mean motion |  |
| Noise per correlator, 1 ms | -173.2 | dBW | kT/T_coh |  |
| DDM peak power | -178.8 | dBW |  |  |
| Peak delay | 0.25 | chip |  |  |
| Peak SNR, 1 ms | -5.6 | dB |  | energy check below; CYGNSS scaling below |
| Peak SNR after 1000 looks | 9.4 | dB | +15 dB |  |
| Peak SNR, mss 0.01 | -2.6 | dB |  |  |
| Peak SNR, mss 0.03 | -7.3 | dB |  |  |
| Wind sensitivity mss 0.01 vs 0.03 | 4.7 | dB |  |  |
| Flat-mirror limit P_inc G |R|² | -154.37 | dBW |  |  |
| Model total scattered power (1200 km square) | -154.19 | dBW |  |  |
| Model − mirror | 0.18 | dB |  | energy conservation limiting case |
| Peak SNR, 14 dBi at 510 km | 2.4 | dB | RUF2016 gain/altitude |  |
| CYGNSS-like − EOSAT-1 | 8.0 | dB |  | expected 8 dB + 0.03 dB |
| Delay-waveform peak, 800 vs 513 km | -1.91 | dB |  | 1/h predicts −1.93 dB |
| 10 log(513/800) | -1.93 | dB |  |  |
| DDM peak bin, 800 vs 513 km | -1.10 | dB |  |  |
| SNR after 1 s with 3 dBic | 6.4 | dB |  |  |
| First Fresnel radius (coherent), √(λh) | 312 | m |  |  |
| Effective area for 6 dBi at L1 | 0.019 | m² | η 0.6 |  |
| Fraction of −Z face | 85 | % | 0.0226 m² |  |
| Full DDMs per day | 258.5 | MB |  |  |
| Share of HIGH capacity (H5) | 70 | % |  |  |
| Share of LOW capacity (H5) | 557 | % |  |  |
| Share of refined HIGH payload capacity (196.4 MB/day, ch05 WE5.1) | 132 | % | added at review 2026-12-03 | 258.5/196.4 |
| Share of refined LOW payload capacity (30.9 MB/day, ch05 WE5.1) | 836 | % | added at review 2026-12-03 | 258.5/30.9 |
| Observables only per day | 2.8 | MB |  |  |
| mss error per dB of calibration error | 0.0042 | — | secant 0.01–0.03 |  |