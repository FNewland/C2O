# EOSAT-1 protoflight model, design baseline at CDR, iodine thruster

## BOM summary by level-1 assembly

| PN | CI | Name | Qty | Mass (kg) | Cost (kCAD) | Items |
|---|---|---|---|---|---|---|
| EO1-1100 | 1100 | Structure and mechanisms | 1 | 4.500 | 20.0 | 15 |
| EO1-1200 | 1200 | Electrical power subsystem | 1 | 2.740 | 110.0 | 3 |
| EO1-1300 | 1300 | Data handling subsystem | 1 | 0.350 | 38.0 | 3 |
| EO1-1400 | 1400 | AOCS suite | 1 | 0.900 | 185.0 | 6 |
| EO1-1500 | 1500 | TT&C subsystem | 1 | 0.300 | 71.0 | 3 |
| EO1-1600 | 1600 | Thermal control hardware | 1 | 0.000 | 8.0 | 3 |
| EO1-1190 | 1190 | Main harness | 1 | 0.190 | 12.0 | 11 |
| EO1-1800 | 1800 | Payload | 1 | 1.100 | 300.0 | 2 |
| EO1-1700 | 1700 | Propulsion subsystem | 1 | 0.820 | 200.0 | 2 |
| EO1-1990 |  | Unallocated dry mass (UHF beacon and antenna, GPS, magnetometer, thruster bed, fasteners, balance mass) | 1 | 1.100 | 0.0 | 1 |

## Configuration item data list (CIDL)

| CI | PN | Rev. | Name | Level | Qty |
|---|---|---|---|---|---|
| 1000-PFM | EO1-1000 | - | EOSAT-1 space segment | 0 | 1 |
| 1100-PFM | EO1-1100 | - | Structure and mechanisms | 1 | 1 |
| 1110-PFM | EO1-1110-001 | A | 6U primary structure (frame, rails, decks, brackets) | 2 | 1 |
| 1120-PFM | EO1-1120 | - | Body panel set | 2 | 1 |
| 1140-PFM | EO1-1140 | A | Separation-switch and RBF board (SW-A, SW-B, SW-C of V2 X2) | 2 | 1 |
| 1200-PFM | EO1-1200 | - | Electrical power subsystem | 1 | 1 |
| 1210-PFM | EO1-1210-001 | A | Deployable solar wing, 6U double-deployable, with HDRM and SADA interface | 2 | 2 |
| 1230-PFM | EO1-1230-001 | A | Battery pack 100 Wh 8S1P (BPX class) with Al bracket | 2 | 1 |
| 1300-PFM | EO1-1300 | - | Data handling subsystem | 1 | 1 |
| 1310-PFM | EO1-1310-001 | A | Avionics stack (OBC pair, PCDU boards, stack hardware) | 2 | 1 |
| 1330-PFM | EO1-1330-001 | 1.0.0 | Flight software (CSCI) | 2 | 1 |
| 1400-PFM | EO1-1400 | - | AOCS suite | 1 | 1 |
| 1410-PFM | EO1-1410-001 | A | Reaction wheel, RW-0.03 class | 2 | 4 |
| 1420-PFM | EO1-1420-001 | A | Star tracker, NST class | 2 | 2 |
| 1430-PFM | EO1-1430-001 | A | Gyro / IMU | 2 | 1 |
| 1450-PFM | EO1-1450-001 | A | Magnetorquer rod, NCTR-M016 class | 2 | 3 |
| 1470-PFM | EO1-1470-001 | A | Coarse Sun sensor | 2 | 6 |
| 1500-PFM | EO1-1500 | - | TT&C subsystem | 1 | 1 |
| 1510-PFM | EO1-1510-001 | A | S-band transceiver pair with two patch antennas | 2 | 1 |
| 1530-PFM | EO1-1530-001 | A | UHF beacon with tape-spring dipole | 2 | 1 |
| 1600-PFM | EO1-1600 | - | Thermal control hardware | 1 | 1 |
| 1190-PFM | EO1-1190 | A | Main harness | 1 | 1 |
| 1800-PFM | EO1-1800 | - | Payload | 1 | 1 |
| 1810-PFM | EO1-1810-001 | A | Imager, 8192-px pushbroom (TriScape100 envelope, custom optics), with FPA cooler | 2 | 1 |
| 1700-PFM | EO1-1700 | - | Propulsion subsystem | 1 | 1 |
| 1710-PFM | EO1-1710-001 | A | Iodine gridded-ion thruster unit (NPT30-I2 class), dry, with PPU and two neutralisers | 2 | 1 |

## Checks

- **pass** BOM structure: 49 lines, 51 part numbers, no structural error
- **pass** mass roll-up routes agree (tree and flat): tree 12.000000 kg, flat 12.000000 kg
- **pass** mass within allocation: 12.000 kg vs 12.000 kg (CDS Rev 14.1 Table 1 6U typical maximum (D2 X-02, SR-MASS-001); dry BOM; the thruster unit arrives loaded with 0.378 kg of solid iodine, booked outside the dry BOM); margin -0.000 kg
