# Chapter 11 — Software Maintenance in Flight

The flight software that leaves the ground is never the last version. Defects turn up that no test found, the spacecraft ages and its subsystems drift out of the envelope the software was tuned for, operators discover that a procedure would be safer as on-board logic, and a mission extension asks for functions nobody planned. Changing software on a spacecraft is a small engineering project carried out over a radio link of a few kilobits per second, with no physical access and with the spacecraft's survival depending on the software being changed. This chapter treats it as such: what kinds of change exist, how a change travels from the build machine to the running image, how long that takes on EOSAT-1, how images are managed so that a bad upload cannot strand the spacecraft, and how the ground keeps an exact record of what is flying.

The process standard behind all of it is ECSS-E-ST-40C Rev.1, whose software maintenance process covers problem analysis, modification implementation, review and acceptance, and migration [ECSS-E-40]; Chapter 2 introduced it. The operator's side (the cards that load and activate a patch) belongs to O1, *Spacecraft Mission Operations*. Here the subject is the mechanism and its numbers.

## Learning outcomes

By the end of this chapter you will be able to:

1. Plan an in-flight software update from build to activation, with a verification at each step.
2. Compute the uplink time and the number of passes for a patch or a full image under different uplink disciplines.
3. Design an image-management scheme with two images, an integrity check, a selection command and a fallback.
4. Control in-flight changes under configuration management with an exact ground reference copy.

---

## 11.1 Why spacecraft software changes after launch

Flight-software changes after launch fall into four groups.

**Corrective changes** remove defects. The best-known case is Mars Pathfinder in 1997: after landing, the spacecraft suffered repeated system resets, which the team traced on a ground replica to a priority inversion between tasks sharing a mutex under VxWorks. The fix was to enable priority inheritance on that mutex, and it was made by an uplinked change to the flight software [PATHFINDER]. Chapter 3 analyses the inversion itself; for this chapter the point is that the mission could only be recovered because the software could be changed in flight and because the team had a ground replica on which to reproduce the problem and test the fix.

*[Source: Jones, "What really happened on Mars?" (1997), reporting G. Reeves of JPL]*

**Adaptive changes** follow the spacecraft as it ages. A wheel fails and the attitude control must run on three; a battery loses capacity and the load-shed thresholds must move; a star tracker develops a hot pixel and its acceptance logic must change. EOSAT-1's design allows the smallest adaptive changes without new code at all: S20 parameter management, S12 limit changes and the live-bound gain table of Chapter 10 §10.5.2.

**Perfective changes** add or improve functions. ESA's OPS-SAT, launched in December 2019, was built expressly as an in-orbit laboratory in which outside experimenters uploaded and ran new software and reconfigured the on-board FPGA, so that in-flight change was its purpose [OPSSAT].

**Preventive changes** remove a risk before it causes a fault, for example by tightening a monitor whose limit was set too generously before launch.

*[Source: ESA, "OPS-SAT in orbit, a stepping stone to smarter space operations" (2019)]*

The four groups differ in urgency and share one mechanism. Every one of them needs the same chain: change control on the ground, a build that can be reproduced, an upload that arrives complete, a check that what is on board equals what the ground built, an activation that can be undone, and a record. NASA GSFC's GOLD rules include flight-software maintenance among the design rules for flight systems [GOLD], and the SOHO investigation shows the cost of skipping the chain: modified command sequences that had not been reviewed and validated in the usual way contributed to the loss of attitude control and, for a time, of the spacecraft [SOHO].

---

## 11.2 Kinds of change: parameters, tables, patches, images

Changes differ greatly in size and risk, and the on-board software should offer a mechanism matched to each. Table 11.1 lists them for EOSAT-1 from the smallest to the largest.

**Table 11.1** — Kinds of in-flight change on EOSAT-1, from smallest to largest.

| Kind | Mechanism | Typical size | Takes effect | Reversible by | Risk |
|---|---|---|---|---|---|
| Parameter | S20 set parameter (`SET_PARAM`) | a few octets | immediately | setting the old value | low; limited to declared parameters |
| Monitoring and autonomy | S12 add/modify definition; S19 enable/disable; S18 load OBCP | tens to hundreds of octets | immediately or on activation | the previous definition | medium: changes autonomous behaviour (Chapters 8, 9) |
| Table in memory | S6 MEM_LOAD into `config` or a live-bound region | octets to kilobytes | immediately (live) or on next read | reloading the old table | medium: no type checking in S6 |
| Code patch | S6 MEM_LOAD of replacement code into the running image | hundreds of octets to kilobytes | when the patched code next runs, or after a reboot | the saved original octets | high: running code is modified |
| Full image | S6 MEM_LOAD (or CFDP) into the inactive image, then select and reboot | 512 KiB | after reboot | selecting the previous image | high but contained: the old image stays intact |

