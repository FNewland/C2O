# Chapter 5 — The Space Link Seen from Software

Every telecommand EOSAT-1 executes arrived as a stream of bits from a radio, and every report it sends leaves the same way. Between the application code that decides what to do and the radio that moves the bits sits a stack of protocol layers, each defined by a CCSDS recommendation and each with a job: identify the process that owns a message, protect it against corruption, multiplex several streams over one channel, recover lost frames, and give the receiver something to lock onto. Operators see this stack through its symptoms (a sequence-count gap, a frame that failed its check, a command that never arrived). The flight software engineer has to build it, octet by octet, and decide which parts belong in processor code and which in logic. This chapter goes through the stack from the software's side, works one telecommand by hand from the packet to the bits on the uplink, sizes the telemetry channel for EOSAT-1's housekeeping, and defines the boundary between the on-board software and the FPGA functions of Chapter 12. Along the way it measures the simulator's link model against the recommendations and records where they part.

## Learning outcomes

By the end of this chapter you will be able to:

1. Build and parse CCSDS space packets and the EOSAT-1 PUS-C secondary headers octet by octet.
2. Explain TM and TC transfer frames, virtual channels, the operational control field, the CLCW and COP-1 as the on-board software sees them.
3. Compute packet, frame, coding and synchronisation overheads and the channel rate a telemetry budget needs.
4. Divide link functions between software and FPGA and specify the interface between the two.

---

## 5.1 The stack, and the line between software and logic

Figure 5.1 shows the nesting for EOSAT-1 in both directions, with the octet counts that the rest of the chapter derives. On the uplink, an application-level request (here a memory load) is wrapped in a space packet, the packet in a TC transfer frame, and the frame in a communications link transmission unit (CLTU) made of BCH codeblocks between a start sequence and a tail sequence. On the downlink, housekeeping packets are packed into fixed-length TM transfer frames, each frame is Reed–Solomon encoded and preceded by an attached synchronisation marker (ASM), and the resulting channel access data unit (CADU) goes to the modulator.

![Figure 5.1](figures/out/fig_s7_05_1_nesting.png)

**Figure 5.1** — Nesting of an EOSAT-1 memory-load telecommand (top) and of housekeeping telemetry (bottom), with the octet counts of §5.4 and §5.6. A 512-octet memory load becomes a 626-octet CLTU; 1759.4 bit/s of housekeeping packets needs 2040.1 bit/s of channel once frames, the operational control field, Reed–Solomon check symbols and the ASM are added.

*[Source: CCSDS 133.0-B-2; CCSDS 132.0-B-3; CCSDS 232.0-B-4; CCSDS 231.0-B-4; CCSDS 131.0-B-5; analysis/ch05_link_overheads.py]*

The question this chapter keeps returning to is where each layer runs. Three criteria decide it on a small spacecraft, and they are the same criteria Chapter 1 used for the whole on-board function list.

- **Bit-level throughput and timing.** Work done on every bit at the channel rate, with a deadline set by the next bit, belongs in logic. Searching the uplink bit stream for the CLTU start sequence, decoding BCH codeblocks, finding the ASM in a stream that may start mid-frame, pseudo-randomising and Reed–Solomon encoding all fall here. At 128 kbit/s a processor could do them in software, but it would have to do them with interrupt latency below a bit period while also running the attitude loop.
- **Criticality and independence.** The path that brings a telecommand to the computer must work when the software does not. A spacecraft whose TC decoder lives in the application image cannot be commanded once that image crashes. EOSAT-1 therefore puts the TC decoder in the FPGA [EXTENSION E-1] and classifies it with the boot loader as category B (Chapter 2, E-4).
- **Changeability.** Anything the project expects to change after launch, or whose rules depend on mission state, belongs in software: which packets go on which virtual channel, how the store is played back, what the spacecraft does when the ground asks for a retransmission.

Applied to the CCSDS stack, the criteria put a clean line between the frame layer and the packet layer, with the frame layer split. Table 5.1 is the allocation that EOSAT-1 uses and that Chapter 12 implements.

**Table 5.1** — Allocation of space-link functions on EOSAT-1 (processor software, FPGA logic of extension E-1).

| Function | Layer | Where | Reason |
|---|---|---|---|
| Build and parse space packets, PUS headers, packet CRC | Packet | Software | Changes with the PUS tailoring; per-packet work |
| Choose virtual channel, fill frames, first-header pointer | TM frame | Software | Playback policy and priorities are mission rules |
| Frame headers, counters, FECF on TM frames | TM frame | FPGA | Per-frame, fixed rules; keeps counters continuous across software restarts |
| CLCW generation (FARM-1 state) | TC frame | Software, copied to FPGA register | FARM state depends on buffer occupancy known only to software |
| ASM, pseudo-randomiser, RS(255,223) encoder | TM coding | FPGA | Bit-rate work at up to 128 kbit/s |
| CLTU start-sequence search, BCH decode, frame extraction | TC coding | FPGA | Must work with no application running |
| FARM-1 acceptance of Type-AD frames | TC frame | Software | Needs buffer state; recovery by Unlock command |
| Hardware decoding of critical commands | TC frame | FPGA | Not used on EOSAT-1; noted in §5.4.3 |

*[Source: CCSDS 132.0-B-3; CCSDS 232.0-B-4; CCSDS 232.1-B-2; extension E-1; SOA-2026 §8.2.5 (FPGAs commonly used for bus interfaces)]*

The interface between the two halves is a register map and two buffers: a TM frame buffer the software fills and the FPGA drains at the active rung, and a TC frame buffer the FPGA fills with each frame that passed its BCH decoding, together with a status word. Chapter 12 defines the registers. This chapter defines what crosses them.

---

## 5.2 Space packets

### 5.2.1 Primary header fields and APID plans

The space packet is the unit the flight software owns. CCSDS 133.0-B-2 defines a six-octet primary header followed by a packet data field of 1 to 65 536 octets [CCSDS-133]. Read as three 16-bit big-endian words, the header carries:

