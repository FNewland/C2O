# Chapter 12 — FPGA Functions and HDL Design

Some on-board functions are poor matches for a processor. They handle every bit of a data stream at a rate set by the radio, they must react within a clock cycle whatever the software is doing, or they must keep working when the software has failed. A field-programmable gate array (FPGA) beside the processor does such jobs in dedicated logic, described in a hardware description language (HDL) and turned into gates by synthesis. This chapter is written for software engineers who have not designed logic before. It explains how to decide what goes into the FPGA, how HDL differs from a programming language, how to write synchronous designs that behave the same in simulation and in silicon, how clocks, resets and the processor interface are handled, and how the CCSDS link-layer functions of EOSAT-1 are built as reference designs. It closes with the ECSS development flow for FPGAs. Chapter 13 continues with verification and radiation mitigation.

The device itself, its board, power and radiation tolerance belong to S6, *On-board Computers and FPGAs*; this volume owns the HDL and its verification (extension E-1 and plan open question 1). The language here is VHDL-2008, with a Verilog version of one design for comparison. Every listing in the chapter was compiled and simulated with the open-source simulators GHDL [GHDL] and Icarus Verilog by the script `analysis/ch12_reference_check.py`, which also checks the results against the CCSDS definitions.

## Learning outcomes

By the end of this chapter you will be able to:

1. Decide which functions belong in an FPGA and specify them for HDL implementation.
2. Write synchronous VHDL (and read Verilog) for datapaths and finite-state machines.
3. Handle resets, clock-domain crossings and processor register interfaces correctly.
4. Implement the CCSDS TM encoder and TC decoder functions of EOSAT-1 and estimate their timing and resources.
5. Follow the ECSS-E-ST-20-40C development flow and name its main documents.

---

## 12.1 Why logic instead of code

A function belongs in logic when one or more of four conditions holds.

**Bit-level throughput.** Channel coding works on every bit. A software Reed-Solomon encoder on a 32-bit processor spends many instructions per symbol on table look-ups and XORs; in logic the same encoder is a shift register with constant multipliers that accepts one symbol per clock. The simulator's own configuration makes the point from the other side: its pure-Python Viterbi decoder is too slow for real time (about 5 s per frame, `rfsim.yaml` comment), which is why convolutional coding is disabled in the training configuration.

**Deterministic latency.** Logic responds in a fixed number of clock cycles regardless of interrupts, cache misses or a busy scheduler. A CLTU start-sequence search must catch the 16-bit pattern whenever it arrives; a timer that must fire within 1 ms of a deadline must not depend on the operating system.

**Independence from the software.** A watchdog implemented in the same processor as the software it supervises shares that processor's failure modes. The independent watchdog of extension E-5 lives in the FPGA so that it keeps working when the processor, its clock or its timer unit does not.

**Interface timing.** Serial links to a radio, a detector or a bus have timing that a processor can meet only with dedicated peripherals. The FPGA is where such peripherals are built when no off-the-shelf part exists.

Against these stand the costs. Logic is harder to change in flight than software (a reconfiguration is a full new bitstream, and on some technologies impossible), harder to debug (no printf, no single-step on the flight unit), and verified by a different discipline with its own standards [ECSS-E-20-40; ECSS-Q-60-03]. The NASA small-spacecraft survey notes that FPGAs are commonly used on small spacecraft for bus interfaces [SOA-2026, §8.2.5]; the rule of thumb that follows is to put into logic only what needs one of the four properties above, and to keep the rest in software where it can be patched.

For EOSAT-1, extension E-1 assigns four functions to the companion FPGA: the CCSDS TM channel encoder (frame sequencing per virtual channel, attached sync marker, pseudo-randomiser, RS(255,223)), the TC decoder (CLTU start-sequence search, BCH decoding, frame extraction), the independent watchdog with reconfiguration, and a CRC-16 checker on the boot-loader image path. Figure 12.1 shows them with their interfaces.

![Figure 12.1](figures/out/fig_s7_12_1_fpga.png)

**Figure 12.1** — Functions of the EOSAT-1 companion FPGA (extension E-1). The processor reaches the FPGA through a register file on its memory bus; the TM and TC bit streams cross into the radio's clock domain through synchronisers (CDC); the independent watchdog can reset the processor and switch to the other OBC.

*[Source: extension E-1; rfsim.yaml (1115-octet frames, VC 0/1/7, RS on, convolutional off); subsystems/ttc.yaml (rates)]*

---

## 12.2 FPGA technologies for space

Three FPGA technologies are used in space, distinguished by how the configuration (the pattern that defines what the logic does) is stored [ECSS-E-HB-20-40; SOA-2026, Table 8-4].

- **SRAM-based** devices hold their configuration in static memory cells loaded at power-up from an external memory. They offer the most logic and the highest speeds, and can be reprogrammed any number of times, but a radiation-induced upset in a configuration cell changes the circuit itself. They therefore need configuration scrubbing (periodic rewriting or read-back and correction of the configuration) and usually redundancy in the design.
- **Flash-based** devices store the configuration in non-volatile flash cells that are immune to configuration upsets. They need no external configuration memory and come up at power-on. Their user flip-flops and memories can still be upset, and the flash cells limit total-dose tolerance and the number of reprogramming cycles.
- **Antifuse** devices are programmed once by permanently creating connections. The configuration cannot be upset or changed; the design must be right before it is programmed.

*[Source: ECSS-E-HB-20-40A, radiation-effects mitigation in ASICs and FPGAs; SOA-2026, Table 8-4 (radiation-tolerant FPGAs and SoCs)]*

E-1 proposes a flash-based radiation-tolerant FPGA for EOSAT-1, leaving the part to S6. The choice suits the functions: the encoder and decoder are small, the watchdog must work from power-on without a configuration memory, and immunity to configuration upsets removes the need for configuration scrubbing, so Chapter 13's mitigation can concentrate on the user flip-flops. The cost is that in-flight reprogramming, which OPS-SAT used as a routine experiment [OPSSAT], becomes rarer and riskier than on an SRAM part.

---

## 12.3 HDL for software engineers

### 12.3.1 Concurrency, signals and processes

The single most important idea in HDL is that the text describes hardware that all exists at once. Every statement outside a process is a piece of logic that is always active; every process is a block of logic that reacts to its inputs. There is no program counter. A software engineer reading

```vhdl
y <= a and b;
z <= y or c;
```

should picture two gates wired together, both working all the time, and not two instructions executed in order. Reordering the two lines changes nothing.

VHDL has two kinds of objects that hold values. A **signal** models a wire or a register: assigning to a signal inside a process schedules a new value that takes effect only when the process suspends, so all processes see a consistent snapshot. A **variable** exists only inside a process and is updated immediately, like a software variable. Inside a clocked process, variables are useful for intermediate results within one clock cycle (the CRC listing of §12.6.1 uses one), and signals carry the state from one cycle to the next.

