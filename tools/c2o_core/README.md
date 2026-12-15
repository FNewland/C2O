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
| `units` | `parse("513 km", "length")`, `to(x, "degC")`, `db`, `undb`, `g0`, `si_unit(dim)`. SI floats inside; `g`/`grms` refused on input. Since 0.2.0 also J/K, W/m/K, g/cm3, 1/K (ppm/K), K/min, rpm, T/mT/uT/nT, uN m, 1/s (dimension `rate`, not Hz), GPa, kN, N/m (N/mm, kN/mm), N m^2, mm^4 (m4, cm4), kg/m, kg/m^2, MiB/KiB/GiB; dimension aliases `expansion`, `temperature_coefficient`, `magnetic_flux_density`... (`DIM_ALIASES`). `parse("10 K", "temperature_difference")` works; `"10 degC"` is refused there (offset unit) |
| `constants` | `MU_EARTH`, `R_EARTH_EQ`, `F_EARTH`, `J2`–`J4`, `OMEGA_EARTH`, `AU`, `R_SUN`, `SIGMA_SB`, `K_BOLTZMANN`, `C_LIGHT`, `H_PLANCK`, `SOLAR_CONSTANT_1AU`, `SSO_NODE_RATE`… each a float with `.unit` and `.source` |
| `eosat1` | read-only loader: `cfg = load()`, `cfg.get("subsystems/eps.yaml:battery.capacity_wh")` returns a `Value` (SI value, raw value, provenance = file, key path, git blob SHA); typed views `cfg.orbit`, `.mass_properties`, `.prop`, `.eps`, `.tcs_network`, `.geometry`, `.payload`, `.ttc`; `cfg.number(name)` from O1 `numbers.json`; `cfg.extension(key)` from overlay files tagged `[EXTENSION]`; `cfg.check_consistency()` |
| `orbit` | `gmst(t or JD)` (IAU 1982), `rot3`, `eci_to_ecef`, `ecef_to_eci`, `decimal_year`, `magnetic_field_eci(r, t, model)`, `period`, `mean_motion`, `ground_speed`, `sso_inclination`, `raan_rate` (J2), `mean_ground_track_radius`, `sun_vector_eci` (USNO low-precision formula), `beta_angle`, `beta_series`, `beta_series_for(cfg.orbit)`, `eclipse_fraction` (cylindrical / conical umbra / penumbra), `eclipse_duration`, `eclipse_fraction_numerical`, `albedo_view_factor_plate`, `earth_view_factor_tumbling`, `ltan_from_raan`, `propagate_sgp4` (optional) |
| `geomag` | `igrf_coefficients(year, nmax)` from the shipped IGRF-14 table (`data/igrf14.yaml`, SHA-256 in the manifest), `igrf_field_ecef`, `igrf_field_rtp`, `igrf_dipole`, `igrf_dipole_b0`, `dipole_field`, `dipole_field_range`, `dipole_field_ecef`, `field_ecef(model="igrf"/"igrf_dipole"/"dipole")`. Valid 2020.0–2030.0 |
| `margins` | `mos(allowable, applied, fos)`, `margin_pct`, `margin_vs_allocation`, `ratio`, `MarginPolicy` (YAML, phase and maturity dependent) |
| `numbers` | `NumberRow(...)`, `inputs_sha(obj)`, `write_numbers_md(rows, path, append=)` |
| `bench` | `Benchmark.from_yaml`, `run`, `report(results, "md"/"json"/"yaml", kind_column=None)`. Optional benchmark key `kind` adds a column (only when some case sets it, so old tables are unchanged); list inputs parsed element by element with `input_dims`; `YamlNumberWarning` when YAML left a number such as `20.0e9` as a string (write `2.0e+10`) |
| `plotting` | `apply_style()` (white background, Montserrat from `design/docs/assets/fonts` else DejaVu Sans), `COLORS`, `figure_name`, `save(fig, name, out_dir, lang)` |
| `i18n` | `t(key, lang=None, /, **kw)` (key and lang positional-only, so a placeholder may be named `key`; an old-style `lang=` keyword is still taken as the language when the text has no `{lang}` placeholder) with English fallback, `status()`, `register(dir)`; catalogues in `src/c2o_core/i18n/{en,fr}.yaml` |
| `external` | `run_external(cmd_list, inputs={name: text}, timeout)` → `RunResult` (stdout, stderr, new files, program path and version); never uses a shell |
| `data` | `table(name)`, `load_yaml(name)` with SHA-256 check against `data/MANIFEST.yaml`, `verify_all()`, `refresh(name)` for generated tables only. For a tool's own folder: `verify_manifest(data_dir, name=None) -> {entry: ok}` and `Manifest(data_dir)` with `verify`, `verify_all`, `load_yaml(name, schema)`, `table`, `read_text`, `unlisted()`; entries under `tables:` or `files:` (mapping or list), found by name or file name |
| `casefile` | `load_case(path, schema, allowed, dims, eosat1, mission)` resolving `{eosat1: aocs.mass_properties.mass_kg}` (unchanged), its general spelling `{config: ...}` (root from `$C2O_EOSAT1`, then `$C2O_CONFIG`), and `{part: "eps#mechanical.mass"}`, `{profile: "electrical.rails.VBAT.max"}`, `{mission: "orbit.altitude_km"}` through `parts`; `read_case(...)` → `Case` keeping `.raw`, `.refs` (key path → loader `Value` with provenance) and `.q("article.mass", "mass")`; `quantity(value, raw, dim, key)` (resolved reference taken as SI, string parsed, list summed, bare number refused unless dimensionless); `QuantityReader` (`sub`, `items`, `unknown`); `is_ref`, `has_ref`; `dump_result` |
| `result` | shared `Check`, `CaseResult` (`check`, `table`, `note`, `number`, `passed`, `exit_code`, `as_dict`, `dump`) and `render_md(res, lang, table_prefix, header_prefix)` with en/fr catalogue keys `result.*`; for tools to adopt later (no existing tool changed) |
| `cli` | `c2o-core eosat1 get/summary/check`, `orbit sso/eclipse/beta/beta-year`, `validate`, `data list/verify/refresh`, `i18n status`, `constants` |

