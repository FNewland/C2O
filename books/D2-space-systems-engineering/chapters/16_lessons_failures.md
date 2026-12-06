# Chapter 16 — Lessons from Documented Failures

> **Recommended background.** The investigation reports on the Mars Climate Orbiter (NASA Mishap Investigation Board, Phase I, 1999; JPL Special Review Board, 1999), the Mars Program Independent Assessment Team summary (2000), the Genesis Mishap Investigation Board report (2006), the Columbia Accident Investigation Board report, Volume I (2003), and JAXA's Hitomi Experience Report (2016). All are open. This chapter draws on the processes of Chapters 2 to 14 and turns the lessons of those reports into checks on EOSAT-1.

*EOSAT-1, Monday 16 October 2028: mission close-out review.* The disposal burns are done, the transmitters are silent and the board's last agenda item is the lessons the project hands on. Most of what systems engineering asks of a project is a response to something that went wrong on an earlier one. Interface control documents with every parameter's unit written down, verification that does not accept "similar" without a list of differences, margins that are reported to people who can act on them, reviews that look at the hardware as well as the slides, change control for parameters uploaded in orbit: each has a public failure behind it. Reading the investigation reports is the most efficient way to understand why the processes of this book have the shape they do, and the reports are free. This chapter reads six of them as a systems engineer reads them: separating direct, contributing and organisational causes, mapping each cause onto the process that should have caught it, and then asking what check EOSAT-1's own project would need to catch the same thing. Two of those checks are run on EOSAT-1's configuration here, and both find something.

## Learning objectives

By the end of this chapter, you will be able to:

1. Read an investigation report for its systems engineering causes, separating direct, contributing and organisational causes.
2. Map each cause onto the systems engineering process (interfaces, verification, reviews, margins, configuration management, risk and culture, operations change) that should have caught it.
3. Turn a lesson into a check in a project's own plans and tools, and run it.

---

## 16.1 How to read an investigation report

An investigation report is written by a board appointed after the loss, with access to the data, the people and the documents, and with the task of finding causes and recommending changes. It is the best evidence available about why a mission failed, and it has a structure that a reader can use.

**Direct cause.** The physical or logical event that produced the failure: a parachute that did not open, a trajectory that was lower than planned, a wing leading edge breached by debris. Boards usually find one, sometimes two.

**Contributing causes.** The conditions that let the direct cause happen or let it go undetected: a test that was not run, a discrepancy that was noticed and not escalated, a review that did not reach the right level of detail. These are where most systems engineering lessons sit.

**Organisational causes.** The features of the organisation that made the contributing causes likely: schedule pressure, under-funding, weak independence of technical voices, a culture that treated past success as evidence of safety. Boards that look for them tend to find that the same organisational causes appear in failures with very different direct causes.

A systems engineer reading a report asks three questions of each cause. Which process in our project is meant to catch this? Would that process, as we actually run it, have caught it? And what evidence would show that it does? The rest of this chapter applies those questions to six cases. The causes are paraphrased from the reports at the level of detail the reports themselves give, and each section names its report; readers should go to the reports for the full findings, which are richer than any summary.

A caution on method. Reports are written with hindsight, by boards who know where to look. A discrepancy that is obvious in a report was one signal among many to the team at the time. Reading them is useful for designing processes that make the right signal stand out for the next team, which will be just as busy; it gives no licence to judge the teams who lived through the events.

---

## 16.2 Interfaces and units: Mars Climate Orbiter

### 16.2.1 What happened

Mars Climate Orbiter was lost on 23 September 1999 during its Mars orbit insertion. The NASA Mishap Investigation Board found that the spacecraft's trajectory approached Mars far lower than planned, at an estimated periapsis of about 57 km, and that it was destroyed or left on an escape path. The root cause it named was the failure to use metric units in a ground software file: the output of the software that modelled the small forces from the spacecraft's thruster firings for angular momentum management was produced in English units (pound-force seconds) when the software interface specification required metric units (newton seconds). The navigation team used those values in its trajectory models, so every momentum-management event was under-modelled, and the error accumulated over the cruise [MCO-MIB].

*[Source: MCO-MIB, Phase I Report, 10 November 1999]*

