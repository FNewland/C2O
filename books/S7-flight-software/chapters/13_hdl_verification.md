# Chapter 13 — HDL Verification and Radiation Mitigation

Chapter 12 put four functions of EOSAT-1 into the companion FPGA of extension E-1: the TM channel encoder, the TC decoder with its CLTU search and BCH decoding, the independent watchdog, and a CRC checker on the boot-loader image path. Writing the VHDL was the smaller part of the job. A design in logic cannot be patched by a memory load in the way the flight software of Chapter 11 can, and an error in the TC decoder can leave the spacecraft unable to hear the ground. This chapter shows how an FPGA design is verified before it is committed: how testbenches compare the design with a reference model, how coverage tells the team when to stop testing, how formal tools prove properties that no amount of simulation can, and how timing analysis and lint close the gap between simulation and silicon. The second half turns to radiation: what upsets do to configuration memory and user logic, what triple modular redundancy (TMR), safe state machines and scrubbing buy, and what they cost on a flash-based device whose configuration is already immune to upsets.

Every worked example in this chapter was run. The BCH codeblock encoder of the TC path is written in VHDL, simulated with GHDL against a reference model written from CCSDS 231.0-B-4, and compared with the simulator's own encoder, which the plan for this volume had named as the golden model. That comparison produced the most important result of the chapter, and it is reported as a design-review finding.

## Learning outcomes

By the end of this chapter you will be able to:

1. Write self-checking testbenches with reference models, in VHDL and in Python (cocotb), and explain why the reference model must itself be verified against the standard.
2. Define a functional coverage model for an FPGA function, measure code and functional coverage, and decide when coverage is closed.
3. State safety properties of finite-state machines and prove them with bounded model checking and k-induction, including the strengthening invariants that make the proof tractable.
4. Apply TMR, EDAC, safe FSM encoding and scrubbing following ECSS-E-HB-20-40A, estimate their benefit with closed-form and Markov models, and judge when they are worth their area.

---

## 13.1 Verification planning for FPGAs

ECSS-E-ST-20-40C sets out the engineering of ASICs, FPGAs and IP cores as a sequence of phases with reviews, and it expects a verification plan to exist before detailed design starts [ECSS-E-20-40]. Its product-assurance companion, ECSS-Q-ST-60-03C, asks for evidence that the verification was planned, executed and reviewed, including the coverage achieved [ECSS-Q-60-03]. Neither standard tells a team which tests to write. That is the job of the verification plan, and for a small team the plan can be short, provided it answers five questions for each function.

1. **What is the specification?** For the TC decoder, CCSDS 231.0-B-4 defines the CLTU, the start and tail sequences and the BCH codeblock [CCSDS-231]; Chapter 12 adds the register interface to the processor. Every requirement in the plan points to a clause or a register.
2. **What is the reference?** A model that produces the expected output for any input. For CCSDS functions the reference is a software implementation of the standard. Section 13.2.2 shows why the choice of reference model is itself a verification decision.
3. **Which methods?** Simulation with directed and constrained-random tests, formal proof of control properties, static timing analysis, lint and code review, and finally testing on the board (section 13.7).
4. **When is it finished?** Coverage goals, stated in advance: 100 % statement and branch coverage of the RTL, 100 % of a declared functional coverage model, every formal property proven or bounded to a stated depth.
5. **Who checks?** For the category B functions of Chapter 2 (the TC decoder and the watchdog), someone other than the designer writes or reviews the testbench.

A useful discipline from software practice carries over directly: the verification engineer writes the tests from the specification and does not read the RTL to do so. A testbench written by reading the VHDL tends to confirm what the VHDL does, which is exactly the property that needs no confirming. Table 13.1 is the resulting verification plan for the EOSAT-1 FPGA functions.

**Table 13.1** — Verification plan for the EOSAT-1 FPGA functions (E-1). Category from Chapter 2, WE2.1.

| Function | Category | Reference model | Simulation | Formal | Closure criterion |
|---|---|---|---|---|---|
| TC decoder: CLTU search, BCH decode, frame extraction | B | CCSDS 231.0-B-4 model in Python (section 13.2.2) | directed + constrained random, cocotb | start-sequence FSM never skips a codeblock; tail detection ends the CLTU | 100 % statement and branch; 129-bin functional model (section 13.3) |
| TM encoder: VC multiplexer, ASM, randomiser, RS(255,223) | C | CCSDS 131.0-B-5 and 132.0-B-3 model | directed + random frames | VC frame counts increment by one per frame of that VC | 100 % statement; every VC and idle path |
| Independent watchdog and reconfiguration | B | the requirement itself (timeout, reset, unit switch) | directed timing tests | reset within the timeout of the last kick (section 13.4) | all properties proven unbounded |
| Boot image CRC-16 checker | B | `crc16_ccitt` and the standard check value (Chapter 12) | check value, random images | none needed | 100 % statement; check value |

*[Source: functions from extension E-1; categories from Chapter 2; standards as cited.]*

---

## 13.2 Testbenches and reference models

A testbench is a program that drives the design under test (DUT), observes its outputs and decides whether they are right. The last part is what makes it self-checking: a testbench that prints waveforms for an engineer to inspect does not scale beyond a handful of cases and cannot be rerun unattended after every change. A self-checking testbench has four parts, shown in Figure 13.1: a stimulus generator, a driver that turns abstract transactions into pin wiggles on clock edges, a monitor that turns pin activity back into transactions, and a scoreboard that compares what the DUT produced with what a reference model says it should have produced. A coverage collector watches the same transactions and records which interesting cases have occurred.

![Figure 13.1](figures/out/fig_s7_13_1_cocotb.png)

**Figure 13.1** — Architecture of a self-checking testbench with a Python reference model. The stimulus goes both to the design under test (through the driver) and to the reference model; the scoreboard compares the two outputs and the coverage collector records which cases were exercised.

