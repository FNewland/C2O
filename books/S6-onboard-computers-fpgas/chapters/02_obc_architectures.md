# Chapter 2 — OBC architectures

> **Recommended background.** Chapter 1 of this book; basic probability (exponential distribution, independent events). Volume D4, *Product Assurance and Reliability*, treats reliability prediction in full; this chapter uses only what an avionics architect needs to compare options.

Before anyone chooses a processor, someone decides how many computers the spacecraft has, where they sit, how they talk to each other and what happens when one of them fails. Those decisions fix the harness, much of the power budget, the fault-containment regions and the integration effort, and they are expensive to reverse after the preliminary design review. This chapter compares the three families of avionics architecture, derives the reliability models that let an architect compare redundancy schemes with numbers, applies them to EOSAT-1's cold-redundant pair on a dual CAN bus, and runs a weighted trade between the CAN architecture EOSAT-1 flies and a SpaceWire alternative.

## Learning outcomes

After this chapter you will be able to:

1. Compare centralised, federated and integrated avionics architectures on mass, power, harness, fault containment and integration effort.
2. Calculate the reliability of single-string, cold-redundant and hot-redundant OBC configurations with and without cross-strapping, including switch reliability and dormant failure rates.
3. Explain EOSAT-1's cold-redundant A/B pair, unit selection and bus switchover, and what each costs in telemetry and commands.
4. Carry out a weighted trade between a CAN-based and a SpaceWire-based architecture for EOSAT-1, with a sensitivity analysis on the weights.

---

## 2.1 Centralised, federated and integrated architectures

The NASA survey of small-spacecraft avionics distinguishes centralised designs, in which one OBC controls everything, from distributed designs, in which subsystem processors act without waiting for OBC commands [NASA-SOA-AVIONICS] (§8.2). The survey notes that centralised designs are common because they are simple and cheap, and that distributed designs can nearly eliminate single points of failure. Between and beyond those two lies a third family, the integrated architecture, in which one powerful processor hosts several functions in separated partitions. Figure 2.1 sketches all three.

*[Source: NASA SST-SOA, "Small Spacecraft Avionics", §8.2.]*

![Figure 2.1](figures/out/fig_S6_02_1_architectures.png)

**Figure 2.1** — Three avionics architectures: (a) centralised, with all algorithms on one OBC and point-to-point wiring to sensors and actuators; (b) federated, with intelligent units on a shared bus and the OBC as supervisor; (c) integrated, with several functions in partitions of one multicore system-on-chip.

### 2.1.1 The single OBC with remote I/O

In a centralised architecture the OBC runs the attitude control law, the thermal control logic and the power management, and reads sensors and drives actuators through simple interfaces: analogue inputs, discrete lines, serial links to sensor heads. Its advantages are a single software build to verify, a single clock and a single place where every parameter can be seen. Its cost is the harness. Every sensor and actuator needs its own wires back to the OBC, and the OBC needs a matching set of interface circuits. On a 6U CubeSat with a few dozen sensors the harness stays manageable; on a larger spacecraft it becomes tens of kilograms.

The centralised architecture also concentrates risk. If the OBC hangs, every control loop stops at once. The mitigations are those of Chapter 4 (watchdog, automatic reboot) and of the rest of this chapter (redundancy), plus a design rule that every actuator returns to a safe state when its commands stop arriving. Chapter 4 shows that this rule matters on EOSAT-1, where a reaction wheel holding its last torque command would spin the spacecraft up quickly.

### 2.1.2 Intelligent subsystems on a shared bus

In a federated architecture each subsystem has its own microcontroller. The power unit regulates its bus and protects its loads, the attitude unit runs its own estimator and control law, the radio handles its own framing, and the OBC supervises: it schedules, stores, forwards commands and collects telemetry over a shared bus. Most commercial CubeSat subsystems are sold this way, with a CAN, I²C or serial interface and a command set of the maker's own. The command set is documented in an interface control document that many makers supply only on request or under a non-disclosure agreement, and no two makers share one, so the OBC's software carries a driver for each unit (Chapter 6, §6.9.3).

The harness shrinks to a bus and power lines, and faults are contained inside each unit: a hung attitude processor does not stop the power unit. The cost moves into integration. Each unit has its own firmware, its own time base and its own failure modes, and the system engineer must specify how they agree on time, how they behave when the bus is silent, and who wins when two of them disagree. The bus itself becomes a shared resource whose failure (a node holding it dominant, a short in the harness) can silence every unit at once, so spacecraft buses are usually duplicated.

EOSAT-1 sits between the two pure forms. Its subsystems hang on a dual CAN bus like a federated design, but the attitude algorithms, the thermal logic and the FDIR rules run on the OBC (`manual/04_obdh.md` §1 and §3.5), as in a centralised one. This hybrid is common in small spacecraft, and it obliges Chapter 3 to budget the attitude control loop on the OBC's processor.

