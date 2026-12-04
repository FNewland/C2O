# Appendix B — Signal-Format Reference

This appendix summarises the signal formats that the receivers of this book decode: AIS messages 1, 2, 3, 5, 18 and 27 and the AIS slot (Chapter 6), the 1090 MHz extended squitter DF17 (Chapter 7), and the GPS L1 C/A signal used by radio occultation and reflectometry (Chapters 10 and 11). The tables are summaries for reading the chapters. The authoritative definitions, including the scaling, the special values and the reserved codes of every field, are in the open standards: Recommendation ITU-R M.1371-5 for AIS [ITU-M1371], Report ITU-R M.2413 and the Mode S literature for 1090ES [ITU-M2413; SUN2021], and IS-GPS-200 for GPS [ISGPS200]. A receiver implementer works from those documents, not from this appendix.

The field widths of each table are checked by `analysis/app_reference_tables.py`, which confirms that they sum to the message length (168, 424, 168, 96 and 112 bits). That check verifies the tables' internal consistency; it does not replace reading the standard.

---

## B.1 The AIS physical layer and slot

AIS transmits on two 25 kHz channels in the VHF maritime band, AIS 1 at 161.975 MHz and AIS 2 at 162.025 MHz, with long-range message 27 on channels 75 (156.775 MHz) and 76 (156.825 MHz) [ITU-M1371; ITU-M2169]. The modulation is GMSK at 9600 bit/s with the data NRZI-encoded (a 0 changes the level, a 1 keeps it) and framed by HDLC. Time is divided into frames of one minute with 2250 slots per channel, each 26.67 ms long and 256 bits.

Table B.1 shows the layout of one slot.

**Table B.1** — The 256-bit AIS slot for a one-slot message such as message 1.

| Part | Bits | Purpose |
|---|---|---|
| Ramp-up | 8 | Transmitter power rise |
| Training sequence | 24 | Alternating 0 and 1, for receiver synchronisation |
| Start flag | 8 | HDLC flag 01111110 |
| Data | 168 | The message |
| Frame check sequence | 16 | CRC-16 (HDLC form; WE14.3 checks the implementation against the value 0x906E for "123456789") |
| End flag | 8 | HDLC flag |
| Buffer | 24 | Bit stuffing, propagation distance delay, repeater delay and synchronisation jitter |
| Total | 256 | 26.67 ms at 9600 bit/s |

*[Source: ITU-M1371; bit counts checked by `analysis/app_reference_tables.py`]*

Bit stuffing inserts a 0 after five consecutive 1s between the flags so that the data never imitates a flag; the receiver removes it. The buffer leaves a guard of about 2.5 ms at the end of the slot, enough for the propagation delays within a terrestrial cell. Across EOSAT-1's footprint the arrival times of bursts sent in the same slot differ by up to 7.0 ms, so a satellite sees messages from different cells overlap (Chapter 6).

---

## B.2 AIS message 1, 2 and 3: Class A position report

Messages 1, 2 and 3 share one 168-bit layout and differ in the access scheme that sent them (scheduled, assigned, or a response to interrogation).

Table B.2 lists the fields.

**Table B.2** — Messages 1, 2 and 3.

| Field | Bits | Notes |
|---|---|---|
| Message ID | 6 | 1, 2 or 3 |
| Repeat indicator | 2 | Times the message has been repeated by a repeater station |
| User ID (MMSI) | 30 | Maritime Mobile Service Identity of the ship |
| Navigational status | 4 | Under way, at anchor, moored and so on |
| Rate of turn | 8 | Encoded rate of turn |
| Speed over ground | 10 | In 0.1 knot steps |
| Position accuracy | 1 | High or low accuracy |
| Longitude | 28 | In 1/10 000 minute (1.7 × 10⁻⁶ degree) |
| Latitude | 27 | In 1/10 000 minute |
| Course over ground | 12 | In 0.1° |
| True heading | 9 | Degrees |
| Time stamp | 6 | UTC second of the report |
| Special manoeuvre indicator | 2 | Regional use |
| Spare | 3 | |
| RAIM flag | 1 | Receiver autonomous integrity monitoring in use |
| Communication state | 19 | SOTDMA or ITDMA slot-reservation state |
| Total | 168 | |

---

## B.3 AIS message 5: static and voyage-related data

Message 5 is sent every six minutes by Class A ships and occupies two slots.

Table B.3 lists its fields.

**Table B.3** — Message 5.

