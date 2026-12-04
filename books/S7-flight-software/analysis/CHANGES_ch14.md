# S7 Chapter 14 — change log

## 2026-12-01 — first draft (agent S7d)

Written: `chapters/14_fault_tolerance.md`; `analysis/ch14_saturation.py` (calls the simulator's TMBuilder),
`ch14_gps_plausibility.py`, `ch14_p10_review.py` (ast parse of service_dispatch.py), `ch14_problems.py` (+ json);
`NUMBERS_ch14.md`; figures `fig_s7_14_1_chain`, `fig_s7_14_2_rb`, `fig_s7_14_3_cases`.

Design-review findings (final numbers):
- **S7-DR-28** Non-finite values are packed as zero in every integer HK field (NaN/inf attitude error reads 0.00 deg).
- **S7-DR-29** Fixed 5 s GPS-step threshold for forcing AOCS SAFE_BOOT misclassifies legitimate steps after a long
  holdover (2.41 days at +3 sigma) and passes implausible smaller ones. Complements S7-DR-16 (Ch. 7 S7-DR-72).
- **S7-DR-30** An exception in any service handler is reported as TM[1,7] completion (broad handler in
  `_dispatch_inner`, engine `_dispatch_tc`).
Minor review observations in Table 14.3 (not numbered): dual wire format in `_decode_mem_request`; three CRC-16
implementations; overlapping failure-code vocabularies (FAILURE_CODES vs MEMORY_FAILURE_CODES).

Plan deviations: WE14.1–14.3 as planned, with WE14.2 extended to a classification (hold and persistence) instead of a
reject-only check. Problem 14.4 recast as a generic conversion exercise because the open Ariane 501 source (press
release) does not describe the conversion; nothing is drawn from the scanned full report. Ariane, Schiaparelli facts
re-fetched from the ESA pages on 2026-12-01.

Sources: no new references. Style scan zero hits A–K.