### 2.1.3 Integrated modular avionics and partitioned SoCs

The integrated architecture puts several functions on one powerful processor, separated by a hypervisor or a partitioning operating system so that a fault in one partition cannot corrupt another. Aircraft have used integrated modular avionics for decades; spacecraft are adopting it as multicore space processors appear. The NASA survey lists boards built around multicore application processors and FPGA systems-on-chip with power consumption from a few watts to over 20 W [NASA-SOA-AVIONICS] (Table 8-4).

The gains are fewer boxes and a single, faster processor; the costs are a demanding verification task (partition isolation has to be demonstrated), shared hardware resources (caches, memory controllers, buses) that couple the timing of partitions, and a larger common-mode exposure, since a single radiation-induced functional interrupt can stop all partitions at once. For a 6U spacecraft with EOSAT-1's computing load the integrated architecture offers little: Chapter 3 shows that one 80 MHz LEON3 core runs the whole application at 35 % load. Volume S7 returns to partitioning, for which the GR712RC's second core offers a teaching case. Table 2.1 compares the three architectures for a small spacecraft.

**Table 2.1** — Qualitative comparison of the three architectures for a small spacecraft.

| Criterion | Centralised | Federated | Integrated |
|---|---|---|---|
| Harness mass | Highest (point to point) | Low (bus) | Low (bus) |
| Processor power | One OBC | One OBC plus a microcontroller per unit | One larger processor |
| Fault containment | Poor: OBC failure stops all loops | Good: faults stay in units; bus is common | Depends on partition isolation; common-mode SEFI |
| Software builds to verify | One | One per unit plus the OBC | One, with partitions |
| Integration effort | Low | High (many interfaces and time bases) | High (partition verification) |
| Typical in CubeSats | Small missions with simple ADCS | Most missions with commercial units | Emerging, high-data-rate missions |

---

## 2.2 Redundancy schemes

### 2.2.1 Cold, warm and hot redundancy

Redundancy means providing more units than the function needs, so that the function survives the failure of some of them. Three schemes cover almost every OBC design.

- **Hot redundancy.** All units are powered and running. A spare can take over almost at once, because its state is current. The cost is power (every unit draws full power), and the spare ages at the same rate as the primary.
- **Warm redundancy.** The spare is powered but idle or partly active. It takes over faster than a cold spare and ages more slowly than a hot one.
- **Cold redundancy.** The spare is unpowered until needed. It draws no power and, unpowered, ages slowly; but it takes over only after a boot, with no knowledge of the primary's state, and its own health is unknown until it is switched on.

A dormant (unpowered or idle) unit still fails, at a lower rate than an active one. The ratio of the dormant to the active failure rate is the dormant factor $k$; values from a few per cent to a few tens of per cent are used in practice, depending on the part types and on whether the unit sees thermal cycles while unpowered. This chapter uses $k = 0.1$ as an assumption.

### 2.2.2 Cross-strapping and the switch as a failure point

Redundancy only works if something detects the failure and switches to the spare. That detection-and-switching function is itself hardware (and often software), and it can fail in two ways: it can fail to switch when it should (a failed detection or a stuck switch), or it can switch when it should not, or switch to a dead unit. The first is usually modelled as a coverage factor $c$, the probability that a failure of the primary is detected and the switch succeeds. The second appears as a failure rate of the switching circuit in series with the redundant pair.

Cross-strapping connects each redundant unit to each redundant interface: OBC-A to CAN-A and CAN-B, OBC-B to both as well. It lets the system survive one OBC failure and one bus failure together, but it adds switches, connectors and the logic that decides which path is active. Every cross-strap is a trade: more paths for more failure combinations, against more parts that can fail and more states to verify.

A well-known trap is the selection circuit that both units depend on. EOSAT-1's manual says that unit selection is internal to the OBC (`manual/04_obdh.md` §2.1); Chapter 1 listed it as a single point of failure. Its failure rate is small compared with that of a whole OBC board, but it appears in series with the pair, so it adds directly to the pair's unreliability, which is itself small. §2.2.3 puts a number on this.

### 2.2.3 Reliability models: series, parallel, standby with imperfect switching

Assume that each unit has a constant failure rate $\lambda$ while active, so that its probability of surviving to time $t$ is

$$R_1(t) = e^{-\lambda t}$$

Failure rates for electronics are often quoted in FIT, failures per $10^9$ device-hours; 2 000 FIT is $2.0 \times 10^{-6}\ \mathrm{h^{-1}}$. A constant rate is the usual assumption in reliability prediction [MIL-HDBK-217F]; its limits (it ignores infant mortality and wear-out) are discussed in Chapter 13.

**Series.** A system that needs all of $n$ independent elements survives only if every one survives:

$$R_s(t) = \prod_{i=1}^{n} R_i(t) = e^{-\sum_i \lambda_i t}$$

**Active parallel with perfect switching.** Two identical active units, of which one is enough, fail only if both fail:

