# Chapter 12 — Open FPGA toolchains in practice

Chapters 10 and 11 described FPGA technology and the ways a design survives radiation. This chapter makes four small designs from the EOSAT-1 on-board computer and carries each of them from source text to a configured device, using only open-source tools that any reader can install: GHDL, Icarus Verilog and Verilator to simulate, cocotb to write testbenches in Python, Yosys to synthesise, nextpnr to place and route, IceStorm to make the bitstream and SymbiYosys to prove properties. The target is a Lattice iCE40 UP5K, the family that the open flow supports end to end [EXTENSION E9]; it is a laboratory part and is not proposed for flight.

The four designs are the OBC's windowed watchdog, the SEC-DED (39,32) encoder and decoder of Chapter 5, a majority voter with a protected counter, and a background memory scrubber. Every number in the chapter (resource counts, maximum clock frequencies, proof results, error counts) comes from one script, `analysis/ch12_fpga_flow.py`, which runs the whole flow on the sources in `analysis/hdl_ch12/` and writes `analysis/results_ch12.json`. The C2O tool planned for this work, `tools/fpga_flow` (tool T17 of the tool map), does not exist yet, so the script calls the open tools directly; the HDL and the script are written so that they can become that tool's first validation cases.

## Learning objectives

By the end of this chapter, you will be able to:

1. Write, simulate and verify small synchronous designs in VHDL and Verilog using GHDL, Icarus Verilog, Verilator and cocotb.
2. Synthesise, place, route and generate a bitstream with Yosys, nextpnr and IceStorm, and read the resource and timing reports.
3. Prove simple safety properties of a design with SymbiYosys, and recognise when a proof says less than it seems to.
4. Inject faults in simulation and measure how well a mitigation works against a probabilistic model.
5. Explain what an open flow does and does not give compared with a qualified vendor flow for a flight FPGA.

---

## 12.1 The open flow end to end

An FPGA flow turns a description of hardware into the configuration bits of one device. The steps are the same in every flow, open or proprietary; only the tools and the evidence they produce differ (Figure 12.1).

![Figure 12.1](figures/out/fig_S6_12_1_flow.png)

**Figure 12.1** — The open flow used in this chapter. The implementation path runs from HDL through synthesis, placement and routing to a bitstream; the verification branches (simulation, Python testbenches, formal proof and fault injection) work on the same HDL. Drawn for this book (`figures/scripts/fig_S6_12_1_flow.py`).

**Synthesis** reads the HDL, elaborates it into a netlist of generic logic, optimises it and maps it onto the primitives of the target family. For the iCE40 those primitives are the four-input look-up table `SB_LUT4`, the flip-flop family `SB_DFF*` (with enable, set and reset variants), the carry cell `SB_CARRY` and the 4-kbit block RAM `SB_RAM40_4K`. Yosys does this with its `synth_ice40` script, a fixed sequence of passes that ends in technology mapping by the ABC logic optimiser [Yosys-docs]. Its `stat` command lists the primitives used, which is the first report a designer reads.

**Placement and routing** assign each primitive to a physical site and join the sites through the programmable interconnect. nextpnr does both for the iCE40 and the ECP5 families and writes a timing report with the maximum clock frequency each clock domain can reach [nextpnr]. Its architecture and the quality of its results against the vendor tools are described by the team that wrote it [Shah-2019].

**Bitstream generation** turns the placed and routed design into the binary file the device loads. For the iCE40 the format was documented by reverse engineering in Project IceStorm, whose `icepack` program writes it [IceStorm]. The watchdog's bitstream for the UP5K is 104 090 bytes. The size is set by the device: every configuration bit is written whether the design uses its tile or not.

**Simulation** runs the HDL in software. GHDL compiles VHDL to native code [GHDL]; Icarus Verilog interprets Verilog event by event; Verilator translates Verilog into a cycle-based C++ model that runs much faster but drops some timing constructs [Verilator]. cocotb lets the testbench be written in Python, which can import the same reference model the analysis scripts use, so a hardware design and its Python model are checked against each other directly [cocotb].

**Formal verification** proves that a property holds for every possible input sequence, including those no testbench applies. SymbiYosys runs Yosys to build a model of the design with its assertions, then hands the model to a solver (Z3 in this chapter) that searches for a counterexample [SBY].

The tool versions used for every result in this chapter are GHDL 4.1.0, Icarus Verilog 12.0, Verilator 5.020, cocotb 2.1.0, Yosys 0.71 and nextpnr 0.11 (the YoWASP WebAssembly builds of the last two), the YoWASP build of `icepack`, and SymbiYosys with Z3. All are free software. The script records the versions in its results file, because a resource count or a maximum frequency means little without the tool version that produced it.

## 12.2 HDL for flight-style design

A design that is meant to fly, or to teach flight practice, follows a few rules that make its behaviour predictable and its verification tractable. They come from long experience with FPGA failures in space, and the ECSS FPGA engineering standard expects the design to follow documented coding rules of this kind [ECSS-E-ST-20-40C].

