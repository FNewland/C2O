# S4 Chapter 1 — change log

## 2026-12-01 — First draft (agent pass S4a)

- Wrote `chapters/01_aocs_requirements_architecture.md` (about 6 700 words): functions, ECSS/NASA terms (Table 1.1), payload- and platform-driven requirements, ECSS-E-ST-60-10C requirement form, architecture classes, EOSAT-1 hardware (Table 1.4) and modes (Table 1.5), simulator model, life cycle; WE1.1, WE1.2; seven problems with answers.
- Scripts: `analysis/ch01_requirement_flowdown.py` (new). Numbers in `analysis/NUMBERS_ch01.md`.
- Figures: `fig_S4_01_1_aocs_blocks`, `fig_S4_01_3_unit_layout`, `fig_S4_01_2_arch_map` (scripts in `figures/scripts/`, PNG 200 dpi in `figures/out/`).
- **Design-review finding S4-DR-01 (provisional number).** The proposed RPE of E2 (6.7″ over the 8.4 s scene) is inconsistent with the configured capture rate gate (0.005 ° s⁻¹ gives 151.1″ of drift per scene, 22× the RPE). Options: (1) RPE window = band-to-band interval, band separation ≤ 91 lines (recommended); (2) tighten the gate 23× to 2.22 × 10⁻⁴ ° s⁻¹; (3) drop the scene RPE and rely on ground resampling plus an RKE requirement. Proposed E2 revision in `EXTENSIONS_ch01.md`.
- Plan deviations: Fig 1.3 is drawn from the configured EOSAT-1 mode accuracies rather than NASA-SOA-2026 survey ranges (the survey's tables have not been read; the chapter cites the survey only for the subsystem title). Problem 1.4 (map ten ECSS-E-ST-60-30C headings to NASA terms) replaced by a numerical two-axis pointing problem, because the standard's headings were not read on this pass; Problem 1.3 made numerical (Gaussian-beam pointing loss); Problem 1.7 added (band interval).
- Payload observation passed to P1 (not an S4 finding): the configured 244 Hz line rate gives square pixels at 450 km (210.8 Hz needed at 513 km), as `payload.yaml` already notes.
- No edits outside the S4 volume; no git commit.
