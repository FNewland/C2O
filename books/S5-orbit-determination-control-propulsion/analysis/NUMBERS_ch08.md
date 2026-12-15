# S5 Chapter 8 — numbers

Run 2026-12-01, `python3 -I`; sgp4 2.27; simulator propagator imported from `sim/packages/smo-common`.

| Quantity | Value | Unit | Label | Script (item) | Independent check |
|---|---|---|---|---|---|
| TLE ndot/2; B* | 1.00e-6 rev/day²; 1.000e-5 ER⁻¹ | – | CFG | ch08_bstar.py S1 | – |
| B from B*; C_D A/m; drag area at 12.378 kg | 7848 kg/m²; 1.274e-4 m²/kg; 7.2 cm² | – | C | S2 | ρ0 0.15696615 kg/m²/ER |
| SGP4 mean-a decay; implied by ndot/2 | −1.453; −0.601 | m/day | C | S3 | same order |
| Configuration decay; ratio | −37.49; 25.8 | m/day; – | C | S4 | GPS batch k 0.032 → 31 |
| Equivalent B*; its decay; implied B | 2.5803e-4 ER⁻¹; −37.69 m/day; 304.2 kg/m² | – | C | S5 | run with scaled B* |
| SGP4 (TLE) − SGP4 (equiv. B*) along-track day 1/3/7 | −2.592 / −23.293 / −126.968 | km | C | S6 | ¾ n Δȧ t² 2.6 / 23.3 / 126.8 (n from the TLE; review 2026-12-03, was 126.3 with n at R_E + 513 km) |
| Two-year decay SGP4 / configuration | 1.06 / 27.4 | km | C | ch08_problems.py T | – |
| Day-1 fit numerical→SGP4 RMS xyz; max | 4.2/6.39/6.79; 18.9 | m | C | ch08_sgp4_vs_numerical.py N1 | – |
| No drag: along-track day 1/3/7; max radial / cross | 18 / 644 / 4404 m; 10 / 49 m | – | C | N2 | – |
| Configured drag: along-track day 1/3/7; max radial | 2.745 / 24.137 / 130.648 km; 1660 m | – | C | N2 | analytic 126.8 km (ratio 1.030) |
| Osculating a over one orbit min/max/mean; Brouwer a; Kepler a | 6859.45/6878.35/6868.94; 6868.88; 6871.93 | km | C | ch08_problems.py P8.3 | orbit.yaml 6868.9 |
| apply_delta_v 0.85 m/s: residual; a before/after; Δa | 0.050 mm, 0.0001 mm/s; 6871.9289/6873.4553 km; 1526.4 m | – | C | ch08_tle_fit.py F1 | 2aΔv/v 1533.9 m (−0.49 %) |
| New elset vs numerical post-burn, +1 orbit/+6 h/+24 h along | −81.8 / −336 / −1137.3 | m | C | F2 | old elset vs unburned −126.9/−509.2/−1795.7 |
| Old − new elset at +24 h along; time | 216.0 km; 28.4 s | – | C | F3 | 3πΔa rule 219.2 km; O1 34 s/(m/s) → 28.9 s |
| Post-burn TLE a, T | 6873.45 km, 94.520 min | – | C | P8.1 | – |
| B* for B 77.9 | 1.0075e-3 | ER⁻¹ | C | P8.2 | – |
| OPM: duration at 0.33 N; Δm at 220 s | 31.9 s; 4.88 g | – | C | P8.6 | – |
| Alpha-5 E1234/J0042; 270000/339999 | 141234/180042; T0000/Z9999 | – | C | P8.7 | TraCSS-Spec-004 range to 339 999 |
| OEM along-track 1σ +24/+72 h, B 77.9 | 553 / 4959 | m | C | ch08_write_oem.py O1 | ch05 E2 536 m (density term) |
| radial / cross 1σ +24/+72 h | 10/25; 1/3 | m | C | O1 | – |
| OEM with B 21.3: along +24/+72 h | 2025 / 18204 | m | C | O2 | – |
| Radial floor mistake: along +24 h | 2072 | m | C | O4 | – |
| OEM size | 4321 lines, 73 covariance blocks | – | C | O3 | – |
| X3 72 h margin | 0.8 | % | C | ch08_problems.py T | – |
| float32 spacing at 6900 km / 7.6 km/s; epoch rounding | 0.500 m / 0.488 mm/s; 0.160 m / 0.114 mm/s | – | C | ch08_problems.py T | IEEE-754 |
| Drift bound per day; 2 s timing | 63 m; 15.2 km | – | C | ch08_problems.py T | – |
