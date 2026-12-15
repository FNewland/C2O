# Chapter 8 — Batteries for Launch

> **Recommended background.** Chapter 7 (hazards, severity and design for minimum risk). *Concurrent Spacecraft Design* (D1), the chapter on power budgets. S3 (*Spacecraft Power Systems*) covers cell electrochemistry, battery sizing and the in-orbit charge regime; this chapter covers the battery from the day it is charged for flight to the hours after separation when it is the spacecraft's only reliable source of power.

Every CubeSat launches with a charged lithium-ion battery, and no other part of the spacecraft attracts so many separate sets of rules. The dispenser specification wants the battery disconnected and protected; the launch provider wants it at a flight-like state of charge during vibration testing, off during launch, and declared as a hazardous system; transport regulations want each battery type tested before it can be shipped; and the operations team wants as much energy in it as possible at separation, because for the first hours in orbit the stowed, tumbling spacecraft may generate less power than it uses.

This chapter follows the battery through those demands. It starts with the cell as a hazard and the protection that controls it, moves to the test evidence a launch provider and a shipper expect, then to the choice of state of charge at launch and the drain during storage, and ends with the battery's role as the clock that bounds the launch and early orbit phase (LEOP). The worked example takes EOSAT-1's 100 Wh BPX pack from final charge to six hours after separation. It finds that the configured 90 % state of charge at separation needs a final charge of 92.8 % under the stated drain assumptions, and that the stowed spacecraft, power-neutral on average in a uniform tumble, loses up to 4.76 W in the flat spin about its major axis that a tumbling body tends to settle into. Both results are written up as design-review findings.

## Learning objectives

By the end of this chapter, you will be able to:

1. Explain the lithium-ion failure modes that matter at launch (thermal runaway, internal short, overcharge, over-discharge, external short, temperature abuse) and the control for each
2. Specify the protection functions and test evidence a CubeSat battery needs for the dispenser provider, the launch provider and transport regulations
3. Choose a state of charge for final charge, compute the drain through storage to separation, and state the trade between launch energy and stored hazard
4. Compute the energy balance of a stowed, tumbling CubeSat for uniform-tumble and flat-spin attitude models, and from it the battery-only endurance that bounds LEOP
5. Plan the shipping and handling of a spacecraft with an installed lithium-ion battery

---

## 8.1 The lithium-ion cell as a hazard

### 8.1.1 Energy in a small volume

A lithium-ion cell stores energy in the electrochemical potential between a lithium-intercalation cathode and a graphite (or similar) anode, separated by a porous polymer film soaked in an organic electrolyte. The 18650 cells of EOSAT-1's BPX pack each hold about 12.5 Wh (3.47 Ah at a nominal 3.6 V), and eight in series hold 100 Wh, or 360 kJ. That energy is released usefully through the external circuit. Under abuse it can be released inside the cell.

### 8.1.2 Failure modes

A launch safety review asks about the following modes.

- **Thermal runaway.** Above a temperature that depends on chemistry and state of charge, exothermic reactions between the electrodes and the electrolyte generate heat faster than the cell can lose it. The cell vents hot, flammable gas and may ignite; its heat can drive the neighbouring cells into runaway in turn. Thermal runaway is the end state of most of the other modes.
- **Internal short circuit.** A defect (a metal particle from manufacture, a separator flaw, lithium dendrites grown during abuse) connects the electrodes inside the cell. A small internal short discharges the cell slowly and may go unnoticed; a large one heats the cell locally and can start runaway. Internal shorts from manufacturing defects are rare and are controlled mainly by cell selection and screening, because no external circuit can interrupt them.
- **Overcharge.** Charging above the cell's upper voltage limit plates metallic lithium on the anode and decomposes the cathode and electrolyte, generating heat and gas. A series pack is vulnerable because the charger sees only the pack voltage; a cell with less capacity than its neighbours reaches full charge first and is overcharged while the pack is still within its limit.
- **Over-discharge.** Discharging below the lower limit can dissolve the copper current collector of the anode; when the cell is later recharged, copper can redeposit as dendrites and cause an internal short. A cell that has been deeply over-discharged is a hazard on its next charge.
- **External short circuit.** A short across the pack terminals drives a current limited only by the internal resistance, heating the cells and the harness. For EOSAT-1's pack (internal resistance 0.05 Ω in the configuration) at 28.8 V the prospective current is 576 A.
- **Temperature abuse.** High temperature on the pad or in a closed dispenser accelerates degradation and moves the cell towards runaway; charging below about freezing plates lithium. The battery's maximum predicted temperature in the dispenser is an ICD line (Chapter 5) that S2 (*Spacecraft Thermal Control*) must close.

### 8.1.3 The cell as a pressure vessel

Each cell is a sealed metal can that builds internal pressure when it is abused. The rideshare guide lists batteries among the "other pressurized equipment" designed to its pressure-system factors table [SXRPUG]. In practice a commercial 18650 cell's can and vent are qualified by its manufacturer, and the CubeSat team's evidence is the cell type's test record (§8.3) rather than its own burst test. The range therefore sees the battery under two hazard headings, stored energy and pressurised equipment, and the safety data package should address both.

