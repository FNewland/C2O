# Chapter 3 — Real-Time Foundations

> **Recommended background.** The *FreeRTOS Kernel Book* (free, MIT-licensed source) for tasks, queues, semaphores and mutexes; the RTEMS *Classic API Guide*, in particular its rate-monotonic manager; Chapter 1 of this volume for the EOSAT-1 baseline. Readers who know the operating-systems material of an undergraduate course can start at §3.3.

The control law of EOSAT-1's attitude system runs every half second. If it runs late, the wheel torques it computes are applied to an attitude that has moved on; if it does not run at all, the spacecraft drifts. The housekeeping must be sampled every second, the S12 monitors evaluated on every cycle, the watchdog serviced before it expires. Real-time software is software whose correctness depends on when its results appear as well as on their values, and on-board software is real-time software almost throughout. This chapter models the OBSW as a set of periodic and sporadic tasks, derives the tests that show such a task set meets its deadlines under fixed-priority scheduling, explains how shared resources can break those tests and how the Mars Pathfinder team repaired the break in flight, compares priority-driven scheduling with the cyclic executive, and closes with the budgets for processor, stack and heap and with the watchdog, whose period must agree with the schedule it supervises. The analysis uses the task set of extension E-3 and finds that the simulator's watchdog stops supervising the software in exactly the modes where it is most needed.

## Learning outcomes

By the end of this chapter, you will be able to:

1. Model on-board software as periodic and sporadic tasks with periods, deadlines and worst-case execution times.
2. Derive and apply the rate-monotonic utilisation bound and exact response-time analysis.
3. Explain priority inversion and apply priority inheritance or priority ceiling protocols.
4. Measure and budget processor load, stack and memory, and set a watchdog period consistent with the schedule.

---

## 3.1 Time-driven and event-driven software

On-board software reacts to two kinds of stimulus. Time-driven work happens because a clock says so: sampling a sensor at 2 Hz, building a housekeeping packet every 8 s, checking the time-tagged schedule every second. Event-driven work happens because something arrived or changed: a telecommand frame from the FPGA, a CAN message, an interrupt from a timer, a limit violation detected by S12. Most OBSWs combine the two, and the design question is how much of each to have.

A time-driven design is easier to analyse. Its load is known in advance, its worst case is the sum of its periodic work, and it can be tested by running it for a hyperperiod, the least common multiple of its periods. An event-driven design responds faster and wastes nothing when nothing happens, but its worst case depends on how events cluster, which must be bounded by assumption or by design. A common compromise, used by EOSAT-1's simulator and by the rate-group pattern of F Prime, is to sample events at the start of a periodic cycle: a telecommand that arrives during a cycle is processed at the next one. The cost is up to one period of latency; the benefit is that the event load becomes part of a periodic task whose execution time can be bounded. EOSAT-1's simulator does this at 1 Hz: `mission.yaml` sets `network.sim_tick_hz = 1.0`, and the FDIR manual states that S12 and S19 are evaluated on every on-board processing cycle (`manual/08_fdir.md` §1).

---

## 3.2 The task model

### 3.2.1 Periods, deadlines and jitter

A periodic task $\tau_i$ is released every $T_i$ seconds (its period), must finish within $D_i$ of each release (its relative deadline) and needs at most $C_i$ seconds of processor time per release (its worst-case execution time, WCET). Its utilisation is $U_i = C_i/T_i$, and the utilisation of a set of $n$ tasks is

$$U = \sum_{i=1}^{n} \frac{C_i}{T_i}$$

A sporadic task is released by an event, with a minimum interval $T_i$ between releases; for analysis it is treated as periodic with that interval. Deadlines on board are usually equal to periods ($D_i = T_i$): the AOCS computation of one cycle must be done before the next begins. Release jitter, the variation in when a task actually becomes ready after its nominal release, adds to the response time and is bounded separately. Output jitter, the variation in when results appear, matters for control loops, because a control law designed for a fixed sample interval degrades when its outputs wander within the period. S4, *Attitude Determination and Control*, sets how much output jitter the AOCS can tolerate; this chapter makes sure it is bounded.

EOSAT-1's configuration gives the rates but not the execution times. Extension E-3 proposes a task set built on three rate groups, each a task that runs a fixed list of functions in order at its rate.

**Table 3.1** — EOSAT-1 rate groups (extension E-3). Periods from the configuration; WCET budgets are assumptions consistent with the configured 35 % processor load.

