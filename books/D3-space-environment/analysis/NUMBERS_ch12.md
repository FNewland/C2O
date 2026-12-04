# D3 Chapter 12 — number log (thermal environment)

Generated 2026-12-04 by `analysis/ch09_12_numbers.py` from the JSON outputs of the chapter scripts. Labels: **C** calculated, **E** estimated, **A** assumed. Every value quoted in the chapter is in this file; rerun the scripts and this generator before quoting.

Scripts: `analysis/ch12_thermal_env.py` (SGP4 year scan, own view-factor integration, simulator view factor run in a subprocess, read-only) and `analysis/ch12_problems.py`. Environment: `simulation.yaml` (1361 W/m², albedo 0.30, OLR 237; 218/261) and `docs/plan_2026-11/THERMAL_MODEL.md` (albedo 0.25/0.35). Loads: O1 NUMBER_LOG. Cell delivered efficiency 292/1361 from `eps.yaml`.

## §12a Year scan

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N12-01 | β min | -31.17 | deg | C | O1 −31.2 ✓ |
| N12-02 | β max | -20.76 | deg | C | O1 −20.8 ✓ |
| N12-03 | Eclipse fraction min | 0.3537 | — | C | O1 0.351 |
| N12-04 | Eclipse fraction max | 0.371 | — | C | O1 0.372; cylindrical 0.370 ✓ |
| N12-05 | Eclipse min duration | 33.42 | min | C | O1 33.2 |
| N12-06 | Eclipse max duration | 35.06 | min | C | O1 35.2 |
| N12-07 | β* shadow limit | 68.15 | deg | C |  |
| N12-08 | Perihelion flux | 1408 | W/m² | C |  |
| N12-08b | Aphelion flux | 1317 | W/m² | C |  |
| N12-09 | S0 implied by config comment 1414 W/m² | 1367 | W/m² | C | Comment-only inconsistency |
| N12-09b | Cylindrical eclipse fraction, β −20.8 | 0.3697 | — | C |  |
| N12-09c | Cylindrical eclipse fraction, β −31.1 | 0.3568 | — | C |  |

## §12b View factors

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N12-10 | Nadir 1/H² | 0.8615 | — | C |  |
| N12-11 | Max |numeric − closed| | 5.647e-06 | — | C | Two routes ✓ |
| N12-12 | Orientation average | 0.3139 | — | C | Simulator 0.3139 identical ✓ |
| N12-13 | Simulator tumble value | 0.3139 | — | C |  |
| N12-14 | H = a/RE | 1.077 | — | C |  |

## §12c Orbit-average incident flux, configuration environment

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N12-15 | +X total β −20.8 | 380.2 | W/m² | C |  |
| N12-16 | +Y total β −20.8 | 96.01 | W/m² | C |  |
| N12-17 | −Y solar β −20.8 | 303.5 | W/m² | C |  |
| N12-18 | −Y solar β −31.1 | 454.9 | W/m² | C |  |
| N12-19 | +Z solar β −20.8 | 403.6 | W/m² | C | albedo, IR 0 ✓ |
| N12-20 | −Z IR | 204.1 | W/m² | C | = 237 × 0.861 ✓ |
| N12-21 | −Z albedo | 104.2 | W/m² | C |  |
| N12-22 | Wing front solar | 800.4 | W/m² | C |  |
| N12-23 | Wing front total | 885 | W/m² | C |  |
| N12-24 | Wing back total | 165.8 | W/m² | C |  |
| N12-25 | Wing front solar / S0 | 0.5881 | — | C |  |
| N12-26 | −X total β −20.8 | 377.9 | W/m² | C |  |
| N12-27 | +X total β −31.1 | 362 | W/m² | C |  |
| N12-28 | −Y total β −31.1 | 548.5 | W/m² | C |  |
| N12-29 | +Z total β −31.1 | 371.3 | W/m² | C |  |
| N12-30 | Wing front total β −31.1 | 836.7 | W/m² | C |  |

## §12d Cases and equilibrium

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N12-31 | Body absorbed, cold | 68.5 | W | C |  |
| N12-32 | Body absorbed, hot | 78.91 | W | C |  |
| N12-33 | Body cells export, cold / hot | 10.45 | W | C | hot 11.6 |
| N12-34 | Body net, cold | 77.96 | W | C |  |
| N12-35 | Body net, hot | 93.78 | W | C |  |
| N12-36 | Σ εA body | 0.247 | m² | C |  |
| N12-37 | T body cold | -0.02153 | °C | C |  |
| N12-38 | T body nominal | 5.8 | °C | C | Sim network units +8..+22 °C ✓ (2–16 K above) |
| N12-39 | T body hot | 12.89 | °C | C |  |
| N12-40 | T body without internal, cold / hot | -19.42 | °C | C | hot −9.9 |
| N12-41 | Whole spacecraft absorbed cold / hot | 316 | W | C | hot 340.5; Δ 24.5 |
| N12-42 | Wing 2-sided peak cold / hot | 62.59 | °C | C | hot 68.4; eps.yaml 65 °C inside ✓ |
| N12-43 | −Z plate T at avg flux cold / hot | -22.67 | °C | C | hot −9.9 |
| N12-44 | dT/dQ at nominal | 0.8222 | K/W | C | T/(4Q) |
| N12-45 | Body ΔT for Z-93 Δα 0.05 | 0.8623 | K | C | ΔQ 1.05 W |
| N12-46 | Imager island τ | 3.945 | h | C |  |
| N12-47 | Wing τ | 10.91 | min | C |  |
| N12-48 | −Z extra absorbed at albedo 0.5 | 65.54 | W/m² | C |  |
| N12-49 | Net heat diff hot−cold | 15.82 | W | C |  |
| N12-50 | Earth effective T | 254.3 | K | C |  |

## Problems

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| P12.1a | Plate front only | -15.09 | °C | C |  |
| P12.1b | Plate both sides | -56.15 | °C | C |  |
| P12.2 | Albedo flux nadir, sub-solar | 351.7 | W/m² | C | F 0.861 |
| P12.3 | ΔQabs body; ΔT body | 10.41 | W | C | ΔT 12.9 K |
| P12.4 | β* | 68.15 | deg | C |  |
| P12.5 | −Z plate ΔT | 1.648 | K | C | body 0.86 K |
| P12.6 | Cylindrical fraction | 0.3697 | — | C |  |
| P12.7 | Wing τ | 10.91 | min | C |  |
| P12.8 | −Z peak with albedo 0.5 | 22.79 | °C | C | without: 12.8 °C |