### 13.2.1 VHDL testbenches with GHDL

GHDL is an open-source analyser, compiler and simulator for VHDL; release 6.1.0 supports VHDL-2008 fully enough for the designs in this volume and has initial VHDL-2019 support [GHDL]. A VHDL testbench is an entity with no ports. It instantiates the DUT, generates a clock, and runs one process that reads stimulus, drives the inputs and checks the outputs. The textio package lets that process read test vectors from a file, so the vectors can come from any program, which is how the reference model and the testbench are joined in the simplest flow.

The DUT for WE13.1 is the bit-serial BCH encoder of the TC path, `analysis/ch13_bch_enc.vhd`. Its core is the seven-bit shift register of the generator polynomial

$$g(x) = x^7 + x^6 + x^2 + 1 ,$$

which CCSDS 231.0-B-4 §3.3.2 defines for the (63,56) modified BCH code [CCSDS-231]. Each information bit is fed into the register with feedback $f = d \oplus s_6$; when $f = 1$ the register, shifted left, is exclusive-ORed with the taps of $x^6$, $x^2$ and $x^0$. After the 56th information bit the register holds the remainder $r(x) = x^7 i(x) \bmod g(x)$. The standard then asks for two things that are easy to miss: the seven parity bits are **complemented** before transmission (§3.3.1), and the eighth bit of the parity octet, the filler bit, is always zero (CCSDS 231.0-B-4 §3.2.3). The complement helps the receiver keep bit synchronisation and detect bit slips, since an all-zero information block would otherwise produce an all-zero codeblock [CCSDS-231].

The testbench, `analysis/ch13_tb_bch.vhd`, reads lines of the form `DDDDDDDDDDDDDD PP` (seven information octets and the expected parity octet in hexadecimal), shifts the 56 bits in most significant bit first on successive rising edges of a 20 MHz clock (the board clock of E-1), waits one nanosecond after the 56th edge for the registered output, compares, and counts. At the end it prints one line, `RESULT pass=<n> fail=<m>`, which a script can parse. The structure is the same for every design in Chapter 12: read, drive, wait for the result, compare, count, report.

### 13.2.2 cocotb with a Python reference model

cocotb is a co-simulation library that lets testbenches be written as Python coroutines; the HDL simulator (GHDL here, through its VPI interface) runs the design while Python drives and samples its signals [COCOTB]. The advantage over a file-based flow is that the stimulus, the reference model, the scoreboard and the coverage model are ordinary Python, so the test can use the same libraries as the rest of the project and can react to what the DUT does. A cocotb test for the BCH decoder looks like this in outline:

```python
@cocotb.test()
async def bch_decoder_random(dut):
    cocotb.start_soon(Clock(dut.clk, 50, units="ns").start())   # 20 MHz
    await reset(dut)
    for _ in range(N):
        data = random_bytes(7)
        block = ccsds_encode(data)                 # reference encoder
        block, case = inject_errors(block)         # clean, 1-bit, 2-bit, filler
        await drive_codeblock(dut, block)
        out, status = await read_result(dut)
        exp_out, exp_status = ccsds_decode(block)  # reference decoder
        assert (out, status) == (exp_out, exp_status), (data.hex(), case)
        coverage.sample(case)
```

The reference functions `ccsds_encode` and `ccsds_decode` in this listing are those of `analysis/ch13_bch_golden.py`, written for this chapter directly from CCSDS 231.0-B-4. The decoder computes the syndrome of the received 63-bit codeword (information bits followed by the un-complemented parity), corrects the bit whose single-error syndrome matches, and reports any other non-zero syndrome as an uncorrectable error. Because $g(x) = (x+1)(x^6+x+1)$, the code has minimum distance 4 and corrects every single-bit error while detecting every double-bit error, which the test confirms exhaustively.

The plan for this volume had a different reference in mind. The simulator already implements the TC link layers in `sim/packages/smo-rfsim/.../ccsds/`, including `bch.py` and `tc_cltu.py`, and TOOLS.md proposed that the HDL designs be verified bit-for-bit against those Python modules. Using an existing implementation as the golden model is common and attractive: it is already integrated with the ground segment, already tested, and already trusted by the people who wrote it. It is also exactly the step that a verification plan must question, because a testbench can only find disagreements between the DUT and its reference. If the reference is wrong, a correct DUT fails and a DUT built to copy the reference passes.

### 13.2.3 Worked example WE13.1: the BCH encoder and decoder against two references

**Inputs.**
- The code: $g(x) = x^7 + x^6 + x^2 + 1$, complemented parity, filler bit 0, CLTU start sequence `0xEB90`, tail `0xC5C5C5C5C5C5C579` (CCSDS 231.0-B-4 §3 and §5 [CCSDS-231]).
- The DUT: `analysis/ch13_bch_enc.vhd`, VHDL-2008, simulated with GHDL 4.1.0 (the version installed on the build machine; the documentation cited is for 6.1.0 [GHDL]).
- The simulator encoder: `smo_rfsim.ccsds.bch.encode_code_block`, `check_code_block` and `correct_code_block`.
- Stimulus: 6 edge cases (all zeros, all ones, `0x55…`, `0xAA…`, a single leading one, a single trailing one) and 10 000 random information blocks, seed 20261201.

**Method.** `analysis/ch13_bch_golden.py` (i) checks that every reference codeword has a zero syndrome; (ii) compares the simulator encoder with the reference on all 10 006 blocks; (iii) runs the reference decoder on every single-bit and every double-bit error pattern of 200 codeblocks; (iv) writes the first 1 000 reference vectors to a file and runs the VHDL testbench with GHDL; (v) reruns the same testbench with vectors produced by the simulator encoder.

