# Prose rewrite change log: 12_structures_propulsion_obdh.md

Agent P1b, 2026-11-29. 45 changes, in document order. Each BEFORE/AFTER gives the full sentence(s) affected.

### Learning objectives
- BEFORE: Vendor products named in this chapter are representative examples, not endorsements; prices are indicative (2026).
- AFTER: Vendor products named in this chapter are representative examples and are not endorsed; prices are indicative (2026).

### 12.1.2 Structural materials
- BEFORE: $\varepsilon \approx 0.85$ for black anodise — see Chapter 9 §9.4).
- AFTER: $\varepsilon \approx 0.85$ for black anodise; see Chapter 9 §9.4).

### 12.1.4 PC/104 stack architecture
- BEFORE: - AOCS board (if integrated — some vendors combine IMU + magnetorquer driver + reaction-wheel interface on one PCB)
- AFTER: - AOCS board (if integrated: some vendors combine IMU + magnetorquer driver + reaction-wheel interface on one PCB)

### 12.1.6 Structural margin of safety
- BEFORE: **Step 1 — Design load per rail:**
- AFTER: **Step 1: Design load per rail**

### 12.1.6 Structural margin of safety
- BEFORE: **Step 2 — Compressive stress:**
- AFTER: **Step 2: Compressive stress**

### 12.1.6 Structural margin of safety
- BEFORE: **Step 3 — Margin of safety (yield):**
- AFTER: **Step 3: Margin of safety (yield)**

### 12.1.6 Structural margin of safety
- BEFORE: = 262 \gg 0$ — **Pass** (by a very large margin)
- AFTER: = 262 \gg 0$: **Pass** (by a very large margin)

### 12.1.6 Structural margin of safety
- BEFORE: **Step 4 — Margin of safety (ultimate):**
- AFTER: **Step 4: Margin of safety (ultimate)**

### 12.1.6 Structural margin of safety
- BEFORE: = 248 \gg 0$ — **Pass**
- AFTER: = 248 \gg 0$: **Pass**

### 12.1.6 Structural margin of safety
- BEFORE: **Key insight:** For CubeSats, quasi-static axial stress on the rails is never the critical load case. The rails are massively over-designed for direct compression. The critical structural design drivers are usually:
- AFTER: For CubeSats, quasi-static axial stress on the rails is never the critical load case: the rails carry direct compression with margins of about 250. The structural design drivers are usually:

### 12.1.6 Structural margin of safety
- BEFORE: 1. **Stiffness** (fundamental frequency > 40 Hz) — driven by internal board and component mounting, not rail strength
- AFTER: 1. **Stiffness** (fundamental frequency > 40 Hz), set by internal board and component mounting rather than by rail strength

### 12.1.6 Structural margin of safety
- BEFORE: 2. **Random-vibration fatigue** on PCB solder joints — the real failure mode
- AFTER: 2. **Random-vibration fatigue** on PCB solder joints, the failure mode that occurs in practice

### 12.1.6 Structural margin of safety
- BEFORE: 3. **Deployment mechanism reliability** — spring force, latch engagement, alignment tolerances
- AFTER: 3. **Deployment mechanism reliability**: spring force, latch engagement, alignment tolerances

### 12.1.6 Structural margin of safety
- BEFORE: 4. **CG location** — difficult to achieve with asymmetric payloads or propulsion tanks
- AFTER: 4. **CG location**, difficult to achieve with asymmetric payloads or propulsion tanks

### 12.1.7 Fundamental frequency
- BEFORE: **These local modes, not the overall structural mode, are typically the design concern.**
- AFTER: **These local modes are typically the design concern.**

### 12.2.2 The Tsiolkovsky rocket equation — physics
- BEFORE: - $I_{sp}$ = specific impulse (s) — the "fuel efficiency" of the thruster.
- AFTER: - $I_{sp}$ = specific impulse (s), the "fuel efficiency" of the thruster.

### 12.2.2 The Tsiolkovsky rocket equation — physics
- BEFORE: - $g_0 = 9.80665$ m/s$^2$ — standard gravitational acceleration (conversion factor)
- AFTER: - $g_0 = 9.80665$ m/s$^2$, the standard gravitational acceleration (conversion factor)

