# S4 Chapter 2 — change log

## 2026-12-01 — First draft (agent pass S4a)

- Wrote `chapters/02_frames_representations.md` (about 5 600 words): ECI/TEME/GCRF and time scales, ECEF and GMST, Sun and β, LVLH and the EOSAT-1 nominal frame, unit frames and the ST2 alignment matrix, DCMs, Euler angles and gimbal lock, Euler axis, quaternions and both product conventions, Shepperd's method, MRPs and shadow sets, exponential map, attitude error, the EOSAT-1 convention stated once; WE2.1, WE2.2; seven problems with answers.
- Scripts: `analysis/ch02_frames_quaternions.py` (new; also the shared helper module for Chapters 1–4: an independent quaternion library, SGP4 orbit, GMST, Sun, frames). Numbers in `analysis/NUMBERS_ch02.md`.
- Figures: `fig_S4_02_1_frames`, `fig_S4_02_2_gimbal_lock`, `fig_S4_02_3_conventions`.
- Checks against the simulator: `quat_mult` is the Hamilton product; `quat_to_dcm` is the passive ECI→body DCM; `dcm_to_quat` agrees with an independent Shepperd conversion exactly for WE2.1; composition rule C(p⊗q) = C(q)C(p) confirmed numerically. No inconsistency found in `smo_common/attitude.py`.
- New source keys: SGP4-PY, EOSAT1-BASELINE (`SOURCES_ch02.md`).
- Plan deviation: none of substance; plan's 10⁻¹² agreement target for WE2.1 met exactly (difference 0).
