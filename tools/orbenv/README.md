# c2o_orbenv

Tool T11 of `tools/TOOL_MAP.md`: the neutral environment of a LEO spacecraft. It gives the
density and composition of the upper atmosphere, the atomic-oxygen (AO) flux and fluence on
each surface, the erosion of exposed polymers, and the drag decay lifetime with its spread
over solar-activity scenarios. Owner volume D3 (*The Space Environment and Its Effects*,
Chapters 10 and 14); also used by L2 (lifetime rules), S5 (drag make-up) and S2 (surface
degradation). MIT licence (`tools/LICENSE`).

Python 3.11 or later. Runtime dependencies: `c2o-core` (`tools/c2o_core`), `numpy`, `scipy`,
`pyyaml`, `sgp4`, `matplotlib` (figures only). Optional: `pymsis` (extra `[msis]`) for
NRLMSIS 2.1 at any point and to regenerate the shipped tables; `spacecdf-common`
(`design/packages/spacecdf-common`) for the SpaceCDF comparison routes.

```
pip install -e tools/c2o_core -e tools/orbenv       # add [msis] for pymsis
pytest tools/orbenv/tests                           # also runs without installing
c2o-orbenv validate --report md --write tools/orbenv/VALIDATION.md
```

Without installing, an `analysis/` script can put `tools/orbenv/src` on `sys.path`; the
package then finds `tools/c2o_core/src` by itself.

## What it does

| Area | Functions | Method |
|---|---|---|
| Density and composition | `atmosphere.table()` (`.rho`, `.number_density`, `.temperature`, `.composition`), `density_function(model)`, `scale_height`, `cira72_density`, `spacecdf_density` | NRLMSIS 2.1 global mean (Ap 15) shipped as a table, interpolated as D3 does (linear in F10.7, linear in ln rho with height); SpaceCDF's table (Ap 12) imported; CIRA-72 exponential for the classical comparison |
| NRLMSIS at a point (optional) | `msis.point`, `msis.global_mean_profile` | `pymsis` (NRLMSIS 2.1 or NRLMSISE-00 with `version=0`) |
| Orbit track | `track.sgp4_track`, `track.eosat1_track` | SGP4 from the TLE, GMST, WGS-84 geodetic height, air-relative velocity with a co-rotating atmosphere, nominal body frame (+X along track, +Y orbit normal, +Z zenith) |
| AO flux | `ao.flux`, `flux_cold_beam`, `tumbling_flux`, `side_face_ratio`, `mean_speed` | drifting-Maxwellian flux on one side of a plate (Bourassa and Gillis 1992 Eq. 8); limits checked; Monte Carlo check |
| AO along an orbit | `orbit_ao.track_atmosphere` (`table`, `pymsis` or `file`), `face_cosines`, `face_fluxes`, `monthly_forecast_fluence` | per-face flux on body faces and on Sun-tracking wings (front and back); tumbling plate; month-by-month fluence along an F10.7 forecast |
| Erosion | `ao.erosion_yield`, `erosion_depth`, `time_to_erode`, `erosion_yield_from_mass_loss`, `fluence_from_witness` | d = E_y F; yield sets `misse2` (default, Banks, Backus and de Groh 2008) and `banks2004` (the set D3 uses) |
| Solar activity | `solar.constant`, `swpc_series`, `spacecdf_series`, `scenario` | NOAA SWPC Cycle 25 prediction (median or bounds), then Cycle 24 observed shifted +22 yr or a constant; SpaceCDF Hathaway Cycle 26 |
| Lifetime | `lifetime.decay_circular`, `lifetime_quadrature`, `closed_form_lifetime`, `altitude_for_lifetime`, `decay_rate`, `drag_acceleration`, `makeup_dv_per_year`, `spacecdf_lifetime` | RK4 on da/dt = -sqrt(mu a) rho / B with a height-limited step (D3 Ch. 14); quadrature and closed form as second routes; SpaceCDF's `decay_lifetime_years` imported, not re-coded |
| Cases and CLI | `cases.run_case`, `c2o-orbenv` | YAML in, Markdown/JSON/YAML out, `NUMBERS.md` rows, exit status 1 when a check fails |

### Data shipped (`src/c2o_orbenv/data/`, SHA-256 in `MANIFEST.yaml`)

| Table | Content | Source and licence |
|---|---|---|
| `nrlmsis21_global_mean_ap15.csv` | rho, O, N2, O2, He, H, N, T; 100-810 km; F10.7 65-260 | derived with pymsis 0.13 (NRLMSIS 2.1); the NRLMSIS source is not shipped (TOOL_MAP section 5 item 5) |
| `swpc_predicted_solar_cycle.json` | SWPC Cycle 25 prediction, 2026-05 to 2030-12 | NOAA, public domain; same bytes as books/D3 `analysis/data` |
| `f107_monthly_obs_gfz.csv` | monthly mean observed F10.7, 1947-2026 | derived from the GFZ Kp/ap/F10.7 file, CC BY 4.0 |
| `erosion_yields.yaml` | E_y by material, two sets | NASA/TM-2008-215490 Table I; NASA/TM-2004-213400 Table 1 |
| `cira72_exponential.yaml` | CIRA-72 exponential fit (Vallado Table 8-4) | cited for the prop.yaml method only |

