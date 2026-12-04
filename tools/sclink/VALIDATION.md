# c2o_sclink validation cases

Run on 2026-12-04 with Python 3.13, numpy 2.5, scipy 1.18, sgp4 2.x: `pytest tools/sclink/tests`
gives 45 passed. Sections 1 and 2 are the output of `c2o-sclink validate --report md` (a test
checks that they are current).

Status column: **V** = open source read and the value confirmed on 2026-12-04 (WebFetch);
**closed form** = no external source needed; **consistency** = agreement with a number that volume
S8 (`books/S8-spacecraft-communications/NUMBERS.md`), the EOSAT-1 configuration or the
simulator's `sim/tools/link_budget_ladder.py` already publishes. Most cases are consistency
cases: the open sources found for link-budget arithmetic state the method, not a worked
EOSAT-like number. Section 5 lists what is still missing.

## 1. Benchmark files (`benchmarks/*.yaml`)

| Case | Expected | Computed | Tolerance | Result | Source (status, checked) |
|---|---|---|---|---|---|
| Rectangular patch length, eps_r 2.2, h 1.588 mm, 10 GHz | 9.06 mm | 9.05343 mm | ±0.02 mm | pass | Balanis, C. A., Antenna Theory: Analysis and Design, Example 14.1 (RT/Duroid 5880, eps_r 2.2, h 0.1588 cm, 10 GHz: W = 1.186 cm, L = 0.906 cm), as quoted in Rumpf, R. C., 'Microstrip Patch Antennas', EE-4382/5306 Antenna Engineering lecture slides (slides 25 and 36), EMPossible (V, 2026-12-04) <https://empossible.net/wp-content/uploads/2018/03/Topic-5-Microstrip-Patch-Antenna.pdf> |
| Rectangular patch width, eps_r 2.2, h 1.588 mm, 10 GHz | 11.86 mm | 11.8503 mm | ±0.02 mm | pass | Balanis, C. A., Antenna Theory: Analysis and Design, Example 14.1 (RT/Duroid 5880, eps_r 2.2, h 0.1588 cm, 10 GHz: W = 1.186 cm, L = 0.906 cm), as quoted in Rumpf, R. C., 'Microstrip Patch Antennas', EE-4382/5306 Antenna Engineering lecture slides (slides 25 and 36), EMPossible (V, 2026-12-04) <https://empossible.net/wp-content/uploads/2018/03/Topic-5-Microstrip-Patch-Antenna.pdf> |
| Uncoded BPSK bit error rate at Eb/N0 = 9.6 dB (x 1e6) | 9.7 | 9.73618 | ±0.05 | pass | closed form P_b = 1/2 erfc(sqrt(Eb/N0)); the 9.6 dB at 1e-5 design point of ttc.yaml; S8 NUMBERS N2 check (3) (9.7e-6) (closed form, 2026-12-04) |
| Concatenated conv(7,1/2) + RS(255,223) coding gain at BER 1e-5 against ttc.yaml's 7.5 dB | 7.5 | 7.5 | ±0.01 | pass | CCSDS 130.1-G-3 (June 2020, EC1 Oct. 2024) section 3.3.3: conv. code about 5.5 dB, concatenation an additional 2.0 dB; equals ttc.yaml coding_gain_db 7.5 for SAFE and LOW (V, 2026-12-04) <https://public.ccsds.org/Pubs/130x1g3e1.pdf> |
| cos^q pattern with q = 0 is the uniform hemisphere, 10 log 2 dBi | 3.0103 | 3.01027 | ±0.001 | pass | closed form D = 4 pi / 2 pi = 2; S8 NUMBERS N6 check (2) (closed form, 2026-12-04) |
| Half-wave dipole directivity (numerical integration of the pattern) | 1.64 | 1.64092 | ±0.005 | pass | Wikipedia contributors, 'Dipole antenna', Wikipedia (CC BY-SA 4.0), sections on the half-wave and short dipole: 'we find the directive gain to be 1.64 (2.15 dBi)' (V, 2026-12-04) <https://en.wikipedia.org/wiki/Dipole_antenna> |
| Half-wave dipole radiation resistance | 73 | 73.079 | ±0.15 | pass | Wikipedia contributors, 'Dipole antenna', Wikipedia (CC BY-SA 4.0), sections on the half-wave and short dipole: 'a feedpoint impedance consisting of 73 ohm resistance and +43 ohm reactance' (V, 2026-12-04) <https://en.wikipedia.org/wiki/Dipole_antenna> |
| Free-space loss, 2200 MHz over 1000 km, ITU-R P.525-4 eq. (4) | 159.248 | 159.296 | ±0.05 | pass | ITU-R Recommendation P.525-4 (08/2019), Calculation of free-space attenuation, eq. (4): L_bf = 32.4 + 20 log f(MHz) + 20 log d(km) (V, 2026-12-04) <https://www.itu.int/dms_pubrec/itu-r/rec/p/R-REC-P.525-4-201908-I!!PDF-E.pdf> |
| Noise temperature of a 3.0 dB noise figure | 288.63 | 288.626 | ±0.01 | pass | closed form T_e = T0 (F - 1), T0 = 290 K (IEEE definition of noise figure) (closed form, 2026-12-04) |
| Pointing loss at half the half-power beamwidth | 3 | 3 | ±1e-09 | pass | closed form 12 (theta/theta_3dB)^2 dB is 3 dB at theta_3dB/2 (TOOL_MAP T14 method) (closed form, 2026-12-04) |
| Polarisation loss, linear against circular | 3.0103 | 3.0103 | ±0.0001 | pass | closed form 10 log 2; ttc.yaml beacon polarization_loss_db 3.0 rests on it (closed form, 2026-12-04) |
| Atmospheric loss at 5 deg: 0.5 dB zenith, sin 30 deg / sin e below 30 deg | 2.87 | 2.86843 | ±0.005 | pass | consistency with sim/configs/eosat1/subsystems/ttc.yaml comment ('giving 2.87 dB at 5 deg') and S8 NUMBERS ch. 3 (consistency, 2026-12-04) |
| Complete passes above 5 deg at the five stations in 48 h from the TLE epoch (SGP4, 2 s) | 103 | 103 | ±0 | pass | consistency with Newland, F., Spacecraft Communications (open space book series S8, CC BY 4.0), NUMBERS.md ch. 2 WE 2.2 (103 passes; ch02_doppler.py) (consistency, 2026-12-04) |
| Statistical margin, HIGH at Troll 5 deg, mean - 2 sigma (S8 Table 3.4 tolerances) | 23.18 | 23.184 | ±0.005 | pass | consistency with Newland, F., Spacecraft Communications (open space book series S8, CC BY 4.0), NUMBERS.md ch. 3 WE 3.5 (23.18 dB), method of JPL Publication 82-76 ch. 1 (consistency, 2026-12-04) |
| Switched E2 patch pair: fraction of the sphere below 3.0 dBi | 0.521 | 0.520637 | ±0.001 | pass | consistency with Newland, F., Spacecraft Communications (open space book series S8, CC BY 4.0), NUMBERS.md ch. 3 WE 3.4 (0.521) (consistency, 2026-12-04) |
| Polarisation loss, spacecraft AR 3 dB against ground AR 1 dB, same sense, worst tilt | 0.225 | 0.22533 | ±0.001 | pass | consistency with Newland, F., Spacecraft Communications (open space book series S8, CC BY 4.0), NUMBERS.md ch. 8 (0.225 dB) (consistency, 2026-12-04) |
| Two-slot directivity of the 35.98 mm square patch on RO4003C at 2200 MHz | 6.25 | 6.25596 | ±0.02 | pass | consistency with Newland, F., Spacecraft Communications (open space book series S8, CC BY 4.0), NUMBERS.md ch. 10 (two-slot D 6.25 dBi, ch10_patch_design.py) (consistency, 2026-12-04) |
| E2 patch (6.5 dBi boresight cos^q): angle off boresight where the gain is 3.0 dBi | 58.6 deg | 58.6491 deg | ±0.1 deg | pass | consistency with Newland, F., Spacecraft Communications (open space book series S8, CC BY 4.0), NUMBERS.md N6 and EOSAT1_EXTENSIONS E2 (58.6 deg) (consistency, 2026-12-04) |
| E5 receiver sensitivity: T_A 290 K, 0.5 dB feed, NF 3.5 dB, 4 kbit/s, 9.6 dB | -124.86 | -124.855 | ±0.01 | pass | consistency with Newland, F., Spacecraft Communications (open space book series S8, CC BY 4.0), NUMBERS.md ch. 6 (-124.86 dBm) and EOSAT1_EXTENSIONS E5 (consistency, 2026-12-04) |
| Slant range at 5 deg, 513 km, spherical Earth 6371 km | 2110.8 km | 2110.84 km | ±0.05 km | pass | consistency with Newland, F., Spacecraft Communications (open space book series S8, CC BY 4.0), NUMBERS.md N1 (2110.8 km) (consistency, 2026-12-04) |
| EOSAT-1 SAFE (1 kbit/s) at Iqaluit, 5 deg, R 6371 km | 50.05 | 50.0454 | ±0.005 | pass | consistency with Newland, F., Spacecraft Communications (open space book series S8, CC BY 4.0), NUMBERS.md ch. 3 WE 3.3 (50.05 dB) (consistency, 2026-12-04) |
| EOSAT-1 uplink at 5 deg: 53 dBW ground EIRP, 3 dBi, T_sys 800 K, 4 kbit/s | 39.71 | 39.7138 | ±0.005 | pass | consistency with Newland, F., Spacecraft Communications (open space book series S8, CC BY 4.0), NUMBERS.md N3 and ch. 3 WE 3.6 (39.71 dB) (consistency, 2026-12-04) |
| EOSAT-1 UHF beacon at 5 deg (1 W, 0 dBi, -8 dB/K, G/T de-rate applied) | 29.1 | 29.0953 | ±0.005 | pass | consistency with Newland, F., Spacecraft Communications (open space book series S8, CC BY 4.0), NUMBERS.md N4 and ch. 3 WE 3.7 (29.10 dB) (consistency, 2026-12-04) |
| HIGH rung occupied bandwidth: 128 kbit/s, RS(255,223), 1115/1107 frame, QPSK, SRRC 0.35 | 99.51 kHz | 99.5122 kHz | ±0.005 kHz | pass | consistency with Newland, F., Spacecraft Communications (open space book series S8, CC BY 4.0), NUMBERS.md S1 (99.51 kHz) and manual/05_ttc.md section 2.4 (99.5 kHz) (consistency, 2026-12-04) |
| Antenna temperature of the nadir E2 patch: 290 K Earth disc, 10 K sky, 513 km | 245.8 | 245.831 | ±0.05 | pass | consistency with Newland, F., Spacecraft Communications (open space book series S8, CC BY 4.0), NUMBERS.md ch. 3 WE 3.2 (245.8 K) (consistency, 2026-12-04) |
| Short (Hertzian) dipole directivity | 1.5 | 1.5 | ±0.001 | pass | Wikipedia contributors, 'Dipole antenna', Wikipedia (CC BY-SA 4.0), sections on the half-wave and short dipole: '1.50 (1.76 dBi or -0.39 dBd) for a short dipole' (V, 2026-12-04) <https://en.wikipedia.org/wiki/Dipole_antenna> |
| EOSAT-1 HIGH (128 kbit/s) at Troll, 5 deg, Earth radius 6378.137 km | 26 | 25.9697 | ±0.05 | pass | consistency with sim/tools/link_budget_ladder.py (26.0 dB worst case), sim/docs/LINK_BUDGET_AND_RATES.md and manual/05_ttc.md section 3.2; all 60 printed values are compared by c2o-sclink crosscheck (consistency, 2026-12-04) |
| Slant range at 5 deg with the simulator's Earth radius 6378.137 km | 2111.7 km | 2111.72 km | ±0.05 km | pass | consistency with sim/tools/link_budget_ladder.py output (2111.7 km), run 2026-12-04 (consistency, 2026-12-04) |
| LOW rung playback in a 514 s pass after 1588 bit/s of real-time housekeeping | 926000 B | 925971 B | ±500 B | pass | consistency with sim/configs/eosat1/subsystems/ttc.yaml LOW rung comment (926 kB in a 514 s pass) (consistency, 2026-12-04) |
| Mismatch loss at VSWR 2.0 | 0.512 | 0.511525 | ±0.001 | pass | closed form -10 log(1 - \|Gamma\|^2), \|Gamma\| = 1/3; S8 NUMBERS ch. 8 (0.512 dB) (closed form, 2026-12-04) |