$$R_{p}(t) = 1 - \left(1 - e^{-\lambda t}\right)^2 = 2e^{-\lambda t} - e^{-2\lambda t}$$

**Hot standby with coverage $c$.** The primary carries the function; the spare runs alongside at the same rate $\lambda$; when the primary fails, the switch to the spare succeeds with probability $c$. The function survives if the primary survives to $t$, or if the primary fails at some $\tau < t$, the spare has survived to $\tau$, the switch works, and the spare survives from $\tau$ to $t$. With $f_1(\tau) = \lambda e^{-\lambda \tau}$ the density of the primary's failure time:

$$R_{hot}(t) = e^{-\lambda t} + c \int_0^t \lambda e^{-\lambda \tau}\, e^{-\lambda \tau}\, e^{-\lambda (t-\tau)}\, d\tau$$

The integrand simplifies to $\lambda e^{-\lambda t} e^{-\lambda \tau}$, and the integral gives

$$R_{hot}(t) = e^{-\lambda t}\left[1 + c\left(1 - e^{-\lambda t}\right)\right]$$

With $c = 1$ this reduces to the active-parallel result, as it should.

**Cold or warm standby with dormant rate $k\lambda$ and coverage $c$.** The spare now survives to $\tau$ with probability $e^{-k\lambda\tau}$ instead of $e^{-\lambda\tau}$:

$$R_{sb}(t) = e^{-\lambda t} + c \int_0^t \lambda e^{-\lambda \tau}\, e^{-k\lambda \tau}\, e^{-\lambda (t-\tau)}\, d\tau$$

which integrates to

$$R_{sb}(t) = e^{-\lambda t}\left[1 + \frac{c}{k}\left(1 - e^{-k\lambda t}\right)\right]$$

Three limiting cases check the result. With $k = 1$ the spare ages as fast as the primary, and the expression becomes the hot-standby formula. With $k \to 0$ the bracket tends to $1 + c\lambda t$, the textbook result for a perfect cold spare. With $c = 0$ the spare is never used and $R_{sb} = e^{-\lambda t}$, the single unit. The analysis script asserts all three (`analysis/ch02_redundancy.py`).

**Where the unreliability comes from.** For small $x = \lambda t$, expanding the exponentials to second order gives the unreliability $Q = 1 - R_{sb}$ as

$$Q \approx (1-c)\,x + \left[c\left(1 + \frac{k}{2}\right) - \frac{1}{2}\right] x^2$$

The first term is linear in time and is set entirely by the coverage: it is the probability that the primary fails and the switch does not save the day. The second term is the probability that both units fail. For a short mission or a good OBC (small $x$) the linear term dominates unless $c$ is very close to 1, so failure detection and switching deserve more design effort than a casual look at "two units instead of one" would suggest.

**$k$-out-of-$n$ voting.** A triple of active units with a majority voter needs two of three to work. With a perfect voter,

$$R_{2oo3}(t) = 3e^{-2\lambda t} - 2e^{-3\lambda t}$$

Voting masks a fault instantly, with no switching, and is used where an output must never be wrong for even one cycle; Chapter 8 applies it inside FPGAs. Its reliability falls below that of a single unit once $R_1 < 0.5$, at $t = \ln 2/\lambda$, and its mean time to failure, $5/(6\lambda)$, is shorter than a single unit's $1/\lambda$. Mean time to failure is therefore a poor guide to choosing redundancy for a mission much shorter than it, and the comparison should be made on reliability at the mission time.

**Mean time to failure of the standby pair.** Integrating $R_{sb}$ from zero to infinity gives

$$\mathrm{MTTF}_{sb} = \frac{1}{\lambda} + \frac{c}{k}\left(\frac{1}{\lambda} - \frac{1}{\lambda(1+k)}\right)$$

which tends to $(1+c)/\lambda$ as $k \to 0$.

### 2.2.4 Worked example 2.1: reliability of EOSAT-1's A/B pair

**Inputs.**

- Mission time: the two-year active phase (`orbit.yaml` comment) and the three-year design life that the series baseline uses as the sizing case (`subsystems/eps.yaml design_life_years`).
- OBC active failure rate $\lambda = 2\,000$ FIT $= 2.0 \times 10^{-6}\ \mathrm{h^{-1}}$ per unit (assumed as representative of a small OBC board; Chapter 13 and volume D4 replace it with a parts-count figure).
- Dormant factor $k = 0.1$ (assumed).
- Coverage $c = 0.99$ (assumed: detection by watchdog and ground, switch by command or autonomous logic).
- Year length 8 766 h (Julian year).

**Method.** Evaluate the single-unit, hot-standby and cold-standby formulas of §2.2.3 at 2 and 3 years; check the cold-standby result by Monte Carlo simulation of $2 \times 10^6$ missions, each drawing a primary life, a dormant spare life and a switch outcome; vary $c$ and $k$ to see what drives the result.

