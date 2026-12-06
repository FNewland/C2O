# Chapter 8 — Planning and Scheduling

> **Recommended background.** ECSS-E-ST-70C (Ground systems and operations), clause 5.8.2.3 (mission planning); ECSS-E-ST-70-41C, services 11 (time-based scheduling) and 18 (on-board control procedures); NASA, *State-of-the-Art of Small Spacecraft Technology*, Chapter 11 (Ground Data Systems and Mission Operations). This chapter builds on the operations timeline and data-volume analysis of *Concurrent Spacecraft Design* Chapter 17 §17.2 and §17.4, on time management and on-board scheduling in Chapter 3, and on the procedures and their on-board forms in Chapter 7. Pass and eclipse predictions are the products of flight dynamics (Chapter 9); station bookings are the subject of Chapter 10.

A low-orbit spacecraft spends most of its time out of contact, and almost everything it does useful happens then. Planning is the work of deciding, days to minutes ahead, what the spacecraft will do, when, with which resources and through which station, and of turning that decision into commands the spacecraft can execute on its own. This chapter covers the three planning horizons, the activities and resources a planner models, the pass plan, the on-board mechanisms that carry the plan through loss of signal, the checks a plan must pass before it is uplinked, and the daily cycle that ties them together. EOSAT-1's planning tool and configuration supply the numbers.

## Learning objectives

By the end of this chapter, you will be able to:

1. Distinguish long-, medium- and short-term planning by horizon, inputs, outputs and decision-maker
2. Model a spacecraft activity by its duration, resource use, timing constraints and conflicts, and check a sequence of activities against power, data and thermal limits
3. Construct a pass plan for a given contact and calculate the data it can return at each rate of the telemetry ladder
4. Select between live commanding, time-tagged commands and an on-board control procedure for a planned activity, and state what each loses
5. Validate a plan before uplink and verify the on-board schedule after it
6. Describe the daily planning cycle of a small mission and the triggers for replanning

Vendor products and software are named in this chapter as representative examples; no endorsement is implied.

---

## 8.1 Why operations are planned

EOSAT-1 sees at least one of its five ground stations for about 23 % of the time (counting overlapping passes once), in passes that last 7.5 minutes on average (Table 8.1). The other three quarters of the time it is on its own: imaging, recording, managing momentum, entering and leaving eclipse. Nobody watches it do these things, so whatever it does must have been decided, checked and loaded in advance.

Three scarcities drive the planning problem.

- **Contact time.** Every command, every verification and every byte of stored data passes through a few minutes of contact. Contact time is the resource the mission has least of, and the one most often wasted.
- **Spacecraft resources.** Energy, storage, thermal margin, wheel momentum and propellant are finite, and most activities draw on several at once.
- **People.** A small team cannot staff every pass. The plan decides which passes are worked live and which run unattended.

*[Source: ECSS-E-ST-70C §5.8.2.3 (mission planning against end-user requests and space and ground segment constraints; detailed schedules derived, executed and verified)]*
*[URL: https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/]*

**Table 8.1** — EOSAT-1 contact statistics over the 48 h from the mission epoch (20 August 2026, 12:00 UTC), computed with the simulator's propagator, the mission TLE and the five stations' 5° elevation masks (scripts/D3_calc.py).

| Station | Passes per day | Mean pass (min) | Longest pass (min) | Median peak elevation (°) | Passes reaching 10° in 48 h |
|---|---|---|---|---|---|
| Svalbard | 13.0 | 7.8 | 9.2 | 38.9 | 21 of 26 |
| Troll | 11.0 | 7.8 | 9.5 | 23.2 | 18 of 22 |
| Inuvik | 10.5 | 7.4 | 9.2 | 18.8 | 20 of 21 |
| Iqaluit | 9.0 | 6.7 | 9.3 | 18.6 | 13 of 18 |
| O'Higgins | 8.0 | 7.5 | 9.5 | 19.8 | 13 of 16 |
| **All stations** | **51.5** | **7.5** | **9.5** | — | **85 of 103** |

Some passes overlap, because two stations can see the spacecraft at once. Counted once where they overlap, the five stations give about 5.6 hours of contact per day. The median gap between successive contacts is about 33 minutes and the longest about 79 minutes.

---

## 8.2 Planning horizons

Planning happens on three horizons, each with its own inputs, products and decision-maker. Agencies use different names and different boundaries; the structure below is common to most.

**Table 8.2** — The three planning horizons for a small LEO mission.

