# Chapter 5 — Memory technologies and error correction

An on-board computer is a processor wrapped in memory. The processor of Chapter 3 executes from it, the boot chain of Chapter 4 reads its first instruction from it, the packet stores hold the hours of housekeeping that operations depend on between passes, and the patch the ground team uploads after an anomaly lands in it. Every one of those memories is exposed to the particle environment of Chapter 7, and every one wears out, loses charge or develops faults at its own rate. This chapter treats memory as a hardware engineer has to: which technology to put where and why, how error-correcting codes are built and what they can and cannot catch, how the address space is laid out and audited, how long a store lasts and how many write cycles it consumes, and what the ground's memory-management service does to the hardware.

The EOSAT-1 examples use the on-board computer described in `manual/04_obdh.md` and the two memory-map files of the configuration. The first derives the single-error-correcting, double-error-detecting code of the size the GR712RC uses for its SRAM and PROM, the teaching case for the Reed–Solomon code that protects the 256 MiB SDRAM [EXTENSION E2]; the second audits the address space and finds four discrepancies; the third works out how long the housekeeping store keeps its history and what that costs the flash.

**Learning outcomes.** After this chapter the reader can:

1. Compare SRAM, SDRAM, NOR and NAND flash, MRAM and FRAM on density, endurance, retention, power and radiation response, and place each in an OBC.
2. Derive the Hamming SEC and SEC-DED codes, compute syndromes by hand, and state what BCH and Reed–Solomon codes add.
3. Lay out a memory map and size packet stores and image slots against requirements.
4. Calculate flash endurance and wear-levelling needs for a stated write load.
5. Explain PUS memory management (load, dump, check) in terms of the hardware it touches.

## 5.1 Memory technologies

### 5.1.1 Volatile memory: SRAM and SDRAM

Static RAM stores each bit in a cross-coupled pair of inverters, six transistors in the common cell. It needs no refresh, it is fast and it draws little current when idle, but the cell is large, so densities stay in the megabit range. Processors use SRAM on the die for caches, register files and tightly coupled memory. The GR712RC's on-chip memories are SRAM, protected by EDAC inside the device [GR712RC]; the heavy-ion test of that device counted 432 128 bits of on-chip memory, check bits included [Sturesson-2011].

Synchronous dynamic RAM stores a bit as charge on a small capacitor behind one access transistor. The cell is far smaller than an SRAM cell, so gigabit devices are possible, but the charge leaks and every row must be refreshed every few tens of milliseconds. The memory controller issues the refresh and handles the row/column addressing and burst protocol. EOSAT-1's 256 MiB of working memory per OBC is SDRAM in this book [EXTENSION E2], behind the GR712RC's memory controller, which adds EDAC check bits to every word it writes [GR712RC].

Both technologies lose their contents at power-off. For an OBC that matters twice. A reboot after a watchdog bite (Chapter 4) discards everything in SDRAM, so anything that must survive a reset (the reboot counter, the last reboot cause, the time-correlation coefficients) lives in non-volatile memory or in a small battery-free register that the bootloader preserves. And the SDRAM must be loaded at every boot from a non-volatile image, which is what makes the image slots of §5.3.3 necessary.

In radiation the two behave differently. An SRAM cell upsets when a particle deposits more charge at a sensitive node than the critical charge (Chapter 7 §7.3.1). An SDRAM cell can upset in the same way, and an SDRAM device can also suffer single-event functional interrupts (SEFI) in its control logic, where a whole device stops responding or a block of addresses reads wrongly until the device is reset or re-initialised. A SEFI is not a bit error that EDAC can correct, so the controller must detect it (for example by a burst of uncorrectable errors or a failed mode-register read-back) and re-initialise the device.

### 5.1.2 Non-volatile memory: NOR, NAND, MRAM, FRAM

**NOR flash** stores a bit as charge on a floating gate or in a charge-trap layer, with cells wired so that any byte can be read at random, as from a ROM. A processor can execute in place from NOR, so boot code and application images often live there. Writing is slow and asymmetric: a write can only change bits in one direction, and returning them needs an erase of a whole sector, typically tens to hundreds of kilobytes. Each erase wears the cell's oxide, so NOR has a rated endurance in program/erase (P/E) cycles and a rated data retention.

**NAND flash** puts cells in series strings, which makes the array denser and cheaper per bit but removes random access. Data are read and written in pages and erased in blocks of many pages. NAND devices leave the factory with bad blocks and develop more in use, and their raw bit-error rate needs a strong error-correcting code (BCH or LDPC) in the controller. Mass memories of gigabytes, such as the 2 GB mass memory of manual 04 §2.1 and the payload's 20 GB store (`payload.yaml total_storage_mb`), are NAND in practice. Software that manages NAND (the flash translation layer: bad-block table, wear levelling, garbage collection) is flight software, and S7, *Flight Software*, owns it; the hardware constraints it must respect are the page and block geometry, the endurance, the ECC strength and the power-loss behaviour.

