# NUMBERS_ch10 — Finite element modelling with open solvers

Every computed number in `chapters/10_finite_element_modelling.md`. Run on 2026-12-01 with Gmsh 4.15.2 (Python
module), CalculiX ccx 2.21 (Ubuntu package; manual cited is 2.24), Python 3.13, NumPy, SciPy. Rerun (from
`analysis/`, solvers needed for the first three): `python3 ch10_fe_benchmarks.py` (about 2 min);
`python3 ch10_eosat1_fe.py` (about 20 min on two cores; three meshes, two boundary conditions, checks);
`python3 ch10_fe_modeshapes.py` (about 1 min); then, without solvers, `python3 ch10_eosat1_post.py;
python3 ch10_wall_variant.py; python3 ch10_problems.py`. Outputs: `analysis/out/ch10_*.json`,
`analysis/out/ch10_eosat1_mesh.npz` (mesh and mode shapes for Figs 10.2–10.3). Scratch files in
`$S1_FE_WORK` (default `/tmp/s1_fe_work`).

## WE 10.1 benchmarks (ch10_fe_benchmarks.py)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| F10.1 | SSSS panel closed form f11 / f12 | 47.57 / 86.38 | Hz | C | H4 inputs | = H4.5; Leissa SP-160 formula |
| F10.2–5 | S4, 4/8/16/32 across short side (28/104/416/1664 el.) | 123.28 / 56.41 / 48.13 / 47.57 | Hz | C | ccx *FREQUENCY | Errors +159 / +18.6 / +1.17 / −0.007 % |
| F10.6–9 | S8R, same meshes | 47.23 / 47.42 / 47.45 / 47.45 | Hz | C | | Errors −0.72 / −0.33 / −0.26 / −0.26 % |
| F10.10 | S8R second mode, finest | 86.11 | Hz | C | | −0.31 % vs 86.38 |
| F10.11 | Cantilever closed form: tip deflection 1 N; f1; f2; stiff-axis f1 | 34.19 mm; 12.18; 76.35; 60.92 Hz | — | C | 7075, 366 × 10 × 2 mm | Euler–Bernoulli |
| F10.12 | B32 (10 el.): deflection; f1; f2 | 33.06 mm (−3.29 %); 12.46 (+2.25 %); 79.05 Hz (+3.54 %) | — | C | | — |
| F10.13 | B32 stiff-axis | 61.35 | Hz | C | | 60.92 closed form |
| F10.14 | S8R strip (20 × 2): deflection; f1; f2 | 33.76 mm (−1.24 %); 12.29 (+0.84 %); 76.99 Hz (+0.84 %) | — | C | | — |
| F10.15 | S8R stiff-axis | 60.96 | Hz | C | | — |
| F10.16 | Software versions | ccx 2.21, Gmsh 4.15.2 | — | — | | — |

