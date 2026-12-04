# V1 Chapter 2 — changes log

## 2026-12-01 — first draft (pass 1)

- Wrote `chapters/02_verification_planning.md` (about 7 000 words): sections 2.1–2.6, worked example 2.1 (30-requirement EOSAT-1 VCD, coverage rules C1–C5, UniSat-1 benchmark), Tables 2.1–2.2, Figures 2.1–2.3, 8 problems with answers.
- Script `analysis/ch02_vcd_eosat1.py` (prototype of `tools/vcd` / TOOL_MAP T1, which is not built); `--md` prints Table 2.1. Numbers in `NUMBERS_ch02.md`.
- **Deviation from PLAN.md.** Requirements are held in the script, not in `analysis/data/eosat1_requirements.yaml`, because the task limited the files this pass may create; the editor may move them to a data file when `tools/vcd` exists.
- **Design-review finding V1-DR-02 (provisional): first RF transmission at about 31 min, before the CDS 45 min rule** (series-baseline shared finding, V2/V1; V1-X16). V1 position: flight-software beacon inhibit verified in V13; waiver as fallback.
- **Design-review finding V1-DR-03 (provisional): LSP 70 °C bake-out against the battery limits** (−25 K to red-high, −10 K to BPX discharge max; V1-X08). Chapter 5 owns the plan.
- Coverage findings recorded for the plan: thermal balance test traces to no requirement (proposed R31, model correlation); end-of-life power closed by an unvalidated model (proposed solar-array illumination test in the initial CPT).
- Nothing outside the named files was changed. No git commit.
