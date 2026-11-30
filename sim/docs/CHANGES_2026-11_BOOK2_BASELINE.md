# EOSAT-1 Book 2 baseline: PUS-C renumbering and card backport (2026-11-28)

Scope: the author rulings of 28 Nov 2026 (`design/docs/ops_book/AUTHOR_DECISIONS.md`).
Phase A aligns the EOSAT-1 PUS service/subtype numbers with ECSS-E-ST-70-41C
(15 April 2016). Phase B backports the Book 2 card corrections
(`design/docs/ops_book/cards/*.yaml`, authoritative) into the simulator procedures,
manuals and configuration. Nothing was committed. The lead commits.

Out of scope by ruling, and not changed: the 30-min separation timer, and the
on-board clock reset on reboot (procedures now re-set the clock instead).

## 1. Old to new PUS mapping

Rule: where ECSS-E-ST-70-41C has the request or report, EOSAT-1 now uses its number.
Where the standard has no equivalent, EOSAT-1 uses a mission-specific subtype of 128
or more.

| Service | Old | New | Meaning | Basis |
|---|---|---|---|---|
| S2 | TC[2,6] | TC[2,8] | Acquire one device's on/off status | 70-41C 2,8 |
| S2 | TM[2,6] | TM[2,9] | Device status report | 70-41C 2,9 |
| S2 | TC[2,5] (hidden) | removed | — | no use |
| S3 | TC[3,2] | TC[3,3] | Delete an HK definition | 70-41C 3,3 |
| S3 | TC[3,3]/[3,4] legacy aliases | removed | Enable/disable is 3,5/3,6 | 70-41C |
| S5 | TC[5,7]/[5,8] (hidden) | TC[5,128]/[5,129] | Mission-specific event controls | no 70-41C equivalent |
| S9 | TC[9,1] SET_TIME | TC[9,128] | Set on-board time | no set-time request in 70-41C |
| S9 | TC[9,2] REQUEST_TIME | TC[9,129] | One-shot time report request | mission-specific |
| S9 | TM[9,2] | TM[9,2] (unchanged) | Time report | 70-41C 9,2 |
| S11 | TC[11,13] | TC[11,1] | Enable the time-based schedule | 70-41C 11,1 |
| S11 | TC[11,9] | TC[11,2] | Disable the schedule | 70-41C 11,2 |
| S11 | TC[11,11] | TC[11,3] | Reset the schedule (now also disables it, 6.11.4.4) | 70-41C 11,3 |
| S11 | TC[11,4] | TC[11,4] (unchanged) | Insert | 70-41C 11,4 |
| S11 | TC[11,7] | TC[11,5] | Delete one activity | 70-41C 11,5 |
| S11 | TC[11,17] | TC[11,16] | Detail-report all activities | 70-41C 11,16 |
| S11 | TM[11,18] | TM[11,10] | Detail report | 70-41C 11,10 |
| S11 | TM[11,5] | TM[11,128] | Insert acknowledgement | mission-specific |
| S12 | TC[12,1]/[12,2] | TC[12,15]/[12,16] | Enable/disable the whole monitoring function | 70-41C |
| S12 | TC[12,3]/[12,4] | TC[12,1]/[12,2] | Enable/disable one definition | 70-41C |
| S12 | TC[12,6] | TC[12,5] | Add a definition | 70-41C 12,5 |
| S12 | TC[12,7] | TC[12,6] | Delete a definition | 70-41C 12,6 |
| S12 | TC[12,12] | TC[12,8] | Report definitions | 70-41C 12,8 |
| S12 | TM[12,13] | TM[12,9] | Definition report | 70-41C 12,9 |
| S12 | TM[12,9] / TM[12,10] | TM[12,12] + trailing `entered` octet (19 octets) | Check-transition report | 70-41C 12,12 |
| S13 | TC 1, 3, 5, 9 | TC 128, 130, 132, 133 | Image-transfer protocol | mission-specific (EOSAT-1 S13 is not the 70-41C large-packet protocol) |
| S13 | TM 2, 4, 10 | TM 129, 131, 134 | Image-transfer replies | mission-specific |
| S15 | TC[15,9] | TC[15,128] | Dump a whole store and clear it | mission-specific |
| S15 | TC[15,13] | TC[15,12] | Summary-report the stores | 70-41C 15,12 |
| S15 | TM[15,14] | TM[15,13] | Store summary report | 70-41C 15,13 |
| S15 | TC[15,1], [15,2], [15,11] | unchanged | Enable/disable storage, delete | 70-41C |
| S18 | TC[18,6] | TC[18,8] | OBCP status request | 70-41C |
| S18 | TM[18,7] | TM[18,9] | OBCP status report | 70-41C |
| S19 | TC[19,8] | TC[19,10] | Report event-action definitions | 70-41C 19,10 |
| S19 | TM[19,128] | TM[19,11] | Event-action definition report | 70-41C 19,11 |
| S20 | TC[20,3] GET_PARAM | TC[20,1] | Report parameter values | 70-41C 20,1 |
| S20 | TC[20,1] SET_PARAM | TC[20,3] | Set parameter values | 70-41C 20,3 |

