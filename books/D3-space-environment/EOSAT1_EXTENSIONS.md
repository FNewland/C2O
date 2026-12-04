# D3 — EOSAT-1 extensions

Values *The Space Environment and Its Effects* needs that the EOSAT-1 configuration (`sim/configs/eosat1/`) does
not define. Each is defined once here, marked `[EXTENSION X-n]` at first use in the text, and kept consistent with
the configs. The editor reconciles extensions across volumes; these are proposals until ruled.

Status key: **P** proposed; **TBC** value to be confirmed by a D3 analysis before chapters quote it.

## X-1 Minimum aluminium-equivalent shielding around the avionics — 2.5 mm Al (P, TBC)

- **Value.** 2.5 mm Al-equivalent (0.675 g/cm²) minimum line-of-sight shielding to the OBC from any direction, made
  up of the 6U structure wall plus stack boards; the OBC stack sits at the bus centre in X and Y, mid-height in Z.
- **Reasoning.** Dose–depth (Ch. 6), internal charging (Ch. 9) and MMOD (Ch. 15) all need a wall thickness, and no
  config defines one. 2.5 mm is the common reference thickness of published LEO dose comparisons (the 2.54 mm
  point used by STEINER2025 per D1 Ch. 7) so EOSAT-1 results can be compared directly.
- **Source.** Reference thickness convention from published dose tables (D1 §7.6.1 citing STEINER2025); geometry
  from `geometry.yaml` (bus 0.100 × 0.226 × 0.366 m).
- **Consistency check.** Mass: a 2.5 mm Al skin over the full 6U envelope (2 × (0.0827 + 0.0366 + 0.0226) m²
  = 0.284 m²) would weigh 1.9 kg, inside the 3.2 kg "structure" node of `subsystems/tcs.yaml`; in practice the wall
  is thinner (1–1.5 mm panels) and the stack, battery and payload supply the rest, which the Ch. 6 sector analysis
  quantifies. If the sector analysis shows less than 2.5 mm in some directions, the extension becomes a spot-shield
  requirement rather than a wall thickness.

## X-2 OBC processor part — Frontgrade Gaisler GR712RC (LEON3FT) (P)

- **Value.** OBC-A and OBC-B use the GR712RC dual-core LEON3FT; TID rating 300 krad(Si); SEL immunity per vendor;
  EDAC on SRAM/PROM (BCH) and SDRAM (Reed-Solomon).
- **Reasoning.** `manual/04_obdh.md` specifies "LEON3-FT (rad-hardened SPARC)" at 80 MHz without naming a part;
  SEE and TID examples need a real, openly documented device.
- **Source.** GR712RC product page and data sheet rev. 2.5 (SOURCES GR712RC).
- **Consistency check.** LEON3FT core and rad-hard claim match the manual; 80 MHz is within the part's operating
  range (to confirm from the data sheet); 256 MB EDAC RAM per OBC (manual) must be checked against the GR712RC
  SDRAM controller's addressable range when the data sheet is read; if it exceeds it, the editor rules on memory
  size or part. Power: the manual's OBC line (`eps.yaml obc_power_w` 6 W including 3 W EPS housekeeping) is
  consistent with a 1–2 W class processor board.

## X-3 OBC memory EDAC organisation and background scrub period — RS EDAC on SDRAM, scrub every 24 h (P, TBC)

- **Value.** SDRAM protected by the GR712RC Reed-Solomon EDAC (32 data + 16 check bits); autonomous background
  scrub of the full 256 MB every 24 h, in addition to the commanded `OBDH_MEMORY_SCRUB`.
- **Reasoning.** NUMBERS.md H5: at the simulator's upset rate, a 24 h scrub keeps uncorrectable words to about
  5 × 10⁻⁴ per year (even with the weaker SEC-DED assumption), against 0.67 expected over two years with no scrub.
  The period will be re-derived from the Ch. 7 rate.
- **Source.** GR712RC (EDAC organisation); `obdh_basic.py` (scrub command, ~20 min duration); analysis H5.
- **Consistency check.** A 20 min scrub per 24 h is 1.4 % of time; CPU baseline in `obdh.yaml` is 35 %, so a
  background scrub fits. No config value changes; the simulator would need a periodic scrub task to show it (X-6).

## X-4 Component TID qualification level — ≥ 20 krad(Si) at RDM 2 for COTS parts (P, TBC)

- **Value.** Every EEE part used on EOSAT-1 shall be shown (test data or heritage) to tolerate ≥ 20 krad(Si) with
  no parametric failure, which gives a radiation design margin of at least 2 against the Ch. 6 mission dose.
