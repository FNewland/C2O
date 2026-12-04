# S1 — Change log, Chapter 13

## 2026-12-01 — Drafting pass (agent for Chapters 12–14, appendices, front and back matter)

**Written.** `chapters/13_structural_test.md` (about 7 100 words): §13.1–13.10 per PLAN.md, four worked examples (13.1 level
derivation, 13.2 sine burst, 13.3 signature prediction, 13.4 interface-force prediction and notching), four tables, four
figures, nine problems with answers.

**Scripts.** `ch13_test_levels.py`, `ch13_signature.py` (uses the Ch. 14 stick model), `ch13_problems.py` →
`out/ch13_*.json`; `NUMBERS_ch13.md`; `SOURCES_ch13.md` (ECSS-E-ST-10-03 Table 4-1 tolerances and clause 6.5.2 criteria read).

**Figures.** fig_s1_13_1_test_spec, _2_signature, _3_notching, _4_test_flow.

**Results.** Envelope 8.19 g rms (breakpoint integral and numerical maximum agree); tolerance band 6.76–11.57 g rms,
overall ±10 % 7.37–9.01 g rms; sine burst 12.5 g axial / 21.25 g lateral at 25 Hz (4.3 % overshoot from the 122.5 Hz mode,
stroke-limited below 20.5 Hz laterally); 3σ interface force about Y 2 942 N vs 2 584 N strength-test force at Q = 10
(notch −1.3 dB at 352–431 and 584–714 Hz); a 15 % imager-joint stiffness loss passes the ECSS system criterion and shows only
on the imager channel → unit-level criteria added to the specification.

**Plan deviations.** The 5 % frequency-shift criterion is the ECSS one (clause 6.5.2.7), not an assumed practice as PLAN
said. WE 13.2 of the plan (pre-test prediction) is split into WE 13.3 (signature) and WE 13.4 (interface force and notch);
WE 13.4 of the plan (sequence and duration) is §13.10.3. Axial notching left to the Ch. 10 FE axial modes (Ch. 8 models
only the lateral planes). EXOpod "TestPod" not named as a product (not in SOURCES.md); a generic test pod is described.
NASA-STD-7001 not used (content not read).

**Notes for the editor.** Ch. 8 allocates the imager bracket ≥ 384.7 Hz (S1-X8-02) while H5/WE 9.1 use 300 Hz; at 384.7 Hz
the imager response is 15.5 g rms, 46.6 g 3σ, 503 N (stated in §13.10.1).

**Design-review findings.** None against the baseline (the notch and the unit-level criteria are test-specification
decisions).

Nothing outside the named files was changed. No git commit.
