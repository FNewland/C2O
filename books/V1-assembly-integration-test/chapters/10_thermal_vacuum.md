# Chapter 10 — Thermal Vacuum, Thermal Cycling and Thermal Balance

> **Recommended background.** GSFC-STD-7000B (GEVS) §2.6, Table 2.6-1 and Appendix B §2.6; ECSS-E-ST-31C (Thermal control) §3.2 for the definitions of temperature ranges; ECSS-E-ST-10-03C Rev.1 for thermal test margins and cycles; LSP-REQ-317.01 Table 1 for bake-out. This chapter uses the margin ladder of Chapter 3 (Fig. 3.3), the EGSE limit sets of Chapter 7 (V1-X15) and the functional tests of Chapter 8. Volume S2, *Spacecraft Thermal Control*, owns the thermal design, the allowable flight temperatures and the correlated model; this chapter owns the test that produces the data S2 correlates against and that screens the spacecraft for workmanship.

A thermal-vacuum (TVAC) test puts the spacecraft in a vacuum chamber and drives it hot and cold while it runs. It is the only ground test that combines the absence of convection, the temperature extremes of the mission and the spacecraft's own dissipation, and it is the test in which a small spacecraft most often shows faults that had been invisible on the bench: a board that resets when cold, a connector that opens at temperature, a heater thermostat wired to the wrong zone, a radio whose frequency drifts out of the receiver's capture range, a battery that will not charge. This chapter derives EOSAT-1's test temperatures from its predicted ranges and its units' ratings, places the spacecraft's 16-node thermal network in a chamber to find which unit governs each plateau and what the others reach, times the cycles with the full network, plans the thermal balance that S2 needs, and assembles the chamber runs. Two design-review findings come out of the analysis, and they change the test.

## Learning objectives

By the end of this chapter, you will be able to:

1. Derive TVAC test temperatures per unit from predicted ranges, uncertainty and test margins by the GEVS and ECSS routes, and identify the unit that governs each plateau
2. Plan cycles, transition rates, dwell and stabilisation criteria, and estimate chamber time from a thermal model
3. Estimate a spacecraft's thermal time constant in a chamber and choose shroud, zone and baseplate strategies
4. Plan a thermal balance test that gives the thermal engineer the data to correlate the model
5. Combine bake-out, thermal balance and cycling into a set of chamber runs that respects every unit's limits

---

## 10.1 What thermal vacuum finds that nothing else does

GEVS states two purposes for thermal-vacuum cycling: to demonstrate the performance of the flight hardware over a temperature range extended just beyond what it will see in flight, and to provide environmental stress screening, repeated over enough cycles to expose latent workmanship defects before flight [GEVS §2.6.2]. Thermal balance testing, a phase of the same chamber run, has a different purpose: to show that the thermal design meets its requirements in bounding simulated environments and to provide temperature and power data for correlating the thermal model [GEVS §2.6.2].

For a CubeSat GEVS Appendix B lists four reasons to put the system in a chamber [GEVS App. B §2.6.1]:

- **Bake-out**, from a "do no harm" perspective, so that the CubeSat carries no outgassing products that might contaminate the primary payload.
- **Balance**, to demonstrate the thermal analysis and temperature control.
- **Temperature**, so that all components are shown to work together as timing and other parameters change with temperature.
- **Cycling**, to weed out weak designs and workmanship; because small hardware cycles fast, a cycle is cheap, and a high-temperature burn-in may be an alternative to extra cycles.

Appendix B also relaxes the GEVS dwell: a CubeSat need not dwell 24 hours at each extreme, and dwell should be based on how quickly internal temperatures stabilise and how long the performance tests take; it notes that 100 hours hot and 100 hours cold of failure-free operation reduces the risk that a vacuum or temperature problem is missed, and asks projects to weigh any reduction carefully [GEVS App. B §2.6.2].

*[Source: GSFC-STD-7000B §2.6.2 and Appendix B §2.6]*

A cheaper ambient-pressure thermal cycle cannot replace the chamber at system level. Convection carries a large share of the heat out of a powered board in air and none in orbit, so a board that runs at +40 °C on the bench may reach +60 °C in vacuum; a voltage regulator mounted on a thermal pad that has lost contact will overheat only in vacuum. Corona and multipaction in RF and high-voltage parts are pressure-dependent. Lubricants and some materials outgas or creep. A thermal cycle at ambient pressure screens solder joints and component attachments and has a place in unit testing.

---

## 10.2 Test temperatures

### 10.2.1 From calculated to test ranges

ECSS-E-ST-31C defines a ladder of temperature ranges for each unit [ECSS-E-ST-31, §3.2]. The *calculated* range is what the thermal model predicts for the mission cases. Adding the modelling uncertainty gives the *predicted* range; ECSS-E-ST-31C notes that, before a thermal balance test has correlated the model, uncertainties below 10 K are not normally applied. The *design* range is the range the thermal control is designed to maintain. *Acceptance* and *qualification* ranges then add test margins outside the design range. On the other side of the interface, the unit has its own allowable flight temperatures (AFT) and, if it was qualified, its own qualification range. Chapter 3 drew the ladder (Fig. 3.3); S2 X2 sets EOSAT-1's policy: 10 K uncertainty before correlation, 5 K after, 5 K acceptance margin and 5 K more for qualification.

GEVS uses a shorter ladder with the same logic. The protoflight test temperature is at least 10 °C beyond the AFT range of each unit (Figure 2.6-1 of GEVS), and at subsystem and system level the system protoflight condition is defined as a minimum of 15 °C outside the predicted mission temperature ranges, which already includes the 5 °C design or uncertainty margin [GEVS §2.6.3.2.1.1; Table 2.6-1 note 5]. The temperatures reached at system level may be limited by "the least robust range" of the collection of units [GEVS §2.6.3.2.1.1]. Two further GEVS rules matter for EOSAT-1:

