# S1 Chapter 6 — proposed EOSAT-1 extensions and amendments

| ID | Quantity | Proposed value | Reasoning | Status |
|---|---|---|---|---|
| S1-X6-01 | −Z deck and imager bracket interface | Machined 6061-T6 ribbed deck, 1.5 mm skin with 1.5 × 10.5 mm ribs on a 30 mm grid (12 mm deep), 0.133 kg, clear span 210 × 92 mm; bracket fixed by four bolts on a 70 mm square with 8 × 8 mm feet; bracket alone (rigid base) ≥ 384.7 Hz | Only construction of four studied whose imager rocking mode (479.3 Hz) exceeds the E-13 300 Hz target (NUMBERS_ch06 N6.36); Dunkerley gives the bracket allocation (N6.45). Navier model omits the optical aperture: Chapter 10 to confirm | Proposed |
| S1-X6-02 | OBC board for structural analysis | PC/104 outline 90.17 × 95.89 mm, FR-4 1.6 mm (E-06 properties), populated mass 0.100 kg, pinned at the four PC/104 mounting holes (5.08, 5.08), (85.09, 5.08), (8.89, 90.805), (82.55, 90.805) mm; no centre hole on a bought board (amended 2026-12-15) | Board share of the 0.35 kg `tcs.yaml` OBC node; centre standoff raises the dominant mode from 134.1 to 410.1 Hz and cuts 3σ deflection from 0.529 to 0.105 mm (N6.51–N6.53). S6 to confirm board count and masses | Proposed |
| S1-X6-03 | Amendment to E-06 (with S1-DR-22) | Stowed wing panels either (a) FR-4 1.6 mm on twelve hold-down points (3 × 4 grid), f1 127.97 Hz, or (b) aluminium honeycomb substrate 0.3/5/0.3 mm (6061 faces, 5052 core) on six points, f1 267.3 Hz. Chapter 8 baseline: (a) | E-06's four points give 13.98 Hz < 40 Hz RPUG minimum (N6.13); options in Chapter 6 §6.5.3 | Editor ruling needed |

Note: the ±X stowage of the wings (finding S1-DR-01) is proposed in `EXTENSIONS_ch01.md`; Chapter 6 adopts it and adds that the hold-down points need solid lands in the ±X walls.
