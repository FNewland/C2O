# c2o_core

Shared core package (tool T0 in `tools/TOOL_MAP.md`) for the C2O engineering tools and
the worked examples of the open space book series. MIT licence (`tools/LICENSE`).

Python 3.10 or later (TOOL_MAP asks for 3.11; nothing here needs it). Runtime
dependencies: `numpy`, `pyyaml`, `matplotlib`; `sgp4` (MIT) is optional.

```
pip install -e tools/c2o_core            # add [sgp4] for TLE propagation
pytest tools/c2o_core/tests              # also runs without installing
c2o-core validate --report md            # validation appendix table
```

## Licence boundary

No module imports code from `sim/` (GPL-3.0). The EOSAT-1 configuration in
`sim/configs/eosat1/` is read as YAML data only. GPL programs (the simulator's
tools, CalculiX, Gmsh...) are run as separate processes through
`c2o_core.external.run_external`. A test checks that no `smo_*` module is ever imported.

## Modules

| Module | What it gives |
|---|---|
| `units` | `parse("513 km", "length")`, `to(x, "degC")`, `db`, `undb`, `g0`. SI floats inside; `g`/`grms` refused on input |
| `constants` | `MU_EARTH`, `R_EARTH_EQ`, `F_EARTH`, `J2`–`J4`, `OMEGA_EARTH`, `AU`, `R_SUN`, `SIGMA_SB`, `K_BOLTZMANN`, `C_LIGHT`, `H_PLANCK`, `SOLAR_CONSTANT_1AU`, `SSO_NODE_RATE`… each a float with `.unit` and `.source` |
| `eosat1` | read-only loader: `cfg = load()`, `cfg.get("subsystems/eps.yaml:battery.capacity_wh")` returns a `Value` (SI value, raw value, provenance = file, key path, git blob SHA); typed views `cfg.orbit`, `.mass_properties`, `.prop`, `.eps`, `.tcs_network`, `.geometry`, `.payload`, `.ttc`; `cfg.number(name)` from O1 `numbers.json`; `cfg.extension(key)` from overlay files tagged `[EXTENSION]`; `cfg.check_consistency()` |
| `orbit` | `period`, `mean_motion`, `ground_speed`, `sso_inclination`, `raan_rate` (J2), `mean_ground_track_radius`, `sun_vector_eci` (USNO low-precision formula), `beta_angle`, `beta_series`, `beta_series_for(cfg.orbit)`, `eclipse_fraction` (cylindrical / conical umbra / penumbra), `eclipse_duration`, `eclipse_fraction_numerical`, `albedo_view_factor_plate`, `earth_view_factor_tumbling`, `ltan_from_raan`, `propagate_sgp4` (optional) |
| `margins` | `mos(allowable, applied, fos)`, `margin_pct`, `margin_vs_allocation`, `ratio`, `MarginPolicy` (YAML, phase and maturity dependent) |
| `numbers` | `NumberRow(...)`, `inputs_sha(obj)`, `write_numbers_md(rows, path, append=)` |
| `bench` | `Benchmark.from_yaml`, `run`, `report(results, "md"/"json"/"yaml")` |
| `plotting` | `apply_style()` (white background, Montserrat from `design/docs/assets/fonts` else DejaVu Sans), `COLORS`, `figure_name`, `save(fig, name, out_dir, lang)` |
| `i18n` | `t(key, lang, **kw)` with English fallback, `status()`, `register(dir)`; catalogues in `src/c2o_core/i18n/{en,fr}.yaml` |
| `external` | `run_external(cmd_list, inputs={name: text}, timeout)` → `RunResult` (stdout, stderr, new files, program path and version); never uses a shell |
| `data` | `table(name)` with SHA-256 check against `data/MANIFEST.yaml`, `verify_all()`, `refresh(name)` for generated tables only |
| `casefile` | `load_case(path, schema, allowed, dims, eosat1)` resolving `{eosat1: aocs.mass_properties.mass_kg}`; `dump_result` |
| `cli` | `c2o-core eosat1 get/summary/check`, `orbit sso/eclipse/beta/beta-year`, `validate`, `data list/verify/refresh`, `i18n status`, `constants` |

## EOSAT-1 loader rules

* Never writes; a test compares modification times before and after a full load.
* Unknown files or keys raise `ConfigKeyError`.
* Units follow the key suffix (`_km`, `_deg`, `_wh`, `_w`, `_m2`, `_c`, `_bar`, `_mhz`…).
  Decibel keys (`*_db`, `*_dbw`, `*_dbi`) are returned as written.
* List elements can be addressed by index (`ground_stations[0]`) or by `name`/`id`
  (`ground_stations.Svalbard.lat_deg`).
* Extension overlays use `schema: c2o.eosat1_extensions/1` with `volume:` and a list of
  `{key, value, reason, unit?, source?}`. An extension cannot name a config file key, and two
  overlays giving one key different values is an error (the editor reconciles). See
  `examples/eosat1/eosat1_extensions.example.yaml`.
* The config root defaults to `sim/configs/eosat1` of the enclosing checkout, or `$C2O_EOSAT1`.

## Validation

`VALIDATION.md` lists each validation case, its source and result. Benchmark files are in
`benchmarks/`; `c2o-core validate` runs them.
