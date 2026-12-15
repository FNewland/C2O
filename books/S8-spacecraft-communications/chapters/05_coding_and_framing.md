# Chapter 5 — Channel Coding and Framing on Board

> **Recommended background.** CCSDS 131.0-B-6, *TM Synchronization and Channel Coding* (sections on the convolutional, Reed–Solomon, turbo and LDPC codes and on the pseudo-randomiser); CCSDS 231.0-B-4, *TC Synchronization and Channel Coding*; CCSDS 130.1-G-3, the Green Book that explains both. Chapter 3 of this book for the link budget into which the coding gain is entered, and Chapter 4 for the modulator that receives the coded symbols. The decoding of telemetry on the ground (Viterbi, Reed–Solomon and LDPC decoders, frame synchronisation in noise) belongs to O2, *Signals from Orbit*; this chapter stays on the spacecraft side of the antenna.

Between the packet store in the on-board computer and the power amplifier there is a short chain of digital functions that decides how many symbols the radio must send for each bit of telemetry and how much noise those symbols can survive. On EOSAT-1 that chain multiplies the number of bits by 2.31 on the SAFE and LOW rungs and by 1.16 on the HIGH rung, and in return lets the ground receiver work at an Eb/N0 several decibels lower than an uncoded link would need. Telecommand runs the other way: the spacecraft receives a block code it must decode itself, with hardware that is always on and must never accept a corrupted command. This chapter treats both chains as hardware the spacecraft engineer specifies, builds and verifies.

## Learning outcomes

By the end of this chapter you will be able to:

1. Describe the CCSDS telemetry coding options (convolutional, Reed–Solomon, concatenated, turbo, LDPC) and the pseudo-randomiser as functions implemented on the spacecraft, and draw the path from packet to channel symbol.
2. Compute the channel symbol rate and occupied bandwidth that a given frame length, code and modulation produce, counting every overhead.
3. Compute the coding gain of a code at a stated bit error rate by two independent routes and enter it correctly in a link budget.
4. Describe on-board telecommand decoding with BCH-coded CLTUs, compute CLTU length and acceptance probability, and explain the failure modes.
5. Decide where each coding function should run (transceiver FPGA, on-board computer, software) from rate, power and radiation arguments.

---

## 5.1 The data path from packet to symbol

The on-board computer produces telemetry as CCSDS space packets carrying PUS services. The radio sends symbols. Between the two lie the layers that CCSDS separates into the data link protocol sublayer (CCSDS132, the TM transfer frame) and the synchronisation and channel coding sublayer (CCSDS131). The engineer who owns the radio usually owns the second and shares the first with the on-board software team.

Figure 5.1 shows the chain as EOSAT-1 configures it. Packets from the real-time virtual channel (VC0) and the playback channel (VC1) are multiplexed into fixed-length transfer frames of 1115 bytes (`rfsim.yaml` `ccsds.tm_frame_length`). Each frame carries a 6-byte primary header, a 1107-byte data field and a 2-byte frame error control field (FECF, a CRC-16). The frame is then Reed–Solomon encoded, randomised, prefixed with an attached sync marker (ASM) and, on the SAFE and LOW rungs, convolutionally encoded before it reaches the modulator.

![Figure 5.1](figures/out/fig_s8_05_1_tm_path.png)

**Figure 5.1** — The EOSAT-1 telemetry coding path, with the byte count after each stage for one 1115-byte transfer frame. The HIGH rung bypasses the convolutional encoder and uses QPSK; SAFE and LOW use the full chain with BPSK.

*[Source: byte counts from `analysis/ch05_frame_expansion.py`; structure from CCSDS131 and CCSDS132.]*

The frame length is the first design decision, and on EOSAT-1 it follows from the Reed–Solomon code. The CCSDS RS(255,223) code takes 223 information bytes per codeword, and CCSDS131 interleaves several codewords symbol by symbol so that a burst of errors is spread across them. With interleaving depth I, the codeblock carries 223 × I bytes, and the transfer frame must fill it. EOSAT-1's 1115 bytes is exactly 5 × 223, so the configuration implies I = 5. Shorter frames are possible (I = 1 gives 223 bytes), and so is virtual fill, where a shortened codeword is padded with zeros that are never transmitted, but the frame length must be fixed for a mission phase because the ground frame synchroniser depends on it.

A longer frame spreads the fixed overhead over more data. The 8 bytes of header and FECF cost 0.72 % of a 1115-byte frame and 3.59 % of a 223-byte one. A longer frame also takes longer to fill. At SAFE, 1107 bytes of data at 1000 bit/s take 8.856 s, so a packet can wait almost 9 s for its frame to close if no idle fill is inserted. At LOW the frame period is 0.553 s and at HIGH it is 0.069 s.

The PUS packet is the unit the operations team sees, the frame is the unit the link protects, and the codeword is the unit the decoder corrects. Keeping the three straight avoids a common mistake: quoting the information rate (1000, 16 000, 128 000 bit/s) as if it were the symbol rate the ground modem must be set to. The rest of this chapter follows a frame down the chain and counts.

### 5.1.1 Counting the expansion

The number of channel bits sent per information bit is the product of every expansion in the chain. For a frame of length $L_f$ bytes with a data field of $L_f - 8$ bytes, RS(255,223) with depth I, a 4-byte ASM and a rate-$r$ convolutional code:

$$\epsilon = \frac{(255\,I + 4)}{(L_f - 8)} \cdot \frac{1}{r}$$

