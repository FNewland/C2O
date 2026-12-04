# EXTENSIONS — proposals from the Chapter 1–4 drafting pass (2026-12-01)

No new EOSAT-1 parameter is introduced in Chapters 1–4. Two amendments to existing extensions are proposed.

## X-5 amendment — archived storm case named; ECSS compliance flagged

- **Proposal.** Name the archived severe storm called for in X-5: 10–11 May 2024 (daily Ap 271 on 11 May, Kp 9o,
  the largest in Cycle 25 to date; GFZ file), with the ECSS-E-ST-10-04 Table 6-4 three-hourly ap profile as the
  generic short-term storm case.
- **Flag.** The X-5 fixed cases (70/140/200 sfu, Ap 15) differ from ECSS-E-ST-10-04 Table 6-3 (long-term 65/140/250,
  Ap 0/15/45) required by cl. 6.2.2b where fixed values are used. Raised as design-review finding D3-DR-01
  (provisional number) in Chapter 1 §1.6, with options; values unchanged pending the editor's ruling.
- **Basis.** `analysis/ch01_activity_cases.py`, NUMBERS_ch01.md.

## X-6 note — position-dependent SEU model inputs now available

The SAA core boundary (|B| < 23 µT at 513 km, Ch. 2), the AP-8 MIN > 10 MeV flux map with the ECSS SAA translation
(Ch. 3, `figures/scripts/_trapped_map_d3_ch03.py`) and the 16/L² cutoff map (Ch. 4) are the position terms X-6
proposes for the simulator. The simulator's centred tilted dipole cannot locate the SAA (Ch. 2 §2.5: B₀ 5.4 % above
the IGRF-14 dipole, largest error 18.2 µT), so an X-6 implementation needs a flux or field map, not the simulator
field. No value change.
