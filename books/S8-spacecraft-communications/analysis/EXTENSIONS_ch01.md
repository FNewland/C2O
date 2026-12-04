# S8 Chapter 1 — Proposed EOSAT-1 extensions

Format as `EOSAT1_EXTENSIONS.md`. Provisional ID; the editor assigns the final E-number.

| ID | Item | Proposed value | Reasoning | Source | Consistency check with the configs |
|---|---|---|---|---|---|
| E-ch01-1 | RF margin policy | (1) ≥ 3 dB margin after stacking all adverse tolerances, at the 5° mask, at the lowest-G/T station; (2) telemetry links mean − 2σ > 0 dB and telecommand link mean − 3σ > 0 dB by the design-control-table method; (3) rungs used only above a ground-policy elevation (HIGH, 10°) assessed at that elevation for operational margin and at 5° for information. | Chapter 1 needs a stated policy to write RF-07 and RF-16, and Chapter 3 applies it. The statistical criterion is the JPL design-control-table practice; the 3 dB worst-case floor is common small-spacecraft practice and sits above O1's operational thresholds (3 dB to start, 2 dB to continue). | YUEN82 §1.3.2.3 (n = 3 command, n = 2 telemetry); O1 Chapter 10. | No config change. All EOSAT-1 links meet it with > 20 dB to spare (NUMBERS_ch03.md). Flag D2 (margin policy owner). |