S1, S3 (other than above), S5,5/5,6, S6, S8, S17 and the S18 load/start/stop
subtypes were already aligned and are unchanged.

What changed with the numbers: the catalogue (`commands/tc_catalog.yaml`, with a
header note), the onboard dispatcher (`service_dispatch.py`; `tc_scheduler.reset()`),
the acceptance table and bootloader subset (`engine.py`), the ground decoders
(`smo_common.reporting`, `smo_mcs.pus_reports`, `tm_processor`, `server.py`,
`dump_store`), both MCS consoles (classic `static/index.html` and `static/modern/mcs.js`),
the planner (`activity_types.yaml`), `tools/` (tm_report, delayed_tm_viewer,
procedure_audit), the regenerated XTCE, SMDL and command reference, all EN and FR
procedures and manuals, `docs/PUS_SERVICE_REFERENCE.md` (EN+FR), scenarios,
worksheets and the tests. The classic page's pinned sha256 was re-recorded
(`tests/test_common/test_classic_untouched.py`, `tests/test_mcs/test_modern_page_behaviour.py`).

Note on old recordings: a dump recorded before this change carries TM(12,9)/(12,10)
transitions, which now decode as TM(12,9) definition reports. Re-record the dumps
that are used in course material.

## 2. Phase B: card corrections backported

Procedures (EN and FR kept in step, i18n sidecars re-accepted):

* Battery rule and voltages from the 24.0–33.6 V curve. Bus checks moved from
  30.9/32.1/29.6 V to 28.4 V (shed level) and 28.8 V (50 % SoC). CTG-013 uses
  24.6/28.4/33.0 V and 100 Wh. EMG-002 entry is bus < 26.1 V.
* The power ladder: < 28.4 V CTG-001, < 27.7 V CTG-005, EMG-002 at SoC < 10 % or
  bus < 26.1 V. CTG-023 restores at SoC > 25/35/45/60 %, and the cooler stays off.
* The wheel index is `wheel_idx = N-1`. CTG-007 and CTG-002 use ±5500 rpm. EMG-005
  uses 5000 rpm (S12) with red at 5500 rpm, and a power drop of up to 9.5 W.
* The 24 h command-loss timer (ea 4003).
* 120 Wh became 100 Wh. The auto-TX hold of 15 min became 300 s
  (LEOP-001; manuals 01, 05, 09 and the commissioning walkthrough).
* Eclipse is 33.2–35.2 min (35.1–37.2 %). Solar array areas are 0.198/0.120/0.438 m².
* Pass counts are 9 and 11 passes/day (COM-006). One image takes 262 s at HIGH.
* NOM-008 time accuracy ≤ 1 s, and LEOP-006 1 s.
* COM-012 now comes before COM-011 in the index.
* After every reboot or switchover, the procedure re-sets the clock and re-declares
  mission phase 6: EMG-003, CTG-010 (phase only), CTG-011, CTG-021. The reset
  behaviour itself is unchanged.
* Other C1/C2 items:
  * NOM-001: mode 2 is DETUMBLE; the transponder switch was removed.
  * NOM-002: steps reordered to cooler, then storage, then FINE_POINT.
  * NOM-009 and NOM-010 limits.
  * CTG-002, CTG-004 (heater 8/4/12 W), CTG-005 (EPS_SET_CHARGE_RATE, plus an
    EPS_SET_MODE(0) step), CTG-011, CTG-012 (0–8), CTG-019/020 (there is no
    safe-mode timer).
  * CTG-027: added `AOCS_EST_RESET(mode=1)`. CTG-028: added `PROP_GET_STATUS`.
  * COM-004: wheel temperature 0..+55 °C. COM-009/010: uncooled FPA −5..+7 °C.
  * COM-006: COM-005 is now a precondition.
  * EMG-001: power and battery 0–45 °C. EMG-003: there are no image banks.
  * EMG-004: about 1 h.
* NEXT lines were appended from the cards to 43 NOM/CTG/EMG procedures, plus CTG-030.
* CTG-022 is retired and points to CTG-017. CTG-026 is merged into CTG-007
  (CTG-007 rev 1.1). Both IDs stay as pointer cards (index `retired_to:`, a new
  optional schema field). Retired pointers are not counted against the advisory-card cap.
* NOM-014 was split at step 9 (rev 1.1) and is followed by the new EOL-001
  (passivation), EOL-002 (transmitter shut-down) and EOL-003 (close-out, advisory).
  These were generated from the cards, in EN and FR. The index now has 73 entries.

