# NUMBERS — Chapter 1 (What product assurance is for)

Script: `analysis/ch01_pa_plan.py` (imports `ch03_rbd_eosat1.py`, `ch02_distributions.py`; reads `analysis/data/pa_deliverables.yaml`). Run of 2026-12-01, Python 3.13, numpy 2.5.3, scipy 1.18.1, PyYAML 6.0.3. Labels: [C] calculated, [E] estimated, [A] assumed, [S] from a source.

| # | Value | Unit | Label | Script / inputs | Independent check |
|---|---|---|---|---|---|
| 1.1 | 27 | days | [C] | 1A: 28 Feb 2016 (upload) to 26 Mar 2016 (loss), JAXA-HITOMI-2016 §5.1.4 and timeline | Calendar count by hand: 1 day of Feb (29th, leap year) + 26 of March = 27 |
| 1.2 | 0.933 | – | [C] | 1A: 112 / 120 N m s, JAXA-HITOMI-2016 slides 35, 59 | Ratio < 1 consistent with Safe Hold triggered before the limit |
| 1.3 | 0.646 | – | [S] | KAMINSKIY-GSFC-2015 §6.2 (34 zero-day failures of 96) | 62/96 = 0.646 by hand |
| 1.4 | 110 | d | [S] | KAMINSKIY-GSFC-2015 §6.3.1 | – |
| 1.5 | 41.3 %, 6.1 % | – | [S] | JACKLIN-2019 abstract | 24.2 + 11 + 6.1 = 41.3 |
| 1.6 | 0.930 / 0.830 / 0.629 | – | [C] | 1D, from ch03 3A | Same as NUMBERS.md H1 (00_baseline_check.py) |
| 1.7 | 0.34 | – | [S] | KM survival at 365 d, KAMINSKIY-GSFC-2015 Table 6-1 (approximate reading) | Weibull fit gives 0.251 (ch02 2C), below KM as discussed in Ch. 2 |
| 1.8 | 9 power lines, 7 switchable | – | config | 1B, `eps.yaml: power_lines` | Manual 00 §4 lists obc and ttc_rx as non-switchable |
| 1.9 | 18 blocks, 12 single string, 6 redundant | – | [C] | 1B, ch03 BLOCKS | Count in Table 3.4 |
| 1.10 | 0.930 (single-string share), 0.765 (six candidates) | – | [C] | 1B: sums of block 1-R at 3 y: 0.1712/0.1841 and 0.1408/0.1841 | Sum of Table 3.4 single rows by hand |
| 1.11 | SRR 6, PDR 8, CDR 9, QR 6, AR 7, LRR 3 | deliverables | [C] | 1C from pa_deliverables.yaml | Visual count on Fig. 1.2 |
| 1.12 | 2 S-band patches | – | config | 1B, `ttc.yaml: sband_antennas` | Manual 05_ttc §2.3 |

Assumption carried: the PA deliverable slots in `pa_deliverables.yaml` are this book's tailoring for EOSAT-1, informed by ECSS-Q-ST-10C Rev.1 Annex D (informative), not a transcription of it `[ASSUMPTION]`.