The size of the error follows from the conversion factor. One pound-force second is 4.448222 N·s. A value in pound-force seconds read as newton seconds understates the impulse by that factor: 77.5 % of the true impulse goes missing from the model.

*[Source: analysis/ch16_lessons.py (16B)]*

### 16.2.2 The causes

The board's findings fall into the three classes as follows.

- **Direct.** The ground software's output did not follow the interface specification's units.
- **Contributing.** The ground software was not verified end to end against the interface it fed; the discrepancies the navigation team saw in the trajectory during cruise were discussed informally and were not raised through the project's formal anomaly process; the consequences of the change in momentum-management frequency (the spacecraft's asymmetric solar array required more frequent firings) were not fully considered.
- **Organisational.** The board and the JPL Special Review Board both point to communication between project elements and to the verification and validation of ground software, which had been treated as less critical than flight software [MCO-MIB] [MCO-SRB].

### 16.2.3 The processes

Two processes of this book were meant to catch the direct cause: interface control (Chapter 5) and verification (Chapter 13). The interface specification existed and stated the unit; the failure was that nothing checked the producer's output against it. An ICD whose parameters are stated but whose compliance is never verified gives a team the feeling of control without the control. Chapter 5's rule that every ICD parameter is bounded, owned *and verified* is the MCO lesson in one line, and Chapter 13's rule that a VCD line names its evidence applies to interface lines as much as to performance lines. The contributing cause about informal handling of discrepancies maps onto risk management and reviews (Chapters 9 and 10): a discrepancy that stays in conversations never reaches a board.

---

## 16.3 Margins under fixed constraints: the Mars Program assessment

After the loss of Mars Climate Orbiter and of Mars Polar Lander in December 1999, NASA appointed the Mars Program Independent Assessment Team (MPIAT), chaired by Thomas Young, to look at the Mars programme as a whole. Its summary report does not describe a single failure; it describes the conditions under which several became likely.

The team found that the Mars '98 projects (the orbiter and the lander) had been held to fixed cost, schedule and launch dates, which left margins as the only variable a project could spend when problems arose. It estimated that the projects had been under-funded by at least 30 % against what they needed. Under those conditions, reserves and margins were consumed without the resulting risk being made visible to the people who could have changed the constraints [MPIAT].

*[Source: MPIAT summary report, 14 March 2000]*

The causes here are organisational, and the processes they map onto are margin management (Chapter 7), cost and schedule (Chapter 11) and risk (Chapter 10). The systems engineering lesson is specific: a margin is only a protection if its erosion is reported against a policy at every review, and if the review has the authority to change something other than the margin. Chapter 7's margin history plotted against the policy envelope, and Chapter 10's link between margins, cost reserve and schedule reserve, are designed to put that erosion in front of a board as a number. EOSAT-1's propulsion budget shows how quickly a thin margin becomes a decision: at design drag the 500-start disposal reserve is met with 75 starts to spare at the end-of-life review, and at 1.38 times design drag it is not met at all (Chapter 14, finding D2-DR-16). With the former monopropellant module the same story was told in ΔV, 7.7 m/s to spare and broken at 1.51 times design drag. The MPIAT pattern would be to let the drag make-up spend that margin month by month without anyone deciding to.

---

## 16.4 Verification and review: Genesis

### 16.4.1 What happened

The Genesis spacecraft collected samples of the solar wind for more than two years and returned them to Earth in a capsule that was to be slowed by a drogue and a main parafoil. On 8 September 2004 neither deployed and the capsule struck the ground in Utah at high speed. The Mishap Investigation Board found that the deceleration sensors (G-switches) that were to trigger the parachute sequence had been installed in an inverted orientation, as the design drawings showed them; inverted, they could not sense the deceleration of entry [GENESIS-MIB].

*[Source: GENESIS-MIB, Volume I, 2006]*

### 16.4.2 The causes

- **Direct.** The G-switches were inverted, following an error in the design.
- **Contributing.** A centrifuge test planned to verify the switches' orientation and function was replaced by a comparison of drawings with the design of a heritage system, which reproduced the error instead of finding it. The design reviews did not reach the level of technical detail at which the inversion could have been seen.
- **Organisational.** The board's report discusses the reliance on heritage and on review processes that checked documents against documents [GENESIS-MIB].