| | Long-term | Medium-term | Short-term |
|---|---|---|---|
| Horizon | Months to the end of the mission | One to four weeks | The next 24–48 hours |
| Main inputs | Mission objectives, campaign requests, seasons (eclipse, beta angle), propellant and lifetime budgets, station contracts | Target requests, station availability, planned maintenance (software uploads, calibrations), predicted manoeuvres | Latest orbit and pass predictions, spacecraft state, the previous day's results, anomalies |
| Products | Campaign plan, manoeuvre strategy, station contract and booking pattern, calibration calendar | Weekly activity plan, station bookings, maintenance slots | Detailed timeline, pass plans, command schedule for upload |
| Decided by | Mission manager with the science or user lead | Mission planning lead with the Flight Director | Planner on shift, approved by the Flight Director |
| Re-done when | A season, a campaign or the propellant budget changes | Weekly, or when an anomaly removes a capability | Daily, and after any event that invalidates the current plan |

Long-term planning sets the envelope: how many images a month the downlink can support, when the eclipse season will tighten the power budget, how much propellant can be spent on orbit maintenance without eroding the disposal reserve. Medium-term planning books the stations and the maintenance. Short-term planning produces the executable detail, and it is the subject of most of this chapter.

### 8.2.1 The planning cycle

<!-- FIG: The planning cycle as a loop across the three horizons. Long-term (campaigns, seasons, budgets) feeds medium-term (weekly plan, station bookings), which feeds short-term (daily timeline, pass plans, command schedule). Short-term executes on board and produces telemetry, which returns as "plan vs actual" into the next short-term cycle and as trends into medium- and long-term. Side inputs: flight dynamics products (orbit, passes, eclipses), user requests, anomaly reports. Data source: generic; house style. -->

![Figure 8.1](figures/out/fig_b2_08_1_planning_cycle.png)

**Figure 8.1** — The planning cycle. Long-term planning sets campaigns, seasons and budgets; medium-term planning books stations and maintenance; short-term planning produces the daily timeline and command schedule. What the spacecraft actually did returns as "plan versus actual" to the next short-term cycle and as trends to the longer horizons.

The feedback path makes planning a control loop rather than a forecast. Every morning the planner compares what was planned with what happened: which images were taken, which dumps completed, which activities were refused by the spacecraft and why. A plan that keeps failing in the same way is telling the team something about its models.

---

## 8.3 Activities and resource modelling

A planner works with **activities**: units of spacecraft work with a type, a start time, a duration and a set of demands. The activity type describes what every instance of that kind of activity needs; the plan places instances on a timeline.

### 8.3.1 Activity types

Each activity type records, at minimum:

- its **duration**, with a minimum and a maximum;
- its **resource demands**: power, data produced, data downlinked, propellant;
- its **timing constraints**: must it be in contact, in daylight, at a minimum station elevation, a set time before or after something else?
- the **attitude** and **subsystems** it needs;
- the **activities it conflicts with**;
- the **procedure** that executes it, and therefore the command sequence it will place on the spacecraft;
- its **preconditions** in telemetry, so the plan can be checked against the spacecraft's real state.

**Table 8.3** — Principal EOSAT-1 activity types (planner configuration at the baseline commit).

| Activity | Booked duration | Needs contact | Needs daylight | Main constraint | Conflicts with | Procedure |
|---|---|---|---|---|---|---|
| Imaging acquisition | 660 s (630–900 s) | No | Yes | Fine pointing; detector cooled into its imaging band; at most 30 min of imaging per orbit | Software upload, momentum desaturation | NOM-002 |
| Stored-data dump | 360 s (210–900 s) | Yes | No | High-rate tier only above 10° elevation, with antenna deployed and downlink mode on | Imaging, software upload | NOM-003 |
| Gyro calibration | 330 s (300–1800 s) | No | Yes, for the whole 300 s arc | Star tracker valid; spacecraft quiescent | Imaging | COM-003 |
| Housekeeping collection | 60 s | No | No | — | — | NOM-009 |
| Software upload | 1200 s (600–2400 s) | Yes | No | Battery state of charge above 60 % | Imaging, dump | NOM-006 |
| Momentum desaturation | 1800 s (1200–3600 s) | No | No | Not in fine pointing; not while imaging | Imaging, dump | NOM-007 |
| Orbit manoeuvre | 2700 s (2400–3600 s) | Yes | Yes, for the arc | Reservoir warm-up of about 12 min, then a 20 min arc; no firing in eclipse | Imaging, dump, desaturation, calibration | NOM-004 / NOM-013 |