**MRAM** (magnetoresistive RAM) stores a bit in the magnetisation of a magnetic tunnel junction. Reads and writes are byte-addressable and fast, endurance is very high and retention does not depend on stored charge, so the storage element itself is insensitive to the charge deposited by an ion. The access transistors and sense amplifiers are ordinary CMOS and can still upset or latch up, so an MRAM part needs radiation data like any other. Densities are lower than flash.

**FRAM** (ferroelectric RAM) stores a bit in the polarisation of a ferroelectric capacitor. It shares MRAM's byte addressing and low write energy, and its storage element is also tolerant of ionising particles; densities are lower still. Table 5.1 compares the six technologies on the properties that matter in an OBC.

**Table 5.1** — Memory technologies compared for OBC use. Entries are relative; a specific part's data sheet and radiation report replace them in a design.

| Property | SRAM | SDRAM | NOR flash | NAND flash | MRAM | FRAM |
|---|---|---|---|---|---|---|
| Volatile | yes | yes | no | no | no | no |
| Access | random, fast | burst, fast | random read; sector erase | page read/write, block erase | random | random |
| Density | low | high | medium | highest | low–medium | low |
| Write endurance | unlimited | unlimited | limited (P/E rated) | limited, lower per cell than NOR at high density | very high | very high |
| Refresh or ECC needs | none | refresh; EDAC for SEU | EDAC advised | strong ECC mandatory | EDAC advised | EDAC advised |
| Dominant radiation concern | SEU, MBU | SEU, SEFI | TID on charge pumps, SEFI in write state machine | SEFI, TID, raw BER | SEL/SEU in CMOS periphery | SEL/SEU in CMOS periphery |
| Typical OBC role | caches, on-chip RAM | working memory | boot code, images, config | mass memory, archives | config, counters, logs | config, counters |

*[Source: technology descriptions from [NASA-SOA-AVIONICS] §8 (memory and data storage); radiation concerns from [ECSS-E-HB-20-40A] and Chapter 7.]*

Flash is also the memory most often damaged by total ionising dose. The high-voltage charge pump that programs and erases the cells fails first, often at a dose where reads still work, so a flash device can turn read-only part way through a mission. For EOSAT-1's 3-year design life the dose analysis of Chapter 7 sets the part requirement; flash that cannot show that dose with margin is a candidate for MRAM in the configuration role, where write endurance matters more than density.

### 5.1.3 Endurance, retention and wear levelling

The number that matters for a flash design is the number of P/E cycles each block sees over the mission, set against the rated endurance at the worst-case temperature. For a store written as a ring of $N$ fixed-size slots, each written packet consumes one slot, and every slot is erased once per revolution of the ring. With packets arriving at rate $r$ (packets per second), the wrap rate and the cycles over a life $T_\mathrm{life}$ are

$$n_\mathrm{wrap} = \frac{r}{N}$$

$$C = \frac{r\,T_\mathrm{life}}{N}$$

The slot model is conservative because it charges a full erase cycle to every slot even if packets are smaller than the slot. The other limiting case writes bytes rather than slots and spreads them over a larger region with ideal wear levelling, so that each byte of a region of size $M$ sees

$$C_\mathrm{WL} = \frac{\dot B\,T_\mathrm{life}}{M}$$

where $\dot B$ is the byte rate. A design sits between the two; which one applies depends on how the flight software lays out the store, so the hardware specification quotes the slot model and asks S7 to show it does at least as well.

Retention runs the other way: charge leaks from floating gates faster at high temperature and after many P/E cycles, so a block that has been cycled hard holds its data for less time. A store that is rewritten every few hours never tests retention; an application image or a configuration table that is written once before launch and read for three years does. Data sheets quote retention at a stated temperature and cycle count; the OBC specification takes the board temperature range from S2, *Spacecraft Thermal Control*, and requires retention over the design life at the upper end of it. A periodic re-write ("refresh") of the image slots from a verified copy, triggered by ground command after a memory check (§5.4), restores the margin.

Wear levelling is the flight software's job, but two hardware facts shape it. The erase unit (sector or block) sets the granularity: a store that rewrites a 128 KiB configuration table to change one parameter cycles the whole sector. And a power loss during an erase or program leaves the sector in an undefined state, so the hardware must give the software a way to detect it (a CRC per record and a write-in-progress marker) and the power system must hold the rail long enough to finish a page program after a brown-out warning (Chapter 4 §4.2).

## 5.2 Error-detecting and error-correcting codes

### 5.2.1 Parity, Hamming distance and the SEC code

A code adds check bits to data bits so that some errors can be detected and some corrected. The property that decides how many is the minimum Hamming distance $d_\mathrm{min}$ between any two valid codewords, the smallest number of bit positions in which they differ [Hamming-1950]. A code with distance $d_\mathrm{min}$ detects any pattern of up to $d_\mathrm{min}-1$ errors and corrects any pattern of up to $t$ errors, with

$$t = \left\lfloor \frac{d_\mathrm{min} - 1}{2} \right\rfloor$$

