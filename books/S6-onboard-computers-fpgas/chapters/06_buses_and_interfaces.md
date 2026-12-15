# Chapter 6 — Buses and interfaces

The OBC talks to every other unit on the spacecraft through a handful of electrical interfaces, and most anomalies that look like "a subsystem stopped responding" turn out to be a bus problem: a node that holds a line, a transceiver that latched up, a clock that drifted out of tolerance, a frame that grew past what the receiver expected. This chapter covers the buses a small spacecraft uses, from the physical layer up to the point where flight software takes over: CAN and the ECSS CANbus extension protocol, I²C and SPI, UART and RS-422 point-to-point links, SpaceWire and its remote memory access protocol, and the discrete and analogue lines that remain. For each it gives the numbers an engineer computes (frame lengths, bus load, bus length, pull-up values, throughput), the failure modes and the hardware measures against them, and what goes into the interface control document.

EOSAT-1 uses a dual CAN bus between the OBC and all subsystems (manual 04 §3.6) at 1 Mbit/s [EXTENSION E6], an RS-422 command link to the payload [EXTENSION E6], and no SpaceWire; SpaceWire appears here because the GR712RC carries six SpaceWire links [GR712RC], because Chapter 2 trades it against CAN, and because larger spacecraft and many payloads use it. The worked examples compute the CAN load that EOSAT-1's housekeeping places on the bus and analyse the failure of one bus, which turns up a mismatch between the manual and the fault-management configuration.

**Learning outcomes.** After this chapter the reader can:

1. Describe the physical, data-link and higher layers of CAN, I²C, SPI, UART/RS-422 and SpaceWire, and when each is used in a small spacecraft.
2. Calculate worst-case frame lengths (including bit stuffing) and bus load for a CAN network carrying periodic housekeeping.
3. Explain SpaceWire data-strobe encoding, flow control, wormhole routing and RMAP.
4. Analyse bus failure modes (stuck dominant, babbling node, I²C lock-up) and the hardware measures against them.
5. Specify a bus interface in an interface control document.
6. Explain what the PC/104-style stack connector fixes and what it leaves to each maker, and check a stack of boards from more than one maker against a backbone profile and the bus rules.

## 6.1 Choosing a bus: rate, topology, fault containment, standards

Five questions decide which interface connects two units.

1. **Rate and latency.** The sustained data rate with margin, and the worst-case delay from request to response. Housekeeping from a power unit needs a few hundred bytes per second; a detector readout needs hundreds of megabits per second and goes over a dedicated link.
2. **Topology.** A multi-drop bus (CAN, I²C) saves harness and connector pins and lets a new node join without new wiring. A point-to-point link (RS-422, SpaceWire, SPI with one chip select per device) costs more harness but isolates each unit.
3. **Fault containment.** On a shared bus, one failed node can stop all the others. The question is what the bus protocol and the transceiver do when a node holds the line, transmits continuously or loses power, and whether a redundant bus exists that the failure cannot reach.
4. **Standards and heritage.** An interface defined by an open standard with flight heritage (ECSS-E-ST-50-15C for CAN in spacecraft, ECSS-E-ST-50-12C for SpaceWire) has known behaviour, test equipment and IP cores. A proprietary or loosely defined interface moves verification effort onto the project.
5. **Cost in power, mass and parts.** Each transceiver draws power, each needs a radiation assessment (Chapter 7), and each connector pin is a failure point. Table 6.1 compares the common interfaces against these questions.

**Table 6.1** — Interfaces used on small spacecraft, compared.

| Interface | Topology | Typical rate | Signalling | Fault containment built in | Typical use |
|---|---|---|---|---|---|
| CAN | multi-drop bus | 125 kbit/s – 1 Mbit/s | differential, dominant/recessive | error counters, bus-off, CRC, ACK | platform command and housekeeping |
| I²C | multi-drop bus | 100 kbit/s – 1 Mbit/s | open-drain, single-ended | ACK only | on-board sensors, small boards |
| SPI | point-to-point or shared with chip selects | 1 – 50 Mbit/s | single-ended, push-pull | none | memories, ADCs, on-board devices |
| UART / RS-422 | point-to-point | 9.6 kbit/s – 10 Mbit/s | differential (RS-422) | parity per character | payload commands, GPS receivers, debug |
| SpaceWire | point-to-point links, routed network | 2 – 200 Mbit/s | LVDS data-strobe | parity, disconnect detection, credit flow control | payload data, high-rate instruments |

*[Source: [ESA-CAN], [ECSS-E-ST-50-15C], [NXP-UM10204], [TI-SLLA070D], [ECSS-E-ST-50-12C-R1], [NASA-SOA-AVIONICS].]*

The NASA small-spacecraft survey reports that CubeSat OBCs commonly expose I²C, SPI, UART and CAN, with SpaceWire on higher-end boards and FPGAs often used to implement the less common interfaces [NASA-SOA-AVIONICS]. EOSAT-1 follows the common pattern for a 6U platform: one fault-tolerant shared bus for the platform, a point-to-point link for the payload, and local buses (I²C, SPI) kept inside a board.

## 6.2 CAN and the ECSS CANbus extension protocol

CAN was developed by Bosch for road vehicles in the 1980s, with version 2.0 published in 1991, and was adopted in space through ESA-funded work that led to ECSS-E-ST-50-15C, the CANbus extension protocol [ESA-CAN] [ECSS-E-ST-50-15C]. The standard keeps the ISO 11898 data-link and physical layers and adds what a spacecraft needs: a physical-layer profile with a defined bit rate and harness, time distribution, redundancy management of a nominal and a redundant bus, and a higher layer based on CANopen that a project may adopt.

### 6.2.1 Arbitration, frames and bit stuffing

A CAN bus has two states. A node driving the bus produces the dominant state (logical 0); when no node drives it the termination pulls it to the recessive state (logical 1). Any dominant transmitter overrides any number of recessive ones. Every node that wants to send starts a frame when the bus is idle and transmits its identifier bit by bit while reading the bus. A node that sends recessive and reads dominant has lost arbitration to a frame with a lower identifier and stops transmitting; the winner never notices. Arbitration is therefore non-destructive and the identifier is a priority: the lowest identifier always gets through first.

A standard data frame, with an 11-bit identifier, carries 0 to 8 data bytes. Table 6.2 counts its fields.

**Table 6.2** — Fields of a CAN standard data frame with $s$ data bytes.

| Field | Bits | Stuffed |
|---|---|---|
| Start of frame | 1 | yes |
| Identifier | 11 | yes |
| RTR, IDE, reserved | 3 | yes |
| Data length code | 4 | yes |
| Data | $8s$ | yes |
| CRC | 15 | yes |
| CRC delimiter, ACK slot, ACK delimiter | 3 | no |
| End of frame | 7 | no |
| Interframe space | 3 | no |
| **Total before stuffing** | $47 + 8s$ | |

