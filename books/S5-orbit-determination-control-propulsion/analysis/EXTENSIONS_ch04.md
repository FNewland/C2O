# S5 — Chapter 4 values for the extensions register

No new EOSAT-1 extension is defined by Chapters 1–4. Chapter 1 uses X3 (OD accuracy) and X4 (thruster identity) and
Chapter 3 uses X7 (what-if sail, Problem 3.4) as already defined in EOSAT1_EXTENSIONS.md.

One assumption is used that belongs to V2 rather than to an EOSAT-1 extension, recorded here so the editor can route it:

| Item | Value used | Basis | Owner | Used in |
|---|---|---|---|---|
| Rideshare injection dispersion (3σ) | ±0.1° inclination, ±10 km altitude | `[ASSUMPTION]` typical of rideshare launches, to show the method; replace with the reference launcher's user-guide values (series baseline: Transporter-class, EXOpod Nova 6UXL) | V2 | Ch 4 §4.4, S5-DR-03, Problem 4.2 |

Proposed (for the editor, not an extension): an orbit-injection requirement "inclination 97.398° to 97.475°
(0.008° to 0.085° above 97.39°)" derived in ch04_injection.py for an LTAN tolerance of ±15 min over two years, if P1
adopts that tolerance.
