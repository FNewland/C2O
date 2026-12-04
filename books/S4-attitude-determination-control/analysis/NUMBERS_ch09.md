# S4 Chapter 9 — Number log

Configuration frozen as in NUMBERS.md (sim/configs/eosat1 on 2026-12-01). Scripts run 2026-12-01 with Python 3.11.2, numpy 2.5.3, scipy 1.18.1, matplotlib 3.x, PyYAML 6.0.3. Simulator runs use `analysis/sim_harness.py` (AOCSBasicModel configured from aocs.yaml; circular 513 km, 97.39° orbit; Earth rotation; cylindrical shadow; fixed seeds). Inputs: **[config]**, **[calculated]**, **[ASSUMPTION]**.

| Quantity | Value | Unit | Script | Inputs | Independent check |
|---|---|---|---|---|---|
| Orbit radius, orbit rate, period | 6891.1; 1.1037 × 10⁻³; 5669 | km; rad s⁻¹; s | ch09_bdot.py | R_E + 513 km [config]; TLE 15.24 rev/day [config] | Equals NUMBERS.md H1 |
| Field magnitude along orbit (tilted dipole) | 24.7–49.5, mean 38.1, rms 39.0 | µT | ch09_bdot.py | B₀ 3.12 × 10⁻⁵ T, pole 9.41°/−72.7° (smo_common.attitude) | Limits equal B₀(R_E/r)³ and twice that (H3) |
| B-dot power example: m, τ, ω·τ | (−0.75, 1.5, −0.5); (−4.50, −3.25, −3.00) × 10⁻⁵; −6.125 × 10⁻⁶ | A m²; N m; W | ch09_10_11_problems.py | ω (0.10, 0.05, 0) rad/s, B (20, 0, −30) µT, k 5 × 10⁵ | Equals −kB²|ω⊥|² exactly (second formula) |
| Rod saturation boundary, k = 5 × 10⁵ | 6.11 | ° s⁻¹ | ch09_bdot.py | m_max 1.6 A m², B 30 µT [config] | Equals H6 |
| Closed form stowed: t_sat, τ, t_lin, total | 775; 601; 1504; 2279 (0.40 orbit) | s | ch09_bdot.py | I_max 0.180, η 2/3, ω₀ 14 °/s [config comment, ASSUMPTION equal split], exit 0.5 °/s | Equals H6 |
| Closed form deployed (E1) | t_sat 1833, τ 1420, t_lin 3555, total 5389 | s | ch09_bdot.py | I_max 0.426 [EXTENSION E1] | Scales with I_max (0.426/0.180 = 2.37 ≈ 5389/2279) |
| Closed form one rod failed (η = 1/3) | 4558 | s | ch09_bdot.py | as stowed | Limiting case η→2/3 returns 2279 s |
| Independent RK4, ideal B-dot: stowed / deployed / X rod failed / Z rod failed | 4086 (0.72 orbit) / 3780 / 4240 / 3746 | s | ch09_bdot.py | RK4 h 0.5 s, tilted dipole with Earth rotation, no disturbances | Simulator ensemble 2570–3897 s (stowed); config sweep 4322 s |
| Mean rod dipole, stowed / deployed | 0.44 / 0.80 | A m² | ch09_bdot.py | as above | Below 1.6 A m² limit |
| Largest positive ω·τ in the ideal discrete run | 4.78 × 10⁻¹⁰ | W | ch09_bdot.py | as above | Positive only through the orbital Ḃ term; zero for Ḃ = −ω×B |
| RK4 with simulator sensor pipeline | 4011 (0.71 orbit) | s | ch09_bdot.py | 50 nT noise, 1 s mag sampling, 0.5 s control, IIR 0.7/0.3 | Within 2 % of the ideal run |
| Ideal single-IC sweep k = 2e5, 5e5, 1.5e6, 4e6 | 3532, 4086, 3498, 8810 | s | ch09_bdot.py | as above | Sensor-pipeline sweep 4011, 3381.5, 8654.5 s |
| Ensemble (8 ICs) mean (range) for k = 1e5, 2e5, 5e5, 1e6, 1.5e6, 2.5e6, 4e6 | 6775 (4274–8468), 3619 (2884–4483), 3113 (1910–4550), 1916 (764–2898), 2219 (707–3677), 3855 (671–5558), 5637 (661–8189) | s | ch09_bdot_gain.py | numpy seed 2026; cap 4 orbits | Shape matches simulator sweep |
| Planar optimum k* = 2ω_B I/B² (I_max, I_min) | 5.22 × 10⁵; 1.74 × 10⁵ | A m² (T/s)⁻¹ | ch09_bdot_gain.py | ω_B = 2n, B_rms 39.0 µT | Dimensional check: s⁻¹ kg m² T⁻² = A m² s T⁻¹ |
| Simulator detumble, 6 runs: k 5e5 / 1.5e6 / 4e6 | mean 3232 (2570–3897) / 2586 (1406–3669) / 6205 (2036–10243), 5 of 6 exited in 4 orbits | s | ch09_sim_bdot_sweep.py | seeds 1–3, phases 0° and 90° | Independent ensemble (above) |
| Filtered B-dot noise; raw 1 s difference; integral time scale | 3.0 × 10⁻⁸ (2.998e-8); 7.07 × 10⁻⁸; 0.01 | T s⁻¹; T s⁻¹; s | ch09_bdot.py | 50 nT, simulator pipeline | Raw value √2 × 50 nT / 1 s analytic |
| Rate at which ωB equals the filtered noise | 0.057 | ° s⁻¹ | ch09_bdot.py | B 30 µT | — |
| Noise dipole at k = 4 × 10⁶ | 0.12 | A m² | ch09_bdot.py | k σ | — |
| Rate floor from noise (k up to 4 × 10⁶) | < 0.001 | ° s⁻¹ | ch09_bdot.py | diffusion–damping balance with the integral time scale | Noise-free and noisy sweeps give the same high-gain penalty |
| IIR time constant; lag at 14 °/s (cos); rate at 90° lag | 1.17; 22.9 (0.921); 70.1 | s; deg; ° s⁻¹ | ch09_bdot.py | Δt 1 s, α 0.3 | brentq root of the lag expression |
| Rod saturation boundary, k = 1 × 10⁶ | 3.06 | ° s⁻¹ | ch09_10_11_problems.py | 30 µT | Half the 5e5 value |
| Rods-only COARSE_SUN (4 seeds): first < 15°; sunlit mean; 95th pct; max; reacquisition after eclipse; peak rate | 476–677 s; 6.5–8.3°; 20.6–27.4°; 31.9–38.7°; 322–795 s; 0.60–0.71 ° s⁻¹ | — | ch09_sim_coarse_sun_mag.py | coarse_sun_mag gains [config]; start 0.3 °/s random axis, random attitude [ASSUMPTION]; β −20.8° | aocs.yaml sweep: 8 min, 0–7°, ~10 min, 0.50 °/s |
| Array loss at 7° and 27° | < 1 %; 11 % | — | arithmetic (1 − cos) | — | — |
| Inertial field-direction sweep rate: mean (× n), min, max | 2.223 × 10⁻³ (2.01 n); 1.66 × 10⁻³; 3.33 × 10⁻³ | rad s⁻¹ | ch09_desat_gain.py | tilted dipole, Earth rotation | 2n = 2.207 × 10⁻³ |
| Planar optimum dump gain 4n; e-fold | 4.41 × 10⁻³; 453 | s⁻¹; s | ch09_desat_gain.py | ω_B = 2n | Same with measured ω_B (4.45e-3, 450 s) |
| Planar, configured k = 0.002: rate; 20→5; 20→1; k/2n | 1.00 × 10⁻³ s⁻¹; 1386 s; 2996 s; 0.91 | — | ch09_desat_gain.py | k [config] | H5 (0.91) |
| Instantaneous dump bound (single rod, 30 µT); absolute floor (2.77 A m², 49.5 µT) | 417; 146 | s | ch09_desat_gain.py; ch09_10_11_problems.py | 20 mN m s | H5 |
| 3-D model dump times (mean of 12): see Table 9.2 | e.g. k 0.002: 1163 to 5, max 1598, 2531 to 1; k 0.0044: 1000, max 1739, 1730 | s | ch09_desat_gain.py | body held at start nadir attitude, uniform rod scaling | Planar model; simulator |
| 3-D model at k = 0.03 / 0.1 / 1.0: cases reaching 5 mN m s | 12 / 8 / 6 of 12 | — | ch09_desat_gain.py (n5) | — | Bang-bang identical to k = 1.0 |
| Bang-bang (3-D): reached 5 mN m s | 6 of 12 (188–298 s), others not in 3 orbits | — | ch09_desat_gain.py | — | Locking analysis |
| Simulator dumps (19.84 mN m s on +Z): A configured exit; B run on; C k 0.0044; D k 1.0; E bang-bang | A exit 991 s at 7.53 mN m s; B t5 1684 s, exit 2631 s at 1.25; C t5 1171, t1 1586, exit 1649 at 0.80; D 8.92 at 3600 s timeout; E 8.94 at timeout | — | ch09_sim_dump.py | NOMINAL settled 1200 s, seed 4, β −20.8° | 3-D model range; aocs.yaml 1521/2857 s at 450 km |
| Mean largest rod duty A/B/C/D/E | 0.33 / 0.18 / 0.41 / 0.46 / 1.00 | — | ch09_sim_dump.py | — | — |
| Hold error during DESAT; nadir error on return A/B/C | ≤ 0.63°; 62.4° / 166.6° / 104.4° | deg | ch09_sim_dump.py | — | n × t: 0.0632 °/s × 991 s = 62.6° |
| Worst-case dumps per day; hours covered by one dump | 1.34; 18.0 | — | ch09_10_11_problems.py | 11.4 orbits to 70 % (H4), 15.24 rev/day | — |
| INERTIAL vs nadir momentum ratio (simulator test) | 1.26 | — | quoted from test_aocs_dynamics.py comment | — | — |

## Added by the review (2026-12-03)

| Quantity | Value | Script | Check |
|---|---|---|---|
| Orbits to the per-wheel trigger (18.9 mN m s), worst case 3.67 mN m s per orbit | 5.15 orbits; 2.96 dumps per day; one daily dump covers 8.1 h | `analysis/review_independent_checks.py` (reads `out/ch06.json`) | 18.9/3.67 = 5.15; 15.24/5.15 = 2.96. Agrees with Chapter 6's 5.1 orbits (S4-DR-09). |
| Same, drag term only 1.30 mN m s per orbit | 14.53 orbits; 1.05 dumps per day | same | Agrees with Chapter 6's 14.5 orbits. |
| B-dot saturated phase with η = π/4 (exact mean of sin) instead of 2/3 | 657 s (book's 2/3: 774–775 s) | `analysis/review_independent_checks.py` | 775 × (2/3)/(π/4) = 658. Text of §9.1.3 explains the choice. |
