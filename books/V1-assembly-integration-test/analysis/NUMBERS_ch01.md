# V1 Chapter 1 — number log

Script: `analysis/ch01_equipment_inventory.py` (run 2026-12-01; reads `sim/configs/eosat1/` read-only).
Rerun: `python3 books/V1-assembly-integration-test/analysis/ch01_equipment_inventory.py`.

| ID | Quantity | Value | Unit | Inputs | Independent check | Label |
|---|---|---|---|---|---|---|
| C1.1 | Inventory rows (Table 1.3) | 11 | – | eps, payload, aocs, ttc, prop, tcs YAML | – | read |
| C1.2 | Sum of thermal-network `mass_kg` nodes | 9.48 | kg | `tcs.yaml` network.nodes | hand sum 3.2 + 1.49 + 2.14 + 0.35 + 0.30 + 1.1 + 0.9 | calculated |
| C1.3 | Dry mass, route A (nodes + battery 0.6 + prop dry 1.15) | 11.23 | kg | C1.2; `tcs.yaml` comments | equals inventory sum; equals series baseline 11.23 kg | calculated |
| C1.4 | Dry mass, route B | 12.00 | kg | `prop.yaml` sc_dry_mass_kg; `aocs.yaml` mass_kg | two files agree | read |
| C1.5 | Unallocated dry mass (V1-DR-01) | 0.77 (6.4 %) | kg | C1.4 − C1.3 | series baseline 0.77 kg; with 0.056 kg catbed estimate 0.71 kg (NUMBERS H6.3) | calculated |
| C1.6 | Route A with catbed estimate | 11.29 | kg | C1.3 + 50 J/K ÷ 900 J/(kg K) | NUMBERS H6.3 | calculated (estimate) |
| C1.7 | Wet mass; excess over CDS 6U 12.00 kg | 12.40; 0.40 (3.3 %) | kg | prop.yaml | NUMBERS H6.1, H6.2 | calculated |
| C1.8 | Largest contributors: structure, wings, panels | 3.20 (26.7 %), 2.14 (17.8 %), 1.49 (12.4 %) | kg | tcs.yaml | sum within C1.3 | calculated |
| C1.9 | Four RW-0.03 wheels; remainder of AOCS node | 0.74; 0.16 | kg | `aocs.yaml` comment ~185 g/wheel; tcs.yaml aocs 0.9 kg | 4 × 0.185 | calculated |
| C1.10 | Power lines; on at power-up | 9; 2 (obc, ttc_rx) | – | `eps.yaml` power_lines | – | read |
| C1.11 | Total cell area | 0.438 | m² | `eps.yaml` solar_panels | O1 Table 2.1 0.438 m² | calculated |
| C1.12 | Separation timer | 1800 s = 30 min | s | `simulation.yaml` | O1 Table 12.1 | read |
| C1.13 | Heritage tally: category B items / mass; C items / mass | 7 / 8.63 kg (77 %); 4 / 2.60 kg (23 %) | – | Table 1.3 categories (V1-X01, V1-X17) | 8.63 + 2.60 = 11.23 | calculated |
| C1.14 | AIT campaign duration; environmental block share | 85 d; 22 d (26 %) | working days | `ch04_ait_schedule.py` | see NUMBERS_ch04 | calculated |
| C1.15 | Problem 1.6: CG shift from unallocated mass along Z | ± 11.4 (16 % of ± 70 mm) | mm | 0.77 kg × 183 mm ÷ 12.40 kg `[ASSUMPTION: rest of spacecraft CG at centre]` | dimensional: kg·mm/kg | calculated |
| C1.16 | Problem 1.7: second transponder share of gap | 0.25 kg = 32 %; 0.52 kg (68 %) remains | kg | `eps.yaml` comment 246 g, rounded 0.25 kg | – | calculated |
