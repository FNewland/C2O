# Chapter 7 — On-Board Time

A spacecraft needs to know what time it is for three reasons: to stamp every report so the ground can place it in the archive, to execute commands at the moment the ground planned, and to run anything that depends on where the spacecraft is, from the attitude reference to the ground-station visibility of an onboard pass prediction. None of the three can use the ground's clock directly. The on-board software keeps its own, from an oscillator that drifts, a counter that may restart, and occasional corrections from the ground or from a GPS receiver. This chapter designs that function for EOSAT-1: the time code and its epoch, the drift budget and the correction cadence it implies, the correlation the ground must perform, GPS discipline and holdover, and the time-based schedule of service 11 with its behaviour when the clock jumps. O1 Chapter 3 teaches the operator's side, reading a time report and deciding whether to correct the clock. This chapter is about building the thing the operator reads.

## Learning outcomes

By the end of this chapter you will be able to:

1. Design the on-board time function: oscillator, CUC counter, epoch and time stamping.
2. Compute drift, correlation error and synchronisation cadence for a given oscillator.
3. Implement time setting (S9), GPS discipline and holdover, with events on jumps.
4. Implement time-based scheduling (S11) and analyse its failure modes.

---

## 7.1 Clocks on board and on the ground

EOSAT-1's operations involve two clocks that can disagree (`manual/12_time_and_clocks.md` §1–2). Ground time is UTC as held by the ground segment's reference, disciplined to GPS or NTP. On-board time is the OBC's own count of seconds since the mission epoch, kept by the computer's oscillator. Mission elapsed time is derived on the ground from ground time and is never an on-board quantity. The software rules that follow are short and absolute: the spacecraft stamps every packet it emits with on-board time, and the ground works in ground time everywhere else. The simulator enforces the first rule at the packet builder: `TMBuilder._pack_tm` has no untimestamped path, and omitting a time means "read the on-board clock" (`tm_builder.py`).

The on-board clock is a counter driven by an oscillator. In EOSAT-1 the oscillator is modelled as a temperature-compensated crystal (TCXO) with a fractional frequency error $y$ drawn once per run from a normal distribution with mean 12 ppm and standard deviation 4 ppm, and a failure mode at 500 ppm (`subsystems/obdh.yaml`). The counter advances each cycle by $\Delta t\,(1 + y)$ while free-running. When GPS-disciplined, it is held to true time.

The configuration and the subsystem manual disagree on the size of the drift: `manual/04_obdh.md` §8.1 says the clock drifts less than 1 ms per day, while `obdh.yaml` gives 12 ppm, about one second per day. The series baseline takes the configuration value and records the manual statement as a documented mismatch [EOSAT1_SERIES_BASELINE]. Twelve ppm is a plausible figure for a TCXO without ovenisation; 1 ms per day would need an oscillator better than 0.012 ppm, a stability that crystal oscillators reach only inside an oven.

*[Source: sim/configs/eosat1/subsystems/obdh.yaml; manual/12_time_and_clocks.md §1–5; manual/04_obdh.md §8.1; books/kit/EOSAT1_SERIES_BASELINE.md (Avionics)]*

---

## 7.2 The CUC and its epoch

### 7.2.1 Coarse and fine fields, P-field

On-board time travels in the CCSDS unsegmented time code (CUC) [CCSDS-301]. A CUC is a binary count of seconds since an epoch (the coarse time, one to four octets in the basic code) followed by a binary fraction of a second (the fine time, zero to three octets). A preamble field, the P-field, says how many octets of each are present and which epoch applies. Its first octet has an extension flag (bit 0), a three-bit time code identification (001 for the CCSDS epoch of 1958 January 1 TAI, a level 1 code; 010 for an agency-defined epoch, level 2), two bits giving the number of coarse octets minus one and two bits giving the number of fine octets [CCSDS-301 §3.2].

EOSAT-1 uses four coarse and two fine octets on an agency-defined epoch, so its P-field would be 0 010 11 10 = 0x2E. The P-field is implicit: it is fixed by the mission's tailoring and never transmitted, so every EOSAT-1 time field is exactly six octets (`ecss_packet.CucTime.pack`). Figure 7.1 shows the layout and where the time sits in the telemetry secondary header.

