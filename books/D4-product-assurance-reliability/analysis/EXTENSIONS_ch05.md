# Proposed EOSAT-1 extensions — Chapter 5

Status: proposed, 2026-12-01. For the editor to merge into EOSAT1_EXTENSIONS.md.

| ID (provisional) | Quantity | Proposed value | Reasoning | Source | Consistency |
|---|---|---|---|---|---|
| X5-a (ch05) | Failure-mode fractions of the units in the FMECA | Per row in `analysis/ch05_fmeca.py` (e.g. battery: 30 % cell short, 20 % cell open, 40 % capacity fade, 10 % overtemperature; transponder: 60 % receiver chain, 40 % transmitter/PA) | Needed to turn unit FIT into mode probabilities; planning estimates only | None (assumption); replace with supplier failure-mode data | Fractions per unit sum to ≤ 1; unit FITs are X2 |
| X5-b (ch05) | Magnetometer boom deployment one-shot reliability | 0.98 | `manual/02_aocs.md` §2.1.1 places the magnetometer on a deployed boom; no config or RBD block models the deployment. The C2O planning value for a deployable antenna (0.98) is used as a proxy | `design/configs/reliability_rates.yaml` (antenna one_shot) | Not in the H1 RBD; adding it would lower H1 by about 2 % (relative). See D4-DR-53 |
| X5-c (ch05) | FMECA severity convention | Severity of the end effect with the redundant architecture credited; FDIR and operator actions recorded as compensating provisions and not credited | Book convention, stated in §5.2.1 | ECSS-Q-ST-30-02C leaves it to the project | Consistent with the H1 RBD |
