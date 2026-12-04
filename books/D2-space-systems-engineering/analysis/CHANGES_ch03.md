# CHANGES — Chapter 3 (drafting pass 2026-12-01)

- Wrote `chapters/03_standards_tailoring_plans.md` (about 7 600 words): ECSS branches from the March 2025 Trees (five
  branches including I), document types and DRDs, NASA directive/standard/handbook layers, ECSS-E-ST-10C clause 7
  pre-tailoring matrix (nine product types, codes X, –, //, >>), EARM, NPR 7123.1D App. H (FC/T/NA) and the
  tailoring/customisation distinction, SEP DRD (Annex D) with margin policy, NASA SEMP and HDBK-1009A modelling plan, PA plan
  DRD (ECSS-Q-ST-10C Annex A) and PA manager organisation (§5.1.1.1), PM–SE–PA roles. Worked examples 3A (32-standard
  applicability matrix), 3B (17 App. H rows), 3C (SEP margin policy); 7 problems with answers.
- Script `ch03_tailoring.py`; numbers in `NUMBERS_ch03.md`. Figures fig_d2_03_1_ecss_tree, fig_d2_03_2_org.
- Correction to skill guidance: the PA manager reports to the project manager with unimpeded access to higher management
  (ECSS-Q-ST-10C §5.1.1.1b); the text does not claim PA cannot be overruled. D1 §3.2.2 lists four ECSS branches; the March
  2025 Trees show a fifth (industrialisation); flag for D1 errata.
- Standard issues: where the Trees show both an issue and a revision in progress (E-ST-40C, E-ST-70-41C, Q-ST-60C,
  Q-ST-80C), the matrix names the standard without revision suffix and says the issue is fixed in the applicable-documents
  list.
- Design-review finding **D2-DR-22** (provisional): the SEP's ΔV rule decides closure: +2.8 m/s (EOSAT-1 rule) vs −7.2 m/s
  (ESA SRE-PA). Option 2 (ESA rule) needs 0.4436 kg propellant (+44 g, 358 of 560 cm³, end-of-blowdown 7.95 bar, wet 12.44
  kg); option 3 (405 km perigee) still −2.8 m/s under ESA; break-even maintenance margin 57 %. Recommended option 1 with an
  R-02 drag trigger, noting Ch 10 D2-DR-33 (ram-face drag area). **Same conflict as Ch 7 D2-DR-72**: editor to merge.