![Figure 7.1](figures/out/fig_s7_07_1_cuc.png)

**Figure 7.1** — The EOSAT-1 CUC: implicit P-field 0x2E, four-octet coarse and two-octet fine fields in octets 3–8 of the TM secondary header, with a worked example.

*[Source: CCSDS 301.0-B-4 §3.2; smo_common/protocol/ecss_packet.py; analysis/ch07_clock_budget.py (WE7.2)]*

### 7.2.2 Worked example WE7.2: resolution, an encoded instant, and roll-over

**Inputs.** Two fine octets, four coarse octets (`ecss_packet.py`); epoch `time_epoch: "2000-01-01T12:00:00"` (`mission.yaml`).

**Method.** The fine resolution is one unit of the 16-bit fraction; the coarse range is $2^{32}$ seconds from the epoch. For an example instant, 2027-03-15T09:30:00.250 UTC, the coarse value is the whole seconds since the epoch and the fine value is the fraction times 65 536.

**Result.**

$$\delta t = 2^{-16}\ \mathrm{s} = 15.259\ \mu\mathrm{s}, \qquad T_{roll} = 2^{32}\ \mathrm{s} = 136.10\ \mathrm{years}.$$

The coarse counter rolls over on 2136-02-07. The example instant encodes as coarse 858 375 000, fine 16 384 (0.25 × 65 536), octets `33 29 C3 58 40 00`.

**Check.** The simulator's `CucTime.from_datetime` returns the same pair. $2^{32}/(365.25 \times 86\,400) = 136.10$ Julian years after 2000, the date found by direct addition. A third fine octet would give 59.6 ns resolution, unnecessary for a computer whose clock drifts by 12 µs every second.

No EOSAT-1 software will see the roll-over. The design rule behind checking it is general, though: every counter that carries time must be shown either never to wrap within the mission or to be handled correctly when it does. The 14-bit packet sequence count wraps every 1.98 h (Chapter 5), the 8-bit frame counts every 256 frames, and the CUC coarse count after 136 years; only the last can be ignored.

### 7.2.3 Which time scale is the count in?

The epoch line in `mission.yaml` is called J2000 and is set to 2000-01-01T12:00:00 UTC. Those are two different instants. J2000.0, the astronomical epoch, is 2000 January 1, 12:00:00 Terrestrial Time (TT). TT runs 32.184 s ahead of International Atomic Time (TAI), and on that date TAI was 32 s ahead of UTC, so J2000.0 was 11:58:55.816 UTC, 64.184 s before the mission's epoch. Nothing on board breaks because of the label. It matters where the time is used against ephemerides, as the attitude and orbit software of S4 and S5 does: a reference vector computed at "J2000 + t" in TT and compared with a measurement stamped "epoch + t" in UTC carries a 64.184 s error, 488 km along the orbit at 7.61 km/s.

The second question is what the coarse count counts. A CUC is defined as a count of seconds, and seconds are SI seconds. UTC is not a uniform count: since the epoch, five leap seconds have been inserted (at the ends of 2005, 2008, June 2012, June 2015 and 2016), taking TAI − UTC from 32 s to 37 s [IERS-LS]. The simulator converts between CUC and UTC by adding a Python `timedelta` to the epoch, which ignores leap seconds. The ground sets the on-board clock with the same arithmetic. The result is self-consistent (the spacecraft's count and the ground's conversion agree), but the count is a UTC reading expressed as seconds, and the number of SI seconds between the epoch and today is five more than the difference of the two counts. An interval computed across a leap second (the duration of a long burn or a dwell spanning New Year 2017) is wrong by one second.

The fix is a declaration. The tailoring must name the time scale of the CUC count (TAI is the usual choice, because it is uniform and GPS time is a fixed 19 s offset from it), state the epoch in that scale, and keep the conversion to UTC, with its leap-second table, in exactly one ground function. This is design-review finding S7-DR-17. The analysis behind it is in `analysis/ch07_clock_budget.py` (`leap`), which reads the leap-second table of IERS Bulletin C.

*[Source: IERS Bulletin C, Leap_Second.dat (updated through Bulletin 72, July 2026); CCSDS 301.0-B-4 §3.2; sim/configs/eosat1/mission.yaml; analysis/ch07_clock_budget.py]*

