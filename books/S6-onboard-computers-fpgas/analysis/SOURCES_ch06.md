# S6 Chapter 6 — sources to merge into SOURCES.md

Format as SOURCES.md. Verified 2026-12-01 with WebSearch/WebFetch.

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| Davis-2007 | Davis, R. I., Burns, A., Bril, R. J., Lukkien, J. J., "Controller Area Network (CAN) schedulability analysis: Refuted, revisited and revised", *Real-Time Systems*, 35(3), 239–272, 2007, doi:10.1007/s11241-007-9012-7. | https://link.springer.com/article/10.1007/s11241-007-9012-7 | Open (Springer open access, CC BY-NC) | 2026-12-01 | Ch 6 §6.2.1: worst-case CAN frame length with bit stuffing, $g + 8s + 13 + \lfloor (g+8s-1)/4 \rfloor$ bits ($g$ = 34 standard, 54 extended), used for the bus-load calculation. Metadata confirmed on the publisher page and White Rose eprint 2423; the formula itself is derived in the chapter from the frame field count and checked by enumeration in `ch06_can_load.py`. |

Still wanted (not cited): Bosch *CAN Specification 2.0* public PDF; ECSS-E-ST-50-14C (discrete interfaces) — §6.6 is written without citing it.
