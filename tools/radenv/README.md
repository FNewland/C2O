# c2o_radenv

Tool T10 of `tools/TOOL_MAP.md`: radiation environment and effects for volume D3 (*The Space
Environment and Its Effects*), also used by S3 (cell degradation), S6 (part selection, SEE), D4
(radiation hardness assurance) and P1 (detector damage). MIT licence (`tools/LICENSE`).

Python 3.11 or later. Runtime dependencies: `c2o-core` (`tools/c2o_core`), `numpy`, `scipy`,
`pyyaml`, `matplotlib` (figures only). Optional extra `irbem` (SpacePy with its IRBEM library,
LGPL-3.0-or-later, loaded at call time only) for other orbits and for SHIELDOSE-2.

```
pip install -e tools/c2o_core -e tools/radenv          # add [irbem] for AE-8/AP-8 on any orbit
pytest tools/radenv/tests                              # also runs without installing
c2o-radenv validate --report md --write tools/radenv/VALIDATION.md
```

Without installing, a volume's `analysis/` script can put `tools/radenv/src` on `sys.path`; the
package then finds `tools/c2o_core/src` by itself.

## What it does

| Area | Functions | Method |
|---|---|---|
| Range and LET | `stopping.table(prog, mat)`, `.range`, `.energy`, `.residual`, `.threshold`, `let_si`, `let_to_charge_pc_per_um`, `fluence_to_dose_rad`, `bethe_proton` | NIST PSTAR/ESTAR/ASTAR tables (Al, Si, W, Ta, Pyrex, SiO2, PE, GaAs), log-log interpolation, straight-ahead CSDA |
| Trapped spectra | `Spectrum`, `eosat1_trapped(model)`, `.fluence(years)`, `.differential()`, `Spectrum.from_csv` | AP-8 MIN/MAX, AE-8 MIN/MAX orbit averages for the EOSAT-1 TLE, computed once with IRBEM and shipped; other orbits through `irbem.orbit_average` or a SPENVIS/OMERE/IRENE export |
| Solar protons | `esp_fluence`, `active_years`, `stormer_cutoff_gv`, `transmission`, `solar_fluence` | ESP model (ECSS-E-ST-10-04C Rev.1 Annex B.6, Tables B-8/B-9), eq. B-1, Stormer 16/L^2 GV (B-14) and storm reduction (B-15) on the shipped L samples of the track |
| Dose-depth | `environment`, `dose_depth(env, depths, method)`, `tid_check`, `rdm` | `csda`: the D3 Chapter 6 method (solid sphere, semi-infinite slab); `shieldose2`: SHIELDOSE-2 v2.10 through IRBEM, or the shipped EOSAT-1 table when IRBEM is absent |
| Sector dose | `sector.BoxModel`, `analyse`, `enclosure`, `six_face_fractions` | box model of the bus walls and internal units, Fibonacci rays, SLANT method (ECSS-E-ST-10-12C 6.2.3a.5(b)), at least 1800 rays |
| SEE | `see.Weibull`, `weibull_fit`, `LetSpectrum`, `heavy_ion_rate`, `proton_rate`, `sample_rays`, EDAC `uncorrectable_per_year`, `scrub_period_for` | thin-RPP effective-LET integral (ECSS-E-HB-10-12A eq. 16), proton cross section behind the sector rays (ECSS-E-ST-10-12C 9.5.3), Poisson pairs for EDAC |
| Displacement damage | `ddd.niel`, `slab_ddd`, `cell_ddd`, `CellDegradation`, `sphere_tnid`, `ddef` | ECSS-E-HB-10-12A NIEL tables, coverglass and substrate slabs, equivalent 1 MeV electron fluence (the hand-off to T7 `powerbal`), data-sheet remaining factor |
| Cases and CLI | `cases.run_case`, `c2o-radenv` | YAML in, Markdown/JSON/YAML out, `NUMBERS.md` rows, exit status 1 when a check fails |

### Units

TOOL_MAP principle 5 asks for SI inside. Every radiation data source this tool uses (NIST, AE-8/AP-8,
ESP, NIEL, SHIELDOSE-2) and both ECSS radiation standards work in MeV, g/cm2, cm^-2 and rad(Si),
so the tool keeps those working units, in keys that carry the unit in their name (`_mev`,
`_g_cm2`, `_cm2`, `_rad`), the way `testlevels` keeps g. Conversion happens at the case-file
boundary in `runits`: `"50 MeV"`, `"300 keV"`, `"0.675 g/cm2"`, `"6.75 kg/m2"`, `"2.5 mm Al"`
(x 2.70 g/cm3, EOSAT1_EXTENSIONS X-1), `"100 um Pyrex"`, `"3 yr"`, `"20 krad"`, `"29 Gy"`. A bare
number for a duration, energy or dose is refused. `runits.to_si_dose` gives Gy where needed.

