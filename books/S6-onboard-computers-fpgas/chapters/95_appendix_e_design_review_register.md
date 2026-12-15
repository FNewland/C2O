# Appendix E — Design-review findings register

Every chapter of S6 that found a problem in the EOSAT-1 baseline presented it as a design-review finding, with its options and the analysis behind it, and did not change the configuration. This register collects them under final identifiers S6-DR-01 to S6-DR-22, in chapter order, with S6-DR-23 added by the review of 15 December 2026. Chapters 2 and 6 raised the same CAN-bus finding independently; it is listed once, and Chapter 6 now refers to it. Every chapter uses these identifiers; the mapping from the provisional numbers used while drafting is kept in `REVIEW.md` and `analysis/dr_renumber.py`.

The status of every entry is **open, awaiting the author's ruling**. "Owner" is the volume or file that would make the change; S6 proposes, and does not edit the simulator.

**Table E.1** — S6 design-review findings.

| ID | Chapter | Finding | Recommended option | Owner, affects |
|---|---|---|---|---|
| S6-DR-01 | 1 §1.3.2 | Bootloader beacon: manual 04 says 0.01 Hz and 64 octets; the configuration sends SID 11 every 30 s with 29 octets | correct manual 04 to the configuration | manual 04; O1 pass plans |
| S6-DR-02 | 2 §2.3.2, 6, 8, 14 §14.5.3 | A single CAN bus failure triggers a spacecraft emergency (FDIR `can_bus_status < 1`) instead of the automatic switch to CAN-B described in manual 04 §3.6; confirmed by model runs in Chapters 2 and 14 | autonomous switch-over (event–action rule or OBC firmware), emergency only on loss of both buses | `fdir.yaml`, S19 rules; S7, O1 CTG-017 |
| S6-DR-03 | 3 §3.5.1 | EMERGENCY-mode CPU load of 55 % exceeds the assumed 50 % design target | mode-specific 70 % target with workload shedding as an S7 rule | author's margin policy; S7 |
| S6-DR-04 | 4 §4.1, 13 §13.3.2 | OBC heat-dissipation telemetry 0x031F reads 22.0 W (NOMINAL), 17.5 W (SAFE), 29.0 W (EMERGENCY) against the 3 W board of the thermal and power models; measured on the simulator in Chapter 13 | rescale the model to the 3 W board (about 2.9 W NOMINAL) | `obdh_basic.py`; S2, S3 |
| S6-DR-05 | 4 §4.4.4 | Baseline recovery time H4b (50 s / 30 s) counts the 10 s boot window twice; the OBC model gives 40 s / 20 s | correct H4b; check O1 Ch 17 §17.8 | S6 NUMBERS.md; O1 |
| S6-DR-06 | 4 §4.4.5 | No actuator command timeout: a hung OBC leaves wheels and magnetorquers at their last command; a stale wheel torque reaches 0.5 °/s in 0.26 s, while the watchdog cannot be shorter than 6.2 s | command timeout in the actuator drivers and zero-output command first in the bootloader | S4 actuator interface; S7 |
| S6-DR-07 | 4 §4.4.5, 14 §14.5.3 | The watchdog is held in SAFE and EMERGENCY: a hang in safe mode is never reset; confirmed by injection in Chapter 14 (no bite in 120 s) | keep the watchdog armed in every application mode with a supervisory kick | `obdh_basic.py`; manual 04; S7 |
| S6-DR-08 | 5 | The two memory maps disagree: the PUS service 6 map omits the four S15 stores and the stack/heap region, the subsystem map omits the AOCS gain window | generate both files from one source, with access attributes | `memory_map.yaml` files; O1 |
| S6-DR-09 | 5 | A memory dump at the configured 1 024-byte limit makes a 1 047-octet TM(6,6) packet, above the mission packet limit | segment TM(6,6) with the grouping flags, or set `max_dump_bytes` to 233 | `memory_map.yaml`, `pus_services.yaml` |
| S6-DR-10 | 5 | The largest HK packet is 153 octets on the wire; configuration comments and the packet-size test say 152 | correct the documentation and test; margin unaffected | `pus_services.yaml`, tests |
| S6-DR-11 | 5 | HK store endurance needs a stated requirement: all SIDs for three years give 12 097 P/E cycles, above a 10⁴-cycle flash | specify NOR endurance ≥ 2.5 × 10⁴ cycles, or wear-level over the device | E3-a; S7 |
| S6-DR-12 | 7 | The interim TID requirement of ≥ 12 krad(Si) for OBC parts is below twice the three-year dose (6.82 krad(Si) behind the 2.5 mm minimum) | raise to ≥ 14 krad(Si) while the layout is open | E4; D3, D4 |
| S6-DR-13 | 8 | The OBC needs its own latch-up protection: the `obc` line is unswitchable, and a 200 mA latch-up changes the line current by 26 mA, inside the spread from battery voltage | per-branch current-limited switches inside the OBC, with a new reboot cause | OBC design (E11 of Ch 8); S3 |
| S6-DR-14 | 8, 14 | The reboot counter behind the FDIR emergency (`reboot_count > 4`) counts since deployment; isolated reboots accumulate (probability 0.71 over three years at two a year). Relates to inconsistency I3 | count reboots in a sliding window for the FDIR rule; keep the total as telemetry | `fdir.yaml`; O1 CTG-010 |
| S6-DR-15 | 8 | The SEU-count limits (yellow 10, red 50) apply to a never-reset counter and go red 3.86 days after boot at the simulator rate | move the limits to a derived rate (upsets per orbit) | `mcs/limits.yaml`; O1 |
| S6-DR-16 | 9 §9.2 | The epoch called J2000 is 2000-01-01T12:00:00 UTC, 64.184 s after J2000.0 (TT), and the count ignores leap seconds | rename the convention in manual 12 and the ICDs as a mission epoch in calendar seconds | manual 12; `mission.yaml`; O1, O3 |
| S6-DR-17 | 9 §9.4 | No time requirement supports image geolocation; one GSD (33.4 m) along track is 4.74 ms of clock error, met only with GPS-disciplined time | state an image time-tag requirement of about 4.7 ms with GPS discipline as an imaging precondition | P1; planner; S5 |
| S6-DR-18 | 10 §10.6 | The configuration specifies a 96 Mbit/s focal-plane readout but no element that can receive it; the OBC buses carry at most 2 Mbit/s | adopt E8 (flash FPGA on the payload interface) into the baseline | P1; `payload.yaml` |
| S6-DR-19 | 11 | No telemetry shows the health of the payload FPGA's radiation mitigation | add corrected and uncorrectable counts and a reset cause to payload HK, with an event | `payload.yaml`; O1 |
| S6-DR-20 | 14 §14.5.3 | After a reset in the application the integrated simulator never returns to the application without a ground command: the engine cancels the OBC model's 10 s auto-boot; resets in the bootloader do auto-boot, so successive resets alternate. R-OBC-03's recovery clause fails on the integrated simulator | keep the pending auto-boot when the engine enters bootloader operations, and implement the manual's hold after three consecutive resets | `engine.py`, `obdh_basic.py`; manual 04; O1 |
| S6-DR-21 | 14 §14.5.3 | Memory faults leave no event in the event log: MEMORY_ERROR and MEMORY_SEGMENT_FAIL are overwritten in a single-slot variable; only counters and the reboot cause show them | queue memory events like OBC_REBOOT | `obdh_basic.py`; Ch 8 §8.6; instructor symptoms |
| S6-DR-22 | 14 §14.6.2 | The ground memory check's 16-bit length field limits a check to 65 535 bytes (configured limit 1 MiB; 9 requests per image), and its CRC-16 misses double-bit errors 32 767 bits apart in blocks longer than 4 093 bytes | 32-bit length field and a CRC-32 check type for images | `tc_catalog.yaml`, `service_dispatch.py`, `memory_map.yaml`; O1 |
| S6-DR-23 | 13 §13.3.1 | The 5.0 K rise of the avionics stack rests on the configured 0.6 W/K, which has no joint design or test behind it; published measurements of boards on corner standoffs are near 0.05 W/K (0.0125 W/K per spacer), where 3 W gives 60 K and the predicted hot board would be at +88 °C | measure the stack conductance on the engineering model in vacuum; carry 0.05 to 0.6 W/K until then; configuration unchanged by the author's ruling | S2, V1; `tcs.yaml` (not changed); thermal tools warn |


