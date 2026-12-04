# S7 Chapter 11 — proposed EOSAT-1 extension details

Refinements of extension E-7 used in Chapter 11. No configuration value is changed; the editor merges.

## E-7a Image selection storage and protection

| Item | Proposed value |
|---|---|
| Selection register | In the configuration store (`config`, 0x00200000), written as a word and its bitwise complement; a pair that is not complementary is treated as "default (A)" and raises an event |
| `OBC_SELECT_IMAGE` | Critical two-step command (arm, then execute within a short window; any other command disarms) [EXTENSION] |
| Fallback rule | Boot the selected image while it passes its CRC-32 and has caused fewer than two consecutive watchdog resets; else the other image under the same conditions; else stay in the boot loader with `boot_state = 3` |
| Probation | A new image is not made the default until it has run through all modes under ground watch; the previous image is not overwritten before then |

**Reasoning.** Chapter 11 §11.4 needs a selection that survives a reset, is not stored in the image it selects, and cannot be corrupted into a valid-looking wrong value; the complement pair is the usual protection. The two-reset fallback combines E-7's CRC fallback with the consecutive-reset counter of Chapter 9 (finding S7-DR-32).

**Consistency check.** Uses only the existing `config` region and the boot states 0–3 of manual/04_obdh.md §3. Function number to be assigned by the simulator owner, as E-7 already states.

## E-7b Illustrative software version

`sw_version` 0x030C is used in worked example 11.1 as the version of a hypothetical new image; the flying image reports 0x030B (`obdh.yaml` param 0x030B). Illustrative only.