**Results.** Table 2.2 lists the reliabilities and Figure 2.2 plots them against time.

**Table 2.2** — Reliability of OBC configurations for EOSAT-1 ($\lambda = 2\,000$ FIT, $k = 0.1$, $c = 0.99$, assumed). Computed by `analysis/ch02_redundancy.py`.

| Configuration | R at 2 years | R at 3 years | Q at 3 years |
|---|---|---|---|
| Single string | 0.96554 | 0.94876 | 5.12 × 10⁻² |
| Hot pair, $c = 0.99$ | 0.99848 | 0.99689 | 3.11 × 10⁻³ |
| Cold pair, $k = 0.1$, $c = 0.99$ | 0.99900 | 0.99804 | 1.96 × 10⁻³ |
| Cold pair, Monte Carlo ($2 \times 10^6$ runs) | 0.99904 ± 0.00002 | 0.99803 ± 0.00003 | |
| Cold pair, perfect switch $c = 1$ | | 0.99853 | 1.47 × 10⁻³ |
| Cold pair, no dormant failures $k = 0$ | | 0.99817 | |
| Active parallel, perfect switch | | 0.99737 | |
| 2-out-of-3 voting, perfect voter | | 0.99239 | |
| Cold pair in series with a 100 FIT selection circuit | 0.99725 | 0.99541 | 4.59 × 10⁻³ |

![Figure 2.2](figures/out/fig_S6_02_2_redundancy_reliability.png)

**Figure 2.2** — Reliability against mission time for a single-string OBC, a hot pair, a cold pair and a 2-out-of-3 voting triple, with the assumed $\lambda = 2\,000$ FIT, $k = 0.1$ and $c = 0.99$. Data from `analysis/ch02_redundancy.py`.

At three years the single OBC has a 5.1 % chance of having failed. The cold pair reduces that to 0.20 %, a factor of 26.1. The Monte Carlo estimate at three years agrees with the closed form to within its standard error (0.1 standard errors); at two years the difference is 1.6 standard errors, consistent with sampling noise.

The table repays a closer look.

