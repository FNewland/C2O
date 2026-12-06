# Appendix F — Register of Design-Review Findings

Where the analysis of a chapter exposed a problem in the EOSAT-1 baseline or in this volume's EOSAT-1/AIS extensions (E1–E7), the chapter presents it as a design-review finding with its options, the analysis behind them and a recommendation. This register collects all of them under their final identifiers, in the form `P2-DR-nn` that the series baseline sets for every volume. Cross-volume references use the full identifier.

The chapters were drafted in parallel, and three findings first appeared under provisional numbers. The "Drafted as" column keeps the provisional number for traceability to the drafting logs in `analysis/CHANGES_ch05.md` and `CHANGES_ch06.md`; the chapters now use the final identifiers throughout.

None of the findings changes the simulator configuration. Each is a recommendation for the author and for the owner volume named in the register. The what-if studies of Chapters 7, 9, 10, 11, 12 and 13 (ADS-B, radiometer, radio occultation, reflectometry and SAR on the EOSAT-1 bus) produced observations about those payloads, recorded in their chapters, but no findings against the baseline, because none of them is part of it.

Table F.1 is the register.

**Table F.1** — Design-review findings of P2, *RF Payloads*.

| Final ID | Drafted as | Chapter | Subject | Finding | Recommendation | Owner / affects |
|---|---|---|---|---|---|---|
| P2-DR-01 | P2-DR-01 | 1 (§1.5.3) | Mass | EOSAT-1/AIS adds 0.30 kg (E6), giving 12.678 kg wet, 0.678 kg above the 12.00 kg CDS figure that the baseline already waives within the 6UXL slot | Book the 0.30 kg against the dispenser slot limit as a variant waiver, or, if the author releases it, against the 0.33 kg the iodine thruster saved; replace E6 by datasheet masses at the first design review | P2; V2 (slot figure), D2 |
| P2-DR-02 | P2-DR-02 | 1 (§1.5.3) | Downlink rung | At the assumed 10⁶ messages/day, decoded AIS (48.0 MB/day) exceeds the LOW rung's daily capacity; it cannot rely on routine-rate passes | Play AIS back on HIGH passes, with the receive duty as the operational lever (Chapter 15) | P2; S8, O1 |
| P2-DR-03 | P2-DR-03 | 3 (WE3.3) | Zenith monopole and star tracker | The +Z monopole (E2) stays outside st1's field of view but enters its 25° baffle exclusion cone over its top 0.112 m (minimum angle 19.5°) | Tilt the monopole 12° towards +Y (29.4° and 29.8° from st1 and st2, no coverage loss, 0.123 m from the +Y wing sweep), confirmed by a stray-light analysis; amend E2 | P2 (E2); S4 (star trackers) |
| P2-DR-04 | P2-DR-04 | 4 (WE4.2) | UHF beacon blocks the AIS front end | With no filter ahead of the LNA (E3) and an assumed 20 dB isolation, the 1.0 W beacon drives the LNA 12.0 dB into compression on every transmission, 2880 times a day; the S-band at 5 W comes within 2.3 dB of compression | A seventh-order LC low-pass (230 MHz) ahead of the LNA: 39.1 dB rejection at 437.5 MHz for 0.30 dB of noise ($T_\mathrm{sys}$ 397.9 K); amend E3; measure the isolations on the flight configuration | P2 (E3); S8 (beacon) |
| P2-DR-05 | P2-DR-05 | 4 (WE4.1) | OBC clock harmonic | The second harmonic of the 80 MHz OBC clock falls at 160.000 MHz, inside the preselector passband, 1.975 MHz from AIS 1 | A radiated-emission limit at the monopole terminals (IR-EMC-01) verified on the integrated spacecraft; narrow the preselector if the test fails | P2; S6 (OBC clock) |
| P2-DR-06 | P2-DR-51 | 5 (WE5.1) | Downlink capacity of NUMBERS H5 | H5's HIGH capacity (370.8 MB/day) is an upper bound; station overlap, the 10° HIGH policy and frame and housekeeping overhead leave 196.4 MB/day for payload data, so decoded AIS takes 24.4 % of it against the 13 % quoted from H5 | Replace H5's HIGH figure by 196.4 MB/day; plan HIGH time explicitly between the imager and AIS and switch the receiver off over land and low-traffic sea | P2 (NUMBERS, E5); O1 (planner) |
| P2-DR-07 | P2-DR-61 | 6 (WE6.2) | Diversity claim in E2 | E2 says NorSat-1 "roughly doubled its ship count" with a second antenna; the source gives ×1.51 in ships and ×1.83 in messages for the Mediterranean and ×1.01 in ships over the North Atlantic | Amend E2's reasoning to the published factors; the two-monopole design stands | P2 (E2) |
| P2-DR-08 | P2-DR-62 | 6 (WE6.1) | Single-pass capacity | On AIS 1 and AIS 2 alone the 80 %-detection capacity at 513 km is about 1540 ships in view, which busy seas exceed | Make the long-range channels 75/76 (message 27) part of the E1 baseline: four more DDC chains, no new hardware; single-message success of message 27 at 1500 ships 0.80 | P2 (E1) |
| P2-DR-09 | new | 14 (WE14.2) | Verifiability of IR-RF-01 | With the P2-DR-04 filter the predicted $T_\mathrm{sys}$ is 397.9 K against the 400 K of IR-RF-01; a Y-factor test with a ±0.2 dB noise source brackets it between 380 K and 417 K, and showing the 2.1 K margin would need an ENR known to 0.023 dB | Relax IR-RF-01 to 420 K (22.1 K margin) as a design check and make the end-to-end sensitivity at 20 % PER (−118.8 dBm predicted) the verified performance requirement | P2 (Table 1.5); V1 (test specification) |
| P2-DR-10 | new | 14 (§14.5.1) | TVAC range against IR-THM-01 | For the IR-THM-01 operating range (−20 °C to +50 °C), the protoflight TVAC range by GEVS and by ECSS (via `tools/testlevels`) is −30 °C to +60 °C, which coincides with the requirement's non-operating limits: zero margin | Set the operating range from S2's predicted payload temperatures, derive the test range from it, and place the non-operating limits at least 5 K outside the protoflight range | S2 (IR-THM-01 values); P2, V1 |