| Field | Bits | Notes |
|---|---|---|
| Message ID | 6 | 5 |
| Repeat indicator | 2 | |
| User ID (MMSI) | 30 | |
| AIS version indicator | 2 | |
| IMO number | 30 | |
| Call sign | 42 | 7 six-bit characters |
| Name | 120 | 20 six-bit characters |
| Type of ship and cargo | 8 | |
| Overall dimensions and reference for position | 30 | Distances from the antenna to bow, stern, port, starboard |
| Type of position-fixing device | 4 | |
| ETA | 20 | Month, day, hour, minute |
| Maximum present static draught | 8 | In 0.1 m |
| Destination | 120 | 20 six-bit characters |
| DTE | 1 | Data terminal ready |
| Spare | 1 | |
| Total | 424 | |

---

## B.4 AIS message 18: Class B position report

Table B.4 lists the fields of message 18.

**Table B.4** — Message 18.

| Field | Bits | Notes |
|---|---|---|
| Message ID | 6 | 18 |
| Repeat indicator | 2 | |
| User ID (MMSI) | 30 | |
| Spare | 8 | Regional use |
| Speed over ground | 10 | |
| Position accuracy | 1 | |
| Longitude | 28 | |
| Latitude | 27 | |
| Course over ground | 12 | |
| True heading | 9 | |
| Time stamp | 6 | |
| Spare | 2 | |
| Class B unit, display, DSC, band, message 22 and mode flags | 6 | One bit each |
| RAIM flag | 1 | |
| Communication state selector | 1 | |
| Communication state | 19 | |
| Total | 168 | |

---

## B.5 AIS message 27: long-range position report

Message 27 is a short position report designed for reception by satellite [ITU-M2169]. At 96 bits of data it fits in a slot with room to spare, which shortens the burst and reduces collisions (Chapter 6).

Table B.5 lists the fields.

**Table B.5** — Message 27.

| Field | Bits | Notes |
|---|---|---|
| Message ID | 6 | 27 |
| Repeat indicator | 2 | |
| User ID (MMSI) | 30 | |
| Position accuracy | 1 | |
| RAIM flag | 1 | |
| Navigational status | 4 | |
| Longitude | 18 | In 1/10 minute (0.0017°) |
| Latitude | 17 | In 1/10 minute |
| Speed over ground | 6 | Knots |
| Course over ground | 9 | Degrees |
| Position latency | 1 | Whether the position is older than 5 s |
| Spare | 1 | |
| Total | 96 | |

---

## B.6 The 1090 MHz extended squitter (DF17)

The extended squitter is a 112-bit Mode S downlink frame sent at 1090 MHz with pulse-position modulation at 1 Mbit/s, after an 8 µs preamble of four pulses (Chapter 7). Each bit occupies 1 µs; a pulse in the first half is a 1 and in the second half a 0.

Table B.6 shows the frame.

**Table B.6** — DF17 frame.

| Field | Bits | Notes |
|---|---|---|
| Downlink format (DF) | 5 | 17 for ADS-B from a transponder |
| Capability (CA) | 3 | Transponder capability |
| ICAO aircraft address | 24 | Unique airframe address |
| Message (ME) | 56 | Type code (first 5 bits) and content: identification, airborne position, velocity and so on |
| Parity (PI) | 24 | CRC-24 with generator 0x1FFF409 over the first 88 bits |
| Total | 112 | 120 µs with the preamble |

*[Source: ITU-M2413; SUN2021 (cited, not adapted: CC BY-NC-SA); field sum checked by `analysis/app_reference_tables.py`]*

Positions in airborne-position messages are encoded with compact position reporting (CPR): 17-bit latitude and longitude within zones whose number depends on latitude, decoded globally from a pair of even and odd frames or locally from a reference position. Chapter 7 derives the zone structure and decodes a published example frame.

---

## B.7 GPS L1 C/A

Table B.7 collects the parameters used in Chapters 10 and 11.

**Table B.7** — GPS L1 C/A parameters used in Chapters 10 and 11.

| Quantity | Value | Basis |
|---|---|---|
| Carrier frequency | 1575.42 MHz (154 × 10.23 MHz) | [ISGPS200] |
| Chipping rate | 1.023 Mchip/s | [ISGPS200] |
| Code length and period | 1023 chips, 1.0 ms | computed |
| Chip duration and length | 0.978 µs, 293.1 m | computed |
| Main-lobe (null-to-null) bandwidth | 2.046 MHz | computed |
| Carrier cycles per chip | 1540 | computed |
| Navigation data rate | 50 bit/s | [ISGPS200] |
| Minimum received power at the Earth's surface | −158.5 dBW | [ISGPS200] |
| C/N₀ of that power into a 0 dBi antenna with a 290 K system | 45.5 dB-Hz | computed |

*[Source: ISGPS200; derived values from `analysis/app_reference_tables.py`]*

The chip length sets the delay resolution of a reflectometry receiver (Chapter 11) and the code period sets the coherent integration a receiver can use before data-bit transitions matter.