### 12.3.2 Synchronous design rules

Nearly all reliable FPGA designs are **synchronous**: every register is clocked by one clock edge, and all logic between registers settles within one clock period. A short set of rules keeps a design synchronous, and a reviewer checks them on every file (Chapter 13 §13.5 automates part of the check with lint).

1. One clock edge (`rising_edge(clk)`) per clocked process; no logic in the clock path.
2. Every register has a defined reset value, and reset is applied synchronously unless there is a reason not to (§12.4).
3. Combinational processes assign every output on every path, or the tool infers a latch: a storage element without a clock, which is almost always a bug.
4. No combinational loops (an output fed back to its own input without a register).
5. Asynchronous inputs (anything from another clock domain or from outside the chip) are synchronised before use (§12.4).
6. Outputs to other chips and to the processor bus are registered, so their timing does not depend on internal logic.

Rule 3 deserves an example because it catches every newcomer:

```vhdl
process (sel, a)
begin
  if sel = '1' then
    y <= a;
  end if;            -- no else: y must hold its value when sel = '0', so a latch is inferred
end process;
```

The fix is an `else` branch or a default assignment at the top of the process. Problem 12.2 asks for the corrected version.

### 12.3.3 Finite-state machines

Control logic in an FPGA is written as a finite-state machine (FSM): a register holding the current state, logic that computes the next state from the current state and the inputs, and logic that computes the outputs. In VHDL the state is best declared as an enumerated type, which lets the synthesis tool choose the encoding (binary, one-hot or another) and keeps the source readable. The watchdog of §12.6.6 is written this way.

For space use, every FSM needs a defined behaviour for state values that should never occur (an upset can put the state register into an encoding that matches no named state); the `case` statement should have a path for every encoding, and Chapter 13 discusses safe FSM encodings for radiation. And an FSM that waits for an external event should have a timeout, so that a missing event cannot leave it stuck; the CLTU search, for example, returns to searching if the tail sequence never arrives.

### 12.3.4 VHDL and Verilog side by side

VHDL and Verilog describe the same hardware with different habits. VHDL is strongly typed and verbose: a `std_logic_vector` and an `unsigned` are different types and must be converted explicitly, which catches errors at compile time. Verilog is weakly typed and terse, closer to C, and lets widths mismatch silently. VHDL is common in European space projects, partly because the open GRLIB library, which contains the LEON3 processor that EOSAT-1 declares, is written in it [GRLIB]; Verilog and SystemVerilog are common elsewhere. A reader should be able to read both. §12.6.1 gives the same CRC design in each.

---

## 12.4 Clocks, resets and domain crossings

**Clocks.** E-1 gives the FPGA one 20 MHz system clock [ASSUMPTION], so most of the design lives in one clock domain. The radio interface is the exception: the TM bit stream leaves at the rung's bit rate and the TC bit stream arrives at the uplink rate, each with its own clock. That makes two clock-domain crossings, one in each direction.

**Resets.** A reset brings every register to a known value. A synchronous reset is sampled on the clock edge like any other input, which keeps timing analysis simple; an asynchronous reset acts at once but its release must be synchronised to the clock, or registers leave reset in different cycles. The common pattern is an asynchronous assertion with synchronous release, generated once at the top level and distributed. For the watchdog the reset deserves extra thought: it must be reset by power-on only, never by the processor it supervises, or a misbehaving processor could disarm it. The listing of §12.6.6 has a separate `por` input for this reason.

**Clock-domain crossings.** A signal that changes asynchronously to the receiving clock can violate the setup or hold time of the receiving flip-flop, which may then go **metastable**: its output hovers between 0 and 1 for an unpredictable time before resolving. The probability that it is still unresolved after a time $t_r$ falls exponentially, and the mean time between synchronisation failures is commonly written

$$
\mathrm{MTBF} = \frac{e^{t_r/\tau}}{T_w\,f_{\mathrm{clk}}\,f_{\mathrm{data}}}
$$

where $\tau$ is the flip-flop's resolution time constant, $T_w$ its metastability window, $f_{\mathrm{clk}}$ the receiving clock frequency and $f_{\mathrm{data}}$ the rate of data transitions. The device constants come from the FPGA vendor and S6. With illustrative values ($\tau = 50$ ps, $T_w = 100$ ps [ASSUMPTION]), $f_{\mathrm{clk}} = 20$ MHz, $f_{\mathrm{data}} = 128$ kHz and 48.0 ns of resolution time (one clock period less 2 ns for setup and routing), the MTBF is about $10^{407}$ years: at this clock rate, resolution time is plentiful. If careless placement left only 0.5 ns, the same formula gives 86 s. The resolution time sits in the exponent, so the standard remedy deliberately buys a full clock period of it.

That remedy is the **two-flop synchroniser** of Figure 12.2(a): two flip-flops in the receiving domain with no logic between them, placed close together. The first may go metastable; the second samples it a full clock period later. It is correct only for a single bit. A multi-bit value (a counter, a data word) cannot be synchronised bit by bit, because the bits can be captured in different cycles and the receiver sees a value that never existed. The safe patterns are a **handshake** (Figure 12.2(b)): the sender holds the word stable and toggles a request line, the receiver synchronises the request, captures the word when it sees the toggle, and returns an acknowledgement through its own synchroniser; a Gray-coded counter, in which only one bit changes per step; or a dual-clock FIFO built on Gray-coded pointers.

![Figure 12.2](figures/out/fig_s7_12_2_cdc.png)

**Figure 12.2** — Clock-domain crossings used in the EOSAT-1 FPGA: (a) a two-flop synchroniser for a single control bit; (b) a request/acknowledge handshake for a multi-bit word, in which only the toggling request and acknowledge lines are synchronised.

*[Source: design practice; MTBF figures from analysis/ch12_encoder_timing.py (device constants assumed)]*

For EOSAT-1 the radio interfaces are slow enough to cross in the simplest way: sample the radio's bit clock and data in the 20 MHz domain through two-flop synchronisers and detect the clock edge there. At 128 kbit/s there are 156.25 system clocks per bit, so the synchronised edge is detected long before the data change again.

---

## 12.5 The processor interface: registers and interrupts

The processor sees the FPGA as a block of registers on its memory bus. A good register map is documented in one table that the HDL, the driver and the test bench all derive from, in the same way that Chapter 6 argues for the TM/TC database. Table 12.1 gives the map used in this volume for the TC decoder; the TM encoder and watchdog maps follow the same pattern.

**Table 12.1** — Register map of the EOSAT-1 TC decoder (offsets from the FPGA base address; 32-bit registers).