- word 0: packet version number (3 bits, always 000), packet type (1 bit, 0 for telemetry, 1 for telecommand), secondary header flag (1 bit), application process identifier (APID, 11 bits);
- word 1: sequence flags (2 bits, 11 for an unsegmented packet), packet sequence count (14 bits);
- word 2: packet data length, the number of octets in the packet data field minus one.

The minus one is the most common source of off-by-one errors in packet code, because the field counts everything after the primary header, including the secondary header and the packet error control. A parser that reads a length $L$ must take $L+1$ octets after the header, so the total packet length is

$$N_{pkt} = 6 + L + 1 .$$

The APID names the on-board process that produced a report or must execute a command. Eleven bits give 2048 values, of which the all-ones value 0x7FF is reserved for idle packets, so 2047 are usable. EOSAT-1 uses two: APID 1 for the application software and APID 2 for the boot loader (`mission.yaml` `spacecraft_apid: 1`, `bootloader_apid: 2`). The OBCP engine in the simulator also gives the telecommands it generates for itself APID 0x1AC, which never appears on the uplink but does appear in the request identifiers of the verification reports those commands produce (Chapter 8).

An APID plan is a design decision with consequences for software. Each APID has its own sequence count, so a plan with one APID per subsystem lets the ground detect losses per source and lets a store hold one subsystem's packets without disturbing another's count. The cost is that every APID is a separate counter, a separate routing entry in the ground database, and a separate thing to keep consistent between the boot loader and the application. The simulator's housekeeping builder already supports a per-subsystem APID plan through an `apid` argument to `build_hk_packet`, with an independent counter per APID; EOSAT-1's configuration does not use it.

*[Source: CCSDS 133.0-B-2 §4.1; sim/configs/eosat1/mission.yaml; smo_common/telemetry/tm_builder.py]*

The 14-bit sequence count wraps after 16 383. With all SIDs enabled the application sends 2.3000 housekeeping packets per second, so the count wraps after 1.98 h. A gap in the count tells the ground that packets were lost or never generated. A reset to a low value means the source restarted, which is why the boot loader and the application must not share an APID: a reboot would otherwise look like a gap.

### 5.2.2 PUS-C secondary headers and EOSAT-1 tailoring

Every EOSAT-1 packet carries a secondary header in the ECSS packet utilisation standard (PUS-C) form, tailored. ECSS-E-ST-70-41C defines a telemetry secondary header with the TM packet PUS version number (4 bits), the spacecraft time reference status (4 bits), the service type and message subtype (one octet each), a message type counter and a destination identifier (16 bits each) and the absolute time; and a telecommand secondary header with the TC packet PUS version number (4 bits), four acknowledgement flags, the service type and subtype, and a 16-bit source identifier [ECSS-PUS]. EOSAT-1 keeps three octets of each and drops the counters and identifiers. Its telemetry header adds a six-octet time field, giving the nine-octet layout of Table 5.2.

**Table 5.2** — EOSAT-1 secondary headers as the simulator builds them.

| Octet | TM (9 octets) | TC (3 octets) |
|---|---|---|
| 0 | 0x10 from `TMBuilder`; 0x12 from `ecss_packet.SecondaryHeader` | 0x20 |
| 1 | service type | service type |
| 2 | message subtype | message subtype |
| 3–6 | CUC coarse time, seconds since the epoch (u32) | — |
| 7–8 | CUC fine time, 1/65 536 s (u16) | — |

*[Source: ECSS-E-ST-70-41C clauses 7.4.3, 7.4.4; smo_common/protocol/ecss_packet.py; smo_common/telemetry/tm_builder.py; sim/configs/eosat1/manual/12_time_and_clocks.md §3]*

Octet 0 shows why a tailoring has to be written down field by field. Read against the PUS-C layout, the telecommand octet 0x20 is version 2 with all acknowledgement flags clear, which is what a PUS-C mission sends. The telemetry octet 0x10 that the housekeeping builder emits reads as version 1 with time reference status 0, and the 0x12 that the library's own `SecondaryHeader` class emits reads as version 1 with status 2. The library's decoder takes the version from the low nibble for both packet types, so it reports the telecommand's version as 0. Nothing in the simulator breaks, because every tool uses the same library and ignores the field, and the XTCE database declares octet 0 as an opaque eight-bit "PUSMisc" parameter. A flight decoder written from the standard, or a ground system bought off the shelf, would read the wrong version. This is design-review finding S7-DR-11 (Chapter 6 treats it with the other PUS tailoring points); the fix is one line of tailoring per packet type and one constant per builder.

The dropped TC acknowledgement flags also matter to software: EOSAT-1 sends acceptance, start and completion reports for every telecommand whatever the ground asks for (Chapter 6). That costs downlink but removes a branch from the verification code.

### 5.2.3 Packet error control

The last two octets of every EOSAT-1 packet are a CRC-16 computed over the whole packet before them, with generator polynomial $x^{16}+x^{12}+x^{5}+1$ (0x1021), register preset to all ones, no reflection and no final inversion. The same CRC protects TM and TC transfer frames as the frame error control field (FECF) [CCSDS-132; CCSDS-232]. It detects every single-, double- and odd-weight error in a packet and every burst up to 16 bits long; its residual undetected-error probability for random errors is about $2^{-16}$, which is why the frame layer adds Reed–Solomon on the downlink and BCH on the uplink rather than relying on the CRC alone.

The CRC is the last check that the on-board software can make on a telecommand's integrity before acting on it. It must be checked at acceptance, and a failure must produce an acceptance-failure report (§6.2). A bitwise software CRC costs a shift, a test and a conditional exclusive-or for every bit, tens of instructions per octet; a 256-entry table brings it to a few instructions per octet. For a 153-octet housekeeping packet every 4 s neither figure matters; for a 1115-octet frame at 128 kbit/s the frame FECF is better left to the FPGA, as Table 5.1 does.

---

## 5.3 TM transfer frames

### 5.3.1 Frame structure, virtual channels 0, 1 and 7

