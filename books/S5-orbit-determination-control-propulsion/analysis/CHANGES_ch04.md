# S5 Chapter 4 — drafting log

## 2026-12-01 — first draft (agent S5a)

- Wrote `chapters/04_orbit_design_eo.md` (about 6 900 words): §4.1–4.5 as PLAN.md; worked examples 4.1 (SSO
  inclination, five routes), 4.2 (β and eclipse with c2o_core), 4.3 (solar and lunar inclination drift), 4.4 (repeat
  ground tracks), 4.5 (frozen eccentricity), 4.6 (coverage of the target regions); Tables 4.1–4.4; Figures 4.1–4.5;
  8 problems with answers.
- Scripts: `ch04_sso.py`, `ch04_third_body_inclination.py`, `ch04_frozen.py`, `ch04_beta_eclipse.py`,
  `ch04_rgt_search.py`, `ch04_injection.py`, `ch04_coverage.py`, `ch04_problems.py`; figures `fig_s5_04_1_sso.py` to
  `fig_s5_04_5_frozen.py`. Numbers in `NUMBERS_ch04.md`. tools/c2o_core is used for β, eclipse, LTAN and the SSO
  formula.

### Deviations from PLAN.md
- Plan example (a) quotes "LTAN drift over the 2-year mission −0.15 min/yr (H1d)". The SGP4 secular rate gives
  −0.19 min/yr; the 60-day fit of H1d gives −0.15. Both are shown as negligible next to the third-body drift
  (S5-DR-02), which the plan does not mention.
- Plan example (b) "a 16-day cycle": the nearest repeat is 198 revolutions in 13 days (Δa −0.19 km, 0.10 m/s); the
  search covers all cycles up to 30 days.
- Plan example (c) eclipse 33.2–35.2 min: reproduced as 33.5–34.8 min (conical, circular at a); the difference from
  NUMBER_LOG is explained by the simulator's propagated, height-varying orbit.
- Added Figure 4.5 (eccentricity vector) and worked example 4.6 (coverage), not in the plan.
- Plan Problem "Revisit of a 20 km swath at 45°": answered as 92.9 days (mean, daylit passes only).

### Design-review findings
- **S5-DR-02 (provisional)**: solar and lunar gravity lower EOSAT-1's inclination by 0.047–0.051° per year (Cowell
  60 d −0.0505 °/yr; analytic annual Sun + 60-d Moon −0.0465 °/yr; Sun term confirmed to 0.7 % by two routes). The
  LTAN drifts −18 to −20 min over the 2-year active phase. orbit.yaml and manual 07 claim < 0.5 min (J₂/J₄ only); the
  SGP4-based simulator cannot show the effect. Options in §4.1.3: accept and document (recommended, with a third-body
  option for the simulator); inclination bias +0.046° at injection; in-orbit correction 12.4 m/s (not affordable).
- **S5-DR-03 (provisional)**: EOSAT-1 can change altitude but not inclination; a ±0.1° rideshare dispersion
  (assumption, V2 to confirm) drifts the LTAN ±19.4 min/yr, and the 3.0 m/s SMA/LTAN line offsets only 0.021°.
  Proposed: an injection requirement of 0.008° to 0.085° above 97.39° for ±15 min LTAN over two years.

### Observations for other owners (no change made)
- Manual 07 §2.2 says the ground track "repeats approximately every 5 days" with a 525 km grid; after 5 days the
  track is 398 km from its start. The orbit is close to a 13-day repeat (track within 18.7 km after 13 days).
- The planner's `revisit_days` values (3–10 days) are minimum spacings between captures; with a 273 km nadir swath a
  mid-latitude point is imaged on average every 6.5 days, so the 3- and 5-day values are never the binding limit.
  P1 owns any coverage requirement.
- The eccentricity vector is near-frozen (circle radius = TLE e about e_f = 0.00108); worth recording in orbit.yaml.