- **Reasoning.** The bounding estimate carried from D1 (NUMBERS.md H6) is up to 13.4 krad(Si) over 2 years behind
  1 mm Al at 500 km × 51°; EOSAT-1's thicker shielding should lower this considerably. The value is a placeholder
  that Ch. 6 replaces with the computed dose × 2.
- **Source.** ECSS-E-ST-10-12 cl. 5 (customer-set minimum radiation design margin); ECSS-Q-ST-60-15 (RHA).
- **Consistency check.** No config value conflicts; the GR712RC (300 krad) meets it with a large margin.

## X-5 Solar and geomagnetic activity design cases — F10.7 70 / 140 / 200 sfu, Ap 15; storm case Ap from an archived event (P)

- **Value.** Low/mean/high F10.7 = 70/140/200 (daily and 81-day mean equal), Ap = 15 for design runs; one archived
  severe storm (observed Ap series from CelesTrak) for storm-time drag and charging.
- **Reasoning.** The 2026-08 to 2028-08 active phase lies on the declining side of Cycle 25 (SWPC-CYCLE); the three
  cases bracket it and match the values already used in `subsystems/prop.yaml` (design case F10.7 ≈ 150,
  cross-checks at 140 and 70).
- **Source.** SWPC-CYCLE, CELESTRAK-SW, ECSS-E-ST-10-04 (activity-index guidance, to be quoted at drafting).
- **Consistency check.** prop.yaml drag make-up design case (F10.7 ≈ 150) sits between the mean and high cases;
  NUMBERS.md H3/H4 use exactly these cases.

## X-6 Position-dependent SEU rate in the simulator (proposal to the simulator, no value change now)

- **Proposal.** Replace the uniform `seu_prob = 0.00015 * dt` in `obdh_basic.py` with a rate driven by position:
  an SAA term (from the trapped-proton flux map of Ch. 3) and a high-latitude GCR/SEP term (from the cutoff map of
  Ch. 4), normalised to the Ch. 7 orbit-average rate; optionally a periodic scrub task (X-3).
- **Reasoning.** The code comment calls the model an SAA model, but the rate is constant in time; O1 Ch. 11 trends
  "single-event effects by location", which a uniform rate cannot reproduce; Ch. 16's attribution exercise needs it.
- **Consistency check.** Orbit-average rate kept equal to the current 1.5 × 10⁻⁴ s⁻¹ unless Ch. 7 shows otherwise,
  so O1 numbers do not move. Outside D3's write permission: for the editor.

## X-7 External polymer inventory — no unprotected Kapton or other AO-sensitive polymer on exposed surfaces (P)

- **Value.** Exposed surfaces are limited to the materials already in `subsystems/tcs.yaml` (Z-93 white paint, black
  paint on the aperture baffle, ceria-doped coverglass on cells) plus metals; any harness wrap, tape or MLI outer
  layer exposed to ram uses an AO-protected material.
- **Reasoning.** NUMBERS.md H4: a 25 µm Kapton layer on the ram face would be consumed in two years at F10.7 = 140
  (23 µm erosion) and twice over at F10.7 = 200.
- **Source.** BANKS2004; analysis H4.
- **Consistency check.** No conflict: the configs list no exposed polymer films.

## X-8 Imager molecular-contamination allocation — TBD (TBC)

- **Value.** To be set in Ch. 11 as an allowed transmission loss at 443 nm over the 2-year phase, with a matching
  maximum molecular deposit on the FPA window.
- **Reasoning.** The 443 nm band (`mission.yaml`) is the most sensitive to molecular films and the FPA is cooled by
  a 15 W TEC (`eps.yaml`), making it the coldest surface and the preferred deposition site.
- **Source.** To be drawn from an open contamination-control source verified at drafting.
- **Consistency check.** Must agree with P1's payload radiometric budget.

## X-9 Aerodynamic-torque density in the AOCS disturbance model (proposal, no value change now)

- **Observation.** `aocs.yaml disturbances.rho_kgm3` = 2.0 × 10⁻¹² kg/m³ and its comment refer to the retired
  450 km orbit; at 513 km NRLMSIS 2.1 gives 0.9 × 10⁻¹³ (F10.7 70) to 1.4 × 10⁻¹² (F10.7 200) global mean
  (NUMBERS.md H3), and the CIRA-72 mean is 5.7 × 10⁻¹³.
- **Proposal.** Use 6.45 × 10⁻¹³ kg/m³ (the prop.yaml design case) or a high-activity 1.4 × 10⁻¹² for a
  conservative torque, and update the comment. For the editor and S4; D3 Ch. 13–14 will quote both values.

## X-10 Solar-cell coverglass thickness — TBD from the AZUR 3G30A data sheet (TBC)

- **Value.** To be read from the AZUR 3G30A data sheet named in `subsystems/tcs.yaml` (and the array supplier's
  data for the Endurosat wing) before Ch. 8 is drafted.