---

## 7.3 Drift and its budget

### 7.3.1 The clock error model

Let $x(t)$ be the on-board clock error, on-board time minus true time, at true time $t$ after a correction at $t_0$. For an oscillator with a constant fractional frequency offset $y$ and a linear ageing rate $D$,

$$x(t) = x_0 + y\,(t - t_0) + \tfrac{1}{2} D\,(t - t_0)^2 ,$$

where $x_0$ is the residual error of the correction. For a TCXO over days, $y$ dominates; the ageing term of a crystal is small over a few days and is neglected here against 12 ppm. The model the simulator integrates is the linear term alone: $x$ grows by $y\,\Delta t$ each cycle while the clock free-runs (`manual/12_time_and_clocks.md` §5).

The correction cadence follows by inverting the linear model. To keep $|x| \le \varepsilon$, the clock must be corrected at intervals no longer than

$$T_{sync} = \frac{\varepsilon - |x_0|}{|y|} .$$

### 7.3.2 Worked example WE7.1: drift budget

**Inputs.** $y$ nominal 12.0 ppm, unit-to-unit standard deviation 4.0 ppm, failed oscillator 500 ppm (`obdh.yaml`); the 1 s correction threshold of procedure NOM-008 (via O1 Chapter 3); $x_0 = 0$.

**Method.** Daily drift is $y \times 86\,400$ s. The design case is the +3σ unit, $y = 12 + 3 \times 4 = 24$ ppm. The time to reach a threshold is $\varepsilon / y$.

**Result.** Table 7.1.

**Table 7.1** — Clock drift budget for EOSAT-1.

| Case | $y$ (ppm) | Drift (s/day) | Time to 1 s | Time to 0.1 s | Error after 7 days (s) |
|---|---|---|---|---|---|
| Nominal | 12 | 1.037 | 23.1 h | 2.31 h | 7.26 |
| +3σ unit | 24 | 2.074 | 11.57 h | 1.16 h | 14.52 |
| −3σ unit | 0 | 0.000 | — | — | 0 |
| Failed oscillator | 500 | 43.2 | 33.3 min | — | — |

*[Source: analysis/ch07_clock_budget.py (WE7.1); NUMBERS.md H3a–H3d]*

**Checks.** The nominal figure equals H3a (1.037 s/day) and the obdh.yaml comment ("about 1 s/day"); the +3σ figure equals H3b; 23.1 h is $24/1.037$, so the threshold is reached in just under a day; the failed oscillator's 43.2 s/day matches O1's "about 43 s/day". As a limiting case, the −3σ unit happens to have zero offset with these numbers, which is why the drift band in Figure 7.2 touches the axis.

The budget sets the NOM-008 cadence: a sync once a day keeps the nominal unit inside 1 s with a little margin and lets a +3σ unit reach 2.074 s by the next sync. A once-per-shift sync (every 8 h) holds even the +3σ unit to 0.69 s. Requirements on time accuracy in the 0.1 s class, which an imaging payload might impose for geolocation (at the 7.04 km/s ground-track speed, 0.1 s is 704 m along track), cannot be met by ground sets at any practical pass cadence: a +3σ unit crosses 0.1 s in 1.16 h, under one orbit. Such a requirement leads straight to GPS discipline (§7.5).

![Figure 7.2](figures/out/fig_s7_07_2_offset.png)

**Figure 7.2** — On-board clock error over a week: daily ground sets, a missed set, GPS discipline from day 4, loss of the fix at day 5.2 (holdover) and re-acquisition at day 6. The band is the ±3σ unit spread; the dashed line is the 1 s threshold shared by NOM-008 and the S5 clock-jump event.

*[Source: obdh.yaml; figures/scripts/fig_s7_07_2_offset.py]*

---

## 7.4 Setting and correlating time (S9)

### 7.4.1 The time-management service on EOSAT-1

PUS-C service 9 defines a request to set the rate at which time reports are generated, TC[9,1], and the time report itself, TM[9,2] for a CUC [ECSS-PUS]. It defines no request to set the on-board time, because in the standard's model the ground correlates on-board time with UTC and leaves the on-board clock alone. EOSAT-1 adds two mission subtypes: TC[9,128] SET_TIME, with a four-octet coarse value and an optional two-octet fine value, and TC[9,129] REQUEST_TIME, answered by a TM[9,2] carrying the six-octet CUC (`service_dispatch._handle_s9`).

