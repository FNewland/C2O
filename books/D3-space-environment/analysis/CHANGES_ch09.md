# Changes — Chapters 9–12 drafting pass (2026-12-01)

One pass by a drafting agent; chapters 9–12 of PLAN.md (Part III, Plasma, atmosphere and surfaces). Files written
only under `books/D3-space-environment/` as listed below; no git operations; `sim/` read only.

## Written

| Chapter | File | Words (wc) | Worked example and headline result |
|---|---|---|---|
| 9 | `chapters/09_plasma_charging.md` | ≈ 7 600 | Floating potential −0.70 V (body); negatively grounded array worst case −30.6 V at 33.6 V, margin 2.46 to −75 V; max string voltage 82.7 V; 56 auroral crossings/day (6 in umbra, 47 dark min/day, August); internal charging behind 2.5 mm Al 7.3 × 10⁻⁵ pA/cm² orbit average (1 373 × below 0.1 pA/cm²) |
| 10 | `chapters/10_neutral_atmosphere_ao_uv.md` | ≈ 5 800 | 2-yr ram AO fluence 1.2 × 10²⁰ / 7.7 × 10²⁰ / 1.8 × 10²¹ (F70/140/200), 5.4 × 10²⁰ on the SWPC forecast; Kapton 3.5/23/54 µm, 16.3 µm forecast; side faces 3.7–4.8 % of ram; wing back 34 % of ram; UV 0–9 867 ESH over 2 yr |
| 11 | `chapters/11_vacuum_outgassing_contamination.md` | ≈ 5 300 | FPA-window deposit 6.0 nm (0.60 % at 443 nm) unbaked at Ed 100 kJ/mol; 23 nm (2.3 %) at 110; parts bake keeps ≤ 1.15 nm in every case; threshold Ed 101.4 kJ/mol; proposed X-8 = 1 % / 10 nm |
| 12 | `chapters/12_thermal_environment.md` | ≈ 5 200 | β −31.2° to −20.8°, eclipse 33.4–35.1 min, β* 68.1°; body single node 0.0 / +5.8 / +12.9 °C (cold/nominal/hot); wing sunlit 62.6–68.4 °C bracketing eps.yaml 65 °C |

Scripts (all run): `analysis/ch09_12_orbitlib.py` (shared: SGP4 via 00_baseline_check, Sun ephemeris, conical
shadow, body frame, vectorised IRBEM AE-8/AP-8 wrapper, IRBEM Lm), `ch09_charging.py`, `ch09_problems.py`,
`ch10_ao_fluence.py`, `ch10_uv_esh.py`, `ch10_problems.py`, `ch11_contamination.py`, `ch11_problems.py`,
`ch12_thermal_env.py`, `ch12_problems.py`, `ch09_12_numbers.py` (generates NUMBERS_ch09–12.md from the JSON
outputs). Data: `analysis/data/ch09_estar_aluminium.txt` (NIST ESTAR Al table), `ch09_*.npy`, `ch10_*.np[yz]`,
`ch11_*.npy`, `ch12_*.npy`.

Figures (200 dpi, `figures/out/`; scripts in `figures/scripts/`, shared style `ch09_12_style.py`):
fig_d3_09_1_ne_track, fig_d3_09_2_iv, fig_d3_09_3_internal, fig_d3_10_1_msis_profiles, fig_d3_10_2_ao_track,
fig_d3_10_3_fluence, fig_d3_11_1_residence, fig_d3_11_2_deposit, fig_d3_12_1_face_flux, fig_d3_12_2_equilibrium.

Number logs: `analysis/NUMBERS_ch09.md` … `NUMBERS_ch12.md`. New source: `analysis/SOURCES_ch09.md`
(FORSYTHE2024, plus facts read from NASA-STD-4005A, NASA-HDBK-4006A, NASA-HDBK-4002B, BANKS2004, GSFC-OUTGAS).
New extension value: `analysis/EXTENSIONS_ch11.md` (X-8).

## Independent checks run

- Ch 9: Debye length two routes (SI vs HDBK-4006A form, 0.05 %); floating potential closed form = numeric;
  stationary-sphere limit closed = numeric (−1.03 V); array fraction closed form 0.907 vs HDBK rule 0.90 and full
  numeric −30.6 vs −30.5 V; ESTAR 1 MeV value reproduced exactly; AE-8 MAX >1.5 MeV orbit average 1 067 vs
  Chapter 3's independent run 1 068 cm⁻² s⁻¹; umbra fraction 0.352 vs O1 0.351–0.372.
