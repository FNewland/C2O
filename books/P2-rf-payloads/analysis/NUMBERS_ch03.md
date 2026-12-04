# P2 Chapter 3 — number log

Scripts: `ch03_antennas.py` (footprint grids in `ch03_footprint.npz`), `ch03_fov_clearance.py`. Run 2026-12-01.
Inputs: `geometry.yaml`, `orbit.yaml`, `ttc.yaml` beacon, EXT E2, H1 link model; [ASSUMPTION] monopole
pattern = half-wave dipole along its axis (2.15 dBi peak); ship whip = vertical half-wave dipole (refinement
case only); 60 % aperture efficiency where stated; EOP-ICEYE panel 3.2×0.4 m at 9.65 GHz.

| Quantity | Value | Unit | Independent check |
|---|---|---|---|
| λ/4 at 161.975 / 437.5 MHz | 0.4627 / 0.1713 | m | config UHF element 0.17 m (0.8 %) |
| AIS monopole in UHF / S-band wavelengths | 0.675 / 3.40 | λ | — |
| Short / half-wave dipole directivity | 1.76 / 2.15 | dBi | numerical integration = closed form |
| Polarisation: mean / median / mean-of-dB loss | 3.01 / 3.01 / 6.02 | dB | analytic E[cos²]=½, E[ln cos²]=−2 ln 2 |
| P(loss>10 dB) / P(>20 dB) | 20.5 / 6.4 | % | analytic 1−(2/π)acos√x |
| Both of two independent >10 / >20 dB | 4.2 / 0.41 | % | squares |
| Mismatch loss at RL 6 / 10 / 15 / 20 dB | 1.26 / 0.46 / 0.14 / 0.04 | dB | — |
| Effective area 0 dBi @162 MHz; 3 dBi @2200 MHz | 0.273 m²; 29.5 cm² | — | — |
| Aperture limit ±Z / ±X face at 1575.42 MHz | 8.9 / 14.6 | dBi | ch01 script |
| Half-λ spacing at 1575.42 MHz | 95.1 | mm | — |
| ICEYE panel gain / az / el beamwidth | 42.2 / 0.556 / 4.45 | dBi / deg / deg | beam solid angle 4π/(θθ) = 42.2 dBi |
| Half-λ at 9.65 GHz; elements full array | 15.5 mm; ≈5300 | — | — |
| End-fire length for 10 dBi at 1090 MHz | 0.688 (2.5 λ) | m | — |
| 0.10 m reflector at 183.31 GHz: gain / HPBW / footprint | 43.5 / 1.14 / 10.3 | dBi / deg / km | — |
| Isoflux requirement at limb | 14.12 | dB | = H1 nadir−horizon |
| +Z gain at limb; +X gain at along-track limb | 1.19; −8.07 | dBi | by hand from pattern at 112.26° and 22.26° |
| Footprint min Pr: iso / +X / diversity | −109.9 / −118.0 / −108.7 | dBm | grid to 0.99999 η_max; exact horizon −110.0 |
| Spread iso / +X / diversity | 14.1 / 24.3 / 15.0 | dB | — |
| Area ≥ iso horizon level: +X / +Z / diversity | 65.2 / 99.8 / 100 | % | area-weighted |
| Diversity worst vs iso horizon | +1.19 | dB | at along-track limb |
| Diversity min gain / location / area ≥ 0 dBi | −1.89 dBi / η 45.0°, φ 0°, 536 km / 95.3 % | — | both at 45° from axis: by hand −1.89 |
| Ship dipole gain at 10 / 30 / 60° elevation | 1.96 / 0.39 / −5.43 | dBi | — |
| Diversity + ship: max / min (elev < 85°) | −98.1 / −114.7 | dBm | — |
| Tilt −X 20°: div. min gain / worst vs iso horizon / area ≥0 dBi | −4.07 dBi / −1.39 dB / 71.4 % | — | — |
| Tilt +Y 12°: div. min gain / worst vs iso horizon / area ≥0 dBi | −1.89 dBi / +0.16 dB / 93.6 % | — | — |

## FOV clearance (`ch03_fov_clearance.py`)

| Quantity | Value | Unit | Independent check |
|---|---|---|---|
| +X monopole vs st1/st2/imager | 124.1 / 117.9 / 93.7 | deg | golden-section = sampled; = NUMBERS S1 |
| +Z monopole vs st1/st2/imager | 19.5 / 39.9 / 164.9 | deg | hand: atan(0.163/0.463) = 19.46° |
| +Z inside st1 25° cone: from / length | 0.351 / 0.112 | m | — |
| Lateral offset needed (vertical, 25°) / available on +Z face | 0.216 / 0.189 | m | — |
| Min tilt toward −X clearing 25° | 10.6 | deg | — |
| 20° tilt toward −X: st1 / st2 | 31.7 / 47.8 | deg | — |
| Min tilt toward +Y clearing 25° | 6.8 | deg | — |
| 12° tilt toward +Y: st1 / st2; wing-sweep clearance | 29.4 / 29.8; 0.123 m | deg | wing panels reach 0.171 m from Y axis |
| Nadir option vs imager | 12.0 (half-FOV 14.9) | deg | — |
| Monopole Z root to zenith S-band patch | 0.091 m (0.67 λ at 2200 MHz) | — | — |
| UHF dipole to monopole Z / X | 0.096 m (0.14 λ) / 0.316 m (0.46 λ) | at 437.5 MHz | λ/2π = 0.109 m |
