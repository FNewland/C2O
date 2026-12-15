# S1 Chapter 7 — Number log (joints)

Run: `python3 books/S1-spacecraft-structures/analysis/ch07_joints.py` (needs `out/ch06_plates.json`; writes
`analysis/out/ch07_joints.json`). Date run: 2026-12-01. Labels as `NUMBERS.md`.

Inputs [ASSUMPTION unless stated]: A286 strength class 1100 MPa, typical yield 880 MPa, E 201 GPa, α 16.5 × 10⁻⁶/K;
6061-T6 E 68.9 GPa, σu 310 MPa, α 23.6 × 10⁻⁶/K; Ti washer α 8.6 × 10⁻⁶/K. Preload variation Γ = 35 % and relaxation 5 %
(NASA-STD-5020B Tables 3 and 1); friction 0.10 for coated faying surfaces (NASA-STD-5020B §4.4.6). Factors: gapping/sliding
1.5 × 1.1 × 1.2 = 1.98 (ECSS-E-ST-32-10 Table 4-4 "other" cell, to confirm; KLD clause 4.1.5.2); ultimate 1.5 × 1.25 × 1.2
= 2.25. Joint S1-X7-01: M3, 1.2 N·m, K 0.20, grip 4.5 mm, D_w 5.5 mm, hole 3.4 mm, cone 30°, n 0.5, 70 mm square, CG 88 mm.

