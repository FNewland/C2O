# Chapter 4 — Inside the OBC board

> **Recommended background.** Chapters 1 to 3 of this book. Volume O1, *Spacecraft Mission Operations*, Chapters 17 and 18, describes how operators meet the behaviours this chapter designs: the watchdog recovery (card CTG-010) and the boot loader recovery (card CTG-021).

An OBC board is a processor surrounded by the circuits that let it start reliably, keep running, stop cleanly and start again. Most of the failures an operations team will see in a computer's lifetime are handled by these circuits rather than by the processor's software: the reset supervisor that holds the processor until its supplies are good, the boot loader in write-protected memory that checks an image before running it, and the watchdog that notices when the software has stopped. This chapter opens the board. It draws the block diagram, designs the reset and supply behaviour, follows the boot chain from power-on to application, specifies the watchdog, and closes with the debug access that must be open on the bench and shut in flight. The two worked examples compute EOSAT-1's recovery timeline after a watchdog bite and derive the bounds on its watchdog timeout.

## Learning outcomes

After this chapter you will be able to:

1. Draw the block diagram of an OBC board: processor, memory controller, boot PROM, volatile and non-volatile memory, oscillator, reset and watchdog, power conversion, bus transceivers.
2. Describe the boot chain from power-on reset to application, and compute its timeline.
3. Specify a hardware watchdog (timeout, window, kick source, reset scope) and analyse its failure modes.
4. Design the power-on reset, supply sequencing and brown-out behaviour of an OBC.

---

## 4.1 The board block diagram

Figure 4.1 shows one of EOSAT-1's two OBC boards as this book builds it around the GR712RC [EXTENSION E1]. The blocks and their reasons are worth taking one at a time, because each answers a specific failure mode.

![Figure 4.1](figures/out/fig_S6_04_1_board_blocks.png)

**Figure 4.1** — Block diagram of one EOSAT-1 OBC board built around the GR712RC: boot PROM, SDRAM, NOR flash and mass memory on the memory controller with EDAC; TCXO; reset supervisor; external watchdog; CAN, RS-422 and low-speed interfaces; point-of-load power conversion from the unswitchable `obc` line; and the connector, whose debug lines are closed for flight. Drawn from [GR712RC], manual 04 §2.1 and `subsystems/memory_map.yaml`.

**Processor.** The GR712RC carries two LEON3FT cores, a memory controller with error detection and correction (EDAC), 192 KiB of on-chip RAM with EDAC, timers including a watchdog, interrupt controllers, two CAN 2.0B controllers, UARTs, SPI and I²C masters, SpaceWire ports and a debug support unit [GR712RC]. Chapter 3 describes it.

**Boot PROM.** Two 64 KiB regions at the bottom of the address map hold the primary and backup boot loaders (`memory_map.yaml`: Boot ROM at 0x0000_0000, Boot Backup at 0x0001_0000) [EXTENSION E3]. They are write-protected in hardware, so no software fault and no faulty upload can overwrite them. The GR712RC protects its boot memory with an 8-bit BCH code [GR712RC], so a single upset in the boot code is corrected on read.

**SDRAM.** Manual 04 gives 256 MB of EDAC-protected RAM. The GR712RC's memory controller protects SDRAM with a 16-bit Reed–Solomon code on a 32-bit data word, using a 48-bit-wide memory [GR712RC]. Extension E2 originally assumed a (39,32) Hamming code; the device data show a stronger code, and the extension record E2 is updated accordingly. Chapter 5 derives both codes.

**NOR flash.** A 16 MiB non-volatile memory holds the two 512 KiB application images (Application A at 0x0010_0000, Application B at 0x0018_0000), the 128 KiB configuration table at 0x0020_0000, and the four PUS packet stores from 0x0030_0000 to the top of the alarm store at 0x00FC_0000 (`memory_map.yaml`) [EXTENSION E3]. NOR flash suits code because it can be read randomly like SRAM; the boot loader can copy an image from it, or run directly from it, without a file system.

**Mass memory.** The 2 GB of flash in manual 04 §2.1 holds the telemetry archive and uploaded software. It sits behind the OBC, outside its address map; its larger NAND-type organisation needs bad-block management and error correction in a controller (Chapter 5).

**Oscillator.** A temperature-compensated crystal oscillator (TCXO) clocks the processor and the time counter. EOSAT-1's configuration gives it a frequency offset of 12 ppm with a unit-to-unit spread of 4 ppm (`obdh.yaml`) [EXTENSION E7]; Chapter 9 builds the time budget on it.

**Reset supervisor.** A small analogue circuit watches the supply rails and holds the processor in reset until they are within tolerance, then releases it after a fixed delay; it asserts reset again if a rail sags (§4.2).

**External watchdog.** A counter on its own clock that resets the board unless the software kicks it in time (§4.4). The GR712RC's internal watchdog timer [GR712RC] shares the processor's clock, supply and reset tree; an external device covers the failures that take those down too.