**Results.**

**Table 13.2** — WE13.1 results (`analysis/ch13_bch_golden.json`).

| Check | Result |
|---|---|
| Reference codewords with zero syndrome | 10 006 of 10 006 |
| VHDL encoder against reference vectors (GHDL) | 1 000 pass, 0 fail |
| Reference decoder, single-bit errors in 63 coded positions × 200 blocks | 12 600 of 12 600 corrected to the right data |
| Reference decoder, double-bit errors (1 953 pairs × 200 blocks) | 390 600 of 390 600 detected, 0 miscorrected |
| Filler-bit flip | 200 of 200 decoded as clean (the filler bit is outside the code) |
| Simulator encoder against the reference | 10 006 of 10 006 blocks differ |
| Parity octet for all-zero information | reference `0xFE`, simulator `0x01` |
| Simulator checker on standard codeblocks | accepts 0 of 10 006 |
| Simulator corrector on 500 standard codeblocks | rejects 259; "corrects" 241 into wrong data |
| Simulator encoder checked by the simulator checker | 10 006 of 10 006 pass |
| VHDL encoder against simulator vectors (GHDL) | 0 pass, 1 000 fail |

*[Source: analysis/ch13_bch_golden.py, run 2026-12-01; CCSDS 231.0-B-4 §3.]*

The VHDL encoder agrees with the standard on every vector, and the reference decoder behaves as a distance-4 code should. The simulator's encoder disagrees with the standard on every block. Reading `bch.py` shows why: it places the remainder in the parity octet without complementing it, and it sets the filler bit to the complement of the last remainder bit instead of zero. The two codes are not compatible in either direction. A ground station built to CCSDS 231.0-B-4 talking to a decoder built like `bch.py` would see every codeblock rejected or, worse, nearly half of them "corrected" by one bit flip into a valid-looking block with different data: 241 of 500 in the sample. The single-error corrector in `bch.py` searches all 64 single-bit flips for one that passes its own check, so a standard codeblock, which sits at distance one from some codeword of the simulator's code about half the time, is altered without any indication.

**Sanity checks.** Three independent routes agree on the reference: the reference encoder's codewords are multiples of $g(x)$ (zero syndrome), the VHDL encoder written separately from the Python reproduces them bit for bit, and Chapter 12's own reference check reached the same parity octet for all-zero data (`0xFE`) by a third implementation. The double-error result is the limiting property of a distance-4 code. The failure of the simulator's vectors in the VHDL testbench is the expected mirror image of the encoder mismatch.

**What the example teaches.** The last row but one of Table 13.2 is the trap. A test suite that uses the simulator's encoder to make codeblocks and the simulator's checker to verify them passes 100 % of the time, because the two halves share the same misreading of the standard. A reference model is a design artefact in its own right and needs its own verification against the standard, preferably by someone who did not write it, and preferably with the standard's own examples where they exist. For the CRC-16 of Chapter 12 the standard check value plays that role; for the BCH code the zero-syndrome test and an independent implementation do.

**Design-review finding S7-DR-05.** *The simulator's TC BCH codeblock does not follow CCSDS 231.0-B-4 §3: the parity bits are not complemented and the filler bit is not zero.* The same finding was reached independently in Chapters 5 and 12; Chapter 12 also found the simulator's TM pseudo-randomiser sequence differing from CCSDS 131.0-B-5 from its second octet, and its RS codec using a different field and generator roots. Options: (a) correct `bch.py` (complement the remainder, filler bit 0) and the randomiser, regenerate any stored CLTUs, and add the standard's properties as tests in `sim/tests/test_rfsim/`; (b) keep the simulator as it is and document that its link layer is a training approximation, verifying the HDL only against the standard reference of this chapter; (c) make the simulator's coding selectable between "legacy" and "CCSDS" so that recorded sessions still replay. This volume uses the standard reference for all HDL verification and recommends option (a), because EOSAT-1's simulator is also the ground segment used in the software-in-the-loop tests of Chapter 15, where a link layer that differs from the flight FPGA would make every SIL test with real frames fail. The simulator's link layer is untouched by this volume.

---

## 13.3 Coverage

Two kinds of coverage answer different questions. **Code coverage** asks which parts of the RTL were exercised: statements, branches, conditions, FSM states and transitions, and toggles of each signal bit. GHDL can produce statement and branch coverage through its GCC back end, and commercial simulators report all of them. Code coverage is cheap to collect and finds dead code, unreachable states and tests that never reach part of the design. It cannot say whether the design does the right thing, or whether an important scenario was tried, because the RTL may simply omit the logic for a case the specification requires.

**Functional coverage** asks which scenarios of the specification were exercised. The engineer writes a coverage model, a set of bins, each a situation that must occur at least once: an error in each bit position, each virtual channel, a frame count wrapping from 255 to 0, a CLTU of the maximum length, a tail sequence arriving in the middle of a codeblock. The model is written from the specification, and the test is not finished until every bin is hit or explicitly waived.

For the BCH decoder the model has 129 bins: 126 single-error bins (63 coded bit positions, each crossed with the direction of the flip, a transmitted zero received as one or the reverse), one clean bin, one double-error bin and one filler-flip bin. A constrained-random generator draws each test with probabilities 0.25 clean, 0.50 single, 0.20 double and 0.05 filler, with the error position uniform. Each single-error bin then has probability $p_b = 0.50/126$ per test.

The expected number of bins covered after $n$ tests follows from independence:

$$E[C(n)] = \sum_b \left[1 - (1 - p_b)^n\right] .$$