| Rate group | Period $T$ (ms) | Contents | WCET $C$ (ms) | $U$ |
|---|---|---|---|---|
| RG-A (AOCS) | 500 | sensor read, estimator, control law, actuator commands | 70 | 0.14 |
| RG-1 (1 Hz) | 1000 | TC ingest and S1 reports, HK sampling and packet build, S12 checks, S19 dispatch, EPS and OBDH I/O, watchdog kick | 120 | 0.12 |
| RG-S (slow) | 10 000 | TCS control, S15 store maintenance, S11 schedule housekeeping | 300 | 0.03 |
| Background | — | EDAC scrub, image CRC, S6 dump and check | rest | ≈ 0.06 measured |
| **Periodic total** | | | | **0.29** |

*[Source: extension E-3; `aocs.yaml` `integration.h_s = 0.5`; `mission.yaml` `sim_tick_hz = 1.0`; `obdh.yaml` `cpu_baseline_pct = 35.0`; analysis/ch03_rta.py]*

The periods are harmonic: 1000 is a multiple of 500 and 10 000 of 1000. That property will matter in §3.3.2.

### 3.2.2 Worst-case execution time: measurement and analysis

WCET is the hardest number in the model. It can be obtained in two ways.

**Measurement.** Run the task on the target, many times, under conditions chosen to exercise its longest paths, and record the longest execution observed (the high-water mark). Add a margin for paths not exercised. The method is cheap and uses the real processor, caches and memory, but it gives a lower bound on the true WCET, and its margin is a judgement. On a processor with caches, such as the LEON3, execution time depends on what the cache holds when the task starts, which depends on what ran before; the measurement must therefore include runs with a cold cache, which can be forced by flushing it before release.

**Static analysis.** Compute the longest path through the code's control-flow graph with a model of the processor's timing. The result is a safe upper bound if the model is correct, but tools for a given processor are specialised, and loops need bounds supplied by the programmer. The coding rules of Chapter 14 (fixed loop bounds, no recursion, no dynamic allocation after initialisation) exist partly to make this analysis possible [P10].

Small-spacecraft teams usually measure, with the target in the loop and the task instrumented by timer reads at entry and exit; RTEMS's rate-monotonic manager records per-period execution statistics that serve the same purpose [RTEMS-DOC]. Whatever the method, the WCET used in analysis must be stated with its basis, and the analysis repeated when it is measured on the flight configuration. Chapter 15 describes the measurement.

---

## 3.3 Fixed-priority scheduling

### 3.3.1 Rate-monotonic priority assignment

An RTOS such as RTEMS or FreeRTOS schedules by fixed priority with pre-emption: at any instant the processor runs the highest-priority ready task, and a task that becomes ready pre-empts a lower-priority one at once [FREERTOS-BOOK, RTEMS-DOC]. Analysis then needs a rule for assigning priorities. Rate-monotonic (RM) assignment gives the highest priority to the task with the shortest period. For independent periodic tasks with deadlines equal to periods, RM is optimal among fixed-priority assignments: if any fixed assignment meets all deadlines, RM does. (When deadlines are shorter than periods, deadline-monotonic assignment, shortest deadline first, takes its place.) For EOSAT-1, RM gives RG-A the highest priority, then RG-1, then RG-S, with background work below all three.

### 3.3.2 The utilisation bound, derived

The utilisation bound is a sufficient test: if $U$ does not exceed a bound that depends only on $n$, the task set is schedulable under RM whatever its periods. The result is due to Liu and Layland [LL73]; the derivation below is done from first principles for two tasks, and the general case follows the same argument.

The argument rests on the **critical instant**: a task's longest response occurs when it is released at the same moment as every higher-priority task, because that maximises the interference it suffers. It suffices to check every task at its critical instant.

Take two tasks with $T_1 < T_2$, so $\tau_1$ has the higher priority. In the interval $[0, T_2)$ starting at the critical instant, $\tau_1$ is released $\lceil T_2/T_1 \rceil$ times. Let $T_2 = k T_1 + f$ with integer $k = \lfloor T_2/T_1 \rfloor$ and $0 \le f < T_1$. The set is schedulable and fully uses the processor (any increase in $C_2$ would cause a miss) when $\tau_2$ just fits in the time $\tau_1$ leaves free. There are two cases, according to whether the last release of $\tau_1$ before $T_2$ finishes before $T_2$ or not. In the case $C_1 \le f$, the last job of $\tau_1$ finishes within $[0, T_2)$ and

$$C_2 = T_2 - (k+1) C_1$$

so that