- Ch 10: drifting-Maxwellian flux vs Monte Carlo (≤ 0.06 %); cold-beam limit (0.11 %); H4 baseline reproduced
  (7.74 vs 7.75 × 10²⁰); CIRA-72 route within 21 %; ρ(513, F140) equals baseline H3 exactly; ESH script β range
  and eclipse fraction match O1 / power_budget.py; wing ESH/full-Sun 0.882 vs mean cos β 0.895.
- Ch 11: no-re-evaporation closed form 2.349 vs numeric 2.348 µg/cm²; mass-balance bound 23.5 nm; dimensional
  checks.
- Ch 12: plate view factor numerical integration vs closed form (5.6 × 10⁻⁶) and vs the simulator function run in a
  subprocess (identical); cylindrical vs conical eclipse (0.370 vs 0.371); β range vs O1 (0.1°); single-node body
  vs simulator network unit temperatures (2–16 K below, expected direction).

## Design-review findings (provisional numbers; the last agent renumbers)

- **D3-DR-40** (Ch 9) No conductive cover glass and no auroral surface-charging analysis; 47 dark auroral minutes
  per day. Options: analysis with ECSS-E-HB-20-06 auroral environment (recommended), ITO cover glass, grouting.
- **D3-DR-41** (Ch 9) X-1 2.5 mm vs NASA-HDBK-4002B's GEO-derived 110–130 mil rule: analysis shows internal
  charging ~1 000 × below the guideline, X-1 adequate; recorded so the GEO rule is not imposed by default.
- **D3-DR-50** (Ch 10) Wing backs modelled as bare PCB (`tcs.yaml`): exposed organic surface, 34 % of ram AO flux,
  7.8 µm (F140) / 17.3 µm (F200) proxy erosion; conflicts with X-7. Options: confirm supplier back finish (first),
  AO-resistant coating, coupon test.
- **D3-DR-60** (Ch 11) Imager contamination budget closes only for volatile condensables (Ed < 101 kJ/mol at
  −15 °C; fails at −20 °C for 100 kJ/mol) unless organics are parts-baked; decontamination duration/period not
  specified in the configuration. Options: parts bake (recommended), scheduled decontamination ≥ 5 days at +50 °C
  for the least volatile species, setpoint restriction.

Editorial observations (not findings): `simulation.yaml` comment quotes ~1 414 / ~1 322 W/m² for the
distance-scaled solar flux, which corresponds to S0 = 1 367 W/m², while the configured base value is 1 361 W/m²
(comment only). The array string voltage relation to the bus is S3's open finding; Ch 9 gives S3 the 82.7 V limit.
The imager cold survival case is S2's finding; Ch 12 cites it.

## Deviations from PLAN.md

- File slugs chosen: `09_plasma_charging`, `10_neutral_atmosphere_ao_uv`, `11_vacuum_outgassing_contamination`,
  `12_thermal_environment` (PLAN gives titles only).
- Ch 9 uses PyIRI (IRI electron density) because IRI-2020 Fortran builds need gfortran, absent here; PyIRI gives no
  temperature, so Te is an assumption (0.2 eV, 0.1–0.3 eV sensitivity). Internal charging uses AE-8 via IRBEM
  (SpacePy) directly, since `tools/raddose` does not exist; script names `ch09_charging.py` (covers the planned
  `09_floating_potential.py` and `09_internal_charging.py`).
- Ch 11 Figure 11.1 is a residence-time vs temperature plot instead of the planned TML/CVCM scatter: the GSFC
  database serves results through a reCAPTCHA-protected query and no export was available, and the volume does not
  invent database entries. Problem 11.1 uses data explicitly labelled as invented for the exercise. The planned
  "two bake-out plans" in Fig 11.2 became three plans plus a sensitivity case.
- Ch 12's simulator comparison uses the simulator's own view-factor function (run in a subprocess) and the
  network temperatures recorded in `docs/plan_2026-11/THERMAL_MODEL.md`, not a fresh simulator run.
- Ch 12 is 5 200 words, near the plan's 5 500; Ch 10 and 11 near their plan sizes.

## Open items for the author or editor

- PyIRI (FORSYTHE2024) to be merged into SOURCES.md; BANKS2004 Kapton-yield note can be closed.
- X-8 value (1 % at 443 nm) needs P1's confirmation; contamination-budget inputs (organic mass, CVCM per item,
  view factors, film absorption) are assumptions until the imager materials list exists.
- Wing back-side material (D3-DR-50) needs the array supplier's data.
- AE9 high-percentile check of the internal-charging margin (Ch 3 open question Q5).
