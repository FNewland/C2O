# Chapter 10 — Storage, Files and Memory

A small spacecraft spends most of its life out of contact. EOSAT-1 sees one of its five ground stations for about a quarter of the time, and during the rest its on-board software must keep every housekeeping packet, every event and every product record until a pass comes, then hand them to the downlink at the rate the link allows. It must also look after the memories themselves: protect the boot code, let the ground read and patch the application and its tables, and keep radiation-induced bit flips from accumulating into errors that the error-correcting code can no longer fix. This chapter covers those functions from the software side: the PUS-C packet stores (service 15) and large-data transfer (service 13), file-based data management with the CCSDS File Delivery Protocol (CFDP), memory management (service 6) and the arithmetic of EDAC and scrubbing.

The operator's view of the same services (what to dump, when, at which rung) is in O1, *Spacecraft Mission Operations*, Chapters 3 and 16. The memory devices, their radiation tolerance and the EDAC hardware belong to S6, *On-board Computers and FPGAs*; the radiation environment that sets the upset rate belongs to D3, *Space Environment*. Here the question is what the software has to do with them.

## Learning outcomes

By the end of this chapter you will be able to:

1. Design packet stores (S15) and large-data transfer (S13) for a given generation rate and contact plan, and show by simulation that no data are lost.
2. Compare packet-store and file-based (CFDP) data management and choose between them for a given product.
3. Implement memory management (S6): load, dump, check, region protection and live-bound regions.
4. Size EDAC scrubbing for a given upset rate and justify the design with a probability calculation.

---

## 10.1 Memories on board

EOSAT-1's OBC carries 256 MB of EDAC-protected RAM and 2 GB of EDAC-protected flash, with a write-protected boot memory holding two copies of the boot loader (manual/04_obdh.md §2.1; `memory/memory_map.yaml`). The payload has its own 20 000 MB image memory (`payload.yaml` `total_storage_mb`), which is a different memory from the OBC's flash; the configuration notes this explicitly so that the 8 MiB science packet store in the OBC and the 20 GB image memory in the payload are not read as one store quoted twice (`mcs/pus_services.yaml`, comment on S15). Chapter 1 gives the processor and memory as the software sees them; Table 10.1 lists the memory classes and what the software keeps in each.

**Table 10.1** — Memory classes on EOSAT-1 and their software uses.

| Class | Size | Technology class | Software contents | Upset protection |
|---|---|---|---|---|
| Boot memory | 2 × 64 KiB | PROM, write-protected | boot loader, primary and backup | not writable in flight; CRC checked |
| Application images | 2 × 512 KiB | flash | images A (active) and B (upload target) | EDAC; image CRC (extension E-7) |
| Configuration store | 128 KiB | flash | parameter tables, S12/S19 definitions, OBCP store | EDAC; table CRCs |
| Packet stores | 4 + 0.5 + 8 + 0.25 MiB | flash | S15 stores 1 to 4 (HK, events, product records, alarms) | EDAC |
| Working RAM | 256 MB (scratch 256 KiB and stack/heap 128 KiB mapped for S6) | SRAM/SDRAM | variables, queues, stacks, heap | EDAC with scrubbing |
| Payload memory | 20 000 MB | payload mass memory | image products | the payload's own |

*[Source: manual/04_obdh.md §2.1; memory/memory_map.yaml; subsystems/memory_map.yaml; mcs/pus_services.yaml; subsystems/payload.yaml]*

