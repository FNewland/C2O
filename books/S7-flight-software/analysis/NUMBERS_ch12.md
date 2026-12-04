# S7 Chapter 12 — number log (FPGA functions and HDL design)

Run 2026-12-01: `python3 ch12_encoder_timing.py`, `python3 ch12_reference_check.py` (needs GHDL and Icarus Verilog for the HDL runs; GHDL 4.1.0, Icarus Verilog 12.0 used).

| Quantity | Value | Unit | Label | Script | Inputs / note | Independent check |
|---|---|---|---|---|---|---|
| RS interleave depth | 5 | - | C | `ch12_encoder_timing.py` | 1115 / 223 | 1115 = 5 x 223 exactly; allowed depths 1,2,3,4,5,8 |
| CADU length | 1279 | octet | C | `ch12_encoder_timing.py` | ASM + codeblock | 4 + 1115 + 160 |
| Clocks per bit at HIGH | 156.25 | cycles | C | `ch12_encoder_timing.py` | 128000 bit/s | 20e6/128e3 |
| CADU time at HIGH | 79.94 | ms | C | `ch12_encoder_timing.py` |  | 10232 bits / 128 kbit/s |
| Frames per second at HIGH | 12.51 | 1/s | C | `ch12_encoder_timing.py` |  |  |
| Encoder busy time per CADU | 63.95 | us | C | `ch12_encoder_timing.py` |  | 1279 clocks at 20 MHz |
| Encoder duty at HIGH | 0.0008 | - | C | `ch12_encoder_timing.py` | fraction of a CADU period the encoder is busy |  |
| Limiting case 1 Mbit/s | 20.0 | cycles | C | `ch12_encoder_timing.py` | limiting case 1 Mbit/s |  |
| CADU time at SAFE | 10232.0 | ms | C | `ch12_encoder_timing.py` |  | = 128 x HIGH value |
| Clocks per TC bit | 5000.0 | cycles | C | `ch12_encoder_timing.py` | 4000 bit/s |  |
| Max CLTU time | 2.372 | s | C | `ch12_encoder_timing.py` |  | 1186 octets at 4 kbit/s |
| Single-counter watchdog width | 31 | bits | C | `ch12_encoder_timing.py` | single counter | 2^31 = 2.15e9 > 1.2e9 |
| Prescaler width | 15 | bits | C | `ch12_encoder_timing.py` | divide 20 MHz to 1 kHz (20 000) |  |
| ms counter width | 16 | bits | C | `ch12_encoder_timing.py` | count 60 000 ms |  |
| Flip-flops in Listing 12.4 | 51 | flip-flops | C | `ch12_encoder_timing.py` | state 2 + prescaler 15 + ms 16 + key 16 + reset count 2 |  |
| Synchroniser MTBF (illustrative) | 407.0 | log10 years | A | `ch12_encoder_timing.py` | one flip-flop; tau 50 ps, Tw 100 ps [ASSUMPTION] | device constants assumed |
| MTBF with 0.5 ns slack (illustrative) | 86.0 | s | A | `ch12_encoder_timing.py` | if only 0.5 ns of slack were left |  |
| CRC-16 of '123456789', LFSR | 0x29B1 |  | C | `ch12_reference_check.py` | LFSR, one bit per step | published check value 0x29B1; table route and simulator agree; GHDL and Icarus pass |
| CRC residue | 0x0000 |  | C | `ch12_reference_check.py` | CRC over message+CRC is zero | property of CRC without final XOR |
| Randomiser first octets | FF480EC09A |  | C | `ch12_reference_check.py` | reference implementation | CCSDS 131.0-B-5 printed 40 bits; GHDL run of Listing 12.3 |
| Simulator randomiser first octets | FF5AEAB269 |  | C | `ch12_reference_check.py` | smo_rfsim.ccsds.scrambler | differs from octet index 1 |
| BCH parity octet, zero information | 0xFE |  | C | `ch12_reference_check.py` | all-zero information: parity 0x7F complemented, filler 0 | all codewords divisible by g(x); Ch. 13 reaches 0xFE independently |
| Simulator BCH agreement | 0 |  | C | `ch12_reference_check.py` | random codeblocks | sim parity = reference with parity uncomplemented (1000/1000) |
| Degree of RS g(x) | 32 |  | C | `ch12_reference_check.py` |  |  |
| Distinct constant multipliers | 15 |  | C | `ch12_reference_check.py` | constant multipliers needed with sharing | palindromic g |
| XORs in shared multipliers | 316 |  | C | `ch12_reference_check.py` | 2-input XORs, 15 shared constant multipliers | unshared count 668 |
| RS register flip-flops | 256 |  | C | `ch12_reference_check.py` | parity register flip-flops | 32 x 8 |
| Codeword vanishes at roots | True |  | C | `ch12_reference_check.py` | codeword vanishes at all 32 roots (second method) | defining property of the code |
| Simulator RS codeword satisfies CCSDS roots | False |  | C | `ch12_reference_check.py` | does the simulator codeword satisfy the CCSDS code? |  |
| Watchdog GHDL test (3 checks) | True |  | C | `ch12_reference_check.py` |  |  |
| Long randomiser alignment (P12.1 hint) | 2 |  | C | `ch12_reference_check.py` | printed bits = a_(k+offset) of the recurrence a_(k+17) = a_(k+14) xor a_k from the initial state | printed bits found in recurrence output |
| P12.5 software RS load at HIGH | 16.7 | % | A | `ch12_encoder_timing.py` |  | [ASSUMPTION 30 cycles per symbol per check symbol] |
| P12.9 rate at 10 % encoder duty | 16.0 | Mbit/s | C | `ch12_encoder_timing.py` |  |  |

## Assumptions in force

- [ASSUMPTION: 20 MHz FPGA system clock] (extension E-1).
- FPGA watchdog 60 s and unit switch after 3 resets (E-5 and EXTENSIONS_ch12.md).
- Metastability constants tau = 50 ps, Tw = 100 ps are illustrative only; S6 supplies device values.
- Byte-serial RS encoder at one octet per clock.
