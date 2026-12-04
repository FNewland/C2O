# NUMBERS — Chapter 15, Micrometeoroids and orbital debris

Run 2026-12-01: `python3 ch15_mmod.py; python3 ch15_problems.py`. Models: Grün (ECSS-E-ST-10-04C cl. 10.2.4.1 via
SPENVIS-ECSS-MET), focusing/shielding and NASA-90 debris (SPENVIS-METDEB), Cour-Palais single-wall BLE (NASA-MMOD-HB
eqs 4-1, 4-2, 4-5). Geometry geometry.yaml; exposure 2 yr (prop.yaml); epoch 2027.
`[ASSUMPTION: debris 10 km/s, 2.8 g/cm³, horizontal azimuth uniform ±90°]`, `[ASSUMPTION: meteoroid 20 km/s, 1.0 g/cm³ for d_c]`,
`[ASSUMPTION: Al 6061-T6 ρ 2.70 g/cm³, BHN 95, C_t 5.1 km/s]`. Labels: C unless marked.

| ID | Quantity | Value | Unit | Script | Inputs | Independent check |
|---|---|---|---|---|---|---|
| R15.1 | Focusing G; mean shielding ξ; η | 1.941; 0.669; 70.2° | — | ch15_mmod.py | h 505.8 km | Sphere-average check 0.669132 vs 0.669132 ✓ |
| R15.2 | Per-face unblocked meteoroid fraction +Z / horizontal / −Z | 1.000 / 0.711 / 0.115 | — | ch15_mmod.py | cos-weighted hemisphere | Limits 1 and cos²η ✓ |
| R15.3 | Debris face factors ram / side; wing pair | 0.636 / 0.318; 0.405 | — | ch15_mmod.py | azimuth ±90° [ASSUMPTION] | 2/π, 1/π, (2/π)² ✓ |
| R15.4 | S (13-month mean F10.7obs, 2025-08..2026-08) | 139.3 | sfu | ch15_mmod.py | GFZ | — |
| R15.5.0.01 | NASA-90 tumbling flux / Grün plate flux, d ≥ 0.01 cm | 3.13 / 4.67 | m⁻² yr⁻¹ | ch15_mmod.py | 2027 | — |
| R15.5.0.1 | NASA-90 tumbling flux / Grün plate flux, d ≥ 0.1 cm | 0.00991 / 0.00135 | m⁻² yr⁻¹ | ch15_mmod.py | 2027 | — |
| R15.5.1 | NASA-90 tumbling flux / Grün plate flux, d ≥ 1 cm | 4.28e-05 / 4.17e-07 | m⁻² yr⁻¹ | ch15_mmod.py | 2027 | — |
| R15.5.10 | NASA-90 tumbling flux / Grün plate flux, d ≥ 10 cm | 4.78e-06 / 4.13e-11 | m⁻² yr⁻¹ | ch15_mmod.py | 2027 | — |
| R15.6 | Particle-in-box >1 cm vs NASA-90 cross flux | 0.000298 vs 0.000171; ratio 1.74 | m⁻² yr⁻¹ | ch15_mmod.py | ESA-SER2025 1.2e6, 200–2000 km, 10 km/s | Order of magnitude ✓ |
| R15.7 | Handbook check t/d at perforation, glass 5.9 km/s | 3.20 | — | ch15_mmod.py | Cour-Palais | NASA-MMOD-HB Fig 4-2 t/d = 3 ✓ |
| R15.T0.5 | Wall 0.5 mm: d_c debris / meteoroid (normal); N; PNP | 0.132 / 0.139 mm; 1.1030; 0.332 |  | ch15_mmod.py | Al 6061-T6 ρ 2.70, BHN 95, Ct 5.1 [ASSUMPTION] | Scaling ~t^-2.4 ✓ |
| R15.T1 | Wall 1 mm: d_c debris / meteoroid (normal); N; PNP | 0.254 / 0.267 mm; 0.1846; 0.831 |  | ch15_mmod.py | Al 6061-T6 ρ 2.70, BHN 95, Ct 5.1 [ASSUMPTION] | Scaling ~t^-2.4 ✓ |
| R15.T1.5 | Wall 1.5 mm: d_c debris / meteoroid (normal); N; PNP | 0.374 / 0.393 mm; 0.0644; 0.938 |  | ch15_mmod.py | Al 6061-T6 ρ 2.70, BHN 95, Ct 5.1 [ASSUMPTION] | Scaling ~t^-2.4 ✓ |
| R15.T2 | Wall 2 mm: d_c debris / meteoroid (normal); N; PNP | 0.491 / 0.516 mm; 0.0308; 0.970 |  | ch15_mmod.py | Al 6061-T6 ρ 2.70, BHN 95, Ct 5.1 [ASSUMPTION] | Scaling ~t^-2.4 ✓ |
| R15.T2.5 | Wall 2.5 mm: d_c debris / meteoroid (normal); N; PNP | 0.606 / 0.637 mm; 0.0174; 0.983 |  | ch15_mmod.py | Al 6061-T6 ρ 2.70, BHN 95, Ct 5.1 [ASSUMPTION] | Scaling ~t^-2.4 ✓ |
| R15.T3 | Wall 3 mm: d_c debris / meteoroid (normal); N; PNP | 0.720 / 0.757 mm; 0.0110; 0.989 |  | ch15_mmod.py | Al 6061-T6 ρ 2.70, BHN 95, Ct 5.1 [ASSUMPTION] | Scaling ~t^-2.4 ✓ |
| R15.T4 | Wall 4 mm: d_c debris / meteoroid (normal); N; PNP | 0.946 / 0.995 mm; 0.0054; 0.995 |  | ch15_mmod.py | Al 6061-T6 ρ 2.70, BHN 95, Ct 5.1 [ASSUMPTION] | Scaling ~t^-2.4 ✓ |
| R15.8 | Thickness for PNP 0.99 | 3.11 | mm | ch15_mmod.py | bisection | Between 3 and 4 mm rows ✓ |
| R15.9.1 | Wing impacts > 1 mm, 2 yr: debris / met / total | 0.00919 / 0.00201 / 0.0112 | — | ch15_mmod.py | 2 wings, both sides | — |
| R15.9.0.1 | Wing impacts > 0.1 mm, 2 yr: debris / met / total | 2.9 / 6.93 / 9.84 | — | ch15_mmod.py | 2 wings, both sides | — |
| R15.10 | Effective debris area; P(≥1 mm) / P(≥1 cm) / P(≥10 cm), 2 yr | 0.192 m²; 0.0151 / 6.6e-05 / 7.3e-06 |  | ch15_mmod.py |  | Poisson ✓ |
| P15.1 | P15_1_wing_gt0p1mm | {"debris": 2.9029905394551863, "met": 6.934568207163963, "total": 9.837558746619148} |  | ch15_problems.py |  | see chapter |
| P15.2 | P15_2_t_PNP99_mm | 3.113 |  | ch15_problems.py |  | see chapter |
| P15.3 | P15_3_ram_debris | 0.03471 |  | ch15_problems.py |  | see chapter |
| P15.3 | P15_3_ram_met | 0.004337 |  | ch15_problems.py |  | see chapter |
| P15.3 | P15_3_wake_met | 0.004337 |  | ch15_problems.py |  | see chapter |
| P15.4 | P15_4_debris_ratio_800_over_506 | 1.867 |  | ch15_problems.py |  | see chapter |
| P15.4 | P15_4_met_ratio_800_over_506 | 1.048 |  | ch15_problems.py |  | see chapter |
| P15.5 | P15_5_P_ge1cm | 6.563e-05 |  | ch15_problems.py |  | see chapter |
| P15.5 | P15_5_P_ge10cm | 7.335e-06 |  | ch15_problems.py |  | see chapter |
| P15.6 | P15_6_dc_1mm_debris_mm | 0.2544 |  | ch15_problems.py |  | see chapter |
| P15.7 | P15_7_P_ge1mm | 0.01509 |  | ch15_problems.py |  | see chapter |
| T15.debris_share_1p5 | T15_debris_share_1p5 | 0.777 |  | ch15_problems.py |  | arithmetic ✓ |
| T15.ram_share_1p5 | T15_ram_share_1p5 | 0.6059 |  | ch15_problems.py |  | arithmetic ✓ |
| T15.N_1p5 | T15_N_1p5 | 0.06444 |  | ch15_problems.py |  | arithmetic ✓ |
| T15.PNP_1p5 | T15_PNP_1p5 | 0.9376 |  | ch15_problems.py |  | arithmetic ✓ |
| T15.PNP_2p5 | T15_PNP_2p5 | 0.9827 |  | ch15_problems.py |  | arithmetic ✓ |
| T15.PNP_1 | T15_PNP_1 | 0.8314 |  | ch15_problems.py |  | arithmetic ✓ |
| T15.mass_2p5mm_skin_kg | T15_mass_2p5mm_skin_kg | 1.916 |  | ch15_problems.py |  | arithmetic ✓ |
| T15.mass_ram_extra_1mm_kg | T15_mass_ram_extra_1mm_kg | 0.2233 |  | ch15_problems.py |  | arithmetic ✓ |
| T15.PNP_ram2p5_rest1p5 | T15_PNP_ram2p5_rest1p5 | 0.9641 |  | ch15_problems.py |  | arithmetic ✓ |
| T15.met_mass_at_dc1p5_g | T15_met_mass_at_dc1p5_g | 3.171e-05 |  | ch15_problems.py |  | arithmetic ✓ |
| R15.T1.88 | Wall 1.88 mm (Ch. 6 ±X panel Al-eq): d_c debris / meteoroid; N; PNP | 0.463 / 0.486 mm; 0.0360; 0.965 | — | ch15_mmod.py | as above | Between 1.5 and 2.0 mm rows ✓ |
