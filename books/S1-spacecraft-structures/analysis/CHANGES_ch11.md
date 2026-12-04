# CHANGES_ch11 — Chapter 11, Mechanisms and deployables

## 2026-12-01 — first draft

- Wrote `chapters/11_mechanisms_deployables.md` (about 8 700 words): sections 11.1–11.8 as PLAN.md, five worked
  examples, five figures, six tables, summary and eight problems with answers.
- Scripts: `ch11_spring_sizing.py`, `ch11_deploy_dynamics.py`, `ch11_burnwire.py`, `ch11_tipoff.py`,
  `ch11_wing_loss.py` (runs `sim/tools/power_budget.py` on temporary config copies), `ch11_deploy_tm.py` (production
  `EPSBasicModel`, driven as `power_budget.py` drives it), `ch11_problems.py`. Nothing in `sim/` modified.
- Re-read ECSS-E-ST-33-01 clauses 4.7.5 and 4.8 and EXOpod Nova §2.3/§2.5 (WebFetch, 2026-12-01); additions in
  `SOURCES_ch11.md`. New design values in `EXTENSIONS_ch11.md` (S1-X11-01 to -04).
- Headline results: T_min 68.5 / 56.5 mN·m; springs give margins +0.20 / +0.16; wing deploys in 0.69 s; fold latch
  absorbs 0.56 J; clamp ≥ 103.7 N per snubber (random governs); burn wire 0.224 Ω, cuts in 0.87 s at 1.5 A;
  one wing lost leaves EOL margin ratio 1.21 (1.05 imaging), both lost is power-negative; detumble 3886 s from 10 °/s.

**Design-review finding S1-DR-31 (provisional number).** Outer fold latches at 25.6 rad/s and absorbs 0.56 J;
27° overtravel on Chapter 8's 5 N·m/rad latched stiffness, 7.5 N·m peak on a 50 N·m/rad stop. Options: lower fold
spring energy, damper, compliant stop with positive lock, release sequencing. Recommended: (a) + (c), with latch
shock measured (ECSS-E-ST-33-01 4.8.3.3.5).

**Uses S1-DR-01** (Ch. 1/6): stowage on ±X; checks MEC-08: 10 mm stack against at least 25.0 mm protrusion allowance
(EXOpod Table 1, Y value to be confirmed in the ICD).

**Observations for other volumes (not DRs).** (1) The UHF dipole on −X is covered by the stowed −Y wing; O1's order
(LEOP-004 wings, COM-006 antenna) is compatible and should also be enforced in flight software. (2) The UHF beacon
transmits from about 31 min with its dipole stowed (S8 link budget). (3) `geometry.yaml` calls the deployable the
UHF tape-spring dipole while the `ttc.yaml` comment ties its release to the S-band high rung (simulator owners).

**Plan deviations.**
- Fig 11.5 uses the production EPS model driven directly instead of a cached CSV from a full simulator run.
- WE 11.4 (tip-off) placed in §11.8 and WE 11.5 in §11.7; spring sizing uses the latch plunger as the S term and the
  separation tumble as T_D; travel angles 90°/180° assumed.
- Problems 4 and 6 have answer guides rather than single numbers (fault-finding and simulator exercises).
