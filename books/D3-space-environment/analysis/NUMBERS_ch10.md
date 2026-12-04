# D3 Chapter 10 — number log (neutral atmosphere, atomic oxygen, UV)

Generated 2026-12-04 by `analysis/ch09_12_numbers.py` from the JSON outputs of the chapter scripts. Labels: **C** calculated, **E** estimated, **A** assumed. Every value quoted in the chapter is in this file; rerun the scripts and this generator before quoting.

Scripts: `analysis/ch10_ao_fluence.py` (pymsis NRLMSIS 2.1, SGP4), `analysis/ch10_uv_esh.py`, `analysis/ch10_problems.py`. Ap = 15 throughout [ASSUMPTION, X-5]. Erosion yields BANKS2004 Table 1. Forecast: `analysis/data/swpc_predicted_solar_cycle.json` (SWPC-CYCLE). Global means: cos-latitude weighted, 5° × 15° grid, four 2026 dates (as baseline H3).

## §10a Profiles

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N10-01 | ρ at 505.8 km, F70 | 9.902e-14 | kg/m³ | C | Monotonic with F10.7 ✓ |
| N10-02 | ρ at 505.8 km, F140 | 6.175e-13 | kg/m³ | C | N10-05 equals baseline H3 msis_F140_rho513 exactly ✓ |
| N10-03 | ρ at 505.8 km, F200 | 1.532e-12 | kg/m³ | C |  |
| N10-04 | nO at 505.8 km F70/F140/F200 | 2.111e+13 | m⁻³ | C | F140 shown |
| N10-05 | ρ at 513 km, F140 | 5.536e-13 | kg/m³ | C |  |
| N10-06 | O number fraction 505.8 km F70 | 0.5989 | — | C |  |
| N10-07 | He number fraction 505.8 km F70 | 0.3316 | — | C |  |
| N10-08 | O mass fraction 505.8 km F70 | 0.8445 | — | C |  |
| N10-09 | O mass fraction 505.8 km F140 | 0.9093 | — | C | H4 track-mean 0.91 ✓ |
| N10-10 | Exospheric T F70 / F140 / F200 | 1036 | K | C | F70 775, F200 1202 in JSON |
| N10-11 | ρ ratio F200/F70, 505.8 km | 15.47 | — | C | Baseline H3 '16×' ✓ |
| N10-11b | nO ratio F200/F70 | 16.51 | — | C |  |
| N10-12 | ρ(505.8)/ρ(513), F140 | 1.115 | — | C |  |
| N10-12b | ρ/ρ_sea level, F140 | 5.040e-13 | — | C |  |
| N10-12c | O impact energy at 7.685 km/s | 4.897 | eV | C | ½mv² ✓ |

## §10b Face fluxes and flux-formula checks

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N10-13 | Ram flux F70 | 1.855e+12 | cm⁻² s⁻¹ | C | H4 1.9e12 ✓ |
| N10-14 | Ram flux F140 | 1.227e+13 | cm⁻² s⁻¹ | C | H4 1.2e13 ✓ |
| N10-15 | Ram flux F200 | 2.862e+13 | cm⁻² s⁻¹ | C | H4 2.9e13 ✓ |
| N10-16 | +Y / ram, F140 | 0.04788 | — | C |  |
| N10-17 | −Y / ram, F140 | 0.03736 | — | C |  |
| N10-18 | −Z / ram, F140 | 0.03812 | — | C | ≈ side limit 0.0378 ✓ |
| N10-19 | Wing back / ram; wing front / ram | 0.3354 | — | C | front 0.273 |
| N10-20 | Mean neutral T on track, F140 | 1022 | K | C |  |
| N10-21 | c = sqrt(2kT/m) | 1030 | m/s | C |  |
| N10-22 | Speed ratio s | 7.458 | — | C |  |
| N10-23 | Analytic/nV at cos=0 | 0.03782 | — | C | MC 0.03784 (0.05 %) ✓ |
| N10-24 | Monte Carlo/nV at cos=0 | 0.03784 | — | C | 2e6 samples |
| N10-25 | Monte Carlo/nV at cos=0.5 | 0.5001 | — | C | analytic 0.5000 ✓ |
| N10-26 | Maxwellian/cold-beam ram, F140 | 0.9989 | — | C | Limit s→∞ ✓ |
| N10-26b | Co-rotation speed at equator | 501.1 | m/s | C | ωE·a |