A TM transfer frame has a fixed length for a mission phase, set by management [CCSDS-132 §4.1.1.2]. EOSAT-1 uses 1115 octets (`rfsim.yaml` `tm_frame_length`). The six-octet primary header carries the transfer frame version, the 10-bit spacecraft identifier (SCID 1 for EOSAT-1), the 3-bit virtual channel identifier, the OCF flag, an 8-bit master channel frame count, an 8-bit virtual channel frame count and a 16-bit data field status word that ends in the 11-bit first header pointer (FHP). The frame ends with the operational control field (four octets, if the OCF flag is set) and the FECF (two octets, if the mission uses it).

The length 1115 is not arbitrary: it equals $5 \times 223$, so one frame fills exactly five interleaved Reed–Solomon (255,223) codewords (§5.5.2). The data field is

$$N_{df} = N_{frame} - 6 - N_{OCF} - N_{FECF} ,$$

which is 1107 octets without an OCF and 1103 with one.

Virtual channels let one physical channel carry several independent packet streams, each with its own frame counter. EOSAT-1 uses VC 0 for real-time telemetry, VC 1 for the playback of stored packets and VC 7 for idle frames (`rfsim.yaml`). The simulator's multiplexer gives VC 0 priority over VC 1 and sends an idle VC 7 frame when neither has a complete frame ready. That priority is a software decision: it guarantees the freshest housekeeping on a busy pass and makes playback take whatever is left.

Packets do not respect frame boundaries. A packet can start in one frame and finish in the next, and the FHP tells the receiver where the first packet header in this frame starts, so that a receiver which lost the previous frame can resynchronise at once. CCSDS 132.0-B-3 reserves two FHP values: all ones (0x7FF) when no packet header starts in the frame, and 0x7FE when the data field holds only idle data [CCSDS-132 §4.1.2.7.6]. The simulator's frame builder has the two constants exchanged (`FIRST_HEADER_POINTER_IDLE = 0x7FE` is used for "no packet starts here", `FIRST_HEADER_POINTER_NO_PACKET = 0x7FF` for an idle frame), and it fills the unused tail of a flushed frame with octets 0xFE where the recommendation expects idle data in the form of an idle packet. Because the simulator's parser uses the same constants, the simulated link works; a CCSDS-conformant ground receiver would discard every continuation frame as idle and try to parse continuation octets as packet headers. The master channel frame count has a related problem. It must count every frame on the master channel [CCSDS-132 §4.1.2.5], but each virtual channel's builder in `virtual_channel.py` keeps its own copy, so the count repeats values whenever the channel switches between VC 0, 1 and 7. These are finding S7-DR-07 and S7-DR-08 (§5.7).

*[Source: CCSDS 132.0-B-3 §4.1.1–4.1.2; sim/configs/eosat1/rfsim.yaml; smo_rfsim/ccsds/tm_frame.py; smo_rfsim/ccsds/virtual_channel.py]*

### 5.3.2 Operational control field and CLCW

The operational control field is where the spacecraft tells the ground how its telecommand receiver is doing. In a mission that uses COP-1 (§5.4) it carries the communications link control word (CLCW), a 32-bit report defined by CCSDS 232.0-B-4. Its fields, from the most significant bit, are: control word type (1 bit, 0), CLCW version (2 bits), status field (3), COP in effect (2), virtual channel identifier (6), two spare bits, the no-RF-available and no-bit-lock flags, the lockout, wait and retransmit flags, a two-bit FARM-B counter, one spare bit, and the 8-bit report value, which is the frame sequence number the FARM expects next, $V(R)$ [CCSDS-232; CCSDS-232.1].

The software writes the CLCW. Its content depends on the FARM state, which depends on how many frames are waiting in the TC buffer, which only the software knows. The FPGA inserts the latest value into every outgoing frame. A reasonable split is that software updates a CLCW register whenever the FARM state changes, and the frame generator copies the register into each frame; the ground then receives a fresh CLCW once per frame period (§5.6.4 gives the frame period on each rung).

EOSAT-1 as configured carries no OCF (NUMBERS assumption: data field 1107), and the simulator neither generates a CLCW nor runs COP-1. That is consistent with the simulator's uplink, which has no TC frame layer at all (§5.4), but it means the spacecraft cannot run the sequence-controlled service. This volume proposes carrying the CLCW in every TM frame [EXTENSION E-11], which costs four octets per frame and is costed in §5.6.

### 5.3.3 AOS frames for payload data

CCSDS 732.0-B-5 defines the AOS space data link protocol, used where a spacecraft must move large volumes of payload data at high rate [CCSDS-732]. Its frames carry an insert zone for isochronous data, a frame count long enough not to wrap during a long dump, and a multiplexing protocol data unit that does the job of the TM FHP. EOSAT-1 does not need AOS: its image products leave over S13 at the HIGH rung of 128 kbit/s inside ordinary TM frames (Chapter 10), and a 4 MiB image takes about 262 s at that rate (`ttc.yaml` comment). A payload with an X-band downlink at tens of Mbit/s would use AOS on its own physical channel, generated by the payload's own FPGA and touching the platform software only for configuration and status.

---

## 5.4 TC transfer frames and COP-1

### 5.4.1 TC frame structure

A TC transfer frame has a five-octet primary header, a data field and an optional two-octet FECF; its total length may not exceed 1024 octets [CCSDS-232 §4.1]. The header fields, from the most significant bit, are: transfer frame version (2 bits), bypass flag (1), control command flag (1), two reserved bits, the 10-bit SCID, the 6-bit virtual channel identifier, the 10-bit frame length (total frame octets minus one) and the 8-bit frame sequence number $N(S)$.

The bypass and control command flags define three frame types. A Type-AD frame (bypass 0, control 0) carries data under the sequence-controlled service: the FARM accepts it only in sequence. A Type-BD frame (bypass 1, control 0) carries data under the expedited service and is accepted whatever its sequence number. A Type-BC frame (bypass 1, control 1) carries a control command for the FARM itself, Unlock or Set V(R). The data field may begin with a segment header when the mission uses the segmentation sublayer to multiplex access points or split long packets; EOSAT-1 carries exactly one packet per frame and uses no segment header [EXTENSION E-10].

