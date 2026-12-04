# S1 Chapter 5 — proposed EOSAT-1 extensions

For the editor to merge into `EOSAT1_EXTENSIONS.md`. Marked `[EXTENSION S1-X5-nn]` in the chapter. None contradicts a
configured value.

| ID | Quantity | Proposed value | Reasoning | Status |
|---|---|---|---|---|
| S1-X5-01 | Generic 6U frame (answers PLAN open question 6 provisionally with an open parametric model) | Four corner rails, Al 7075-T7351 equal angles 8.5 × 8.5 × 2.0 mm, hard anodised contact faces (E-09); skeletonised side walls 1.0 mm, 40 % effective shear stiffness; transverse ribs at the deck stations every 122 mm (1U pitch) | Needs no vendor drawing; reproduces a first lateral box mode of 290.5 Hz fixed / 209.8 Hz pinned (NUMBERS_ch05 N5.20), consistent with E-07; rail outer size consistent with the CDS envelope and the 6.5 × 6.5 mm rail-end contact of H6.7. The 40 % wall shear effectiveness is an assumption that Chapter 10's shell model should replace | Proposed |
| S1-X5-02 | Propulsion-module mount | 6061-T6 mounting plate on four tubular struts, 8 mm OD × 1.0 mm wall, 30 mm long, on a 70 mm square; module centroid 50 mm above the strut tops | Gives 462.5 Hz lateral (N5.36), more than an octave above the 100 Hz goal, MoS_y +3.88 at 17 g; leaves space for feed line and nozzle path to −X (`geometry.yaml` thruster). Replace with the module supplier's interface drawing when available | Proposed |

Materials note (Chapters 5–8): the scripts use typical room-temperature properties held in `analysis/ch05_common.py`
(7075-T7351 435/505 MPa; 6061-T6 276/310 MPa; A286 class 1100 MPa with 880 MPa typical yield; FR-4 per E-06; 5052
honeycomb 3.2 mm cell, about 50 kg/m³, G_c 0.15 GPa, τ 0.90 MPa, E_c 0.60 GPa). NUMBERS H6.7 used 503 MPa for 7075-T6. The
editor should reconcile these with Appendix A (Chapter 3 agent) so the volume uses one table.