## 2. Method status

A method with at least one passing benchmark is "benchmarked"; any other is labelled
"engineering estimate" in every output that uses it, and its NUMBERS rows are of kind `estimated`.

| Method | Description | Benchmarks | Status |
|---|---|---|---|
| `geometry` | slant range, nadir angle and Earth-central angle on a sphere | s8-n1-slant-range-5deg-2110p8, sim-ladder-range-5deg-2111p7 | benchmarked |
| `fspl` | free-space path loss 20 log(4 pi d / lambda) | itu-p525-fspl-2200mhz-1000km | benchmarked |
| `budget` | C/N0, Eb/N0 and margin of a design-control table | sim-ladder-high-troll-5deg-26p0, s8-n2-safe-iqaluit-5deg-50p05, s8-n4-beacon-5deg-29p1, s8-n3-uplink-5deg-39p7 | benchmarked |
| `atm_cosec` | atmospheric loss: zenith value, sin(30 deg)/sin(e) below 30 deg (ttc.yaml law) | s8-atm-5deg-2p87 | benchmarked |
| `atm_itu` | ITU-R P.676 gas and P.618 rain loss (SpaceCDF reduced-order functions) | - | engineering estimate |
| `ber` | uncoded BPSK/QPSK bit error rate and required Eb/N0 | bpsk-ber-9p6db | benchmarked |
| `coding_table` | coding gains at BER 1e-5 from CCSDS 130.1-G-3 | ccsds-conv-rs-gain-vs-ttc-7p5 | benchmarked |
| `occupied_bw` | coded symbol rate and (1 + alpha) R_s occupied bandwidth | s8-s1-occupied-bw-high-99p51 | benchmarked |
| `noise` | noise figure, system temperature at two reference planes, G/T, sensitivity | s8-e5-sensitivity-124p86, nf-3db-288p6k | benchmarked |
| `antenna_temperature` | antenna temperature of a pattern against an Earth disc and cold sky | s8-ta-nadir-patch-245p8 | benchmarked |
| `dipole` | thin-wire dipole pattern, directivity and radiation resistance | halfwave-dipole-directivity-1p64, halfwave-dipole-resistance-73, short-dipole-directivity-1p5 | benchmarked |
| `cosq` | cos^q forward-hemisphere patch model (S8 E2) | cosq-hemisphere-limit-3p01, s8-e2-3dbi-cone-58p6 | benchmarked |
| `patch_design` | rectangular patch closed-form design (Hammerstad fringing) | balanis-ex14-1-patch-width-11p86, balanis-ex14-1-patch-length-9p06 | benchmarked |
| `patch_two_slot` | two-slot (cavity TM010) patch pattern and directivity | s8-ch10-two-slot-6p25 | benchmarked |
| `pointing` | pointing loss 12 (theta/theta_3dB)^2 | pointing-half-beamwidth-3db | benchmarked |
| `polarisation` | polarisation mismatch from two axial ratios | pol-linear-circular-3p01, s8-ch08-ar3-ar1-0p225 | benchmarked |
| `mismatch` | mismatch loss and return loss from VSWR | vswr-2-mismatch-0p512 | benchmarked |
| `body_gain` | attitude-dependent gain of switched or split antennas on the body | s8-ch03-sphere-below-3dbi-0p521 | benchmarked |
| `stats` | worst case, RSS, mean - n sigma and Monte Carlo margin | s8-ch03-mean-2sigma-23p18 | benchmarked |
| `contacts` | SGP4 station contacts (GMST rotation, WGS-84 stations) | s8-ch02-passes-48h-103 | benchmarked |
| `data_volume` | data volume per pass and per day through the rate ladder | ttc-low-pass-volume-926kb | benchmarked |

