# V1 Chapter 11 — changes log

## 2026-12-01 — Draft pass 1 (chapters 9–12 agent)

- Wrote `chapters/11_emc_magnetics.md` (about 6 330 words): sections 11.1–11.5 per PLAN plus a polarity-test
  subsection, two worked examples (receiver desensitisation against the uplink budget; dipole measurement by
  least-squares fit and the disturbance torque), seven problems with answers.
- Script `analysis/ch11_emc_magnetic.py` (72 numbers → `NUMBERS_ch11.md`). Checks: zero interference returns the
  clear-sky margin; received power minus sensitivity equals the margin; noise-free dipole fit error 2.6e-18 A·m²;
  equatorial field half the axial; torque inside the `aocs.yaml` bound.
- Figures: `fig_v1_11_1_desense.png` (schematic), `fig_v1_11_2_dipole.png`, `fig_v1_11_3_ripple.png` (synthetic,
  labelled).
- No new references.

### Cross-volume notes for the editor (no finding raised)

- Uplink margin at 5°: V1 computes 42.1 dB with the manual's EIRP 53 dBW and T_sys 800 K and `ttc.yaml` losses; S8 N3
  gives 39.7 dB with its own loss set. Conclusions unaffected; S8 owns the budget.
- S8 E11 states the desense criterion as "≤ −10 dB relative to receiver noise floor, i.e. ≤ −135 dBm in the 4 kHz TC
  bandwidth". With S8's own T_sys of 649 K the floor in 4 kHz is about −134.4 dBm, so −10 dB is about −144.4 dBm; with
  the manual's 800 K V1 gets −133.5 dBm floor and a −143.5 dBm limit. The S8 figure of −135 dBm appears to be the floor,
  not the −10 dB limit. Editor to reconcile with S8.
- The −10 dB limit lies below kT₀ per hertz (−179.6 vs −174.0 dBm/Hz); the chapter specifies a 1 dB-NF preamplifier,
  10 Hz RBW for spurs and a terminated-port reference for broadband noise, or a receiver-threshold test as the
  alternative.