*[Source: [SXRPUG] §5.5.4; `eps.yaml` battery (BPX DS 1076870 values as recorded in the configuration)]*

---

## 8.2 Protection circuits and cell balancing

### 8.2.1 What the dispenser specification asks

The CubeSat Design Specification requires batteries to have circuit protection for charging and discharging to prevent unbalanced cell conditions, and asks for additional manufacturer documentation or testing for modified, custom or non-UL-listed cells [CDS14]. It allows powered battery protection circuitry while the rest of the power system is off from delivery to deployment [CDS14]. The rideshare guide likewise allows, during launch, only the circuits that sense battery inhibits or isolation [SXRPUG].

### 8.2.2 Protection functions

A protection circuit for a series lithium-ion pack provides at least:

1. **Per-cell overvoltage cut-off**, which stops charging when any cell reaches its upper limit. For the BPX's 18650 cells the configured pack window of 24.0–33.6 V corresponds to 3.00–4.20 V per cell.
2. **Per-cell undervoltage cut-off**, which disconnects the load when any cell reaches its lower limit, preventing over-discharge.
3. **Overcurrent and short-circuit protection** in both directions, by a current-sense cut-off, a fuse or both.
4. **Temperature protection**, inhibiting charge outside a temperature range and disconnecting at a high temperature.
5. **Balancing**, which equalises cell voltages so that no cell is driven to its limits before the others.

The EOSAT-1 power system adds its own bus-level ladder above the pack's protection. The undervoltage flag and in-model load shed sit at 28.4 V (45.8 % state of charge on the configured linear open-circuit voltage curve), the EPS safe-mode level at 27.7 V (38.5 %) and lower levels below that [`simulation.yaml` eps.bus_protection]. At 28.4 V the average cell is at 3.55 V, well above its 3.00 V cut-off, so the spacecraft's own protection acts long before the pack's last-resort cut-off does.

### 8.2.3 Why balance matters in a series pack

In an 8S pack the same current flows through every cell, so the pack's usable capacity is set by its weakest cell. A cell with 5 % less capacity than the others reaches 4.20 V first on charge and 3.00 V first on discharge; without per-cell protection the charger would push it past 4.20 V while the pack voltage still read within limits. Balancing (passive bleeding of the highest cells or active transfer of charge between cells) keeps the cells together, and per-cell voltage monitoring catches a cell that drifts. For the launch, the relevant fact is that a pack charged to a target state of charge for flight should be balanced at that charge, and its cell voltages recorded at close-out.

*[Source: [CDS14] §2.3.1.2, §2.3.6; [SXRPUG] §7.6; `eps.yaml`; `simulation.yaml`]*

---

## 8.3 Test evidence

### 8.3.1 What three audiences want

Several audiences ask for evidence about the battery, and they want different things.

The **dispenser provider and launch provider** want to know that the battery cannot become a hazard during integration and launch: the protection functions of §8.2, the cell type and its qualification, the pack's survival of the launch environment, and the inhibit tests with the battery in its flight state. The rideshare guide requires the batteries to be in a flight-like charge state during random vibration testing of power inhibits, with any RBF or GSE inhibits removed [SXRPUG].

The **shipper and the transport regulator** want to know that the battery type has passed the UN transport tests. In the United States, the hazardous-materials regulations require each lithium cell or battery to be of a type proven to meet the criteria of Part III, sub-section 38.3 of the UN *Manual of Tests and Criteria*, require the manufacturer to keep a record of the tests and to make a test summary available, and require cells and batteries to have a venting device or be designed against violent rupture, to prevent external short circuits and to prevent dangerous reverse current [CFR173185].

The **spacecraft team itself** wants to know that the cells in its flight pack are good ones: matched in capacity and internal resistance, free of manufacturing defects, and stable in self-discharge.

### 8.3.2 Cell lot screening

Flight packs are built from cells drawn from one production lot and screened. Typical screening steps are a visual and dimensional inspection, open-circuit voltage and internal resistance measurement on receipt, capacity measurement over one or more charge-discharge cycles, a self-discharge check over a storage period (a cell whose voltage falls faster than its lot-mates may have a small internal short), and matching of the cells chosen for one pack. For a commercial pack such as the BPX the screening is done by the pack supplier, and the team's evidence is the supplier's acceptance data for the flight unit. A team building its own pack takes on the screening and its documentation, which is the case the CDS has in mind when it asks for additional documentation for custom cells [CDS14].

### 8.3.3 Pack-level tests

The flight pack is tested as part of the spacecraft: functional checks of the protection functions where they can be exercised safely; charge and discharge cycling in thermal vacuum within the spacecraft test; random vibration at flight charge (above); and a final capacity and cell-voltage record before shipment. Each test result goes into the battery hazard report as a verification (Chapter 7, Table 7.2).

### 8.3.4 The UN 38.3 test summary

