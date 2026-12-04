# EOSAT-1 extensions and findings proposed in Chapter 8

No new EOSAT-1 parameter. Assumed converter efficiencies for the trade only: boost 0.95, buck-boost 0.94, BCR and BDR
0.95 each (buck 0.97 is the simulator's constant).

## Proposed answer to open question 1

EOSAT-1 is a **series buck MPPT system on a battery-clamped 24.0–33.6 V bus**, with 18-cell wing and ±X strings on buck
channels and boost channels for the short ±Y and +Z strings (EXT-S3-03, EXT-S3-10). The weighted trade (Ch. 8,
Table 8.2) selects it with a total of 3.85 against 3.18 for the next option, unchanged by ±20 % weight changes.

## Findings for the editor

| ID | Finding | Evidence | Book's handling |
|---|---|---|---|
| F6 (worked) | eps_basic publishes a constant string voltage of 32.4 V, equivalent to a 15-cell string (14.9 cells at 65 °C BOL), which straddles the 24.0–33.6 V bus and could only be tracked by a buck-boost converter; the code comment calls the bus "direct-energy transfer" while applying a 0.97 MPPT efficiency. | ch08_trade.py | Recommend publishing 18 × Vmp(T) and correcting the comment; no generation figure changes. |
| F11 | The simulator's own thermal network gives a sunlit wing mean of 31.6 °C (max 57.0 °C, eclipse-exit min −49.3 °C) on the worst-β day, while generation uses a constant 65 °C. Generation is therefore underestimated (MPPT string energy 8 % lower at 65 °C than with the network temperatures). | ch08_det_vs_mppt.py | Conservative; flagged for Ch. 13 and S2; EXT-S3-07's −60 °C cold value kept as the design case. |
| — | DET with a well-chosen 16-cell string comes within 2.4 % per cell of MPPT near full charge but loses 28 % at a 26.0 V recovery bus; a DET shunt would have to absorb up to 36.45 W at BOL. | ch08_det_vs_mppt.py | Basis of the trade. |
