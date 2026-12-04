# Chapter 3 — Reliability Block Diagrams and Redundancy

> **Recommended background.** Chapter 2 of this book (the reliability functions); *Concurrent Spacecraft Design* (D1), Chapter 15 §15.4.5–15.4.6 (series, parallel and $k$-of-$n$, the reaction-wheel example). Primary documents: ECSS-Q-ST-30C Rev.1, *Dependability*; ECSS-Q-ST-30-09C, *Availability analysis*; EOSAT-1 flight manual §4.3 (`sim/configs/eosat1/manual/00_mission_overview.md`), `manual/02_aocs.md` §2.1, `manual/04_obdh.md` §2.1–2.2, and the subsystem configs `aocs.yaml`, `eps.yaml` and `ttc.yaml`.

A reliability block diagram (RBD) turns a product tree and a description of how the system survives failures into a single number: the probability that a function is still available at a given time. It is the oldest tool in the dependability engineer's kit, and building one forces a team to make decisions it might otherwise put off. What counts as mission success? Which units are needed for it, and which merely help? When a unit fails, what switches to the spare, and how sure is the team that the switch will work? This chapter builds the RBD of EOSAT-1's mission-success function from its configuration, derives the reliability of each arrangement it contains (series, parallel, $k$-of-$n$, cold standby with a dormant failure rate, one-shot events), adds switching coverage and common-cause failure, and checks the result with a Monte Carlo simulation. It ends with two design-review findings that the diagram exposes.

## Learning objectives

By the end of this chapter, you will be able to:

1. Build a reliability block diagram from a product tree and an FDIR description.
2. Compute series, parallel, $k$-of-$n$, cold-standby (with dormant failure rate) and one-shot reliabilities, and check each against a limiting case.
3. Include switching coverage and common-cause failure in a redundant pair, and show their effect on the benefit of redundancy.
4. Rank blocks by their contribution to unreliability and use the ranking to argue a redundancy decision.
5. Check a closed-form system reliability with a Monte Carlo simulation.

---

## 3.1 From product tree to block diagram

### 3.1.1 The mission-success function and what lies outside it

An RBD is drawn for one function. ECSS-Q-ST-30C Rev.1 asks for dependability requirements to be stated for defined functions and failure consequences, and for the analyses to show how the design meets them [ECSS-Q-ST-30C-R1]. The first step is therefore to write down the function in words a reviewer can test. For EOSAT-1 this book uses:

> **Mission success.** The spacecraft can acquire ocean-colour images and deliver them to the ground, at the design life of 3.0 years [EXTENSION X1].

The definition is short, and every word does work. "Acquire images" brings in the imager, the attitude control needed to point it, and the power and thermal control that keep both alive. "Deliver them to the ground" brings in the on-board computer, the S-band transponder and its antennas. "At the design life" fixes the time: 3.0 years, the end-of-life sizing case of `eps.yaml: array_losses.design_life_years`, which is 26 298 h at 365.25 days per year.

What lies outside the function matters as much as what lies inside. Three units on EOSAT-1 are deliberately left out of the mission-success diagram, each for a stated reason:

- **The UHF beacon.** It runs at 1 kbps from the bootloader and in safe mode (`ttc.yaml: beacon`), on the non-switchable `ttc_rx` line. It is a lifeline: it lets the ground find and diagnose a spacecraft whose S-band link is down. It does not deliver images, so its failure does not end mission success, though it would make an anomaly much harder to recover. Its own reliability is computed in §3.8.6.
- **The GPS receiver.** It provides orbit determination and time. Without it the spacecraft falls back on ground orbit determination from two-line elements and an undisciplined on-board clock (S5 and S6 cover the consequences), a degradation that leaves imaging and downlink available [ASSUMPTION: GPS outside the mission-success chain].
- **The propulsion module.** It is needed for orbit maintenance and the disposal manoeuvre; imaging does not depend on it. Its reliability matters for the disposal function and for space-sustainability compliance (L2), and is computed separately.

These boundaries are assumptions, and each one moves the answer. Section 3.8.3 quantifies them.

### 3.1.2 Blocks, arrangements and the FDIR that implements them

A block is a unit, or a group of identical units, whose failure behaviour can be described by one reliability function and whose relation to the rest of the system is one of a small set of **arrangements**. Table 3.1 lists the arrangements used in this chapter. Each redundant arrangement in an RBD is a claim about the spacecraft's fault management: when a unit fails, something must notice and reconfigure. For each arrangement the table names the mechanism in EOSAT-1's configuration that implements it, because the diagram may credit redundancy only where a mechanism exists to use it.

**Table 3.1** — Block arrangements in the EOSAT-1 RBD and the mechanism that implements each.

| Arrangement | Reliability of the block | EOSAT-1 blocks | Implementing mechanism in the configuration |
|---|---|---|---|
| Single | $R=p\,e^{-\lambda t}$ | Structure, harness, EPS control, battery, body panels, magnetometer, gyro unit, CSS assembly, thermal hardware, payload, S-band patch release | None needed; any failure ends the function |
| Series of $n$ identical | $R=(p\,e^{-\lambda t})^n$ | Three magnetorquers | None; each rod is needed for three-axis desaturation |
| Hot parallel, 1-of-2 | $1-(1-R_1)^2$ | Star cameras ST1/ST2 | Automatic selection by field-of-view availability (`00_mission_overview.md` §4.3) |
| $k$-of-$n$ | binomial sum, §3.3 | Reaction wheels 3-of-4; solar wings 1-of-2 | Wheel disable on fault (`fdir.yaml` wheel temperature rules) and pyramid geometry (`aocs.yaml`); wings: power margin (§3.8.5) |
| Cold standby pair | §3.4, with dormant ratio $d$ | OBC A/B, transponder P/R, PDM A/B | OBC: ground command (`04_obdh.md` §2.2); transponder: 24 h command-loss toggle (`ttc.yaml`); PDM: ground command |
| One-shot event | probability $p$ per demand | Patch release, wing deployment | Burn-wire release commands (`TTC_DEPLOY_ANTENNA`, wing release) |

