# V2 — EOSAT-1 extensions

Values V2 needs that `sim/configs/eosat1/` does not define. Each is defined once here, marked `[EXTENSION Xn]`
at first use in the text, and left for the editor to reconcile with S1, S2, S5, V1, O1 and L1. None changes a
configured value; X8 proposes a configuration change for the author to rule on (open question 3 in PLAN.md).

| ID | Quantity | Proposed value | Reasoning | Source | Consistency check with the configs |
|---|---|---|---|---|---|
| X1 | Reference launch and dispenser | Sun-synchronous rideshare on a Falcon 9 Transporter-class mission; EOSAT-1 in an **EXOpod Nova 6UXL** slot (16.0 kg allowance, 365.9 mm rails). Alternative studied in Ch 1: dedicated small launcher (Table 10-1 of [SOA26]). | The 12.378 kg wet mass exceeds the CDS 6U limit (12.00 kg) and fits the EXOpod Nova 6U (14.0 kg) and 6UXL (16.0 kg) allowances; the 366 mm Z length is the CDS Rev. 14.1 6U rail length (366.0 mm) and matches the slot Exolaunch calls 6UXL (365.9 mm; its 6U is 340.5 mm). An SSO rideshare is the usual route to a 500–550 km SSO for a 6U. The ISS/J-SSOD route is closed by mass (W6U 10.8 kg at 366.0 mm, JX-ESPC-101133 Rev E clause 2.1.5) and by orbit (51.6°). | [CDS14] Table 1 and Appendix B; [EXONOVA] Table 1; [JSSOD-ICD]; [JSSOD]; [SOA26] 10.3; [SXRPUG] | `prop.yaml` masses unchanged; `geometry.yaml` bus.size_m Z = 0.366 m. The orbit (513 km, 97.39°, LTAN ≈ 10:00, `orbit.yaml`) is treated as the delivered orbit after a nominal rideshare insertion; no claim is made that a particular flight goes there. |
| X2 | Deployment-switch and RF-inhibit architecture | Three separation (deployment) switches on the −Z rail feet, actuated by the dispenser: SW-A and SW-B in series in the battery positive line, SW-C in the battery return. RBF pin in series with all three, removed at dispenser close-out. Transmitters additionally gated by the OBC software timer (not counted as an inhibit). | [CDS14] 2.3.7 requires three independent RF inhibits and excludes the timer; 2.3.2 requires the switch to disconnect the power system; the manual's "separation switches open" (`manual/00_mission_overview.md` §6.1) is consistent with a multi-switch design. | [CDS14] 2.3.2, 2.3.5, 2.3.7 | The simulator models one PRE_SEPARATION → SEPARATION_TIMER transition (`engine.py` phase 0→1); X2 adds hardware detail only. |
| X3 | Propulsion tank MEOP and construction (former monopropellant module, retired 4 December 2026; kept for the Chapter 9 worked example) | MEOP **24.9 bar abs** (hot case 50 °C pad-to-separation, liquid expansion included; H2c). All-metallic (Type 1) titanium-alloy tank, proof 1.5 × MEOP = 37.3 bar, design burst ≥ 2.0 × MEOP = 49.7 bar. Pressurant **nitrogen**. Maximum predicted tank temperature on pad/ascent 50 °C (S2 to confirm). | SpaceX rideshare factors for non-DOT vessels and its preference for Type 1 tanks; nitrogen is the more conservative stored-energy case of the two common pressurants (863 J vs 628 J for helium). | [SXRPUG] Tables 5-6, 5-7; [E3202] | `prop.yaml` tank_pressure_bol_bar 22.0, tank 560 cm³, ullage 237 cm³ unchanged. MEOP sits between the MCS yellow (24.0) and red (26.0) limits of `mcs/limits.yaml` 0x0B01 and above the arm interlock tank_p_max_bar 24.0: a hot tank on the pad would block arming, which is harmless because arming is phase-gated to NOMINAL. |
| X4 | Propellant-release inhibits (former monopropellant module; the iodine hazards are in Chapter 7, H-03 and H-03a) | Three independent inhibits in series on the flow path: (1) propulsion power line `prop` held off by the separation switches and by software until phase 6; (2) normally-closed latch valves (branches A and B are parallel, so they count as **one** inhibit); (3) normally-closed thruster flow-control valve. Plus the two-step arm code (0xA5C3) as a procedural control, not counted. | CDS 2.1.4 asks for three inhibits; the SpaceX guide asks for dual fault tolerance where release could be catastrophic, and states that one command across two series valves counts once. Counting the parallel latch branches as one keeps the count honest. | [CDS14] 2.1.4; [SXRPUG] 5.5.7 | `prop.yaml` latch_a_state/latch_b_state/fcv_state params and `interlocks.min_phase: 6` already exist. |
| X5 | Battery state at integration and launch | Charged to 90 % SoC at final charge (L-14 d or the dispenser close-out, whichever is later); no charging through the dispenser; storage between final charge and separation ≤ 60 days. Self-discharge plus quiescent protection-circuit drain over that period [ASSUMPTION: ≤ 3 % SoC total, to be replaced with the BPX datasheet value]. | `simulation.yaml` eps.initial.soc_pct = 90 is the separation state the simulator starts LEOP with; the engine's `configure_separation_state()` docstring and code set 95 %. V2 adopts 90 % (the editable config) and records the discrepancy. | [CDS14] 2.3.1, 2.3.6; [SXRPUG] 7.6 | Conflict: `engine.py` configure_separation_state sets 95 %. Editor to rule (open question 6). |
| X6 | Separation conditions | Ejection velocity 1.5 m/s (A5); tip-off envelope ≤ 10 deg/s per axis (dispenser specification). Simulator separation state 0.8–2.0 deg/s per axis (|ω| ≤ 3.5 deg/s) is taken as the expected case and 10 deg/s as the design case for detumble. | Dispenser data; detumble analysis in `aocs.yaml` was swept from a 14 deg/s tumble, which envelops 10 deg/s. | [EXONOVA] 2.4, 2.5 | `engine.py` configure_separation_state rates; `aocs.yaml` bdot sweep comment (14 deg/s, exit at 0.5 deg/s in 4322 s). Consistent. |
| X7 | Launch-site and campaign timeline | Ship to integrator L-60 d; fit check and acceptance at integrator L-55 to L-45 d; final charge and dispenser close-out L-45 to L-30 d; dispenser to launch-vehicle integration L-30 to L-14 d (rideshare typical). Registration with 18 SDS by L-60 d. | CubeSat 101 gives delivery 4 weeks–6 months before launch; the SpaceX guide requires registration by L-2 months. A single reference timeline lets Ch 12 count days and battery drain. | [CS101]; [SXRPUG] Fig. 1-2 and registration clause | No config equivalent. |
| X8 | Transmitter timer (proposed configuration change) | Keep the deployables timer at 1800 s (antenna burn wire) and add a transmitter-enable timer of **2700 s** from separation, so first RF is at 45.0 min. Alternative: raise `phases.separation_timer_s` to 2600 s. | H4c: first RF at 31.67 min is 13.33 min short of CDS 2.4.5. O1 ch. 14 already teaches the deviation; V2 shows the compliant design and its cost (13.3 min more silence; whether any station pass is lost depends on the separation time and is computed in Ch 13 with `smo_common` contact windows). | [CDS14] 2.4.4, 2.4.5 | Touches `simulation.yaml` phases and the phase state machine; **not to be applied without the author's ruling**. If not applied, V2 teaches the simulator as a non-compliant design with a waiver path. |
| X9 | Separation-sequence reference | V2 uses the simulator's implemented sequence (everything off during the 1800 s timer; OBC and receiver on at timer expiry) as the reference, and notes that `manual/09_leop.md` §3.1–3.3 describes the OBC and receiver powering at separation. | Two descriptions of the same sequence disagree; the volume must pick one for its worked examples. | `engine.py` `_tick_spacecraft_phase`; `manual/09_leop.md` | Open question 4. Power balance H3 is unaffected after timer expiry. |
| X10 | Licensing nation and registration | Canadian operator: ISED space station licence (spectrum), RSSSA licence for the imager, Canada as State of registry; launching State(s) per the launch contract. | EOSAT-1's ground network includes Iqaluit and Inuvik and the series is Canadian; the L1 interface needs one jurisdiction for its worked examples. | [ISEDN2]; [RSSSA]; [RSSSR]; [REGCONV] | No config equivalent; L1 owns the legal content. |

