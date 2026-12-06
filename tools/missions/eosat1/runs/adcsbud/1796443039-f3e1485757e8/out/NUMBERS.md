| Label | Value | Unit | Kind | Tool | Version | Inputs SHA-256 | Date | Check |
|---|---|---|---|---|---|---|---|---|
| worst-case Gravity gradient torque | 2.19781e-07 | N m | estimated | c2o_adcsbud | 0.1.0 | 581bc488ff13 | 2026-12-05 | vector form, maximum over 65 341 nadir directions 2.1978e-07 N m (engineering estimate (no published numerical benchmark)) |
| worst-case Aerodynamic torque | 2.29056e-07 | N m | calculated | c2o_adcsbud | 0.1.0 | 581bc488ff13 | 2026-12-05 | 1/2 rho v^2 Cd A d with v = sqrt(mu/r) |
| worst-case Solar pressure torque | 1.15765e-07 | N m | calculated | c2o_adcsbud | 0.1.0 | 581bc488ff13 | 2026-12-05 | (S/c) A Cr d, S = 1361 W/m2 |
| worst-case Residual dipole torque | 5.53157e-07 | N m | calculated | c2o_adcsbud | 0.1.0 | 581bc488ff13 | 2026-12-05 | \|D\| B, B = 49.48 uT (magnetic pole); A m2 x T = N m |
| disturbance torque RSS | 6.48193e-07 | N m | calculated | c2o_adcsbud | 0.1.0 | 581bc488ff13 | 2026-12-05 | the sum 1.1178e-06 N m is the upper bound |
| momentum bound RSS x period | 3.6748 | mN m s/orbit | estimated | c2o_adcsbud | 0.1.0 | 581bc488ff13 | 2026-12-05 | period 5669.3 s (EOSAT-1 TLE mean motion 15.24 rev/day) (engineering estimate: whole RSS torque held constant in the body frame) |
| aerodynamic secular momentum per orbit | 1.29859 | mN m s/orbit | calculated | c2o_adcsbud | 0.1.0 | 581bc488ff13 | 2026-12-05 | T_aero x period |
| magnetic cyclic momentum amplitude | 0.250603 | mN m s | calculated | c2o_adcsbud | 0.1.0 | 581bc488ff13 | 2026-12-05 | T_mag / 2n (torque at twice the orbit rate) |
| aerodynamic torque, density case NRLMSIS 2.0 F10.7 70 | 8.73048e-09 | N m | calculated | c2o_adcsbud | 0.1.0 | 581bc488ff13 | 2026-12-05 | linear in rho: 1.1453e+05 N m per kg/m3 |
| aerodynamic torque, density case NRLMSIS 2.0 F10.7 140 | 5.37022e-08 | N m | calculated | c2o_adcsbud | 0.1.0 | 581bc488ff13 | 2026-12-05 | linear in rho: 1.1453e+05 N m per kg/m3 |
| aerodynamic torque, density case NRLMSIS 2.0 F10.7 200 | 1.27584e-07 | N m | calculated | c2o_adcsbud | 0.1.0 | 581bc488ff13 | 2026-12-05 | linear in rho: 1.1453e+05 N m per kg/m3 |
