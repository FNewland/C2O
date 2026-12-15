# EOSAT-1 series baseline: decisions shared by all new volumes

Editor's register, 1 Dec 2026. The simulator configs (`sim/configs/eosat1/`) stay authoritative; this file
fixes the values and positions that several volumes need and that the configs do not settle, so the
volumes agree with each other. Every line is an editorial default **pending the author's confirmation**
(marked AUTHOR TBC). Drafting agents: use these values and cite this file; do not invent alternatives.
A volume that finds a reason to differ records it in its CHANGES file and leaves the value as here.

## Programme and launch

| Item | Series value | Basis | Volumes |
|---|---|---|---|
| Design life | 3 years (sizing case at EOL) | `subsystems/eps.yaml design_life_years: 3.0` | all |
| Reference launch | SpaceX Transporter-class rideshare, EXOpod Nova 6UXL dispenser slot | S1, V1, V2 plans agree; open user guide v11 and EXOpod manual | S1, V1, V2, D2, L1 |
| Mass status | 12.378 kg wet (12.0 kg dry allocation + 0.378 kg iodine) exceeds the CDS 6U 12.00 kg figure by 0.378 kg; within the 6UXL slot limit (3.622 kg margin). Taught as a real waiver/allocation case, not hidden. Before 4 Dec 2026: 12.40 kg with the LMP-103S module | `prop.yaml` | D2, S1, V1, V2 |
| Unallocated mass | 1.10 kg against the 12.0 kg dry allocation: the 0.77 kg of harness, fasteners, brackets and margin not modelled thermally (node masses 11.23 kg with the former 1.15 kg module), plus the 0.33 kg the iodine unit (about 0.82 kg dry) saves, which `prop.yaml` holds as unallocated margin (as-built 11.67 kg). Taught as a mass-accounting finding | `tcs.yaml`, `prop.yaml` | D2, S1, S2, V1 |
| Propulsion | NPT30-I2-class iodine gridded-ion thruster since 4 Dec 2026 (replaces the LMP-103S/ADN monopropellant module, a Canadian controlled good): 0.80 mN at 60 W (N1), Isp 1165 s, 0.378 kg solid iodine (19 g unusable), 1.2 kg wet, 96 × 96 × 113 mm; 20-min arcs, one per orbit; capability 354.3 m/s against 65.76 m/s required; disposal 34.32 m/s impulsive = 35.60 m/s as 459 arcs over 30.1 days; reserve 40 m/s, 170 h, 500 starts; 82 W `prop` line, 4.0 A trip; disturbance torque 4.0 µN·m; no pressure vessel or pressurant (hazardous-material declaration of 0.378 kg iodine instead). Open flags: module temperature 50.6 °C vs +50 °C (S5-DR-18, S2); 113 mm unit in the 100 mm body X (S1-DR-11, V2-DR-20); 24 AWG line (three paralleled pairs) and PDM J1 at 1.19 of rating (S3-DR-27, D4-DR-16); 848 starts vs 109 qualified, life test 1272 cycles (S5-DR-16); CAM commit point about one orbit earlier (S5-DR-19); stated supply range 12 to 28 V on a bus of 24.0 to 33.6 V (design-review finding, owner S5 with S3; D2-DR-21, D4-DR-17; no design fix); S4-DR-05 closed. Books keep the former module only as labelled worked examples, with values held as constants | `prop.yaml`; `docs/compliance/EOSAT1_IODINE_BASELINE.md`; S5 | all, owner S5 |
| Launch environment | Random MPE 5.57 grms (SpaceX guide); protoflight random 8.19 grms; quasi-static design loads 10 g axial, 17 g lateral (S1 X-ext) | S1/V1 computations agree | S1, V1, V2 |
| Model philosophy | Protoflight model (PFM) plus engineering model for avionics; no separate QM | V1 extension | V1, S1, S2, D2, D4 |
| Inhibit chain | Three separation switches on the −Z rail feet, actuated by the dispenser: SW-A and SW-B in series in the positive line downstream of the battery and array junction, SW-C in the common return (ground leg); RBF pin in series with all three. The software timer is not counted | V2 extension X2 and its refinement (V2-DR-12); owner ruling of 15 Dec 2026 | V2, D4, S3, V1, D2 |

## Orbit and environment

| Item | Series value | Basis | Volumes |
|---|---|---|---|
| Altitude | 513 km as stated in the configs; volumes using SGP4 note that the TLE's mean altitude on WGS-84 is 505.8 km and explain the difference once (D3 owns the explanation) | c2o_core and D3 finding | all |
| Drag area | The configured 0.07 m² is below the body ram face (0.0827 m²). Volumes present this as a design-review finding; S5 owns the corrected value (orbit-average with Sun-tracking wings) and the Δv consequence; L2 and D3 cite S5 | S5, L2, D3 plans | S5, L2, D3, D2 |
| Radiation shielding for RHA | 2.5 mm Al-equivalent minimum around the avionics (D3 X-1); D4 and S6 show sensitivity at 1, 2.5 and 4 mm. D3-DR-02 is open against the value: the ±X panels give 1.88 mm. D3 computes 6.82 krad(Si) in three years behind 2.5 mm (solid sphere) and 2.91 krad(Si) at the OBC by sector analysis; D4 uses these | D3 | D3, D4, S6, S7 |
| Solar activity cases | F10.7 = 70, 140, 200 (D3) | D3 | D3, S5, L2 |

