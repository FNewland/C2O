# V1 Chapter 12 — changes log

## 2026-12-01 — Draft pass 1 (chapters 9–12 agent)

- Wrote `chapters/12_deployments_mass_alignment.md` (about 6 610 words): sections 12.1–12.4 per PLAN, four worked
  examples (test-verified torque margin with GEVS §2.4.5.3; torsion-pendulum design and error budget; the EOSAT-1 mass
  case with CG in the CDS box; alignment knowledge budget), seven problems with answers.
- Script `analysis/ch12_mass_deploy_align.py` (69 numbers → `NUMBERS_ch12.md`). Checks: S1 E-10 layout reproduces S1's
  CG to 0.1 mm and sums to 12.00 kg; roll-up 11.23 kg matches EOSAT1_SERIES_BASELINE (H6.3's 11.29 kg included a
  0.06 kg catbed estimate); deployed inertia derived from the stowed tensor within 7 % of S4 E1; pendulum period ratio
  check; RSS budget dominated by its largest term.
- Figures: `fig_v1_12_1_offload.png` (schematic), `fig_v1_12_2_cg_box.png`, `fig_v1_12_3_alignment.png`.
- Uses the series baseline mass values (11.23 kg / 0.77 kg) in place of PLAN's 11.29 / 0.71 kg.
- No new references.

### Design-review findings (provisional numbers)

- **V1-DR-121 — First transmission before the 45-minute rule** (series finding shared with V2; V1-X16). Beacon at about
  31 min (O1 Ch. 14), 14 min early against CDS §2.4.5 and LSP §6.2.10. Options: ≥ 45 min transmitter inhibit timer,
  launch-provider waiver, or longer separation timer. The timer and inhibit test of §12.1.3 verifies whichever is chosen.
- **V1-DR-122 — Unallocated mass must be located by measurement.** 0.77 kg (6.2 % of wet mass) at an assumed position;
  up to 2.8 mm of CG uncertainty in CDS X. Recommended: weigh units and harness during integration and reconcile with the
  measured mass properties before the CG and inertia are used for separation analysis or control gains.

### Note

- GEVS App. B hopes CubeSat deployments can be tested without gravity negation; for EOSAT-1's 0.535 kg panels the
  gravity torque (0.548 N·m) is about nine times an illustrative 60 mN·m spring, so an off-loading rig is required.
