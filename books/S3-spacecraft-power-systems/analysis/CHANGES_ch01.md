# CHANGES — Chapter 1 drafting pass (2026-12-01)

- Wrote `chapters/01_eps_requirements.md` (≈7200 words): functions and boundaries, power vs energy on EOSAT-1,
  ECSS E-20 family and NASA practice, margin definitions, requirement writing, WE1.1 (eight requirements with check
  values and T/A/R/I), Jacklin failure data, EOSAT-1 configuration, telemetry, simulator scope; 8 problems with answers.
- Scripts: `analysis/ch01_requirements.py` (imports `ch02_geometry.py`); data file `analysis/data/jacklin2019_appendixA.txt`
  (text of Appendix A of NASA/TM-2018-220034, US Government work, extracted from the NTRS PDF).
- Figures: fig_s3_01_1_eps_blocks, fig_s3_01_3_eosat1_topology, fig_s3_01_2_failures (helper `figures/scripts/s3a_style.py`).
- Plan deviations: script named `ch01_requirements.py` (brief) instead of `01_requirements_table.py` (plan).
  Figure 1.3 uses Jacklin (2019) only; Langer (2016) could not be downloaded (DigitalCommons blocked the fetch), so
  it is cited qualitatively as in SOURCES.md and no number is drawn from it.
- **Design-review findings raised:**
  - F1 (confirmed, EPS-R6): one shorted cell leaves the 8S bus 1.0 V above the UV flag at full charge and in load shed
    below 88.1 % SoC; options in §1.3.3 (cell-count-aware ladder, bypass device, 4S-2P); worked in Ch. 7/11.
  - **F8 (new):** over-current trip levels are not "150 % of nominal at 28 V" as the manual states. Trip / line-current
    ratios range from 1.28 (aocs_wheels at 24 V, FINE pointing 15 W) to 15.3 (payload at 33.6 V); the OBC line
    (2.0 A) lets a fault dissipate 57.6 W before tripping. Recommend Ch. 10 re-derive trips from inrush and fault
    current at the 24.0 V bus minimum and correct the manual sentence.
  - SAFE-mode load bottom-up 14.6 W vs manual "~20 W": same staleness class as F4.