The durations in Table 8.3 cover the whole sequence, which is much longer than its "interesting" part. The imaging acquisition, for example, captures for about 2 minutes, but the activity is booked at 660 s because the sequence first switches on the detector cooler and waits 480 s for the focal plane to reach its imaging temperature, then waits for the attitude control to settle in fine pointing, and only then opens the shutter and captures. EOSAT-1's planning configuration once booked 120 s for the same activity; the conflict checker could not see the overlaps that caused, and planned acquisitions failed on board. The booked duration must cover the whole sequence.

The same lesson applies to the stored-data dump. Its booked 360 s is one 4 MiB image product at the high-rate tier (330 s) plus the time to raise and release the tier either side of it. A dump activity is sized to move exactly one product, so that the plan's arithmetic stays legible: *n* images need *n* dumps.

### 8.3.2 Lead time and restoration

Two timing properties of an activity are easily forgotten. The **lead time** is how long before the event of interest the activity must start: for an EOSAT-1 imaging acquisition it is 587 s, so an activity aimed at a target crossing at 10:00:00 starts at 09:50:13. The **restoration** is what the activity must leave behind: the imaging activity ends by returning the payload to standby (which switches the cooler off) and the attitude control to its nominal mode, because the next activity, a desaturation for example, will be refused if the spacecraft is still in fine pointing. An activity that leaves the spacecraft outside its routine configuration can make the next activity fail.

### 8.3.3 Power

The power model asks whether the battery stays above its floor through the plan. For EOSAT-1 the planner starts from an assumed state of charge (80 % by default) and refuses a plan that takes the battery below 25 %. The orbit-average picture comes from the spacecraft's power-budget closure, summarised in Table 8.4.

