# Prose rewrite change log: ops_book/chapters/08_planning.md

Agent P2b, 29 Nov 2026. Changes in document order. Each entry gives the full original and rewritten sentence(s).

### Learning objectives
- BEFORE: Vendor products and software named in this chapter are representative examples, not endorsements.
- AFTER: Vendor products and software are named in this chapter as representative examples; no endorsement is implied.

### 8.1 Why operations are planned
- BEFORE: Nobody is watching when it does these things. Whatever it does must have been decided, checked and loaded in advance.
- AFTER: Nobody watches it do these things, so whatever it does must have been decided, checked and loaded in advance.

### 8.1 Why operations are planned
- BEFORE: Contact time is the mission's most precious resource and the one most often wasted.
- AFTER: Contact time is the resource the mission has least of, and the one most often wasted.

### 8.2.1 The planning cycle
- BEFORE: The feedback path is what turns planning from a forecast into a control loop.
- AFTER: The feedback path makes planning a control loop rather than a forecast.

### 8.3.1 Activity types
- BEFORE: The durations in Table 8.3 are not the duration of the "interesting" part.
- AFTER: The durations in Table 8.3 cover the whole sequence, which is much longer than its "interesting" part.

### 8.3.1 Activity types
- BEFORE: EOSAT-1's planning configuration once booked 120 s for the same activity; the conflict checker could not see the overlaps that caused, and planned acquisitions failed on board. **Book the whole sequence, not the headline.**
- AFTER: EOSAT-1's planning configuration once booked 120 s for the same activity; the conflict checker could not see the overlaps that caused, and planned acquisitions failed on board. The booked duration must cover the whole sequence.

### 8.3.2 Lead time and restoration
- BEFORE: An activity that does not restore the spacecraft to its routine configuration plants a failure in the activity after it.
- AFTER: An activity that leaves the spacecraft outside its routine configuration can make the next activity fail.

### 8.3.3 Power
- BEFORE: Two lessons follow. First, EOSAT-1's routine operations are comfortably power-positive: a nominal day with two imaging acquisitions leaves a margin of more than 18 W at the worst point of the year. Second, continuous imaging is not sustainable.
- AFTER: EOSAT-1's routine operations are comfortably power-positive: a nominal day with two imaging acquisitions leaves a margin of more than 18 W at the worst point of the year. Continuous imaging, on the other hand, cannot be sustained.

### 8.3.3 Power
- BEFORE: The planning model is a model. A planner's power model is usually simpler than the engineering model: it may use a fixed base load, a fixed array output scaled by the cosine of the beta angle, and an activity power added on top.
- AFTER: The planning model is an approximation. A planner's power model is usually simpler than the engineering model: it may use a fixed base load, a fixed array output scaled by the cosine of the beta angle, and an activity power added on top.

### 8.3.4 Data
- BEFORE: For EOSAT-1 the first is not the binding constraint. The payload's mass memory holds 20 000 MB, about 5000 raw images of 4 MiB. The binding constraint is the downlink.
- AFTER: For EOSAT-1 storage is ample: the payload's mass memory holds 20 000 MB, about 5000 raw images of 4 MiB. The binding constraint is the downlink.

### 8.3.4 Data
- BEFORE: EOSAT-1's downlink is not a single rate but a ladder of three rungs (Chapter 2): a 1 kbit/s safe-mode rung used by the boot loader and in contingencies, a 16 kbit/s routine rung at which the spacecraft normally sits, and a 128 kbit/s high-rate rung used for stored-data dumps.
- AFTER: EOSAT-1's downlink is a ladder of three rungs (Chapter 2): a 1 kbit/s safe-mode rung used by the boot loader and in contingencies, a 16 kbit/s routine rung at which the spacecraft normally sits, and a 128 kbit/s high-rate rung used for stored-data dumps.

### 8.3.4 Data
- BEFORE: The high-rate rung is earned, not assumed: it requires the antenna to be deployed, the spacecraft in downlink mode, and, by the ground's rule, the station elevation at or above 10°.
- AFTER: The high-rate rung has to be earned: it requires the antenna to be deployed, the spacecraft in downlink mode, and, by the ground's rule, the station elevation at or above 10°.

### 8.3.4 Data
- BEFORE: An image dump costs most of a pass. That single fact shapes EOSAT-1's daily plan.
- AFTER: An image dump therefore costs most of a pass, and this one figure shapes EOSAT-1's daily plan.

### 8.3.5 Thermal
- BEFORE: **The thermal limit binds first**, and the plan respects it.
- AFTER: The thermal limit therefore binds first, and the plan respects it.

### 8.4.2 Shaping a pass around its geometry
- BEFORE: A pass is not uniform. Near AOS and LOS the elevation is low, the range is long and the link margin is thin; near closest approach the margin is highest.
- AFTER: Conditions change through a pass. Near AOS and LOS the elevation is low, the range is long and the link margin is thin; near closest approach the margin is highest.

### 8.4.4 Unattended passes
- BEFORE: Chapter 10 discusses station automation; the planning point is that an unattended pass still has a plan. What will happen, and what would count as failure, must be written down before the pass.
- AFTER: Chapter 10 discusses station automation. For planning, an unattended pass still has a plan: what will happen, and what would count as failure, is written down before the pass.

### 8.5.1 Time-tagged commanding
- BEFORE: It carries four risks that the planner must manage.
- AFTER: The planner must manage the risks it carries.

### 8.5.1 Time-tagged commanding
- BEFORE: - **No checks.** The on-board schedule executes commands, not decisions.
- AFTER: - **No checks.** The on-board schedule executes commands and takes no decisions.

### 8.6.1 Checks before uplink
- BEFORE: - **Contact and daylight**: activities that need contact are inside a pass; activities that need daylight are in sunlight for as long as they need it (the gyro calibration needs 300 s of daylight from its start; the orbit manoeuvre needs daylight for the burn, not just at the activity start).
- AFTER: - **Contact and daylight**: activities that need contact are inside a pass; activities that need daylight are in sunlight for as long as they need it (the gyro calibration needs 300 s of daylight from its start; the orbit manoeuvre needs daylight through the burn as well as at the activity start).

### 8.6.2 Human review
- BEFORE: Automated checks find rule violations. They do not find a plan that is legal but pointless or risky: three imaging acquisitions on targets under cloud, a dump booked on a pass that the station has just reported unavailable, a software upload on the last pass before a weekend.
- AFTER: Automated checks find rule violations but miss a plan that is legal yet pointless or risky: three imaging acquisitions on targets under cloud, a dump booked on a pass that the station has just reported unavailable, a software upload on the last pass before a weekend.

### 8.7.2 Weekends and small teams
- BEFORE: *Concurrent Spacecraft Design* Chapter 18 shows why a safe mode that can survive a weekend is a design requirement, not an operations convenience.
- AFTER: *Concurrent Spacecraft Design* Chapter 18 shows why a safe mode that can survive a weekend belongs among the design requirements.
