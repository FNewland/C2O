# S5 — EOSAT-1 extensions

Values the volume needs that the EOSAT-1 configuration (`sim/configs/eosat1/`) does not define. Each is
marked `[EXTENSION]` where first used in the chapters. Kept to the minimum; the editor reconciles them
with other volumes (S1 for the tank, S4 for GNSS, S8 for ranging, D3 for density, L2 for disposal).

| ID | Quantity | Proposed value | Used in |
|---|---|---|---|
| X1 | GNSS receiver identity and output | SkyFox Labs piNAV-NG class; 1 Hz PVT; noise as the sim | Ch 6, 7 |
| X2 | Ground radiometric tracking | two-way S-band range only, σ = 10 m white + 5 m station bias, one sample per 10 s | Ch 6, 7 |
| X3 | Orbit-determination accuracy requirements | definitive 20 m (1σ, 3D); 24 h prediction 1 km along-track (1σ), 5 km at 72 h; backed by the Ch 7–8 analysis with the configured B (fails with the geometric B of S5-DR-04) | Ch 7, 8, 11 |
| X4 | Thruster identity and thrust-vector misalignment | Iodine baseline (2026-12-04): NPT30-I2-class iodine gridded-ion thruster, reference unit ThrustMe NPT30-I2-1U; thrust-vector misalignment 1° (3σ) until the supplier states a value (the design note lists < 1°, not found in the brochure or the satsearch listing read 2026-12-04). Former module: "scaled LMP-103S thruster" (generic), minimum on-time 0.10 s, impulse bit ≥ 0.033 N s at BOL, misalignment 0.5° (3σ) | Ch 9, 11, 12, 13, 16 |
| X5 | Hard-body radius for conjunction assessment | 0.6 m | Ch 11 |
| X6 | Tank and feed pressure verification levels | Iodine baseline: not applicable, the reservoir is not a pressure vessel (≤ 12.1 kPa); inhibits EPS `prop` line switch, reservoir heater, power-unit enable, independence open (S5-DR-14). Former module: factors from ECSS-E-ST-32-02C Rev.2 Table 4-1 (tank proof 1.25 / burst 1.5 × MDP; lines < 38 mm 1.5 / 4.0; other components 1.5 / 2.5); MDP = MEOP at the hot-case tank temperature, 24.76 bar for 50 °C, pending S2 (S5-DR-11); inhibits EPS line switch, latch pair closed at launch, FCV (S5-DR-14) | Ch 13, 16 |
| X7 | What-if drag sail (teaching comparison only) | 2.0 m², 0.3U, 0.25 kg | Ch 3, 15 |
| X8 | Propellant management device (former module only) | elastomeric diaphragm, positive expulsion, no gas-side vent; retired with the module on 2026-12-04, kept for the worked design of Ch 13 | Ch 13, 15 |

Status after the iodine-baseline revision of 4 December 2026: X4 now describes the iodine thruster class and keeps the former generic LMP-103S thruster for the worked examples; X6 and X8 apply to the former module only. Status after the editorial review of 3 December 2026: X1–X5 and X7 are used as first proposed; X3 is now backed by analysis (see the Chapter 7 note below); X6 is superseded by the values in the table (see the Chapters 13–16 note below); X8 is new in Chapter 13. None changes a configuration value.

## X1 — GNSS receiver

- **Proposed value.** A receiver of the SkyFox Labs piNAV-NG class (published: 10 m position accuracy,
  24 g, 0.124 W; [SST-SOA-5], Table 5-10), zenith patch antenna, single-frequency GPS L1 C/A, PVT at 1 Hz,
  time-tagged to GPS time and used to discipline the OBC clock.
- **Reasoning.** The sim already models the receiver (`aocs_basic._publish_gps_pvt`: σ = 5 m × PDOP per axis,
  0.05 m/s × PDOP, PDOP 1.8 by default, i.e. 9 m and 0.09 m/s; TTFF 60/30/5 s cold/warm/hot;
  `obdh.yaml clock_gps_discipline: true`; GPS 1.0 W on the AOCS line in `simulation.yaml`) but names no
  product. A 9 m 1σ per axis noise is consistent with a 10 m-class receiver. The 1.0 W in `simulation.yaml`
  is larger than piNAV-NG's 0.124 W; that margin covers the antenna LNA and is left unchanged.
- **Source.** [SST-SOA-5] §5.2.10.
- **Consistency.** No config value changes. S4 (ADCS) must use the same receiver; coordinate.

## X2 — Ground radiometric tracking