### 12.2.2 The Tsiolkovsky rocket equation — physics
- BEFORE: This is why high-$I_{sp}$ systems are so valuable for large-$\Delta V$ missions — they increase the $v_e$ in the denominator, dramatically reducing the mass ratio.
- AFTER: High-$I_{sp}$ systems are therefore valuable for large-$\Delta V$ missions: they increase the $v_e$ in the denominator and so greatly reduce the mass ratio.

### Cold gas propulsion
- BEFORE: **Physics:** The propellant — nitrogen, xenon, or a refrigerant such as R-236fa that is stored as a self-pressurising liquid — is held in a tank at 1–30 MPa.
- AFTER: **Physics:** The propellant (nitrogen, xenon, or a refrigerant such as R-236fa that is stored as a self-pressurising liquid) is held in a tank at 1–30 MPa.

### Cold gas propulsion
- BEFORE: Nothing burns, nothing is heated and nothing reacts, which is why the system is so simple and safe.
- AFTER: No combustion, heating or chemical reaction is involved, so the system is simple and safe.

### Cold gas propulsion
- BEFORE: MarCO (6U, JPL — used R-236fa cold gas for trajectory correction and attitude control en route to Mars)
- AFTER: MarCO (6U, JPL; used R-236fa cold gas for trajectory correction and attitude control en route to Mars)

### Electric propulsion — electrospray (FEEP)
- BEFORE: Because the beam carries charge away, a neutraliser — a thermionic or carbon-nanotube electron emitter — adds electrons to it so that the spacecraft does not charge up.
- AFTER: Because the beam carries charge away, a neutraliser (a thermionic or carbon-nanotube electron emitter) adds electrons to it so that the spacecraft does not charge up.

### Electric propulsion — Hall-effect thruster
- BEFORE: The ions are far too heavy for the magnetic field to bend much, so the axial electric field — set by the 100–500 V between anode and cathode — accelerates them straight out of the channel.
- AFTER: The ions are far too heavy for the magnetic field to bend much, so the axial electric field, set by the 100–500 V between anode and cathode, accelerates them straight out of the channel.

### 12.2.5 Propulsion system comparison
- BEFORE: **Step 1 — what each family asks of the bus**
- AFTER: **Step 1: what each family asks of the bus**

### 12.2.5 Propulsion system comparison
- BEFORE: **Step 2 — one reference manoeuvre: 112 m/s deorbit of a 5.0 kg (dry) 3U**
- AFTER: **Step 2: one reference manoeuvre, a 112 m/s deorbit of a 5.0 kg (dry) 3U**

### 12.2.5 Propulsion system comparison
- BEFORE: The question this example answers is therefore hypothetical — *if* a propulsive deorbit were required for a 3U at 600 km, what would it cost in mass?
- AFTER: The question this example answers is therefore hypothetical: *if* a propulsive deorbit were required for a 3U at 600 km, what would it cost in mass?

### 12.3.1 OBC architecture — processor selection
- BEFORE: FDIR (fault detection, isolation and recovery — Chapter 18).
- AFTER: FDIR (fault detection, isolation and recovery; Chapter 18).

### 12.3.2 Operating system and radiation effects
- BEFORE: to flip a bit (SEU — single-event upset), latch a transistor (SEL — single-event latch-up, potentially destructive), or burn out a power device (SEB — single-event burnout).
- AFTER: to flip a bit (SEU, single-event upset), latch a transistor (SEL, single-event latch-up, potentially destructive), or burn out a power device (SEB, single-event burnout).

### 12.3.2 Operating system and radiation effects
- BEFORE: (Hamming codes, TMR — triple modular redundancy)
- AFTER: (Hamming codes; TMR, triple modular redundancy)

### 12.4 From sizing to equipment: selecting components
- BEFORE: The subsystem chapters (9–12) produce *sizes* — a solar-array area, a battery energy, a wheel momentum, a transmitter power, a storage capacity.
- AFTER: The subsystem chapters (9–12) produce *sizes*: a solar-array area, a battery energy, a wheel momentum, a transmitter power, a storage capacity.

### 12.4 From sizing to equipment: selecting components
- BEFORE: this section gives the checks that belong with the sizing itself, because the moment real components replace parametric estimates is the moment the budgets change.
- AFTER: this section gives the checks that belong with the sizing itself, because the budgets change as soon as real components replace parametric estimates.