A single parity bit gives $d_\mathrm{min} = 2$: it detects any odd number of flipped bits and corrects nothing. Hamming's single-error-correcting code reaches $d_\mathrm{min} = 3$ by placing $r$ check bits so that the pattern of failed checks, the syndrome, spells out the position of a single flipped bit. For $k$ data bits and $r$ check bits the $r$-bit syndrome must name every one of the $k + r$ positions plus the "no error" case:

$$2^r \ge k + r + 1$$

The construction numbers the codeword positions from 1. Check bit $c_j$ sits at position $2^j$ and is the even parity of every position whose binary index has bit $j$ set. On reading, the receiver recomputes each check; the syndrome $s$ is the XOR of the indices of all positions holding a 1, which is zero for a valid codeword and equals the index of the flipped bit after a single error.

The (7,4) code is the smallest useful case: $r = 3$, $k = 4$, positions $p_1 p_2 d_1 p_4 d_2 d_3 d_4$. For the data nibble 1011, $p_1 = d_1 \oplus d_2 \oplus d_4 = 0$, $p_2 = d_1 \oplus d_3 \oplus d_4 = 1$ and $p_4 = d_2 \oplus d_3 \oplus d_4 = 0$, giving the codeword 0110011. Flip position 5 ($d_2$) and the syndrome computed on reading is 5, which points at the bit to invert. The script `analysis/ch05_secded.py` repeats this for all 16 nibbles and all 7 single errors and locates every one.

### 5.2.2 SEC-DED (39,32) step by step

A single-error-correcting code has a dangerous failure: two flipped bits produce a non-zero syndrome that points at a third, innocent bit, and the decoder "corrects" a good bit into a bad one. Adding one overall parity bit $p_0$ over the whole codeword raises the distance to 4. A single error now flips the overall parity and gives a non-zero syndrome; a double error leaves the overall parity correct but gives a non-zero syndrome, which the decoder reports as uncorrectable instead of acting on it. This is the single-error-correcting, double-error-detecting (SEC-DED) code, and the extended Hamming form is the one derived here.

For 32 data bits, $2^6 = 64 \ge 32 + 6 + 1$, so six Hamming check bits suffice for SEC and the overall parity makes seven. The codeword has 39 bits: positions 1 to 38 carry the Hamming code (check bits at 1, 2, 4, 8, 16, 32; data in the other 32 positions, data bit 0 at position 3 up to data bit 31 at position 38) and position 0 carries $p_0$. Figure 5.1 shows the parity-check matrix this defines: each of the six syndrome rows selects the positions whose index has that bit set, and the seventh row is all ones.

![Figure 5.1](figures/out/fig_S6_05_1_secded_matrix.png)

**Figure 5.1** — Parity-check matrix of the (39,32) extended Hamming SEC-DED code. Row $s_k$ covers every position whose binary index contains $k$; row $p_0$ covers the whole codeword. Data, check and overall-parity positions are coloured. Computed by `figures/scripts/fig_S6_05_1_secded_matrix.py`.

The decoding rules follow from the two quantities computed on reading, the syndrome $s$ and the overall parity check $P$ (0 if the 39 bits have even parity), as Table 5.2 sets out.

**Table 5.2** — SEC-DED decision table.

| Syndrome $s$ | Overall parity $P$ | Interpretation | Action |
|---|---|---|---|
| 0 | 0 | no error | pass data |
| ≠ 0, ≤ 38 | 1 | single error at position $s$ | invert bit $s$, count a corrected error |
| 0 | 1 | single error in $p_0$ | invert $p_0$, count a corrected error |
| ≠ 0 | 0 | double error | flag uncorrectable, do not modify |
| > 38 | 1 | three or more errors (detected by chance) | flag uncorrectable |

*[Source: construction after [Hamming-1950]; table derived in `analysis/ch05_secded.py`.]*

**Worked example 5.1. SEC-DED encoding of a telemetry word.**

*Inputs.* The 32-bit word 0x0801C000: the first four octets of an EOSAT-1 telemetry packet primary header (version 0, type 0 = TM, secondary-header flag 1, APID 0x001; sequence flags 11, count 0) as defined by [CCSDS-133.0-B-2] and built by the simulator's protocol layer. Code: (39,32) extended Hamming, positions as above.

*Method.* The word has data bits 14, 15, 16 and 27 set (0x0001C000 sets 14 to 16; 0x08000000 sets 27). Data bits 11 to 25 sit at positions 17 to 31 and data bit 27 at position 34, so the ones land at positions 20, 21, 22 and 34. The syndrome of the data alone is the XOR of those indices:

$$20 \oplus 21 \oplus 22 \oplus 34 = 010100 \oplus 010101 \oplus 010110 \oplus 100010 = 110101 = 53$$

Setting the check bits to the binary digits of 53 cancels it: $c_1 = 1$, $c_2 = 0$, $c_4 = 1$, $c_8 = 0$, $c_{16} = 1$, $c_{32} = 1$. The codeword now holds eight ones (four data, four check), so $p_0 = 0$ for even parity.