## 3. Independent-route checks (tests)

| # | Quantity | Check | Result | Test |
|---|---|---|---|---|
| 1 | Slant range, 0 to 90 deg | quadratic form vs law of cosines on the Earth-central angle; limits h at 90 deg and sqrt((R+h)^2 - R^2) at 0 deg | rel. 1e-12 | `test_sclink_budget.py::test_slant_range_two_routes_and_limits` |
| 2 | Free-space loss | 20 log(4 pi d / lambda) vs 32.4478 + 20 log f + 20 log d; P.525 eq. (4) 0.048 dB lower | 1e-4 dB | `test_sclink_budget.py::test_fspl_two_formulas` |
| 3 | Margin | Eb/N0 route vs C/N0 route, every rung and elevation | 1e-12 dB | `test_sclink_budget.py::test_cn0_route_equals_ebn0_route` |
| 4 | 60 EOSAT-1 margins (5 stations x 3 rungs x 4 elevations) | S8 `ch03_downlink_budget.py` imported read-only | 0.001 dB (k rounding) | `test_sclink_budget.py::test_eosat1_margins_match_s8_scripts` |
| 5 | 60 EOSAT-1 margins at R = 6378.137 km | `sim/tools/link_budget_ladder.py` run as a separate program (GPL boundary), parsed | max 0.05 dB (one printed decimal) | `test_sclink_budget.py::test_crosscheck_against_simulator_ladder` |
| 6 | Phase A limiting case | SpaceCDF `compute_link_budget` at its own inputs (X band, ITU-R gas + rain) | equal less 0.0008 dB (k) | `test_sclink_budget.py::test_spacecdf_phase_a_limiting_case` |
| 7 | Rung steps and PA levels | 10 log 16, 10 log 8 + 1.5 dB coding change; +3.98 / -3.01 dB at 5 / 1 W | 1e-9 dB | `test_sclink_budget.py::test_rung_steps_and_pa_scaling` |
| 8 | Maximum rate | margin at the returned rate equals the required margin | 1e-9 dB | `test_sclink_budget.py::test_max_rate_inverts_margin` |
| 9 | BPSK BER | 1/2 erfc vs numerical Gaussian tail; required Eb/N0 inverted | rel. 1e-8 | `test_sclink_modcod_noise.py::test_ber_closed_form_against_gaussian_tail` |
| 10 | Coded symbol rate | S8 NUMBERS S1 and ch. 5 (with ASM) and the hand product | 0.1 sym/s | `test_sclink_modcod_noise.py::test_symbol_rates_and_bandwidth_match_s8` |
| 11 | T_sys at two planes | T_port = L T_in; same G/T at both planes; zero-loss limit | rel. 1e-12 | `test_sclink_modcod_noise.py::test_noise_two_reference_planes` |
| 12 | Friis cascade | S8 133.7 K; a passive loss ahead adds its dB to the NF | 1e-9 dB | `test_sclink_modcod_noise.py::test_friis_cascade` |
| 13 | Antenna temperature | uniform-brightness limit; isotropic antenna gives the Earth solid-angle fraction | rel. 1e-6 | `test_sclink_modcod_noise.py::test_antenna_temperature_limits_and_s8` |
| 14 | Dipole | numerical directivity vs 4/Cin(2 pi); R by integral vs 30 Cin(2 pi); short-wire limits 1.5 and 20 pi^2 (L/lambda)^2 | rel. 1e-6 / 1e-3 | `test_sclink_antenna.py::test_dipole_directivity_and_resistance_two_routes` |
| 15 | cos^q pattern | numerical vs 2(q+1) for four q; HPBW numerical vs 2 acos(2^(-1/q)); S8 ch. 8 floor variant | rel. 1e-4 | `test_sclink_antenna.py::test_cosq_closed_form_and_limits` |
| 16 | Patch design | resonance of W x L by the second formula; air limit; S8 `ch10_patch_design.py` closed form | rel. 1e-12 | `test_sclink_antenna.py::test_patch_design_and_resonance` |
| 17 | Two-slot directivity | grid refinement (901 x 721 vs 1801 x 1441); S8 6.25 dBi | 0.005 dB | `test_sclink_antenna.py::test_two_slot_pattern_against_s8` |
| 18 | Polarisation loss | closed form vs Jones vectors, five cases | 1e-9 dB | `test_sclink_antenna.py::test_losses_two_routes` |
| 19 | Split pair | power mean equals the element mean (energy); envelope brackets the mean | rel. 2e-3 | `test_sclink_antenna.py::test_switched_and_split_pair` |
| 20 | Margin statistics | moments vs 2 000 000 samples per distribution; S8 `ch03_margin_statistics.py` same seed, same numbers | 1e-9 dB | `test_sclink_stats_contacts.py::test_s8_table_3_4_statistics` |
| 21 | Contacts | S8 `ch02_doppler.py` passes (103, Svalbard 548 s at 85.55 deg, Inuvik 326 s); range rate < circular speed; overhead closed form 562 s | exact count | `test_sclink_stats_contacts.py::test_passes_match_s8_chapter_2` |
| 22 | Data volume | fixed-LOW volume = rate x contact time; adaptive between LOW and HIGH bounds; HIGH not below 10 deg | rel. 1e-12 | `test_sclink_stats_contacts.py::test_data_volume_accounting` |

