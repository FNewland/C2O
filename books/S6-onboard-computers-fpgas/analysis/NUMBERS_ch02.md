# S6 — Number log, Chapter 2 (OBC architectures)

Scripts: `analysis/ch02_redundancy.py`, `analysis/ch02_trade_can_spw.py`, `analysis/ch02_bus_switchover_check.py` (outputs `*_output.txt`), run 2026-12-01.

Assumptions (A): λ = 2 000 FIT active; dormant factor k = 0.1; coverage c = 0.99; selection circuit 100 FIT; year = 8 766 h. Mission times 2 yr (`orbit.yaml` comment) and 3 yr (`eps.yaml design_life_years`, series baseline).

| Quantity | Value | Unit | Label | Independent check |
|---|---|---|---|---|
| λt at 2 yr / 3 yr | 0.0351 / 0.0526 | — | A | arithmetic |
| R single, 2 / 3 yr | 0.96554 / 0.94876 | — | A | e^-x |
| R hot pair (c = 0.99), 2 / 3 yr | 0.99848 / 0.99689 | — | A | limiting case: standby formula with k = 1 equals hot (asserted) |
| R cold pair (k = 0.1, c = 0.99), 2 / 3 yr | 0.99900 / 0.99804 | — | A | Monte Carlo 2×10⁶: 0.99904 ± 0.00002 (−1.6σ) / 0.99803 ± 0.00003 (+0.1σ) |
| Q cold pair 3 yr | 1.9643×10⁻³ | — | A | small-x approximation 2.018×10⁻³ (+2.8 %) |
| R cold, c = 1 / k = 0 (3 yr) | 0.99853 / 0.99817 | — | A | c = 0 reduces to single (asserted) |
| R active parallel ideal (3 yr) | 0.99737 | — | A | hot formula with c = 1 (asserted) |
| R 2-out-of-3 (3 yr) | 0.99239 | — | A | crossover with single at ln2/λ = 39.5 yr |
| Unreliability ratio single/cold (2 / 3 yr) | 34.5 / 26.1 | — | A | arithmetic |
| Coverage sensitivity 3 yr: c = 0.95 / 0.90 | 0.99604 / 0.99356 | — | A | Q ratio c=0.95 vs 0.99 = 2.01 |
| Coverage floor (1−c)(1−e^-x), 3 yr | 5.12×10⁻⁴ (26 % of Q) | — | A | first term of expansion |
| Dormant sensitivity 3 yr: k = 0.3 / 1.0 | 0.99778 / 0.99689 | — | A | k = 1 equals hot |
| MTTF single / cold / 2oo3 | 57.0 / 108.4 / 47.5 | yr | A | cold MTTF by trapezoid integration 9.5000×10⁵ h = closed form |
| Order-of-magnitude: (λt)²/2 at 3 yr | 0.14 | % | A | brackets cold Q (0.20 %) from below |
| Selection circuit 100 FIT: R_sw 3 yr; pair × sw 2 / 3 yr | 0.99737; 0.99725 / 0.99541 (Q 4.59×10⁻³) | — | A | series product |
| P2.3 cold coverage matching hot (c = 0.99) at 3 yr | 0.9670 | — | A | bisection on closed form |
| CAN 8-byte frame bits, no stuffing / worst | 111 / 135 | bit | C | stuffable 98 bits, ⌊97/4⌋ = 24 stuff bits; Chapter 6 derives |
| CAN payload efficiency; capacity at 1 Mbit/s | 0.474–0.577; 474–577 kbit/s | — | C/X (E6) | 64/135, 64/111 |
| HK on CAN wire rate; load | 3 041–3 698 bit/s; 0.30–0.37 % | — | C/X | full-frame approximation 3 664 bit/s (exact slightly higher, short frames) |
| HK load on 100 Mbit/s SpaceWire | 0.0022 % | — | C | 10-bit data characters (ECSS-E-ST-50-12C) |
| Conductors: dual CAN / SpW 7 nodes redundant | 4 / 112 (56 non-redundant) | — | C/A (7 nodes) | 7 × 8 × 2 |
| SpW ports needed / available | 14 / 6 | — | C | [GR712RC] |
| Weighted scores CAN / SpW | 3.95 / 2.85 | — | A (weights, scores) | ±20 % one-at-a-time: 0 of 12 flips, min lead 0.98; FC weight break-even 0.48; Dirichlet(50) 100 % CAN; uniform 90.3 % |
| P2.6 HK load at 500 kbit/s | 0.61–0.74 % | — | C | ×2 of 1 Mbit/s case |
| Bus switchover check (simulator) | CAN-A failed, active bus stays A, can_bus_status = 0 after 30 s; OBC_SELECT_BUS 1 restores 1 | — | C (model run) | reading of `obdh_basic.py` 0x0A11 definition agrees; S6-DR-02 |