with $L_f = 223\,I$. The convolutional encoder runs continuously across frames on the downlink, so its six-bit tail is not paid per frame. For EOSAT-1 (I = 5, $r = 1/2$) the RS codeblock is 1275 bytes, the coded frame with its ASM (the channel access data unit, CADU) is 1279 bytes, and the convolutional encoder turns it into 20 464 channel bits. The expansion is 2.3107 channel bits per information bit on SAFE and LOW and 1.1554 on HIGH.

The baseline number in NUMBERS.md (S1) uses the factor 255/223 × 1115/1107 = 1.1518 per code stage, which omits the ASM. The ASM bypasses the randomiser and the Reed–Solomon encoder, yet every one of its bits is transmitted, and it adds 0.31 % to the symbol rate. Table 5.1 gives both. The difference is small enough to leave every bandwidth result of Chapter 4 unchanged to the precision quoted there, but the ground modem is set to a symbol rate, and the symbol rate must be computed with every transmitted bit included.

**Table 5.1** — Channel symbol rate and occupied bandwidth (SRRC roll-off 0.35) of the three EOSAT-1 rungs, counting the ASM, against the baseline factor that omits it.

| Rung | Information rate (bit/s) | Coding, modulation | Channel symbol rate (sym/s) | Without ASM (NUMBERS S1) | Occupied bandwidth (kHz) | Frame period (s) |
|---|---|---|---|---|---|---|
| SAFE | 1 000 | RS + conv., BPSK | 2 310.7 | 2 303.5 | 3.12 | 8.856 |
| LOW | 16 000 | RS + conv., BPSK | 36 972.0 | 36 856.4 | 49.91 | 0.553 |
| HIGH | 128 000 | RS only, QPSK | 73 944.0 | 73 712.7 | 99.82 | 0.069 |

*[Source: `analysis/ch05_frame_expansion.py`; tier definitions from `subsystems/ttc.yaml` `tm_rate_tiers`.]*

The check on Table 5.1 is a second route. The script builds an actual 1115-byte frame and passes it through the simulator's own reference encoders in `smo_rfsim.ccsds` (Reed–Solomon, randomiser, ASM, convolutional encoder) and measures the output: 1115, 1275, 1279 and 2560 bytes, the last including the 6-bit tail that the stand-alone encoder adds and the continuous downlink does not. The counted and measured lengths agree.

The same factor converts the housekeeping generation rate into channel load. The periodic housekeeping set generates 1759.4 bit/s of packets (summed from `telemetry/hk_structures.yaml`, as in S7; the 1378.5 bit/s of the `ttc.yaml` comment and of manual §2.4 is an older figure), which becomes 2026.4 bit/s with the baseline factor and 2032.8 bit/s once the ASM is counted. Either way LOW carries it with a wide margin and SAFE does not, which is the reason SAFE is a lifeline rate and not an operations rate (Chapter 1).

## 5.2 TM coding as hardware

### 5.2.1 Convolutional encoder

The CCSDS convolutional code has rate 1/2 and constraint length K = 7. The encoder is a shift register holding the current input bit and the six before it; two modulo-2 sums of selected register taps, with generator polynomials 171 and 133 in octal, give two output symbols per input bit [CCSDS131]. CCSDS131 also defines punctured versions at rates 2/3, 3/4, 5/6 and 7/8, made by deleting output symbols in a fixed pattern, which trade coding gain for bandwidth. In hardware the encoder is six flip-flops and two exclusive-OR trees; it is the smallest function in the chain.

Compatibility depends on details of the encoder. CCSDS131 inverts one of the two output symbols, so that a long run of zeros at the input does not produce a long run of zeros on the channel, and the order in which the two symbols leave the encoder is fixed. An encoder that gets either wrong produces a signal that decodes perfectly on a test bench built by the same team and not at all at a network station. The simulator's encoder in `smo_rfsim/ccsds/convolutional.py` uses the 171/133 taps without the output inversion; it is self-consistent with the simulator's decoder, which is all a training simulator needs, and it is exactly the kind of difference that the RF compatibility test of Chapter 14 exists to catch.

The decoder lives on the ground. Its performance for an encoder that is correctly built depends on the code's distance spectrum: the free distance of the K = 7 code is 10, and the union bound on the decoded bit error rate with soft-decision maximum-likelihood decoding is

$$P_b \le \sum_{d \ge 10} c_d \, Q\left(\sqrt{2\, d\, r\, E_b/N_0}\right)$$

where $c_d$ is the total number of information-bit errors on all paths of weight $d$ (36, 211, 1404, 11 633, … for d = 10, 12, 14, 16) and $Q$ is the Gaussian tail function. The bound is loose at low Eb/N0, where the sum is dominated by many terms, and tight at the low error rates that a link budget uses.

### 5.2.2 Reed–Solomon and interleaving

The RS(255,223) code works on 8-bit symbols in the Galois field GF(2⁸). It adds 32 parity symbols to every 223 information symbols and corrects any 16 symbol errors in the 255-symbol codeword, regardless of how many bits inside each symbol are wrong. CCSDS131 also defines RS(255,239), which corrects 8 symbol errors with 16 parity symbols (the "E = 8" option), and allows interleaving depths of 1, 2, 3, 4, 5 and 8. A symbol-wise interleaver of depth I writes byte $j$ of the frame into codeword $j \bmod I$, so a burst of up to 16 × I consecutive byte errors is shared among I codewords and each sees no more than 16.

