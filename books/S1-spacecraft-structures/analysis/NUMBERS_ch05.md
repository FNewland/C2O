# S1 Chapter 5 — Number log (beams, columns and frames)

Run: `python3 books/S1-spacecraft-structures/analysis/ch05_beams.py` (writes `analysis/out/ch05_beams.json`). Shared inputs
in `analysis/ch05_common.py`. Date run: 2026-12-01. Labels as `NUMBERS.md`: C calculated, A assumed, X extension.

Common inputs: wet mass 12.40 kg (`prop.yaml`, H1.1); bus 0.100 × 0.226 × 0.366 m (`geometry.yaml`); E-10 layout; limit
loads 10 g axial / 17 g lateral (E-02); Phase B multipliers 1.65 / 1.875 (H6.2). [ASSUMPTION: typical material values,
not allowables] 7075-T7351 E 72.0 GPa, ν 0.33, σy 435 MPa, σu 505 MPa, ρ 2810 kg/m³; 6061-T6 E 68.9 GPa, σy 276 MPa,
σu 310 MPa. Frame S1-X5-01 (EXTENSIONS_ch05): rail angle 8.5 × 8.5 × 2.0 mm, walls 1.0 mm at 40 % shear effectiveness,
ribs at 122 mm.

| # | Quantity | Value | Unit | Label | Script block / inputs | Independent check |
|---|---|---|---|---|---|---|
| N5.1 | Corner rail: area, centroid from heel, I about parallel axes, I_min, I_max, r_min, J | 30.0; 2.84; 184.5; 82.7; 286.3; 1.66; 40.0 | mm², mm, mm⁴, mm⁴, mm⁴, mm, mm⁴ | C, X | 5A `angle_props` | Hand: A = 2·8.5·2 − 4 = 30; I_max + I_min = I_u + I_v (369.0 = 369.0) |
| N5.2 | Channel 20 × 10 × 1.5 shear-centre offset; mid-line I | 3.47; 3166 | mm; mm⁴ | C | 5A | Second formula e = b²h²t/(4I) gives 3.47 mm (identical) |
| N5.3 | Tube 8 × 1: A, I, r; J closed (exact / thin); J slit; ratio | 22.0; 137.4; 2.50; 274.9 / 269.4; 7.33; 37.5 | mm², mm⁴, mm, mm⁴ | C | 5A | Ratio = 3(r_m/t)² = 3·3.5² = 36.75 with thin J; 37.5 with exact J |
| N5.4 | Box, load along X: I, d, EI, GA | 2.676 × 10⁵; 47.16; 19 268; 2.04 × 10⁶ | mm⁴, mm, N·m², N | C, X | 5A `box_props` | Parallel-axis by hand: 4(184.5 + 30·47.16²) = 2.676 × 10⁵ |
| N5.5 | Box, load along Y: I, d, EI, GA | 1.457 × 10⁶; 110.16; 104 898; 4.77 × 10⁶ | mm⁴, mm, N·m², N | C, X | same | same |
| N5.6 | WE 5.2 lateral limit load; line load; M (SS); M (fixed ends); V | 2067; 5648; 94.6; 63.1; 1034 | N, N/m, N·m, N·m, N | C | 5B | 12.40·17·9.80665 = 2067 N; wL²/8 by hand |
| N5.7 | WE 5.2 X: rail stress; web shear flow; web τ (eff.); MoS_y rail; MoS_u rail; MoS_y web | 16.7; 5.48; 13.7; 14.8; 15.2; 10.1 | MPa, N/mm, MPa, —, —, — | C | 5B | Dimensional; σ = Md/I by hand 94.6e3·47.16/2.676e5 = 16.7 MPa |
| N5.8 | WE 5.2 Y: rail stress; MoS_u | 7.15; 36.7 | MPa; — | C | 5B | σ_Y = σ_X·(d_y/I_x)/(d_x/I_y) = 16.67·(110.16/1.457e6)/(47.16/2.676e5) = 7.15 MPa |
| N5.8a | P5.7 rail wall for MoS_u = 0 (X) | 0.108 | mm | C | 5B bisection | Limit: MoS falls monotonically with t; t = 2 mm recovers N5.7 |
| N5.9 | WE 5.3 axial limit load; per rail; axial stress; required at ultimate | 1216; 304; 10.1; 570 | N, N, MPa, N | C | 5C | 12.40·10·9.80665 = 1216 |
| N5.10 | Johnson–Euler transition slenderness, 7075-T7351 | 57.2 | — | C | 5C | √(2π²E/σy) by hand |
| N5.11 | Braced rail (L_e 122 mm): slenderness; σ_Euler; σ_Johnson; P_cr; MoS | 73.5; 131.7; 75.8; 3951; +5.93 | —, MPa, MPa, N, — | C | 5C | Euler applies (73.5 > 57.2) |
| N5.12 | Unbraced rail (L_e 366 mm): slenderness; σ_cr; P_cr; MoS | 220.4; 14.6; 439; −0.23 | —, MPa, N, — | C | 5C | σ scales with (122/366)² = 1/9: 131.7/9 = 14.6 MPa |
| N5.13 | Rail flange b/t; local buckling stress (k = 0.43) | 3.75; 2032 | —; MPa | C | 5C | Above yield: crippling capped at σy (no local buckling) |
| N5.14 | Formed 0.8 mm angle: b/t; local buckling stress | 10.1; 279 | —; MPa | C | 5C `WE5.2_sheet` | Scales with (t/b)²: 2032·(3.75/10.125)² = 279 |
| N5.15 | MoS yield of the axial stress alone | 25.0 | — | C | 5C | 435/(1.65·10.1) − 1 |
| N5.16 | WE 5.4 X: f bending fixed / pinned (closed form) | 633.9 / 279.6 | Hz | C | 5D | FE with GA × 10⁶ gives 633.92 Hz |
| N5.17 | WE 5.4 X: f shear beam (closed form) | 335.4 | Hz | C | 5D | FE with EI × 10⁶ gives 335.41 Hz |
| N5.18 | WE 5.4 X: combined (Dunkerley) fixed / pinned | 296.5 / 214.8 | Hz | C | 5D | FE uniform mass 297.1 / 214.8 Hz |
| N5.19 | WE 5.4 X: Timoshenko FE, uniform mass, fixed / pinned; Rayleigh | 297.1 / 214.8; 299.3 / 215.5 | Hz | C | 5D | Rayleigh ≥ eigenvalue (upper bound) |
| N5.20 | WE 5.4 X: FE with E-10 layout, fixed / pinned | 290.5 / 209.8 | Hz | C | 5D | Rayleigh 291.5 / 210.1 Hz; mesh 6/12/24/61/122 el: 289.4/290.6/290.7/290.5/290.5 Hz |
| N5.21 | WE 5.4 X: margin of pinned layout value on 100 Hz goal | 110 | % | C | 5D | 209.8/100 − 1 |
| N5.22 | WE 5.4 Y: bending fixed / pinned; shear; combined fixed / pinned | 1479.1 / 652.5; 512.6; 484.4 / 403.1 | Hz | C | 5D | FE uniform 485.0 / 403.1 |
| N5.23 | WE 5.4 Y: FE E-10 layout fixed / pinned; Rayleigh | 472.5 / 392.9; 473.9 / 393.7 | Hz | C | 5D | Rayleigh upper bound |
| N5.24 | Box torsion: enclosed area; J (Bredt); GJ; Izz (stowed box); f torsion fixed | 0.02078; 1.098 × 10⁶; 29 717; 0.0631; 567 | m², mm⁴, N·m², kg·m², Hz | C, X | 5D | Izz = 12.40(0.1² + 0.226²)/12 by hand |
| N5.25 | Same box without a closed cell: J; f | 173.4; 7.1 | mm⁴; Hz | C | 5D | f ratio = √(J ratio) = √(1.098e6/173.4) = 79.6; 567/79.6 = 7.1 |
| N5.30 | Layout vs uniform frequency drop (X fixed) | 2.2 | % | C | 5D | 290.5/297.1 |
| N5.31 | WE 5.1 inputs | strut 8 × 1 mm 6061, L 30 mm, square 70 mm, CG 50 mm above tops; module 1.55 kg | — | A, X | 5E | S1-X5-02 |
| N5.32 | WE 5.1 lateral load per plane | 129.2 | N | C | 5E | 1.55·17·9.80665/2 |
| N5.33 | Sway stiffness per plane: DS (load at plate) / hand 2·12EI/L³ / DS (load at CG, at plate) | 8.29 / 8.42 / 7.90 × 10⁶ | N/m | C | 5E `frame2d` | Limit case: rigid top, axial strain only difference (1.5 %) |
| N5.34 | Worst strut: N; V; M | 119.4; 64.6; 0.990 | N, N, N·m | C | 5E | Shear = half the plane load (64.6 = 129.2/2) |
| N5.35 | Strut stresses: bending; axial; total; MoS_y; MoS_u | 28.8; 5.43; 34.2; 3.88; 3.83 | MPa, MPa, MPa, —, — | C | 5E | σ_b = Mc/I = 0.990·4/137.4 = 28.8 MPa |
| N5.36 | Module lateral stiffness at CG (both planes); f; hand (no tilt) | 1.309 × 10⁷; 462.5; 524.5 | N/m, Hz, Hz | C | 5E | Hand overestimates by 13 % (tilt neglected) |
| N5.37 | Axial load per strut (10 g) | 38.0 | N | C | 5E | 1.55·10·9.80665/4 |
| N5.40 | P5.3: slenderness; 6061 transition; σ_Euler; P_cr | 120; 70.2; 47.2; 1038 | —, —, MPa, N | C | 5F | Euler regime |
| N5.41 | P5.4 truss bar forces (stiffness / statics); apex displacement | +100.0, −141.4 / same; 0.0143, −0.0547 | N; mm | C | 5F | Two routes identical |
| N5.42 | P5.6 SP-8007: φ; γ; design σ/E | 0.884; 0.471; 1.43 × 10⁻³ | — | C | 5F | Formula from NASA-SP-8007 |
| N5.43 | P5.8 struts 45 mm: hand; DS at CG | 285.5; 265.3 | Hz | C | 5F | Hand: 524.5·(30/45)^1.5 = 285.5 |