- **Reasoning.** DDD and the end-of-life factor depend strongly on coverglass thickness.
- **Consistency check.** The Ch. 8 EOL factor will be compared with `eps.yaml` (0.9175 at 3 years).

## X-11 Altitude reference (no new value; flag)

- **Observation.** The configuration's 513 km mean altitude is measured with an ellipsoid of 6371 km equatorial
  radius; on WGS-84 the TLE gives 505.8 km mean (NUMBERS.md H1). D3 keeps "513 km" as EOSAT-1's nominal label, as
  the brief requires, and states the WGS-84 value wherever an altitude-sensitive model (density, AO, drag) is
  evaluated on the real track. Ruling requested (PLAN Q1).


---

# Merged per-chapter extension updates (review pass, December 2026)

The drafting agents wrote per-chapter files in `analysis/`; they are appended here by chapter and left in place. Provisional design-review numbers in them have been replaced by the final identifiers of Appendix G.

## From `analysis/EXTENSIONS_ch01.md` (Chapter 1)

## EXTENSIONS — proposals from the Chapter 1–4 drafting pass (2026-12-01)

No new EOSAT-1 parameter is introduced in Chapters 1–4. Two amendments to existing extensions are proposed.

### X-5 amendment — archived storm case named; ECSS compliance flagged

- **Proposal.** Name the archived severe storm called for in X-5: 10–11 May 2024 (daily Ap 271 on 11 May, Kp 9o,
  the largest in Cycle 25 to date; GFZ file), with the ECSS-E-ST-10-04 Table 6-4 three-hourly ap profile as the
  generic short-term storm case.
- **Flag.** The X-5 fixed cases (70/140/200 sfu, Ap 15) differ from ECSS-E-ST-10-04 Table 6-3 (long-term 65/140/250,
  Ap 0/15/45) required by cl. 6.2.2b where fixed values are used. Raised as design-review finding D3-DR-01
  in Chapter 1 §1.6, with options; values unchanged pending the editor's ruling.
- **Basis.** `analysis/ch01_activity_cases.py`, NUMBERS_ch01.md.

### X-6 note — position-dependent SEU model inputs now available

The SAA core boundary (|B| < 23 µT at 513 km, Ch. 2), the AP-8 MIN > 10 MeV flux map with the ECSS SAA translation
(Ch. 3, `figures/scripts/_trapped_map_d3_ch03.py`) and the 16/L² cutoff map (Ch. 4) are the position terms X-6
proposes for the simulator. The simulator's centred tilted dipole cannot locate the SAA (Ch. 2 §2.5: B₀ 5.4 % above
the IGRF-14 dipole, largest error 18.2 µT), so an X-6 implementation needs a flux or field map, not the simulator
field. No value change.

## From `analysis/EXTENSIONS_ch06.md` (Chapter 6)

## D3 Chapter 6 — EOSAT-1 extension updates (for the editor's merge into EOSAT1_EXTENSIONS.md)

### X-1 Minimum Al-equivalent shielding around the avionics — status change: NOT MET as configured (finding D3-DR-02)

- Ch. 6 sector analysis (`analysis/ch06_sector.py`): panel areal densities from `tcs.yaml` node masses give
  0.508 g/cm² (1.88 mm Al-eq) on ±X, 0.519 on ±Y, 0.531 on +Z, 0.664 g/cm² (2.46 mm) on −Z. Minimum along any ray from
  the OBC centroid: 1.88 mm. 24.7 % of directions see < 2.5 mm and carry 75.6 % of the dose.
- Proposed restatement (option C of D3-DR-02): "minimum 1.9 mm Al-eq line-of-sight to the OBC through the ±X panels;
  sector analysis is the TID basis". Alternatives: OBC enclosure +0.62 mm Al (0.066 kg) or all faces to 2.5 mm
  (0.43 kg). Chapters 9 and 15 should use 1.9 mm for ±X until the editor rules.
- New assumption introduced with it (not a config value): the internal-unit layout of Ch. 6 Table 6.3.

### X-4 Component TID qualification level ≥ 20 krad(Si) at RDM 2 — status: CONFIRMED (TBC removed)

- OBC sector dose 2.91 krad(Si) over the 3-year design life (2.07 over the 2-year active phase); 20 krad gives
  RDM 6.9. Note for the editor: ECSS-Q-ST-60-15C Rev.1 sets TID MRDM 1.2 on a statistical (90/90) TIDS; X-4's
  RDM 2 is the CubeSat substitute for non-statistical data and should say so.

## From `analysis/EXTENSIONS_ch07.md` (Chapter 7)

## D3 Chapter 7 — EOSAT-1 extension updates

### X-3 RS EDAC on SDRAM, 24 h background scrub — status: CONFIRMED (TBC removed); finding D3-DR-04