### 5.4.2 FARM-1 on board, FOP-1 on the ground

COP-1 is the retransmission protocol that makes the telecommand link reliable. Its ground half, the frame operation procedure FOP-1, numbers Type-AD frames, keeps a copy of each until it is acknowledged, and retransmits on request or on timeout. Its on-board half, the frame acceptance and reporting mechanism FARM-1, decides which frames to accept and reports its state in the CLCW [CCSDS-232.1]. Figure 5.2 shows FARM-1 as three states with the rules for a Type-AD frame.

![Figure 5.2](figures/out/fig_s7_05_2_farm.png)

**Figure 5.2** — FARM-1 states and the acceptance rule for Type-AD frames. $V(R)$ is the expected sequence number, PW and NW the positive and negative window widths. Type-BD frames bypass the FARM in every state. Redrawn and simplified from the state tables of CCSDS 232.1-B-2.

*[Source: CCSDS 232.1-B-2 §6 (FARM-1 state table); CCSDS 232.0-B-4 §4.2 (CLCW)]*

The FARM's window is set by one managed parameter, the FARM sliding window width $W$, with positive and negative halves $PW = NW = W/2$. A frame whose number lies within the positive window but ahead of $V(R)$ means a frame was lost: the FARM discards it and sets the retransmit flag, and the FOP goes back and resends from $V(R)$. A frame within the negative window is a duplicate of one already accepted and is discarded without a report. A frame outside both windows means the two ends have lost track of each other, and the FARM locks out until the ground sends Unlock. The FARM enters the wait state when it has no buffer for another frame and leaves it when software frees a buffer; while waiting, it discards Type-AD frames and sets the wait flag so that the FOP stops sending.

Implemented in software, FARM-1 is a table-driven state machine of about one hundred lines. Its correctness argument is short enough to check by exhaustive test over all $(N(S), V(R))$ pairs, 65 536 of them, for each state, which is a good candidate for the property-based tests of Chapter 15.

**The FOP window and the CLCW cadence.** The FOP may have at most $K$ unacknowledged frames outstanding (the FOP sliding window width). To keep the uplink busy, $K$ must cover the time between sending a frame and learning from a CLCW that it was accepted. That loop is the CLTU transmission time, the round-trip light time, the wait for the next TM frame that carries a fresh CLCW (up to one frame period) and the reception of that frame (one more frame period):

$$t_{loop} = t_{CLTU} + t_{RT} + 2\,\frac{8 N_{CADU}}{R_{TM}}, \qquad K_{min} = \left\lceil \frac{t_{loop}}{t_{CLTU}} \right\rceil .$$

For a 626-octet memory-load CLTU at 4 kbit/s, $t_{CLTU} = 1.252$ s; the round trip at 5° elevation, where the slant range is 2111.7 km, is 14.09 ms. Table 5.3 gives the result for each rung.

**Table 5.3** — FOP window needed to keep the 4 kbit/s uplink busy with memory-load frames, by TM rung.

| TM rung | CLCW period (s) | Loop time (s) | $K_{min}$ |
|---|---|---|---|
| SAFE, 1 kbit/s | 10.232 | 21.73 | 18 |
| LOW, 16 kbit/s | 0.639 | 2.545 | 3 |
| HIGH, 128 kbit/s | 0.080 | 1.426 | 2 |

*[Source: analysis/ch05_link_overheads.py (`fop`); CCSDS 232.1-B-2 (FOP sliding window); subsystems/ttc.yaml `tc_uplink_rate_bps`]*

The SAFE row sets the requirement. A software upload attempted while the spacecraft is in the boot loader, with the downlink at 1 kbit/s, needs a window of at least 18 frames or the uplink idles while the FOP waits for acknowledgement. The FARM's positive window must be at least as large as the FOP's $K$, and the 8-bit sequence number limits $W$ to 254. This volume proposes $K = 20$ and $W = 40$ for EOSAT-1 [EXTENSION E-10].

### 5.4.3 What the simulator does instead

The simulator does not build TC transfer frames. The RF bridge passes the bare space packet to `encode_cltu()` (`bridge.py`, `pipeline/coordinator.py`), so the CLTU carries a packet with no frame header, no frame sequence number and no FECF, and the on-board side has no FARM. O1 noted that the simulator models the CLTU coding but not COP-1, and teaches operators accordingly. For the flight software, the gap has three consequences: the SCID and virtual channel of a command are never checked, so a command for another spacecraft on the same frequency would be acted on; the expedited/sequence-controlled distinction does not exist; and nothing on board can tell the ground that a command was lost on the link before reaching the packet layer. This is S7-DR-06. The simulator remains a valid reference for everything above the frame layer.

A last frame-layer function deserves mention because some missions use it and EOSAT-1 does not. A hardware command decoder in the FPGA can recognise a small set of critical commands (reset the computer, select the other unit) directly from TC frames on a dedicated virtual channel and execute them by discrete line, with no software involved. It is the last-resort recovery path when software cannot run at all. EOSAT-1 relies instead on the independent FPGA watchdog and the boot loader's restricted command set (Chapter 4, E-5); Chapter 9 revisits the choice.

---

## 5.5 Synchronisation and coding as interfaces

### 5.5.1 CLTU and BCH

CCSDS 231.0-B-4 defines the CLTU for BCH-coded uplinks [CCSDS-231]. It starts with the 16-bit start sequence 0xEB90, continues with one or more 64-bit codeblocks, and ends with the 64-bit tail sequence 0xC5C5C5C5C5C5C579. Each codeblock holds seven information octets and one parity octet. The parity comes from the modified BCH (63,56) code with generator polynomial

$$g(x) = x^{7} + x^{6} + x^{2} + 1 ,$$

computed by a shift register over the 56 information bits. The seven parity bits are complemented before they are written into the codeword, and the eighth bit of the last octet, the filler bit, is always zero. If the frame is not a multiple of seven octets, fill octets of alternating zeros and ones starting with zero (0x55) complete the last codeblock; the decoder does not remove them, and the frame length field tells the receiver where the frame ends [CCSDS-231 §3.2–3.4].

