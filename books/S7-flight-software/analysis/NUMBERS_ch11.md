# S7 Chapter 11 — number log (software maintenance in flight)

Run 2026-12-01: `python3 ch10_contacts.py`, then `python3 ch11_patch_uplink.py`.

| Quantity | Value | Unit | Label | Script | Inputs / note | Independent check |
|---|---|---|---|---|---|---|
| MEM_LOADs for 512 KiB | 1024 | TC | C | `ch11_patch_uplink.py` | H4a | = H4a; 1024 x 512 = 524288 |
| CLTU per 512-octet MEM_LOAD | 626 | octet | C | `ch11_patch_uplink.py` | H4b | = H4b; simulator encode_cltu gives 626 (sim_cltu_len) |
| TC packet | 528 | octet | C | `ch11_patch_uplink.py` |  | simulator build_tc_packet gives 528 |
| Streamed upload | 1282.0 | s | C | `ch11_patch_uplink.py` | H4c | = H4c; line bound 1048.6 s x 1.223 |
| Raw image at 4 kbit/s | 1048.6 | s | C | `ch11_patch_uplink.py` | raw image at line rate | 524288 x 8 / 4000 |
| Stop-and-wait upload | 2964.4 | s | C | `ch11_patch_uplink.py` | stop-and-wait on TM(1,1) | difference to streamed = 1024 x 1.643 = 1682.4 s |
| Stop-and-wait penalty per TC | 1.643 | s | C | `ch11_patch_uplink.py` |  | 1 s tick + 0.6395 s CADU + 3.4 ms light time |
| Max MEM_LOAD data in 1024-octet frame | 1001 | octet | C | `ch11_patch_uplink.py` | 1024 - 5 - 2 - 11 - 5 | 1024-5-2-11-5 |
| Best data length | 999 | octet | C | `ch11_patch_uplink.py` | highest image/CLTU efficiency within one frame | 1022-octet frame = 146 x 7 |
| Efficiency at best length | 0.848 | - | C | `ch11_patch_uplink.py` |  |  |
| Streamed at best length | 1236.5 | s | C | `ch11_patch_uplink.py` |  | 3.55 % below 512 |
| Stop-and-wait at best length | 2099.0 | s | C | `ch11_patch_uplink.py` | stop-and-wait at the best length | 29.2 % below 512 |
| Longest pass | 570.0 | s | C | `ch11_patch_uplink.py` | ch10_contacts.json; ttc.yaml comment says 514 s | O1 NUMBER_LOG 9.5 min |
| Passes if all longest | 2.25 | passes | C | `ch11_patch_uplink.py` | if every pass were the longest |  |
| Passes, routine, streamed | 4 | passes | C | `ch11_patch_uplink.py` | A11.1 60 s set-up per pass | walk of real pass list |
| Elapsed, routine, streamed | 1.29 | h | C | `ch11_patch_uplink.py` | from T-0 to last octet |  |
| Passes, routine, stop-and-wait | 9 | passes | C | `ch11_patch_uplink.py` | A11.1 60 s set-up per pass |  |
| Elapsed, routine, stop-and-wait | 2.82 | h | C | `ch11_patch_uplink.py` | from T-0 to last octet |  |
| Passes, LEOP, streamed | 3 | passes | C | `ch11_patch_uplink.py` | A11.1 60 s set-up per pass | fewer passes than routine because routine's first passes are short; elapsed longer |
| Elapsed, LEOP, streamed | 1.9 | h | C | `ch11_patch_uplink.py` | from T-0 to last octet |  |
| Passes, LEOP, stop-and-wait | 7 | passes | C | `ch11_patch_uplink.py` | A11.1 60 s set-up per pass |  |
| Elapsed, LEOP, stop-and-wait | 5.93 | h | C | `ch11_patch_uplink.py` | from T-0 to last octet |  |
| 4 KiB patch streamed | 10.02 | s | C | `ch11_patch_uplink.py` |  | 8 x 1.252 s |
| 4 KiB patch stop-and-wait | 23.16 | s | C | `ch11_patch_uplink.py` |  | 8 x 2.895 s |
| MEM_CHECKs for image | 16 | TC(6,9) | C | `ch11_patch_uplink.py` | 32 KiB slices, each representable in uint16 | uint16 length field |
| Full dump-and-compare at LOW | 309.7 | s | C | `ch11_patch_uplink.py` | whole image read back at LOW | 512 x 1047-octet TM(6,6) |
| At HIGH | 38.7 | s | C | `ch11_patch_uplink.py` | at HIGH | = LOW / 8 |
| CRC-16 undetected random error | 1.53e-05 | - | C | `ch11_patch_uplink.py` | random error pattern | 2^-16 |
| P11.5 CFDP streamed | 1249.9 | s | A | `ch11_patch_uplink.py` | streamed, no retransmission | [ASSUMPTION 16-octet PDU overhead in problem] |
| P11.7 stop-and-wait at 10 Hz | 2043.0 | s | C | `ch11_patch_uplink.py` | 0.1 s processing cycle | 1024 x (1.252+0.1+0.6395+0.0034) |

## Assumptions in force

- A11.1 60 s of each pass lost to acquisition and first commands; A11.2 every pass usable for uplink; A11.3 CLTU acquisition sequences and idle time ignored.
- Stop-and-wait: TC processed in the 1 Hz on-board cycle; TM(1,1) carried in the next LOW-rung CADU.
- TM frames carry no OCF (NUMBERS.md assumption), hence no CLCW for COP-1 streaming.