The encoder is a linear feedback shift register of 32 byte-wide stages with constant multipliers in GF(2⁸). In an FPGA it occupies a few hundred logic cells and runs at the byte rate. CCSDS131 specifies the field generator polynomial and a dual-basis representation of the symbols; both must be implemented exactly, because a decoder built for one field representation cannot decode a codeword built in another, although both correct errors equally well in isolation. The simulator's encoder (`smo_rfsim/ccsds/reed_solomon.py`) uses the default field of the `reedsolo` library, as its own comment says, and its transmit chain encodes the five codewords of a frame one after the other instead of interleaving them (`pipeline/tx_chain.py`). Both choices are harmless inside the simulator and would fail a compatibility test against a CCSDS-compliant ground decoder. They are listed for the simulator owner in CHANGES_ch05.md.

### 5.2.3 Turbo and LDPC encoders

CCSDS131 adds two families of codes that approach the theoretical limit much more closely: parallel concatenated turbo codes at rates 1/2, 1/3, 1/4 and 1/6, and low-density parity-check (LDPC) codes, including a rate-7/8 code with an (8160,7136) block and the AR4JA family at rates 1/2, 2/3 and 4/5. For the spacecraft both are encoder problems, and encoders are much simpler than decoders. A turbo encoder is two small convolutional encoders and an interleaver memory the size of a block. An LDPC encoder for the CCSDS quasi-cyclic codes is a set of circulant matrix multiplications that can be built from shift registers and exclusive-OR gates, with memory for one codeword.

Their cost falls on the ground, where the iterative decoder runs, and on the frame structure, because their block lengths are fixed and do not match the 223 × I frame of the Reed–Solomon chain. A mission that moves from concatenated coding to LDPC changes its frame length, its ASM handling and its ground configuration together. What the spacecraft gains is power: the decoded-error plot of Section 5.4 shows the binary-input capacity limits for the relevant code rates, and the gap between the concatenated code and its limit is the gain that a modern code can recover.

### 5.2.4 Pseudo-randomiser and attached sync marker

The ground receiver recovers the symbol clock from transitions in the received signal. A frame of idle fill, or a block of zeros from a sensor that is switched off, contains few transitions. The script that builds the EOSAT-1 frame measures this directly: an idle frame with a zero data field, after Reed–Solomon encoding, has a transition density of 0.040 (one bit in 25 differs from its neighbour). After the CCSDS pseudo-randomiser it has 0.498, close to the 0.5 of random data.

The randomiser is an 8-stage linear feedback shift register with polynomial $x^8 + x^7 + x^5 + x^3 + 1$, reset to all ones at the start of each CADU, whose output is added modulo 2 to every bit after the ASM; its sequence repeats every 255 bits. Issue 6 of CCSDS131 makes it mandatory [CCSDS131]. Because the receiver regenerates the same sequence and adds it again, it costs nothing in rate. It sits after the Reed–Solomon encoder and before the convolutional encoder, so an error on the channel is not multiplied by de-randomisation.

The ASM is the 32-bit pattern 1ACFFC1D (hexadecimal) placed in front of every coded frame. The ground synchroniser correlates the incoming bit stream against it to find frame boundaries. The ASM is neither randomised nor Reed–Solomon coded; when a convolutional code is used, it passes through the convolutional encoder with the rest of the CADU. A BPSK receiver can lock with a 180° phase ambiguity, inverting every bit, and a synchroniser that also searches for the complemented ASM resolves the ambiguity at the same time; the simulator's `asm.py` does exactly this.

The simulator's transmit chain does not apply the randomiser at all. Section 5.5 returns to what that means for the training system.

## 5.3 Telecommand decoding on board

The uplink is where the spacecraft does the decoding, and its design priorities are different. A telemetry frame lost to noise costs a little data. A telecommand accepted with an undetected error can damage the spacecraft. On-board decoding must therefore favour rejection over miscorrection, and it must work with hardware that is powered from the unswitchable `ttc_rx` line and runs for the whole mission.

### 5.3.1 The CLTU and the BCH code

The ground sends a TC transfer frame (at most 1024 bytes, CCSDS232) wrapped in a communications link transmission unit (CLTU). The CLTU starts with the 16-bit start sequence EB90 (hexadecimal), carries the frame in code blocks of 7 information bytes, each followed by one byte of parity and filler, and ends with the 8-byte tail sequence C5C5C5C5C5C5C579 [CCSDS231]. If the frame is not a multiple of 7 bytes, the last block is padded with fill bytes (0x55 in the simulator). A preamble of alternating ones and zeros, the acquisition sequence, is sent before the CLTU so that the receiver can acquire bit lock; its length is a mission parameter.

The code in each block is a modified BCH(63,56) code: 56 information bits, 7 parity bits and one filler bit, with minimum distance 4. The decoder can be operated in one of two modes. In error-correcting mode it corrects any single error in a block and rejects blocks with two or more detectable errors. In error-detecting mode it corrects nothing and rejects any block with one to three errors. A CLTU is accepted block by block; the first rejected block ends the CLTU, and whatever frame data have been accepted are passed to the frame layer, where the CRC in the TC frame (CCSDS232) gives the final check.

For the 32-byte TC frame of Worked Example 5.3, five code blocks are needed (35 bytes, with 3 fill bytes), and the CLTU is 2 + 5 × 8 + 8 = 50 bytes, or 0.100 s at 4 kbit/s. The coding efficiency is 64 %; for a 1024-byte frame it rises to 86.3 % (147 blocks, 1186 bytes, 2.372 s).