- For units with fixed-set-point operational heaters, the cold-end margin may be reduced from 10 °C to 5 °C, and higher-level testing with the heater control enabled need not attempt to drive the hardware below the set point [GEVS §2.6.3.2.1.1].
- For actively controlled hardware such as thermoelectric coolers or heaters with selectable set points, the range of control is demonstrated in the worst hot and cold thermal environments during thermal balance [GEVS §2.6.3.2.1.1].

*[Source: ECSS-E-ST-31C §3.2; GEVS §2.6.3.2.1.1 and Table 2.6-1; S2 EOSAT1_EXTENSIONS X1, X2]*

### 10.2.2 The EOSAT-1 inputs

Until S2 publishes a correlated analysis, the only predicted ranges for EOSAT-1 are the results of the simulator's own 16-node thermal network (`tcs.yaml network:`, documented in `docs/plan_2026-11/THERMAL_MODEL.md` §5): battery +5 to +22 °C, the low end held by its heater thermostat (on at +5 °C, `tcs.yaml`), and OBC −12.6 to +33 °C, the low end from the cold-season load shed (NUMBERS H3). These are *calculated* ranges in the ECSS sense. They come from an uncorrelated model and carry no uncertainty allowance.

The allowable ranges are S2's (S2 X1): the GomSpace BPX battery charges between 0 and +45 °C and discharges between −20 and +60 °C [GS-BPX]; the iOBC-class computer operates between −25 and +65 °C; the TriScape100 imager operates between −10 and +50 °C and survives −25 to +65 °C [SIMERA-TS100]. The OBC upper limit replaces the +85 °C assumed in NUMBERS H3.2, which S2 has shown mixes two different boards' ratings.

### 10.2.3 Three routes to a plateau, and a finding

V1-X06 set the plateaus at predicted ± 10 °C, the GEVS protoflight margin applied directly to the simulator's ranges. That treats the uncorrelated calculation as if it were already the margined prediction, and so omits the uncertainty allowance that both standards add before the test margin. Table 10.1 shows the three routes side by side.

**Table 10.1** — EOSAT-1 test temperatures by three routes, for the two units with predicted ranges. All values in °C.

| Unit | Calculated (network) | V1-X06 as written (± 10) | GEVS note 5 (± 15) | ECSS (± 10 uncertainty, ± 5 acceptance, ± 5 qualification) | AFT (S2 X1) | Recommended target |
|---|---|---|---|---|---|---|
| Battery | +5 … +22 | −5.0 … +32.0 | −10.0 … +37.0 | −15.0 … +42.0 | charge 0 … +45; discharge −20 … +60 | heater-controlled when operating; −10 non-operating … +37 |
| OBC | −12.6 … +33 | −22.6 … +43.0 | −27.6 … +48.0 | −32.6 … +53.0 | −25 … +65 | −25.0 … +48.0 |

*[Source: analysis/ch10_tvac.py section M; NUMBERS H3; S2 EOSAT1_EXTENSIONS X1, X2]*

The recommendation takes the GEVS route, which is the series' protoflight policy, and caps each limit at the unit's allowable range, because EOSAT-1's units are commercial products whose own qualification ranges are not known to the project and must not be exceeded by a system test. The OBC cold target is therefore −25 °C, 2.6 K short of the GEVS −27.6 °C: the OBC cold margin achieved is 12.4 K against the 15 K asked. The OBC hot target, +48 °C, sits 17 K below its +65 °C rating. The battery's hot target of +37 °C leaves 8 K to its charge limit. The battery's cold end is heater-controlled in operation, so under the GEVS fixed-set-point rule the operating plateau does not drive it below its +5 °C thermostat; the non-operating soak takes it to −10 °C (its +5 °C predicted minimum less 15 °C), well inside its −20 °C discharge limit, with charging inhibited.

This completes design-review finding **V1-DR-04**, opened in Chapter 3. The options are:

- *Keep V1-X06 (± 10 on calculated values).* Cheapest; under-tests by the uncertainty allowance until S2 correlates its model, and fails the GEVS definition of the system protoflight condition.
- *Adopt ± 15 on calculated values capped at the AFT (recommended).* Meets GEVS where the units allow it and records each shortfall (OBC cold, 2.6 K) for a waiver or a unit-level test.
- *Run thermal balance first, correlate, then set the cycling plateaus.* Gives the best plateaus, at the cost of a pause between the balance and the cycling while S2 correlates. A schedule-limited CubeSat campaign can rarely afford that pause, so the single chamber run of §10.6 puts the balance first so that a gross model error can still change the plateaus before cycling starts.

### 10.2.4 Governing units: the chamber model

A chamber has one or two temperatures that the test engineer controls (shroud and baseplate), and a spacecraft has many units that each respond differently to them. The plateau is reached when the *governing* unit hits its target or when any unit hits its limit, whichever comes first, and the other units take whatever temperatures the spacecraft's internal conductances give them. Choosing the chamber settings is therefore a thermal-analysis problem, and the model that answers it is the flight model with the orbital environment replaced by the chamber.

**Worked example 10.1.** *Plateau settings for EOSAT-1 from its thermal network.*

*Inputs.* The 16-node network of `tcs.yaml` (node capacitances, 18 conductors, 7 internal radiative couplings, the external surfaces and their coatings, the three heaters with their thermostats), with the wings stowed and coupled to their body panels by the configured 1.0 W/K stowed contact; body surfaces radiate to the shroud with their configured emittances (εA = 0.2470 m² in total, matching NUMBERS H4.2 × H4.3). A structure-to-baseplate conductance of 2 W/K through the rails and test adapter `[ASSUMPTION]`. Two operating cases built from the line powers in `eps.yaml` and `aocs.yaml`: *hot operational*, 41.25 W (OBC and PDU 6 W, receiver 1.5 W, transmitter 5 W DC of which 85 % is heat, imager imaging 5.5 W, FPA cooler 15 W rejected to the structure, AOCS NOMINAL 9 W); *cold operational*, 11.5 W (OBC 6 W, receiver 1.5 W, AOCS COARSE_SUN 4 W) plus the battery and OBC heaters on their thermostats. Targets from Table 10.1; limits from S2 X1 (battery 0/+45 °C while it may charge, OBC −25/+65 °C, imager +50 °C operating and −25 °C survival when off).