---

# Amendments and additions proposed in the chapters (merged 2026-12-03 from `analysis/EXTENSIONS_ch*.md`)

These amend X1–X10 above where they say so (X2 refinement and X2a, X4 note, X5a and X5 clarification, X8b) or add chapter-level values (A8-x, X12-x, X13-x). None changes a configured value. Finding identifiers are the final ones of Appendix F.

<!-- merged from analysis/EXTENSIONS_ch05.md -->
## EOSAT-1 extension proposals from Chapters 5 and 6

None. Chapter 5 uses X1–X10 as they stand and records V2-DR-06; Chapter 6 uses assumptions A6-1 to A6-5 (NUMBERS_ch06.md), which are not EOSAT-1 values.

<!-- merged from analysis/EXTENSIONS_ch06.md -->
## EOSAT-1 extension proposals from Chapter 6

None. Chapter 6 uses assumptions A6-1 to A6-5 (NUMBERS_ch06.md), which are not EOSAT-1 values.

<!-- merged from analysis/EXTENSIONS_ch07.md -->
## EOSAT-1 extension proposals from Chapter 7

| ID | Quantity | Proposed value | Reasoning | Source | Consistency with configs |
|---|---|---|---|---|---|
| X2a (amends X2, proposed) | Separation-switch placement | At least one of SW-A/SW-B/SW-C on a different rail or face, actuated by a different dispenser surface | All three switches on the −Z rail feet form a common cause that can reduce RF and deployment fault tolerance from 2 to 0 (V2-DR-08) | [CDS14] 2.3.2, 2.3.7; [EXONOVA] switch rules | Hardware detail only; simulator models one separation transition |

