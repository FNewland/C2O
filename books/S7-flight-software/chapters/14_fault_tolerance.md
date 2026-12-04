# Chapter 14 — Fault-Tolerant and Safe Software

The FDIR of Chapter 9 protects the spacecraft from failures of its hardware. This chapter is about the software itself as the source of failure. Flight software fails in ways hardware does not: it does not wear out, every copy carries the same defect, and a defect can sit unexercised through every test and fire on the first day the spacecraft meets a value nobody tried. The response has three layers. Defensive design and coding rules keep defects out and stop the ones that remain from spreading. Memory protection and bounded resources keep one defect from corrupting the rest of the system. Software fault-tolerance techniques, used sparingly, give a second chance when the first computation is wrong. The chapter works through each layer, then reads four well-documented flight failures and three defects of the EOSAT-1 simulator for the design rules they teach. Its worked examples review real code: the housekeeping packer, the time-synchronisation logic and the service-6 dispatcher of the simulator, which stands in for EOSAT-1's flight software throughout this volume.

## Learning outcomes

By the end of this chapter you will be able to:

1. Apply defensive design: input validation, bounded resources, and an explicit assertion and error-handling policy that never turns a failure into a report of success.
2. Choose a coding standard, explain the reason behind each of its rules, and review code against it with measurable criteria.
3. Apply software fault-tolerance techniques (checkpoints, recovery blocks, N-version programming) and judge their cost and their limits.
4. Analyse flight-software failures and derive design rules from them, including rules for plausibility and persistence checks.

---

## 14.1 Faults, errors and failures in software

Dependability work uses three words with distinct meanings, and the distinction matters for software more than for hardware. A **fault** is the cause: a defect in the code, the data or the specification. An **error** is the part of the system state that is wrong because a fault was activated. A **failure** is the event in which the service delivered at an interface deviates from what was specified [SFT]. A fault can be dormant for years. It becomes an error only when an input or a state reaches it, and the error becomes a failure only if it propagates to an interface before something detects and contains it. The failure of one component is a fault for the component that uses its output, so the chain repeats at each level of the system. Figure 14.1 draws the chain.

![Figure 14.1](figures/out/fig_s7_14_1_chain.png)

**Figure 14.1** — The fault–error–failure chain with the EOSAT-1 example of WE14.1. Each column has a barrier that would break the chain at that point: a coding rule and its test for the fault, rejection of non-finite input for the error, a plausibility check before packing for the unit's output, and an independent cross-check at the next level.

Software faults are design faults. Every copy of the code carries them, so the redundant OBC-B of EOSAT-1, running the same image, offers no protection against them: a software fault that resets OBC-A will reset OBC-B with the same input. That is the main difference from hardware redundancy, and the reason software fault tolerance either relies on diversity (section 14.5) or on detecting the error and moving to a simpler, separately verified mode, such as EOSAT-1's boot loader and safe mode.

ECSS-Q-HB-80-03A treats software dependability and safety as analyses carried out over the life cycle: software criticality from the system's failure consequences (Chapter 2), software FMECA to find failure modes (Chapter 9), and design measures to remove or contain them [ECSS-Q-HB-80-03]. This chapter is about the design measures.

---

## 14.2 Defensive design

### 14.2.1 Validate at every boundary

Every input to flight software crosses a boundary: a telecommand from the ground, a CAN message from a subsystem, a value from a sensor driver, a table loaded by service 6, a parameter set by service 20. Defensive design checks each input at the boundary where it enters, against the specification of that interface, before anything acts on it. For telecommands the acceptance checks of Chapter 6 are the boundary check: packet length, CRC, APID, service and subtype, the application data length and the range of each argument, and the state in which the command is allowed. The same discipline applies inside the spacecraft. A sensor value is checked for range and for being a number at all; a table is checked for its CRC and its structure before it replaces the active one; an index taken from a message is checked against the bounds of the array it indexes.

The check must define what happens when it fails. A rejected telecommand produces a failure report with a code that names the reason (TM[1,2] at acceptance, TM[1,4] or TM[1,8] at execution, Chapter 6). A rejected sensor value is marked invalid and its consumers are told, so that the estimator does not use it and the S12 monitor that depends on it is suspended by its validity condition (Chapter 8). A rejected table load leaves the old table active and raises an event.

### 14.2.2 Bound every resource

Flight software that runs for years cannot be allowed to exhaust anything. Every queue has a fixed length and a defined behaviour when full (reject the newest, drop the oldest, or raise an event); every loop has a bound that a reviewer can see; memory is allocated during initialisation and never again; every wait has a timeout. The EOSAT-1 configuration shows the pattern in its service capacities: 256 commands in the S11 schedule, 64 S12 definitions, 16 OBCPs of 32 steps, 32 S19 rules, 18 000 packets in the HK store (`mcs/pus_services.yaml`). A capacity is part of the interface: the ground needs to know it, and the software needs a tested path for "full".

