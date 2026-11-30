# NOM-006: Software Upload
**Subsystem:** OBDH / Memory Management
**Phase:** NOMINAL
**Revision:** 1.0
**Approved:** Flight Operations Director

## Purpose
Upload a new software patch or application image to OBC memory, verify integrity via
checksum comparison, and optionally activate the new image. This is a high-risk procedure
requiring Flight Director authorisation and step-by-step execution with explicit GO/NO-GO
gates. A failed upload or corrupted image could render the OBC inoperable, so multiple
integrity checks are performed. The procedure supports both partial patches (applied to the
running image) and full application image replacements (loaded over the application image
and booted with `OBC_BOOT_APP`). The OBC has one application image and no boot-bank
selection: the previous image is not retained on board, and reverting means re-uploading it.

## Prerequisites
- [ ] TTC link established with margin > 6 dB: `ttc.link_margin` (0x0503) > 6.0
- [ ] No active imaging session: `payload.mode` (0x0600) != 2
- [ ] OBC in NOMINAL mode: `obdh.mode` (0x0300) = 0
- [ ] Active OBC identified: `obdh.active_obc` (0x030C) recorded (0=A, 1=B)
- [ ] Current software version recorded: `obdh.sw_version` (0x030B)
- [ ] Patch file verified on ground: CRC-32 checksum computed and recorded
- [ ] Patch file size confirmed within available memory: `obdh.mmm_used` (0x0303) < 70 %
- [ ] Flight Director has authorised the upload (signed authorisation on console log)
- [ ] FDIR/Systems operator at console
- [ ] Battery SoC > 60 %: `eps.bat_soc` (0x0101) > 60
- [ ] No eclipse entry expected within the upload window (contact duration sufficient)

## Procedure Steps

### Step 1 --- Pre-Upload Health Assessment
**TC:** `HK_REQUEST(sid=4)` (Service 3, Subtype 27) --- request OBDH housekeeping
**Verify:** `obdh.mode` (0x0300) = 0 (NOMINAL)
**Verify:** `obdh.cpu_load` (0x0302) < 50 % (margin for upload processing)
**Verify:** `obdh.mmm_used` (0x0303) < 70 % (sufficient free memory for image)
**Verify:** `obdh.mem_errors` (0x031E) not increasing --- record it as this card's baseline. The count includes EDAC-corrected upsets, which accumulate in orbit (2 after ~3 h on 2026-11-02), so 0 is not the healthy value; an INCREASE during the upload is the fault
**Verify:** `obdh.heap_usage` (0x031D) < 60 % (sufficient heap for upload task)
**TC:** `HK_REQUEST(sid=1)` (Service 3, Subtype 27) --- request EPS housekeeping
**Verify:** `eps.bat_soc` (0x0101) > 60 %
**Verify:** `eps.bus_voltage` (0x0105) > 29.8 V
**GO/NO-GO:** Flight Director confirms GO for upload. If any parameter marginal, HOLD.

### Step 2 --- Halt Non-Critical Onboard Tasks
**TC:** `DISABLE_SCHEDULE` (Service 11, Subtype 2) --- suspend on-board scheduling
**Note:** Was `FUNC_PERFORM func_id=10`. S8 func 10 is `AOCS_SLEW_TO` — an
attitude slew. There is no generic FUNC_PERFORM command; suspending the
time-tagged schedule is S11 subtype 2.
**Verify:** Command acceptance within 5 s
**TC:** `PAYLOAD_SET_MODE(mode=0)` (Service 8, Subtype 1) --- payload OFF (if not already)
**Verify:** `payload.mode` (0x0600) = 0 (OFF) within 10 s
**Action:** Confirm no time-tagged command sequences remain in the execution queue.
**Note:** Suspending the scheduler prevents any onboard autonomy from interfering with
the upload process. It will be restored in Step 8.
**GO/NO-GO:** Non-critical tasks suspended. OBC resources available for upload.