## Power, thermal and grounding

| Item | Series value | Basis | Volumes |
|---|---|---|---|
| Battery energy | 8S-1P pack of 18650 lithium-ion cells, 24.0 to 33.6 V, 28.8 V nominal. Budgets use the configured 100 Wh. By S3's arithmetic the nameplate is 3.5 Ah × 3.6 V × 8 = 100.8 Wh, 0.8 Wh above the 100 Wh figure of the 6U CubeSat specification. The excess is taught as a design-review finding (owner S3; D4-DR-19, V1, V2): the clause must be read in the specification and the position confirmed with the launch provider. The battery is not changed. The configuration comments give 3 Ah in one line and 3.5 Ah in another; this is listed for the author and not resolved here | `subsystems/eps.yaml battery.capacity_wh: 100.0`; S3 Chapter 6; owner ruling of 15 Dec 2026 | S3, D4, V1, V2, D2 |
| Stack conductance | 0.6 W/K between the OBC and the structure, as configured, and kept. Measured values for bolted CubeSat stack joints are far lower: 0.0125 to 0.05 W/K per corner path. The gap is a design-review finding (owner S2; cited by S6, D2 as D2-DR-23, D3, D4); the configured value is an assumption until a thermal balance or joint test measures it | `subsystems/tcs.yaml conductance_w_per_k: obc: 0.6`; measured range from the GenCube research file on thermal, grounding and EMC (to be confirmed against the cited papers when S2 takes the finding) | S2, S6, D2, D3, D4 |
| Grounding | The configuration does not define a grounding scheme. Series position: the power return is tied to structure at one point (the star point at the PDM); every bought board's tie between its mounting holes and its 0 V (hard tie, resistor-capacitor tie or open) is recorded from the option sheet and measured at incoming inspection; the return-leg inhibit SW-C sits on the battery side of the star point. S3 owns the scheme, V1 the isolation and bonding tests, D4 the record | No configuration value; D4 §13.8 and §15.5.1; D3 §9.4.3 | S3, V1, D4, D3, D2 |

## Avionics

| Item | Series value | Basis | Volumes |
|---|---|---|---|
| OBC processor | GR712RC-class dual-core LEON3FT at 80 MHz (S6 E1, S7 E-2, D3) as a stated extension | three plans agree | S6, S7, D3, D4 |
| Watchdog | 30 s (config); the manual's 10 s is a documented config/manual mismatch | `obdh.yaml` | S6, S7, O1 |
| Clock drift | 12 ppm (≈1.04 s/day) per config; the manual's "<1 ms/day" is a documented mismatch | `obdh.yaml` | S6, S7 |
| Simulator SEU rate | Treated as a training acceleration, stated as such; physical rate estimated by D3 | S6/S7/D3 | D3, S6, S7 |

## Spacecraft-level findings shared across volumes

Volumes may teach these as design-review findings (owner volume in brackets); do not "fix" them in the text:
the shorted-battery-cell case (S3), the array string voltage vs bus voltage (S3), missing deployed-wing
inertia (S4 owns E1 value, S1 uses it), OBC red-high limit above the part rating (S2), imager survival in
the cold load-shed case (S2), the S-band PFD exceeding ITU Article 21 limits at nominal power (L1, S8),
the UHF beacon band (L1, S8), the first transmission before the CDS 45-minute rule (V2, V1),
the thruster's stated 12 to 28 V supply range on the 24.0 to 33.6 V bus (S5 with S3; D2-DR-21, D4-DR-17),
the S-band transceiver's stated 11 to 28 V supply range on the same bus (S8 with S3; D2-DR-22, D4-DR-18),
the 0.8 Wh by which the battery nameplate exceeds the 100 Wh figure of the 6U specification (S3; D4-DR-19, V1, V2),
the 0.6 W/K stack conductance against measured joint values (S2; S6, D2-DR-23, D3, D4).

## The buildable example

A second, buildable example built with GenCube is planned. EOSAT-1 remains the teaching example of every volume.

## Legal notice

This register mentions controlled goods and licensing positions. Every volume carries the series legal
notice in its front matter (`DRAFTING_BRIEF.md` section 7); the same caution applies to this file.

## Finding identifiers

Each volume numbers its own findings `<VOL>-DR-nn` (for example `S3-DR-07`); cross-volume references use
that full form.