### 5.3.2 Acceptance probability

With independent bit errors at probability $p$ on the uplink, a block of 63 significant bits is accepted correctly in error-correcting mode with probability

$$P_{blk} = (1-p)^{63} + 63\,p\,(1-p)^{62}$$

and in error-detecting mode with only the first term. A CLTU of $n$ blocks is accepted with probability $P_{blk}^{\,n}$. With uncoded BPSK, $p = \tfrac{1}{2}\,\mathrm{erfc}\sqrt{E_b/N_0}$. Figure 5.2 plots the rejection probability $1 - P_{blk}^{\,n}$.

![Figure 5.2](figures/out/fig_s8_05_2_cltu_rejection.png)

**Figure 5.2** — Probability that a CLTU is rejected against uplink Eb/N0 for a 32-byte frame in correcting and detecting mode and for a 1024-byte frame in correcting mode. The 9.6 dB line is the uncoded design point of `ttc.yaml`.

*[Source: `analysis/ch05_cltu.py`.]*

A 32-byte CLTU reaches 99 % acceptance at 6.76 dB in correcting mode and 9.03 dB in detecting mode; a 1024-byte CLTU needs 8.01 dB and 10.50 dB. At the 9.6 dB design point, a 32-byte CLTU is rejected about once in a million attempts in correcting mode and about three times in a thousand in detecting mode. Those numbers matter only for a weak uplink. EOSAT-1's uplink delivers 49.3 dB at 5° (NUMBERS.md N3), 42.5 dB above the 99 % point of the short CLTU, and the bit error probability there is so small that it underflows double precision. A noise-induced rejection on EOSAT-1 is effectively impossible; a rejection seen in operations points to a frequency, timing, configuration or interference problem.

### 5.3.3 Failure modes of the on-board decoder

The distance-4 code detects every pattern of up to three errors in a block when used for detection, but in correcting mode a three-error pattern can be miscorrected into a valid block. The probability of three or more errors in one block is $3.7 \times 10^{-11}$ at 9.6 dB and $4.9 \times 10^{-4}$ at 6 dB. The TC frame CRC is the defence against those cases, which is why it must never be disabled to save two bytes.

Other failure modes have nothing to do with noise. The receiver may fail to acquire because the uplink frequency is outside its acquisition window (Chapter 6). The CLTU may be cut short because the ground stops modulating early. A single-event upset in the decoder's configuration memory can change its behaviour until the next scrub or power cycle; because the receiver is on the unswitchable line, a stuck decoder cannot be cleared by switching it off from the ground, which is one reason EOSAT-1 carries a cold-redundant second transponder and a 24-hour command-loss timer that switches to it (`ttc.yaml` `cmd_loss_switch_timeout_s`, Chapter 6).

The BCH decoder itself is easy to verify exhaustively. The script `ch05_cltu.py` takes a code block from the simulator's encoder, flips each of its 64 bits in turn, and checks that the simulator's corrector restores the 56 information bits; it does in all 64 cases. The simulator's corrector searches by trial bit flips, which is slow, transparent and adequate for a training system. A flight decoder computes the 7-bit syndrome and corrects from a table.

### 5.3.4 LDPC for telecommand

CCSDS231 adds two short LDPC codes for telecommand, (128,64) and (512,256), which give a better uplink at the cost of a more complex on-board decoder. Baldi and co-authors compared LDPC, turbo and soft-decision BCH options for updating the TC code and found that the alternatives to LDPC can match or exceed its performance [BALDI13]. For EOSAT-1, with more than 40 dB of uplink margin, none of this is needed for power. The argument for LDPC telecommand on a small spacecraft is a weak uplink: a deep-space mission, a spacecraft that must be commanded through a low-gain antenna while tumbling, or a mission that shares an uplink frequency and needs to keep ground EIRP low.

## 5.4 Coding gain in the budget

### 5.4.1 Definition

Coding gain is the reduction in the Eb/N0 needed to reach a stated decoded error rate, comparing the coded link with an uncoded link using the same modulation, where Eb is the energy per information bit:

$$G_c = \left(\frac{E_b}{N_0}\right)_{uncoded} - \left(\frac{E_b}{N_0}\right)_{coded} \quad (\mathrm{same}\ P_b)$$

Coding gain is meaningless without the target error rate, because the curves have different slopes. It is defined per information bit, so the rate penalty of the code (the extra symbols) is already included. And it depends on the decoder: for the CCSDS convolutional code the union bound gives 4.17 dB at 10⁻⁵ with soft-decision Viterbi decoding and 6.52 dB with hard decisions, a difference of 2.35 dB, so a budget must say which decoder the ground uses.

The link budget in Chapter 3 enters the gain as a reduction of the required Eb/N0: `ttc.yaml` sets the uncoded requirement at 9.6 dB (BPSK at a bit error rate of 10⁻⁵) and subtracts 7.5 dB for the concatenated code and 6.0 dB for Reed–Solomon alone.

### 5.4.2 Two routes to the gain

Every number in this section is computed by `analysis/ch05_coding_gain.py`, which takes each code by at least two routes.

*Uncoded.* BPSK and Gray-coded QPSK need 9.59 dB for $P_b = 10^{-5}$. At the configured 9.6 dB the bit error rate is $9.74 \times 10^{-6}$, which confirms the design point.

