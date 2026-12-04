# S3 — Number log, Chapter 5 (Solar array design and sizing)

Pass 1, 2026-12-01. Every computed number in `chapters/05_solar_array_design.md`. Rerun (from `analysis/`):

    python3 ch05_string_design.py; python3 ch05_inverse_sizing.py; python3 ch05_string_loss_sada.py
    python3 ch05_mass.py; python3 ch05_problems.py

Logs in `analysis/out/ch05_*.log`, data in `analysis/out/ch05_*.json`. The simulator closure run used for loads is
`analysis/out/ch05_power_budget_all.json` (`sim/tools/power_budget.py --profile all --orbits 12 --report json`, EOL).
Labels: C calculated, E estimated, A assumed, R read from config.

## Cell and string (WE5.1) — `ch05_cell_model.py`, `ch05_string_design.py`

| ID | Quantity | Value | Unit | Label | Inputs | Independent check |
|---|---|---|---|---|---|---|
| N5.1 | Cell Isc, Imp (BOL, 28 °C) | 0.5191, 0.5043 | A | C | EXT-S3-01 Jsc, Jmp × 30.18 cm² [ASSUMPTION area] | Pmp 1.2159 W = 2.411 × 0.5043 (fit reproduces datasheet MPP exactly) |
| N5.2 | Single-diode fit n, Rs (28 °C) | 2.539, 0.1018 | –, Ω | C | four datasheet points, Rsh 1e5 Ω cm² [ASSUMPTION] | identical to ch03_cell.py (n 2.53879, Rs 0.101813 Ω) |
| N5.3 | Cell Vmp at 65 °C BOL / EOL | 2.175 / 2.057 | V | C | fixed n, Rs; Voc(T) with −6.0 mV/K [EXT-S3-09, A]; EOL V × 0.95 [A] | linear EXT-S3-02 value 2.182 V (0.3 %) |
| N5.4 | Pmp(65 °C)/Pmp(28 °C) | 0.9155 | – | C | model | config 0.926; ch03 model coefficient −0.00228/K gives the same |
| N5.5 | Cell Voc at −60 °C | 3.228 | V | C | 2.700 + 0.0060 × 88 | linear by construction |
| N5.6 | 18-cell string Vmp 28 °C / 65 °C BOL / 65 °C EOL | 43.4 / 39.15 / 37.02 | V | C | N5.3 | EXT-S3-03 hand values 43.4 / 39.3 / ≈37 |
| N5.7 | Buck minimum string voltage | 36.12 | V | C | 33.6/0.95 + 0.45 + 0.30 [A: Dmax, diode, harness] | dimensional |
| N5.8 | Hot-EOL headroom, 18 cells | 0.91 | V | C | N5.6 − N5.7 | 17 cells: 34.97 V < 36.12 V (fails) |
| N5.9 | Wing temperature at which headroom vanishes | 76.2 | °C | C | linear Vmp coefficient, EOL factor | — |
| N5.10 | Cold string Voc, 18 cells at −60 °C | 58.1 | V | C | N5.5 | simulator thermal-network wing minimum −49.3 °C gives 56.95 V |
| N5.11 | Converter input rating after 0.80 derating | 72.6 | V | C | N5.10 / 0.80 [A] | — |
| N5.12 | Cells per wing / ±X / ±Y / +Z | 39 / 19 / 9 / 5 | – | C | eps.yaml areas / 30.18 cm² | wing 2 × 18 = 36 used, 0.1086 m² |
| N5.13 | Short-string Vmp hot EOL: 9 cells / 5 cells | 18.51 / 10.28 | V | C | N5.3 | both < 24.0 V bus minimum → boost |
| N5.14 | Short-string Voc cold: 9 / 5 cells | 29.05 / 16.14 | V | C | N5.5 | — |
| N5.15 | Wing (36 cells) Pmp at 65 °C; after 0.97 × 0.95 | 40.07; 36.93 | W | C | model | config wing at normal incidence 34.95 W → implied assembly factor 0.946 |
| N5.16 | Bypass diode Vf and dissipation at Imp, 65 °C | 0.672; 0.339 | V; W | C | Si diode Is 1e-8 A, n 1.3 [A] | typical Si junction 0.6–0.7 V |

## Shading (Fig. 5.2) — `ch05_string_design.py`

| ID | Quantity | Value | Unit | Label | Inputs | Check |
|---|---|---|---|---|---|---|
| N5.17 | Healthy 18-cell string Pmp, 65 °C BOL | 20.04 at 39.20 V | W | C | model | = 18 × cell Pmp at 65 °C |
| N5.18 | One cell at 50 %, bypass: Pmp; loss | 18.59 at 36.37 V; 7.2 % | W | C | model | one cell = 5.6 % of string + diode drop |
| N5.19 | Second (low-current) maximum | 11.28 at 42.7 V | W | C | model | below the shaded cell's photocurrent |
| N5.20 | One cell at 50 %, no bypass: Pmp; loss; cell voltage | 13.98 at 27.64 V; 30.2 %; −9.71 V | W; –; V | C | breakdown −10 V [A, illustrative] | — |
| N5.21 | Hot-spot dissipation, string shorted | 5.15 | W | C | as N5.20 | — |

## Inverse sizing (WE5.2, Fig. 5.4) — `ch05_inverse_sizing.py`

