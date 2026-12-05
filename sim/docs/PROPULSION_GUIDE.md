# EOSAT-1 Propulsion Guide (Phase D)

**Scope:** propulsion exists for **debris-avoidance manoeuvres**, **limited
orbit maintenance** (drag make-up / semi-major-axis biasing) and the
**end-of-life disposal**. It is deliberately minimal. Since 2026-12 it is an
iodine gridded-ion thruster; design note and arithmetic:
`docs/compliance/EOSAT1_IODINE_BASELINE.md` (repository root). The earlier
LMP-103S monopropellant module would have been a Canadian controlled good if
built (`docs/compliance/CGP_EXPORT_REVIEW.md`, finding F1).

> **Author ruling Q3 (amended 2026-10-30):** disposal is by end-of-life
> perigee lowering with the existing thruster, sized for re-entry within
> 5 years even at solar minimum. The earlier "1.7–4.8 years, no deorbit
> capability" was derived at 450 km.

**Natural decay from 513 km** (B = 77.9 kg/m², drag decay integrated to 120 km
with the CIRA-72 exponential atmosphere for mean activity and 0.35 × that for
solar minimum, the method and scaling of the original sizing) is about
**5.0 years at mean solar activity and 14 years at solar minimum** — outside
the 5-year rule. Commanding the wings broadside (B ≈ 8.3 kg/m²) would bring it
to about 0.5 / 1.5 years, but that needs a working attitude and is not
modelled; it is a backup, not the plan.

**Disposal (NOM-014):** lower the perigee from 513 km to **390 km**: 34.3 m/s
impulsive, **35.6 m/s** as about **460 retrograde arcs of 20 min**, one per
orbit, centred on the apogee and moved with it as J2 turns the apsides
(−3.5°/day), about 30 days. Residual lifetime **~1.5 years (mean), ~4.2 years
(solar minimum)**. Then latch the propulsion inhibit, switch the line off,
spin down the wheels, switch off the battery charge regulator and silence
the transmitters. About 300 g of solid iodine stays on board; unheated, it
holds no pressure.

## Hardware

NPT30-I2-class iodine gridded-ion thruster (ThrustMe NPT30-I2-1U brochure and
Rafalskyi et al., *Nature* 599, 411–415, 2021): solid iodine in a heated
porous reservoir, an RF discharge, screen and accelerator grids, two filament
neutralisers. One thruster on the −X face thrusting along **+X body** —
prograde in the nominal nadir attitude; a retrograde arc requires a
deliberate 180° yaw (INERTIAL hold).