*Convolutional, soft decision.* The union bound gives 4.17 dB at $10^{-5}$, a gain of 5.42 dB. The second route is a Monte Carlo simulation with a soft-decision Viterbi decoder written for this book: random information bits, the CCSDS 171/133 encoder, BPSK in Gaussian noise and a full traceback. Table 5.2 compares the two. At 3.5 dB and 4.0 dB, where the bound is tight, simulation and bound agree within the statistical scatter of 13 to 33 counted errors; at lower Eb/N0 the bound is loose, as expected.

**Table 5.2** — Decoded bit error rate of the CCSDS r = 1/2, K = 7 convolutional code with soft-decision Viterbi decoding: Monte Carlo against the union bound. Eb/N0 is per bit entering the convolutional encoder.

| Eb/N0 (dB) | Bits simulated | Errors counted | Monte Carlo BER | Union bound |
|---|---|---|---|---|
| 2.0 | 200 000 | 969 | 4.85 × 10⁻³ | 1.52 × 10⁻² |
| 3.0 | 200 000 | 87 | 4.35 × 10⁻⁴ | 5.76 × 10⁻⁴ |
| 3.5 | 400 000 | 33 | 8.25 × 10⁻⁵ | 1.05 × 10⁻⁴ |
| 4.0 | 1 000 000 | 13 | 1.30 × 10⁻⁵ | 1.84 × 10⁻⁵ |

*[Source: `analysis/ch05_coding_gain.py`, seeded; output in `ch05_coding_gain.out`.]*

*Concatenated RS + convolutional.* The Viterbi decoder's errors come in short bursts, and the simulation counts how many output bytes contain at least one error: about 2 to 3 bits are wrong in each bad byte. With the interleaver spreading bursts across five codewords, the byte errors seen by each RS decoder are close to independent. Taking them as independent, a bounded-distance decoder that corrects up to $t = 16$ symbol errors leaves a decoded symbol error rate of

$$P_{s,out} \approx \sum_{i=t+1}^{255} \frac{i}{255} \binom{255}{i} p_s^{\,i} (1-p_s)^{255-i}$$

where $p_s$ is the byte error rate out of the Viterbi decoder. Using the simulated $p_s$ and converting back to bits gives the concatenated curve in Figure 5.3. It crosses $10^{-5}$ at 2.25 dB per information bit, including the 0.58 dB rate penalty of the outer code ($10 \log_{10} 255/223$), for a gain of 7.34 dB. Ideal interleaving makes this slightly optimistic; with depth 5 a few long Viterbi bursts still put more than 16 errors into one codeword. CCSDS130_1 publishes curves for this code that are the benchmark for that effect.

*Reed–Solomon alone, hard decision.* On the HIGH rung the ground demodulator makes hard bit decisions, and the RS decoder corrects byte errors. Each byte is wrong with probability $p_s = 1 - (1-p)^8$, where $p$ is the channel bit error rate at Eb/N0 reduced by the code rate 223/255, and the formula above applies directly. The result is 6.16 dB for $10^{-5}$, a gain of 3.43 dB. The leading term of the sum ($i = 17$) carries 60.5 % of the total at that point, which is the limit check: as $p_s \to 0$ the result must collapse onto that single term.

*Capacity limits.* The capacity of the binary-input Gaussian channel sets the lowest Eb/N0 at which any code of a given rate can work with vanishing error rate. It is 0.19 dB for rate 1/2, −0.09 dB for the rate 0.437 of the concatenated code and 2.84 dB for the rate 0.875 of RS(255,223) alone. The concatenated code works about 2.3 dB from its limit at $10^{-5}$, and Reed–Solomon alone about 3.3 dB. Turbo and LDPC codes close most of that gap, at the cost of a different frame structure and a more capable ground decoder.

![Figure 5.3](figures/out/fig_s8_05_3_ber_curves.png)

**Figure 5.3** — Decoded bit error rate against Eb/N0 per information bit for the EOSAT-1 telemetry codes, computed in this book: uncoded BPSK/QPSK, the convolutional code (union bound and Monte Carlo points), RS(255,223) alone with hard decisions, and the concatenated code with ideal interleaving. Dotted lines are binary-input capacity limits; triangles mark the effective requirements that `ttc.yaml` implies (9.6 dB less the configured coding gain).

*[Source: `analysis/ch05_coding_gain.py`.]*

### 5.4.3 Design-review finding S8-DR-07: the HIGH-rung coding gain

Table 5.3 sets the computed gains against the configuration.

**Table 5.3** — Coding gain at a decoded bit error rate of 10⁻⁵: computed against configured.

| Code (rungs) | Required Eb/N0, computed (dB) | Gain, computed (dB) | Gain in `ttc.yaml` (dB) | Configured gain minus computed (dB) |
|---|---|---|---|---|
| RS + conv., soft Viterbi (SAFE, LOW) | 2.25 | 7.34 | 7.5 | 0.15 |
| RS alone, hard decision (HIGH) | 6.16 | 3.43 | 6.0 | 2.56 |
| Conv. alone, soft Viterbi (reference) | 4.17 | 5.42 | not used | — |

*[Source: `analysis/ch05_coding_gain.py`; configured values from `subsystems/ttc.yaml` `tm_rate_tiers[].coding_gain_db`.]*

The concatenated value agrees with the configuration to 0.15 dB, which is inside the uncertainty of the ideal-interleaving assumption. The Reed–Solomon value does not. The configured 6.0 dB for RS(255,223) alone is 2.56 dB more than the code delivers with hard decisions. The comment in `ttc.yaml` explains the origin: it says Reed–Solomon "contributes ~5-6 dB at BER 1e-5", which is the improvement RS brings when it is added outside a convolutional code (from about 4.2 dB to about 2.2 dB in Figure 5.3, plus the steepening of the curve). Used alone, over an uncoded link, the same code gains 3.43 dB.