*[Source: `sim/configs/eosat1/manual/00_mission_overview.md` §4.3; `manual/02_aocs.md` §2.1; `manual/04_obdh.md` §2.1–2.2; `subsystems/aocs.yaml`, `fdir.yaml`, `ttc.yaml`]*

Figure 3.1 shows the diagram this chapter builds: 18 blocks in series, six of them containing redundancy. The numbers in the boxes are the three-year reliabilities computed in §3.8.

![Figure 3.1](figures/out/fig_d4_03_1_rbd_eosat1.png)

**Figure 3.1** — EOSAT-1 mission-success reliability block diagram: 18 blocks in series, drawn in three rows, with each block's three-year reliability on C2O planning rates. Blue shading marks blocks with internal redundancy; orange outlines mark single blocks whose unreliability exceeds 0.015. The series product is $R(3\,\mathrm{y})=0.830$.

*[Source: figures/scripts/fig_d4_03_1_rbd_eosat1.py; analysis/ch03_rbd_eosat1.py (3A)]*

## 3.2 Series and parallel

Blocks in **series** must all work. If block failures are independent, the system reliability is the product of the block reliabilities:

$$R_s(t)=\prod_{i=1}^{n}R_i(t)$$

For exponential blocks the failure rates add, $R_s=\exp(-\sum\lambda_i\,t)$, which is why a constant-rate series system is so easy to work with: its failure rate is the sum of the unit rates, and its MTBF is the reciprocal of the sum.

Blocks in **parallel** fail only if all fail. With independent failures,

$$R_p(t)=1-\prod_{i=1}^{n}\left[1-R_i(t)\right]$$

For two identical units, $R_p=1-(1-R)^2=2R-R^2$. This is **hot** (active) redundancy: both units operate from the start, and the survivor carries on when the other fails, with no switching.

A useful approximation for a long series chain follows from $\ln R_s=\sum\ln R_i$ and $\ln R_i\approx-(1-R_i)$ for $R_i$ close to 1:

$$1-R_s\approx\sum_{i=1}^{n}\left(1-R_i\right)$$

The system unreliability is roughly the sum of the block unreliabilities. The approximation overestimates the unreliability, because it counts twice the histories in which two blocks fail. For EOSAT-1 at three years the sum of the 18 block unreliabilities is 0.1841 and the exact system unreliability is 0.1697 (analysis/ch03_rbd_eosat1.py, 3A); the error, 8 % of the answer, is the price of a chain whose blocks are not all very reliable. The approximation is still the right way to think about contributions: a block with unreliability 0.026 costs the system about 0.026 of reliability, whatever else is in the chain. Fault tree analysis uses the same approximation under the name "rare-event approximation" (Chapter 6).

## 3.3 $k$-of-$n$ systems

### 3.3.1 The binomial formula

A $k$-of-$n$ block contains $n$ identical units and works if at least $k$ of them work. With independent units each of reliability $R$, the number of working units follows a binomial distribution, and

$$R_{k/n}=\sum_{j=k}^{n}\binom{n}{j}R^{j}(1-R)^{n-j}$$

The limits check the formula: $k=n$ gives the series result $R^n$, and $k=1$ gives the parallel result $1-(1-R)^n$.

D1 (Chapter 15, §15.4.6) works the reaction-wheel case with $R=0.98$ per wheel: three wheels in series give $0.98^3=0.9412$, and four wheels in a 3-of-4 arrangement give $0.98^4+4\times0.98^3\times0.02=0.9977$. The analysis script reproduces both values (3C), which serves as the benchmark for its $k$-of-$n$ routine.

### 3.3.2 Reaction wheels in a pyramid

EOSAT-1 carries four reaction wheels (`aocs.yaml: reaction_wheels.count: 4`) in a pyramid (azimuths 45°, 135°, 225° and 315°, elevation 30°) chosen so that any three of the four wheel axes span three-dimensional space; the configuration's own comment records that every three-wheel subset has the same condition number, 2.175, and that fine pointing on three wheels has been measured in the simulator. The 3-of-4 block in the RBD therefore rests on two facts, one statistical and one geometric. The statistical fact is the binomial formula. The geometric fact is that losing any one wheel leaves a torque envelope that still covers every axis, at reduced capacity; a skewed set in which one three-wheel subset was nearly coplanar would make that subset a weak 3-of-4 and would need its own block. S4, *Attitude Determination and Control*, sizes the momentum envelope with one wheel lost; the RBD takes its conclusion as an input.

With the C2O planning rate of 1500 FIT per wheel [EXTENSION X2], analysis/ch03_rbd_eosat1.py (3C) gives the values in Table 3.2.

**Table 3.2** — EOSAT-1 reaction wheels at the planning rate of 1500 FIT: one wheel, three wheels in series, and the 3-of-4 set.

| Mission time | One wheel | Three in series | 3-of-4 |
|---|---|---|---|
| 1 year | 0.9869 | 0.9613 | 0.9990 |
| 3 years | 0.9613 | 0.8884 | 0.9915 |
| 5 years | 0.9364 | 0.8210 | 0.9777 |

*[Source: analysis/ch03_rbd_eosat1.py (3C)]*

At three years the fourth wheel reduces the unreliability of three-axis control from 0.1116 to 0.0085, a factor of 13.1 (3J). The benefit shrinks as the mission lengthens, because the chance that two of the four wheels have failed grows faster than the chance that one has: at five years the 3-of-4 set is less reliable than a single wheel was at one year. Problem 3.3 asks for these numbers.

## 3.4 Standby redundancy

### 3.4.1 Cold standby with a dormant failure rate

In **cold** (standby) redundancy the spare is switched off until the primary fails, and then switched on. EOSAT-1 uses it for its OBC (OBC-A primary, OBC-B "normally off", `04_obdh.md` §2.1), its S-band transponder (primary and redundant) and its power distribution module paths (PDM A/B). Cold standby is attractive on a small spacecraft because the spare draws no power and, if it cannot fail while off, accumulates no operating hours. The second condition rarely holds exactly, so the model includes a dormant hazard.

