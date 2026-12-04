# P1 Ch. 12 — Proposed EOSAT-1 extensions and refinements (for the editor to merge)

Chapters 13 and 14 add no EOSAT-1 values; their inputs beyond the configuration are labelled analysis
assumptions in `NUMBERS_ch13.md` and `NUMBERS_ch14.md`.

| ID (proposed) | Item | Value | Status | Basis |
|---|---|---|---|---|
| X-01 (refinement) | Lens–barrel athermalisation | Residual thermal focal coefficient \|α_b − κ\| ≤ 4.66 ppm/K over the lens–barrel system; with the Ch. 4 singlet (κ = 3.81 ppm/K) titanium leaves 4.79 ppm/K, just outside (P1-DR-12b); athermal glass set or Invar-compensated mount required | EXTENSION (refines X-01's "titanium or invar-matched barrel") | `ch12_defocus.py` D3: 443 nm DoF ±6.95 µm, 5.31 µm thermal remainder, S2 imager range +10.9…+37.9 °C with focus set at +24.4 °C |
| X-12a | Physical cold-stage parasitic conductance (design value) | 0.05 W/K (bottom-up estimate 2.28 × 10⁻³ W/K, ×21.9 allowance) | EXTENSION, proposed as the hardware baseline behind finding P1-DR (cooler allocation); the simulator keeps UA = 0.833 W/K unless the author rules otherwise | `ch12_thermal_interface.py` T3; same value as S2 NUMBERS_ch08 C3 |
| X-12b | Instrument mount | First mode ≥ 300 Hz hard-mounted (agrees with S1 E-13); design load 41.2 g (3σ) per axis at protoflight random; foot-to-foot ΔT ≤ 2.8 K (Al) / 7.6 K (Ti) for 0.25 IFOV line-of-sight stability | EXTENSION | `ch12_structure.py` S2–S3; `tools/testlevels` |
| X-12c | External baffle | 53.6 mm straight baffle, aperture 84.9 mm (Sun exclusion 52.81°, the Earth limb during a 14.928° roll); front element 56.3 mm (Ch. 3 layout) | EXTENSION | `ch12_baffle.py` B3–B4 |
| X-12d | Contamination allocation | End-of-life transmittance loss ≤ 2 % at 443 nm over two sensitive surfaces (front element, cold filter/die window); outgassing screening RML < 1.0 %, CVCM < 0.10 % | EXTENSION | `ch12_contamination.py` K2; ECSS-Q-ST-70-02 |

Assumptions used (analysis only, not proposed for the simulator): CTE 23.6 / 8.6 / 1.3 ppm/K (Al 6061 / Ti-6Al-4V /
Invar 36); lens κ = +3.81 ppm/K (Ch. 4 singlet); launch focus shift 2.0 µm, detector flatness 3.0 µm, field-curvature residual 2.0 µm;
film extinction 0.01 and density 1 g/cm³; Q = 10; mount baseline 80 mm and foot height 20 mm; doubling temperature
7 K (as Chapter 5).