*Consequence.* The HIGH rung's effective requirement rises from 3.6 dB to 6.16 dB, and the worst-case HIGH margin (Troll at 5°, NUMBERS.md N2) falls from 26.0 dB to 23.4 dB. The link still closes by a wide margin, so this changes no operational decision, but it does change every HIGH-rung margin in the manual, the simulator's `link_margin` telemetry and the ground predictions by the same 2.56 dB, and it would matter on a mission with less margin to spare.

*Options.* (a) Correct `coding_gain_db` for HIGH to 3.4 dB and regenerate the budget tables (`sim/tools/link_budget_ladder.py`, manual §3.2); this is the recommended option and costs nothing in hardware. (b) Keep 6.0 dB by flying the concatenated code on HIGH as well: QPSK with RS + convolutional coding at 128 kbit/s occupies 199.6 kHz (problem 5.2), 0.2 % of the 90 MHz downlink allocation, and recovers 3.91 dB. (c) Move HIGH to an LDPC code, which would beat both but changes the frame length and the ground configuration. The finding is S8-DR-07 in Appendix F.

### 5.4.4 Implementation loss and where it lives

The computed curves are for ideal demodulation and decoding. A real modem loses some of the gain to imperfect carrier and clock tracking, to quantisation of the soft decisions and to finite traceback length. EOSAT-1's budget carries these in `implementation_loss_db` (2.0 dB, of which 0.7 dB is modem implementation in extension E4), and `ttc.yaml` correctly warns against adding the same loss to the required Eb/N0 as well. When a coding gain is copied from a published curve, the engineer must check whether that curve already includes implementation losses; the Green Book curves are mostly ideal simulations, and measured hardware curves are typically a few tenths of a decibel to the right.

## 5.5 EOSAT-1's coding by rung

### 5.5.1 What is configured

Table 5.4 collects the coding configuration as the flight configuration files state it, with the extension E7 that places each function in hardware.

**Table 5.4** — EOSAT-1 coding and framing by function.

| Function | Configuration | Where it runs (E7) | Source |
|---|---|---|---|
| TM transfer frame | 1115 bytes, VC0 real-time, VC1 playback, VC7 idle, FECF on | OBC software | `rfsim.yaml` `ccsds` |
| Reed–Solomon | RS(255,223), I = 5, all rungs | transceiver FPGA | `ttc.yaml` tiers, `rfsim.yaml` `rs_enabled` |
| Randomiser | CCSDS, mandatory in CCSDS131 issue 6 | transceiver FPGA | CCSDS131 |
| ASM | 1ACFFC1D | transceiver FPGA | CCSDS131 |
| Convolutional | r = 1/2, K = 7 on SAFE and LOW; bypassed on HIGH | transceiver FPGA | `ttc.yaml` `coding` |
| Modulation | BPSK (SAFE, LOW), QPSK (HIGH), SRRC 0.35 | transceiver | `ttc.yaml`, `rfsim.yaml` |
| TC decoding | CLTU, BCH(63,56), 4 kbit/s BPSK | transceiver FPGA | `rfsim.yaml` CLTU, E7 |

The configuration has a simple logic. SAFE and LOW are the rungs that must work when something is wrong: stowed antenna, tumbling, safe mode. They get the strongest code and the constant-envelope modulation. HIGH is earned in good conditions and spends its margin on rate.

### 5.5.2 What the simulator flies

A training simulator need not reproduce every bit of the flight chain, though the engineer should know where it departs. Four departures are visible in the configuration and code of `smo_rfsim`:

1. `rfsim.yaml` sets `convolutional_enabled: false`, with the comment that the pure-Python Viterbi decoder is too slow, so in FRAME and RF modes every rung runs Reed–Solomon only. The link budget (`ttc_basic`) still credits SAFE and LOW with the concatenated gain, so the budget and the simulated bit stream describe different codes on those rungs.
2. The transmit chain encodes the five RS codewords of a frame sequentially, without interleaving.
3. The Reed–Solomon field representation is the `reedsolo` default; the CCSDS generator and dual basis are not implemented.
4. No pseudo-randomiser is applied in the transmit chain, although `scrambler.py` implements one.

None of these changes what an operator sees on the consoles, and each is a sensible economy for a teaching system. Each would, however, make a recording from the simulator undecodable by a standard CCSDS ground decoder, which matters the moment the simulator is used to rehearse an RF compatibility test (Chapter 14) or to feed a real ground modem. They concern the training system and leave the spacecraft design untouched, so CHANGES_ch05.md lists them as notes for the simulator owner.

### 5.5.3 Where the coding should run

E7 places the encoders and the TC decoder in the transceiver's FPGA. The alternatives are the OBC hardware (an FPGA or ASIC beside the processor) or the OBC software. Three arguments settle it.

*Rate and load.* An estimate for software encoding on the 80 MHz LEON3-class OBC of the series baseline, assuming a table-driven Galois-field multiply-accumulate of about 5 cycles and 32 of them per input byte, gives 2.58 million cycles per second for Reed–Solomon at 128 kbit/s, 3.2 % of one core; the convolutional encoder at 16 kbit/s costs about 0.15 million cycles per second at 4 cycles per output symbol. The load is small, but it is a hard real-time load on a processor that also runs FDIR, attitude control interfaces and the packet store.