- **Proposed value.** Two-way ranging through the S-band transponder at the five stations of `orbit.yaml`,
  one range sample per 10 s while in contact, σ = 10 m (white) plus a station bias of 5 m (1σ, estimated);
  no coherent Doppler (the EOSAT-1 radio is treated as non-coherent), so range-rate is not used.
- **Reasoning.** `manual/07_orbit_ops.md` names "slant range measurements from the S-band transponder"
  as an independent check on GPS, and `ttc.yaml` publishes `range_km` (0x0509) and `ranging_status`
  (0x0508), but no accuracy is defined. Tone or PN ranging of a small-satellite transponder is limited by
  station calibration ([DSN-214] gives calibration as the dominant two-way error); 10 m white noise and a
  5 m bias are deliberately coarse so that the GPS-denied OD example of Ch 7 shows how far range-only
  tracking from high-latitude stations can go.
- **Source.** [DSN-214] for the error structure; the values are an `[ASSUMPTION]` to be agreed with S8 and O2.
- **Consistency.** Does not change `ttc.yaml`. If S8/O2 define coherent Doppler for EOSAT-1, X2 adds a
  range-rate channel.

## X3 — Orbit-determination accuracy requirements

- **Proposed value.** Definitive orbit (ground, from GPS): 20 m 3D (1σ). Predicted orbit for planning and
  for the screening service: along-track error below 1 km (1σ) at 24 h, below 5 km at 72 h.
- **Reasoning.** EOSAT-1 has no stated OD requirement. The imager geolocation and the pass predictions
  (O1 Ch 9) need tens of metres definitive and kilometre-level prediction; CA screening needs the
  predicted covariance to be realistic more than small ([NASA-CA-HB]). The 24 h value is set so that the
  drag uncertainty at 513 km (density ±50 % over a day of space weather) dominates, which is the teaching
  point of Ch 7–8.
- **Source.** Derived in Ch 7 from [NAV-BP] covariance analysis; `[ASSUMPTION]` until computed.
- **Consistency.** No config change. NUMBERS.md will carry the covariance-analysis result that backs it.

## X4 — Thruster identity and thrust-vector misalignment

- **Proposed value (iodine baseline, since 4 December 2026).** Describe EOSAT-1's thruster as an
  "NPT30-I2-class iodine gridded-ion thruster", with the ThrustMe NPT30-I2-1U as the reference unit and
  `prop.yaml` kept exactly; thrust-vector misalignment 1° (3σ) in addition to the 5 mm offset of
  `prop.yaml`, until the supplier states a value.
- **Reasoning.** No catalogue unit carries EOSAT-1's configured operating point as a rated value (0.80 mN
  for 60 W at a design specific impulse of 1165 s), so the book must not imply that a product has those
  numbers. The design note lists a misalignment below 1°, which was not found in the brochure or the
  satsearch listing read on 2026-12-04. The unit's published supply range (12–28 V) and its unpublished
  command set are recorded in Chapter 14 (§14.8.1, finding S5-DR-20, §14.10).
- **Source.** [THRUSTME-NPT30], [SATSEARCH-NPT30], [RAFALSKYI-2021], [EOSAT1-IODINE]; the 1° is an
  `[ASSUMPTION]` to be replaced by the supplier's figure.
- **Consistency.** No change to `prop.yaml`.
- **Former module (until 4 December 2026), kept for the worked examples of Chapters 9, 12, 13 and 16.**
  A generic LMP-103S thruster scaled to 0.33 N at 22 bar, with the Bradford ECAPS 1N HPGP named as the
  nearest real unit for comparison ([ECAPS-1N]: 0.25–1 N over 4.5–22 bar; [ECAPS-100mN]: 30–100 mN over
  2.3–4.5 bar); minimum valve on-time 0.10 s, giving an impulse bit of 0.033 N s at BOL (2.7 mm/s on
  12.4 kg); thrust-vector misalignment 0.5° (3σ). The 0.10 s and 0.5° were `[ASSUMPTION]` values typical
  of small monopropellant valves and integration tolerances. These values live in
  `analysis/ch09_common.py` (FORMER_MONOPROP).

## X5 — Hard-body radius

- **Proposed value.** 0.6 m.
- **Reasoning.** Circumscribing sphere of the deployed spacecraft from `geometry.yaml`: bus
  0.100 × 0.226 × 0.366 m, two wings of two 0.209 m panels each along ±Y, so a tip-to-tip span of
  0.226 + 4 × 0.209 = 1.062 m and a half-diagonal of about 0.56 m; rounded up.
