# D4 — EOSAT-1 extensions, Chapter 9 pass

- **X5 (EEE parts policy) — used as proposed, no change.** Chapter 9 §9.7.1 applies it and adds one clarification for the editor: supplier units named in the configs (EnduroSat S-band and UHF radios, GomSpace BPX, imager analogue) are off-the-shelf items under ECSS-Q-ST-20-10C, outside the Level 2/3 split.
- **New design data, not an extension of the configs:** a reference PDM board implementation (`analysis/data/ch09_pdm_dcl.yaml`): LM5069 inrush controller + CSD19534Q5A pass FET, 7 × TPS2663 eFuses (lines 2–8), 9 × INA901-SP current monitors with 20 mΩ shunts (lines 0–8), 63 V MLCCs, RM chip resistors, two Micro-D connectors, and an unselected OBC interface (U18). Proposed as the D4 teaching implementation of `manual/01_eps.md` §2.3; coordinate with S3, which owns the PDM design.
- **Assumption A9-1:** PDM unit temperature band = OBC alarm band, −20 to +60 °C (`tcs.yaml`). To be replaced by an S2 prediction for the PDM location.