### Validation status of each method (TOOL_MAP principle 6)

Every result lists the methods it used with their status. Rows from an *engineering estimate*
carry `kind: estimated` in `NUMBERS.md` and may not close a verification item.

| Method | Status | Basis |
|---|---|---|
| Range-energy, LET-to-charge | validated | NIST PSTAR/ESTAR published values; ECSS-E-HB-10-12A 22.5 MeV/pC |
| ESP solar protons | validated | ECSS-E-ST-10-04C Rev.1 Table I-4 (8 values, re-read 2026-12-04) |
| Geomagnetic cutoff | validated | ECSS eq. B-14, SPENVIS rigidity formula |
| Dose-depth, proton terms (CSDA) | validated | SHIELDOSE-2 run on the same spectra, within 10 % |
| Dose-depth, total (CSDA) | engineering estimate | electron term conservative: 1.35 x SHIELDOSE-2 at 2.5 mm Al |
| Dose-depth, SHIELDOSE-2 | reference code | open program; NISTIR 5477 prints no numerical case |
| Trapped spectra | engineering estimate | AP-8/AE-8 model output; SPENVIS comparison (D3 R2) still open |
| Sector dose | engineering estimate | limiting cases only |
| SEE rates | engineering estimate | closed form and Monte Carlo only; CREME96/OMERE case (D3 R13) open |
| DDD and cell factor | engineering estimate | NIEL tables reproduced; OMERE case (D3 R15) open |

## Command line

```
c2o-radenv spectra --input examples/eosat1/eosat1_spectra.yaml
c2o-radenv dose    --input examples/eosat1/eosat1_dose_sphere.yaml [--plot --out DIR]
c2o-radenv dose    --input examples/eosat1/eosat1_dose_compare.yaml      # CSDA and SHIELDOSE-2
c2o-radenv sector  --input examples/eosat1/eosat1_sector_obc.yaml
c2o-radenv see     --input examples/eosat1/eosat1_see_sdram.yaml
c2o-radenv ddd     --input examples/eosat1/eosat1_ddd_cell.yaml
c2o-radenv run     --input <any case>                 # dispatch on the schema line
c2o-radenv range   --particle p --material Al --energy "50 MeV" --thickness "2.5 mm Al"
c2o-radenv esp     --energy "10 MeV" --years "2 yr" --cl 0.95
c2o-radenv validate [--report md|json|yaml] [--write VALIDATION.md]
c2o-radenv data list|verify|refresh NAME              # refresh: developer command, IRBEM tables need [irbem]
```

Common options: `--format md|json|yaml`, `--lang en|fr`, `--eosat1 PATH`, `--out DIR` (writes
`<kind>_result.<fmt>` and appends rows to `DIR/NUMBERS.md`), `--plot` (dose-depth or spectra figure
in the series style). Exit status 1 when a check fails: a part rating below the required
radiation design margin, a sector result not converged in ray count, the ESP model not reproducing
Table I-4, a reference rate outside a stated band, or (for `validate`) any benchmark or any D3
reference number.

### Case files

| Schema | Keys |
|---|---|
| `c2o.radenv.spectra/1` | `environment {t0_year, proton_model, electron_model, storm, cycle}`, `cases [{years, confidence}]`, `models`, `report_energies_p/_e/_solar`, `checks {table_i4_tol_pct}` |
| `c2o.radenv.dose/1` | `environment {..., trapped_p_file, trapped_e_file, lshell_file}`, `cases`, `depths`, `method csda/shieldose2/both`, `report_depth`, `tid {rating, rdm_required}` |
| `c2o.radenv.sector/1` | `environment`, `cases`, `bus_size`, `panels {px..mz: mass kg}` or `face_areal_density`, `boxes [{name, mass_kg, x, y, z}]`, `point`, `n_rays`, `threshold`, `enclosure {extra or to_threshold, size_m}`, `tid` |
| `c2o.radenv.see/1` | `device {bits, devices, heavy_ion, proton, sel}` (Weibull `sigma_sat_cm2, L0 or E0_MeV, W, s`), `protons {model, shield or sector_case, n_rays}`, `seed`, `let_spectra [{file, column, assign}]`, `durations`, `compare {upsets_per_day, label, ratio_band}`, `edac {words, scrub_periods, target_per_year}` |
| `c2o.radenv.ddd/1` | `environment`, `cases`, `cell {material, coverglass, rear, datasheet {fluence_cm2, vmp, imp}}`, `compare {annual_degradation}`, `detector {material, depths, reference_energies}` |

EOSAT-1 values are pulled by reference (`{eosat1: geometry.yaml:bus.size_m}`,
`{eosat1: subsystems/tcs.yaml:network.nodes.panel_px.mass_kg}`,
`{eosat1: subsystems/eps.yaml:array_losses.design_life_years}`).

## EOSAT-1 and books/D3