### 12.4 From sizing to equipment: selecting components
- BEFORE: (PC/104, I²C, SPI, CAN, RS-422 — Chapter 8 §8.3)?
- AFTER: (PC/104, I²C, SPI, CAN, RS-422; Chapter 8 §8.3)?

### 12.4 From sizing to equipment: selecting components
- BEFORE: (transponder band = antenna band = ground-station band — Chapter 11)?
- AFTER: (transponder band = antenna band = ground-station band; Chapter 11)?

### 12.4 From sizing to equipment: selecting components
- BEFORE: (e.g. 4 reaction wheels, 3 magnetorquers — Chapter 10)?
- AFTER: (e.g. 4 reaction wheels, 3 magnetorquers; Chapter 10)?

### 12.4 From sizing to equipment: selecting components
- BEFORE: For contested selections — two or three credible candidates — run the formal tabular trade of Chapter 4 §4.5:
- AFTER: For contested selections, where two or three candidates are credible, run the formal tabular trade of Chapter 4 §4.5:

### 12.4 From sizing to equipment: selecting components
- BEFORE: **Illustrative example — a contested antenna selection.** The scores below are hypothetical, not taken from any real programme:
- AFTER: **Illustrative example: a contested antenna selection.** The scores below are hypothetical and come from no real programme:

### 12.4 From sizing to equipment: selecting components
- BEFORE: Suppose the programme nevertheless selects Candidate A for contractual reasons that lie outside the scored criteria: the near-tie illustrates that trade studies inform, but do not dictate, decisions.
- AFTER: Suppose the programme nevertheless selects Candidate A for contractual reasons that lie outside the scored criteria. With scores this close, the trade study informs the decision and leaves the choice to the programme.

### 12.5.2 Worked example — EOSat-3U equipment list
- BEFORE: the A3200 runs the magnetic-control loops — B-dot detumbling, magnetic Sun-pointing in Safe and wheel desaturation — from the MM200 readings, independently of the OBC,
- AFTER: the A3200 runs the magnetic-control loops (B-dot detumbling, magnetic Sun-pointing in Safe and wheel desaturation) from the MM200 readings, independently of the OBC,

### 12.5.2 Worked example — EOSat-3U equipment list
- BEFORE: - **Margin to limit: 1.16 kg (19.3 %)** — amber, just below the 20 % green threshold of Chapter 8.
- AFTER: - **Margin to limit: 1.16 kg (19.3 %)**: amber, just below the 20 % green threshold of Chapter 8.

### 12.5.2 Worked example — EOSat-3U equipment list
- BEFORE: A uniform 20 % equipment margin — the simpler screen used for the first selection — gives 4.50 kg,
- AFTER: A uniform 20 % equipment margin (the simpler screen used for the first selection) gives 4.50 kg,

### 12.5.3 Worked example — EOSat-3U closure table
- BEFORE: and the OBC runs at full load (2.3 W) whenever it moves payload data — compressing in Imaging, framing the stream in Downlink.
- AFTER: and the OBC runs at full load (2.3 W) whenever it moves payload data, compressing in Imaging and framing the stream in Downlink.

### 12.5.3 Worked example — EOSat-3U closure table
- BEFORE: Forcing these decisions is exactly what the closure check exists to do.
- AFTER: The closure check is there to force these decisions.

### 12.6 Returning to UniSat-1: structure, OBDH and equipment list
- BEFORE: (it stores about 3.5 days of data as a buffer — enough to ride out the single-station contact shortfall
- AFTER: (it stores about 3.5 days of data as a buffer, enough to ride out the single-station contact shortfall

### 12.6 Returning to UniSat-1: structure, OBDH and equipment list
- BEFORE: **Key insight:** The entire UniSat-1 equipment list is 5 COTS components plus 2 custom boards (OBC and magnetometer PCB). Total hardware cost is ≈ 69 kCAD — an order of magnitude less than a typical 3U mission.
- AFTER: The entire UniSat-1 equipment list is 5 COTS components plus 2 custom boards (OBC and magnetometer PCB). Total hardware cost is ≈ 69 kCAD, an order of magnitude less than a typical 3U mission.

### 12.6 Returning to UniSat-1: structure, OBDH and equipment list
- BEFORE: This demonstrates that a useful space mission can be built for less than the cost of a mid-range car.
- AFTER: A useful space mission can therefore be built for less than the cost of a mid-range car.