Consider two identical units. The primary operates from $t=0$ with constant hazard $\lambda$. The spare is dormant until the primary fails, with hazard $d\lambda$ ($0\le d\le1$), and operates with hazard $\lambda$ after it is switched on. Switching is perfect for now. The pair survives to $t$ in either of two disjoint ways: the primary survives to $t$, or the primary fails at some time $u<t$, the spare has survived its dormant period to $u$, and the spare then survives from $u$ to $t$. Conditioning on the primary's failure time,

$$R(t)=e^{-\lambda t}+\int_0^t\lambda e^{-\lambda u}\,e^{-d\lambda u}\,e^{-\lambda(t-u)}\,du$$

The exponentials in $u$ combine: $e^{-\lambda u}e^{-\lambda(t-u)}=e^{-\lambda t}$, leaving

$$R(t)=e^{-\lambda t}\left[1+\lambda\int_0^t e^{-d\lambda u}\,du\right]$$

and the integral evaluates to give the cold-standby formula

$$R(t)=e^{-\lambda t}\left[1+\frac{1-e^{-d\lambda t}}{d}\right]$$

### 3.4.2 Limiting cases

Two limits check the result and bracket every real value of $d$.

**Perfect dormancy, $d\to0$.** Expanding $1-e^{-d\lambda t}\approx d\lambda t$,

$$R(t)=e^{-\lambda t}\left(1+\lambda t\right)$$

which is the probability that a Poisson process of rate $\lambda$ has produced at most one failure by $t$: the second unit simply continues the first.

**No benefit from dormancy, $d=1$.** Then $R=e^{-\lambda t}(2-e^{-\lambda t})=2e^{-\lambda t}-e^{-2\lambda t}$, which equals the hot-parallel result $1-(1-e^{-\lambda t})^2$. A spare that ages as fast when off as when on is equivalent to a spare that is on.

**Worked example: the OBC pair.** With $\lambda$ = 1500 FIT, $d$ = 0.1 [EXTENSION X3] and $T$ = 26 298 h, $\lambda T=0.0394$ and

$$R(T)=e^{-0.0394}\left[1+\frac{1-e^{-0.00394}}{0.1}\right]=0.999167$$

The limits are 0.999242 for $d\to0$ and 0.998504 for $d=1$, which equals the hot-parallel value computed independently (3B). Numerical quadrature of the conditioning integral, with no use of the closed form, gives 0.999167, and a Monte Carlo simulation with $1.6\times10^7$ histories gave 0.99917 ± 0.00001 in the planning pass (NUMBERS.md, H2). The single OBC has $R$ = 0.96132, so the cold pair reduces the probability of losing the OBC function from 0.0387 to 0.00083, a factor of 46.5.

The result is insensitive to the dormant ratio: the whole range from $d=0$ to $d=1$ moves the pair's unreliability between 0.00076 and 0.00150. The planning value of 0.1 is a guess, and the analysis shows the guess does not matter much here. What matters more is whether the switch works, the subject of the next section. Figure 3.2 shows the pair over ten years for three values of $d$.

![Figure 3.2](figures/out/fig_d4_03_2_standby.png)

**Figure 3.2** — A single unit, a hot parallel pair and a cold-standby pair with dormant ratio $d$ = 0, 0.1 and 1, at 1500 FIT, over ten years. The $d$ = 1 curve coincides with hot parallel; at three years all the redundant curves lie between 0.9985 and 0.9992, against 0.9613 for one unit.

*[Source: figures/scripts/fig_d4_03_2_standby.py; analysis/ch03_rbd_eosat1.py (3B)]*

### 3.4.3 Switching coverage

The derivation assumed that the failure of the primary is always detected and the spare always brought into service. The probability that this happens is the **coverage**, $c$. With coverage, the second term of the conditioning integral is multiplied by $c$:

$$R(t)=e^{-\lambda t}\left[1+c\,\frac{1-e^{-d\lambda t}}{d}\right]$$

At $c=0$ the pair is no better than one unit; at $c=1$ the earlier result is recovered. For the OBC pair with $c=0.95$, $R(T)=0.99728$ (3D): five failed switchovers in a hundred raise the unreliability from 0.00083 to 0.00272, a factor of 3.27, and cut the benefit of the spare from a factor of 46.5 to 14.2. The coverage term usually dominates the dormant term in a cold pair, and coverage is the parameter that a project knows least about.

Coverage has a second, less obvious consequence. Compare the cold OBC pair with a single OBC of half the failure rate, which is what a team might buy with the spare's mass and power if it spent them on a better part instead (Chapter 9 discusses such a unit). The single half-rate unit has $R=0.98047$ at three years. The pair is better only if $c$ exceeds 0.506 (3D). Above that, redundancy wins; below it, the better single part wins. For EOSAT-1 the threshold is low enough that redundancy is clearly preferred, but the calculation shows the form of the argument: the value of a spare depends on the probability that the switch to it works.

**What implements the switch on EOSAT-1?** Here the RBD meets the FDIR design, and the configuration raises a question.

- *Transponder.* The switch is autonomous and has been designed for coverage. If no telecommand is accepted for `cmd_loss_switch_timeout_s` = 86 400 s (24 h), the on-board software switches to the other transponder, and repeats every 24 h until a telecommand is accepted; the toggle goes both ways, so a dead redundant unit is also switched away from (`ttc.yaml`, ruling of 2 November 2026). A transponder failure costs at most 24 h of command access, and the RBD's perfect coverage is a reasonable approximation. Chapter 6 builds the fault tree for this chain and Chapter 5 its hardware–software interaction analysis.
- *OBC.* The redundancy table of the flight manual (`00_mission_overview.md` §4.3) gives the OBC switchover as "ground command or FDIR after 3 watchdog resets". The OBDH chapter of the same manual (`04_obdh.md` §2.2) and the FDIR table (`08_fdir.md`, rule OBDH-02) say instead that after three consecutive watchdog resets the OBC stays in its bootloader (`sw_image` = 0) and awaits ground intervention; the unit switch is a ground command, `OBC_SWITCH_UNIT`, among the bootloader maintenance commands. The on-board rule `obdh.reboot_count > 4` in `fdir.yaml` raises a level-3 spacecraft emergency; it does not switch units.