**Bus transceivers.** Two CAN transceivers for CAN-A and CAN-B, RS-422 drivers and receivers for point-to-point links to the radio and the payload, and level shifting for SPI, I²C and discrete lines (Chapter 6).

**Power conversion.** Point-of-load converters make the 3.3 V and 1.8 V rails the GR712RC needs [GR712RC] from the battery bus, which runs from 24.0 V to 33.6 V with a nominal 28.8 V (`subsystems/eps.yaml`). The converters sit behind the unswitchable `obc` line, with input filtering, hold-up capacitance and current sensing for latch-up protection (Chapter 8). A computer bought as a stack board is usually fed differently: it takes regulated 3.3 V and 5 V from the stack connector, made by the power board (Chapter 6, §6.8), and has no converter from the battery bus of its own.

**Connector and debug.** Power, the buses, and on the engineering model the debug interface, which must be closed or removed for flight (§4.5).

The board's power budget is 3 W (`subsystems/tcs.yaml` OBC dissipation; `subsystems/eps.yaml` splits the 6.0 W `obc` line into 3 W for the board and 3 W for power-distribution housekeeping). The GR712RC takes 1.5 W at 80 MHz [GR712RC], leaving 1.5 W for the memories, transceivers, oscillator and conversion losses, a tight but credible allocation that Chapter 13 checks part by part.

One inconsistency in the simulator touches this budget. The OBC model reports a heat-dissipation parameter (0x031F) computed as 12 W plus 2 W per 10 % of CPU load plus a mode term, clamped between 5 W and 35 W (`obdh_basic.py`); at the baseline 35 % load in NOMINAL that is about 22 W. The thermal model and the power budget use 3 W. An operator trending 0x031F would see a value about seven times the board's real dissipation. This is design-review finding **S6-DR-04**.

> **S6-DR-04. OBC heat-dissipation telemetry disagrees with the power and thermal budgets.** `obdh_basic.py` reports 0x031F as 12 W + 0.2 W per % CPU + mode term (about 22 W in NOMINAL at 35 %), clamped to 5 to 35 W; `tcs.yaml` and `eps.yaml` use 3 W for the board. *Options:* (a) rescale the model to the 3 W board (for example 2.0 W at idle plus 0.03 W per % CPU, which gives 3.05 W at 35 %); (b) remove the parameter; (c) document it as a training value. *Recommendation:* (a); the figures in option (a) are illustrative and should come from the board's measured power. *Analysis:* reading of `obdh_basic.py` and `tcs.yaml`; no simulator change is made by this book.

---

## 4.2 Reset, supply sequencing and brown-out

A processor released from reset before its supplies are stable may start executing from a random address, corrupt memory with half-formed writes, or latch its I/O pins into a state that damages a neighbour. Power-on reset, supply sequencing and brown-out detection prevent that.

**Power-on reset.** The reset supervisor holds the reset line asserted while any monitored rail is below its threshold, and for a fixed delay after all rails have crossed it, typically some tens to hundreds of milliseconds so that the oscillator has started and settled. This chapter assumes 200 ms. EOSAT-1's model treats loss and return of the `obc` line as a power-on reset: the boot loader comes up and the on-board clock restarts at the J2000 epoch (`obdh_basic.py`, `OBC_POWER_LINE_PARAM`).

**Supply sequencing.** Devices with separate core and I/O supplies often specify an order in which the rails must rise and fall, or a maximum time during which one may be up without the other, to avoid current flowing through protection structures between the two domains. The GR712RC uses 1.8 V and 3.3 V supplies [GR712RC]; the sequence and timing come from its data sheet, and the board design enforces them with power-good signals between the converters or with a sequencer. The reset supervisor monitors both rails, so that reset is released only when both are good.

**Brown-out.** A rail that sags below the device's operating range without falling to zero is the most dangerous case: the processor keeps running, but with marginal timing, and may execute wrong instructions or write corrupt data before anything notices. The supervisor must assert reset before the rail leaves the range the device is specified for, and must not assert it while the regulator is working within its own tolerance. Its threshold must therefore sit between the device's minimum supply voltage and the regulator's minimum output, with the supervisor's own threshold accuracy inside that window.

Take a 3.3 V rail on a device specified for ±5 % and a regulator accurate to ±2 % (assumed values for illustration). The device minimum is 3.135 V and the regulator minimum 3.234 V. A supervisor threshold of 3.18 V with ±1 % accuracy lies between 3.148 V and 3.212 V, inside the window. A threshold of 3.0 V, a common default, would let the device run 0.135 V below its specified minimum before resetting it (`analysis/ch04_boot_timeline.py`).

**Hold-up.** The battery bus can dip briefly when a heavy load switches or a protection device trips. If the OBC's converters drop out during such a dip, the board resets, losing the clock setting and the RAM state. Bulk capacitance at the converter input carries the board through short interruptions. The energy stored between the initial input voltage $V_1$ and the converter's drop-out voltage $V_2$ must cover the input power $P_{in}$ for the hold-up time $t_h$:

$$\frac{1}{2} C \left(V_1^2 - V_2^2\right) = P_{in}\, t_h$$

so

$$C = \frac{2 P_{in} t_h}{V_1^2 - V_2^2}$$

For EOSAT-1's 3 W board with an 85 % efficient converter ($P_{in} = 3.53$ W), the battery's minimum voltage of 24.0 V as $V_1$, an assumed drop-out of 18.0 V and an assumed 10 ms interruption, $C = 280\ \mu\mathrm{F}$. The energy check, $\frac{1}{2} C (V_1^2 - V_2^2) = 35.3$ mJ against $P_{in} t_h = 35.3$ mJ, confirms the arithmetic. A 20 ms requirement doubles the capacitance to 560 µF. The capacitor bank adds in-rush current at switch-on, which the power system's line protection must tolerate; volume S3, *Spacecraft Power Systems*, owns that side.

---

## 4.3 The boot chain

### 4.3.1 Boot PROM, primary and backup boot loaders

After reset the processor fetches its first instruction from a fixed address, which on EOSAT-1 is the start of the primary boot loader in write-protected PROM. A boot loader for a spacecraft does a short list of things in a fixed order:

1. initialise the memory controller, the EDAC and the clocks;
2. test the RAM it is about to use;
3. start the communications needed to talk to the ground (on EOSAT-1, the beacon packet and a restricted set of telecommands, `manual/04_obdh.md` §3.2);
4. select an application image, check its integrity, and copy it to RAM or jump to it;
5. if no image is good, stay in the boot loader and wait for the ground.

The backup boot loader is a second copy, used if the primary is found corrupt (by its own checksum, checked by a small first-stage routine) or if a hardware strap or counter selects it. Two copies protect against an upset or a manufacturing defect in the PROM; they do not protect against a design error, which both copies share. Boot loaders are therefore kept small, reviewed line by line and tested exhaustively, because they cannot be changed in orbit.

Frontgrade Gaisler lists flight-qualified boot loaders (GRBOOT and a standby variant) for the GR712RC [GR712RC], which is one practical advantage of choosing a device with heritage: the most critical piece of firmware already exists and has flown.

### 4.3.2 Image selection, CRC check and fallback

EOSAT-1's memory map holds two application image slots of 512 KiB each (`memory_map.yaml`); the simulator's memory configuration describes slot A as the active image and slot B as the upload target. The boot loader's selection logic decides which to run, and the logic must be designed against every combination of good and bad images. Table 4.1 gives one such logic.

**Table 4.1** — Image-selection logic for a two-slot boot loader (illustrative design for EOSAT-1).

| Image A CRC | Image B CRC | Selected-image flag (in configuration table) | Boot loader action |
|---|---|---|---|
| Good | Good | A | Boot A |
| Good | Good | B | Boot B |
| Good | Bad | either | Boot A; report B bad |
| Bad | Good | either | Boot B; report A bad |
| Bad | Bad | either | Stay in boot loader; report both bad; await ground |
| Good | Good | flag unreadable | Boot A (default); report flag fault |

The table is safe only if the selection flag is itself protected (a CRC over the configuration table) and has a default when it cannot be read, and if the ground can never command a switch to an image that has not passed its integrity check on board; the upload procedure writes slot B, checks it with a PUS memory check (Chapter 5), and only then sets the flag.

The integrity check is a cyclic redundancy code computed over the image and compared with the value stored with it. EOSAT-1's telecommands use a CRC-16 (`manual/04_obdh.md` §4.2); Chapter 5 defines the polynomial and computes it. On real hardware the check is fast. Copying a 512 KiB image from NOR flash at an assumed six cycles per 32-bit word (address, four wait states, data) takes 9.8 ms at 80 MHz; a table-driven CRC at an assumed ten instructions per byte on a 100 DMIPS core takes 52 ms; with a 200 ms power-on reset hold the whole sequence is 262 ms (`analysis/ch04_boot_timeline.py`). With the GR712RC's slowest PROM setting of 32 wait states the copy grows to 55.7 ms. The simulator, by contrast, holds a 10 s window between the decision to boot and the application running (`obdh_basic.py`, `boot_app_timer`), during which `boot_state` reads 1 (verifying). The longer window is a choice for operators, who can watch the transition on a console; it is not a property of the hardware.

### 4.3.3 EOSAT-1's boot loader state machine

Figure 4.2 shows the boot states that EOSAT-1 reports in `boot_state` (0x0A15), with the transitions of manual 04 §3 and the simulator model.

![Figure 4.2](figures/out/fig_S6_04_2_boot_fsm.png)

**Figure 4.2** — EOSAT-1 boot state machine: power-on reset to the boot loader (state 0); boot command or auto-boot to verifying (state 1); CRC good to application (state 2) or CRC bad to failed (state 3, still in the boot loader); reboot paths back to state 0. Drawn from manual 04 §3 and `obdh_basic.py`.