### 14.2.3 An error-handling policy that cannot report success for a failure

The most damaging error handler is the one that catches everything and carries on. It turns a failure that would have been visible into silence, and in a commanding system silence is read as success. Every flight project should therefore write down its error-handling policy, and the policy should make three things true:

1. **Every failure path reports.** A handler that cannot complete its function returns a failure with a code and a reason, and the reporting path (S1 for commands, S5 events for autonomous functions) carries both to the ground.
2. **No catch-all converts an exception into success.** Where a language or framework needs a last-resort handler, it records the failure, reports it with a generic failure code and, if the state may be inconsistent, moves the function to a safe state.
3. **Assertions have a defined flight behaviour.** In development an assertion failure stops the program so the defect is found. In flight it raises an event with the location and takes the function's defined recovery (reject the command, restart the task, or escalate to FDIR), and it never simply returns.

The simulator's history shows why the second rule needs saying. Defect #87 found that the dispatcher composed a precise reason for a refused command and then discarded it before the failure report was built; an audit found 86 of 92 dispatcher call sites discarding a handler's failure result, so a refusal produced "a truthful-looking S1.7 success" (`sim/DEFECTS.md`). Defect #70 found that the report of all S19 rules returned nothing because a packing error was swallowed by a blanket exception handler in the dispatcher. Both were fixed. WE14.3 reviews what remains.

---

## 14.3 Coding standards

A coding standard restricts a language to a subset whose behaviour is easier to predict, test and analyse. ECSS-Q-ST-80C Rev.2 requires the software product-assurance plan to define the coding standards that apply and requires their application to be verified [ECSS-Q-80]; it does not prescribe a particular standard. Two families dominate in space projects. MISRA C is a widely used, commercially published set of rules (not open, and not drawn on here). The "Power of Ten" rules of Holzmann, written at JPL's Laboratory for Reliable Software, are ten rules for safety-critical C chosen so that compliance can be checked by tools [P10]. Their brevity makes them a good basis for a small team. In paraphrase:

1. Use simple control flow: no `goto`, no `setjmp`/`longjmp`, no recursion, direct or indirect.
2. Give every loop a fixed upper bound that a checking tool can prove.
3. Do not allocate memory dynamically after initialisation.
4. Keep each function short enough to print on one page, about 60 lines.
5. Use at least two assertions per function on average, checking conditions that should never occur, each with an explicit recovery action.
6. Declare data at the smallest possible scope.
7. Check the return value of every non-void function and validate every parameter inside each function.
8. Limit the preprocessor to header inclusion and simple macros.
9. Restrict pointers to one level of dereferencing and avoid function pointers.
10. Compile with every warning enabled, at the most pedantic setting, from the first day, and run static analysers with zero warnings as the goal.

*[Source: P10, paraphrased.]*

Each rule has a reason a reviewer can state. Rules 1 and 2 make the call graph acyclic and every loop bounded, so stack depth and worst-case execution time (Chapter 3) can be computed. Rule 3 removes heap fragmentation and allocation failure as run-time hazards. Rule 4 keeps a unit small enough to understand and test completely, which is what the coverage targets of Chapter 15 assume. Rule 5 makes the code check its own assumptions, so a fault becomes a detected error close to its cause. Rule 7 is the defensive-design rule of section 14.2.1 at the scale of a function. Rules 8 and 9 keep the code analysable by tools. Rule 10 makes the compiler and analysers part of the review.

The rules are written for C, and most EOSAT-1 flight code would be C on RTEMS (extension E-2) or C++ in F Prime (Chapter 4). The simulator's Python is not flight code, and some rules do not transfer (Python has no pointers and allocates constantly). The intent of every rule does transfer, which is why WE14.3 reviews the simulator's dispatcher against them: the defects it finds are defects of design that would be the same in any language.

---

## 14.4 Memory protection, stacks and heaps

A defect in one task that writes outside its own memory can corrupt any other task, and the symptom appears far from the cause. Three measures contain it.

**Partitioning.** Where the processor has a memory-management or memory-protection unit and the operating system uses it, each task or partition sees only its own memory and the services it is allowed to call. Time and space partitioning of this kind is standard in avionics and is becoming common in space with hypervisors on multi-core processors. Without hardware protection, the software can still separate critical from non-critical data in different regions and protect the critical regions with checksums verified before use.

**Stacks.** Each task's stack is sized from analysis. With no recursion and no function pointers (Power of Ten rules 1 and 9) a static analyser can compute the deepest call chain and its stack use; the result plus a margin (the margin policy of extension E-9) sets the allocation. At run time, the stack is filled with a known pattern at start-up and the high-water mark is read periodically, so the margin is measured in flight. RTEMS provides a stack checker of this kind [RTEMS-DOC]. A guard region below each stack, or a check of the stack pointer in the scheduler, turns an overflow into a detected error instead of silent corruption of the neighbouring memory.