Manuals and docs:

* `08_fdir` uses the SoC stages 30/20/10 % and the bus-voltage shed ladder and
  restore, plus §3, §7.3 and §10. `01_eps` §8.2 was aligned to the same stages.
* `10_desk_procedures` escalation: CTG-023 goes to EMG-002 at SoC < 10 % or bus < 26.1 V;
  CTG-002 goes to EMG-005 at > 2 °/s.
* `OPERATIONS_GUIDE`: 49 ground limit bands, 41 S12 definitions, 30 limited
  parameters without S12.
* `PUS_SERVICE_REFERENCE`: S12 has 41 definitions (30 WARNING / 11 ALARM). S19 has
  30 rules, 29 enabled, with a full rule table. The misrouted-rules open item was removed.
* `00_mission_overview`: 7 operator positions (FDYN), and ~22.9 W orbit-average load.
* `09_leop`, the commissioning walkthrough and `10_commissioning` use the
  new-curve voltages.
* Operator manuals: the GET_PARAM/SET_PARAM table rows (S20,S1/S20,S3) and
  SET_TIME (S9,S128) were corrected. These use the `Sx,Sy` form, which the
  bulk renumbering did not catch.

S19 rules (`monitoring/s19_rules.yaml`): each misrouted rule now dispatches the
action its description names. Tests: `tests/test_content/test_s19_rules_content.py`
(`KNOWN_MISROUTED` is empty and the strict xfail is removed; new per-rule and
SoC-trigger tests). The xfail register entry was removed.

| Rule | Old dispatch | New dispatch |
|---|---|---|
| 1002 | wrong trigger and func | trigger event 0x0102 (SoC critical), func 17 `EPS_FPA_COOLER` data [0] |
| 1003 | wrong trigger and func | trigger event 0x0102, func 16 `EPS_PAYLOAD_MODE` data [0] |
| 5001 | func contradicting "acknowledge" | func 61 `OBC_DIAGNOSTIC` |
| 5002 | func contradicting "switch CAN bus" | func 54 `OBC_SELECT_BUS` data [1] (bus B) |
| 6003 | func contradicting "verify data" | func 32 `PAYLOAD_GET_IMAGE_CATALOG` |

FDIR misroute (coordinator addition): in `subsystems/fdir.yaml`, a PA temperature
above 75 °C called `safe_mode_eps`. That is a misroute: the TTC design, ea 4002 and
the CTG cards all switch the PA off for a PA overheat. The action is now `pa_off`,
through a new engine callback that sends `ttc.handle_command({"command": "pa_off"})`.
Test: `tests/test_simulator/test_fdir_pa_overtemp.py`.

S-band EIRP: `ttc.yaml` `eirp_dbw` went from 10.0 to 3.0 dBW at the antenna port.
With the 3 dBi patch, EIRP is 6 dBW (it was 13). `rfsim.yaml` now has
`eirp_dbw: 3.0` plus `sc_gain_dbi: 3.0`, and rfsim's LinkBudget adds the gain.
The link tool was re-run (`tools/link_budget_ladder.py`):

| Worst case (HIGH, Troll, 5°) | Margin |
|---|---|
| Before | 33.0 dB |
| After | 26.0 dB (every rung still closes with tens of dB) |

Margins were lowered by 7 dB in `docs/LINK_BUDGET_AND_RATES.md`, `manual/05_ttc.md`
and COM-006 (EN+FR).

FD label: the Flight Dynamics position is now "Flight Dynamics (FDYN)". This is in
`positions.yaml`, `displays.yaml`, the voice-loop label "AOCS / FDYN", the classic
console, `10_desk_procedures` and the i18n overlay. FD now means only Flight Director.

## 3. Test results

Command: `PYTHONPATH=<all packages/*/src> python3 -m pytest -q -n 2 tests` (from `sim/`).

| Run | Failed | Passed | Skipped | xfailed |
|---|---|---|---|---|
| Before (baseline tree) | 6 | 8657 | 15 | 3 |
| After (full run, 2026-11-29) | 5 | 8712 | 65 | 2 |
| After, with the XTCE regenerated (see below) | 4 | 8713 | 65 | 2 |

The 6 baseline failures are environment and tree-state failures, not product failures:

* `test_downloads` ×3: PDFs that are not built in this checkout.
* XTCE/SMDL byte-stability ×2: the committed files' input-digest headers were
  stale. Both are fixed by this change (regenerated).
* `test_modern_inventory::test_route_snapshot_is_current`: the `/vr2` routes are
  missing from the snapshot.

After the changes there are no new failures. The full run failed on 5 tests,
all from the baseline list: `test_downloads` ×3, the route snapshot, and XTCE
byte-stability. XTCE was then regenerated with the generator's real flag
(`--output`); its digest header had been stale. The XTCE/SMDL byte-stability
tests now pass, and `tests/test_content/test_generated_command_reference.py` was
re-run on its own (22 passed). That leaves 4 failures, all environmental
baseline failures.