The rare bins dominate. With 126 equally likely bins of probability $p$, the expected number of tests to see them all is the coupon-collector result $\frac{1}{p}\sum_{i=1}^{126} \frac{1}{i}$, which for $p = 0.50/126$ is 1 365 tests. Integrating the exact distribution over all 129 bins gives 1 363 (the three common bins are almost always seen first, so the two agree). Figure 13.2 shows the expectation and five seeded runs of `analysis/ch13_coverage.py`: 95 % of the bins are expected after 748 tests and full closure took between 852 and 1 712 tests depending on the seed. No test failed in the 20 000 tests run.

![Figure 13.2](figures/out/fig_s7_13_2_coverage.png)

**Figure 13.2** — Functional-coverage closure of the BCH decoder test. Grey: five random seeds; blue: the analytic expectation; the dashed lines mark 95 % coverage after 748 tests. The dotted line at 129 tests shows how quickly a directed test of each bin would close the model.

The figure carries the practical lesson of coverage-driven verification. Random stimulus finds the cases nobody thought to write and covers the common bins quickly, but the last few per cent cost as much as the first ninety. The remedy is to watch the coverage report, identify the bins still empty, and either bias the random generator towards them or add directed tests. Here 129 directed tests, one per bin, close the model outright; a random run of a few hundred tests followed by directed tests for the remaining holes is the usual compromise. For a function whose input space is small enough, an exhaustive test is better still, and the double-error check of WE13.1 is exhaustive over all 1 953 pairs of positions.

Coverage measures the test and says nothing directly about the design. A 100 % figure says the planned scenarios were exercised and the checker did not complain; it says nothing about scenarios missing from the model. The coverage model therefore gets its own review against the specification, at the same time as the verification plan.

---

## 13.4 Formal property checking

Simulation shows that a design behaves correctly for the inputs tried. Formal property checking shows that a property holds for every input sequence, or produces the shortest input sequence that breaks it. For control logic with a small state space, such as the watchdog, it is the right tool.

### 13.4.1 Properties, bounded checks and induction

A safety property says that something bad never happens: the watchdog never lets more than $T$ ticks pass after the last kick without asserting reset; the frame generator never emits two frames of the same virtual channel with the same frame count. Properties are written as assertions in the HDL (PSL or VHDL-2008 assertions, or SystemVerilog Assertions for Verilog) and handed with the design to a formal engine. SymbiYosys is the open front end used here; it supports bounded model checking (`bmc`), unbounded proof by k-induction (`prove`), cover traces (`cover`) and liveness checks [SBY].

A **bounded model check** of depth $k$ unrolls the design for $k$ clock cycles from reset and asks a SAT or SMT solver whether any input sequence reaches a state that violates the property. If one exists, the solver returns it as a counterexample trace. If none exists, the property holds for the first $k$ cycles, and no more.

**k-induction** extends this to all time. The base case is the bounded check of depth $k$. The inductive step asks: from *any* state (reachable or not) where the property held for $k$ consecutive cycles, can one more cycle violate it? If not, the property holds forever. The weakness is the phrase "any state". The step is free to start in states the design can never reach, and if one of those unreachable states leads to a violation within $k$ cycles, the step fails with a counterexample that cannot occur in the real design. Such counterexamples are called spurious or induction failures, and they are the main practical difficulty of formal verification.

### 13.4.2 Worked example WE13.2: the watchdog always resets within its timeout

**Inputs.**
- The independent watchdog of E-1/E-5: timeout 60 s, reset to the boot loader [ASSUMPTION in E-5]; board clock 20 MHz [ASSUMPTION in E-1].
- The model: a counter `cnt` of $w$ bits cleared by a kick, incremented on each tick, firing reset and clearing when its timeout comparison is true. Two variants of the comparison: `cnt = T` and `cnt >= T`.
- The property, written with a monitor `mon` that counts ticks since the last kick or reset and saturates at $T+1$: $P \equiv (\mathit{mon} \le T)$.

In SymbiYosys the design would carry, in VHDL-2008 or as a PSL vunit,

```vhdl
-- monitor (verification only)
process (clk) begin
  if rising_edge(clk) then
    if kick = '1' or wd_reset = '1' then mon <= 0;
    elsif mon <= T then mon <= mon + 1; end if;
  end if;
end process;
assert always (mon <= T);                     -- the property
assert always (to_integer(cnt) = mon);        -- strengthening invariant
```

and the `.sby` file would select `mode prove` with a depth.

**Method.** No SymbiYosys installation was available on the build machine, so `analysis/ch13_wd_formal.py` performs the same checks by explicit-state enumeration, which is exact for state spaces this small. For counter widths $w = 4$ to 8 and $T = 2^w - 4$ it (i) searches every state reachable from reset for a violation (the bounded check taken to its fixed point); (ii) finds the smallest $k$ for which k-induction succeeds over all $2^w(T+2)$ states, which is one more than the longest run of property-satisfying states that can step into a violating one; (iii) repeats (ii) with the invariant `cnt = mon` added to the property.

**Results.** Table 13.3.

**Table 13.3** — WE13.2 results (`analysis/ch13_wd_formal.json`).

| $w$ (bits) | $T$ (ticks) | States | Violation reachable | Plain k, `=` | Plain k, `>=` | k with invariant |
|---|---|---|---|---|---|---|
| 4 | 12 | 224 | no | 14 | 13 | 1 |
| 5 | 28 | 960 | no | 30 | 29 | 1 |
| 6 | 60 | 3 968 | no | 62 | 61 | 1 |
| 7 | 124 | 16 128 | no | 126 | 125 | 1 |
| 8 | 252 | 65 024 | no | 254 | 253 | 1 |

*[Source: analysis/ch13_wd_formal.py, run 2026-12-01.]*

