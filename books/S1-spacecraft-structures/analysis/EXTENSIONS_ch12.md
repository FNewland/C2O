# S1 — EOSAT-1 extensions proposed in Chapter 12

For the editor to merge into `EOSAT1_EXTENSIONS.md` (IDs provisional; the editor assigns the next E-nn).

| ID | Quantity | Proposed value | Status |
|---|---|---|---|
| E-C12-1 | Maximum design pressure (MDP) of the propellant tank | 26.0 bar | Proposed |
| E-C12-2 | Imager bracket standoff for thermo-elastic estimates | 20 mm standoff between the −Z deck and the imager mounting face | Proposed (assumed) |

## E-C12-1 Tank MDP

**Proposed value.** MDP = 26.0 bar for the EOSAT-1 propellant tank and its pressurised lines.

**Reasoning.** The tank is a blowdown tank with no regulator (`prop.yaml`), so its highest pressure is the loaded tank at
its hottest. Loading at 20 °C and a 50 °C maximum non-operating temperature [ASSUMPTION, S2 to confirm] give 24.25 bar
(gas only) and 24.76 bar with a liquid expansion coefficient of 0.5 × 10⁻³ K⁻¹ [ASSUMPTION]. The mission control system's
alarm band on `prop.tank_pressure` (0x0B01) is 4–26 bar (`monitoring/s12_definitions.yaml`), so the operators already treat
26 bar as the upper credible value; the MDP is set equal to it and envelopes the hot case by 5 %.

**Consequences.** Proof 32.5 bar, design burst 39.0 bar (ECSS-E-ST-32-02C Rev.2 Table 4-1, metallic PV 1.25/1.5); lines
under 38 mm 39.0/104.0 bar. The 24 bar warning limit lies below the 50 °C hot case; S2 and O1 to confirm.

**Sources.** ECSS-E-ST-32-02; `prop.yaml`; `monitoring/s12_definitions.yaml`.

## E-C12-2 Imager bracket standoff

**Proposed value.** 20 mm between the top of the −Z deck and the imager's mounting face.

**Reasoning.** E-13 fixes the material (6061-T6) and the fasteners, Chapter 7 the 70 mm bolt square and the two dowel pins
(S1-X7-01), and Chapter 6 the 12 mm ribbed deck; none fixes the bracket's height, which Chapter 12 needs for the
thermo-elastic tilt. 20 mm leaves room for the dowel pins and the bolt heads under the imager flange.
