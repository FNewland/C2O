# S1 Chapter 6 — change log

## 2026-12-01 — First draft (agent S1b)

**Written.** `chapters/06_plates_panels_sandwich.md` (about 6 400 words): §6.1–6.6 per PLAN.md, four worked examples,
two tables, four figures, eight problems with answers.

**Scripts and outputs.** `analysis/ch06_plates.py` → `out/ch06_plates.json` (FD solver SSSS/CCCC with ghost nodes and
Richardson; Rayleigh–Ritz with Legendre basis and exact null-space point/edge constraints; Navier series isotropic,
orthotropic and sandwich with shear); `NUMBERS_ch06.md`. Figures `fig_s1_06_1_plate_modes`, `_2_fd_convergence`,
`_3_sandwich_modes`, `_4_holddowns`.

**Checks run.** Ritz reproduces SSSS closed form (47.5726245 Hz) and three zero rigid-body modes free-free; Ritz vs FD
on SSSS + centre point (86.38 vs 86.38 Hz); FD O(h²) convergence; Ritz basis convergence for point supports
(degree 8–16); H4 reproduced (47.57 Hz, FD 47.572 Hz).

**Design-review findings.**
- **S1-DR-01 (provisional; first recorded by Chapter 1).** Stowed wings cannot lie on the 100 mm ±Y faces; Chapter 6
  adopts the ±X stowage and adds that hold-down points need solid lands in the ±X walls, and that the −X stowed wing
  covers the thruster and UHF dipole until deployment (O1, S8).
- **S1-DR-22 (provisional).** E-06's four hold-down points give a stowed-panel f1 of 13.98 Hz < 40 Hz RPUG minimum
  (system first mode 13.97 Hz in Chapter 8). Options: FR-4 on twelve points (127.97 Hz), honeycomb 0.3/5/0.3 on six
  points (267.3 Hz), thicker FR-4 (5.94 mm for four points), composite stack, waiver. Recommended honeycomb on six or
  FR-4 on twelve; Chapter 8 carries FR-4 on twelve as baseline. Proposed amendment S1-X6-03 (editor ruling needed).
  Chapter 14 (another agent) already cites S1-DR-22 with 127.97 Hz.

**Other results.** −Z deck: imager rocking governs; only the 12 mm ribbed deck (0.133 kg) exceeds 300 Hz (479.3 Hz);
sandwich deck rocks at 194.8 Hz because of core shear under point loads; bracket allocation ≥ 384.7 Hz. OBC board on
four standoffs 134.1 Hz, 3σ 38.3 g, 0.529 mm; centre standoff → dominant 410.1 Hz, 0.105 mm.

**Plan deviations.** One script instead of `06_plate_holddowns.py`, `06_sandwich.py`, `06_pcb.py`. WE 6.3 compares four
constructions (plain, two ribbed, sandwich) instead of two, because rocking, not strength, decided it. Fig 6.3/6.4
swapped relative to PLAN so figures number in order of appearance (sandwich modes 6.3, hold-downs 6.4). Point-support
results by Rayleigh–Ritz (Leissa tabulated point-support values were not re-verified in this pass, so none is quoted).

**Assumptions to replace.** Honeycomb core properties; insert allowable 1000 N; deck clear span and simple support;
board mass 0.100 kg; hold-down inset 10 mm.

Nothing outside the named files was changed. No git commit.