$$U = \frac{C_1}{T_1} + \frac{T_2 - (k+1)C_1}{T_2} = 1 - C_1 \left( \frac{k+1}{T_2} - \frac{1}{T_1} \right)$$

The bracket is positive because $(k+1)T_1 > T_2$, so $U$ falls as $C_1$ grows; its smallest value in this case is at $C_1 = f$. In the case $C_1 > f$, the last job of $\tau_1$ overruns $T_2$ and $\tau_2$ must finish before it starts:

$$C_2 = k(T_1 - C_1)$$

$$U = \frac{C_1}{T_1} + \frac{k(T_1 - C_1)}{T_2} = \frac{k T_1}{T_2} + C_1 \left( \frac{1}{T_1} - \frac{k}{T_2} \right)$$

Here the bracket is positive because $kT_1 \le T_2$, so $U$ grows with $C_1$ and is smallest at $C_1 = f$. Both cases therefore meet at $C_1 = f$, where

$$U = \frac{kT_1}{T_2} + \frac{f}{T_1} - \frac{kf}{T_2}$$

Writing $x = f/T_1$ (between 0 and 1) and taking $k = 1$, which gives the smallest values,

$$U = \frac{1 + x^2}{1 + x}$$

The minimum over $x$ is found from $dU/dx = 0$: $2x(1+x) - (1 + x^2) = 0$, so $x^2 + 2x - 1 = 0$ and $x = \sqrt{2} - 1$. Substituting gives $U = 2(\sqrt{2} - 1) = 0.828$. Any two-task set with $U \le 0.828$ is schedulable under RM.

The same argument with $n$ tasks, choosing each period so that every task just fits, gives

$$U_{LL}(n) = n\left(2^{1/n} - 1\right)$$

which reproduces 0.828 for $n = 2$ and is 0.7798 for $n = 3$. As $n$ grows, write $2^{1/n} = e^{(\ln 2)/n} = 1 + (\ln 2)/n + O(n^{-2})$, so $n(2^{1/n} - 1) \to \ln 2 = 0.6931$. The script evaluates the bound at $n = 1000$ as 0.6934, approaching the limit from above as expected (Figure 3.1).

![Figure 3.1](figures/out/fig_s7_03_1_llbound.png)

**Figure 3.1** — The rate-monotonic utilisation bound against the number of tasks, with its limit ln 2. EOSAT-1's E-3 set (U = 0.29) sits far below the three-task bound of 0.7798. Because its periods are harmonic, the same set scaled until a deadline is missed reaches U = 1.00, above the bound.

*[Source: closed form; analysis/ch03_rta.py; figures/scripts/fig_s7_03_1_llbound.py]*

The bound is sufficient but not necessary. A task set above it may still be schedulable, and harmonic sets are the standard example: when every period divides every longer one, RM schedules any set with $U \le 1$. The script confirms it for E-3: multiplying every WCET by a common factor, the first deadline is missed at a factor of 3.448, where $U = 0.9999$.

### 3.3.3 Response-time analysis

Exact response-time analysis (RTA) replaces the bound with a calculation of each task's worst response. At the critical instant, task $\tau_i$ completes at the first time $R_i$ at which the processor has done its own work plus all the work of higher-priority tasks released in $[0, R_i)$:

$$R_i = C_i + \sum_{j \in hp(i)} \left\lceil \frac{R_i}{T_j} \right\rceil C_j$$

where $hp(i)$ is the set of tasks with higher priority than $\tau_i$. $R_i$ appears on both sides, so the equation is solved by iteration: start with $R_i^{(0)} = C_i$, compute the right-hand side, and repeat until the value stops changing (the response time) or exceeds $D_i$ (a deadline miss). The iteration is monotonic and terminates when $U \le 1$.

The test is necessary and sufficient for independent tasks with $D_i \le T_i$ under fixed-priority pre-emptive scheduling. It extends with a blocking term $B_i$ for shared resources (§3.4) and a jitter term for release jitter.

