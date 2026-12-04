# c2o_pcb validation cases

Output of `c2o-pcb validate --report md` (c2o_pcb 0.1.0). Status column: **V** = source read and confirmed on the date shown; **consistency** = agreement with a number another C2O volume publishes; **closed form** = no external source needed.

## 1. Benchmark files

| Case | Expected | Computed | Tolerance | Result | Source (status, checked) |
|---|---|---|---|---|---|
| Surface microstrip W 20 mil, H 10 mil, T 1.4 mil (1 oz), er 4.0 -> about 50 ohm | 50 | 48.8791 | ±5 % | pass | Analog Devices, MT-094 Microstrip and Stripline Design, Rev. 0, 01/09: 50 ohm microstrip example on a 2-layer board (W 20 mil, T 1.4 mil, H 10 mil, er 4.0, 'about 50 ohm'); tolerance = the tutorial's stated accuracy (V, 2026-12-04) <https://www.analog.com/media/en/training-seminars/tutorials/MT-094.pdf> |
| Symmetric stripline, plane spacing B = 2.1 W, er 4.0, thin strip -> about 50 ohm | 50 | 51.5926 | ±5 % | pass | Analog Devices, MT-094 Microstrip and Stripline Design, Rev. 0, 01/09: symmetric stripline rule, er 4.0 and B 2 to 2.2 times W gives about 50 ohm (T neglected); Cohn's exact zero-thickness solution (V, 2026-12-04) <https://www.analog.com/media/en/training-seminars/tutorials/MT-094.pdf> |
| Brooks-Adam fit to IPC-2152, external 2 oz trace 100 mil wide at 10 A | 39 | 39.153 | ±1.0 | pass | Brooks, D. G. and Adam, J., Trace Currents and Temperatures Revisited, UltraCAD, April 2015 (ed. 2015-07-20): Eq. 3-2 and the worked example 'just under 40' degC (external 2 oz, 100 mil, 10 A) (V, 2026-12-04) <https://mathscinotes.com/wp-content/uploads/2016/06/pcbtempr.pdf> |
| Brooks-Adam fit to IPC-2152, internal 2 oz trace 100 mil wide at 10 A | 33 | 32.2352 | ±1.0 | pass | Brooks, D. G. and Adam, J., Trace Currents and Temperatures Revisited, UltraCAD, April 2015: Table 3-1 (internal 2 oz K 300.3, I^2, W^-1.15, Th^-1.52) and the worked example 'only 33' degC for the same trace inside the board (V, 2026-12-04) <https://mathscinotes.com/wp-content/uploads/2016/06/pcbtempr.pdf> |
| Ceramic capacitor minimum rating at 95 degC case, ECSS Table 6-1 curve (D4 10.3.3) | 65.4 | 65.3846 | ±0.05 | pass | consistency with books/D4-product-assurance-reliability Ch. 10.3.3 (ECSS load ratio 0.52 at 95 degC case, minimum rating 65.4 V); ECSS-Q-ST-30-11C Rev.2 Table 6-1 as read by D4 (consistency, 2026-12-04) |
| Bus ceramic capacitor, EEE-INST-002 factor 0.60 at 34.0 V -> next standard rating (D4 H5) | 63 | 63 | ±0.0 | pass | consistency with books/D4-product-assurance-reliability NUMBERS.md H5 (34.0 / 0.60 = 56.7 V -> 63 V) (consistency, 2026-12-04) |
| Bus ceramic capacitor, 63 V part at the 34.0 V worst-case bus, stress ratio (D4 H5) | 0.54 | 0.539683 | ±0.005 | pass | consistency with books/D4-product-assurance-reliability NUMBERS.md H5 (minimum rating 56.7 V, selected 63 V, stress 0.54) and Ch. 10.3.3 (consistency, 2026-12-04) |
| INA226-Q1 common-mode stress at 34.0 V, 36 V maximum (D4 Table 10.1) | 0.944 | 0.944444 | ±0.0005 | pass | consistency with books/D4-product-assurance-reliability Ch. 10 Table 10.1 (stress 0.944, fails the EEE-INST-002 linear 0.8 factor) (consistency, 2026-12-04) |
| EOSAT-1 PDM all nine lines on at 24.0 V, lines as constant power, no drops | 3.21 | 3.20833 | ±0.005 | pass | consistency with books/D4-product-assurance-reliability NUMBERS.md (PDM input current all lines on 3.21 A at 24.0 V = 77.0 W / 24.0 V), via examples/eosat1/pdm_powertree.yaml (consistency, 2026-12-04) |
| EOSAT-1 prop line worst steady current at its 26.1 V shed level (D4 Table 10.2) | 0.536 | 0.536398 | ±0.0005 | pass | consistency with books/D4-product-assurance-reliability Ch. 10 Table 10.2 (prop 14.0 W at 26.1 V, 0.536 A; trip ratio 1.49), via examples/eosat1/pdm_powertree.yaml (consistency, 2026-12-04) |
| IPC-2221 chart fit, external trace 50 x 2 mil (100 mil2), 10 K rise | 3.73 | 3.72599 | ±0.5 % | pass | Formula and constants: Advanced Circuits, Trace Width Calculator, notes (Area = (I/(k dT^b))^(1/c), k 0.048 external, 0.024 internal, b 0.44, c 0.725; Width = Area / (1.378 mil/oz x oz)); worked case: pcb-toolkit 0.2.1, src/current.rs test (3.73 A, 0.5 %) (V, 2026-12-04) <https://www.advancedpcb.com/en-us/tools/trace-width-calculator/> |
| IPC-2221 chart fit, internal trace 50 x 2 mil, 10 K rise (half the external value) | 1.86 | 1.86299 | ±0.5 % | pass | Advanced Circuits, Trace Width Calculator (IPC-2221 internal k 0.024); worked case: pcb-toolkit 0.2.1, src/current.rs test (1.86 A, 0.5 %) (V, 2026-12-04) <https://www.advancedpcb.com/en-us/tools/trace-width-calculator/> |
| Sheet resistance of 35 um copper at 20 degC from the IACS resistivity | 0.4926 | 0.4926 | ±1e-05 | pass | NBS Handbook 100, Copper Wire Tables, 1966: IACS resistivity 0.017 241 ohm mm2/m at 20 degC (1/58), temperature coefficient 0.00393 /degC; R_sq = rho / t (closed form), in mohm per square (V, 2026-12-04) <https://nvlpubs.nist.gov/nistpubs/Legacy/hb/nbshandbook100.pdf> |
| Plated via 0.3 mm hole, 25 um plating, 1.6 mm long, rho 1.72e-8 ohm m (S6 problem 13.3) | 1.0781 | 1.07814 | ±0.0001 | pass | consistency with books/S6-onboard-computers-fpgas analysis/results_ch13_problems.json (13.3_R_mohm 1.0781, ch13_problems.py), in mohm (consistency, 2026-12-04) |
| EOSAT-1 OBC board input, buck core (S6 WE13.2 option B), 28.8 V | 2.4948 | 2.49481 | ±0.0001 | pass | consistency with books/S6-onboard-computers-fpgas analysis/results_ch13_derating.json optB_board_input_W 2.4948 (NUMBERS: 2.49 W), via examples/eosat1/obc_powertree_buck.yaml (consistency, 2026-12-04) |
| EOSAT-1 OBC board input, LDO core (S6 WE13.2 option A), 28.8 V | 3.4608 | 3.46078 | ±0.0001 | pass | consistency with books/S6-onboard-computers-fpgas analysis/results_ch13_derating.json optA_board_input_W 3.4608 (NUMBERS: 3.46 W), via examples/eosat1/obc_powertree.yaml (consistency, 2026-12-04) |