*[Source: chapters as listed; analysis in `analysis/NUMBERS_ch01.md`, `NUMBERS_ch03.md`, `NUMBERS_ch04.md`, `NUMBERS_ch05.md`, `NUMBERS_ch06.md`, `NUMBERS_ch14.md`]*

## F.1 How the findings interact

Several findings change the same items, and the editor should apply them together.

- **E3 and IR-RF-01.** P2-DR-04 adds a filter that costs 0.30 dB and raises $T_\mathrm{sys}$ from 371.3 K to 397.9 K; P2-DR-09 shows that the resulting 2.1 K margin to IR-RF-01 cannot be verified by test. Adopting the filter without relaxing IR-RF-01 leaves a requirement that the flight unit can meet but no test can show.
- **E1, E5 and the downlink plan.** P2-DR-02 and P2-DR-06 both concern the share of HIGH capacity that decoded AIS takes; P2-DR-08 adds message 27, which raises the message count slightly in busy areas. Chapter 15's day plan (WE15.1) shows that a high-latitude receive plan takes 6.1 % of HIGH and continuous reception, with 20 images a day, 67 %.
- **E2.** P2-DR-03 changes the direction of the zenith monopole; P2-DR-07 changes only the reasoning recorded for the two-monopole choice. The coverage and diversity results of Chapters 3 and 6 were computed for the E2 layout; Chapter 3 shows that the recommended 12° tilt does not reduce coverage.

## F.2 Findings owned elsewhere that this volume uses

The series baseline lists findings owned by other volumes that P2's analyses touch. P2 uses the configured values as they stand and does not repeat these findings: the S-band PFD against the ITU Article 21 limits and the UHF beacon band (L1, S8), the first transmission before the CDS 45-minute rule (V2, V1), and the battery and array findings of S3. Chapter 13's battery model uses the configured internal resistance of 0.05 Ω; its result (the bus falls below the load-shed level 5 s into a 2 kW SAR take) is a property of the what-if radar and not a finding against the baseline.
