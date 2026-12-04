# NUMBERS — Chapter 2 (Sunlight, orbit and eclipse)

Script: `analysis/ch02_geometry.py`. Run 2026-12-01; output `analysis/out/ch02_geometry.log` and `.json`.

| Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|
| Irradiance perihelion / aphelion | 1407.6 / 1316.7 | W/m² | C | 1361/(1 ∓ 0.0167)² | ephemeris distance over 366 d: 1316.6–1407.6 |
| Period | 94.49 | min | C | TLE mean motion 15.24 rev/d | NUMBERS H1.1 |
| Semi-major axis; height above R_eq | 6871.9; 493.8 | km | C | Kepler | NUMBERS note N1 |
| J2 node rate | 0.9872 | deg/d | C | J2 = 1.08263e-3 | SSO rate 0.9856 deg/d |
| LTAN | 10.02 | h | C | RAAN 120°, solar RA at epoch | mission: 10:00 |
| \|β\| range; sign | 20.6–30.7; negative all year | deg | C | analytic node + low-precision Sun, 366 d | simulator SGP4 20.8–31.2° |
| Worst-β day; longest-eclipse day | 2027-07-29; 2026-11-23 | — | C | sweep from TLE epoch | — |
| Eclipse fraction; duration | 0.358–0.370; 33.8–34.9 min | — | C | cylindrical shadow | simulator 0.351–0.372; 33.2–35.2 min |
| Eclipse-free threshold β* | 68.1 | deg | C | arccos(√(h²+2Rh)/a) | equals Earth angular radius ρ = 68.15° (identity) |
| β at equinox: LTAN 12:00 / 10:00 / 06:00 | 0.02 / −29.7 / −82.5 | deg | C | 2027-03-20 | limiting case noon ≈ 0 |
| \|β\| range at LTAN 10:30 | 13.8–23.6 | deg | C | RAAN + 7.5° | — |
| Conical shadow at worst β: umbra / total | 0.3558 / 0.3593 | — | C | apparent disc radii, 200 000-point quadrature | brackets cylindrical 0.3576 |
| Penumbra per crossing (worst β / longest eclipse) | 10.0 / 9.1 | s | C | numerical | closed-form estimate 2α/(n dψ/dφ) = 10.04 s |
| Earth / Sun angular radius | 68.15 / 0.266 | deg | C | — | — |
| Temperature factor 65 °C | 0.926 | — | C | 1 − 0.0020 × 37 | — |
| K BOL / EOL | 291.2 / 267.2 | W/m² | C | loss stack, eps.yaml; MPPT 0.97 code constant | NUMBERS H2.1, H2.3 |
| Wings at normal incidence BOL | 69.9 | W | C | 0.240 × 291.2 | MMA eHaWK "starts at 72 W" |
| Peak instantaneous BOL, β = 0 | 88.1 (at 73.3° from noon) | W | C | K(A_w + √(A_z² + A_x²)) | manual ≈ 89 W (K = 292) |
| Orbit-average generation (Table 2.1) BOL/EOL worst β | 49.8 / 45.7 | W | C | closed form | quadrature 49.77/45.67; simulator 49.1/45.1 |
| BOL/EOL longest eclipse | 52.0 / 47.7 | W | C | closed form | quadrature 52.00/47.71; simulator 51.2/47.0 |
| Face breakdown EOL worst β: wings / −Y / +Z / ±X | 35.4 / 2.63 / 1.32 / 6.29 | W | C | closed form | sums to 45.7 |
| EOL worst β with distance correction (aphelion / perihelion) | 44.2 / 47.2 | W | C | × (1 ± e)^−2 | — |
| EOL worst β at LTAN 10:30 | 47.2 | W | C | β −23.57° | cos-gain 1.0655 |
| SADA parked, wing normal at zenith, EOL worst β | 27.8 (wing ratio 0.495) | W | C | wings × cos β/π | limiting: ratio = 1/(π(1−f)) |
| Parked plus one wing string lost | 23.8 | W | C | − K A_str cos β/π | — |
| Tumbling, body only, BOL worst β / longest eclipse | 9.26 / 9.08 | W | C | K A/4 (1−f), Cauchy | flat-face mean ⟨max(0,cos)⟩ = 1/4 (analytic) |
| Simulator-style (× \|cos β\|) | 7.97 / 8.50 | W | C | eps_basic fallback | finding F9 |
| Tumbling, deployed, BOL worst β | 20.5 | W | C | 0.438/4 | — |
| Albedo, BOL worst β: wings / −Y / ±X / +Z / total | 0.24 / 0.21 / 0.77 / 0 / 1.22 | W | C | Lambertian Earth, albedo 0.30 [ASSUMPTION], numerical integral | integrator check 349.8 W/m² vs analytic upper bound 351.7 W/m² (nadir plate, sub-solar) |
| Albedo share of direct | 2.5 | % | C | 1.22/49.8 | — |
