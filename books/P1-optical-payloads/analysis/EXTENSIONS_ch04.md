# P1 Chapter 4 — EOSAT-1 values introduced (for the editor)

| ID | Item | Value | Status | Where argued |
|---|---|---|---|---|
| X-01 (refinement) | Lens wavefront-error budget | ≤ 60 nm RMS total over the field, all bands: design 30, fabrication 35, alignment 30, environment 25 nm (RSS 60.4) | EXTENSION (requirement on the lens supplier) | Ch. 4 §4.3.2, `ch04_wfe_budget.py` |
| X-01 (refinement) | Barrel material | Titanium (Ti-6Al-4V class); aluminium allows only ±2.1 K for half the 443 nm DOF | EXTENSION | Ch. 4 §4.5.2 |
| X-01 (refinement) | Colour correction | Apochromatic over 443–865 nm; fallback: per-band strip-filter substrate thickness (≈745 µm difference for a 235 µm achromat secondary spectrum) | EXTENSION, finding P1-DR-04 | Ch. 4 §4.2.2 |
| A-01 | Aberration MTF factor at Nyquist | Kept at 0.75: the 60.4 nm budget gives mean factors 0.82–0.88 and, in the field-dependent allocation model, ≥ 0.757 at the field edge | ASSUMPTION retained, now backed by a budget | Ch. 4 §4.3.2, §4.6 |
| — | Focus tolerance | ±10.1 µm for ≤ 10 % MTF loss at Nyquist in all bands; ±3.45 µm allocated to thermal defocus (half the 443 nm quarter-wave DOF) | P1 allocation | Ch. 4 §4.5 |
| — | Lens bulk temperature stability (to S2) | ±8.6 K about the focus-setting temperature (titanium barrel) | interface requirement | Ch. 4 WE 4.4 |
| — | Distortion | Known to 0.1 px and stable to 0.1 px over the field (0.0244 % at the edge = 1 px) | interface requirement to ground processing | Ch. 4 §4.2.3 |

Assumptions used (P1-internal, to be verified against an open glass catalogue): crown α = 7.1e−6 /K,
dn/dT = 1.7e−6 /K, n = 1.517; Sellmeier coefficients of N-BK7 / F2 type; aluminium 23.6e−6 /K, titanium
8.6e−6 /K; filter substrate index 1.46. The open catalogue page could not be fetched in this pass (the
request needed approval that was not available).