Setting the clock is a design choice with consequences, and the standard's preference for correlation over correction has reasons:

- every set is a step in on-board time, which every time-dependent function must survive (§7.6.2 for S11, §7.5 for AOCS);
- every set changes the meaning of timestamps already in the stores, which were stamped on the old scale and must be corrected on the ground with the correlation in force when they were stamped;
- a set is only as accurate as the ground's knowledge of the delay between computing the value and the spacecraft applying it.

A CubeSat sets its clock anyway, because its operators read raw on-board time on displays and in plans, and a clock that drifts by days over a mission is unusable for that. EOSAT-1 limits the damage: every set raises an event carrying the signed jump, `OBC_TIME_SET` (0x030C), when the jump exceeds 1 s (`clock_jump_event_threshold_s`); the TM[9,2] report and the housekeeping parameter 0x0309 give two independent views of the clock; and `time_ref` (0x0A13) says where the time came from: NONE, GROUND, GPS or HOLDOVER.

### 7.4.2 The correlation error budget

The ground estimates the clock error from a time report. The report carries $T_{ob}$, the on-board time at which the packet was generated. The ground records $t_{rx}$, the UTC at which the frame containing it finished arriving. The true generation time is

$$t_{gen} = t_{rx} - \tau - d ,$$

where $\tau$ is the one-way light time and $d$ the on-board delay between generating the packet and the end of its frame leaving the antenna. The clock error is $x = T_{ob} - t_{gen}$, and its uncertainty is the uncertainty of $\tau + d$.

Table 7.2 lists the terms for EOSAT-1.

**Table 7.2** — Terms of the time-correlation error for a TM[9,2] report.

| Term | Value | Treatment |
|---|---|---|
| CUC quantisation | 15.259 µs | Negligible |
| Light time, nadir to 5° elevation | 1.711 to 7.044 ms (slant range 2111.7 km) | Computed from the orbit at $t_{rx}$; residual well under 1 ms |
| Frame transmission at the rung | 10.232 s SAFE, 0.6395 s LOW, 0.0799 s HIGH | Known; subtract one frame period |
| Queueing behind other packets | 0 to one frame period or more | Unknown per report: the dominant term |

*[Source: analysis/ch07_clock_budget.py (`corr`); analysis/ch05_link_overheads.py (frame periods)]*

The light time is the term a textbook calculation dwells on, and it is the smallest that matters: its full variation over a pass is 5.333 ms. The term that dominates is queueing. A time report generated while three housekeeping packets wait for a frame may leave a frame later than one generated into an empty queue. At LOW one frame is 0.64 s, so a single report bounds the clock error to a window about 0.64 s wide; at SAFE the window is 10 s wide, and correlation to better than the 1 s threshold is impossible from one report. Three remedies are available to the software:

1. *Many reports, minimum delay.* Take the minimum of $(t_{rx} - T_{ob})$ over many reports in a pass: the report that waited least gives the tightest bound, and with a dozen reports at LOW the result approaches the frame-transmission term alone.
2. *Priority.* Put the time report at the head of the real-time queue, so its queueing delay is zero by construction.
3. *Frame-based correlation.* Latch the on-board clock when a known frame's ASM leaves the transmitter (the FPGA can do this in hardware, Chapter 12), and report the latched value with the frame's counter. The delay $d$ is then known to within a bit period. This is the method of the CCSDS time-correlation practice and of most science missions.

EOSAT-1 does none of these at present. Its software does the first two cheaply, and the third would need one FPGA register and one housekeeping parameter. Problem 7.7 works a correlation by hand.

### 7.4.3 Clock-step events

Every step of the on-board clock should be visible on the ground, with its size and sign. The simulator raises `OBC_TIME_SET` for a ground set and `OBC_TIME_SYNC` (0x030D) for a GPS sync, each with text of the form "jump +12.345s, time_ref=GROUND", and suppresses steps below 1 s so that a routine resync of a healthy clock does not fill the event log. The suppression is applied in the dispatcher's helper for commanded steps. The automatic re-acquisition of GPS discipline after a holdover (§7.5) raises its event from inside the OBDH model through a different path, without the threshold, so a 0.2 s re-acquisition step is reported and a 0.2 s ground set is not. The inconsistency is minor; Finding S7-DR-16 records it with the more serious one below.

