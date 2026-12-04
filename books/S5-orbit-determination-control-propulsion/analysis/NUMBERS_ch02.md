# S5 Chapter 2 — numbers

Run 2026-12-01: `python3 -I ch02_frames_time.py`, `ch02_osculating_vs_mean.py`, `ch02_problems.py`.
Library: `ch02_astro.py` (self-test: elements round trip 2.1 × 10⁻¹² km). Optional cross-check: astropy (installed
7.x, IERS auto-download off). Time-scale constants: TAI − UTC = 37 s (IERS Bulletin C 72, Leap_Second.dat, fetched
2026-12-01), TT − TAI = 32.184 s, GPS = TAI − 19 s.

| Quantity | Value | Unit | Script | Independent check |
|---|---|---|---|---|
| JD (UTC) / MJD at T-0 | 2461273.0 / 61272.5 | d | ch02_frames_time | — |
| GMST82 at T-0 (UT1 = UTC) | 148.838 | deg | ch02_astro.gmst82 | right ascension of r (120.018°) minus longitude (−28.821°) = 148.839° |
| r_TEME at T-0 | (−3439.350, 5952.881, −16.363) | km | SGP4 | |r| 6875.041 km |
| v_TEME at T-0 | (0.84320, 0.49740, 7.55297) | km/s | SGP4 | |v| 7.61615 = vis-viva with osculating a (P2.8) |
| r_ECEF at T-0 | (6023.440, −3314.225, −16.363) | km | GMST82 rotation | astropy TEME→ITRS: 12.5 m difference (polar motion, UT1−UTC) |
| Earth-relative speed | 7.6967 | km/s | ch02_frames_time | — |
| Geodetic lat / lon / h WGS-84 | −0.1372 / −28.821 / 496.904 | deg / deg / km | ecef_to_geodetic | astropy: −0.1373°, 496.904 km |
| h, simulator convention / 6371 km sphere | 504.041 / 504.041 | km | ch02_frames_time | differ from WGS-84 by 7.137 km at the equator (R_E − 6371) |
| Osculating a, e, i, Ω, ω, u at T-0 | 6878.351, 0.0012908, 97.3849, 120.0000, 68.04, 359.862 | km, –, deg… | rv2coe | coe2rv round trip 2 × 10⁻¹² km |
| Equinoctial h, k, p, q, λ | −0.000181, −0.001278, 0.98551, −0.56899, 120.00° | – | rv2equinoctial | λ = M + ω + Ω = 291.96 + 68.04 + 120.00 = 480.00 ≡ 120.00° |
| TEME x axis vs GCRS x axis at T-0 | 0.372 | deg | astropy | general precession 2000→2026 ≈ 0.37° |
| TAI / TT / GPS at T-0 | 12:00:37 / 12:01:09.184 / 12:00:18 | UTC date | ch02_frames_time | definitions |
| GPS week / mod 1024 / seconds of week | 2432 / 384 / 388 818 | – | ch02_frames_time | 388 818 s = 4.5 d + 18 s: Thursday 12:00:18 GPS; 2026-08-20 is a Thursday |
| Along-track error for 18 s / 64.184 s | 137.1 / 488.8 | km | 18 × 7.616, 64.184 × 7.616 | — |
| Earth rotation in 1 s at equator / 0.9 s | 465.1 / 418.6 | m | ω_E R_E | — |
| Time error for 20 m (X3) | 2.63 | ms | 20 / 7616 | — |
| 12 ppm clock drift per day / along-track equivalent | 1.037 s / 7.90 km | – | ch02_frames_time | series baseline 1.04 s/day |
| Osculating a, one orbit: min / max / mean / half-range | 6859.44 / 6878.35 / 6868.890 / 9.458 | km | ch02_osculating_vs_mean | closed-form half-amplitude 3/2 J₂ R²/a sin²i = 9.459 km; mean − Brouwer a = 6 m |
| Osculating e, one orbit: min / max / mean | 0.00061 / 0.00301 / 0.00148 | – | ch02_osculating_vs_mean | — |
| RK4 relative energy error, 1 day, h = 10/30/60/120 s | 4.4e-10 / 1.07e-7 / 3.43e-6 / 1.10e-4 | – | ch02_osculating_vs_mean | ratio per doubling 32.0, 32.1 |
| Error in a after 1 day at 60 s | 24 | m | 3.43e-6 × 6878 km | along-track growth 3π δa ≈ 226 m per orbit |
| DOP853 two-body energy drift, 10 orbits | 2.8e-13 | – | ch03_forces self-test | — |
| P2.1 elements | a 7037.95 km, e 0.005393, i 82.405°, Ω 0, ω 0, ν 0 | | ch02_problems | — |
| P2.2 circular polar | v 7.6127 km/s, i 90°, q = 1 | | ch02_problems | — |
| P2.5 sphere − WGS-84 at equator / pole; sim − WGS-84 at pole | +7.14 / −14.25; +7.11 | km | ch02_problems | — |
| P2.6 RK4 step for 1e-9 | 11.8 | s | ch02_problems | — |
| P2.7 TLE elements as Keplerian vs SGP4 at epoch | 15.17 (R 3.13, S −14.84, W 0.003) | km | ch02_problems | — |
| P2.8 vis-viva / circular speed at T-0 radius | 7.61615 / 7.61432 | km/s | ch02_problems | equals SGP4 speed |