**One clock edge, synchronous logic.** Every flip-flop in a block is clocked by the same edge of the same clock, and every path between flip-flops is combinational. The timing analyser can then check every path against one clock period. Latches, gated clocks and combinational feedback loops defeat that analysis and are excluded.

**Synchronous reset, held for several cycles.** A reset that acts on a clock edge cannot cause a hazard when it is released, because the release is seen by every flip-flop on the same edge. The lab designs use a synchronous, active-high reset. Flight designs often take an asynchronous reset into the device, synchronise its release through two flip-flops and distribute the synchronised version, which combines a reset that works with no clock running and a release that is clean.

**Explicit clock-domain crossings.** A signal that passes from one clock domain to another can arrive during the receiving flip-flop's setup window and leave it metastable. Single-bit control signals cross through two (or three) flip-flops in the receiving domain; multi-bit values cross through a handshake or a dual-clock FIFO with Gray-coded pointers. The watchdog's kick input, which comes from the processor's clock domain, is an example; the lab design assumes it has already been synchronised to the watchdog clock, and Problem 12.2 asks the reader to find what goes wrong when it has not.

**Fully specified state machines.** Every state has a defined successor for every input, and unused encodings lead back to a safe state. In a radiation environment a flip-flop upset can put a state register into an encoding the designer never used; Chapter 11 covers the encodings and protections that handle that.

**Names, widths and parameters.** Widths come from parameters instead of literals, so the watchdog can be simulated at a scale of 30 cycles and synthesised at 360 000 000 cycles from the same source. The watchdog examples in Sections 12.3, 12.6 and 12.7 use this to run one source at both scales.

VHDL or Verilog? European space practice has long favoured VHDL, and the GRLIB library that contains the LEON and NOEL-V processors is written in it [GRLIB] [NOEL-V]. The open synthesis flow reads Verilog natively and VHDL only through a plug-in that the WebAssembly builds used here do not include. The chapter therefore writes the watchdog in both languages, simulates the VHDL version with GHDL, and synthesises the Verilog versions of every block. A reader who prefers VHDL loses nothing in simulation and can add the GHDL plug-in for synthesis on a native installation.

## 12.3 Simulation with GHDL, Icarus Verilog, Verilator and cocotb

Simulation answers the question "does the design do what I meant on these inputs?" It is the cheapest form of verification, and its value depends on the inputs it is given.

### 12.3.1 A self-checking testbench

A testbench that only produces waveforms for a person to inspect does not scale beyond a few hundred cycles. A self-checking testbench compares the design's outputs with a reference and reports pass or fail. For the watchdog, the reference is a cycle-level model in Python that applies the same stimulus with the same timing; for the SEC-DED codec it is the encoder of Chapter 5.

The watchdog testbench in VHDL (`tb_wdt.vhd`) scales the design to the simulator's tick: a timeout of 30 cycles and a window of 5 cycles, so one clock cycle stands for one second of the EOSAT-1 simulator. It holds reset for two cycles, kicks at cycles 12, 22, 32 and 42, stops kicking, and kicks once more at cycle 106, early in the window. GHDL reports bites at cycles 74, 104 and 108, and the Python model predicts the same three, with the third flagged as an early-kick bite. The last valid kick was sampled on the clock edge of cycle 43, and the bite was raised on the edge of cycle 73: exactly 30 cycles, the configured timeout. Figure 12.2 draws the waveform from GHDL's value-change dump.

![Figure 12.2](figures/out/fig_S6_12_2_wd_wave.png)

**Figure 12.2** — GHDL simulation of the VHDL watchdog at simulator scale (timeout 30 cycles, window 5 cycles). Four valid kicks keep it quiet; 30 cycles after the last one it bites, restarts, bites again 30 cycles later, and an early kick at cycle 106 bites at once. Rendered from the value-change dump of `analysis/ch12_fpga_flow.py` (`figures/scripts/fig_S6_12_2_wd_wave.py`).

### 12.3.2 Python testbenches with cocotb

cocotb runs a simulator underneath and drives the design from Python coroutines, so a testbench can use any Python library [cocotb]. The SEC-DED test (`cocotb_secded/test_secded.py`) applies a data word, reads the encoder output, compares it with the Python encoder, then flips each of the 39 codeword bits in turn and checks that the decoder returns the original word with its "corrected" flag set. It does this for the Chapter 5 word 0x0801C000 and 200 random words, 7 839 single-error cases in all, then applies all 741 double-error patterns to 20 words, 14 820 cases, each of which must raise the "uncorrectable" flag. The run passes every case in about two seconds, and the codeword for 0x0801C000 is 0x0500710012, the value `analysis/ch05_secded.py` computed in Chapter 5. The hardware and the textbook derivation therefore implement the same code.

### 12.3.3 Event-driven against cycle-based simulation