### Step 3 --- Initiate Memory Load Session
**TC:** `MEM_LOAD(memory_id=1, address=ADDR, data=BLOCK)` (Service 6, Subtype 2) --- first block (S6.2 has no load session: each MEM_LOAD writes one block)
**Action:** Specify the target memory base address for the patch (provided by OBDH engineer).
**Action:** Specify the total length in bytes of the patch file.
**Verify:** Command acceptance within 5 s
**Verify:** No rejection (Service 1, Subtype 2) --- check for address range violations
**Note:** The onboard memory management service will prepare the target region and report
readiness. If the target region is write-protected, the load will be rejected.
**GO/NO-GO:** Memory load session initialised. OBC ready to receive data segments.

### Step 4 --- Upload Data Segments
**TC:** `MEM_LOAD(memory_id=1, address=ADDR, data=BLOCK)` (Service 6, Subtype 2) --- upload segment
**Note:** Was `MEM_LOAD_DATA ... (Service 6, Subtype 9)`. The command is
`MEM_LOAD` and it is S6 subtype **2**; subtype 9 is `MEM_CHECK`, so the upload
step was addressed to the checksum service.
**Action:** Transmit the patch file in sequential segments of 256 bytes each.
**Action:** For each segment, wait for acknowledgement before sending the next.
**Verify:** Acknowledgement received for each segment within 10 s
**Monitor:** `obdh.cpu_load` (0x0302) --- should remain < 70 % during upload
**Monitor:** `ttc.link_margin` (0x0503) --- abort if margin drops below 3.0 dB
**Monitor:** `obdh.hktm_buf_fill` (0x0312) --- abort if buffer fill > 90 %
**Progress:** Track segment_id against total segment count. Log progress every 10 %.
**Caution:** If any segment is not acknowledged within 30 s, re-transmit that segment
once. If still not acknowledged, HOLD and investigate.
**GO/NO-GO:** All segments uploaded and individually acknowledged.

### Step 5 --- Verify Checksum Integrity
**TC:** `MEM_CHECK(memory_id=1, address=ADDR, length=LEN)` (Service 6, Subtype 9) --- request checksum
**Note:** Was annotated Subtype 5, which is `MEM_DUMP` — the card asked for a
memory DUMP and then verified a checksum that was never computed.
**Verify:** Checksum report received within 15 s
**Action:** Compare reported onboard CRC-32 with the ground-computed CRC-32.
**Verify:** Checksums match exactly (bit-for-bit)
**Critical:** If checksums do NOT match, the upload is CORRUPT. Do NOT proceed to
activation. Execute Recovery Action 1 (re-upload; do not boot the image).
**GO/NO-GO:** Checksum verified --- uploaded image integrity confirmed.

### Step 6 --- Activate New Software Image (If Full Image Replacement)
**Note:** `OBC_BOOT_APP` (Service 8, Subtype 1, func_id 55) boots the newly uploaded application image, but NOT in this step: while the application is running it is refused with S1.8 "Already in application" (measured 2026-11-02). It is sent in Step 7, after the reboot has dropped the OBC into the bootloader.
**Note:** Was `FUNC_PERFORM func_id=20`. S8 func 20 is `EPS_POWER_OFF` — that
step would have SHED A POWER LINE (line index taken from whatever byte
followed) in the middle of a software upload. There is no separate
"select boot source" function: `OBC_BOOT_APP` verifies the application CRC
over 10 s and transitions `obdh.sw_image` (0x0311) to 1.
**Note:** There is no boot source register and no second image bank: the uploaded
image IS the application image, and `OBC_BOOT_APP` boots it after its CRC check.
**Note:** For patches applied to the running image, this step may be replaced with a
direct patch-apply command. Consult OBDH engineer for patch-specific activation.
**Verify:** `obdh.sw_image` (0x0311) still = 1 (application) --- no unintended reboot yet
**GO/NO-GO:** Uploaded image checksum verified (Step 5). Ready for controlled reboot.