### 16.4.3 The processes

Genesis is the reference case for verification by similarity (Chapter 13). Similarity is a legitimate form of analysis in ECSS-E-ST-10-02C Rev.1, and it is legitimate only when the similarity argument lists the differences between the heritage item and the new one and shows each to be irrelevant [ECSS-E-ST-10-02]. A comparison of drawings cannot detect an error that both drawings share; only a check against the physical world (a test, or an inspection of the as-built orientation against the deceleration direction) can. The change from planned test to drawing comparison is also a configuration management event: the verification plan was changed, and that change, like any change to a controlled document, needed an impact analysis that asked what the new method could and could not detect (Chapter 6). The review finding maps onto Chapter 9: a review that checks the presence of evidence without examining it gives the same result whether the evidence is right or wrong.

---

## 16.5 Organisation and culture: Columbia

The Space Shuttle Columbia broke up during re-entry on 1 February 2003. The Columbia Accident Investigation Board found that a piece of insulating foam from the external tank had struck the leading edge of the left wing during launch, sixteen days earlier, and breached its thermal protection, which allowed hot gas into the wing structure during re-entry [CAIB].

*[Source: CAIB, Report, Volume I, August 2003]*

The CAIB report is unusual in the weight it gives to organisational causes, and they are its main lesson for systems engineers. Foam shedding had been seen on earlier flights; each time it had caused no catastrophe, and each time the experience was read as evidence that it was acceptable. The board described this drift, in which a deviation from the design's expectations becomes normal through repetition without disaster, as a central organisational cause. It also found that schedule pressure shaped decisions, that engineers' concerns during the flight did not reach decision makers with enough force, and that the safety and engineering organisations lacked the independence to challenge programme management [CAIB].

These causes map onto risk management and culture (Chapter 10) and onto reviews (Chapter 9). The process lesson is that a risk register and a review only work if each recurrence of an anomaly raises the attention paid to it. In process terms that means three things: anomalies are recorded each time they occur, with a count; a recurrence above a threshold triggers a review of the risk, whatever the outcome of the previous occurrences; and the people who raise a concern have a route to a decision maker that does not pass through the people whose schedule the concern threatens. Chapter 3's argument for product assurance independence, even in a small team, is the same argument at small scale.

---

## 16.6 Operations change control: Hitomi

JAXA's Hitomi X-ray astronomy satellite was launched on 17 February 2016 and lost on 26 March 2016, five weeks later. JAXA's report traces a chain: the attitude control system came to believe that the spacecraft was rotating when it was not and acted to correct the rotation it believed in; the resulting accumulated momentum led to a transition to safe hold, in which thrusters were fired using control parameters that had been changed some weeks earlier after a change to the spacecraft's configuration; the parameters were wrong, so the firing increased the spin, and the spacecraft rotated until parts of it broke away. The report finds that the parameter change had not been verified on a simulator before upload and that the change had been made without a planned process with clear ownership [HITOMI].

*[Source: HITOMI, 24 May 2016]*

The causes map onto operations change control (Chapter 14), configuration management (Chapter 6) and verification (Chapter 13). Chapter 14 has already drawn the lesson for EOSAT-1, with a nine-step in-flight parameter change procedure (Table 14.3) and finding D2-DR-18, which records that EOSAT-1's command database gives the parameter- and memory-writing telecommands no criticality class. Hitomi adds a point about the interaction of faults: the parameter error lay dormant until a different anomaly sent the spacecraft into the mode that used the parameters. A change verified only in the mode the operators intended to use is not verified for the modes it will meet. Step 4 of Table 14.3, which runs the new parameters on the simulator in every mode that uses them, including safe mode, answers that point.

---

## 16.7 A small mission that worked: MarCO

