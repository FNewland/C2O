# EOSAT-1 extension values proposed by the Chapter 9–12 drafting pass (for the editor to merge)

## X-8 Imager molecular-contamination allocation — 1 % transmission loss at 443 nm at the FPA window over the 2-year phase (P, TBC with P1)

- **Value.** Molecular contamination of the FPA window shall cause no more than 1 % transmission loss at 443 nm
  over the 2-year active phase. With the film properties assumed in Ch. 11 (density 1 g/cm³, absorption
  coefficient 1 × 10⁴ cm⁻¹ at 443 nm) this is a maximum deposit of 10 nm, 1.0 µg/cm².
- **Reasoning.** 443 nm is the chlorophyll-a band and the shortest, most film-sensitive band (`mission.yaml`,
  `manual/06_payload.md`); the FPA window at the −15 °C default setpoint (−20 °C minimum) is the coldest surface
  in view and the cold trap (`subsystems/tcs.yaml`). 1 % is a small share of a typical ocean-colour radiometric
  budget and gives a deposit limit that a TQCM-monitored bake can verify. The value is a proposal; P1 owns the
  radiometric budget and must confirm or replace it.
- **Source.** Analysis `analysis/ch11_contamination.py` (NUMBERS_ch11 §11c); screening limits GSFC-OUTGAS and
  ECSS-Q-ST-70-02.
- **Consistency check.** No configuration value conflicts. The budget closes with margin 1.67 unbaked for
  volatile condensables (Ed 100 kJ/mol) and with margin about 9 for a parts-level bake in every case analysed;
  finding D3-DR-60 records where it does not close. The configuration's decontamination command
  (`TCS_DECONTAMINATION_START`, +50 °C) is the on-orbit recovery path; its duration and period are set by CON-05.

No other new extension values. Chapters 9, 10 and 12 use X-1, X-5 and X-7 as defined in EOSAT1_EXTENSIONS.md.