*[Source: mcs/pus_services.yaml; memory/memory_map.yaml; manual/08_fdir.md §6–§7, §10; service_dispatch.py]*

The table suggests changing the least that solves the problem: a limit change is preferable to a patch, and a patch to a new image, because the smaller change has fewer ways to go wrong and is easier to verify. For code the opposite caution applies: patching the running image in place is the riskiest of all, because a partially loaded patch can be executed before it is complete. Flight designs therefore either patch only code that is not running (a function that is disabled while the patch is loaded and enabled afterwards) or load a complete new image into the inactive slot and switch to it with a reboot. EOSAT-1's map, with `app_a` active and `app_b` described as the redundant image and upload target, is built for the second approach (`memory/memory_map.yaml`).

---

## 11.3 The upload chain

Figure 11.1 shows the chain for a full image, with the check at each step. Each check has a pass/fail outcome, and a failure sends the chain back one step; the running image A is untouched until the last two steps.

![Figure 11.1](figures/out/fig_s7_11_1_chain.png)

**Figure 11.1** — The EOSAT-1 software upload chain from build to activation. The dashed line separates the configuration-controlled ground steps from the spacecraft steps; each box below a step names its check.

*[Source: memory/memory_map.yaml; service_dispatch.py (TC(6,2), TC(6,9)); extension E-7]*

### 11.3.1 Segmenting into MEM_LOAD commands

An EOSAT-1 MEM_LOAD carries at most 512 data octets (`limits.max_load_bytes`). Its application data are a memory identifier (1 octet), a 32-bit address and the data. Wrapped in a TC packet (6-octet primary header, 3-octet PUS-C secondary header as tailored for EOSAT-1, 2-octet CRC), then in a TC transfer frame (5-octet primary header and 2-octet frame error control field [CCSDS-232]) and finally in a communications link transmission unit (CLTU: a 2-octet start sequence, the frame cut into 7-octet pieces each extended to an 8-octet BCH codeblock, and an 8-octet tail sequence [CCSDS-231]), a load of $L$ data octets becomes

$$
n_{\mathrm{CLTU}}(L) = 2 + 8\left\lceil \frac{5 + 11 + 5 + L + 2}{7} \right\rceil + 8
$$

octets on the uplink, where 11 is the TC packet overhead and the second 5 the MEM_LOAD header. For $L = 512$ the packet is 528 octets, the frame 535 and the CLTU 626 (NUMBERS H4b). The simulator's own encoder agrees: `build_tc_packet` produces a 528-octet packet and `encode_cltu` a 626-octet CLTU for the same load.

The TC frame cannot exceed 1024 octets [CCSDS-232], so a single MEM_LOAD could carry at most $1024 - 5 - 2 - 11 - 5 = 1001$ data octets. The BCH segmentation adds a subtlety: the frame is cut into 7-octet pieces, so a frame whose length is a multiple of 7 wastes no fill octets. The data length that gives the best ratio of image octets to CLTU octets within one frame is 999 octets (a 1022-octet frame, exactly 146 codeblocks), with an efficiency of 0.848 against 0.818 at EOSAT-1's 512 octets and 0.844 at 1001.

### 11.3.2 Reliable uplink with COP-1

A thousand telecommands in a row cannot be sent blind: any lost frame leaves a hole in the image. Two mechanisms provide reliability. At the link layer, the Communications Operation Procedure COP-1 runs FOP-1 on the ground and FARM-1 on board: frames on the sequence-controlled (AD) service carry a sequence number, FARM-1 accepts them in order within a sliding window, and the command link control word (CLCW), returned in the operational control field of every TM frame, reports the next expected sequence number and the retransmit, wait and lockout flags, from which FOP-1 retransmits what was lost [CCSDS-232.1]. At the application layer, PUS service 1 reports the acceptance of each telecommand. Chapter 5 described both.

*[Source: CCSDS 232.1-B-2, COP-1; CCSDS 232.0-B-4, TC Space Data Link Protocol]*

The two give two disciplines for a bulk upload:

- **streamed**: the ground keeps the FARM-1 window full with AD frames and relies on the CLCW to retransmit losses. With a window large enough to cover the round trip, the uplink never idles and the time is set by the line rate;
- **stop-and-wait**: the ground sends each MEM_LOAD only after the TM(1,1) acceptance report of the previous one has arrived. This needs no CLCW, but each telecommand then waits for the on-board processing cycle (EOSAT-1 processes telecommands in its 1 Hz cycle) and for the TM frame that carries the report.