*Independence.* The SAFE rung and the bootloader beacon must work when the OBC application software is not running. If the encoder lives in the application software, a software fault removes the coding exactly when the strongest code is most needed. In the transceiver FPGA it is independent of the OBC software.

*Radiation.* An FPGA implementation is exposed to single-event upsets in its configuration memory. The consequences are bounded. An upset in a register of the convolutional encoder corrupts the next six input bits' worth of output, twelve channel symbols, which the Viterbi decoder sees as a short error burst and usually corrects. An upset in a parity register of the Reed–Solomon encoder corrupts one parity byte of one codeword, a single symbol error that the ground decoder corrects. An upset in the configuration memory can change the circuit itself and persists until scrubbing or reconfiguration; triple modular redundancy of the encoder registers, periodic configuration scrubbing and a telemetry counter of RS-corrected symbols reported by the ground together make such a fault visible and recoverable.

The TC decoder is the stronger case for dedicated hardware: it must work with the OBC in reset, because one of the commands it must accept is the one that resets the OBC.

## 5.6 Worked examples

### Worked Example 5.1 — One EOSAT-1 frame through the coder

*Inputs.* Frame length 1115 bytes (`rfsim.yaml` `ccsds.tm_frame_length`); 6-byte header and 2-byte FECF (CCSDS132, `fecf_present: true`); RS(255,223) (`rs_enabled: true`); 4-byte ASM; r = 1/2 convolutional code on SAFE and LOW (`ttc.yaml` `coding: CONV_RS`); BPSK on SAFE and LOW, QPSK on HIGH; SRRC roll-off 0.35 (`rfsim.yaml` `rrc_rolloff`).

*Method.* Count each stage (Section 5.1.1), then convert information rate to channel symbol rate and occupied bandwidth $B = R_s(1+\alpha)$.

*Result.* I = 1115/223 = 5; RS codeblock 1275 bytes; CADU 1279 bytes; 20 464 channel bits per frame after the convolutional encoder. Expansion 2.3107 (SAFE, LOW) and 1.1554 (HIGH) channel bits per information bit. LOW: 16 000 × 2.3107 = 36 972.0 sym/s, occupied bandwidth 49.91 kHz. HIGH: 128 000 × 1.1554 / 2 = 73 944.0 sym/s, 99.82 kHz. SAFE: 2 310.7 sym/s, 3.12 kHz.

*Sanity check.* The simulator's encoders, run on a real frame, produce the same lengths. The result is 0.31 % above the NUMBERS.md S1 values because S1 omits the ASM. A ground modem set to 36 856 sym/s would see a 116 sym/s (0.31 %) clock offset, well inside a symbol-timing loop's pull-in range, so the error would not be noticed in operations; it would show up as a discrepancy in a compatibility-test report.

### Worked Example 5.2 — Checking the configured coding gains

*Inputs.* `ttc.yaml`: `required_eb_n0_db` 9.6, `coding_gain_db` 7.5 (CONV_RS) and 6.0 (RS); target bit error rate 10⁻⁵.

*Method.* Section 5.4.2: closed form for the uncoded case; union bound and Monte Carlo for the convolutional code; Monte Carlo byte errors plus the bounded-distance RS formula for the concatenated code; the RS formula on hard bit decisions for RS alone.

*Result.* Uncoded 9.59 dB. Concatenated 2.25 dB, gain 7.34 dB (configured 7.5 dB). RS alone 6.16 dB, gain 3.43 dB (configured 6.0 dB). HIGH margin at Troll, 5°, falls from 26.0 dB to 23.4 dB.

*Sanity check.* Simulation and union bound for the inner code agree at 3.5 and 4.0 dB (Table 5.2). Every result lies to the right of the corresponding capacity limit (−0.09 dB and 2.84 dB). The ordering is as expected: concatenated beats convolutional alone, which beats Reed–Solomon alone at 10⁻⁵.

### Worked Example 5.3 — A 32-byte telecommand

*Inputs.* TC frame of 32 bytes; CLTU format of CCSDS231 as implemented in `smo_rfsim/ccsds/tc_cltu.py`; 4 kbit/s (`ttc.yaml` `tc_uplink_rate_bps`); uplink Eb/N0 49.3 dB at 5° (NUMBERS.md N3).

*Method.* Section 5.3.1 for the length; Section 5.3.2 for acceptance.