| # | Quantity | Value | Unit | Label | Script block | Independent check |
|---|---|---|---|---|---|---|
| N7.1 | M3 × 0.5: d2; d3; A_s; A_minor | 2.675; 2.387; 5.03; 4.47 | mm, mm, mm², mm² | C | 7A | Published ISO stress area for M3 is 5.03 mm² (matches the formula) |
| N7.2 | M2.5 × 0.45: A_s | 3.39 | mm² | C | 7A | Same formula |
| N7.3 | Nominal torque split at 2000 N: thread torque; fraction; helix term; fraction | 0.623; 52 %; 0.159; 13 % | N·m, —, N·m, — | C | 7D | Helix term = P·p/2π by hand |
| N7.4 | Preload nominal; max initial; min (separation) after relaxation; min (slip, Γ/√4) after relaxation | 2000; 2700; 1235; 1567.5 | N | C | 7B | 1.2/(0.2·0.003); 1.35·2000; 0.65·2000·0.95; 0.825·2000·0.95 |
| N7.5 | Thermal ΔP at −20 / +60 °C (assembly +20 °C) | −131.0 / +131.0 | N | C | 7E | δ = 6.31e-6·40·4.5 mm = 1.14 µm; × 115.3 kN/mm = 131 N |
| N7.6 | Working P_min sep; P_min slip; P_max | 1104; 1436.5; 2831 | N | C | 7B, 7E | Sums of N7.4 and N7.5 |
| N7.7 | L_eff; k_b; k_c; φ; nφ; k_c/k_b | 6.9; 146.6; 540.9; 0.213; 0.107; 3.69 | mm, kN/mm, kN/mm, —, —, — | C | 7C | φ = 1/(1 + 3.69) = 0.213 |
| N7.8 | 3σ interface load (H5.4) | 444 | N | C | 7D | NUMBERS H5.4 |
| N7.9 | Loads per bolt: axial T; lateral T; lateral V; moment | 111.0; 279.1; 111.0; 39.1 | N, N, N, N·m | C | 7D | 444·0.088/(2·0.070) = 279.1 |
| N7.10 | Bolt capacities: P_u; P_y; V_u (0.6 σu A_minor) | 5534; 4427; 2952 | N | C, A | 7D | A_s·1100 MPa |
| N7.11 | Axial case: MoS sep; bolt load at ult; MoS_u; MoS_y; interaction | +4.62; 2858; +0.94; +0.55; +0.94 | —, N | C | 7D | Not separated at ultimate (checked in script) |
| N7.12 | Lateral case: MoS sep; MoS slip (μ 0.10); bolt load at ult; MoS_u; MoS_y; R_t; R_s; interaction | +1.24; −0.57; 2898; +0.91; +0.53; 0.524; 0.085; +0.89 | — | C | 7D | Slip by hand: 0.1(1436.5 − 0.893·1.98·279.1) = 94.3 N vs 1.98·111.0 = 219.8 N |
| N7.13 | External tension that separates at P_min (limit) | 1236 | N | C | 7D | 1104/(1 − 0.107) |
| N7.14 | Bolt share of ultimate external tension (lateral) | 66.9 | N | C | 7D | 0.107·2.25·279.1 |
| N7.15 | Slip MoS with μ 0.20 | −0.14 | — | C | 7D | Same formula |
| N7.16 | Tightening at 2831 N: thread torque; σ; τ; von Mises; fraction of yield | 0.881; 563; 277; 739; 0.84 | N·m, MPa, MPa, MPa, — | C | 7D | — |
| N7.17 | Thread strip, L_e 4.5 mm: parent area; strip load; insert area; strip load; ratios to P_u | 37.1; 6902; 45.2; 8398; 1.25 / 1.52 | mm², N, mm², N, — | C, A | 7D (insert OD 3.65 mm; τ_u 0.6σu) | Geometric fraction 0.5 + (d − d2)/(√3 p) = 0.875 |
| N7.18 | Bearing in 4 mm foot at ultimate shear | 20.8 | MPa | C | 7D | 2.25·111/(3·4) |
| N7.19 | Dowel pins 2 × Ø3: total ult shear; per pin; τ; bearing in foot | 999; 500; 70.7; 41.6 | N, N, MPa, MPa | C, X | 7D | 2.25·444 = 999 |
| N7.20 | P7.4 three bolts: T; V; MoS sep; MoS slip | 526; 148; +0.19; −0.83 | N, N, — | C | 7D | Heel-line lever 1.5 r, r = 49.5 mm |
| N7.21 | WE 7.2 stack α; series stiffness; ΔP (A286 washer); ΔP (Ti washer) | 22.81 × 10⁻⁶; 115.3; ±131.0; ±112.8 | 1/K, kN/mm, N, N | C | 7E | Ti washer lowers mean α to 21.93e-6 |
| N7.25 | WE 7.3 M2.5, 0.5 N·m: P_nom; P_max; P_min sep; P_min slip | 1000; 1350; 617.5; 783.75 | N | C, A | 7F | Same rules as N7.4 |
| N7.26 | WE 7.3 wing 17 g load; shear/bolt; tension/bolt; MoS slip μ 0.10 / 0.20; MoS shear ult; MoS sep; V_u; bearing | 178.4; 44.6; 22.3; −0.11 / +0.78; +18.6; +13.0; 1967; 20.1 | N, N, N, —, —, —, N, MPa | C, A | 7F | 1.07·17·9.80665 = 178.4 |
| N7.30 | WE 7.4 board 3σ accel (WE 6.1); F on 2 g part; unstaked lead σ; bond τ; peel σ; MoS bond; cycles per axis | 39.3; 0.771; 164; 0.024; 0.036; +60; 8391 | g, N, MPa, MPa, MPa, —, — | C, A | 7G | Lead: M = 0.385·9 mm; σ = Mc/I, I = π·0.6⁴/64; rerun 2026-12-15 with the board of N6.50 |
| N7.40 | P7.1 preload range 1.0 N·m, K 0.15–0.25; ratio | 1333–2222; 1.67 | N | C | 7H | Hand |
| N7.41 | P7.2 separation load / preload (φ 0.2, n 0.5) | 1.11 | — | C | 7H | 1/(1 − 0.1) |
| N7.42 | P7.8 torque for 65 % yield; nominal P; P_max | 1.73; 2878; 3885 | N·m, N, N | C | 7H | 0.2·0.003·2878 |