*Result.* Check bits 101011 (in the order $c_1 c_2 c_4 c_8 c_{16} c_{32}$), overall parity 0; the 39-bit codeword, read with bit $n$ as position $n$, is 0x05 0071 0012. Two error cases complete the example. Flipping data bit 13 (position 19) gives syndrome 19 and odd overall parity, so the decoder inverts position 19 and returns 0x0801C000. Flipping data bits 13 and 20 (positions 19 and 26) gives syndrome $19 \oplus 26 = 9$ with even overall parity: the decoder reports a double error and leaves the word alone, which is what keeps the corrupted word from being "repaired" at position 9.

*Check.* `analysis/ch05_secded.py` encodes the same word and 200 random words and injects every single error (39 per word, 7 839 in all) and every double error (741 per word, 148 941 in all): all single errors are corrected and all double errors are detected, with no failures. A third case shows the limit of the code. Of the 9 139 triple-error patterns on the example word, 2 807 give a syndrome above 38 and are flagged; the other 6 332, a fraction of 0.69, are miscorrected into a wrong word that the decoder reports as a single correction. SEC-DED protects against the single and double upsets of Chapter 8's model and against nothing worse; multiple-bit upsets that can hit three bits of one word are handled by interleaving (§8.2.3) so that they land in different words.

The price of SEC-DED is 7 check bits for 32 data bits, a storage overhead of 0.219 and a code rate of 0.821. Wider words amortise the check bits better. The inequality above, plus one bit for double detection, gives 5 check bits for 8 data bits, 6 for 16, 7 for 32, 8 for 64 (the common (72,64) DIMM organisation, overhead 0.125) and 9 for 128.

### 5.2.3 BCH, Reed–Solomon and symbol errors

Hamming codes are the single-error member of the binary BCH family; longer BCH codes correct $t$ errors per block with roughly $m t$ check bits for blocks of up to $2^m - 1$ bits, and NAND flash controllers use them (and LDPC codes) to correct the many raw bit errors that dense cells produce.

Reed–Solomon (RS) codes work on symbols of $m$ bits instead of single bits. An RS$(n,k)$ code over GF($2^m$) adds $n - k$ check symbols and corrects any $t = (n-k)/2$ wrong symbols, however many bits inside each symbol are wrong. That makes RS codes strong against bursts: with 4-bit symbols and $t = 2$, any burst of up to 5 adjacent bits falls inside at most two symbols and is corrected, which is the failure pattern of a multiple-cell upset or of a single data line of a memory device stuck. The CCSDS downlink code RS(255,223) over 8-bit symbols corrects 16 symbols per codeword in the same way.

The GR712RC memory controller offers a Reed–Solomon option for SDRAM, with 16 check bits per 32 data bits, beside its BCH SEC-DED for SRAM and PROM [GR712RC]. D3, *The Space Environment and Its Effects*, assumes that RS option for EOSAT-1's SDRAM, and so does this book's extension E2 for the flight design. This chapter derives the (39,32) SEC-DED case because it can be worked by hand, its failure statistics are simple, and a code of that size protects the GR712RC's SRAM and PROM. The RS option corrects every pattern SEC-DED corrects and every burst confined to two symbols, so uncorrectable-error rates computed for SEC-DED are an upper bound for the RS organisation; Chapter 8 computes both.

### 5.2.4 CRCs for images and telecommands

A cyclic redundancy check detects errors and corrects none. It treats a message as a polynomial over GF(2), divides it by a generator polynomial $G(x)$ of degree $r$ and appends the $r$-bit remainder. A CRC with a well-chosen generator detects every burst of length up to $r$, every odd number of errors if $(x + 1)$ divides $G(x)$, and all but a fraction $2^{-r}$ of long random error patterns.

EOSAT-1 uses the 16-bit CRC of ECSS packet error control on every telecommand and telemetry packet [ECSS-E-ST-70-41C], with polynomial $x^{16} + x^{12} + x^5 + 1$ (0x1021) and register preset 0xFFFF; the simulator implements it as CRC-16/CCITT-FALSE in `smo_common.protocol.ecss_packet`, and the S6 memory-check service uses the same function. Manual 04 §4.2 states that every telecommand is validated with it. Hardware implements the CRC as a 16-bit linear-feedback shift register with XOR taps at bits 0, 5 and 12; a byte-wide version computes eight steps per clock with a small XOR network, which is how an FPGA telecommand decoder checks a frame at line rate (Chapter 12).