Icarus Verilog and GHDL are event-driven: they evaluate a signal whenever one of its inputs changes, which handles any timing construct in the language but costs time on large designs. Verilator compiles the design into a C++ model evaluated once per clock edge. On a self-checking testbench that encodes, corrupts and decodes 10⁶ random words, Icarus took 98.24 s and the Verilator executable 0.53 s, a factor of 183.7, after a 5.2 s compilation. These are wall-clock times on the machine that ran the script and will differ on another; the ratio, of order a hundred or more, carries over. A design team uses an event-driven simulator for small unit tests and for VHDL, and Verilator for long regressions, fault-injection campaigns and software-in-the-loop work where flight software runs against a model of the hardware (Chapter 14).

Verilator also lints. Run with all warnings on the SEC-DED wrapper, it reported that the decoder's syndrome output is not used in the registered wrapper, and that the file name does not match the first module name. Neither is a bug, but the first is the kind of warning that, on a flight design, should be either fixed or recorded with a reason, because an unused output of a decoder sometimes means a missing error report.

## 12.4 Synthesis with Yosys

Synthesis maps the design onto the primitives of the target. Two results from the lab show what a designer reads in the report and what the tool may do without asking.

### 12.4.1 Reading the resource report

The 32-bit parity function of Chapter 10 makes a good first case, because its minimum cost is known. A tree of four-input LUTs needs at least $\lceil (32-1)/(4-1) \rceil$ = 11 LUTs. With its default script, which ends in the ABC9 mapper, Yosys uses 12 LUT4s. With the `-noabc` option, which skips that mapper, it uses 21, the figure Chapter 10 reports. The difference is the value of the logic optimiser: without it, each two-input exclusive-OR tends to take a LUT of its own. Every other result in this chapter uses the default script.

Table 12.1 lists the resources of the four lab blocks and the reference counters, each wrapped so that it fits the 39 user pins of the UP5K's 48-pin package.

**Table 12.1** — Resources and maximum clock frequency of the lab designs on the iCE40 UP5K (Yosys 0.71 `synth_ice40`, nextpnr 0.11, seed 1). Logic cells (LC) are the device's logic elements, each holding one LUT4, one flip-flop and one carry cell; the UP5K has 5 280 of them and 30 block RAMs.

| Design | LUT4 | Flip-flops | Carry | BRAM | Logic cells | Fmax (MHz) |
|---|---|---|---|---|---|---|
| Watchdog, 30 s at 12 MHz (`wdt_top`) | 43 | 31 | 48 | 0 | 68 | 53.9 |
| SEC-DED encoder and decoder with built-in self-test (`secded_bist`) | 308 | 182 | 13 | 0 | 448 | 25.4 |
| 16-bit counter, simplex (`simplex_top`) | 16 | 16 | 14 | 0 | 19 | 102.5 |
| 16-bit counter, TMR as written (`tmr_top`) | 32 | 16 | 14 | 0 | 35 | 78.4 |
| 16-bit counter, TMR with preserved copies (`tmr_keep_top`) | 32 | 48 | 14 | 0 | 83 | 63.3 |
| Scrub engine, 256 words (`scrub_top`) | 390 | 117 | 104 | 3 | 418 | 20.9 |

*[Source: `analysis/results_ch12.json`, produced by `analysis/ch12_fpga_flow.py`.]*

The watchdog's 31 flip-flops are its 29-bit counter (360 000 000 needs $\lceil \log_2 360\,000\,000 \rceil$ = 29 bits) and the two output registers. Its 48 carry cells come from the incrementer and the two magnitude comparisons (the timeout and the window), each of which Yosys builds on the carry chain.

### 12.4.2 When synthesis removes the redundancy

The fourth row of Table 12.1 is the more instructive. The TMR counter of `tmr.v` stores three copies of the count, votes them, adds one and loads the result into all three copies. As written, all three copies receive the same input on every clock edge. Yosys's `opt_merge` pass finds three flip-flops with identical inputs and merges them into one, which is correct optimisation of logic and the end of the redundancy: the netlist has 16 flip-flops, the same as the simplex counter, and a voter whose three inputs are the same wire. The RTL simulation and the formal proof of Section 12.6 both pass, because they work on the source and never see the netlist.

The fix is to tell the tool that the copies are meant. The `tmr_counter_k` variant puts each register copy in its own module marked `keep_hierarchy`, and the synthesised design then has 48 flip-flops. Chapter 11's counters use the same attribute for the same reason. Even then, one shared incrementer feeds all three copies, because the expression `v + 1` appears once; a single upset in that logic during the cycle it is used corrupts all three copies alike. Global TMR (Chapter 11) triplicates the incrementer and the voter as well.

With the copies preserved, the TMR counter uses 4.37 times the logic cells of the simplex counter, three times the flip-flops and twice the LUTs, and reaches 0.62 of its maximum frequency because the voter sits in the feedback path. Chapter 11 compares these overheads with the handbook estimate [ECSS-E-HB-20-40A].

For a flight design this becomes a verification step: after synthesis, count the flip-flops of every protected register and compare the count with three times the protected width. A vendor flow for radiation-tolerant FPGAs has options that insert and preserve TMR automatically, and its reports show the triplicated registers; an open flow leaves the designer to check.

