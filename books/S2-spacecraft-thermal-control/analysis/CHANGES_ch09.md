# S2 Chapter 9 — change log

## 2026-12-01 — Drafting pass 1 (chapters 9–12 agent)

- Wrote `chapters/09_heaters_thermostats.md` (about 7 100 words): sizing, authority and time constant, thermostats
  and hysteresis, duty and eclipse energy, software/mechanical control, FDIR and load shed, heater hardware,
  EOSAT-1's three heaters; WE9.1–WE9.4 plus FDIR duty-limit, stuck-on and open-circuit examples; 8 problems.
- New scripts: `analysis/ch09_harness.py` (shared network harness for ch09–ch12; simulator parser and flux routine,
  independent integrator) and `analysis/ch09_heater_duty.py`. Numbers in `analysis/NUMBERS_ch09.md`.
- Figures: `fig_S2_09_1_thermostat`, `fig_S2_09_2_sizing`, `fig_S2_09_3_catbed` (scripts in `figures/scripts/`).
- `tools/thermnet` does not exist yet (TOOLS.md, tools/TOOL_MAP.md "plan only"); the harness stands in and the text says so.
- Plan deviations: script names follow the brief (`chNN_<topic>.py`) instead of PLAN.md's `09_heater_duty.py`;
  extra worked examples (FDIR duty limits, stuck-on/open-circuit) added to §9.3–9.5.

### Design-review findings (provisional numbers; last agent renumbers)

- **S2-DR-91 — FDIR heater duty limits starve the battery heater.** `fdir/fault_propagation.yaml` load-shed stage 1
  (50 %), undervoltage cascade (30 %), stage 2 (0 %) and stage 3 (10 %) apply to all three heaters including the
  battery. In the cold-season load shed (β −20.8°) the battery minimum becomes +2.5 / −3.6 / −15.4 / −11.1 °C
  against the 0 °C charge limit. Stage 3 re-enables 10 % after stage 2 set 0 %. Options: exempt the battery heater
  (recommended); lower the battery band in load shed (e.g. +2/+5 °C); inhibit charging below 0 °C (moves the problem
  to S3). Owner: S2 with S3, S7, O1.
- **S2-DR-92 — BPX integrated 6 W heaters vs configured 8 W (PLAN.md Q2).** With 6 W the conservative worst-cold duty
  is 70.0 %, exactly the GEVS limit, with no reserve for the 24 V derating (0.69 of rating). Options: confirm the 8 W
  heater; reduce the battery mount leak; accept the energy-conserving convention after correlation.
- **S2-DR-99 (minor) — simulator duty limit switches off a stuck-on heater.** In `tcs_basic.tick` the duty-limit rule
  is applied after the stuck-on state, so a 0 % limit stops a "stuck" heater; real hardware would need line 5 opened.
  Teaching risk only.
- Minor documentation note (not numbered): `manual/03_tcs.md` §3.1 says the battery heater is "the only active thermal
  control element", contradicting §3.1's own note on the OBC and catalyst-bed heaters.
