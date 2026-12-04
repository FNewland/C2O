# c2o_mmod

Tool T12 of `tools/TOOL_MAP.md`: meteoroid and orbital-debris (MMOD) flux, expected impacts,
probability of no penetration per surface and single-wall ballistic limits. Owner volume D3
(*The Space Environment and Its Effects*, Ch. 15); also used by L2 (collision probability
against the ISED limits) and S1 (shielding). MIT licence (`tools/LICENSE`).

Python 3.11 or later. Runtime dependencies: `c2o-core` (`tools/c2o_core`), `numpy`, `scipy`,
`pyyaml`, `matplotlib` (figures only). `sgp4` is optional (the `altitude` command and
`altitude_from_tle`).

```
pip install -e tools/c2o_core -e "tools/mmod[sgp4]"     # add --break-system-packages if needed
pytest tools/mmod/tests                                 # also runs without installing
c2o-mmod validate --report md --write                   # regenerates VALIDATION.md
```

Without installing, a volume's `analysis/` script can put `tools/mmod/src` on `sys.path`; the
package then finds `tools/c2o_core/src` by itself.

## What it does

| Area | Functions | Method and source |
|---|---|---|
| Meteoroids | `grun_flux`, `grun_flux_diameter`, `mass_from_diameter`, `focusing_factor`, `shielding_mean`, `unblocked_fraction`, `ecss_table_factors` | Grün flux at 1 AU (ECSS-E-ST-10-04C cl. 10.2.4.1); SPENVIS focusing G = 1 + (R+100)/(R+h) and shielding (1 + cos η)/2 (ECSS C-13/C-14); per-face unblocked fraction in closed form (plate-to-sphere view factor) or on D3's grid; ECSS Table J-6 G_bar, sf and K as an option |
| Debris | `nasa90_flux`, `nasa90_stream_normal`, `FluxTable`, `DirectionalTable`, `particle_in_box_flux` | NASA-90 (NASA TM-4527 eq. 7-7, SPENVIS-METDEB 2.2.1), flagged **[SCREENING]** everywhere; tabulated model output with log-log interpolation; particle-in-a-box order-of-magnitude check |
| Model output import | `read_ordem_sizeflux`, `read_ordem_bfly`, `read_table` | ORDEM 3.1 `SIZEFLUX_SC.OUT` and `BFLY_SC.OUT` (layout from the ORDEM 3.1 Software User Guide, Figs. 3-1 and 3-3); any other model as a plain table with named columns and units |
| Damage | `Wall`, `penetration_depth`, `critical_diameter`, `thickness_for` | Cour-Palais single-wall equation, perforation / detached spall / incipient spall (NASA JSC-64399 eqs. 4-1 to 4-6); flags speeds above the 8 km/s validated range |
| Risk | `Environment`, `Surface`, `Wings`, `body_risk`, `thickness_for_pnp`, `wing_impacts`, `effective_debris_area`, `p_impact_debris` | Face-by-face sum over arrival directions with the normal velocity component (D3 §15.6.2); Poisson N = F A T, P = e^-N; Brent's method for the thickness at a target P_NP |
| EOSAT-1 | `geometry.eosat1_surfaces`, `altitude.mean_geodetic_altitude` | faces and wings from `geometry.yaml` via `c2o_core.eosat1` (NOMINAL attitude: +X ram, +Y orbit normal, −Z nadir); mean WGS-84 geodetic altitude of the SGP4 track |
| Cases and CLI | `cases.run_case`, `c2o-mmod` | YAML in, Markdown/JSON/YAML out, `NUMBERS.md` rows, exit status 1 when a check fails |

### Conventions

* **SI inside.** Diameters and thicknesses in m, densities in kg/m³, speeds in m/s, fluxes in
  impacts per m² per second (multiply by `YEAR_S`, the Julian year, for per year: it is also the
  3.15576e7 of the Grün formula). Case files carry units as strings (`"1.5 mm"`, `"10 km/s"`,
  `"2.8 g/cm3"`, `"2 yr"`); a bare number for a dimensional key is refused. `g/cm3` is parsed
  locally because `c2o_core.units` has no such unit.