## 2. Method status

| Method | Description | Benchmarks | Status |
|---|---|---|---|
| `copper_resistance` | IACS copper resistivity with temperature; trace, sheet and via resistance | nbs-hb100-sheet-1oz, s6-p13-3-via-1p078 | benchmarked |
| `trace_ipc2221` | IPC-2221 chart fit I = k dT^0.44 A^0.725 (external, internal) | ipc2221-external-50x2mil-3p73, ipc2221-internal-50x2mil-1p86 | benchmarked |
| `trace_brooks_adam` | Brooks-Adam fits to IPC-2152 data (external, internal, vacuum) | brooks-adam-external-2oz-100mil-10a, brooks-adam-internal-2oz-100mil-10a | benchmarked |
| `impedance_microstrip` | surface microstrip, Hammerstad-Jensen 1980 with thickness | adi-mt094-microstrip-50 | benchmarked |
| `impedance_stripline` | stripline, Cohn exact (t = 0), Wheeler 1978 (t > 0), offset by parallel halves | adi-mt094-stripline-50 | benchmarked |
| `impedance_pair` | edge-coupled differential pairs, IPC-2141 approximations | - | engineering estimate |
| `power_tree` | rail currents, converter and series losses, design current per net | s6-we13-2-ldo-3p46, s6-we13-2-buck-2p49, d4-pdm-input-24v-3p21, d4-t10-2-prop-0p536 | benchmarked |
| `derating` | ECSS-Q-ST-30-11C Rev.2 and EEE-INST-002 load ratios and junction limits | d4-h5-ceramic-63v-0p54, d4-eee-ceramic-selected-63v, d4-ecss-ceramic-95c-65p4, d4-ina226-cm-0p944 | benchmarked |
| `spreading` | copper heat spreading on a clamped board (closed forms and finite volumes) | - | engineering estimate |
| `via_field` | thermal resistance of a via field under a part | - | engineering estimate |

A method with no passing benchmark is labelled "engineering estimate" in every output that uses it; its NUMBERS rows are of kind `estimated`.

## 3. Independent-route checks (tests)

