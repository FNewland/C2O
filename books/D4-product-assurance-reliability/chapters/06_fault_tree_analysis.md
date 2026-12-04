# Chapter 6 — Fault Tree Analysis and Common-Cause Failure

> **Recommended background.** Chapter 3 (series, parallel, k-of-n and cold-standby reliability; EOSAT-1's mission-success block diagram) and Chapter 5 (FMECA and the hardware–software interaction analysis). ECSS-Q-ST-40-12C, the ECSS adoption notice for IEC 61025, is the governing standard for fault tree analysis; IEC 61025 itself is a closed document, so this chapter teaches the method from first principles and cites the adoption notice for its status. ECSS-Q-ST-30C Rev.1 gives the dependability context, including its annex on common-cause parameters.

An FMECA asks what each failure does. A fault tree asks the opposite question: for one event the project cannot accept, what combinations of failures produce it? The answer is a list of minimal cut sets, and that list is often more useful than the probability attached to it. A cut set of size one is a single-point failure, whatever the block diagram says; a cut set of size two that contains a switch, a shared power line or a piece of software shows where the redundancy can be defeated. Fault trees are also the natural form for safety analysis, because a hazard is a top event and a two-failure-tolerance requirement is a statement about the size of its smallest cut set.

This chapter covers the construction rules, the Boolean reduction to minimal cut sets, exact and approximate quantification, the equivalence between a fault tree and a block diagram, common-cause failure with the β-factor model, and the use of fault trees to look for hidden single-point failures in an FDIR design. The worked example is the loss of EOSAT-1's command link, and it finds that the redundancy of two of the four branches depends on the function it is supposed to protect.

## Learning objectives

By the end of this chapter, you will be able to:

1. Construct a fault tree for a top event per ECSS-Q-ST-40-12C (IEC 61025), using AND, OR and k-of-n gates.
2. Find minimal cut sets and compute the top-event probability by the rare-event approximation and exactly.
3. Show that the fault tree and the reliability block diagram of the same function give the same answer.
4. Model common-cause failure in a redundant pair with the β-factor and read its effect from the cut sets.
5. Use FTA to check an FDIR design for a hidden single-point failure.

---

## 6.1 Top-down analysis

A fault tree is a logic diagram that connects one undesired **top event** to the **basic events** that cause it, through **gates** that state how the causes combine. Its construction starts at the top and works downwards: the top event is resolved into its immediate, necessary and sufficient causes, each of those into its own causes, and so on until every branch ends in an event that needs no further development, either because its probability is known (a unit failure with a rate, a one-shot event with a demand probability) or because the analysis has reached the agreed boundary [ECSS-Q-ST-40-12C].

The method suits three jobs in a space project:

1. **Safety.** The top event is a hazard ("inadvertent RF transmission in the dispenser", "battery thermal runaway during ground processing"). The fault tree shows whether the required failure tolerance is met: a catastrophic hazard that must be two-failure tolerant needs every minimal cut set to contain at least three events [ECSS-L2-Q40-2023].
2. **Dependability.** The top event is the loss of a mission function. The fault tree complements the FMECA by finding combinations, and it is the form in which common-cause failures are easiest to see.
3. **FDIR verification.** The top event is the loss of a function that an FDIR mechanism is supposed to protect. The fault tree shows whether the protection itself depends on something that the failure removes.

The quality of a fault tree depends on the definition of its top event more than on anything that follows. A good top event names the function, the condition and the time: "no telecommand can be accepted for more than 48 h at any time before the end of the 3-year design life" is a top event; "communications failure" is not. The time window matters because many spacecraft recover from a failure after a delay, through a timer or a ground action, and a top event without a window cannot say whether that recovery counts.

*[Source: ECSS-Q-ST-40-12C (adoption of IEC 61025); ECSS-L2-Q40-2023 (failure tolerance of catastrophic and critical hazards)]*

## 6.2 Gates, events and construction rules

The symbols in Figure 6.1 follow the usual IEC 61025 conventions. A rectangle is an intermediate event, developed further below it. A circle is a basic event. An **OR gate** passes its output event if any input occurs; an **AND gate** passes it only if all inputs occur. A **k-of-n gate** (voting gate) passes the output if at least $k$ of its $n$ inputs occur. Other symbols exist (house events that switch branches on and off for a particular configuration, undeveloped events drawn as diamonds, transfer symbols that continue the tree on another page), and dynamic fault trees add gates for sequence-dependent behaviour such as cold spares, which Section 6.7 uses.

These construction rules keep a tree correct and readable:

1. **State each event as a fault**, with what failed and how: "OBC A fails to execute software" names a fault, where "OBC A" names only a unit.
2. **Resolve one level at a time.** Ask what is necessary and sufficient to cause the event immediately above, and resist jumping to the basic events.
3. **Close every gate before opening another.** Write all the inputs of a gate before developing any of them, so that no input is forgotten.
4. **No gate feeds another gate directly.** Every gate output is a named event, so the tree can be reviewed line by line.
5. **Repeat events by name, never by copy.** If one basic event (a shared power line, a common clock) appears in several branches, it must carry the same identifier everywhere; the Boolean reduction depends on recognising it.

The fifth rule is the one most often broken, and breaking it hides exactly the dependencies the tree is meant to show. In Figure 6.1, the EOSAT-1 tree worked in Section 6.7, the primary transponder XP appears under two AND gates; it is one event, and the reduction of Section 6.3 treats it as one.

![Figure 6.1](figures/out/fig_d4_06_1_ft_cmd_link.png)

**Figure 6.1** — Fault tree for loss of EOSAT-1's command link. Circles are basic events; XP, OA and PA appear twice each and are the same events.

*[Source: architecture from `manual/00_mission_overview.md` §4.3, `manual/05_ttc.md` §2, `subsystems/ttc.yaml`, `subsystems/eps.yaml`; tree in `analysis/ch06_fta.py`; drawn by `figures/scripts/fig_d4_06_1_ft_cmd_link.py`]*

## 6.3 Minimal cut sets

A **cut set** is a set of basic events whose joint occurrence causes the top event. A **minimal cut set** is a cut set that stops being one if any event is removed from it. The minimal cut sets are the irreducible failure combinations of the system; their number and size describe its structure.

### 6.3.1 Boolean reduction

Write each basic event as a Boolean variable that is true when the event occurs. An OR gate is a Boolean sum, $A + B$; an AND gate is a product, $AB$. Expanding the top event from the top down (the procedure usually called MOCUS) replaces each OR gate by a list of alternatives and each AND gate by a combination, and gives the top event as a sum of products. Two laws then reduce it:

$$A \cdot A = A \qquad \mathrm{(idempotence)}$$

$$A + A B = A \qquad \mathrm{(absorption)} .$$

Idempotence removes repeated events within one product; absorption removes any product that contains another product. What remains is the sum of minimal cut sets,

$$\mathrm{TOP} = \sum_{i=1}^{m} C_i, \qquad C_i = \prod_{j \in C_i} E_j .$$

For a small tree the expansion is done by hand. For a large one, a short program does it: `analysis/ch06_fta.py` holds the tree as a dictionary of gates and performs the top-down expansion and the absorption step in about twenty lines, which is enough for the trees in this book and is the core of the fault-tree part of the C2O reliability tool proposed in TOOLS.md.

### 6.3.2 Quantification: rare-event approximation, upper bound and exact value

If the basic events are independent with probabilities $q_j$ at the mission time, the probability of a minimal cut set is

$$P(C_i) = \prod_{j \in C_i} q_j .$$

The cut sets are not mutually exclusive (two of them can occur together), so the top-event probability is given exactly by the inclusion–exclusion expansion

$$P(\mathrm{TOP}) = \sum_i P(C_i) - \sum_{i<k} P(C_i C_k) + \sum_{i<k<l} P(C_i C_k C_l) - \cdots .$$

The approximations in use are:

- the **rare-event approximation**, the first term only:

$$P_{\mathrm{RE}} = \sum_i P(C_i) ;$$

- the **min-cut upper bound**, which treats the cut sets as if they were independent:

$$P_{\mathrm{MCUB}} = 1 - \prod_i \left[ 1 - P(C_i) \right] ;$$

- the **exact value**, by inclusion–exclusion, by binary decision diagrams, or (for a modest number of basic events) by enumerating all $2^n$ states of the basic events and summing the probabilities of those in which the structure function is true.

For coherent trees (no NOT gates) the ordering $P_{\mathrm{exact}} \le P_{\mathrm{MCUB}} \le P_{\mathrm{RE}}$ holds. The rare-event approximation errs on the safe side, by an amount that grows with the cut-set probabilities and their number. For $n$ disjoint cut sets of equal probability $q$ the exact value is $1 - (1-q)^n$, and the relative overestimate of the rare-event form is

$$\epsilon = \frac{nq - \left[1 - (1-q)^n\right]}{1 - (1-q)^n} .$$

Figure 6.2 plots it. With seven cut sets, as in EOSAT-1's command-link tree, the overestimate is 0.30 % at $q = 10^{-3}$ and 3.04 % at $q = 10^{-2}$; with eighteen cut sets of probability 0.05, which is what a single-string spacecraft's top-level tree looks like over several years, it reaches 49.3 %. The approximation is excellent for safety trees, where cut-set probabilities are small, and can mislead for mission-loss trees of long missions with many single points.

![Figure 6.2](figures/out/fig_d4_06_2_rare_event.png)

**Figure 6.2** — Relative overestimate of the rare-event approximation for $n$ disjoint cut sets of equal probability $q$.

*[Source: analytic; values in `analysis/ch06_fta.py`; drawn by `figures/scripts/fig_d4_06_2_rare_event.py`]*

**A worked check: 2-of-3 voting.** Three identical channels A, B and C vote, and the function is lost if two fail. The minimal cut sets are $\{A,B\}$, $\{A,C\}$ and $\{B,C\}$. With $q = 0.01$ per channel the rare-event value is $3q^2 = 3.00 \times 10^{-4}$, and the exact value, the binomial probability of two or more failures, is $3q^2(1-q) + q^3 = 2.98 \times 10^{-4}$. The difference is the $-2q^3$ correction from the pairwise intersections, which the rare-event form drops.

## 6.4 Fault tree and RBD: two views of one function

A reliability block diagram and a fault tree of the same function are two drawings of one Boolean structure. The block diagram draws the success paths and the fault tree draws the failure combinations, and De Morgan's laws turn one into the other:

$$\overline{A \cdot B} = \bar A + \bar B, \qquad \overline{A + B} = \bar A \cdot \bar B .$$

A series arrangement of blocks (all must work) becomes an OR gate over their failures; a parallel arrangement (one must work) becomes an AND gate; a k-of-n arrangement of working units becomes an $(n-k+1)$-of-$n$ gate over failures. The minimal cut sets of the fault tree are the minimal sets of blocks whose removal cuts every path through the diagram, which is where the name comes from.

Because the two describe one structure, their exact probabilities agree to rounding, and computing both is a useful check on either: an error in the tree (a missing event, a wrong gate) or in the diagram (a block in the wrong arrangement) shows up as a disagreement. Section 6.7.4 runs that check on EOSAT-1. Where the two differ in practice is in what they make visible. A diagram shows architecture at a glance and is the right tool for allocation and trade studies; a tree shows dependencies (a shared power line, a switch, a common cause) that a diagram can only hold in its block definitions.

## 6.5 Common-cause failure

Redundancy works because two independent units rarely fail together. Common-cause failure (CCF) is the name for the events that defeat that independence: a design error present in both units, a manufacturing defect in one lot, a shared environment (a thermal excursion, a radiation event, a contamination source), a shared support function (power, clock, data bus), or one maintenance or operational error applied to both. ECSS's safety training material states the rule that follows: common-cause and common-mode failures are analysed as single failures [ECSS-L2-Q40-2023]. ECSS-Q-ST-30C Rev.1 gives a checklist of generic common-cause parameters in an annex, which the dependability analyst works through for every redundant set [ECSS-L2-Q30-2023, citing ECSS-Q-ST-30C Rev.1 Annex L].

The simplest quantitative model is the **β-factor model**. Each unit of a redundant set fails at a total rate $\lambda$, which is split into an independent part and a common part:

$$\lambda = \lambda_I + \lambda_C, \qquad \lambda_C = \beta \lambda, \qquad \lambda_I = (1-\beta)\lambda .$$

The common part is a single event that fails all units of the set at once. In the fault tree it appears as one basic event under the OR gate above the redundant group, with probability

$$q_C = 1 - e^{-\beta \lambda t} ,$$

and it forms a minimal cut set of size one. For a hot-redundant pair with independent part $q_I = 1 - e^{-(1-\beta)\lambda t}$,

$$Q_{\mathrm{pair}} = 1 - (1 - q_I^2)(1 - q_C) \approx q_I^2 + \beta \lambda t .$$

The approximation shows the effect at once. For a pair whose single-unit probability is a few per cent, $q_I^2$ is of order $10^{-3}$, while a β of 0.05 adds $0.05\,\lambda t$, which is of the same order. A few per cent of common cause can halve the benefit of redundancy; ten per cent can remove most of it. No source verified for this book gives a β for spacecraft units, where two units of one design from one lot share one environment, so this book treats β as a sensitivity from 0 to 0.10 (extension X4) rather than inventing a number.

The β-factor model is crude. It ignores the possibility that a common cause fails two of three units but not the third, it takes the common part as a fixed fraction of the total rate rather than modelling the causes, and it gives no credit for diversity. Its value is that it is simple enough to put in every tree, and that it forces the question the checklist asks: what do these units share?

## 6.6 FTA for safety and for FDIR verification

**Safety.** For a hazard, the fault tree and the failure-tolerance requirement meet in the cut-set sizes. "No single failure or operator error shall have critical or catastrophic consequences, and no two independent failures or errors shall have catastrophic consequences" [ECSS-L2-Q40-2023] translates into: every minimal cut set of a catastrophic top event contains at least three events, and every minimal cut set of a critical one at least two, with common causes counted as single events. The CubeSat Design Specification's three independent RF inhibits [CDS-R14.1, 2.3.7] are this rule applied to inadvertent transmission. Chapter 8 builds the corresponding tree.

**FDIR verification.** FDIR mechanisms implement the redundancy that the block diagram assumes. A switch to a spare unit is an action, and an action needs a trigger, a decision and a path. The fault tree is the place to check that none of these depends on the failed item. The checks are mechanical:

1. For each redundant group, add the event "switchover does not happen" under an AND gate with the primary's failure. If the probability of that event is not zero, it creates a cut set of size two that bypasses the spare.
2. For each switchover event, ask what triggers it (an on-board monitor, a timer, a ground command) and add the trigger's own failure modes as inputs.
3. If the trigger is a ground command, ask whether the command path is available when the primary has failed. If the primary is part of the command path, or powers it, the switchover cannot be commanded and the coverage of the switch is zero.

The third check is the one that finds hidden single-point failures, and it is the subject of the worked example.

## 6.7 EOSAT-1: loss of the command link

### 6.7.1 Top event, boundary and inputs

**Top event.** No telecommand can be accepted for longer than 48 h at any time before the end of the 3-year design life. The window is two periods of the command-loss timer (`ttc.yaml: cmd_loss_switch_timeout_s` = 86 400 s), so it includes the time the timer needs to switch transponders and to try again. Because every failure modelled is permanent, the top event is equivalent to permanent loss of the command function by $T$ = 26 298 h.

**Boundary.** The chain from the ground station's uplink to an accepted telecommand in the OBC, with the power supply to its elements. The ground segment, the battery and EPS controller (whose loss ends the mission through every function at once) and software design errors are outside the boundary; Chapter 14 covers software assurance. Each exclusion is a statement the tree's reader must see, and the report lists them.

**Elements and inputs.**

- S-band transponders P and R, cold redundant, one receiver chain each, 2000 FIT each (X2), dormant ratio 0.1 (X3). Selection by the command-loss toggle, S19 ea 4003 (`manual/08_fdir.md` §4.5).
- OBC A and B, cold redundant, 1500 FIT each. Switchover by ground command or FDIR; the sources disagree (Chapter 5, D4-DR-02).
- PDM paths A and B, cold redundant, 750 FIT each (X2), feeding the non-switchable `obc` and `ttc_rx` lines. Switchover by ground command (`manual/00_mission_overview.md` §4.3).
- A β-factor common cause on the two transponders, 0 in the baseline, 0.05 and 0.10 as sensitivities (X4).
- Switchover coverage $c$: 1 in the baseline, 0.90–0.95 as sensitivities (X4).

**Events considered and excluded.** Two candidates are left out, and the reasons belong in the report.

- *S-band patch release.* A failed release (Chapter 5, TTC-04) leaves the patches stowed. The simulator charges a stowed antenna 6 dB of link margin (`ttc_basic.py`), and the LOW and SAFE rungs and the uplink do not require deployment (`ttc.yaml: requires_antenna: false`). Volume S8, *Spacecraft Communications*, computes 39.7 dB of uplink margin at 5° elevation from the manual's own inputs, so a 6 dB loss does not close the uplink and the release is not an input to this tree. The manual's own uplink figure is "> 6 dB at 5°", which a 6 dB penalty would consume exactly; S8 records that discrepancy as an open question, and if its resolution brings the margin down near 6 dB the release must be added as a basic event with probability 0.02.
- *UHF beacon.* The beacon is a transmitter only; it carries housekeeping SID 11 and nothing else (`ttc.yaml`, `beacon:` block). It shares no single point with the S-band prime chain, which makes it valuable for diagnosis (O1, *Spacecraft Mission Operations*, Chapter 17), but it cannot receive a telecommand and so removes no cut set from this tree.

### 6.7.2 The tree and its minimal cut sets

Figure 6.1 (Section 6.2) shows the tree. Under the top OR gate are four branches: loss of the transponder pair, the transponder common cause, loss of the OBC pair, and loss of the PDM pair. Each pair is resolved into two AND gates: the primary fails and the spare fails, or the primary fails and the switchover does not happen.

The top-down expansion gives

$$\mathrm{TOP} = X_P X_R + X_P S_X + C_X + O_A O_B + O_A S_O + P_A P_B + P_A S_P ,$$

where $S_X$, $S_O$ and $S_P$ are the switchover failures and $C_X$ is the transponder common cause. No product absorbs another, so all seven are minimal: one of size one ($C_X$) and six of size two. In the baseline the switchover failures have probability zero and $C_X$ has probability zero (β = 0), so three cut sets carry all the probability. With any non-zero β, the common cause is a single-point failure of the command link, which is the formal statement of the rule in Section 6.5.

### 6.7.3 Quantification

**Static quantification.** The probabilities of the basic events at $T$ are $q_{XP} = q_{XR} = 1 - e^{-2000 \times 10^{-9} \times 26\,298} = 0.051237$, $q_{OA} = q_{OB} = 0.038679$ and $q_{PA} = q_{PB} = 0.019530$. Treating each spare as if it were powered for the whole mission (a static fault tree cannot represent a cold spare), the script gives the values of Table 6.1:

**Table 6.1** — Top-event probability of the command-link tree, baseline ($\beta = 0$, $c = 1$), by method.

| Method | $P(\mathrm{TOP})$ |
|---|---|
| Rare-event approximation (static, hot spares) | $4.502710 \times 10^{-3}$ |
| Min-cut upper bound (static, hot spares) | $4.497212 \times 10^{-3}$ |
| Exact enumeration of $2^{10}$ states (static, hot spares) | $4.497212 \times 10^{-3}$ |
| Equivalent RBD (static, hot spares) | $4.497212 \times 10^{-3}$ |
| Exact with cold spares, dormant ratio 0.1 | $2.508503 \times 10^{-3}$ |
| Monte Carlo of the cold-spare model ($8 \times 10^6$ histories) | $(2.476 \pm 0.018) \times 10^{-3}$ |

*[Source: `analysis/ch06_fta.py`]*

The table shows how the methods relate. The rare-event value exceeds the exact static value by 0.12 %, as Figure 6.2 predicts for seven cut sets of probability around $10^{-3}$. The min-cut upper bound equals the exact value to the digits shown, because the three non-zero cut sets share no events and are therefore independent. And the static tree overstates the probability by a factor of 1.8, because it treats the cold spares as if they aged at the full operating rate from launch.

**Dynamic quantification.** A cold spare is a sequence-dependent element: it fails at the dormant rate $d\lambda$ until it is switched on and at $\lambda$ afterwards. Dynamic fault trees represent it with a cold-spare gate, whose exact probability for two identical units with switching coverage $c$ is the complement of the Chapter 3 result,

$$Q_{\mathrm{CSP}} = 1 - e^{-\lambda T}\left[1 + c\,\frac{1 - e^{-d\lambda T}}{d}\right] .$$

The three pairs are independent of one another, so the top event is

$$P(\mathrm{TOP}) = 1 - (1 - Q_X)(1 - Q_C)(1 - Q_O)(1 - Q_P) ,$$

with $Q_C = 1 - e^{-\beta\lambda_X T}$ and the transponder pair evaluated at its independent rate $(1-\beta)\lambda_X$. The baseline group values are $Q_X = 1.466614 \times 10^{-3}$, $Q_O = 8.325674 \times 10^{-4}$ and $Q_P = 2.110279 \times 10^{-4}$, and the top event is $2.508503 \times 10^{-3}$. The Monte Carlo check samples the primary's life, the spare's dormant life and the spare's operating life for each pair; with $8 \times 10^6$ histories it returns $2.476 \times 10^{-3}$ with a standard error of $0.018 \times 10^{-3}$, 1.8 standard errors from the closed form. Three further runs with other seeds gave 2.541, 2.490 and $2.525 \times 10^{-3}$ with the same standard error, scattered about the closed form as they should be.

### 6.7.4 Cross-check against the RBD

The command chain is a branch of the Chapter 3 mission-success diagram: the transponder pair, the OBC pair and the PDM pair are three of its eighteen blocks, with the same rates, dormant ratio and perfect switching. One minus the product of those three block reliabilities is $2.508503 \times 10^{-3}$, identical to the dynamic fault tree's value, and in the static version the exact enumeration of the tree and the series–parallel diagram agree to $2 \times 10^{-17}$, which is rounding. The tree and the diagram describe the same logic, and the check confirms that neither contains a transcription error.

### 6.7.5 Common cause and switching coverage

Figure 6.3 and Table 6.2 show how the top event responds to the two parameters the baseline sets to their ideal values.

**Table 6.2** — Probability of losing EOSAT-1's command link by the end of the 3-year life, against the transponder common-cause fraction β and the toggle coverage $c$ (cold-spare model).

| β | $c$ = 1.00 | $c$ = 0.95 | $c$ = 0.90 |
|---|---|---|---|
| 0.00 | 0.00251 | 0.00499 | 0.00748 |
| 0.05 | 0.00499 | 0.00735 | 0.00971 |
| 0.10 | 0.00747 | 0.00971 | 0.01194 |

*[Source: `analysis/ch06_fta.py`]*

A β of 0.05 doubles the baseline, and so does a toggle coverage of 0.95: either removes about half the benefit of the second transponder. With both at their pessimistic values the probability rises by a factor of 4.8. The importance measures tell the same story from the cut sets. With β = 0.05 and $c$ = 0.95, the Fussell–Vesely importance of each event (the fraction of the top-event probability that comes from cut sets containing it) is 0.525 for the primary transponder, 0.286 for the common cause, 0.266 for the toggle failure and 0.259 for the redundant transponder, against 0.163 for each OBC and 0.042 for each PDM path (computed on the static tree, whose top-event probability at these settings is 0.00917). The common cause and the toggle each matter as much as the second transponder itself.

The toggle's coverage needs one more distinction. The 24 h timer repeats, so a random failure of one switching attempt is retried: with a per-attempt coverage of 0.90, two attempts inside the 48 h window succeed with probability $1 - 0.10^2 = 0.99$. A systematic failure is not retried in any useful sense. If service 19 rule ea 4003 has been disabled (O1, *Spacecraft Mission Operations*, Chapter 17, discusses a monitor disabled during commissioning), or if the timer is reset by something other than an accepted telecommand, every attempt fails in the same way and the coverage stays at 0.90 or lower. Systematic causes of this kind belong to the HSIA and to the operations procedures, and the tree should carry them as named events so that a coverage number does not hide them.

![Figure 6.3](figures/out/fig_d4_06_3_ccf_coverage.png)

**Figure 6.3** — Probability of losing the command link by 3 years against the transponder common-cause fraction β, for three toggle coverages. The dashed line is the baseline with the OBC and PDM switchovers dependent on the lost command path (Section 6.7.6).

*[Source: `analysis/ch06_fta.py`; drawn by `figures/scripts/fig_d4_06_3_ccf_coverage.py`]*

### 6.7.6 Hidden single-point failures in the switchover paths

The FDIR checks of Section 6.6 apply to each switchover event in the tree.

**Transponders.** The trigger is the on-board timer, the decision is service 19 rule ea 4003, and the action is `TTC_SWITCH_OTHER`. None depends on the failed receiver: the timer counts accepted telecommands in the OBC. The switchover is autonomous and, apart from the systematic causes above, independent of the failure.

**OBC.** The flight configuration and the simulator switch OBC units only on command (Chapter 5, D4-DR-02). A telecommand has to be received, decoded and executed. If OBC A has failed hard, it cannot execute the switch command, and EOSAT-1's documentation describes no hardware-decoded command path that bypasses the processor. Unless an autonomous switch exists, the switchover coverage $c_O$ is zero, and the cut set $\{O_A, S_O\}$ reduces to $\{O_A\}$: a single-point failure.

**PDM.** The non-switchable `obc` and `ttc_rx` lines keep the OBC and the receivers alive. If they are fed through PDM path A and path A fails open, the OBC and the receivers lose power together, and the ground command that would select path B cannot be received. The configuration does not state whether the non-switchable lines run through the A/B paths; if they do, $c_P$ is zero and $P_A$ becomes a single-point failure as well.

With both switchovers dependent on the lost command path, the script gives a probability of losing the command link of 0.05884 (Monte Carlo 0.05885 ± 0.00008), against 0.00251 in the baseline: a factor of 23.5. The OBC contribution alone is 0.04029, close to the 0.03868 of a single unprotected OBC, and the PDM contribution alone is 0.02178, close to a single path's 0.01953. The cold spares are still on board, but for the command function they are nearly worthless, and the 18-block mission-success diagram of Chapter 3 overstates EOSAT-1's reliability by crediting them.

**Design-review finding D4-DR-06 (switchover paths that need the lost function).** *Finding.* For the command function, the OBC A/B and PDM A/B redundancy relies on ground commands that the failure of the primary prevents from being executed (OBC) or received (PDM, if the non-switchable lines run through the failed path). The Chapter 3 RBD credits both pairs with perfect switching; with both switchovers at zero coverage its mission-success $R(3\,\mathrm{y})$ falls from 0.830 to 0.783, below the 0.80 of X1 (analysis/ch03_rbd_eosat1.py, 3G). *Analysis.* Fault tree of Section 6.7; the probability of losing the command link rises from 0.00251 to 0.05884 when the switchover coverages are set to zero. *Options.* (a) Autonomous OBC switchover after repeated resets within a time window, implemented in hardware or in the bootloader of the surviving unit (this also resolves D4-DR-02); (b) a hardware-decoded command path, in which the transponder decodes a small set of high-priority commands (unit selection, PDM path selection) and drives the switches directly without the OBC, as many larger spacecraft do; (c) feed the non-switchable lines from both PDM paths through ORing diodes so that neither path's failure removes them; (d) accept the single-point failures, record them on the critical-item list, and correct the RBD so that the reliability claim matches the architecture. Options (a) and (c) together restore most of the baseline value at the cost of a few components and a requirement on the bootloader; option (d) costs nothing in hardware and about 0.06 of command-link reliability over three years.

## Summary

- A fault tree resolves one well-defined top event (function, condition, time window) into the combinations of basic events that cause it. Its minimal cut sets, found by top-down expansion with idempotence and absorption, are the system's irreducible failure combinations.
- Quantification ranges from the rare-event sum (conservative, accurate when cut-set probabilities are small) through the min-cut upper bound to the exact value; for seven cut sets near $10^{-3}$ the rare-event error is about 0.1 %, for many cut sets near 0.05 it can reach tens of per cent.
- A fault tree and a block diagram of one function are the same Boolean structure; computing both is a check. Cold spares need a dynamic gate; a static tree that treats them as hot overstates EOSAT-1's command-link loss by a factor of 1.8.
- Common causes are single events and form cut sets of size one. A β of 0.05 on EOSAT-1's transponders doubles the probability of losing the command link, as does a toggle coverage of 0.95.
- Checking each switchover's trigger and path finds that EOSAT-1's OBC and PDM redundancy depends on commands the primary's failure prevents. With those switchovers at zero coverage the probability of losing the command link over three years rises from 0.0025 to 0.059 (D4-DR-06).

## Problems

**6.1** Draw the fault tree for the top event "EOSAT-1's battery cannot be charged for more than one orbit", using `eps.yaml` (two solar wings and body panels, EPS controller, battery protection, `htr_bat` line and the thermal limits of `fdir.yaml`). List the minimal cut sets and identify any of size one.

**6.2** A 2-of-3 voting system has identical channels with failure probability $q$. Find the minimal cut sets, and compute the rare-event and exact top-event probabilities for $q = 0.01$. What is the relative error of the rare-event form?

**6.3** Show, by De Morgan's laws, that the fault tree of a system of block A in series with the parallel pair (B, C) has the minimal cut sets $\{A\}$ and $\{B, C\}$, and that its exact top-event probability equals one minus the block-diagram reliability.

**6.4** EOSAT-1's four reaction wheels are 3-of-4, each at 1500 FIT. Compute the probability of losing three-axis wheel control by 3 years with independent failures, and again with a β-factor of 0.10. By what factor does the common cause increase it?

**6.5** Draw the fault tree for "inadvertent RF transmission before the end of the 45-minute CDS wait" with the three inhibits of extension X8. If each inhibit fails closed with probability $10^{-3}$ and the inhibits are independent, what is the top-event probability? What is it if a common cause with β = 0.05 affects all three?

**6.6** Does EOSAT-1's UHF beacon, on the non-switchable `ttc_rx` line, remove a cut set from the command-link tree? Does it remove one from a tree whose top event is "the ground cannot determine whether the OBC is alive"? Explain both answers with reference to `ttc.yaml`.

**6.7** A top-level tree for a single-string CubeSat has 18 cut sets of size one, each of probability 0.05 over the mission. Compute the rare-event and exact top-event probabilities and the relative error. Which value would you report, and why?

**6.8** Using Table 6.2, find the combination of β and $c$ that gives the same command-link loss probability as $c$ = 0.90 with β = 0. Explain in two sentences why the two parameters have nearly equal effect in this tree.

**6.9** Quantify a three-event version of the Hitomi attitude chain (erroneous rate estimate; unverified parameter uploaded; safe mode acting on the wrong estimate) with assumed probabilities of your choosing. Which single control removes the most probability, and is it a hardware, software or procedural control?

### Answers

**6.1** Open answer; the cut sets of size one should include the EPS controller and the battery protection circuit (charge path), plus any single harness connection between the array strings and the controller.

**6.2** Cut sets $\{A,B\}$, $\{A,C\}$, $\{B,C\}$. Rare-event $3.00 \times 10^{-4}$; exact $2.98 \times 10^{-4}$; relative error 0.7 %.

**6.3** $\overline{A \cdot (B + C)} = \bar A + \bar B \bar C$; cut sets $\{A\}$ and $\{B,C\}$; $P = 1 - R_A[1 - (1-R_B)(1-R_C)]$.

**6.4** Independent: 0.00852. With β = 0.10: 0.01087. Factor 1.28.

**6.5** Independent: $10^{-9}$. With β = 0.05: $5.00 \times 10^{-5}$ (the common term $\beta q$ dominates). Computed in `analysis/ch08_safety.py`.

**6.6** No: the beacon only transmits, so it adds no path for a telecommand. Yes for the second top event: the beacon's SID 11 shows the OBC is alive through a chain that shares no element with the S-band transmitter, the `ttc_tx` line or the patches, so it removes the cut sets made of S-band transmit-chain failures.

**6.7** Rare-event 0.90; exact $1 - 0.95^{18} = 0.603$; relative error 49.3 %. Report the exact value; the rare-event form is far outside its range of validity.

**6.8** β = 0.10 with $c$ = 1.00 gives 0.00747, against 0.00748. Both add a term close to $\lambda_X T \times$ (β or $1-c$) to the transponder group, because a common cause and a failed switch both turn the primary's failure into loss of the pair.

**6.9** Open answer.

## References

1. ECSS, *Space product assurance — Fault tree analysis — Adoption notice ECSS/IEC 61025*, ECSS-Q-ST-40-12C, 31 July 2008. [ECSS-Q-ST-40-12C] https://ecss.nl/standard/ecss-q-st-40-12c-fault-tree-analysis-adoption-notice-ecssiec-61025
2. ECSS, *Space product assurance — Dependability*, ECSS-Q-ST-30C Rev.1, 15 February 2017. [ECSS-Q-ST-30C-R1] https://ecss.nl/standard/ecss-q-st-30c-rev-1-space-product-assurance-dependability-15-february-2017/
3. ECSS, *ECSS Standardization Level 2 — Q30 Dependability* (training slides), September 2023. [ECSS-L2-Q30-2023] https://ecss.nl/wp-content/uploads/2023/09/ECSS-Standardization-Level2-Q30-Dependability-(2023).pdf
4. ECSS, *ECSS Training Level 2 — Q40 Safety* (training slides), September 2023. [ECSS-L2-Q40-2023] https://ecss.nl/wp-content/uploads/2023/09/ECSS-Training-L2-Q40_Safety-(2023-09).pdf
5. The CubeSat Program, Cal Poly SLO, *CubeSat Design Specification (1U–12U)*, Rev. 14.1, CP-CDS-R14.1, February 2022. [CDS-R14.1] https://www.cubesat.org/s/CDS-REV14_1-2022-02-09.pdf
6. IEC 61025, *Fault tree analysis (FTA)* (closed; further reading only).
