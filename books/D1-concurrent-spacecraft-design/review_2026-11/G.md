# G — EOSat-3U second CDF iteration (ruling 22), 27 Nov 2026

Every changed number comes from `review_2026-11/G_calc.py` (`python3 -I review_2026-11/G_calc.py`). That script extends E_calc.py: it keeps the same battery fits and sizing chain and uses the C.md cost factors. Each EN edit is mirrored in FR. FR uses NNBSP before ; ? » and NBSP before : and %, in `k\$ CA`, and between a number and its unit. I did not run `build_oer.py`. Prose was changed only in the teaching-point paragraph (Ch 12 §12.5.3) and in the sentences whose numbers changed; P2's rewording was respected because every edit was re-read and matched exactly just before it was made.

## 1. What changed (product, old → new, datasheet)

| Item | Old (E baseline) | New | Source |
|---|---|---|---|
| Payload | Custom telescope, 1.50 kg, 5.0 W, 237 kCAD | **Simera Sense MultiScape100**: 1.26 kg, 7.0 W imaging / 3.25 W idle (switched off outside Imaging), 95 mm aperture, 4.75 m GSD, 19.4 km swath at 500 km, 7 VNIR bands (450–900 nm) + pan, 4 used, 128 GB store; 92 kCAD (illustrative). Meets Ch 5 §5.6.1: GSD ≤ 10 m, red + NIR, aperture ≥ 80 mm (SSR-PL-002a). Ch 4: ≥ 4 bands. Raw rate check: 4084 px × 1495 lines/s × 4 bands × 10 bit = 244 Mbit/s ≈ the book's 240 Mbit/s, so the data budget input is unchanged | simera-sense.com/products/multiscape100 (product page) |
| S-band TX | "Endurosat-class" 2 W RF, 11 W DC (proxy), 0.25 kg, RX 1.2 W, LDPC, 5 Mbit/s | **AAC Clyde Space PULSAR-HSTX-C**: 24–30 dBm, run at 30 dBm (1 W), < 5 W DC, < 100 g, QPSK + conv. r = 1/2, up to 8 Mbit/s (taken as the channel rate → 4 Mbit/s information); 19 kCAD | Pulsar-HSTX datasheet, released 6 June 2023 |
| TT&C uplink | S-band receiver (1.2 W, always on) | **GomSpace NanoCom AX100** UHF (0.18 W RX, 2.64 W TX, 24.5 g) plus an in-house λ/4 monopole (20 g); the beacon is counted at 3 % duty → 0.26 W | gs-ds-nanocom-ax100 rev 3.3 (already ref 30) |
| Solar array | HaWK 17A-42 (42 W, 0.424 kg, 39 kCAD) | **HaWK 17Z-36**: 36 W BOL for two wings, 95 W/kg → 0.379 kg; 35 kCAD | mmadesignllc.com/specs-table |
| Thermal | missing from the list | Heaters, thermistors, MLI: 0.050 kg, 5 kCAD (matches the parametric 0.05 kg) | — |
| Wheels, NST, MTQ, SS, OBC, EPS, BP4, structure | unchanged | RW-0.01: full datasheet values now quoted (0.25 W steady at 18 mN m s); ref 24 URL updated | RW-0.01 Data Sheet v3.0, 2 Aug 2024 (rocketlabcorp.com — now fetchable) |

**Operating rules** (stated in Ch 12 §12.5.3):
- Slews are made in Nominal before the imaging window.
- During Imaging the wheels hold the track at 0.25 W each and the MTQs are off.
- No slews during a pass.
- The imager is powered only in Imaging.
- The OBC is at 2.3 W whenever it moves payload data.

Ch 8 Table 8.4 has been re-baselined from these product classes, and an EPS row was added:
- Safe 4.0 W
- Nominal 5.0 W
- Imaging 13.5 W
- Downlink 10.0 W
- Eclipse 4.5 W
- Orbit average 6.01 W

## 2. EOSat-3U budgets, before → after