**Design-review finding D4-DR-02: OBC switchover authority.** The two descriptions cannot both be true. If the second is correct, as the configuration files indicate, the OBC pair's coverage depends on the ground: on the bootloader beacon being received, on the anomaly being diagnosed correctly (a hung application and a failed processor look alike from the ground), and on the switch command being sent and executed. The RBD's $c=1$ then overstates the pair. Options:

1. *Correct the manual and keep ground switchover*, and model coverage explicitly as the probability that the ground diagnoses and recovers a failed OBC; with $c$ between 0.90 and 0.99 the pair's three-year reliability lies between 0.99538 and 0.99879 (from the coverage formula above, analysis/ch03_rbd_eosat1.py 3J; Figure 3.3 gives the benefit factor over that range), still far above one unit.
2. *Add an autonomous switchover* in the bootloader after repeated failed boots, accepting the risk of a false switch (a software fault that kills both units in turn) and analysing it in the HSIA of Chapter 5.
3. *Keep both descriptions* and leave the inconsistency open. This is the option PA must not allow past CDR, because operators will train from the manual (O1, Chapter 17).

The recommendation is option 1 for the flight model, with option 2 studied for its false-switch risk. Option 1 has a precondition that Chapter 6 brings out (§6.7.6, finding D4-DR-06): a ground command can switch to OBC B only if it reaches the switching hardware without passing through the failed OBC A, which needs a hardware-decoded command path that EOSAT-1's documentation does not describe. Without one, the OBC switchover coverage for a hard failure is zero, and so is the PDM's if the non-switchable lines run through the failed path; with both pairs counted as their primaries alone, $R(3\,\mathrm{y})$ falls from 0.830 to 0.783, below the 0.80 of X1 (analysis/ch03_rbd_eosat1.py, 3G). The baseline value of 0.830 therefore stands only once D4-DR-06 is closed. The finding is entered in the register of Appendix F. Figure 3.3 shows how the benefit of the OBC pair depends on coverage and on the common-cause fraction of §3.6.

![Figure 3.3](figures/out/fig_d4_03_3_coverage_ccf.png)

**Figure 3.3** — Benefit of the cold-redundant OBC pair at three years, expressed as the ratio of single-unit unreliability to pair unreliability, against switching coverage $c$ and common-cause fraction $\beta$ (1500 FIT, $d$ = 0.1). The baseline of the RBD, $c$ = 1 and $\beta$ = 0, gives a factor of 46.5; at $c$ = 0.95 with no common cause it is 14.2, and at $c$ = 1 a common-cause fraction of 3 % alone cuts it to 19.7.

*[Source: figures/scripts/fig_d4_03_3_coverage_ccf.py; analysis/ch03_rbd_eosat1.py (3B, 3D)]*

## 3.5 One-shot events: deployments and releases

Some EOSAT-1 functions depend on an event that must succeed once: the burn-wire release of the S-band patch antennas (`ttc.yaml`: the `TTC_DEPLOY_ANTENNA` step that sets `antenna_deployed`) and the release of the two solar wings. As Chapter 2 (§2.1.3) set out, such an event is described by a probability of success per demand, $p$, which multiplies the time-dependent reliability of the item. The C2O table gives $p=0.98$ for an antenna release and $p=0.99$ for a solar array deployment [EXTENSION X2].

The patch release is a single block: one burn-wire step releases both patches, and if it fails neither antenna is usable. Its three-year reliability is $0.98\times e^{-100\times10^{-9}\times26\,298}=0.97743$, and the one-shot term contributes 0.020 of its 0.023 unreliability. Because one-shot probabilities do not depend on time, they set a ceiling on system reliability that no amount of operating reliability can lift. At $t=0$ the EOSAT-1 RBD returns 0.979902: the patch release (0.98) times the probability that at least one of the two wings deploys ($1-0.01^2=0.9999$). The script reproduces this limit exactly (3A).

How would a team show that a release has $p=0.98$? Chapter 7 develops the method; the result is worth quoting here because it shows the scale of the problem. If $n$ qualification deployments all succeed, the lower confidence bound on $p$ at confidence $C$ satisfies $p^n=1-C$. To demonstrate $p\ge0.98$ at 90 % confidence needs $n=\ln0.10/\ln0.98=113.97$, so 114 successful deployments with no failure (3F). Ten successful deployments, a generous test campaign for a CubeSat, demonstrate only $p\ge0.794$ at 90 % confidence. One-shot probabilities in a CubeSat RBD are therefore planning assumptions, supported by design margin (two independent burn wires, a heater resistance margin, a deployment-spring force margin) and by heritage, much more than by test statistics. Problem 3.8 asks you to repeat the calculation.

## 3.6 Common-cause failure and the $\beta$-factor

The parallel and standby formulas assume that the two units fail independently. Two identical units built from the same parts, on the same production line, running the same software, mounted on the same bracket and fed from the same supply share causes of failure: a parts lot with a latent defect, a design error, a software fault, a thermal excursion, a radiation event that affects both. A failure that disables both units from one cause is a **common-cause failure** (CCF).

The simplest model, the **$\beta$-factor model**, splits each unit's failure rate into an independent part $(1-\beta)\lambda$ and a common-cause part $\beta\lambda$ that fails both units at once. The common-cause part acts as a single block in series with an independent pair. For a hot pair,

$$R(t)=e^{-\beta\lambda t}\left[1-\left(1-e^{-(1-\beta)\lambda t}\right)^2\right]$$

and for a cold pair the independent pair is the cold-standby expression of §3.4.1 with rate $(1-\beta)\lambda$. The common-cause term is single string: as $\beta$ grows, the pair's unreliability approaches $\beta\lambda t$ plus the small independent-pair term.

**Worked example: the S-band transponder pair.** The transponder pair is cold standby, 2000 FIT per unit, $d$ = 0.1. A single transponder has three-year unreliability 0.05124. Table 3.3 shows the pair's unreliability and the benefit of redundancy for common-cause fractions from 0 to 0.10 [EXTENSION X4: baseline $\beta$ = 0, sensitivity 0–0.10].