A worked check for the problems: the TC(17,1) connection-test telecommand to APID 0x001 with sequence count 1 and the PUS-C three-octet TC secondary header has the nine octets 18 01 C0 01 00 04 2F 11 01 before its error control field, and its CRC is 0x5670. Two independent implementations agree (the bit-serial routine in `analysis/ch05_secded.py` and Python's `binascii.crc_hqx` with preset 0xFFFF), and both reproduce the standard check value 0x29B1 for the ASCII string "123456789". The undetected fraction for long random errors is $2^{-16} = 1.53 \times 10^{-5}$. A CRC of that strength is the right tool to verify a 512 KiB image after upload (§5.4). Inside the memory it can only report that an image has gone bad; EDAC is what prevents the damage.

## 5.3 The memory map

### 5.3.1 EOSAT-1's address space

The memory map is the contract between the board designer, the bootloader, the flight software and the ground. It states, for every address range, which device answers, whether it is volatile, who may write it, how it is protected and what it is for. A map that disagrees with itself in two places is a source of anomalies, and the EOSAT-1 configuration's own history shows it: `memory/memory_map.yaml` records in its header that before it existed the map was hard-coded in three disagreeing places, so that writes to unmapped addresses were accepted (defect 71 of the simulator).

The configuration now has two map files with different jobs. `subsystems/memory_map.yaml` declares the OBC's regions by type (read-only, flash, RAM), including the four S15 packet-store partitions sized from `mcs/pus_services.yaml`. `memory/memory_map.yaml` is the map the PUS memory-management service (§5.4) enforces: it lists access rights, fill patterns and live bindings, and anything not in it is rejected as an illegal address. Figure 5.2 draws the non-volatile part to scale.

![Figure 5.2](figures/out/fig_S6_05_2_memory_map.png)

**Figure 5.2** — EOSAT-1 non-volatile address space to scale, from `subsystems/memory_map.yaml`. Blue regions are also declared in the PUS S6 map and can be loaded, dumped or checked from the ground; orange regions (the four S15 stores) appear only in the subsystem map. Drawn by `figures/scripts/fig_S6_05_2_memory_map.py`.

**Worked example 5.2. Memory-map audit.**

*Inputs.* `subsystems/memory_map.yaml` (11 regions), `memory/memory_map.yaml` (7 regions and the request limits), `mcs/pus_services.yaml` (S6 limit and S15 store capacities), `telemetry/hk_structures.yaml` (11 HK structures), packet overheads from the simulator protocol layer (6-octet primary header, 9-octet PUS-C TM secondary header including the 6-octet CUC, 2-octet SID, 2-octet CRC) and the 256-octet packet limit (`tm_builder.MAX_TM_PACKET_OCTETS`).

*Method.* Sort each map by start address and test every adjacent pair for overlap; compare the two maps region by region; sum the non-volatile sizes; recompute each HK packet's length from its parameter formats and compare with the store slot; compute the size of the memory-dump packet at the configured limit. All in `analysis/ch05_memory_map.py`.

*Results.*

1. Neither map has an overlap. The subsystem map holds 14.0 MiB of non-volatile regions with the top at 0x00FC0000, inside a 16 MiB NOR device [EXTENSION E3], and 384 KiB of RAM.
2. The two maps disagree. Five regions appear only in the subsystem map (the HK, Event, Science and Alarm stores and the Stack/Heap region): 12.875 MiB that the ground cannot address with the memory-management service. One region appears only in the PUS map: the 12-byte `aocs_gains` window at 0x2010_0000, which is bound to live AOCS torque gains, so patching it changes spacecraft behaviour.
3. The RAM the ground can patch is 262 156 bytes, 0.098 % of the 256 MiB SDRAM. This book reads those RAM regions as windows that the flight software exposes inside the SDRAM, which E2 records; a map that described the whole SDRAM would invite patches into the operating system's own data.
4. The largest housekeeping packet is the AOCS structure (SID 2) at 153 octets on the wire: 134 octets of parameters plus 19 of overhead. The simulator's own `TMBuilder` produces the same length. The configuration comments and the packet-size test quote 152 octets, a figure from before the CUC fine field grew to two octets. The HK store's slot, 4 194 304 bytes over 18 000 packets, is 233.0 bytes, so the margin over the largest packet is 52 %.
5. The memory-dump limit is 1 024 bytes in `memory/memory_map.yaml` and 4 096 bytes in `mcs/pus_services.yaml`. At 1 024 bytes the TM(6,6) dump report is 1 047 octets (header 15, address 4, length 2, data, CRC 2), four times the 256-octet packet limit, and the dump path does not segment it. The largest dump that fits one packet is 233 bytes.

*Sanity checks.* The sum of the store partitions equals the sum of `capacity_bytes` in `pus_services.yaml` (the configuration's own consistency test checks the same); every region start is aligned to the smaller of its size and 64 KiB, which keeps address decoding simple; the packet lengths agree by two routes.

These results are design-review findings, recorded with their options so that the owner can decide.

> **S6-DR-08. The two memory maps disagree.** *Finding:* the PUS S6 map omits the four S15 stores and the Stack/Heap region (12.875 MiB), and the subsystem map omits the `aocs_gains` window. *Consequence:* the ground cannot verify a store partition with a memory check after an anomaly, and the subsystem map, which a hardware or ICD reviewer reads, does not show the one region where a patch alters control behaviour. *Options:* (a) generate both files from one source, with access and binding attributes added to the subsystem map; (b) add the stores to the PUS map as read-only (dump and check allowed, load refused); (c) keep two files and add a consistency test that every PUS region lies inside a subsystem region. Option (b) with (c) costs least.

> **S6-DR-09. The memory-dump packet exceeds the mission packet limit.** *Finding:* a dump at the configured 1 024-byte limit produces a 1 047-octet TM(6,6); `pus_services.yaml` allows 4 096 bytes. *Options:* (a) set `max_dump_bytes` to 233 in both files; (b) segment TM(6,6) with the CCSDS grouping flags as the configuration already does for long S12, S11 and S19 reports. Option (a) is a two-line change; (b) keeps dumps efficient on the HIGH downlink tier.

> **S6-DR-10. The largest HK packet is 153 octets on the wire.** *Finding:* comments in `pus_services.yaml` and the packet-size test give 152 octets. *Consequence:* none on margin (52 %); the documentation should agree with the wire format.

### 5.3.2 Packet stores and their sizing

An S15 packet store is a region of non-volatile memory that the flight software writes packets into and the ground empties by a dump during a pass [ECSS-E-ST-70-41C]. Sizing it needs four numbers: the rate at which packets arrive, the size of each packet, the longest time between dumps that the store must cover, and the policy when it fills (stop or overwrite the oldest). EOSAT-1's HK store is circular, which keeps the newest data if a pass is missed, and its capacity is enforced in packets (18 000), with the byte partition sized so that 18 000 of the largest packet fit.

**Worked example 5.3. How long does the HK store last, and what does it cost the flash?**

*Inputs.* HK structures and intervals from `telemetry/hk_structures.yaml`; default enabled structures SID 1 (EPS, 1 s) and SID 11 (Beacon, 30 s) from `simulation.yaml default_enabled_sids`; HK store capacity 18 000 packets, circular (`mcs/pus_services.yaml`); S3 HK packets routed to store 1 (`tm_storage.SERVICE_TO_STORE`); longest gap between contacts 79.3 min (O1 number log, contact statistics); design life 3 years (series baseline). The S1 verification and S8 function reports, which also go to store 1, are left out: they are command-driven and small beside 1 Hz housekeeping.

*Method.* Packet rate $r = \sum_i 1/T_i$ over the enabled structures; retention $N/r$; P/E cycles by the slot model of §5.1.3; repeated with all eleven structures enabled, the commissioning configuration.

*Results.* With the default structures, $r = 1 + 1/30 = 1.033$ packets per second, and the store holds 4.84 h of history: 3.7 times the longest gap between contacts. With all eleven structures enabled, $r = 2.30$ packets per second (219 bytes per second) and the retention falls to 2.17 h, 1.6 times the longest gap. In P/E cycles over 3 years the default case costs 5 435 cycles per slot and the full case 12 097 (Figure 5.3).

*Checks.* A discrete-event simulation that writes packets at each structure's cadence into an 18 000-slot ring and reads the age of the oldest packet at steady state gives 4.84 h, the same as the closed form. The byte-model limiting case, with the full byte rate spread over the whole 16 MiB device by ideal wear levelling, gives 1 238 cycles, a factor of ten lower, which brackets the design between a poor and a perfect store layout.

![Figure 5.3](figures/out/fig_S6_05_3_store_wear.png)

**Figure 5.3** — Program/erase cycles per slot of the 18 000-slot circular HK store over EOSAT-1's 3-year design life, against the rate of packets written. Dots mark the default SID set and the all-SID commissioning set; horizontal lines mark two endurance classes. Data from `analysis/ch05_memory_map.py`; drawn by `figures/scripts/fig_S6_05_3_store_wear.py`.

The retention result is comfortable for routine operations: a single missed pass still leaves history from before the previous contact. It is less comfortable when two or three consecutive passes are lost during a ground-station outage with all structures enabled, which is the case the commissioning plan should consider before it enables everything for days at a time.

The endurance result turns into a requirement. A part rated for $10^4$ cycles is used to 54 % of its endurance by the default configuration and to 121 % if all structures stay on for the whole life. With a margin factor of 2 on cycles `[ASSUMPTION: margin policy for wear-out items set at 2 in this book pending the author's ruling]`, the HK store needs a rated endurance of at least 24 194 cycles at the upper board temperature, or a store layout that spreads wear over more of the device.

> **S6-DR-11. HK store endurance needs a stated requirement.** *Finding:* with all HK structures enabled for the 3-year life, the slot model gives 12 097 P/E cycles, more than a $10^4$-cycle flash allows. *Options:* (a) specify NOR endurance of at least $2.5 \times 10^4$ cycles over temperature (most space-grade NOR exceeds this; the part's data sheet must show it); (b) require the flight software to wear-level the store over the whole device, which brings the slot count up and the cycles down by the ratio of the regions; (c) put the HK store in MRAM. Option (a) is a parts-selection item for Chapter 13.

### 5.3.3 Two images and a configuration table

The subsystem map gives two application slots of 512 KiB each (Application A at 0x0010_0000, Application B at 0x0018_0000) and a 128 KiB configuration region, behind a write-protected primary bootloader and its backup copy of 64 KiB each. The arrangement is the standard one for a small OBC and its logic follows from the failure cases. The bootloader is never written in flight, so a failed upload cannot destroy the means of recovery. One application slot always holds a known-good image while the other receives an upload; the bootloader checks the CRC of the selected image before jumping to it (10 s in the simulator, Chapter 4) and falls back to the other slot if the check fails. The configuration table is separate from the code so that a parameter change does not require a new image and does not cycle the image sectors.

The slot size is a design margin in its own right. An image that grows past 512 KiB cannot be uploaded without a new memory map, so the image size is tracked as a budget against the slot from the first software build (S7 owns the number; S6 owns the slot). The upload itself is bounded by the memory-management limits: at the configured `max_load_bytes` of 512 bytes, a full image takes 1 024 load telecommands, which sets the pass time for a patch on the uplink rate.

## 5.4 Memory management from the ground: load, dump and check

ECSS-E-ST-70-41C's memory-management service (PUS service 6) gives the ground three operations on the on-board memory: load data to an address, dump the contents of an address range to the ground, and check an address range by having the spacecraft compute a checksum and report it [ECSS-E-ST-70-41C]. EOSAT-1 implements them as MEM_LOAD (S6.2), MEM_DUMP (S6.5, reported in TM(6,6)) and MEM_CHECK (S6.9, reported in TM(6,10)), with the region rules and limits of `memory/memory_map.yaml`.

Each operation touches hardware in a specific way, and the hardware designer must make sure it is safe to do so.

- **Load.** A write to a flash region is a program operation, possibly preceded by a sector erase, so the flight software must erase and program the right sector and must not be executing from it at the time. A write to a read-only region is refused at acceptance (S1.8 code 0x0002 in the simulator), and the hardware should enforce the same rule: the boot PROM's write-enable line is tied off or fused, so that no software fault can program it.
- **Dump.** A read is safe for most memory, but a read of a live register window has side effects on some devices (a status register that clears on read), so mapped peripheral windows need an explicit "dump allowed" attribute.
- **Check.** A checksum over a range lets the ground verify a megabyte with one 12-octet report instead of thousands of dumps. EOSAT-1 uses the same CRC-16 as packet error control, with a limit of 0x100000 bytes per request; the limit is set so that the ground can always reconstruct the CRC from a bounded number of dumps, as the file's own comment explains.

The check is the operation operators use most after an upload. Verifying a 512 KiB image needs one MEM_CHECK against a CRC computed on the ground from the file that was uploaded; reading the same image back by dumps at the 233-byte packet-safe size would take 2 251 dumps. Checks are also how a slow corruption is found before it matters: a periodic check of both image slots and the configuration table, compared with the CRCs held in the ground's configuration database, reveals a flash bit that EDAC has not yet been asked to correct because nothing has read it. EDAC corrects on read, and code that is never executed is never read. Scrubbing the flash (reading every word through EDAC and rewriting a corrected sector) is therefore part of the protection of Chapter 8, at a slower cadence than the SDRAM scrub.

The 16-bit check has a limit worth stating to operators. Two different images agree in CRC with probability $2^{-16}$, so a check that matches after a single-bit error is impossible (a CRC detects every single-bit error), but a check that matches after an arbitrary corruption of the image is possible at that probability. For the first verification of a new image after upload the ground can afford a full dump and a byte-by-byte comparison; afterwards, periodic checks are adequate.

## 5.5 Case study: a flash file system that reset a rover

Eighteen days after landing in January 2004, NASA's Spirit rover began resetting its computer repeatedly. JPL's account of the recovery, published on 1 February 2004, attributes the resets, about one an hour, to on-board software that was unable to manage the rover's flash memory, which held many files left over from the seven-month cruise [JPL-Spirit-2004]. The team kept the rover operating in a mode that avoided using flash, deleted thousands of the old files, and planned to reformat the flash and reinstall a clean copy of the flight software; once the file population was reduced the computer stayed up in its normal mode.

*[Source: [JPL-Spirit-2004].]*

The engineering lessons for a small spacecraft's OBC follow from the facts in that account, without needing the detailed internal mechanism.

1. **Memory management load grows with use, and nothing in a short ground test exercises it.** A file system or packet-store index that works with a few hundred entries can fail with thousands. The hardware specification should state the number of records the store must manage at end of life, and the verification should fill the store to that number on the engineering model (Chapter 14).
2. **A recovery mode that does not depend on the failed memory is what kept the mission alive.** EOSAT-1's bootloader has no S15 storage service and runs without touching the packet stores (manual 04 §3.2), which is the same protection: a store that cannot be mounted cannot stop the spacecraft from being commanded.
3. **The ground needs a way to clear and reformat the store without a working application.** On EOSAT-1 that argues for keeping a store-reset function in the bootloader's restricted command set or in a hardware-level erase command, and for making the store partitions visible to the memory-management service (finding S6-DR-08) so that the ground can inspect them.

## Summary

SRAM, SDRAM, NOR and NAND flash, MRAM and FRAM each fill a particular place in an OBC: SRAM and SDRAM for working memory, NOR for boot code and images, NAND for mass storage, MRAM and FRAM where endurance and byte writes matter. Volatile memories are lost at every reset; flash wears out with P/E cycles and loses charge with temperature and use, and its charge pump is often the first victim of dose.

A code of minimum distance $d$ corrects $\lfloor (d-1)/2 \rfloor$ errors. The (39,32) extended Hamming code adds seven check bits to a 32-bit word, corrects every single error and detects every double error, as the exhaustive test of 7 839 single and 148 941 double patterns confirms; it miscorrects 69 % of triple errors, which interleaving keeps out of a single word. Reed–Solomon codes correct symbol errors and therefore bursts. CRCs detect, with an undetected fraction of $2^{-r}$ for long errors, and EOSAT-1 uses the 16-bit ECSS CRC for packets and memory checks.

EOSAT-1's maps are free of overlaps and hold 14.0 MiB of non-volatile regions, but the PUS map omits the four packet stores, the dump limit produces a packet four times the mission limit, and the largest HK packet is 153 octets. The HK store keeps 4.84 h of history with the default structures and 2.17 h with all of them, and in the full configuration it consumes 12 097 P/E cycles over 3 years, which sets a flash endurance requirement of about 25 000 cycles with margin.

## Problems

**5.1** A Hamming (7,4) codeword is read as 1011011 (positions 1 to 7). Compute the syndrome, correct the word and give the data nibble.
*Answer:* syndrome 7; corrected codeword 1011010; data bits $d_1 d_2 d_3 d_4$ = 1010.

**5.2** How many check bits does a SEC-DED code need for 64-bit data words, and what is its storage overhead? Repeat for 16-bit words.
*Answer:* 8 bits, overhead 0.125 (the (72,64) code); 6 bits for 16-bit words, overhead 0.375.

**5.3** An RS(12,8) code over GF($2^4$) protects a 32-bit word with four 4-bit check symbols. How many symbol errors does it correct, and what is the longest burst of adjacent bit errors it always corrects?
*Answer:* 2 symbols; any burst of up to 5 bits.

**5.4** Compute by hand, bit-serially, the CRC-16 (polynomial 0x1021, preset 0xFFFF, no final XOR) of the two octets 0x2F 0x11, and verify it with a script.
*Answer:* 0x09C7. (Script check: `binascii.crc_hqx(bytes([0x2F, 0x11]), 0xFFFF)`.)

**5.5** The AOCS structure (SID 2, 4 s) is commanded to 2 s while the default structures stay enabled. How long does the HK store retain history?
*Answer:* $r = 1 + 1/30 + 1/2 = 1.533$ packets/s; retention 3.26 h.

**5.6** A NOR flash rated for $10^4$ P/E cycles holds the HK store as an 18 000-slot ring. What constant packet rate uses exactly half its endurance over 3 years?
*Answer:* $r = 0.5 \times 10^4 \times 18\,000 / (3 \times 365.25 \times 86\,400) = 0.951$ packets/s.

**5.7** A proposed new region "Patch Buffer" starts at 0x0020_0000 with size 0x40000. Which existing EOSAT-1 region does it overlap, and by how many bytes?
*Answer:* the Configuration region (0x0020_0000 to 0x0021_FFFF); overlap 0x20000 = 131 072 bytes.

**5.8** Plan a memory check of both 512 KiB image slots and the configuration table under `max_check_bytes` = 0x100000. How many MEM_CHECK telecommands are needed, and how many 233-byte dumps would the same coverage take?
*Answer:* 3 checks (one per region; the three regions are not contiguous); 2 251 + 2 251 + 563 = 5 065 dumps.

**5.9** Explain in one paragraph why EOSAT-1's patchable RAM window (256 KiB of scratchpad plus the 12-byte AOCS window) is not the whole 256 MiB SDRAM, and give the window's share of the SDRAM.
*Answer:* the window exposes only memory the flight software has set aside for patches and live parameters; the rest holds the operating system, task stacks and EDAC-protected data whose modification by an unsynchronised write would crash the software. Share 0.098 %.

---

*Sources cited in this chapter:* [Hamming-1950], [CCSDS-133.0-B-2], [ECSS-E-ST-70-41C], [ECSS-E-HB-20-40A], [GR712RC], [Sturesson-2011], [NASA-SOA-AVIONICS], [JPL-Spirit-2004] (added in `analysis/SOURCES_ch05.md`). EOSAT-1 files: `subsystems/memory_map.yaml`, `memory/memory_map.yaml`, `mcs/pus_services.yaml`, `telemetry/hk_structures.yaml`, `simulation.yaml`, `manual/04_obdh.md`. Numbers: `analysis/NUMBERS_ch05.md`.