| Budget | First iteration (E) | Second iteration (G) | Status |
|---|---|---|---|
| CBE / MEV | 4.06 kg; uniform 20/20 → 5.84 kg | 3.72 kg (+1 % vs parametric 3.68 kg; AOCS +67 %, imager −16 %). Item by item (5 % COTS, 10 % imager, 20 % harness and thermal) → MEV 4.79 kg; uniform → 5.35 kg | — |
| Mass margin | 0.16 kg (2.6 %) **red** | 1.21 kg (**20.1 %**) green, just; uniform 0.65 kg (10.8 %) amber | Green (rests on maturity evidence) |
| Safe / Nominal / Imaging / Downlink / Eclipse | 4.6 / 5.6 / 16.6 / 20.5 / 5.1 W against 2 / 4 / 8 / 10 / 3.5 W | 3.7 / 4.7 / 13.0 / **11.0** / 4.2 W against 4 / 5 / 13.5 / **10** / 4.5 W | Downlink **red (−1.0 W), left open**; others green |
| Orbit average | 7.55 W (4.63 W allocated) | 5.75 W (6.01 W allocated) | — |
| Array (Ch 9, from the allocations) | 16.0 W BOL, 0.053 m² | 18.49 W EOL, **21.45 W BOL, 0.0704 m²** (two wings) | — |
| Array (Ch 12 re-run, from the equipment) | 31.0 W against 38.7 W (20 %) amber | 20.5 W BOL, 0.067 m², against 33.1 W at 23° → 12.6 W (38 %) | Green |
| Battery, Ch 9 | 3.5 W eclipse; 20 Wh at 11 % DoD | 4.5 W eclipse; minimum 14 Wh on energy; **22 Wh** at 12.9 % DoD → NMC 29 000 / NCA 20 000 cycles (NCA margin 19 %); with fade 0.157 → 20 000 | — |
| Battery, Ch 12 | ≥ 23 Wh against 43 Wh, DoD 7.5 % | ≥ 19 Wh against BP4 43 Wh, DoD 6.1 % | Green |
| Link (Ch 11) | 2 W, EIRP 7.5 dBW, C/N₀ 83.4 dBHz; 17.4 dB at 1 Mbit/s, 10.4 dB at 5 Mbit/s | 1 W, EIRP 4.5 dBW, C/N₀ 80.4 dBHz; 13.4 dB at 1 Mbit/s; **7.4 dB at 4 Mbit/s**; power-limited maximum 11 Mbit/s | Green |
| Data volume | 956 MB/day against 720 MB/day (33 %) | **765 MB/day against 720 MB/day (6 %)**; 3-day backlog clears in 48 days (was 9) | **Amber, left open** |
| Thermal single node (Ch 9) | Q_int 10 / 2 W: +91 / −53 °C; heater 8.0 W; ΔT 7.8 °C | Q_int 13.5 / 4.0 W: **+96 / −40 °C**; heater 6.0 W; ΔT **6.9 °C** → +13 °C | — |
| Hardware cost | ≈ 494 kCAD against 505 kCAD (2 %) **red** | **≈ 360 kCAD** (359.8) against 505 kCAD: 145 kCAD (29 %) | Green |
| Ch 16 bottom-up | 720.8 kCAD (hardware 253.6, from a different configuration) | **867.3 kCAD** (hardware 359.7 = Ch 12 list; I&T 43.2, SW 28.8, PM 46.8, launch 307.7, ground 18.0, ops 63.1) | — |
| Ch 16 parametric | 777 kCAD | 777 kCAD, unchanged; bottom-up is now 12 % above it, and the text explains why (AOCS ≈ 1.8 × its class price) | — |
| S-curve | P50 725, P70 756, P80 775; reserve 51 (7 %); CBE at P47 | **P50 872, P70 906, P80 927; reserve 55 (6 %)**; CBE at P47; P80/P50 1.06 | — |
| §16.1.5 CER | 0.79 / 0.92 / 0.31 / 1.50 kg | 0.75 / 0.92 / 0.21 / 1.26 kg → CER 270 / 840 / 370 / 2940; ratios 11 / 13 / 12 / 37 | — |
| Pointing, structure | unchanged (NST kept) | unchanged | Green |

## 3. Items deliberately left open (teaching point, Ch 12 §12.5.3)