*Method.* Solve the steady-state energy balance of all 16 nodes for a given chamber temperature, with each heater modelled as an ideal thermostat that supplies the power needed to hold its node at the ON set point up to its rated power. Search the chamber temperature for each target and each limit. Then repeat with a second shroud zone facing the −Z panel (the imager's radiator), held at its own temperature.

*Result, single zone.* Table 10.2 gives the chamber temperatures at which each unit reaches its target or limit.

**Table 10.2** — Chamber (shroud = baseplate) temperatures at which each EOSAT-1 unit reaches its target or limit, single-zone chamber, from the tcs.yaml network.

| Plateau | Unit | Reaches target at | Reaches limit at |
|---|---|---|---|
| Hot operational | OBC | +32.1 °C (+48 °C) | +49.8 °C (+65 °C) |
| Hot operational | Battery | +26.8 °C (+37 °C) | +35.1 °C (+45 °C) |
| Hot operational | Imager | (no predicted range) | **+16.6 °C** (+50 °C) |
| Cold operational | OBC | −44.9 °C (−25 °C) | same |
| Cold operational | Battery | heater-controlled | −39.4 °C (0 °C, heater saturated) |
| Cold operational | Imager (off) | (no predicted range) | **−29.1 °C** (−25 °C survival) |

*[Source: analysis/ch10_tvac.py C.sz_*]*

The imager governs both ends. Mounted on a low-conductance island with its own radiator on the −Z face (`tcs.yaml`: 0.04 W/K from that panel to the structure, 0.02 W/K from the imager to the structure), it rejects its 5.5 W only by radiation from the −Z face. In orbit that face looks at cold space; in a single-zone chamber it looks at a shroud set for the bus, and the imager reaches its +50 °C limit when the chamber is only at +16.6 °C. At that setting the battery is at +27.3 °C and the OBC at +33.2 °C, short of their targets by 9.7 K and 14.8 K. At the cold end the imager, switched off, reaches its −25 °C survival limit at −29.1 °C, where the OBC is still at −10.1 °C, 14.9 K short of −25 °C. A single-zone test of EOSAT-1 would therefore test the bus electronics at little more than their predicted ranges.

*Result, two zones.* With a separate shroud panel (or a temperature-controlled plate) facing the −Z face, the main zone can drive the bus while the second zone holds the imager at its limit. The hot plateau is then set by the OBC reaching +48 °C with the main zone at +32.4 °C and the −Z zone at +5.1 °C; the battery reaches +42.1 °C, above its +37 °C target and 2.9 K inside its charge limit. The cold plateau needs one more decision. If the battery may charge, its 0 °C limit is reached with its heater saturated at a main-zone temperature of −39.6 °C, where the OBC is at −19.7 °C, 5.3 K short. With charging inhibited (the bus held on the EGSE supply through the umbilical and the battery on discharge only, the arrangement V1-X06 proposed), the battery's limit becomes its −20 °C discharge AFT and the OBC governs: −25.0 °C with the main zone at −45.3 °C and the −Z zone at −14.6 °C; the battery sits at −5.3 °C with its 8 W heater at 100 % duty, and the OBC heater is also saturated at 4 W.

*Checks.* (1) Global energy balance at the two-zone hot plateau: dissipation minus radiation to both zones minus baseplate conduction is −7.1 × 10⁻¹⁵ W, i.e. the solution conserves energy to rounding. (2) A one-node hand balance at the single-zone hot plateau, P = εAσ(T⁴ − T_c⁴) + G_bp(T − T_c), gives a mean skin temperature of +28.6 °C against the network's area-weighted skin temperature of +28.3 °C. (3) At that plateau 42 % of the dissipation leaves by radiation and 58 % through the baseplate, which shows how strongly a 2 W/K baseplate path shapes the test.

**Table 10.3** — Predicted temperature of each published EOSAT-1 thermistor (and the unpublished nodes) at the plateaus, from the tcs.yaml network. Two-zone values are the recommended test; single-zone values show why the second zone is needed. All values in °C.

| ID | Node | Hot, 1 zone | Hot, 2 zones | Cold, 1 zone | Cold, 2 zones (charge inhibited) |
|---|---|---|---|---|---|
| 0x0400 | +X panel | +26.3 | +41.1 | −22.1 | −37.1 |
| 0x0401 | −X panel | +26.6 | +41.4 | −22.0 | −37.0 |
| 0x0402 | +Y panel | +27.0 | +41.8 | −16.8 | −31.1 |
| 0x0403 | −Y panel | +26.9 | +41.7 | −21.8 | −36.8 |
| 0x0404 | +Z panel | +26.9 | +41.7 | −21.8 | −36.8 |
| 0x0405 | −Z panel (imager radiator) | +46.6 | +46.4 | −25.1 | −24.9 |
| 0x0406 | OBC | +33.2 | **+48.0** | −10.1 | **−25.0** |
| 0x0407 | Battery | +27.3 | +42.1 | +6.3 | −5.3 |
| 0x0603 | Imager body | **+50.0** | +50.0 | **−25.0** | −25.0 |
| 0x0409 | Iodine reservoir (heater off) | +27.2 | +42.0 | −21.7 | −36.7 |
| – | Structure | +28.7 | +43.5 | −21.0 | −36.1 |
| – | TT&C | +35.9 | +50.7 | −19.1 | −34.2 |
| – | AOCS suite | +37.7 | +52.5 | −17.0 | −32.1 |
| – | Thruster body | +27.2 | +42.0 | −21.7 | −36.7 |

Bold marks the governing unit at each plateau. *[Source: analysis/ch10_tvac.py C.T_*; tcs.yaml param_ids; payload.yaml param_ids (0x0603)]*

The two-zone result exposes the next set of questions, which the TRR has to answer before the test: the S-band transceiver and AOCS units reach +50.7 °C and +52.5 °C at the hot plateau and have no AFT in S2's table yet (S2 X1 lists them as TBD), so their supplier ranges must be found and checked; the propulsion module's tank temperature has no limit band in `mcs/limits.yaml` (V1-X08), which S5 must supply before the module is driven to −36.5 °C. The FPA thermistor (0x0408) is actively controlled and is treated separately in §10.5.2.

The shortfalls and the second zone together make design-review finding **V1-DR-13**: a single-zone chamber cannot test EOSAT-1's bus to its targets because the imager reaches its limits first; the test specification requires a separately controlled shroud zone or plate facing the −Z face, charging inhibited at the cold operational plateau, and AFTs for the TT&C and AOCS units and a tank limit before the TRR. If no two-zone facility is available, the alternative is to test at the imager-limited settings and accept the bus shortfalls of Table 10.2 by waiver, supported by unit-level evidence for the OBC and battery.

![Figure 10.1](figures/out/fig_v1_10_1_unit_ranges.png)

**Figure 10.1** — EOSAT-1 unit ranges: the simulator's calculated range, the GEVS margined target, the allowable ranges of S2 X1, and the range achieved in the two-zone chamber. The imager has allowable ranges only; its predicted operating range awaits S2.

### 10.2.5 Non-operating soak and switch-on

The spacecraft is launched unpowered, so GEVS Appendix B notes that the survival case for a CubeSat may be the unpowered launch configuration [GEVS App. B §2.6.3]. EOSAT-1's TVAC run starts with a cold non-operating soak: everything off, chamber at −10 °C, the battery reaching its −10 °C non-operating target as the spacecraft equilibrates with no dissipation. The imager (−10 °C) is inside its survival range and also at its operating minimum, so it may be switched on there.

The switch-on test that matters most for EOSAT-1 is the *cold restart* of the on-board computer, because the OBC's predicted minimum (−12.6 °C) comes from a load-shed case in which a watchdog reset could happen. It is performed at the cold operational plateau, with the OBC at −25 °C, by commanding a reset and watching the boot over the umbilical. The imager is not switched on at the cold plateau, because it sits at its −25 °C survival limit, 15 K below its operating minimum; its own cold switch-on is done at the end of the non-operating soak.

---

## 10.3 Cycles, rates and dwell

### 10.3.1 How many cycles

GEVS prescribes a minimum of 12 thermal-vacuum cycles before flight for all non-cryogenic flight hardware, accumulated across the levels of assembly [GEVS §2.6.3.2.2.1]. Its preferred protoflight approach gives the system test the final four cycles and the instrument or subsystem hardware eight cycles before delivery; the alternate approach reduces system cycles to two in exchange for more cycles at the lower levels [GEVS Table 2.6-1, note 1]. GEVS adds that the small size and integrated nature of CubeSats may lend itself to completing all cycles at the CubeSat (system) level, and that 12 cycles to protoflight levels before flight is still the standard and should be the goal [GEVS §2.6.2.2.3].

The launch provider has figures of its own. The rideshare guide's table for containerised CubeSats lists thermal vacuum or thermal cycling as an advised test, and for a protoflight unit gives a range of −24 to +61 °C and 14 cycles [SPX-RPUG Table 6-2, as read for this edition; `TO BE CONFIRMED against the current guide`]. The test is advised, so the figures do not bind EOSAT-1, but they sit beside the GEVS ones when the cycle count is decided: 14 cycles is 3.5 times the four planned, and the +61 °C upper end is 18.9 K above the battery's hot plateau of +42.1 °C (Table 10.3) and above its 45 °C red-high limit, the conflict of V1-DR-03 in another form.

V1-X06 planned four system cycles, the GEVS preferred number for the system level. But EOSAT-1's units are commercial products whose suppliers' acceptance cycles are not documented to the project; for a CubeSat with no lower-level TVAC of its own, four system cycles reach a third of the 12-cycle workmanship goal. This is design-review finding **V1-DR-14**. The options are:

- *Four system cycles plus documented supplier evidence.* Obtain each supplier's acceptance thermal-cycle record (number, range, pressure) and count it towards the 12. Cheapest in chamber time; depends on suppliers releasing data.
- *Twelve system cycles.* Meets the goal at system level, as GEVS allows for CubeSats; costs chamber time (§10.3.3).
- *Four system cycles plus a high-temperature burn-in.* GEVS Appendix B names burn-in as an alternative to extra cycling and suggests a 500-hour burn-in at elevated temperature as a screen for parts, design and workmanship issues [GEVS App. B §2.3.4, §2.6.1]; it can run on the bench at ambient pressure, in parallel with other work.

### 10.3.2 Rates, stabilisation and dwell

GEVS suggests a maximum transition rate of 1 °C/min at every level of assembly, noting that higher levels of assembly may not achieve it [GEVS Table 2.6-1 note 6]. LSP-REQ-317.01 allows up to 5 °C/min for its CubeSat bake-out [LSP-317, Table 1]. For system testing, soak and dwell time begin when 98 % of the temperature sensors are within 2 °C of the expected test temperature or are changing at less than 0.1 °C per hour [GEVS §2.6.3.2.3]; GEVS also gives a preliminary overall stabilisation criterion of less than 0.1 °C per hour, continuously decreasing for 4 consecutive hours, for all sensors [GEVS §2.6.4.2.5]. The system plateau of 24 hours in Table 2.6-1 is relaxed for CubeSats to the stabilisation time plus the performance test time [GEVS App. B §2.6.2]. V1-X06's assumed stabilisation criterion of 1 °C/h is ten times looser than GEVS; this chapter uses the GEVS 2 °C band for dwell start, which the network transient can evaluate directly, and keeps 0.1 °C/h for the thermal balance (§10.5).

### 10.3.3 Time constants and chamber time

A lumped estimate gives the order of magnitude. The spacecraft's heat capacity is the sum of the network's node capacitances, 9 859 J/K (NUMBERS H4.1). Linearised at 293 K, its radiative conductance to a shroud is G_rad = 4σεAT³ = 1.41 W/K, so the radiation-only time constant is

$$\tau = \frac{C}{4\sigma\varepsilon A T^3 + G_{bp}}$$

which gives 1.94 h with no baseplate and 0.80 h with the 2 W/K baseplate. After a 10 K step, a first-order system approaches its plateau as ΔT(t) = ΔT₀ e^{−t/τ} and its rate of change is ΔT₀/τ · e^{−t/τ}, so it takes τ ln(ΔT₀/1 K) to come within 1 K (4.47 h radiation only at 293 K; 1.85 h with the baseplate) and τ ln(ΔT₀/(0.1 K/h · τ)) to fall below 0.1 K/h (7.6 h and 3.9 h). The nonlinear radiation-only solution reaches 1 K in 4.12 h because radiation is stronger at the warmer plateau than the 293 K linearisation assumes (NUMBERS H4.5). Figure 10.2 compares the two.

![Figure 10.2](figures/out/fig_v1_10_2_settling.png)

**Figure 10.2** — Approach to a plateau after a 10 K chamber step, for the EOSAT-1 heat capacity and emittance: nonlinear solution (solid) against the linear estimate (dashed), with radiation only and with a 2 W/K baseplate. The baseplate cuts the settling time by more than half.

*[Source: analysis/ch10_tvac.py section T; NUMBERS H4.4, H4.5]*

**Worked example 10.2.** *One EOSAT-1 cycle on the full network.*

*Inputs.* The network and two-zone plateaus of Worked example 10.1; chamber zones ramped at 1 °C/min between the cold and hot settings (the largest zone change, main zone from −45.3 °C to +32.4 °C, takes 1.29 h); hot operational loads during the hot leg and cold operational loads during the cold leg, with heaters enabled on their thermostats throughout; a 3 h comprehensive performance test (CPT) at each plateau `[ASSUMPTION H4.7]`.

*Method.* Integrate the 16-node transient (LSODA, maximum step 120 s) from the cold plateau steady state through the hot leg and back. Dwell starts when the OBC, battery, imager, TT&C, AOCS, structure and propulsion nodes are all within 2 °C of their steady-state plateau values (GEVS system criterion).

*Result.* From the start of the ramp, the units are stable at the hot plateau after 6.6 h and at the cold plateau after 9.0 h; the cold leg is slower because the thermostatic heaters fight the transition and the radiative coupling weakens as the spacecraft cools. With a 3 h CPT at each plateau a cycle takes 21.7 h. Figure 10.3 shows the computed cycle.

*Sanity check.* The D1-style linear formula t = 2ΔT/Ṫ + 2(t_dwell + t_CPT) with a 2 h dwell gives 12.6 h for the same plateaus, because it ignores the lag of the spacecraft behind the chamber; the single-node baseplate time constant (0.80 h) would allow the main structure to settle within about 3 h of the end of the ramp, but the network's slower units (the imager on its low-conductance island, and the thruster with its iodine reservoir on a 0.057 W/K link) take longer, and they set the dwell start.

![Figure 10.3](figures/out/fig_v1_10_3_profile.png)

**Figure 10.3** — One computed EOSAT-1 TVAC cycle in a two-zone chamber: chamber zones (grey), OBC, battery and imager, with the hot and cold CPT windows. The OBC governs both plateaus (+48 °C and −25 °C); the −Z zone holds the imager at its +50 °C limit and its −25 °C survival limit. The battery's flat segment near +5 °C is its heater thermostat.

**Table 10.4** — EOSAT-1 TVAC chamber time for four and twelve cycles (cycle 21.7 h; fixed allowances 24 h pump-down and bake, 8 h set-up, 24 h thermal balance, NUMBERS H4.8).

| Cycles | Chamber time | Hot CPT hours (3 h per cycle) |
|---|---|---|
| 4 (V1-X06) | 143 h (5.9 days) | 12 h |
| 12 (GEVS goal) | 316 h (13.2 days) | 36 h |

*[Source: analysis/ch10_tvac.py T.cycle_h, T.campaign_*, T.hot_cpt_hours_*]*

The linear first estimate of Chapter 3 (104.7 h, 4.4 days, from a 12.2 h cycle) is replaced by these figures, which the rest of the book uses. Neither plan reaches the 100 h hot and 100 h cold of failure-free operation that GEVS Appendix B recommends considering; a project that cannot afford those hours in a chamber should use the burn-in option of V1-DR-14 and record the residual risk.

### 10.3.4 Retest after rework

GEVS ties the TVAC retest to where in the flow the failure occurred. For hardware that fails during system-level testing and is removed for repair, the unit is retested for at least 6 cycles before reinstallation and the system then completes at least 2 further cycles if system testing remains; if no further system testing is planned, the unit needs at least 10 cycles before reinstallation; ideally the cycles completed after the rework meet the 12-cycle specification [GEVS §2.6.2.2.2]. For a CubeSat without unit-level TVAC facilities of its own, a unit failure in system TVAC is expensive: the 6 unit cycles need a unit fixture and a chamber slot, or the unit is reinstalled and the system repeats enough cycles to restore the count. Chapter 14 works the rule on an example.

---

## 10.4 The chamber

### 10.4.1 Shroud, zones, baseplate and heaters

A TVAC chamber for EOSAT-1 needs a vacuum of 1 × 10⁻⁵ hPa or better (V1-X14; LSP-REQ-317.01 asks 1 × 10⁻⁴ Torr for its bake-out [LSP-317, Table 1]), a shroud whose temperature can be driven from below −50 °C to above +75 °C (the two-zone plateaus of Table 10.3 and the 70 °C bake of §10.6), a temperature-controlled baseplate, and the second controlled zone that Worked example 10.1 showed to be necessary. Small chambers often achieve this with a liquid-nitrogen or refrigerated shroud and one or more independently controlled plates: one under the spacecraft and one, here, facing its −Z face at a short distance. For the thermal balance the baseplate path is reduced (low-conductance supports) so that the spacecraft rejects heat by radiation as in orbit, and absorbed orbital fluxes are simulated with heater plates or skin heaters on the external surfaces, set from S2's predicted absorbed fluxes for each case.

### 10.4.2 Instrumentation

Test thermocouples are bonded beside each published thermistor (0x0400 to 0x0409, V1-X07), on each unit that has no thermistor of its own (TT&C, AOCS suite, thruster body, imager body), with a witness plate in view of the thruster exit plane (V1-DR-19), on the fixture and adapter, and on the shroud zones and baseplate. The flight thermistors read through the EGSE; the test thermocouples read through the facility logger with a common time reference, so that S2 can compare the two and calibrate the flight sensors. GEVS asks that test temperature sensors be placed so that they represent the unit's reference point, usually its baseplate, and be agreed in advance [GEVS §2.6.2.4.3]. Chamber pressure, shroud zone temperatures, heater-plate powers and spacecraft bus voltage and current are logged at the same rate as the temperatures.

The MCS used as EGSE (Chapter 7) runs the test-mode limit set V1-X15. Table 10.3 shows why it is needed: at the cold plateau the OBC sits at −25 °C and at the hot plateau the battery at +42.1 °C, both beyond flight yellow limits, and the OBC cold value is also beyond its −20 °C red-low limit in `mcs/limits.yaml` (NUMBERS H3.4). Without the test-mode set every plateau would raise alarms that operators learn to ignore, which is the worst habit a test can teach. The AIT red-low that Chapter 7 derived for the OBC, −25 °C, now equals the cold target, so the test-mode set leaves no room for the chamber's control tolerance; finding V1-DR-17 records this, and Chapter 14 resolves it at the test readiness review.

### 10.4.3 Time constants and orientation

The time constants of §10.3.3 drive the facility choices. A spacecraft coupled only by radiation takes more than 7 hours to meet a 0.1 °C/h criterion after a 10 K step; the baseplate halves that. The spacecraft's orientation in the chamber matters for heat pipes and for any liquid inside it. EOSAT-1 carries none: its 0.378 kg of iodine is a solid held in the reservoir's porous matrix (`prop.yaml`) and adds 55 J/K to the reservoir node's 200 J/K (`tcs.yaml`). The reservoir is among the slowest nodes because of its weak link to the thruster body. At the hot plateau it sits at +42.0 °C, where the iodine vapour pressure is 0.16 kPa; with the feed path open to vacuum the simulator's open-orifice law gives up to 11 mg/h (C5.24), which is why the reservoir heater stays off throughout the test and a witness plate watches the exit plane (V1-DR-19).

---

## 10.5 Thermal balance

### 10.5.1 The two EOSAT-1 cases

V1-X07 proposes two steady-state balance cases in the same chamber run: hot operational (imaging duty, FPA cooler on) and cold safe mode (survival heaters only). For each, the chamber boundary is set to reproduce S2's predicted orbit-average absorbed heat on each face, the spacecraft runs in the mode of the case, and the test waits for stability. The deliverables to S2 are the steady temperatures of every thermocouple and thermistor, the dissipation of every powered unit (from the EPS telemetry of each line and the facility supply), the heater duty cycles, and the chamber boundary temperatures and heater-plate powers, all time-tagged.

The stabilisation criterion for balance is stricter than for cycling, because the purpose is a measured energy balance. GEVS proposes either the overall criterion of less than 0.1 °C/h, or a zone-by-zone criterion in which the energy change rate MC_p dT/dt of each thermally distinct zone is below 3 % of that zone's dissipation; for zones cycling on thermostats, a heater is considered stable when its duty cycle repeats within 5 % over three successive cycles [GEVS §2.6.4.2.5]. Applied to the whole of EOSAT-1, the 3 % rule allows 0.45 K/h in the hot case (41.25 W) and 0.13 K/h in the cold case (11.5 W); the cold case is close to the 0.1 °C/h overall criterion and the hot case is four times looser. With radiation-only coupling (τ = 1.94 h) a 10 K approach meets the 3 % rule in 4.7 h (hot) and 7.2 h (cold). The 24 h balance allowance of NUMBERS H4.8 covers the two cases with a few hours for set-up, and no more: a project should plan on extending it if the first case does not converge.

*[Source: GSFC-STD-7000B §2.6.4.2.5; analysis/ch10_tvac.py section B]*

The battery and OBC heaters cycle on their thermostats in the cold case, so their nodes never settle in the energy-rate sense; the duty-cycle criterion applies to them. The heater duty in the worst cold operational case is itself a requirement to verify (S2 X2 sets < 70 %, from GEVS §2.6.4.1), which the cold balance case measures directly.

### 10.5.2 The FPA cooler: an actively controlled node

EOSAT-1's focal plane is held at −15 °C by a miniature Stirling-class cooler of 15 W, whose achievable lift depends on its sink, the imager body (`tcs.yaml`). The configuration records measured lifts of 32.35 K at a +12 °C sink and 32.83 K at a +20 °C sink when idle, so the lift grows by about 0.060 K per kelvin of sink temperature. GEVS treats such hardware as actively controlled: its range of control is demonstrated in the worst hot and cold environments during thermal balance, at the minimum and maximum set points [GEVS §2.6.3.2.1.1].

At the hot cycling plateau of Table 10.3 the imager body sits at +50 °C. Extrapolating the configured lift linearly to that sink gives an achievable FPA floor of about +15.4 °C, far above the −15 °C set point and above the −3 °C imaging-readiness limit (`tcs.yaml fpa_envelope.imaging_max_c`). The extrapolation is an estimate outside the measured range, labelled as such; P1 and S2 own the cooler model. Its consequence for the test holds whatever the exact floor: the cooler cannot be shown to hold the focal plane at the hot cycling plateau, and a pass criterion that asks it to will fail every hot plateau.

This is design-review finding **V1-DR-15**. The test specification defines the FPA criteria at each plateau as agreement of the achievable floor (published at 0x0424) with the model at the measured sink, and moves the demonstration of the −15 °C and −20 °C set points to the hot balance case, where the imager body sits at its predicted operating temperature. The finding also feeds P1: the imager's hot operational AFT (+50 °C) is reached in the chamber before the bus reaches its targets, and the focal plane's regulation margin at that temperature is negative.

---

## 10.6 A chamber plan for EOSAT-1

### 10.6.1 Bake-out first, battery out

LSP-REQ-317.01 requires a CubeSat thermal-vacuum bake-out at a minimum of 70 °C for at least 3 hours after thermal stabilisation, or, if the CubeSat cannot reach that temperature, 60 °C for at least 6 hours, at 1 × 10⁻⁴ Torr; it notes that bake-out temperatures are not to exceed qualification temperatures [LSP-317, Table 1 notes 5, 7]. The 70 °C bake exceeds the battery's 45 °C red limit by 25 K and its 60 °C discharge maximum by 10 K, and the 60 °C alternative still exceeds the red limit by 15 K (NUMBERS H5; Chapter 5). It also exceeds the imager's +50 °C operating limit; the imager survives +65 °C unpowered [SIMERA-TS100], so even a battery-out bake at 70 °C goes 5 K beyond the imager's survival range, and the imager must be either removed or protected by a local cold plate during the bake (Chapter 5 records this as finding V1-DR-05). V1-X08 therefore plans:

1. **Run A, bake-out of the spacecraft without its battery** (battery replaced by a mass and thermal dummy, imager on a cold plate held at or below +60 °C), at 70 °C for 3 h after stabilisation, with a TQCM or witness plates to confirm the outgassing rate at the end. The 24 h pump-down and bake allowance of NUMBERS H4.8 covers this run.
2. **Battery bake** in a small chamber at ≤ 40 °C, 5 K below the BPX charge limit, with a TQCM end criterion, before the battery is integrated (V1-X08).
3. **Run B, the TVAC run with the flight battery**: thermal balance, cycling and the functional tests, with no further bake.

Chapter 5 records the residual question, which is a design-review item already: whether the launch provider accepts a 70 °C bake of the spacecraft minus battery and a 40 °C bake of the battery as meeting its bake-out requirement. The question goes to V2.

### 10.6.2 Run B in order

The sequence for Run B puts the steps in the order that protects the hardware and gives the earliest warning:

1. Pump-down with the spacecraft off; monitor pressure for outgassing bursts; the iodine reservoir heater (`HEATER_THRUSTER`) is off and inhibited for the whole run.
2. Cold non-operating soak at −10 °C; cold switch-on of the imager at its −10 °C operating minimum; CPT baseline in vacuum.
3. Thermal balance, cold case (survival heaters only), then hot case (imaging duty, cooler on, FPA set-point demonstration per V1-DR-15). Data to S2 for a quick-look correlation.
4. Cycling: the number of cycles per V1-DR-14, each hot operational and cold operational plateau with a CPT on the first cycle and a reduced functional test on the others; cold OBC restart on the first cold plateau.
5. Return to ambient with the spacecraft warmer than the shroud, so that any outgassed material condenses on the cold shroud, away from the imager window; repressurise with dry nitrogen.
6. Post-test CPT at ambient.

Figure 10.3 in §10.3.3 shows one cycle of step 4. A pre-test prediction of the whole run from the same network, with the actual chamber settings, is the document the test conductor holds during the run: deviations of more than a few kelvin from the prediction at a plateau are the first sign of either a model error (which S2 wants to know about) or a hardware fault (which the test conductor must investigate before the next transition).

### 10.6.3 The simulator as pre-test predictor

The simulator's thermal network is the model that produced every number in this chapter; Worked example 10.1 took it out of orbit and put it in a chamber by replacing the orbital fluxes with shroud and baseplate boundary conditions. The simulator itself does not offer that boundary condition today: a "chamber mode" in `thermal_network.py` with fixed shroud zone and baseplate temperatures is a proposed feature, listed for the simulator owner in TOOLS.md. With it, the operations team's own MCS could drive the simulated spacecraft through the same procedure as the real one, compare predicted and measured telemetry live, and rehearse the TVAC anomaly procedures (for example a battery heater that fails open at the cold plateau, Problem 3) before the test.

---

## Summary

| Topic | Key points |
|---|---|
| Purpose | TVAC demonstrates performance just beyond flight temperatures and screens workmanship; balance gives S2 correlation data; GEVS App. B relaxes dwell to stabilisation plus test time for CubeSats |
| Test temperatures | GEVS system protoflight: 15 °C beyond calculated (10 test + 5 uncertainty), capped at the unit AFT. V1-X06's ± 10 omits the uncertainty (V1-DR-04). Targets: OBC −25/+48 °C; battery heater-controlled cold, +37 °C hot, −10 °C non-operating |
| Governing units | In a single-zone chamber the imager governs both ends (+50 °C at +16.6 °C chamber; −25 °C at −29.1 °C), leaving the OBC 14.8 K and 14.9 K short. A second zone at the −Z face lets the OBC govern (V1-DR-13) |
| Cold plateau | Battery charging inhibited (bus on EGSE) so the OBC can reach −25 °C; both heaters saturate |
| Cycles | GEVS goal 12 before flight; four system cycles meet a third of it without supplier evidence (V1-DR-14); burn-in is the alternative |
| Time | τ = 1.94 h radiation only, 0.80 h with a 2 W/K baseplate; the full network gives a 21.7 h cycle; 4 cycles 5.9 days, 12 cycles 13.2 days of chamber time |
| Balance | Two cases; GEVS 3 % energy-rate criterion is 0.45 K/h hot and 0.13 K/h cold; about 5 h and 7 h to converge |
| FPA cooler | Floor about +15 °C at the hot plateau: criteria moved to the hot balance case (V1-DR-15) |
| Runs | Run A battery-out 70 °C bake with the imager protected; battery baked at ≤ 40 °C; Run B balance, cycles and tests |

---

## Problems

1. **Imager plateaus.** The TriScape100 operates from −10 to +50 °C and survives −25 to +65 °C. S2 predicts (hypothetically) an operating range of +5 to +30 °C for the imager body. Derive its GEVS protoflight targets, cap them at its ratings, and state its margins. Which end is limited by the rating? *(Answer: targets −10 to +45 °C; neither is capped; margins 15 K both ends; the cold target equals the operating minimum, so a further 0.1 K would breach it.)*

2. **Rates.** Compute the chamber ramp time between the two-zone main-zone settings (−45.3 °C and +32.4 °C) at 1 °C/min and at 3 °C/min. Explain why the faster chamber barely shortens the cycle. *(Answer: 1.29 h and 0.43 h; the spacecraft lags with a time constant of 0.9–2 h and its slowest nodes take several hours to settle, so the cycle is dominated by stabilisation.)*

3. **Heater failure.** At the cold operational plateau of Table 10.3 the battery heater fails open. Using the network results, estimate where the battery goes, say what limit it reaches first and what the test procedure must instruct. *(Answer: the network gives −39.3 °C for the battery, 19.3 K below its −20 °C discharge AFT, and the OBC follows to −27.8 °C, past its −25 °C AFT, because the battery heater no longer warms the +Y side; the procedure must raise both chamber zones at once, keep the battery on discharge only, and open an anomaly report before any further transition.)*

4. **Balance design.** Design a two-case thermal balance test for EOSAT-1. For each case list the spacecraft mode, the chamber boundary, the stabilisation criterion and the measurements S2 needs. *(Answer outline: hot operational and cold safe; LN₂ shroud with face heaters set from S2 absorbed fluxes, low-conductance supports; 3 % energy-rate or 0.1 °C/h for 4 h, heater duty repeatable within 5 % over three cycles; all thermistors and thermocouples, line powers, heater duty, boundary temperatures and plate powers.)*

5. **Baseplate.** Show the effect of a conductive baseplate of G = 2 W/K on the EOSAT-1 time constant, and compute the time to fall below 0.1 °C/h after a 10 K step with and without it. *(Answer: τ from 1.94 h to 0.80 h; 7.6 h to 3.9 h.)*

6. **A run under five days.** Combine bake-out, thermal balance and four cycles into a schedule under five days of chamber time, stating every assumption. Is it possible with the 21.7 h cycle of Worked example 10.2? What would you change? *(Answer: 4 × 21.7 + 56 h = 143 h exceeds 120 h; options are moving the bake to its own battery-out run (Run A), shortening the CPT at intermediate plateaus to a reduced functional test, or accepting the alternate GEVS approach with fewer system cycles plus burn-in.)*

7. **ECSS route.** Repeat Table 10.1 for the OBC with ECSS's 10 K uncertainty, 5 K acceptance and 5 K qualification margins. Where does the result exceed the OBC rating, and what does that imply for a system-level test? *(Answer: −32.6 to +53.0 °C; the cold end is 7.6 K beyond the −25 °C rating, so the system test cannot reach it and the margin must come from unit-level evidence or a waiver.)*

---

## References

1. NASA Goddard Space Flight Center, *General Environmental Verification Standard (GEVS)*, GSFC-STD-7000B, 28 April 2021, §2.6 (Table 2.6-1, §2.6.2.2.2, §2.6.2.2.3, §2.6.3.2, §2.6.4) and Appendix B §2.3.4, §2.6. [GEVS] https://standards.nasa.gov/sites/default/files/standards/GSFC/B/0/gsfc-std-7000b_signature_cycle_04_28_2021_fixed_links.pdf
2. ECSS, *Space engineering — Thermal control general requirements*, ECSS-E-ST-31C, 15 November 2008, §3.2. [ECSS-E-ST-31] https://ecss.nl/standard/ecss-e-st-31c-thermal-control/
3. ECSS, *Space engineering — Testing*, ECSS-E-ST-10-03C Rev.1, 31 May 2022. [ECSS-E-ST-10-03] https://ecss.nl/standard/ecss-e-st-10-03c-rev-1-testing-31-may-2022/
4. ECSS, *Space engineering — Testing guidelines*, ECSS-E-HB-10-03A, 31 May 2022. [ECSS-E-HB-10-03] https://ecss.nl/home/ecss-e-hb-10-03a-testing-guidelines-31-may-2022/
5. NASA Launch Services Program, *Program Level Dispenser and CubeSat Requirements Document*, LSP-REQ-317.01 Rev. B, 30 January 2014, Table 1. [LSP-317] https://explorers.larc.nasa.gov/APMIDEX2016/MO/pdf_files/11_LSP-REQ-317_Rev_B_final.pdf
6. Space Exploration Technologies Corp., *Rideshare Payload User's Guide*, Version 11, August 2026. [SPX-RPUG] https://storage.googleapis.com/rideshare-static/Rideshare_Payload_Users_Guide.pdf
7. GomSpace, *NanoPower BPX 100 Wh datasheet*, document 1076870 v1.1.0, 2025. [GS-BPX] https://gomspace.com/wp-content/uploads/2025/09/gs-ds-nanopower-BPX-100-Wh-1076870-1.1.0.pdf
8. Simera Sense, *TriScape100 Datasheet*, document 036760 rev. 3. [SIMERA-TS100] https://satcatalog.s3.amazonaws.com/components/770/SatCatalog_-_Simera_Sense_-_TriScape100_-_Datasheet.pdf
9. Henninger, J. H., *Solar Absorptance and Thermal Emittance of Some Common Spacecraft Thermal-Control Coatings*, NASA RP-1121, 1984 (coating properties in `tcs.yaml`). [HENNINGER-1984] https://ntrs.nasa.gov/citations/19840015630
10. Volume S2, *Spacecraft Thermal Control*, EOSAT-1 extensions X1 and X2 (series cross-reference).
11. EOSAT-1 configuration: `sim/configs/eosat1/subsystems/tcs.yaml`, `eps.yaml`, `aocs.yaml`, `payload.yaml`, `prop.yaml`, `mcs/limits.yaml`; `docs/plan_2026-11/THERMAL_MODEL.md`; analysis script `analysis/ch10_tvac.py` and `analysis/NUMBERS_ch10.md`.