## 12.5 Place and route with nextpnr; bitstreams with IceStorm

### 12.5.1 Placement

nextpnr places by simulated annealing followed by analytical refinement, then routes by negotiated congestion [Shah-2019]. Figure 12.3 shows where it put the preserved TMR counter on the UP5K: the 83 logic cells occupy a patch of about four by five tiles, with the three register copies interleaved among each other and with the voter.

![Figure 12.3](figures/out/fig_S6_12_3_tmr_placement.png)

**Figure 12.3** — Placement of the TMR counter with preserved copies on the iCE40 UP5K, from nextpnr's routed design: logic cells coloured by the copy or function they implement. Rendered from `analysis/hdl_ch12/build/tmr_keep_top_routed.json` (`figures/scripts/fig_S6_12_3_tmr_placement.py`).

Interleaving is what a timing-driven placer does to shorten the voter's feedback paths, and in a radiation environment it is a weakness. One heavy ion can deposit charge in neighbouring cells; if two copies of the same bit sit in adjacent logic cells, a single strike can upset both, which is the two-copy fault that defeats TMR (Section 12.6). Radiation-hardened flows separate the copies into regions of the die, at some cost in timing. The open flow has no automatic option for this, but nextpnr accepts placement constraints, and Problem 12.9 asks the reader to separate the copies by hand and measure the cost in maximum frequency.

### 12.5.2 Timing

A synchronous design works if every path between flip-flops settles within one clock period, minus setup time and clock skew. nextpnr's timing analysis reports the maximum frequency at which that holds. Every lab design meets the board's 12 MHz clock with slack: the scrubber, the slowest at 20.9 MHz, has a period of 47.8 ns against the 83.3 ns available, 35.5 ns of slack. The SEC-DED codec's 25.4 MHz comes from the decoder: a six-level exclusive-OR tree for the syndrome, a comparison of the syndrome against 38 bit positions and the multiplexer that corrects the selected bit, all in one clock period. The GR712RC's memory controller does the same work in its own silicon at 80 MHz or more [GR712RC]; on the iCE40 the decoder would be pipelined over two cycles if it had to run faster.

The analysis is valid for the conditions the timing model represents. A flight FPGA's timing is signed off at the worst corner of process, voltage and temperature, and for some radiation-tolerant families after the delay degradation expected at the end-of-life dose. The open iCE40 timing model has a single corner, so its frequencies are nominal values.

### 12.5.3 The bitstream

`icepack` converts nextpnr's text output into the 104 090-byte binary the UP5K loads. On the lab board the file goes into a serial flash beside the FPGA, which loads it at power-up. That arrangement, an SRAM-based FPGA configured from external flash at every power cycle, is the one whose configuration upsets Chapter 11 scrubs. The flash-based RTG4-class FPGA proposed for EOSAT-1's payload interface [EXTENSION E8] holds its configuration in the fabric itself and does not load at power-up [RTG4].

## 12.6 Formal verification with SymbiYosys

A simulation exercises the inputs someone thought of; a formal proof covers all of them, within its assumptions. SymbiYosys takes assertions written in the HDL, builds a model of the design and asks a solver whether any input sequence violates them [SBY].

### 12.6.1 Properties and the proof method

The watchdog's properties are written in `wdt.v` under `ifdef FORMAL`. A short piece of specification logic counts the cycles of silence since the last kick, reset or timeout; it is written from the requirement, independently of the design's own counter. Five assertions follow:

- **P1.** The counter never passes TIMEOUT − 1, so a bite cannot be late.
- **P2.** The design's counter equals the specification's count of silent cycles.
- **P3.** Every bite has exactly one of two causes: an early kick in the previous cycle, or TIMEOUT silent cycles.
- **P3b.** TIMEOUT silent cycles always produce a bite; the watchdog never misses.
- **P4.** A kick inside the window never bites.

The proof uses *k*-induction. The base case checks that no assertion fails in the first *k* cycles after reset. The induction step checks that if the assertions held for *k* consecutive cycles from any state at all, they hold in the next one. If both succeed the property holds for every reachable state, however long the run. The induction step often fails on states that cannot be reached but satisfy the assertions; the remedy is to add assertions that rule them out, which P2 does here by tying the design's counter to the specification.

### 12.6.2 Results

With *k* = 4 the proof succeeds at the scaled parameters (30 cycles, 5-cycle window) and at the flight-scale parameters (360 000 000 cycles, 6 000 000-cycle window) in about one second each. The induction proof does not depend on the size of the timeout, because P2 makes the state space inductive whatever the counter's width; a simulation, by contrast, would have to run 360 000 000 cycles to reach a single timeout and would cover one input sequence per run. A cover statement that asks for a timeout bite is reached in the scaled design, which shows the property set is not satisfied vacuously by a design that never bites.

