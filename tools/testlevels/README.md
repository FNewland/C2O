# c2o_testlevels

Tool T5 of `tools/TOOL_MAP.md`: environmental test levels and margins shared by volumes
S1 (*Spacecraft Structures*), S2 (*Spacecraft Thermal Control*) and V1 (*Assembly,
Integration and Test*), so that the three volumes cannot disagree about EOSAT-1's
qualification, protoflight or acceptance numbers. MIT licence (`tools/LICENSE`).

Python 3.10 or later. Runtime dependencies: `c2o-core` (`tools/c2o_core`), `numpy`, `scipy`,
`pyyaml`, `matplotlib` (figures only).

```
pip install -e tools/c2o_core -e tools/testlevels       # add --break-system-packages if needed
pytest tools/testlevels/tests                           # also runs without installing
c2o-testlevels validate --report md                     # validation appendix table
```

Without installing, a volume's `analysis/` script can put `tools/testlevels/src` on
`sys.path`; the package then finds `tools/c2o_core/src` by itself.

## What it does

| Area | Functions | Method |
|---|---|---|
| Break-point spectra | `Curve`, `envelope`, `crossings` | straight segments on log-log axes; exact integrals of p(f) f^k; exact upper/lower envelopes with crossings in closed form; band scaling with steps (notches, tolerance bands) |
| Random ASD | `PSD.grms()`, `.velocity_rms()`, `.displacement_rms()`, `.segment_table()`, `.grms_numeric()` | closed-form log-log integration; trapezoid check |
| Random levels | `random_level`, `random_levels`, `workmanship`, `generalized`, `tolerance_band`, `runup_levels`, `random_notch`, `equivalent_duration`, `p95_50` | MPE x margin (dB from the standard), duration per axis, exact envelope with the GEVS workmanship minimum, GEVS §1.13 / ECSS Table 4-1 tolerance bands |
| Response | `miles`, `miles_grms`, `sdof_grms`, `transmissibility`, `random_equivalent_srs`, `relative_displacement_peak_m` | Miles' equation, checked by the exact SDOF integral |
| Sine | `sine_level`, `sweep_time_s`, `displacement_m`, `crossover_frequency`, `displacement_limited`, `notch_depth_db`, `notched_profile`, `halfpower_time_s`, `sine_test_needed` | factor x limit and sweep rate from the standard; stroke-limited profile as an exact lower envelope; primary notch for a response limit |
| Shock | `SRS`, `srs_level`, `srs_envelope`, `srs_margin_db`, `srs_from_time_history`, `halfsine_residual_srs` | MEFE x factor or + dB (NASA-STD-7003A, GEVS, ECSS); exact envelopes and minimum margins; maximax SRS by exact ZOH simulation, checked against the half-sine closed form |
| Thermal | `TempRange`, `gevs_ranges`, `ecss_ranges`, `margins_to`, `capped`, `cycles`, `dwell`, `cycle_duration_s`, `campaign_duration_s`, `tvac_profile` | GEVS AFT ± 15/10/5 C (with the 5 C uncertainty margin and the fixed-setpoint heater rule) and the ECSS-E-ST-31 ladder (calculated → predicted → design → acceptance → qualification) |
| Cases and CLI | `cases.run_case`, `c2o-testlevels` | YAML in, Markdown/JSON/YAML out, `NUMBERS.md` rows, exit status 1 when a check fails |

### The code holds no levels

Every factor, margin, duration, cycle count and spectrum is in a standard file in
`src/c2o_testlevels/data/` (schema `c2o.testlevels.standard/1`):

| id | Document | File |
|---|---|---|
| `gevs` | GSFC-STD-7000B (2021) | `gevs_7000b.yaml` |
| `ecss` | ECSS-E-ST-10-03C Rev.1 (2022), ECSS-E-ST-31C, ECSS-E-ST-32-10C Rev.2 | `ecss_e_st_10_03c_rev1.yaml` |
| `nasa-std-7003` | NASA-STD-7003A (2011) | `nasa_std_7003a.yaml` |
| `lsp-317` | LSP-REQ-317.01 Rev. B (2014) | `lsp_req_317_01b.yaml` |

