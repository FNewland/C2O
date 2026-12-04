# CHANGES — Chapter 4, Dispensers and separation systems

**2026-12-03, first drafting pass.** Wrote `chapters/04_dispensers_separation.md` (about 5 600 words), sections 4.1–4.8 and worked example 4.9. Scripts `analysis/ch04_dispenser_fit.py` (mass, envelope, CG, inertia, ejection, tip-off) and `analysis/ch04_detumble.py` (independent rigid-body B-dot model; it does not import `sim/` code — the plan asked to run `aocs_basic`, replaced by this model to keep the MIT/GPL boundary and checked against the `aocs.yaml` simulator sweep value 4 322 s). Figures 4.1–4.3. The `launchkit dispenser` tool named in PLAN/TOOLS does not exist (TOOL_MAP names it T19 `launch_if`, not built), so the chapter uses its own script.

No CSD or NRCSD numbers used (sources still pending in SOURCES.md). CG and stowed-wing geometry taken from S1 E-10.

Design-review findings (provisional):
- **V2-DR-03 — EOSAT-1 depends on a dispenser-specific mass and length allowance** (−0.40 kg vs CDS 6U; 25.5 mm too long for a 340.5 mm rail). Options: EXOpod 6UXL with allowance in the ICD and CDS waiver (reference); mass reduction; redesign to 340.5 mm.
- **V2-DR-05 — Stowed-wing protrusion (14.85 mm outboard of the ±Y rail planes per S1 E-10) must be confirmed against the 6UXL envelope drawing**; EXOpod Table 1 tabulates 39.5 mm in its X (= EOSAT-1 Y), face assignment unconfirmed. Also: `geometry.yaml` Y = 226 mm is rounded; the rail drawing must call 226.3 ± 0.1 mm.

Notes for the editor: unguided tip-off bound 30.2°/s for the 5.1 mm CG offset vs EXOpod's < 10°/s expectation; detumble from 10°/s 3 248 s mean (0.57 orbit). PyYAML parses `5.0e5` in aocs.yaml as a string (YAML 1.1); scripts cast to float.