The transitions carry the hardware story.

- **Power-on always enters the boot loader.** At first power-on after separation the boot loader does not boot the application by itself; the ground must send `OBC_BOOT_APP` (service 8, function 55). This keeps the spacecraft in its simplest state until the operators have confirmed its health from the beacon.
- **After a reboot the boot loader tries the application after 10 s**, unless `OBC_BOOT_INHIBIT` is set. A watchdog bite during the night therefore recovers without the ground.
- **A failed CRC leaves the OBC in the boot loader** with `boot_state` 3 and a `BOOT_FAILURE` event; the operator must load a good image and command the boot again (O1 card CTG-021).
- **Every reboot increments `reboot_count`**, resets the uptime and the telecommand counters, sets the OBC mode to SAFE, and restarts the on-board clock at the J2000 epoch (`obdh_basic.py`, `_reboot`).

The last point is a design decision with a hardware consequence. If the time counter sits inside the processor's reset domain, every reset loses the time and the ground must set it again before time-tagged commands or geolocated images make sense. Keeping time across a reset needs a counter outside the reset domain, on the always-on side of the board with its own oscillator path, or a time source (GPS) that restores it quickly. EOSAT-1's design chooses to lose the time and restore it from GPS or the ground; Chapter 9 sizes the consequence.

Manual 04 §2.2 adds a rule that the figure shows as text: after three consecutive watchdog resets the OBC stays in the boot loader and waits for the ground. The simulator does not implement a consecutive-reset hold; its protection is the on-board rule that declares a spacecraft emergency when `reboot_count` exceeds 4 (`fdir.yaml`), a count of all reboots since deployment. The two mechanisms answer different failures: the consecutive-reset hold stops a boot loop caused by a bad image, and the total-count rule escalates a spacecraft that keeps resetting for any reason. The series register records the difference as inconsistency I3; §4.4.3 analyses both.

---

## 4.4 The hardware watchdog

### 4.4.1 Simple and windowed watchdogs

A watchdog is a counter that resets the processor when it reaches a set value, unless software resets the counter first. The act of resetting it is called kicking, or servicing, the watchdog. A **simple watchdog** accepts a kick at any time; it catches software that stops running, but not software that runs wrong and still kicks, for example a loop that has lost its way but passes through the kick routine.

A **windowed watchdog** accepts a kick only within a time window: too late and it bites, as before; too early and it also bites. A runaway loop that kicks repeatedly is then caught on its first early kick. With a window from 0.5 s to 2.0 s after the previous kick and a nominal kick period of 1.0 s, the kick may come up to 0.5 s early or 1.0 s late; a loop kicking every 0.1 s fails at once (`analysis/ch04_boot_timeline.py`).

A further refinement makes the kick a value that changes in a sequence the software can only produce if it has run its tasks in order: a "question and answer" watchdog. The more the kick depends on the software's correct progress, the more failure modes the watchdog catches, and the more care the software needs to avoid false bites.

**Where the kick comes from** decides what the watchdog protects. A kick from a high-priority timer interrupt proves only that interrupts still fire. A kick from the lowest-priority task proves that every higher-priority task has left the processor some time, so it catches processor starvation as well as a hang; this is the design EOSAT-1's manual implies when it warns that loads above 98 % risk a watchdog timeout (`manual/04_obdh.md` §7). Many designs kick from a supervisory task that checks a heartbeat flag from each critical task and kicks only if all have reported since the last kick.

### 4.4.2 What the watchdog resets, and what it must not

The **reset scope** of a watchdog is the set of circuits it resets when it bites. It must include the processor and its peripherals on the board, so that a peripheral stuck in a bad state is cleared too. It must not include:

- **the power lines of other subsystems.** A watchdog bite on the OBC must not switch off the battery heater or the radio; on EOSAT-1 those lines belong to the power system, and the OBC's reset leaves them in their last state;
- **the selection of the active OBC unit.** A bite resets the active unit; it does not switch to the spare (that is a separate decision, by command or by a higher-level rule);
- **the watchdog itself and the reboot counter.** The count of resets must survive the reset it counts, so it lives in non-volatile memory or in a register outside the reset domain;
- **anything that would make the problem worse.** A watchdog that resets the CAN transceivers while a subsystem is mid-transaction may leave the subsystem in an undefined state; the subsystem's own protocol timeout must handle that.

Failures of the watchdog itself must also be analysed. Table 4.2 lists the main ones.

**Table 4.2** — Failure modes of the hardware watchdog and their effects (excerpt of the OBC FMEA, Chapter 13).