The cases above are failures, and a chapter made only of failures can give the impression that a small project with a light process is bound to fail. MarCO is a counter-example from the CubeSat world. Two 6U CubeSats of about 14 kg each, a JPL mission, launched with NASA's InSight lander in 2018, cruised for six and a half months and arrived at Mars on 26 November 2018, where they relayed InSight's entry, descent and landing telemetry in near real time (MarCO-A sent 93 % of it and MarCO-B 97 %). The team's flight review calls them the smallest spacecraft to have completed an interplanetary mission [MARCO-2019]. The lessons the paper draws are a systems engineer's list: carry excess capability that operations can use in flight; keep a small, multidisciplinary, co-located team under a light governance that understands the mission's risks; buy down risk with end-to-end testing on several high-fidelity testbeds, and keep the engineering model in use as a testbed through checkout, cruise and recovery; and know where each design choice came from as well as what it is. The paper also records the price of the small team: limited analysis and trending may have missed a coarse Sun sensor threshold problem that probably contributed to the eventual loss of contact.

*[Source: MARCO-2019, §§ on design, operations and lessons learned]*

The systems engineering point that MarCO illustrates is that tailoring (Chapter 15) and failure are different things. A small, fast project with a light process can succeed when it keeps the few practices that catch the errors its design is exposed to; the failures above share the feature that a practice the project believed it had (verified interfaces, a planned test, margin reporting, independent voices, controlled parameter changes) was not working at the moment it was needed.

---

## 16.8 From lessons to checks on EOSAT-1

### 16.8.1 Worked example 16A: cause, process, check

**Inputs.** The fourteen causes of §§16.2–16.6, classified as direct, contributing or organisational and mapped onto seven processes; EOSAT-1's configuration (`sim/configs/eosat1/`), command catalogue and the processes of Chapters 2 to 14.

**Method.** Tabulate the cause-to-process matrix (Figure 16.1), count causes per process, and for each process write a check that EOSAT-1's project can run, by script where the evidence lives in files. Run the two checks that can be run on the configuration as it stands.

![Figure 16.1](figures/out/fig_d2_16_1_causes.png)

**Figure 16.1** — Cause-to-process matrix for the documented failures of this chapter: each cause, paraphrased from its report, marked against the systems engineering processes that should have caught it, coloured by the class of cause.

*[Source: analysis/ch16_lessons.py (16A); figures/scripts/fig_d2_16_1_causes.py; causes paraphrased from MCO-MIB, MCO-SRB, MPIAT, GENESIS-MIB, CAIB and HITOMI]*

**Result: the matrix.** The fourteen causes comprise four direct, five contributing and five organisational causes. Mapped onto processes (a cause can map onto more than one), verification collects six, risk and culture five, reviews four, margins three, operations change three, interfaces two and configuration management two. Verification leads because it is the process that turns every other process's claim into evidence: an interface specification, a heritage design and a parameter set all failed in these cases at the point where nobody checked them against reality.

**Table 16.1** — From lesson to check: EOSAT-1 checks derived from the six cases, with the process, the rule and how it runs.

| Case | Process | Check on EOSAT-1 | Runs as |
|---|---|---|---|
| MCO | Interfaces | Every numeric configuration key carries a unit in its name, is dimensionless by name, or has a declared unit | Script on `sim/configs/eosat1/subsystems/*.yaml` (run below) |
| MCO | Verification | Every ICD parameter has a VCD line with evidence produced by the receiving side | `se_trace` rule (planned, Appendix B) |
| MCO | Risk and culture | Every trajectory or attitude residual outside its tolerance opens an anomaly report | Operations rule (O1 Ch 17) |
| MPIAT | Margins | Margin history against the policy envelope at every review; erosion beyond the envelope is a review action | `margintrack` view (Chapter 7, Appendix C) |
| MPIAT | Reviews | The review pack shows thruster-start, mass and power margin trends, not only current values | `review_pack` page (planned, Appendix D) |
| Genesis | Verification | A VCD line closed by similarity lists the differences and the method that checked each against the physical article | `se_trace` rule (planned) |
| Genesis | Config. mgmt | A change of verification method is a change request with impact analysis | Change control (Chapter 6) |
| Genesis | Reviews | Board members sample at least one evidence record per subsystem in depth | Review plan (Chapter 9) |
| Columbia | Risk and culture | An anomaly recurring three times triggers a risk review regardless of outcome | Anomaly database counter (O1 Ch 11) |
| Columbia | Risk and culture | Nonconformance dispositions signed by someone outside the design team | Project and SE plan (Chapter 15) |
| Hitomi | Ops change | Every telecommand that writes on-board parameters or memory carries a criticality class | Script on `commands/tc_catalog.yaml` (run below) |
| Hitomi | Verification | Every parameter upload is run on the simulator in every mode that uses it | Change procedure, Table 14.3 step 4 |

