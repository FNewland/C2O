# P2 Chapter 1 — changes log

## 2026-12-01 — first draft (agent for chapters 1–4)

- Wrote `chapters/01_rf_payloads_small_satellites.md` (about 6200 words) following PLAN §3 Chapter 1:
  sections 1.1–1.5, WE1.1 (resource envelope) and WE1.2 (interface requirements with T/A/R/I matrix),
  8 problems with answers.
- Script `analysis/ch01_resource_envelope.py` (+ JSON); numbers in `NUMBERS_ch01.md`.
- Figures 1.1 taxonomy, 1.2 accommodation (from geometry.yaml + E2), 1.3 N² diagram; scripts in
  `figures/scripts/fig_P2_1_*.py`, shared style `figures/scripts/p2style.py`.
- New sources (SOURCES_ch01.md): ECSS-E-ST-10-02C Rev.1, ECSS-E-ST-10-24C Rev.1 (ECSS listing page).
- Design-review findings (provisional numbers, last agent renumbers):
  - **P2-DR-01** Mass: EOSAT-1/AIS wet 12.7 kg, 0.7 kg above the CDS 12.00 kg figure that the baseline
    already waives in the 6UXL slot; recommended: extend the waiver as a variant waiver (V2 slot figure).
  - **P2-DR-02** Downlink: decoded AIS at the assumed 10⁶ msg/day (48.0 MB/day) exceeds LOW-rung daily
    capacity (46.4 MB/day); recommended: HIGH-pass playback (13 % of HIGH) plus receive-duty control.
- Plan deviations: problem set differs slightly from the PLAN's ideas (added P1.5, P1.7, P1.8; PLAN's
  "five ADS-B requirements" kept as P1.2). Section 1.4.1 cites RR No. 5.340 by number (from the Radio
  Regulations; the footnote number should be confirmed against ITU-RR2024 at edit).
- Interface requirement IR-THM-01 temperature limits are placeholders for S2.
