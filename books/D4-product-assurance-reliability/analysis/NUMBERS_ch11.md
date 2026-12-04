# D4 — Number log, Chapter 11 (radiation hardness assurance)

Script: `analysis/ch11_rha.py` (run 2026-12-01), which imports the SpaceCDF screening model `design/packages/spacecdf-common/src/spacecdf_common/physics/radiation.py` (MIT). Labels as NUMBERS.md.

## Inputs

| Input | Value | Source | Label |
|---|---|---|---|
| Orbit | 513 km, 97.39° | `orbit.yaml` / mission | config |
| Design life | 3.0 y | `eps.yaml` | config |
| Shielding | 2.5 mm Al-eq (sensitivity 1, 2.5, 4 mm) | series baseline register (supersedes X9 = 2 mm) | baseline |
| Polar 500 km × 89°, 5 mm | 333 rad(Si)/y | ALENA2022 Table 3 | published |
| 800 km × 98°, 2.54 mm | 5.57 krad(Si)/y (95 %, solar max) | STEINER2025 | published (upper bound) |
| Part TIDS | GR712RC 300; INA901-SP 50; COTS 20 krad(Si) | GR712RC-PAGE; TI-INA901-SP; D3 proposed X-4 | published / proposed |
| MRDM; RVT threshold; proton RDM | 1.2; 2; 10 | ECSS-Q-ST-60-15C-R1 cl. 5.1r, 5.1y, 5.3cc | published |
| Panel masses and areas | px 0.42 kg / 0.0827 m² etc. | `tcs.yaml: network` | config |
| Payload line | 5.5 W; trip 2.5 A | `eps.yaml`; `simulation.yaml` | config |
| SEL case | 3.3 V rail, η 0.85, +0.3 A | — | [A] A11-1 |
| Simulator SEU | 1.5e-4 s⁻¹ over 256 MB | `obdh_basic.py`; `manual/04_obdh.md` | config (training acceleration) |
| EDAC model | SEC-DED, 32 + 7 bits | — | [A] A11-2 (conservative vs RS EDAC) |
| SEFI mean intervals | 30, 100, 365 d | — | [A] A11-3 |
| Watchdog; reboot rule | 30 s; reboot_count > 4 → emergency | `obdh.yaml`; `fdir.yaml` | config |

## Results

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| SpaceCDF dose 1 / 2.5 / 4 / 5 mm | 4.52 / 1.81 / 1.13 / 0.90 krad/y; 13.6 / 5.4 / 3.4 / 2.7 krad (3 y) | krad(Si) | [E] | 1/t law: 4.52/2.5 = 1.81 |
| Upper bound at 2.5 mm, 3 y | 16.71 | krad(Si) | [E] | 5.57 × 3.0; above model as expected for 800 km |
| ALENA point scaled | 1.0 krad (5 mm, 3 y) | krad(Si) | [E] | 0.333 × 3 |
| Model / ALENA at 5 mm | 2.7 | — | [C] | Model conservative where data exist |
| RDM upper bound: GR712RC / INA901-SP / COTS 20 krad | 17.953 / 2.992 / 1.197 | — | [C] | 20/16.71 = 1.197; dose 16.4 % below tolerance |
| RDM screening: same parts | 55.56 / 9.26 / 3.70 | — | [C] | 20/5.4 |
| TIDS needed for RDM 2 / 1.2 at upper bound | 33.4 / 20.1 | krad(Si) | [C] | 2 × 16.71; 1.2 × 16.71 |
| Max 3-y dose for X-4 to give RDM 2 | 10.0 (3.33 krad/y) | krad(Si) | [C] | 20/2 |
| Panel Al-equivalent px / py / pz / mz | 1.88 / 1.92 / 1.97 / 2.46 | mm | [C] | 0.508 g/cm² ÷ 2.70 g/cm³; baseline 0.675 g/cm² |
| SEL: ΔI bus; rail power | 0.040 A; 0.99 W | — | [C] | 3.3 × 0.3 / (0.85 × 28.8) |
| Payload I nominal; headroom; fraction | 0.191 A; 2.309 A; 0.018 | — | [C] | 5.5/28.8 |
| Local limiter trip | 0.30 A | A | [C] | 1.5 × 0.20 A |
| Upsets/day; per bit per day | 12.96; 6.03e-9 | — | [C] | 1.5e-4 × 86 400 |
| Uncorrectable words/y, scrub 1 h / 1 d / 30 d | 2.8e-5 / 6.8e-4 / 0.02 | y⁻¹ | [C] | n = 32 reproduces D3 H5 4.6e-4 (daily); ratio (39/32)² = 1.49 |
| Daily scrub at ×0.01 / ×0.1 / ×10 / ×100 rate | 6.8e-8 / 6.8e-6 / 6.8e-2 / 6.8 | y⁻¹ | [C] | λ² scaling |
| Scrub period for 1e-3/y at sim rate; ×10; ×100 | 1.47 d; 0.0147 d (21.2 min); 0.212 min | — | [C] | Interval scales as 1/λ² |
| P(emergency within 3 y), SEFI every 30 / 100 / 365 d | 1.000 / 0.984 / 0.185 | — | [C] | Expected count 11.0 at 100 d; Poisson mean 3.0 gives 0.185 |
| Days to 5th reboot (mean) | 150 / 500 / 1825 | d | [C] | 5 × interval |
| Outage per SEFI (min) | 40 | s | [C] | 30 s watchdog + 10 s auto-boot delay |
| P11.1 RDMs at 1 / 2.5 / 4 mm | GR712RC 22.06 / 55.56 / 88.24; INA901-SP 3.68 / 9.26 / 14.71; COTS 1.47 / 3.70 / 5.88 | — | [C] | TIDS/D |
| Spot shield mass (1.5 mm, 5 cm cube) | 60.8 | g | [C] | 6 × 25 cm² × 0.15 cm × 2.70 g/cm³ |
| Dose ratio 4 / 2.5 mm (model) | 0.63 | — | [C] | 3.4/5.4 |
| Energy in latched part, 10 ms | 9.9 | mJ | [C] | 0.99 W × 10 ms |
