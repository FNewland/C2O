# Change log — Chapter 9 (drafting pass 2026-12-01 to 2026-12-03)

- Wrote `chapters/09_collision_avoidance.md` (about 8 500 words): sections 9.1–9.6 as planned, WE 9.1
  (sample Pc and dilution), WE 9.2 (CAM capability and 12-hour timeline), WE 9.3 (untracked >1 cm exposure
  and ESA's 10⁻³ cumulative criterion), plus §9.6 (alert bound, burden on others, missed CAMs); 10 problems
  with answers.
- New analysis: `analysis/ch09_collision.py` → `ch09_collision.out.json`; numbers in `NUMBERS_ch09.md`.
  Derived closed forms used in the text: risk removed by a threshold η = 1 − Pth/Pc,max and alert-rate bound
  N ≤ λ/(e·Pth) (checked by Monte Carlo); area-independence of decay-integrated Pc (cumulative Pc ∝ mass).
- Figures: fig_l2_9_1_pc, fig_l2_9_2_cam, fig_l2_9_3_swimlane (diagram), fig_l2_9_4_shells (added; not in
  PLAN).
- Plan deviations: WE 9.3's 1 cm flux, which PLAN left "to be fixed with O3", is derived by inverting ESA's
  published small-satellite cumulative-Pc curve (ESACubeSatSDM2025 slide 16, read by eye) and cross-checked
  with DISCOS ratios; catalogued densities are O3 Ch 5's 13 Nov 2026 values (Orrery not on disk). The 2-D Pc
  is computed by the chapter script, not Orrery's `pc_circle_2d`. No C2O tool is built for this subject
  (TOOL_MAP T12 `mmod`, T20 `compliance` are plans), so all numbers come from the script.
- Clause text of ESSB-ST-U-007 5.3.3 and 6.2 was read from the Issue 1 PDF (30 Oct 2023); Issue 1 Rev. 1
  (Oct 2025) change log still not checked.
- Design-review findings (provisional numbers; the last agent renumbers):
  - **L2-DR-09** EOSAT-1 cannot manoeuvre within 2 days of injection (ESSB-ST-U-007 5.3.3.3 h): propulsion
    is armed only after the phase-6 declaration at the end of commissioning (2–4 weeks; prop.yaml
    `min_phase: 6`), while natural decay is 4.95 / 14.15 yr and Chapter 5's p50 is 4.83 yr. Options:
    non-applicability argument, accelerated propulsion-commissioning card with FD phase override (recommended),
    waiver. Owners O1, S7.
  - **L2-DR-10** Pc threshold not fixed in the operations plan; ESSB 5.3.3.3 b applies (effective >1 cm
    density 1.73 × 10⁻⁶ km⁻³ > 10⁻⁷) and a bare 10⁻⁴ removes no risk when σ > 35.4 m (HBR 0.5 m). Options:
    per-event 0.1·Pc,max threshold with 10⁻⁵ floor; fixed 10⁻⁵; better covariance via GNSS ephemeris sharing.
- Data note for the Chapter 2 agent and the editor: GCAT `satcat.tsv` perigee/apogee are epoch-dated and put
  manoeuvred satellites (e.g. Starlink) at insertion orbits; `currentcat` should be used for densities.
- Style pass done against DRAFTING_BRIEF §6 (reversal frames, "That is why", stock words, em dashes).
