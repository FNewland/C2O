# EOSAT-1 extensions proposed in Chapter 6 (dating of the X-10 changes)

Status: proposed 2026-12-01. The end state of every change is the current configuration; only the dates and IDs
are new. The as-flown history in the configuration comments dates the disposal reversal 2026-10-30 (after T0);
D2 re-dates it inside Phase C/D for the CM narrative and says so in the text.

| ID | Change | Raised | CCB | Basis in config |
|---|---|---|---|---|
| ECR-001 | Imager re-ruled: 8192 px, 5.5 µm, 84.5 mm (240 km swath at 450 km); image 800 MB → 4 MiB | 2024-04-22 | 2024-05-06 | payload.yaml ruling notes, defect #82 |
| ECR-002 | Declared orbit 450 → 513 km | 2024-06-03 | 2024-06-24 | mission.yaml, prop.yaml |
| ECR-003 | OBC line 15 → 6 W | 2024-07-15 (PDR RID) | 2024-09-09 | eps.yaml |
| DCR-004 | FPA cooler line in eps.yaml restored 10 → 15 W (documentation correction via NCR) | 2025-02-17 | 2025-02-24 | eps.yaml |
| ECR-005 | Disposal burn added (34.3 m/s) | 2025-03-17 (CDR RID) | 2025-04-28 | prop.yaml (as-flown ruling 2026-10-30) |

Reconstructed SRR state (S0): 450 km, drag make-up 42.6 m/s/2 yr (prop.yaml "was" value), no disposal,
OBC 15 W, cooler billed 10 W, imager 5000 px × 20 µrad (9.0 m GSD, 45 km swath at 450 km), image 800 MB.
Assumption: the non-drag ΔV lines (6.1 m/s) are the same at 450 km.

Review assignment used in Chapters 7–8: SRR = S0, PDR = S2, CDR = S4, QR = AR = S5.
Baseline tags proposed: `eosat1-SRR`, `eosat1-PDR`, `eosat1-CDR`, `eosat1-AR`, `eosat1-ORR`.
