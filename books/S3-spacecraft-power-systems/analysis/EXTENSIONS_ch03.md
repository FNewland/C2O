# EOSAT-1 extensions proposed in Chapter 3

- **Cell shunt resistance for the single-diode fit:** 1 × 10⁵ Ω cm² (3.31 kΩ for the 30.18 cm² cell)
  `[ASSUMPTION]`. Reasoning: the four-point fit of the 3G30-Adv datasheet values returns a per-junction ideality
  of 0.85 with this value, against 0.59 with the 500 Ω used by the Chapter 5 and Chapter 9 cell models and 0.89 as
  Rsh → ∞ (Table 3.2). Near the MPP the I–V curve is insensitive to the choice; for temperature translation and low
  irradiance the higher value is closer to physical. To be replaced by a measured dark I–V curve.
- **Nominal bandgaps for illustration:** InGaP 1.86 eV, GaAs 1.42 eV, Ge 0.67 eV `[ASSUMPTION]`; used for the AM0
  band currents and the ideal dVoc/dT estimate only.
- **dVoc/dT:** Chapter 3 adopts EXT-S3-09 (−6.0 mV/K, as defined by the Chapter 5 cell model) and reports the
  first-principles ideal estimate, −4.93 mV/K, as a check. Note for the editor: `ch09_cell_model.py` defines
  EXT-S3-09 as −6.2 mV/K; the two definitions must be reconciled.
- **dJsc/dT:** +0.01 mA/cm²/K, taken equal to the EXT-S3-02 dJmp/dT `[ASSUMPTION]` (same as EXT-S3-09 in ch05).