The code corrects any single bit error in a codeblock and detects any double error. The receiver searches for the start sequence, then decodes codeblocks until one fails, which it takes as the end of the CLTU (the tail sequence is constructed to fail decoding). On EOSAT-1 that work belongs in the FPGA (Table 5.1); the software receives whole frames.

### 5.5.2 ASM, randomiser, RS(255,223)

On the downlink, each TM frame is protected by the Reed–Solomon (255,223) code of CCSDS 131.0-B-5, which adds 32 check octets to every 223 information octets and corrects up to 16 octet errors per codeword [CCSDS-131]. Codewords are interleaved symbol by symbol to depth $I$, so that a burst of errors spreads over several codewords; with $I = 5$ a burst of up to $5 \times 16 = 80$ consecutive octets is correctable. EOSAT-1's frame of $5 \times 223 = 1115$ octets is exactly one interleaved block, so no virtual fill is needed, and the coded block is $5 \times 255 = 1275$ octets.

Clause numbers in this volume refer to Issue 5 of the standard (September 2023), the issue read for the logic designs of Chapter 12. S8, *Spacecraft Communications*, cites Issue 6 (CCSDS 131.0-B-6, April 2026) and records that it makes the pseudo-randomiser mandatory. The code parameters used here (RS(255,223), interleaving depth 5, the ASM) are those of both volumes; the clause numbers and the randomiser rule have not been re-read in Issue 6 for this edition [TO BE CONFIRMED against CCSDS 131.0-B-6].

A pseudo-randomiser, applied to the frame before encoding, guarantees enough bit transitions for the ground demodulator to hold symbol lock whatever the data; the simulator does not model it. The four-octet ASM, 0x1ACFFC1D, is prepended to every coded block so that the ground can find frame boundaries in the bit stream. The unit transmitted per frame, the CADU, is therefore

$$N_{CADU} = 4 + I \times 255 = 4 + 5 \times 255 = 1279 \ \mathrm{octets}.$$

The lower rungs of EOSAT-1's ladder also apply a rate-1/2 convolutional code below the Reed–Solomon (`ttc.yaml` coding CONV_RS for SAFE and LOW). That doubles the symbol rate on the radio but does not change the data rate the frame layer sees, so it does not enter the budgets of §5.6.

### 5.5.3 Worked example WE5.1: a TC[17,1] by hand

The connection test TC[17,1] is the simplest telecommand EOSAT-1 accepts and the first one sent on most passes. Encoding it by hand exercises every layer of the uplink.

**Inputs.** APID 1 (`mission.yaml`); SCID 1 (`rfsim.yaml`); service 17, subtype 1, no application data (`tc_catalog.yaml` CONNECTION_TEST); packet sequence count 1 and frame sequence number 0 for the first command of a pass [assumed]; virtual channel 0, Type-AD, no segment header [EXTENSION E-10]; uplink 4000 bit/s (`ttc.yaml`).

**Method.** Build each layer from its definition, compute each CRC, pad to whole codeblocks, compute each BCH parity octet.

*Packet.* Word 0 = 000 1 1 00000000001 = 0x1801 (version 0, type TC, secondary header present, APID 1). Word 1 = 11 00000000000001 = 0xC001 (unsegmented, count 1). The data field is the three-octet secondary header 0x20 0x11 0x01 plus two CRC octets, five octets, so the length field is 4 = 0x0004. The CRC-16 over the nine octets 18 01 C0 01 00 04 20 11 01 is 0x7A41. The packet is

`18 01 C0 01 00 04 20 11 01 7A 41` (11 octets).

*Frame.* The frame is $5 + 11 + 2 = 18$ octets, so the length field is 17 = 0x011. Header word 0 = 00 0 0 00 0000000001 = 0x0001; word 1 = 000000 0000010001 = 0x0011; $N(S)$ = 0x00. The FECF over the 16 octets before it is 0x432E. The Type-AD frame is

`00 01 00 11 00 | 18 01 C0 01 00 04 20 11 01 7A 41 | 43 2E` (18 octets).

The Type-BD version differs in the bypass bit (first octet 0x20) and therefore in the FECF, 0x053A.

*CLTU.* Eighteen octets need three codeblocks of seven, so three fill octets 0x55 complete the last one. The complemented BCH parity octets of the three blocks are 0xC2, 0xEC and 0x58. With the start and tail sequences the CLTU is

`EB 90 | 00 01 00 11 00 18 01 C2 | C0 01 00 04 20 11 01 EC | 7A 41 43 2E 55 55 55 58 | C5 C5 C5 C5 C5 C5 C5 79`

**Result.** 34 octets, sent in 68.0 ms at 4000 bit/s. Only 11 of the 34 octets are the packet, an efficiency of 0.324; short commands are dominated by the fixed 10 octets of start and tail sequence and the frame header.

**Checks.** (a) The packet octets are identical to those produced by the simulator's own `build_tc_packet(1, 17, 1, b"", seq_count=1)`. (b) Each codeblock, with its parity bits complemented back, is divisible by $g(x)$ with zero remainder, a check by polynomial division independent of the shift-register encoder. (c) The simulator's `encode_cltu()` applied to the same frame gives the same length, start and tail sequences and information octets, but its three parity octets are 0x3D, 0x12 and 0xA6. In each case bits 7 to 1 are the bitwise complement of the CCSDS parity, and the last bit differs because the simulator sets the filler bit to the complement of the last parity bit instead of zero. The simulator's encoder and decoder agree with each other, so the simulated link works, but neither would interoperate with a conformant ground encoder or flight decoder. Chapter 13 reaches the same conclusion from the HDL side (its WE13.1), and the volume records it once as S7-DR-05.

*[Source: analysis/ch05_link_overheads.py (WE5.1); CCSDS 133.0-B-2; CCSDS 232.0-B-4 §4.1; CCSDS 231.0-B-4 §3, §5; smo_common/protocol/ecss_packet.py `build_tc_packet`; smo_rfsim/ccsds/bch.py, tc_cltu.py]*