## WE 10.2 model and checks (ch10_eosat1_fe.py, ch10_eosat1_post.py, ch10_wall_variant.py)

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| F10.17 | Rails: equal-area square 5.48 mm; mass | 30 mm²; 0.123 kg | — | C, X (S1-X5-01) | | 4 × 0.366 × 30e-6 × 2810 |
| F10.18 | Wall: equivalent thickness; modulus | 3.0 mm; 9.56 GPa | — | A, C | 40 % × 71.7 GPa × 1.0/3.0 | E t = 0.4 × E × 1 mm |
| F10.19 | −Z deck equivalent thickness (D 1316 N·m) | 5.89 | mm | C | S1-X6-01 | t³ = 12 D (1 − ν²)/E |
| F10.19b | Mid and +Z deck mass each | 0.3335 | kg | C | (0.80 − 0.133)/2 | — |
| F10.19c | Oscillator springs: wing, imager, prop | 6.92e5; 6.43e6; 1.31e7 | N/m | C | m (2π f)² with 127.97, 384.7, 462.5 Hz | — |
| F10.19d | Wall variant 1 mm / 40 %: first elastic free-free modes | 56.1, 59.4, 63.7 | Hz | C | nx 5 | Adopted wall: 127.8 Hz |
| F10.19e | Mesh sizes nx 5 / 10 / 15 | 2194 / 9135 / 20 371 nodes; 741 / 3066 / 6822 S8R; 72 / 144 / 216 B32 | — | C | | — |
| F10.19f | Free-free: rigid modes; largest; first elastic | 6 below 1.28 Hz; 0.001 Hz; 127.8 Hz | — | C | nx 10 | First version (shared spider nodes) gave 8 zero modes |
| F10.19g | Rigid translation: max strain energy; residual | 7.6e-16 J; 8.3e-5 N | — | C | 3-2-1 enforced on deck nodes | ECSS-E-ST-32-03 typical 1E-3 J, 0.1 N |
| F10.19h | Rigid rotation 1e-3 rad scaled to 1 rad: energy; residual; ref-node deviation | 2.3e-18 J; 5.7e-6 N; < 1e-11 m | — | C | | Linear scaling |
| F10.19i | Unit-g reactions each axis | 121.602 N = 12.4000 kg | — | C | g0 9.80665 | = H1.1 |
| F10.19j | Model mass, free-free | 12.4002 | kg | C | | 0.002 % from budget |
| F10.19k | CG from reaction moments | (0.00, −5.14, +3.37) | mm | C | | H1b (0.0, −5.1, 0.4); deck-split shift +2.96 mm gives (0.0, −5.1, 3.36); residual 0.04 mm |
| F10.19l | Model inertia about origin | 0.155, 0.124, 0.064 | kg·m² | C | free-free total effective mass | `aocs.yaml` 0.180, 0.150, 0.060; Ch. 12 0.197, 0.159, 0.077 |
| F10.19m | Rib recovery: neutral axis; I_w; c; factor; D | 2.31 mm; 19.1 mm³; 9.69 mm; 2.93; 1477 N·m | — | C | Ch. 6 rib geometry | D 12 % above Ch. 6 smeared 1316 N·m |

## WE 10.3 modes (BC A rail ends / BC B rails held; nx 10)

| # | Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|---|
| F10.20 | Mode 1 BC A: f; m_eff X | 123.5; 3.163 | Hz; kg | C | Ch. 8 lumped 122.5 Hz, 3.157 kg (+0.8 %) |
| F10.21 | Mode 2 (antiphase wings) | 127.8 | Hz | C | Ch. 8 128.0 Hz; zero effective mass in both |
| F10.22 | Modes 3–6 (local) | 150.9–186.8, m_eff < 0.11 kg | Hz | C | Structure carries 91–99 % of kinetic energy |
| F10.23 | Mode 5 | 180.1 Hz, 1.900 kg X | — | C | — |
| F10.24 | Mode 7 (AOCS 76 %) | 191.5 Hz, 0.967 kg Y, 0.182 kg Z | — | C | Below Ch. 8 200 Hz allocation: S1-DR-32 |
| F10.25 | Mode 8 (prop 90 %) | 239.0 Hz, 1.642 kg X | — | C | Strut 462.5 Hz on rigid base (Ch. 5) |
| F10.26 | Mode 9 (prop 77 %) | 265.6 Hz, 2.180 kg Z | — | C | — |
| F10.27 | Mode 10 (imager 72 %, battery 19 %) | 281.8 Hz | — | C | — |
| F10.28 | Mode 11 | 283.4 Hz, 2.104 kg Y | — | C | — |
| F10.29 | Mode 13 (imager 98 %, X) | 307.3 Hz | — | C | E-13 target 300 Hz; Ch. 6 Dunkerley design point |
| F10.30 | Mode 14 (imager 50 %, Z) | 316.5 Hz | — | C | — |
| F10.31 | Sum of m_eff, 60 modes, BC A (to 864 Hz) | 10.99 / 11.41 / 5.83 | kg | C | Remainder at supports/high modes |
| F10.32 | Same BC B (to 980 Hz) | 6.75 / 5.33 / 11.10 | kg | C | — |
| F10.33 | Sum of first 12 X effective masses | 6.71 | kg | C | Arithmetic |
| F10.34 | BC B mode 1: f; m_eff X | 127.4; 2.218 | Hz; kg | C | — |
| F10.35 | BC B: 151.0, 157.5, 187.0, 187.3 (1.317 kg X), 193.7 (0.813 Y), 255.8 (1.614 X), 265.9 (2.160 Z), 283.4, 289.9, 309.1, 319.7 | — | Hz | C | — |
| F10.36 | Convergence first X mode nx 5/10/15 | 123.86 / 123.54 / 123.44 | Hz | C | Richardson: 123.27 Hz, order 1.15; nx 10 +0.22 % |
| F10.37 | First Z mode nx 5/10/15 | 271.1 / 265.6 / 265.5 | Hz | C | — |
| F10.38 | First Y mode (> 0.5 kg) nx 5/10/15 | 198.2 / 191.5 / 184.9 | Hz | C | Different mode at nx 15 (mode 5); spider stiffening |
| F10.39 | Kinetic-energy shares | see `out/ch10_fe_modeshapes.json` | — | C | Shares + structure = 1 |
| F10.40 | Bare box (Ch. 5/8) | 290.5 | Hz | — | Quoted from Ch. 8 Table 8.3 |

