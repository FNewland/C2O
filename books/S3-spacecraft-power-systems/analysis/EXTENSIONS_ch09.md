# S3 — EOSAT-1 extensions used or proposed in chapters 9–12

Pass 1, 2026-12-01. Chapters 9–12 propose **no new extension**. They use EXT-S3-01 to -08 (pass 0) and two
extensions proposed in parallel by chapter 5 (EXTENSIONS_ch05.md):

- **EXT-S3-09** (dVoc/dT = −6.0 mV/K, dJsc/dT = +0.010 mA/cm²/K per cell). An early draft of `ch09_cell_model.py`
  used −6.2 mV/K under the same ID (chapter 5's editor note refers to it); the script now uses chapter 5's −6.0 mV/K,
  so the two chapters agree. Effect in chapter 9: cold 18-cell Voc 58.10 V (58.42 V with −6.2 mV/K).
- **EXT-S3-10** (one buck MPPT channel per 18-cell string, boost channels for ±Y and +Z). Chapter 9's WE9.1/WE9.2
  design and simulate a wing-string channel on this basis; chapter 10's figure 10.1 draws it.

Inputs that chapters 9–12 need but that are not EOSAT-1 configuration values are stated as `[ASSUMPTION]` in the
text and in NUMBERS_ch09–12.md (converter part parameters, unit input capacitances, harness lengths, FMECA ranks,
LEOP load, wing thermal time constant).