## §10c Fluence

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N10-27 | 2-yr ram fluence F70 | 1.171e+20 | cm⁻² | C | H4 1.2e20 ✓ |
| N10-28 | 2-yr ram fluence F140 | 7.745e+20 | cm⁻² | C | H4 7.8e20 ✓ |
| N10-29 | 2-yr ram fluence F200 | 1.806e+21 | cm⁻² | C | H4 1.8e21 ✓ |
| N10-30 | 2-yr wing back fluence F140 | 2.598e+20 | cm⁻² | C |  |
| N10-31 | 2-yr wing back fluence F200 | 5.756e+20 | cm⁻² | C |  |
| N10-32 | 2-yr −Z fluence F140 | 2.952e+19 | cm⁻² | C |  |
| N10-33 | Forecast (predicted) 2-yr ram fluence | 5.432e+20 | cm⁻² | C | Between F70 and F140 constant ✓ |
| N10-34 | Forecast mean F10.7 | 109 | sfu | C |  |
| N10-35 | Forecast high bound fluence | 7.621e+20 | cm⁻² | C |  |
| N10-36 | Forecast low bound fluence | 3.594e+20 | cm⁻² | C |  |
| N10-37 | Forecast / F140 constant | 0.7014 | — | C |  |
| N10-38 | Ram F140 / LDEF 9.09e21 | 0.0852 | — | C |  |
| N10-38b | CIRA route / MSIS ram (independent) | 1.206 | — | C | Within 21 % ✓ |

## §10d Erosion

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N10-39 | Kapton ram F70 | 3.512 | µm | C | H4 3.5 ✓ |
| N10-40 | Kapton ram F140 | 23.23 | µm | C | H4 23 ✓ |
| N10-41 | Kapton ram F200 | 54.18 | µm | C | H4 54 ✓ |
| N10-42 | Polyethylene ram F140 | 30.75 | µm | C |  |
| N10-43 | FEP ram F140 | 0.2866 | µm | C |  |
| N10-44 | Days to erode 25 µm Kapton F140 | 786 | d | C |  |
| N10-44b | Days F200 / F70 | 337 | d | C | F70 5200 d |
| N10-45 | Forecast Kapton erosion (pred / high / low) | 16.3 | µm | C | high 22.9, low 10.8 |
| N10-46 | Wing back proxy erosion F140 / F200 / forecast | 7.793 | µm | A | [ASSUMPTION: Kapton yield as epoxy proxy]; F200 17.3, forecast 5.5 |
| N10-46b | Black paint −Z proxy erosion F140 | 0.8857 | µm | A | F200 2.2 |

## §10e UV exposure (ESH)

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| N10-47 | +X ESH/yr | 1753 | h | C |  |
| N10-48 | −X ESH/yr | 1742 | h | C |  |
| N10-49 | −Y ESH/yr | 2554 | h | C |  |
| N10-50 | +Z ESH/yr | 2461 | h | C |  |
| N10-51 | −Z ESH/yr | 227.8 | h | C |  |
| N10-52 | Wing front ESH/yr | 4933 | h | C | / Sun-normal = 0.882 ≈ mean cos β 0.895 ✓ |
| N10-53 | Sun-normal surface ESH/yr | 5594 | h | C | = sunlit fraction × 8766 h |
| N10-54 | β min over year | -31.17 | deg | C | O1 −31.2 ✓ |
| N10-55 | β max over year | -20.76 | deg | C | O1 −20.8 ✓ |
| N10-56 | Mean eclipse fraction | 0.3619 | — | C | O1 0.351–0.372 ✓ |
| N10-57 | Dawn–dusk −Y ESH/yr | 7852 | h | C |  |
| N10-58 | Dawn–dusk wing front ESH/yr | 2102 | h | C |  |
| N10-58b | Absorbed increase Δα 0.05 on α 0.17 | 0.2941 | — | C | black (0.97) 0.052 |

## Problems

| ID | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| P10.1 | O number fraction 400 km (513: 0.840, 700: 0.484) | 0.882 | — | C |  |
| P10.2 | Fluence at 60° from ram | 3.872e+20 | cm⁻² | C |  |
| P10.3 | Kapton erosion F200; days | 54.18 | µm | C | 337 d |
| P10.4 | Zenith ESH/yr | 2461 | h | C |  |
| P10.5a | Z-93 plate α 0.17 | -15.09 | °C | C |  |
| P10.5b | Z-93 plate α 0.22 | 2.096 | °C | C | [ASSUMPTION Δα 0.05] |
| P10.5c | ΔT | 17.18 | K | C |  |
| P10.6 | −Y ESH nominal / dawn–dusk | 7852 | h | C | nominal 2554 |
| P10.7 | Side/ram | 0.03782 | — | C | s 7.46 |
| P10.8 | Forecast fluence | 5.432e+20 | cm⁻² | C |  |
