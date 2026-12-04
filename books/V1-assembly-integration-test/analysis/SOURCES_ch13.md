# V1 — Sources added in Chapters 13–15 and the appendices

Format as SOURCES.md: **KEY** — citation. URL. Access. Checked. *Supports.*

## E. CCSDS (open)

68. **CCSDS-231** — CCSDS, *TC Synchronization and Channel Coding*, CCSDS 231.0-B-4, Blue Book, Issue 4, July 2021.
    https://public.ccsds.org/Pubs/231x0b4e1.pdf Open. 2026-12-01 [read: title page; §5.2.2 CLTU start sequence
    16 bits for BCH; §3 BCH codeword 8 octets (7 information octets); §5.2.4.1 64-bit tail sequence]. *CLTU
    overhead in the software-upload sizing of Ch. 13 (Worked example 13.3). ECSS adopts it as ECSS-E-AS-50-24C Rev.1.*

## Clauses read this pass in sources already listed (no new entries)

- ECSS-E-ST-10-03C Rev.1 §3.2 (definitions: FFT, RFT, acceptance/qualification margin, polarity test, plateau,
  cycle), §4.3.2.2–4.3.2.4 (TRR topics and participants, PTR, TRB), §4.3.4 (anomaly or failure during testing),
  Annexes B and C (TSPE, TPRO DRDs). Ch. 14, App. C, App. E.
- ECSS-E-ST-10-02C Rev.1 §5.3.1c (NCR raised per ECSS-Q-ST-10-09 Annex A) and Annex C (test report DRD). Ch. 14, App. C.
- ECSS-M-ST-10C Rev.1 §4.4.3.6 (Phase D: QR, AR, ORR objectives) and §4.4.3.7 (FRR, LRR, CRR). Ch. 14, 15, App. E.
- GSFC-STD-7000B §1.7.1 (RF compatibility procedure 450-PROC-CTP/SN/NEN), §1.8 (definition of end-to-end test),
  §1.9.3 (failure reporting), §2.4.2.8 (retest of reworked hardware), §2.6.2.2.2 (TVAC rework rules), §2.9 and
  App. B §2.9 (end-to-end tests), App. B §2.4.3 (no power-on in dispenser, no RF before 30 min). Ch. 13, 14, 15.
- SPX-RPUG v11 §1.2 (campaign readiness review), §6.7.7 (power inhibits verified in random vibration), §6.8
  (pressure systems), §7.6 and Table 7-4 (electrical connectivity by phase), §9.5.2 (RF prohibition, final battery
  charge in PPF, 72 h notice for hazardous operations), §9.5.3 (fuelling optional), §10.1 (LV mate at about L−5 days),
  §10.3 (PPF ISO class 8, two shifts), Table 4-12 (45/40/5 days, about 90 total). Ch. 13, 15.
- GS-BPX Table 2.2 (standby current 25/50/120 µA ENA inactive, 3.5/5.0/8.0 mA ENA active, self-discharge 30 µA with
  ground breaker disconnected). Ch. 15.
- CDS-14.1 §2.3.1–2.3.8, §2.4.4–2.4.5; CDS-6U §3.4.7, §4.4, §4.5.2, §4.5.3, Appendix C (CAC). Ch. 14, 15, App. E.
- LSP-317 §6.2.11 (three RF inhibits). Ch. 15.

## Not used

- CCSDS 232.0 (TC Space Data Link Protocol) was not verified this pass; the 7-byte TC frame overhead used in Ch. 13 is
  labelled a typical value in NUMBERS_ch13 (C13.28), not cited.
