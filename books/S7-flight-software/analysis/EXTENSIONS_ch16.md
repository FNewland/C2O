# S7 Chapter 16 — proposed EOSAT-1 extension values

These complete extension E-8 (SDLS telecommand authentication), whose field lengths were left open.

| ID | Item | Value | Reasoning | Status |
|---|---|---|---|---|
| X-ch16-1 | SDLS profile, application TC VC | authentication only; SPI 2, IV 0, SN 4, pad length 0, MAC 16 octets (22 per frame) | Inside CCSDS 355.0-B-2 table 6-1 ranges; 4-octet SN never rolls over (1 176 years at 10 000 frames/day); 16-octet MAC suits a 128-bit block-cipher MAC | proposed; algorithm to be fixed against CCSDS 352.0-B (not verified for this edition) |
| X-ch16-2 | Anti-replay window | 8 frames | Tolerates 7 consecutive lost frames; P(run of 8 losses) = 10^-16 at 1 % frame loss | [ASSUMPTION] |
| X-ch16-3 | Keys | active and standby operational keys, a master key for key change, in protected non-volatile memory with no S6 access; a separate boot-loader key in the boot PROM | Recovery path independent of operational keys (WE16.3) | proposed |
| X-ch16-4 | Boot-loader channel | unauthenticated set narrowed to TC[17,1], TC[3,27] (SID 11), TC[20,1], OBC_BOOT_APP, OBC_DIAGNOSTIC; the rest of the present boot-loader set authenticated with the PROM key, with an unauthenticated fallback only after a recovery timer of several days without a valid command | WE16.3: 15 of 22 present entries usable for denial, integrity, resource or irreversible attacks | proposed as design-review finding; affects O1 recovery cards |