> **Worked example 3.1. Schedulability of the EOSAT-1 rate groups**
>
> *Inputs.* Table 3.1 (extension E-3): $T$ = 500, 1000, 10 000 ms; $C$ = 70, 120, 300 ms; $D = T$; rate-monotonic priorities RG-A > RG-1 > RG-S. Periods read from `aocs.yaml` and `mission.yaml` by the script.
>
> *Method.* Utilisation test, then RTA for each task, then an independent check by simulation.
>
> *Result, utilisation.* $U = 0.14 + 0.12 + 0.03 = 0.29 \le U_{LL}(3) = 0.7798$: schedulable by the bound.
>
> *Result, RTA.*
> RG-A: $R = 70$ ms.
> RG-1: $R^{(0)} = 120$; $R^{(1)} = 120 + \lceil 120/500 \rceil \cdot 70 = 190$; $R^{(2)} = 120 + \lceil 190/500 \rceil \cdot 70 = 190$. Converged: $R = 190$ ms.
> RG-S: $R^{(0)} = 300$; $R^{(1)} = 300 + \lceil 300/500 \rceil \cdot 70 + \lceil 300/1000 \rceil \cdot 120 = 490$; $R^{(2)} = 300 + 1 \cdot 70 + 1 \cdot 120 = 490$. Converged: $R = 490$ ms.
> All three meet their deadlines, with RG-1 finishing in 19 % of its period and RG-S in 4.9 %.
>
> *Check.* A 1 ms discrete-time simulation of fixed-priority pre-emptive scheduling from a synchronous release, run over the 10 000 ms hyperperiod, gives worst responses of 70, 190 and 490 ms, identical to the RTA, with no deadline missed; the processor is busy for 29.0 % of the hyperperiod, equal to $U$ (Figure 3.2).
>
> *Sanity check.* The responses are the sums of the WCETs of the task and the tasks above it when each higher-priority task runs once in the window, which is what a harmonic set with short responses should give.

*[Source: analysis/ch03_rta.py (RTA_ms, sim_worst_ms, check_RTA_equals_sim); extension E-3]*

![Figure 3.2](figures/out/fig_s7_03_2_gantt.png)

**Figure 3.2** — Fixed-priority schedule of EOSAT-1's rate groups from a synchronous release. Top, the first 2 s: RG-1 completes at 190 ms and RG-S at 490 ms, each after the higher-priority jobs released before it. Bottom, processor busy fraction per 100 ms over the 10 s hyperperiod, with the mean utilisation of 0.29.

*[Source: analysis/ch03_rta.py, ch03_gantt.json; figures/scripts/fig_s7_03_2_gantt.py]*

The analysis also tells the designer how much room each budget has. The largest RG-A WCET that keeps RG-1 schedulable is 440 ms: with two RG-A releases in RG-1's 1000 ms window, $120 + 2C_A \le 1000$, and the script finds the same value by searching. At that point $U_A + U_1 = 1.0$ exactly, and RG-S, which needs 300 ms, has no time left: RG-S fails first, at $C_A = 425$ ms. If the whole set grows in proportion, RG-S is again the first to miss. Under RM the lowest-priority task is always the first casualty of an overload, which is why the slow functions (thermal control, store maintenance) should be the ones that can tolerate a late cycle.

---

## 3.4 Shared resources

### 3.4.1 Mutexes, semaphores and queues

Tasks share data: the parameter pool written by RG-1 and read by RG-A, the S15 store written by every packet producer, the CAN driver used by all. Access is serialised by a mutual-exclusion lock (mutex) or a semaphore, or avoided by passing messages through queues. The FreeRTOS kernel book describes the three mechanisms and the difference that matters here: FreeRTOS mutexes include priority inheritance, while its binary semaphores, intended for signalling between tasks and from interrupts, do not [FREERTOS-BOOK]. RTEMS classic semaphores can be created with a priority inheritance or a priority ceiling attribute [RTEMS-DOC].

A queue avoids sharing by copying, and is the safer choice for data that flows one way (a frame from the TC driver to the acceptance task). A mutex is cheaper for large shared structures read in place. Either way, the time a task spends holding a lock, its critical section, enters the analysis of every higher-priority task that may need the same lock.

### 3.4.2 Priority inversion: Mars Pathfinder

In July 1997, days after landing, the Mars Pathfinder lander began to reset its computer at intervals. The account written at the time from the description by Glenn Reeves of JPL sets out what happened [PATHFINDER]. The flight software ran on VxWorks. A high-priority task managed the information bus, a low-priority task published meteorological data onto that bus, and both used a mutex that protected the bus. A medium-priority communications task, which did not use the mutex, ran for long periods. When the low-priority task held the mutex and the high-priority task blocked waiting for it, the medium-priority task could pre-empt the low-priority one and run, so the high-priority task waited for the medium-priority task as well. A periodic check found that the bus management work had not completed in its cycle and reset the system. The engineers reproduced the fault on a ground replica, found that the mutex had been created with priority inheritance disabled, and fixed it in flight by changing that setting through an uploaded patch.