`examples/eosat1/` holds six cases that reproduce the D3 radiation numbers of Chapters 3, 4, 6, 7
and 8 through the tool's own API. `d3_reference_numbers.yaml` lists 62 of them (book value, path
into the result, tolerance); `tests/test_radenv_eosat1.py` and `c2o-radenv validate` check every
one. Further tests compare the tool with the D3 output files at tighter tolerances and import the
D3 Chapter 5 range-energy functions read-only (no bytecode written) to show the two agree.

```python
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "radenv" / "src"))
from c2o_radenv import environment, dose_depth
from c2o_radenv.cases import run_case
dd = dose_depth(environment(years=3.0, confidence=0.95))       # D3 Ch. 6 solid sphere
dd.at_mm(2.5)["total"]                                         # 6821 rad(Si)
obc = run_case(".../tools/radenv/examples/eosat1/eosat1_sector_obc.yaml").get("3yr_0.95/sector_dose_rad")  # 2907
```

Disagreements with the book, found by the second routes (VALIDATION.md section 5; the book is not
edited by the tool):

1. **D3 total dose is 1.35 x SHIELDOSE-2 at 2.5 mm Al** (6821 vs 5061 rad, 3 yr). The proton terms
   agree within 10 %; the CSDA electron term is 1.3 to 1.6 x SHIELDOSE-2 between 1 and 5 mm. D3
   Appendix C case R7 (25 %) is therefore not met; the book's figure is conservative, as its
   Chapter 6 says. SHIELDOSE-2 is the better central estimate.
2. **D3's bremsstrahlung "upper bound" is about 10 x below SHIELDOSE-2** (2.2 vs 23.6 rad at
   2.5 mm). The total changes by less than 0.5 %, but the label is wrong.
3. **D3's "finite slab"** (2 x semi-infinite) is a two-sided slab, not SHIELDOSE-2's finite-slab
   geometry; the tool calls it `slab_two_sided`.
4. Minor: the shipped L table regenerated with IRBEM differs from the D3 run in one sample of
   10 080 near an open field line; transmission differs by 1e-4 and the solar dose term by 0.1 %.
   The D3 normal-incidence DDD check (8-4, 2.77e7 MeV/g) depends on trapezoid edge handling
   (2.82e7 with the threshold interval included).

## Licence boundary

No module imports `sim/` code (a test checks for `smo_*` imports). IRBEM (LGPL) is never copied and
never imported at package import: `irbem.py` opens SpacePy's shared library with `ctypes` when one
of its functions is called. The shipped EOSAT-1 AE-8/AP-8, L and SHIELDOSE-2 tables are numbers
produced once with IRBEM (`data/MANIFEST.yaml` records generator, source and SHA-256). NIST tables
are converted from the program output cached by D3. The GCR LET spectrum in
`examples/eosat1/eosat1_gcr_let_obc.csv` comes from the D3 Chapter 7 output (CC BY 4.0) and is
user input to the SEE case, not a tool computation.

## Not yet built

* GCR and SEP heavy-ion transport (BON2020 LIS, force field, CREME96 worst-week ions, LET
  spectra behind a shield). The SEE case takes a LET spectrum file instead. D3 normalises the
  BON2020 LIS by a factor 2.24 read from a figure (CHANGES_ch07); that should be resolved before
  the tool computes it.
* SEP worst-week proton and ion upset rates and the SEL probability that includes them (D3 7-14,
  7-15, 7-18 total); the tool gives the quiet-time SEL rate and probability only.
* IRENE AE9/AP9 import as a dedicated reader (generic CSV import works today), JPL-type Monte Carlo
  solar model (D3 Ch. 4), Earth-shadow factor in the transmission (D3 Ch. 4 uses one, Ch. 6 does not).
* Integral-chord RPP rates for thick sensitive volumes, Bendel proton fits.
* Electron transmission beyond CSDA in the pure-Python route (use `method: shieldose2`).
* Internal-charging current behind a shield (D3 Ch. 9) and T17/T7 hand-off files.
* Published-case benchmarks still missing: SPENVIS trapped fluxes (D3 R2), CREME96 or OMERE SEE
  rate (R13), OMERE solar-cell factor (R15).

## For c2o_core

* `c2o_core.units` lacks radiation units (MeV, keV, GeV, g/cm2, kg/m2 as areal density, rad,
  krad, Gy, MeV cm2/mg); `runits` implements them locally. Suggested API: dimensions `energy_particle`,
  `areal_density`, `absorbed_dose`, `let`.
* `c2o_core.data.table(name)` reads only the core manifest; a `table(name, manifest=Path)` (or
  `register(data_dir)`) would let tools reuse it. `c2o_radenv.data` repeats the loader.
* YAML 1.1 reads `8.877e10` (no exponent sign) as a string; a `casefile` note or a loader that
  accepts it would save tool authors a trap.
