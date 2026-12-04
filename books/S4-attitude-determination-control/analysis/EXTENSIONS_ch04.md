# S4 Chapter 4 — values for extension E3 (for the editor)

## E3 — Thermospheric density at 513 km (values now computed)

| Case (series baseline) | F10.7 = F10.7a | Ap | Orbit-mean density on the EOSAT-1 track (kg m⁻³) | Range along the track |
|---|---|---|---|---|
| Solar minimum | 70 | 15 | 7.624 × 10⁻¹⁴ | 3.38 × 10⁻¹⁴ to 1.23 × 10⁻¹³ |
| Mean | 140 | 15 | 4.689 × 10⁻¹³ | 2.55 × 10⁻¹³ to 7.04 × 10⁻¹³ |
| High | 200 | 15 | 1.114 × 10⁻¹² | 6.55 × 10⁻¹³ to 1.65 × 10⁻¹² |

- **Method.** NRLMSIS 2.0 (EMMERT-2021) through pymsis 0.13.0 (`version=2.0`), evaluated along one day of the SGP4 track from the `orbit.yaml` TLE from the epoch (geodetic altitude 495.9–523.0 km, mean 505.8 km); `analysis/ch04_disturbances.py`.
- **Assumption.** Ap = 15 for all three cases (moderate activity); the series baseline fixes only F10.7. D3 owns the atmosphere model and may substitute its own Ap per case.
- **Note.** At a constant 513 km the F10.7 = 140 mean is 4.137 × 10⁻¹³ kg m⁻³; the TLE track's lower mean altitude raises it 13.3 %. S5 and D3 should quote the same numbers (E3 consistency note).
- **Use.** The simulator keeps its constant 2.0 × 10⁻¹² kg m⁻³ (4.27× the mean case); Chapter 4 shows the sensitivity (Table 4.4).