<!-- merged from analysis/EXTENSIONS_ch08.md -->
## EOSAT-1 extension proposals from Chapter 8

| ID | Quantity | Proposed value | Reasoning | Source | Consistency with configs |
|---|---|---|---|---|---|
| X5a (amends X5) | State of charge at final charge before dispenser close-out | 93 % (computed 92.8 %) for a 90 % separation SoC after ≤ 60 days | X5's 90 % final charge and simulation.yaml's 90 % separation SoC are inconsistent once storage drain (2.8 % in 60 d under A8-1/A8-2) is counted; finding V2-DR-09 | ch08_battery.py; X5; [SXRPUG] App. D scenario A | Keeps simulation.yaml eps.initial.soc_pct = 90; engine.py 95 % conflict (V2-DR-06) unchanged |
| A8-1 | Self-discharge of BPX cells at 20 °C | 1 %/month | Assumption pending datasheet | — | Inside X5 ≤ 3 %/60 d |
| A8-2 | Protection-circuit quiescent current | 20 µA | Assumption pending datasheet | — | Inside X5 ≤ 3 %/60 d |

<!-- merged from analysis/EXTENSIONS_ch10.md -->
## V2 Chapter 10 (with 9 and 11): proposed EOSAT-1 extensions and assumptions

For the editor to merge into `EOSAT1_EXTENSIONS.md` / `NUMBERS.md`. None changes a configured value.

| ID | Quantity | Proposed value | Reasoning | Source | Consistency with configs |
|---|---|---|---|---|---|
| X2 (refinement) | Separation-switch placement | SW-A and SW-B in the positive line **downstream of the battery/array junction**, SW-C in the common return; RBF in series. | X2 as written ("in the battery positive line") leaves the body cells (0.198 m2) able to power the bus: RF/deploy cut set of order 1 (V2-DR-12). CDS 2.3.1.1 counts solar cells as part of the power system. | [CDS14] 2.3.1-2.3.2; analysis/ch10_inhibits.py | Hardware detail only; simulator unchanged. |
| X8b | Timer pair with tolerance margin (alternative to X8, author to rule) | Deployment timer **1860 s**, transmitter-enable timer **2760 s** (first RF 46.0 min) | X8 (2700 s) and the configured 1800 s have zero margin; 1860/2760 s cover timer tolerances of 3.23 % / 2.17 % (V2-DR-15). | [CDS14] 2.4.4, 2.4.5; analysis/ch10_inhibits.py | Would touch `simulation.yaml phases`; not to be applied without the author's ruling. |
| X4 (note) | Propellant path count | Former module: X4's "three inhibits" holds for activation (cut-set order 6); against seat leakage the order is 2 (latch seat, FCV seat). Iodine thruster (15 December 2026): order 5 against reservoir heating in the dispenser (three switches, propulsion line, heater command), 3 under the counting rule, 6 against firing; no valve seat. | V2-DR-14 (closed for EOSAT-1); §10.5.1. | [SXRPUG] 5.5.7 | None. |
| A10 | Separation-switch contact bounce | <= 10 ms | Typical miniature snap-action switch; replace with the switch data sheet. | assumption | None. |
| A11 | Hardware timer tolerance cases | 0.1, 1, 2, 5 % | Parametric; DITL at temperature corners measures the real value. | assumption | None. |
| A12 | CG weighing set-up | Three cells at 120 deg on r = 0.20 m, sigma_F = 0.05 N | Typical laboratory platform; V1 owns the real fixture. | assumption | None. |
| OC-01 | Operations constraint | No propulsion arming before T+604 800 s (7 days); preferred long-term fix an on-board time-since-separation arm interlock. | RPUG 3.3.4 vs `prop.yaml interlocks.min_phase` 6 at T+48-72 h. | [SXRPUG] 3.3.4 | Would add one interlock parameter to `prop.yaml` if adopted. |