On EOSAT-1 the choice is not free. The TM frames are assumed to carry no operational control field (NUMBERS, assumptions in force), so there is no CLCW and the streamed discipline is not available without changing the frame format; adding the CLCW reduces the frame data field from 1107 to 1103 octets and raises the HK channel rate of NUMBERS H1c by 0.4 %. Stop-and-wait works with the current configuration.

### 11.3.3 Check, compare, activate

Once the image is loaded, the ground must establish that the on-board octets equal the ground's reference copy before anything is switched. There are two ways.

- **Dump and compare**: read the image back with MEM_DUMP and compare octet by octet on the ground. This is exact but slow: at EOSAT-1's 1024-octet dump limit the 512 KiB image takes 512 TM(6,6) packets, 309.7 s of LOW-rung downlink or 38.7 s at HIGH.
- **Check and compare**: ask the spacecraft for a checksum with MEM_CHECK and compare it with the checksum of the reference copy. This costs one telecommand and one short report per range. EOSAT-1's MEM_CHECK returns a CRC-16, and its 16-bit length field limits one check to 65 535 octets, so the image needs at least 16 checks of 32 KiB (finding S7-DR-25, Chapter 10).

A CRC-16 passes a random corruption with probability $2^{-16} = 1.53 \times 10^{-5}$; a CRC-32 with $2^{-32} = 2.33 \times 10^{-10}$. Sixteen independent CRC-16 checks over sixteen slices locate a corruption to a 32 KiB slice, which is useful, but each slice still has a $1.53 \times 10^{-5}$ chance of passing a random corruption, so the image as a whole is protected no better than by a single CRC-16. For a software image that will be booted, this volume uses a CRC-32 computed by the boot loader over the whole image (extension E-7, §11.4) in addition to the S6 checks that verify the upload.

Activation is the step that changes what the spacecraft runs, and it must be protected against being sent by mistake. ECSS-E-ST-70-11C Rev.1 sets operability requirements for commands whose inadvertent execution could endanger the mission [ECSS-E-70-11]; the common implementation is a two-step critical command, in which an "arm" telecommand enables a "fire" telecommand for a short time and any other command disarms it. EOSAT-1's proposed `OBC_SELECT_IMAGE` [EXTENSION] is critical in this sense (E-7). Separating the load from the execution has a second benefit: the load can take several passes and be checked at leisure, while the execution is one deliberate decision taken on a pass with good telemetry.

#### Design-review finding S7-DR-26: the image integrity check is a CRC-16 over at most 64 KiB

The only on-board integrity check available to the ground for an uploaded image is MEM_CHECK, which computes a CRC-16 over at most 65 535 octets per request. For a 512 KiB image this gives a per-slice probability of $1.53 \times 10^{-5}$ of missing a random corruption, and requires 16 requests whose results the ground must combine. The boot loader's own check is described only as "verifying the image CRC" (`boot_state = 1`), with no algorithm given (manual/04_obdh.md §3).

The options are **(a)** adopt extension E-7: a CRC-32 over each image region, stored in the region's last four octets and checked by the boot loader before every boot, with MEM_CHECK kept for upload verification; **(b)** add a MEM_CHECK subtype that returns a CRC-32 over a 32-bit length, which also resolves the length limit of S7-DR-25; **(c)** rely on dump-and-compare for every upload. This volume recommends (a) and (b) together: the boot-time CRC-32 protects every boot, and the CRC-32 check lets the ground verify an upload with one request.

---

## 11.4 Image management

Image management is the part of the boot loader and OBSW that decides which image runs. Its requirements are simple to state:

1. there are always at least two images on board, one of them known to work;
2. a new image is loaded only into the slot that is not running;
3. the boot loader checks the integrity of an image before it executes it;
4. the ground selects which image boots, with a protected command;
5. if the selected image fails its check, or fails repeatedly after booting, the boot loader falls back to the other image without ground action;
6. if both images fail, the boot loader stays in control, beacons its state and accepts a restricted command set from which the ground can recover;
7. the boot loader itself is never patched in flight.

EOSAT-1 meets requirement 7 by construction: the boot ROM and its backup are read-only in the memory map. It meets requirement 6 only in part. The boot loader beacons from its own APID and accepts a restricted command set (manual/04_obdh.md §3.2), but that set contains no S6 service, so a boot loader with two bad images cannot be given a good one (finding S7-DR-27 below). The configuration also has the two slots and a boot state that verifies a CRC. It lacks a command that selects image B and a fallback rule, which extension E-7 proposes and Figure 11.2 draws.