* **Two flux conventions.** *Tumbling-plate* flux (NASA-90, Grün, ECSS Annex J "randomly oriented
  plate") and *stream-normal* (cross-sectional) flux = 4 × tumbling. ORDEM's `SIZEFLUX_SC.OUT`
  "cross-sectional area flux" is stream-normal. A one-sided face whose normal makes angle α with
  the stream collects F_n A cos α.
* **Directions.** Debris arrives in the local horizontal plane, azimuth uniform within ±90° of the
  velocity vector (D3's assumption; `azimuth_half_width` changes it), or with the azimuth
  distribution of an ORDEM `BFLY_SC.OUT` file (azimuth positive to starboard; +Y, the orbit
  normal, is port). Meteoroids are isotropic over the sky not blocked by Earth.
* **Meteoroid angles.** `angle: joint` (default) integrates the critical diameter and the Earth
  blocking together over the face's hemisphere; `angle: separable` multiplies the hemisphere
  average by the face's unblocked fraction, as `books/D3 analysis/ch15_mmod.py` does
  (VALIDATION.md §4, finding 1).
* **Screening flag.** Every result that rests on NASA-90 carries the note
  `[SCREENING] NASA-90 engineering estimate` and its `NUMBERS.md` rows are of kind `estimated`.
  A project closes MMOD requirements with ORDEM 3.x or MASTER-8 output read through the importers.

## Command line

```
c2o-mmod risk    --input examples/eosat1/eosat1_risk_d3.yaml [--out DIR] [--plot]
c2o-mmod flux    --input examples/eosat1/eosat1_flux_d3.yaml
c2o-mmod ble     --input examples/eosat1/eosat1_ble_d3.yaml
c2o-mmod run     --input <any case>                  # dispatch on the schema line
c2o-mmod dcrit   --thickness "1.5 mm" --speed "10 km/s" --density "2.8 g/cm3" [--angle "30 deg"]
c2o-mmod nasa90  --d "1 cm" --altitude "505.8 km" --inclination "97.39 deg" --year 2027 --sfu 139.3
c2o-mmod grun    --d "1 mm" [--altitude "505.8 km"]  |  --mass "1e-6 gram"
c2o-mmod import  --file SIZEFLUX_SC.OUT --kind ordem_sizeflux|ordem_bfly|table
c2o-mmod altitude                                    # 495.9 / 505.8 / 523.0 km for EOSAT-1
c2o-mmod data                                        # SHA-256 check of the shipped model tables
c2o-mmod validate [--report md|json|yaml] [--write [PATH]]
```

Common options: `--format md|json|yaml`, `--lang en|fr`, `--eosat1 PATH`, `--out DIR` (writes
`<kind>_result.<fmt>` and appends rows to `DIR/NUMBERS.md`), `--plot` (cumulative flux or P_NP
against thickness, series style from `c2o_core.plotting`). Exit status 1 when a check fails. The
example `eosat1_ised_d6.yaml` exits 1 on purpose: P(debris ≥ 1 mm in 2 yr) = 0.0151 is above
ISED's 0.01 if "small debris" is read down to 1 mm (D3 finding D3-DR-14).

### Case files

| Schema | Keys |
|---|---|
| `c2o.mmod.flux/1` | `orbit {altitude or altitude_from_tle, inclination, year, solar_flux_sfu}`, `sizes`, `debris`, `meteoroids`, `geometry`, `particle_in_box {objects, shell, speed, min_size, source}` |
| `c2o.mmod.ble/1` | `wall {material, thickness, density, bhn, sound_speed}`, `projectiles [{name, density, speed, angle}]`, `modes` |
| `c2o.mmod.risk/1` | `orbit`, `exposure`, `geometry` (`eosat1` or `{faces [{name, area, normal}], wings {area, axis}}`), `wall`, `debris {model nasa90/ordem_sizeflux/ordem_bfly/table, file, speed, density, azimuth_half_width, table {...}}`, `meteoroids {speed, density, mass_density, focusing spenvis/ecss_table, k_motion, angle joint/separable, shielding closed/grid}`, `outputs {pnp_target, wing_thresholds, impact_thresholds}`, `checks {pnp_min {value, thickness}, p_impact_max {value, min_size, source}}`, `damage` |

Every coefficient is in `src/c2o_mmod/data/*.yaml` with its source; `data/MANIFEST.yaml` holds the
SHA-256 of each file and the loader refuses an edited table. ORDEM, MASTER and MEM are never
redistributed (usage agreements): the tool reads the user's own output files.

## EOSAT-1 numbers reproduced (books/D3 Ch. 15)

`examples/eosat1/eosat1_risk_d3.yaml`, `eosat1_flux_d3.yaml` and `eosat1_ble_d3.yaml` reproduce,
through the tool's API, every number in `analysis/ch15_mmod.out.json` and the Ch. 15 problem
values in `ch15_problems.out.json` to 5e-6 relative (`tests/test_mmod_book.py`): G = 1.941,
ξ = 0.669, η = 70.2°; per-face fractions; NASA-90 and Grün fluxes at 0.01-10 cm; Table 15.1
critical diameters; Table 15.2 (P_NP 0.332 / 0.831 / 0.938 / 0.965 / 0.970 / 0.983 / 0.989 /
0.995 for 0.5 to 4 mm); 3.11 mm for P_NP 0.99; wing impacts 9.84 (> 0.1 mm) and 0.0112 (> 1 mm);
A_eff 0.192 m²; P(≥ 1 mm / 1 cm / 10 cm) = 0.0151 / 6.6e-5 / 7.3e-6; particle-in-a-box ratio 1.74.
Where the tool and the book differ, VALIDATION.md §4 says which is right.

## How D3, L2 and S1 call it

```python
import sys, math; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "mmod" / "src"))
from c2o_mmod import Environment, Wall, body_risk, thickness_for_pnp, YEAR_S
from c2o_mmod.geometry import eosat1_surfaces
from c2o_mmod.cases import run_case

faces, wings, _ = eosat1_surfaces()
env = Environment(alt_m=505.8e3, i_rad=math.radians(97.39), year=2027, s_sfu=139.3)
r = body_risk(faces, Wall.of("al6061-t6", 1.5e-3), env, 2 * YEAR_S)      # r.pnp, r.faces
res = run_case(".../tools/mmod/examples/eosat1/eosat1_risk_d3.yaml")
```

* **D3** Ch. 15 and Appendix C.5: replace the functions of `ch15_mmod.py` with these calls and
  put `c2o-mmod validate --report md` in Table C.5. Benchmarks M4 and M5 (ORDEM and MASTER sample
  cases) stay open until someone with the usage agreements runs them and commits the output.
* **L2**: `p_impact_debris` and the `p_impact_max` check give the ISED small-debris probability;
  feed ORDEM output through `debris: {model: ordem_sizeflux}` for a filing.
* **S1**: `critical_diameter`, `thickness_for` and `body_risk` per face for shield sizing; the
  `damage` key selects detached or incipient spall for internal units that must not see spall.

## Licence boundary

No module imports `sim/` code (a test checks for `smo_*` imports). EOSAT-1 configuration values are
read through `c2o_core.eosat1` as data. The tests import `books/D3 .../ch15_mmod.py` read-only (with
bytecode writing off) only to show the book's functions and the tool agree. The ORDEM fixtures in
`tests/data` are the rows printed in the public ORDEM 3.1 user guide (US Government work).

## Not yet built

* NASA MEM 3 output import (directional meteoroid flux with speed distribution) and meteoroid
  streams (ECSS C.1.4).
* ECSS velocity-distribution route for G_bar (Table C-1 re-binning, C.1.2): the tool reads
  Table J-6 instead; an attempt to recompute J-6 from Table C-1 did not reproduce it and is not
  shipped.
* A MASTER-8 specific reader (no output layout could be checked); use `debris: {model: table}`.
* ORDEM elevation-resolved directions (`DIRFLUX_SC.OUT`, `IGLOOFLUX_SC.OUT`) and density classes;
  attitude histories (wings sampled over the drive angle instead of the (2/π)² average).
* Multi-wall (Whipple, stuffed Whipple) ballistic limit equations from JSC-64399 §4.2.
* NASA-90 speed distribution (TM-4527 eq. 7-9): the debris speed is one input value.