---

## 7.5 GPS discipline and holdover

A GPS receiver provides time traceable to GPS time, and with its pulse-per-second output the computer can align its counter to the receiver's second. EOSAT-1 implements this as a mode of the OBDH clock: the command OBC_GPS_TIME_SYNC (S8 function 80) requires a 3D fix (`aocs.gps_fix` ≥ 2), sets the clock to true time, sets `time_ref` to GPS and restarts `time_since_sync_s` (`manual/12_time_and_clocks.md` §6). While the fix holds, the simulator holds the clock exactly to true time every cycle, so no drift accumulates. When the fix is lost, `time_ref` becomes HOLDOVER, event `OBC_TIME_REF_LOST` (0x030E) is raised, and the clock free-runs from where it was. When the fix returns, the model re-disciplines automatically, steps the clock to true time, raises `OBC_TIME_SYNC` with the jump, and returns `time_ref` to GPS.

Three design points follow, two of which the simulator handles and one it does not.

**Holdover duration.** In holdover the clock drifts at its free-running rate, so the holdover time before an error bound is reached is the $T_{sync}$ of §7.3: 11.57 h for 1 s and 1.16 h for 0.1 s with a +3σ unit. A GPS outage of an orbit, typical when a receiver loses lock in a slew or is power-cycled by load shedding, costs at most 0.14 s of error in the design case (94.49 min at 24 ppm). A real disciplined oscillator does better than the free-running figure in holdover, because the discipline loop has measured and removed most of $y$; the simulator's model, which reverts to the full drawn drift, is conservative.

**Re-acquisition step.** At re-acquisition the clock steps by the holdover error. Any function that integrates over time or compares a stored time with the present one sees the step. The simulator protects AOCS against large steps: a commanded GPS sync whose jump exceeds 5 s forces AOCS to SAFE_BOOT, because the attitude reference was propagated against a clock that has just moved (`service_dispatch.py`, function 80 handler). The automatic re-acquisition in `obdh_basic._propagate_clock` steps the clock with no such guard. A spacecraft whose GPS was off for a day (a +3σ unit then 2.07 s out) re-acquires inside the guard; one whose clock was never synced after a reboot, and whose GPS then acquires a fix, steps by some 27 years with no AOCS protection at all. The guard also reports itself with event identifier 0x020F, which the event catalogue defines as AOCS_MODE_RESTORED with informative severity; the forced transition to SAFE_BOOT is raised with high severity under that identifier. Both are part of S7-DR-16. The repair is to put every clock step, commanded or autonomous, through one function that applies the event threshold, the AOCS guard and a single, catalogued event.

**Slewing versus stepping.** A flight design would usually remove a small error by slewing, running the counter slightly fast or slow until the error is gone, rather than by stepping. A slew keeps on-board time monotonic and continuous, which every time-dependent function prefers; a step is reserved for errors too large to slew in reasonable time. At a slew rate of 100 ppm, a 1 s error takes 2.8 h to remove. The simulator steps in every case, which is simpler to teach and to observe.

---

## 7.6 Time-based scheduling (S11)

### 7.6.1 Insert, delete, reset, report

Service 11 lets the ground load telecommands for execution at a future on-board time. The standard defines requests to enable and disable the schedule's execution, to reset the schedule, to insert activities, to delete them, to time-shift them and to report them [ECSS-PUS]. EOSAT-1 implements TC[11,1] enable, TC[11,2] disable, TC[11,3] reset (disable and delete all, as the standard specifies), TC[11,4] insert, TC[11,5] delete one activity by its handle, and TC[11,16] detailed report answered by TM[11,10]; an insertion is acknowledged with the mission report TM[11,128] carrying the handle (`service_dispatch._handle_s11`, `tc_scheduler.py`). Figure 7.3 shows the schedule as the simulator implements it.

![Figure 7.3](figures/out/fig_s7_07_3_s11.png)