- **Source.** `geometry.yaml`; method per [NASA-CA-HB] (combined hard-body radius = sum of the two objects').
- **Consistency.** Uses config geometry only.

## X6 — Pressure verification levels

- **Proposed value.** MEOP = 22.0 bar (the BOL pressure of `prop.yaml`, at the qualification hot
  temperature to be defined with S2), with proof pressure, burst pressure and allowable leak rate taken from
  ECSS-E-ST-32-02C Rev.2 for a metallic pressure vessel; the exact factors will be read from the standard
  before use. Three inhibits to activation per [CDS-14.1] §2.1.4 (latch valve A, latch valve B and the
  flow-control valve with arming code, matching `prop.yaml`'s two latch branches and two-step arming).
- **Reasoning.** `prop.yaml` defines pressures and interlocks but no verification levels; Ch 16 needs them.
- **Source.** [ECSS-E-32-02], [CDS-14.1].
- **Consistency.** The interlock list in `prop.yaml` (catbed ≥ 180 °C, tank 6–24 bar, …) is operational and
  unaffected. The 24 bar arm limit sits above MEOP, so MEOP may need to be 24 bar; open question Q4.

## X7 — What-if drag sail

- **Proposed value.** A 2.0 m² sail in 0.3U at 0.25 kg (an ARTICA-class unit, [SST-SOA-13]), used only in
  Ch 15 to compare a passive disposal with EOSAT-1's 34.3 m/s burn.
- **Reasoning.** The scope includes drag sails; EOSAT-1 has none, and the author's design example
  (Northern Fire and Ice, D1) carries a sail. A what-if keeps EOSAT-1 unchanged.
- **Source.** [SST-SOA-13] Table 13-2.
- **Consistency.** Not added to the spacecraft. Mass and volume would not fit the current 6U layout without
  removing something; Ch 15 says so.

---

<!-- merged-per-chapter -->
## Per-chapter extension proposals (merged 3 December 2026)

Appended by the editorial review from `analysis/EXTENSIONS_ch04.md`, `_ch07`, `_ch11`, `_ch12` and `_ch13`. The register at the top of this file has been updated to carry the values the chapters use (X3 backed by analysis, X6 filled from ECSS-E-ST-32-02C Rev.2, X8 new). Items with a provisional ID (X-ch11-1, X-ch12-1/2, X-ch13-1/2) are chapter-level assumptions, not EOSAT-1 extensions; they are listed so that the author can promote or drop them. Provisional finding numbers in these notes map to final ones through Appendix F, Table F.1 (S5-DR-51 → S5-DR-04).

<!-- from analysis/EXTENSIONS_ch04.md -->
### S5 — Chapter 4 values for the extensions register

No new EOSAT-1 extension is defined by Chapters 1–4. Chapter 1 uses X3 (OD accuracy) and X4 (thruster identity) and
Chapter 3 uses X7 (what-if sail, Problem 3.4) as already defined in EOSAT1_EXTENSIONS.md.

One assumption is used that belongs to V2 rather than to an EOSAT-1 extension, recorded here so the editor can route it:

| Item | Value used | Basis | Owner | Used in |
|---|---|---|---|---|
| Rideshare injection dispersion (3σ) | ±0.1° inclination, ±10 km altitude | `[ASSUMPTION]` typical of rideshare launches, to show the method; replace with the reference launcher's user-guide values (series baseline: Transporter-class, EXOpod Nova 6UXL) | V2 | Ch 4 §4.4, S5-DR-03, Problem 4.2 |

Proposed (for the editor, not an extension): an orbit-injection requirement "inclination 97.398° to 97.475°
(0.008° to 0.085° above 97.39°)" derived in ch04_injection.py for an LTAN tolerance of ±15 min over two years, if P1
adopts that tolerance.

<!-- from analysis/EXTENSIONS_ch07.md -->
### S5 Chapter 7 — proposed update to extension X3 (no new extension)

**X3 — Orbit-determination accuracy requirements.** Keep the values (definitive 20 m 3D 1σ; predicted along-track
1 km 1σ at 24 h, 5 km at 72 h) and replace "[ASSUMPTION] until computed" with the analysis now done:

- Definitive: six-hour GPS batch on the simulator GPS model gives an actual 3D error of 7.0 m against SGP4
  truth (formal 0.38 m), range-only from five stations 4.5 m RMS (1 day); X3 met with margin (Ch 7, WE 7.1, 7.4).
- Prediction: with B = 77.9 kg/m² and a 20 % (1σ) density forecast error, along-track 1σ is 553 m at 24 h and
  4959 m at 72 h (Ch 8, WE 8.4); the 72 h limit is met with 0.8 % margin. The density forecast dominates (536 m
  at 24 h from density alone); tracking contributes about 40 m (Ch 7, Table 7.3).
- With the geometric B = 21.3 kg/m² (finding S5-DR-51) the prediction becomes 2025 m at 24 h and 18.2 km at
  72 h: X3 cannot be met by any tracking. If S5-DR-51 re-baselines B, X3's prediction values must be relaxed
  (to about 2.5 km at 24 h and 20 km at 72 h) or the prediction interval for screening deliveries shortened.

Consistency: no configuration value changes. Inputs: `analysis/ch07_*.py`, `analysis/ch08_write_oem.py`.

<!-- from analysis/EXTENSIONS_ch11.md -->
### EOSAT-1 values proposed in Chapter 11 (for the editor)

| Proposed ID | Quantity | Value | Reasoning | Status |
|---|---|---|---|---|
| X-ch11-1 | Screening turnaround for a planned manoeuvre | 1 h | Needed to compute the commitment point (Worked Example 11.4); no service figure verified | `[ASSUMPTION]`, to be agreed with O1 and the screening provider |

Not an EOSAT-1 value: the secondary object's 0.4 m hard-body radius and all of Table 11.1 belong to the synthetic CDM.

<!-- from analysis/EXTENSIONS_ch12.md -->
### EOSAT-1 values proposed in Chapter 12 (for the editor)

These are estimates used to illustrate nozzle scaling; none changes `prop.yaml`.

| Proposed ID | Quantity | Value | Reasoning | Status |
|---|---|---|---|---|
| X-ch12-1 | Thruster nozzle area ratio | 100 | As the nearest real LMP-103S unit, [ECAPS-1N] | estimate, consistent with X4 |
| X-ch12-2 | Chamber pressure at BOL | 15 bar | ~70 % of 22 bar inlet after feed/injector losses | `[ASSUMPTION]`; gives throat 0.38 mm, exit 3.8 mm |
| X-ch12-3 | Minimum on-time | 0.10 s | already X4; repeated for completeness | X4 |

<!-- from analysis/EXTENSIONS_ch13.md -->
### EOSAT-1 values proposed in Chapters 13–16 (for the editor)

| Proposed ID | Quantity | Value | Reasoning | Status |
|---|---|---|---|---|
| X8 | Propellant management device of the EOSAT-1 tank | Elastomeric diaphragm, positive expulsion, no gas-side vent | `prop.yaml` defines tank volume, ullage and pressures but not how gas-free liquid reaches the outlet; a diaphragm is the common choice for small blowdown tanks and is compatible with the configured isothermal model. It decides whether the pressurant can be vented through the thruster at end of life (Ch 15, S5-DR-13) and the slosh behaviour (Ch 13). | `[EXTENSION]`; to be agreed with S1 (tank) and L2 (passivation) |
| X6 (update) | Pressure verification levels | Factors read from ECSS-E-ST-32-02C Rev.2 Table 4-1: tank (PV) proof 1.25 × MDP, burst 1.5 × MDP; lines < 38 mm 1.5 / 4.0; other components 1.5 / 2.5. MDP: not 22.0 bar as first proposed, but MEOP at the maximum predicted tank temperature (24.76 bar for a 50 °C case with 22.0 bar set at 20 °C), pending S2's hot case (S5-DR-11). Inhibit mapping: not latch A, latch B, FCV (parallel branches count as one), but EPS `prop` line switch, latch pair closed at launch, FCV (S5-DR-14). Leak acceptance: helium 1.3 × 10⁻⁶ scc/s for a 1 % pressurant allocation over 3 years [ASSUMPTION allocation]. | Replaces the "values to be read" placeholder of X6; supersedes the inhibit mapping |
| X-ch13-1 | Tank loading temperature for the 22.0 bar BOL pressure | 20 °C | Needed to relate pressure to temperature (MEOP, Ch 13 WE 13.4); not in the configuration | `[ASSUMPTION]`, loading procedure to set |
| X-ch13-2 | LMP-103S volumetric thermal expansion | 5 × 10⁻⁴ K⁻¹ | Between water and methanol; adds 0.5 bar at 50 °C | `[ASSUMPTION]`, supplier data to replace |

No configuration value changes. Chapter 14's NANO R3 what-if and Chapter 15's sail (X7) do not change EOSAT-1.