---

## 5.6 Budgets: from parameters to channel bits

### 5.6.1 The overhead chain

A telemetry budget starts with parameters and ends with channel bits. Each layer multiplies the rate by a factor greater than one, and the factors multiply. For EOSAT-1 the chain is:

1. *Packet.* Each housekeeping packet adds 19 octets to its parameters: 6 of primary header, 9 of secondary header, 2 of SID and 2 of CRC.
2. *Frame.* Packets fill the data field of $N_{df}$ octets out of a 1115-octet frame: factor $1115/N_{df}$.
3. *Reed–Solomon.* Factor $255/223$.
4. *ASM.* Factor $1279/1275$.

The channel rate needed for a packet rate $R_{pkt}$ is

$$R_{ch} = R_{pkt}\,\frac{N_{frame}}{N_{df}}\,\frac{255}{223}\,\frac{N_{CADU}}{I \times 255} .$$

The ratio $R_{ch}/R_{rung}$ is the channel duty. Above 100 % the real-time queue grows without limit and the oldest packets are eventually dropped (O1 Chapter 3). The rung rate is taken here as the data rate at the input of the convolutional encoder, the rate at which CADUs are clocked out. That is the interpretation of NUMBERS H1 and of the duty figures in the `ttc.yaml` comments.

### 5.6.2 Worked example WE5.2: the HK channel budget

**Inputs.** The 11 housekeeping structures of `telemetry/hk_structures.yaml` (parameter pack formats and intervals); the 1115-octet frame with FECF (`rfsim.yaml`); RS(255,223) at depth 5; the rung rates 1, 16 and 128 kbit/s (`ttc.yaml` `tm_rate_tiers`).

**Method.** Sum the packet bits per second over all SIDs (Chapter 1, WE1.3, H1a), then apply the factors of §5.6.1 for three cases: the baseline of NUMBERS H1c, which omits the ASM and has no OCF; with the ASM; and with the ASM and a CLCW in every frame.

**Result.** The parameters alone come to 1409.8 bit/s and the packets to 1759.4 bit/s, so packet headers are 19.9 % of the housekeeping stream. Table 5.4 gives the channel rate and duty.

**Table 5.4** — Real-time housekeeping (all 11 SIDs, 1759.4 bit/s of packets) on the EOSAT-1 channel.

| Case | Overhead factor | Channel rate (bit/s) | SAFE duty | LOW duty | HIGH duty |
|---|---|---|---|---|---|
| H1c baseline: frame + RS | 1.1518 | 2026.4 | 202.64 % | 12.67 % | 1.58 % |
| + ASM | 1.1554 | 2032.8 | 203.28 % | 12.70 % | 1.59 % |
| + ASM + OCF (CLCW) | 1.1596 | 2040.1 | 204.01 % | 12.75 % | 1.59 % |

*[Source: analysis/ch05_link_overheads.py (WE5.2); NUMBERS.md H1a, H1c–H1e]*

**Checks.** (a) The overhead factor of the baseline case equals $(1115/1107)(255/223) = 1.1518$, the identity recorded with H1c. (b) A second method counts frames: with the OCF the data field is 1103 octets, so 1759.4 bit/s fills 0.1994 frames per second, and $0.1994 \times 1279 \times 8 = 2040.1$ bit/s, equal to the third row. (c) The HIGH duty is the LOW duty divided by 8, the rung ratio. On average each frame carries 11.54 housekeeping packets.

The LOW rung carries all real-time housekeeping at under 13 % duty, which leaves 87 % of a LOW pass for playback and events. The SAFE rung cannot carry all housekeeping by a factor of two, whichever case is used. The ASM, omitted in H1c, adds 0.31 % to the channel rate; the CLCW adds a further 0.36 %. Neither changes a design decision, but a budget that will be compared against measured link occupancy should include both. Figure 5.3 shows the channel duty of each case on the three rungs.

![Figure 5.3](figures/out/fig_s7_05_3_duty.png)

**Figure 5.3** — Channel duty of real-time housekeeping on each rung, with ASM and CLCW, for all 11 SIDs and for the application boot set (SIDs 1 and 11). Log scale; the dashed line is 100 % of the rung.

*[Source: analysis/ch05_link_overheads.py; figures/scripts/fig_s7_05_3_duty.py]*

### 5.6.3 Worked example WE5.3: the boot set on the SAFE rung

When the application boots, it enables only SIDs 1 (EPS, 105 octets every second) and 11 (beacon, 29 octets every 30 s) (`simulation.yaml` `default_enabled_sids`). Until the operator raises the rung, the downlink may still be at SAFE.

**Inputs.** Boot set packet rate 847.7 bit/s (NUMBERS H1b); SAFE rung 1000 bit/s; the overhead factors of Table 5.4.

**Method.** Apply the factors to the boot-set rate and compare with the rung. Then compute the packet capacity of the rung, $R_{rung}$ divided by the overhead factor, and the spare capacity.

**Result.** The boot set occupies 97.6 % of the SAFE rung on the baseline overheads, 97.9 % with the ASM and 98.3 % with the CLCW as well. The packet capacity of the SAFE rung with ASM and CLCW is 862.4 bit/s, so the spare capacity is 14.7 bit/s (17.8 bit/s without the CLCW). A frame takes 10.232 s to send at SAFE, 0.6395 s at LOW and 0.0799 s at HIGH.

**Checks.** The duty with the ASM and the CLCW equals 847.7/862.4 = 98.3 %. As a limiting case, a boot set equal to the capacity would give 100 %.