The property holds in every case: no violating state is reachable. Plain induction, however, only closes at a depth of about the timeout itself, $T+1$ for the `>=` comparison and $T+2$ for `=`. The spurious counterexample is easy to read: start in an unreachable state where the counter lags the monitor (say `cnt = 0`, `mon = 1`), withhold kicks, and the monitor reaches $T+1$ one tick before the counter reaches $T$. The `=` comparison is one step worse because a counter that starts above $T$ must wrap before it fires. With the invariant `cnt = mon` added, every state the step may start from is consistent, and 1-induction proves the property outright.

Now scale this to the real watchdog. Counted in 20 MHz clock cycles, 60 s is $1.2\times10^9$ cycles, a 31-bit counter, and plain induction would need a depth above $1.2\times10^9$, far beyond any solver. Counted at a 1 Hz tick from a 25-bit prescaler, the timeout is 60 ticks in a 6-bit counter and plain induction closes at depth 61, which is practical. With the invariant, depth 1 suffices in either design, and the prescaler gets its own one-line invariant relating its count to the tick.

**Sanity check.** The limiting case $T = 1$ gives plain $k = 2$ for the `>=` variant by the same formula, and a hand trace confirms it. The growth of $k$ with $T$ matches the explanation of the spurious trace: its length is the number of ticks the monitor can run ahead of the counter.

The design rule that follows is general. Write the invariants that relate redundant state (here the counter and the monitor; in a frame generator, the per-VC counters and the frame being sent) as assertions, alongside the properties you care about. They cost nothing in the flight design, since assertions are not synthesised, and they turn deep inductions into shallow ones.

### 13.4.3 What to prove and what to simulate

Formal tools are strongest on control logic: FSMs, arbiters, counters, handshakes, FIFOs and the register interface. They are weaker on wide datapaths, where the state space explodes, and on arithmetic such as the Galois-field multipliers of the RS encoder, where equivalence against a reference model in simulation is more productive. For EOSAT-1 the split is natural. The watchdog, the CLTU start-sequence search FSM and the TM virtual-channel multiplexer are proven; the BCH, RS and randomiser datapaths are simulated against references, exhaustively where the input space allows. Cover statements complete the picture: a `cover` that the watchdog does fire, or that a CLTU ends on its tail sequence, guards against a property that holds only because the design is stuck.

---

## 13.5 Static timing and lint

A simulation of RTL has no notion of propagation delay. Whether the synthesised design meets the clock period is decided by static timing analysis (STA), which the place-and-route tool performs on the netlist with the device's delay models. For every path from one register to the next, STA checks the setup condition

$$t_{clk\to q} + t_{logic} + t_{route} + t_{setup} \le T_{clk} - t_{skew} - t_{jitter}$$

and the corresponding hold condition, at the corners of process, voltage and temperature. At 20 MHz the period is 50 ns, generous for a flash FPGA running a bit-serial encoder; Chapter 12's throughput analysis showed the TM encoder needs a new output bit only every 156.25 clock cycles at the 128 kbit/s rung. The timing paths that need attention are the two clock-domain crossings of E-1 at the serial ports, where STA must be told that the synchroniser's first flip-flop is a deliberate asynchronous input (a false path), and any path a designer has left combinational across the processor bus interface.

Lint is static analysis of the HDL source against coding rules: inferred latches, incomplete sensitivity lists, signals read before assignment, width mismatches, multiple drivers, unregistered outputs, clock-domain crossings without synchronisers. Verilator's lint mode does this for Verilog and SystemVerilog [VERILATOR], and GHDL's analysis catches many VHDL errors at compile time [GHDL]. The Verilog twins of the Chapter 12 designs are linted with `verilator --lint-only -Wall`; the VHDL is analysed with GHDL in VHDL-2008 mode with all warnings enabled, and a short project rule list (synchronous reset only, no latches, one clock per process, registered outputs at the processor interface) is checked in review. ECSS-Q-ST-60-03C asks for design rules of this kind to be defined and their application verified [ECSS-Q-60-03].

---

## 13.6 Radiation effects in FPGAs

### 13.6.1 Configuration and user-logic upsets

An FPGA holds two kinds of state that radiation can disturb. The **configuration memory** defines the circuit itself: which look-up table implements which function and which routing switch connects which wire. The **user state** is the content of the flip-flops and block RAM of the design while it runs. A single-event upset (SEU) in user state corrupts data or the state of an FSM, as an upset in processor RAM does. An upset in configuration memory changes the circuit, and the change persists until the configuration is rewritten.

The technology decides which of the two matters. In an SRAM-based FPGA the configuration is held in SRAM cells, so configuration upsets are the dominant concern: millions of bits, a fraction of which are essential to the design's function. Flash-based and antifuse FPGAs hold their configuration in non-volatile cells that are, for practical purposes, immune to upsets; their user flip-flops remain susceptible, and some families harden those too. NASA's small spacecraft avionics survey lists radiation-tolerant FPGAs and SoCs of all three technologies in its Table 8-4 [SOA-2026]. Extension E-1 chose a flash-based, radiation-tolerant device for EOSAT-1 precisely so that configuration scrubbing is not needed, leaving the user logic as the only upset target. Single-event transients (SETs), short pulses in combinational logic that become upsets if a register captures them, add to the user-logic rate at higher clock frequencies; at 20 MHz the capture window is a small fraction of the period.

The rate itself is an input from the environment and the part, computed with the methods of ECSS-E-ST-10-12C [ECSS-E-10-12] and governed by ECSS-Q-ST-60-15C for radiation hardness assurance [ECSS-Q-60-15]. D3, *Space Environment*, owns the EOSAT-1 rate and S6, *On-board Computers and FPGAs*, the part's cross-section; until they publish, this volume uses the estimate of extension E-6, 1 upset per day over the 256 MB of EDAC-protected RAM, and makes the following assumption explicit: a user flip-flop in the FPGA upsets at the same per-bit rate as a RAM cell. Per bit this is

