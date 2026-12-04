# CHANGES_ch10 — Chapter 10, Finite element modelling with open solvers

## 2026-12-01 — first draft

- Wrote `chapters/10_finite_element_modelling.md` (about 7 500 words): sections 10.1–10.8 as PLAN.md, four worked
  examples, five figures, five tables, summary and nine problems with answers.
- Installed Gmsh 4.15.2 (pip) and CalculiX ccx 2.21 (apt `calculix-ccx`) in the drafting environment. Scripts:
  `ch10_fe_common.py` (Gmsh/ccx route, parsers, ground springs), `ch10_fe_benchmarks.py`, `ch10_eosat1_fe.py`,
  `ch10_eosat1_post.py` (no solver needed), `ch10_fe_modeshapes.py`, `ch10_wall_variant.py`, `ch10_problems.py`.
  Cached results `out/ch10_*.json` and `out/ch10_eosat1_mesh.npz`, so figures rebuild without the solvers.
- Headline results: SSSS benchmark S8R within 0.72 % on 28 elements (converges to −0.26 %); EOSAT-1 model passes the
  ECSS-E-ST-32-03 checks (six rigid modes, strain energy 7.6e-16 J, reactions 12.4000 kg); first mode 123.5 Hz,
  3.163 kg (Ch. 8 lumped 122.5 Hz, 3.157 kg); imager 13.43/10.10/13.19 g rms vs WE 9.1 13.72; deck MoS +8.19/+9.76.

**Model checks that found errors (reported in the text as teaching cases):** spiders sharing deck nodes gave two
spurious zero-energy modes; `*DLOAD` without `OP=NEW` accumulated gravity cases; enforcing rigid motion through ground
springs did not move the structure (the check enforces motion on structural nodes instead).

**Design-review finding S1-DR-32 (provisional number).** AOCS unit on the 3 mm plain +Z deck and −Y wall at 191.5 Hz
(184.9 Hz on the finest mesh), below Chapter 8's 200 Hz allocation. Options: ribbed +Z (and mid) deck; strut to the
+Y wall; accept after coupled random analysis. Recommended: ribbed deck.

**Mass-budget observation (for Ch. 12 / editor).** The FE CG is (0.00, −5.14, +3.37) mm against H1b's
(0.0, −5.1, +0.4) mm; the 3.0 mm in Z is the deck mass distribution (−Z deck 0.133 kg, others 0.3335 kg) that the
budget lumps at the centre. With the decks at their stations the budget and model agree to 0.04 mm. Recorded as
S1-X10-03.

**Plan deviations.**
- The CalculiX manual §5.1 cantilever is replaced by an Euler–Bernoulli cantilever benchmark (B32 and S8R) and the
  SSSS plate; the manual example's inputs were not re-read in this pass.
- Analyses run with ccx 2.21 while CCX-2.24 is cited (keywords unchanged; noted in SOURCES_ch11.md).
- Wings, imager and propulsion module are oscillators (as Ch. 8) instead of rigid point masses; walls use a
  bending-equivalent thickness (S1-X10-01); −Z deck is the Ch. 6 ribbed plate as an equivalent shell with rib-stress
  recovery; stowed wings on the ±X faces (S1-DR-01).
- `tools/fe-route/` does not exist; the scripts are its prototype. code_aster cross-check left as Problem 10.7.
- Figures `fig_s1_10_1`–`fig_s1_10_5` as planned; Fig 10.5 shows an EXPLAINED status for the CG row.