The boot set fits SAFE with under 2 % margin. A flight project would want more, because events, verification reports and the occasional one-shot report share the same channel; at SAFE a single 118-octet COMMAND_REJECTED event (Chapter 6) occupies 1.09 s of channel once framed and coded. The NUMBERS H1b note that "any further SID does not" fit SAFE is not quite right: SID 3 (TCS, 50 octets every 60 s, 6.7 bit/s) fits inside the 14.7 bit/s spare, and no other SID does. The simulator also paces real-time telemetry by counting packet octets against the rung rate (`engine._tick_rt_emission`), without the frame, Reed–Solomon and ASM overhead. In the simulator the boot set therefore occupies 84.8 % of SAFE, and an all-SID configuration on LOW appears to have 15.5 % more room than the radio would give. This is S7-DR-09: either the pacer should divide the rung rate by the overhead factor, or the rung rates in `ttc.yaml` should be documented as packet rates and the radio's coded rates derived from them.

The boot loader's own beacon, SID 11 alone, needs 7.7 bit/s of packets, under 1 % of SAFE. The boot loader has its own APID and its own minimal housekeeping (Chapter 4) to leave the SAFE channel almost empty, so that verification reports and the first application packets after a boot are not queued behind a backlog.

*[Source: analysis/ch05_link_overheads.py (WE5.3); simulation.yaml; smo_simulator/engine.py `_tick_rt_emission`]*

### 5.6.4 Uplink budgets

The uplink budget runs the same chain in the other direction. A memory-load packet of 512 data octets (`memory_map.yaml` `max_load_bytes`) is 528 octets; its frame is 535 octets; its CLTU is $2 + 77 \times 8 + 8 = 626$ octets. Payload efficiency is 512/626 = 0.818. Chapter 11 uses these figures (NUMBERS H4) to size a software upload.

How large could a memory load be? The largest TC frame is 1024 octets, so the largest packet it can carry is $1024 - 5 - 2 = 1017$ octets and the largest memory-load data field is $1017 - 6 - 3 - 2 - 1 - 4 = 1001$ octets. Its CLTU is 1186 octets and takes 2.372 s at 4 kbit/s, with an efficiency of 0.844. EOSAT-1's 512-octet limit sacrifices 2.6 percentage points of efficiency for two things: a power-of-two block that aligns with flash pages, and a CLTU short enough that a single uncorrectable codeblock costs 1.25 s of retransmission instead of 2.4 s. With a bit error rate of $10^{-5}$ after demodulation, a 626-octet CLTU has a probability $1 - (1-10^{-5})^{5008} = 0.049$ of containing at least one bit error; most of these are single errors in a codeblock, which BCH corrects, so the retransmission rate is far lower, and Chapter 11 takes the figure up with the pass statistics. Table 5.5 collects the fixed link figures that later chapters use.

**Table 5.5** — Fixed EOSAT-1 link figures used in later chapters.

| Quantity | Value | Source |
|---|---|---|
| TM frame / data field (no OCF / OCF) | 1115 / 1107 / 1103 octets | `rfsim.yaml`; §5.3.1 |
| RS interleave depth; CADU | 5; 1279 octets | §5.5.2 |
| Frame period SAFE / LOW / HIGH | 10.232 / 0.6395 / 0.0799 s | WE5.3 |
| TC[17,1] CLTU | 34 octets, 68.0 ms | WE5.1 |
| MEM_LOAD (512) CLTU | 626 octets, 1.252 s | §5.6.4 |
| Largest MEM_LOAD in one frame | 1001 octets | §5.6.4 |
| One-way light time, nadir / 5° | 1.71 / 7.04 ms | analysis/ch07_clock_budget.py |

*[Source: analysis/ch05_link_overheads.py; analysis/ch07_clock_budget.py]*

---

## 5.7 Design-review findings from this chapter

The analysis above compared the simulator's link layers, which stand in for EOSAT-1's flight software and FPGA, with the CCSDS recommendations. Table 5.6 lists what it found. None affects the training use of the simulator, where both ends of each link use the same code. All of them would matter the day the flight software or the ground system was replaced by a conformant implementation, which is the day a real mission integrates with a real ground station.

**Table 5.6** — Design-review findings, Chapter 5.

| ID | Finding | Evidence | Options |
|---|---|---|---|
| S7-DR-05 | BCH codeblock parity not complemented; filler bit set to the complement of the last parity bit instead of 0 | WE5.1 check (c); Chapter 13 WE13.1 | (a) Correct `bch.py` and regenerate test vectors; (b) keep the simulator as is and declare the deviation in the ICD with the ground station |
| S7-DR-06 | No TC transfer frame layer: CLTU wraps the bare packet; no FARM-1, no CLCW, no SCID or VC check | `bridge.py` l.228, `coordinator.py` l.268 | (a) Add a frame layer and FARM-1 to the simulator; (b) keep packet-level uplink for training and implement the frame layer only in the FPGA reference design of Chapter 12 |
| S7-DR-07 | FHP special values 0x7FE and 0x7FF exchanged; frame tails filled with 0xFE instead of an idle packet | `tm_frame.py` constants; CCSDS 132.0-B-3 §4.1.2.7.6 | Swap the constants and emit idle packets (APID 0x7FF) as fill; regenerate any stored frame captures |
| S7-DR-08 | Master channel frame count kept per virtual channel | `virtual_channel.py`: one `TMFrameBuilder`, with its own counter, per VC | Move the MC counter to the multiplexer |
| S7-DR-09 | Rung pacing counts packet octets only (factor 1.1554 omitted); H1c omits the ASM; H1b note on SAFE is too strict (SID 3 fits) | WE5.2, WE5.3 | (a) Pace on channel bits; (b) redefine the rung rates as packet rates and document the coded rates |

---

## Summary

A space packet is the unit the flight software owns: six octets of primary header with an APID and a 14-bit sequence count, a tailored PUS secondary header, a data field and a CRC. Telemetry packets travel in fixed 1115-octet TM frames on virtual channels 0, 1 and 7, with a first header pointer that lets the receiver resynchronise after a lost frame; each frame becomes a 1279-octet CADU after Reed–Solomon coding at depth 5 and the ASM. Telecommands travel in TC frames of up to 1024 octets inside BCH-coded CLTUs; COP-1 makes the uplink reliable, with FARM-1 on board deciding acceptance and reporting through the CLCW. On EOSAT-1 the bit-rate and command-path functions go to the FPGA and everything that depends on mission rules or buffer state stays in software. All of EOSAT-1's housekeeping needs 2040.1 bit/s of channel with ASM and CLCW, 12.75 % of the LOW rung and twice the SAFE rung; the boot set needs 98.3 % of SAFE. The simulator's link layers work as a closed system but depart from the recommendations at the BCH parity, the frame layer of the uplink, the first header pointer, the master channel counter and the rate pacing, five findings for the design review.