1. **Downlink-mode power, red (11.0 W against 10 W).**
   - Cause: the allocation gave the OBC its idle 1.0 W in Downlink, but the OBC runs at full load while it streams 4 Mbit/s.
   - Physical impact: none. The array is sized on the 13.5 W imaging peak, and a pass in eclipse costs ≈ 0.1 Wh.
   - Why it still matters: the allocation is a broken contract with the thermal model and the battery sizing.
   - Options:
     - re-baseline the allocation to 11 W, with the thermal engineer's agreement;
     - let the transmitter read the imager's store directly;
     - inhibit heaters during the pass;
     - run the transmitter at 27 dBm (4.4 dB margin left), which needs the vendor's DC figure at that setting.
2. **Data budget, amber (6 % margin).**
   - Cause: the power fix moved the problem here. With convolutional r = 1/2 coding and an 8 Mbit/s channel, the rate drops from 5 to 4 Mbit/s.
   - Options:
     - a second ground station or a higher-latitude one (six passes give 918 MB/day);
     - a DVB-S2/LDPC transmitter of similar DC power;
     - stronger compression or on-board cloud rejection;
     - a ConOps cap of 4 × 1 min imaging per day.
3. **Mass reserves if the item-by-item maturity classes cannot be substantiated:**
   - 3 wheels instead of 4: −0.12 kg, but no fault tolerance;
   - a 2-cell battery: ≈ −0.13 kg; 22 Wh still passes the cycle-life check;
   - a CubeStar-class tracker (47 g, 0.165 W, 0.02° 3σ; new ref 34): −0.30 kg and −1.3 W, but the pointing budget must be re-checked.

The Ch 8 and Ch 9 cross-references were rewritten to match: the Table 8.4 caption, the Ch 9 caution paragraph and the Ch 18 Table 18.1 lead-in.

## 4. Figures (EN + FR regenerated, all inspected visually)

The smallest printed text is ≥ 6.5 pt (`measure_fonts.py`):

| Figure | Change | Smallest text EN / FR |
|---|---|---|
| fig_link_budget | 1 W, 4 Mbit/s, conv. r = 1/2 | 7.01 / 6.77 pt |
| fig_solar_array | point at 21.45 W → 0.070 m² | 7.44 / 7.44 pt |
| fig_battery_dod | point at 22 Wh, 13 % → 29 k cycles | 7.42 / 7.06 pt |
| fig_cost_scurve | new elements; x-axis 720–1040 | 7.28 / 7.28 pt |

In `i18n_fr_strings.py`, 12 single entries were replaced.

The following were checked and need no change:
- fig_power_modes: illustrative; not tied to Table 8.4.
- fig_mass_budget: generic 8.5 kg distribution.
- fig_data_volume: already has an "S-band 4 Mbit/s" bar, 0.96 GB/day without overhead, above EOSat's 0.72 GB.
- fig_bom_tree: illustrative "3U CubeSat"; old AOCS/TTC/payload values, captioned as representative, not EOSat.

## 5. Edited lines (EN, with matching FR lines)

- **Ch 04**:
  - Table 4.1 caption: nominal 5 W.
  - Table 4.1 rows: Safe 4 W, Imaging 13.5 W.
  - Problem 9: 5 W and 4.5 W.
- **Ch 08**:
  - §8.4.3 sentence giving the totals.
  - Table 8.4: all rows, plus the new EPS row and caption sentence.
  - §8.4.4 example table and the sentence below it (13.5 W, 4.5 W).
  - §8.5 table, Comms cell: "S-band downlink + UHF TT&C".
- **Ch 09**:
  - §9.2 worked example: Given, Steps 2–5, area text, SuperDove sentence, caution paragraph.
  - Fig 9.3 and Fig 9.4 captions.
  - §9.3 battery example: Given, Steps 1–4, fade.
  - §9.4.11: hot case (Q_int, Q_in, T); cold case (Q_int, Q_in, T); heater value and sentence; transient (Q_net, ΔT, +13 °C).
  - Problem 5: 6.01 W.
- **Ch 11**:
  - §11.8.1 table, lines 1, 4, 13, 15, 16 and 18; the Result line; the maximum-rate line; the channel-limit paragraph.
  - Fig 11.5 caption.
  - §11.9: capacity heading, equation, Result and Sensitivity.
