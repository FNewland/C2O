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
| Propulsion | NPT30-I2-class iodine gridded-ion thruster since 4 Dec 2026 (replaces the LMP-103S/ADN monopropellant module, a Canadian controlled good): 0.80 mN at 60 W (N1), Isp 1165 s, 0.378 kg solid iodine (19 g unusable), 1.2 kg wet, 96 × 96 × 113 mm; 20-min arcs, one per orbit; capability 354.3 m/s against 65.76 m/s required; disposal 34.32 m/s impulsive = 35.60 m/s as 459 arcs over 30.1 days; reserve 40 m/s, 170 h, 500 starts; 82 W `prop` line, 4.0 A trip; disturbance torque 4.0 µN·m; no pressure vessel or pressurant (hazardous-material declaration of 0.378 kg iodine instead). Open flags: module temperature 50.6 °C vs +50 °C (S5-DR-18, S2); 113 mm unit in the 100 mm body X (S1-DR-11, V2-DR-20); 24 AWG line (three paralleled pairs) and PDM J1 at 1.19 of rating (S3-DR-27, D4-DR-16); 848 starts vs 109 qualified, life test 1272 cycles (S5-DR-16); CAM commit point about one orbit earlier (S5-DR-19); S4-DR-05 closed. Books keep the former module only as labelled worked examples, with values held as constants | `prop.yaml`; `docs/compliance/EOSAT1_IODINE_BASELINE.md`; S5 | all, owner S5 |
| Launch environment | Random MPE 5.57 grms (SpaceX guide); protoflight random 8.19 grms; quasi-static design loads 10 g axial, 17 g lateral (S1 X-ext) | S1/V1 computations agree | S1, V1, V2 |
| Model philosophy | Protoflight model (PFM) plus engineering model for avionics; no separate QM | V1 extension | V1, S1, S2, D2, D4 |

## Orbit and environment

| Item | Series value | Basis | Volumes |
|---|---|---|---|
| Altitude | 513 km as stated in the configs; volumes using SGP4 note that the TLE's mean altitude on WGS-84 is 505.8 km and explain the difference once (D3 owns the explanation) | c2o_core and D3 finding | all |
| Drag area | The configured 0.07 m² is below the body ram face (0.0827 m²). Volumes present this as a design-review finding; S5 owns the corrected value (orbit-average with Sun-tracking wings) and the Δv consequence; L2 and D3 cite S5 | S5, L2, D3 plans | S5, L2, D3, D2 |
| Radiation shielding for RHA | 2.5 mm Al-equivalent minimum around the avionics (D3 X-1); D4 and S6 show sensitivity at 1, 2.5 and 4 mm | D3 | D3, D4, S6, S7 |
| Solar activity cases | F10.7 = 70, 140, 200 (D3) | D3 | D3, S5, L2 |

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
the UHF beacon band (L1, S8), the first transmission before the CDS 45-minute rule (V2, V1).

## Finding identifiers

Each volume numbers its own findings `<VOL>-DR-nn` (for example `S3-DR-07`); cross-volume references use
that full form.