*Result.* 5 code blocks with 3 fill bytes; CLTU 50 bytes (the simulator's encoder also gives 50 bytes); 0.100 s on air plus the acquisition sequence; efficiency 64 %. 99 % acceptance at 6.76 dB (correcting mode) or 9.03 dB (detecting mode). The configured uplink exceeds the correcting-mode requirement by 42.5 dB.

*Sanity check.* The single-error correction capability is checked exhaustively on the simulator's BCH implementation (64 of 64 single errors corrected). As $E_b/N_0 \to \infty$ both modes give acceptance probability 1; at 9.6 dB detecting mode, which has no correction, is rejected more often (0.3 %) than correcting mode (one in a million), as it must be.

## 5.7 Verification

The coding chain is verified at three levels. At unit level, the encoders are checked bit for bit against reference vectors: known input frames with known coded outputs, generated by an independent implementation (a ground decoder vendor's software or an open implementation such as the one used by gr-satellites [GRSAT]) and compared exhaustively. This is a test, and it is the only method that catches a wrong field representation or a missing symbol inversion. At subsystem level, the transceiver's output is demodulated and decoded by a CCSDS-compliant ground decoder with the transmitter driven by the flight software, with noise added to measure the decoded error rate against Eb/N0 at three or four points; the measured curve, shifted by the implementation loss, must lie within a stated tolerance of the analysis curve of Figure 5.3. At system level, the RF compatibility test with the ground station (Chapter 14) repeats the decoding with the actual station equipment.

The coding gain in the budget is verified by analysis, as in this chapter, with the margin policy of Chapter 3 covering the uncertainty. The TC decoder is verified by test: valid CLTUs with zero and one injected error per block must be accepted, CLTUs with two errors in a block must be rejected at that block, and a frame with a bad CRC must be rejected at the frame layer.

## Summary

The coding chain on EOSAT-1 turns 1107 bytes of frame data into 1279 bytes of coded frame and, on the SAFE and LOW rungs, into 20 464 channel bits. Counting every overhead, including the 4-byte ASM, the expansion is 2.3107 channel bits per information bit with concatenated coding and 1.1554 with Reed–Solomon alone, which sets the symbol rates (2 310.7, 36 972.0 and 73 944.0 sym/s) and occupied bandwidths (3.12, 49.91 and 99.82 kHz) of the three rungs.

Computed by two routes each, the coding gains at 10⁻⁵ are 7.34 dB for the concatenated code and 3.43 dB for Reed–Solomon alone. The first agrees with the configuration; the second is 2.56 dB below the configured 6.0 dB, which lowers the worst HIGH-rung margin from 26.0 dB to 23.4 dB (finding S8-DR-07). The telecommand chain uses BCH-coded CLTUs; a 32-byte command occupies 50 bytes and 0.1 s, and with 49.3 dB of uplink Eb/N0 noise-induced rejection is negligible, so a rejected command in operations points to a configuration or frequency problem. The encoders and the TC decoder belong in the transceiver's FPGA, where they work with the OBC application software stopped and where radiation effects on them are bounded and observable.

## Problems

1. **E = 8 Reed–Solomon.** EOSAT-1 is reconfigured to RS(255,239) with interleaving depth 5. What frame length is required, what is the RS expansion factor, and how many channel bits per information bit does the HIGH rung then send (ASM included)?
2. **Concatenated coding on HIGH.** If the HIGH rung used RS + convolutional coding at 128 kbit/s, what would its occupied bandwidth be with BPSK and with QPSK (roll-off 0.35, ASM included), and how much margin would it gain over RS alone at 10⁻⁵?
3. **Randomiser.** What is the period of the CCSDS randomiser sequence, and what transition densities does the chapter's script measure for an idle EOSAT-1 frame before and after randomisation? Explain why the randomiser is placed after the Reed–Solomon encoder.
4. **CLTU for a 64-byte frame.** How many code blocks and fill bytes, how long is the CLTU, how long does it take at 4 kbit/s, and what is the coding efficiency?
5. **Detection or correction.** For a 32-byte CLTU, how much more uplink Eb/N0 is needed for 99 % acceptance in detecting mode than in correcting mode? Argue which mode EOSAT-1 should use given its uplink margin.
6. **Stowed antenna.** Using the corrected HIGH-rung margin at Troll (5°), what spacecraft antenna gain would leave exactly 3 dB of margin with Reed–Solomon alone? What gain would suffice with the concatenated code?
7. **An upset in the encoder.** A single-event upset flips one bit in (a) the convolutional encoder's shift register and (b) one parity register stage of the Reed–Solomon encoder. How many input bits and channel symbols are affected in case (a), and how many RS symbol errors does the ground decoder see in case (b)?
8. **Frame length.** Compare a 223-byte frame (I = 1) with the 1115-byte frame on the SAFE rung: frame period and fixed overhead (header plus FECF) as a percentage of the frame.

### Answers

1. 1195 bytes; 255/239 = 1.0669; 1.0775 channel bits per information bit.
2. 399.3 kHz (BPSK), 199.6 kHz (QPSK); 3.91 dB.
3. 255 bits; 0.040 before, 0.498 after.
4. 10 blocks, 6 fill bytes; 90 bytes; 180 ms; 71.1 %.
5. 2.27 dB (9.03 against 6.76 dB). With 49.3 dB available either mode is acceptable; detecting mode rejects rather than corrects and so gives the lower miscorrection risk.
6. −17.4 dBi with RS alone; −21.4 dBi with the concatenated code.
7. (a) 6 input bits, 12 channel symbols; (b) 1 symbol error, within the 16 the decoder corrects.
8. 1.72 s against 8.856 s; 3.59 % against 0.72 %.

*[Source: `analysis/ch05_problems.py`.]*

## References

- [BALDI13] Baldi, M. et al., "Advanced channel coding for space mission telecommand links", arXiv:1310.0744, 2013.
- [CCSDS130_1] CCSDS 130.1-G-3, *TM Synchronization and Channel Coding — Summary of Concept and Rationale*, 2020.
- [CCSDS131] CCSDS 131.0-B-6, *TM Synchronization and Channel Coding*, 2026.
- [CCSDS132] CCSDS 132.0-B-3, *TM Space Data Link Protocol*, 2021.
- [CCSDS231] CCSDS 231.0-B-4, *TC Synchronization and Channel Coding*, 2021.
- [CCSDS232] CCSDS 232.0-B-4, *TC Space Data Link Protocol*, 2021.
- [GRSAT] Estévez, D., *gr-satellites documentation*, v5.10.