**Heaps.** Dynamic allocation after initialisation is the usual source of fragmentation and of allocation failures that appear only after weeks of running, which no ground test lasts long enough to see. Flight software allocates its buffers, queues and tables at initialisation from fixed pools, and a pool that runs out is a bounded-resource event with a defined response (section 14.2.2).

Memory upsets are handled underneath all of this: the EDAC and scrubbing of Chapter 10 correct single-bit upsets in RAM before the software reads them, and the image CRC of Chapter 11 protects the code in non-volatile memory.

---

## 14.5 Software fault tolerance

Torres-Pomales divides software fault-tolerance techniques into single-version techniques, which add detection and recovery to one implementation, and multi-version techniques, which use several implementations of the same function [SFT].

### 14.5.1 Single-version techniques

**Error detection.** Acceptance checks on outputs (range, rate of change, consistency with other data), timing checks (a watchdog, a deadline monitor), and structural checks on data (a CRC on a table, a checksum over a state vector) turn errors into detected events. They are the base of everything else; a recovery technique cannot act on an error nobody detected.

**Checkpoint and restart.** The software saves a consistent copy of its state at known points. When an error is detected it restores the last checkpoint and repeats the computation, or restarts the task from it. For transient faults (an upset, a race that depends on timing) the repetition usually succeeds. For a design fault triggered by the input it will fail again, so a retry counter must bound the attempts and escalate.

**Process pairs and restart from a simpler mode.** A failed task is restarted, or the whole application gives way to a simpler, separately verified program. EOSAT-1's boot loader is this technique at system level: after three consecutive watchdog resets the OBC stays in the boot loader, which accepts only a restricted command set and emits only the beacon (`manual/04_obdh.md` §3.2 and §3.4). The boot loader is small and changes rarely, so it can be verified to category B with high confidence, and it does not share the defects of the application it replaces.

### 14.5.2 Multi-version techniques

**Recovery blocks.** A primary algorithm runs after a checkpoint; an acceptance test judges its result; if the test fails, the state is rolled back and an alternate algorithm runs; if every alternate fails, the block signals failure (Figure 14.2). The alternates can be simpler and less accurate than the primary: a full attitude estimator as primary, a Sun-and-magnetometer estimator as alternate. The scheme stands or falls with the acceptance test, which must be simple enough to be trusted and strong enough to catch the primary's failures.

![Figure 14.2](figures/out/fig_s7_14_2_rb.png)

**Figure 14.2** — Structure of a recovery block: establish a checkpoint, run the primary, apply the acceptance test; on failure roll back and try the next alternate; when none remains, signal failure to FDIR. Redrawn from the description in Torres-Pomales [SFT].

**N-version programming.** Several teams implement the same specification independently, the versions run on the same inputs, and a voter takes the majority output. The technique rests on the versions failing independently. Torres-Pomales reviews the experimental evidence that independently written versions fail together more often than independence would predict, because programmers make similar mistakes on the hard parts of a problem and because all versions share the specification, whose own faults no amount of diversity removes [SFT]. Problem 14.3 shows how quickly a modest correlation destroys the benefit. N-version programming also multiplies development and verification cost by about N. For a CubeSat it is rarely justified; where diversity is wanted, a simpler alternate in a recovery block, or a separate safe-mode controller, gives most of the benefit at a fraction of the cost.

### 14.5.3 Choosing for EOSAT-1

EOSAT-1's flight software uses detection everywhere, checkpoint and retry for transient faults in the AOCS and the stores, the boot loader as the separately verified fallback for the whole application, and safe mode (Chapter 9) as the fallback for the spacecraft. It uses no N-version software. The one place where a recovery block earns its cost is attitude determination in safe mode, where a simple Sun-pointing estimator can back up the full estimator, with an acceptance test on the consistency of Sun vector, magnetic field and rates.

---

## 14.6 Case studies

### 14.6.1 Ariane 501: reused software outside its domain

On 4 June 1996 the first Ariane 5 lost guidance and attitude information 37 s after the start of the main-engine ignition sequence, about 30 s after lift-off; both inertial reference systems failed at the same moment, the nozzles of the boosters and then of the main engine swung to their end stops, and the launcher broke up at about 3 700 m [ARIANE501]. The inquiry board attributed the loss to specification and design errors in the software of the inertial reference system. A function of that software, the alignment function, served a purpose only before lift-off but remained running after it; it was not included in the simulations, and the equipment and system tests were not representative enough of the launcher to reveal the problem. The board recommended re-examining all embedded software and making qualification testing more representative [ARIANE501].