| Failure mode | Effect | Detection | Mitigation |
|---|---|---|---|
| Fails to bite (counter stuck, output open) | A hung application is never reset; spacecraft waits for ground | Ground sees no telemetry and no reboot; periodic watchdog test | Test the watchdog in commissioning; second-level timeout in the power system |
| Bites spuriously (counter upset, clock fault) | Unplanned reboots; loss of time and state | `last_reboot_cause` = watchdog with no software anomaly | Radiation-tolerant watchdog part; window and kick design reviewed |
| Output stuck asserted | OBC held in reset; unit lost | Beacon absent; spare unit selection | Unit switchover (Chapter 2); one watchdog per unit |
| Kick source too permissive | Software that runs wrong but kicks is not caught | Software anomaly with no reboot | Kick from supervisory task with heartbeats; windowed watchdog |
| Timeout too short | False bites under legitimate load peaks | Reboots correlated with flash writes or high load | Timeout sized from longest legitimate gap (Worked example 4.2) |

The "output stuck asserted" row is why Chapter 1 counted a shared watchdog among the single points of failure: a watchdog common to both units that fails asserted holds both in reset.

### 4.4.3 Watchdog escalation and reboot counters

A single watchdog bite clears a transient fault. A fault that recurs (a corrupt image, a hardware failure, a parameter that drives the software into the same trap after every boot) produces a boot loop, and the design must stop it before it does harm. Designs use a pair of counters that count different things.

- **A consecutive-reset counter** increments on each reset and is cleared when the application has run successfully for a set time. When it reaches its limit (three, in manual 04 §2.2), the boot loader stops auto-booting and waits for the ground. It stops a boot loop caused by the image.
- **A total-reset counter** increments on every reset and is cleared only by command (`OBC_CLEAR_REBOOT_CNT`, service 8, function 57). It is telemetered (`reboot_count`, 0x030A) and watched by an on-board rule; on EOSAT-1 the rule declares a spacecraft emergency when the count exceeds 4 (`fdir.yaml`), and the ground limits are yellow above 2 and red above 5 (`mcs/limits.yaml`). It escalates a spacecraft that keeps resetting.

Because the total counter is never cleared by the spacecraft itself, it also counts commanded reboots, unit switchovers and reboots from months ago. Operators must clear it after each planned reboot, or the emergency rule will eventually fire on an old history; this is a procedural dependency that the hardware designer creates and the operations team inherits.

The timing of a boot loop follows from the timeline of Worked example 4.1 below. With the configured 30 s watchdog and the 10 s auto-boot, one loop takes 40 s, the third reset comes 110 s after the first hang, and the fifth reboot (the one that makes the count exceed 4 from zero) comes after 190 s. With the manual's 10 s watchdog, one loop takes 20 s and the corresponding times are 50 s and 90 s. In the configured model, with no consecutive-reset hold, a boot loop therefore drives the spacecraft into emergency in a little over three minutes, quickly enough that it will usually happen out of contact.

### 4.4.4 Worked example 4.1: boot and recovery timeline

**Inputs.**

- Watchdog timeout: 30 s (`obdh.yaml watchdog_period_ticks` 30 at `mission.yaml sim_tick_hz` 1.0); 10 s in manual 04 §2.2 (documented mismatch, series baseline).
- Auto-boot after reboot: 10 s (manual 04 §3.1). In the simulator the same 10 s timer is the CRC verification window (`obdh_basic.py`, `_reboot` sets `boot_app_timer = 10.0`; the tick decrements it with `boot_state` = 1).
- Beacon: SID 11 every 30 s (`hk_structures.yaml`).
- Check: the simulator's own `OBDHBasicModel`, run at 1 Hz with the `obc_crash` and `watchdog_reset` failure injections.

**Method.** Build the event timeline from the moment the application stops kicking: the watchdog counts to its timeout and bites; the boot loader starts; after the auto-boot delay, which includes the integrity check, the application runs. Then run the simulator model to check the part of the timeline it represents.

**Result.** Figure 4.3 shows the timeline. With the configured values, the application hangs at $t = 0$, the watchdog bites at 30 s, the boot loader runs from 30 s to 40 s, and the application is back at 40 s. With the manual's 10 s watchdog, it is back at 20 s.

![Figure 4.3](figures/out/fig_S6_04_3_wd_timeline.png)

**Figure 4.3** — Watchdog bite and recovery on EOSAT-1 with the configured 30 s timeout (the 10 s manual value dashed): watchdog count, software image and beacon emissions against time from the last kick. The application is back 40 s after it hung; at most one beacon falls in the 10 s boot loader window. Data from `analysis/ch04_boot_timeline.py`.

The simulator check confirms the boot-loader part of the timeline. After an `obc_crash` injection the model reboots at once (tick 1) and the application is running again at tick 10; after a `watchdog_reset` injection the bite is detected at tick 1 and the application returns at tick 11, one tick later because the bite is registered on the first tick and the countdown starts on the next (`analysis/ch04_boot_timeline.py`). In both cases the outage after the reset is 10 s, matching the single 10 s timer. The simulator does not model the detection latency: its injections bite at once, and its healthy software kicks the watchdog every tick. The 30 s from hang to bite is the real-hardware part of the timeline, and the book's figure of 40 s adds it to the simulator's 10 s.

