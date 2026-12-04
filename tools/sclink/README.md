# c2o_sclink

Tool T14 of `tools/TOOL_MAP.md`: the spacecraft-side link budget and antennas. Owned by volume
S8 (*Spacecraft Communications*); also used by P2 (*RF Payloads*) and O2 (*Signals from Orbit*,
shared with satlink-rx). MIT licence (`tools/LICENSE`).

Python 3.11 or later. Runtime dependencies: `c2o-core` (`tools/c2o_core`), `numpy`, `scipy`,
`pyyaml`, `sgp4` (contacts), `matplotlib` (figures only). Optional: `spacecdf-common` for the
ITU-R P.676 / P.618 atmosphere (`pip install c2o-sclink[itu]`); in a C2O checkout the tool finds
SpaceCDF's MIT module under `design/` by itself.

```
pip install -e tools/c2o_core -e tools/sclink        # add --break-system-packages if needed
pytest tools/sclink/tests                            # also runs without installing
c2o-sclink validate --report md                      # validation appendix table
```

Without installing, a volume's `analysis/` script can put `tools/sclink/src` on `sys.path`; the
package then finds `tools/c2o_core/src` by itself.

## What it does

| Area | Functions | Method |
|---|---|---|
| Geometry | `slant_range`, `nadir_angle`, `earth_central_angle`, `elevation_from_nadir`, `max_range_rate`, `overhead_pass_duration` | spherical Earth; law-of-cosines second route |
| Budget | `Link`, `Receiver`, `Tier`, `Atmosphere`, `GtDerate`, `evaluate`, `margin_db`, `minimum_over_elevation`, `max_rate_bps`, `ladder_table` | C/N0 = EIRP - L_fs - L_atm - L_pol - L_point - L_impl + G/T - k; Eb/N0 = C/N0 - 10 log R_b; margin against (required Eb/N0 - coding gain); C/N0 route returned as the check |
| Path and atmosphere | `fspl_db`, `fspl_db_p525`, `Atmosphere("cosec" / "constant" / "itu")` | ITU-R P.525-4; the ttc.yaml law (zenith value, sin 30 deg / sin e below 30 deg); ITU-R P.676 + P.618 imported from SpaceCDF |
| Modulation and coding | `ber_bpsk`, `required_ebn0_db`, `coding_gain_db`, `channel_symbol_rate`, `occupied_bandwidth_hz` | 1/2 erfc; CCSDS 130.1-G-3 gains (data file); RS, frame, ASM and convolutional expansion; (1 + alpha) R_s |
| Receiver noise | `nf_to_temp`, `friis`, `tsys` (receiver input or antenna port), `gt_dbk`, `sensitivity_dbm`, `antenna_temperature` | T0 = 290 K; pattern integrated over an Earth disc and a cold sky |
| Antennas | `dipole`, `short_dipole`, `hemisphere`, `cosq`, `patch_design`, `patch_two_slot_pattern`, `directivity`, `hpbw_numeric` | thin-wire dipole (Cin closed form), cos^q (S8 E2), Hammerstad/Balanis patch, two-slot cavity pattern; numerical directivity |
| Antenna terms of the budget | `pointing_loss_db`, `polarisation_loss_db` (+ Jones route), `mismatch_loss_db`, `effective_aperture_m2`, `dish_gain_dbi` | 12 (theta/theta_3dB)^2; axial-ratio formula |
| Antennas on the body | `BodyAntenna`, `combined_gain_dbi` (switch / splitter), `splitter_envelope_dbi`, `sphere_statistics`, `nadir_direction` | attitude-dependent gain toward the station; gain exceedance over the sphere |
| Statistics | `Tolerance`, `analyse` | JPL 82-76 design-control-table method: worst case, RSS, mean - n sigma, Monte Carlo with a recorded seed |
| Contacts and volume | `contacts.propagate_ecef`, `look_angles`, `find_passes`, `data_volume` | SGP4 via `c2o_core.orbit.propagate_sgp4`, GMST rotation, WGS-84 stations; highest rung that keeps the margin policy and its ground-policy elevation |
| EOSAT-1 | `eosat1io.downlink`, `uplink`, `beacon`, `tiers`, `station_gt`, `stations`, `antennas` | `sim/configs/eosat1` read through `c2o_core.eosat1` with provenance (file, key, blob SHA) |

Every method carries a status (`c2o-sclink methods`): "benchmarked" when a benchmark in
`benchmarks/` covers it and passes, otherwise "engineering estimate", which every output that uses
it prints and which turns its NUMBERS rows into kind `estimated`. Today only `atm_itu` is an
engineering estimate.

### Conventions

* **Units.** SI floats inside. Case files give quantities as strings with units (`"2200 MHz"`,
  `"2 W"`, `"513 km"`, `"5 deg"`, `"800 K"`, `"16 kbps"`) or `{eosat1: <file.yaml:key>}`; decibel
  values are bare numbers in keys ending `_db`, `_dbi`, `_dbw`, `_dbk`. A bare number for a
  quantity is refused.
