# CHANGES — Chapter 11 (drafting pass, 2026-12-01)

- Wrote `chapters/11_conjunction_assessment.md` (≈6 100 words): sections 11.1–11.6, four worked examples (Pc of a
  synthetic CDM by three methods; 500 m along-track separation checked with two-body and J₂ integration; avoidance burn
  to 3e-6 vs lead time; EOSAT-1 commitment point), Tables 11.1–11.4, Figures 11.1–11.4, 9 problems with answers.
- Scripts: `ch11_cam_sizing.py`, `ch11_pc.py` (main-guarded so figure scripts import its functions),
  `ch11_commitment_point.py`, `ch11_problems.py`; `NUMBERS_ch11.md`.
- J₂ correction to H6a computed (NUMBERS assumption closed): 498.17 m vs 500.0 m after one orbit (−0.37 %).
- Plan deviations: synthetic CDM uses combined HBR 1.0 m (X5 0.6 m + assumed 0.4 m secondary); CARA SDK test cases and
  Orrery not run (Orrery not on disk; CARA is MATLAB) — Appendix C validation item. Commitment point includes the
  activity's `requires_contact` constraint, which makes the worst case 5.9 h before TCA for a one-orbit burn.

## Design-review finding (provisional number)

- **S5-DR-33 — Minimum CAM lead time in O1 NOM-004.** The card's "lead time < 1 orbit is ineffective" excludes the
  half-orbit tangential burn that acts through its radial displacement (4Δv/n); for the synthetic near-crossing geometry it
  needs 17.0 mm/s retrograde versus 41.0 mm/s at one orbit. Recommend O1 state the minimum burn-to-TCA lead as half an orbit
  for radially designed burns, with the 180° yaw counted in the preparation time. Owner: O1, with S5.
- Also noted: the 500 m along-track rule (O1 §9.6.5) gives only a ×11 Pc reduction for the synthetic CDM (needs ×80);
  the text explains why (cos(φ/2) projection) without changing O1.