### Step 7 --- Confirm Boot Into New Software
**TC:** `OBC_REBOOT` (Service 8, Subtype 1, func_id 52) --- command a controlled OBC restart
**Note:** Was `FUNC_PERFORM func_id=30`, which is `PAYLOAD_DELETE_IMAGE`.
**Action:** Wait for boot sequence --- OBC will be unresponsive for approximately 60 s.
**Verify:** `obdh.mode` (0x0300) responds within 90 s of reboot command
**Verify:** `obdh.sw_image` (0x0311) = 0 (BOOTLOADER) on the beacon (SID 11) within 90 s. A commanded `OBC_REBOOT` lands in the bootloader and, in the 2026-11-02 run, STAYED there until `OBC_BOOT_APP` (no automatic boot after 45 s), and the bootloader emits SID 11 only — a 1 read before the next beacon is the pre-reboot value
**TC:** `OBC_BOOT_APP` (Service 8, Subtype 1, func_id 55) --- boot the new application image (10 s CRC window; wait for its S1.7)
**Verify:** `obdh.sw_image` (0x0311) = 1 (application, not bootloader) within 45 s
**TC:** `HK_ENABLE(sid=4)` (Service 3, Subtype 5) --- the application boot re-applies `default_enabled_sids: [1, 11]`; re-enable every other SID the pass uses (2, 3, 5, 6, 7, 12 as in LEOP-001 / LEOP-007 / COM-009)
**TC:** `OBC_SET_MODE(mode=0)` (Service 8, Subtype 1, func_id 50) --- make NOMINAL explicit: the reboot sets SAFE (`obdh.mode` = 1) in the bootloader and a good application boot normally restores 0; Step 8 checks it
**Note:** The reboot also resets the OBC clock to J2000 (re-sync with NOM-008) and the spacecraft phase reads 4 after the boot, not 6: the Flight Director re-declares it with `SYS_SET_MISSION_PHASE(phase=6)` (func 120) before handing back to routine operations.
**TC:** `GET_PARAM(param_id=0x0316)` (Service 20, Subtype 1) — `obdh.last_reboot_cause` (on-demand: no HK SID carries it)
**Verify:** `obdh.last_reboot_cause` (0x0316) = 1 (commanded)
**Verify:** `obdh.active_obc` (0x030C) unchanged (same OBC unit as before)
**Critical:** If OBC does not respond within 120 s, or boots into bootloader (sw_image=0),
the new image may have failed boot validation. Execute Recovery Action 2.
**GO/NO-GO:** OBC running new software version confirmed.

### Step 8 --- Post-Upload Verification and Restore Operations
**TC:** `HK_REQUEST(sid=4)` (Service 3, Subtype 27) --- full OBDH health check
**Verify:** `obdh.mode` (0x0300) = 0 (NOMINAL)
**Verify:** `obdh.cpu_load` (0x0302) < 50 %
**Verify:** `obdh.mem_errors` (0x031E) = the Step 1 baseline (no new errors during the upload)
**Verify:** `obdh.bus_a_status` (0x030F) = 0 (OK) --- CAN bus communication restored
**TC:** `ENABLE_SCHEDULE` (Service 11, Subtype 1) --- resume on-board scheduling
**Note:** Was `FUNC_PERFORM func_id=11`, which is `AOCS_CHECK_MOMENTUM`.
**Verify:** Command acceptance within 5 s
**TC:** `HK_REQUEST(sid=1)` (Service 3, Subtype 27) --- verify EPS subsystem communication
**TC:** `HK_REQUEST(sid=2)` (Service 3, Subtype 27) --- verify AOCS subsystem communication
**Verify:** All subsystem HK responses received with plausible values within 15 s
**Action:** Log upload completion: old version, new version, upload duration, segment count,
checksum, any anomalies observed.
**GO/NO-GO:** All subsystems communicating normally. Upload procedure complete.

## Recovery Actions