To check that the proof can fail, the script makes a mutant with one character changed: the timeout comparison uses TIMEOUT instead of TIMEOUT − 1, so the watchdog bites one cycle late. With the base case extended to 40 cycles the solver finds a counterexample in the base case: the mutant's counter reaches 30, violating P1, after 30 silent cycles. Checking that the proof fails on a known bug is a cheap test that the property set actually constrains the design.

The TMR counter's proof shows the other side of formal verification: a proof is only as general as its assumptions. Under the single-event hypothesis (in any cycle at most one of the three stored copies may be corrupted, by any bit pattern) the proof shows that the voted output always equals a fault-free golden counter and that the three copies agree again on the next clock edge. With the hypothesis relaxed to allow two copies to be corrupted in the same cycle, the solver finds a counterexample in the base case at once. The design is correct; the guarantee is exactly as strong as the hypothesis that one particle never upsets two copies of a bit, and the physical separation of the copies (Section 12.5.1) is what supports that hypothesis. And, as Section 12.4.2 showed, the proof runs on the source: it says nothing about a netlist from which synthesis has removed two of the copies.

### 12.6.3 What formal proof is good for

Formal proof suits control logic with crisp requirements: watchdogs, arbiters, bus protocol checkers, voters, the state machines of memory controllers. It suits datapaths less well, because a property such as "decodes every single error" is easier to check exhaustively by simulation, as the SEC-DED test did with 7 839 cases. On a flight FPGA, formal results are evidence alongside simulation coverage in the verification report that ECSS-E-ST-20-40C asks for [ECSS-E-ST-20-40C], and their assumptions belong in that report too.

## 12.7 Lab: four blocks from the EOSAT-1 OBC

### 12.7.1 Windowed watchdog

EOSAT-1's configuration gives a 30 s watchdog period (`obdh.yaml watchdog_period_ticks 30` at `mission.yaml sim_tick_hz 1.0`); manual 04 says 10 s, and S6 quotes the configuration (inconsistency I2 of the volume's extension list). The configuration says nothing about a window. A simple watchdog bites only if the software stops kicking; a windowed one also bites if the software kicks too soon, which catches a runaway loop that kicks on every pass. The lab design opens the window 0.5 s after each kick [ASSUMPTION: a lab choice for a 1 Hz kick from the flight software; S7 owns the actual kick schedule].

> **Worked example 12.1. The EOSAT-1 watchdog in HDL.**
>
> **Inputs.** Timeout 30 s (`obdh.yaml`, I2); window opening 0.5 s [ASSUMPTION, above]; lab clock 12 MHz (iCE40 lab board, E9); behaviour as manual 04 §2.2 and §3.4: a bite resets the OBC.
>
> **Method.** Express both times in cycles: $N_T = 30 \times 12 \times 10^6$ = 360 000 000 and $N_W = 0.5 \times 12 \times 10^6$ = 6 000 000. Write the counter and the two comparisons (`wdt.v`, Section 12.2 rules); simulate at a scale of 30 and 5 cycles with GHDL against a Python model (Section 12.3.1); prove P1 to P4 at both scales (Section 12.6); synthesise, place and route for the UP5K.
>
> **Result.** Counter width 29 bits. GHDL bites 30 cycles after the last valid kick and immediately after an early kick, matching the model. The proof holds at both scales; the off-by-one mutant fails. The watchdog uses 43 LUT4s, 31 flip-flops and 48 carry cells, 68 logic cells or 1.3 % of the UP5K, and reaches 53.9 MHz, 4.5 times the 12 MHz clock.
>
> **Sanity check.** Bits: $2^{28}$ = 268 435 456 < 360 000 000 < $2^{29}$ = 536 870 912, so 29 is the minimum. Flip-flops: 29 + 2 = 31, as reported. The proof of P3b (silence for $N_T$ cycles always bites) is the hardware statement of the watchdog contract that S7 receives in Section 14.6: software must kick no earlier than 0.5 s and no later than 30 s after its previous kick.

The hardware watchdog of a real OBC differs from this one in two ways that the HDL can show but the lab cannot test. It runs from its own oscillator, so that a failure of the processor's clock does not stop it, and its bite reaches the processor's reset through logic that the processor's software cannot disable. EOSAT-1's simulator has a `watchdog_disable` command (S8.1 function 60), useful for testing but a hazard in flight; Section 14.5 shows what else the campaign found about the watchdog's arming.

### 12.7.2 SEC-DED encoder and decoder