Figure 10.1 shows the address map that the S6 service and the packet stores use. The map is declared once, in `memory/memory_map.yaml`, and the simulator, its dispatcher and the ground display all read that declaration; before it existed the map was hard-coded in three places that disagreed, with the result that writes to an unmapped address were accepted and a region the ground display called read-only was writable (defect #71 in the configuration's own history). And one region, `aocs_gains`, is a 12-octet window onto live state of the attitude control model: a write to it changes spacecraft behaviour, which §10.5.2 discusses.

![Figure 10.1](figures/out/fig_s7_10_1_memmap.png)

**Figure 10.1** — EOSAT-1 OBC address map: the S6 regions of `memory/memory_map.yaml` (read-only in grey, patchable in blue) and the packet-store and stack/heap partitions of `subsystems/memory_map.yaml` (orange), with start address and size.

*[Source: memory/memory_map.yaml; subsystems/memory_map.yaml]*

The NASA small-spacecraft survey describes the protection a small-spacecraft OBC typically uses against radiation-induced upsets in these memories: watchdogs, error-correcting codes and periodic scrubbing [SOA-2026, §8.2.1]. The software's part in each is the subject of §10.6.

---

## 10.2 Packet stores (S15)

Service 15 of ECSS-E-ST-70-41C (on-board storage and retrieval) lets the on-board software route selected telemetry packets into packet stores and lets the ground downlink their contents, by time span or by packet range, when a pass allows [ECSS-PUS]. EOSAT-1 has four stores (Table 10.2), each with a packet capacity that the simulator enforces and a byte capacity that is the size of its flash partition.

**Table 10.2** — EOSAT-1 S15 packet stores.

| Store | Content | Capacity (packets) | Partition (octets) | Policy |
|---|---|---|---|---|
| 1 HK Store | housekeeping packets | 18 000 | 4 194 304 (4 MiB) | circular: oldest overwritten |
| 2 Event Store | S5 event reports | 2 000 | 524 288 | linear: stops when full |
| 3 Science Store | 20-octet image product records | 10 000 | 8 388 608 | linear |
| 4 Alarm Store | alarm history | 500 | 262 144 | linear |

*[Source: mcs/pus_services.yaml, services.s15.stores; manual/08_fdir.md §11]*

### 10.2.1 Circular and linear stores

The two store policies answer different questions. A **circular** store always holds the most recent data, which is what an operator wants from housekeeping after a gap: if the store overflows, the oldest packets are lost and the newest kept. A **linear** store keeps the first data and stops accepting when full, which is right for events: the first event of a cascade is usually the cause and the later ones its consequences (O1 Chapter 17 makes the operational case), so losing the start of the record is worse than losing its end. A flight implementation of either needs the same four pieces of state per store: write pointer, read (downlink) pointer, fill count and an overflow counter that is itself downlinked, so that the ground can tell an empty gap from a lost one.

Two implementation details recur in reviews. The **unit of capacity** must be decided: EOSAT-1's stores have a packet count and a byte size, and whichever is reached first limits the store. For HK the packet count binds: 18 000 packets of the largest HK packet (153 octets, SID 2) take 2.63 MiB, inside the 4.00 MiB partition, and 18 000 packets of the mean size (95.4 octets) take 1.64 MiB. If the store were limited by bytes instead, it would last 5.31 h at the full HK rate instead of the 2.17 h computed below, so the packet limit gives away more than half of the partition. The configuration's comment records that the partition was enlarged from 1 MiB to 4 MiB precisely because 1 MiB could not hold 18 000 of the largest packets; a flight design would go the other way and let the byte capacity set the limit.

The second detail is the **time index**. Downlink by time span needs, for each store, a way to find the first packet at or after a given time without scanning the store. A coarse index (the address of the first packet in each minute, for example) costs a few kilobytes and turns every retrieval into a short search. It also has to survive the on-board time restarting at the epoch after a boot-loader reset (Chapter 7), which is one more reason to index by a monotonic counter as well as by time.

### 10.2.2 Store endurance

**Worked example 10.1: HK store endurance.**

*Inputs.* HK structures of `telemetry/hk_structures.yaml`: 11 SIDs with packet sizes and intervals as in Chapter 1 (SID 1, 105 octets every 1 s; SID 2, 153 octets every 4 s; and so on); with all SIDs enabled the generation is 1755.4 bit/s (NUMBERS H1a), which is 219.43 octet/s. Store 1 capacity 18 000 packets (`pus_services.yaml`). The application boot set enables SIDs 1 and 11 only (`simulation.yaml` `default_enabled_sids`). Orbital period 94.49 min (O1 NUMBER_LOG).

*Method.* The packet rate is the sum of the reciprocal intervals,

$$
\dot n = \sum_{i} \frac{1}{T_i}
$$

and the endurance of a circular store of capacity $C$ is $C / \dot n$.

*Result.* With all 11 SIDs, $\dot n = 2.3$ packet/s and the endurance is $18\,000 / 2.3 = 7826$ s, that is 2.17 h or 1.38 orbits. With the boot set, $\dot n = 1/1 + 1/30$ packet/s and the endurance is 4.84 h.

*Sanity check.* The byte route agrees: $2.3$ packet/s at a mean of 95.4 octets is 219.4 octet/s, the H1a rate. And 2.17 h is longer than one orbit, so a store that is dumped once per orbit never overflows; it is shorter than two orbits, so a gap of two orbits without contact would lose data. (NUMBERS.md gives the packet rate as 2.3083 packet/s; the sum over the eleven SIDs is exactly 2.3000, and the endurance rounds to 2.17 h with either value. The change log of this chapter records the correction.)

*[Source: analysis/ch10_store_fill.py; analysis/00_baseline_check.json (per-SID sizes)]*

### 10.2.3 Dump pacing and the rung

Playing back a store competes with real-time telemetry for the same downlink. On EOSAT-1 real-time HK goes on virtual channel 0 and playback on virtual channel 1 (`rfsim.yaml`), and both share the TM frames of the active rung. To size the playback rate the software needs the fraction of channel bits that carry packet octets. Each channel access data unit (CADU) is a 4-octet attached sync marker followed by the Reed-Solomon codeblock; EOSAT-1's 1115-octet frame is exactly five times 223 octets, so it is coded with RS(255,223) at interleave depth 5 into $1115 + 5 \times 32 = 1275$ octets, and the CADU is 1279 octets [CCSDS-131]. The frame's data field is 1107 octets (6-octet primary header and 2-octet error control field, no operational control field; NUMBERS assumption). The packet fraction is therefore

$$
\eta = \frac{1107}{1279} = 0.8655
$$

Chapter 5 and NUMBERS H1c used $\eta = (1107/1115)(223/255) = 0.8682$, which omits the sync marker; the difference is 0.31 % and changes no conclusion, but a flight budget should include the marker.

At the LOW rung (16 kbit/s) the channel carries $16\,000/8 \times 0.8655 = 1731.0$ packet octets per second. Real-time HK takes 219.4 of them, leaving 1511.6 octet/s for playback; at HIGH (128 kbit/s) 13 628.9 octet/s remain. The useful figure for operations is the **drain ratio**, the number of seconds of stored HK emptied per second of pass: 6.9 at LOW and 62.1 at HIGH. In EOSAT-1's longest pass (570 s, of which 60 s are assumed lost to acquisition and rung change), a LOW-rung dump plays back 0.62 orbits of HK. The `ttc.yaml` comment quotes 0.82 orbits in a 514 s pass; that figure was computed for the earlier, smaller HK set of 1378.5 bit/s and predates the growth of the HK structures (NUMBERS H1, open question 2 of the plan).

*[Source: analysis/ch10_store_fill.py; rfsim.yaml; subsystems/ttc.yaml; CCSDS 131.0-B-5 §4.3, §9]*

### 10.2.4 A day of passes

The endurance and the drain ratio say whether the store can keep up on average; a simulation over real contact windows says whether it keeps up in the worst gap. The contact windows come from the simulator's own SGP4 propagator and contact predictor, run read-only for 48 h from the mission epoch (`analysis/ch10_contacts.py`). With the five-station routine network it finds 103 passes in 48 h (51.5 per day), mean duration 7.5 min, maximum 9.5 min, median gap 33.3 min and maximum gap 79.3 min, reproducing O1's NUMBER_LOG exactly when gaps are measured the same way (from each pass's LOS to the next AOS, keeping positive values). Measured as true gaps in coverage, after merging passes in which two stations see the spacecraft at once, the median is 34.2 min and the maximum 78.5 min. For the two-station LEOP and commissioning network (Iqaluit and Troll) it finds 40 passes in 48 h, as O1 does, with a median gap of 84.3 min and a maximum of 146.7 min, that is 2.44 h.

The store-fill model fills store 1 at the generation rate, empties it during passes at the net playback rate of the rung (HIGH for passes whose maximum elevation is at least 10°, the ground's policy in `ttc.yaml`, otherwise LOW), assumes 60 s of each pass are lost to acquisition, and caps the content at 18 000 packets, counting anything above the cap as overwritten. Figure 10.2 shows three cases.

![Figure 10.2](figures/out/fig_s7_10_2_storefill.png)

**Figure 10.2** — Occupancy of the circular HK store over 48 h from T-0. With all SIDs enabled the routine network keeps the store below 60.9 % of its capacity; the LEOP pair Iqaluit and Troll lets it fill and overwrite during the long gaps; with only the boot set (SIDs 1 and 11) the LEOP pair peaks at 61.8 %.

*[Source: analysis/ch10_store_fill.py, ch10_contacts.py; assumptions A10.1–A10.3 in the script]*

The results are:

- routine network, all SIDs: peak 60.9 %, nothing overwritten;
- routine network, boot set: peak 27.4 %;
- LEOP network, boot set: peak 61.8 %, nothing overwritten;
- LEOP network, all SIDs: the store reaches 100 % in four of the long gaps and 4.727 h of HK are overwritten in 48 h.

#### Design-review finding S7-DR-23: the HK store cannot bridge the longest LEOP gap with all SIDs enabled

The longest gap of the Iqaluit and Troll network, 2.44 h, generates 20 240 HK packets with all SIDs enabled, more than the 18 000-packet capacity of store 1, whose endurance at that rate is 2.17 h. During LEOP the boot set alone is enabled and the store copes, but commissioning enables the subsystem SIDs one by one, and it is precisely in commissioning that the team most needs the complete record of what happened between passes. The cause lies in the configuration; the store code works as designed.

The options are **(a)** raise the packet capacity of store 1 to cover the gap with margin: 25 300 packets covers the 2.44 h gap with 25 % margin and, at the largest packet size, takes 3.69 MiB, inside the existing 4 MiB partition, so the change costs no flash; **(b)** keep the capacity and reduce the stored rate during commissioning, by storing only a subset of SIDs (S15 allows the stored set to differ from the real-time set) or by storing SID 1 at a longer interval; **(c)** accept the loss and add a third station to the commissioning network. Option (a) is the cheapest and removes the dependence on the operations plan; this volume recommends it, with (b) as the procedure if the capacity cannot change.

---

## 10.3 Large data (S13) and EOSAT-1's ground-driven blocks

Service 13 (large packet transfer) carries a data unit too large for one packet, such as an image or a memory dump, as a sequence of parts that the receiver reassembles [ECSS-PUS]. EOSAT-1 uses it for image products, which live in the payload's mass memory and are 4 MiB each in the training configuration (`payload.yaml` `image_size_mb: 4.0`, which the configuration calls a courseware abstraction about 25 times smaller than a real scene).

EOSAT-1's S13 is **ground-driven**. The ground opens a transfer with `S13_CREATE_TRANSFER`, which returns the number of 1024-octet blocks and the product's CRC-32, then requests each block with TC(13,130) carrying the transfer identifier and a 16-bit segment number; the spacecraft answers each request with one TM(13,131) packet holding the transfer identifier, the segment number and 1024 octets of data (`service_dispatch.py`, S13 handler). A completed transfer frees the product in payload memory; an aborted one leaves it on board for a later attempt, which is the "pass dropped, re-dump next orbit" case S13 exists for.

The design has one large virtue: every block the ground holds was explicitly requested and can be checked, and the ground decides which blocks to repeat. Its cost is the number of round trips.

**Worked example 10.2: S13 transfer time for one image.**

*Inputs.* Image 4 194 304 octets (4 MiB), 4096 blocks of 1024 octets. One TM(13,131) packet is $6 + 9 + 2 + 2 + 1024 + 2 = 1045$ octets (primary header, PUS-C TM secondary header with 6-octet time, transfer identifier, segment number, data, CRC). One TC(13,130) is $6 + 3 + 4 + 2 = 15$ octets, in a $5 + 15 + 2 = 22$-octet TC frame, which needs four BCH codeblocks: a CLTU of $2 + 4 \times 8 + 8 = 42$ octets. Uplink 4 kbit/s (`ttc.yaml`); downlink at HIGH, 128 kbit/s, with $\eta = 0.8655$.

*Method.* Three operating disciplines:

- *stop-and-wait*: the ground sends a request, waits for the block, then sends the next. Each block costs the CLTU time, the light time both ways (513 km), up to one CADU of latency before the block's frame starts, and the block's own transmission;
- *pipelined requests*: the ground streams requests without waiting, so the slower of the two directions sets the pace;
- *on-board streaming*: the spacecraft sends all blocks on its own, and the ground requests only the missing ones afterwards.

*Result.* One request takes 84.0 ms on the uplink; one block takes 75.5 ms on the downlink; one CADU at HIGH takes 79.9 ms. Stop-and-wait needs 994.6 s for the image, which is 2.56 mean passes of 449.1 s less the 60 s set-up. Pipelined requests need 344.1 s, uplink-limited. On-board streaming needs 309.1 s, and the bare 4 MiB at 128 kbit/s without any overhead would take 262.1 s, the figure the `ttc.yaml` comment quotes.

*Sanity check.* The three disciplines bracket the raw bound in the right order: raw 262.1 s < streamed 309.1 s < pipelined 344.1 s < stop-and-wait 994.6 s. The streamed figure exceeds the raw one by $1/\eta$ applied to the 1045-octet packets of 1024 data octets: $262.1 \times (1045/1024)/0.8655 = 309.1$ s.

*[Source: analysis/ch10_store_fill.py (S13 section); service_dispatch.py S13 handler; subsystems/payload.yaml; subsystems/ttc.yaml]*

#### Design-review finding S7-DR-24: a request per block makes an image dump a multi-pass job

With a request per block and a ground that waits for each block, one image needs 2.56 mean passes, and the tight coupling between uplink and downlink makes the transfer sensitive to any pause on either. Pipelining the requests brings the time below one mean pass but leaves the uplink as the bottleneck: the 4 kbit/s uplink spends 344 s carrying 4096 requests.

The options are **(a)** keep the ground-driven design and require the ground to pipeline requests (a ground-software change only; the spacecraft is unchanged), accepting that the uplink is busy for the whole dump; **(b)** add an on-board-driven mode in which one telecommand starts the transfer of a block range and the spacecraft streams it, with the ground re-requesting only missing blocks, the acknowledged-transfer pattern CFDP class 2 formalises (§10.4); **(c)** move image products to CFDP altogether. This volume recommends (b): it keeps the existing per-block request as the repair path, needs one new subtype, and brings the dump to 309.1 s, inside the mean pass.

---

## 10.4 Files and CFDP

Packet stores and S13 treat data as streams of packets. The alternative is to treat products as files in an on-board file system and move them with the CCSDS File Delivery Protocol [CCSDS-727]. CFDP transfers a file between two entities as a sequence of protocol data units (PDUs): directive PDUs that open, close and acknowledge a transaction (metadata, end-of-file, finished, acknowledgement, negative acknowledgement) and file-data PDUs that carry segments of the file with their offset. It defines two delivery classes. **Class 1** is unacknowledged: the sender sends metadata, file data and end-of-file and forgets; the receiver either has the file or does not. **Class 2** is acknowledged: the receiver reports missing segments with negative acknowledgements, the sender retransmits them, and the transaction closes only when the receiver confirms that the file is complete and its checksum matches.

*[Source: CCSDS 727.0-B-5, CCSDS File Delivery Protocol]*

Table 10.3 compares the two approaches for EOSAT-1's products.

**Table 10.3** — Packet stores and S13 against files and CFDP.

| Criterion | Packet stores + S13 (EOSAT-1 today) | Files + CFDP |
|---|---|---|
| Unit the ground thinks in | packets, time spans, blocks | named files |
| Completeness | ground checks sequence counts and CRCs and re-requests | class 2 closes only when the file is complete and its checksum agrees |
| Gaps across passes | ground tracks which blocks are missing | the transaction persists across passes; NAKs list the gaps |
| On-board complexity | store pointers, S13 session table | file system on flash (wear levelling, bad blocks), CFDP state machines, timers |
| Uplink of large items | many S6 MEM_LOAD commands (Chapter 11) | one file transaction, written to flash, then installed |
| Heritage in open frameworks | PUS services in many European missions | cFS CF application [CFS]; ground CFDP implementations |
| Best fit on EOSAT-1 | HK, events, alarms (streams; time-indexed) | image products and software images (named objects) |

*[Source: ECSS-E-ST-70-41C services 13 and 15; CCSDS 727.0-B-5; NASA cFS application list]*

The split in the last row is the common one: streams that are naturally indexed by time stay in packet stores, and objects that are naturally named and must arrive complete go in files. For EOSAT-1 a CFDP class 2 downlink of image products would give the on-board-driven transfer that S7-DR-24 asks for, with the gap handling already specified by the standard; the price is an on-board file system on flash, which the current OBSW does not have. Chapter 11 returns to CFDP for uplinking software images.

---

## 10.5 Memory management (S6)

Service 6 gives the ground direct access to on-board memory: load data at an address, dump a range, and check a range by computing a checksum on board [ECSS-PUS]. It is the service of last resort for software maintenance (Chapter 11) and the standard tool for diagnosing a corrupted table. EOSAT-1 implements three subtypes (`service_dispatch.py`):

- TC(6,2) MEM_LOAD: optional memory identifier (1 octet), address (4 octets), data (at most 512 octets, `limits.max_load_bytes`);
- TC(6,5) MEM_DUMP: memory identifier, address, length (2 octets), answered by TM(6,6) with the data;
- TC(6,9) MEM_CHECK: memory identifier, address, length (2 octets), answered by TM(6,10) with address, length and a CRC-16 of the range.

Every request is checked against the memory map before it is executed. An address outside every declared region is rejected with failure code 0x0001 (illegal address); a load into a read-only region with 0x0002; a load longer than the limit, or a dump or check longer than its limit, with an argument error.

### 10.5.1 The memory map as a single declaration

The configuration's own history explains why the map must be one declaration that every consumer reads (§10.1). The same principle applies to the limits, and here EOSAT-1 has not finished the job.

#### Design-review finding S7-DR-25: the S6 limits are declared twice and one cannot be expressed

Three inconsistencies sit in the S6 limits:

1. `memory/memory_map.yaml` sets `max_dump_bytes: 1024`, and its comment says that dump and check share a limit so that a CRC can always be reconstructed from a bounded number of dumps. `mcs/pus_services.yaml` declares `s6.max_dump_bytes: 4096` for the same service. A ground tool that reads the second file will build dumps that the spacecraft rejects.
2. `max_check_bytes` is 0x100000 (1 MiB), but the length field of TC(6,9) is a 16-bit unsigned integer, so no check request can exceed 65 535 octets. A check of a 512 KiB image region therefore needs at least 16 requests of 32 KiB (Chapter 11, §11.3.3).
3. The comment's stated intent (dump and check share a limit) is not what the numbers do: 1024 against 1 MiB.

The options are **(a)** make `memory/memory_map.yaml` the only declaration of the S6 limits and remove the copy in `pus_services.yaml`, set `max_check_bytes` to a value the length field can carry, and add a consistency test like those already in the simulator's content tests; **(b)** widen the length field of TC(6,5) and TC(6,9) to 32 bits, which is a change to the mission's PUS tailoring; **(c)** document the effective limits. This volume recommends (a), with (b) only if whole-region checks in one request are needed.

### 10.5.2 Live-bound regions

The region `aocs_gains` (0x20100000, 12 octets) is a window onto live model state: its three big-endian float32 fields are the per-axis control torque gains of the AOCS, and a write calls the model's setter so that the change takes effect at once (`memory/memory_map.yaml`, `binding`). Flight software commonly exposes tunable tables to S6 the same way: the table lives at a fixed address, the control task reads it every cycle, and a patch takes effect on the next cycle.

A live-bound region raises three software questions that an ordinary patch does not.

- **Atomicity.** A float32 written as four separate octets, or three gains written by one command while the control task runs, can be read half-updated. The load must be applied between control cycles, or into a shadow copy that the control task swaps in at a cycle boundary.
- **Validation.** A gain of 10.0 where 1.0 belongs is a valid float. The software should check written values against limits declared with the region (a range per field) and reject the load otherwise; S6 itself knows only addresses.
- **Read-back.** The check that a patch arrived must read the live state; a cached copy of what was written proves nothing. EOSAT-1's MEM_CHECK computes its CRC on the bytes the region reads back from the model.

**Worked example 10.3: restoring the Y-axis gain after a corruption.**

*Inputs.* Scenario 2 of the simulator (CERISE-inspired attitude fault) corrupts the Y-axis torque gain to ten times nominal (`scenarios/scenario_2_cerise_adcs_fault.yaml`: `torque_gain_y = 10`); the nominal gain is 1.0 (`aocs_basic.py` default). Region `aocs_gains` at 0x20100000, fields X, Y, Z at offsets 0, 4, 8, big-endian float32. EOSAT-1 TC packet: 6-octet primary header, 3-octet secondary header, application data, 2-octet CRC.

*Method.* Build TC(6,2) for the Y field; verify with TC(6,9) over the 12-octet region and compare the returned CRC with the CRC of the expected content, computed on the ground with the same CRC-16 (polynomial 0x1021, preset 0xFFFF).

*Result.*

- Address of the Y field: 0x20100004. Corrupted content: 0x41200000 (10.0). Correct content: 0x3F800000 (1.0).
- TC(6,2) application data: `00 20100004 3F800000` (memory identifier, address, four data octets), 9 octets; packet 20 octets; CLTU 42 octets, 84 ms at 4 kbit/s.
- TC(6,9) application data: `00 20100000 000C`.
- Expected TM(6,10) CRC with gains 1, 1, 1: 0xB0FA. The CRC with the corrupted Y gain (1, 10, 1) is 0x5BE8, so the check distinguishes the two states.

*Sanity check.* The IEEE 754 single-precision encoding of 1.0 is sign 0, biased exponent 127 (0x7F), mantissa 0, which is 0x3F800000; 10.0 is $1.25 \times 2^3$, biased exponent 130, mantissa 0x200000, which is 0x41200000. A MEM_DUMP (TC(6,5) over the region) gives the same answer field by field and is the better diagnostic before the patch, because it shows which axis is wrong; the CRC is the cheaper confirmation after it.

*[Source: analysis/ch10_edac_scrub.py (WE10.3 section); memory/memory_map.yaml; scenarios/scenario_2_cerise_adcs_fault.yaml]*

The scenario's briefing notes that the corrupted gain is invisible while the spacecraft is in SAFE, because the gain is not applied in the sun-safe mode, and appears as an over-aggressive, oscillating Y-axis response only once a control mode is active. A table-integrity check that does not depend on the table being used (a periodic MEM_CHECK of every configuration table against a ground reference, or an on-board CRC of each table compared with a stored value) would have found it in SAFE. Chapter 11 §11.5 builds that check into configuration control.

---

## 10.6 EDAC, scrubbing and upsets

### 10.6.1 What EDAC does and what it cannot do

A single-event upset (SEU) flips a bit in a memory cell. Error detection and correction (EDAC) stores each data word with check bits so that the memory controller can correct a single flipped bit and detect two. The common arrangement for a 64-bit data word is a Hamming code extended to single-error-correction, double-error-detection (SEC-DED) with 8 check bits, a 72-bit codeword; this chapter assumes that layout, since the EOSAT-1 manual says only that the memories are "EDAC protected". The ECSS handbook on radiation-effects mitigation describes EDAC and scrubbing for memories and programmable logic [ECSS-E-HB-20-40].

*[Source: ECSS-E-HB-20-40A, radiation-effects mitigation techniques]*

SEC-DED corrects every word with one upset, whenever it occurred. It fails when a word accumulates two upsets before it is corrected: the error is detected but cannot be fixed. Because correction normally happens only when a word is read, a word that is rarely read (a table read at boot, a stack area used once) can accumulate errors for months. **Scrubbing** is the software or hardware task that reads every word periodically, letting the controller correct single errors and write the corrected word back, so that the time a word can accumulate errors is bounded by the scrub period.

Three software responsibilities follow:

- run the scrub at the designed period, at low priority, across every protected region, and report its progress (EOSAT-1's `scrub_progress_pct`, 0x031A);
- count corrected errors (EOSAT-1's `seu_count`, 0x0319) and downlink the count, so that the ground can compare the upset rate with the prediction and detect a failing memory as a rising rate;
- handle the uncorrectable case: a double-error trap must not crash the system. The handler should log the address, decide by region (a code page can be reloaded from the image, a data page cannot), and escalate to FDIR when the region is critical. EOSAT-1's S19 rule 5003 starts a memory scrub (`OBC_MEMORY_SCRUB`) when the memory-error monitor on 0x031E trips.

Multiple-bit upsets, in which one particle flips two or more adjacent cells, defeat SEC-DED even with perfect scrubbing if the cells belong to one word. Memory designers therefore interleave bits so that physically adjacent cells belong to different words; the software cannot fix this, but it can detect it as an uncorrectable error rate higher than the random model predicts. S6 owns the device-level design.

### 10.6.2 The upset rate

EOSAT-1's OBDH model raises an upset with probability 0.00015 per second, 12.96 upsets per day over the 256 MB RAM (NUMBERS H5c). D1's LEO range of 1 to 10 upsets per day per gigabyte, scaled to 256 MB, gives 0.25 to 2.5 per day, so the model's rate is 5 to 52 times above it. The series baseline treats the model's rate as a training acceleration (it lets students see the counter move during a session) and this volume uses 1 upset per day for analysis (extension E-6), pending D3's environment and S6's part cross-section, which the method of ECSS-E-ST-10-12C combines into a rate [ECSS-E-10-12; ECSS-Q-60-15].

### 10.6.3 The double-upset probability

Model upsets as a Poisson process of rate $\lambda$ over the whole array, spread uniformly over its $N$ codewords. A given word then sees upsets at rate $\lambda_w = \lambda / N$. Over one scrub interval $T_s$ the number of upsets in that word is Poisson with mean

$$
\mu = \frac{\lambda\,T_s}{N}
$$

and the probability that it collects two or more is

$$
P_{\ge 2} = 1 - e^{-\mu}\,(1 + \mu) \approx \frac{\mu^{2}}{2}
$$

for small $\mu$. The expected number of uncorrectable words per interval is $N P_{\ge 2}$, and over a mission of length $L$ there are $L / T_s$ intervals, so the expected number of uncorrectable words in the mission is

$$
E_L = N\,P_{\ge 2}\,\frac{L}{T_s} \approx \frac{\lambda^{2}\,T_s\,L}{2N}
$$

The approximation shows the scaling at once: the risk grows with the square of the upset rate and linearly with the scrub period, and falls with the number of words, because a larger memory spreads the same number of upsets over more words. Solving for the scrub period that meets a target $E^{*}$ gives

$$
T_s = \frac{2\,N\,E^{*}}{\lambda^{2}\,L}
$$

**Worked example 10.4: EDAC double-upset probability between scrubs.**

*Inputs.* RAM 256 MiB of data in 64-bit words: $N = 2^{28} \times 8 / 64 = 33\,554\,432$ codewords. Upset rate $\lambda = 1$ per day over the array (E-6), and for comparison the model's training rate of 12.96 per day (H5c). Scrub period $T_s = 20$ min (the model scrubs 5 % per minute, `obdh_basic.py`). Design life $L = 3$ years (`eps.yaml`; series baseline). Target: fewer than $10^{-3}$ expected uncorrectable words over the mission [ASSUMPTION: a target chosen to illustrate the method; the mission has no stated requirement].

*Method.* §10.6.3, exact form for $P_{\ge 2}$, with the approximation as a check.

*Result.*

- At 1 upset per day: 0.01389 upsets in the whole array per scrub interval; $7.56 \times 10^{-8}$ uncorrectable words per year, a mean time between such events of $1.32 \times 10^{7}$ years; $2.27 \times 10^{-7}$ over the three-year mission. The scrub period that would just meet the $10^{-3}$ target is 1470 h, about 61 days.
- At the training rate of 12.96 per day: 0.18 upsets per interval; $1.27 \times 10^{-5}$ uncorrectable words per year (mean time between events 78 800 years); the target would be met with a scrub period of 8.75 h.
- Limiting case without any scrubbing for three years: 0.0179 expected uncorrectable words at 1 per day (probability of at least one, 0.0177), and 3.0 at the training rate (probability 0.95).

Figure 10.3 plots the expected number of uncorrectable words over the mission against the scrub period for both rates.

![Figure 10.3](figures/out/fig_s7_10_3_scrub.png)

**Figure 10.3** — Expected uncorrectable (double-upset) EDAC words over the 3-year design life against scrub period, for the analysis rate of 1 upset per day (E-6) and the simulator's training rate of 12.96 per day. The right-hand end of each line is the no-scrub limit. At EOSAT-1's 20 min scrub the expected count is $2.27 \times 10^{-7}$ at the analysis rate and $3.81 \times 10^{-5}$ at the training rate, both below a $10^{-3}$ target.

*[Source: analysis/ch10_edac_scrub.py; fig_s7_10_3_scrub.py]*

*Sanity checks.* (1) The relative error of $\mu^2/2$ against the exact form is $7.45 \times 10^{-9}$ at 1 per day, as expected for $\mu = 4.14 \times 10^{-10}$ per word and interval. (2) A Monte Carlo run at an inflated per-word mean of $\mu = 0.02$ on 4096 words over 400 intervals counts 0.802 double-upset words per interval against the closed form's 0.808. (3) The scaling law is visible in the results: the training rate is 12.96 times the analysis rate, and the yearly risk rises by a factor of 168.0, which is $12.96^2$, from $7.56 \times 10^{-8}$ to $1.27 \times 10^{-5}$.

With 256 MB and a LEO upset rate, random double upsets in one word are so rare that scrubbing is barely needed for the RAM's own sake; the target would still be met with a scrub period 4410 times longer than 20 min (3.64 decades of margin), and even no scrubbing at all would leave a 1.8 % chance of one uncorrectable word in three years. The reasons to scrub anyway are the cases the random model leaves out: rarely read regions in which errors would sit undetected, multiple-bit upsets, and the need to measure the upset rate. The scrub costs little: reading 256 MiB in 20 min is 0.2133 MiB/s, 27 962 words per second, about 0.35 % of an 80 MHz processor if each word costs 10 cycles [ASSUMPTION]. For comparison, a scrub as short as 1 min would be needed only if the upset rate reached 297 per day for the same target, three hundred times the analysis rate.

The flash memories have different dominant failure modes (wear, read disturb and total-dose effects on the control circuitry), whose data come from the device and which S6 covers. The software's job for flash is the same three items (scrub or re-read periodically, count corrections, handle the uncorrectable case) with periods set by the device's own data.

---

## Summary

| Topic | Key point |
|---|---|
| Memories | Boot PROM 2 × 64 KiB, images 2 × 512 KiB, config 128 KiB, four S15 partitions, 256 MB RAM, 2 GB flash; payload's 20 000 MB is a separate memory; the map is one declaration (defect #71 history) |
| S15 stores | HK circular (newest kept), events linear (first kept); capacity by packets or bytes, whichever binds; HK endurance 2.17 h (1.38 orbits) with all SIDs, 4.84 h with the boot set |
| Playback | Packet fraction $\eta$ = 1107/1279 = 0.8655 including the ASM; net playback 1511.6 octet/s at LOW, 13 628.9 at HIGH; drain ratio 6.9 and 62.1 |
| Store fill | Routine network peaks at 60.9 %; S7-DR-23: with all SIDs, the LEOP pair's 2.44 h gap overwrites the store (4.727 h of HK lost in 48 h); 25 300 packets fit in the existing partition |
| S13 | Ground-driven per-block requests: 994.6 s stop-and-wait (2.56 mean passes), 344.1 s pipelined, 309.1 s if the spacecraft streams; S7-DR-24 recommends an on-board-driven mode |
| CFDP | Class 1 unacknowledged, class 2 with NAKs and checksum; files suit named objects (images, software), packet stores suit time-indexed streams |
| S6 | Load ≤ 512 octets, dump and check with 16-bit length; S7-DR-25: limits declared twice (1024 vs 4096) and a 1 MiB check limit the length field cannot carry |
| Live regions | `aocs_gains` writes take effect at once; need atomic update, value limits and read-back of live state; Y-gain fix: `00 20100004 3F800000`, CRC 0xB0FA expected |
| EDAC | $E_L \approx \lambda^2 T_s L / 2N$; at 1 upset/day and 20 min scrub, $7.56 \times 10^{-8}$ uncorrectable words per year; scrub needed for rarely read regions, multiple-bit upsets and rate measurement |

---

## Problems

1. **Store sizing.** Size store 1 so that it bridges the longest gap of the Iqaluit and Troll network with all SIDs enabled and 25 % margin. Give the capacity in packets and the worst-case partition size in MiB. Does it fit the existing partition?

2. **Dump at LOW instead of HIGH.** A full HK store (18 000 packets of the mean size) must be dumped. How long does the dump take at the LOW and at the HIGH rung, with real-time HK still flowing? How many of the longest passes (570 s, 60 s set-up) does the LOW dump need? Link your answer to O1's rung policy.

3. **CFDP class 1 or class 2.** For a 4 MiB image downlinked at HIGH over a link with a frame loss rate of $10^{-3}$, estimate the expected number of lost 1024-octet file-data segments in one transfer if each segment travels in one frame. Which CFDP class would you use, and what does the other class leave to the ground?

4. **Tied limits.** The comment in `memory/memory_map.yaml` says that dump and check limits were tied so that a CRC can always be reconstructed from a bounded number of dumps. Explain what goes wrong for a ground tool when the check limit is far larger than the dump limit, and propose consistent values for EOSAT-1.

5. **Scrub period.** Keeping the target of fewer than $10^{-3}$ uncorrectable words in three years, what upset rate would require a 1 min scrub? How does the answer change if the array were 1 GiB?

6. **Read-back of a live region.** Design the verification of a patch to a live-bound table of 64 float32 values: state what is read back, when, how a half-applied update is detected, and what the software does if the read-back disagrees.

7. **S13 stop-and-wait.** Using the figures of WE10.2, how many mean passes does a stop-and-wait S13 transfer of a 4 MiB image take? If the 60 s set-up per pass were halved, how much would the answer change?

8. **Events in a linear store.** The event store holds 2000 packets and stops when full. During a cascade the S5 service raises 12 events per second for 3 min. What fraction of the store does the cascade consume, and what should the software do with events that arrive once the store is full?

## Answers

- **1.** 20 240 packets for the 2.44 h gap; 25 300 packets with 25 % margin; 3.69 MiB at the largest packet size, inside the 4 MiB partition.
- **2.** The full store is 1.64 MiB. LOW: 1136 s, 2.23 of the longest passes; HIGH: 126 s.
- **3.** About 4096 × 10⁻³ ≈ 4 segments per transfer. Class 2 retransmits them automatically; class 1 delivers an incomplete file and leaves the repair to a new transfer or to S13 block requests.
- **4.** With a large check limit and a small dump limit, a CRC mismatch over one check range cannot be localised from one dump: the ground needs many dumps (1 MiB / 1 KiB = 1024 for EOSAT-1's present values, S7-DR-25) to rebuild the CRC and find the bad octets, and the 16-bit length field of TC[6,9] cannot express the 1 MiB limit at all. Consistent values: a check limit equal to a small multiple of the dump limit and within 65 535 octets, for example 4096-octet dumps and 16 384-octet checks, declared once in `memory_map.yaml`.
- **5.** About 297 upsets per day for 256 MiB. For 1 GiB, $N$ is four times larger and the rate scales as $\sqrt{N}$: about 594 per day.
- **6.** Load the 64 values into a shadow buffer while the live table stays in use; read the shadow back with TC[6,5] or check it with TC[6,9] against a CRC computed on the ground; swap shadow and live atomically between control cycles with one command; read back the live table on the next cycle and compare. A half-applied update is detected by a version word or CRC written last and checked before the swap. On disagreement the software refuses the swap (or reverts to the previous table), reports a failure in S1 and an event, and leaves the old gains in use.
- **7.** 2.56 mean passes; with a 30 s set-up, $994.6 / (449.1 - 30) = 2.37$ passes.
- **8.** 2160 events, more than the 2000-packet store: the store fills after 166.7 s. The first 2000 are kept; later events should increment an overflow counter that is downlinked, and alarm-class events should also go to the separate alarm store.

---

## References

- [ECSS-PUS] ECSS, *Space engineering — Telemetry and telecommand packet utilization* (ECSS-E-ST-70-41C), 15 April 2016, services 6, 13 and 15. https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/
- [CCSDS-727] CCSDS, *CCSDS File Delivery Protocol (CFDP)* (CCSDS 727.0-B-5), Blue Book, Issue 5, July 2020, Editorial Change 1 September 2024. https://ccsds.org/Pubs/727x0b5e1.pdf
- [CCSDS-131] CCSDS, *TM Synchronization and Channel Coding* (CCSDS 131.0-B-5), Blue Book, Issue 5, September 2023, §4.3 (Reed-Solomon) and §9 (ASM). https://ccsds.org/Pubs/131x0b5.pdf
- [ECSS-E-HB-20-40] ECSS, *Engineering techniques for radiation effects mitigation in ASICs and FPGAs handbook* (ECSS-E-HB-20-40A), 11 October 2023. https://ecss.nl/home/ecss-e-hb-20-40a-engineering-techniques-for-radiation-effects-mitigation-in-asics-and-fpgas-handbook/
- [ECSS-E-10-12] ECSS, *Methods for the calculation of radiation received and its effects, and a policy for design margins* (ECSS-E-ST-10-12C), 15 November 2008, Corr.1 22 February 2017. https://ecss.nl/standard/ecss-e-st-10-12c-methods-for-the-calculation-of-radiation-received-and-its-effects-and-a-policy-for-design-margins/
- [ECSS-Q-60-15] ECSS, *Radiation hardness assurance* (ECSS-Q-ST-60-15C Rev.1), 20 March 2025. https://ecss.nl/standard/ecss-q-st-60-15c-rev-1-radiation-hardness-assurance-20-march-2025/
- [SOA-2026] Yost, B. D. et al., *State-of-the-Art Small Spacecraft Technology* (NASA/TP−20260003140), NASA Ames Research Center, 2026, Ch. 8 §8.2.1. https://www.nasa.gov/wp-content/uploads/2026/05/soa-2026.pdf
- [CFS] NASA GSFC, *core Flight System (cFS)* bundle repository (CF application). https://github.com/nasa/cFS
- EOSAT-1 configuration: `sim/configs/eosat1/` (mcs/pus_services.yaml, memory/memory_map.yaml, subsystems/memory_map.yaml, subsystems/payload.yaml, subsystems/ttc.yaml, rfsim.yaml, orbit.yaml, scenarios/scenario_2_cerise_adcs_fault.yaml); simulator source `service_dispatch.py`, `memory_map.py`, `models/obdh_basic.py`; O1 NUMBER_LOG.
- Within the series: D1, *Concurrent Spacecraft Design*, Chapter 12; D3, *Space Environment*; S6, *On-board Computers and FPGAs*; O1, *Spacecraft Mission Operations*, Chapters 3, 16 and 17.