**A correction to the baseline log.** The volume's baseline number H4b gives 50 s (30 s timeout + 10 s auto-boot + 10 s CRC check), and 30 s with the manual's watchdog. The model shows that the auto-boot delay and the CRC window are one and the same 10 s, so H4b counts it twice. The correct figures are 40 s and 20 s. This is recorded as design-review finding **S6-DR-05** so that the volume's number log and any document that copied H4b are corrected together.

> **S6-DR-05. Baseline recovery time H4b double-counts the 10 s boot window.** NUMBERS.md H4b: 50 s (config) / 30 s (manual). `obdh_basic.py`: one 10 s timer serves as both auto-boot delay and CRC window. *Correct values:* 40 s / 20 s. *Action:* correct H4b in NUMBERS.md; check O1's watchdog narrative (Chapter 17 §17.8) for consistency. *Analysis:* `analysis/ch04_boot_timeline.py`, including the simulator run.

**What the operator sees.** During the 30 s before the bite the application is hung: no housekeeping, and the actuators hold whatever they were last commanded (§4.4.5). After the bite the boot loader emits only the beacon, every 30 s, so whether the operator sees a beacon in the 10 s boot window depends on the beacon's phase; Figure 4.3 shows the case with none. Back in the application, `reboot_count` has increased by one, `last_reboot_cause` reads 2 (watchdog), `uptime` has restarted, and the time field restarts at the epoch until the clock is set. O1's card CTG-010 starts from exactly these indications.

**Sanity check.** The timeline is a sum of serial delays, each traceable to a configuration key; the simulator reproduces the part it models to the tick; and the 40 s result satisfies requirement R-OBC-03 of Chapter 1 (recovery within 60 s).

### 4.4.5 Worked example 4.2: watchdog specification

The watchdog timeout must be long enough never to bite during legitimate operation and short enough that a real hang does as little harm as possible. This example derives both bounds for EOSAT-1.

**Inputs.**

- Kick from the lowest-priority task, period 1 s, with 2 ms of processor time per activation (assumed).
- Longest non-preemptible blocking in the system, for example a flash sector erase that holds the memory bus: 2 s (assumed; Chapter 5 examines flash timing).
- CPU load limits: yellow 85 %, red 98 % (`mcs/limits.yaml`).
- Safety factor on the longest legitimate gap: 2 (assumed).
- Attitude hardware (`subsystems/aocs.yaml`): smallest principal moment of inertia 0.060 kg·m²; reaction wheel maximum torque 0.002 N·m and momentum about 0.030 N·m·s per wheel (about 0.060 N·m·s about Z); magnetorquer maximum dipole 1.6 A·m²; detumble exit rate 0.5 °/s.
- Geomagnetic field magnitude at 513 km, upper bound: 50 µT (assumed).

**Lower bound.** The kick task, at the lowest priority, gets only the processor time the others leave. At load $U$, its response to a release is stretched roughly by $1/(1-U)$, so the longest gap between kicks is about

$$g = P_k + \frac{C_k}{1-U} + B$$

where $P_k$ is the kick period, $C_k$ the kick task's execution time and $B$ the longest blocking. At the yellow limit $g = 3.01$ s and at the red limit $g = 3.10$ s; the blocking term dominates. With a safety factor of 2 the timeout must be at least 6.20 s. Both the configured 30 s and the manual's 10 s satisfy this bound. If the longest blocking were 5 s instead of 2 s, the gap would be 6.10 s and the bound 12.20 s, which the manual's 10 s would violate; the flash timing of Chapter 5 must therefore be known before the timeout is frozen.

**Upper bound.** While the application is hung, nothing updates the actuators. If an actuator holds its last command, the spacecraft responds to that command for the whole outage, here the timeout plus the 10 s boot. A reaction wheel held at its maximum torque of 0.002 N·m about the axis of least inertia (0.060 kg·m²) accelerates the body at 1.910 °/s²; it would build 38.20 °/s over the 20 s outage of the manual's design and 76.39 °/s over the 40 s of the configured one, except that the wheel saturates after $h/\tau = 15$ s, which caps the body rate at about $h_Z/I = 57.3$ °/s. A magnetorquer held at full dipole in a 50 µT field gives 8.0 × 10⁻⁵ N·m and 0.076 °/s², building 1.53 °/s over 20 s and 3.06 °/s over 40 s. The detumble exit rate of 0.5 °/s is reached by the stale wheel command in 0.26 s and by the stale magnetorquer in 6.5 s.

These figures are bounds (one wheel at full torque about the weakest axis is a worst case), but they settle a design question. No watchdog timeout short enough to protect the attitude is long enough to avoid false bites: the lower bound is 6.2 s and a stale wheel command does its damage in a fraction of a second. Protection against stale actuator commands must therefore sit in the actuator electronics, as a command timeout that returns the wheel to zero torque and the magnetorquers to zero dipole when commands stop arriving, and in the boot sequence, which must command the actuators to a safe state before anything else. Neither EOSAT-1's configuration nor its manuals specify such a timeout. This is design-review finding **S6-DR-06**.

