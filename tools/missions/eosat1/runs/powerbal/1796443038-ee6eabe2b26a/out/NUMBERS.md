| Label | Value | Unit | Kind | Tool | Version | Inputs SHA-256 | Date | Check |
|---|---|---|---|---|---|---|---|---|
| energy margin per orbit, EOL, worst_beta | 10.1876 | Wh | calculated | c2o_powerbal | 0.1.0 | 59b8873795f8 | 2026-12-05 | (gen 45.67 - load 39.20) W x 94.49 min |
| eclipse depth of discharge, worst_beta | 22.0728 | % | calculated | c2o_powerbal | 0.1.0 | d6fc8d5da45a | 2026-12-05 | time-stepped SoC swing 22.10 points (periodic after 8 orbits, CV taper) |
| minimum SoC per orbit (periodic), worst_beta | 75.9387 | % | calculated | c2o_powerbal | 0.1.0 | 09745b2310e5 | 2026-12-05 | closed form: SoC_max - DoD within 0.1 point |
| energy margin per orbit, EOL, max_eclipse | 13.3992 | Wh | calculated | c2o_powerbal | 0.1.0 | ce5e97221099 | 2026-12-05 | (gen 47.71 - load 39.20) W x 94.49 min |
| eclipse depth of discharge, max_eclipse | 22.829 | % | calculated | c2o_powerbal | 0.1.0 | 9460e9dd6b39 | 2026-12-05 | time-stepped SoC swing 22.76 points (periodic after 8 orbits, CV taper) |
| minimum SoC per orbit (periodic), max_eclipse | 75.9058 | % | calculated | c2o_powerbal | 0.1.0 | 832e5604db23 | 2026-12-05 | closed form: SoC_max - DoD within 0.1 point |
| NMC cycle life at maximum eclipse DoD | 9931.89 | cycles | estimated | c2o_powerbal | 0.1.0 | bfe3b6ea3649 | 2026-12-05 | required 16699; ratio 0.59 (D1 sect. 9.3.2 fit N = A DoD^-k to Preger et al. (2020), J. Electrochem. Soc. 167, 120532 (25 C, 0.5C/1C, cycles to 80 % capacity)) |
| charge-discharge cycles per year | 5566.41 | 1/yr | calculated | c2o_powerbal | 0.1.0 | dbc43fb57ec4 | 2026-12-05 | 365.25 d / period |