<!-- merged from analysis/EXTENSIONS_ch12.md -->
## V2 Chapter 12 — proposed EOSAT-1 extension values

| ID | Quantity | Proposed value | Reasoning | Source | Consistency |
|---|---|---|---|---|---|
| X5 (clarification) | Time and means of the final charge | Through an EXOpod Nova access window at dispenser close-out, L-30 d in X7; storage counted from close-out | EXOpod Nova has no standard charging umbilical; its access windows allow charging by a person [EXONOVA 4.2.5, 5.4]. X5's "L-14 d or the dispenser close-out, whichever is later" reduces to close-out when the team leaves at L-30. | [EXONOVA]; X5, X7 | No config equivalent. The final-charge value itself follows V2-DR-09 (93 %, pending ruling). |
| X12-1 | Separation state-of-charge floor (planning) | 84 % | Battery-only survival (no Sun, 9.3 W beacon load from receiver-on at 30.5 min) to the worst-case first usable Iqaluit/Troll pass over all separation times; 83.3 % rounded up. | `ch13_separation.py` §F | Uses `eps.yaml` battery, `simulation.yaml` uv_v (45.8 %), `orbit.yaml` stations. |
| X12-2 | GSE charge current for an access-window recharge | 1 A [ASSUMPTION] | Below C/3 for the 3.47 Ah pack; a conservative campaign-charger limit. | — | `eps.yaml` charge_efficiency 0.94 used in the recharge time. |
| X12-3 | Slip recharge rule | Storage ≤ 60 d: no action; > 60 d: waive if the ×2-drain prediction ≥ 84 %, else recharge through an access window | Protects against a drain known to a factor of two (Ch 12 Table 12.5). | Ch 12 §12.6.3 | Uses the Chapter 8 drain model (A8-1, A8-2). |

<!-- merged from analysis/EXTENSIONS_ch13.md -->
## V2 Chapter 13 — proposed EOSAT-1 extension values

| ID | Quantity | Proposed value | Reasoning | Source | Consistency |
|---|---|---|---|---|---|
| X13-1 | LEOP station network | All five configured stations (Iqaluit, Troll, Svalbard, Inuvik, O'Higgins) for the first day, against O1's Iqaluit + Troll | With two stations the worst-case second usable pass is 6.12 h after separation, needing 98.0 % SoC under the battery-only bound; five stations bring it to 2.87 h and 67.8 % (V2-DR-10). | `ch13_separation.py` §C, §F | `orbit.yaml ground_stations` unchanged; affects O1's LEOP plan, not the configuration. |
| X13-2 | Minimum usable first-contact pass | 4 min after transmitter enable [ASSUMPTION] | Enough for LEOP-001's first acquisition and boot steps. | O1 ch. 14 card flow | — |
| X13-3 | Receiver-on time after separation | 30.5 min (timer 1 800 s + 30 s power stabilisation) | Simulator sequence of X9; battery load starts here. | `simulation.yaml`; `manual/09_leop.md` §3.1 | Consistent with H4b (first RF 31.67 min). |

## 2026-12-15 — notes from the GenCube review

- **X1.** J-SSOD W6U limit corrected from 6.8 kg to 10.2 kg (340.5 mm) and 10.8 kg (366.0 mm), JAXA JX-ESPC-101133
  Rev E clause 2.1.5; EOSAT-1's margin to the 366.0 mm figure is −1.578 kg. Rail length: CDS Rev. 14.1 draws 366.0 mm
  for 6U and 12U; Exolaunch names 340.5 mm 6U and 365.9 mm 6UXL.
- **X2.** Confirmed as the series inhibit chain by the owner's ruling of 15 December 2026: three separation switches,
  SW-A and SW-B in the positive line downstream of the battery and array junction (V2-DR-12 placement), SW-C in the
  return, RBF pin in series. Added condition: the single-point ground sits on the load side of SW-C and nothing else
  joins battery negative to structure; test line, battery negative to structure ≥ 1 MΩ with every inhibit open
  (Chapter 10 §10.2.3 and §10.7.1).
- **X3, X4.** Labelled as the former monopropellant module's. EOSAT-1's iodine thruster has no pressure vessel; its
  hazards are H-03 and H-03a of Chapter 7.
- **Battery.** 100 Wh as configured, 100.8 Wh by S3's arithmetic; finding V2-DR-21. No value changed.