> **S6-DR-06. No actuator command timeout is specified; a hung OBC leaves wheels and magnetorquers at their last command.** A stale maximum wheel torque reaches the 0.5 °/s detumble exit rate in 0.26 s and would build up to about 57 °/s before the wheel saturates; a stale magnetorquer reaches 0.5 °/s in 6.5 s. The watchdog's lower bound is 6.2 s. *Options:* (a) specify a command timeout in the wheel drive and magnetorquer driver electronics (for example 2 s, a few control periods) after which they go to zero output; (b) have the OBC's reset line also reset the actuator drivers through a discrete; (c) rely on the watchdog alone. *Recommendation:* (a), with the boot loader commanding zero output as its first act after reset; (c) does not bound the risk. *Analysis:* `analysis/ch04_boot_timeline.py`; volume S4, *Attitude Determination and Control*, owns the actuator interface.

**Choice of timeout.** With actuator protection placed elsewhere, the timeout is chosen between the lower bound (6.2 s with 2 s blocking) and the recovery requirement R-OBC-03 (application back within 60 s, so timeout at most 50 s with the 10 s boot). The manual's 10 s gives faster recovery but only 1.6 times the lower bound, and less if flash blocking proves longer. The configured 30 s gives 4.8 times the lower bound and still meets R-OBC-03 with 20 s to spare. The series baseline keeps 30 s, and this analysis supports it until the flash timing is measured; manual 04 should be corrected to match.

**A second watchdog gap: modes in which the watchdog is held.** The simulator arms the watchdog only in the application and only in NOMINAL mode; in SAFE and EMERGENCY its counter is held at zero (`obdh_basic.py`, comment "Safe / maintenance: watchdog held"), and manual 04 §3 describes EMERGENCY as "watchdog held". A hardware watchdog that is held in safe mode cannot catch a hang in safe mode, which is the mode the spacecraft spends its most vulnerable hours in. This is design-review finding **S6-DR-07**.

> **S6-DR-07. The watchdog is held outside NOMINAL mode.** `obdh_basic.py` resets the watchdog counter every tick in SAFE and EMERGENCY; manual 04 §3 says EMERGENCY holds the watchdog. An application that hangs in SAFE or EMERGENCY is never reset by the watchdog. *Options:* (a) keep the watchdog armed in every application mode, with the kick moved to a supervisory task that runs in all modes; (b) arm it in SAFE and allow a longer timeout in EMERGENCY for recovery actions that legitimately block; (c) keep as is and rely on the ground. *Recommendation:* (a); if a recovery action needs a long blocking operation, it should kick the watchdog explicitly and leave it armed. *Analysis:* reading of `obdh_basic.py`; operations side in O1 card CTG-010.

---

## 4.5 Debug and test access, and how to close it for flight

An OBC on the bench needs deep access: a JTAG port for boundary-scan testing of the board's solder joints and for programming, and a debug unit that can halt the processor, read and write memory and set breakpoints. The GR712RC's debug support unit is reached through JTAG and through SpaceWire, and two of its SpaceWire ports implement remote memory access protocol targets [GR712RC]; the vendor's GRMON tool drives it. A debug UART that prints boot messages is the other standard aid.

In flight the same access is a hazard. A debug unit that can halt the processor or write memory, reachable through a pin that picks up noise or a link that a faulty unit drives, is a path to an unplanned halt or a corrupted memory. The flight configuration must therefore close every debug path, and the closure must be verifiable by inspection, the ECSS verification method for physical conformance to drawings (Chapter 1).

The closure measures, in order of preference:

1. **Do not fit the debug connector** on the flight model, and tie the JTAG inputs to their inactive levels through resistors, so that the test-reset input holds the test logic in reset.
2. **Disable the debug unit** by any hardware strap or configuration the device provides, and confirm the disabled state in the boot loader's self-test and in telemetry if the device reports it.
3. **Leave unused SpaceWire ports with RMAP targets unconnected and disabled**, so that no external node can write the processor's memory. EOSAT-1 does not use SpaceWire, so all six ports are unused.
4. **Silence the debug UART** or route it to a test point that is not connected in flight.
5. **Record the configuration** in the flight model's as-built documentation and verify it by inspection at acceptance, with a photograph of the board and a check of the resistor population against the drawing.

The flight software team has a matching task: debug code paths, test commands and memory-write back doors used on the bench must be removed or disabled in the flight build, which volume S7 covers. The PUS memory management service (Chapter 5) stays, because the operators need it, but with access rules on which regions may be written.

---

## Summary

