# V2 Chapter 10 (with 9 and 11): proposed EOSAT-1 extensions and assumptions

For the editor to merge into `EOSAT1_EXTENSIONS.md` / `NUMBERS.md`. None changes a configured value.

| ID | Quantity | Proposed value | Reasoning | Source | Consistency with configs |
|---|---|---|---|---|---|
| X2 (refinement) | Separation-switch placement | SW-A and SW-B in the positive line **downstream of the battery/array junction**, SW-C in the common return; RBF in series. | X2 as written ("in the battery positive line") leaves the body cells (0.198 m2) able to power the bus: RF/deploy cut set of order 1 (V2-DR-12). CDS 2.3.1.1 counts solar cells as part of the power system. | [CDS14] 2.3.1-2.3.2; analysis/ch10_inhibits.py | Hardware detail only; simulator unchanged. |
| X8b | Timer pair with tolerance margin (alternative to X8, author to rule) | Deployment timer **1860 s**, transmitter-enable timer **2760 s** (first RF 46.0 min) | X8 (2700 s) and the configured 1800 s have zero margin; 1860/2760 s cover timer tolerances of 3.23 % / 2.17 % (V2-DR-15). | [CDS14] 2.4.4, 2.4.5; analysis/ch10_inhibits.py | Would touch `simulation.yaml phases`; not to be applied without the author's ruling. |
| X4 (note) | Propellant path count | X4's "three inhibits" holds for activation (cut-set order 6); against seat leakage the order is 2 (latch seat, FCV seat). | V2-DR-14. | [SXRPUG] 5.5.7 | None. |
| A10 | Separation-switch contact bounce | <= 10 ms | Typical miniature snap-action switch; replace with the switch data sheet. | assumption | None. |
| A11 | Hardware timer tolerance cases | 0.1, 1, 2, 5 % | Parametric; DITL at temperature corners measures the real value. | assumption | None. |
| A12 | CG weighing set-up | Three cells at 120 deg on r = 0.20 m, sigma_F = 0.05 N | Typical laboratory platform; V1 owns the real fixture. | assumption | None. |
| OC-01 | Operations constraint | No propulsion arming before T+604 800 s (7 days); preferred long-term fix an on-board time-since-separation arm interlock. | RPUG 3.3.4 vs `prop.yaml interlocks.min_phase` 6 at T+48-72 h. | [SXRPUG] 3.3.4 | Would add one interlock parameter to `prop.yaml` if adopted. |