**Figure 7.3** — The EOSAT-1 S11 schedule: two execution states, the requests that change them, the release rule, and the release pattern under clock steps found in §7.6.2.

*[Source: smo_simulator/tc_scheduler.py; service_dispatch.py `_handle_s11`; analysis/ch07_clock_budget.py (`steps`)]*

The design review needs to know three properties of the implementation.

- **The time tag is whole seconds.** The insert request carries a 32-bit coarse CUC and no fine field (`tc_catalog.yaml` SCHEDULE_TC `exec_time_cuc: uint32`), and the scheduler stores it as an integer. Release happens on the first processing cycle at which the integer on-board second is at least the tag, so an activity executes between 0 and 1 s after its tag, plus the cycle quantisation of up to 1 s at 1 Hz. For EOSAT-1's activities (payload captures, pass set-ups, burns sequenced by OBCP) that is adequate. For an imaging payload that must open its shutter at a geolocated instant to better than 0.1 s, it is not.
- **The capacity is not enforced.** `mcs/pus_services.yaml` declares `max_commands: 256`, but the scheduler accepts every insertion: a test inserting 300 activities stored all 300. A flight scheduler has a fixed table in memory and must refuse the 257th insertion with a failure report.
- **Due activities are released in insertion order.** The scheduler collects every activity whose tag has passed by iterating its dictionary, which preserves insertion order, and dispatches them in that order. When several activities fall due in one cycle (the same tag, or several tags passed at once after a forward clock step), they execute in the order the ground loaded them, regardless of their tags.

### 7.6.2 Execution semantics and clock steps

Each property becomes a failure mode when the clock moves. The test in `analysis/ch07_clock_budget.py` loads three activities A, B and C due 2, 3 and 4 s after a reference time, inserted in the order C, A, B, and drives the simulator's own `TCScheduler` with three clock histories:

- with no step, A, B and C execute at +2, +3 and +4 s;
- with a forward step of 5 s in the first cycle, all three execute in that cycle, in the order C, A, B;
- with a backward step of 5 s, each executes 5 s late, and nothing executes twice.

The backward step is benign for S11, because the schedule removes an activity when it releases it. The forward step is the dangerous one. A sequence that relies on order (power a unit, wait, command it) arrives as one burst in the wrong order. On EOSAT-1 that sequence would be refused by the power gate (Chapter 6) and the operator would see failures; on a spacecraft without that gate the command would go to an unpowered unit or, worse, a heater would be switched off before the unit it protected.

The standard's remedy for a known clock step is the time-shift request, which moves every scheduled activity by the same amount so the schedule stays aligned with the events it was planned around; EOSAT-1 does not implement it. The software remedies are three: release due activities in tag order (a sort of the due list, a one-line change); give the schedule an expiry window, so that an activity overdue by more than a set time is deleted with an event instead of executed; and refuse or flag clock steps larger than a threshold while the schedule is enabled. These, with the capacity check and an optional fine field in the tag, form finding S7-DR-15.

### 7.6.3 Worked example WE7.3: the missed NOM-008

**Inputs.** A +3σ oscillator, $y = 24$ ppm (`obdh.yaml`); a correlation taken at a pass when the clock was set exactly; an activity planned for a true time three days later, its tag computed by the MCS with the correlation from that pass (`manual/12_time_and_clocks.md` §10); NOM-008 then missed for three days.

**Method.** By the time of execution the clock has gained $x = y\,t = 3 \times 2.074 = 6.22$ s. The schedule fires on on-board time, so the activity executes when the on-board clock reaches the tag, which happens $x$ seconds of true time early. Second route: the simulator's `TCScheduler` is driven tick by tick with the clock law of `obdh_basic` ($T_{ob} \mathrel{+}= \Delta t\,(1+y)$) over the last 40 s before the planned time.

**Result.** The activity executes 6.22 s early (closed form). The tick-by-tick route gives 6.0 s, the difference being the whole-second tag and the 1 s cycle.

**Check.** The two routes agree within the 1 s quantisation. The sign agrees with the rule of O1 Chapter 3 and of the time manual: a fast clock fires early. As a limiting case, with $y = 0$ the offset is zero.