> **Worked example 12.2. SEC-DED (39,32) in hardware.**
>
> **Inputs.** The extended Hamming code of Chapter 5: check bits at Hamming positions 1, 2, 4, 8, 16 and 32 of a 38-position word, data in the remaining 32 positions, overall parity at codeword bit 0 [Hamming-1950]; reference implementation `analysis/ch05_secded.py`.
>
> **Method.** Encoder: place the data bits, compute each check bit as the parity of the positions whose index has that bit set, then the overall parity. Decoder: compute the six-bit syndrome as the exclusive-OR of the indices of the set bits and the overall parity; odd parity with a syndrome inside the word means a single error at that position, which is corrected; even parity with a non-zero syndrome means a double error, which is flagged. Both are written as loops in Verilog functions that synthesis unrolls (`secded.v`). Verify with cocotb against the Python model; build a self-test wrapper (an LFSR makes words, a second counter selects the bit to corrupt) and synthesise it.
>
> **Result.** 7 839 single-error cases corrected and 14 820 double-error cases flagged, with no failures; codeword of 0x0801C000 = 0x0500710012, as Chapter 5. The self-test design uses 308 LUT4s and 182 flip-flops (448 logic cells) and reaches 25.4 MHz.
>
> **Sanity check.** Counts: 201 words × 39 bits = 7 839 single errors; 20 words × 741 pairs = 14 820, where 741 = 39 × 38 / 2. LUT bound for one check bit: each check bit is the parity of about 19 positions, so at least $\lceil 18/3 \rceil$ = 6 LUT4s, 36 for the six check bits plus about 11 for the overall parity; the encoder is a modest part of the 308, the rest being the decoder's syndrome, its comparison against 38 positions, the correction multiplexer and the self-test registers.

### 12.7.3 TMR voter and protected counter

The voter is one line of HDL, $y = ab + ac + bc$ for each bit, and the counter around it is three registers, a voter and an incrementer. Sections 12.4.2 and 12.6.2 have already shown that synthesis merges unprotected copies, that the proof holds only under the single-event hypothesis, and that the placer interleaves the copies unless told otherwise. A fault-injection testbench can apply the same hypothesis statistically. The `inj0`, `inj1` and `inj2` ports exist for that purpose: they XOR a mask into a copy in a chosen cycle, which is how a testbench imitates an upset without changing the design's logic. Problem 12.7 asks the reader to write that campaign.

### 12.7.4 Memory scrub engine

The scrubber (`scrub.v`) walks a memory of 256 SEC-DED words. For each word it reads the codeword, decodes it, writes the corrected codeword back if a single error was found, counts corrected and uncorrectable words, and pulses an output to the processor for an uncorrectable word. One visit takes four clock cycles, and a programmable gap between visits sets the scrub period

$$T_{\mathrm{scrub}} = D\,(4 + G)$$

clock cycles for a memory of $D$ words and a gap of $G$ cycles. Its memory is three block RAMs (256 words × 39 bits in 16-bit-wide RAMs needs three), and the whole engine uses 418 logic cells and runs at 20.9 MHz.

The fault-injection testbench (`tb_scrub.v`) flips a random bit of a random word with probability $p$ per clock cycle, a Bernoulli approximation of a Poisson upset process. When the scrubber reports an uncorrectable word, the testbench reloads it, as a ground memory load would, so every visit to a word starts a fresh interval. Chapter 8 predicts the outcome. If each word receives on average

$$m = \frac{p\,T_{\mathrm{scrub}}}{D}$$

upsets between visits, the number of upsets in an interval is Poisson with mean $m$, and a SEC-DED word becomes uncorrectable when it holds two or more errors:

$$P_{\ge 2} = 1 - e^{-m}\left(1 + m\right) \approx \frac{m^2}{2}$$

This closed form is an upper bound for the detected count. Two upsets in the same bit cancel (probability 1/39 for two upsets), and three or more errors leave an odd error weight that the decoder misreads as a single error. A Python Monte Carlo that draws the Poisson count and flips random distinct-or-repeated bits in a 39-bit word (400 000 intervals per case) gives the exact probability that the decoder flags the word. Table 12.2 compares the three. Figure 12.4 compares the simulated losses with both models.

**Table 12.2** — Scrub-engine fault-injection campaign, 10⁶ clock cycles per case, 256-word memory (`analysis/ch12_fpga_flow.py`). Case A: $p$ = 12 500 upsets per 10⁶ cycles, no gap ($T_{\mathrm{scrub}}$ = 1 024 cycles, $m$ = 0.05). Case B: same upset rate, period doubled ($G$ = 4, $m$ = 0.10). Case C: period as A, upset rate doubled ($m$ = 0.10).

| Case | Upsets injected | Visits | Corrected | Uncorrectable (RTL) | Monte Carlo, exact model | Closed form $P_{\ge 2}$ × visits |
|---|---|---|---|---|---|---|
| A | 12 482 | 250 000 | 11 877 | 287 | 266.9 | 302.3 |
| B | 12 482 | 125 000 | 11 278 | 568 | 553.4 | 584.9 |
| C | 24 947 | 250 000 | 22 596 | 1 097 | 1 106.9 | 1 169.7 |

*[Source: `analysis/results_ch12.json`.]*

![Figure 12.4](figures/out/fig_S6_12_4_scrub_campaign.png)

**Figure 12.4** — Uncorrectable words found by the scrub engine in RTL simulation (with ±√N bars) against the exact-model Monte Carlo and the closed-form Poisson bound, for the three cases of Table 12.2 (`figures/scripts/fig_S6_12_4_scrub_campaign.py`).

