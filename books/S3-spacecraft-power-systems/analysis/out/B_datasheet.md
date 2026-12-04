| Group | Quantity | Value | Source |
|---|---|---|---|
| Orbit | Mean motion; inclination | 15.24 rev/day; 97.39° | orbit.yaml `tle_line2` |
| Orbit | Period | 94.49 min | NUMBERS H1.1 |
| Orbit | LTAN | 10.02 h | NUMBERS H1.3 |
| Orbit | Magnitude of β over a year (sign) | 20.6–30.7° (negative) | NUMBERS H1.4–H1.5 |
| Orbit | Eclipse fraction; duration | 0.358–0.370; 33.8–34.9 min | NUMBERS H1.6–H1.7 |
| Array | Body cell areas +X, −X, +Y, −Y, +Z, −Z | 0.060, 0.060, 0.030, 0.030, 0.018, 0.000 m² | eps.yaml `solar_panels` |
| Array | Wing cell area (each); drive | 0.120 m²; single axis about body Y, 1.0°/s | eps.yaml `solar_panels` |
| Array | Cell | AZUR Space 3G30-Advanced TJ, η 29.5 %, Voc 2.700 V, Vmp 2.411 V, Jsc 17.2, Jmp 16.71 mA/cm² (AM0, 28 °C) | EXT-S3-01 [SoA2026] |
| Array | Cell efficiency (config) | 0.295 | eps.yaml `cell_efficiency` |
| Array | Cell area; temperature coefficients | 30.18 cm²; dVmp/dT −6.2 mV/K, dVoc/dT −6.0 mV/K, dJ/dT +0.010 mA/cm²/K | EXT-S3-02, EXT-S3-09 [ASSUMPTION] |
| Array | Loss stack | inherent 0.85, temperature -0.0020 /K from 28 °C at 65 °C, MPPT 0.97, harness 0.95 | eps.yaml `array_losses`; eps_basic (MPPT) |
| Array | Ageing | 2.75 %/yr linear; factor 0.9175 at 3 years | eps.yaml; NUMBERS H2.2 |
| Array | K (plane-of-array constant) BOL / EOL | 291.2 / 267.2 W/m² | NUMBERS H2.1, H2.3 |
| Array | Strings | wings 2 × 18 cells each; ±X 18 cells; ±Y 9 cells; +Z 5 cells; −Z none | EXT-S3-03, EXT-S3-10 |
| Array | 18-cell string Vmp: 28 °C BOL / 65 °C BOL / 65 °C EOL | 43.40 / 39.15 / 37.02 V | ch05 N5.6 |
| Array | 18-cell string Voc at −60 °C | 58.1 V | ch05 N5.10 (EXT-S3-07) |
| Array | Wing pair at normal incidence BOL | 69.9 W | NUMBERS H3.5 |
| Array | Orbit-average generation, worst β: BOL / EOL | 49.8 / 45.7 W | NUMBERS H3.1–H3.2 (simulator 49.1 / 45.1 W) |
| Array | Orbit-average generation, longest eclipse: BOL / EOL | 52.0 / 47.7 W | NUMBERS H3.3–H3.4 |
| Array | Wing assembly mass | 1.07 kg each | manual 01_eps.md |
| Battery | Reference part | GomSpace NanoPower BPX 8S-1P, 18650 Li-ion, about 0.5 kg | eps.yaml; manual 01_eps.md [GS-BPX] |
| Battery | Nameplate; nominal voltage | 100 Wh; 28.8 V | eps.yaml `battery` |
| Battery | OCV model (simulator) | linear 24.0–33.6 V | eps.yaml `battery` |
| Battery | Series resistance (simulator / book) | 0.05 Ω / 0.32 Ω (0.32–0.82 Ω range) | eps.yaml; EXT-S3-05; finding F2 |
| Battery | Charge efficiency; CV taper start | 0.94; 90 % SoC | eps.yaml `battery` |
| Battery | Datasheet window; charge limits | 23.6–32.0 V (87 Wh); 0–45 °C, 3.4 A; EOCV 4.0 V/cell recommended, 4.2 V absolute | EXT-S3-04 [GS-BPX] |
| Battery | Cell | 3.6 V nominal, 3500 mAh to 2.5 V, 3100 mAh to 2.95 V at 1.5 A, < 40 mΩ at 1 kHz | [GS-cell] |
| Battery | Heater; thermostat | 8 W; on 5 °C / off 10 °C | tcs.yaml `heaters` (datasheet 6 W, finding F5) |
| Battery | Thermal node capacitance | 540 J/K | tcs.yaml `network` |
| Battery | Eclipse energy and DoD, longest eclipse | 13.3 Wh; 13.3 % | NUMBERS H5.1–H5.2 |
| Battery | Cycles per year; 3-year need | 5566; 16 699 | NUMBERS H5.4; ch06 N6.23 |
| Battery | Governing sizing case | 96.3 Wh (cycle life with 20 % fade) | ch07 N7.11 |
| Bus | Type; window | battery-clamped, series buck MPPT (proposed); 24.0–33.6 V, capped at 33.4 V in the simulator | ch08 proposal; eps_basic `BUS_CAP_V` |
| Protection | Voltage ladder | UV 28.4 V, EPS safe 27.7 V, AOCS safe 26.1 V, cascade 25.9 V, OV 34.0 V | simulation.yaml `eps.bus_protection` |
| Protection | Load-shed order and levels | payload 28.4 V, fpa_cooler 27.8 V, ttc_tx 27.2 V, aocs_wheels 26.5 V, prop 26.1 V; restore +0.5 V | simulation.yaml `eps.load_shed` |
| Protection | Over-current trips | obc 2.0 A, ttc_rx 0.3 A, ttc_tx 1.0 A, payload 2.5 A, fpa_cooler 1.0 A, htr_bat 0.5 A, htr_obc 0.3 A, aocs_wheels 0.8 A, prop 0.8 A; 50 ms | simulation.yaml `eps.overcurrent` (see finding F12) |
| Distribution | Lines | obc, ttc_rx (unswitched); ttc_tx, payload, fpa_cooler, htr_bat, htr_obc, aocs_wheels, prop (switched, off at power-up) | eps.yaml `power_lines` |
| Loads | Unit powers | OBC + PDU 6 W; receivers 1.5 W; TX 5 / 11 W; payload 2.4 / 5.5 W; FPA cooler 15 W | eps.yaml |
| Loads | AOCS by mode | COARSE_SUN 4, NOMINAL 9, FINE_POINT 15 W | aocs.yaml `control.modes` |
| Budget | Nominal orbit-average load | 22.9 W | NUMBERS H4.3 |
| Budget | Energy margin per orbit, EOL worst β | 35.9 Wh; GSFC margin 49.9 % | NUMBERS H6.1, H6.3 |
| Budget | Sustainable imaging duty (ratio 1.10, EOL worst β) | 77 % (thermal limit 32 % binds first) | ch12 N12.16; planner |