## E.1 Configuration and manual inconsistencies

The three inconsistencies the planning pass recorded are not findings of the design and are kept apart, as the series baseline directs.

**Table E.2** — Configuration and manual inconsistencies used throughout the volume.

| ID | What | Value used in S6 | Chapters |
|---|---|---|---|
| I1 | Manual 04 §8.1 says clock drift < 1 ms/day; configuration and manual 12 give 12 ppm (1.037 s/day) | 12 ppm | 9 |
| I2 | Manual 04 says the watchdog times out after 10 s; configuration 30 s | 30 s | 4, 12, 14 |
| I3 | Manual 04: three consecutive watchdog resets hold the OBC in the bootloader; FDIR declares an emergency at a total `reboot_count > 4`; the simulator implements only the second | both explained; see S6-DR-14 and S6-DR-20 | 4, 8, 14 |

## E.2 Shared series findings cited, owned elsewhere

S6 cites, without re-deciding, three findings of the series baseline that touch the OBC: the OBC red-high limit relative to part ratings (owned by S2; Chapter 13 shows the GR712RC is not the limiting part and proposes a −40 °C to +85 °C unit rating; since the ruling of 15 December 2026 `tcs.yaml` owns the hot limit at +50 °C warning and +60 °C limit, and the +70 °C and 65 °C values that Chapters 1 and 13 quote from `mcs/limits.yaml` and `fdir.yaml` disagree with it, S2-DR-21); the simulator SEU rate as a training acceleration (D3 owns the physical rate; Chapters 7 and 8); and the configured radiation shielding minimum of 2.5 mm Al-equivalent (D3; Chapter 7).