The example teaches the planner's rule (sync before the plan matters) and the software designer's: the schedule has no way to know its clock is wrong, and nothing in S11 can protect against it. The protection is on the ground, in the time since the last sync (`time_since_sync_s`, 0x0A14, yellow at 12 h and red at 24 h on the ground displays), which the MCS should check before uplinking a schedule.

---

## 7.7 Reboot and time

The boot loader resets EOSAT-1's clock. After a reboot the clock reads CUC 0, the epoch; `time_ref` is NONE; `time_since_sync_s` reads 0xFFFFFFFF (never synced); and booting the application does not restore the time (`manual/12_time_and_clocks.md` §8). SET_TIME is not in the boot-loader command set, so the clock can only be set once the application runs. A clock reading a date in January 2000 therefore means an unsynced computer.

The design is simple to teach and wrong for flight, for three reasons.

1. *Every packet stamped between the reboot and the next set is stamped in 2000.* Stored housekeeping from that interval cannot be placed on the ground's time line except by matching sequence counts, and the events that describe the reboot itself are the ones most likely to be needed.
2. *Time-based functions see a step of decades.* A time-tagged command computed by the ground from UTC lies about 27 years in the future of a clock that reads near zero (26.92 years for a tag in December 2026). It never fires until the clock is set. When the clock is set, every activity whose tag passed during the outage is overdue at once and is released in the first cycle, in insertion order (§7.6.2).
3. *The simulator keeps the schedule across the reboot.* The S11 table lives in the engine and is not cleared or suspended when the OBC model reboots. A real computer's schedule in RAM would be lost with the application; one held in non-volatile memory would survive, with the same overdue burst at the next set.

Flight designs avoid this with a time base that survives a reset. The usual arrangements are a real-time counter in the FPGA or in battery-backed logic that keeps counting through a processor reset, from which the boot loader reads the time; or a copy of the last known on-board time written to non-volatile memory every few seconds, restored at boot with a flag that says it is approximate. With a counter that keeps running at the oscillator's +3σ rate through a three-orbit outage, the error at restart is 0.41 s. Either arrangement keeps time monotonic across a reset, which is what the ground's archive and the on-board scheduler need. The schedule itself should be suspended (disabled with an event) at boot, so that the ground decides, after checking the clock, whether the overdue activities still make sense. Together these form finding S7-DR-18.

---

## 7.8 Design-review findings from this chapter

Table 7.3 lists the findings of this chapter under their volume identifiers; Appendix F places them in the register with the other chapters' findings.

**Table 7.3** — Design-review findings, Chapter 7.

| ID | Finding | Evidence | Options |
|---|---|---|---|
| S7-DR-15 | S11: whole-second tags; capacity of 256 not enforced (300 accepted); due activities released in insertion order; no time-shift or expiry | §7.6.1–7.6.2; `tc_scheduler.py` | Sort the due list by tag; enforce the capacity; add an expiry window with an event; optionally a fine field and the time-shift request |
| S7-DR-16 | Autonomous GPS re-acquisition steps the clock without the AOCS guard or the event threshold; the guard's event reuses 0x020F (catalogued AOCS_MODE_RESTORED, informative) | §7.4.3, §7.5 | One clock-step function for all paths; a dedicated catalogued event for the forced SAFE_BOOT |
| S7-DR-17 | Wire epoch labelled J2000 is 12:00 UTC (64.184 s after J2000.0 TT); CUC arithmetic ignores the 5 leap seconds since the epoch | §7.2.3; IERS Bulletin C | Declare the time scale (TAI recommended) and epoch in the tailoring; one ground conversion function with the leap-second table |
| S7-DR-18 | Reboot resets the clock to the epoch; the schedule survives the reboot and fires overdue activities in a burst at the next set | §7.7 | Reset-surviving time base (FPGA counter or saved time); suspend S11 at boot |

---

## Summary