$$\lambda_{bit} = \frac{1\ \mathrm{day^{-1}}}{256 \times 2^{20} \times 8\ \mathrm{bit}} = 4.66\times10^{-10}\ \mathrm{bit^{-1}\,day^{-1}} = 5.39\times10^{-15}\ \mathrm{bit^{-1}\,s^{-1}} .$$

### 13.6.2 TMR and its costs

Triple modular redundancy replaces each protected flip-flop by three and feeds their outputs to a majority voter, $v = ab + bc + ca$. A single upset in any one copy is outvoted. ECSS-E-HB-20-40A describes TMR at several granularities, from voting only on registers to triplicating whole blocks with their clocks, and discusses the costs [ECSS-E-HB-20-40]: three times the flip-flops, a voter per protected bit, more routing, a longer critical path through the voter, and synthesis tools that will happily merge the three copies back into one unless told not to.

The benefit depends on whether the copies are ever repaired. Without repair, each copy accumulates upsets independently with reliability $R = e^{-\lambda t}$, and the voted bit is correct while at least two copies are:

$$R_{TMR} = R^3 + 3R^2(1-R) = 3R^2 - 2R^3 .$$

$R_{TMR} > R$ only while $R > \tfrac{1}{2}$, that is for $\lambda t < \ln 2$; after that, triplicated logic without repair is *less* reliable than a single copy, because two failures out of three become more likely than one out of one (Figure 13.3). The mean time to failure confirms it: integrating $R_{TMR}$ gives $\frac{5}{6\lambda}$, below the simplex $\frac{1}{\lambda}$.

With repair at rate $\mu$, from scrubbing or from voting with feedback, the triplet is a three-state Markov chain: all good, one copy bad, failed. A one-bad state returns to all-good at rate $\mu$ or fails at rate $2\lambda$. Solving the chain for the mean time to absorption gives

$$\mathrm{MTTF}_{TMR} = \frac{5}{6\lambda} + \frac{\mu}{6\lambda^2} ,$$

which grows linearly with the repair rate. `analysis/ch13_tmr_reliability.py` checks this closed form two ways, by linear algebra on the chain's generator and by integrating the state probabilities numerically, at an illustrative $\lambda = 10^{-3}\ \mathrm{h^{-1}}$: for $\mu = 0$, 0.01, 1 and 3 h⁻¹ the three routes give 833.3 h, 2 500 h, 167 500 h and 500 833 h, agreeing to better than one part in $10^7$. The case $\mu = 0$ recovers the no-repair result $\frac{5}{6\lambda}$.

In synchronous logic the best repair is free: feed the voted value back into all three registers every clock. An upset then survives only until the next clock edge, and the triplet fails only if a second copy upsets within the same clock period $T_c$, at a rate of about $3\lambda^2 T_c$ per triplet. That rate is so small that the real limits of feedback TMR are elsewhere: an SET that reaches all three registers through a shared voter or clock, an upset in a shared input, or a common reset line.

![Figure 13.3](figures/out/fig_s7_13_3_tmr.png)

**Figure 13.3** — Probability that one protected bit reads correctly, against normalised time $\lambda t$: a single copy, TMR without refresh (better than a single copy only until $\lambda t = \ln 2$), and TMR with repair at ten times the upset rate.

### 13.6.3 Worked example WE13.3: is TMR worth it on EOSAT-1's FPGA?