**Table 3.3** — Cold-standby S-band transponder pair at three years with a $\beta$-factor common cause (2000 FIT, $d$ = 0.1, perfect switching).

| $\beta$ | Pair reliability | Pair unreliability | Benefit (single ÷ pair unreliability) |
|---|---|---|---|
| 0 | 0.99853 | 0.00147 | 34.9 |
| 0.01 | 0.99804 | 0.00196 | 26.1 |
| 0.05 | 0.99605 | 0.00395 | 13.0 |
| 0.10 | 0.99357 | 0.00643 | 8.0 |

*[Source: analysis/ch03_rbd_eosat1.py (3E)]*

A common-cause fraction of 5 % cuts the benefit of the redundant transponder by almost two thirds, and one of 10 % leaves a pair that is only eight times better than one unit. At system level the effect is small, because the transponder pair is not a large contributor: with $\beta=0.05$ the EOSAT-1 three-year reliability falls from 0.8303 to 0.8282 (3E). For the hot star-camera pair the same fractions raise the pair's unreliability from 0.00150 to 0.00332 ($\beta$ = 0.05) and 0.00515 ($\beta$ = 0.10).

The $\beta$-factor itself is hard to know. For a pair of identical commercial units from one supplier, with the same firmware, a few per cent is a common working assumption in sensitivity studies, and the planning pass of this book proposed 0.05 for the S-band pair as such a sensitivity [EXTENSION X4]. Defences against common cause are design defences: diversity (different parts or suppliers for the two units), separation (different locations, supplies and harness routes), and protection against shared stresses. EOSAT-1's two OBCs share the non-switchable `obc` power line and the dual CAN bus (`04_obdh.md` §2.1), so a fault on either shared resource is a common-cause candidate that the FMECA of Chapter 5 and the fault tree of Chapter 6 must examine. Chapter 6 also shows how common-cause events appear as single-event cut sets in a fault tree.

## 3.7 Monte Carlo as a check

The closed-form RBD rests on algebra that is easy to get wrong in a spreadsheet, and on independence assumptions that a reviewer will want to see respected. A Monte Carlo simulation checks the algebra by a completely different route. The method for EOSAT-1's diagram is:

1. For each of $N$ simulated histories, and for each unit in each block, draw an operating life from the exponential distribution with the unit's rate, and draw a Bernoulli outcome for each one-shot event with its probability.
2. For a cold pair, draw three times: the primary's life $t_1$, the spare's dormant life $t_d$ (rate $d\lambda$) and the spare's operating life $t_2$. The pair survives to $T$ if $t_1>T$, or if $t_d>t_1$ and $t_1+t_2>T$.
3. For a $k$-of-$n$ block, count the units alive at $T$ and compare with $k$.
4. The system survives a history if every block survives. The estimate is the fraction of surviving histories, $\hat R$, with standard error $\sqrt{\hat R(1-\hat R)/N}$.

With $N=4\times10^5$ histories (seed 20261201), the simulation gives $\hat R=0.8300\pm0.0006$ against the closed form 0.830295, a difference of −0.4 standard errors (3A). Runs with $10^4$, $10^5$ and $10^6$ histories give 0.8289 ± 0.0038, 0.8294 ± 0.0012 and 0.8300 ± 0.0004 (3I): the standard error falls as $1/\sqrt N$, and each estimate lies within about one standard error of the closed form. Problem 3.7 asks you to plot the convergence.

Monte Carlo has a second use beyond checking. It handles cases that the closed forms do not: time-varying hazards (a Weibull infant-mortality term, Chapter 7), repair or reconfiguration sequences that depend on the order of failures, and uncertain failure rates sampled from a distribution (the "reliability of the reliability", Chapter 4). The cost is that small unreliabilities need many histories. To estimate the OBC pair's unreliability of $8.3\times10^{-4}$ to 1 % relative accuracy takes about $1/(0.01^2\times8.3\times10^{-4})\approx1.2\times10^{7}$ histories, which is why the planning pass used $1.6\times10^7$ for H2.

## 3.8 EOSAT-1: the mission-success RBD

### 3.8.1 Inputs

- **Architecture.** Flight manual `00_mission_overview.md` §4.3 (OBC A/B cold, transponder P/R cold, PDM A/B cold, magnetometer single string, star cameras ST1/ST2); `02_aocs.md` §2.1 (four wheels, three fibre-optic gyros, six CSS heads, one GPS receiver, one magnetometer "with no spare and no prime/backup switch"); `aocs.yaml` (wheel count and pyramid); `ttc.yaml` (two S-band patches on one burn-wire release); `eps.yaml` (five body panels, two wings of 0.120 m² of cells each, BPX 100 Wh battery, power lines).
- **Failure rates.** C2O planning table, `design/configs/reliability_rates.yaml` [EXTENSION X2], with the magnetometer and the gyro unit at the table's default of 1000 FIT because it lists no type for them, and the EPS rate of 1500 FIT split equally between EPS control/MPPT (750 FIT, single) and each PDM path (750 FIT, cold pair).
- **Dormant ratio** 0.1 [EXTENSION X3]; **coverage** 1 and **common cause** 0 in the baseline [EXTENSION X4].
- **Assumptions** (NUMBERS.md lists them): star cameras hot 1-of-2; solar wings 1-of-2 (tested in §3.8.5); the three gyro axes form one block; UHF beacon, GPS and propulsion outside the chain.
- **Time.** $T$ = 26 298 h (3.0 years) and 8766 h (1 year).

### 3.8.2 Result

The script analysis/ch03_rbd_eosat1.py evaluates each block with the formula of its arrangement and multiplies the 18 results. Table 3.4 lists them.

**Table 3.4** — EOSAT-1 mission-success RBD at three years: block reliabilities and unreliabilities on C2O planning rates.