The test summary that US rules require the manufacturer to make available contains, among other elements, the manufacturer's details, the test laboratory, a unique report number, the date, a description of the cell or battery, the tests conducted with their results, and the name and title of the responsible person [CFR173185]. A CubeSat team buying a commercial pack should obtain this summary with the pack, because the integrator and the shipper will ask for it. The sub-section 38.3 tests themselves are defined in the UN Manual, which this volume has not yet been able to verify directly; Chapter 12 returns to the transport tests once the source is confirmed.

*[Source: [SXRPUG] §6.7.7; [CFR173185] (a)(1)–(a)(4); [CDS14] §2.3.6]*

---

## 8.4 State of charge at launch and dormancy

### 8.4.1 Off from delivery to deployment

From the moment the spacecraft is delivered to the launch vehicle until it is deployed, the CDS requires its power system to be off: no powered functions (command and data handling, RF, attitude control, deployable actuation), with batteries and solar cells disconnected from them by the deployment switches [CDS14]. The rideshare guide adds that all payload systems, batteries included, are off during launch apart from inhibit-sensing circuits [SXRPUG]. A CubeSat in a dispenser without access windows therefore cannot be charged, monitored or topped up after close-out. The energy it separates with is the energy it was closed out with, less what leaks away in storage.

Larger rideshare payloads may have umbilical charging and monitoring channels [SXRPUG], and the guide allows final battery charging in the payload processing facility with SpaceX coordination [SXRPUG]. The guide's launch-readiness scenarios describe the options for a payload with charging access: batteries charged to full and flight-ready until 45 days after encapsulation; charged before rollout and flight-ready for up to five days after the last charge; or charged on the pad with charging ended before T-1 hour, the spacecraft tolerating disconnection from charging for at least 72 hours [SXRPUG]. A CubeSat in a closed dispenser is the first scenario taken to its extreme: it must be flight-ready from its final charge at the integrator, which for EOSAT-1 is between L-45 and L-30 days [EXTENSION X7], to separation.

### 8.4.2 Drain in storage

Two mechanisms drain the pack after final charge. **Self-discharge** is the slow internal loss of a lithium-ion cell, usually stated as a percentage of capacity per month at a reference temperature. **Quiescent current** is drawn by whatever stays connected to the pack: the protection circuit and any inhibit-sensing circuit. With a self-discharge rate $r_{sd}$ (fraction of capacity per month) and a quiescent current $I_q$, the state-of-charge loss over $t$ days is

$$\Delta SoC=r_{sd}\frac{t}{30.44}+\frac{I_q\,24\,t}{C_{Ah}}$$

The second term is in fractions of capacity, with $I_q$ in amperes and $C_{Ah}$ in ampere-hours.

The rates for EOSAT-1's pack are not in the configuration. This chapter assumes a self-discharge of 1 % of capacity per month at 20 °C and a protection-circuit quiescent current of 20 µA [ASSUMPTIONS A8-1, A8-2: replace with the BPX datasheet values], which together stay inside the 3 % over 60 days that extension X5 allows and that Chapter 12 uses as its storage bound.

### 8.4.3 Choosing the launch state of charge

The launch state of charge is a trade. More charge gives the operations team more time to make first contact and to recover from a bad first pass (§8.6). Less charge reduces the energy available to a thermal-runaway event and slows calendar ageing, which for lithium-ion cells is faster at high state of charge and high temperature. Packs for long storage are often held near half charge for that reason, and charged to flight level only at the last opportunity.

For a CubeSat in a closed dispenser the last opportunity is the final charge before close-out, and the separation state of charge follows from it through the drain equation. The choice is therefore made backwards: decide the state of charge the spacecraft needs at separation, add the worst storage drain, and charge to that value, provided it does not exceed what the CDS and the integrator allow and what the cell's ageing tolerates. EOSAT-1's choice is worked in §8.7.

### 8.4.4 Launch slips

The storage period in the drain equation is from final charge to separation, and a launch slip lengthens it. If the slip is long enough that the separation state of charge falls below the needed value, the team must either accept the lower value or ask for the dispenser to be opened for a recharge, which may not be possible once the dispenser has been integrated on the launcher. Chapter 12 builds the recharge decision tree for EOSAT-1. Here the relevant number is the drain rate: under the assumptions above, 2.8 % in 60 days, or about 1.4 % a month.

*[Source: [CDS14] §2.3.1; [SXRPUG] §7.4, §7.6, §7.7, §9.5.2, App. D and I; EOSAT1_EXTENSIONS.md X5, X7]*

---

## 8.5 Shipping and handling

### 8.5.1 A spacecraft is equipment containing batteries

When a CubeSat travels from the team's laboratory to the integrator with its battery installed, transport rules treat it as equipment containing lithium-ion batteries. US rules, which mirror the UN model regulations in structure, require the battery type to meet the UN 38.3 criteria as described in §8.3, require packaging that protects the batteries against short circuit, damage from shifting and accidental activation, and set out specific conditions for batteries packed in equipment [CFR173185].

### 8.5.2 The 100 Wh line

