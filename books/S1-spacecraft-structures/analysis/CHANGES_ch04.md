# S1 — Change log, Chapter 4

## 2026-12-01 — Drafting pass (chapters 1–4 agent)

**Written.** `chapters/04_factors_margins_and_verification.md` (about 6 500 words). Sections 4.1–4.8 per PLAN.md (§4.4.3
buckling and joint margins added). Worked examples 4.1 (ECSS chain), 4.2 (one element under ECSS, GEVS, NASA-STD-5001B,
D1), 4.3 (rail-end bearing margin), 4.4 (mass budget at CDR). EOSAT-1 factor set Table 4.5. Eight problems with answers.

**Scripts.** `analysis/ch04_factor_chain.py`; numbers in `analysis/NUMBERS_ch04.md`. `tools/structloads` does not exist
yet; the chain is computed by the script.

**Figures.** fig_s1_04_1_factor_ladder, fig_s1_04_2_factor_compare, fig_s1_04_3_mos_template.

**Design-review finding.**
- **S1-DR-03 (provisional)** — With D1 Table 8.4 margins at CDR, EOSAT-1's predicted dry mass is 13.024 kg against the
  configured 12.0 kg; the 0.77 kg unallocated covers 42.9 % of the 1.794 kg of margin required. Predicted wet 13.424 kg
  leaves 16.1 % to the 16.0 kg 6UXL allocation (15.0 % with E-14). Options: (a) declare 12.0 kg as CBE + unallocated and
  hold margins against the 15.6 kg dry allocation, no simulated value changes (recommended); (b) raise configured dry mass
  to 13.0 kg (cross-volume effects on Δv, inertia, power, thermal); (c) reduce CBE. Editor to decide whether the series
  baseline states the margin policy against the dispenser allocation.

**Consistency notes for the editor.**
- WE 4.3 uses the E-09 temper 7075-T7351 (typical σ_y 435 MPa) and gives MoS_y 35.6 at Phase B. NUMBERS H6.7 used
  typical 7075-T6 (503 MPa) and gives 41. Chapter 5 (another agent) quotes "MoS 41 on yield, NUMBERS H6.7" for the rail
  end; the two should be aligned on the E-09 temper (35.6), or H6.7 annotated as a T6 value.
- D1's teaching factors (1.25/1.5) are reconciled in §4.3 and Table 4.2, as the PLAN's interface table asks.
- Chapters 1–4 use blockquoted worked examples and numbered reference lists in O1/D1 style; some sibling chapters use
  bold headings and bulleted key lists. The editor may harmonise.
