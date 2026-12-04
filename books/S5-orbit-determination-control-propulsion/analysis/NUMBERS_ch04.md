# S5 Chapter 4 — numbers

Run 2026-12-01, in this order: `ch04_sso.py` (≈3 min), `ch04_third_body_inclination.py` (reads ch04_sso.json),
`ch04_frozen.py` (≈4 min), `ch04_beta_eclipse.py`, `ch04_rgt_search.py`, `ch04_injection.py` (reads ch04_sso,
ch03_j2_rates, ch04_third_body_inclination), `ch04_coverage.py`, `ch04_problems.py`.
`[ASSUMPTION: rideshare injection dispersion ±0.1° inclination, ±10 km altitude (3σ); V2 to replace with the
reference launcher's user-guide values]`. Sentinel-2 values from [S2-MISSION].

| Quantity | Value | Unit | Script | Independent check |
|---|---|---|---|---|
| i_SSO first order, a = R_E + 513 / Keplerian a / Brouwer a | 97.451 / 97.378 / 97.367 | deg | ch04_sso | c2o_core VALIDATION.md §3: 97.451 for a = R_eq + 513 km and 97.367 with the Brouwer a (identical); its 97.411 uses a = 6367.6 + 513 km, treating 513 km as WGS-84 geodetic, which ch01_baseline shows it is not (see CHANGES_ch01) |
| i_SSO SGP4 secular / Cowell J₂–J₄ | 97.3910 / 97.3905 | deg | ch04_sso | orbit.yaml 97.391 (WGS-72) / 97.390 (WGS-84) |
| Cowell node rates at 97.30 / 97.50° | 0.97364 / 1.00017 | °/day | ch04_sso | slope 0.1327 °/day/deg ≈ SGP4 0.1326 |
| Sentinel-2 i_SSO first order at 786 km | 98.544 | deg | ch04_sso | published 98.62 |
| i_SSO at 200 / 1200 km; max SSO altitude | 96.33 / 100.42; 5974 | deg; km | ch04_injection | — |
| Node rate (SGP4) at 98.0 / 97.45 / 97.39° | 1.06638 / 0.99348 / 0.98552 | °/day | ch04_sso | — |
| LTAN drift at 98.0 / 97.45 / 97.39° | +117.9 / +11.44 / −0.186 | min/yr | (Ω̇ − Ω̇☉) × 1461 | orbit.yaml: ~2 h/yr, +0.38 h in 2 yr, −22 s in 2 yr |
| LTAN drift per 0.01° / 0.1° of i | 1.94 / 19.38 | min/yr | ch04_sso | — |
| LTAN at T-0 (mean Sun) | 10.078 | h | c2o_core ltan_from_raan | O1 NUMBER_LOG 10:01 with apparent Sun (equation of time ≈ 3.5 min) |
| di/dt, zonal only / + Sun / + Sun + Moon (Cowell 60 d) | −2.8e-9 / −1.0565e-4 / −1.3835e-4 | °/day | ch04_sso | analytic Sun 60 d −1.0491e-4 (0.7 %); Moon −2.52e-5 vs −3.27e-5 |
| di/dt annual estimate (Sun 1 yr + Moon 60 d) | −0.0465 | °/yr | ch04_third_body_inclination | Cowell 60 d −0.0505 °/yr |
| LTAN error from third-body drift, 1 / 2 yr (annual estimate) | −4.50 / −18.02 | min | ½ ∂Ω̇/∂i di/dt t² | Cowell rate: −4.90 / −19.58 |
| Inclination bias centring the drift / remaining max LTAN error | +0.0465 / 4.50 | deg / min | ch04_third_body_inclination | — |
| Plane change for 2-yr drift (0.093°) | 12.36 | m/s | 2v sin(Δi/2) | — |
| β range over first year (days from T-0) | −31.18 (344) to −20.76 (94) | deg | ch04_beta_eclipse (c2o_core) | O1 NUMBER_LOG −31.2 to −20.8 |
| Eclipse, cylindrical / conical umbra | 33.71–34.93 / 33.54–34.78 | min | c2o_core eclipse_duration, r = a | NUMBER_LOG 33.2–35.2 (SGP4 orbit, varying height); c2o_core numerical fraction 0.35672, 0.36968 = analytic |
| β* (no-eclipse limit) | 68.15 | deg | c2o_core beta_star | — |
| LTAN 09:40: β / eclipse | −35.93 to −25.21 / 32.70–34.33 | deg / min | ch04_beta_eclipse | — |
| LTAN 10:30: β / eclipse | −24.09 to −13.94 / 34.46–35.26 | deg / min | ch04_beta_eclipse | — |
| LTAN 06:00: β / max eclipse / days with eclipse | −89.83 to −59.17 / 22.42 / 27.7 % (30 Oct–10 Feb) | deg / min / – | ch04_beta_eclipse | — |
| Nodal revs per day (SGP4) | 15.2302 | rev/day | ch04_rgt_search | coverage sim: 15.233 ascending crossings/day over 30 d |
| Nodal / anomalistic / Keplerian period | 94.549 / 94.488 / 94.488 | min | ch04_rgt_search | — |
| Adjacent track spacing at equator | 2631.3 | km | 2πR_E/ν | — |
| J₂ model bias vs SGP4 at EOSAT-1 | 0.0101 | rev/day | ch04_rgt_search | applied to trial orbits |
| Nearest RGT 198/13: Δa / Δv / grid | −0.19 / 0.10 / 202.4 | km / m/s / km | ch04_rgt_search | Hohmann vs v Δa/2a agree to < 0.1 % |
| Other RGTs (Table 4.3) | see ch04_rgt_search.json | | | — |
| Track offset after 13 d | −18.7 | km | ch04_rgt_search | coverage gaps 4 + 9 = 13 d |
| Manual's 5-day claim: revolutions / offset | 76.151 / 397.6 | – / km | ch04_rgt_search | — |
| Drag da/dt (design) / dν/da | −37.44 m/day / −0.003315 rev/day per km | | ch04_rgt_search | 2.47 m per orbit × 15.24 = 37.6 m/day (r convention differs) |
| Grid drift 10 d / 30 d; days to 2 km | 16.3 / 147.0; 3.5 | km; day | ch04_rgt_search | — |
| Sentinel-2 altitude from 143/10 (J₂ model) / grid | 786.12 / 280.2 | km | ch04_rgt_search | published 786 km |
| Frozen e (Keplerian / Brouwer a) | 0.0010766 / 0.0010771 | – | ch04_frozen | Cowell centre 0.0010802, SGP4 0.0010815 |
| e-vector circle radius, Cowell / SGP4 | 0.000120 / 0.000122 | – | ch04_frozen | TLE e 0.00012 |
| Circulation period, Cowell / SGP4 | 102.36 / 102.40 | day | ch04_frozen | J₂ perigee period 102.3 d |
| Orbit-mean e range | 0.00096–0.00120 | – | ch04_frozen | — |
| a e_f / a e_TLE | 7.40 / 0.82 | km | ch04_frozen, ch04_injection | — |
| Δv to remove the off-frozen e / per 1e-4 | 0.457 / 0.381 | m/s | v Δe / 2 | — |
| Plane change 0.01 / 0.05 / 0.1° | 1.33 / 6.65 / 13.29 | m/s | 2v sin(Δi/2) | — |
| Altitude bias cancelling 0.01 / 0.05 / 0.1° | 2.64 / 13.19 / 26.38 km; 1.46 / 7.31 / 14.62 m/s | | ch04_injection | — |
| LTAN drift per 10 km altitude / Δv 10 km | −7.35 min/yr / 5.54 m/s | | ch04_injection | Hohmann 5.535 m/s |
| SMA/LTAN line 3.0 m/s: Δa / equivalent Δi | 5.41 km / 0.0205° | | ch04_injection | — |
| Plane change bought by 66.9 m/s | 0.503 | deg | ch04_injection | — |
| Inclination window for ±15 min over 2 yr (third body included) | +0.008 to +0.085 | deg above 97.39 | ch04_injection (grid 0.0005°) | centred on the +0.046 bias |
| Coverage, 273 km swath: Gulf Stream 3-d window mean (min) | 0.39 (0.32) | – | ch04_coverage | long-run estimate 0.38 |
| Coverage tables (Table 4.4) | see ch04_coverage.json | | | — |
| Daily fraction at 35° | 0.127 | – | w ν /(2πR cos φ) | — |
| Mean revisit at 45°, 20 km / 273 km swath | 92.9 / 6.8 | day | ch04_coverage | — |
| P4.3 one-day repeats 15 / 16 rev | 561.0 / 268.1 | km | ch04_problems | — |
| P4.5 Sentinel-2 frozen e | 0.00103 | – | ch04_problems | — |
