# EOSAT-1 extensions proposed in Chapter 2

Status: proposed 2026-12-01, for the editor to reconcile. No configuration value changes.

## E2-1 Phase of each X-10 change (for the volatility metric)

Chapter 2 counts requirement change events per phase. It uses the dating of Chapter 6 (EXTENSIONS_ch06.md, ECR-001 to
ECR-005) and assigns each change to the ECSS phase in which its CCB decision falls under X-07:

| X-10 | Change | Ch 6 ID, CCB date | Phase | Requirements touched (seed set) |
|---|---|---|---|---|
| (e) | Imager re-ruled: 8192-px pushbroom, 33.4 m GSD | ECR-001, 2024-05-06 | B | SR-PL-001, SSR-PL-001 modified; SR-PL-002 added |
| (a) | Orbit 450 → 513 km | ECR-002, 2024-06-24 | B | MR-002, SR-DV-001, SR-EOL-001 modified |
| (c) | OBC power line 15 → 6 W | ECR-003, 2024-09-09 | C | SSR-OBC-001 modified |
| (d) | FPA cooler line restored 10 → 15 W | DCR-004, 2025-02-24 | C | SSR-PL-003 modified |
| (b) | Disposal burn added, 34.3 m/s | ECR-005, 2025-04-28 | D | MR-004, SR-DV-001, SR-EOL-001 modified; OR-004 added |

Consistency: same order and phases as Chapter 6; the as-flown ruling date of (b) (2026-10-30, after T0) is stated in Ch 1
and Ch 2 as the real configuration history.

## E2-2 Seed requirement set (extends X-04)

47 requirements (6 MR, 15 SR, 16 SSR, 6 IR, 4 OR), held in `analysis/ch02_requirements_metrics.py` (SEED). Thresholds are
configuration values or derived from them, except: SR-PL-001 GSD ≤ 40 m, SR-DAT-001 ≤ 300 s, SR-DAT-002 ≥ 1000 images,
SR-AOCS-001 0.10° (3σ), SR-PL-003 SNR ≥ 200 / 5 % (TBD), MR-005 24 h (TBC), IR-AOCS-001 4 Hz (TBC), which are D2
proposals with the basis given in Chapter 2. Deliberate defects are kept in the set for teaching (one orphan, one
requirement without a method, two forbidden terms, compound statements). TBD/TBC closure reviews per item are
assumptions. The set is the input format proposed for tool T1 `se_trace` (TOOL_MAP; `reqtrace` in TOOLS.md).
