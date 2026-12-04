# P1 — EOSAT-1 extension values defined in Chapter 8 (pass 1, for the editor)

All values below complete extension X-03 (detector architecture), which left the line spacing "to be set
in Ch. 8", and add two filter requirements to X-01/X-03. None changes `sim/`.

| ID (proposed) | Item | Value | Status | Basis |
|---|---|---|---|---|
| X-03a | Band-line spacing on the die | 165.0 µm = 30 px (four lines span 500.5 µm) | EXTENSION | s ≥ g/N + w_dead = 107.1 + 50 = 157.1 µm, rounded up to a multiple of 5 px (`ch08_spectral.py` S4) |
| X-03b | Filter-to-die air gap | 0.30 mm | EXTENSION (design assumption) | Typical bonded strip-filter assembly; sets the 107 µm footprint at f/2.8 |
| X-03c | Masked dead zone between strips | 50 µm, blackened | EXTENSION (design assumption) | Bond line / coating edge; also limits inter-band stray light |
| X-01a | Image-space chief-ray angle at the field edge | ≤ 5° | EXTENSION (requirement on the lens) | Keeps the across-swath filter shift ≤ 2 % of band width and ≤ 0.35 % in radiance (Table 8.2); Ch. 3's paraxial model is telecentric (0°) |
| X-03d | 865 nm strip-filter blocking, 400–700 nm | average transmittance ≤ 1.3 × 10⁻⁴ (≤ 1.55 × 10⁻⁴ of peak) | EXTENSION (requirement) | 1 % radiometric error for an ocean Ltyp spectrum (Worked example 8.3) |
| — | Band order on the die (along track) | 443, 560, 665, 865 nm | EXTENSION (layout choice) | Fig 8.3; any order works, delays scale with separation |

**Consequences recorded.** Band delay 142.2 ms per spacing (34.71 lines at 244 Hz, non-integer: resampling
required); Earth-rotation cross-track offset 1.94 px per spacing at the equator, removed in processing or by
yaw steering; registration residual 0.121 px (1σ) with GPS altitude, 0.213 px with TLE altitude only.

**Interaction with other extensions.** X-06 band widths are unchanged pending finding P1-DR-08a. The filter
wheel commanded by `PAYLOAD_SELECT_FILTER` remains a calibration/neutral-density wheel (X-03, X-09); Ch. 8
§8.2.3 shows why it cannot select bands (14.08 km of ground motion per 2 s step).