*[Source: frame format of ISO 11898-1 as adopted by [ECSS-E-ST-50-15C]; field count as in [Davis-2007].]*

Receivers recover the bit clock from edges, so the transmitter inserts a stuff bit of opposite polarity after every five consecutive equal bits in the fields from start of frame to the end of the CRC, and receivers remove it. Stuff bits lengthen a frame by an amount that depends on the data. In the worst case the first stuff bit comes after five equal bits and each later one after four more (the stuff bit itself starts the next run), so over the $g + 8s$ stuffed bits the number of stuff bits is at most

$$n_\mathrm{stuff} \le \left\lfloor \frac{g + 8s - 1}{4} \right\rfloor$$

with $g = 34$ for a standard frame (1 + 11 + 3 + 4 + 15 bits of control and CRC) and $g = 54$ for an extended frame with a 29-bit identifier. The worst-case frame length and transmission time are then

$$N_\mathrm{frame} = g + 8s + 13 + \left\lfloor \frac{g + 8s - 1}{4} \right\rfloor$$

$$C = N_\mathrm{frame}\,\tau_\mathrm{bit}$$

which is the bound used in CAN schedulability analysis [Davis-2007]. For a standard frame this simplifies to $55 + 10s$ bits: 55 bits with no data, 135 bits with eight bytes, against 47 and 111 bits without stuffing. An extended frame with eight bytes takes 131 bits unstuffed and 160 in the worst case.

Figure 6.1 shows a real frame. The script that draws it computes the CRC-15 and inserts the stuff bits; a frame with identifier 0x020 and one data byte of 0x00 has 55 bits before stuffing and 60 on the wire, five stuff bits against a bound of ten. A random and structured search over 20 000 eight-byte frames in `analysis/ch06_can_load.py` found at most 129 bits, inside the 135-bit bound, as it must be; the bound is reached only by bit patterns that the CRC rarely allows.

![Figure 6.1](figures/out/fig_S6_06_1_can_frame.png)

**Figure 6.1** — A CAN standard data frame (identifier 0x020, one data byte 0x00) at bit level, with the CRC-15 computed and the five stuff bits shaded. The trailing fields are not stuffed. Computed and drawn by `figures/scripts/fig_S6_06_1_can_frame.py`.

CAN detects errors in five ways: bit monitoring (a transmitter reads back each bit outside arbitration), stuff-rule violations, the 15-bit CRC, form checks on fixed fields and a missing acknowledgement. A node that detects an error sends an error frame of six dominant bits, which destroys the frame for everyone, and the transmitter retries. Each node keeps a transmit error counter and a receive error counter that rise on errors and fall on successful frames. A node whose counters exceed 127 becomes error-passive (it may no longer destroy frames with dominant error flags); a node whose transmit counter exceeds 255 goes bus-off and stops driving the bus until it has seen 128 sequences of 11 recessive bits and is allowed back. Fault confinement is what keeps one noisy node from destroying all traffic indefinitely, and it is why "bus-off" is a telemetry state worth reporting.

### 6.2.2 Bit timing, bus length and sample point

A CAN controller divides each bit into time quanta (tq), derived from its clock by a prescaler, and groups them into four segments: a 1-tq synchronisation segment where edges are expected, a propagation segment, and two phase segments either side of the sample point. The propagation segment has to cover the round trip from the transmitter to the furthest node and back, because during arbitration a transmitter must see the dominant bit of the furthest competitor before it samples. With one-way cable delay $t_\mathrm{cable}$ per metre, a node delay $t_\mathrm{node}$ (transceiver plus controller, one way) and bus length $L$:

$$t_\mathrm{prop\,seg} \ge 2\left(L\,t_\mathrm{cable} + t_\mathrm{node}\right)$$

$$L_\mathrm{max} = \frac{t_\mathrm{prop\,seg}/2 - t_\mathrm{node}}{t_\mathrm{cable}}$$

