# SOURCES_ch11 — additions for Chapter 11 (and Chapter 10)

No new references. Two existing entries were re-read on 2026-12-01 (WebFetch of the document) and their *Supports*
column should be extended as below when the editor merges.

| Key | Citation | URL | Access | Checked | Supports (addition) |
|---|---|---|---|---|---|
| ECSS-E-ST-33-01 | ECSS, *Space engineering — Mechanisms*, ECSS-E-ST-33-01C Rev.2, 1 March 2019. | https://ecss.nl/wp-content/uploads/2019/05/ECSS-E-ST-33-01C-Rev.2(1March2019).pdf | Open | 2026-12-01 | Symbols of clause 4.7.5.3.1d: I inertial, S spring, HM magnetic, FR friction, HY hysteresis, HA harness/other, HD adhesion; T_D inertial resistance from the customer's worst-case acceleration; T_L deliverable output torque. Table 4-2 measured factors 1.1 (I, S, HM), 1.5 (FR, HY, HA), 3 (HD). Clause 4.7.5.3.1a/b (whole life, full travel, worst case incl. vacuum, temperature, zero g); 4.7.5.3.2f (spring redundancy); 4.7.5.4.3d, i (latch capture range, latch shock by analysis or test); 4.7.5.4.4c, f (end stops); 4.7.5.4.12a–e (redundant release actuators or duplicated heaters and supplies; cut elements verified by test; debris contained); 4.8.3.3.5 (release and end shocks tested). The PDF text extraction garbles the T_min equation; the form used (2 × factored sum + 1.25 T_D + T_L) agrees with SOURCES.md and should be checked against the typeset clause before print. Ch. 11. |
| EXOPOD-NOVA | Exolaunch GmbH, *EXOpod Nova User Manual*, Revision 1.2, June 2024. | https://exolaunch.com/documents/EXOpod_Nova_User_Manual_June_2024.pdf | Open | 2026-12-01 | §2.3 Table 1: maximum protrusion from rail 39.5 mm (X direction, 6U/6UXL column); 25.0 mm listed for the Y direction (column placement unclear in the extracted text; confirm in the typeset table or the mission ICD); 2 tuna cans for 6U/6UXL. §2.5: tip-off rates expected below 10 °/s in all axes; separation half-cone ±7.5°. Ch. 11 (MEC-08, WE 11.5). |

Software note for Chapter 10 (not a reference change): the analyses were run with CalculiX ccx 2.21 (Ubuntu
`calculix-ccx` package) and Gmsh 4.15.2 (PyPI `gmsh`); the chapter cites the ccx 2.24 manual (CCX-2.24), whose
keywords used here (`*SHELL SECTION`, `*BEAM SECTION`, `*MASS`, `*SPRING` with `SPRING2`, `*RIGID BODY`, `*FREQUENCY`,
`*STATIC`, `*DLOAD ... GRAV` with `OP=NEW`, `*NODE FILE, OUTPUT=2D`, `*EL PRINT` S and ELSE) are unchanged.