![Figure 11.2](figures/out/fig_s7_11_2_images.png)

**Figure 11.2** — Boot-time image selection with CRC fallback (extension E-7). The boot loader verifies the selected image; if it fails, it verifies the other image and raises an event; if both fail it stays in the boot loader with `boot_state = 3`. Three consecutive watchdog resets also return control to the boot loader.

*[Source: manual/04_obdh.md §3 (boot_state 0–3, auto-boot after 10 s, three-reset rule); extension E-7]*

#### Design-review finding S7-DR-27: the boot loader cannot receive a new image

The OBDH manual's crash-recovery workflow ends with the ground uploading a software patch while the OBC sits in the boot loader and then commanding `OBC_BOOT_APP` (manual/04_obdh.md §3.4), and the comment in `memory/memory_map.yaml` says that the boot-loader recovery procedures use the catalogued MEM_LOAD format. The boot-loader command restriction, however, admits only S17.1, S9.128, five S3 subtypes for the beacon, S20.1 and S20.3, and thirteen S8 functions (OBC maintenance, power lines, transmitter, antenna and mission phase); every other telecommand, S6 included, is rejected at acceptance with failure code 0x0006 (manual §3.2; simulator `engine.py`, boot-loader gate). If both images are corrupt, or the only good image is the one that fails, the spacecraft therefore cannot be recovered by upload: the boot loader is alive and commandable but cannot write either image slot.

The options are **(a)** admit TC(6,2), TC(6,5) and TC(6,9) in the boot loader, restricted to the `app_a`, `app_b` and `config` regions and to the boot loader's own APID, so that the recovery the manual describes becomes possible; **(b)** admit them only after an arm command, which limits exposure to a mistaken or hostile load (Chapter 16) at the cost of one more step in an emergency; **(c)** keep the restriction and rely on the two-image discipline of this section never to leave both images bad, documenting that a double image failure ends the mission. This volume recommends (a) with the arm step of (b) for the image regions: the boot loader is the spacecraft's last line of recovery and must be able to receive what it needs to recover.

Three design choices deserve comment.

**Where the selection lives.** The selection must survive a reset and must not be in the image it selects. EOSAT-1's natural home is the configuration store (`config`, 0x00200000), which the boot loader can read. The selection should be written with its complement (a pair of words that must be bitwise inverse) so that a corrupted selection is detected and replaced by the default rather than interpreted.

**When to fall back.** A CRC catches a corrupted image but not a correct image of bad software. The second line of defence is the consecutive-reset counter of Chapter 9 (finding S7-DR-04): an image that causes repeated watchdog resets is abandoned. Combining the two, the boot loader boots the selected image while it passes its CRC and has caused fewer than two consecutive resets, then the other image under the same conditions, then stays in the boot loader. Chapter 9, Problem 8, computes the timelines: with a 30 s watchdog and a 10 s auto-boot, an image that hangs at once is abandoned after 80 s and the spacecraft runs the other image.

**When the new image becomes the default.** A new image should run for a probation period under ground watch before it becomes the default, and the old image should not be overwritten until the new one has proved itself across all modes it must support. Until then, a reset returns the spacecraft to the old image. This is the in-flight equivalent of a staged rollout and costs nothing but discipline.

---

## 11.5 Ground reference and configuration control

The ground must always know exactly what is in every on-board memory, octet for octet. That requires a **ground reference copy**: a configuration-controlled model of each memory region (both images, the configuration store, the OBCP store, the S12 and S19 tables) that is updated only by the same change that updates the spacecraft, and against which every on-board checksum is compared. The configuration-management practices of Chapter 2 §2.6 carry over: each image is a configuration item with a version identifier (EOSAT-1 downlinks it as `sw_version`, 0x030B), built from a tagged source revision with a recorded tool chain so that it can be rebuilt bit for bit, and released only through the change board.

In flight the reference copy has three uses:

- **Verification of each change.** After every load, the on-board checksum of the affected region is compared with the reference copy's.
- **Periodic audit.** All protected regions are checked against the reference copy on a schedule, independent of any change. Chapter 10's worked example 10.3 shows why: a corrupted gain table was invisible while the spacecraft was in SAFE, and a periodic table check would have found it before the next control mode exposed it.
- **Recovery.** When a region is found corrupted, the reference copy is what the ground reloads.

The reference copy is only as good as the discipline that keeps it. Every path that changes on-board memory must update it: S6 loads, S20 parameter writes that persist to the configuration store, S12, S19 and S18 table changes, and the autonomous changes the spacecraft makes itself, such as a parameter written by an FDIR action. The last group is the easiest to miss; an FDIR action that changes a stored threshold must raise an event that the ground uses to update its copy. The single-source database approach of Chapter 6 §6.7 helps, because the reference copies of the tables can be generated from the same source as the flight tables.