| # | Quantity | Check | Agreement | Test |
|---|---|---|---|---|
| 1 | Every impedance (microstrip, symmetric and offset stripline, pairs) | closed form vs 2-D finite-volume field solver (Richardson-extrapolated) | within 1 % (single), 5 % (pairs) | `test_pcb_impedance.py::test_closed_forms_against_field_solver` |
| 2 | Stripline, zero thickness | Cohn exact vs field solver; Wheeler 1978 at t -> 0 vs Cohn | 0.5 %; 1 % | `test_pcb_impedance.py::test_stripline_exact_and_wheeler` |
| 3 | Wide-strip limits | parallel-plate limits Z = eta0 b/(4 w sqrt(er)) and eta0 h/(w sqrt(er)) | 2 % | `test_pcb_impedance.py::test_wide_strip_limits` |
| 4 | Width for a target impedance | Z(solve_width(Z0)) = Z0 | 1e-9 rel. | `test_pcb_impedance.py::test_solve_width_round_trip` |
| 5 | IPC-2221 width and current | closed-form inverse vs brentq root of the forward relation | 1e-9 rel. | `test_pcb_current.py::test_inverses_against_root_finding` |
| 6 | Brooks-Adam fits | inverse vs root finding; dT proportional to I^a at fixed width; vacuum hotter than air | 1e-9 rel. | `test_pcb_current.py::test_brooks_adam_structure` |
| 7 | Copper resistance | trace R = R_sq x squares; via R vs annulus integral; NBS 0.00393 slope | 1e-12 rel. | `test_pcb_copper.py` |
| 8 | Power tree | energy balance P_in = P_loads + losses at every corner; S6 options by hand | 1e-9 rel. | `test_pcb_powertree.py::test_energy_balance` |
| 9 | Design current | each D4 Table 10.2 line current recomputed by hand from the configuration | 1e-3 A | `test_pcb_powertree.py::test_d4_table_10_2_by_hand` |
| 10 | Derating | D4 analysis/ch10_derating.py run as a separate process: same capacitor, monitor and MOSFET stresses | 1e-3 | `test_pcb_derating.py::test_matches_d4_script` |
| 11 | Copper spreading | finite volumes vs closed forms: two-edge strip (line and uniform), radial disc, radial fin | 1 % / 3 % | `test_pcb_thermal.py` |
| 12 | Netlist | own KiCad netlist writer vs SKiDL (MIT) netlist of the same board: same connectivity | identical | `test_pcb_netlist.py::test_skidl_route` |
| 13 | KiCad outputs | coupon board through kicad-cli: Gerber track widths per net and drill sizes read back; job-file stack-up thickness | 1 um | `test_pcb_kicad.py::test_coupon_fab_round_trip` |

## 4. EOSAT-1 results

| Case | Passed | Key results |
|---|---|---|
| `obc_powertree.yaml` | no (see note) | P_in 3.461 / 3.461 / 3.461 W (min/nom/max); budget margin -0.461 W |
| `obc_powertree_buck.yaml` | yes | P_in 2.495 / 2.495 / 2.495 W (min/nom/max); budget margin +0.505 W |
| `obc_stackup.yaml` | no (see note) | 1.381 mm, G_s 0.0742 W/K; SDRAM_50 0.135 mm (49.9 ohm FS); L1_50 0.169 mm (49.9 ohm FS); RS422_100 0.104 mm (96.5 ohm FS; FS width 0.095 mm); CAN_120 0.079 mm (118.9 ohm FS; FS width 0.077 mm); not symmetric: L2 35 um vs L7 70 um |
| `obc_thermal.yaml` | yes | GR712RC Tj 88.6 degC (board +7.78 K, 6 vias for 8 K/W); buck33 Tj 90.9 degC (board +5.28 K) |
| `pdm_board.yaml` | yes | 74 parts, 60 nets, 0 findings |
| `pdm_derating.yaml` | yes | 6 rows; overstressed: none |
| `pdm_monitor_alternatives.yaml` | no (see note) | 3 rows; overstressed: INA226-Q1 input_cm |
| `pdm_powertree.yaml` | yes | P_in 73.577 / 77.164 / 81.836 W (min/nom/max); smallest trip ratio prop 1.49 |
| `pdm_stackup.yaml` | yes | 1.610 mm, G_s 0.0905 W/K; CAN_120 0.161 mm (116.3 ohm FS; FS width 0.149 mm); SE_50 0.301 mm (49.9 ohm FS) |
| `pdm_traces.yaml` | yes | VBUS_IN 1.463 mm (brooks_adam); VBUS_PDM 1.463 mm (brooks_adam); L_OBC 0.150 mm (min_width); L_TTC_TX 0.163 mm (drop); L_FPA_COOLER 0.223 mm (drop); L_PROP 0.208 mm (drop); L_HTR_BAT 0.150 mm (min_width) |

Three cases exit 1 on purpose: `obc_powertree.yaml` (S6 WE13.2 option A, 3.46 W over the 3 W allocation), `obc_stackup.yaml` (S6 Figure 13.3 is not symmetric, finding F-PCB-3) and `pdm_monitor_alternatives.yaml` (D4 Table 10.1, INA226-Q1 fails derating).

## 5. External programs

- kicad-cli: 7.0.11 (GPL-3.0, run as an external program)
- skidl: 2.0.1 (MIT, optional extra)