- **Ch 12**:
  - §12.3.3 storage example: 765 MB; backlog 48 days.
  - §12.5.2: refs 20–33; table rows (solar, RW, S-band TX, S-band antenna, new UHF radio, UHF antenna, payload, thermal, total); the TX/imager note; the parametric-comparison paragraph; mass budget block and the uniform-screen paragraph.
  - §12.5.3: operating-rules sentences; mode table; orbit-average and re-run paragraph; closure table (mass, array, imaging, downlink, battery, link, data, cost rows); cost paragraph; **teaching-point paragraph rewritten**.
  - Problem 8.
  - Refs: 22 and 24 updated; 32–34 added.
- **Ch 13**:
  - §13.6 comparison table: hardware 360, total 867 / 777.
  - Problem 3: 4.79 kg.
  - Problem 9: 867 kCAD.
- **Ch 16**:
  - §16.1.5 table: 3 mass/CER/ratio rows plus the payload row.
  - §16.1.6 bottom-up column, notes, totals and the sentence below the table.
  - Fig 16.3 caption.
  - §16.4.1 "P80 ≈ 1.06 × P50".
- **Ch 17**:
  - §17.2 option sentence: 4 Mbit/s, 765 MB/day, 6 %.
  - Problem 9: 4 W and 22 Wh.
- **Ch 18**:
  - §18.2.1 lead-in: 4.5 W and the downlink open item.
  - Table 18.1: 4.0 / 5.0 / 13.5 / 1–4 Mbit/s / 4.5.
  - Safe and eclipse check bullets.
  - Thermal bullet: 6.9 °C.
  - Summary row.
  - Problem 3: 4.0 W and 4.5 W.
- **Ch 19**: Problem 7, 4 W safe load.
- **Ch 21**:
  - Data-rate bullet: 765 / 720, 6 %.
  - Power worked numbers: 18.5 W, 0.070 m², 13.5 W.
  - Link worked numbers: 7.4 dB at 4 Mbit/s.
- **Ch 22**:
  - V.10 verification: 1 W, 80.4 dBHz, 4 Mbit/s, 7.4 dB, EIRP 4.5 dBW.
  - V.11 EOSat case: 13.5 / 4.5 W → 18.5 / 21.45 W, 0.0704 m².
  - V.12 check: 4.5 W, 11.3 Wh, 22 Wh at 13 %.
  - Data-budget check: 4 Mbit/s, 765 MB/day, 6 %.
- **Figures**: `fig_link_budget.py`, `fig_solar_array.py`, `fig_battery_dod.py`, `fig_cost_scurve.py`, plus the 12 `i18n_fr_strings.py` entries.

A book-wide grep for the old values (4.63, 7.55, 16.6/20.5 W, 0.053, 16.0 W, 42 W, 38.7, 4.06, 5.84, 5.41, 2.6 %, 9.9 %, 494, 720.8, 253.6, 725/756/775, 956, 10.4 dB, 83.4, 17A-42, 23 Wh, 20 Wh) finds them only where they are meant: the first-iteration history in the teaching paragraph, the SuperDove real-mission lines, and ref 22, which lists 17A-42 for comparison.

## 6. For the author / lead

1. **PULSAR-HSTX-C data rate.** The "up to 8 Mbps" figure is taken as the channel rate, giving 4 Mbit/s of information at r = 1/2. If AAC means 8 Mbit/s of information, the data budget would turn green; confirm with the vendor. DC power and mass are datasheet upper bounds.
2. **Prices.** All prices remain illustrative (imager 58 kEUR, TX 12 kEUR, wings 22 kEUR); no vendor publishes them.
3. **Ch 5 §5.6.1 example.** SR-LINK-001 asks for "≥ 2 GB/day" and SSR-LINK-001a for an "X-band transmitter ≥ 2 W". Both conflict with the EOSat-3U design (S-band, 720 MB/day). This is P1's prose; not edited.
4. **Ch 4 §4.8.3 and Ch 9 §9.2.1.** Ch 4 says "7–25 W for a 3U with deployable panels" and the Ch 9 table gives "dual deployable 3U ~25 W". The selected HaWK wings give 36 W (42 W in E's baseline). Generic prose; not edited.
5. **Magnetorquer desaturation.** As in E's baseline, desaturation in Nominal is not counted in the Nominal mode power. At full drive it would add up to 1.47 W while it runs.
6. **fig_bom_tree.** It still shows old illustrative 3U values (AOCS 66.3 kCAD XACT class, payload 600 g). Re-align it to the Ch 12 list if desired.