- Uncorrectable codewords per year with a 24 h scrub: 3.1 × 10⁻⁴ (Ch. 7 quiet rate, GCR LIS bound),
  4.6 × 10⁻⁴ (simulator rate). Scrub period for < 10⁻³/yr: 77.5 h (Ch. 7), 52.5 h (simulator).

### X-6 Position-dependent SEU rate in the simulator — status: SUPPORTED by analysis (finding D3-DR-03)

- Ch. 7 predicts 5.2–10.7 upsets/day (256 MB, generic SDRAM) against the simulator's 12.96/day; trapped-proton
  rate peaks at 116 × its mean in SAA passes; GCR rate 2.86 × its mean at zero cutoff; CREME96 worst week ×23.
  Proposal unchanged: SAA term + high-latitude term normalised to 1.5 × 10⁻⁴ s⁻¹; optional storm multiplier ~23.

### X-12 (proposed) Generic SDRAM radiation parameters for teaching — pending PLAN Q4

- Value: per-bit heavy-ion Weibull σ_sat 1.0 × 10⁻¹⁰ cm², L₀ 0.5 MeV cm²/mg, W 15, s 1.5; per-bit proton Weibull
  σ_sat 2.0 × 10⁻¹⁵ cm², E₀ 5 MeV, W 30 MeV, s 1.2; SEL per device σ_sat 1.0 × 10⁻⁵ cm², L₀ 8, W 30, s 2; two 1 Gb devices.
- Reasoning: Ch. 7 needs a device; no part is named (Q4). Values are order-of-magnitude representative of commercial
  SDRAM, not taken from a specific test report; to be replaced by open test data for a named part.
- Consistency: gives an orbit-average rate within a factor 1.22–2.5 of the simulator constant; no config change.

## From `analysis/EXTENSIONS_ch08.md` (Chapter 8)

## D3 Chapter 8 — EOSAT-1 extension updates

### X-10 Solar-cell coverglass thickness — RESOLVED: 100 µm AR-coated

- Source: AZUR SPACE 3G30-Advanced data sheet DB 00010893-02 (2026): the 3G30A CIC carries a 100 µm AR-coated
  coverglass; absorptivity ≤ 0.91 matches `tcs.yaml`.
- Consistency: Ch. 8 EOL remaining factor 0.996 at 3 years (linear NIEL; 0.964 with proton weight 10) against
  `eps.yaml` 0.9175: the configured rate is conservative for radiation (finding D3-DR-05); no value change proposed.

### Assumptions introduced (not extensions)

- Wing rear shielding 0.625 g/cm² Al-eq (wing 1.07 kg / 0.143 m² minus 0.123 g/cm² of CIC), sensitivity 0.15 g/cm².
- Coverglass transported as NIST "Glass, Pyrex" (2.23 g/cm³).

## From `analysis/EXTENSIONS_ch11.md` (Chapter 11)

## EOSAT-1 extension values proposed by the Chapter 9–12 drafting pass (for the editor to merge)

### X-8 Imager molecular-contamination allocation — 1 % transmission loss at 443 nm at the FPA window over the 2-year phase (P, TBC with P1)

- **Value.** Molecular contamination of the FPA window shall cause no more than 1 % transmission loss at 443 nm
  over the 2-year active phase. With the film properties assumed in Ch. 11 (density 1 g/cm³, absorption
  coefficient 1 × 10⁴ cm⁻¹ at 443 nm) this is a maximum deposit of 10 nm, 1.0 µg/cm².
- **Reasoning.** 443 nm is the chlorophyll-a band and the shortest, most film-sensitive band (`mission.yaml`,
  `manual/06_payload.md`); the FPA window at the −15 °C default setpoint (−20 °C minimum) is the coldest surface
  in view and the cold trap (`subsystems/tcs.yaml`). 1 % is a small share of a typical ocean-colour radiometric
  budget and gives a deposit limit that a TQCM-monitored bake can verify. The value is a proposal; P1 owns the
  radiometric budget and must confirm or replace it.
- **Source.** Analysis `analysis/ch11_contamination.py` (NUMBERS_ch11 §11c); screening limits GSFC-OUTGAS and
  ECSS-Q-ST-70-02.
- **Consistency check.** No configuration value conflicts. The budget closes with margin 1.67 unbaked for
  volatile condensables (Ed 100 kJ/mol) and with margin about 9 for a parts-level bake in every case analysed;
  finding D3-DR-09 records where it does not close. The configuration's decontamination command
  (`TCS_DECONTAMINATION_START`, +50 °C) is the on-orbit recovery path; its duration and period are set by CON-05.

No other new extension values. Chapters 9, 10 and 12 use X-1, X-5 and X-7 as defined in EOSAT1_EXTENSIONS.md.