*The cold pair beats the hot pair.* With the same coverage, the cold spare's lower ageing gives it 0.99804 against 0.99689. The hot pair's advantage is speed of takeover, which matters for a function that cannot tolerate a reboot (a launcher's flight computer, a manned vehicle). EOSAT-1's OBC functions can stand a reboot of tens of seconds, as Chapter 4 shows, so cold redundancy is the natural choice, and it also saves the 3 W that a second running board would cost.

*Coverage sets the floor.* With perfect switching the cold pair would reach 0.99853; at $c = 0.95$ it drops to 0.99604, and at $c = 0.90$ to 0.99356. The linear term $(1-c)(1-e^{-\lambda t})$ alone is $5.12 \times 10^{-4}$ at three years, 26 % of the pair's total unreliability. The small-$x$ approximation of §2.2.3 gives $Q = 2.02 \times 10^{-3}$ against the exact $1.96 \times 10^{-3}$, an error of 2.8 % at $x = 0.0526$, which confirms both the derivation and the reading of the two terms.

*The dormant factor matters little.* Moving $k$ from 0 to 0.3 changes the three-year reliability only from 0.99817 to 0.99778. Uncertainty in $k$, which is large in practice, is therefore not the first thing to chase.

*The selection circuit matters a lot.* A selection and power-switching circuit with a failure rate of 100 FIT, one-twentieth of a whole OBC board (assumed), has a three-year reliability of 0.99737 on its own. In series with the pair it brings the combination down to 0.99541, more than doubling the unreliability (from $1.96 \times 10^{-3}$ to $4.59 \times 10^{-3}$). For the designer of the selection circuit this means keeping it as simple as possible, giving it a default state that powers one unit when its own logic fails, and including it in the reliability model explicitly.

*Mean time to failure misleads.* The single unit's MTTF is 57.0 years and the cold pair's 108.4 years (confirmed by numerical integration of $R_{sb}$). Neither figure says anything useful about a three-year mission; the 2-out-of-3 triple's MTTF of 47.5 years is shorter than a single unit's even though it is more reliable at three years (0.99239 against 0.94876). Its crossover with the single unit comes at $\ln 2/\lambda$, 39.5 years.

**Sanity checks.** Three independent checks support the result: the Monte Carlo agreement above; the three limiting cases of the standby formula, asserted in the script; and the MTTF by numerical integration, which reproduces the closed form to four significant figures. An order-of-magnitude check: $\lambda t = 0.0526$ at three years, so a single unit fails with probability about 5 %, and a pair with perfect switching and no dormant failures with probability about $(\lambda t)^2/2 = 0.14$ %, which brackets the computed 0.20 % from below as expected once coverage and dormant failures are added.

**What would change the answer.** The absolute figures rest on the assumed 2 000 FIT, which Chapter 13 replaces with a parts-count estimate. The comparisons (cold over hot, coverage and the selection circuit as the dominant terms) hold for any $\lambda$ for which $\lambda t$ is small, and they are what the architecture decision needs. Requirement R-OBC-03 of Chapter 1 (0.99 at three years) is met by the cold pair with margin, even with the selection circuit included, and missed by a single string.

---

## 2.3 EOSAT-1: a cold-redundant pair on a dual CAN bus

Figure 2.3 shows EOSAT-1's data handling architecture as manual 04 and the simulator describe it.

![Figure 2.3](figures/out/fig_S6_02_3_eosat1_obdh.png)

**Figure 2.3** — EOSAT-1 OBDH architecture: OBC-A active and OBC-B in cold standby behind a unit-selection and power-switching function on the unswitchable `obc` line; a hardware watchdog; CAN interfaces with bus isolation to the dual CAN bus. The single points of failure shared by both units are listed at left. Drawn from manual 04 §2 and §3.6 and `obdh_basic.py`.

### 2.3.1 Unit selection and switchover (OBC_SWITCH_UNIT, CTG-011)

The ground switches units with `OBC_SWITCH_UNIT`, PUS service 8 function 53, a command the manual classes as critical (`manual/09_command_reference.md`). The command is in the boot loader's restricted set, so it works even when the application on the active unit is not running. In the simulator, a switchover is a reboot with a new unit: the old unit goes to standby, the new one becomes active, the reboot cause is set to SWITCHOVER, and the new unit starts in the boot loader with no state carried over from the old one (`obdh_basic.py`, `_switchover`). The new unit then auto-boots its application after 10 s, as after any reboot.

From the hardware point of view the switchover has three costs.

**The state is lost.** Cold redundancy means OBC-B knows nothing of what OBC-A was doing: the time-tagged command schedule, the packet stores held in RAM, the on-board clock (which restarts at the epoch after every boot-loader reset), and any parameters changed in RAM since the last save. Whatever must survive a switchover has to be either in non-volatile memory that both units can read, or re-sent by the ground. The design question "what lives where" therefore belongs to the architecture as well as to the software design.

**The telemetry changes.** The operator sees the switch in `active_obc` (0x030C), in `last_reboot_cause` (0x0316, value 4), in the per-unit boot counters (0x0317 and 0x0318) and in the reboot counter. The time field of every packet jumps back to the epoch until the clock is set again, which O1's time synchronisation procedures exist to close.

**The spare is untested until used.** A cold spare's health is unknown until it is powered. Missions handle this by switching to the spare during commissioning to check it, and sometimes periodically during the mission, accepting the reboot and the loss of state each time. Volume O1's switchover card CTG-011 describes the operator's side; the hardware designer's contribution is to make sure the spare can be powered and checked without disturbing the rest of the spacecraft.

### 2.3.2 Bus isolation and switchover (OBC_SELECT_BUS, CTG-017)

CAN-A and CAN-B connect the OBC to every subsystem and carry identical traffic. Manual 04 §3.6 describes a four-step isolation procedure: monitor the error counters of both buses; when one exceeds a threshold, isolate that bus; continue on the healthy one; investigate during the next contact. It also says that if CAN-A faults the OBC automatically switches to CAN-B. The ground can select the active bus with `OBC_SELECT_BUS` (service 8, function 54, argument 0 for A or 1 for B), which the simulator refuses if the target bus is marked failed.

An architect reading this asks what the on-board protection does when only one bus fails. The on-board rule in `fdir.yaml` declares a spacecraft emergency when `obdh.can_bus_status` falls below 1, with the description "CAN bus loss triggers emergency mode". In the simulator, that parameter reports the status of the *active* bus only (`obdh_basic.py`, parameter 0x0A11), and no logic in the model switches the active bus by itself. Running the model at 1 Hz with a failure injected on CAN-A while CAN-B is healthy confirms the consequence (`analysis/ch02_bus_switchover_check.py`): after 30 s the active bus is still A, `can_bus_status` reads 0, and the emergency rule's condition is true. The fault-propagation model then puts the attitude system and the power system into safe modes and switches the payload off (`fdir/fault_propagation.yaml`, `obdh_can_bus_failure`). A single `OBC_SELECT_BUS` command with bus 1 restores `can_bus_status` to 1.

The configuration therefore behaves differently from the manual. With one healthy bus left, the spacecraft is driven into emergency instead of switching over, and recovery waits for a ground contact. This is design-review finding **S6-DR-02**.

> **S6-DR-02. A single CAN bus failure triggers a spacecraft emergency instead of a bus switchover.** Manual 04 §3.6 says the OBC switches automatically to CAN-B; in the configured model the FDIR rule `obdh.can_bus_status < 1` watches the active bus only and no autonomous switchover exists, so a CAN-A failure with CAN-B healthy satisfies the emergency condition. *Options:* (a) add autonomous bus switchover in the OBC (hardware error-counter threshold or a software rule) ahead of the emergency rule, and redefine `can_bus_status` as "no healthy bus"; (b) keep ground-commanded switchover but change the rule's action to a bus switch, with emergency only when both buses are failed; (c) leave as is and document that a single bus failure costs a safe-mode recovery. *Recommendation:* (a), which matches the manual and the dual-bus intent; the CAN controller's own error confinement (error-passive and bus-off states, Chapter 6) provides the detection. *Analysis:* `analysis/ch02_bus_switchover_check.py`; operations side in O1 card CTG-017.

The case shows why architecture reviews should read the configuration and the protection rules together. A redundant bus is only as useful as the logic that decides to use it, the coverage factor of §2.2.3 in a concrete form.

---

## 2.4 Trade study: CAN versus SpaceWire for a 6U spacecraft

EOSAT-1 flies a dual CAN bus. A team starting the design today would also consider SpaceWire, the ESA-led point-to-point serial network that the GR712RC supports with six ports [GR712RC] [ESA-SpW]. This section reconstructs the decision as a weighted trade, following the method of volume D2: candidates first, then criteria derived from requirements, weights agreed before scoring, evidence for each score, and a sensitivity analysis.

### 2.4.1 The candidates

**(A) Dual CAN.** Classical CAN, standardised by Bosch in the 1980s and widely used in space through ECSS-E-ST-50-15C [ESA-CAN] [ECSS-E-ST-50-15C], is a multi-master, multidrop bus on a twisted pair with bit rates up to 1 Mbit/s. All nodes see every frame; arbitration on the identifier decides which node transmits. EOSAT-1's design uses two buses at 1 Mbit/s [EXTENSION E6].

**(B) SpaceWire.** SpaceWire links are full-duplex and point to point, using low-voltage differential signalling with data and strobe lines in each direction, four differential pairs per link [ECSS-E-ST-50-12C-R1]. A network is built from links and routers, and the remote memory access protocol (RMAP) lets a node read and write memory in another [ECSS-E-ST-50-52C]. The GR712RC's ports run at up to 200 Mbit/s each [GR712RC]. Candidate B uses a nominal and a redundant link from the OBC to each of seven subsystem nodes.

### 2.4.2 Inputs computed for the trade

The trade needs a few numbers, computed in `analysis/ch02_trade_can_spw.py`.

**CAN frame efficiency.** A classical CAN data frame with an 11-bit identifier and eight data bytes is 111 bits including the three-bit interframe space when no stuff bits are inserted. The bit-stuffing rule inserts a complementary bit after five equal bits in the region from the start-of-frame bit to the end of the CRC; for 98 such bits the worst case adds $\lfloor (98-1)/4 \rfloor = 24$ stuff bits, giving 135 bits. Eight data bytes (64 bits) per 111 to 135 bits means 47.4 % to 57.7 % efficiency, so a 1 Mbit/s bus carries 474 to 577 kbit/s of payload. Chapter 6 derives the frame format and the stuffing bound in detail.

**EOSAT-1's housekeeping load.** Splitting every packet of Table 1.2 into eight-byte frames, with a short last frame where needed, gives 3 122 to 3 794 bit/s on the wire for the 1 759 bit/s of packets, a bus load of 0.31 % to 0.38 %. A simpler estimate that treats every frame as full gives 3 711 bit/s; the exact figure is a little higher because short last frames carry proportionally more overhead. On a SpaceWire link at 100 Mbit/s, where each data character takes 10 bits [ECSS-E-ST-50-12C-R1], the same traffic would load the link by 0.0022 %. Both buses have capacity to spare; throughput does not decide this trade.

**Harness.** The dual CAN bus runs four signal conductors (CAN-H and CAN-L for each bus) past every node. Point-to-point SpaceWire with seven nodes needs eight conductors per link and two links per node for redundancy: 112 signal conductors, each pair terminated at both ends.

**Ports.** With redundancy, candidate B needs 14 SpaceWire ports at the OBC end, against six on the GR712RC, four of which share pins with other interfaces [GR712RC]. A router is therefore required, adding a part, its power and its failure rate.

### 2.4.3 Criteria, weights and scores

The criteria derive from the requirements of Chapter 1 and from the constraints of a 6U spacecraft: the board power envelope (3 W for the OBC board, `subsystems/tcs.yaml`), the subsystems available off the shelf, the fault-containment needs exposed in §2.3, and the team's integration capacity. The weights were set before scoring. Each score is on a scale of 1 (poor) to 5 (good), with the evidence stated.

**Table 2.3** — Weighted trade between dual CAN and SpaceWire for EOSAT-1. Weights were fixed before scoring; scores are engineering judgements on the evidence given. Computed by `analysis/ch02_trade_can_spw.py`.

| Criterion | Weight | CAN | SpaceWire | Evidence |
|---|---|---|---|---|
| Throughput margin | 0.10 | 4 | 5 | Both carry the load with more than 99 % spare (§2.4.2); SpaceWire leaves room for payload data |
| Power | 0.20 | 5 | 2 | CAN: two transceivers at the OBC; SpaceWire: LVDS drivers and receivers on 14 links plus a router |
| Harness mass and routing | 0.15 | 5 | 2 | 4 conductors multidrop against 112 point to point |
| Fault containment | 0.20 | 2 | 4 | CAN: a babbling or stuck-dominant node blocks a whole bus; SpaceWire: a failed link affects one node |
| Subsystem availability | 0.20 | 4 | 2 | Most CubeSat subsystems offer CAN or I²C; few offer SpaceWire |
| Integration effort | 0.15 | 4 | 3 | CAN: two controllers on chip, one protocol; SpaceWire: router configuration, RMAP, more connectors |
| **Weighted score** | 1.00 | **3.95** | **2.85** | |

CAN scores 3.95 and SpaceWire 2.85. SpaceWire wins only on the two criteria where its point-to-point topology gives it a structural advantage: throughput, which EOSAT-1 does not need, and fault containment, which matters.

### 2.4.4 Sensitivity

The trade method requires a check that the result does not hinge on one contestable weight. The checks were these.

- **One weight at a time, ±20 %.** Each of the six weights was raised and lowered by 20 % with the others rescaled to keep the sum at 1. The winner did not change in any of the 12 cases; CAN's smallest lead was 0.98.
- **Break-even weight.** Increasing only the weight on fault containment, with the others scaled down proportionally, SpaceWire overtakes CAN when fault containment carries 0.48 of the total weight, more than twice its baseline value.
- **Random weights.** Drawing 100 000 weight sets from a Dirichlet distribution centred on the baseline weights (concentration 50), CAN wins in all of them; drawing 100 000 sets uniformly over all possible weightings, CAN still wins in 90.3 %.

The decision is therefore insensitive to the weights. It would change if the requirements changed: a payload that streamed data over the platform bus, a hosted instrument with a SpaceWire interface, or a fault-containment requirement that no single node may silence the platform bus. In the last case a hybrid (CAN for the platform, one SpaceWire link to the payload) would be the next candidate to score.

**Sanity check.** The trade's outcome agrees with practice: the NASA survey lists CAN and I²C among the common small-spacecraft buses and SpaceWire among the higher-rate options [NASA-SOA-AVIONICS] (Table 8-2, §8.2.5), and the GR712RC itself provides both [GR712RC].

---

## 2.5 Architectures in flown small spacecraft

The NASA state-of-the-art survey of small-spacecraft avionics, revised annually, catalogues commercially offered OBCs and the architectures they support. A few patterns stand out [NASA-SOA-AVIONICS].

- **Form factors.** Stacked printed circuit boards on the PC/104 pattern dominate CubeSats, though the pattern fixes the outline and the connector and leaves most of the pins to each maker (Chapter 6, §6.8); backplane cards (CompactPCI, SpaceVPX), mezzanines and cable-connected modules appear in larger small spacecraft; hybrids are common (§8.2.2).
- **Processors.** The catalogue spans commercial microcontrollers (Arm Cortex-M class), FPGA systems-on-chip, application processors (Arm Cortex-A, PowerPC) and radiation-hardened LEON3-FT devices, including boards built on the GR712RC (Table 8-4). Chapter 3 compares them.
- **Radiation approach.** The survey describes the default approach as commercial processors and memory supported by radiation-hardened functions such as error-correcting codes, watchdog timers, scrubbing and redundancy (§8.2.1). The total ionising dose ratings quoted by vendors run from about 1 krad to 300 krad, with 20, 30 and 100 krad common (Table 8-4).
- **Buses.** I²C and SPI for short synchronous links, CAN for fieldbus networks, Ethernet, and SpaceWire or SpaceFibre for higher rates (Table 8-2, §8.2.5).
- **Robustness measures.** Watchdog timers, selective power cycling and software fault isolation are named as standard measures (§8.1); several catalogue entries advertise multi-level or radiation-hardened watchdogs.

*[Source: NASA SST-SOA, "Small Spacecraft Avionics", §8.1, §8.2, Tables 8-2 and 8-4, web edition dated 19 May 2026.]*

The survey also shows what it does not settle. Vendor figures are claims that NASA has not verified, and they are quoted at different levels (device, board, system) and on different bases (tested, estimated, target). An architect uses the catalogue to find candidates and then asks each vendor for the test reports behind the figures, a step Chapter 7 formalises as radiation hardness assurance.

EOSAT-1's architecture (a cold-redundant pair of radiation-tolerant LEON3-FT computers on a dual CAN bus, with commercial subsystems carrying their own microcontrollers) is a conservative member of this population: more radiation tolerance in the processor than most CubeSats, the most common bus, and a redundancy scheme chosen for low power.

---

## Summary

Avionics architectures range from centralised (one OBC, point-to-point wiring) through federated (intelligent units on a bus) to integrated (partitions on one multicore processor). Small spacecraft usually combine a bus-connected federated structure with algorithms centralised on the OBC, as EOSAT-1 does. Redundancy can be hot, warm or cold; the reliability of a standby pair with dormant factor $k$ and coverage $c$ is $R_{sb} = e^{-\lambda t}[1 + (c/k)(1 - e^{-k\lambda t})]$, whose small-$\lambda t$ expansion shows that coverage sets a floor that the second unit cannot remove.

For EOSAT-1, with assumed rates of 2 000 FIT, $k = 0.1$ and $c = 0.99$, the cold pair reaches 0.99804 at three years against 0.94876 for one OBC, and beats a hot pair with the same coverage. A 100 FIT selection circuit in series more than doubles the pair's unreliability, which makes the selection logic, the shared power line and the bus switchover logic the places to concentrate design effort. The configured bus protection does not switch buses by itself, so a single CAN failure satisfies the emergency rule (finding S6-DR-02). A weighted trade between dual CAN and SpaceWire favours CAN by 3.95 to 2.85, a result that survives every weight perturbation tried; it would change only if the requirements added high-rate data on the platform bus or a strict fault-containment rule.

---

## Problems

**2.1** Three identical OBCs vote 2-out-of-3 with a perfect voter, $\lambda = 2\,000$ FIT. What is the reliability at three years? Compare it with the single unit and the cold pair of Table 2.2, and explain why voting is still used.
*Answer:* 0.99239; better than one unit (0.94876), worse than the cold pair (0.99804). Voting masks a fault on the cycle it occurs, with no reboot or loss of state, which a standby pair cannot do.

**2.2** Recompute the cold pair's three-year reliability with a coverage of 0.95. By what factor has the unreliability grown compared with $c = 0.99$?
*Answer:* 0.99604; $Q$ grows from $1.96 \times 10^{-3}$ to $3.96 \times 10^{-3}$, a factor of about 2.

**2.3** A hot pair has coverage 0.99. What coverage would a cold pair ($k = 0.1$) need to match its three-year reliability? What does this say about when hot redundancy is the better choice?
*Answer:* $c = 0.9670$. A cold pair matches a hot pair even with a somewhat worse switch; hot redundancy earns its place by its speed of takeover.

**2.4** How many signal conductors does a non-redundant SpaceWire star from the OBC to seven nodes need, and how many with nominal and redundant links? Compare with a dual CAN bus.
*Answer:* 56 and 112, against 4 for dual CAN (multidrop).

**2.5** In the trade of Table 2.3, what weight on fault containment makes SpaceWire win if the other weights are scaled down proportionally? Name one requirement change that would justify such a weight.
*Answer:* 0.48. A requirement that no single node failure may silence the platform bus (for example for a mission with a crewed or high-value partner on board).

**2.6** If EOSAT-1's CAN buses ran at 500 kbit/s instead of 1 Mbit/s, what would the housekeeping bus load be with all structures enabled?
*Answer:* 0.62 % to 0.76 %.

**2.7** A unit-selection circuit with a failure rate of 100 FIT is in series with the cold pair. What is the combined three-year reliability, and does it still meet R-OBC-03 (0.99)?
*Answer:* 0.99541; yes, with less margin (unreliability $4.59 \times 10^{-3}$ against $1.96 \times 10^{-3}$ for the pair alone).

**2.8** The cold pair's MTTF is 108.4 years and its three-year reliability 0.99804. A colleague argues that because the MTTF is 36 times the mission length, redundancy is unnecessary. Rebut the argument with numbers from this chapter.
*Answer:* A single unit also has an MTTF (57.0 years) 19 times the mission, yet a 5.1 % chance of failing within three years; MTTF is the mean of a long-tailed distribution and says nothing direct about the probability of surviving the mission.

**2.9** CAN-A is stuck dominant because of a faulty transceiver in the propulsion unit. List the effects on EOSAT-1 as configured (use §2.3.2), the telemetry the operator sees, and the recovery.
*Answer:* All traffic on CAN-A stops; bus-attached housekeeping SIDs stop; `bus_a_status` goes to failed, `can_bus_status` to 0, and the emergency rule fires with its cascade (AOCS and EPS safe, payload off). Recovery: `OBC_SELECT_BUS` bus 1 (O1 card CTG-017), then mode recovery; the faulty node must be isolated (powered off) before CAN-A is used again.

**2.10** An operator commands `OBC_SWITCH_UNIT` to check OBC-B during commissioning. List what is lost and what the operator sees in telemetry.
*Answer:* Lost: time-tagged schedule, RAM-held stores and parameters, the clock setting (time restarts at the epoch). Seen: `active_obc` changes, `last_reboot_cause` = 4 (switchover), `reboot_count` and the OBC-B boot counter increase, `sw_image` 0 for 10 s, then the application on OBC-B.