---

## Problems

**5.1** Decode this EOSAT-1 telemetry packet, field by field, and give the engineering values of the first two parameters (scale 100, unsigned):
`08 02 C0 01 00 16 10 03 19 32 9F 79 00 80 00 00 0B 0B 90 18 C4 00 00 02 00 00 01 3D 15`.

**5.2** A pass at LOW shows APID 1 sequence counts 1201, 1202, 1209, 1210 in consecutive real-time packets, with no frame failing its FECF and continuous VC 0 frame counts. How many packets are missing, and which layer lost them?

**5.3** EOSAT-1 adds the CLCW to every TM frame. Recompute the channel rate and the LOW-rung duty for all housekeeping, starting from the H1c baseline with ASM.

**5.4** What is the largest MEM_LOAD data field that fits one TC frame, and how many CLTU octets does it produce?

**5.5** An APID plan gives each of EPS, AOCS, TCS, OBDH, TT&C, payload and propulsion its own housekeeping APID, keeps APID 1 for verification, events and services and APID 2 for the boot loader. How many APIDs does the plan use, how many remain, and after how long does the EPS APID's sequence count wrap at SID 1's rate?

**5.6** Explain, with a number, why the boot loader must use its own APID and its own housekeeping set. (Use the SAFE capacity of WE5.3.)

**5.7** Show that a Type-BD frame carrying the TC[17,1] of WE5.1 has the same CLTU length as the Type-AD frame, and give its first header octet.

**5.8** The FOP sliding window on the ground is set to $K = 8$. At which TM rungs does a memory-load upload keep the 4 kbit/s uplink busy?

**5.9** For an uplink with bit error rate $10^{-6}$, estimate the probability that a 626-octet CLTU contains at least one bit error, and the probability that it contains two or more errors in the same codeblock (which BCH cannot correct). Assume independent errors.

---

## Answers

**5.1** APID 2 (boot loader), TM, unsegmented, sequence count 1, data length 22 (29 octets in total); TM[3,25]; CUC 0x329F7900.8000 = 849 312 000.5 s after the epoch; SID 11; 0x0B90 = 2960 → 29.60 V battery voltage; 0x18C4 = 6340 → 63.40 % state of charge; then OBC mode 0, reboot count 2, software image 0 (boot loader), 0x030C 0, 0x0516 1; CRC 0x3D15.

**5.2** Six packets (counts 1203 to 1208). The link delivered every frame intact, so they were lost or never generated on board: for example dropped from a full real-time queue.

**5.3** 2040.1 bit/s, 12.75 % of LOW (from 2032.8 bit/s and 12.70 %).

**5.4** 1001 octets; 1186-octet CLTU (2.372 s at 4 kbit/s).

**5.5** Nine APIDs; 2038 remain of the 2047 usable values. SID 1 sends one packet per second, so its count wraps after 16 384 s = 4.55 h.

**5.6** On the SAFE rung the packet capacity is 862.4 bit/s; the beacon needs 7.7 bit/s, under 1 %. Sharing the application APID would also make every reboot look like a sequence gap.

**5.7** The frame length is unchanged (18 octets), so the CLTU is again 34 octets; first header octet 0x20 (bypass flag set).

**5.8** $K = 8$ covers LOW ($K_{min} = 3$) and HIGH ($K_{min} = 2$) but not SAFE ($K_{min} = 18$).

**5.9** $1 - (1-10^{-6})^{5008} = 5.0 \times 10^{-3}$. For one 64-bit codeblock, $P(\geq 2) \approx \binom{64}{2} 10^{-12} = 2.0 \times 10^{-9}$; over the 77 codeblocks of the CLTU, $1.6 \times 10^{-7}$.

---

## References

- [CCSDS-133] CCSDS, *Space Packet Protocol*, CCSDS 133.0-B-2, Blue Book, June 2020.
- [CCSDS-132] CCSDS, *TM Space Data Link Protocol*, CCSDS 132.0-B-3, Blue Book, October 2021.
- [CCSDS-232] CCSDS, *TC Space Data Link Protocol*, CCSDS 232.0-B-4, Blue Book, October 2021, with Technical Corrigendum 1, October 2023.
- [CCSDS-232.1] CCSDS, *Communications Operation Procedure-1*, CCSDS 232.1-B-2, Blue Book, September 2010.
- [CCSDS-231] CCSDS, *TC Synchronization and Channel Coding*, CCSDS 231.0-B-4, Blue Book, July 2021, Editorial Change 1, October 2024.
- [CCSDS-131] CCSDS, *TM Synchronization and Channel Coding*, CCSDS 131.0-B-5, Blue Book, September 2023. Issue 6 (131.0-B-6, April 2026) is current; clause numbers in this volume are those of Issue 5.
- [CCSDS-732] CCSDS, *AOS Space Data Link Protocol*, CCSDS 732.0-B-5, Blue Book, 2025.
- [ECSS-PUS] ECSS, *Telemetry and telecommand packet utilization*, ECSS-E-ST-70-41C, 15 April 2016.
- [ECSS-AS-50-25] ECSS, *Adoption Notice of CCSDS 232.0-B-4, TC Space Data Link Protocol*, ECSS-E-AS-50-25C Rev.1, 13 January 2023.
- [SOA-2026] Yost, B. D. et al., *State-of-the-Art Small Spacecraft Technology*, NASA/TP−20260003140, NASA Ames Research Center, 2026, Chapter 8.
- *Spacecraft Mission Operations* (O1), Chapter 3, and *Signals from Orbit* (O2), for the operator's view and the ground decoders.