The high-priority task in this pattern waits for a task of lower priority than itself that holds no resource it needs; its waiting time is bounded only by the run time of every medium-priority task. That unbounded wait is priority inversion.

### 3.4.3 Inheritance and ceiling protocols

Priority inheritance and priority ceiling protocols both bound the inversion.

**Priority inheritance (PIP).** While a task holds a mutex that a higher-priority task is waiting for, it runs at the waiter's priority. Medium-priority tasks can no longer pre-empt it, so the high-priority task waits at most for the rest of one critical section per lower-priority task with which it shares a lock.

**Priority ceiling (PCP, and its immediate form IPCP).** Each mutex is given a ceiling equal to the highest priority of any task that uses it. Under the immediate form, a task that takes the mutex runs at the ceiling at once. A task can then be blocked at most once per release, for at most the longest critical section of a lower-priority task, and deadlock between mutexes is impossible.

With either protocol, RTA gains a blocking term:

$$R_i = C_i + B_i + \sum_{j \in hp(i)} \left\lceil \frac{R_i}{T_j} \right\rceil C_j$$

where $B_i$ is the longest critical section of any lower-priority task on a mutex that $\tau_i$ or a higher-priority task uses.

> **Worked example 3.2. Priority inversion reproduced, and cured**
>
> *Inputs.* A three-task set in the pattern of the Pathfinder account [PATHFINDER]: H (high priority, released at 2 ms, 1 ms of computation, 2 ms inside the mutex, 1 ms more; deadline 10 ms after release); M (medium, released at 3 ms, 25 ms, no mutex); L (low, released at 0 ms, 1 ms, then 6 ms inside the mutex, then 2 ms). The timings are illustrative assumptions; the account gives none.
>
> *Method.* Discrete-time simulation in 0.1 ms steps under three rules: no protocol, priority inheritance, and the immediate priority ceiling protocol (ceiling = H's priority).
>
> *Result.* Without a protocol, H completes 34.0 ms after release and misses its 10 ms deadline. With inheritance, H completes in 9.0 ms; with the ceiling protocol, also 9.0 ms. M's response grows from 25.0 to 33.0 ms, the price of letting L finish its critical section first (Figure 3.3).
>
> *Check.* With either protocol, H is blocked once, for the 5.0 ms of L's critical section that remain when H needs the mutex, so $R_H = C_H + B_H = 4.0 + 5.0 = 9.0$ ms whatever M does; the simulation agrees. Without a protocol, H additionally waits for all 25 ms of M, giving $4.0 + 5.0 + 25.0 = 34.0$ ms, again as simulated.
>
> *Sanity check.* The inversion without a protocol grows linearly with M's run time, which is the unbounded behaviour that reset Pathfinder.

*[Source: analysis/ch03_inversion.py; PATHFINDER]*

![Figure 3.3](figures/out/fig_s7_03_3_inversion.png)

**Figure 3.3** — Priority inversion in a three-task set. Top, no protocol: H blocks on the mutex held by L, M pre-empts L, and H completes 34 ms after release. Bottom, priority inheritance: L runs at H's priority until it releases the mutex, and H completes in 9 ms. Dark shading marks time inside the mutex.

*[Source: analysis/ch03_inversion.py, ch03_inversion.json; figures/scripts/fig_s7_03_3_inversion.py]*

Pathfinder could be fixed in flight because the fix was a configuration value, and because the team had kept a ground replica and the means to change a value on board. Both are design decisions that Chapter 11 takes up.

---

## 3.5 Cyclic executives and rate groups

Before RTOSs were common, flight software was often organised as a cyclic executive: a fixed table of function calls, divided into minor frames triggered by a timer, repeating every major frame. Each function runs to completion in its slot; there is no pre-emption, no shared-resource protocol and no scheduler state to corrupt. The schedule is verified by checking that each minor frame's contents fit in the frame, and the timing is the same every cycle.

For E-3, a minor frame of 500 ms and a major frame of 10 s (20 minor frames) fit the periods. RG-A runs in every frame, RG-1 in every second frame, and RG-S once in the major frame, in a frame without RG-1. The busiest frame then holds RG-A and RG-S: 370 ms, 74.0 % of the frame, and the average load over the major frame is 0.29, as for the priority-driven design (Problem 3.4).

The weaknesses are as clear. RG-S's 300 ms must fit inside one 500 ms frame beside RG-A; if it grows past 430 ms it must be split by hand into pieces, and a function that cannot be split cannot be scheduled. Sporadic work (a burst of telecommands) has to wait for its slot. Any change to a function's execution time can break the table.

F Prime's rate groups and the RTEMS rate-monotonic manager sit between the two designs [FPRIME-UM, RTEMS-DOC]. Each rate group is a pre-emptible task with a fixed priority that, when released, calls a fixed list of component functions in order, much like a minor frame. Within a rate group the execution is a cyclic executive; between rate groups it is fixed-priority pre-emptive scheduling, analysed by RTA. F Prime's rate group components also detect a cycle slip, a release that arrives before the previous cycle finished, which is the overload signal the watchdog design of §3.7 needs.

---

## 3.6 Budgets and margins: processor, stack and heap

**Processor.** The processor budget is the RTA plus a utilisation figure for monitoring. Utilisation is measured on the target either by timing every task, as above, or by measuring the time the idle task runs and subtracting it from the total. EOSAT-1 reports `cpu_load` (0x0302) with a 35 % baseline, an S12 high limit of 90 % (`monitoring/s12_definitions.yaml`) and an event-action rule, ea 5004, that puts the OBC in SAFE when the limit is crossed (`monitoring/s19_rules.yaml`). The margin policy of extension E-9 (50 % at PDR, 25 % at CDR, 10 % at launch) applies to the worst-case figure; Chapter 1 found the EMERGENCY mode outside it at PDR (S7-DR-02).

**Stack.** Each task has a fixed stack, and a stack overflow writes over whatever memory lies beyond it, usually another task's stack or a kernel structure, with symptoms that appear far from the cause. Stack depth is bounded by analysis of the call graph (possible when recursion and function pointers are restricted) and measured by painting: fill each stack with a known pattern at start-up and later find the deepest location that no longer holds it. Both RTEMS and FreeRTOS provide such a check [RTEMS-DOC, FREERTOS-BOOK]. The simulator models stack use as 30 % plus 0.3 times the CPU load (`obdh_basic.py`), 40.5 % at the 35 % baseline and 57.0 % at 90 %; the model is a training device, because a real stack depth is set by the deepest call path through the code. It still teaches operators to watch the parameter.

**Heap.** Dynamic allocation after initialisation makes memory use depend on history and leads to fragmentation that no test of finite length can exclude. Flight coding rules forbid it [P10]: every buffer, queue and table is allocated at start-up, and its size is a configuration item. The RAM budget of Chapter 1 (Table 1.6) assumes this rule.

---

## 3.7 Watchdogs and the schedule

A watchdog is a timer that resets the processor unless software restarts it ("kicks" it) before it expires. It detects one failure: the software has stopped doing the thing that kicks it. What that thing is decides what the watchdog detects.

EOSAT-1's watchdog expires after 30 s (`obdh.yaml` `watchdog_period_ticks = 30` at 1 Hz), and the kick is in RG-1 (extension E-3). The OBDH manual states 10 s (§2.2, §3.4); the configuration is authoritative and the series baseline records the mismatch. The watchdog design turns on whether the timeout is long enough never to expire on healthy software, short enough to bound the outage after a hang, and placed so that the failures that matter stop the kick.

The first question is answered by the worst interval between kicks. If the kick is the last action of RG-1, successive kicks are separated by at most one period plus the difference between the longest and shortest response of RG-1:

$$\Delta_{kick,max} = T_1 + R_1 - R_{1,min}$$

where $R_{1,min}$ is bounded below by the best-case execution time.

> **Worked example 3.3. Watchdog period check for EOSAT-1**
>
> *Inputs.* Watchdog 30 s (`obdh.yaml`); RG-1 period 1000 ms and worst response 190 ms (worked example 3.1); best-case execution time of RG-1 60 ms, half its WCET (assumption); AOCS period 500 ms.
>
> *Method.* Compute the worst kick interval, the margin it leaves, the worst detection latency of a hang, and the behaviour when RG-A overruns.
>
> *Result.* $\Delta_{kick,max} = 1000 + 190 - 60 = 1130$ ms (1070 ms if the best case equals the worst). The watchdog tolerates 25 consecutive missed kicks before expiring, so healthy software never trips it. A hang just after a kick is detected at worst $30 + 1.13 = 31.13$ s later, during which 62 AOCS cycles are lost.
>
> *Limiting case.* Let RG-A overrun. At $C_A = 440$ ms, $U_A + U_1 = 1.0$ and RG-1 still meets its deadline. At $C_A = 460$ ms, $U_A + U_1 = 1.04$: RG-1 misses deadlines, but it still gets 8 % of the processor and completes a cycle every 1500 ms, so the kicks continue and the watchdog never expires. Only at $C_A = 500$ ms does RG-A take the whole processor, RG-1 stop and the watchdog reset the OBC 30 s after the last kick.
>
> *Check.* The kick interval is bounded by $T_1 + R_1$ = 1190 ms in any case; the computed 1130 ms is inside it. The 1500 ms completion period at $C_A = 460$ ms equals $C_1/(1 - C_A/T_A) = 120/0.08$.
>
> *Sanity check.* A ratio of timeout to kick period of 30 is large; ratios of a few are common where a short outage matters. The large ratio buys tolerance to overload at the price of a 31 s blind interval.

*[Source: analysis/ch03_rta.py (WE3_2, WE3_2_limiting); `obdh.yaml`; extension E-3]*

The limiting case shows that a watchdog kicked from one rate group detects only the stopping of that rate group. An overload that makes RG-1 late, or that starves RG-S entirely while RG-1 runs, goes undetected. The usual remedy is a health monitor: each rate group, or each active component, sets a flag when it completes a cycle, and the kick is issued only when all flags have been set since the last kick. F Prime's Health component pings every active component and kicks the watchdog only when all have replied [FPRIME-UM]; cFS has a health and safety application with the same role (Chapter 4). The timeout must then exceed the longest period monitored, here the 10 s of RG-S plus its response, which the 30 s value does.

The simulator's watchdog model raises a second question.

> **Design-review finding S7-DR-03. The watchdog stops supervising the software in SAFE and EMERGENCY modes.**
>
> *Observation.* In `obdh_basic.py` the watchdog counts only when the application runs in mode 0 (NOMINAL); in SAFE (1) and EMERGENCY (2) the timer is held at zero, with the comment that the software is "not running normally". The manual describes EMERGENCY as holding the watchdog (§3, mode table) but says nothing of SAFE. A reboot sets the mode to SAFE, and FDIR enters SAFE on every critical fault. A software hang in SAFE is therefore never detected by the processor watchdog, and SAFE is the mode in which the spacecraft waits, possibly for hours, for the ground.
>
> *Options.* (a) Arm the watchdog in every application mode, kicked by the health monitor described above, so that SAFE is supervised like NOMINAL. (b) Keep the processor watchdog held in SAFE and rely on the independent FPGA watchdog of extension E-5 (60 s, reset to the boot loader). (c) Hold the watchdog only in EMERGENCY, as the manual says, where the ground is assumed to be in control and wants no autonomous reset during a diagnostic session, with an automatic exit from EMERGENCY after a timeout. (d) Keep the model as a training simplification and document it.
>
> *Recommendation.* (a) with (b) as defence in depth, and (c) for EMERGENCY with a bounded duration. The analysis of worked example 3.3 holds in SAFE as in NOMINAL, since SAFE lowers the processor load by 10 points.

---

## Summary

On-board software is modelled as periodic and sporadic tasks with periods, deadlines and worst-case execution times; event-driven work is commonly folded into a periodic cycle at the cost of one period of latency. Under fixed-priority pre-emptive scheduling with rate-monotonic priorities, a task set is schedulable if its utilisation does not exceed $n(2^{1/n}-1)$, which is 0.828 for two tasks, 0.7798 for three and tends to ln 2; the bound was derived here for two tasks from the critical instant. Exact response-time analysis is necessary and sufficient, and extends with a blocking term for shared resources. Harmonic periods allow full utilisation.

EOSAT-1's three rate groups (extension E-3) use 29 % of the processor and have worst responses of 70, 190 and 490 ms, confirmed by simulation over the 10 s hyperperiod; they remain schedulable until every WCET is multiplied by 3.448, and RG-S is always the first to miss. Priority inversion, which reset Mars Pathfinder, is bounded by priority inheritance or priority ceiling protocols; the three-task example shows a high-priority response of 34 ms without a protocol and 9 ms with either. The 30 s watchdog tolerates 25 missed kicks and leaves a 31.13 s blind interval after a hang; kicked from RG-1 it cannot detect an overload that leaves RG-1 running, and in the simulator it is held in SAFE and EMERGENCY, a gap recorded as finding S7-DR-03.

---

## Problems

**3.1** A four-task set has $(T, C)$ = (20, 4), (50, 10), (100, 25) and (200, 30) ms with $D = T$ and rate-monotonic priorities. Compute $U$ and the bound for $n = 4$. Is the bound test conclusive? Compute the response time of each task by RTA.

**3.2** For the E-3 task set, find the largest RG-A WCET that keeps RG-1 schedulable, by closed form and by iteration. Which task misses its deadline first as $C_A$ grows, and at what value?

**3.3** Show that $n(2^{1/n}-1) \to \ln 2$ as $n \to \infty$, and evaluate the bound for $n$ = 1, 2, 3 and 1000.

**3.4** Design a cyclic executive for the E-3 task set with a 500 ms minor frame and a 10 s major frame. Give the frame in which each rate group runs, the load of the busiest frame and its fill as a percentage of the frame. Compare with the priority-driven design of worked example 3.1.

**3.5** The simulator's `cpu_spike` injection holds the processor load at a chosen value. Model a spike to 90 % by scaling every rate group's WCET by the same factor, keeping a 6 % background. Compute the factor and the new response times. Which deadlines are missed? Which on-board rule reacts, and how (`s12_definitions.yaml`, `s19_rules.yaml`)?

**3.6** A control loop runs at 10 Hz with a worst response of 60 ms and a best case of 20 ms, and kicks the watchdog at the end of each cycle. Compute the worst kick interval, choose a watchdog timeout, and justify it.

**3.7** Explain why the Pathfinder fix could be made by uplink, and list the on-board and ground capabilities that made it possible. Which of them does EOSAT-1 have?

**3.8** In worked example 3.2, change M's run time to 50 ms. What is H's response without a protocol and with priority inheritance?

---

## Answers

**3.1** $U = 0.80$; $U_{LL}(4) = 0.7568$; $U$ exceeds the bound, so the test is inconclusive. RTA: 4, 14, 47 and 95 ms; all deadlines are met (confirmed by simulation in the script).

**3.2** Closed form: $120 + 2C_A \le 1000$, so $C_A \le 440$ ms; the iteration gives 440 ms. RG-S misses first, at $C_A$ = 425 ms.

**3.3** $2^{1/n} = e^{(\ln 2)/n} = 1 + (\ln 2)/n + O(n^{-2})$, so $n(2^{1/n}-1) = \ln 2 + O(1/n)$. Values: 1.000, 0.828, 0.7798 and 0.6934 (limit 0.6931).

**3.4** RG-A in all 20 frames, RG-1 in even frames, RG-S in frame 1. Busiest frame: RG-A + RG-S = 370 ms, 74.0 % of the frame; mean load 0.29. The priority design meets the same deadlines without hand placement and absorbs growth of RG-S up to the breakdown factor; the cyclic design has identical timing every cycle and needs no locking protocol, but fails as soon as RG-S exceeds 430 ms.

**3.5** Factor 2.897; responses 202.8, 753.1 and 3881.4 ms; no deadline is missed (harmonic set). The S12 monitor on 0x0302 has a high limit of 90 %; at a sustained load above it, rule ea 5004 commands OBC_SET_MODE(1), SAFE, which lowers the modelled load by 10 points.

**3.6** Worst kick interval $100 + 60 - 20 = 140$ ms. A timeout of 500 ms is 3.57 times the worst interval: long enough that a single late cycle does not reset the processor, short enough to bound the outage to about five control cycles. Any value from about three times the interval up to the longest outage the control loop tolerates is defensible.

**3.7** The fault lay in a configuration flag (priority inheritance on one mutex) while the code itself was correct; the team had a ground replica on which to reproduce it, the software could change a value on board on command, and the uplink was available. EOSAT-1 has S6 memory load and S20 parameter set, a simulator as replica, and patchable regions; whether a kernel object's attribute can be changed depends on the OS configuration being exposed as a table or as a patchable location, which Chapter 11 discusses.

**3.8** Without a protocol, $4 + 5 + 50 = 59$ ms; with inheritance, still 9 ms.

---

## References

Keys refer to `SOURCES.md`, where each entry gives the full citation, URL and date checked.

- [FREERTOS-BOOK] FreeRTOS project, *FreeRTOS Kernel Book*.
- [RTEMS-DOC] RTEMS Project, *RTEMS documentation*, release 6.3 (Classic API Guide, rate monotonic manager).
- [FPRIME-UM] NASA JPL, *F´ User Manual* (rate groups, Health component).
- [PATHFINDER] Jones, M., "What really happened on Mars?", 1997, reporting G. Reeves of JPL.
- [P10] Holzmann, G. J., "The Power of Ten — Rules for Developing Safety Critical Code".
- Further reading (closed, nothing drawn): [LL73] Liu, C. L. and Layland, J. W., *Journal of the ACM* 20(1), 1973.
- From this series: S4, *Attitude Determination and Control*.