### Recovery Action 1 --- Checksum Mismatch (Corrupt Upload)
1. Do NOT activate the uploaded image.
2. **Note:** There is NO abort command. `MEM_LOAD_ABORT` is not in
   `tc_catalog.yaml`, and S6 subtype 3 is not a subtype this suite
   dispatches (S6 implements 2 load, 5 dump, 9 check). Simply do not boot
   the image: `obdh.sw_image` (0x0311) stays 0 until `OBC_BOOT_APP`
   (func 55) succeeds, and that command verifies the application CRC over
   a 10 s window before it will transition. A corrupt region is
   overwritten by the next `MEM_LOAD`, not erased by a separate command.
3. Do not wait for the region to be cleared: it stays as loaded until the next `MEM_LOAD` overwrites it.
4. Investigate cause: link degradation during upload? Buffer overflow? Segment re-ordering?
5. If cause identified and correctable: restart from Step 3 with improved conditions.
6. If cause unknown: abort procedure. The existing software remains active and unaffected.

### Recovery Action 2 --- Boot Failure (OBC in Bootloader)
1. If `obdh.sw_image` (0x0311) = 0 (bootloader), the new image failed boot validation.
2. **Note:** To revert to the previous image, re-upload it with `MEM_LOAD`
   (S6.2) and boot it with `OBC_BOOT_APP` (func 55). There is NO "revert boot
   source" command — the old card sent `FUNC_PERFORM func_id=21`, which is
   `EPS_RESET_OC_FLAG`. If the OBC will not leave the bootloader, use
   `OBC_BOOT_INHIBIT(inhibit=0)` (func 56) then `OBC_REBOOT` (func 52), and
   follow CTG-021 OBC Bootloader Recovery.
3. Re-upload the previous (known-good) image from the ground archive with `MEM_LOAD`,
   repeating Steps 3-5 of this card with that image's segments and CRC-32.
4. Boot it with `OBC_BOOT_APP` (func 55) and wait for the 10 s CRC window.
5. Verify `obdh.sw_image` (0x0311) = 1 and the Step 5 checksum matches the previous image.
6. If OBC recovers: log failure, investigate root cause on ground.
7. If OBC remains in bootloader: escalate to Flight Director. Consider OBC redundancy
   switch to backup unit if available (`obdh.obc_b_status` (0x030D) = 1 STANDBY).

### Recovery Action 3 --- Link Loss During Upload
1. If `ttc.link_status` (0x0501) != 2 (not LOCKED) during upload: the upload is incomplete.
2. On next AOS, verify `obdh.mode` (0x0300) --- OBC should still be running previous software.
3. The partially uploaded data remains in memory but is not activated.
4. Resume from last acknowledged segment_id, or erase and restart from Step 3.

## Off-Nominal Handling
- If `obdh.cpu_load` exceeds 70 % during upload: Pause segment transmission for 30 s to
  allow OBC to process buffered data. Resume at reduced rate (one segment per 2 s).
- If single segment re-transmission fails twice: Abort upload, erase target region, and
  re-attempt during a subsequent pass with better link conditions.
- If `eps.bat_soc` drops below 50 % during upload: Abort upload cleanly and restore
  onboard scheduling. The existing software is unaffected.
- If OBC reboots unexpectedly during upload (`obdh.reboot_count` increments): The upload
  is void. Wait for OBC to stabilise, verify it is running the previous software, and
  re-attempt only after root cause analysis of the reboot.

## Post-Conditions
- [ ] OBC running the uploaded application image: `obdh.sw_image` (0x0311) = 1 after `OBC_BOOT_APP`, with the Step 5 checksum verified
- [ ] `obdh.mode` (0x0300) = NOMINAL (0)
- [ ] All subsystems communicating normally via CAN bus
- [ ] Onboard scheduling restored and operational
- [ ] `obdh.mem_errors` (0x031E) no higher than the Step 1 baseline
- [ ] Checksum of uploaded image verified correct
- [ ] Upload log completed with version numbers, checksums, and duration
- [ ] Previous image and its CRC-32 archived on the ground (reverting means re-uploading it)
- [ ] Flight Director has signed off on successful upload

---
*AIG --- Artificial Intelligence Generated Content*
*Reference: https://mpeters.uqo.ca/en/logos-ia-en-peters-2023/*

**NEXT:** NOM-008 (Clock Synchronisation)