### 11.5.1 Worked example 11.1: patch procedure as an operations card skeleton

**Inputs.** A new application image built and released as version 0x030C [illustrative; the flying image reports 0x030B]; reference CRC-32 and the 16 CRC-16 values of its 32 KiB slices computed on the ground; target `app_b` (0x00180000, 512 KiB); `OBC_SELECT_IMAGE` per E-7 [EXTENSION]; stop-and-wait uplink. Prerequisites from O1's card rules: a pass plan, a GO from the flight director, the spacecraft in NOMINAL with no open anomaly.

**Method.** Order the steps so that nothing on the running image changes until the last two steps, and give each step its verification and its abort action.

**Result.**

| Step | Action | Verification | If it fails |
|---|---|---|---|
| 1 | Confirm `sw_version` = 0x030B and image A running (`sw_image` = 1) | beacon and HK | stop; reconcile reference copy |
| 2 | MEM_CHECK the 16 slices of `app_b`; record the CRCs as "before" | TM(6,10) received | stop; S6 not available |
| 3 | Load slices 1 to 16 of the new image into `app_b` with TC(6,2), 512 octets each, 64 per slice | TM(1,1) and TM(1,7) per command | resume from the last accepted command on the next pass |
| 4 | After each slice: MEM_CHECK the slice and compare with the reference CRC | equal | reload that slice |
| 5 | After all slices: MEM_CHECK all 16 slices once more on a later pass | all equal | reload mismatching slices |
| 6 | Arm and execute `OBC_SELECT_IMAGE` (image B) [EXTENSION] | event reports selection B | do not reboot |
| 7 | `OBC_REBOOT` on a pass with at least 5 min of contact remaining | beacon from APID 2, then `boot_state` 1, then 2 | if `boot_state` = 3 or the boot loader falls back to A: stay on A, analyse |
| 8 | Confirm `sw_version` = 0x030C, POST passed, HK nominal; set time (the OBC clock restarted at the epoch, Chapter 7) | HK, events | `OBC_SELECT_IMAGE` A and reboot |
| 9 | Probation: run B through every mode over the following days; A remains intact | trend review | revert to A |
| 10 | Update the ground reference copy and the as-flown record | change board closes the change | not applicable |

**Sanity check.** At no step before 6 is anything changed that the running software uses, and after step 6 a single command (select A, reboot) restores the previous state. Steps 3 to 5 can span any number of passes because nothing depends on their timing, which is how worked example 11.3 below spreads the upload.

---

## 11.6 How long does an upload take?

### 11.6.1 Worked example 11.2: full image at line rate

**Inputs.** Image region 524 288 octets (`app_b.size = 0x80000`); 512 data octets per MEM_LOAD (`limits.max_load_bytes`); uplink 4000 bit/s (`ttc.yaml` `tc_uplink_rate_bps`); CLTU structure per §11.3.1.

**Method.** Number of loads $n = 524\,288 / 512$; time $t = n\,n_{\mathrm{CLTU}}(512) \times 8 / 4000$, streamed with no retransmission and no idle time between CLTUs.

**Result.** $n = 1024$ telecommands (H4a); each CLTU is 626 octets (H4b); the streamed upload takes 1282.0 s (H4c).