Each row gives its clause and a status: `V` (read by a C2O volume on 2026-12-01), `C` (to
confirm) or `project` (a choice recorded in a volume's `EOSAT1_EXTENSIONS`). Any output that
rests on a `C` row is flagged `[TO CONFIRM]`; VALIDATION.md §4 lists those rows. A user may
pass the path of their own standard file (for example a launch provider's test table) wherever
an id is accepted. The launch environment (MPE, sine MPE, quasi-static loads, shock SRS) is
user input: `examples/eosat1/spx_rpug_v11_environment.yaml` holds the SpaceX RPUG v11 values
the volumes cite (copyright SpaceX; values cited, tables not reproduced).

### Conventions

* **Units.** Frequencies in Hz; ASD in g²/Hz; SRS and sine levels in g; temperatures in K
  inside (`TempRange.c` gives °C). Test standards print accelerations in g, so the tool keeps
  them in g in keys named `_g` / `breakpoints` and multiplies by `c2o_core.units.g0` itself
  where SI is needed (displacement, velocity, force). Strings such as `"6.8 grms"` are refused,
  as TOOL_MAP principle 5 asks. Temperatures, times and lengths in case files are strings with
  units (`"-12.6 degC"`, `"2 h"`, `"25.4 mm"`) or `{eosat1: <file.yaml:key>}` references; a
  bare number for a temperature is refused.
* **"+3 dB" on an ASD** is a factor 2 by default (`three_db_as_two=True`), as GEVS writes its
  own Table 2.4-3 (qualification 0.16 = 2 × acceptance 0.08 g²/Hz) and as V1 and S1 compute
  "MPE + 3 dB". `three_db_as_two=False` uses 10^0.3 = 1.995 (0.05 % lower g_rms). Tolerance
  bands and SRS margins use the literal dB (SRS: amplitude dB, +3 dB = × 1.413).

## Command line

```
c2o-testlevels random  --input examples/eosat1/eosat1_random_protoflight.yaml [--out DIR] [--plot]
c2o-testlevels sine    --input examples/eosat1/eosat1_sine_protoflight.yaml
c2o-testlevels shock   --input examples/eosat1/eosat1_shock.yaml
c2o-testlevels thermal --input examples/eosat1/eosat1_tvac_protoflight.yaml
c2o-testlevels run     --input <any case>                 # dispatch on the schema line
c2o-testlevels grms    --bp "20:0.01,50:0.015,700:0.015,800:0.03,925:0.03,2000:0.00644"
c2o-testlevels miles   --fn 300 --q 10 --asd 0.04
c2o-testlevels crossover --accel-g 1.875 --stroke "12.7 mm"
c2o-testlevels standards [gevs|ecss|nasa-std-7003|lsp-317]
c2o-testlevels validate [--report md|json|yaml]
```

Common options: `--format md|json|yaml`, `--lang en|fr`, `--eosat1 PATH`, `--out DIR`
(writes `<kind>_result.<fmt>` and appends rows to `DIR/NUMBERS.md`), `--plot`.
Exit status 1 when a check fails: a published MPE g_rms not reproduced, a 3σ input
displacement beyond the stroke, a level above the shaker rating, a test SRS below the
required level, a protoflight TVAC range outside a unit's limits (`fail_on_limits: false`
turns the last into a report only). The EOSAT-1 protoflight TVAC example exits 1 on purpose:
the battery cold plateau is 5 K below its 0 °C charge limit (V1 H3.3).

### Case files

| Schema | Keys |
|---|---|
| `c2o.testlevels.environment/1` | `name`, `source`, `url`, `licence_note`, `random_mpe {breakpoints, grms_published, statistic, clause}`, `sine_mpe {band_hz, axial_g, lateral_g}`, `quasi_static {axial_g, lateral_g}`, `shock_srs {q, breakpoints}` |
| `c2o.testlevels.random/1` | `environment` or `mpe`, `standard`, `models`, `workmanship_floor`, `floor`, `margin_db`, `duration_s`, `three_db_as_two`, `article {moving_mass_kg, stroke_pp}`, `responses [{fn_hz, q}]`, `tolerance`, `runup_db`, `checks {mpe_published_tol_pct, shaker_rating_grms}` |
| `c2o.testlevels.sine/1` | `environment` or `sine_mpe`, `standard`, `models`, `axes`, `stroke_pp`, `first_mode_hz`, `modes [{axis, fn_hz, q, response_limit_g}]`, `factor`, `rate_oct_per_min`, `checks {full_level_at_f_lo}` |
| `c2o.testlevels.shock/1` | `environment` or `srs [..]` (several are enveloped), `standard`, `models`, `margin_db`, `test_srs`, `required_margin_db`, `random_equivalent {random_case, model, fns_hz, q, sigma}` |
| `c2o.testlevels.thermal/1` | `route gevs/ecss/both`, `aft_from predicted/uncertainty`, `basis predicted/calculated`, `correlated`, `units [{name, predicted, calculated, aft, design, limits, heater_setpoint, sensor_accuracy, governs_plateaus}]`, `cycle {rate_K_per_min, dwell, test, n_cycles or cycles_standard/cycles_key, overhead}`, `fail_on_limits` |

## How S1, S2 and V1 chapters call it

From an `analysis/` script (the drafting brief §4 asks that every number come from a script):

```python
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "testlevels" / "src"))
from c2o_testlevels import PSD, random_level, miles, sdof_grms, sine_level, gevs_ranges, TempRange
from c2o_testlevels.cases import run_case

mpe = PSD.from_points([(20, .01), (50, .015), (700, .015), (800, .03), (925, .03), (2000, .00644)])
pf = random_level(mpe, "protoflight", "gevs")          # 8.19 grms, workmanship governs 59.9-667 Hz
g = miles(pf.psd, 300, 10); check = sdof_grms(pf.psd, 300, 10)
obc = gevs_ranges(TempRange.from_c(-12.6, 33.0))["protoflight"].c    # (-22.6, 43.0)
res = run_case(".../tools/testlevels/examples/eosat1/eosat1_random_protoflight.yaml")
```

* **V1** Ch. 3, 9, 10 and Appendix A: replace the prototype helpers in
  `ch03_test_levels.py`, `ch09_mechanical.py`, `ch04_shaker_sizing.py` and the margin part of
  `ch10_tvac.py` with these calls; put `c2o-testlevels validate --report md` in the validation
  appendix. The chamber network model of `ch10_tvac.py` stays in V1 (T6 `thermnet` owns it).
* **S1** Ch. 2, 9, 13: `PSD`, `random_level`, `tolerance_band`, `miles`/`sdof_grms`,
  `sine_level`/`displacement_limited`, `SRS`/`srs_level`; the SRS of a time history replaces
  the routine in `ch09_srs.py` (same method). Structural response and notching against modal
  force (S1 Ch. 13 SRSS of modes) stays in S1 / T3 `struct`; `random_notch` gives the input notch.
* **S2** Ch. 13: `ecss_ranges` / `gevs_ranges` with `heater_setpoint` and `sensor_accuracy`
  reproduce the WE 13.1 chain; `cycles` and `dwell` read GEVS Table 2.6-1.
* Use the shared case files in `examples/eosat1/` (or copies in a volume's `analysis/`) so the
  three volumes quote the same EOSAT-1 levels; `--out` writes rows ready for `NUMBERS.md`.

## Licence boundary

No module imports `sim/` code (a test checks for `smo_*` imports). EOSAT-1 configuration values
are read through `c2o_core.eosat1` as data. The tests import two book analysis scripts read-only
(with bytecode writing off) only to show that the prototypes and the tool agree.

## Validation

`VALIDATION.md` lists every benchmark (GEVS Tables 2.4-3 and 2.4-4, SpaceX RPUG Table 4-6,
closed-form flat and sloped spectra, EOSAT-1 consistency cases) and every independent-route
check, with sources.
## Rows added on 15 December 2026

* `spx-rpug` (`data/spx_rpug_v11.yaml`): the test rows of the SpaceX Rideshare Payload User's Guide
  Version 11, Table 6-2, for a containerised CubeSat, as the three models the tool knows
  (qualification MPE + 3 dB for 2 min, protoflight and acceptance MPE for 1 min), with the advised
  shock margins and the signature rule (shift below 10 %, first mode above 40 Hz). Every row is
  status C until read in the PDF. The environment stays user input.
* `lsp-317`: random qualification (MPE + 6 dB, 3 min) and acceptance (MPE, 1 min), shock margins
  and the thermal vacuum bakeout rows (70 degC for 3 h, fallback 60 degC for 6 h), status C.
* EOSAT-1's protoflight case keeps the GEVS envelope (8.19 grms). Its note now says that this is
  more severe than the provider's own protoflight row (the MPE, 5.57 grms).