The same rules give relaxed treatment to small cells and batteries: lithium-ion cells of at most 20 Wh and batteries of at most 100 Wh qualify for an exception with simpler packaging and marking, under conditions that differ for air and ground transport [CFR173185]. EOSAT-1's BPX pack is configured at 100 Wh (`eps.yaml`), which puts it on that line; S3's arithmetic from the cell capacity, 3.5 Ah × 28.8 V, gives 100.8 Wh, which puts it 0.8 Wh above. Its cells, at about 12.5 Wh each, are inside the cell limit. A 6U that flew two such packs would be a 200 Wh installation and would lose the small-battery treatment. The 100 Wh figure is the same one the CDS quotes from airline rules for passengers' batteries [CDS14], and it is one reason so many CubeSat battery products are sized just below or at it.

**Design-review finding V2-DR-21: the battery against the 100 Wh figure.** The figure reaches EOSAT-1 by two routes. In the transport rules it is the threshold of the small-battery exception. In the CubeSat specifications it is a note in Revision 14.1 [CDS14] and a requirement in the 6U specification, whose clause 3.1.5, as read for this edition, limits total stored chemical energy to 100 Wh [CDS6U]. EOSAT-1's pack is 100 Wh as configured and 100.8 Wh by S3's arithmetic, so it meets each limit with no margin or exceeds it by 0.8 Wh, according to how the energy is stated. The battery stays as it is. Options: (a) obtain the launch provider's and the dispenser provider's written position on which specification they flow down and how the energy is to be stated, and record it in the ICD; (b) request a waiver if the 6U clause applies and the energy is taken as 100.8 Wh; (c) for shipment, use the energy marked on the pack and stated in its UN 38.3 test summary, and plan the transport under the provision that figure falls in. Recommendation: (a) at the mission integration kick-off, with the answer filed beside waiver W-01. The clause must be read in the specification itself and confirmed with the launch provider, and the shipping classification with the carrier under the rules in force on the day. Owner: V2 for the providers' position and S3 for the energy statement; V1 measures the capacity at acceptance (V1-DR-20).

Prototype batteries and low production runs, which may not have completed the type tests, have their own provision in the US rules with separate conditions [CFR173185]. A team building a custom pack should plan its transport route before it builds the pack, because the provision available may limit how the spacecraft can travel.

### 8.5.3 Handling at the integrator and the launch site

Battery handling at the integrator and the launch site is a hazardous operation when it involves charging or opening the pack, and it needs a procedure in the ground operations plan approved by the launch provider and the range [SXRPUG]. The usual controls are a charge procedure with per-cell voltage and temperature monitoring and abort limits, a charging set-up that cannot exceed the pack's limits, a short-circuit-safe connector and harness, personal protective equipment, and a fire-response plan for the room. The close-out checklist records the state of charge and cell voltages at final charge, the RBF status and the switch states, and is photographed (Chapter 12).

Air transport adds limits on the state of charge of some lithium-ion shipments and on the quantities carried. These limits change between editions of the regulations, and this volume has not verified the current values; Chapter 12 states the rule set for EOSAT-1's shipment once the sources are confirmed.

*[Source: [CFR173185] (b), (c), (e); [CDS14] §2.1.5; [SXRPUG] §9.5.3, §11.2]*

---

## 8.6 The battery after separation: the LEOP energy clock

### 8.6.1 Why the battery bounds LEOP

At separation a CubeSat with deployable solar wings is in its least capable power configuration: wings stowed, body cells only, tumbling at the tip-off rate with no attitude control, and, for EOSAT-1, running the on-board computer, receiver and beacon from the moment the separation timer expires. Until the ground makes contact, boots the application software, deploys the wings and brings the attitude under control, the only certain energy source is the battery. Its state of charge at separation and the stowed power balance together set how long the spacecraft can wait.

### 8.6.2 Generation from body cells in a tumble

For a flat cell area $A_i$ with outward normal $\hat{n}_i$ in sunlight of direction $\hat{s}$, the generated power is $K A_i\max(\hat{n}_i\cdot\hat{s},0)$, where $K$ is the array's effective power per unit area normal to the Sun. For a body with cell areas on several faces, the instantaneous power is

$$P(\hat{s})=K\sum_i A_i\max(\hat{n}_i\cdot\hat{s},0)$$

If the attitude is uniformly random over the sphere (a fast, unstructured tumble), each face's mean of $\max(\hat{n}\cdot\hat{s},0)$ is 1/4, so the mean sunlit power is

$$\bar{P}_{sun}=\frac{K A_{tot}}{4}$$

whatever the arrangement of faces. This result, for the mean projected area of a convex body (Appendix C), is the standard first estimate of a tumbling spacecraft's power.

### 8.6.3 Flat spin

A real tumble does not stay uniform. A body that dissipates energy internally (flexing panels, a sloshing propellant, harness movement) settles over time into a spin about its axis of maximum moment of inertia, its major axis, because that is the minimum-energy state for a given angular momentum. In a flat spin about body axis $\hat{a}$, with the Sun at angle $\theta$ from $+\hat{a}$, the faces whose normals lie along $\pm\hat{a}$ see a constant illumination and the faces perpendicular to $\hat{a}$ rotate through the Sun. Averaging over the spin phase, a face perpendicular to the axis contributes $A_i\sin\theta/\pi$, and the spin-averaged sunlit area is

