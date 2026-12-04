# S4 Chapter 11 — Number log

Script `ch11_budget_eosat1.py`, run 2026-12-01; reads `out/ch10_sim.json`. Assumptions X11-1 to X11-5 are in `EXTENSIONS_ch11.md`.

| Quantity | Value | Unit | Inputs | Independent check |
|---|---|---|---|---|
| MEKF steady state NOMINAL: filter σ X/Y, actual noise-driven, gain; Z filter, actual | 7.29″, 5.25″, 0.197; 12.19″, 11.78″ | — | MEKF6 settings [config]: ARW 0.001 °/√s, bias 2.8e-5 °/s τ 1800 s, NEA 6″/40″, inflation √(3²+15²) = 15.3″ | AR(1) closed form σ² = ((1−K)²q + K²r)/(1−(1−K)²) gives 4.8″ for FINE (problems script 4.83″) |
| MEKF FINE (4 fixes): filter X/Y, actual, gain; Z filter, actual | 7.08″, 4.81″, 0.206; 9.20″, 8.24″ | — | as above | as above |
| Filter's own 3σ total (as 0x02A7): FINE / NOMINAL | 0.0113 / 0.0133 | deg | — | Manual §7: typical ~0.015° |
| AKE lines (1σ per axis) | 4.81, 3.00, 15.00, 15.00, 3.54, 4.02, 0.23 | arcsec | see Table 11.1 | — |
| AKE RSS 1σ; 3σ per axis; radial 3σ | 22.60″; 67.8″ = 0.0188°; 0.0266° | — | — | Two biases 88 % of variance (450/510.8) |
| AKE after alignment calibration (3″ residuals) | 26.6″ = 0.0074° per axis (3σ) | — | [ASSUMPTION residual 3″] | — |
| ST2 only: raw body-Y NEA; after MEKF | 28.6″; 7.02″ | — | √((6 cos45)² + (40 sin45)²) | — |
| Control error per axis; APE 1σ; 3σ per axis; radial | 17.8″; 28.8″; 0.0240°; 0.0339° | — | pointing_sigma 0.007° total [config] / √2 | Simulator σ 17.3″/17.7″ |
| APE with simulator-modelled terms only: 1σ; radial 3σ | 23.97″; 0.0283° | — | estimator, LF, misalignment, control | Simulator 99.73 % radial 0.0166° (lower: fixed misalignment vector, temporal) |
| Rotation about LOS 1σ; swath; 3σ edge displacement | 23.0″; 274 km; 46 m (1.37 GSD) | — | swath 2h × 22.528 mm / 84.5 mm [config optics] | payload.yaml comment: 273 km |
| Simulator FINE 4 wheels: n; mean X/Y; σ X/Y; 99.73 % |e| X/Y; radial mean; radial 99.73 % | 894 s; −13.9″/5.2″; 17.3″/17.7″; 54.3″/47.3″; 25.8″; 59.6″ (0.0166°) | — | ch10_sim_loop.py, first 60 s dropped | Misalignment vector (15, −10.5, 6)″ [code] |
| Simulator RPE (8 s windows) mean X/Y; 99.73 % X/Y | 6.8″/7.0″; 22.2″/21.0″ | — | 9-sample windows | Deadband analysis |
| Same on three wheels: radial 99.73 %; RPE 99.73 % X/Y | 72.1″; 24.0″/16.9″ | — | — | — |
| Deadband drift (RSS torque): accel; exit time; rate-gate time; 8.4 s drift | 4.32e-6 rad s⁻²; 6.4 s; 8.1 s; 31.4″ | — | 0.648 µN m / 0.150 kg m²; band 0.005° = 18″ [config] | — |
| Deadband drift (aero torque): accel; exit; rate gate; 8.4 s | 1.53e-6; 10.7 s; 22.9 s; 11.1″ | — | 0.229 µN m | — |
| Rate gate in arcsec/s; motion in 8.4 s; ratio to RPE; RPE-consistent rate | 18″/s; 151″; 23×; 0.80″/s | — | 0.005 °/s [config] | — |
| Imbalance allocation 2″: U_d; U_s | 1.45e-6 kg m² (1454 g mm²); 2.91e-5 kg m (29 g mm) | — | I 0.150, r 0.05 m [ASSUMPTION X11-5] | θ = U_d/I, rigid body above bandwidth |
| Imbalance allocation 1″ (P11.8) | 727 g mm²; 14.5 g mm | — | — | Half |
| IFOV; RPE as pixels | 13.43″; 0.50 | — | payload.yaml | H8 |
| Orbit-periodic 5″: σ; naive 3σ | 3.54″; 10.61″ | — | — | — |
| 0.25 pixel | 3.36″ | — | — | — |
| Alignment 30″: AKE 3σ; APE 3σ; margin | 0.0287°; 0.0323°; 68 % | — | — | — |
| Linear sum of 3σ lines vs RSS | 0.0528° vs 0.0240° per axis | — | — | — |