For EOSAT-1's OBC the GR712RC CAN controllers run from the 80 MHz system clock [GR712RC]; a prescaler of 8 gives 10 tq of 100 ns per 1 Mbit/s bit. A split of 1 tq synchronisation, 5 tq propagation, 2 + 2 tq phase segments puts the sample point at 80 %. With $t_\mathrm{cable}$ = 5 ns/m and $t_\mathrm{node}$ = 150 ns `[ASSUMPTION: typical twisted-pair delay and a transceiver-plus-controller delay within the range of space-grade CAN transceiver data sheets; to be replaced by the selected part's values]`, the maximum bus length is 20 m at 1 Mbit/s and 70 m at 500 kbit/s with the same 10-tq split. A 6U spacecraft's longest CAN run is a metre or two, so bus length does not constrain EOSAT-1; the sample point and the oscillator tolerance between nodes do, and both are set in the ICD (§6.7).

### 6.2.3 CANopen, time distribution and redundancy (ECSS-E-ST-50-15C)

ECSS-E-ST-50-15C offers a higher layer based on CANopen [ECSS-E-ST-50-15C] `[ASSUMPTION: the standard's scope presents the CANopen layer as optional; to be confirmed against the body of the standard]`. A CANopen node exposes an object dictionary, and data move in two ways: process data objects (PDOs), short frames whose content is fixed by configuration and which are sent cyclically or on a synchronisation message, and service data objects (SDOs), a request/response protocol for reading and writing dictionary entries. A housekeeping acquisition maps naturally onto PDOs: the OBC sends a SYNC frame, and each subsystem replies with the PDOs that carry its parameters.

EOSAT-1's configuration names a dual CAN bus and defines no higher layer on it, and the simulator exchanges parameters between its models without a bus protocol. Earlier drafts of this volume proposed CANopen for EOSAT-1 under extension E6. This edition withdraws that proposal, because nothing in the configuration or in the flight software of S7 implements an object dictionary, and leaves the higher layer as an item for the interface control document (§6.7). The choice depends on where the units come from. CANopen suits units a project designs itself, since each node's object dictionary is a machine-readable description of its interface; the open OreSat cards are built that way. Units bought with a CAN interface mostly speak the CubeSat Space Protocol or a framing of the maker's own (§6.9.3), and none of the commercial units surveyed for the series speaks CANopen.

The standard also defines how a spacecraft distributes time over the bus (Chapter 9 §9.3.3) and how a nominal and a redundant bus are managed. A node attached to both buses listens on the one it has been told to use; the bus master (the OBC) can switch all nodes to the other bus, and nodes that stop hearing the master's heartbeat on the selected bus can switch on their own after a time-out. The redundancy is therefore a protocol behaviour, and an ICD for an ECSS CAN network states which bus is nominal at start-up, the heartbeat period, the switch time-out and who commands the switch.

**Worked example 6.1. CAN bus load from EOSAT-1 housekeeping.**

*Inputs.* The eleven HK structures of `telemetry/hk_structures.yaml`, with their intervals and parameter formats (payloads from 10 bytes for the Beacon to 134 bytes for AOCS; intervals from 1 s for EPS to 60 s for TCS); default enabled structures SID 1 and SID 11 (`simulation.yaml`); bit rate 1 Mbit/s [EXTENSION E6]. Traffic model `[ASSUMPTION: every parameter byte of a structure crosses the bus once per structure cycle in 8-byte data frames from the owning node, plus one 1 Hz SYNC frame with no data; OBC-internal parameters are counted as if they crossed the bus]`. The model overstates the load, because parameters that the OBC holds itself do not cross the bus, and it ignores telecommands, which are sparse.

*Method.* Frames per structure $\lceil b/8 \rceil$ for a payload of $b$ bytes; frame lengths from the expressions of §6.2.1 with no stuffing and worst-case stuffing; load $U = \sum_i N_i / (T_i\,R_\mathrm{bit})$. Script `analysis/ch06_can_load.py`.

*Result.* With the default structures the bus carries 12.1 frames per second and 1 258 to 1 527 bit/s, a load of 0.13 % to 0.15 % at 1 Mbit/s. With all eleven structures enabled it carries 23.6 frames per second and 2 517 to 3 057 bit/s, a load of 0.25 % to 0.31 %. The worst single frame occupies the bus for 135 µs.

*Checks.* Summing the payload bytes directly gives 86.3 bytes per second (default) and 175.7 bytes per second (all structures); divided by the worst-case line rate, the efficiency is 0.45 and 0.46, just below the limit of 64/135 = 0.474 for a full eight-byte frame, as expected when a few frames are partly filled. The bound on stuffing was checked against real frames (§6.2.1).

![Figure 6.2](figures/out/fig_S6_06_2_can_load.png)

**Figure 6.2** — EOSAT-1 housekeeping load on one CAN bus against bit rate, for the default and the full set of HK structures; each band runs from no stuffing to worst-case stuffing. Model and data from `analysis/ch06_can_load.py`; drawn by `figures/scripts/fig_S6_06_2_can_load.py`.

The load is tiny at 1 Mbit/s and stays small at much lower rates: all eleven structures at worst-case stuffing load a 125 kbit/s bus to 2.4 % (Figure 6.2). A lower bit rate would buy a longer propagation segment, a wider tolerance to oscillator mismatch between nodes and lower emissions, at no cost in capacity. The extension E6 value of 1 Mbit/s is kept in this book because the configuration does not constrain it; the ICD exercise in §6.7 and problem 6.2 show why a design review would ask for the rate to be justified. A load ceiling of 30 % for periodic traffic `[ASSUMPTION: margin policy for bus load used in this book]` leaves room for bursts of event packets, memory dumps relayed from subsystems and software uploads to intelligent nodes.

## 6.3 I²C and SPI

### 6.3.1 I²C modes, capacitance and lock-up recovery

I²C uses two open-drain lines, a clock (SCL) and data (SDA), pulled up by resistors; any device can pull a line low and none drives it high. A master starts a transfer with a START condition (SDA falling while SCL is high), sends a 7-bit address and a read/write bit, and each byte is followed by an acknowledge bit from the receiver. Speeds are 100 kbit/s in standard mode, 400 kbit/s in fast mode and 1 Mbit/s in fast-mode plus [NXP-UM10204].

Because the lines are pulled up passively, the rise time is set by the pull-up resistance $R_p$ and the bus capacitance $C_b$. The rise from 30 % to 70 % of the supply takes $0.8473\,R_p C_b$, and the specification limits that rise time (1 000 ns in standard mode, 300 ns in fast mode) and the bus capacitance (400 pF), which bounds the pull-up from above; the pull-up must also be large enough that a device sinking its rated current pulls the line below the low-level threshold [NXP-UM10204]:

$$R_{p,\max} = \frac{t_r}{0.8473\,C_b}$$

$$R_{p,\min} = \frac{V_{DD} - V_{OL,\max}}{I_{OL}}$$

At 3.3 V with $V_{OL}$ = 0.4 V at 3 mA, $R_{p,\min}$ = 967 Ω. In fast mode, $R_{p,\max}$ is 3 541 Ω for a 100 pF bus and 885 Ω for a 400 pF bus. The second case has no solution: a fast-mode bus loaded to the full 400 pF cannot meet the rise time with a 3 mA sink, and the designer must reduce capacitance, slow the bus or use the higher-current fast-mode-plus drivers. A 2.2 kΩ pull-up on a 100 pF board-level bus gives a rise time of 186 ns.

I²C's weakness in space is lock-up. If a slave is interrupted in the middle of a read (by a master reset, a brown-out or an upset in the master) while it is driving SDA low for a 0 bit, it keeps SDA low and waits for clocks that never come. The master cannot generate a START, and the bus is dead until the slave is power-cycled or clocked out. The I²C specification describes the recovery: the master toggles SCL, up to nine times, until the slave has shifted out the rest of its byte and releases SDA, then sends a STOP [NXP-UM10204]. Figure 6.3 shows the sequence. A design for flight adds three measures: a bus-clear routine in the driver, run on any time-out; a hardware reset line or a power switch for each slave that the bus-clear cannot release; and, for a multi-board bus, buffers that split the bus into segments so that a failed device on one board cannot hold the lines of another.

![Figure 6.3](figures/out/fig_S6_06_3_i2c_recovery.png)

**Figure 6.3** — I²C lock-up and bus clear (schematic). A slave interrupted mid-byte holds SDA low; the master clocks SCL until the slave releases SDA, at most nine clocks, and then issues a STOP. Drawn by `figures/scripts/fig_S6_06_3_i2c_recovery.py`.

### 6.3.2 SPI modes and chip-select discipline

SPI is a synchronous, full-duplex link with a clock, a data line in each direction (MOSI, MISO) and one chip select per slave. It has no addressing, no acknowledgement and no error detection; what makes it attractive inside a board is speed (tens of Mbit/s) and simplicity. Two bits define the mode: clock polarity (CPOL, the idle level of the clock) and clock phase (CPHA, whether data are sampled on the first or the second edge). Master and slave must use the same mode, and a mismatch shows up as data shifted by one bit, a failure that a CRC at the application level catches and that a loopback test during integration finds.

Chip-select discipline is where SPI designs go wrong in flight. Only the selected slave may drive MISO; every other slave must hold its output in high impedance. A slave that has latched up or has lost power with its output clamped can pull MISO for all the others, so a design that shares MISO across devices of different criticality (a flash holding the application image and a temperature ADC, say) couples their failures. The measures are separate SPI buses for critical devices, series resistors or buffers that isolate a failed device, and a power switch per device so that the OBC can remove a misbehaving one.

## 6.4 UART and RS-422 point-to-point links

A UART sends characters asynchronously: a start bit, 5 to 9 data bits, an optional parity bit and one or two stop bits, with the receiver resynchronising on each start edge. With 8 data bits, no parity and one stop bit (8N1), each byte costs 10 bit periods, so EOSAT-1's 2 Mbit/s payload command link [EXTENSION E6] moves 200 kB/s, and a byte takes 5 µs. Sender and receiver clocks must agree to within a few per cent, since the receiver samples the last data bit about nine and a half bit periods after the start edge.

The UART defines the character format; RS-422 defines the electrical layer that carries it between units. RS-422 is a differential standard: one driver can feed up to ten receivers over a twisted pair, the receiver responds to the difference between the two wires and rejects common-mode noise, and a termination resistor at the far end matched to the cable's characteristic impedance (about 100 Ω for twisted pair) prevents reflections at high rates [TI-SLLA070D]. The TIA/EIA-422 standard is not openly available; the Texas Instruments application report gives the electrical characteristics, termination options and the trade between cable length and rate, and at EOSAT-1's rates and harness lengths the link sits far inside it [TI-SLLA070D].

Point-to-point links fail in simpler ways than buses: an open or shorted pair, a receiver that has lost power and loads the line, a driver that latched up. A failure affects one unit only. Keeping the payload command link separate from the platform CAN bus means that a payload fault cannot stop platform housekeeping.

## 6.5 SpaceWire and RMAP

SpaceWire was developed in the late 1990s from the IEEE 1355 serial link and standardised by ECSS in 2003; the current issue is ECSS-E-ST-50-12C Rev.1 of 2019 [ESA-SpW] [ECSS-E-ST-50-12C-R1]. It is a family of point-to-point links joined by routers into a network, with a protocol family on top that includes the remote memory access protocol (RMAP, ECSS-E-ST-50-52C) [ECSS-E-ST-50-52C]. ESA lists BepiColombo among the missions that use it [ESA-SpW].

### 6.5.1 Data-strobe encoding and link start-up

Each direction of a SpaceWire link has two LVDS signals, data (D) and strobe (S). D carries the bit value; S changes state whenever D does not, so exactly one of the two signals changes in every bit period and the receiver recovers the clock as $D \oplus S$ [ECSS-E-ST-50-12C-R1]. The scheme tolerates skew between the two signals of up to most of a bit period, needs no clock recovery circuit and works over a wide range of rates. Figure 6.4 draws the encoding of a data character.

![Figure 6.4](figures/out/fig_S6_06_4_ds_encoding.png)

**Figure 6.4** — SpaceWire data-strobe encoding of the data character 0x5A (parity bit, data/control flag, then data bits least significant first). Strobe changes whenever data do not, so $D \oplus S$ changes every bit. Computed and drawn by `figures/scripts/fig_S6_06_4_ds_encoding.py`.

Characters are 10 bits for data (a parity bit, a flag bit set to 0, and eight data bits) and 4 bits for control (parity, flag set to 1, two bits of code). The control characters are FCT (flow-control token), EOP and EEP (normal and error end of packet) and ESC; ESC followed by FCT is NULL, sent whenever there is nothing else to send, so an idle link still toggles and a disconnection is detected within a fraction of a microsecond. The parity bit covers the data or control bits of the previous character plus the flag of the current one, with odd parity overall [ECSS-E-ST-50-12C-R1].

A link starts at 10 Mbit/s and goes through a defined handshake: each end sends NULLs, then FCTs, and only when both ends have received them does the link enter the run state, after which the rate can be raised. Each FCT a receiver sends gives the transmitter credit for eight more data characters, which is the link-level flow control: a transmitter never sends data the receiver has no buffer for, so no data are lost to overflow.

At 100 Mbit/s, with 10-bit data characters, the maximum data rate is 10 MB/s. A packet carrying 64 bytes behind a 4-byte header and an EOP moves 9.36 MB/s of payload.

### 6.5.2 Packets, routers and time codes

A SpaceWire packet is a destination address, a cargo of any length and an end-of-packet marker; the standard places no limit on packet length. Routers forward packets by wormhole switching: as soon as the leading address character arrives, the router connects the input to the output port it names and streams the rest of the packet through, holding the path until the EOP passes. Path addressing uses one leading character per router (the port number, deleted as the packet leaves each router); logical addressing uses a single character from 32 to 254 that each router maps to a port with a routing table. Wormhole routing has low latency and needs little buffering, but a long packet blocks every other packet that needs the same output port, so a network designer limits packet length or reserves paths for time-critical traffic.

Time codes are short control sequences (ESC followed by a data character carrying a 6-bit time count and two control bits) that a time master broadcasts and every router forwards immediately, ahead of any packet traffic. They distribute a periodic tick across the network with a jitter of a few character times per router hop, which is how a SpaceWire spacecraft synchronises its units (Chapter 9 §9.3.3).

### 6.5.3 RMAP transactions

RMAP lets one node read or write the memory of another across a SpaceWire network without software at the target: the target's RMAP engine, often in an FPGA, decodes the command and performs the memory access [ECSS-E-ST-50-52C]. A write command carries a header (target address, protocol identifier 0x01, instruction, key, initiator address, transaction identifier, 40-bit memory address, data length and a header CRC), then the data and a data CRC; a read command carries a 16-byte header and the target replies with a 12-byte header, the data and a data CRC. Options include verify-before-write (the target checks the data CRC before writing, at the cost of buffering the data), acknowledged or unacknowledged writes, and read-modify-write.

The overhead of a 256-byte read illustrates the cost. The command is 16 bytes plus an EOP (164 bits on the wire); the reply is 12 + 256 + 1 bytes plus an EOP (2 694 bits). At 100 Mbit/s the two take 28.6 µs of link time, excluding target latency; 72 % of all line bits in both directions are payload, and 95 % of the bits on the reply path. RMAP is efficient for blocks of a few hundred bytes and above and expensive for single-word register accesses, where headers dominate.

## 6.6 Discrete and analogue interfaces

Not every signal is a bus. An OBC also has discrete outputs (high-level commands to relays, pyro or deployment enables, power switch commands), discrete inputs (deployment switches, separation switches, status lines from units that have no bus interface), analogue inputs (thermistors on structure and batteries, current and voltage monitors) and, in many designs, a pulse-per-second input from the GPS receiver (Chapter 9).

Most of the reliability of these lines comes from design rules. Every discrete command that changes a hazardous state (a deployment, a propulsion valve, a transmitter switch-on before the CubeSat Design Specification's waiting time) is arm-and-fire: two independent signals, ideally from two different drivers, must both be asserted. Every input line has a defined state when its source is unpowered, so that a cold-redundant unit that is off does not read as "deployed" or "failed". And every analogue channel is calibrated end to end, from sensor to telemetry count, with the conversion recorded in the telemetry database, because an analogue channel that is wrong by a constant looks perfectly healthy.

## 6.7 Writing the bus ICD

The interface control document fixes everything two parties need to build compatible ends of an interface and to verify them separately. For a bus, the ICD has a physical part, a data-link part and an application part, and each item is verifiable by test, analysis or inspection. Table 6.3 lists those items for EOSAT-1's CAN network.

**Table 6.3** — Bus ICD contents for EOSAT-1's CAN network (CAN-A and CAN-B), with the values this book uses and the verification method for each.

| Item | EOSAT-1 value | Verification |
|---|---|---|
| Standard | ISO 11898 layers with the physical-layer profile and redundancy management of ECSS-E-ST-50-15C; higher layer to be fixed here (the configuration defines none, §6.2.3) | inspection |
| Topology | two independent linear buses, each terminated with 120 Ω at both ends and nowhere else (§6.9.1); all subsystems on both | inspection, resistance test (about 60 Ω unpowered) |
| Bit rate and timing | 1 Mbit/s [EXTENSION E6]; 10 tq per bit; sample point 80 %; node oscillator tolerance stated per node | test (bit-timing analyser on the EM) |
| Bus length budget | 20 m maximum at 1 Mbit/s for the timing above (analysis, §6.2.2); harness under 2 m | analysis, inspection |
| Transceiver | part, supply voltage, radiation data (TID, SEL), behaviour unpowered (high impedance, no back-powering) | inspection of data, test |
| Identifier plan | identifiers per node and message; priority order (time and emergency first) | inspection |
| Traffic | message map per HK structure; one synchronisation frame at 1 Hz, as assumed in Worked example 6.1; load at worst-case stuffing 0.31 % | analysis, test |
| Error handling | error-counter telemetry per bus; bus-off recovery policy; maximum retries | test with fault injection |
| Redundancy | nominal bus at start-up; heartbeat period; switch-over authority and time-out; behaviour of each node on loss of heartbeat | test (bus-failure injection) |
| Connector and pinout | connector type, pin assignment for CAN_H, CAN_L, ground and shield per bus | inspection |

*[Source: content structure after [ECSS-E-ST-50-15C]; values from E6 and the analyses of this chapter.]*

The redundancy rows are the ones that most often go untested, and the second worked example shows why they matter.

**Worked example 6.2. Failure isolation of CAN-A.**

*Inputs.* Manual 04 §3.6: both buses carry the same traffic; if CAN-A suffers bus-off, a stuck dominant line or a similar fault, the OBC switches to CAN-B for all subsystems; if both buses fail, subsystem commanding is lost and the situation is an emergency. `subsystems/fdir.yaml`: `obdh.can_bus_status < 1` triggers `spacecraft_emergency` at level 3. `obdh_basic.py`: `can_bus_status` (0x0A11) reads 0 when the *active* bus is FAILED; bus selection changes only on the OBC_SELECT_BUS telecommand (S8.1 function 54). `monitoring/s19_rules.yaml`: an event–action rule commands OBC_SELECT_BUS to bus B when the reboot counter crosses its monitor limit. `fdir/fault_propagation.yaml`: a CAN bus failure cascades to AOCS safe mode, payload off, EPS safe mode and TTC standby.

*Method.* A failure mode and effects analysis of one failure mode, CAN-A stuck dominant (for example, a transceiver whose driver has latched on), traced through detection, isolation and recovery, comparing the manual with the configuration. Table 6.4 gives the extract.

**Table 6.4** — FMEA extract: CAN-A stuck dominant.

| Item | Analysis |
|---|---|
| Failure mode | CAN-A held dominant by one node's transceiver |
| Local effect | no frame can start or complete on CAN-A; every node's error counters rise; all nodes go error-passive and then bus-off on CAN-A |
| Detection | OBC CAN-A controller bus-off; `bus_a_status` → FAILED; event BUS_FAILURE_A |
| Isolation (manual) | OBC switches all subsystems to CAN-B automatically |
| Isolation (configuration) | no autonomous switch-over; `can_bus_status` = 0 while CAN-A is active |
| System effect (configuration) | FDIR declares spacecraft emergency; fault propagation sends AOCS to safe mode, payload off, EPS safe mode, TTC standby |
| Recovery | ground commands OBC_SELECT_BUS bus=1 at the next pass; subsystems on CAN-B resume |
| Residual risk | if the faulty node also corrupts CAN-B (shared transceiver supply, shared connector), both buses are lost |
| Hardware measure | separate transceivers, supplies and connectors per bus per node; power switch on each node's transceiver so the OBC can remove the faulty node from CAN-A |

*Result.* The configuration and the manual describe different behaviour. In the configuration, the loss of the active bus takes the spacecraft to EMERGENCY, with the payload off and the AOCS in safe mode, and stays there until the ground selects CAN-B, which may be a full contact gap (up to 79 min, O1 number log) later. In the manual, the OBC moves to CAN-B on its own and the spacecraft carries on. The only autonomous bus switch in the configuration is tied to the reboot counter, a different symptom.

*Sanity check.* The redundancy of a dual bus exists to survive a single bus failure without loss of mission. A design in which a single bus failure always produces an emergency gains from the second bus only a faster ground recovery, which is the observation that turns into a finding.

This is finding **S6-DR-02**, first raised from the redundancy analysis in Chapter 2 (§2.3.2), where its options are listed. At bus level, an autonomous switch can be an S19 event–action rule on BUS_FAILURE_A that commands OBC_SELECT_BUS with bus = 1, or a firmware switch inside the OBC of the kind ECSS-E-ST-50-15C redundancy management provides; either way the FDIR emergency should be kept for the loss of both buses only. A limit of one autonomous switch per boot prevents the OBC oscillating between two degraded buses, and S7, *Flight Software*, and O1's card CTG-017 should be checked against that version.

## 6.8 The stack connector and vendor compatibility

The buses of this chapter reach a CubeSat board through one mechanical part more often than through a harness: the 104-pin connector that runs through a stack of boards. Two boards that both carry it fit each other mechanically. Whether they work together is a separate question, and it is the first one to settle when boards from more than one maker go into the same stack.

### 6.8.1 What "PC/104" means on a CubeSat

PC/104 is an industrial standard for stacking small computer boards. Its specification fixes a board of 3.550 by 3.775 inches (90.17 by 95.89 mm), a spacing of 0.600 inch (15.24 mm) between boards, and two stack-through connectors of 64 and 40 pins that carry the ISA bus of the personal computer [PC104-SPEC]. CubeSat boards take the outline, the four mounting holes and the count of 104 pins from it. They do not take the ISA bus. The pins are arranged as two headers of two rows of 26, called H1 and H2, an arrangement that came from the first widely sold CubeSat kit, and each maker since has assigned most of the pins as its own products needed. "PC/104 compatible" on a CubeSat datasheet therefore describes the mechanics. It says nothing about what any pin carries.

ISO 17981:2024, the CubeSat interface standard, fixes a small set of pins for the stacked style: ground on H2-29 to H2-32, 5 V on H2-25 and H2-26, 3.3 V on H2-27 and H2-28, and one I²C bus with data on H1-41 and clock on H1-43, together with the board envelope, the hole pattern and the connector type [ISO-17981] `[ASSUMPTION: read from the standard's public preview; the full text, including its backplane style, was not read and is to be confirmed]`. Those ten pins are the whole of the agreement. The other ninety-four are free.

### 6.8.2 Why boards from two makers may not stack

Makers differ on the free pins by function, and the functions fall into a few classes. The classes are what a team checks, whatever the maker.

- **The battery line.** Most stacks carry the battery bus on one pair of pins, and the voltage on it depends on the pack: one cell (about 3 to 4.2 V), two cells in series (6 to 8.4 V), four (12 to 16.8 V) or, as on EOSAT-1, eight (24.0 to 33.6 V). A radio or a payload that takes its supply from those pins is built for one or two of these classes. The pin name matches across makers and the voltage does not.
- **Switched supply outputs.** A power board often brings its switched 3.3 V, 5 V or 12 V channels to stack pins, and which voltage sits on which pin can be an order option. Another maker's computer may use the same pins for logic signals, so a switched rail meets an input rated for less.
- **Inhibit and switch lines.** Deployment switches, the remove-before-flight pin and the battery's charge and discharge nodes are brought onto the stack by some makers and kept on separate connectors by others. A board that passes these pins through puts an unreviewed conductor into the launch inhibit chain.
- **Raw solar input and charge input.** Array inputs and external charge lines appear on stack pins in some product lines, at voltages unrelated to the regulated rails.
- **Serial ports and discrete lines.** UART pairs, chip selects, pulse-per-second lines and interrupt lines are placed by each maker to suit its own computer. Two boards may both drive a pin, and the sense of transmit and receive on a pair is not common between makers.
- **Second buses.** A second I²C bus or a CAN bus sits on pins that another maker's board uses as plain processor input and output.
- **Extra grounds.** Some boards tie further pins to ground, which shorts whatever another board drives onto them.

A comparison of published pin lists made for the open GenCube project found a switched supply of one maker on the logic pin of another across much of both headers, which is why that project's profile passes sixteen pins between boards and leaves every other pin open by default [GENCUBE-GCA]. This book prints no maker's pin table. The tables belong to the makers, several are supplied only under their terms, and a table copied here would be out of date at the next product revision; the reader takes the pin lists and option sheets of the boards actually ordered and applies the check of §6.8.4.

Electrical fit is also not software fit. Two boards can share an I²C bus without conflict and still be unable to talk, because each maker defines its own command set (§6.9.3).

### 6.8.3 A neutral backbone profile

The way out that open projects have taken is a profile: a short list of pins with fixed functions and limits, which a board either meets as delivered or meets through an adapter (Chapter 14, §14.2.1). Table 6.5 prints one, the GC-A profile of the GenCube project for 1U to 3U stacks. It contains the pins ISO 17981 fixes and adds a CAN bus, a second I²C bus and the battery line with a stated voltage class.

**Table 6.5** — The GC-A backbone profile for a PC/104-style stack of 1U to 3U: the sixteen pins that pass between boards. Every pin not listed is open and does not pass.

| Pins | Function | Limits stated by the profile | Also fixed by ISO 17981 |
|---|---|---|---|
| H1-1, H1-3 | CAN bus, low and high | two terminations on the bus, at its ends | no |
| H1-41, H1-43 | I²C bus A, data and clock | one set of pull-ups on the bus | yes |
| H1-23, H1-21 | I²C bus B (redundant), data and clock | one set of pull-ups on the bus | no |
| H2-25, H2-26 | 5 V | 4.75 to 5.25 V (assumed tolerance) | yes |
| H2-27, H2-28 | 3.3 V | 3.135 to 3.465 V (assumed tolerance) | yes |
| H2-29, H2-30, H2-31, H2-32 | ground | – | yes |
| H2-45, H2-46 | battery bus | 6.0 to 8.4 V (two cells in series) | no |

*[Source: [GENCUBE-GCA], profile file `gc-a.yaml` of 15 December 2026; the profile takes 2.0 A per pin as a working assumption until its hardware is tested, so a rail on two pins is budgeted at 4.0 A, and it marks the tolerances of the regulated rails as assumed. ISO 17981 column from [ISO-17981], public preview.]*

Some features of the profile carry over to any project that writes its own.

- **The default is open.** A pin outside the profile does not pass between boards unless someone has decided that it should. The opposite default, straight through, is what puts one maker's 12 V on another maker's processor pin.
- **The battery line has a class.** The profile states 6.0 to 8.4 V. A board that draws from the battery pins is checked against that range, and a project with another pack states its own class. EOSAT-1's 24.0 to 33.6 V bus is outside this profile, and outside the input range of many catalogue boards, which is one reason its units are described as generic.
- **Bus rules are part of the profile.** The number of terminations and pull-up sets is fixed for the whole bus, because each board's own fittings add up (§6.9).

For 6U and 12U the same project describes a second profile, GC-B: short stacks joined by a harness or a backplane that carries the same core with a second CAN bus, a shutdown line and a debug port reachable from outside [GENCUBE-GCA].

Two open-hardware designs show how complete backbones allocate the functions that the profile leaves out, and both publish their design files. The LibreCube board specification uses the PC/104 outline at a 16 mm pitch with two CAN buses at 1 Mbit/s on H1-1 to H1-4, permanent 5 V, switched 5 V lines each with its own enable pin, and remove-before-flight and deployment-switch lines on the stack; it defines no I²C bus and no 3.3 V rail, and its battery pin is for a single cell [LIBRECUBE-BOARD]. OreSat, from the Portland State Aerospace Society, replaces the stack with a card cage and a backplane: two CAN buses at 1 Mbit/s, one battery bus of 6.0 to 8.4 V from which each card regulates locally, an I²C bus that switches each card's power, a shutdown line, and a debug connector that brings the buses outside the spacecraft; its cards describe themselves through CANopen object dictionaries, and the design flew on OreSat0 in 2022 [ORESAT]. The two answer the same questions differently: where the regulated rails are made, how a board is switched off, and where the inhibit lines run. A team writing a profile answers each of them once, in writing.

A second, buildable example built with GenCube is planned for the series.

### 6.8.4 Checking two boards against each other

The check uses each board's pin list and option sheet, as ordered, and takes one row per stack pin.

1. **Record what each board does with the pin.** For every pin and every board: not connected, passed through only, supply output, supply input, ground, signal output, signal input, or bidirectional bus, with the voltage and the current where they apply. A pin the maker's documents do not describe is recorded as unknown. It is never recorded as free.
2. **One source per pin.** A pin with two supply outputs, or a supply output and a signal driver, is a conflict. So is a ground on one board and a driver on another.
3. **Every consumer inside its range.** For each supply pin, the source's range under all conditions (a battery line from empty to full) must lie inside the input range of every board that takes power or a signal level from it.
4. **Buses counted across the stack.** Terminations, pull-ups, addresses and protocol are summed for the whole bus (§6.9).
5. **Inhibit pins by themselves.** Any pin in the launch inhibit chain on any board is listed separately and resolved with the power system's designer and the launch safety package (V2, *Launch Interfaces and Procurement*).
6. **Unknowns stay open.** A design that rests on an unknown pin is incomplete, and the list of unknowns is the list of documents to ask the makers for. The pin is isolated until the answer arrives.

A stack passes when every row is resolved by leaving the pin connected, by isolating it, or by moving its function on an adapter board. The same table, kept under configuration control, becomes the stack's interface control document and the build instruction for the adapter (Chapter 14, §14.2.1).

## 6.9 Bus rules for mixed stacks

A bus has rules that hold for the whole bus, and every bought board arrives with its own fittings already on it. This section states the rules and shows how catalogue defaults break them.

### 6.9.1 CAN: two terminations

A CAN bus is terminated with 120 Ω at each physical end and nowhere else (Table 6.3). The check takes a multimeter: with the stack unpowered, the resistance between CAN-H and CAN-L is two 120 Ω resistors in parallel, 60 Ω. Bought boards differ on whether a terminator is fitted by default, fitted as an order option or absent, so a stack assembled from defaults can carry three or four. Three give 40 Ω and four give 30 Ω. The transceivers then drive a heavier load than they are specified for, the differential voltage falls, and the margin against noise shrinks without any frame failing on the bench. A stack with one terminator, or with terminators that are not at the ends, reflects edges and fails at the high bit rates first. The count belongs in the bus ICD with the board that carries each terminator, and the 60 Ω reading is recorded at every stack assembly.

### 6.9.2 I²C: one set of pull-ups, and one master unless designed otherwise

Section 6.3.1 gave the lower bound on the pull-up: 967 Ω at 3.3 V for a device that sinks 3 mA at 0.4 V. Pull-ups on separate boards are in parallel. Three boards that each carry pull-ups of a usual value, 2.4 kΩ, 3.3 kΩ and 1.5 kΩ, present

$$R_p = \left(\frac{1}{2.4} + \frac{1}{3.3} + \frac{1}{1.5}\right)^{-1} = 0.721\ \mathrm{k\Omega}$$

which is below the bound: a device must sink $(3.3 - 0.4)/721$ = 4.0 mA to pull the line to 0.4 V, a third more than its rating. The low level then sits higher than the receivers' threshold allows for, and the bus works on the bench at room temperature and fails at a temperature extreme or with one more board. The rule is one set of pull-ups for the bus, on a named board, with the others removed by order option or by rework. The capacitance limit of 400 pF applies to the whole stack as well, and each board and each connector adds to it.

Two other properties are fixed per bus. The first is who may be master: some bought units act only as slaves with a fixed register map, while units built around a network protocol expect a multi-master bus on which every node may start a transfer, and a slave-only unit on such a bus can be addressed by accident. The second is the address plan. Each device's 7-bit address is listed with whether it can be changed, since two devices with the same fixed address cannot share a bus and must be split across the two buses of a profile or put behind a multiplexer.

### 6.9.3 Protocols on the same wires: CSP and the makers' own

The CubeSat Space Protocol (CSP) is a small network layer that several makers of CubeSat units use over CAN and I²C. Each node has an address and each service a port, and a packet carries both in its header. The open implementation, libcsp, has two header versions: version 1 with a 4-byte header and 5-bit node addresses, and version 2 with a 6-byte header and 14-bit addresses, and its maintainers advise against mixing the two on one network [LIBCSP]. On CAN, CSP fragments its packets into frames with 29-bit extended identifiers, where CANopen and similar layers use 11-bit identifiers with a function code and a node number.

For a mixed stack this adds three rows to the ICD of §6.7: the protocol and version each node speaks, its node address with the default it is delivered with, and which other nodes it expects to find. Default addresses of different makers' units overlap, and on units where the I²C address is the CSP address the clash is electrical as well as logical. Units that speak a maker's own command set over I²C or a UART need no network plan, but they need one driver each in the flight software (S7, *Flight Software*), written from an interface control document that the maker may release only under its terms. The planning consequence is the same as for the thruster in S5: a unit whose command set is not in hand cannot be integrated on paper.

### 6.9.4 Voltage classes

A logic signal has a voltage class, like a supply. Most CubeSat boards use 3.3 V logic on the stack, and some allow the stack's logic level to be chosen over a range that reaches 5 V. A 5 V output into a 3.3 V input that is not 5 V tolerant overstresses it, and a 3.3 V output may not reach the high threshold of a 5 V input. A second hazard appears wherever boards are switched separately: a powered board that drives a pin of an unpowered board feeds that board's supply rail through the input's protection diode, so the unpowered board is half alive and the driver is overloaded. The rule for the ICD is that every signal crossing a switched-power boundary states its level and its behaviour unpowered, as Table 6.3 already asks of the CAN transceiver, and that a translator or a series resistor is fitted where either fails.

The supply classes of §6.8.2 complete the list: the battery line's class, the regulated rails with their tolerance at the pins, and the current through each pin. A connector contact rated for several amperes alone carries less when all its neighbours are loaded, which is why profiles budget about 2 A per pin and put each rail on two pins (Table 6.5).

### 6.9.5 Grounding classes

The stack's ground pins carry the return current of every board. What differs between boards is how the mounting holes and the case are tied to that ground, and three treatments are sold: tied directly, tied through a resistor and capacitor, or left isolated. A radio whose coaxial shield is its case and its ground makes a fourth class, and a board whose documents do not say is a fifth, to be measured before it is mated. Two directly tied boards on conductive spacers put the structure in parallel with the ground pins, so return current flows in the structure and the single-point ground of Chapter 13 (§13.5.2) no longer exists. The hole tie is an order option on many boards. It is recorded per board in the ICD and measured on receipt; V1, *Assembly, Integration and Test*, Chapter 8, gives the classes with the reading expected for each and the criterion for the assembled stack.

## Summary

The choice of interface follows from rate, topology, fault containment, standards and cost. CAN gives a small spacecraft a prioritised, fault-confining multi-drop bus with error detection and fault confinement built in; a standard frame with $s$ data bytes takes at most $55 + 10s$ bits including worst-case stuffing, and EOSAT-1's full housekeeping set loads a 1 Mbit/s bus to 0.31 % in the worst case, so the bit rate could be reduced to gain timing margin. The bus length allowed by the propagation segment, 20 m at 1 Mbit/s under the stated assumptions, is far beyond a 6U harness. I²C is simple and slow, with pull-up limits set by rise time and sink current and a lock-up mode that needs a bus-clear routine and per-device reset; SPI is fast and has no error detection, and its shared MISO line couples device failures. RS-422 carries UART characters differentially over point-to-point links such as EOSAT-1's 2 Mbit/s payload command link. On a CubeSat these buses usually meet in a 104-pin stack connector of which only the supply, ground and one I²C bus are common between makers (ISO 17981); a profile such as GC-A fixes sixteen pins and leaves the rest open, and a stack of bought boards is checked pin by pin for one source per pin and every consumer inside its range, with two CAN terminations and one set of I²C pull-ups counted across all the boards. SpaceWire's data-strobe encoding, credit-based flow control and wormhole routing give 10 MB/s of data at 100 Mbit/s, and RMAP reads 256 bytes in 28.6 µs of link time. The bus ICD fixes every one of these parameters with a verification method, and the redundancy items deserve the most test effort: EOSAT-1's configuration turns a single CAN bus failure into a spacecraft emergency, which the manual says it should not.

## Problems

**6.1** Using the worst-case stuffing bound, tabulate the frame length in bits of a CAN standard data frame for 0 to 8 data bytes. Verify one entry from the general expression.
*Answer:* 55, 65, 75, 85, 95, 105, 115, 125, 135 bits; for $s$ = 3, $34 + 24 + 13 + \lfloor 57/4 \rfloor = 85$.

**6.2** With 10 tq per bit, a 5-tq propagation segment, 5 ns/m cable delay and 150 ns one-way node delay, find the maximum CAN bus length at 1 Mbit/s and at 500 kbit/s. Which would you choose for EOSAT-1, and why?
*Answer:* 20 m and 70 m. Either meets a 2 m harness; 500 kbit/s (or lower) gives more timing margin and lower emissions for a bus loaded below 1 %.

**6.3** A fast-mode I²C bus on a 3.3 V board has 200 pF of capacitance, and the devices sink 3 mA at 0.4 V. Find the allowed range of pull-up resistance and the rise time with a 1.5 kΩ pull-up.
*Answer:* 967 Ω to 1 770 Ω; 254 ns.

**6.4** Compute the link time and the overall efficiency of an RMAP read of 256 bytes at 100 Mbit/s, ignoring target latency.
*Answer:* 164 + 2 694 bits, 28.6 µs; efficiency 72 % (payload bits over all line bits in both directions).

**6.5** What payload data rate does a 100 Mbit/s SpaceWire link deliver with packets of a 4-byte header, 64 data bytes and an EOP?
*Answer:* 9.36 MB/s.

**6.6** Write the parity, flag and data bits of the SpaceWire data character 0x5A sent after a data character 0x00, and the D and S sequences, assuming D and S both start low.
*Answer:* bits (P F d0…d7) 1 0 0 1 0 1 1 0 1 0; D = 1001011010; S = 0011110000.

**6.7** A CAN node fails by transmitting 8-byte frames with identifier 0x000 back to back. How many frames per second does it send at 1 Mbit/s, what happens to the rest of the traffic, and which hardware measure restores the bus?
*Answer:* 7 407 to 9 009 frames/s (135 to 111 bits each); it wins every arbitration and blocks all other traffic. A bus guardian or a commanded power switch on the node's transceiver removes it; CAN fault confinement does not, because its frames are valid.

**6.8** Write the ICD entry for EOSAT-1's payload command link (2 Mbit/s, RS-422, 8N1) with at least six items and their verification methods, and compute the time to transfer a 4 KiB command table.
*Answer:* items include standard and signalling, connector and pinout, termination, character format, bit rate and tolerance, protocol framing and CRC, unpowered behaviour, radiation data of the transceivers; transfer time 20.5 ms (5 µs per byte).

**6.9** A stack is assembled from four bought boards. Three have a 120 Ω CAN terminator fitted by default, and three carry I²C pull-ups to 3.3 V of 2.2 kΩ, 2.4 kΩ and 4.7 kΩ. What does a multimeter read between CAN-H and CAN-L with the stack unpowered, what is the combined pull-up, and what must change? The devices sink 3 mA at 0.4 V.
*Answer:* 40 Ω, against 60 Ω for a correctly terminated bus, so one terminator is removed and the remaining two must be at the ends. The pull-ups combine to 922 Ω, below the 967 Ω bound (3.1 mA to reach 0.4 V); removing any one of them brings the bus inside the bound (1 148 Ω, 1 499 Ω or 1 589 Ω), and the profile's rule of one set on a named board removes two.

**6.10** A radio takes its supply from the stack's battery pins and accepts 6.5 to 20 V. For which of the four battery classes of §6.8.2 can it be connected directly, and what does the check of §6.8.4 require for the others?
*Answer:* the four-cell class (12 to 16.8 V) lies inside the range at every state of charge. The two-cell class does not, because 6.0 V when empty is below 6.5 V; the one-cell class is below the range and the eight-cell class above it. For those three the battery pins are isolated at the radio and it is fed from a converter or a regulated rail inside its range.

---

*Sources cited in this chapter:* [ECSS-E-ST-50-15C], [ESA-CAN], [Davis-2007] (added in `analysis/SOURCES_ch06.md`), [NXP-UM10204], [TI-SLLA070D], [ECSS-E-ST-50-12C-R1], [PC104-SPEC], [ISO-17981], [GENCUBE-GCA], [LIBRECUBE-BOARD], [ORESAT], [LIBCSP] (the last six added in the review of 15 December 2026), [ECSS-E-ST-50-52C], [ESA-SpW], [GR712RC], [NASA-SOA-AVIONICS]. EOSAT-1 files: `manual/04_obdh.md`, `telemetry/hk_structures.yaml`, `simulation.yaml`, `subsystems/fdir.yaml`, `fdir/fault_propagation.yaml`, `monitoring/s19_rules.yaml`. Numbers: `analysis/NUMBERS_ch06.md`.