**Table 8.4** — EOSAT-1 orbit-average power by operating profile, end of life (simulator power-budget closure tool on the baseline configuration; values as recorded in the book's number log). Two epochs are shown: the worst-generation epoch of the year (solar beta −31.2°, generation 45.1 W) and the epoch of longest eclipse (beta −20.8°, eclipse fraction 0.372, generation 47.0 W).

| Profile | Worst beta: load (W) | Worst beta: margin (W) | Longest eclipse: load (W) | Longest eclipse: margin (W) |
|---|---|---|---|---|
| Quiescent (no payload) | 19.8 | +25.3 | 19.9 | +27.1 |
| Nominal operations | 22.9 | +22.2 | 22.9 | +24.1 |
| Nominal day with imaging | 26.5 | +18.6 | 26.4 | +20.6 |
| Manoeuvre day (one 20 min arc per orbit) | 39.6 | +5.5 | 39.0 | +8.0 |
| Imaging continuously | 46.1 | −1.0 | 46.6 | +0.4 |

EOSAT-1's routine operations are comfortably power-positive: a nominal day with two imaging acquisitions leaves a margin of more than 18 W at the worst point of the year. A manoeuvre day with one 60 W arc on every orbit, the pattern of the disposal campaign, leaves 5.5 W, and the planner already refuses imaging during the arc itself. Continuous imaging, on the other hand, cannot be sustained. The detector cooler and the fine-pointing wheel load roughly double the bus load. At the worst-generation epoch the battery breaks even only if imaging fills no more than about 95 % of each orbit, and the sustainable limit that keeps a 10 % design margin is about 78 %. In practice a tighter limit binds first (§8.3.5).

The planning model is an approximation. A planner's power model is usually simpler than the engineering model: it may use a fixed base load, a fixed array output scaled by the cosine of the beta angle, and an activity power added on top. EOSAT-1's planning tool is deliberately conservative in this way, and its absolute state of charge is lower than the one the engineering closure predicts. The team uses it for what it is good at: the order of constraints, trends across a day, and warnings. The closure claim belongs to the engineering analysis. The same split exists in every mission, and the operator's job is to know which number to trust for which question.

### 8.3.4 Data

The data model tracks two quantities: what is stored on board, and what can be brought down. For EOSAT-1 storage is ample: the payload's mass memory holds 20 000 MB, about 5000 raw images of 4 MiB. The binding constraint is the downlink.

EOSAT-1's downlink is a ladder of three rungs (Chapter 2): a 1 kbit/s safe-mode rung used by the boot loader and in contingencies, a 16 kbit/s routine rung at which the spacecraft normally sits, and a 128 kbit/s high-rate rung used for stored-data dumps. The high-rate rung has to be earned: it requires the antenna to be deployed, the spacecraft in downlink mode, and, by the ground's rule, the station elevation at or above 10°.

With the planner's 20 % allowance for framing and coding overheads, the arithmetic is:

$$t_{\text{image}} = \frac{4 \times 1\,048\,576 \times 8\ \text{bit}}{128\,000\ \text{bit/s} \times 0.8} = 327.7\ \text{s}$$

A pass that reaches 10° spends on average 353 s above that elevation, so it can return about one image at the high rate (4.3 MiB). The same mean pass at the routine rate returns about 0.7 MiB, enough for housekeeping and events but not for imagery. An image dump therefore costs most of a pass, and this one figure shapes EOSAT-1's daily plan.

On-board packet stores have their own behaviour. EOSAT-1's housekeeping store is circular: it overwrites its oldest packets when full and therefore never blocks the plan, but it also means that housekeeping not dumped in time is lost. The event, science and alarm stores are linear: they stop recording when full and raise a flag. Chapter 11 describes the stores and their retrieval.

### 8.3.5 Thermal

Thermal constraints usually enter the plan as duty limits rather than as a full thermal model. EOSAT-1's imaging acquisition carries three: the detector must be inside its imaging band (between −20 °C and −3 °C), imaging may last at most 30 minutes continuously and 30 minutes per orbit, and a cooling interval of 300 s follows. The per-orbit limit is 32 % of a 94.5-minute orbit, well below the roughly 78 % that power alone would allow. The thermal limit therefore binds first, and the plan respects it.

### 8.3.6 Attitude, momentum and propellant

Activities that need a particular attitude compete for it. On EOSAT-1, imaging needs fine pointing, a momentum desaturation cannot run in fine pointing, and the orbit manoeuvre needs a burn-capable mode with the attitude error held below 2°. The planner treats these as conflicts and as required gaps: a desaturation of up to 30 minutes followed by the time to re-acquire fine pointing must clear before an imaging acquisition can start.

Propellant enters at the long-term horizon. EOSAT-1 carries 0.378 kg of iodine for its electric thruster, enough for about 354 m/s of velocity change; the firing hours, the number of firings and the daylight power each arc needs run out before the iodine does. Chapter 9 explains how that budget is divided, and why most of it is a reserve the plan must never touch.

### 8.3.7 Visualising the resources

<!-- FIG: 24-hour resource timeline for the EOSAT-1 "nominal ops day" template. Top band: eclipse arcs (shaded) and contact arcs per station (coloured bars with station initials). Middle: activity bars (imaging ×2, calibration, 8 dumps at every third ≥10° pass, HK collection). Bottom two plots: battery state of charge (%) from the planner and payload store fill (images). Data source: smo-planner run of standard_plans.yaml template nominal_ops_day at the orbit.yaml epoch; mark the planner SoC as "planning model (conservative)". House figure style, greyscale-safe. -->

![Figure 8.2](figures/out/fig_b2_08_2_resource_day.png)

**Figure 8.2** — Resource timeline for one EOSAT-1 routine day. Eclipse and contact arcs are shown at the top, planned activities in the middle, and the planned battery state of charge and stored-image count at the bottom. Each imaging acquisition adds one product to the store; each dump at a high pass removes one while images remain. The planning model's state of charge is conservative and reaches its ceiling late in the day.

---

## 8.4 The pass plan

A pass plan is the short-term plan for one contact: what will be done, by whom, in which order, and what the team will decide at each point. It is the document the Flight Director briefs from before acquisition of signal (AOS) and the one the shift logs against.

### 8.4.1 Contents

A pass plan for EOSAT-1 contains:

- **Pass identification**: station, predicted AOS, time of closest approach, loss of signal (LOS), peak elevation, and the portion above 10°.
- **Objectives**: what must be achieved (for example "dump image product 0412; collect full housekeeping; verify on-board schedule") and what would be nice.
- **Sequence**: the cards to be flown, in order, with the planned start time of each relative to AOS.
- **Uplink**: commands to be sent live, and any time-tagged commands or schedule changes to be loaded.
- **Decision points**: the GO/NO-GO polls, each with its owner.
- **Contingency notes**: what to drop if the pass starts late, which card to go to if the spacecraft is not where expected.
- **Hand-off**: what the next pass, or the next shift, must pick up.

### 8.4.2 Shaping a pass around its geometry

Conditions change through a pass. Near AOS and LOS the elevation is low, the range is long and the link margin is thin; near closest approach the margin is highest. The pass plan places activities accordingly: link acquisition and the start-up checks (NOM-001) early, the high-rate dump around closest approach where the elevation is above 10°, and the release of the high-rate tier and the final housekeeping before the elevation falls again. EOSAT-1's standard plans centre each dump on the pass midpoint, starting three minutes before it.

<!-- FIG: Pass-plan timeline for one EOSAT-1 Svalbard pass of about 9 min reaching about 40° peak elevation. X axis: minutes from AOS. Upper panel: elevation profile with the 5° mask and the 10° high-rate gate marked. Lower panel: Gantt bars: station ready / AOS lock; NOM-001 pass start-up (link check, health, GO poll); HK collection; NOM-003 dump window (raise tier to HIGH, dump one product 330 s, release to LOW) centred on mid-pass; schedule verification; LOS. Data source: a real pass from scripts/D3_calc.py (orbit.yaml TLE, Svalbard, 5° mask) and activity_types.yaml durations. House style. -->

![Figure 8.3](figures/out/fig_b2_08_3_pass_plan.png)

**Figure 8.3** — Pass-plan timeline for a high EOSAT-1 pass over Svalbard. Start-up and housekeeping occupy the low-elevation start of the pass; the high-rate dump of one image product is centred on closest approach, inside the part of the pass above the 10° gate; the high-rate tier is released and the schedule checked before the elevation falls again.

### 8.4.3 Worked example: does the dump fit?

An illustrative Svalbard pass is predicted with AOS at 14:02:10, closest approach at 14:06:45 and LOS at 14:11:20 UTC, and the planner reports that the elevation exceeds 10° from 14:03:20 to 14:10:10, an arc of 410 s. The plan asks for one image dump.

1. The dump activity is 360 s long: 2 s to enter downlink mode, 3 s to raise the tier, 330 s of dump, and the release.
2. Centred on the midpoint (14:06:45) and starting three minutes before it, it would start at 14:03:45 and end at 14:09:45, inside the arc above 10°.
3. The pass start-up card must have declared GO before the dump starts. Starting at AOS, it has 95 s, which is enough for the link check and health review if the station locks promptly.
4. If AOS is late by more than about a minute, the start-up GO slips past 14:03:45. The pass plan's contingency note says what then: start the dump late and accept a partial product, which stays on board for the next pass, rather than stretch the dump past the 10° point.

The plan states the decision before the pass, so that nobody has to invent it during the pass.

### 8.4.4 Unattended passes

Not every pass needs a person. With 51 passes a day, a small team works a handful live and lets the rest run unattended: the spacecraft executes its time-tagged dumps, the station records whatever comes down, and the ground system raises an alarm if a pass returns nothing or returns an out-of-limit value. Chapter 10 discusses station automation. For planning, an unattended pass still has a plan: what will happen, and what would count as failure, is written down before the pass.

---

## 8.5 Turning the plan into commands

The plan reaches the spacecraft in one of three ways: live commands during a pass, time-tagged commands loaded in advance, or on-board control procedures started by a command. Chapter 7 §7.3.4 described the three forms. Here the question is which to use for what.

### 8.5.1 Time-tagged commanding

PUS service 11 lets the ground insert telecommands into an on-board schedule, each with an absolute execution time in on-board time. The insert command, TC[11,4], carries the execution time and the complete telecommand to be released; the spacecraft acknowledges each insert with a handle the ground can use to delete it later. When the time arrives, the stored telecommand is dispatched as if it had just arrived from the ground, and it produces its own verification reports.

Time-tagged commanding is the normal way to execute activities out of contact: imaging, desaturation, and dumps on unattended passes. The planner must manage the risks it carries.

- **Time correlation.** Execution times are in on-board time. If the on-board clock has drifted from UTC and the ground has not corrected for it, every command fires early or late by the drift. Chapter 3 covers time correlation and the clock synchronisation card (NOM-008).
- **No checks.** The on-board schedule executes commands and takes no decisions. Telemetry checks and GO/NO-GO points are dropped on upload, so the sequence must be built so that it is safe if any command in it is refused.
- **No contact, no data.** On EOSAT-1 a stored-data retrieval releases packets at the active downlink rate whether or not a station is listening, and the store is cleared as the packets go. A time-tagged dump that fires outside a pass loses its data. A dump must be time-tagged against the predicted pass, with margin, and the prediction must be current.
- **Stale schedules.** A schedule loaded on Monday for an orbit predicted on Monday may be wrong by Wednesday if the orbit has been updated or a manoeuvre performed. Chapter 9 shows how much a small burn moves the passes.

### 8.5.2 On-board control procedures

When a sequence of commands must run together but out of contact, an on-board control procedure (service 18) is often cleaner than a string of time-tagged commands. The ground loads or selects the procedure, and a single command, which may itself be time-tagged, starts it. EOSAT-1 carries four such procedures at boot, one of which configures the radio for a pass: it energises the transmitter, switches on the power amplifier, sets the rate and enables transmission.

OBCPs and time-tagged commands combine well: time-tag the start of the procedure, and let the procedure handle the relative timing of its steps.

*[Source: ECSS-E-ST-70-01C (Spacecraft on-board control procedures); ECSS-E-ST-70-41C, services 11 and 18]*

### 8.5.3 Live commanding

Everything that needs a decision is commanded live: the first command of a new kind of activity, anything after an anomaly, anything irreversible. Live commanding is also the only way to react to what the telemetry shows. Its cost is contact time, and its risk is pace: a live sequence in a short pass invites hurry.

**Table 8.5** — Choosing how to command a planned activity.

| If the activity … | Prefer | Because |
|---|---|---|
| must happen out of contact and is a single command | Time-tagged command | Simplest; verifiable at the next pass |
| must happen out of contact and is a fixed sequence | OBCP started by a time-tagged command | Keeps relative timing on board; one item to check |
| depends on what the telemetry shows | Live, from a procedure | Only the ground can decide |
| is irreversible or new | Live, with holds | Needs a GO from the Flight Director |
| is a dump on an unattended pass | Time-tagged, against a current pass prediction | Data are lost if it fires outside the pass |

---

## 8.6 Validating and uplinking the plan

A plan is a set of commands that will run without supervision. It is checked before it is loaded and verified after.

### 8.6.1 Checks before uplink

The planning tool checks every activity against the rules of its type and against the other activities. EOSAT-1's planner applies, among others, the following checks:

- **Conflicts**: no two activities that conflict overlap, and required gaps are respected.
- **Contact and daylight**: activities that need contact are inside a pass; activities that need daylight are in sunlight for as long as they need it (the gyro calibration needs 300 s of daylight from its start; the orbit manoeuvre needs daylight through the burn as well as at the activity start).
- **Elevation gate**: dumps at the high-rate tier sit above 10°.
- **Power**: the predicted state of charge stays above the floor.
- **Data**: the store does not exceed its capacity less a 10 % margin; a warning is raised above 80 % use.
- **Thermal and duty**: imaging respects the per-orbit limit.
- **Sequence timing**: each activity's booked duration covers the explicit waits of its command sequence.
- **Preconditions**: the activity's telemetry preconditions are evaluable and, for the next activities, true in the latest telemetry.

The last check is subtler than it looks. A precondition that names a parameter the spacecraft does not report, or compares it in a way the checker cannot evaluate, is reported as "not available" rather than as a failure, and an inattentive planner reads "not available" as "no problem". EOSAT-1's planning configuration records two such cases, in which preconditions named parameters the spacecraft does not report and were therefore never evaluated. A plan check that cannot evaluate a condition must say so loudly.

### 8.6.2 Human review

Automated checks find rule violations but miss a plan that is legal yet pointless or risky: three imaging acquisitions on targets under cloud, a dump booked on a pass that the station has just reported unavailable, a software upload on the last pass before a weekend. The Flight Director, or the planning lead, reviews the plan for intent as well as legality, with the spacecraft engineers' input on anything unusual. The review is recorded.

### 8.6.3 Uplink and verification

After uplink, the team verifies the on-board schedule against the plan. EOSAT-1 answers a schedule report request with the list of stored commands: identity, execution time, and the service and subtype of each command. The pass plan includes a step to request the report after loading and compare it line by line with the plan. The comparison catches inserts that were rejected, commands loaded twice, commands at the wrong time, and stale commands from an earlier plan that should have been deleted.

The schedule is also part of every shift handover (NOM-012): the incoming Flight Director confirms what is stored on board and when it will fire.

### 8.6.4 Plan versions

Ground tools increasingly tie the plan to its execution: Yamcs, for example, lets planned activities (single commands, command stacks or scripts) be placed on a timeline and submitted for execution when due. Whatever the tool, the plan and the record of what was executed must be comparable line by line.

*[Source: Yamcs Server Manual, "Activities"]*


Each uplinked plan has a version, and the operations log records which version is on board. When a plan is changed (an activity added, a dump deleted) the change is a new version, checked again, and the schedule on board is updated by deleting and inserting specific commands rather than by reloading everything, so that the change is traceable.

---

## 8.7 The daily cycle

<!-- FIG: Daily planning cycle for a small LEO mission as a 24-hour clock or horizontal timeline. Morning: overnight passes reviewed (plan vs actual, pass reports, anomalies); flight dynamics delivers updated orbit, pass and eclipse predictions; planner builds the next 24–48 h plan; constraint check; FD review and approval. Midday: uplink on a worked pass, schedule verification. Afternoon/evening: worked passes; unattended passes with automatic monitoring; daily operations report issued; handover. Data source: generic, informed by EOSAT-1 planner horizons (24 h) and report templates; house style. -->

![Figure 8.4](figures/out/fig_b2_08_4_daily_cycle.png)

**Figure 8.4** — A daily planning cycle. The morning reviews what the spacecraft did overnight and receives new flight dynamics products; the planner builds and checks the next plan; the Flight Director approves it; it is uplinked and verified on a worked pass; the rest of the day's passes run worked or unattended; the daily report closes the cycle.

A small mission's day typically runs as follows.

1. **Review.** The first task of the day is to find out what happened overnight. The pass reports and the daily operations report (Chapter 11) show which activities executed, which commands were refused, what data came down, and any alarms. Any surprise starts an anomaly report.
2. **Flight dynamics products.** The flight dynamics position delivers updated orbit, pass and eclipse predictions for at least the next 24 hours (Chapter 9). EOSAT-1's planner computes contacts and imaging opportunities 24 hours ahead and recomputes them regularly.
3. **Build.** The planner starts from the medium-term plan and the standard day, adds the day's requests, and anchors every activity to a real pass or a real sunlit arc. EOSAT-1's standard routine day contains a start-of-shift housekeeping collection, two imaging acquisitions on successive daylight arcs, one gyro calibration, and a stored-data dump on every third pass that reaches 10°, eight in all.
4. **Check and approve.** Automated checks, then the human review of §8.6.2.
5. **Uplink and verify.** On the next worked pass, with the schedule report compared against the plan.
6. **Execute and monitor.** Worked passes follow their pass plans; unattended passes are monitored automatically.
7. **Report and hand over.** The day ends with the daily operations report and the shift handover.

### 8.7.1 Replanning

The plan changes when its assumptions do. Typical triggers are:

- a new orbit prediction that moves passes by more than the plan's margins (after a manoeuvre, or a solar storm that changes drag);
- a station outage (Chapter 10);
- an anomaly that removes a capability or puts the spacecraft in safe mode;
- a conjunction warning that may require a manoeuvre (Chapter 9);
- a backlog of stored data, which calls for a downlink catch-up plan. EOSAT-1 keeps a standard plan for this: a dump on each of the next eight passes that can hold the high rate, and no new acquisitions.

After safe mode, the stored schedule is itself a hazard: commands written for a nominal spacecraft will fire into a spacecraft that is no longer nominal. Recovery procedures therefore check, and usually disable or clear, the on-board schedule before anything else is restored.

### 8.7.2 Weekends and small teams

A team that does not work weekends plans for them on Friday. The weekend plan is conservative: routine dumps and housekeeping only, no new kinds of activity, no software or memory loads, and every time-tagged command one that is safe if it fails. The plan states who is on call, which alarms page them, and what the spacecraft will do on its own if something goes wrong. *Concurrent Spacecraft Design* Chapter 18 shows why a safe mode that can survive a weekend belongs among the design requirements.

---

## Summary

| Topic | Key takeaway |
|---|---|
| Why plan | EOSAT-1 is in contact about 23 % of the time, in 7.5-minute passes; everything else must be decided and loaded in advance |
| Horizons | Long-term sets envelopes and budgets; medium-term books stations and maintenance; short-term produces the timeline, pass plans and command schedule |
| Activities | Book the whole sequence including lead-in and restoration; record contact, daylight, attitude, conflicts, procedure and telemetry preconditions |
| Power | EOSAT-1 nominal load 22.9 W against 45.1 W worst-case generation; continuous imaging (about 46 W) is not sustainable; planning models are simpler than engineering models |
| Data | Downlink capacity is the binding limit: one 4 MiB image takes 262 s at 128 kbit/s (328 s with the planner's protocol allowance), about one per pass above 10° |
| Thermal | Imaging is limited to 30 min per orbit, tighter than the power limit |
| Pass plan | Shape the pass around its geometry; state decisions and fall-backs before AOS |
| Commanding | Time-tagged for single out-of-contact commands; OBCP for fixed sequences; live for decisions; dumps outside a pass lose data |
| Validation | Automated checks plus human review; verify the on-board schedule after every uplink; unevaluable preconditions must be loud |
| Daily cycle | Review, flight dynamics products, build, check, approve, uplink, verify, execute, report; replan when assumptions change; clear the schedule after safe mode |

---

## Problems

1. **Horizons.** For EOSAT-1, list two decisions taken at each of the three horizons of Table 8.2, and for each state the input that, if it changed, would force the decision to be revisited.

2. **Lead time.** An imaging target is predicted to pass under EOSAT-1's ground track at 11:23:40 UTC. Using the lead time of §8.3.2, give the latest start time of the imaging activity and the time it will end. Check that the whole activity lies in daylight if the spacecraft leaves eclipse at 11:10:00.

3. **Dump arithmetic.** Repeat the calculation of §8.3.4 for (a) the routine 16 kbit/s rate and (b) a hypothetical product compressed to 2.0 MB. How many routine-rate passes would the uncompressed image need? Explain why the plan never dumps imagery at the routine rate.

4. **Daily data budget.** EOSAT-1 flies its standard day (two images, eight dumps). Show that the store does not grow. Then compute how many images per day the downlink could support if every pass reaching 10° carried one dump, and state two reasons why the standard day uses fewer.

5. **Power check.** Using Table 8.4, estimate the energy per orbit (Wh) of the margin on a nominal day with imaging at the worst-beta epoch. The battery holds 100 Wh. How many orbits of continuous imaging, starting at 80 % state of charge, would bring the battery to the planner's 25 % floor at the worst-beta epoch? Which other limit would stop continuous imaging first?

6. **Pass plan.** Write a pass plan, using the contents of §8.4.1, for an Inuvik pass with a peak elevation of 14° and 190 s above 10°. The objective is to dump one product. Decide whether the dump should be attempted, partially attempted or moved, and justify the decision.

7. **Command form.** For each of the following, choose live, time-tagged or OBCP and justify using Table 8.5: (a) an imaging acquisition over the Southern Ocean; (b) a first-ever acquisition after a payload software update; (c) a dump on an unattended O'Higgins pass at 03:00 UTC; (d) the radio configuration for every pass; (e) a desaturation after an anomaly in which one wheel was found running hot.

8. **Schedule after safe mode.** EOSAT-1 enters safe mode at 02:14 UTC with six time-tagged commands still stored: two imaging sequences, three dumps and a desaturation. For each, decide whether it should be allowed to fire, deleted, or the whole schedule disabled, and write the first three steps of the recovery as they concern the schedule.

9. **Stale precondition.** A planner precondition reads "battery state of charge greater than 60" but the parameter's real name has changed and the checker reports it as "not available" on every plan. Describe the failure this causes, how long it might go unnoticed, and two changes to the planning process that would catch it.

---

## References

1. ECSS, *Space engineering — Ground systems and operations* (ECSS-E-ST-70C), ECSS Secretariat, ESA-ESTEC, 31 July 2008, clause 5.8.2.3 (mission planning) and 5.8.2.4 (reporting). [https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/](https://ecss.nl/standard/ecss-e-st-70c-ground-systems-and-operations/)
2. ECSS, *Space engineering — Telemetry and telecommand packet utilization* (ECSS-E-ST-70-41C), ECSS Secretariat, ESA-ESTEC, 15 April 2016, services 11 and 18. [https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/](https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/)
3. ECSS, *Space engineering — Spacecraft on-board control procedures* (ECSS-E-ST-70-01C), ECSS Secretariat, ESA-ESTEC, 2010. [https://ecss.nl/standard/ecss-e-st-70-01c-on-board-control-procedures/](https://ecss.nl/standard/ecss-e-st-70-01c-on-board-control-procedures/)
4. NASA Small Spacecraft Systems Virtual Institute, *State-of-the-Art of Small Spacecraft Technology*, Chapter 11, "Ground Data Systems and Mission Operations", NASA Ames Research Center, 2026 edition, §11.6.1 and §11.9.3. [https://www.nasa.gov/smallsat-institute/sst-soa/ground-data-systems-and-mission-operations](https://www.nasa.gov/smallsat-institute/sst-soa/ground-data-systems-and-mission-operations)
5. Yamcs, *Yamcs Server Manual*, "Activities" (planned activities on the timeline), Space Applications Services (web documentation, accessed November 2026). [https://docs.yamcs.org/yamcs-server-manual/activities/](https://docs.yamcs.org/yamcs-server-manual/activities/)
6. Newland, F., *Concurrent Spacecraft Design*, open textbook (CC BY 4.0), 2027, Chapters 17 and 18.
