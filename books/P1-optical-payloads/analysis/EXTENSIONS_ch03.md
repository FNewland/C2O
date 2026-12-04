# P1 Chapter 3 — EOSAT-1 values introduced (for the editor)

Refinements of existing extensions; no new IDs.

| ID | Refinement | Value | Where argued |
|---|---|---|---|
| X-01 | Paraxial layout behind the refractive form | Two positive groups, f1 = 120 mm, f2 = 60 mm, 94.79 mm apart, stop 34.79 mm behind group 1 at the front focal plane of group 2 (image-space telecentric); BFD 17.75 mm; track 112.5 mm; clear apertures 56.3 / 51.4 mm; stop Ø 21.4 mm for a 30.2 mm entrance pupil | Ch. 3 §3.2, Fig. 3.1; `ch03_first_order.py` |
| X-01 | Chief-ray angle requirement on the lens | ≤ 5° over the field (665 nm filter shift ≤ 1.91 nm over the F/2.8 cone with n* = 2.0) | Ch. 3 §3.2.3, Table 3.2 |
| X-01 | Trade record | R 4.10, C 2.95, T 2.95; R wins under all ±20 % weight changes | Ch. 3 §3.4, `ch03_trade.py` |
| X-02 | Lower bound on N from PLR-06 | N ≥ 2.65 at 4.098 ms (Ltyp(560) at half full well) | Ch. 3 §3.5, `ch03_fnumber_trade.py` |

Assumptions used (P1-internal): interference-filter effective index n* = 2.0 (Ch. 8 replaces with the vendor
value); last-element-to-image distance 20 mm; Cassegrain comparison with an F/1 primary and the image 15 mm
behind the primary vertex.