| Block | Arrangement | Rate per unit (FIT) | One-shot | $R$ (3 y) | $1-R$ |
|---|---|---|---|---|---|
| Structure | single | 10 | none | 0.99974 | 0.00026 |
| Harness | single | 50 | none | 0.99869 | 0.00131 |
| EPS control/MPPT | single | 750 | none | 0.98047 | 0.01953 |
| PDM A/B | cold pair | 750 | none | 0.99979 | 0.00021 |
| Battery (BPX 8S1P) | single | 800 | none | 0.97918 | 0.02082 |
| Solar wings | 1-of-2 | 400 | 0.99 | 0.99959 | 0.00041 |
| Body panels | single | 400 | none | 0.98954 | 0.01046 |
| OBC A/B | cold pair | 1500 | none | 0.99917 | 0.00083 |
| S-band transponder P/R | cold pair | 2000 | none | 0.99853 | 0.00147 |
| S-band patch release | single | 100 | 0.98 | 0.97743 | 0.02257 |
| Reaction wheels | 3-of-4 | 1500 | none | 0.99148 | 0.00852 |
| Star cameras | 1-of-2 hot | 1500 | none | 0.99850 | 0.00150 |
| Magnetometer | single | 1000 | none | 0.97404 | 0.02596 |
| Magnetorquers | 3 in series | 100 | none | 0.99214 | 0.00786 |
| Gyro unit | single | 1000 | none | 0.97404 | 0.02596 |
| CSS assembly | single | 300 | none | 0.99214 | 0.00786 |
| Thermal hardware | single | 100 | none | 0.99737 | 0.00263 |
| Payload imager | single | 1000 | none | 0.97404 | 0.02596 |
| **System (product)** | | | | **0.830295** | **0.169705** |

*[Source: analysis/ch03_rbd_eosat1.py (3A); identical to analysis/00_baseline_check.py H1]*

**Results.** $R(3\,\mathrm{y})=0.830$ and $R(1\,\mathrm{y})=0.930$ (more precisely 0.830295 and 0.929808). The same diagram with every redundant block reduced to the minimum set of units it needs (one OBC, one transponder, one PDM path, three wheels, one star camera, both wings) gives a single-string reliability of 0.629 at three years and 0.840 at one year (3A).

