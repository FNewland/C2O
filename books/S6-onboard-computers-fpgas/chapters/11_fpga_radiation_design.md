# Chapter 11 — Designing FPGAs to survive radiation

Chapter 8 protected the OBC's memories and logic with error-correcting codes, scrubbing, triple modular redundancy (TMR) and watchdogs. An FPGA needs all of those and has one problem the processor board does not: in an SRAM-based device the circuit itself is stored in memory, so a particle can rewire the design while it runs. This chapter explains how radiation reaches an FPGA design, derives the scrub period that keeps a configuration upset from turning into a failure, measures what TMR costs on a real synthesis flow, covers block RAM and state machines, and plans the fault-injection and beam tests that show the mitigation works.

The worked examples continue from Chapter 10. EOSAT-1's payload interface uses a flash FPGA [EXTENSION E8], whose configuration does not need scrubbing. The first example asks what the SRAM alternative of the Chapter 10 trade would have needed, which is the analysis a review board would ask for before accepting the trade. The second synthesises a counter with and without TMR on the open toolchain of Chapter 12, which is the measurement behind every TMR resource estimate.

## Learning objectives

By the end of this chapter, you will be able to:

1. Explain configuration-memory upsets, user-logic upsets, single-event transients (SETs) and single-event functional interrupts (SEFIs) in FPGAs and their effects on a design
2. Design configuration scrubbing (blind, readback, frame error-correcting code) and calculate the exposure window it leaves
3. Apply local and global TMR, and estimate area, power and timing cost
4. Plan a fault-injection and beam-test campaign for an FPGA design

---

## 11.1 How radiation upsets an FPGA

The single-event effects of Chapter 7 apply to an FPGA's transistors like any others. What differs is where in the device a strike lands and what that location means for the design. Figure 11.1 sorts the cases.

![Figure 11.1](figures/out/fig_S6_11_1_upset_paths.png)

**Figure 11.1** — Paths from a particle strike to an effect on an FPGA design, and the mitigation for each. Drawn for this book from the categories of ECSS-E-HB-20-40A (`figures/scripts/fig_S6_11_1_upset_paths.py`).

**Configuration-memory upsets.** In an SRAM-based FPGA the configuration bits are SRAM cells. An upset flips one of them, which changes a LUT's function, connects or opens a routing switch, or changes an I/O setting. The design is now a different circuit, and stays different until the bit is rewritten. Whether the change matters depends on whether the bit is used: in a typical design most configuration bits control routing resources the design does not use, and flipping one of those has no effect. The bits whose upset can change the design's behaviour are called essential bits, and a smaller set whose upset does change it for a given input history are sometimes called critical bits. Manufacturers' tools can list the essential bits of a placed and routed design. Flash and antifuse devices do not have this failure mode in their configuration (Chapter 10).

**User-logic upsets.** Flip-flops, block RAM and distributed (LUT-based) RAM hold the design's state. An upset there gives a wrong value until it is overwritten, which may be the next clock cycle for a pipeline register or never for a configuration register written once at start-up. These upsets occur in every FPGA technology, flash and antifuse included.

**Single-event transients.** A strike on a combinational node produces a voltage pulse that propagates through the logic. It is harmless unless it reaches a flip-flop input at the moment the clock samples it, so the probability of capture rises with clock frequency. A transient on a clock or reset network is much worse, because one pulse reaches every flip-flop on that net.

**Single-event functional interrupts.** A strike in the device's own control logic (the configuration controller, the power-on reset circuit, a PLL, the JTAG port) can stop the device from working as a whole. A SEFI usually needs a reconfiguration or a power cycle to clear, which puts it in the same class as the processor SEFIs of Chapter 8 and calls for the same answer: an external watchdog and power switching that do not depend on the device being healthy.

**Single-event latch-up.** Latch-up and the protection against it are covered in Chapter 8. FPGA parts chosen for space are usually latch-up immune to a stated linear energy transfer (LET); commercial parts need the current-sensing protection of Chapter 8.

The handbook ECSS-E-HB-20-40A describes the mitigation techniques for each of these effects in ASICs and FPGAs: TMR at several granularities, error-correcting codes for memories, scrubbing of configuration memory and filtering of transients [ECSS-E-HB-20-40A]. It supersedes the earlier ECSS-Q-HB-60-02A [ECSS-Q-HB-60-02A].

---

## 11.2 Configuration scrubbing

### 11.2.1 Blind and readback scrubbing