*[Source: this chapter; Chapters 5–15; analysis/ch16_lessons.py (16C)]*

### 16.8.2 Running the MCO check

**Method.** The script walks every subsystem configuration file and classifies each numeric leaf key. A key is *with unit* when its name ends in, or contains as a separate token, a recognised unit (for example `_s`, `_w`, `_kg`, `_mhz`, `_bar`, `_ppm`, `_kgm3`); *dimensionless* when its name marks it as a count, ratio, factor, flag, mode, gain or similar; an *identifier* when it is a parameter ID or a memory-map address; and *unknown* otherwise. The rule set is written in the script and can be read and argued with; it is a heuristic, and a human should review its results.

**Result.** Of 623 numeric leaf values in nine files, 157 are identifiers. Of the remaining 466, 307 (65.9 %) carry a unit in their name, 101 are dimensionless by name, and 58 (12.4 %) have no unit that can be read from the key name. (Before the iodine thruster replaced the monopropellant module in `prop.yaml` the counts were 614, 156, 458, 300 and 57.)

*[Source: analysis/ch16_lessons.py (16C); NUMBERS.md]*

**Check.** The classes sum to the total (307 + 101 + 58 + 157 = 623). A spot check of the unknown list shows what the heuristic catches and what it misreads: `battery.voltage_nom` (28.8, a voltage with no unit in its name) is a real case; the 17 thresholds of the fault-protection rules in `fdir.yaml` have no unit because their unit is that of the parameter each rule watches (`eps.bat_soc` in percent, `aocs.att_error` in degrees), which the telemetry database defines; the surface normals of the thermal network are unit vectors, dimensionless in fact but not by name.

**Reading the result.** Two-thirds of EOSAT-1's numeric configuration states its unit in the key name, a convention the configuration's authors plainly follow. The remainder are mostly cases where the unit is defined elsewhere (the fault-protection thresholds) or is obvious to the author (`voltage_nom`). MCO's software interface specification also stated its units; the failure was that the producer did not follow it and nothing checked. A unit that lives in another file is checkable only if a tool joins the two files. D2 records this as finding **D2-DR-19** (Appendix G), low severity: 57 numeric keys in the EOSAT-1 subsystem configuration carry no machine-readable unit. Options: (a) extend the naming convention to every key (rename `voltage_nom` to `voltage_nom_v`), which touches the simulator code; (b) add a schema file that declares the unit of every key and have the consistency gates check it, leaving the files unchanged; (c) for the fault-protection thresholds, have the gate resolve each threshold's unit through its parameter in `telemetry/parameters.yaml`. D2 recommends (b) with (c); the configuration owner decides.

### 16.8.3 Running the Hitomi check

**Method.** The script reads the command catalogue and selects the telecommands that write on-board memory or parameters (service 6 loads, service 20 parameter sets, on-board control procedure loads and the attitude torque-gain loads), then lists those with no criticality class.

**Result.** The catalogue holds 220 telecommands: 5 critical, 15 caution, 1 normal and 199 with no class. Seven commands write memory or parameters; one (`OBCP_LOAD`) is classed caution, and six (`MEM_LOAD`, `SET_PARAM` and the four `AOCS_SET_TORQUE_GAIN_*` commands) have no class.

*[Source: analysis/ch16_lessons.py (16C); sim/configs/eosat1/commands/tc_catalog.yaml]*

**Check.** The class counts sum to 220. The six unclassed writers are the subject of finding D2-DR-18 (Chapter 14), which this check would have raised automatically had it been part of the configuration's consistency gates.

### 16.8.4 Lessons as rules

The form of the two runs above matters as much as what they found. A lesson written as a sentence in a lessons-learned database ("ensure units are consistent across interfaces") is read once, agreed with, and forgotten. A lesson written as a check that runs on every change to the configuration, and fails the change when the lesson is broken, keeps working after the people who learned it have left; Chapter 15 showed that on a university team nobody present at PDR is still there at launch. The planned tools of the series, `se_trace` and `review_pack` (Appendices B and D), are where such rules belong; until they exist, a short script in the project's own repository, run by its CI, does the same job.