**Checks.** The Monte Carlo of §3.7 agrees within 0.4 standard errors. The $t=0$ limit is the product of the one-shot probabilities, 0.979902, an upper bound on $R(t)$ that the script reproduces. The rare-event sum overestimates the unreliability by the expected amount (0.1841 against 0.1697). As an order-of-magnitude check, the C2O table was tuned so that a single-string 3U CubeSat sits at about 0.8–0.9 in its first year (the table's own header); EOSAT-1's single-string value of 0.840 at one year is inside that band, as a 6U with more units should be at its lower end. The reliability requirement proposed for EOSAT-1, $R(3\,\mathrm{y})\ge0.80$ [EXTENSION X1], is met by the redundant architecture with a margin of 0.030 and failed by the single-string one by 0.171. On this book's argument the requirement is what justifies the cold spares.

### 3.8.3 Contributions and sensitivities

Figure 3.4 ranks the blocks by unreliability. The magnetometer, the gyro unit and the payload imager tie at 0.026 each, followed by the patch release (0.023), the battery (0.021) and EPS control (0.020). These six single-string blocks carry 0.765 of the summed block unreliability (Chapter 1, §1.5.2). The redundant blocks, which a design team spends most of its redundancy-related effort on, together carry 0.0129 (3J).

![Figure 3.4](figures/out/fig_d4_03_4_pareto.png)

**Figure 3.4** — Unreliability contribution of each block at three years (Pareto order), with the cumulative share of the summed block unreliability. Dark blue: single-string blocks; teal: blocks with internal redundancy. The first six bars, all single string, carry three quarters of the total.

*[Source: figures/scripts/fig_d4_03_4_pareto.py; analysis/ch03_rbd_eosat1.py (3A)]*

A complementary measure is the gain in system reliability if a block were made perfect, $R_s/R_i-R_s$. It ranks the same blocks: the magnetometer, gyro unit and payload each add 0.0221, the patch release 0.0192, the battery 0.0177 (3A). This is the ceiling on what any improvement to that block can buy.

The boundary assumptions of §3.1.1 move the answer by amounts comparable to the margin over the requirement (3G):

- Taking the magnetometer out of the chain (treating its loss as a degradation, since the mission can continue with CSS-plus-gyro attitude and without magnetic desaturation only if momentum can be managed some other way, which S4 must confirm) raises $R(3\,\mathrm{y})$ to 0.8524.
- Putting the GPS receiver into the chain (1000 FIT, single) lowers it to 0.8087.
- Treating the EPS as one single-string 1500 FIT block, with no credit for the PDM pair, lowers it to 0.8143.

Each of these is an assumption to be agreed with the subsystem owners before PDR. PLAN.md records them as open questions for the author, and the chapter is written on the configuration as it stands.

### 3.8.4 A redundancy decision: the magnetometer

The flight manual is frank about the single-string magnetometer: its loss leaves B-dot detumble ineffective and magnetic desaturation refused, "and there is no redundancy drill to fall back on" (`02_aocs.md` §2.1.1). It is tied for the largest contributor in Figure 3.4. Should EOSAT-1 carry a second magnetometer?

The RBD answers the reliability half of the question. Replacing the single magnetometer by a cold pair at the same rate raises $R(3\,\mathrm{y})$ from 0.8303 to 0.8521 (3G), almost the full ceiling of 0.0221. The new ranking is headed by the gyro unit and the payload imager (0.0260 each), followed by the patch release (0.0226), the battery (0.0208) and EPS control (0.0195), so the next decision would concern the gyro unit, which is single string for the same reason.

The other half of the question is cost: the mass, power, volume, harness and boom accommodation of a second unit, the software to select between them, and the added verification. A typical CubeSat fluxgate magnetometer adds a few tens of grams and a fraction of a watt, but on a boom-mounted sensor the accommodation cost dominates. The PA input to the trade is the reliability gain and its uncertainty; the decision belongs to the system engineer and the AOCS lead, recorded with the trade-off method of D2. Problem 3.5 asks you to complete it. A cheaper option, which the manual already implies, is to treat the magnetometer as a degradation item and give the AOCS a way to dump momentum without it; that option moves the boundary of §3.1.1 instead of adding hardware, and is worth the same 0.022 if S4 can show it works.

### 3.8.5 The solar wings and a power-budget check

The baseline treats the two solar wings as 1-of-2: the mission survives if either wing deploys and works. That is a claim about the power budget, and it can be checked with the simulator's own closure tool instead of being assumed. The planning pass estimated it by scaling: one wing is 0.40 of the 88.6 W beginning-of-life peak, so one wing should give about 27 W of the 45.1 W worst-case end-of-life orbit-average generation (NUMBERS.md, H1).

**Inputs and method.** `sim/tools/power_budget.py` was run by analysis/ch03_one_wing_power.py on the flying configuration and on a copy of it with `eps.yaml: solar_panels.wing_my_area_m2` set to zero, so that the −Y wing contributes nothing [ASSUMPTION: an undeployed wing generates nothing and does not shade the −Y body panel]. Both runs use the end-of-life loss stack, the year-long beta sweep and every operational profile. The tool's default design margin is a generation-to-load ratio of 1.10.

**Results.** Table 3.5 gives the worst-beta case (day 345, β = −31.2°), which is the end-of-life sizing case.

**Table 3.5** — EOSAT-1 end-of-life power balance at worst beta, both wings and one wing, from `sim/tools/power_budget.py`.

| Profile | Both wings: generation / load (W) | Ratio | One wing: generation / load (W) | Ratio | Load-shed events, one wing |
|---|---|---|---|---|---|
| nominal | 45.07 / 22.86 | 1.971 | 27.67 / 22.90 | 1.208 | 0 |
| nominal with imaging | 45.07 / 26.47 | 1.702 | 27.67 / 26.47 | 1.045 | 0 |
| manoeuvre | 45.07 / 25.82 | 1.745 | 27.67 / 25.82 | 1.071 | 0 |
| continuous imaging | 45.07 / 46.10 | 0.978 | 27.67 / 30.55 | 0.906 | 4 |
| worst | 45.07 / 46.45 | 0.970 | 27.67 / 32.39 | 0.854 | 17 |

*[Source: analysis/ch03_one_wing_power.py → analysis/data/ch03_power_budget.json; sim/tools/power_budget.py]*

One wing delivers 27.67 W at worst beta, 0.614 of the two-wing figure, against the planning estimate of 27.3 W, so the scaling estimate was good to 1.4 %. The loads in the one-wing column differ from the two-wing column in the shedding profiles because the EPS sheds load when the battery runs down. With one wing the spacecraft closes its nominal energy balance with a ratio of 1.208, above the 1.10 design margin, and survives indefinitely. With its planned imaging the ratio falls to 1.045, below the design margin though still above break-even, and a manoeuvre profile gives 1.071.

**Design-review finding D4-DR-01: the 1-of-2 wing assumption and the definition of mission success.** The 1-of-2 block is valid for survival and for nominal operations, but not for imaging at the planned rate with the project's own power margin. Whether the RBD should count the wings as 1-of-2 therefore depends on what "acquire images" means in the mission-success definition. Options:

1. *Define mission success with a degraded mode.* State that after the loss of one wing the mission continues with imaging reduced to the duty that keeps the margin ratio at 1.10, and keep the 1-of-2 block. $R(3\,\mathrm{y})$ stays at 0.830. The sustainable imaging duty with one wing is printed by `power_budget.py` and belongs in the planner's limits (`planning/planner.yaml`).
2. *Count the wings as 2-of-2.* Then $R(3\,\mathrm{y})=0.7972$ and $R(1\,\mathrm{y})=0.9051$ (3G), and the proposed requirement of 0.80 is missed by 0.003. Restoring it would need a wing deployment probability of at least 0.9918 per wing instead of the planning value of 0.99; at 0.995 the system reaches 0.8052. By the success-run arithmetic of §3.5, demonstrating 0.995 at 90 % confidence would take 460 successful deployments ($\ln 0.10/\ln 0.995=459.4$, 3J), so in practice the claim would rest on design margin and heritage.
3. *Add array margin* so that one wing supports imaging at 1.10. This moves mass and area, and belongs to S3.

The recommendation is option 1: write the degraded-imaging criterion into the mission-success definition, keep the 1-of-2 block, and make the wing release a critical item with the design-margin evidence of option 2 as its control. The finding is entered in the register of Appendix F and handed to S3 and D2 for the requirement wording.

### 3.8.6 The UHF beacon as a lifeline function

A separate RBD can be drawn for the function "the ground can hear the spacecraft". It is a different function, with a different diagram, and it shows why the RBD always belongs to a function. The beacon chain needs the structure, harness, EPS control, the PDM pair, the battery, the body panels, the OBC pair (the beacon carries housekeeping packet SID 11, which the OBC generates, and `ttc.yaml` describes it as the radio that answers whether the OBC is alive), the UHF transmitter and its antenna deployment [ASSUMPTION: UHF transmitter at the transceiver planning rate; UHF antenna release at the antenna rate with one-shot 0.98]. It does not need the OBC application, the S-band chain, attitude control or the payload. Its reliability is 0.8787 at three years and 0.9452 at one year (3H), higher than the mission-success function's 0.830 because it has fewer blocks, although its own transmitter and antenna are single string. In practice the beacon's value lies in the cases where mission success has already been lost or is in doubt; a beacon that outlives the imaging function lets the team diagnose what happened, which is worth a great deal to the next mission (Chapter 15).

---

## Summary

- An RBD is drawn for one function, and the definition of that function (what is inside, what is outside, at what time) moves the answer by amounts comparable to the design margin.
- Series reliabilities multiply; parallel unreliabilities multiply; $k$-of-$n$ follows the binomial sum. The system unreliability is roughly the sum of block unreliabilities, which makes contributions easy to rank.
- A cold-standby pair with dormant ratio $d$ has $R=e^{-\lambda t}[1+c(1-e^{-d\lambda t})/d]$; $d\to0$ gives $e^{-\lambda t}(1+\lambda t)$ and $d=1$ gives hot parallel. For the EOSAT-1 OBC pair the result is 0.99917 at three years and insensitive to $d$.
- Switching coverage and common cause dominate the benefit of redundancy: coverage of 0.95 cuts the OBC pair's benefit from 46.5 to 14.2, and a 5 % common cause cuts the transponder pair's from 34.9 to 13.0.
- One-shot events set a ceiling on reliability (0.9799 at launch for EOSAT-1) and are almost impossible to demonstrate by test: 114 clean deployments for $p\ge0.98$ at 90 % confidence.
- EOSAT-1's mission-success RBD gives $R(3\,\mathrm{y})=0.830$, $R(1\,\mathrm{y})=0.930$ and 0.629 single string, confirmed by Monte Carlo. Six single-string blocks carry three quarters of the unreliability; duplicating the magnetometer would raise $R(3\,\mathrm{y})$ to 0.852.
- Two design-review findings: the 1-of-2 wing assumption holds for nominal operations but not for planned imaging with the project's power margin (D4-DR-01), and the manual describes the OBC switchover in two incompatible ways (D4-DR-02).

## Problems

**3.1** Derive the cold-standby formula $R(t)=e^{-\lambda t}[1+(1-e^{-d\lambda t})/d]$ by conditioning on the primary's failure time. Extend the derivation to include switching coverage $c$.

**3.2** Show that the cold-standby formula with $d=1$ equals the hot-parallel result $1-(1-e^{-\lambda t})^2$, and that $d\to0$ gives $e^{-\lambda t}(1+\lambda t)$. Interpret each limit physically.

**3.3** Compute the reliability of one wheel, three wheels in series and a 3-of-4 set at 1, 3 and 5 years, with 1500 FIT per wheel. Reproduce the D1 benchmark ($R$ = 0.98 per wheel) first.

**3.4** Add switching coverage $c$ = 0.95 to the EOSAT-1 OBC pair and compute its three-year reliability. At what coverage is the pair no better than a single OBC with half the failure rate (750 FIT)?

**3.5** Re-rank the EOSAT-1 blocks if the magnetometer were duplicated as a cold pair (1000 FIT, $d$ = 0.1). What is the new system reliability at three years? List the costs a system engineer would weigh against the gain, and state which would dominate for a boom-mounted sensor.

**3.6** Draw the RBD of the UHF beacon as a lifeline function, using the blocks of §3.8.6 and the stated assumptions, and compute the probability of hearing the spacecraft after one and three years.

**3.7** Simulate the EOSAT-1 RBD with $10^4$, $10^5$ and $10^6$ histories. Plot the estimate with its standard error against $N$, and check that the error falls as $1/\sqrt N$.

**3.8** A one-shot release is required to have $p\ge0.98$. How many consecutive successful qualification deployments are needed to demonstrate this at 90 % confidence? What does a campaign of ten successful deployments demonstrate at the same confidence?

**3.9** With the transponder pair given a common-cause fraction $\beta$ = 0.05, compute the pair's three-year unreliability, the benefit of redundancy, and the change in EOSAT-1's system reliability.

**3.10** Using Table 3.5, explain why the solar wings can be counted 1-of-2 for survival but not for planned imaging. Compute $R(3\,\mathrm{y})$ with the wings as 2-of-2, and the per-wing deployment probability needed to restore 0.80.

### Answers

**3.1** See §3.4.1; with coverage, $R=e^{-\lambda t}[1+c(1-e^{-d\lambda t})/d]$.

**3.2** $d=1$: $e^{-\lambda t}(2-e^{-\lambda t})=1-(1-e^{-\lambda t})^2$. $d\to0$: at most one failure in a Poisson process of rate $\lambda$.

**3.3** D1: 0.9412 and 0.9977. One wheel 0.9869, 0.9613, 0.9364; three in series 0.9613, 0.8884, 0.8210; 3-of-4 0.9990, 0.9915, 0.9777 at 1, 3, 5 years.

**3.4** $R$ = 0.99728; break-even coverage 0.506 (half-rate single OBC $R$ = 0.98047).

**3.5** $R(3\,\mathrm{y})$ = 0.8521. New order: gyro unit and payload imager 0.0260, patch release 0.0226, battery 0.0208, EPS control 0.0195. Costs: mass, power, volume, boom accommodation, harness, selection software, verification; accommodation dominates for a boom sensor.

**3.6** 0.9452 at one year; 0.8787 at three years.

**3.7** 0.8289 ± 0.0038, 0.8294 ± 0.0012, 0.8300 ± 0.0004 (seeds as in the script); closed form 0.8303.

**3.8** $n=\ln0.10/\ln0.98=113.97$, so 114. Ten successes demonstrate $p\ge0.10^{1/10}=0.794$.

**3.9** Unreliability 0.00395; benefit 13.0 (from 34.9); system $R(3\,\mathrm{y})$ from 0.8303 to 0.8282.

**3.10** One wing gives a nominal margin ratio of 1.208 but 1.045 with planned imaging, below the 1.10 design margin. 2-of-2: $R(3\,\mathrm{y})$ = 0.7972; required per-wing deployment probability 0.9918.

## References

- [ECSS-Q-ST-30C-R1] ECSS, *Space product assurance — Dependability*, ECSS-Q-ST-30C Rev.1, 15 February 2017.
- [ECSS-Q-ST-30-09C] ECSS, *Space product assurance — Availability analysis*, ECSS-Q-ST-30-09C, 31 July 2008.
- [ECSS-L2-Q30-2023] ECSS, *ECSS Standardization Level 2 — Q30 Dependability* (training slides), September 2023.
- D1, *Concurrent Spacecraft Design*, Chapter 15 §15.4.6 (CC BY 4.0), reaction-wheel benchmark.
- EOSAT-1 configuration: `sim/configs/eosat1/` (manual §§ and subsystem files as cited); `sim/tools/power_budget.py`; C2O planning rates `design/configs/reliability_rates.yaml`.