| Offset | Name | Access | Fields | Notes |
|---|---|---|---|---|
| 0x00 | TCD_ID | RO | design identifier (16), version (16) | read first by the driver; lets the OBSW refuse an unknown bitstream |
| 0x04 | TCD_CTRL | RW | enable (1), derandomiser enable (1), clear errors (1, self-clearing) | |
| 0x08 | TCD_STATUS | RO | frame ready (1), search/decode state (3), buffer overflow (1) | |
| 0x0C | TCD_FRAME_LEN | RO | length of the frame in the buffer, octets (11) | at most 1024 octets [CCSDS-232] |
| 0x10 | TCD_CW_COUNT | RO | codeblocks received (16), corrected (8), rejected (8) | for TM; wraps |
| 0x14 | TCD_IRQ | RW1C | frame ready, CLTU aborted, overflow | write 1 to clear |
| 0x18 | TCD_IRQ_MASK | RW | same bits as TCD_IRQ | |
| 0x400 to 0x7FF | TCD_BUF | RO | frame buffer, 1024 octets | read by the processor or by DMA |

*[Source: this volume's design; frame limit from CCSDS 232.0-B-4; codeblock structure from CCSDS 231.0-B-4]*

Four habits make register interfaces dependable. Interrupt status bits are cleared by writing 1 (RW1C), so that clearing one bit cannot accidentally clear another raised in the same cycle. Counters are wide enough not to wrap between two reads by the housekeeping task, or the software handles the wrap. Every register that the processor can write and that affects safety has a key or a sequence (the watchdog kick of §12.6.6 requires alternating key values), so that a runaway write loop cannot produce a valid command by accident. And an identification register lets the software check, at boot, that the bitstream is the one it was written for.

Interrupts tell the processor that something needs attention: a complete TC frame is in the buffer, a TM frame buffer has been emptied. At EOSAT-1's rates interrupt load is tiny (at the HIGH rung the encoder completes 12.51 frames per second, at the 4 kbit/s uplink the decoder delivers at most one 1024-octet frame every 2.372 s), so an interrupt per frame is appropriate, and DMA is a convenience that the design does not need.

---

## 12.6 Reference designs for EOSAT-1

This section develops the FPGA functions of E-1 one at a time. For each it states the definition from the standard, the design, and how it was checked. The checks use reference models written from the CCSDS definitions in `analysis/ch12_reference_check.py`; the simulator's Python link-layer models were planned as golden references (TOOLS.md, `tools/hdlkit`), and §12.6.7 explains why they cannot serve in that role as they stand.

### 12.6.1 CRC-16

The packet error control field of every EOSAT-1 TC and TM packet, the TM frame error control field and the S6 MEM_CHECK all use a 16-bit cyclic redundancy check with generator polynomial $x^{16} + x^{12} + x^{5} + 1$ (0x1021), register preset to all ones (0xFFFF), data processed most significant bit first, and no final inversion (`smo_common.protocol.ecss_packet.crc16_ccitt`). The CRC is the remainder of the message polynomial, multiplied by $x^{16}$, divided by the generator over GF(2). In hardware the division is a linear-feedback shift register (LFSR): at each bit the register shifts left, and if the bit shifted out differs from the incoming data bit, the register is XORed with the generator.

Processing one bit per clock would need 8 clocks per octet. Unrolling the loop over the eight bits of an octet gives logic that processes a whole octet per clock: the synthesis tool turns the `for` loop into a tree of XOR gates, because a loop in a clocked process describes hardware replicated once per iteration, all of it acting within the same clock cycle. Listing 12.1 is the design.

**Listing 12.1** — CRC-16 (0x1021, preset 0xFFFF), one octet per clock, VHDL-2008.

```vhdl
library ieee;
use ieee.std_logic_1164.all;

entity crc16_ccitt is
  port (clk, rst, en : in  std_logic;              -- en: one data octet this clock
        din          : in  std_logic_vector(7 downto 0);
        crc          : out std_logic_vector(15 downto 0));
end entity;

architecture rtl of crc16_ccitt is
  signal r : std_logic_vector(15 downto 0) := x"FFFF";
begin
  process (clk)
    variable v : std_logic_vector(15 downto 0);
    variable fb : std_logic;
  begin
    if rising_edge(clk) then
      if rst = '1' then
        r <= x"FFFF";                              -- preset per the PEC definition
      elsif en = '1' then
        v := r;
        for i in 7 downto 0 loop                   -- unrolled into XOR logic
          fb := v(15) xor din(i);
          v  := v(14 downto 0) & '0';
          if fb = '1' then
            v := v xor x"1021";                    -- x^16 + x^12 + x^5 + 1
          end if;
        end loop;
        r <= v;
      end if;
    end if;
  end process;
  crc <= r;
end architecture;
```

The Verilog version, Listing 12.2, has the same structure; note the blocking assignment (`=`) for the intermediate variable and the non-blocking assignment (`<=`) for the register, the Verilog counterparts of a VHDL variable and signal.

**Listing 12.2** — The same CRC-16 in Verilog.

```verilog
module crc16_ccitt (input wire clk, rst, en,
                    input wire [7:0] din,
                    output reg [15:0] crc);
  integer i;
  reg [15:0] v;
  always @(posedge clk) begin
    if (rst) crc <= 16'hFFFF;
    else if (en) begin
      v = crc;
      for (i = 7; i >= 0; i = i - 1)
        v = {v[14:0], 1'b0} ^ ((v[15] ^ din[i]) ? 16'h1021 : 16'h0000);
      crc <= v;
    end
  end
endmodule
```

**Worked example 12.1: CRC-16 as an LFSR, checked three ways.**

*Inputs.* The polynomial and preset of `ecss_packet.crc16_ccitt`; the standard check message, the nine ASCII octets "123456789", whose CRC-16/CCITT-FALSE value is 0x29B1.

*Method.* Compute the CRC of the check message (a) with a bit-serial Python model of the LFSR, (b) with a byte-table implementation, the usual software form and an independent route, (c) with the simulator's function, (d) by simulating Listing 12.1 in GHDL and Listing 12.2 in Icarus Verilog with a test bench that feeds the nine octets at 20 MHz and asserts the result. Then compare (a), (b) and (c) on 500 random messages of 1 to 299 octets, and check the residue property: the CRC over a message followed by its own CRC is zero.

*Result.* All five routes give 0x29B1. The three Python implementations agree on all 500 random messages. The residue is 0x0000. GHDL 4.1.0 and Icarus Verilog 12.0 both report the expected value.

*Sanity check.* The check value is a published constant of this CRC variant, so the agreement is with an external benchmark as well as between implementations. The residue property holds for any CRC without final inversion and confirms that the bit order and the preset are consistent between generation and checking.

*[Source: analysis/ch12_reference_check.py (CRC section, GHDL and Icarus runs)]*

### 12.6.2 Randomiser and ASM

The TM pseudo-randomiser XORs the frame with a fixed pseudo-random sequence so that long runs of identical bits (an idle frame of zeros, for example) still give the receiver enough transitions to keep bit synchronisation. CCSDS 131.0-B-5 defines two sequences: a long one of period 131 071 bits from $h(x) = x^{17} + x^{14} + 1$, which the standard now prefers, and the short 255-bit sequence from

$$
h(x) = x^{8} + x^{7} + x^{5} + x^{3} + 1
$$

kept for compatibility with existing systems; the choice is a managed parameter of the physical channel [CCSDS-131, §10]. The short sequence starts from the all-ones state at the beginning of each frame (after the sync marker, which is not randomised), and its first 40 bits, as printed in the standard, are 1111 1111 0100 1000 0000 1110 1100 0000 1001 1010, that is 0xFF 0x48 0x0E 0xC0 0x9A. This chapter implements the short sequence, which is the one the simulator models; the long one is an exercise (Problem 12.1).

*[Source: CCSDS 131.0-B-5 §10.4.3 and Note 2]*

The sequence satisfies the recurrence $a_{k+8} = a_{k+7} \oplus a_{k+5} \oplus a_{k+3} \oplus a_k$ with $a_0 = \dots = a_7 = 1$. Listing 12.3 keeps the last eight bits in a shift register `s`, outputs $a_k$ = `s(0)`, and shifts in the new bit computed from the recurrence.

**Listing 12.3** — CCSDS short pseudo-randomiser, one bit per enabled clock.

```vhdl
library ieee;
use ieee.std_logic_1164.all;

entity ccsds_rand8 is
  port (clk, start, en : in  std_logic;            -- start at each frame (after ASM)
        rbit           : out std_logic);           -- XOR this with the data bit
end entity;

architecture rtl of ccsds_rand8 is
  signal s : std_logic_vector(7 downto 0) := (others => '1');
begin
  process (clk)
  begin
    if rising_edge(clk) then
      if start = '1' then
        s <= (others => '1');                      -- all-ones state
      elsif en = '1' then
        s <= (s(7) xor s(5) xor s(3) xor s(0)) & s(7 downto 1);  -- h(x)
      end if;
    end if;
  end process;
  rbit <= s(0);
end architecture;
```

The GHDL test bench of the script reads the first five octets of `rbit` and asserts 0xFF 0x48 0x0E 0xC0 0x9A; it passes. The Python reference reproduces the standard's 40 printed bits and has period 255.

The attached sync marker (ASM) is the 32-bit pattern 0x1ACFFC1D placed before each randomised, RS-encoded frame [CCSDS-131, §9]. Inserting it is a multiplexer that sends four constant octets before each codeblock; detecting it on the ground is a correlator, which O2, *Signals from Orbit*, treats.

### 12.6.3 RS(255,223) encoder

The Reed-Solomon code of CCSDS 131.0-B-5 works on 8-bit symbols in the field GF($2^8$) defined by $F(x) = x^8 + x^7 + x^2 + x + 1$. With $E = 16$ correctable symbol errors, the code generator polynomial is

$$
g(x) = \prod_{j=112}^{143} \left( x - \alpha^{11j} \right)
$$

where $\alpha$ is a root of $F(x)$. Each codeword carries 223 information symbols and 32 check symbols; the standard requires dual-basis representation of the symbols at the interface and allows interleave depths of 1, 2, 3, 4, 5 and 8 [CCSDS-131, §4.3]. EOSAT-1's 1115-octet frame is exactly $5 \times 223$ octets, so it is coded at depth $I = 5$: the frame's octets are dealt in turn to five codewords, and the five sets of 32 check symbols follow the frame, giving a 1275-octet codeblock.

*[Source: CCSDS 131.0-B-5 §4.3.3–§4.3.5, §4.3.9]*

A systematic encoder computes the check symbols as the remainder of the message polynomial times $x^{32}$ divided by $g(x)$. Figure 12.3 shows the hardware: a 32-stage shift register of 8-bit symbols. Each message symbol is added (XOR) to the last stage to form the feedback, the feedback is multiplied by each coefficient $g_i$ and added into the stages as the register shifts, and after 223 symbols the register holds the 32 check symbols, which are then shifted out. Multiplication by a constant in GF($2^8$) is a linear map on the 8 bits, so each constant multiplier is a small network of XOR gates fixed at design time.

![Figure 12.3](figures/out/fig_s7_12_3_rs.png)

**Figure 12.3** — Systematic RS(255,223) encoder: a 32-stage shift register of GF($2^8$) symbols with constant multipliers on the feedback path. Redrawn from the generator definition; the tap count and the number of distinct multipliers are computed by the analysis script.

*[Source: CCSDS 131.0-B-5 §4.3.4 (generator); analysis/ch12_reference_check.py (palindromic property, multiplier count)]*

**Worked example 12.2: RS encoder resource estimate.**

*Inputs.* $F(x)$ and $g(x)$ as above, in the conventional (polynomial) basis; one symbol per clock; each constant multiplier built from 2-input XOR gates without logic sharing between outputs.

*Method.* Build GF($2^8$) from $F(x)$, expand $g(x)$, and check it two ways: its degree must be 32, and every codeword the encoder produces must vanish at all 32 roots $\alpha^{11j}$. For each coefficient, form the 8 × 8 binary matrix of multiplication by that constant and count XOR gates as (number of ones in a row minus one) summed over rows. Count the register and adder costs separately.

*Result.* $g(x)$ has degree 32 and is palindromic ($g_i = g_{32-i}$, with $g_0 = g_{32} = 1$), a consequence of the symmetric choice of roots. A random 223-symbol message encodes to a codeword that vanishes at all 32 roots. Because the feedback symbol is the same for every tap, multipliers with equal coefficients can share one circuit: the 31 non-unit taps need only 15 distinct constant multipliers, costing 316 XOR gates, against 668 with one multiplier per tap. The register is 256 flip-flops; adding the products into the 31 stages costs 248 XORs, and forming the feedback 8 more. The core of the encoder is therefore about 256 flip-flops and $316 + 248 + 8 = 572$ two-input XOR gates, before the dual-basis conversion (a fixed 8 × 8 binary transformation on each symbol in and out), the interleaving counters and the output multiplexer.

*Sanity check.* The palindromic property halves the multiplier cost, as the shared count of 15 (not 31) shows; the two counts differ by slightly more than a factor of two because the shared set happens to contain the cheaper constants. The exact utilisation comes from synthesis on the part S6 chooses; the count above is the figure to compare with that part's logic capacity. The vanishing-at-the-roots test is the defining property of the code, independent of how the encoder is built.

### 12.6.4 BCH decoder and CLTU search

On the uplink, CCSDS 231.0-B-4 protects the TC frame with a BCH(63,56) code: each 8-octet codeblock carries 7 information octets and one octet holding 7 parity bits and a filler bit. The generator polynomial is $g(x) = x^7 + x^6 + x^2 + 1$, the parity bits are transmitted **complemented**, and the filler bit is always zero. A CLTU is a start sequence (16 bits, 1110 1011 1001 0000, that is 0xEB90), the codeblocks, and a tail sequence 0xC5C5C5C5C5C5C579 [CCSDS-231, §3, §5].

*[Source: CCSDS 231.0-B-4 §3.2–§3.3, §5.2]*

The decoder in the FPGA is an FSM with three states:

1. **Search**: shift incoming bits through a 16-bit register and compare with 0xEB90 (the standard allows a configurable number of bit errors in the match; E-1 uses an exact match for simplicity).
2. **Decode**: collect 64 bits, compute the 7-bit syndrome of the 63-bit code word (after complementing the parity bits back), correct a single-bit error if the syndrome points to one, and reject the codeblock if it indicates an uncorrectable error. Append the 7 information octets to the frame buffer.
3. **End**: a codeblock that matches the tail sequence, or a rejected codeblock, ends the CLTU; the frame is handed to the processor (Table 12.1), and the FSM returns to search.

The syndrome computation is the same LFSR division as the encoder, so the encoder and decoder share most of their logic. At the 4 kbit/s uplink one codeblock lasts 16 ms and there are 5000 system clocks per bit, so the decoder could work bit-serially with an enormous margin. Chapter 13's worked example 13.1 verifies the encoder in VHDL against a reference built from the standard and tests the decoder exhaustively on all single-bit and double-bit error patterns of a sample of codeblocks.

### 12.6.5 TM frame generator with virtual channels

The frame generator builds 1115-octet TM transfer frames [CCSDS-132] from packets the processor writes into per-VC buffers: a 6-octet primary header (version, spacecraft identifier 1, virtual channel identifier, master and virtual-channel frame counters, data-field status), the 1107-octet data field and the 2-octet frame error control field, computed with the CRC of Listing 12.1. EOSAT-1 uses VC 0 for real-time telemetry, VC 1 for playback and VC 7 for idle frames (`rfsim.yaml`). The multiplexer decides which VC supplies the next frame; with no data waiting it sends an idle frame on VC 7 so that the downlink never stops, which keeps the ground receiver locked.

Two counters need care: the master channel frame count increments for every frame, and each VC's frame count increments only for frames of that VC, both wrapping at 256. Chapter 13 uses these increments as assertions in its test bench. The frame buffers fit easily: a ping-pong pair of 1115-octet buffers per VC is 2230 octets, which fits in one 18 kbit block RAM, and the RS encoder needs a further 160 octets for the check symbols of the five interleaved codewords.

**Worked example 12.3: throughput and clock check for the TM encoder.**

*Inputs.* Rungs SAFE 1 kbit/s, LOW 16 kbit/s and HIGH 128 kbit/s (`ttc.yaml`); convolutional coding off, so the channel bit rate is the RS-coded bit rate (`rfsim.yaml`); CADU of $4 + 1115 + 5 \times 32 = 1279$ octets; system clock 20 MHz [E-1 ASSUMPTION]; a byte-serial encoder handling one octet per clock.

*Method.* Clock cycles available per channel bit $= f_{\mathrm{clk}} / R$; duration of one CADU $= 1279 \times 8 / R$; work per CADU = one clock per octet.

*Result.* At HIGH there are 156.25 clocks per channel bit, a CADU lasts 79.94 ms (12.51 frames per second), and the byte-serial encoder needs 1279 clocks, 63.95 µs, per CADU: it is busy for 0.0008 of each frame period. At LOW there are 1250 clocks per bit and a CADU lasts 639.5 ms; at SAFE, 20 000 clocks per bit and 10.232 s per CADU.

*Sanity check.* In the limiting case of a 1 Mbit/s rung there would still be 20.0 clocks per bit. The hard limit of this architecture is the output stage, which must produce at least one bit per clock: 20 Mbit/s for uncoded or RS-only output, 10 Mbit/s if a rate-1/2 convolutional code (two channel symbols per bit) were enabled. EOSAT-1's highest rung is more than two orders of magnitude below either limit, so timing closure at 20 MHz is not a concern for the encoder; the paths that need attention are the clock-domain crossings (§12.4).

*[Source: analysis/ch12_encoder_timing.py]*

The SAFE-rung figure has an operational consequence worth noting from the logic side: one frame takes 10.2 s to transmit, so a beacon packet written by the boot loader may wait up to that long before its frame begins. Any on-board timeout that waits for a downlinked acknowledgement at SAFE must allow for it.

### 12.6.6 Independent watchdog

The FPGA watchdog of extension E-5 resets the processor if it is not kicked for 60 s, and switches to the other OBC after three resets without a successful kick in between. Its design follows the principles of Chapter 9 §9.3.2 and of this chapter's register habits:

- the kick is a write of an expected 16-bit key to the watchdog register, and the key alternates (0xA55A, then its complement 0x5AA5, and so on), so a stuck write loop that repeats the same value cannot keep the watchdog alive;
- a write of any other value counts as a fault and expires the timer at once;
- the timeout is counted in milliseconds by a 15-bit prescaler (20 000 clocks) and a 16-bit millisecond counter (60 000), instead of one 31-bit counter of $1.2 \times 10^9$ clocks; the split keeps each counter's carry chain short and makes the timeout easy to scale in simulation;
- the reset count that triggers the unit switch survives the processor reset, because the watchdog is reset only by power-on (`por`);
- the state machine has four states (Figure 12.4) and no path by which the processor can disarm it; with a binary-encoded state the design holds 51 flip-flops (2 state, 15 prescaler, 16 millisecond counter, 16 key, 2 reset count).

![Figure 12.4](figures/out/fig_s7_12_4_wdfsm.png)

**Figure 12.4** — State machine of the independent FPGA watchdog. A valid kick restarts the count; a timeout or a wrong key produces a one-clock reset request (stretched to the processor's minimum reset width outside the FSM) and re-arms, unless it is the third, in which case the watchdog requests a unit switch and holds until power-on reset.

*[Source: extension E-1, E-5; Listing 12.4]*

**Listing 12.4** — Independent watchdog with alternating key and unit switch.

```vhdl
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity fpga_watchdog is
  generic (CLK_PER_MS : positive := 20_000;        -- 20 MHz [E-1]
           TIMEOUT_MS : positive := 60_000;        -- 60 s [E-5]
           N_SWITCH   : positive := 3);            -- resets before unit switch
  port (clk, por    : in  std_logic;               -- por: power-on reset
        wr          : in  std_logic;               -- processor write strobe
        wdata       : in  std_logic_vector(15 downto 0);
        obc_reset   : out std_logic;               -- to the processor reset
        switch_unit : out std_logic);              -- to the OBC-A/B selector
end entity;

architecture rtl of fpga_watchdog is
  type state_t is (ARMED, RESET_PULSE, SWITCH, HOLD);
  signal st     : state_t := ARMED;
  signal pre    : natural range 0 to CLK_PER_MS - 1 := 0;
  signal ms     : natural range 0 to TIMEOUT_MS := 0;
  signal expect : std_logic_vector(15 downto 0) := x"A55A";
  signal nres   : natural range 0 to N_SWITCH := 0;
begin
  process (clk)
  begin
    if rising_edge(clk) then
      if por = '1' then
        st <= ARMED; pre <= 0; ms <= 0; nres <= 0; expect <= x"A55A";
      else
        case st is
          when ARMED =>
            if wr = '1' and wdata = expect then      -- valid kick
              ms <= 0; pre <= 0; expect <= not expect;
            elsif wr = '1' then                      -- wrong key: fail at once
              ms <= TIMEOUT_MS;
            elsif pre = CLK_PER_MS - 1 then
              pre <= 0;
              if ms < TIMEOUT_MS then ms <= ms + 1; end if;
            else
              pre <= pre + 1;
            end if;
            if ms = TIMEOUT_MS then
              if nres + 1 = N_SWITCH then st <= SWITCH;
              else st <= RESET_PULSE; end if;
              nres <= nres + 1;
            end if;
          when RESET_PULSE =>                        -- one clock here; stretch outside
            st <= ARMED; ms <= 0; pre <= 0; expect <= x"A55A";
          when SWITCH =>
            st <= HOLD;
          when HOLD =>                               -- wait for power-on reset
            null;
        end case;
      end if;
    end if;
  end process;
  obc_reset   <= '1' when st = RESET_PULSE or st = SWITCH else '0';
  switch_unit <= '1' when st = SWITCH or st = HOLD else '0';
end architecture;
```

The generics make the design testable: the script's test bench instantiates it with 4 clocks per millisecond and a 10 ms timeout, kicks it twenty times with alternating keys (no reset may occur), writes a wrong key (exactly one reset must follow within five clocks), then stops kicking (after three resets in all, `switch_unit` must be high). All three checks pass in GHDL. The reset count `nres` is never cleared by a valid kick in this simple version, which matches E-5's wording but means that three resets spread over the whole mission would switch units; a flight version would clear it after a period of healthy kicking, the same rule Chapter 9 §9.8.1 asks of the software's consecutive-reset counter. Problem 12.8 asks for the change. Chapter 13 proves properties of this FSM formally and applies triple modular redundancy to its registers.

### 12.6.7 Golden reference models

The plan for this volume, and the proposed `tools/hdlkit`, assumed that each HDL design would be verified bit for bit against the simulator's Python implementation of the same function (`sim/packages/smo-rfsim/src/smo_rfsim/ccsds/`). Checking those implementations against the CCSDS definitions before using them gives the results of Table 12.2.

**Table 12.2** — Simulator link-layer models checked against CCSDS reference implementations.

| Function | CCSDS definition | Reference here | Simulator model | Agreement |
|---|---|---|---|---|
| CRC-16 | 0x1021, preset 0xFFFF; check value 0x29B1 | 0x29B1; residue 0 | `crc16_ccitt`: 0x29B1 | 500 of 500 random messages |
| Short randomiser | $h(x) = x^8+x^7+x^5+x^3+1$, all ones; first octets FF 48 0E C0 9A | FF 48 0E C0 9A, period 255 | `scrambler.py`: FF 5A EA B2 69 | differs from the second octet |
| BCH(63,56) codeblock | parity complemented, filler 0 | all-zero information gives parity octet 0xFE; every codeword divisible by $g(x)$ | `bch.py`: 0x01 for all-zero information | 0 of 1000 random codeblocks; the simulator omits the complement and its filler bit is not held at 0 |
| RS(255,223) | $F(x)$ = 0x187, roots $\alpha^{11j}$, j = 112..143, dual basis | codewords vanish at all 32 roots | `reed_solomon.py`: `reedsolo` default field 0x11D, default roots, no dual basis | codewords differ; simulator codewords are not codewords of the CCSDS code |

*[Source: analysis/ch12_reference_check.py; CCSDS 131.0-B-5 §4.3, §10.4.3; CCSDS 231.0-B-4 §3]*

#### Design-review finding S7-DR-05: three of the simulator's link-layer models do not follow the CCSDS definitions

The randomiser, the BCH codeblock encoder and the Reed-Solomon codec of the simulator are self-consistent (each decodes what it encodes, so the simulator's own tests pass) and yet produce bit patterns that differ from those the standards define. The randomiser's feedback taps and output bit differ from the recurrence of the standard, so its sequence departs from the printed one at the second octet. The BCH encoder sends the parity bits uncomplemented and sets the filler bit to the complement of the last remainder bit. The RS codec uses the `reedsolo` library's default field polynomial (0x11D) and generator roots rather than the CCSDS field (0x187) and roots, and the source comment acknowledges this as acceptable "for simulation purposes" because encoder and decoder agree. Chapter 13 reached the same finding for the BCH code independently (worked example 13.1).

The consequence for this volume is that the simulator's models cannot be the golden references for the HDL: an FPGA built to the standard would disagree with them on every frame, and an FPGA built to agree with them would not interoperate with a standard ground station. The consequence for the simulator is wider: any software-in-the-loop test of Chapter 15 that passes real frames between a standard-conformant component and the simulator's link layer would fail.

The options are **(a)** correct the three models to the standards, add the standards' own properties (the randomiser's printed 40 bits, the zero syndrome of BCH codewords, the vanishing of RS codewords at the CCSDS roots) as tests in the simulator's suite, and regenerate any stored frames; **(b)** keep the models, document the link layer as a training approximation, and verify all HDL only against independent references such as those in `analysis/ch12_reference_check.py`; **(c)** make the coding selectable between the present behaviour and the standard, so that recorded sessions still replay. This volume uses the independent references for every HDL check and, with Chapter 13, recommends (a). The CRC-16 model is correct and remains a valid reference.

The general lesson is one that every verification engineer meets eventually: a reference model is a design artefact and must itself be verified against the specification, preferably by someone other than its author and with the specification's own examples where they exist.

---

## 12.7 The ECSS-E-ST-20-40C flow and ECSS-Q-ST-60-03C assurance

ECSS-E-ST-20-40C governs the engineering of ASICs, FPGAs and IP cores in ESA projects, and ECSS-Q-ST-60-03C the corresponding product assurance [ECSS-E-20-40; ECSS-Q-60-03]. They organise FPGA development as a sequence of phases, each closed by a review, from the definition of the requirements through architectural and detailed design to implementation, verification and validation on the target device, and they require a defined set of documents. The details of the tailoring belong to the project, but the shape is stable enough to plan with. Table 12.3 lists the phases as this volume applies them to E-1, with the main outputs.

**Table 12.3** — FPGA development phases and main outputs as applied to the EOSAT-1 companion FPGA.

| Phase | Main activities | Main outputs | Closing review |
|---|---|---|---|
| Definition | allocate functions to the FPGA (§12.1); write requirements with verification methods; choose technology with S6 | FPGA requirements specification; feasibility and risk assessment; verification plan (first issue) | requirements review |
| Architecture | partition into blocks; clocks, resets, CDCs; register map (Table 12.1); reuse of IP | architecture description; interface control document with the processor and the radio; updated verification plan | architecture or preliminary design review |
| Detailed design | write the HDL to the coding rules; unit test benches; reference models | HDL source under configuration control; verification reports at block level; coding-rule compliance | detailed design review |
| Implementation | synthesis, place and route, static timing; netlist simulation where required | netlist and bitstream with their versions; timing report; resource report | implementation review |
| Validation | tests on the target device on a breadboard or the engineering model, with the processor software | validation report; user manual for the software engineers; data package | qualification or acceptance review |

*[Source: ECSS-E-ST-20-40C and ECSS-Q-ST-60-03C (phase structure, review and documentation requirements); application to E-1 by this volume]*

The flow differs from software practice in the following ways.

**Verification is planned before design.** The verification plan is a first-phase output, and every requirement carries its method (simulation, formal proof, test on device, analysis or review). Chapter 13 shows how such a plan is built and closed.

**Reuse is controlled.** An IP core, whether from GRLIB [GRLIB], from a vendor or from a previous project, enters the design with its own documentation and verification evidence, and ECSS-Q-ST-60-03C asks for that evidence to be assessed. The CCSDS functions of E-1 are small enough that this volume writes them, which keeps the reuse question for the processor and its peripherals.

**The netlist and the bitstream are configuration items.** A bitstream is the equivalent of a flight software image, with the difference that it cannot be inspected line by line. It needs a version register in the design (Table 12.1's identification register), a checksum recorded at release, and a place in the ground reference copy of Chapter 11 §11.5.

The open tools used in this chapter cover the front end of the flow: GHDL for VHDL simulation [GHDL], Icarus Verilog and Verilator [VERILATOR] for Verilog, cocotb for Python test benches [COCOTB] and SymbiYosys for formal proof [SBY], the last two developed in Chapter 13. Synthesis, placement and timing for a flight FPGA use the device vendor's tools.

---

## Summary

| Topic | Key point |
|---|---|
| Logic or code | Logic for bit-level throughput, deterministic latency, independence from the software and interface timing; everything else stays in patchable software |
| Technologies | SRAM (reprogrammable, configuration upsets need scrubbing), flash (configuration immune, live at power-on), antifuse (one-time); E-1 proposes flash |
| HDL | Text describes concurrent hardware; signals update at process suspension, variables at once; loops in clocked processes unroll into logic |
| Synchronous rules | One clock edge per process, defined resets, no latches, no combinational loops, synchronise asynchronous inputs, register outputs |
| CDC | Two-flop synchroniser for one bit; handshake, Gray code or dual-clock FIFO for words; MTBF grows as $e^{t_r/\tau}$ |
| Register interface | One documented map; RW1C interrupt bits; keyed writes for safety functions; an identification register |
| CRC-16 | 0x1021, preset 0xFFFF; check value 0x29B1 reproduced by three Python routes, GHDL and Icarus Verilog |
| Randomiser | Short sequence from $x^8+x^7+x^5+x^3+1$; first octets FF 48 0E C0 9A, checked in GHDL |
| RS encoder | Palindromic $g(x)$: 15 shared multipliers, 572 XORs and 256 flip-flops in the core; codewords vanish at the 32 roots |
| TM timing | 156.25 clocks per bit at HIGH; the encoder is busy 0.0008 of each 79.94 ms frame; limit 20 Mbit/s bit-serial |
| Watchdog | Alternating key, 15-bit prescaler and 16-bit ms counter, reset by power-on only, unit switch after three resets; simulated in GHDL |
| References | S7-DR-05: the simulator's randomiser, BCH and RS models do not follow CCSDS; the HDL is verified against independent references |
| ECSS flow | Phased development with reviews; verification plan first; controlled reuse; bitstream as a configuration item |

---

## Problems

1. **Long randomiser.** Write a VHDL entity for the CCSDS long pseudo-randomiser, $h(x) = x^{17} + x^{14} + 1$, with the initial state 1100 0111 0001 1100 0 given in CCSDS 131.0-B-5 §10.4.3. The standard prints the first 40 bits of the sequence as 0001 1100 0111 0001 1011 1001 0001 1011 1010 1001; write a test bench that checks them. How many clock cycles does one 1115-octet frame need at one bit per clock?

2. **Latch.** Correct the latch-inferring process of §12.3.2 in two different ways, and explain which of the two you would prefer in a design with many outputs.

3. **Register map.** Extend Table 12.1 with the registers the TM encoder needs: per-VC buffer status, master and VC frame counters, rung selection and an idle-frame counter. State the access type of each and justify any keyed register.

4. **Multi-bit CDC.** The TC decoder's 16-bit codeblock counter is read by the processor in a different clock domain. Explain why sampling it through a 16-bit two-flop synchroniser is wrong, and design a correct crossing using a Gray code. How many bits change per increment in your design?

5. **RS in software.** Using worked example 12.3, estimate how many processor clock cycles per channel bit an 80 MHz LEON3 has at the HIGH rung. If a table-driven software RS encoder costs 30 cycles per message symbol per check symbol [ASSUMPTION], how much of the processor would encoding at HIGH consume? When, if ever, should EOSAT-1 do RS in software?

6. **Verilog translation.** Translate Listing 12.3 (the short randomiser) into Verilog, and identify which assignments must be non-blocking.

7. **Documents at review.** List the documents you would bring to the architecture review of the EOSAT-1 FPGA under ECSS-E-ST-20-40C as applied in Table 12.3, and for each state which reviewer question it answers.

8. **Watchdog counter.** Modify Listing 12.4 so that the reset count is cleared after 10 consecutive valid kicks. Give the minimum number of additional flip-flops and describe a test that shows the change works.

9. **Clock budget.** At what TM bit rate would a byte-serial RS encoder running at 20 MHz be busy for 10 % of each CADU period? Comment on what limits the design before that rate is reached.

## Answers

- **1.** 1115 × 8 = 8920 clock cycles per frame. Hint for the test bench: with the initial state loaded as $a_0 \dots a_{16}$ and the recurrence $a_{k+17} = a_{k+14} \oplus a_k$, the printed bits are $a_2, a_3, \dots$; the stage that feeds the output in the standard's logic diagram decides this alignment.
- **2.** (1) Assign every output in every branch (add the missing `else`). (2) Give each output a default assignment at the top of the process. The default assignment is preferable with many outputs: one line per output, and a later branch cannot leave an output unassigned by omission.
- **3.** Example: per-VC buffer status (RO, one bit per VC: empty, full, overflow sticky bit cleared by write-1-to-clear); master-channel frame counter (RO, 8 bits); VC frame counters for VC 0, 1, 7 (RO); rung selection (RW, keyed: a wrong rung silences the downlink, so a write needs the key word first, as the watchdog registers of Table 12.1); idle-frame counter (RO, 16 bits, wraps). Counters are read-only because the frame counts are defined by the protocol and must not be set by software.
- **4.** One bit per increment.
- **5.** $80 \times 10^6 / 128\,000 = 625$ cycles per channel bit. One frame carries 1115 message symbols, each needing 32 check-symbol updates: $1115 \times 32 \times 30 = 1.07 \times 10^6$ cycles per frame, at 12.51 frames per second $1.34 \times 10^7$ cycles per second, about 16.7 % of the processor.
- **6.** `always @(posedge clk) if (start) s <= 8'hFF; else if (en) s <= {s[7]^s[5]^s[3]^s[0], s[7:1]};` with `assign rbit = s[0];`. The assignments to `s` inside the clocked block must be non-blocking (`<=`) so that the new value is computed from the old register contents; the continuous assignment of `rbit` is outside the process.
- **7.** Requirements specification (are the functions and interfaces complete and verifiable?); architecture and design description with the partitioning and register map (does the design meet the requirements, and is the processor interface defined?); verification plan with coverage goals (will every requirement be shown, and how?); radiation and reliability analysis, including mitigation choices (are SEU effects analysed against the category?); resource and timing estimates (does it fit the device with margin?); reuse and IP file (are reused cores qualified?).
- **8.** A 4-bit counter of consecutive kicks (0 to 10): 4 flip-flops.
- **9.** The encoder needs 1279 clocks (63.95 µs) per 10 232-bit CADU; it is busy 10 % of the time when the CADU lasts 639.5 µs, a bit rate of 16.0 Mbit/s. The bit-serial output stage (one bit per clock, 20 Mbit/s) and, if enabled, a rate-1/2 convolutional code (10 Mbit/s) limit the design near or before that rate.

---

## References

- [ECSS-E-20-40] ECSS, *ASIC, FPGA and IP Core engineering* (ECSS-E-ST-20-40C), 11 October 2023. https://ecss.nl/standard/ecss-e-st-20-40c-asic-fpga-and-ip-core-engineering-11-october-2023/
- [ECSS-Q-60-03] ECSS, *ASIC, FPGA and IP Core product assurance* (ECSS-Q-ST-60-03C), 11 October 2023. https://ecss.nl/standard/ecss-q-st-60-03c-asic-fpga-and-ip-core-product-assurance-11-october-2023/
- [ECSS-E-HB-20-40] ECSS, *Engineering techniques for radiation effects mitigation in ASICs and FPGAs handbook* (ECSS-E-HB-20-40A), 11 October 2023. https://ecss.nl/home/ecss-e-hb-20-40a-engineering-techniques-for-radiation-effects-mitigation-in-asics-and-fpgas-handbook/
- [CCSDS-131] CCSDS, *TM Synchronization and Channel Coding* (CCSDS 131.0-B-5), Blue Book, Issue 5, September 2023, §4.3 (Reed-Solomon), §9 (ASM), §10 (pseudo-randomiser). https://ccsds.org/Pubs/131x0b5.pdf
- [CCSDS-132] CCSDS, *TM Space Data Link Protocol* (CCSDS 132.0-B-3), Blue Book, Issue 3, October 2021. https://ccsds.org/Pubs/132x0b3.pdf
- [CCSDS-231] CCSDS, *TC Synchronization and Channel Coding* (CCSDS 231.0-B-4), Blue Book, Issue 4, July 2021, Editorial Change 1 October 2024, §3 (BCH), §5 (CLTU). https://ccsds.org/Pubs/231x0b4e1.pdf
- [CCSDS-232] CCSDS, *TC Space Data Link Protocol* (CCSDS 232.0-B-4), Blue Book, Issue 4, October 2021. https://ccsds.org/Pubs/232x0b4e1c1.pdf
- [GRLIB] Frontgrade Gaisler, *GRLIB IP Library User's Manual*, version 2026.3, October 2026. https://download.gaisler.com/products/GRLIB/doc/grlib.pdf
- [GHDL] GHDL project, *GHDL documentation*. https://ghdl.github.io/ghdl/ (the checks in this chapter ran on GHDL 4.1.0)
- [VERILATOR] Snyder, W. et al., *Verilator User's Guide*. https://verilator.org/guide/latest/
- [COCOTB] cocotb project, *cocotb documentation*. https://docs.cocotb.org/en/stable/
- [SBY] YosysHQ, *SymbiYosys (sby) documentation*. https://symbiyosys.readthedocs.io/en/latest/
- [SOA-2026] Yost, B. D. et al., *State-of-the-Art Small Spacecraft Technology* (NASA/TP−20260003140), NASA Ames Research Center, 2026, Ch. 8, Table 8-4. https://www.nasa.gov/wp-content/uploads/2026/05/soa-2026.pdf
- [OPSSAT] ESA, "OPS-SAT in orbit, a stepping stone to smarter space operations", 20 December 2019. https://www.esa.int/Enabling_Support/Operations/OPS-SAT_in_orbit_a_stepping_stone_to_smarter_space_operations
- Icarus Verilog 12.0 (open-source Verilog simulator), used for Listing 12.2.
- EOSAT-1 configuration: `sim/configs/eosat1/` (rfsim.yaml, subsystems/ttc.yaml); simulator source `smo_common/protocol/ecss_packet.py`, `smo_rfsim/ccsds/` (scrambler.py, bch.py, reed_solomon.py, asm.py, tc_cltu.py); extensions E-1 and E-5 of this volume.
- Within the series: S6, *On-board Computers and FPGAs*; O2, *Signals from Orbit*; Chapters 9, 11, 13 and 15 of this volume.