`c2o-orbenv data refresh nrlmsis21_global_mean_ap15` (needs pymsis) and
`c2o-orbenv data refresh f107_monthly_obs --gfz FILE` remake the derived tables. Nothing is
downloaded at run time.

### Conventions

* **SI inside.** Heights in m, densities in kg/m3 and m^-3, fluxes in m^-2 s^-1, yields in
  m^3/atom. Case files take strings with units (`"513 km"`, `"30 s"`, `"2 yr"`, `"25 um"`) or
  `{eosat1: ...}` references. Ballistic coefficients are bare numbers in keys ending
  `_kg_m2`; F10.7 is a bare number in sfu. Tables print the book units (cm^-2 s^-1,
  atoms/cm^2, um).
* **Year** = 365.25 d (Julian), as D3 and `c2o_core.units` use.
* **Height** is WGS-84 geodetic. For lifetime, `r_ref` maps height to semi-major axis. D3
  uses a - h_mean = 6366.1 km for EOSAT-1. The CIRA-72 method of `prop.yaml` and SpaceCDF use
  the equatorial radius (`r_ref: wgs84`).
* **Engineering estimates.** Results that rest on a method without a passing published
  benchmark carry an "engineering estimate" note: CIRA-72 densities, AO along a track from
  the global-mean table, and forecast fluence from the table. These cannot close a
  verification item.

## Command line

```
c2o-orbenv density  --input examples/eosat1/eosat1_density.yaml [--out DIR] [--plot]
c2o-orbenv ao       --input examples/eosat1/eosat1_ao.yaml
c2o-orbenv lifetime --input examples/eosat1/eosat1_lifetime.yaml
c2o-orbenv run      --input <any case>                 # dispatch on the schema line
c2o-orbenv rho      --h "513 km" --f107 140 [--model table|spacecdf|cira72|pymsis]
c2o-orbenv flux     --n 1.6e13 --v "7685 m/s" --temp "1022 K" --angle "60 deg"
c2o-orbenv life     --h0 "513 km" --b 77.9 --f107 140 --r-ref "6366.1 km"
c2o-orbenv yields   [--set misse2|banks2004]
c2o-orbenv data     list | verify | refresh NAME
c2o-orbenv validate [--report md|json|yaml] [--write VALIDATION.md]
```

Common options: `--format md|json|yaml`, `--lang en|fr`, `--eosat1 PATH`, `--out DIR`
(writes `<kind>_result.<fmt>` and appends rows to `DIR/NUMBERS.md`), `--plot`.

### Case files

| Schema | Keys |
|---|---|
| `c2o.orbenv.density/1` | `model` (table, spacecdf, cira72, pymsis), `cira_scale`, `altitudes`, `f107`, `compare` (models for ratio columns), `track {orbit, hours, step, source, file}`, `checks [{altitude, f107, rho_kg_m3, tol_pct}]` |
| `c2o.orbenv.ao/1` | `track {orbit: eosat1 or {tle1, tle2, start}, hours, step}`, `duration`, `source` (table, pymsis, file), `file`, `ap`, `f107`, `faces {name: [x, y, z]}`, `wings`, `forecast {swpc, after, start, months, source, stride}`, `materials`, `yield_set`, `thickness`, `cira_check {altitude, o_mass_fraction, f107}`, `limits [{material, face, f107, max}]` |
| `c2o.orbenv.lifetime/1` | `start`, `h0`, `ballistic_coefficients_kg_m2`, `r_ref`, `density`, `cira_scale`, `h_end`, `dh_step`, `max_years`, `scenarios {name: 140 or {swpc, after} or {spacecdf}}`, `closed_form`, `quadrature`, `targets [{lifetime, scenario}]`, `makeup {track, source, file, f107, a}`, `spacecdf {mass, area, cd, scenarios}`, `checks {max_lifetime, scenarios}` |

The `file` density source reads NRLMSIS output on the same track (columns `t_s`, `h_km`,
`F<f>_rho`, `F<f>_O`, `F<f>_T`). `examples/eosat1/eosat1_msis_track.csv` is that file for
EOSAT-1, made by `c2o_orbenv.generate.eosat1_track_file`, so the EOSAT-1 cases reproduce D3
without pymsis.

## EOSAT-1 examples and the D3 numbers

`examples/eosat1/` holds `eosat1_density.yaml`, `eosat1_ao.yaml`, `eosat1_lifetime.yaml` and
`eosat1_lifetime_cira.yaml`. Through the tool's API they reproduce 69 numbers of
`books/D3-space-environment/NUMBERS.md` (Ch. 10 N10-01 to N10-44, Ch. 14 R14.1 to R14.22, H3).
Most agree to 1e-6 or better with the full-precision `analysis/*.out.json`. The exceptions are
the wing fluxes (2e-5, from a different solar ephemeris) and the forecast fluences from the
table route (-1.4 to +0.2 %). VALIDATION.md section 3 lists every row, and
`tests/test_orbenv_eosat1.py` asserts them.

