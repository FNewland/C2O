# L1 — Extension notes from Chapter 4 (drafting pass L1a, 2026-12-01)

No new EOSAT-1 value is defined. Proposed refinement of **E-5 (Article 21 power cap per downlink rung, P)** for the editor:

- Keep the exact caps (6.6 / 60.4 / 120.5 mW at the PA output, 3 dBi) and add the implementable whole-dB steps from NOMINAL: 25 / 16 / 13 dB (6.3 / 50.2 / 100.2 mW), leaving 23.5 / 20.5 / 13.0 dB of downlink margin at 5° at the worst station (Troll), from `sim/tools/link_budget_ladder.py`.
- Record that the configured attitude-independent 3 dBi is exact only for an ideal hemispherical pattern; an ideal nadir-pointed cos¹ or cos² patch raises the nadir excess by 3.0 or 4.8 dB (SAFE 27.8 / 29.6 dB). The caps must be recomputed from the measured flight-antenna pattern (S8).
- The SAFE-rung power must also be set by the bootloader, which selects that rung autonomously.
- Alternative kept for S8: direct-sequence spreading at ≥ 1.212 Mchip/s (1.64 MHz occupied) with the full 2 W.
Source: `analysis/ch04_radio.py`; finding L1-DR-04 (provisional).

Chapter 1 uses the D2 review schedule (D2 EOSAT1_EXTENSIONS X-07) and the following project assumptions, not EOSAT-1 values: Phase 0/A start 2023-01-09; export permits and FAA payload data due at AR; registration data to the CSA at T-0 + 60 d; decommissioning at ELR. Chapter 3 uses the T-0 epoch as the registration launch time pending the launch provider's lift-off time.