An OBC board surrounds its processor with circuits for starting, running, stopping and restarting: write-protected boot PROM, EDAC-protected SDRAM (a 16-bit Reed–Solomon code on the GR712RC), NOR flash for images and stores, a TCXO, a reset supervisor, an external watchdog, bus transceivers and point-of-load conversion with hold-up. The reset supervisor's brown-out threshold must lie between the device's minimum supply and the regulator's minimum output; EOSAT-1's 3 W board needs about 280 µF to ride through an assumed 10 ms bus interruption. The boot chain runs from power-on reset through a write-protected boot loader that selects and checks one of two images, a process that takes a few hundred milliseconds on hardware and a 10 s operator-visible window in the simulator.

A windowed watchdog kicked from the lowest-priority task catches hangs, runaway loops and starvation. On EOSAT-1 a hang is reset after 30 s and the application is back at 40 s, which corrects the baseline figure of 50 s (S6-DR-05). The timeout must exceed 6.2 s to avoid false bites, while a stale wheel command does its harm in a fraction of a second, so actuator protection belongs in the actuator electronics (S6-DR-06). The watchdog must also stay armed in safe mode (S6-DR-07), and a consecutive-reset hold and a total-reset rule answer different failures (I3). The heat-dissipation telemetry is inconsistent with the 3 W board (S6-DR-04). Debug access, essential on the bench, must be closed for flight in ways that can be verified by inspection.

---

## Problems

**4.1** A windowed watchdog accepts kicks between 0.5 s and 2.0 s after the previous one, and the software kicks every 1.0 s from a task with jitter. How much early and late jitter can the kick tolerate? What does a runaway loop that kicks every 0.1 s produce?
*Answer:* Up to 0.5 s early and 1.0 s late. The loop's second kick arrives 0.1 s after the first, inside the closed part of the window, and the watchdog bites at once.

**4.2** For EOSAT-1's configured design, a corrupt parameter makes the application hang 5 s after every boot. Compute the times (from the first hang) of the third reset and of the reboot that triggers the FDIR emergency rule, with and without the manual's consecutive-reset hold. Which is the better behaviour, and why?
*Answer:* Each loop is 5 s of running plus 30 s to the bite plus 10 s of boot, but the first hang starts the clock, so resets come at 30 s, 75 s and 120 s; the fifth reset at 210 s triggers the emergency rule. With the hold, the third reset at 120 s leaves the OBC in the boot loader and the rule is never reached. The hold is better for a fault in the image or its parameters, because it stops in the boot loader's known state without cascading the spacecraft into emergency.

**4.3** Recompute the hold-up capacitance of §4.2 for a 20 ms interruption. If the converter's drop-out were 12 V instead of 18 V, what would the 10 ms figure become?
*Answer:* 560 µF. With $V_2 = 12$ V: $C = 2 \times 3.53 \times 0.010/(24^2 - 12^2) = 163$ µF.

**4.4** A 3.3 V rail feeds a device specified for ±5 %, from a regulator accurate to ±2 %. Choose a brown-out threshold for a supervisor with ±1 % accuracy, and explain what is wrong with a 3.0 V threshold.
*Answer:* The window is 3.135 V to 3.234 V; 3.18 V ±1 % (3.148 V to 3.212 V) fits. A 3.0 V threshold lets the device run 0.135 V below its specified minimum before reset.

**4.5** The boot loader copies a 512 KiB image from NOR flash with 32 wait states per access. How long does the copy take at 80 MHz, and is it significant in the recovery timeline of Worked example 4.1?
*Answer:* 55.7 ms; negligible against the 30 s timeout and the 10 s simulated boot window.

**4.6** Complete an FMEA line for "watchdog shared by OBC-A and OBC-B, output stuck asserted": effect, detection, and two design mitigations.
*Answer:* Effect: both units held in reset; total loss of the data handling function. Detection: no beacon, no telemetry. Mitigations: one watchdog per unit, inside each unit's power domain; selection logic that powers a unit regardless of the other unit's watchdog output.

**4.7** In Worked example 4.2, the longest flash blocking turns out to be 5 s. Recompute the lower bound on the watchdog timeout and say which of the two candidate values (10 s, 30 s) survives.
*Answer:* Gap 6.10 s, bound 12.20 s; only 30 s survives.

**4.8** How long does a stale magnetorquer command at full dipole in a 50 µT field take to build a rate of 0.5 °/s about EOSAT-1's axis of least inertia? Compare it with the configured outage of 40 s.
*Answer:* 6.5 s; the outage is six times longer, so the magnetorquer alone can undo a completed detumble during one watchdog recovery.

**4.9** Write the inspection checklist that verifies the closure of debug access on EOSAT-1's flight OBC.
*Answer:* Debug connector not fitted (photo); JTAG input pull resistors fitted to drawing values; debug-unit disable strap set (if the device has one) and confirmed in boot self-test telemetry; SpaceWire connectors not fitted and ports disabled in the boot configuration; debug UART not routed to the flight connector; flight software build configuration record shows debug commands removed.