* **EIRP** is the RF power at the antenna port plus the antenna gain, as ttc.yaml writes it
  (`eirp_dbw` + `sc_gain_dbi`, scaled by 10 log(P / `pa_ref_power_w`)). The implementation loss is
  in the loss column, never in the requirement.
* **k** is the exact SI value, -228.5991 dBW/(K Hz). S8, the simulator and SpaceCDF use -228.6:
  every C/N0 here is 0.0009 dB lower (VALIDATION.md section 4).
* **Earth radius** is the case's or orbit.yaml's spherical 6371 km. The simulator's ladder uses
  6378.137 km; `c2o-sclink crosscheck` compares at that radius.

## Command line

```
c2o-sclink budget  --input examples/eosat1/eosat1_downlink_ladder.yaml [--out DIR] [--plot]
c2o-sclink antenna --input examples/eosat1/eosat1_antennas.yaml
c2o-sclink volume  --input examples/eosat1/eosat1_data_volume.yaml
c2o-sclink stats   --input examples/eosat1/eosat1_margin_statistics.yaml
c2o-sclink run     --input <any case>                       # dispatch on the schema line
c2o-sclink range   --altitude "513 km" --elevation "5 deg" --frequency "2200 MHz"
c2o-sclink ber     --target 1e-5        |  --ebn0-db 9.6
c2o-sclink pointing --offset "1 deg" --hpbw "10 deg"
c2o-sclink polloss --ar1-db 3 --ar2-db 1 [--opposite] [--tilt "90 deg"]
c2o-sclink vswr    --vswr 1.5
c2o-sclink crosscheck                     # runs sim/tools/link_budget_ladder.py as a program
c2o-sclink methods | data | validate [--report md|json|yaml]
```

Common options: `--format md|json|yaml`, `--lang en|fr`, `--eosat1 PATH`, `--out DIR` (writes
`<kind>_result.<fmt>` and appends rows to `DIR/NUMBERS.md`), `--plot`. Exit status 1 when a check
fails: a margin below the policy, a published margin not reproduced, a pass count not reproduced,
a statistical criterion not met, or a benchmark failing.

### Case files

| Schema | Keys |
|---|---|
| `c2o.sclink.budget/1` | `from_eosat1: downlink / uplink / beacon`, `link {frequency, tx_power or tx_power_dbw, tx_gain_dbi, tx_loss_db, rx {g_t_dbk or gain_dbi + tsys or gain_dbi + noise {t_ant, feed_loss_db, nf_db, plane}}, atmosphere {model, zenith_db, reference_elevation, rain_rate_mm_h, rain_height, polarisation}, polarization_loss_db, implementation_loss_db, pointing_loss_db, other_loss_db, gt_derate [{below, db}], required_ebn0_db}`, `orbit {altitude, earth_radius}`, `tiers [{name, rate, coding_gain_db or coding, modulation, min_elevation}]`, `stations [name or {name, g_t_dbk}]`, `tx_power`, `uplink {ground_eirp_dbw, tsys}`, `elevations`, `design_table {station, tier, elevation}`, `minimum {from, step}`, `occupied_bandwidth {alpha, frame_bytes, data_field_bytes, asm_bytes}`, `pattern {kind, boresight_dbi or q, floor_dbi, combine, boresights}`, `checks {min_margin_db, published [{station, tier, elevation, margin_db, tol_db, source}]}` |
| `c2o.sclink.antenna/1` | `antennas [{name, kind: dipole / short_dipole / hemisphere / cosq / patch / isotropic, ...}]`, `thresholds_dbi`, `pair {antenna, boresights or from_eosat1, combine}`, `antenna_temperature {antenna, altitude, earth_radius, t_earth, t_sky, boresight}` |
| `c2o.sclink.volume/1` | `from_eosat1: downlink`, `tx_power`, `tiers`, `stations`, `start`, `duration`, `step`, `margin_policy_db`, `fixed_tier`, `pattern`, `checks {passes_complete {expected, tol, source}, min_volume_per_day}` |
| `c2o.sclink.stats/1` | `design_margin_db` or `from_budget {case, station, tier, elevation}`, `n_sigma`, `samples`, `seed`, `tolerances [{line, favourable_db, adverse_db, distribution}]`, `checks {criterion}` |

## EOSAT-1 examples (`examples/eosat1/`)

Each reproduces S8's numbers, and `tests/test_sclink_cases_cli.py` runs every one and compares:

