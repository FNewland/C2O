# Proposed EOSAT-1 extensions — Chapter 7

Status: proposed, 2026-12-01. Coordinate with V1 (test programme owner).

| ID (provisional) | Quantity | Proposed value | Reasoning | Source | Consistency |
|---|---|---|---|---|---|
| X7-a (ch07) | Deployment qualification campaign | 20 failure-free deployments of the EM release mechanism and its spare (demonstrates R ≥ 0.891 at 90 %) | Order of a CubeSat qualification budget; used to show the gap to the planning value 0.98 | Assumption | X2 one-shot 0.98 remains the RBD value |
| X7-b (ch07) | Powered system test before launch | ≥ 500 h on the flight model, part in thermal vacuum | Conditional-Weibull model of §7.7 (first-month survival 0.699 → 0.804 at k = 0.5) | Model on KAMINSKIY-GSFC-2015 fit | To be agreed with V1's test plan |
| X7-c (ch07) | Avionics burn-in temperature (example) | 50 °C ambient against 15 °C use (AF 21.2 at 0.7 eV) | Illustrative accelerated burn-in | OBC band +10..+20 °C from `tcs.yaml` | Must stay inside unit qualification limits (S2/V1) |
