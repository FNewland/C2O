# V1 Appendix B — Number log

Script: `python3 books/V1-assembly-integration-test/analysis/ch92_vcd_status.py --md` (writes `ch92_vcd_status.json`).
Imports the requirement records of `ch02_vcd_eosat1.py`; adds R31 (Chapter 2 revision). Run 2026-12-01.

| ID | Quantity | Value | Check |
|---|---|---|---|
| B.1 | Requirements | 31 | 30 from Ch. 2 + R31 |
| B.2 | Status at AR: closed / open launch site / open in orbit / finding | 18 / 3 / 4 / 6 | sum 31 asserted; each requirement exactly one status |
| B.3 | Requirements closing in orbit and their O1 cards | R08 COM-006, R14 COM-005, R15 LEOP-005, R19 LEOP-004 | every open-orbit requirement names a card (asserted) |
| B.4 | Requirements governed by findings | R17 (V1-DR-07), R18 (V1-DR-02), R22 (V1-DR-12), R23 (V1-DR-04, -13, -14), R25 (V1-DR-03, -05), R27 (V1-DR-18) | – |