| File | S8 numbers reproduced |
|---|---|
| `eosat1_downlink_ladder.yaml` | N2: 15 margins at 5 deg (worst HIGH at Troll 25.97 dB, SAFE at Iqaluit 50.05 dB); 10/30/90 deg table; C/N0 80.65 dB-Hz; 2.87 dB atmosphere; occupied bandwidth 3.11 / 49.76 / 99.51 kHz |
| `eosat1_downlink_pattern.yaml` | WE 3.4: nadir-pass minimum 24.39 dB at 5 deg with the E2 pattern (1.42 dBi toward the station) |
| `eosat1_beacon.yaml` | N4 / WE 3.7: 29.10 dB, C/N0 61.20 dB-Hz |
| `eosat1_uplink.yaml` | N3 / WE 3.6: 39.71 dB at 5 deg, 54.37 dB at zenith, G/T -26.03 dB/K |
| `eosat1_uplink_e5.yaml` | WE 3.2 / 3.6: T_sys 649.2 K (input) / 728.4 K (port), margin 40.12 dB |
| `eosat1_antennas.yaml` | N6, ch. 8, ch. 10: 2.15 / 1.76 / 3.01 dBi, q 1.23, 58.6 deg, patch 45.2 x 35.8 mm, eps_eff 3.35; switched pair 0.521 / 0.297 of the sphere below 3 / 0 dBi; T_A 245.8 K |
| `eosat1_margin_statistics.yaml` | WE 3.5: worst 20.72, RSS 23.76, mean 25.06, sigma 0.94, mean - 2 sigma 23.18, MC 23.25 / 22.60 dB |
| `eosat1_data_volume.yaml` | WE 2.2: 103 complete passes in 48 h (Svalbard 548 s at 85.55 deg, Inuvik 326 s at 10.08 deg); 51.5 passes per day (S8 ch. 7) |

## How S8 (and P2, O2) call it

```python
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "sclink" / "src"))
import math
from c2o_sclink import eosat1io as E, budget as B, antenna as A
cfg = E.load()
link = E.downlink(cfg, E.station_gt(cfg)["Troll"])
high = {t.name: t for t in E.tiers(cfg)}["HIGH"]
dct = B.evaluate(link, math.radians(5), high)        # every line of the design-control table
from c2o_sclink.cases import run_case
res = run_case(".../tools/sclink/examples/eosat1/eosat1_downlink_ladder.yaml")
```

* **S8** Ch. 3: `ch03_downlink_budget.py`, `ch03_uplink_budget.py`, `ch03_pattern_margin.py`,
  `ch03_margin_statistics.py` and `ch03_tsys_cascade.py` can call `budget`, `noise`, `antenna` and
  `stats`; the tests show the same numbers. Ch. 2: `contacts` gives the passes of `ch02_doppler.py`.
  Ch. 8 and 10: `antenna` (dipole, cos^q, patch design and two-slot pattern). Appendix C: put
  `c2o-sclink validate --report md` there; it replaces the `rflink` and `antpat` rows of
  `c_validation.py`.
* **P2**: `noise.sensitivity_dbm`, `modcod.ber_bpsk` / `required_ebn0_db` for receiver sensitivity.
* **O2 / satlink-rx**: `--format yaml` budget tables are the exchange file; ground-side detail
  stays in satlink-rx and the simulator's rfsim.

## Licence boundary

No module imports `sim/` code (a test checks for `smo_*` imports). EOSAT-1 configuration values
are read through `c2o_core.eosat1` as data. `crosscheck` runs `sim/tools/link_budget_ladder.py`
as a separate program through `c2o_core.external.run_external` and parses its printed table.
SpaceCDF's `link_budget` module (MIT) is imported for the ITU-R route only. The tests import S8
analysis scripts read-only (bytecode writing off) to show that the book and the tool agree.

## Validation

`VALIDATION.md` lists the 30 benchmark cases (ITU-R P.525-4, CCSDS 130.1-G-3, the half- and
short-dipole values, Balanis Example 14.1, closed forms, S8 and simulator consistency), the
method status table, 22 independent-route checks and the disagreements found.

## Not yet built

* NEC2 / PyNEC external route for wire antennas, and openEMS for the patch (TOOL_MAP P3 item):
  no NEC2 binary in this environment. The dipole is checked against closed forms instead.
* ITU-R P.676 / P.618 benchmark: the SpaceCDF route works but stays an engineering estimate.
* An open published end-to-end design-control table (Yuen, JPL 82-76, ch. 1) as a benchmark.
* CCSDS 131.0-B coded-performance curves (BER vs Eb/N0) and RS-only coding gain; the coding table
  holds only the two gains CCSDS 130.1-G-3 states in its text.
* Doppler and Doppler-rate outputs per pass (the range rate is computed in `contacts.look_angles`
  but not reported), coherent turnaround ratios, PFD against RR Article 21 (S8 ch. 15).
* Body-mounted antenna placement effects beyond the switched/split pair (array factor from
  geometry.yaml positions, two-patch interference vs phase, wing blockage of S8 ch. 11).
* P2 detection probability module.