Scrubbing rewrites the configuration memory so that any upset bit is restored before it does lasting harm. Blind and readback scrubbing are both in use, often together.

**Blind scrubbing** writes the whole configuration from a protected golden copy at a fixed interval, without reading the device first. It needs an external controller (a radiation-hardened microcontroller, a flash FPGA, or the OBC) with access to the device's configuration port and to the golden image, and it repairs every upset bit at each pass whether or not any were present. Its strengths are simplicity and independence from the device's own logic; its costs are the bandwidth of rewriting everything and the need to avoid overwriting parts of the configuration that the design legitimately changes at run time, such as LUTs used as distributed RAM.

**Readback scrubbing** reads the configuration frame by frame, checks each frame, and corrects only the frames that are wrong. The check can compare against a stored golden copy or a stored CRC, or it can use an error-correcting code embedded in each frame by the manufacturer, in which case a single-bit error can be corrected in place without a golden copy. The AMD SEM controller works this way inside the device, using the internal configuration access port to read frames, detect errors with the built-in code and correct them [AMD-PG036]. Readback also gives information blind scrubbing cannot: a count of corrected errors, which is the in-orbit measurement of the device's upset rate and a health indicator for operations.

An internal scrubber is itself made of the device's logic and configuration, so a strike on the scrubber can stop it. Designs that cannot accept that put a watchdog on the scrubber's heartbeat or keep an external blind scrubber as the backstop. A combination is common: frequent internal readback with correction, and a less frequent external blind scrub or full reconfiguration to clear what the readback cannot, such as multiple-bit upsets in one frame or upsets in the scrubber.

### 11.2.2 Scrub period and the essential-bit fraction

The model behind every scrub-period decision is short. Let the device have $N_c$ configuration bits, of which a fraction $f_e$ are essential for the design, and let each bit upset at a rate $\lambda$ per second. Essential upsets then arrive as a Poisson process with rate

$$\Lambda_e = N_c f_e \lambda$$

A scrubber that completes a pass every $T$ seconds repairs any upset at its next pass. Because the upset arrives at a random moment within the pass, the time until repair is uniform between 0 and $T$, with mean $T/2$. That mean is the exposure window of a single upset.

*Simplex design.* If the design has no TMR, each essential upset may cause a functional interrupt that lasts until the scrubber repairs the bit and the logic recovers. Scrubbing does not change how often interrupts happen; it limits how long each lasts. The fraction of time the function is unavailable is

$$U = \Lambda_e \frac{T}{2}$$

for $\Lambda_e T \ll 1$. The scrub period that holds unavailability below a target $U^*$ is $T = 2U^*/\Lambda_e$.

*TMR design.* With TMR, one corrupted domain is outvoted, so a single essential upset does no harm while the other two domains are intact. The design fails when a second domain of the same voting partition is corrupted before the first is repaired. Suppose the design is divided into $G$ independent partitions (each with its own voters), each partition has three domains, and the essential bits are spread evenly, so each of the $3G$ domain-partitions takes upsets at rate $r = \Lambda_e/(3G)$. The rate at which a partition sees a first upset in some domain is $3r$; the probability that one of the two other domains of that partition is hit during the first upset's mean exposure $T/2$ is approximately $2r \cdot T/2 = rT$. The failure rate of one partition is therefore $3r \cdot rT = 3r^2T$, and of the whole design

$$\lambda_{TMR} \approx G \cdot 3 r^2 T = \frac{\Lambda_e^2 T}{3G}$$

Several features of this result guide design. The failure rate of a TMR design is proportional to the scrub period, so halving $T$ halves it, whereas for a simplex design scrubbing changes only outage duration. It is proportional to the square of the upset rate, so a TMR design is far more sensitive to an error in the radiation environment than a simplex one. And it falls with the number of independent partitions $G$, so TMR tools insert voters at many points rather than only at the outputs. A design with voters only at its outputs is one partition, and any two upsets in different domains anywhere in it can defeat it.

*Independent checks.* As $T \to 0$ the TMR failure rate goes to zero, as it must for a scrubber that repairs instantly. As $G \to \infty$ it also goes to zero, the limit of a voter after every flip-flop. Dimensionally, $\Lambda_e^2 T$ has units of s⁻² × s = s⁻¹, a rate. A Monte Carlo simulation of the same model, with upsets drawn at an accelerated rate of $10^{-3}$ per second into four partitions, a 50 s scrub period and a 20 000 s horizon, gives a failure probability of 0.0776 in 20 000 runs against 0.0800 from the formula, a ratio of 0.97 and a difference of about 1.3 standard errors of the simulation (`analysis/ch11_fpga_scrub.py`).

