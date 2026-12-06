| Label | Value | Unit | Kind | Tool | Version | Inputs SHA-256 | Date | Check |
|---|---|---|---|---|---|---|---|---|
| energy margin per orbit, EOL, worst_beta | 35.8569 | Wh | calculated | c2o_powerbal | 0.1.0 | ed6bafd66efa | 2026-12-05 | (gen 45.67 - load 22.90) W x 94.49 min |
| eclipse depth of discharge, worst_beta | 12.8946 | % | calculated | c2o_powerbal | 0.1.0 | 3bf743bc539b | 2026-12-05 | time-stepped SoC swing 12.91 points (periodic after 5 orbits, CV taper) |
| minimum SoC per orbit (periodic), worst_beta | 86.9516 | % | calculated | c2o_powerbal | 0.1.0 | 8d41ffdf4601 | 2026-12-05 | closed form: SoC_max - DoD within 0.1 point |
| energy margin per orbit, EOL, max_eclipse | 39.0685 | Wh | calculated | c2o_powerbal | 0.1.0 | 40174439b9e8 | 2026-12-05 | (gen 47.71 - load 22.90) W x 94.49 min |
| eclipse depth of discharge, max_eclipse | 13.3363 | % | calculated | c2o_powerbal | 0.1.0 | 63186923d129 | 2026-12-05 | time-stepped SoC swing 13.29 points (periodic after 4 orbits, CV taper) |
| minimum SoC per orbit (periodic), max_eclipse | 86.6076 | % | calculated | c2o_powerbal | 0.1.0 | dd2e50d3913c | 2026-12-05 | closed form: SoC_max - DoD within 0.1 point |
| NMC cycle life at maximum eclipse DoD | 27284.7 | cycles | estimated | c2o_powerbal | 0.1.0 | e77a3cf01f1e | 2026-12-05 | required 16699; ratio 1.63 (D1 sect. 9.3.2 fit N = A DoD^-k to Preger et al. (2020), J. Electrochem. Soc. 167, 120532 (25 C, 0.5C/1C, cycles to 80 % capacity)) |
| charge-discharge cycles per year | 5566.41 | 1/yr | calculated | c2o_powerbal | 0.1.0 | dbc43fb57ec4 | 2026-12-05 | 365.25 d / period |