*[Source: ARIANE501, the press release of the inquiry board's report. The full report is available only as a scanned image and nothing is quoted from it here.]*

Three design rules follow. A function that is not needed in a mode should not run in that mode, because its failure can only harm. Reused software must be revalidated against the environment of the new system as well as the old one; ECSS-Q-HB-80-01A gives a structured method for this (Chapter 2) [ECSS-Q-HB-80-01]. And redundancy that runs the same software on the same inputs fails together, as both inertial reference systems did.

### 14.6.2 Mars Pathfinder: priority inversion and a patch

After landing in July 1997, Mars Pathfinder suffered repeated system resets. The cause, found by reproducing the problem on a ground replica, was priority inversion on a mutex shared by a high-priority bus-management task and a low-priority meteorological task, with medium-priority tasks running in between; the watchdog on the bus-management cycle detected the missed deadline and reset the computer. Priority inheritance was available in the operating system but disabled for that mutex. JPL enabled it by uploading a patch to the spacecraft, and the resets stopped [PATHFINDER]. Chapter 3 analysed the mechanism. For this chapter the lessons are that the watchdog did its job, turning a hang into a reset and an observable symptom, that the team could reproduce the problem because the ground replica and its tracing were close to flight, and that the fix could be uploaded because the software had been designed to be patched in flight (Chapter 11).

### 14.6.3 Schiaparelli: a brief saturation, no plausibility check

On 19 October 2016 the ExoMars Schiaparelli lander rotated at unexpectedly high rates shortly after parachute deployment, about three minutes after atmospheric entry. The rates briefly saturated the inertial measurement unit. The saturated readings produced a large error in the estimated attitude, and combined with the radar measurements that followed, the navigation computed that the lander was below ground level. It released the parachute and back-shell early, fired its thrusters for 3 s instead of about 30 s, and activated its on-ground systems; it fell from about 3.7 km and struck the surface at an estimated 540 km/h [SCHIAPARELLI].

The software accepted a saturated sensor value as a measurement and acted on an estimate that was physically impossible (an altitude below the surface while descending under a parachute). Two checks would have broken the chain. A **persistence** check treats a sensor reading at its saturation limit as invalid for the duration of the saturation plus a recovery time, and propagates the estimate without it. A **plausibility** check compares a derived quantity with what physics allows (altitude cannot be negative; it cannot jump by kilometres in a fraction of a second) and refuses an irreversible action, such as releasing a parachute, on an implausible estimate. WE14.2 designs such a check for EOSAT-1's time.

### 14.6.4 Mars Climate Orbiter: units at an interface

Mars Climate Orbiter was lost on arrival at Mars in September 1999. The investigation board found that a ground software file used in trajectory modelling, the "Small Forces" output, gave thruster impulse in English units (pound-force seconds) where the interface specification required metric units (newton seconds); the trajectory models therefore underestimated the effect of small thruster firings by a factor of about 4.45, and the spacecraft arrived far lower than planned [MCO]. The fault was in ground software, but the lesson is the same for flight software: every value that crosses an interface needs its unit and scaling stated in one machine-readable place and checked, which is the case for generating flight tables and ground databases from one source (Chapter 6).

Figure 14.3 places the four cases on the life cycle. In each the fault entered early (in a reuse decision, a design choice or a code file) and passed through integration and test, where a representative test or an interface check could have caught it, before causing the failure in operation.

![Figure 14.3](figures/out/fig_s7_14_3_cases.png)

**Figure 14.3** — Where each case study's fault entered the life cycle (×), the check that could have caught it (○) and the failure (★). In all four the missed opportunity was in integration and test.

---

## 14.7 EOSAT-1 defects as lessons

The simulator's defect register (`sim/DEFECTS.md`) records more than a hundred defects found and fixed while building it. Three are read here because the same defects occur in flight software and each yields a rule.

**Defect #71: one memory map in three places.** Service 6 was a façade: only the 12-octet AOCS gain block could actually be written and read back; the memory map was hard-coded in three places that disagreed (two in the dispatcher, one in the browser), unmapped addresses such as `0xDEADBEEF` were accepted, and the catalogue and the dispatcher disagreed on the wire format, so that a MEM_LOAD built as the catalogue specifies, to `0x00100000`, was decoded as `0x00001000`. The fix made `memory/memory_map.yaml` the single declaration of the address space. *Rule: every fact about an interface is declared once and every user reads it from there* (Chapter 10, Chapter 6).

**Defect #70: two identifier namespaces in one field.** Event identifiers and monitored-parameter identifiers both lived in `0x0000`–`0x0FFF`, and the S19 trigger matched both, so 17 of 26 shipped rules fired on an event and on an unrelated parameter violation; one rule meant for bus undervoltage fired on a battery-temperature violation and on the state-of-charge event. The report of all rules returned nothing because a one-octet field could not hold a two-octet trigger and the packing error was swallowed. *Rule: an identifier carries its namespace, and a test checks that no value resolves to two meanings* (Chapter 8).

**Defect #87: a failure reason computed and discarded.** The dispatcher composed a clear reason for a refusal and then built the failure report from the request identifier and code alone; 86 of 92 call sites discarded a handler's failure result. *Rule: the failure path is designed and tested as carefully as the success path, and a test fails if a router bypasses it.*

All three passed the simulator's tests for months before being found by people using the system as operators would. That is a reminder for Chapter 15: tests written by the developers against their own understanding confirm that understanding, and operational scenarios run by someone else find what it missed.

---

## 14.8 Worked examples

### 14.8.1 WE14.1: saturation and non-finite values in housekeeping packing

**Inputs.**
- Housekeeping structures: `telemetry/hk_structures.yaml`, 11 structures with 335 parameter fields, all packed as integers: 116 `H` (unsigned 16-bit), 75 `h` (signed 16-bit), 112 `B` (unsigned 8-bit), 20 `I` and 12 `i` (32-bit).
- Field 0x0217 `aocs.att_error` in SID 2: format `H`, scale 100, unit degree.
- The packer: `smo_common.telemetry.tm_builder.TMBuilder.build_hk_packet`, whose comment records that the field was once packed at scale 1 000 (range 0–65.535°) and that an out-of-range value "used to go down as 0, so a 121 deg attitude error read 0.0 deg"; the code now saturates at the field's range.

**Method.** Range analysis: a field of format with integer range $[n_{lo}, n_{hi}]$ and scale $s$ carries engineering values $[n_{lo}/s,\ n_{hi}/s]$ with resolution $1/s$. Then test vectors through the simulator's own packer (`analysis/ch14_saturation.py`), decoding the packed field.

**Results.** At scale 100 the attitude-error field carries 0 to 655.35° with a resolution of 0.01°, enough for the 0–180° physical range; at the historical scale 1 000 it carried only 0 to 65.535°, which is how a 121° error was lost. Table 14.1 lists the cases.

**Table 14.1** — Attitude-error field through the packer (`analysis/ch14_saturation.json`).

| Input (deg) | Packed raw | Decoded (deg) | Behaviour |
|---|---|---|---|
| 121.0 | 12 100 | 121.00 | correct |
| 180.0 | 18 000 | 180.00 | correct |
| 655.35 | 65 535 | 655.35 | at the top of the range |
| 700.0 | 65 535 | 655.35 | saturated high, visibly at the limit |
| 1 × 10⁹ | 65 535 | 655.35 | saturated high |
| −1.0 | 0 | 0.00 | saturated low (an error cannot be negative: acceptable) |
| NaN | 0 | 0.00 | **reads as perfect pointing** |
| +∞ | 0 | 0.00 | **reads as perfect pointing** |
| −∞ | 0 | 0.00 | reads as zero |

*[Source: analysis/ch14_saturation.py, run 2026-12-01, calling the simulator's TMBuilder.]*

The saturation repair works for finite values: anything above the range reaches the ground as 655.35°, a value no operator mistakes for normal. Non-finite values take a different path. Converting NaN or infinity to an integer raises an exception in Python, and the packer's exception handler packs zero, so an estimator that has diverged to NaN or infinity reports an attitude error of exactly 0.00°, the best value the field can show. A flight packer written in C would behave differently but no better: converting NaN to an integer is undefined behaviour in C and produces whatever the processor's conversion instruction produces.

**Sanity check.** The decoded values equal raw/100 in every row, and the saturation values equal the format limits (0 and 65 535), confirming the range analysis. The NaN behaviour was reproduced by calling the packer directly.

**Design-review finding S7-DR-28.** *Non-finite values are packed as zero in every integer HK field.* A diverged estimator, a division by zero in a derived parameter or an uninitialised floating-point value would reach the ground as a normal-looking zero: for `aocs.att_error`, perfect pointing. Options: (a) pack non-finite values as the field's maximum (saturate "high"), so they read as out of range, which is a one-line change; (b) reserve the top code of each field (for example `0xFFFF`) as "invalid" and declare it in the database so the ground displays INVALID; (c) reject non-finite values at the source and set the parameter's validity flag, which S12 then honours through its validity condition. This volume recommends (b) with (c): the database change makes the meaning explicit to the ground, and the source check stops the error where it starts.

### 14.8.2 WE14.2: a plausibility check for a GPS time step

**Inputs.**
- Clock: nominal drift 12 ppm, unit spread 4 ppm (1σ), failed oscillator 500 ppm, jump-event threshold 1 s (`subsystems/obdh.yaml`).
- Behaviour on a GPS step: an S5 event for any jump of 1 s or more; a GPS synchronisation whose jump exceeds 5 s forces AOCS to SAFE_BOOT because the attitude solution was computed against a clock that has moved (`manual/12_time_and_clocks.md` §7). Chapter 7 found that the simulator applies this guard only to the commanded synchronisation (S8 function 80) and not to automatic re-acquisition after holdover (finding S7-DR-16).

**Method.** The question a plausibility check answers is whether a large difference between GPS time and on-board time means the GPS solution is wrong or the on-board clock is. A healthy clock in holdover for a time $t_h$ can be off by at most

$$B(t_h) = (d_{nom} + 3\sigma_d)\,t_h + e_0 ,$$

with $d_{nom} = 12$ ppm, $\sigma_d = 4$ ppm and $e_0 = 1$ s, the residual allowed at the last synchronisation (the jump-event threshold). A step $|\Delta t| \le B(t_h)$ is consistent with a healthy clock and is applied. A larger step is held while the software waits for $N = 3$ consecutive GPS fixes, 1 s apart, agreeing to within 1 ms. If they agree, the GPS solution is accepted, the step is applied, and an event reports that the on-board oscillator drifted beyond its specification, which is the diagnosis of an oscillator failure. If they disagree, the GPS solution is rejected and an event reports it. The added latency is 2 s. `analysis/ch14_gps_plausibility.py` evaluates the bound and the oscillator-failure case.

**Results.** A healthy clock drifts 1.037 s/day nominally and 2.074 s/day at +3σ. It therefore legitimately needs a step larger than 5 s after a holdover of 4.82 days at nominal drift, or 2.41 days at +3σ. Table 14.2 gives the bound for a range of holdover times.

**Table 14.2** — Plausibility bound for a GPS step after holdover.

| Holdover | 1 h | 1 orbit (94.49 min) | 12 h | 1 day | 3 days | 7 days |
|---|---|---|---|---|---|---|
| $B(t_h)$ (s) | 1.086 | 1.136 | 2.037 | 3.074 | 7.221 | 15.515 |

*[Source: analysis/ch14_gps_plausibility.py, run 2026-12-01.]*

With the failed oscillator (500 ppm, 43.2 s/day) the clock is 1.8 s off after 1 h, above the 1.086 s bound, and its offset exceeds the bound after 2 101 s of holdover; the check classifies the step as implausible for a healthy clock, the three fixes agree, and the software applies the step and reports the oscillator. The same failure reaches the 5 s AOCS threshold after 2.78 h.

**Sanity check.** The 2.074 s/day figure equals NUMBERS H3b; the time to 5 s at nominal drift is 5/1.0368 days. The bound grows linearly with holdover and reduces to $e_0$ at $t_h = 0$.

**Design-review finding S7-DR-29.** *The fixed 5 s threshold for forcing AOCS to SAFE_BOOT on a GPS step does not distinguish a legitimate correction after a long holdover from an implausible one.* A healthy unit at +3σ drift needs a step above 5 s after 2.41 days without GPS; the threshold then turns a routine re-acquisition into an AOCS safe entry, with the recovery that follows, while a 4 s step after one hour of holdover (four times the bound for a healthy clock) passes without any check. The manual notes the first effect ("expect it after a long holdover") without treating it as a design choice. Options: (a) keep the threshold and add the persistence check, so that at least a single bad fix cannot force safe mode; (b) replace the fixed threshold by the bound $B(t_h)$ for classifying the step, and decide the AOCS action on whether the attitude estimator's time-dependent states (ephemeris, Sun vector) can be re-propagated across the step, which they can for any step the software has accepted; (c) step the clock in increments or slew it, so the estimator never sees a jump. This volume recommends (b): the AOCS action should follow from the estimator's validity, and the classification from the clock model. The time function is owned by Chapter 7 and the AOCS response by S4, *Attitude Determination and Control*; the finding is raised here because it is a plausibility-design question.

### 14.8.3 WE14.3: review of the service-6 dispatcher against the Power of Ten

**Inputs.** `sim/packages/smo-simulator/src/smo_simulator/service_dispatch.py` at the volume's baseline: 3 438 lines, 69 functions. The service-6 path: `_handle_s6` (107 lines), `_decode_mem_request` (30 lines) and `_crc16_ccitt` (11 lines); the common dispatcher `_dispatch_inner`. Measurable inputs come from `analysis/ch14_p10_review.py`, which parses the file with Python's `ast` module.

**Method.** Each rule of section 14.3 is applied in the intent it has for any language; findings are classified as conforming, minor, or a design-review finding.

**Results.** Table 14.3.

**Table 14.3** — Review of the service-6 dispatcher (S6 MEM_LOAD, MEM_DUMP, MEM_CHECK).

| Rule (intent) | Observation | Assessment |
|---|---|---|
| 1, 2: simple, bounded control flow | No recursion and no `while` loops anywhere in the file; the CRC loop is bounded by the data length, which is bounded by `max_check_bytes`. | Conforms |
| 3: no allocation after initialisation | Python allocates on every packet; the flight equivalent must use fixed buffers sized from `limits` in `memory_map.yaml`. | Not applicable to the model; a requirement for flight code |
| 4: short functions | `_handle_s6` is 107 lines, three operations in one function; 19 of the file's 69 functions exceed 60 lines, the longest 253. | Minor: split by subtype |
| 5: assertions | No `assert` statement in the file. Preconditions are enforced by 13 explicit failure reports in the S6 path (length, address, region, write protection, limits). | Conforms in effect for S6; the explicit checks are better than assertions here because each reports a code |
| 6: smallest scope | Local variables throughout. | Conforms |
| 7: validate inputs, check results | Every S6 request is checked against the declared map, the region's writability and the transfer limits before any memory is touched (the fix of defect #71). `_decode_mem_request` accepts **two wire formats**, the catalogued `memory_id + address` and a historical `address`-first form, and picks whichever maps to a declared region. | Conforms on bounds; the dual format is a minor finding: one interface should have one encoding, and a request that maps under both readings is ambiguous |
| 7: check results (failure path) | `_dispatch_inner` wraps every service handler in `except Exception`, logs a warning and returns a result with no failure code; the engine then sends TM[1,7], execution complete. The file contains 5 such broad handlers. | **Design-review finding** (below) |
| 8, 9: preprocessor, pointers | Not applicable to Python. | — |
| 10: warnings and analysis | The file carries `noqa` markers for deliberate broad handlers; there is no evidence of a static type check in the test suite. | Minor: add type checking to the regression |
| One fact, one place | Three CRC-16 implementations in the simulator packages: `ecss_packet.crc16_ccitt`, the dispatcher's `_crc16_ccitt` and `smo_rfsim.blind.framing.crc16`. The two in the TC/TM path compute the same CRC-16/CCITT-FALSE. | Minor: use one implementation (the lesson of defect #71) |
| Failure-code vocabulary | S6 failures use `MEMORY_FAILURE_CODES` (0x0001 illegal address, 0x0002 write protected, …) while the general `FAILURE_CODES` give 0x0001 "generic failure" and 0x0002 "unknown subtype": the same number means different things depending on the service. | Minor: the ground must interpret the code by service; a single vocabulary, or a namespace bit, removes the ambiguity (the lesson of defect #70) |

*[Source: analysis/ch14_p10_review.py, run 2026-12-01; code read at the volume's baseline.]*

**Sanity check.** The counts were taken by parsing the source; the function lengths include docstrings and comments, so the 60-line comparison is generous to the code. The S1.7 behaviour was confirmed by reading the engine's `_dispatch_tc`, which sends TM[1,7] whenever the dispatcher's result carries neither a failure nor a deferral.

**Design-review finding S7-DR-30.** *An exception raised inside any service handler is reported to the ground as successful completion.* The broad handler in `_dispatch_inner` catches the exception, logs it on the simulator host and returns an empty result without a failure code, and the engine then emits TM[1,7]. A command whose handler crashes half-way, possibly having changed some state, is therefore reported as executed. This is the class of defect behind #70 and #87, and its last instance. Options: (a) in the broad handler, set a failure code (0x0001, generic failure) and a reason containing the exception's type, so the engine sends TM[1,8] and raises COMMAND_REJECTED; (b) remove the broad handler and let the engine's own error path handle the exception the same way; (c) in flight code, treat an unexpected exception in a handler as an assertion failure, report it, and restart the service task. Option (a) is the minimal fix for the simulator; (c) is the rule for flight software. The simulator is not changed by this volume.

---

## Summary

Software faults are design faults: every copy carries them, so redundant processors running the same image offer no protection, and fault tolerance relies on detection, on simpler separately verified fallbacks and occasionally on diversity. Defensive design validates every input at the boundary where it enters, bounds every resource, and follows an error-handling policy in which every failure reports and no catch-all turns a failure into success. A coding standard such as the Power of Ten makes code analysable: bounded loops, no recursion, no allocation after initialisation, short functions, assertions with recovery actions, checked results and zero warnings. Recovery blocks and checkpoints help against transient faults; N-version programming is undermined by correlated failures and costs N times as much. Ariane 501, Mars Pathfinder, Schiaparelli and Mars Climate Orbiter each show a fault introduced early and missed in integration and test. On EOSAT-1 the review raised three design-review findings (S7-DR-28 to S7-DR-30): non-finite values packed as a normal-looking zero (NaN attitude error reads 0.00°); a fixed 5 s GPS-step threshold that forces AOCS safe mode after a legitimate correction following 2.41 days of holdover at +3σ drift, while missing implausible smaller steps; and handler exceptions in the dispatcher reported as successful completion.

---

## Problems

**14.1** The following C fragment runs in a 1 Hz task. Identify at least three violations of the Power of Ten rules and state the risk each creates.
```c
void process_tc(uint8_t *buf, int len) {
    uint8_t *copy = malloc(len);
    memcpy(copy, buf, len);
    int i = 0;
    while (copy[i] != 0xFF) { handle(copy[i]); i++; }
    queue_push(&tc_queue, copy);
}
```

**14.2** The S11 schedule holds 256 commands (`mcs/pus_services.yaml`). Each entry stores a 6-octet CUC release time and the TC packet, which can be as long as a TC frame allows (1 024 octets minus the 5-octet header and the 2-octet FECF). How much memory must be reserved statically? What should TC[11,4] do when the schedule is full?

**14.3** Three versions of a function each fail on a given input with probability $10^{-3}$, and a majority voter takes the output. (a) With independent failures, what is the probability that the voted output is wrong? (b) If, given that one version fails, a second fails with probability 0.1, and given that two fail the third fails with probability 0.5, what is it? (c) By what factor has correlation reduced the benefit?

**14.4** A floating-point value that never exceeded 20 000 units in the system the software was written for reaches 40 000 in a new system and is converted to a 16-bit signed integer. (a) What happens with an unprotected conversion? (b) What does a saturating conversion deliver? (c) What scaling by a power of two keeps the full range, and what resolution is lost?

**14.5** Write assertions, with their flight recovery actions, for the S12 monitoring state machine of Chapter 8 (states: unchecked, within limits, below low, above high; repetition counter; validity).

**14.6** Choose one defect from `sim/DEFECTS.md` other than #70, #71 and #87, state the design rule that would have prevented it, and propose a test that fails while the defect is present.

**14.7** The attitude-error field 0x0217 is an unsigned 16-bit integer. (a) What integer scale gives the finest resolution while still carrying 0–180°? (b) Compare that resolution with the present scale of 100. (c) Why might the project still prefer 100?

**14.8** Using Table 14.2, decide whether each GPS step is plausible for a healthy clock: (a) +2.5 s after 12 h of holdover; (b) +6.0 s after 3 days; (c) −1.5 s after 1 h. For each implausible case, state what the software does next.

## Answers

14.1 Dynamic allocation after initialisation (rule 3: fragmentation, allocation failure unchecked); unbounded `while` loop that depends on data (rule 2: may run past the buffer if no 0xFF is present); no validation of `len` or of the `malloc` and `queue_push` results (rule 7); no assertions (rule 5).
14.2 1 023 octets per entry, 261 888 octets (255.75 KiB) in total; reject the insert with a failure report naming the full schedule, leaving existing entries untouched.
14.3 (a) $3.00\times10^{-6}$. (b) $2.0\times10^{-4}$. (c) About 67.
14.4 (a) Undefined in C (an exception or an arbitrary value, here the cause of a failure if the exception is unhandled). (b) 32 767. (c) Divide by 2 (shift by one): 40 000 becomes 20 000; resolution 2 units.
14.5 Example: state is one of the four legal values (else report and reset the definition to unchecked); the repetition counter never exceeds the repetition count; no transition is reported while the validity condition is false; each with an event and reset of that definition only.
14.6 Open answer; a complete answer names the defect and its symptom, states a rule in testable form (for example "every limit in the database lies inside the range its HK field can carry"), and gives a test that loads the configuration and asserts the rule, which fails on the defective version and passes on the fixed one. The range-versus-limit rule of Chapter 6 (S7-DR-13) is a good model.
14.7 (a) 364 (65 535/180 = 364.08), resolution 0.00275°, maximum 180.04°. (b) 3.6 times finer than 0.01°. (c) A decimal scale is easier to read in raw dumps, and the headroom up to 655.35° makes saturation visible instead of sitting at the physical maximum.
14.8 (a) Bound 2.037 s: implausible; hold and wait for three agreeing fixes, then apply and report the oscillator. (b) Bound 7.221 s: plausible; apply. (c) Bound 1.086 s: implausible; hold, check persistence, reject if the fixes disagree.

---

## References

Cited by key; full entries in SOURCES.md. [ARIANE501], [ECSS-Q-80], [ECSS-Q-HB-80-01], [ECSS-Q-HB-80-03], [MCO], [P10], [PATHFINDER], [RTEMS-DOC], [SCHIAPARELLI], [SFT]; simulator defect register `sim/DEFECTS.md` and defect files `sim/defects/70-…`, `71-…`, `87-…`; EOSAT-1 manual `12_time_and_clocks.md` §7.
