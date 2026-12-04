# S4 Chapter 1 — number log

Script: `analysis/ch01_requirement_flowdown.py` (imports helpers from `ch02_frames_quaternions.py`). Run 2026-12-01, Python 3.13, numpy 2.5.3, PyYAML 6.0.3. Configuration: `sim/configs/eosat1/` as found on 2026-12-01. Inputs labelled [config], [calculated], [estimated] or [ASSUMPTION].

## WE1.1 Requirement flow-down

| Quantity | Value | Unit | Inputs | Independent check |
|---|---|---|---|---|
| IFOV | 65.09 µrad = 13.43″ | — | pitch 5.5 µm, f 84.5 mm [config payload.yaml] | Same as NUMBERS.md H8. |
| GSD at 513 km | 33.4 | m | h × IFOV [config orbit.yaml] | payload.yaml quotes 33.4 m. |
| Full cross-track FOV | 29.856 | deg | 2 atan(8192 × 5.5 µm / 2 / 84.5 mm) | geometry.yaml `payload.fov_deg` 29.856. |
| Swath | 273.5 | km | 2 h tan(14.928°) | payload.yaml comment gives 273 km at 513 km. |
| Ground speed (sub-satellite, no Earth rotation) | 7039 | m s⁻¹ | √(μ/r) R_E/r | Limiting case: equals orbital speed as r → R_E. |
| Square-pixel line rate at 513 km | 210.8 | Hz | v_g / GSD | Configured 244 Hz equals the 450 km value (P1.2), consistent with payload.yaml's note that line rate was not rescaled. |
| Line time | 4.098 | ms | 1/244 Hz [config] | — |
| Scene duration | 8.39 | s | 2048 lines / 244 Hz [config] | payload.yaml comment: 8.4 s. |
| Scene along-track length | 59.1 | km | 2048 × v_g / 244 | payload.yaml comment: 60 km. |
| Smear in one line at the rate gate | 0.074″ = 0.0055 pixel | — | 0.005 ° s⁻¹ [config activity_types.yaml] × 4.098 ms | Dimensional: rad s⁻¹ × s = rad. Same as H8. |
| Drift over one scene at the rate gate | 151.1″ = 11.3 pixel | — | 0.005 ° s⁻¹ × 8.39 s | 0.005 × 8.39 × 3600 = 151.0″ by hand (rounding of 8.39). |
| RPE (E2, half IFOV) | 6.71 | arcsec | IFOV/2 [EXTENSION E2] | — |
| Rate for whole-scene drift ≤ RPE | 2.22 × 10⁻⁴ | ° s⁻¹ | 6.71″ / 8.39 s | Ratio to gate 23 (0.005/2.22e-4 = 22.5). |
| Longest band interval held by the gate | 0.373 s = 91 lines | — | 6.71″ / (0.005 ° s⁻¹) | 0.373 × 244 = 91. |
| Geolocation from AKE 0.05° (3σ), nadir | 448 m = 13.4 GSD | — | h tan 0.05° [config manual §7] | Same as H8. |
| Geolocation, swath edge | 480 | m | h [tan(α+δ) − tan α] | Small-angle h δ / cos² α = 480 m. |
| APE 0.10° shift, nadir / edge | 895 / 959 | m | [EXTENSION E2] | Small-angle edge form 959 m. |
| APE edge shift as share of swath | 0.35 | % | 959 m / 273.5 km | E2 statement "under 0.4 %". |
| NOMINAL / FINE / COARSE_SUN 3σ pointing | 0.060 / 0.021 / 4.5 | deg | 3 × pointing_sigma_deg [config aocs.yaml] | Ratios to APE 0.60, 0.21, 45. |

## WE1.2 Architecture trade

| Quantity | Value | Inputs | Check |
|---|---|---|---|
| Weights | APE 25, AKE 20, mass 10, power 10, cost 15, maturity 10, operability 10 | [ASSUMPTION: programme weights set before scoring, recorded in the chapter] | Sum 100. |
| Weighted scores A/B/C/D | 2.90 / 2.60 / 3.90 / 3.10 | scores of Table 1.3 [estimated, evidence in the table] | Hand: C = (25·5+20·5+10·2+10·2+15·3+10·4+10·4)/100 = 3.90. |
| Sensitivity, 3⁷ = 2187 weight sets at −20/0/+20 % | C wins all 2187 among compliant options | renormalised weights | — |
| C − D margin | 0.80 | | |
| Scoring evidence, mass increments | trackers 2 × 0.35 = 0.70 kg [MDA-NST]; wheels 4 × 0.185 = 0.74 kg [config aocs.yaml anchor comment] | hand arithmetic | — |
| Mass+power+cost weight multiplier for A to outscore C (no gate) | 2.15 (share 54 %) | | Step search 0.05. |

## Problems

| Problem | Value | Check |
|---|---|---|
| P1.1 IFOV / APE / AKE / RPE | 6.0 µrad (1.24″) / 14.4″ (0.0040°) / 12.4″ / 0.62″ | IFOV = 3/500 000 rad. |
| P1.2 (450 km) GSD / swath / geolocation / edge shift / line rate / scene | 29.3 m / 239.9 km / 393 m / 842 m (0.35 %) / 244 Hz / 60.0 km | payload.yaml 240 km swath ruling at 450 km. |
| P1.3 1 dB loss, 50 µrad Gaussian beam | 17.0 µrad = 3.50″ | θ = θ_d √(ln 10^0.1 / 2) = 0.3393 θ_d. |
| P1.4 99.73 % two-axis radius | 3.439σ; 0.0688° NOMINAL (69 % of APE), 0.0241° FINE (24 %) | Rayleigh: √(−2 ln 0.0027). |
| P1.5 magnetic-only vs APE | 45× | 4.5/0.10. |
| P1.6 AOCS energy per day / orbit average / share of 28.8 W | 201.1 Wh / 8.38 W / 29 % | eclipse fraction 0.352 from ch04; mode powers [config]; [ASSUMPTION: 4 × 10 min FINE, one 40 min DESAT]. |
| P1.7 band interval at full-IFOV RPE | about 182 lines | Linear scaling of 91 lines (2 × 91). |