## The GenCube bridge (`parts`)

`c2o_core.parts` reads GenCube part records, backbone profiles and mission files through
`gencube.core`, which is optional. When GenCube is not installed every function raises
`PartsUnavailable` with the install line, a case that uses `{part: ...}`, `{profile: ...}` or
`{mission: ...}` stops with the same message, and every other case runs as before.

| Call | Gives |
|---|---|
| `load_catalogue(root=None, private=None)` | the GenCube catalogue; root from `$GENCUBE_CATALOGUE`, private store from `$GENCUBE_PRIVATE`; nothing is copied into C2O |
| `load_mission(path)` | `MissionView`: `.project`, `.profile`, `.parts[designator]`, `.stack(name)`, `.harness`, `.stack_check(name)`, `.completeness(groups)` |
| `PartView.get(path)` | a `PartValue`: SI value through `units`, raw value and unit, `Provenance(file, key, blob_sha)` of the record file, tag `[CATALOGUE <confidence>]` or `[PRIVATE <confidence>]`; also `.mass`, `.size`, `.supply(name)`, `.supply_range()`, `.loads`, `.ports`, `.connector(key)`, `.pins(key)`, `.buses`, `.thermal_class`, `.grounding_class`, `.export_status`, `.completeness(groups)` |
| `resolve(ref, mission)` | the value of a case-file reference; the mission defaults to the file named by `$C2O_MISSION` |

Confidence maps to the status letters of the tools: confirmed gives V, every other known value gives
C and `[TO CONFIRM]`. A value the record does not hold raises `PartValueMissing`, which names what to
upload, so a check that rests on it stays open. A private-tier value is used in a calculation and is
not printed: `describe(value)` gives the field, tier and confidence without the value.

`seed` and `mission` accept the source kinds `catalogue` and `mission` for a seed taken from a
catalogue record or a GenCube mission file. A second, buildable example built with GenCube is planned.

## EOSAT-1 loader rules

* Never writes; a test compares modification times before and after a full load.
* Unknown files or keys raise `ConfigKeyError`.
* Units follow the key suffix (`_km`, `_deg`, `_wh`, `_w`, `_m2`, `_c`, `_bar`, `_mhz`…).
  Decibel keys (`*_db`, `*_dbw`, `*_dbi`) are returned as written.
* Suffix fixes in 0.2.0 (values that changed are listed; nothing else did, checked over all
  5729 numeric keys of the configs): `_per_c` / `_per_k` are 1/K (`temp_coeff_per_c` was
  read as a temperature, −0.002 → 273.148 K); `_j_per_c` is J/K (`zones.fpa`, was 373.15 K);
  `_j_per_k` now converts (raised `UnitError` before); `_per_s` is 1/s (value unchanged, unit
  was "s"); `_rpm` → rad/s, `_arcsec` → rad, `_dps` → rad/s, `_dps_per_k` → rad/s/K (were
  returned unconverted or as K); `_nm` / `_nms` are N m / N m s (torque, not nanometres;
  value unchanged); `_w_m2` is W/m2 and `_w_per_k` W/K (value unchanged, were labelled m2 / K).
  A key whose only matching suffix is the denominator of `<x>_per_<y>` is returned as
  written (`thermal_runaway_rate_deg_per_min` was 120 s, is now 2.0 with no unit).
* `_mb` is still decimal (1 MB = 8e6 bit) in `get()`. The simulator, D2 and O1 treat image
  and storage sizes as MiB: use `cfg.get_data_volume(ref)` (binary, default) or
  `get_data_volume(ref, binary=False)`; `raw_unit` says which convention was applied.
* `cfg.file_sha("orbit.yaml")` (git blob SHA), `cfg.provenance(ref)`;
  `cfg.orbit.earth_radius_m` (orbit.yaml `earth_radius_km`, 6371 km) and
  `cfg.orbit.period_s` (86400 / TLE mean motion); `cfg.eps.battery` (`BatterySpec`:
  capacity, nominal / 0 % / 100 % voltages, internal resistance, charge and discharge
  efficiency, CV-taper SoC as a fraction); `cfg.tcs_network.heater_specs` (`HeaterSpec`: node,
  power, ON/OFF in K) and `.surface_specs` (`ThermalSurface` with `coatings`, area-weighted
  `alpha` / `epsilon`, normal, array face, wing side). Existing fields are unchanged.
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
