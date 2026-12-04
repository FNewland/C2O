# EXTENSIONS_ch11 — values Chapter 11 adds to EOSAT-1

All are design values with stated assumptions, consistent with E-06, E-11 and the Chapter 6 hold-down grid; none
changes a configured value.

| ID | Quantity | Proposed value | Reasoning | Status |
|---|---|---|---|---|
| S1-X11-01 | Wing hinge springs | Two helical torsion springs per hinge line, 302 stainless, d 1.0 mm, D 8 mm; root N = 8 with 50° preload; fold N = 16 with 80° preload; travel 90° root, 180° fold | ECSS-E-ST-33-01 motorisation with theoretical factors: margins +0.20 / +0.16; wire stress MoS +0.10 / +0.19 (WE 11.1). Resistive torques assumed; replace by EM measurements | Proposed |
| S1-X11-02 | Hold-down | Twelve points per wing (Ch. 6 grid): two hinges, ten snubbers on a laced UHMWPE line; clamp ≥ 103.9 N per snubber (164.6 N if Q = 25) | Random 3σ point loads of WE 9.2 govern over 17 g QS (WE 11.2) | Proposed |
| S1-X11-03 | Burn-wire release | Two Ni80Cr20 heaters per line, 0.25 mm × 10 mm (0.224 Ω), independent constant-current drivers at 1.5 A, firing pulse 5 s; predicted cut 0.87 s at 250 °C | ECSS-E-ST-33-01 4.7.5.4.12 redundancy; current limiting required (bus would drive 107–150 A) | Proposed; cut temperature and time to be confirmed in vacuum |
| S1-X11-04 | Fold latch | Design open: fold latch absorbs 0.56 J; Ch. 8's 5 N·m/rad latched stiffness gives 27° overtravel | S1-DR-31 | Open |