| ID | Quantity | Value | Unit | Label | Inputs | Check |
|---|---|---|---|---|---|---|
| N5.22 | Required wing area, imaging 26.5 W, worst β | 0.1143 | m² | C | D1 chain, η_ecl 0.94, K_EOL 267.2, β −30.66°, f 0.3576 | forward route residual 3.6e-15 W |
| N5.23 | Required wing area, nominal 22.9 W, worst β | 0.0893 | m² | C | as N5.22 | forward route |
| N5.24 | Required area, longest eclipse: nominal / imaging | 0.0860 / 0.1094 | m² | C | β −20.62°, f 0.3698 | forward route |
| N5.25 | Body faces sunlit average, worst β / longest eclipse | 15.93 / 15.69 | W | C | ch05_orbit_power closed form | quadrature (00_baseline) |
| N5.26 | Configured / required (governing) | 2.10 | – | C | 0.240 / N5.22 | — |
| N5.27 | Largest orbit-average load the configured wings carry, worst β / longest eclipse | 44.65 / 46.61 | W | C | bisection | simulator imaging_continuous 46.10 W load against 45.07 W generation runs a −1.04 W deficit (consistent) |
| N5.28 | Limiting case: imaging, β = 0, no body | 0.161 | m² | C | — | upper bound |

Loads 22.9 W and 26.5 W: simulator closure run (nominal 22.86 W, nominal_imaging 26.47 W, worst β, EOL).

## One string lost and stuck SADA (WE5.3, Fig. 5.3) — `ch05_string_loss_sada.py`

| ID | Quantity | Value | Unit | Label | Inputs | Check |
|---|---|---|---|---|---|---|
| N5.29 | Generation, nominal, EOL worst β (quadrature) | 45.67 | W | C | ch05_orbit_power | 00_baseline H3.2 45.67 W; simulator 45.18 W (4 orbits) |
| N5.30 | One wing string lost: generation; ratio to 22.9 W | 36.81; 1.61 | W; – | C | half of +Y wing removed | — |
| N5.31 | +X face lost | 42.53 | W | C | — | — |
| N5.32 | Simulator "string A" lost | 23.49 (ratio 1.03) | W | C | +X, +Y, +Z, +Y wing removed | simulator injection 23.26 W (−1 %) |
| N5.33 | Body only, EOL / BOL | 10.23 / 11.15 | W | C | wings removed | tumbling and limiting checks |
| N5.34 | Stuck SADA, one-sided cells: best (θ 65–115°) / worst (θ −90°) / mean | 27.79 / 11.95 / 21.5 | W | C | n = (cos θ, 0, sin θ) | best < tracking; worst > body only |
| N5.35 | Stuck: total generation loss best / worst | 39 / 74 | % | C | N5.34 / N5.29 | — |
| N5.36 | Fraction of seize angles with generation < 22.9 W | 51 | % | C | 5° sweep | — |
| N5.37 | Simulator frozen-wing law (as coded): θ 0 / 45 / 90 | 20.74 / 20.25 / 22.81 | W | C | n = (−sin θ, cos θ, 0), back-to-back cells | simulator runs: 20.97 (θ 0), 22.84 (θ 90) W |
| N5.38 | Simulator law total loss θ 0 / 90 | 54.6 / 50.0 | % | C | — | manual 01_eps.md "~36 %" (disagrees: finding F8) |
| N5.39 | Wings re-pointed at the Sun (attitude mitigation) | 41.2 | W | C | 0.240 × 267.2 × (1 − 0.3576) | > 22.9 W load |

## Mass (WE5.4) — `ch05_mass.py`

| ID | Quantity | Value | Unit | Label | Inputs | Check |
|---|---|---|---|---|---|---|
| N5.40 | Wings at normal incidence BOL / EOL | 69.89 / 64.12 | W | C | 0.240 m² × K | H3.5 |
| N5.41 | Specific power BOL / EOL / orbit-average EOL | 32.7 / 30.0 / 16.6 | W/kg | C | 2 × 1.07 kg (R) | EnduroSat 36.1 W/kg (2 × 19.2 W, 1.065 kg) |
| N5.42 | Areal density of wing assembly | 7.48 | kg/m² | C | 1.07 / 0.143 | D1 Step 5 range gives 0.41–0.89 kg per wing (rule undercounts mechanism) |
| N5.43 | EOSAT-1 wing EOL / EnduroSat "in LEO" | 0.835 | – | C | — | — |

## Problems — `ch05_problems.py`

P1 9 cells, 29.05 V; P2 0.114 Wh; P3 365 K, 394 K; P4 10.23 W, 45 %; P5 0.0648 °/s, 360 s; P6 0.159 m²;
P7 0.443 kg, 72 W/kg; P8 2.63 W, 1.31 W.

## Assumptions in force (Chapter 5)

- `[ASSUMPTION]` cell area 30.18 cm² (EXT-S3-02); dVoc/dT −6.0 mV/K and dJsc/dT +0.010 mA/cm²/K (EXT-S3-09, new);
  EOL voltage factor 0.95 (EXT-S3-03); Rsh 1e5 Ω cm² (shared with ch03).
- `[ASSUMPTION]` buck Dmax 0.95, blocking diode 0.45 V, harness 0.30 V, voltage derating 0.80.
- `[ASSUMPTION]` reverse breakdown −10 V and Bishop parameters for Fig. 5.2 (illustrative only).
- `[ASSUMPTION]` cold wing −60 °C (EXT-S3-07), compared with the thermal network's −49.3 °C.