| Parameter | Value |
|---|---|
| Thrust | 0.80 mN in N1 (≤ 60 W), 0.35 mN in LOW (≤ 50 W); unit range 0.3–1.1 mN |
| Isp | 1165 s design (paper's typical flow 0.07 mg/s at 0.8 mN); unit "up to 2400 s" |
| Iodine | 0.378 kg solid, 19 g unusable residual |
| Reservoir | warm-up to ≥ 80 °C, 20 W × ~12 min (4 Wh) via `HEATER_THRUSTER` (S8 func 42); 85/95 °C thermostat; 110 °C limit (iodine melts at 113.7 °C) |
| Ignition | 60 s, 35 W: neutraliser filament, RF start, grid HV |
| Wet unit | 1.2 kg, 96 × 96 × 113 mm |
| **Total ΔV** | **~354 m/s** |

**ΔV budget (2-yr active phase + disposal):** drag make-up 15.1 + SMA/LTAN
biasing 3.0 + CAM (6 × 0.1) 0.6 + commissioning/cal 1.0 + eccentricity
control 1.6 (1.5 / 0.928 arc efficiency) + **disposal 35.6** (34.3 / 0.964) =
56.9, plus margins 5 % (2.8) and 10 % (6.0) = **65.8 m/s required** against
about 354 m/s of iodine capability. Iodine does not limit EOSAT-1. Three
things do: **firing time** (283 h of a ~1500 h rating), **firing cycles**
(~850 arcs against 109 cycles in the published ground qualification, a
verification gap) and **daylight power** (60 W of firing against 45 W of
orbit-average generation at end of life). Keep `prop.dv_remaining` (0x0B0C)
≥ 40 m/s, 170 h of firing life and 500 cycles in reserve from mid-mission.

Typical arcs: one N1 arc of 20 min gives 0.078 m/s (0.14 km of SMA); a
0.1 m/s CAM fires for ~26 min after a 12-min warm-up, so it is committed at
least an orbit before TCA; drag make-up is about two arcs a week. A 1.0 m/s
prograde change raises SMA 1.79 km and shifts pass times ~34 s/day.

## State machine and interlocks

`SAFED(0) → ARMED(1) → IGNITION(4) → FIRING(2)`, plus latched `INHIBIT(3)`
after a second abort (cleared only by `PROP_INHIBIT_CLR`). Two-step arming:
`PROP_SET_BURN` (≤ 0.5 m/s) must precede `PROP_ARM` (code 0xA5C3) by
≤ 300 s. The arm interlocks (reservoir 80–110 °C, iodine > 19 g, AOCS mode ∈
{4,5,9}, att_error < 2°, SoC > 45 %, phase NOMINAL, not in eclipse, selected
neutraliser healthy, no inhibit, burn loaded) return **distinct S1(8) codes**
and set their bit in `prop.arm_inhibit_mask` (0x0B15) — the single most
useful trainee parameter.

On-board aborts during ignition or firing: att_error > 2°, reservoir < 75 °C
(flow too low) or > 110 °C, eclipse entry, neutraliser failure, grid short,
1800 s watchdog, EPS `prop` line shed. S19 autonomy: rules 8001–8006 (abort
on 0x0217, abort on reservoir out of band, heater off on reservoir hot,
inhibit on iodine loss, disarm on safe mode, abort on SoC critical). An
aborted arc's **partial ΔV still perturbs the orbit** — post-burn OD is
mandatory.

A **hot reservoir leaks iodine** even without a discharge (no valve): the
model scales the firing flow by vapour pressure, about 0.07 mg/s at 90 °C.
Warm up just before the arc and switch the heater off after it.

## Orbit integration (the part that makes it real)

A finite arc is integrated at ≤ 1 s sub-steps; the resulting ΔV
(along-track × cos θ + lateral × sin θ, θ = att_error) is applied to SGP4 as
**one impulse at the arc mid-point** via a 6-parameter TLE differential
correction (equinoctial-parameterised; 3–6 iterations, sub-mm residual;
divergence → event 0x0812, orbit unchanged). For a 20-min arc this
overstates an apsis change by 1/0.964 (taught in S5, not modelled). Each
applied arc bumps `epoch_version` (0x0B19, `/api/state`): planner and MCS
treat it like a time jump, drop contact/ground-track caches and adopt the
new TLE. Breakpoints serialise the element set (`orbit_elset`).

During IGNITION and FIRING the engine **clamps time acceleration to ≤ 10×**
(event 0x0811 `PROP_SPEED_CLAMPED`): a 20-min arc takes 2 min of wall time.

## Power and thermal

EPS line 8 `prop` (default OFF, **last** in the shed order — shedding it
mid-arc triggers the abort; overcurrent trip 4.0 A). Billing follows the
actuator state: 2 W PPU with the line on, 35 W ignition, 60 W firing, +20 W
while the reservoir heater runs. The reservoir is the TCS `thruster` node
(`tcs.temp_thruster` 0x0409, heater state 0x041B, 200 J/K, 0.057 W/K to the
thruster body): manual via func 42, thermostat 85/95 °C via
`HEATER_AUTO_MODE circuit=2`. About 27 % of the firing power leaves as the
beam, 5 % back-heats the reservoir, the rest heats the thruster body, which
dumps it through a doubler to the −X panel. An arc is a **power activity**:
about 27 Wh per orbit, 17 W orbit-average; generation/load is 1.13 at end of
life with one 20-min arc per orbit.

## Interfaces

- **Commands:** S8 funcs **108–118** (`PROP_ARM` 108, `PROP_DISARM` 109,
  `PROP_SET_BURN` 110, `PROP_EXECUTE` 111, `PROP_ABORT` 112,
  `PROP_NEUT_SELECT` 113, `PROP_SET_THRUST_MODE` 114, `PROP_SET_LIMITS` 115,
  `PROP_INHIBIT_SET/CLR` 116/117, `PROP_GET_STATUS` 118) + func 42 heater,
  func 45 heater auto mode. Funcs 113/114 were the latch-valve commands of
  the retired monopropellant module.
- **Telemetry:** block **0x0B00–0x0B21** (0x0B01 tank pressure, 0x0B05
  catbed and 0x0B06–0x0B08 valves retired); **HK SID 9** at 8 s (disabled at
  power-up, `HK_ENABLE sid=9`). EPS line params 0x014A/0x014B; TCS
  0x0409/0x041B. Ground-derived 0x0808 `prop.reservoir_ready_eta`.
- **Events:** **0x0800–0x0813** (0x0806–0x080A are reservoir cold, reservoir
  hot, ignition failed, grid short, neutraliser fault; 0x0813 beam on).
  **S12:** reservoir band and alarm, iodine low, low Isp, ΔV envelope.
  **S19:** ea_id 8001–8006.
- **Procedures:** **NOM-004** (planning), **NOM-013** (execution; the book's
  NOM-005), **NOM-014** (end-of-life disposal), **CTG-028** (anomaly; the
  book's CTG-006, and "SID 5/propulsion" is SID 9 here). OBCP 4
  (`obcp/04_orbit_manoeuvre.yaml`) is the on-board timed arc. Planner
  activity `orbit_manoeuvre` (one arc).
- **Training scenarios:** `prop_neutraliser_failure`, `prop_slow_leak`,
  `prop_underperformance`, `prop_burn_eclipse_power`,
  `prop_attitude_loss_mid_burn`.

## Model limitations (taught, not simulated)

One thruster, one axis — no thrust-vector steering, no thruster
desaturation (NOM-007 stays magnetorquer-only). No discharge plasma physics:
thrust is locked to the mode set point and degraded only through the
`thrust_degraded` failure. Grid erosion against time, plume back-flow,
iodine deposition and RF EMC are taught in S5, not modelled. The disposal is
flown as ordinary retrograde arcs; the decay and re-entry that follow are not
simulated. No plane changes, orbit raising, phasing, rendezvous, closed-loop
orbit control, or real conjunction screening (CAM is a scripted scenario
input). Mass is telemetry only (no inertia coupling). Drag decay is whatever
SGP4's B* gives — the ΔV budget above is an offline sizing calculation, not
a live feedback loop.