**Inputs.**
- Per-bit upset rate $\lambda_{bit} = 4.66\times10^{-10}\ \mathrm{day^{-1}}$ (E-6 estimate with the flip-flop assumption above). Sensitivity cases: the upper end of D1's range for LEO, 10 upsets per day per GB ($1.16\times10^{-9}\ \mathrm{bit^{-1}\,day^{-1}}$), and the simulator's training rate of 12.96 per day over 256 MB ($6.03\times10^{-9}$; NUMBERS H5c).
- Flip-flop counts [ASSUMPTION]: 2 000 for the whole user design (encoders, decoder, register interface, FIFOs), of which 51 are in the watchdog and reconfiguration module (the count of Chapter 12's watchdog listing, with a binary-encoded state), the only part where an upset can reset or switch the OBC.
- Mission: 3 years (series baseline design life [EOSAT1_SERIES_BASELINE]); clock 20 MHz.

**Method.** Poisson statistics for the unprotected design; the no-repair and feedback-voting expressions of section 13.6.2 for the watchdog (`analysis/ch13_tmr_reliability.py`).

**Results.**

**Table 13.4** — Upset statistics for the EOSAT-1 FPGA user logic over a 3-year mission.

| Quantity | E-6 estimate | D1 upper bound | Simulator training rate |
|---|---|---|---|
| Upsets per day, 2 000 flip-flops | $9.31\times10^{-7}$ | $2.33\times10^{-6}$ | $1.21\times10^{-5}$ |
| Mean time between upsets, whole design (years) | 2 940 | 1 176 | 227 |
| P(at least one upset in the design, 3 years) | $1.02\times10^{-3}$ | $2.55\times10^{-3}$ | $1.31\times10^{-2}$ |
| P(at least one upset in the watchdog, simplex) | $2.60\times10^{-5}$ | $6.51\times10^{-5}$ | $3.37\times10^{-4}$ |
| Same with TMR, no refresh | $3.98\times10^{-11}$ | $2.49\times10^{-10}$ | $6.69\times10^{-9}$ |
| Same with TMR, feedback voting every clock | $2.10\times10^{-26}$ | $1.31\times10^{-25}$ | $3.53\times10^{-24}$ |

*[Source: analysis/ch13_tmr_reliability.py, run 2026-12-01; inputs E-6, NUMBERS H5c, D1 Ch. 12 range.]*

At the estimated rate the whole user design expects about one upset per thousand missions. Triplicating all 2 000 flip-flops would add 4 000 flip-flops and 2 000 voters to remove a risk of order $10^{-3}$, which on a flash device with an immune configuration is a poor trade. The watchdog differs in the consequence of an upset: an upset there does not corrupt a frame that the ground will discard, it resets the processor or swaps the OBC, an event that operations then has to diagnose. TMR with feedback on its 51 flip-flops costs 102 extra flip-flops and 51 voters and removes the risk entirely as far as single upsets are concerned. The recommendation for EOSAT-1 is selective TMR: the watchdog and reconfiguration module and the TC decoder's control FSM, with CRC protection on the frame buffers that pass data to the processor, and no TMR on the TM encoder datapath, whose rare upsets corrupt one frame that the ground's RS decoder or CRC will flag.

**Sanity checks.** The expected number of design upsets in 3 years, $2000 \times 4.66\times10^{-10} \times 1095.75 = 1.02\times10^{-3}$, equals the Poisson probability to three figures, as it must when the expectation is small. The TMR no-refresh value for 51 bits is close to $51 \times 3(\lambda t)^2$, the first-order term of $1 - (3R^2 - 2R^3)$. Even at the simulator's training rate, thirteen times the estimate, the conclusion holds.

What would change the answer is the rate. A device whose user flip-flops are an order of magnitude more sensitive than the RAM cells assumed here, or an orbit through the South Atlantic Anomaly more often than EOSAT-1's 513 km, would raise every row by that factor. The decision should be revisited when D3 and S6 publish the part's cross-section and the orbit-average flux, and the 51-flip-flop TMR costs so little that it is justified regardless.

### 13.6.4 Safe state machines

An FSM whose state register takes an illegal value, by an upset or by a glitch at power-up, must recover. A binary-encoded FSM with five states in a 3-bit register has three illegal codes; a one-hot FSM with five states has 27 illegal codes in its 5-bit register. A VHDL `case` with `when others => state <= IDLE;` looks like a recovery path, but synthesis tools that see the illegal codes as unreachable may remove that branch as an optimisation, and the default behaviour of an FSM extractor can re-encode the states as it sees fit. ECSS-E-HB-20-40A discusses safe FSM implementation, including the synthesis attributes that preserve recovery logic and encodings with a Hamming distance that lets a single upset be detected [ECSS-E-HB-20-40]. The practical rules for EOSAT-1's FSMs are:

- declare the encoding explicitly and tell the synthesis tool to keep the recovery logic (a "safe" FSM attribute or a hand-coded encoding with the extractor disabled);
- send every illegal state to a defined state that is safe for the function, which for the watchdog means firing reset, since a return to idle would hide the upset;
- for the TC decoder's CLTU search, return to the search for a start sequence, which costs at worst the CLTU in progress, which FARM-1 and the ground's FOP-1 retransmit (Chapter 5);
- prove recovery formally: a property that from any state the FSM reaches a legal state within one clock.

### 13.6.5 Scrubbing

Scrubbing rewrites state from a trusted copy before upsets can accumulate. For memory with EDAC, the scrubber reads each word, lets the EDAC correct a single-bit error, and writes the corrected word back, so that a second upset in the same word does not turn a correctable error into an uncorrectable one; Chapter 10 sized this for EOSAT-1's RAM. For an SRAM-based FPGA, configuration scrubbing reads back the configuration frames, compares them with a golden copy or a stored checksum, and rewrites any frame that differs. Between an upset in an essential configuration bit and the scrub that removes it, the circuit is wrong, so the mean fraction of time with a functional error is about $\lambda_e T_s/2$ for an essential-bit upset rate $\lambda_e$ and scrub period $T_s$. EOSAT-1's flash FPGA needs no configuration scrubbing; problem 13.6 sizes it for an SRAM alternative. In user logic, the per-clock feedback of section 13.6.2 is scrubbing at the clock rate, and block RAMs can be protected by EDAC with a background scrub exactly as processor memory is.

---

## 13.7 From simulation to board

The last verification stage runs the design on hardware. For EOSAT-1 that is first a commercial development board with an FPGA of the same family, then the engineering-model OBC of the flatsat (Chapter 15). Three activities belong here.

**Gate-level simulation.** The post-place-and-route netlist with back-annotated delays is simulated with a subset of the RTL testbenches. It catches mismatches between RTL simulation and synthesis (for example, an inferred latch the RTL simulator treated as combinational), and it confirms that reset and the clock-domain crossings behave with real delays.

**Hardware tests with the same vectors.** The vectors that verified the RTL are replayed on the board through a test harness: for the TC decoder, CLTUs generated by the reference model and injected at the serial input, with the decoded frames read back over the processor bus and compared. The same CLTU files feed the software-in-the-loop tests of Chapter 15, so the decoder, the flight software and the ground segment are tested with identical data, which is where the simulator's non-conforming BCH code of WE13.1 would otherwise surface late and expensively.

**Fault injection.** Upsets cannot be waited for on the bench, so they are injected: by forcing flip-flops in simulation, by an instrumented build that can flip a chosen register through a debug port, and, for qualification of a new device or design style, by beam testing at a heavy-ion or proton facility. For EOSAT-1's selective TMR, an injection campaign in simulation that flips each of the 153 flip-flops of the triplicated watchdog at random times, checking that the reset output never glitches, is the evidence the verification plan asks for; ECSS-Q-ST-60-03C expects mitigation claims to be backed by such evidence [ECSS-Q-60-03].

The record of all of this, the verification plan, the testbenches, coverage reports, formal results, timing reports and test logs, goes into the FPGA's verification report and is reviewed at the qualification review of ECSS-E-ST-20-40C [ECSS-E-20-40]. GRLIB, the open VHDL library that contains EOSAT-1's LEON3 processor, shows how a family of reusable IP cores can be organised and documented as one library [GRLIB].

---

## Summary

FPGA verification combines simulation against a reference model, coverage to measure the test, formal proof for control logic, and static timing and lint for the step from RTL to netlist. A self-checking testbench has a stimulus generator, driver, monitor, scoreboard and coverage collector; cocotb lets these be written in Python while GHDL simulates the VHDL. On EOSAT-1 the BCH encoder of the TC path, written in VHDL, matched a reference written from CCSDS 231.0-B-4 on 1 000 of 1 000 vectors, and the reference decoder corrected all 12 600 single errors and detected all 390 600 double errors tested. The simulator's encoder, planned as the golden model, disagreed with the standard on every block, while passing its own self-consistency test; that is recorded as design-review finding S7-DR-05, shared with Chapters 5 and 12. A 129-bin functional coverage model for the decoder needs about 1 363 random tests to close, or 129 directed ones. Plain k-induction on the watchdog needs a depth of about the timeout in ticks, $T+1$; the invariant `cnt = mon` reduces it to 1. At the estimated upset rate the 2 000 user flip-flops of the flash FPGA expect $1.02\times10^{-3}$ upsets in 3 years, so TMR is applied selectively to the 51 flip-flops of the watchdog, where a single upset would reset the OBC; TMR without repair is worse than a single copy beyond $\lambda t = \ln 2$, and repair, by feedback voting or scrubbing, is what makes it effective.

---

## Problems

**13.1** The CCSDS TM pseudo-randomiser is the sequence of the polynomial $h(x) = x^8 + x^7 + x^5 + x^3 + 1$, initialised to all ones [CCSDS-131]. Write a cocotb test that compares Chapter 12's VHDL randomiser with a Python model over one EOSAT-1 frame. (a) What is the period of the sequence? (b) How many periods does one 1 115-octet frame span? (c) Chapter 12 found that the simulator's randomiser differs from the standard from its second octet: which reference do you use, and why?

**13.2** Write a safety property for the TM frame generator stating that consecutive frames on the same virtual channel carry frame counts that differ by one modulo 256. (a) How many frames of one VC are emitted before the 8-bit count wraps? (b) What minimum bounded-model-check depth, in frames of that VC from reset, is needed for a trace in which the wrap occurs?

**13.3** An FSM transition is exercised with probability $10^{-3}$ per random test. How many tests give a 95 % chance of exercising it at least once? What would you do instead?

**13.4** A 16-bit counter in the FPGA is protected by TMR. (a) How many flip-flops and voters does TMR need? (b) Using the E-6 per-bit rate and a 3-year mission, compute the probability that the unprotected counter suffers at least one upset, and the probability that the triplicated counter without refresh fails. (c) Why is feedback voting preferable for a counter?

**13.5** Using Table 13.4, state the expected number of upsets in the 2 000 user flip-flops over the mission at the E-6 rate, and argue when TMR is unnecessary on a flash FPGA. Name one function on EOSAT-1 where you would apply it anyway.

**13.6** An SRAM-based FPGA is proposed instead of the flash device of E-1. Its configuration has 20 Mbit, of which 10 % are essential to the design. Using the E-6 per-bit rate: (a) how many essential-bit upsets occur per day? (b) What is the mean fraction of time with a functional error for scrub periods of 10 s, 60 s and 600 s? (c) What scrub period keeps that fraction below $10^{-6}$?

**13.7** A watchdog with a 10 s timeout is clocked at a 1 kHz tick. (a) How wide is its counter? (b) What depth does plain k-induction need to prove the reset property? (c) What depth with the invariant of WE13.2?

**13.8** Explain, with reference to Table 13.2, why a test suite in which the simulator both encodes and checks codeblocks passed 100 % while the simulator's code does not conform to CCSDS 231.0-B-4. Propose two tests that would have caught the non-conformance without an HDL design.

## Answers

13.1 (a) 255 bits. (b) 8 920 / 255 = 34.98 periods. (c) The reference written from CCSDS 131.0-B-5 and checked against the standard's published first octets (`FF 48 0E C0 9A`, Chapter 12); the simulator model is itself unverified.
13.2 (a) 256 frames. (b) 257 frames.
13.3 2 995 tests; add a directed test or bias the generator towards the transition.
13.4 (a) 48 flip-flops and 16 voters. (b) $8.16\times10^{-6}$ unprotected; $1.25\times10^{-11}$ with TMR and no refresh. (c) A counter changes every cycle; feedback voting removes an upset at the next clock edge, while without refresh the copies diverge until the next reset.
13.5 $1.02\times10^{-3}$ upsets per mission; TMR of the whole design is unnecessary at this rate on a flash device with immune configuration. Apply it to the watchdog and reconfiguration module (51 flip-flops).
13.6 (a) $9.31\times10^{-4}$ per day. (b) $5.39\times10^{-8}$, $3.23\times10^{-7}$, $3.23\times10^{-6}$. (c) 186 s (185.5 s).
13.7 (a) 14 bits. (b) 10 001. (c) 1.
13.8 Both halves share the same misreading, so the checker cannot detect it. Tests: the all-zero information block must give parity `0xFE` (complemented remainder, filler 0); every codeword must have a zero syndrome under $g(x)$ after undoing the complement; the filler bit must always be 0.

---

## References

Cited by key; full entries in SOURCES.md. [CCSDS-131], [CCSDS-231], [COCOTB], [ECSS-E-10-12], [ECSS-E-20-40], [ECSS-E-HB-20-40], [ECSS-Q-60-03], [ECSS-Q-60-15], [GHDL], [GRLIB], [SBY], [SOA-2026], [VERILATOR]; EOSAT-1 series baseline (`books/kit/EOSAT1_SERIES_BASELINE.md`); D1, *Concurrent Spacecraft Design*, Ch. 12 (by title).
