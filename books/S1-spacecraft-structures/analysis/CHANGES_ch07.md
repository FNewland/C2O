# S1 Chapter 7 — change log

## 2026-12-01 — First draft (agent S1b)

**Written.** `chapters/07_joints.md` (about 5 600 words): §7.1–7.9 per PLAN.md, four worked examples, one table, four
figures, eight problems with answers.

**Scripts and outputs.** `analysis/ch07_joints.py` → `out/ch07_joints.json` (reads `out/ch06_plates.json`);
`NUMBERS_ch07.md`. Figures `fig_s1_07_1_preload`, `_2_joint_diagram`, `_3_imager_mount`, `_4_separation`.

**Sources read this pass.** ECSS-E-ST-32-10C Rev.2 Corr.1 (Table 4-4 joints; clause 4.1.5.2 KLD typical 1.2 for joints,
inserts, sandwich discontinuities; bolt preload not covered by Table 4-4 → ECSS-E-HB-32-23) and NASA-STD-5020B (Table 3
preload variation 25 % lubricated / 35 % non-lubricated for torque control, non-separation-critical; Table 1 relaxation
5 %; §4.4.6 friction ≤ 0.20 bare cleaned metal, ≤ 0.10 other surfaces, no friction at ultimate; Eq. 8–9 φ and n), both
already in SOURCES.md. No new references.

**Open item for the editor.** The text extraction of ECSS-E-ST-32-10 Table 4-4 was ambiguous for the gapping/sliding
"other" cells; Chapter 7 uses 1.1 on DLL (× KLD 1.2 → 1.98 on limit) and says in the text that the cell must be
confirmed against the published table.

**Results.** Imager joint (four M3 A286, 1.2 N·m): separation +1.24, bolt tension at ultimate +0.91, but slip −0.57
(μ 0.10) / −0.14 (μ 0.20) under the lateral 3σ load → design decision: two Ø3 dowel pins (70.7 MPa at ultimate).
Thermal preload ±131.0 N for ±40 K. Hinge-bracket M2.5 slip −0.11 coated / +0.78 bare faying surfaces. Staking removes
159 MPa 3σ lead bending.

**Plan deviations.** `tools/boltjoint` does not exist; methods in the script. PLAN problem 8 (reproduce an RP-1228
example) replaced by a torque-for-65 %-yield problem, because the RP-1228 example values were not re-read in this pass
and could not be quoted. Figures renumbered in order of appearance (preload 7.1, joint diagram 7.2, mount 7.3,
separation 7.4; PLAN had 7.1 joint diagram, 7.2 preload, 7.3 separation, 7.4 mount). One script instead of four.

**Design-review findings.** None against the baseline (the slip result concerns S1's own proposed joint and is resolved
in the chapter).

Nothing outside the named files was changed. No git commit.
