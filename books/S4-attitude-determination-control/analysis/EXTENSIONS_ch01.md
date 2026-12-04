# S4 Chapter 1 — proposed change to extension E2 (for the editor)

## E2 — RPE window (revision proposed by design-review finding S4-DR-01)

- **Present text of E2.** RPE over the 8.4 s scene window ≤ 6.7″ (half a 13.4″ IFOV).
- **Proposed revision.** RPE ≤ 6.71″ (half an IFOV), 99.73 %, mixed interpretation, **over the band-to-band interval** of the imager (the time between two spectral bands imaging the same ground point), with a derived constraint that the band separation be ≤ 91 lines at 244 Hz (0.373 s) for the configured capture gate of 0.005 ° s⁻¹ to hold it. Scene-level geometric stability is then a separate requirement, met by ground resampling with attitude telemetry.
- **Reasoning.** `analysis/ch01_requirement_flowdown.py`: at the configured rate gate the attitude drifts 151.1″ (11.3 pixels) over an 8.39 s scene, 22× the RPE; holding 6.71″ over the scene needs 2.22 × 10⁻⁴ ° s⁻¹, 23× tighter than the gate. Band registration depends on the band interval, not on the scene length.
- **Interfaces.** P1 owns the band layout; Chapter 11 builds the stability budget on the revised window. The configured gates (activity_types.yaml) are unchanged.
- **Status.** Proposal; author ruling needed together with open question 6 of PLAN.md.
