# D3 Chapter 7 — change log

## 2026-12-01 — first draft (agent D3b)

- Wrote `chapters/07_single_event_effects.md` (about 7 300 words), 8 problems with answers.
- Scripts: `ch07_see_rate.py` (trapped-proton, GCR and CREME96 worst-week rates; thin-RPP heavy-ion integral with
  step and Monte Carlo checks; Weibull fit demo on labelled synthetic data; SEL probability), `ch07_edac_scrub.py`
  (generalises H5; Monte Carlo check). Figures 7.1–7.3.
- Headline: 10.7 (GCR LIS bound) / 5.2 (force field 400 MV) upsets per day in 256 MB against the simulator's 12.96;
  worst week 248/day; 24 h scrub → 3.1 × 10⁻⁴ uncorrectable words/yr; P(≥1 SEL in 2 yr) = 4.6 %.
- **Design-review findings** (provisional numbers): **D3-DR-22** simulator SEU model right size, wrong time structure
  (supports X-6); **D3-DR-23** scrub is commanded only; autonomous 24 h scrub (X-3) recommended with commanded backup.
- **Plan deviations / open items:** (1) Device parameters are an assumption (PLAN Q4 open): proposed X-12 in
  EXTENSIONS_ch07.md. (2) GCR spectra from the BON2020 LIS (NTRS preprint, verified) instead of CRÈME exports; the
  published j0 needed a unit reinterpretation and a ×2.24 normalisation fixed against the paper's Figure 15,
  confirmed within 8 % above 1 GeV by Ch. 4's Corti et al. proton LIS; flagged for the editor. Modulation by force
  field at an assumed 400 MV (illustrative). (3) Heavy-ion LET by Z² scaling of PSTAR without effective charge
  (conservative). (4) CRÈME96/OMERE rate benchmark not run (no access): open for Appendix C. (5) Bendel proton form
  not used (closed source); Weibull in energy instead.
- An attempt to install a further GCR package was refused by the environment's permission system; not pursued.
