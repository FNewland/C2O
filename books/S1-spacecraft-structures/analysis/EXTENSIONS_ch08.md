# S1 Chapter 8 — proposed EOSAT-1 extensions

| ID | Quantity | Proposed value | Reasoning | Status |
|---|---|---|---|---|
| S1-X8-01 | Deployed wing hinge-line stiffness (latched) | 5 N·m/rad per hinge line (root and mid-wing), to be measured on the engineering model | Gives deployed wing modes of 1.36 and 9.04 Hz (cantilever from a fixed body), above the E-07(c) 1 Hz goal; 2.71 N·m/rad would give exactly 1 Hz (NUMBERS_ch08 N8.31–N8.32). S4 owns the requirement; Chapter 11 designs the latch | Proposed |
| S1-X8-02 | Frequency allocation (stowed, fixed base) | Spacecraft ≥ 40 Hz req., ≥ 100 Hz goal (E-07); bare box ≥ 200 Hz; stowed wing ≥ 100 Hz; imager on bracket and deck ≥ 300 Hz (bracket alone ≥ 384.7 Hz); propulsion module ≥ 200 Hz; OBC boards ≥ 200 Hz (requirement on the bought board as mounted; centre standoff only on a project-designed board; S1-DR-12) | Octave rule applied to the 100 Hz goal, with the wing given its own allocation justified by the coupled model (first mode 122.5 Hz) | Proposed |