The simulation agrees with the exact model within its counting noise: case A is 20 above the Monte Carlo value with a Poisson standard deviation of about 16, case B 15 above with about 24, case C 10 below with about 33. The closed form is high by 4 to 6 %, as expected from cancellation and odd-weight misreads. Doubling the scrub period at a fixed upset rate (A to B) raised the uncorrectable probability per visit by a factor of 3.96 in simulation and 3.87 in closed form, close to the factor 4 of the $m^2$ law; per unit time it raised the uncorrectable count by 1.98, because there were half as many visits. That is Chapter 8's $T^2$ law observed in a hardware model: the uncorrectable rate per unit time is proportional to the scrub period, for a fixed upset rate.

The corrected counts carry one more detail. In case A, 11 877 corrections and 287 uncorrectable words account for 12 451 of the 12 482 upsets (counting two per uncorrectable word); the remaining few were cancelled by a second hit on the same bit or arrived in the cycle between a word's read and its write-back, when the write of the corrected codeword overwrites them. The second effect is a real property of read-correct-write scrubbing and a reason flight memory controllers block writes to a word while it is being scrubbed.

At EOSAT-1 scale the same engine would visit 67 108 864 words of 32 data bits in 256 MiB. At 80 MHz and four cycles per visit a full pass takes 3.36 s at the most aggressive setting; the configuration's 20-minute pass (E2) needs a gap of about 1 427 cycles per visit and occupies the memory for 0.28 % of the time. Chapter 8's 0.070 % of bus bandwidth counts one transfer per word; the factor of 4 is the four cycles of a read, a check and a write per visit.

## 12.8 From lab to flight: vendor tools, tool qualification and ECSS evidence

The open flow did everything a laboratory needs: it simulated, proved, synthesised, placed, timed and configured. A flight FPGA asks for more, and it is worth being exact about the gap.

**The target device.** The open flow supports the iCE40 and ECP5 families completely, and other families partly [nextpnr] [Shah-2019]. Radiation-tolerant flight families, such as the flash-based RTG4 proposed for EOSAT-1 [RTG4] or SRAM-based space-grade devices with soft-error mitigation controllers [AMD-PG036], are implemented with their vendors' tools, because only those tools know the devices' bitstreams, timing models and hardened features. An open flow can still carry a flight project a long way: simulation with GHDL, Verilator and cocotb, formal checking with SymbiYosys and lint all work on the RTL whatever the target.

**Timing sign-off.** A flight design is signed off at the worst corner of process, voltage, temperature and radiation, with the vendor's characterised models. The single-corner iCE40 model gives nominal numbers only.

**Mitigation insertion and preservation.** Vendor flows for space devices insert TMR, protect state machines and preserve redundancy through synthesis, and report what they did. Section 12.4.2 showed that the open flow will remove redundancy unless told otherwise, so the designer must check the netlist.

**Tool confidence.** ECSS-E-ST-20-40C and ECSS-Q-ST-60-03C ask for a documented development flow, with verification evidence, reviews and product assurance on the design and its IP cores [ECSS-E-ST-20-40C] [ECSS-Q-ST-60-03C]. They leave room for open tools, provided the project shows that a tool's output can be trusted, either through the tool's track record and version control or by independent checks of its output. Two independent checks are natural in an open flow: equivalence checking of the synthesised netlist against the RTL (Yosys has an equivalence-checking framework [Yosys-docs]) and gate-level simulation of the netlist with the same testbenches that passed on the RTL.

**IP and licences.** GRLIB, which carries the LEON3 and NOEL-V processors and SpaceWire and CAN cores, is available under the GPL and under commercial licences [GRLIB] [NOEL-V]; a project must decide which licence applies before it ships a bitstream containing a GPL core.

Table 12.3 summarises what each flow provides as evidence for a flight design review.

**Table 12.3** — Evidence an FPGA design review expects, and where it comes from in an open and in a vendor flow.

| Evidence | Open flow (this chapter) | Vendor flow for a flight device |
|---|---|---|
| RTL simulation with coverage | GHDL, Icarus, Verilator, cocotb | Same tools, or the vendor's simulator |
| Formal property proofs | SymbiYosys with an SMT solver | Same, or a commercial formal tool |
| Lint and coding-rule check | Verilator lint, GHDL warnings | Commercial lint with a rule set |
| Synthesis report, resources | Yosys `stat` | Vendor synthesis report |
| Mitigation inserted and preserved | Manual, checked by counting registers | Tool option with report |
| Timing at worst corner | Nominal, one corner (iCE40) | Characterised corners, end-of-life derating |
| Netlist equivalence to RTL | Yosys equivalence check, gate-level simulation | Vendor or commercial equivalence checker |
| Bitstream for the flight part | Not available for space families | Vendor tool |

The practical arrangement for a small mission is to do as much as possible in the open flow, which every student and engineer can run and reproduce, and to use the vendor tool for the steps only it can do. The lab blocks of this chapter, re-targeted to a flight device, would keep their RTL, their testbenches and their proofs.

## Summary