## WE 10.4 random and stress

| # | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| F10.41 | Imager X, BC A: rms; dominant mode; peak |H| | 13.44 g; 13 (307.3 Hz); 9.58 at 307.1 Hz | — | C | envelope, ζ 0.05, 60 modes | WE 9.1 13.73 (−2.1 %) (rerun 2026-12-03, GEVS plateau fix) |
| F10.42 | Imager Y, BC A | 10.10 g; mode 10 (281.8 Hz); 4.18 at 277.5 Hz | — | C | | — |
| F10.43 | Imager Z, BC A | 13.20 g; mode 14 (316.5 Hz); 6.16 at 313.7 Hz | — | C | | — |
| F10.44–46 | BC B: X / Y / Z | 13.38 / 9.63 / 13.84 | g rms | C | | Z +0.8 % vs WE 9.1 |
| F10.47 | Ratio FE X / SDOF | 0.979 | — | C | | — |
| F10.48 | Peak |H| of pure oscillator Q 10 | 10.05 | — | C | √(1 + 4ζ²)/(2ζ) | — |
| F10.49 | −Z deck limit von Mises (shell surface) axial / lateral | 2.89 / 5.42 | MPa | C | BC B, 10 g / 17 g swept | — |
| F10.50 | −Z deck design yield (× 1.65 × 2.93) ; MoS | 26.2; +8.19 | MPa | C, A (241 MPa) | | Ch. 6 ribbed deck MoS +8.72 (ultimate, 444 N) |
| F10.51 | Mid deck limit axial / lateral | 3.89 / 13.57 | MPa | C | | — |
| F10.52 | Mid deck design yield; MoS | 22.4; +9.76 | MPa | C | | 241/22.4 − 1 |
| F10.53 | Problem 10.6: −Z axial design yield (rib); MoS | 14.0; +16.25 | MPa | C | 1.65 × 2.89 × 2.93 | — |
| F10.54 | 6061-T6 yield used | 241 | MPa | A | typical minimum | Not an allowable |

## Problems (ch10_problems.py)

| # | Answer | Check |
|---|---|---|
| P10.1 | = F10.2–9 | — |
| P10.3 | Deck effective 511.0 Hz; with 300 Hz bracket 258.7 Hz | Dunkerley from F10.29 and 384.7 Hz |
| P10.4 | 0.248 kg | 2 % of 12.40 |
| P10.5 | 123.5 vs 122.5 (+0.8 %); bare box 290.5 Hz | — |
| P10.6 | 14.0 MPa; MoS +16.2 | F10.53 |
| P10.8 | Order 1.15; 123.27 Hz; +0.22 % | F10.36 |
| P10.9 | 13.44 / 10.10 / 13.20 g rms; X −2.1 %; Z (BC B) +0.8 % | F10.41–47 |
