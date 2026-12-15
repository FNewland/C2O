# Chapter 5 — Failure Modes, Effects and Criticality Analysis

> **Recommended background.** Chapter 3 (reliability block diagrams and EOSAT-1's mission-success function) and Chapter 4 (where the failure rates come from and what they are worth). ECSS-Q-ST-30-02C (FMEA/FMECA) is the standard this chapter teaches from, with ECSS-Q-ST-30C Rev.1 (dependability) and ECSS-Q-ST-10-04C (critical-item control) beside it. *Concurrent Spacecraft Design* (D1) Chapter 15 introduces the worksheet on a simplified scale; this chapter uses the full ECSS scheme and does not repeat D1's introduction.

A reliability block diagram answers one question: what is the probability that the mission-success function survives? It says nothing about how a unit fails, what the rest of the spacecraft sees when it does, whether anything on board notices, or what happens next. Failure modes, effects and criticality analysis (FMECA) answers those questions, one failure mode at a time. It is the most widely required dependability analysis in space projects and also the one most often done badly, as a spreadsheet filled in after the design is frozen so that a review can tick a box. Done at the right time, it is the analysis that finds the single-point failures while they can still be designed out, that tells the fault detection, isolation and recovery (FDIR) designers which failures they must detect, and that feeds the critical-item list and the risk register with evidence.

This chapter teaches the ECSS-Q-ST-30-02C method from the worksheet up: severity categories and their safety anchoring, probability levels and the criticality number, critical items and single-point failures, the functional, hardware and process variants, and the hardware–software interaction analysis (HSIA) that the standard attaches to the FMECA. It then runs the method on EOSAT-1's power, command and attitude chains, checks every detection claim against the flight configuration, and reports what the check finds.

## Learning objectives

By the end of this chapter, you will be able to:

1. Run a functional and a hardware FMEA per ECSS-Q-ST-30-02C at the right level of the product tree, and a process FMECA for one assembly step.
2. Assign severity categories (1–4) and probability levels, compute the criticality number and identify critical items and single-point failures.
3. Trace each failure mode to its detection (telemetry, on-board monitor) and to its compensating provision, using EOSAT-1's FDIR rules.
4. Carry out a hardware–software interaction analysis on one FDIR chain.
5. Feed FMECA results into the critical-item list and the risk register.

---

## 5.1 Purpose and timing of FMEA and FMECA

A failure modes and effects analysis (FMEA) is a systematic, bottom-up walk through a product. For each item, the analyst lists the ways it can fail, works out the effect of each failure on the item itself and on the system, classifies the severity of the worst credible effect, and records how the failure would be detected and what in the design compensates for it. A failure modes, effects and criticality analysis (FMECA) adds a probability to each failure mode and combines it with the severity into a criticality ranking [ECSS-Q-ST-30-02C]. NASA practice uses the same two terms with the same meaning.

The analysis is bottom-up by construction, which makes it the complement of the fault tree of Chapter 6. A fault tree starts from one undesired event and searches downwards for every combination of causes; an FMECA starts from every failure mode and searches upwards for its consequences. The fault tree is good at combinations and poor at completeness; the FMECA is good at completeness and poor at combinations, because each row assumes one failure at a time. A dependability programme needs both.

Timing decides whether the analysis is engineering or paperwork. ECSS-Q-ST-30C Rev.1 places the functional FMEA in Phase B, where the architecture is still open, and the hardware FMECA in Phases C and D, where it is updated with the detailed design and closed before the qualification and acceptance reviews [ECSS-Q-ST-30C-R1]. ECSS's own training material makes the same point from the other side: Phase B is where the project defines its own severity categories, before anyone has scored a row [ECSS-L2-Q30-2023]. For a CubeSat this maps onto a small number of moments:

- before the preliminary design review (PDR), a functional FMEA on the block diagram, used to argue the redundancy architecture of Chapter 3;
- before the critical design review (CDR), a hardware FMECA on the unit list, with the probabilities from Chapter 4 and the detection column checked against the FDIR specification;
- before the qualification or acceptance review, a final issue in which every recommendation is closed, rejected with reasons, or carried to the critical-item list;
- for every assembly process that can damage flight hardware, a process FMECA, written before the first flight unit is built.

Figure 5.1 shows the steps of one pass through the analysis. The loop back from the recommendations to the product definition is the part that makes the analysis worth its cost: a recommendation that changes the design starts a new pass on the items it touches.

![Figure 5.1](figures/out/fig_d4_05_1_fmeca_flow.png)

**Figure 5.1** — Steps of an FMEA/FMECA pass, after the process of ECSS-Q-ST-30-02C. Steps 6 and 7 are the additions that turn an FMEA into an FMECA.

*[Source: ECSS-Q-ST-30-02C clauses 4–5, redrawn; `figures/scripts/fig_d4_05_1_fmeca_flow.py`]*

*[Source: ECSS-Q-ST-30C Rev.1 (phasing of dependability analyses); ECSS-L2-Q30-2023 (Phase B definition of severity categories)]*

## 5.2 The ECSS-Q-ST-30-02C worksheet

The standard's worksheet has thirteen fields [ECSS-Q-ST-30-02C, Annex B]: a header that identifies the product and its level; an identification number; the item or block, keyed to the reliability block diagram; its function; the failure mode; the failure cause (when the customer asks for it); the mission phase or operational mode; the failure effects, split into local and end effects; the severity classification; the failure detection method or observable symptoms; the compensating provisions; recommendations; and remarks. A FMECA adds the probability level and the criticality number.

Most of the engineering sits in the end effect, the detection and the compensating provision. The **end effect** is the effect at the level the analysis is judged against, normally the spacecraft and its mission. The **detection** field states what observable would reveal the failure: a telemetry parameter, an on-board monitor, an event, a ground observation. The **compensating provision** states what in the design limits the effect: a redundant unit, a protection circuit, an FDIR rule, an operational workaround. The analyst has to keep these separate. A detection that nobody acts on compensates for nothing, and a compensating provision that depends on a detection which does not exist cannot work.

### 5.2.1 Severity categories and their safety anchoring

ECSS-Q-ST-30-02C defines four severity categories, each with a dependability meaning and a safety meaning (Table 5.1). The dependability column is the one most rows of a spacecraft FMECA use; the safety column ties the analysis to the hazard analysis of Chapter 8.

**Table 5.1** — Severity categories of ECSS-Q-ST-30-02C with their severity numbers (paraphrased from the standard's Tables 4-1 and 5-1).

| Category | Level | Dependability effect | Safety effect (summary) | Severity number SN |
|---|---|---|---|---|
| Catastrophic | 1 | Loss of system; failure propagation (below system level) | Loss of life or permanently disabling injury; loss of an interfacing crewed system; loss of launch-site facilities; severe environmental effects | 4 |
| Critical | 2 | Loss of mission | Temporarily disabling injury; major damage to interfacing flight systems, ground facilities or property; major environmental effects | 3 |
| Major | 3 | Major mission degradation | (lower-consequence safety effects) | 2 |
| Minor or negligible | 4 | Minor mission degradation or any other effect | (lower-consequence safety effects) | 1 |

*[Source: ECSS-Q-ST-30-02C, Tables 4-1 and 5-1, clauses 4.2c and 5.2c]*

Parts of the scale surprise people who learned FMEA from automotive practice or from D1's simplified table. First, loss of mission is *critical*, category 2. *Catastrophic* is reserved for loss of the system and for the safety outcomes, so a CubeSat FMECA in which every mission-ending row is marked catastrophic has misread the scale. Second, the standard makes **failure propagation** a category 1 effect for analyses below system level: a failure that can spread beyond the item that failed, for example a short circuit that drags down a power bus shared by other units, is scored as catastrophic for dependability whatever its end effect looks like [ECSS-Q-ST-30-02C, clause 4.2c]. The rule exists because propagation defeats redundancy. Two cold-redundant transponders fed from one bus are no protection against a short that collapses the bus.

The severity is assigned to the end effect of the single failure, and the analyst has to state what the "single failure" includes. This book uses the convention that the architecture as designed (the redundant units, the k-of-n arrangements) is part of the system, so the failure of one of EOSAT-1's four reaction wheels has the end effect "loss of redundancy" and is minor. Autonomous FDIR actions and operator actions are recorded as compensating provisions and are not credited in the severity, because they are themselves failure-prone software and procedures that the HSIA of Section 5.5 verifies separately. Projects differ on this point, and the FMECA plan must say which convention is in force; the choice moves rows between categories 1–2 and 3–4.

### 5.2.2 Probability levels and the criticality number

For a FMECA, each failure mode receives a probability of occurrence over the period analysed. For a unit failing at a constant rate $\lambda_u$ with a fraction $\alpha_m$ of its failures in mode $m$, the mode rate is $\lambda_m = \alpha_m \lambda_u$ and the probability that the mode occurs within the exposure time $t$ is

$$P_m = 1 - e^{-\alpha_m \lambda_u t} \approx \alpha_m \lambda_u t .$$

For a one-shot event (a deployment, a release, a valve opening) the probability is the per-demand failure probability $1 - R_{\mathrm{shot}}$. The mode fractions $\alpha_m$ sum to one over the modes of a unit. They come from supplier data, from failure analysis of similar units, or from handbooks of failure-mode distributions; for a planning analysis they are estimates, and the worksheet must say so.

The standard turns $P_m$ into a **probability number** PN with four levels and turns the severity category into a **severity number** SN (Table 5.1). Its example probability levels are given in Table 5.2. The customer may tailor them [ECSS-Q-ST-30-02C, clause 5.2g].

**Table 5.2** — Example probability levels of ECSS-Q-ST-30-02C (Table 5-2).

| Level | Probability over the period analysed | PN |
|---|---|---|
| Probable | $P > 10^{-1}$ | 4 |
| Occasional | $10^{-3} < P \le 10^{-1}$ | 3 |
| Remote | $10^{-5} < P \le 10^{-3}$ | 2 |
| Extremely remote | $P \le 10^{-5}$ | 1 |

*[Source: ECSS-Q-ST-30-02C, Table 5-2 and clause 5.2g]*

The **criticality number** is the product

$$CN = SN \times PN ,$$

which runs from 1 to 16 [ECSS-Q-ST-30-02C, clause 5.2n]. Plotted on a 4 × 4 grid of severity against probability, the criticality numbers form the criticality matrix that most FMECA reports carry; EOSAT-1's is plotted in Section 5.7.3.

### 5.2.3 Critical items and single-point failures

The standard defines what makes an item critical, and the definition differs between the two forms of the analysis [ECSS-Q-ST-30-02C, clauses 4.3a and 5.3a]:

- In an **FMEA**, an item is critical if one of its failure modes is a single-point failure whose consequence is catastrophic, critical or major, or if one of its failure modes has catastrophic consequences.
- In an **FMECA**, an item is critical if one of its failure modes has catastrophic consequences, or if one of its failure modes has $CN \ge 6$.

A **single-point failure** (SPF) is a failure of one item that leads directly to the end effect with no redundancy or other provision to stop it. ECSS-Q-ST-30-02C uses the term without a formal definition, so the project's dependability plan must give one; this book uses "a single failure whose end effect is loss of mission or worse, with no redundant path in the architecture".

Critical items do not stay in the FMECA. They go to the critical-item list (CIL) controlled under ECSS-Q-ST-10-04C, where each one gets an owner, a control plan (design change, additional test, inspection, process control, or formal acceptance) and a status tracked to closure at the acceptance review [ECSS-Q-ST-10-04C]. Single-point failures that the project decides to keep are accepted through a waiver or deviation with a written rationale, and the corresponding risk enters the project risk register (Chapter 1). The FMECA is therefore the entry point of three other control systems, and its quality limits theirs.

## 5.3 Functional, hardware and process FMEA

**Functional FMEA.** In Phase B the units are not chosen, so the analysis works on functions: "store energy", "receive telecommands", "measure the magnetic field". The failure modes are functional (loss of function, degraded function, untimely function, function that cannot be stopped), and the end effects are traced through the functional block diagram. Its main product is the list of functions for which a single loss ends the mission, which is the input to the redundancy trade of Chapter 3. For EOSAT-1, a functional FMEA performed before the configuration froze would have shown "measure the magnetic field" as a single-string function on which both detumbling and magnetic momentum management depend.

**Hardware FMEA/FMECA.** From Phase C the analysis moves to the units of the product tree and, where the project asks for it, to piece parts. The level matters. An analysis at piece-part level for a whole 6U spacecraft runs to thousands of rows and is rarely read; an analysis at unit level misses failure modes that propagate across interfaces inside a unit. The usual compromise is a unit-level FMECA for the spacecraft, plus piece-part analyses of the interfaces where propagation is credible: power distribution outputs, data-bus transceivers, and the protection circuits whose own failure would disable the protection.

**Process FMECA.** A manufacturing or assembly step can also fail, and its failure may not show until the spacecraft is in orbit. ECSS-Q-ST-30-02C clause 8 adds a third factor for processes, the **detection number** DN, scored 1 when detection of the defect before delivery is very likely and 4 when it is extremely unlikely. The criticality number becomes

$$CN_{\mathrm{proc}} = SN \times PN \times DN ,$$

with a range of 1 to 64, and a process step is critical if $SN \ge 3$, or $PN = 4$, or $DN = 4$, or $CN_{\mathrm{proc}} \ge 12$ [ECSS-Q-ST-30-02C, clauses 8.3–8.4]. Detection is scored in the process FMECA because the same process defect can be harmless if inspection always finds it and dangerous if it escapes. In the hardware FMECA detection is recorded but not scored, because a flight failure detected by telemetry is still a flight failure.

Table 5.3 shows a process FMECA for crimping a harness contact on EOSAT-1's power distribution harness, one of the steps Chapter 13 treats in detail. The scores are illustrative judgements of the kind a small team would make, and the script records them as assumptions.

**Table 5.3** — Process FMECA for one crimp step (illustrative scores; $CN = SN \times PN \times DN$; critical if $SN \ge 3$, $PN = 4$, $DN = 4$ or $CN \ge 12$).

| Process failure mode | SN | PN | DN | CN | Critical |
|---|---|---|---|---|---|
| Wrong die or tool setting (under-crimp) | 3 | 2 | 3 | 18 | yes |
| Strands cut during stripping | 2 | 3 | 3 | 18 | yes |
| Insulation trapped in the barrel | 3 | 2 | 2 | 12 | yes |
| Contact not seated in the connector | 3 | 2 | 1 | 6 | yes ($SN \ge 3$) |
| Wrong contact part number | 2 | 1 | 1 | 2 | no |
| Bellmouth missing | 1 | 2 | 2 | 4 | no |

*[Source: scoring rules ECSS-Q-ST-30-02C clause 8; scores and results `analysis/ch05_fmeca.py`]*

The fourth row shows why the rule set has several triggers. An unseated contact has a low criticality number because a pull-back test after insertion finds it reliably, but its severity is high enough that the step is critical anyway, and the control (the pull-back test) must be written into the procedure and recorded.

### 5.3.1 FMECA of a bought unit

The piece-part route is closed for a board bought from a catalogue: the project has no schematic and no parts list. The unit is analysed as a black box, and the black box still has failure modes that can be written down, because they appear at its interfaces. Four kinds recur in stacks of bought boards.

- **It holds a shared bus.** A unit that locks up while driving a line of a shared bus low stops every unit on that bus. A published survey of CubeSat electrical interfaces reports that I²C, the most common stack bus, has caused lock-ups in orbit [BOUWMEESTER-2017]. The end effect is at system level, loss of the bus, although the fault is inside one unit.
- **It back-feeds a rail.** A unit with its own regulator or a second supply input can drive a rail that the power system has switched off, defeating a line switch that the FDIR, or an inhibit argument, relies on.
- **It starts in the wrong default state.** A transmitter enabled at power-on, an output that floats high during boot or a bus address that changes after a reset is a failure mode of the configuration and can occur with no part failed.
- **Its options do not match the stack.** A termination or pull-up fitted where the stack already has one, or a pin that carries a supply on one board and a signal on its neighbour, is present from first mating. Incoming inspection (§15.5.1) is the detection method, which is why the row belongs in the FMECA: it shows what the inspection is for.

Detection for the first three is at bus level, by a monitor that belongs to another unit: a bus watchdog on the controller, a current reading on the line that feeds the unit, a rail voltage read while the line is commanded off. The compensating provision is nearly always the same, removal of power from the unit through its own line switch, which is credible only if the unit is on a switchable line and cannot be back-fed. Table 5.3a gives two example rows in the worksheet's form. They are examples of the pattern and are not part of the 27-row EOSAT-1 worksheet of §5.7, whose counts are unchanged.

**Table 5.3a** — Example FMECA rows for a bought unit treated as a black box (illustrative; severity by the categories of §5.2.1, probability not scored).

| Item: failure mode | Local effect | End effect | SN | Detection | Compensating provision |
|---|---|---|---|---|---|
| Bought unit on a shared I²C bus: holds the data line low after a functional interrupt | No traffic on the bus | Loss of every function commanded over that bus until the unit is reset | 3 | Bus time-out on the controller; unit's line current unchanged | Power-cycle the unit through its line switch; bus buffer or isolator at the unit if the line is not switchable |
| Bought unit with a second supply input: back-feeds its rail when its line is commanded off | Rail stays up with the line switch open | Line switch no longer removes power; a latch-up or inhibit argument that relies on the switch fails | 3 | Rail voltage read with the line off, at incoming inspection and in the system functional test | Series diode or ideal-diode stage on the second input; option-sheet choice that removes the second input |

The supplier data to ask for are the unit's own failure-mode list if one exists, its behaviour on each interface at power-on, at reset and with the supply below its minimum, and the state of every output while unpowered. Where the vendor gives no failure-mode data, the fractions used to split a unit's failure rate between modes are assumptions and are marked as such in the worksheet, as §5.7.1 does for EOSAT-1, to be replaced when supplier data arrive.

*[Source: failure-mode pattern from ECSS-Q-ST-30-02C (interface failure modes in a hardware FMEA); bus lock-up record from Bouwmeester et al.; the two example rows are this book's]*

## 5.4 Detection and compensation: FMECA meets FDIR

### 5.4.1 From failure mode to monitored parameter

The detection column is where an FMECA connects to the FDIR design. For every failure mode of severity 1 or 2, the analyst must be able to answer three questions with a reference into the configuration:

1. Which observable changes when the failure occurs, and is it measured on board or only on the ground?
2. Which on-board monitor or rule watches that observable, with what threshold and what persistence?
3. Which action follows, and does that action compensate for the failure or only report it?

On EOSAT-1 the answers live in four places: the threshold rules of `subsystems/fdir.yaml`, the PUS service 12 monitoring definitions in `monitoring/s12_definitions.yaml`, the service 19 event-action rules in `monitoring/s19_rules.yaml`, and the cascade model in `fdir/fault_propagation.yaml`. The flight manual's FDIR chapter (`manual/08_fdir.md`) describes them for operators. An FMECA detection entry that cannot be traced to one of these files is a claim, and the worksheet should mark it as such.

The script that builds EOSAT-1's worksheet (`analysis/ch05_fmeca.py`) stores each detection as a typed reference, for example `("fdir", "eps.bus_voltage", 27.7)` or `("s19", 4003)`, and checks that each reference exists in the configuration. Observations that only the ground can make are typed separately, so the worksheet can list the severity 1–2 rows that have no on-board detection at all. The C2O FMECA tool proposed in TOOLS.md does not exist yet, so this chapter computes with its own script; the check is the one that tool is meant to perform.

### 5.4.2 Failure propagation and cascades

Some failures produce a sequence of effects in other subsystems, and EOSAT-1 models these explicitly. The `eps_undervoltage` cascade in `fault_propagation.yaml` fires when the bus voltage stays below 25.9 V (`threshold_ref: eps.bus_protection.cascade_v`) for 3 s. It then puts the non-essential heaters in standby 1 s later, switches the payload off after 2 s and commands the attitude and orbit control subsystem (AOCS) into its safe mode after 5 s. Measured from the moment the bus crosses 25.9 V, the actions land at 4 s, 5 s and 8 s (Figure 5.2, right).

The cascade is the bottom rung of a voltage ladder that the FMECA has to read as a whole, because a failure that drains the battery meets the rungs in sequence. `simulation.yaml` names the levels in one place (`eps.bus_protection`), and with the linear open-circuit voltage curve of `eps.yaml` (24.0 V at 0 % to 33.6 V at 100 %) each level corresponds to a state of charge:

$$\mathrm{SoC} = 100 \times \frac{V - 24.0}{33.6 - 24.0}\ \% .$$

Table 5.4 applies this conversion to every rung of the ladder.

**Table 5.4** — EOSAT-1's bus-voltage protection ladder, the state of charge at each rung, and the time between rungs at the 22.9 W nominal load with no array input.

| Rung | Level (V) | SoC (%) | Charge to next rung (%) | Time to next rung at 22.9 W (s) |
|---|---|---|---|---|
| `uv_v`: load shed begins | 28.4 | 45.8 | 7.29 | 1146 |
| `eps_safe_v`: FDIR EPS safe | 27.7 | 38.5 | 16.67 | 2620 |
| `aocs_safe_v`: FDIR AOCS safe | 26.1 | 21.9 | 2.08 | 328 |
| `cascade_v`: `eps_undervoltage` cascade | 25.9 | 19.8 | — | — |

*[Source: levels `simulation.yaml: eps.bus_protection`; OCV `eps.yaml: battery`; load from O1 NUMBER_LOG (NUMBERS.md); results `analysis/ch05_fmeca.py`]*

The computed states of charge reproduce the percentages written beside the levels in `simulation.yaml` (45.8, 38.5, 21.9 and 19.8 %), which checks both the curve and the arithmetic. The ladder is strictly monotonic, so no rung can fire before the one above it on a slow discharge. The internal-resistance drop at the corresponding current (0.88 A × 0.05 Ω = 0.044 V) is small against the 0.2 V gap between the two bottom rungs, so measurement on a loaded bus does not reorder them. The last gap is short: 328 s at nominal load. An FMECA row for a fast discharge (a shorted load, for instance) should note that the AOCS safe rule and the cascade fire within a few minutes of each other, and that the cascade's own AOCS action is then redundant with the rule that has just fired.

![Figure 5.2](figures/out/fig_d4_05_2_cascade.png)

**Figure 5.2** — Left: EOSAT-1's bus-voltage protection levels on the linear battery OCV curve, with the state of charge at each rung. Right: the `eps_undervoltage` cascade after a sustained crossing of 25.9 V: 3 s persistence, then heater standby, payload off and AOCS safe mode at 4, 5 and 8 s.

*[Source: `simulation.yaml`, `eps.yaml`, `fdir/fault_propagation.yaml`; drawn by `figures/scripts/fig_d4_05_2_cascade.py`]*

## 5.5 Hardware–software interaction analysis

On a spacecraft whose fault management is software, a hardware failure mode is only compensated if the software does the right thing. ECSS-Q-ST-30-02C attaches a hardware–software interaction analysis to the FMECA for this reason [ECSS-Q-ST-30-02C, clause 7]. The HSIA is performed concurrently with the FMECA so that it can still change hardware design and software requirements; it checks that the software specification covers each hardware failure as the FDIR requirements demand; and for each failure mode it records three things: the triggering symptoms, the software action, and the effect of that action on the product's function. Its outputs feed the critical-item list and the FDIR policy, and nonconforming cases go into the nonconformance system of Chapter 15. The standard asks for the HSIA early in Phase B, without formal documentation, to shape the software requirements, and again in Phases C and D to verify them [ECSS-Q-ST-30-02C, clauses 7.2–7.3].

The ECSS training material lists HSIA beside FMECA as one of the core reliability analyses [ECSS-L2-Q30-2023]. The JAXA report on the loss of Hitomi is the clearest public case of what it guards against. The investigation describes attitude-control software acting on a single erroneous estimate, a safe-mode response that made the situation worse because of a parameter uploaded without verification, and reliability requirements on the fault-management design that were too sparse to catch either [JAXA-HITOMI-2016]. Each of those is a row that an HSIA asks about: what are the triggering symptoms, what does the software do, and what does that do to the spacecraft?

*[Source: ECSS-Q-ST-30-02C clause 7; JAXA-HITOMI-2016]*

An HSIA on EOSAT-1 has a further source of evidence that most projects lack: the comments in its own configuration files record a long series of interaction defects found and fixed. The service 19 rules file notes several event-action rules whose dispatched function did not match the rule's description; one of them, intended to switch the payload off when the battery state of charge became critical, dispatched an AOCS slew command instead, so the rule reported that it had fired and the payload stayed on (`s19_rules.yaml`, ea 1001). The threshold rules file records a rule on `aocs.wheels_enabled` that, armed before commissioning, latched safe mode on the first tick of every run because the bootloader starts with all wheels disabled (`fdir.yaml`, now gated with `min_phase: 6`). Both are textbook HSIA findings: the triggering symptom was right, the software action was wrong or untimely, and the effect on the function was the opposite of the intent. Chapter 14 takes up the software product assurance side.

## 5.6 RPN and why ECSS does not use it

Many FMEA practices outside ECSS rank failure modes by a risk priority number,

$$\mathrm{RPN} = S \times O \times D ,$$

the product of severity, occurrence and detection scores on 1–10 or 1–5 scales. SpaceCDF's FMECA service, used by the C2O design tool, uses 1–5 scales and an RPN (TOOLS.md §1.2). ECSS-Q-ST-30-02C uses $SN \times PN$ for hardware and adds detection only for processes.

The RPN has two weaknesses for flight hardware. Its factors are ordinal scores, and multiplying ordinal scores gives numbers whose ordering depends on the scale chosen: a mode with $S = 5$, $O = 1$, $D = 1$ scores 5, below a mode with $S = 2$, $O = 2$, $D = 2$ at 8, although the first may be catastrophic and the second a nuisance. And scoring detection in a flight FMECA rewards the analyst for making a failure observable even when nothing can be done about it once observed. ECSS avoids both by never letting a low score in one factor hide a catastrophic severity: a catastrophic mode is critical whatever its criticality number.

The EOSAT-1 worksheet makes the comparison concrete. The script scores each row a second time on SpaceCDF-style 1–5 scales, with severity mapped from the ECSS category (5, 4, 3, 1 for categories 1 to 4), occurrence from the probability number (1, 2, 3, 5 for PN 1 to 4), and detection scored 1 for an on-board automatic detection, 3 for a ground-only observation and 5 for none. The mapping is this chapter's assumption. Over the 27 rows the two rankings agree well overall (Spearman rank correlation 0.90), and they disagree exactly where the theory says they should:

- The reservoir heater stuck on (PROP-02), which melts the iodine and can release hot vapour and liquid, is catastrophic and therefore critical under ECSS, with $CN = 4 \times 1 = 4$. Its RPN of 5 puts it in the bottom third of the RPN ranking, below an open circuit in the battery heater (RPN 9).
- The magnetometer boom deployment (AOCS-02), a major-severity row with only ground detection, rises to fifth place by RPN because its detection score is poor, while ECSS places it with the other $CN = 6$ rows.

Neither ranking is wrong as arithmetic. The ECSS scheme is the one that keeps a low-probability catastrophic hazard on the critical-item list, which is the purpose of the list.

## 5.7 EOSAT-1: FMECA of the power, command and attitude chains

### 5.7.1 Scope, inputs and conventions

The worked example builds a unit-level hardware FMECA of EOSAT-1, concentrating on the chains the plan names (power and command) and adding the attitude, payload and propulsion rows that the criticality ranking needs for context. Its inputs and conventions are these.

- **Product tree and architecture.** The flight manual's redundancy table (`manual/00_mission_overview.md` §4.3), the AOCS sensor list (`manual/02_aocs.md` §2.1), the TT&C architecture (`manual/05_ttc.md` §2, `subsystems/ttc.yaml`) and the power lines of `eps.yaml`.
- **Exposure time.** The 3.0-year design life, $T$ = 26 298 h (`eps.yaml: array_losses.design_life_years`).
- **Unit failure rates.** The C2O planning rates (X2; `design/configs/reliability_rates.yaml`), with the magnetometer and the gyro unit at the table's default 1000 FIT and the EPS rate split into 750 FIT for the controller and 750 FIT per PDM path, as in Chapter 3. These are order-of-magnitude planning values (Chapter 4).
- **Mode fractions.** Assumed per row (for example 30 % of battery failures as a shorted cell, 20 % as an open cell) and listed in the script. They are planning estimates, to be replaced by supplier failure-mode data.
- **Severity.** Assigned to the end effect with the redundant architecture in place, FDIR and operators not credited (Section 5.2.1). Mission success is "imaging and downlink available" (X1).
- **Probability levels.** The ECSS example levels of Table 5.2.

### 5.7.2 The worksheet

Table 5.5 gives the full set of 27 rows in summary form; the script holds the complete worksheet with causes, phases, local effects, detection references and compensating provisions, and Table 5.6 prints five of the rows in full.

**Table 5.5** — EOSAT-1 FMECA summary: failure-mode probability over 3 years, ECSS numbers, critical items (C) and single-point failures (SPF).

| ID | Item: failure mode | Cat. | $P$ (3 y) | PN | SN | CN | C | SPF |
|---|---|---|---|---|---|---|---|---|
| EPS-01 | Battery: one cell shorted | 3 | 6.29e-3 | 3 | 2 | 6 | C | |
| EPS-02 | Battery: cell open circuit | 2 | 4.20e-3 | 3 | 3 | 9 | C | SPF |
| EPS-03 | Battery: capacity fade beyond prediction | 3 | 8.38e-3 | 3 | 2 | 6 | C | |
| EPS-04 | Battery: overtemperature, thermal runaway | 1 | 2.10e-3 | 3 | 4 | 12 | C | |
| TCS-01 | Battery heater: thermostat fails closed | 2 | 1.31e-3 | 3 | 3 | 9 | C | |
| TCS-02 | Battery heater: open circuit | 3 | 1.31e-3 | 3 | 2 | 6 | C | |
| EPS-05 | EPS control/MPPT: no output | 2 | 9.81e-3 | 3 | 3 | 9 | C | SPF |
| EPS-06 | PDM path A: open | 4 | 9.81e-3 | 3 | 1 | 3 | | |
| EPS-07 | Non-switchable lines: short to return | 1 | 1.97e-3 | 3 | 4 | 12 | C | |
| EPS-08 | Solar wing (one of two): fails to deploy | 3 | 1.00e-2 | 3 | 2 | 6 | C | |
| TTC-01 | Selected transponder: receiver deaf | 4 | 3.11e-2 | 3 | 1 | 3 | | |
| TTC-02 | Selected transponder: TX/PA dead | 4 | 2.08e-2 | 3 | 1 | 3 | | |
| TTC-03 | S-band PA: overtemperature | 4 | 5.00e-2 | 3 | 1 | 3 | | |
| TTC-04 | S-band patches: release fails | 2 | 2.00e-2 | 3 | 3 | 9 | C | SPF |
| OBDH-01 | OBC A: hard failure | 4 | 2.72e-2 | 3 | 1 | 3 | | |
| OBDH-02 | OBC A: software hang or SEFI | 4 | 5.00e-1 | 4 | 1 | 4 | | |
| OBDH-03 | Active CAN bus: failure | 4 | 1.31e-3 | 3 | 1 | 3 | | |
| AOCS-01 | Magnetometer: no output | 2 | 2.60e-2 | 3 | 3 | 9 | C | SPF |
| AOCS-02 | Magnetometer boom: fails to deploy | 3 | 2.00e-2 | 3 | 2 | 6 | C | |
| AOCS-03 | Reaction wheel (one of four): seizure | 4 | 1.95e-2 | 3 | 1 | 3 | | |
| AOCS-04 | Gyro unit: rate output lost | 2 | 2.60e-2 | 3 | 3 | 9 | C | SPF |
| AOCS-05 | Star camera ST1: blind or failed | 4 | 3.87e-2 | 3 | 1 | 3 | | |
| AOCS-06 | CSS head (one of six): open | 4 | 1.31e-3 | 3 | 1 | 3 | | |
| PLD-01 | Imager detector chain: no valid data | 2 | 1.31e-2 | 3 | 3 | 9 | C | SPF |
| PLD-02 | FPA cooler: fails on, FPA overheats | 3 | 5.25e-3 | 3 | 2 | 6 | C | |
| PROP-01 | Iodine reservoir: loss outside firing | 3 | 1.31e-2 | 3 | 2 | 6 | C | |
| PROP-02 | Reservoir heater stuck on: iodine above its melting point | 1 | 1.0e-6 | 1 | 4 | 4 | C | |

*[Source: rates `design/configs/reliability_rates.yaml` (X2); architecture from the flight manual and configs; mode fractions, the TTC-03 and OBDH-02 probabilities and the PROP-02 probability are assumptions listed in `analysis/ch05_fmeca.py`, which produces every number]*

**Table 5.6** — Five EOSAT-1 FMECA rows in full (abridged wording).

| ID | Function | Failure mode / cause | End effect | Detection (configuration reference) | Compensating provision |
|---|---|---|---|---|---|
| EPS-04 | Store energy | Overtemperature leading to thermal runaway; heater stuck on, overcharge, internal short | Cell venting; damage propagates to adjacent units (category 1, propagation) | `fdir.yaml`: `tcs.temp_battery > 42` → heater off, `on_clear` back to thermostat; `> 50` → payload off; S19 ea 3002 → TX off; cascade `tcs_battery_overtemp` at 45 °C → reduce charge rate | Thermostat (+5/+10 °C); FDIR heater override; charge protection (CDS 2.3.6) |
| EPS-07 | Distribute power | Short to return on the non-switchable `obc` or `ttc_rx` line; harness chafe, capacitor short | No overcurrent trip on these lines; the fault can load the main bus (category 1, propagation) | None found on board (`eps_basic` trips only switchable lines; no `fdir.yaml` rule) | Not defined in the configs (finding D4-DR-04) |
| TTC-04 | Radiate S-band | Patch release fails; restraint not severed, hinge jam | HIGH rung refused (`antenna_deployed` gate); image return limited to the LOW rung, 1/8 of the rate | `0x0520 antenna_deployed` microswitch and RSSI step, seen on the ground | Redundant burn-wire circuit acting on the same mechanism |
| OBDH-01 | Process commands | OBC A hard failure | Repeated resets; spacecraft emergency; OBC B needed | `fdir.yaml`: `obdh.reboot_count > 4` → `spacecraft_emergency`; S12 0x030A alarm above 3 | OBC B (cold); switchover path disputed (finding D4-DR-02) |
| AOCS-01 | Measure magnetic field | No output; fluxgate or electronics failure | No B-dot detumble, no magnetic desaturation; wheels saturate; loss of mission | None on board; `0x025C mag_enabled` and `0x0277` field magnitude, seen on the ground | None (single string) |

*[Source: `subsystems/fdir.yaml`, `monitoring/s12_definitions.yaml`, `monitoring/s19_rules.yaml`, `fdir/fault_propagation.yaml`, `manual/02_aocs.md` §2.1.1, `manual/05_ttc.md` §2.3; `analysis/ch05_fmeca.py`]*

### 5.7.3 Results

![Figure 5.3](figures/out/fig_d4_05_3_crit_matrix.png)

**Figure 5.3** — Criticality matrix of the EOSAT-1 FMECA. Shaded cells have $CN \ge 6$; catastrophic rows are critical in any cell. Twenty-five of the 27 rows fall in the "occasional" probability column.

*[Source: ECSS-Q-ST-30-02C Tables 5-1 to 5-3; data from `analysis/ch05_fmeca.py`; drawn by `figures/scripts/fig_d4_05_3_crit_matrix.py`]*

The script returns 17 critical items among the 27 rows and six single-point failures: the battery open-cell mode (EPS-02), the EPS controller (EPS-05), the S-band patch release (TTC-04), the magnetometer (AOCS-01), the gyro unit (AOCS-04) and the imager detector chain (PLD-01). The six are the same units as the six largest unreliability contributors in Chapter 3's ranking (magnetometer, gyro unit, payload, patch release, battery and EPS control), which is the agreement a bottom-up and a top-down view of one architecture should reach.

Figure 5.3 also shows a weakness of the example probability scale for a mission like this one. Twenty-five of the 27 rows land in the "occasional" column, between $10^{-3}$ and $10^{-1}$ over three years, so the probability number carries almost no information and severity does all the sorting. The standard allows the customer to tailor the levels. As a test, the script repeats the classification with levels anchored to EOSAT-1's reliability budget: the X1 requirement $R(3\,\mathrm{y}) \ge 0.80$ leaves an unreliability budget of 0.20, and the tailored scale puts PN 4 above a tenth of that budget ($P > 0.02$) with decade steps below it. The critical list shrinks from 17 to 16 items (the battery heater open-circuit row drops out). For this spacecraft, tailoring the scale changes little; the critical list is driven by the severity convention and by the number of single-string functions. That finding is worth recording in its own right, because it shows the project where effort pays: removing a single-point failure moves a row two categories, while refining a failure rate rarely moves it one column.

### 5.7.4 Traceability check against the configuration

Every on-board detection reference in the worksheet exists in the EOSAT-1 configuration; the script finds no reference to a rule, monitor or event action that is not there. The reverse check is less clean, and both directions matter.

**Severity 1–2 rows with no on-board detection.** Four rows have nothing on board that would notice the failure: the battery open cell (EPS-02), the short on a non-switchable line (EPS-07), the patch release (TTC-04) and the magnetometer (AOCS-01). For EPS-02 and TTC-04 this is acceptable: nothing on board could compensate anyway, and the ground sees the symptoms at the next pass (bus collapse in eclipse; the `antenna_deployed` flag and the HIGH rung refused). AOCS-01 and EPS-07 are findings.

**FDIR rules cited by no row.** Eight of the 17 rules in `fdir.yaml` are cited by no row of this worksheet: the sustained attitude-error rule, three of the four wheel-temperature rules (the worksheet cites one wheel as representative), the `wheels_enabled` rule, the AOCS-safe voltage rule at 26.1 V, the OBC overtemperature rule and the battery cold rule. A rule with no failure mode behind it is either protecting against something the FMECA forgot or is not needed; a complete worksheet has a row for each, and Problem 5.5 asks for them.

### 5.7.5 Hardware–software interaction analysis of two chains

**Command chain (TTC-01).** The triggering symptom is that the OBC accepts no telecommand: the on-board counter `ttc.time_since_last_tc` (0x053D) keeps rising. The software action is event 0x0514 `CMD_LOSS_TIMEOUT` when the counter reaches `cmd_loss_switch_timeout_s` = 86 400 s, and service 19 rule ea 4003 then dispatches `TTC_SWITCH_OTHER`, a blind toggle to the unit not selected. The effect on the function is that commanding is restored within 24 h of the last accepted telecommand if the other unit works. The HSIA checks four properties of this chain. First, the trigger uses what the spacecraft can observe; the manual records that earlier versions triggered on link margin and bit error rate, which are measured only on the ground, so the rules could never fire (`manual/08_fdir.md` §4.5). Second, the toggle goes both ways, so a dead redundant unit is switched back to the primary. Third, the autonomous switch does not reset the timer, so the toggling repeats every 24 h. Fourth, with both units dead the toggling is harmless. The residual risk is that the cold spare has already failed while dormant when the primary fails. With 2000 FIT, a dormant ratio of 0.1 and $T$ = 26 298 h, the probability that the selected unit fails within the design life is 0.0512, and the probability that the spare is already dead when it does is

$$P(\mathrm{spare\ dead} \mid \mathrm{primary\ fails}) = \frac{(1-e^{-\lambda T}) - \frac{1}{1+d}\left(1-e^{-(1+d)\lambda T}\right)}{1-e^{-\lambda T}} = 0.00260 ,$$

which the script confirms by numerical integration of $\int_0^T \lambda e^{-\lambda t}(1 - e^{-d\lambda t})\,dt$. A transmitter-only failure (TTC-02) is the opposite case: telecommands are still accepted, so the timer never fires, and the ground has to command the switch. The FMECA must keep the two modes in separate rows because their compensation is different.

**OBC switchover chain (OBDH-01).** Here the HSIA finds that three sources disagree about what happens after repeated resets. The mission overview gives the OBC switchover as "ground command or FDIR after 3 watchdog resets" (`manual/00_mission_overview.md` §4.3). The OBDH manual says that after three consecutive watchdog resets the OBC stays in the bootloader and waits for the ground (`manual/04_obdh.md` §2.2). The configuration has a service 12 alarm above three reboots and a level-3 rule `obdh.reboot_count > 4` → `spacecraft_emergency`, and the simulator's OBC model switches units only on command (`obc_switch_unit`). In addition, `obdh.reboot_count` is cumulative: it counts every reboot, of any cause, since it was last cleared, and only a ground command clears it. An HSIA row therefore records the triggering symptom (fifth reboot since the last clear), the software action (emergency latched; no unit switch) and the effect (the spacecraft stays in emergency until the ground acts, even if the reboots were months apart). At an assumed rate of one reset of any cause per month, a spacecraft whose counter is never cleared reaches the emergency in five months.

**Design-review finding D4-DR-02 (OBC switchover logic; also raised in Chapter 3).** *Finding.* The mission overview, the OBDH manual, the FDIR configuration and the simulator give three different responses to repeated OBC resets, and the reboot counter that drives the emergency rule has no time window. *Analysis.* HSIA of OBDH-01 above; the counter behaviour from `obdh_basic.py` (`obc_clear_reboot_cnt` is the only reset). *Options.* (a) Make the counter count consecutive resets within a window (for example resets less than one orbit apart) and switch to OBC B autonomously after three, as the mission overview states; (b) keep the switchover with the ground and correct the mission overview, accepting that OBC B is reachable only through a command path that Chapter 6 shows depends on the failed unit; (c) keep both and add a ground procedure that clears the counter at every pass. The FTA of Chapter 6 quantifies what option (b) costs.

**Design-review finding D4-DR-04 (short on a non-switchable line).** *Finding.* `simulation.yaml` defines overcurrent thresholds for all nine lines, including the non-switchable `obc` (2.0 A) and `ttc_rx` (0.3 A) lines, but the EPS model applies the trip only to switchable lines, and no configuration states what protects the bus from a short on a line that cannot be switched off. Under ECSS-Q-ST-30-02C clause 4.2c the row is category 1 (propagation). *Options.* (a) Specify a current limiter on each non-switchable line that limits without latching off (so the OBC and receiver are not lost to a transient); (b) feed each non-switchable line through a fuse sized above the limiter, accepting the loss of the line on a hard short; (c) record a piece-part FMEA of the distribution board that shows propagation is not credible. Option (a) is the usual design and keeps the spacecraft commandable through transients.

**Design-review finding D4-DR-05 (single-string magnetometer).** The magnetometer is single string, its loss ends magnetic momentum management, and no on-board monitor watches it; its validity flag `aocs.mag_enabled` (0x025C) is seen only on the ground. The flight manual also places it at the tip of a deployed boom (`manual/02_aocs.md` §2.1.1), a one-shot deployment that the Chapter 3 RBD does not include; at the C2O planning value for a deployable (0.98) the boom adds a further 0.02 of failure probability to the attitude chain. *Options.* (a) Add an on-board check that the measured field magnitude stays within a band around the IGRF prediction and raise an event when it does not, so that the ground learns of the loss at the first pass; (b) add a second magnetometer on the body, accepting a noisier measurement near the spacecraft's residual dipole, which removes the single-point failure; (c) accept and carry the magnetometer to the critical-item list with a burn-in and screening control. Option (b) costs mass and power that Chapter 3's re-ranking problem asks the reader to estimate.

### 5.7.6 From worksheet to critical-item list

The 17 critical items group into five control families, which is how they would appear on EOSAT-1's critical-item list under ECSS-Q-ST-10-04C:

1. **Battery and its thermal control** (EPS-01 to EPS-04, TCS-01, TCS-02): cell screening and lot acceptance, protection circuit verification, thermal-vacuum demonstration of the heater override; owner the power engineer, closure at qualification.
2. **Single-string avionics** (EPS-05, AOCS-01, AOCS-04, PLD-01): extended powered burn-in (Chapter 7), parts grade per X5 (Chapter 9); acceptance of the residual risk by the project manager with the rationale recorded.
3. **One-shot mechanisms** (EPS-08, TTC-04, AOCS-02): deployment tests on the engineering model and the flight model; the number of trials needed to demonstrate a release reliability is the subject of Chapter 7.
4. **Power distribution propagation** (EPS-07): design change per D4-DR-04.
5. **Propulsion** (PROP-01, PROP-02, PLD-02 by association with the thermal chain): iodine-loss measurement and heater-off tests, design for minimum risk, and the hazard reports of Chapter 8. Since 4 December 2026 these rows describe the iodine thruster; the former module's rows (latch-valve leak, tank rupture) carried the same scores.

Each family also enters the risk register (Chapter 1) as a risk with likelihood and consequence, so that the project manager sees the same items the PA engineer controls.

## Summary

- An FMECA is a bottom-up, one-failure-at-a-time analysis. Its value depends on doing the functional FMEA in Phase B, while the architecture can change, and on keeping the detection and compensation columns separate and traceable.
- ECSS-Q-ST-30-02C scores severity from 1 (catastrophic: loss of system, propagation, or safety) to 4, with loss of mission as category 2. The criticality number is $SN \times PN$; an item is critical if a mode is catastrophic or has $CN \ge 6$. Process FMECA adds a detection number and its own criticality rules.
- The HSIA verifies that the software response to each hardware failure exists, fires on an observable the spacecraft actually has, and helps the function.
- EOSAT-1's 27-row worksheet gives 17 critical items and six single-point failures, in agreement with the Chapter 3 ranking. Twenty-five rows share one probability level, so severity and single-string functions drive the critical list.
- The traceability and HSIA checks produce three design-review findings: the disputed OBC switchover logic and cumulative reboot counter (D4-DR-02, first raised in Chapter 3), the unprotected non-switchable lines (D4-DR-04) and the unmonitored single-string magnetometer on an unmodelled boom (D4-DR-05).

## Problems

**5.1** Write FMECA rows (function, failure mode, cause, phase, local and end effect, severity category, detection with configuration reference, compensating provision) for EOSAT-1's burn-wire release of the S-band patches, treating the primary circuit, the redundant circuit and the mechanism as separate items. Which of your rows is a single-point failure?

**5.2** D1 Chapter 15 scores four example rows (OBC lock-up, battery cell short, reaction-wheel seizure, antenna deployment failure) on a simplified 1–5 severity scale. Re-score them on the ECSS scale of Table 5.1, assuming EOSAT-1's architecture, and state for each whether it is critical under clause 5.3a. Assume each mode has a 3-year probability between $10^{-3}$ and $10^{-1}$.

**5.3** Carry out an HSIA of the `obdh.reboot_count > 4` emergency rule: triggering symptoms, software action, effect on function, and the conditions under which the rule fires on a healthy spacecraft. How many reboots of any cause does it take, and how long does that take at one reboot every two weeks with no ground clear?

**5.4** Write a process FMECA for crimping a harness contact with at least five process failure modes, using ECSS-Q-ST-30-02C clause 8. For a step scored $SN = 2$, $PN = 3$, $DN = 2$, compute the criticality number and state whether the step is critical.

**5.5** Find a failure mode of EOSAT-1 that has no on-board detection in `fdir.yaml`, `s12_definitions.yaml` or `s19_rules.yaml`, other than the magnetometer, and propose the monitor (parameter, limits, persistence, action). Then write one FMECA row for each of the eight FDIR rules that the chapter's worksheet does not cite.

**5.6** A unit has a failure rate of 1500 FIT with 40 % of its failures in mode A. Compute the 3-year probability of mode A and its probability number. Repeat for a 6-month mission. For a critical-severity mode, is the item critical in each case?

**5.7** Score the following ten EOSAT-1 rows by RPN with the mapping of Section 5.6 and by the ECSS criticality number: EPS-02, EPS-04, EPS-07, TTC-01, TTC-04, AOCS-01, AOCS-02, AOCS-05, PLD-01, PROP-02. Rank both lists and find the two rows whose ranks differ most.

**5.8** Reconstruct the Hitomi attitude anomaly as described in the JAXA report as three FMECA rows with HSIA entries (triggering symptoms, software action, effect). Which ECSS-Q-ST-30-02C clause would have required each HSIA entry, and at which phase?

**5.9** With a shorted cell, EOSAT-1's 8S pack behaves as 7S. Assuming the same linear OCV per cell, compute the state of charge of a 7S pack at the 27.7 V EPS-safe threshold and at the 28.4 V load-shed threshold. What does this do to the FMECA end effect of EPS-01?

**5.10** Decide which EOSAT-1 rows go on the critical-item list, propose a control for each family of Section 5.7.6, and name the review at which each control must be closed.

### Answers

**5.1** Three items: primary burn-wire circuit (fails open: compensated by the redundant circuit; category 4), redundant circuit (category 4, loss of redundancy), mechanism (restraint not severed or hinge jam: HIGH rung refused, category 2). The mechanism row is the single-point failure: both circuits act on the same restraint and hinge. Detection: `0x0520 antenna_deployed` microswitch and the RSSI step, ground only.

**5.2** OBC lock-up: category 4 with OBC B and the watchdog in the architecture, not critical. Battery cell short: category 3 (degradation; see Problem 5.9), $CN = 2 \times 3 = 6$, critical. Wheel seizure: category 4 with 3-of-4, $CN = 3$, not critical. Antenna deployment failure: category 2 for the S-band patches, $CN = 9$, critical and an SPF.

**5.3** Fires on the fifth reboot of any cause since the last ground clear; software action: emergency latched, no unit switch; fires on a healthy spacecraft that has had five unrelated resets. At one reboot every two weeks: 10 weeks.

**5.4** $CN = 2 \times 3 \times 2 = 12$: critical ($CN \ge 12$).

**5.5** Example: CSS head open circuit or the gyro unit's output frozen at a constant value (only bias is monitored, 0x0270–0x0272). Proposed monitor for the gyro: delta check on the rate channels (service 12 check type 1) with zero change over 60 s while the wheels are commanded, action an event to ground.

**5.6** $P = 1 - e^{-0.4 \times 1500 \times 10^{-9} \times 26\,298} = 0.0157$, PN 3. Six months (4383 h): $P = 0.00263$, PN 3. Both critical ($CN = 3 \times 3 = 9$).

**5.7** RPN: EPS-07 75, EPS-02 36, TTC-04 36, AOCS-01 36, AOCS-02 27, EPS-04 15, PLD-01 12, TTC-01 3, AOCS-05 3, PROP-02 5. CN: EPS-04 12, EPS-07 12, EPS-02 9, TTC-04 9, AOCS-01 9, PLD-01 9, AOCS-02 6, PROP-02 4 (but critical as catastrophic), TTC-01 3, AOCS-05 3. Largest rank differences: AOCS-02 (higher by RPN) and PROP-02 (lower by RPN, critical by ECSS).

**5.8** Open answer. The HSIA requirements are in clause 7.2 (concurrent with the FMECA, Phase B early; verification in Phases C/D per clause 7.3).

**5.9** 7S OCV range 21.0–29.4 V. EPS safe (27.7 V) at 79.8 % SoC; load shed (28.4 V) at 88.1 % SoC. The protection ladder fires near full charge, so the end effect of a shorted cell includes repeated safe-mode entries until the ground re-baselines the thresholds (S3 owns this finding).

**5.10** The 17 critical items of Table 5.5 in the five families of Section 5.7.6. Battery controls close at qualification; single-string avionics at acceptance; one-shot mechanisms at acceptance (flight-model deployment test); propagation design change at CDR; propulsion controls at the acceptance review and in the safety data package before launch.

## References

1. ECSS, *Space product assurance — Failure modes, effects (and criticality) analysis (FMEA/FMECA)*, ECSS-Q-ST-30-02C, ECSS Secretariat, ESA-ESTEC, 6 March 2009. [ECSS-Q-ST-30-02C] https://ecss.nl/standard/ecss-q-st-30-02c-failure-modes-effects-and-criticality-analysis-fmeafmeca/
2. ECSS, *Space product assurance — Dependability*, ECSS-Q-ST-30C Rev.1, 15 February 2017. [ECSS-Q-ST-30C-R1] https://ecss.nl/standard/ecss-q-st-30c-rev-1-space-product-assurance-dependability-15-february-2017/
3. ECSS, *Space product assurance — Critical-item control*, ECSS-Q-ST-10-04C, 31 July 2008. [ECSS-Q-ST-10-04C] https://ecss.nl/standard/ecss-q-st-10-04c-critial-item-control
4. ECSS, *ECSS Standardization Level 2 — Q30 Dependability* (training slides), September 2023. [ECSS-L2-Q30-2023] https://ecss.nl/wp-content/uploads/2023/09/ECSS-Standardization-Level2-Q30-Dependability-(2023).pdf
5. JAXA, *Hitomi Experience Report: Investigation of Anomalies Affecting the X-ray Astronomy Satellite "Hitomi" (ASTRO-H)*, 24 May 2016. [JAXA-HITOMI-2016] https://global.jaxa.jp/projects/sat/astro_h/files/topics_20160524.pdf
6. Newland, F., *Concurrent Spacecraft Design* (D1), open textbook (CC BY 4.0), Chapter 15.
7. Bouwmeester, J., Langer, M. & Gill, E., "Survey on the implementation and reliability of CubeSat electrical bus interfaces", *CEAS Space Journal* 9, 2017. [BOUWMEESTER-2017] https://link.springer.com/article/10.1007/s12567-016-0138-0 (as cited in the GenCube parts survey, December 2026; authors and issue to be re-verified).