## 4. Disagreements found

* **Boltzmann's constant.** S8's scripts, the simulator and SpaceCDF use k = -228.6 dBW/(K Hz); the
  tool uses the exact SI value -228.5991. Every C/N0 is 0.0009 dB lower. No printed number moves.
* **E2 pattern floor.** S8 ch. 8 (`ch08_directivity.py`) floors the cos^q patch at -10 dBi behind the
  ground plane only (directivity 4.2476, 6.28 dBi); S8 ch. 3 and ch. 11 floor it everywhere
  (`np.maximum`), which the tool follows (4.2425, 6.28 dBi). The two differ by 0.005 dB in
  directivity and not at all in the printed margins; the book should say which it means.
* **RS-only coding gain.** ttc.yaml credits RS(255,223) alone with 6.0 dB (HIGH rung). CCSDS 130.1-G-3
  supports the 7.5 dB of the concatenated code (5.5 + 2.0 dB, section 3.3.3) but gives no RS-only
  figure in the text read; S8 ch. 5 computes 3.43 dB (finding S8-DR-50), which would bring the HIGH
  margin at Troll, 5 deg from 25.97 to 23.4 dB. The tool takes the configured 6.0 dB and flags this here.
* **Beacon comment in ttc.yaml.** The comment says about 27 dB; the tool and S8 give 29.10 dB (S8 Q8).
* **Mean pass length.** The tool's 48 h SGP4 run gives 441 s for complete passes; S8 ch. 7 quotes 449 s
  from `sim/tools/power_budget.py` (contact statistics over a different span and definition).
  Passes per day agree (51.5).

## 5. Not verified, and gaps

* The open source for the dipole values is Wikipedia (CC BY-SA); Orfanidis's free text could not be
  fetched. TOOL_MAP asks for NEC2 as the independent route for the dipole and patch; no NEC2
  (or PyNEC / necpp) is installed in this environment, so the external-program route is not built.
* The patch benchmark reads Balanis Example 14.1 through a lecture slide deck (Rumpf, EMPossible);
  the book itself was not read.
* No open published end-to-end link budget (for example Yuen, JPL 82-76, ch. 1 design-control
  table) is reproduced yet; the budget method rests on consistency with S8 and the simulator, and
  on P.525 for the path loss.
* ITU-R P.676 / P.618 through SpaceCDF (`atmosphere: {model: itu}`) has no benchmark: it stays an
  engineering estimate. The SpaceCDF functions are reduced-order fits (TOOL_MAP status C).
* CCSDS 401.0-B and 131.0-B performance tables (TOOL_MAP T14) were not fetched.