**Worked example 11.1. Scrub period for an SRAM alternative to the payload FPGA.** *Inputs.* Configuration memory $N_c = 10^8$ bits (assumption A10.1, a mid-range SRAM FPGA, to be replaced by the selected part's bitstream size); essential-bit fraction $f_e$ = 0.10, bracketed 0.05 to 0.30 (assumption A11.1, to be replaced by the essential-bit report of the placed and routed design); per-bit upset rate $\lambda$ = $1.25 \times 10^{-9}$ per bit per day, the top of D1's rule of one to ten upsets per day per gigabyte, with D1's bottom value $1.25 \times 10^{-10}$ and the simulator's training rate $4.95 \times 10^{-9}$ as the other cases (S6 NUMBERS H3b); orbit period 5 669.3 s (`orbit.yaml`); design life three years [EOSAT1_SERIES_BASELINE]. The physics-based per-bit rate for 513 km behind 2.5 mm of aluminium comes from Chapter 7 when the seu-scrub tool exists; the D1 range stands in for it here.

*Method.* The model of Section 11.2.2 for a simplex design and for a global TMR design with $G$ = 1 (voters only at the outputs, the conservative case) and $G$ = 100.

*Result.* Essential upsets arrive at 0.0125 per day in the central case, one every 80 days, or 13.7 over the design life. The probability of a functional interrupt in any one orbit is $8.2 \times 10^{-4}$. Over three years, the probability of no interrupt at all is $1.1 \times 10^{-6}$, so a simplex SRAM design will be interrupted; the questions are how long each interruption lasts and whether the system notices. Table 11.1 gives unavailability and TMR failure probability for a range of scrub periods.

**Table 11.1** — Effect of the configuration scrub period on an SRAM alternative to EOSAT-1's payload FPGA, central upset rate (`analysis/ch11_fpga_scrub.py`).

| Scrub period $T$ | Simplex unavailability | Simplex outage per year | P(TMR defeated in 3 years), $G$ = 1 | Same, $G$ = 100 |
|---|---|---|---|---|
| 1 s | $7.2 \times 10^{-8}$ | 2.3 s | $6.6 \times 10^{-7}$ | $6.6 \times 10^{-9}$ |
| 10 s | $7.2 \times 10^{-7}$ | 23 s | $6.6 \times 10^{-6}$ | $6.6 \times 10^{-8}$ |
| 60 s | $4.3 \times 10^{-6}$ | 137 s | $4.0 \times 10^{-5}$ | $4.0 \times 10^{-7}$ |
| 10 min | $4.3 \times 10^{-5}$ | 1 370 s | $4.0 \times 10^{-4}$ | $4.0 \times 10^{-6}$ |
| 1 h | $2.6 \times 10^{-4}$ | 8 218 s | $2.4 \times 10^{-3}$ | $2.4 \times 10^{-5}$ |
| 1 day | $6.3 \times 10^{-3}$ | 197 235 s | $5.5 \times 10^{-2}$ | $5.7 \times 10^{-4}$ |

*[Source: model of Section 11.2.2 with the stated assumptions.]*

Figure 11.2 plots the same quantities for all three upset rates.

![Figure 11.2](figures/out/fig_S6_11_2_scrub_fpga.png)

**Figure 11.2** — (a) Unavailability of a simplex SRAM-FPGA design and (b) probability that a global-TMR design is defeated over the three-year design life, against configuration scrub period, for D1's low and high per-bit upset rates and the simulator's training rate; dotted line at 60 s (`analysis/ch11_fpga_scrub.py`, `figures/scripts/fig_S6_11_2_scrub_fpga.py`).

*Interpretation.* For a simplex design, a 60 s scrub gives an average outage of 137 s per year, and the scrub period needed for an unavailability of $10^{-5}$ is 138 s ($10^{-6}$: 13.8 s). For a TMR design with voters only at the outputs, even a one-hour scrub keeps the probability of defeat over three years at $2.4 \times 10^{-3}$, and the scrub period at which it reaches $10^{-3}$ is 0.42 h. The scrub period of an SRAM payload FPGA on EOSAT-1 is therefore set by how long a simplex function may be wrong, which for an imager means how many image lines may be corrupted. Accumulation of upsets in a TMR design is a much weaker constraint at these rates. A practical design would scrub every few seconds, which the configuration port allows easily (Section 11.2.3), and would apply TMR only to the control logic whose failure would need a ground command to recover.

*Sanity checks.* Counting every configuration bit, used or unused, the central case gives 0.125 configuration upsets per day (Chapter 10), and 90 % of them land in bits the design does not use; the essential-upset interval of 80 days is the device figure divided by the essential fraction, as it should be. At the simulator's training rate the upset rate is four times higher than at D1's top value, and the TMR failure probability, which goes as the square, is about 16 times higher, as the two upper curves of Figure 11.2(b) show. Over the bracket of essential-bit fraction (0.05 to 0.30) the essential-upset rate runs from 0.00625 to 0.0375 per day, which moves every unavailability in Table 11.1 by a factor of 0.5 to 3 and every TMR probability by 0.25 to 9.

*Sensitivity to the per-bit rate.* Chapter 7 (Worked example 7.2) gives two physics-based per-bit rates at 513 km that bracket what a real configuration cell might do. D3's generic commercial SDRAM, at $3.25 \times 10^{-9}$ per bit per day, falls between D1's top value and the simulator's rate; with it, essential upsets arrive at 0.033 per day, a 60 s scrub leaves a simplex unavailability of $1.1 \times 10^{-5}$, and output-voted TMR is defeated over three years with probability $2.7 \times 10^{-4}$. The GR712RC's on-chip SRAM, a large-cell memory, upsets at $4.15 \times 10^{-7}$ per bit per day under the unmodulated cosmic-ray spectrum. Applied to the configuration cells of this example it gives 4.15 essential upsets per day, and output-voted TMR with a 60 s scrub would be defeated over the mission with probability 0.99. Holding that probability at $10^{-3}$ would need a scrub every 13.7 ms, shorter than the 31.25 ms readback of Section 11.2.3, so only finer TMR partitioning (larger $G$) could close the design. The quadratic dependence makes the device's own measured configuration cross section, integrated against D3's spectrum, the most important single input to an SRAM FPGA's mitigation design; no rule of thumb can stand in for it at a critical design review.

### 11.2.3 Scrub bandwidth

A scrub pass takes at least the time to read (or write) the whole configuration through the configuration port. For a 32-bit port at 100 MHz (assumption A11.2), the port moves 400 MB/s, and a 12.5 MB configuration ($10^8$ bits) is read in 31.25 ms. Scrubbing continuously at a 1 s period uses 3.1 % of the port's time, at 10 s 0.31 %, and at 60 s 0.052 %. Internal readback scrubbing is therefore never limited by bandwidth at the periods Table 11.1 suggests. An external blind scrub from a flash memory over a quad SPI interface at 50 MHz (four bits per clock, assumption A11.3) takes 0.5 s per pass, which sets a floor of about a second on the period of an external scrubber.

---

## 11.3 TMR in FPGAs

### 11.3.1 Local TMR of flip-flops

Local TMR triplicates each flip-flop and puts a majority voter after the three copies. The combinational logic that computes the next state is not triplicated. An upset in one of the three flip-flops is outvoted on the next read and overwritten at the next clock edge, because all three copies are written from the same next-state logic. The protection covers user-logic upsets in flip-flops only. A configuration upset or a transient in the shared combinational logic writes the same wrong value into all three copies and is not corrected. Local TMR is therefore suited to flash and antifuse devices, whose configuration does not upset and whose flip-flops do, and some radiation-tolerant families build it into their flip-flops in hardware so that the designer does not need to.

### 11.3.2 Global TMR with triplicated clocks and voters

Global TMR triplicates everything: logic, flip-flops and, ideally, clocks, resets and I/O. Each of the three domains computes independently. Voters are placed in the feedback paths, so that each domain's next state is computed from the voted state of all three, which lets a domain whose flip-flops or logic were upset resynchronise with the other two once the cause is gone (by the next clock for a transient, by the next scrub for a configuration upset). Final voters at the outputs, or triplicated outputs voted outside the device, deliver one correct result.

Global TMR is the scheme that tolerates configuration upsets in SRAM FPGAs, provided the scrubber repairs a corrupted domain before a second domain of the same partition is corrupted (Section 11.2.2). Its weak points are anything that is not triplicated: a single clock net, a single reset, a single output voter, a single I/O pin. Triplicating clocks uses three of the device's few global clock networks; triplicating I/O triples the pin count of every triplicated interface.

### 11.3.3 Cost: area, power, timing

**Worked example 11.2. TMR overhead from synthesis.** *Inputs.* A 16-bit counter with synchronous reset, written three ways in Verilog (`analysis/hdl_ch11/tmr_counter.v`): simplex; local TMR (three registers, one voter, one shared incrementer); and global TMR with feedback voting (three registers, three voters, three incrementers, one output voter). Target: Lattice iCE40 UP5K [EXTENSION E9]. Tools: Yosys `synth_ice40 -noabc` and nextpnr-ice40, seeds 1 to 5, in their YoWASP builds (Chapter 12).

*Method.* Synthesise each design, read the cell counts from Yosys `stat`, place and route, and read logic-cell use and post-route maximum frequency. Compare with a structural estimate: the protected logic tripled, plus one LUT4 per voted bit for each voter, since a three-input majority function fits one LUT4.

One step in the method deserves attention before the result. The first attempt, with the three register copies written in one module, synthesised local and global TMR to the same 16 flip-flops as the simplex counter. Synthesis tools merge logic that is functionally identical, and three copies of a register driven by the same inputs are identical. Each redundant copy had to be placed in its own module marked `keep_hierarchy` before the redundancy survived. Every FPGA flow has an equivalent trap, and checking the netlist for the triplicated cells is a required step of a TMR design (Section 11.5).

*Result.* Table 11.2. Figure 11.3 compares the cell counts of the three versions.

**Table 11.2** — Resources and timing of a 16-bit counter on iCE40 UP5K, simplex and with TMR (`analysis/ch11_tmr_overhead.py`).

| Design | Flip-flops | LUT4 | Carry cells | Logic cells after placement | Median Fmax, 5 seeds |
|---|---|---|---|---|---|
| Simplex | 16 | 16 | 14 | 19 | 102.5 MHz |
| Local TMR | 48 | 32 | 14 | 83 | 58.7 MHz |
| Global TMR | 48 | 112 | 42 | 117 | 71.5 MHz |

*[Source: Yosys and nextpnr-ice40 runs, logs in `analysis/hdl_ch11/`.]*

![Figure 11.3](figures/out/fig_S6_11_3_tmr_overhead.png)

**Figure 11.3** — Flip-flop, LUT4 and carry-cell counts of the 16-bit counter, simplex, local TMR and global TMR, from Yosys `synth_ice40` (`analysis/ch11_tmr_overhead.py`, `figures/scripts/fig_S6_11_3_tmr_overhead.py`).

*Checks.* The structural estimate predicts 48 flip-flops and 16 + 16 = 32 LUT4s for local TMR, and 48 flip-flops, 3 × 16 + 4 × 16 = 112 LUT4s and 3 × 14 = 42 carry cells for global TMR. Synthesis matches every count exactly. The flip-flop ratio is 3.0 for both TMR forms. The LUT ratio is 2.0 for local TMR and 7.0 for global TMR, larger than the factor of about three often quoted, because in a counter each bit's logic is a single LUT and a voter costs as much as the logic it protects. In a design with deeper logic per flip-flop the voters are a smaller share and the ratio approaches three plus a voter fraction.

*Interpretation.* Logic-cell use after placement rises by 4.4 times for local TMR and 6.2 times for global TMR. Maximum frequency falls to 0.57 and 0.70 of the simplex value. The voter adds one LUT level to every feedback path, and the three copies of each bit must be gathered from wherever the placer put them, which lengthens routing. Local TMR came out slower than global TMR in this run because its single voter fans out to the shared incrementer and the output from three spread register banks; the `keep_hierarchy` attribute that preserved the redundancy also stopped the tool from packing voter and incrementer logic into shared cells. Dynamic power scales roughly with the number of toggling cells and the clock frequency, so at the same clock the TMR designs draw about three times the simplex dynamic power or more; static power, which dominates in many flash devices at low clock rates, does not change.

*Sanity check.* The simplex counter's 102.5 MHz is a 16-bit carry chain plus routing on a low-power device. A block that had to run at 80 MHz on this part would not close timing with either TMR form, while a 12 MHz block closes with all three and a large margin. TMR costs least where the timing margin already exists.

---

## 11.4 Protecting block RAM and state machines

**Block RAM.** Triplicating memories is expensive, so block RAM is normally protected with an error-correcting code and a scrubber, the same scheme as the OBC's SDRAM in Chapter 8. Many FPGA families offer an optional single-error-correcting, double-error-detecting code in their block RAMs; where they do not, the code of Chapter 5 is built from LUTs around the memory. The Poisson model of Chapter 8 applies unchanged: the uncorrectable-error rate of a SEC-DED memory goes as the square of the scrub period. A memory whose contents are rewritten every frame, such as a line buffer, scrubs itself, and needs only enough protection to survive one frame. A memory written once at start-up, such as a lookup table of calibration coefficients, needs active scrubbing or must be reloaded periodically from protected storage. Comparing EDAC with TMR for a memory is Problem 11.5.

**State machines.** A finite-state machine whose state register is upset may jump to a state it should not reach from where it was, or to an encoding that is not a valid state at all. The usual measures follow. A *safe* state machine decodes every unused encoding back to a defined recovery state, so an illegal state is left on the next clock; the synthesis tool must be told to keep that logic, because by default it removes transitions from states it can prove are unreachable, and an upset makes them reachable. A *Hamming-coded* state register uses encodings separated by a Hamming distance of three, so a single-bit upset can be detected and corrected back to the intended state. And *TMR of the state register* with feedback voting corrects the upset outright. One-hot encoding, common for speed, has many illegal encodings and needs the safe-state measure in particular.

**Counters and timers.** The watchdog and scrub timers of a mitigation scheme are themselves counters. Chapter 4's watchdog, built in an FPGA, must count reliably even while the rest of the design is in trouble, so it is the first candidate for global TMR, as the counter of Worked example 11.2 shows.

---

## 11.5 Verifying mitigation: fault injection and beam test

Mitigation is verified by showing that the design behaves correctly when the faults it was designed against occur. Fault injection and beam testing complement each other. Fault injection inserts faults on purpose, in simulation, in an emulator or in the configuration memory of a real device, and checks the outcome. Beam testing exposes a real device running the design to a particle beam, so that the faults are the real ones at the real rates for that beam.

### 11.5.1 Fault injection

**In simulation.** The design's netlist is simulated with faults forced on chosen signals at chosen times: flip-flop bit flips, transients on combinational nets, stuck values on LUT outputs standing in for configuration upsets. Each injection is classified by comparing the design's outputs and state with a fault-free run. Simulation sees every signal and can inject anywhere, but it is slow and models configuration upsets only approximately, because a real configuration upset can change routing in ways a netlist-level fault does not represent.

Figure 11.4 shows the result of such a campaign on the three counters of Worked example 11.2, run on a register-transfer model of the same netlists (`analysis/ch11_tmr_overhead.py`). Each design received 4 000 single faults at random sites and times: bit flips in flip-flops; one-cycle transients on the outputs of voters and incrementers; and stuck-at faults on the same outputs lasting 100 cycles, standing in for a configuration upset that persists until the next scrub. An injection was classed as masked if no register ever differed from the fault-free run, corrected if registers differed but every output was right and the final state was right, and a failure otherwise.

![Figure 11.4](figures/out/fig_S6_11_4_fault_injection.png)

**Figure 11.4** — Outcomes of 4 000 single-fault injections into each of the three counters: masked, corrected or failure (`analysis/ch11_tmr_overhead.py`, `figures/scripts/fig_S6_11_4_fault_injection.py`).

The simplex counter fails in 93.9 % of injections; the 6.1 % masked are stuck-at faults on high-order bits whose correct value happened to equal the stuck value throughout the 100 cycles. Local TMR corrects every flip-flop upset but fails in 35.5 % of injections, all of them faults in its single voter or shared incrementer, which together are two of its five fault sites. Global TMR corrects every fault in a domain and fails in 8.5 %, every one of them in the single output voter, which is one of its ten fault sites. The campaign therefore finds the single points of failure that the design review should already have found: the shared logic in local TMR, and the final voter in global TMR. The usual remedy for the second is to triplicate the outputs and vote them in the receiving device, or to vote at the pins with a voter built into a radiation-hardened I/O.

**In an emulator or on the device.** For SRAM FPGAs the most faithful injection flips bits in the real configuration memory of a real device, through the configuration port, while the design runs on a test board. A campaign can then cover every essential bit, one at a time, measuring which ones cause failures. At an assumed rate of 1 000 injections per second (assumption A11.4), one injection per essential bit of a $10^7$-bit essential set takes 2.8 h, which makes an exhaustive campaign practical.

**How many injections are enough?** When a campaign samples faults rather than covering all of them, statistics decide its size. To show with 95 % confidence that the failure probability per fault is below $p$, with zero failures observed, the number of injections $n$ must satisfy $(1-p)^n \leq 0.05$:

$$n \geq \frac{\ln 0.05}{\ln (1-p)} \approx \frac{3}{p}$$

which gives 299 injections for $p$ = 0.01 and 2 995 for $p$ = 0.001. To estimate a failure proportion to within ±1 percentage point at 95 % confidence, in the worst case of a proportion near one half, $n = 1.96^2 \times 0.25 / 0.01^2$ = 9 604 injections are needed. The 4 000 injections behind Figure 11.4 estimate each proportion to about ±1.5 percentage points.

### 11.5.2 Beam testing

A beam test exposes the device under test (DUT), running the design, to heavy ions at a cyclotron or to protons at a proton facility, records every upset and functional failure, and divides the count by the particle fluence to get a cross section. The facilities and their scheduling are a planning problem of their own; the NASA Electronic Parts and Packaging programme's survey of North American proton facilities is an open starting point [LaBel-2016-Protons]. Chapter 14 places the beam test in the unit's verification plan.

**Counting statistics.** Upsets are counted events, so the relative one-sigma uncertainty of a cross section from $N$ events is $1/\sqrt{N}$, and a ±10 % measurement needs 100 events. When no events are seen, the 95 % upper limit on the expected count is 3.00 events, so the cross section is quoted as less than 3.00 divided by the fluence; with seven events the upper limit is 13.15.

**Flux and accumulation.** A configuration-memory cross section is easy to measure because there are many bits. Using the GR712RC's on-chip SRAM saturation cross section of $1.6 \times 10^{-8}$ cm² per bit [Sturesson-2011] as an order-of-magnitude per-bit value for a $10^8$-bit device, the device takes 1.6 upsets per ion per cm², and 100 events need a fluence of only 62.5 ions/cm². The difficulty lies elsewhere. If upsets arrive faster than the scrubber repairs them, they accumulate, and a TMR design is then tested in a state it never sees in orbit, with several domains corrupted at once. Keeping fewer than 0.1 configuration upsets per 31.25 ms readback cycle limits the flux to 2 ions/(cm² s); measuring the bit cross section then takes 31 s of beam.

**Design-level cross sections.** The quantity the review wants is the cross section for a functional failure of the mitigated design. If that cross section is $10^{-6}$ cm² (assumption A11.5), 100 failures need a fluence of $10^8$ ions/cm², and at the accumulation-limited flux of 2 ions/(cm² s) the test would take 579 days. No beam campaign can do that. The usual plan is therefore a hybrid: the beam measures per-bit cross sections, SEFI cross sections and latch-up behaviour on the device, at fluxes high enough for the beam time available; fault injection measures which fraction of configuration upsets causes a design failure; and the two are combined in the rate model of Section 11.2.2. The beam test can also run a short exposure of the mitigated design at low flux to check that the combined model does not miss a failure mode, such as a SEFI in the scrubber.

> **S6-DR-19. No telemetry shows the health of the payload FPGA's mitigation.** EOSAT-1's payload telemetry (`payload.yaml param_ids`) includes a checksum error count (0x0609) but no corrected-error count, scrub status or reset cause for the interface FPGA. With the flash FPGA of E8 the configuration needs no scrubbing, but its user logic and block RAM are protected by TMR and EDAC, and without counters the operators cannot see the upset rate, cannot tell a radiation event from a design fault, and cannot confirm the mitigation works in orbit. Options: (a) add three payload parameters (FPGA corrected-error count, uncorrectable-error count, last reset cause) to the payload HK structure, with an S5 event when the uncorrectable count changes; (b) report them only in a diagnostic packet on request; (c) rely on the image checksum count as a proxy. S6 recommends (a) and proposes the parameters in `analysis/EXTENSIONS_ch11.md`; the finding is entered in Appendix E.

### 11.5.3 Putting the campaign together

A verification plan for an FPGA's radiation mitigation combines the activities above with the analysis that turns their results into a rate:

1. *Analysis.* Environment and per-bit rates (Chapter 7); essential-bit fraction from the tool; the rate model of Section 11.2.2 for the chosen scrub period and TMR partitioning.
2. *Inspection.* Netlist check that every triplicated cell survived synthesis and placement, that voters are where the design says, and that clocks, resets and outputs are triplicated or their single points are listed and accepted.
3. *Simulation fault injection.* At register-transfer and gate level, with enough injections for the confidence wanted, to find single points and verify state-machine recovery.
4. *Device fault injection.* Exhaustive or sampled over the essential bits, on the engineering-model board, for SRAM devices.
5. *Beam test.* Per-bit, SEFI and latch-up cross sections; a low-flux exposure of the mitigated design.
6. *In-orbit monitoring.* Corrected-error counts in telemetry, compared with the prediction, which closes the loop for the next mission.

---

## Summary

Radiation reaches an FPGA design through its configuration memory (SRAM devices only), its user flip-flops and memories, transients in its logic and functional interrupts in its control circuits. Scrubbing repairs configuration upsets at the next pass, leaving each one exposed for a mean of half the scrub period. For a simplex design, scrubbing limits outage duration, $U = \Lambda_e T/2$; for a TMR design it limits the chance that two domains are corrupted together, $\lambda_{TMR} \approx \Lambda_e^2 T/(3G)$, which a Monte Carlo simulation confirms to within 3 %. For an SRAM alternative to EOSAT-1's payload FPGA, with assumed device figures and D1's top upset rate, essential upsets arrive every 80 days; a 60 s scrub leaves 137 s of outage per year for a simplex design and a $4.0 \times 10^{-5}$ chance over three years that TMR with output voters only is defeated. The configuration port allows a full readback in 31.25 ms, so scrub periods of seconds cost under 3.1 % of its time. On the iCE40, TMR of a 16-bit counter tripled the flip-flops, doubled (local) or multiplied by seven (global) the LUTs, and cut the maximum frequency to 0.57 and 0.70 of the simplex value; synthesis removed the redundancy until each copy was kept in its own module. Fault injection found the single points left in each design, and the statistics of zero-failure demonstrations and of beam counting set campaign sizes. EOSAT-1 has no telemetry for the health of its payload FPGA's mitigation (finding S6-DR-19).

---

## Problems

**11.1** An SRAM FPGA has $2 \times 10^8$ configuration bits, of which 8 % are essential. At a per-bit rate of $1.25 \times 10^{-9}$ per day, how many essential upsets occur per day, and what is the mean interval between them?
*Answer:* 0.02 per day; 50 days.

**11.2** A blind scrubber rewrites a 12.5 MB configuration through a 16-bit port at 50 MHz. How long does one pass take, and what share of the port's time is used at a 5 s scrub period?
*Answer:* 0.125 s; 2.5 %.

**11.3** A designer applies global TMR to a counter but places a single voter in the feedback path, feeding all three incrementers. Which faults does the design still fail on, and how does Figure 11.4's local-TMR result help you predict the failure share?
*Answer:* Every fault in the shared feedback voter, transient or persistent, writes the same wrong value into all three domains, as the shared logic of local TMR did. With eight fault sites (three registers, the shared voter, three incrementers and the output voter), two of them fail the design, so a campaign like Figure 11.4's would show a failure share of somewhat under a quarter, the rest of those injections being masked.

**11.4** A global-TMR design uses one clock net for all three domains. A single-event transient on that net causes an extra clock edge in every flip-flop. Is the design protected? What change would protect it, and what does it cost?
*Answer:* No; one transient reaches all three domains at once and the voters see three equally wrong values. Triplicate the clock net (three global clock networks and, ideally, three clock inputs); it costs two more of the device's few global clock networks and care in crossing between domains.

**11.5** A 36 kbit block RAM holds a lookup table written once at start-up. Compare (a) TMR of the memory with voting on read and (b) SEC-DED with a scrubber that rewrites every word every 60 s, in memory bits used and in what each tolerates.
*Answer:* (a) 108 kbit, tolerates any number of upsets in one copy of a word and no upsets in the same bit of two copies; needs its own scrub or a reload to clear accumulated upsets. (b) 36 × 39/32 = 43.9 kbit for 32-bit words, tolerates one upset per word between scrubs, and with a 60 s scrub the double-upset rate is negligible at EOSAT-1's rates (Chapter 8).

**11.6** How many fault injections, with no failures observed, are needed to show with 95 % confidence that fewer than 1 in 1 000 configuration upsets causes a failure of the TMR design? How many to show fewer than 1 in 100?
*Answer:* 2 995 and 299.

**11.7** A heavy-ion beam test of a mitigated design sees 7 functional failures in a fluence of $5 \times 10^6$ ions/cm². Give the measured cross section and its 95 % upper limit. How much fluence would a ±10 % (one-sigma) measurement need at this cross section?
*Answer:* $1.4 \times 10^{-6}$ cm²; upper limit 13.15 / $5 \times 10^6$ = $2.6 \times 10^{-6}$ cm²; 100 events need about $7.1 \times 10^7$ ions/cm².