The open FPGA flow takes a design from HDL to a configured iCE40 with free tools: GHDL, Icarus Verilog and Verilator to simulate, cocotb for Python testbenches, Yosys to synthesise, nextpnr to place and route, IceStorm to write the bitstream and SymbiYosys to prove properties. The EOSAT-1 watchdog, 30 s at 12 MHz with a 0.5 s window, needs a 29-bit counter, uses 68 logic cells, reaches 53.9 MHz, and is proven to bite exactly 30 s after its last valid kick for every input sequence; a one-character mutant fails the same proof. The SEC-DED (39,32) codec passes 7 839 single-error and 14 820 double-error cases against the Chapter 5 model. Synthesis merges the registers of a naively written TMR counter into one, so redundancy has to be preserved explicitly and checked in the netlist; with the copies preserved the counter costs 4.37 times the logic cells of the simplex version, and its proof holds only under the single-event hypothesis. A scrub engine under random fault injection loses words at the rate the exact Poisson model predicts and shows the $m^2$ dependence of Chapter 8. Open tools cover simulation, proof and lint for any target; synthesis, timing sign-off and bitstreams for radiation-tolerant flight families remain with the vendors' tools.

## Problems

**12.1** Write a cocotb testbench for a CRC-16/CCITT-FALSE block (polynomial 0x1021, preset 0xFFFF) that processes one byte per clock. Using the check string "123456789", what value must the testbench expect at the end?

**12.2** A watchdog's kick input comes straight from a processor clocked at 80 MHz into a watchdog clocked at 12 MHz, without synchronisation. The kick is a pulse one 80 MHz cycle long. (a) What is the probability that a given kick is missed entirely, assuming its timing is uniform relative to the 12 MHz clock? (b) What is the cure?

**12.3** The watchdog of Worked example 12.1 is ported to a 50 MHz clock with the same 30 s timeout and 0.5 s window. How many counter bits does it need, and how many flip-flops in total?

**12.4** nextpnr reports 20.9 MHz for the scrub engine on a 12 MHz board. (a) What is the slack in nanoseconds? (b) If the scrubber had to run at 40 MHz, by how much would the critical path have to shrink, in nanoseconds?

**12.5** Write SymbiYosys assertions for a three-input majority voter of one bit: (a) the output equals any two inputs that agree; (b) the output never equals the minority value when exactly one input differs. How many input combinations does an exhaustive check need?

**12.6** Using the run times of Section 12.3.3, how long would Icarus and Verilator take to run a regression of 2 × 10⁸ vectors of the same testbench?

**12.7** A fault-injection campaign on the scrubber is to demonstrate, with 95 % confidence and zero failures, that at least 99 % of single upsets are corrected. How many injections are needed? (Use the zero-failure rule of Chapter 14.)

**12.8** Using Table 12.1, what fraction of the UP5K's logic cells does each lab block use? Could all six designs fit on one device together?

**12.9** The TMR counter's placement (Figure 12.3) interleaves the three copies. Suppose a placement constraint puts each copy in its own region and adds 4 ns to the voter's feedback path. Starting from 63.3 MHz, what is the new maximum frequency?

### Answers

**12.1** 0x29B1 (the check value used in `analysis/ch05_secded.py`).

**12.2** (a) A 12.5 ns pulse sampled by an 83.3 ns clock is caught only if a 12 MHz edge falls inside it: probability 12.5/83.3 = 0.15, so about 85 % of kicks are missed. (b) Stretch the kick to at least two 12 MHz periods in the 80 MHz domain (or toggle a level), then pass it through a two-flip-flop synchroniser and an edge detector in the 12 MHz domain.

**12.3** $30 \times 50 \times 10^6$ = 1.5 × 10⁹ cycles; $2^{30}$ = 1.07 × 10⁹ < 1.5 × 10⁹ < $2^{31}$, so 31 bits, and 33 flip-flops with the two output registers.

**12.4** (a) 1/12 MHz − 1/20.9 MHz = 83.3 − 47.8 = 35.5 ns. (b) 47.8 − 25.0 = 22.8 ns.

**12.5** (a) `assert ((a == b) -> (y == a)); assert ((a == c) -> (y == a)); assert ((b == c) -> (y == b));` (b) follows from (a) for one bit, because with one input different the other two agree. Exhaustive check: 2³ = 8 combinations per bit.

**12.6** Scaling 98.24 s and 0.53 s per 10⁶ vectors by 200: Icarus 19 648 s (5.5 h), Verilator 106 s plus the 5.2 s build.

**12.7** $n = \ln(0.05)/\ln(0.99)$ = 298.1, so 299 injections with no failure.

**12.8** Watchdog 1.3 %, SEC-DED self-test 8.5 %, simplex counter 0.4 %, TMR as written 0.7 %, TMR preserved 1.6 %, scrubber 7.9 % (and 3 of 30 BRAMs). Together 1 071 cells, 20.3 % of 5 280; they would fit, though the 39 user I/O of the 48-pin package would need sharing.

**12.9** Period 1/63.3 MHz = 15.8 ns; plus 4 ns gives 19.8 ns, so about 50.5 MHz.