$$\bar{A}(\theta)=A_{+a}\max(\cos\theta,0)+A_{-a}\max(-\cos\theta,0)+\frac{\sin\theta}{\pi}\sum_{i\perp a}A_i$$

Averaged over all spin-axis directions this returns $A_{tot}/4$ again, but for a particular Sun direction it can be far above or below the uniform value. The spin-axis direction is fixed in inertial space (angular momentum is conserved), so the Sun angle changes only slowly through the year and the first days in orbit see essentially one value of $\theta$.

### 8.6.4 Orbit-average balance with charge efficiency

Over an orbit with sunlit fraction $f_s$ and eclipse fraction $f_e=1-f_s$, a load $L$ and sunlit generation $P$, the energy into the battery per orbit is positive only in sunlight and is reduced by the charge efficiency $\eta_c$ (EOSAT-1's configuration gives 0.94). The orbit-average net power into the battery, for $P>L$, is

$$\bar{P}_{net}=f_s\,\eta_c\,(P-L)-f_e\,L$$

Setting $\bar{P}_{net}=0$ gives the break-even sunlit generation

$$P_{be}=L\left(1+\frac{f_e}{f_s\,\eta_c}\right)$$

and the break-even area $A_{be}=P_{be}/K$. A spacecraft whose spin-averaged sunlit area is below $A_{be}$ loses energy every orbit.

### 8.6.5 Battery-only endurance

The time from a starting state of charge $SoC_0$ to the load-shed level $SoC_{min}$ at a net deficit $\bar{P}_{net}<0$ is

$$t_{end}=\frac{(SoC_0-SoC_{min})\,E_{bat}}{-\bar{P}_{net}}$$

With no Sun at all, $\bar{P}_{net}=-L$ and this is the eclipse-side bound H3f.

---

## 8.7 Worked example: the EOSAT-1 battery from final charge to six hours after separation

### 8.7.1 Inputs

- Battery: 100 Wh, 3.47 Ah, 8S, 24.0–33.6 V linear open-circuit voltage, charge efficiency 0.94, CV taper from 90 % (`eps.yaml` battery).
- Separation state of charge: 90 % (`simulation.yaml` eps.initial.soc_pct); the engine's separation routine sets 95 % (X5, V2-DR-06).
- Load-shed level: 28.4 V, 45.8 % state of charge (`simulation.yaml` bus_protection.uv_v; H3f).
- Loads: during the 1800 s timer, nothing in the simulator's sequence or the on-board computer and receiver (6.0 + 1.5 = 7.5 W) in the manual's sequence (X9); after the timer, computer, receiver and UHF beacon, 9.3 W (`eps.yaml`, `ttc.yaml`; H3d).
- Array: $K$ = 291.2 W/m² at beginning of life from the configured loss stack (H3a); body cells 0.060, 0.060, 0.030, 0.030 and 0.018 m² on +X, −X, +Y, −Y and +Z, none on −Z, total 0.198 m² (H3b).
- Orbit: period 94.49 min from the TLE mean motion; eclipse fraction 0.372 (longest eclipse of the year), eclipse 35.15 min (O1 number log; `orbit.yaml`).
- Storage: final charge to separation ≤ 60 days (X5); self-discharge 1 %/month and quiescent current 20 µA [ASSUMPTIONS A8-1, A8-2].

### 8.7.2 Storage drain and final charge

The drain equation gives, over 60 days,

$$\Delta SoC=1.0\times\frac{60}{30.44}+\frac{20\times 10^{-6}\times 24\times 60}{3.47}\times 100=1.97+0.83=2.8\ \%$$

To separate at the configured 90 %, EOSAT-1 must be charged to 92.8 % at final charge. If it is charged to 90 % at final charge, as extension X5 currently reads, it separates at 87.2 %. Over the 45-day flight-ready period of the guide's first scenario the drain would be 2.1 %. As a check, the quiescent term alone is 20 µA for 1440 hours at 28.8 V, 0.829 Wh, which is 0.83 % of 100 Wh.

### 8.7.3 The first six hours

The script `analysis/ch08_battery.py` steps the battery energy at 10 s intervals from separation, with the timer loads, then the beacon-mode load, body-cell generation in sunlight (none in eclipse), the 0.94 charge efficiency on any surplus and the CV taper above 90 %. The cases that bound the problem pair separation at the start of the sunlit arc, or with no Sun at all, with the simulator's or the manual's timer sequence. A fifth case replaces the uniform tumble with a flat spin about +X with the Sun perpendicular to the spin axis.

Table 8.1 gives the results for the four cases.

**Table 8.1** — EOSAT-1 state of charge after separation from 90 %, stowed, by sequence and illumination.

| Case | SoC at timer expiry (30 min) | SoC at 6 h |
|---|---|---|
| Sun from separation, uniform tumble, simulator sequence | 94.93 % | 89.3 % |
| Sun from separation, uniform tumble, manual sequence | 92.78 % | 88.6 % |
| No Sun, simulator sequence | 90.0 % | 38.8 % |
| No Sun, manual sequence | 86.25 % | 35.1 % |
| Sun, flat spin about X with Sun perpendicular, simulator sequence | — | 66.7 % |

*[Source: `analysis/ch08_battery.py`; NUMBERS_ch08.md]*

Figure 8.1 shows the state of charge through storage and through the first six hours after separation.

![Figure 8.1](figures/out/fig_v2_08_1_soc.png)

**Figure 8.1** — EOSAT-1 battery state of charge. Left: storage from final charge to separation under the assumed drain (A8-1, A8-2), for a final charge of 92.8 % and of 90 %. Right: the first six hours after separation from 90 %, stowed, for the cases of Table 8.1, with the 45.8 % load-shed level. Data: `analysis/ch08_battery.py`.

In uniform-tumble sunlight the state of charge rises during the timer (the arrays charge a nearly idle battery) and then oscillates about a slowly falling mean. The orbit-average balance confirms the trend:

$$\bar{P}_{net}=0.628\times 0.94\times(14.41-9.3)-0.372\times 9.3=-0.44\ \mathrm{W}$$

where 14.41 W is $KA_{tot}/4$. Without the charge efficiency the same calculation gives −0.25 W (H3e). The stowed, uniformly tumbling spacecraft is power-neutral within the uncertainty of $K$ (the arrays are not at their 65 °C design temperature when tumbling), and slightly negative on the nominal numbers. It is not charging.

With no Sun, the battery falls from 90 % to the 45.8 % load-shed level in

$$t_{end}=\frac{(0.90-0.458)\times 100}{9.3}=4.75\ \mathrm{h}$$

after the timer expires (H3f). If the spacecraft separates at 87.2 % (final charge 90 %), the same calculation gives 4.45 h. The manual sequence costs 3.75 % of state of charge during the timer, 7.5 W for half an hour, which shows in the dark cases as the gap between 90.0 % and 86.25 % at timer expiry.

### 8.7.4 Attitude models

Figure 8.2 plots the spin-averaged sunlit area of the stowed spacecraft against the Sun angle for a flat spin about each body axis, with the uniform-tumble value $A_{tot}/4=0.0495$ m² and the break-even area for the 9.3 W beacon load,

$$A_{be}=\frac{9.3\,(1+0.372/(0.628\times 0.94))}{291.2}=0.0521\ \mathrm{m^2}$$

![Figure 8.2](figures/out/fig_v2_08_2_spin_area.png)

**Figure 8.2** — Spin-averaged sunlit cell area of stowed EOSAT-1 against the angle between the spin axis and the Sun, for flat spin about each body axis, with the uniform-tumble value and the break-even area for the 9.3 W beacon-mode load. Data: `analysis/ch08_battery.py`.

Table 8.2 gives the stowed power in a flat spin about each body axis.

**Table 8.2** — Stowed EOSAT-1 power in flat spin about each body axis, Sun direction uniformly distributed over the sphere.

| Spin axis | Minimum area (Sun angle) | Maximum area | Fraction of Sun directions below break-even | Worst orbit-average balance | Worst endurance from 90 % |
|---|---|---|---|---|---|
| X (major axis) | 0.0248 m² (90°) | 0.0649 m² | 0.513 | −4.76 W | 9.28 h |
| Y | 0.030 m² (0°) | 0.0532 m² | 0.661 | −3.81 W | 11.58 h |
| Z | 0.0 m² (180°) | 0.0601 m² | 0.424 | −9.3 W | 4.75 h |

*[Source: `analysis/ch08_battery.py`]*

The X axis matters most, because it is the axis a dissipative tumble tends towards. For a uniform box of EOSAT-1's dimensions the principal moments are in the ratio 1.0 : 0.778 : 0.33 for X : Y : Z, so X, normal to the two large 366 × 226 mm faces, is the major axis [ESTIMATE: uniform box; S4 owns the stowed inertia]. In a flat spin about X with the Sun near the spin plane, the two large faces, which carry 0.120 m² of the 0.198 m² of cells, are edge-on to the Sun and only the narrow faces rotate through it. The spin-averaged area drops to 0.0248 m², the sunlit generation to 7.23 W, below the 9.3 W load even in full sunlight, and the orbit-average balance to −4.76 W. For about half of all Sun directions (0.513) the X spin is power-negative.

The Z spin has the worst single case: with the Sun on the −Z side along the spin axis, the only face in sunlight is the −Z face, which carries the imager aperture and radiator and no cells. Generation is zero and the endurance equals the dark-case 4.75 h.

### 8.7.5 Sanity checks

- **Mean over directions.** For each spin axis the area averaged over a uniform distribution of Sun directions is 0.0495 m², equal to $A_{tot}/4$, as the convex-body theorem requires.
- **Monte Carlo against the closed form.** For a spin about X with the Sun at 45°, a Monte Carlo over 400 000 spin phases gives 0.0600 m², equal to the analytic $0.060\cos 45°+0.078\sin 45°/\pi=0.0600$ m².
- **Limiting cases.** With the Sun along +X in an X spin, only the +X face is lit at normal incidence and the area is 0.060 m²; the closed form gives the same. With no Sun the trace falls linearly at 9.3 W, 9.3 % of capacity per hour, after the timer, and the hand calculation $90-9.3\times 5.5$ gives the same 38.8 % at 6 h.
- **Second source.** The baseline script's Monte Carlo over 200 000 random Sun directions gives the same 0.0495 m² mean projected area (H3c).

### 8.7.6 Design-review finding V2-DR-09: final charge and separation state of charge

The simulator starts LEOP at 90 % state of charge, and extension X5 sets the final charge at 90 %. Both cannot be true once storage drain is counted: under the stated assumptions a 90 % final charge gives 87.2 % at separation after 60 days, and a 90 % separation needs a 92.8 % final charge. The difference is 0.30 h of dark-case endurance (4.75 h against 4.45 h).

The options are:

1. Amend X5 to a final charge of 93 % (rounded up from 92.8 %), keeping 90 % as the separation value the simulator and operations assume. The cost is a slightly higher stored energy at close-out and a little more calendar ageing.
2. Keep the 90 % final charge and change the simulator's separation state to the computed value for the planned storage period (87.2 % for 60 days), so that operations train on the value the spacecraft will have.
3. Make the separation state of charge a function of the actual storage period, computed at close-out and passed to operations in the hand-over package (Chapter 13).

The recommendation is option 1 for the reference case, with option 3 adopted as a campaign procedure, because a launch slip changes the storage period after close-out. The finding links to V2-DR-06, which records the 90 % and 95 % values for the same quantity in the configuration.

### 8.7.7 Design-review finding V2-DR-10: power-negative in a major-axis flat spin

Extension X6 and H3 treat the stowed, tumbling spacecraft as power-neutral. That holds for a uniform tumble, but a tumble that decays into a flat spin about the major axis X is power-negative for about half of the possible Sun directions, with a worst orbit-average deficit of 4.76 W and a worst endurance from 90 % of 9.28 h. A flat spin about Z with the Sun on −Z leaves the spacecraft with no generation at all and the battery-only 4.75 h.

The analysis supports these conclusions for LEOP planning:

- The first-contact plan must take the battery-only endurance as its bound. From 90 % at separation that is 4.75 h after timer expiry; from 87.2 % it is 4.45 h.
- The power-negative cases are slower than the battery-only bound (9.28 h worst for X), so a spacecraft that misses its first one or two passes still has time if the ground acts on the second or third contact.

The options to widen the margin are:

1. **Shorten the time to wing deployment.** Deploy the wings autonomously after a fixed time if no ground contact has occurred, which removes the dependence on the attitude. This needs a further hazard review (deployment while tumbling) and the 120 s and 30-minute rules are already met at that point.
2. **Reduce the beacon-mode load.** The 6.0 W computer line includes 3 W of power-distribution housekeeping; a lower-power bootloader state, or duty-cycling the beacon, would lower the break-even area below the uniform-tumble value.
3. **Raise the separation state of charge** (V2-DR-09, option 1), which buys about 0.3 h per 3 % of state of charge.
4. **Plan the first contacts for the X-spin case**, using Chapter 13's pass predictions to confirm that at least two contacts with the stations fall within 4.45 h of timer expiry for the planned separation times.

The recommendation is to adopt option 4 as the operations baseline now and to take option 1 to the author and to S3 and S7 (*Flight Software*) as a design question, since it changes the separation sequence. The finding feeds Chapter 13, which computes the first passes.

---

## Summary

Table 8.3 collects the chapter's main points.

**Table 8.3** — Chapter 8 in summary.

| Topic | Main points |
|---|---|
| Cell hazards | Thermal runaway as the end state of internal short, overcharge, over-discharge then recharge, external short and temperature abuse; cells are also sealed pressurised equipment |
| Protection | Per-cell over- and undervoltage, over-current, temperature, balancing ([CDS14] 2.3.6); EOSAT-1 bus UV at 28.4 V (3.55 V per cell) acts before the pack's 3.00 V cut-off |
| Evidence | Flight-like charge in vibration with inhibits active; cell lot screening; UN 38.3 type tests and test summary for transport ([CFR173185]) |
| State of charge and storage | Off from delivery to deployment; no charging in a closed dispenser; drain = self-discharge + quiescent; choose separation SoC first, add drain, charge to that |
| Shipping | Spacecraft is equipment containing batteries; 100 Wh per battery and 20 Wh per cell exception thresholds; EOSAT-1's pack is 100 Wh as configured and 100.8 Wh by S3's arithmetic (V2-DR-21); prototypes have separate conditions |
| LEOP clock | Uniform tumble gives $KA/4$; flat spin about the major axis can be far worse; break-even area with charge efficiency; battery-only endurance as the planning bound |
| EOSAT-1 | Drain 2.8 % in 60 days; final charge 92.8 % for 90 % at separation (V2-DR-09); balance −0.44 W uniform tumble, −4.76 W worst X spin; endurance 4.75 h dark, 9.28 h worst X spin (V2-DR-10) |

---

## Problems

**8.1** **Storage drain.** EOSAT-1's launch slips so that 90 days pass between final charge and separation. With the drain assumptions of §8.7 (1 %/month self-discharge, 20 µA quiescent), compute the state-of-charge loss and the separation state of charge from a 90 % final charge. How much dark-case endurance does the slip cost relative to a 90 % separation?

**8.2** **The 100 Wh line.** (a) Compute the energy of one 18650 cell of EOSAT-1's pack at 3.6 V nominal and compare it with the 20 Wh per-cell threshold. (b) A 12U design carries two BPX packs. What is the installed battery energy, and what changes for transport? (c) Give two other places in this volume where 100 Wh appears as a threshold or reference.

**8.3** **Protection for an 8S pack.** (a) Give the per-cell voltage window that corresponds to the 24.0–33.6 V pack range. (b) What is the average cell voltage at the 28.4 V load-shed level? (c) Sketch a protection architecture with per-cell monitoring, a charge FET, a discharge FET, a fuse and a thermistor, and say which failure mode of §8.1.2 each element controls.

**8.4** **Separation in eclipse.** EOSAT-1 separates at the instant it enters the longest eclipse (35.15 min). Starting from 90 %, compute the state of charge at first sunlight (a) for the simulator sequence and (b) for the manual sequence.

**8.5** **The cost of a contact.** During the first pass, the operators send 10 telecommands at 60 s intervals; each re-arms the 300 s transmitter hold, and the LOW-tier transmitter draws 5.0 W DC. (a) For how long is the transmitter on? (b) What energy and state of charge does the pass cost in transmitter power alone?

**8.6** **Wing deployment energy.** Each wing's burn wire draws 2 A for the configured 30 s deployment time at the 28.8 V nominal bus. Compute the energy per wing in joules and the state-of-charge cost of deploying both wings.

**8.7** **Flat spin.** In a flat spin about X with the Sun perpendicular to the spin axis, (a) compute the spin-averaged sunlit area and the sunlit generation; (b) compare it with the 9.3 W load; (c) explain why the result is independent of the spin rate.

**8.8** **Choosing a launch SoC.** Write the argument, with numbers from this chapter, for and against raising EOSAT-1's final charge from 92.8 % to 100 %. Include stored energy, ageing, the CV taper and the LEOP endurance gained.

---

### Answers

8.1 Loss 4.2 % (2.96 % self-discharge + 1.24 % quiescent); separation SoC 85.8 %; endurance from timer expiry 4.30 h against 4.75 h, a loss of 0.45 h.
8.2 (a) 3.47 Ah × 3.6 V = 12.5 Wh, below 20 Wh. (b) 200 Wh installed. Each pack remains a separate 100 Wh battery within the per-battery threshold, but the equipment now contains two batteries and the quantity conditions for equipment containing batteries must be checked; a single 200 Wh pack would exceed the threshold. (c) [CDS14] 2.1.5 (airline rule for passengers' batteries); Chapter 7 §7.2.1.
8.3 (a) 3.00–4.20 V. (b) 3.55 V. (c) Open answer.
8.4 (a) 89.2 % (only the 5.15 min of eclipse after the timer at 9.3 W). (b) 85.45 % (30 min at 7.5 W then 5.15 min at 9.3 W).
8.5 (a) 9 × 60 + 300 = 840 s. (b) 1.17 Wh, 1.17 % of state of charge.
8.6 1728 J per wing; 0.96 % of state of charge for both.
8.7 (a) (0.030 + 0.030 + 0.018)/π = 0.0248 m²; 7.23 W. (b) Below the load even in full sunlight; the battery discharges at 2.07 W in sunlight and 9.3 W in eclipse. (c) The spin-averaged area depends only on the geometry and the Sun angle, provided the spin is fast compared with the orbit.
8.8 Open answer with these numbers: stored energy at close-out rises from 92.8 Wh to 100 Wh; separation SoC rises from 90 % to 97.2 %; dark-case endurance rises from 4.75 h to 5.52 h, a gain of 0.77 h; ageing is faster at full charge, and the CV taper makes the last 10 % slow to charge.

---

## References

Keys refer to `SOURCES.md` and, for [CFR173185], to `analysis/SOURCES_ch08.md` (to be merged).

- [CDS14] Cal Poly CubeSat Program, *CubeSat Design Specification (1U–12U)*, Rev. 14.1, February 2022.
- [CDS6U] The CubeSat Program, Cal Poly SLO, *6U CubeSat Design Specification*, Rev. 1.0, CP-6UCDS-1.0, 7 June 2018, clause 3.1.5.
- [CFR173185] United States, *Code of Federal Regulations*, Title 49, §173.185 "Lithium cells and batteries" (PHMSA), eCFR current text.
- [SXRPUG] SpaceX, *Rideshare Payload User's Guide*, Version 11, August 2026.
- EOSAT-1 configuration: `sim/configs/eosat1/` (`eps.yaml`, `ttc.yaml`, `simulation.yaml`, `orbit.yaml`); O1 `NUMBER_LOG.md` (eclipse fraction).
