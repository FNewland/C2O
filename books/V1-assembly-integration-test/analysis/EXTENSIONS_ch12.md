# V1 — EOSAT-1 extension proposals from Chapter 12

Proposed changes to `EOSAT1_EXTENSIONS.md` for the editor to merge; values computed in `analysis/ch12_mass_deploy_align.py`.

## Addition to V1-X12 (Chapter 12)

Measurement budgets: CG 0.77 mm RSS (datum transfer 0.5 mm, table axis 0.3 mm, fixture tare 0.5 mm, assumed);
inertia 0.50 % with a torsion pendulum (fixture 0.020 kg·m², 3 s period, stiffness calibrated to 0.5 %, assumed).
Alignment knowledge budget star tracker to imager 21.8″ RSS (theodolite 5″ per cube, cube-to-instrument 10″ each,
launch and thermoelastic shift 15″, assumed), against 72″ NOMINAL pointing σ.

## Addition to V1-X13 (Chapter 12)

Off-loading rig required (gravity torque 0.548 N·m per panel); rig residuals ≤ 2 % of spring torque each. Torque margin
per GEVS §2.4.5.3 (FS_k 1.5, FS_v 2.0) measured before and after the environmental campaign and, if the rig fits, cold.