* xfailed went from 3 to 2 because `test_no_rule_is_misrouted` is now a plain pass.
* The skip count is higher because the 49 browser E2E tests (`tests/test_e2e_browser`,
  skipped unless `SMO_E2E=1`) are now reported test by test. All 65 skip reasons
  are environmental (no `SMO_E2E`, LiveKit, shellcheck or bash 3.2), and none is
  caused by these changes.
* Total collected rose by 103: the 46 extra E2E skip entries, plus new tests and
  new parametrisations (the S19 per-rule tests, the PA over-temperature test, and
  the three EOL procedures in every procedure gate).

Tests changed to follow the renumbering or the card rulings are listed in §1 and §2.
Fixtures now build TM(12,12) with the `entered` octet, TM(12,9), TM(19,11),
TM(11,10) and TM(15,13). The flythrough, the acceptance S3/S13 cases, the link e2e
dump, the S9 clock tests, the S12 definition tests, the scenario scorer, the link
budget spot values (−7 dB), the NOM-001 logbook link step and the procedure count
(73) were updated.

## 4. PUS references outside `sim/`

| Location | Status |
|---|---|
| `video/storyboards/V-OPS-08.yaml` | Narration updated ("S9 subtype one twenty-eight" / "sous-type cent vingt-huit"). **The recorded video must be re-voiced.** |
| `video/explainers/fdir.html` | Updated: TM(12,9)/(12,10) became TM(12,12). |
| `design/moodle` deck L10 | Quotes only S1/S3/S5, which are unchanged. No edit. |
| `design/docs/oer` (Book 1, ch. 19) | Uses the standard's own numbers (TC[15,9], TC[20,3], TC[12,2] as PUS-C examples), not EOSAT-1's. No edit. |
| `design/docs/course/orbit_north_week3.md` + `fr/` | About 95 PUS references each. Listed, not edited. They need the mapping above. |
| `design/docs/course/orbit_north_week3_workbook.md` + `fr/` | **Updated** (21 rows each): it is the source of `configs/eosat1/worksheets/ops_week3.yaml` (`tools/gen_worksheets.py`), and the worksheets must not drift from it. NOM-001 row 4 no longer names `TTC_SWITCH_PRIMARY` (card ruling). Worksheets and `docs/plan_2026-11/WORKSHEET_SCREEN_AUDIT_OPS.md` (repository root) were regenerated. The printed workbook still quotes old-curve voltages (for example bus > 30.9 V): for the author. |
| `design/docs/course/instructor_book.md:699` | "`SET_TIME` S9.1" should read S9.128. Listed, not edited. |
| `design/docs/course/facilitator*` | Hits are false positives (not service/subtype pairs). |
| `design/docs/ops_book/cards/*.yaml` | 34 cards still carry old `pus:` fields (for example EOL-001 TC[11,9], TC[19,8]). **The lead should update them** from the table in §1. |
| `design/docs/ops_book/chapters/*.md` | 2 chapters carry old EOSAT-1 numbers. For the lead. |
| `sim/docs/plan_2026-11/*`, archives, reviews, defects | Historical records. Deliberately not renumbered. |

## 5. Not fixed, or left for the author or lead

* The voice-loop id `aocs_fd` was kept; only its label changed. Renaming the id
  would break saved layouts and the voice tests.
* Card COM-006 (and any card quoting link margins) still shows the pre-correction
  margins. They are 7 dB lower now (worst case 26.0 dB). For the lead.
* PA efficiency (PAE) is still an open item: the relationship between the 5 W HIGH
  DC draw and the 3 dBW antenna-port output has not been reconciled with a datasheet.
* The CTG-023 card's ground shed gates (50/35/25/15 % SoC) still differ from the
  on-board stages (30/20/10 %). The card asks the author to align them, and the
  procedure keeps the card's gates.
* S19 rule 1001 is described as "EPS Bus Undervoltage" but triggers on battery SoC
  critical (0x0102). Its action is correct. This predates the baseline.
* The CTG-030 card has `next_card.id: NOM-009` with the title "The interrupted card".
  The procedure says RETURN to the interrupted card (NOM-009 if none was in progress).
* `07_orbit_ops` keeps the "|beta| < 20 deg: ~35–36 min" row. It is the
  off-nominal-orbit row and is physically right; the EOSAT-1 range (33.2–35.2 min)
  is stated above it.
* The commissioning walkthrough's cold-boot "~32.6 V" typical value was not re-derived.
* The 30-min separation timer and the clock reset on reboot were not changed, by ruling.
* Two baseline overlay entries (`aocs.nadir_body_x` stale, `aocs.pointing_limits_valid`
  untranslated) were left as they were.