EOSAT-1 keeps on-board time as a six-octet CUC (four coarse, two fine octets, implicit P-field 0x2E) counting from an agency epoch, with a resolution of 15.259 µs and a roll-over in 2136. Its 12 ± 4 ppm oscillator drifts 1.037 s per day nominally and 2.074 s per day at +3σ, so a daily ground set holds the clock near the 1 s threshold and anything tighter needs GPS discipline. Correlating on-board time with UTC is limited by the unknown queueing delay of the time report, a frame period wide at LOW and ten seconds at SAFE, which priority, minimum-delay selection or frame-based latching remove. The time-based schedule fires on on-board time: a fast clock fires early (6.22 s after three days at +3σ), and a forward clock step releases every overdue activity at once in the order it was loaded. Four findings go to the design review: the S11 release order and capacity, the unguarded autonomous clock step, the undeclared time scale and epoch, and the reset of time at reboot with a schedule that survives it.

---

## Problems

**7.1** What synchronisation cadence keeps the EOSAT-1 clock within 0.1 s for the nominal unit and for the +3σ unit, with ground sets of zero residual error?

**7.2** Explain why resetting the clock to the epoch on reboot is a training simplification. If the OBC had a counter that kept running through a reset at the +3σ rate, what would the clock error be after an outage of three orbits?

**7.3** How long can EOSAT-1 stay in GPS holdover before its clock error reaches 1 s, nominally and at +3σ?

**7.4** Design the S5 event for a clock step: identifier, severity, fields. How many octets is the event report if its auxiliary text is "OBC clock set by ground (S9,128): jump +12.345s, time_ref=GROUND"?

**7.5** After a reboot the clock reads close to CUC 0. The ground computes a time tag from UTC for an activity on 2026-12-01 and uplinks it without setting the clock first. When does the activity fire?

**7.6** The clock is stepped back by 5 s while an enabled schedule holds an activity due 3 s after the instant of the step. When, after the step, does it execute? What happens to an activity that executed 2 s before the step?

**7.7** A TM[9,2] report carries $T_{ob}$ = 858 375 000.250. The ground station receives the end of its frame 0.850 s earlier on the UTC scale, expressed in the same count, at 5° elevation, on the LOW rung. Assume the packet waited at most one frame period in the queue. Bound the clock error.

**7.8** A burn starts at 2016-12-31T23:59:30 UTC and ends at 2017-01-01T00:00:30 UTC. What duration does the simulator's CUC arithmetic give, and what is the true duration in SI seconds?

---

## Answers

**7.1** Nominal: every 2.31 h; +3σ: every 1.16 h.

**7.2** A real computer keeps time across a reset, or restores it, so its packets stay on one time line and its schedule sees no step. 3 × 94.49 min at 24 ppm gives 0.41 s.

**7.3** 23.1 h nominally, 11.57 h at +3σ.

**7.4** For example: a dedicated identifier per source (ground set, GPS sync, re-acquisition), medium severity, with signed jump in µs (int32), new `time_ref` (u8) and the old coarse time (u32) as fixed fields. With the 64-octet text: 6 + 9 + 2 + 1 + 4 + 1 + 64 + 2 = 89 octets.

**7.5** After about 26.9 years of on-board time, unless the clock is set first, in which case it fires in the first cycle after the set.

**7.6** 8 s after the step (3 s plus the 5 s step). The activity that executed 2 s before the step has been removed from the schedule and does not execute again.

**7.7** $\tau$ = 7.044 ms; $d$ between one and two frame periods, 0.6395 to 1.279 s. $x = 0.850 + \tau + d$, between 1.497 s and 2.136 s, i.e. 1.816 ± 0.320 s: the clock is fast.

**7.8** The naive count gives 60 s; the true duration is 61 SI seconds, because a leap second was inserted at the end of 2016.

---

## References

- [CCSDS-301] CCSDS, *Time Code Formats*, CCSDS 301.0-B-4, Blue Book, November 2010.
- [ECSS-PUS] ECSS, *Telemetry and telecommand packet utilization*, ECSS-E-ST-70-41C, 15 April 2016.
- [IERS-LS] IERS Earth Orientation Centre, *Leap_Second.dat* (TAI − UTC history), updated through IERS Bulletin C 72, July 2026, https://hpiers.obspm.fr/iers/bul/bulc/Leap_Second.dat.
- [EOSAT1_SERIES_BASELINE] Editor, *EOSAT-1 series baseline*, books/kit/EOSAT1_SERIES_BASELINE.md, 1 December 2026.
- *Spacecraft Mission Operations* (O1), Chapter 3 §3.6, for time correlation and NOM-008 from the operator's side.