Not every lesson can become a script. The Columbia lessons about independence and about treating recurrence as a signal are about how people decide, and the checks in Table 16.1 can only make the signal visible: a counter, a signature, a route to a decision maker. Whether the signal is acted on is decided by the people at the review. The reports are clear that this is where most of the losses were decided.

### 16.8.5 EOSAT-1's own findings, read as a board would read them

The patterns of the six cases are not confined to large missions or to the past. The findings this book has raised on EOSAT-1 can be read with the same three classes, and doing so shows which of the six patterns each one resembles. Table 16.2 does this for the findings of Chapters 13 to 16 and for three series findings that D2 cites.

**Table 16.2** — EOSAT-1 findings read against the six cases: the class each would carry in an investigation if it were left unresolved and caused a loss, and the case whose pattern it follows.

| Finding | What it is | Class if unresolved | Pattern |
|---|---|---|---|
| D2-DR-15 | The power CI gate checks the `nominal` profile while SR-PWR-001 names `nominal_imaging` | Contributing | MCO: a check that exists but does not test the interface or requirement as written |
| D2-DR-16 | The 500-start disposal reserve is met only below 1.38 × design drag | Organisational, if the erosion goes unreported | MPIAT: margin consumed month by month without a decision |
| D2-DR-17 | The ISED notice falls 149 days before the scheduled ELR | Contributing | Columbia, in a mild form: a schedule that puts a commitment ahead of the review meant to decide it |
| D2-DR-18 | Parameter- and memory-writing telecommands carry no criticality class | Contributing | Hitomi: parameter changes without the controls given to other hazardous commands |
| D2-DR-19 | 58 numeric configuration keys carry no machine-readable unit | Contributing | MCO: units stated in one place and not checked in another |
| D2-DR-20 | Two propulsion child requirements still describe the replaced module | Contributing | Genesis: a requirement carried over from an earlier design and not checked against the article |
| SR-CDS-001 (V2, V1) | Separation timer 1800 s against the CDS 45-minute rule | Contributing | MCO and Genesis: a child requirement verified against itself while its parent is not |
| SR-DRAG-001 (S5) | Drag area 0.07 m² below the 0.0827 m² ram face | Contributing | Genesis: an input copied from an earlier assumption and not checked against the article |
| Watchdog and clock (S6, S7) | Configuration and manual disagree | Contributing | Hitomi: ground documentation and flight configuration diverge |

*[Source: Chapters 2, 13–16; EOSAT1_SERIES_BASELINE.md]*

Two observations follow from the table. None of the findings is a direct cause of anything; each is a condition that would let a direct cause happen or go undetected, which is exactly the class of cause that the reports show systems engineering is placed to catch. And every finding was found by the same act: comparing two records that were supposed to agree (a gate and its requirement, a reserve and its drag case, a schedule and a licence condition, a command class and a risk, a key and its unit, a child and its parent, an input and the article, a manual and a configuration). The checks of Table 16.1 make that comparison routine, so that the next mismatch is found when it is introduced instead of when someone happens to look.

---

## Summary

- Investigation reports separate direct, contributing and organisational causes. The systems engineering lessons sit mostly in the contributing and organisational causes, and the same organisational causes recur across failures with different direct causes.
- Mars Climate Orbiter was lost because ground software produced impulse in pound-force seconds where the interface specified newton seconds (factor 4.448222, 77.5 % of the impulse missing) and nothing verified the producer's output against the interface.
- The Mars Program assessment found fixed constraints and under-funding of at least 30 % that left margins as the only variable; Genesis found inverted G-switches that a drawing comparison, substituted for a planned test, could not detect; Columbia found a recurring anomaly treated as normal; Hitomi found an unverified parameter change that a different anomaly brought into play.
- Of fourteen causes mapped onto seven processes, verification collects six, risk and culture five, reviews four.
- Run on EOSAT-1, the MCO-derived check finds 58 of 466 non-identifier numeric configuration keys (12.4 %) with no machine-readable unit (D2-DR-19); the Hitomi-derived check finds six parameter- and memory-writing telecommands with no criticality class (D2-DR-18).
- Both checks run on every configuration change, so they keep working after the team that wrote them has left; a lesson kept only as a sentence in a database does not.

