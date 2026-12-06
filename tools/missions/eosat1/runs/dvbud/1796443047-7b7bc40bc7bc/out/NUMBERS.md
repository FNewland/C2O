| Label | Value | Unit | Kind | Tool | Version | Inputs SHA-256 | Date | Check |
|---|---|---|---|---|---|---|---|---|
| dv line: Drag make-up, 2 years | 15.1138 | m/s | calculated | c2o_dvbud | 0.1.0 | a63d4df2ad99 | 2026-12-05 | rho 6.45e-13 kg/m3, B 77.9 kg/m2, 7.557 m/s per yr x 2 yr |
| dv line: SMA/LTAN biasing | 3 | m/s | assumed | c2o_dvbud | 0.1.0 | a63d4df2ad99 | 2026-12-05 | given ([ASSUMPTION: allocation given in the case file]) |
| dv line: Collision avoidance (6 events) | 0.6 | m/s | assumed | c2o_dvbud | 0.1.0 | a63d4df2ad99 | 2026-12-05 | given, 0.1 m/s x 6 events ([ASSUMPTION: allocation given in the case file]) |
| dv line: Commissioning and calibration | 1 | m/s | assumed | c2o_dvbud | 0.1.0 | a63d4df2ad99 | 2026-12-05 | given ([ASSUMPTION: allocation given in the case file]) |
| dv line: Eccentricity control (1.5 / 0.928 arc efficiency) | 1.6165 | m/s | assumed | c2o_dvbud | 0.1.0 | a63d4df2ad99 | 2026-12-05 | given ([ASSUMPTION: allocation given in the case file]) |
| dv line: End-of-life disposal 513 -> 390 km perigee | 34.3204 | m/s | calculated | c2o_dvbud | 0.1.0 | a63d4df2ad99 | 2026-12-05 | vis-viva, 513 km -> perigee 390 km (linear form 33.937 m/s) |
| dv subtotal | 55.6507 | m/s | calculated | c2o_dvbud | 0.1.0 | a63d4df2ad99 | 2026-12-05 | sum of lines |
| dv total with margins | 64.2765 | m/s | calculated | c2o_dvbud | 0.1.0 | a63d4df2ad99 | 2026-12-05 | subtotal x 1.1550 |
| dv capability (mean_isp) | 354.328 | m/s | calculated | c2o_dvbud | 0.1.0 | a63d4df2ad99 | 2026-12-05 | mean-Isp rocket equation |
| dv capability (blowdown) | 354.328 | m/s | estimated | c2o_dvbud | 0.1.0 | a63d4df2ad99 | 2026-12-05 | blow-down quadrature (engineering estimate: blow-down model checked against prop.yaml only) |
| dv capability (blowdown_floor) | 336.253 | m/s | estimated | c2o_dvbud | 0.1.0 | a63d4df2ad99 | 2026-12-05 | blow-down quadrature (engineering estimate: blow-down model checked against prop.yaml only) |
| propellant left after the budget | 0.308556 | kg | calculated | c2o_dvbud | 0.1.0 | a63d4df2ad99 | 2026-12-05 | burns in mission order |
