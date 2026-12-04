# CHANGES — Chapter 16, appendices, front and back matter (drafting pass, 2026-12-01, agent S5d)

## Chapter 16
- Wrote `chapters/16_propulsion_verification_safety.md`: sections 16.1–16.7 as PLAN.md, five worked examples (pressure levels;
  leak allowances; inhibit probability; leak detection time; verification matrix), Tables 16.1–16.3, Figures 16.1–16.2,
  verification note, summary, 7 problems with answers.
- Scripts: `ch16_pressure_levels.py`, `ch16_verification_matrix.py` (generated from prop.yaml), `ch16_problems.py`; NUMBERS_ch16.md.
- Read ECSS-E-ST-32-02C Rev.2 full text (WebFetch, 2026-12-01): factors, PV definition, test requirements; recorded in
  `SOURCES_ch16.md`. X6's placeholder for factors is now filled (`EXTENSIONS_ch13.md`).
- PLAN open question 4 (MEOP 22 or 24 bar): answered by analysis as neither; MEOP should be the hot-case pressure (24.76 bar at
  50 °C) pending S2 (S5-DR-11). Chapter 16 uses 24.76 bar.
- **S5-DR-14** The two latch valves are parallel branches (one inhibit), and latch A is open at power-on in `prop_basic`; hardware
  inhibits in series are the EPS prop-line switch and the FCV (two of three). Options: launch with both latches closed and open A
  in LEOP, show independence; dedicated inhibit switch on deployment switches. Owner S5, V2, O1.

## Appendices (new files)
- `91_appendix_a_constants.md`, `92_appendix_b_derivations.md` (Gauss, J₂ rates, CW and 3Δv·t, 2D Pc, blowdown, spiral,
  preheat, offset momentum, optimum v_e), `93_appendix_c_tool_validation.md` (benchmarks per proposed tool with what the
  stand-in scripts achieved), `94_appendix_d_datasheet.md`, `95_appendix_e_glossary.md`, and `96_appendix_f_findings_register.md`
  (not in PLAN: the register of all findings with final IDs).

## Design-review finding renumbering (final IDs, Appendix F)
| Final | Provisional (chapter) |
|---|---|
| S5-DR-01 | S5-DR-01 (Ch 1) |
| S5-DR-02 | S5-DR-02 (Ch 4) |
| S5-DR-03 | S5-DR-03 (Ch 4) |
| S5-DR-04 | S5-DR-51 (Ch 5) + S5-DR-31 (Ch 10), merged |
| S5-DR-05 | S5-DR-61 (Ch 6) |
| S5-DR-06 | S5-DR-81 (Ch 8) |
| S5-DR-07 | S5-DR-82 (Ch 8) |
| S5-DR-08 | S5-DR-32 (Ch 10) |
| S5-DR-09 | S5-DR-33 (Ch 11, change log only) |
| S5-DR-10–14 | new in Ch 13, 15, 16 |
Chapters 1–12 were not edited by this agent (instructions: write only the named files); their in-text provisional numbers must
be replaced with the final ones by the editor (search for "S5-DR-" in chapters 01–12; Ch 11 should add "S5-DR-09" to its
NOM-004 discussion in §11.5).

## Front and back matter
- `00_front_matter.md`: title block, How to Use This Book (parts, EOSAT-1, findings, numbers, sources, conventions), Using This
  Book with the C2O Tools (simulator, scripts, tools status, licence boundary). Agrees with chapters 1–16 as drafted.
- `99_back_matter.md`: About, Licence, Acknowledgement of Generative AI, Colophon, adapted from O1 (no cards, no cover
  description; tools and spacecdf-common licences added).

## For the editor
- PLAN.md lists five appendices; the volume now has six (F added). PLAN.md not edited (not a named file).
- Chapter words (wc): Ch 13 7 400, Ch 14 5 300, Ch 15 6 100, Ch 16 6 000; appendices A–F 9 700; front 1 800, back 1 500.