---

## Problems

**16.1** Choose a short public investigation report of a small-satellite or ground-system failure. Classify each stated cause as direct, contributing or organisational, and justify each classification in one sentence. *(Answer: open.)*

**16.2** Map the causes of your report from Problem 16.1 onto the seven processes of Figure 16.1. Which process collects the most causes, and is it the same as in Figure 16.1? *(Answer: open.)*

**16.3** Design a check that would have caught the Genesis inversion on EOSAT-1's own hardware, for the sun sensors or the magnetometer: what is compared with what, at which verification stage, and what record it produces. *(Answer: open; it must compare the as-built sensor orientation on the PFM with the expected direction of the stimulus, by test or inspection, and record the serial number and the result.)*

**16.4** Compare the MCO Mishap Investigation Board report with the JPL Special Review Board report. Name one finding that both make and one emphasis that differs, and say which systems engineering process each maps onto. *(Answer: open.)*

**16.5** Read the MarCO flight review (MARCO-2019) and write two lessons from it for your own team as checks in the form of Table 16.1. *(Answer: open; for example, "the engineering model is kept running as a testbed after delivery, and every in-flight command sequence is run on it first", and "each telemetry channel used by fault protection has an owner who trends it weekly", the second from the Sun sensor threshold the paper reports.)*

**16.6** A lessons-learned database entry reads: "Ensure all thruster data are in SI units." Rewrite it as a check that runs on a configuration repository, with its pass rule and its owner, and estimate how many EOSAT-1 configuration keys your check would flag, using §16.8.2. *(Answer: a check of the form of §16.8.2; on EOSAT-1 it flags 58 keys before any schema is added.)*

**16.7** A value of 12.5 lbf·s is entered into a model as 12.5 N·s. What impulse should have been entered, and by what percentage is the modelled impulse low? If the correct value had been entered in N·s and the model had multiplied it by 4.448222 by mistake, by what factor would the impulse be high? *(Answer: 55.6 N·s; 77.5 % low; 4.45 times high.)*

**16.8** Using STECKLEIN-2004's ranges, estimate the cost of fixing the MCO units error if it had been found (a) in the interface specification review, cost 1 unit, (b) during integration and test, (c) in operations. *(Answer: (a) 1; (b) 21–78; (c) 29 to more than 1500.)*

---

## References

- [CAIB] Columbia Accident Investigation Board, *Report, Volume I*, August 2003.
- [ECSS-E-ST-10-02] ECSS, *Space engineering — Verification*, ECSS-E-ST-10-02C Rev.1, 1 February 2018.
- [GENESIS-MIB] Ryschkewitsch, M. (chair), *Genesis Mishap Investigation Board Report*, Volume I, NASA, 2006.
- [HITOMI] JAXA, *Hitomi Experience Report: Investigation of Anomalies Affecting the X-ray Astronomy Satellite "Hitomi" (ASTRO-H)*, 24 May 2016.
- [MARCO-2019] Klesh, A. T., Baker, J. & Krajewski, J., "MarCO: Flight Review and Lessons Learned", 33rd Annual AIAA/USU Conference on Small Satellites, Logan UT, 2019.
- [MCO-MIB] Stephenson, A. G. (chair) et al., *Mars Climate Orbiter Mishap Investigation Board Phase I Report*, NASA, 10 November 1999.
- [MCO-SRB] Brace, R., Casani, J., Farquhar, R. et al., *Report on the Loss of the Mars Climate Orbiter Mission: JPL Special Review Board*, JPL, 11 November 1999.
- [MPIAT] Young, T. (chair), *Mars Program Independent Assessment Team Summary Report*, NASA, 14 March 2000.
- [STECKLEIN-2004] Stecklein, J. M., Dabney, J., Dick, B., Haskins, B., Lovell, R. & Moroney, G., "Error Cost Escalation Through the Project Life Cycle", 14th Annual INCOSE International Symposium, Toulouse, 2004.