From an `analysis/` script:

```python
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "orbenv" / "src"))
from c2o_orbenv import atmosphere, lifetime, solar, ao
rho = atmosphere.density_function("table")
life = lifetime.decay_circular(505.8e3, 77.9, solar.swpc_series("predicted_f10.7"), rho,
                               r_ref_m=6366.1e3).years                      # 9.91 yr
ram = ao.flux(1.6e13, 7685.0, 1022.0, 1.0)                                  # m^-2 s^-1
```

## Findings for the D3 editor (the book is not edited by this tool)

1. **Constant-activity AO fluence samples one day.** D3's constant-F10.7 fluences (N10-27 to
   N10-32) and erosion depths (N10-39 to N10-44) scale the 24 h track of 20 August 2026 to two
   years. D3's own forecast (N10-33) steps the date month by month. With the same seasonal
   stepping at constant F10.7 = 140, the 2-year ram fluence is 1.02e21 cm^-2, 1.32 times
   N10-28. Kapton H recession is then 30.6 um, not 23.2 um, which is past a 25 um (1 mil)
   layer. The ratio N10-37 (forecast / F140 = 0.70) compares the two methods; on one method it
   is 0.53. The seasonal value is the better 2-year estimate. Test:
   `test_orbenv_ao.py::test_constant_activity_season_effect`.
2. **FEP erosion yield.** D3 uses 0.037e-24 cm^3/atom (BANKS2004). The MISSE 2 flight value in
   NASA/TM-2008-215490 Table I is 0.200e-24, 5.4 times higher. FEP ram recession at F10.7 = 140
   is then 1.55 um, not 0.29 um. Kapton H (3.00) and Mylar (3.01 against 3.0) agree. The tool's
   default set is `misse2`. The EOSAT-1 AO case selects `banks2004` so it reproduces D3.
3. **Global mean against the orbit mean.** D3 states this (R14.5); the tool shows it as well.
   On the epoch day the LTAN-10:00 track sees 0.73 to 0.77 of the global-mean density at the
   mean height. AO along the track from the global-mean table is therefore 1.32 to 1.40 times
   the NRLMSIS track flux, so the tool labels it an engineering estimate.
4. **SpaceCDF against D3 for EOSAT-1.** SpaceCDF's disposal model (Ap 12, Hathaway Cycle 26,
   R = WGS-84 + h, stop at 150 km) gives 9.61 yr from 513 km for B = 77.9 kg/m2. D3's forecast
   route gives 10.52 yr. The tool's RK4 run with SpaceCDF's inputs gives SpaceCDF's answer
   within 0.5 % (the Phase A limiting-case test).
5. **CanX-7.** Observed decay after sail deployment: 4.96 yr. The tool route (NRLMSIS 2.1
   table, observed F10.7) gives 4.88 yr. SpaceCDF gives 4.70 yr, because it uses a Hathaway
   shape for 2017 to 2022 instead of the observed activity.

## Licence boundary

No module imports `sim/` code; a test checks this. The EOSAT-1 configuration is read through
`c2o_core.eosat1` as data. The tests import D3 analysis scripts read-only (no bytecode written)
to show that the book's functions and the tool give the same numbers. NRLMSIS is reached only
through the optional `pymsis` package. The tool ships only derived tables, and their
generation is documented in `MANIFEST.yaml`.

## Not yet built

* Eccentric-orbit decay (orbit-averaged Gauss equations for a and e) for the perigee-lowering
  disposal of D3 `ch14_disposal.py` (R14.30 to R14.42). The perigee-lowering delta-v belongs to
  T9 `dvbud`.
* Storm-time drag from observed ap (D3 `ch14_storm_drag.py`, R14.50 to R14.52) and a
  time-series space-weather input (CelesTrak, NRCan or GFZ files).
* AO per surface from `geometry.yaml` (panel normals, areas and materials read from the
  configuration). Faces are given in the case file for now.
* The Banks, Backus and de Groh (2008) predictive equation for the yield of an untested
  polymer.
* Ionospheric plasma notes (IRI densities for charging), UV equivalent sun hours (D3
  `ch10_uv_esh.py`), and S2 surface-degradation coupling (alpha change with fluence and ESH).
* Orekit or GMAT decay propagation as an external cross-check (TOOL_MAP T11 lifetime route).
* A published lifetime benchmark that does not rely on a calibration made on the same flight.

## Validation

`VALIDATION.md` is generated by `c2o-orbenv validate --report md --write VALIDATION.md`. It
lists the benchmarks (pymsis published test vectors for NRLMSIS 2.1 and NRLMSISE-00, Bourassa
and Gillis 1992 for the flux formula, MISSE 2 yields, the CanX-7 re-entry, EOSAT-1 consistency
cases), the status of each method, the D3 reproduction table and the independent-route checks.