**Sanity check.** The raw image at line rate would take $524\,288 \times 8 / 4000 = 1048.6$ s; the protocol overhead factor is $1282.0 / 1048.6 = 1.223$, the reciprocal of the 0.818 efficiency of §11.3.1. NUMBERS H4c expressed the result as 2.49 passes of 514 s, the maximum pass quoted in a `ttc.yaml` comment. The propagator gives a maximum pass of 570 s (9.5 min, as in O1's NUMBER_LOG), so a streamed upload would fit in 2.25 of the longest passes, and in practice no sequence of passes is made only of the longest ones.

### 11.6.2 Worked example 11.3: realistic upload with real passes

**Inputs.** As WE11.2, plus: the contact windows of the routine five-station network and of the LEOP pair Iqaluit and Troll for 48 h from the mission epoch (`analysis/ch10_contacts.py`; 103 and 40 passes); 60 s of each pass lost to acquisition and the first commands [ASSUMPTION A11.1]; every pass usable for uplink [ASSUMPTION A11.2: uplink is not rung-gated]. For stop-and-wait, each telecommand also waits up to one 1 s on-board cycle, one LOW-rung CADU (1279 octets at 16 kbit/s, 639.5 ms) for the TM(1,1) to come down, and the light time both ways.

**Method.** Compute the total uplink time for each discipline, then walk the pass list from the epoch, using the usable part of each pass, until the total is reached (`analysis/ch11_patch_uplink.py`).

**Result.** Table 11.2.

**Table 11.2** — Time to upload a 512 KiB image to EOSAT-1 with 512-octet MEM_LOADs.

| Discipline | Uplink time | Passes needed, routine network | Elapsed from epoch, routine | Passes needed, LEOP pair | Elapsed, LEOP pair |
|---|---|---|---|---|---|
| Streamed (COP-1 window open) | 1282.0 s | 4 | 1.29 h | 3 | 1.90 h |
| Stop-and-wait on TM(1,1) | 2964.4 s (2.895 s per command) | 9 | 2.82 h | 7 | 5.93 h |

*[Source: analysis/ch11_patch_uplink.py; ch10_contacts.json]*

**Sanity check.** Stop-and-wait costs $2.895 - 1.252 = 1.643$ s per command more than streaming, which is the 1 s cycle plus 0.640 s of CADU and 3.4 ms of light time; over 1024 commands that is 1682.4 s, the difference between the two totals. The LEOP pair needs fewer passes than the routine network for the streamed upload only because the first passes of the routine network after the epoch happen to be short ones; the elapsed time, which is what matters, is shorter with five stations in both disciplines.

The table shows why the discipline matters more than the segment size. Stop-and-wait more than doubles the upload time, because on EOSAT-1 the 1 s processing cycle and the TM frame latency are comparable to the 1.25 s each CLTU takes. Figure 11.3 shows the same effect across segment sizes.

![Figure 11.3](figures/out/fig_s7_11_3_segment.png)

**Figure 11.3** — Time to load a 512 KiB image against the MEM_LOAD data length, streamed and stop-and-wait. Streaming approaches the line-rate bound as the segment grows; stop-and-wait pays a fixed cost per command and so falls steeply with segment size. EOSAT-1's 512-octet limit is marked.

*[Source: analysis/ch11_patch_uplink.py (model imported by fig_s7_11_3_segment.py)]*

At 16 octets per command the streamed upload would take 3801.1 s and stop-and-wait 57 636.4 s; at 64 octets 1867.8 s and 15 326.6 s; at 256 octets 1351.7 s and 4716.4 s; at the frame maximum of 1001 octets 1242.4 s and 2103.3 s. Raising EOSAT-1's limit from 512 to 999 octets would cut the streamed upload to 1236.5 s, a 3.5 % gain, and the stop-and-wait upload by 29.2 %, because it halves the number of commands. The larger segment has a cost: a lost frame then wastes twice as many octets, and the on-board software needs a larger receive buffer. A small patch is quick either way: 4 KiB is 8 commands, 10.02 s streamed or 23.16 s with stop-and-wait.

### 11.6.3 MEM_LOAD or CFDP for images

CFDP (Chapter 10 §10.4) can carry an image as a file. For throughput the two are close: with an assumed 16 octets of PDU header and offset per file-data PDU and 995 file octets per 1024-octet frame, CFDP needs 527 PDUs and 1249.9 s, against 1236.5 s for MEM_LOADs of 999 octets. The differences lie elsewhere. CFDP class 2 handles retransmission across passes and closes the transaction only when the file is complete and its checksum agrees, so the ground does not have to track which addresses arrived; but the file then has to be copied from the file system into the image slot by an on-board install function, which is new category B code. MEM_LOAD writes directly into the slot and is already implemented. For EOSAT-1, whose image is small and whose S6 service exists, MEM_LOAD with the checks of §11.3.3 is the proportionate choice; a mission with multi-megabyte images or a file system already on board would choose CFDP.

---

## 11.7 Lessons from flight

Open accounts of in-flight maintenance bear out the methods of this chapter.

**Keep a replica and use it.** Pathfinder's team reproduced the resets on a ground replica, with the trace tools enabled, before deciding the fix [PATHFINDER]. For EOSAT-1 the simulator plays this role: a patch can be loaded into the simulator with the same S6 commands, checked with the same MEM_CHECKs and exercised through the scenarios before it goes near the spacecraft.

**Review a changed sequence as carefully as new code.** The SOHO board found that modifications to routine command sequences had not been given the review and simulation they needed, and that one of them left the spacecraft in a state from which the following safe-mode response could not succeed [SOHO]. An OBCP edit, an S19 rule change and a MEM_LOAD into a table are software changes in this sense and go through the same change control as an image.

**Design for the change you cannot foresee.** OPS-SAT shows that a small spacecraft can be built so that new software and new FPGA configurations are routine [OPSSAT]. The features that make this possible are the ones this chapter has listed: two images, a protected boot loader, integrity checks, a protected selection, and a fallback.

**Make the smallest change.** Most in-flight changes on EOSAT-1 should never reach S6. A limit, a parameter or a rule is the right tool for most adaptive changes, and the S12, S19, S20 and S18 services exist so that the image needs to change only rarely.

---

## Summary

| Topic | Key point |
|---|---|
| Why change | Corrective (Pathfinder), adaptive, perfective (OPS-SAT), preventive; the same chain for all |
| Kinds | Parameter, monitoring and autonomy tables, memory tables, code patch, full image; change the least that solves the problem; never execute a partially loaded patch |
| Segmenting | $n_{CLTU}(L) = 2 + 8\lceil (23 + L)/7 \rceil + 8$; 512 octets → 626-octet CLTU (efficiency 0.818); best within one frame 999 octets (0.848) |
| Uplink | Streamed needs COP-1 and a CLCW, which EOSAT-1's TM frames do not carry; stop-and-wait works today but costs 1.643 s per command |
| Image upload | 1024 commands; streamed 1282.0 s (4 passes, 1.29 h routine); stop-and-wait 2964.4 s (9 passes, 2.82 h routine; 7 passes, 5.93 h LEOP) |
| Check | Dump and compare: 512 dumps, 309.7 s at LOW; CRC check: 16 × 32 KiB because of the 16-bit length; S7-DR-26: CRC-16 only, recommend CRC-32 at boot (E-7) and a CRC-32 check subtype |
| Images | Two slots, CRC before boot, protected selection with complement, fallback after CRC failure or repeated resets, boot loader never patched; new image on probation before it becomes default. S7-DR-27: the boot loader's command set has no S6, so it cannot receive a new image |
| Reference copy | Every path that changes on-board memory updates the ground copy, autonomous changes included; periodic audits find silent corruption |

---

## Problems

1. **Best MEM_LOAD size.** Using the CLTU formula of §11.3.1, find the data length per MEM_LOAD that maximises the ratio of image octets to CLTU octets within the 1024-octet TC frame limit. Compute the streamed upload time of a 512 KiB image at that length and compare it with EOSAT-1's 512 octets.

2. **A patch across two passes.** A 4 KiB code patch must be loaded into a disabled function in image A. Plan the loads and checks so that the patch can be interrupted at the end of the first pass at any point and resumed on the second. How long does the load take streamed and with stop-and-wait?

3. **The new image will not boot.** After step 7 of WE11.1 the beacon shows `boot_state` = 3. Using Figure 11.3, list the possible causes, what the ground can command from the boot loader's restricted set to find out which, and how the spacecraft is brought back to image A.

4. **Separate load and execute.** Explain why a critical load (a new image, a new FDIR table) should be separated from its activation by a protected command, with reference to the operability requirements of ECSS-E-ST-70-11C Rev.1. What should happen to an armed but not executed critical command at the end of a pass?

5. **MEM_LOAD or CFDP.** Assume each CFDP file-data PDU carries 16 octets of PDU header and offset inside a space packet with a 6-octet primary header and no PUS secondary header or packet CRC, and that one PDU fills one 1024-octet TC frame. How many PDUs and how much streamed uplink time does a 512 KiB image need? Compare with MEM_LOADs of 999 octets and say which you would use on EOSAT-1 and why.

6. **SOHO-style change.** A flight dynamics engineer proposes to modify OBCP 4 (orbit manoeuvre) by removing the 840 s reservoir warm-up wait to save time. Which reviews and tests should the change pass before it is loaded, and which of the lessons of §11.7 does it touch?

7. **Stop-and-wait penalty.** On EOSAT-1, where does the 1.643 s per command added by stop-and-wait come from? If the on-board software processed telecommands at 10 Hz instead of 1 Hz, what would the stop-and-wait upload time of a 512 KiB image become?

## Answers

- **1.** 999 octets (a 1022-octet frame of exactly 146 codeblocks), efficiency 0.848; streamed upload 1236.5 s against 1282.0 s at 512 octets, 3.5 % shorter.
- **2.** 8 commands of 512 octets: 10.02 s streamed, 23.16 s with stop-and-wait.
- **3.** Causes: image B corrupted in upload (CRC fails), image B written at the wrong address or length, a CRC computed by the ground over a different range, or image B boots and crashes three times (watchdog). From the boot loader the ground can read `boot_state`, the reset cause and counters from the beacon and, under the restricted set, select and boot image A (`OBC_BOOT_APP` with the image selector of E-7). Because the boot loader admits no S6 (S7-DR-27), the image itself cannot be checked or repaired from there; image A is booted, B is re-checked with TC[6,9] from the application and reloaded.
- **4.** ECSS-E-ST-70-11C Rev.1 asks that critical telecommands be protected against inadvertent execution, normally by an arm-and-execute pair. Separating load from activation lets the ground verify the loaded content (CRC, dump) before anything uses it, and gives a point at which the change can be abandoned without effect. An armed but unexecuted critical command should be disarmed automatically after a timeout shorter than the pass, or at loss of signal, with an event, so that a later stray command cannot complete it.
- **5.** 995 file octets per PDU; 527 PDUs; 1249.9 s streamed, against 1236.5 s for 999-octet MEM_LOADs.
- **6.** Without the wait the reservoir is far below its 80 °C arm temperature when PROP_ARM arrives, so the arm is refused with 0x0B01; with the engine as it is (S7-DR-19) the procedure still reports completion, and the ground learns of the lost arc only from the S1 report. It is a change to a category B procedure that touches a propulsion interlock: impact analysis, peer review of the modified OBCP, re-validation of the procedure on the simulator (nominal and reservoir-cold cases), regression of the propulsion procedures, and approval at a change review board before upload. It touches the SOHO lesson (review a changed sequence as carefully as new code) and the replica lesson (run it on the ground first).
- **7.** 1 s of on-board cycle, 0.640 s for one LOW-rung CADU and 3.4 ms of light time. At 10 Hz the cycle term falls to 0.1 s, giving $1024 \times (1.252 + 0.1 + 0.640 + 0.0034) = 2043$ s.

---

## References

- [ECSS-E-40] ECSS, *Space engineering — Software* (ECSS-E-ST-40C Rev.1), 30 April 2025. https://ecss.nl/standard/ecss-e-st-40c-rev-1-software-30-april-2025/
- [ECSS-E-70-11] ECSS, *Space engineering — Space segment operability* (ECSS-E-ST-70-11C Rev.1), 15 October 2025. https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/
- [ECSS-PUS] ECSS, *Space engineering — Telemetry and telecommand packet utilization* (ECSS-E-ST-70-41C), 15 April 2016. https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/
- [CCSDS-232] CCSDS, *TC Space Data Link Protocol* (CCSDS 232.0-B-4), Blue Book, Issue 4, October 2021, incl. Technical Corrigendum 1 (October 2023). https://ccsds.org/Pubs/232x0b4e1c1.pdf
- [CCSDS-232.1] CCSDS, *Communications Operation Procedure-1* (CCSDS 232.1-B-2), Blue Book, Issue 2, September 2010. https://ccsds.org/Pubs/232x1b2e2c1.pdf
- [CCSDS-231] CCSDS, *TC Synchronization and Channel Coding* (CCSDS 231.0-B-4), Blue Book, Issue 4, July 2021, Editorial Change 1 October 2024. https://ccsds.org/Pubs/231x0b4e1.pdf
- [CCSDS-727] CCSDS, *CCSDS File Delivery Protocol (CFDP)* (CCSDS 727.0-B-5), Blue Book, Issue 5, July 2020. https://ccsds.org/Pubs/727x0b5e1.pdf
- [GOLD] NASA GSFC, *Rules for the Design, Development, Verification, and Operation of Flight Systems* (GSFC-STD-1000 Rev. I), 19 August 2025. https://standards.nasa.gov/standard/GSFC/GSFC-STD-1000
- [PATHFINDER] Jones, M., "What really happened on Mars?", 7 December 1997, as hosted for Cornell CS 614. https://www.cs.cornell.edu/courses/cs614/1999sp/papers/pathfinder.html
- [OPSSAT] ESA, "OPS-SAT in orbit, a stepping stone to smarter space operations", 20 December 2019. https://www.esa.int/Enabling_Support/Operations/OPS-SAT_in_orbit_a_stepping_stone_to_smarter_space_operations
- [SOHO] ESA/NASA, *SOHO Mission Interruption Joint NASA/ESA Investigation Board Final Report*, 1998. https://soho.nascom.nasa.gov/operations/Recovery/docs/SOHO_final_report.html
- EOSAT-1 configuration: `sim/configs/eosat1/` (memory/memory_map.yaml, mcs/pus_services.yaml, subsystems/ttc.yaml, rfsim.yaml, manual/04_obdh.md); simulator source `service_dispatch.py`, `smo_common/protocol/ecss_packet.py`, `smo_rfsim/ccsds/tc_cltu.py`.
- Within the series: O1, *Spacecraft Mission Operations*, Chapters 3 and 7; Chapters 2, 3, 5, 6, 9 and 10 of this volume.
