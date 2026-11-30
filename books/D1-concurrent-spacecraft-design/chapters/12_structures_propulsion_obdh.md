# Chapter 12 — Structures, Propulsion and On-Board Data Handling

> **Recommended background.** Cal Poly, *CubeSat Design Specification* Rev 14.1; SMAD4 §22.1 (Structures and mechanisms), Ch. 18 (Propulsion) and Ch. 20 (On-board processing); ECSS-E-ST-32C (Structural general requirements) and ECSS-E-ST-35C (Propulsion general requirements); Sutton & Biblarz, *Rocket Propulsion Elements*, Ch. 2–4; Sarafin, *Spacecraft Structures and Mechanisms*, Ch. 1–3. This chapter closes the subsystem-design sequence: it uses the deorbit ΔV of Chapter 7 §7.5, the mass budget and margin schedule of Chapter 8 §8.4 (Table 8.4), the power budget of Chapter 9 and the data budget of Chapter 11 §11.9. The Tsiolkovsky equation and the structural margin of safety are derived in Part V §V.3 and V.13.

## Learning objectives

By the end of this chapter, you will be able to:

1. Verify CubeSat Design Specification (CDS) compliance for 1U–12U form factors
2. Explain the structural load environment (quasi-static, vibration, shock) and its physical origins
3. Compute the structural margin of safety for quasi-static launch loads
4. Estimate the fundamental-frequency requirement and verify it against deployer specifications
5. Apply the Tsiolkovsky rocket equation to compute propellant mass for a given $\Delta V$
6. Explain the physics of each propulsion technology and select one based on mission requirements
7. Select an on-board computer architecture based on processing, radiation and interface requirements
8. Size on-board data storage from the data budget
9. Assemble an equipment list from the subsystem designs and check that every engineering budget closes

Vendor products named in this chapter are representative examples and are not endorsed; prices are indicative (2026).

---

## 12.1 CubeSat structure and CDS compliance

*[Source: Cal Poly CDS Rev 14.1, February 2022; ECSS-E-ST-32C]*

### 12.1.1 CDS dimensional specifications

| Form factor | Dimensions (mm) | Max mass (kg) | Internal volume (cm$^3$) | Typical deployer |
|------------|-----------------|---------------|------------------------|-----------------|
| 1U | 100 × 100 × 113.5 | 2.0 | ~1000 | ISIPOD, P-POD |
| 1.5U | 100 × 100 × 170.2 | 3.0 | ~1500 | ISIPOD |
| 2U | 100 × 100 × 227.0 | 4.0 | ~2000 | ISIPOD, P-POD |
| 3U | 100 × 100 × 340.5 | 6.0 | ~3000 | P-POD, ISIPOD, NanoRacks NRCSD |
| 6U | 100 × 226.3 × 366.0 | 12.0 | ~6000 | 6U deployer (Exolaunch, D-Orbit) |
| 12U | 226.3 × 226.3 × 366.0 | 24.0 | ~12000 | 12U deployer (Exolaunch) |

Figure 12.1 draws the 3U envelope to scale with the features the deployer interface depends on: the rails, their contact pads, the deployment switches, the remove-before-flight pin access, the protrusion allowance between the rails and the centre-of-gravity limit.

![3U CubeSat envelope per CDS Rev 14 in side and end views, with rails, contact pads, deployment switches, RBF pin access, protrusion envelope and CG box.](../assets/figures/fig_cds_envelope.png)

**Figure 12.1** — The 3U CubeSat envelope of the CubeSat Design Specification Rev 14, drawn to scale (dimensions in mm). Left, side view: the 100 × 100 × 340.5 mm body with its four hard-anodised rails, the rail-end contact pads that bear on the deployer, the two deployment switches on the −Z rail ends, the remove-before-flight pin access and the centre-of-gravity box (CDS Table 2 for a 3U: within ±2 cm of the geometric centre in X and Y and ±7 cm in Z). Right, end view: the 8.5 × 8.5 mm rail cross-sections and the 6.5 mm protrusion envelope permitted on the ±X and ±Y faces between the rails in the stowed configuration.

### 12.1.2 Structural materials

**CubeSat rail material: aluminium 7075-T6**

This is the most commonly specified structural aluminium alloy for CubeSat rails. The CDS mandates hard-anodised aluminium for the rails (the four load-bearing edges that slide along the deployer guide channels).

| Property | Al 7075-T6 | Al 6061-T6 | Ti-6Al-4V | CFRP (quasi-isotropic) |
|----------|-----------|-----------|-----------|----------------------|
| Density (kg/m$^3$) | 2810 | 2700 | 4430 | 1600 |
| Yield strength $\sigma_y$ (MPa) | 503 | 276 | 880 | N/A (use ultimate) |
| Ultimate strength $\sigma_u$ (MPa) | 572 | 310 | 950 | 500–800 |
| Young's modulus $E$ (GPa) | 71.7 | 68.9 | 114 | 70–150 (direction-dependent) |
| CTE (ppm/°C) | 23.6 | 23.1 | 8.6 | 0–2 (tuneable) |
| Thermal conductivity (W/m/K) | 130 | 167 | 6.7 | 3–10 |

*[Source: typical room-temperature values from the ASM Handbook and manufacturers' data (Hexcel HexPly datasheets for CFRP). A stress analysis must use design allowables (MMPDS), which are somewhat lower.]*

**Why Al 7075-T6 for rails:**
- High strength-to-weight ratio (superior to 6061-T6)
- Hard anodisation provides a durable, low-friction surface finish for deployer guide-channel contact (reduces galling, provides electrical insulation)
- Good machinability
- Extensive flight heritage (virtually every CubeSat ever launched)
- CTE-matched to the Al deployer structure (prevents differential thermal expansion binding)

**Why not other materials for rails:**
- **Titanium:** excellent strength but poor thermal conductivity (thermal hot spots), difficult to machine, risk of galling against the aluminium deployer
- **CFRP:** cannot be anodised; CTE mismatch with the Al deployer causes binding at temperature extremes; poor electrical conductivity (grounding/bonding issues)
- **Stainless steel:** too heavy; poor CTE match

**Anodisation physics:** Anodisation is an electrochemical process that grows a hard aluminium oxide ($\text{Al}_2\text{O}_3$) layer on the surface. Hard anodisation (Type III) produces a 25–75 µm thick oxide layer with hardness of 60–70 HRC (harder than most steel). This layer provides wear resistance against deployer contact, electrical insulation (prevents arcing between satellite and deployer), corrosion resistance, and controlled surface optical properties ($\alpha_s \approx 0.3$–$0.5$, $\varepsilon \approx 0.8$–$0.85$ for clear anodise; $\alpha_s \approx 0.9$, $\varepsilon \approx 0.85$ for black anodise; see Chapter 9 §9.4).

### 12.1.3 Key CDS requirements

| Requirement | Specification | Physical rationale |
|------------|---------------|-------------------|
| Rail material | Hard-anodised aluminium (7075-T6 or 6061-T6) | Wear resistance, CTE match to deployer, electrical isolation |
| Rail width and end contact | Rails ≥ 8.5 mm wide; rail ends ≥ 6.5 × 6.5 mm contact area (CDS 2.2.5, 2.2.8) | Adequate bearing area for launch loads; prevents rail yielding under quasi-static acceleration |
| Surface finish and materials | Aluminium surfaces in contact with the dispenser rails hard-anodised (CDS 2.2.13); materials with TML ≤ 1.0 % and CVCM ≤ 0.1 % (CDS 2.1.7) | Prevent cold welding in the dispenser and contamination of other payloads on the launch vehicle (molecular outgassing deposits on optics) |
| Deployment switches | At least one, actuated while in the dispenser; disconnects the power system from all powered functions (CDS 2.3.2) | Inhibit all spacecraft activity until fully deployed from the deployer (prevents inadvertent deployment, RF emissions in the fairing) |
| Remove-before-flight (RBF) pin | Required; cuts all power to the satellite when inserted (CDS 2.3.5) | Final safety inhibit; removed before dispenser integration, or through an access port if the dispenser has one; ensures zero RF emissions and zero deployment-actuator current until intentional removal |
| Protrusions | ≤ 6.5 mm normal to the face from the plane of the rails in the stowed configuration; deployables constrained by the CubeSat, not the dispenser (CDS 2.2.3–2.2.4) | Ensures clean ejection from the deployer; prevents snagging on guide rails or an adjacent CubeSat |
| Centre of gravity | Within ±2 cm of the geometric centre in X and Y, and from ±2 cm (1U) to ±7 cm (3U) in Z (CDS Table 2) | Prevents wobble during deployment ejection; ensures all CubeSats eject with similar tip-off rates |
| Fundamental frequency | > 40 Hz first mode (typical deployer requirement) | Prevents dynamic coupling between satellite and launch-vehicle structural modes (which cluster at 10–30 Hz) |

### 12.1.4 PC/104 stack architecture

Most CubeSat avionics use the PC/104-compatible stack architecture, a heritage from the industrial embedded-computing standard adapted for space:

**Physical specifications:**
- **Board size:** 96 × 90 mm (standard) or 90 × 96 mm
- **Connector:** 104-pin stack-through header, usually the CubeSat Kit bus (two 52-pin headers, H1 and H2, 2.54 mm pitch); unlike the ISA-bus pinout of the original PC/104, it carries power + I²C + SPI + UART + GPIO
- **Stack spacing:** typically 10–15 mm between boards (constrained by component height and connector mating height)
- **Stack capacity:** 1U accommodates ~4 boards; 3U accommodates ~12 boards (340 mm / ~28 mm per board slot)

**What rides on the stack:**
- EPS board (battery management, MPPT, power distribution)
- OBC board (processor, memory, interfaces)
- Communications board (UHF radio, or S-band transponder)
- AOCS board (if integrated: some vendors combine IMU + magnetorquer driver + reaction-wheel interface on one PCB)
- Payload interface board (ADC, sensor interfaces)

**Mechanical concerns:**
- Solder joints are the weakest point; random vibration causes fatigue cracking at heavy component leads (especially tall electrolytic capacitors, large connectors and crystal oscillators)
- Board-to-board connectors must be properly preloaded (too loose = intermittent contact; too tight = difficult assembly/disassembly during integration and test)
- Standoffs and spacers must be correctly torqued; a low-strength threadlocker (e.g. Loctite 222) is standard

### 12.1.5 Launch load environment

The launch environment subjects the satellite to loads from engine thrust, aerodynamic buffeting, stage separation and pyrotechnic events. The satellite must survive all of these without structural failure or functional degradation. The test programme that demonstrates this is described in Chapter 14 §14.3.

| Load type | Physical source | Typical level | Duration | Frequency range | Verification method |
|-----------|----------------|--------------|----------|----------------|---------------------|
| **Quasi-static acceleration** | Engine thrust + aero-loading | 6–12 g axial, 2–4 g lateral | Seconds to minutes | 0 (static equivalent) | Analysis + sine vibration test |
| **Sine vibration** | Low-frequency vehicle dynamics | 0.5–3 g (5–100 Hz) | Minutes | 5–100 Hz | Sine sweep test (3 axes) |
| **Random vibration** | Acoustic noise + turbulent boundary layer | 5–15 g$_{\text{rms}}$ (20–2000 Hz) | 60–120 s per axis | 20–2000 Hz | Random vibration test (3 axes) |
| **Shock** | Pyrotechnic separation events (stage separation, fairing separation, deployer spring release) | 500–2000 g at separation (high frequency) | < 10 ms | 100–10 000 Hz | Shock response spectrum (SRS) test |
| **Acoustic** | Sound pressure from engine exhaust, aerodynamic noise | 120–140 dB (20–10 000 Hz) | Minutes | 20–10 000 Hz | Usually covered by random vibration for CubeSats |

*[Source: ECSS-E-ST-10-03C; NASA GEVS (GSFC-STD-7000B); SpaceX Falcon User's Guide; ISRO PSLV User's Manual]*

**Random vibration PSD profile (GSFC-STD-7000B minimum workmanship level, Table 2.4-4; a NASA work, public domain):**

| Frequency (Hz) | ASD level (g$^2$/Hz) | Notes |
|----------------|---------------------|-------|
| 20 | 0.01 | Low-frequency start |
| 20–80 | +3 dB/octave | Ramp up |
| 80–500 | 0.04 | Flat plateau |
| 500–2000 | −3 dB/octave | Roll-off |
| 2000 | 0.01 | End of profile |
| **Overall** | **6.8 g$_{\text{rms}}$** | Workmanship (acceptance) level; proto-flight is +3 dB, about 9.6 g$_{\text{rms}}$, for 1 min per axis (Chapter 14 §14.3.3) |

The flat region at 0.04 g$^2$/Hz from 80–500 Hz is where most structural damage occurs, because this is where PCB resonances and solder-joint fatigue are excited. The binding levels for a given flight are set by the deployer or launch-vehicle user's guide; use this profile only where it envelops them.

**What fails during vibration testing:**
1. **Solder joints:** heavy components (connectors, tall capacitors, transformers) with long lever arms crack at their solder joints. Mitigation: use surface-mount components, stake tall components with adhesive, use conformal coating.
2. **Deployable mechanisms:** antenna hinges, solar-panel hold-down mechanisms and deployment springs can fail if not properly constrained. Mitigation: adequate preload on hold-down mechanisms, shock testing of release devices.
3. **Optical components:** lenses and mirrors can shift or crack if not properly mounted with strain relief. Mitigation: RTV potting, flexure mounts.
4. **Wire harness:** chafing against structure edges. Mitigation: edge radii > 1 mm, harness tie-downs every 50 mm, protective sleeving.

### 12.1.6 Structural margin of safety

This is the book's canonical statement of the margin of safety; Chapter 3 §3.3.3 introduced it as an example of ECSS depth, and Part V §V.13 derives the factor-of-safety logic.

> **Key equations — structural margin of safety**
>
> $$\text{MoS} = \frac{\sigma_{\text{allowable}}}{\sigma_{\text{design}} \times \text{FoS}} - 1$$
>
> where:
> - $\sigma_{\text{allowable}}$ = material yield or ultimate strength (MPa)
> - $\sigma_{\text{design}}$ = computed stress under design loads (MPa)
> - FoS = factor of safety
>
> **Requirement:** MoS ≥ 0 for all load cases.
>
> **Factors of safety used in this book** (conservative teaching values; ECSS-E-ST-32-10C Rev. 2 Table 4-3 specifies, for satellite metallic structure, FOSY = 1.1 and FOSU = 1.25 applied together with a qualification test factor $K_Q = 1.25$, or FOSY = 1.25 and FOSU = 2.0 for structure verified by analysis alone; the launcher or deployer ICD sets the binding values):
>
> | Material / joint | Yield FoS | Ultimate FoS | Rationale |
> |-----------------|----------|-------------|-----------|
> | Metallic (Al 7075-T6) | 1.25 | 1.5 | Standard structural metals |
> | Composite (CFRP) | 1.5 | 2.0 | Higher variability in laminate properties |
> | Bonded joints | 1.5 | 2.0 | Bond strength is highly process-dependent |
> | Pressurised systems | 1.5 | 2.0 | Burst hazard to other payloads |
> | Mechanisms (single-use) | — | 2.0 | Must work first time; no test opportunity |
>
> **Design loads:** The design load includes the quasi-static acceleration (from the launch-vehicle user guide), multiplied by a dynamic amplification factor ($DAF \approx 1.25$–$1.5$) if the satellite's natural frequency is near any launch-vehicle forcing frequency.

> **Worked example — axial load on a 3U CubeSat rail (SuperDove-class)**
>
> **Given:** 3U CubeSat, mass = 5 kg, axial launch load = 9 g (Falcon 9 typical), 4 rails (load shared equally), rail cross-section = 8.5 × 8.5 mm, material = Al 7075-T6 ($\sigma_y = 503$ MPa, $\sigma_u = 572$ MPa).
>
> **Step 1: Design load per rail**
> $F = \dfrac{m \times n \times g_0}{4} = \dfrac{5 \times 9 \times 9.80665}{4} = \dfrac{441.3}{4} = 110.3$ N
>
> **Step 2: Compressive stress**
> $\sigma = \dfrac{F}{A_{\text{rail}}} = \dfrac{110.3}{8.5 \times 10^{-3} \times 8.5 \times 10^{-3}} = \dfrac{110.3}{7.225 \times 10^{-5}} = 1.53$ MPa
>
> **Step 3: Margin of safety (yield)**
> $\text{MoS}_y = \dfrac{503}{1.53 \times 1.25} - 1 = \dfrac{503}{1.91} - 1 = 262 \gg 0$: **Pass** (by a very large margin)
>
> **Step 4: Margin of safety (ultimate)**
> $\text{MoS}_u = \dfrac{572}{1.53 \times 1.5} - 1 = \dfrac{572}{2.30} - 1 = 248 \gg 0$: **Pass**
>
> For CubeSats, quasi-static axial stress on the rails is never the critical load case: the rails carry direct compression with margins of about 250. The structural design drivers are usually:
> 1. **Stiffness** (fundamental frequency > 40 Hz), set by internal board and component mounting rather than by rail strength
> 2. **Random-vibration fatigue** on PCB solder joints, the failure mode that occurs in practice
> 3. **Deployment mechanism reliability**: spring force, latch engagement, alignment tolerances
> 4. **CG location**, difficult to achieve with asymmetric payloads or propulsion tanks

### 12.1.7 Fundamental frequency

> **Key equations — fundamental frequency (simplified beam model)**
>
> For a cantilevered beam (simplified CubeSat model, clamped at the deployer interface):
> $$f_1 = \frac{1.875^2}{2\pi L^2} \sqrt{\frac{EI}{\rho_L}}$$
>
> where $E$ = Young's modulus (Pa), $I$ = second moment of area (m$^4$), $\rho_L = \rho A_{\text{cross}}$ = mass per unit length (kg/m) and $L$ = length (m).
>
> **Requirement:** $f_1 > 40$ Hz (from the deployer ICD). Some deployers require $> 90$ Hz (e.g. NanoRacks NRCSD).
>
> **For a 3U CubeSat modelled as a cantilevered Al box beam:**
> - $L = 0.34$ m, $E = 72$ GPa, box wall thickness $t = 1.5$ mm
> - $I \approx \dfrac{b^4 - (b-2t)^4}{12} = \dfrac{0.10^4 - 0.097^4}{12} = \dfrac{1.000 \times 10^{-4} - 0.885 \times 10^{-4}}{12} \approx 9.6 \times 10^{-7}$ m$^4$
> - Linear mass: $\rho_L = m/L = 5/0.34 = 14.7$ kg/m
>
> $f_1 = \dfrac{3.516}{2\pi \times 0.34^2} \sqrt{\dfrac{72 \times 10^9 \times 9.6 \times 10^{-7}}{14.7}} = \dfrac{3.516}{0.726} \sqrt{4700} = 4.84 \times 68.6 \approx 330$ Hz
>
> **This easily exceeds 40 Hz.** The structure itself is very stiff. However, the actual first mode is usually determined by (a) the heaviest internal component on its mounting bracket (e.g. a 350 g star tracker cantilevered on a bracket), or (b) a deployable mechanism in its stowed configuration (e.g. a folded solar panel constrained only by a hold-down pin). **These local modes are typically the design concern.**

---

## 12.2 Propulsion system design

*[Source: NASA, *State-of-the-Art Small Spacecraft Technology* (2026), §4.5–§4.6 (pp. 65–101: chemical, electric and propellant-less technologies, including cold gas p. 76, electrothermal p. 80, electrospray and FEEP p. 83, Hall-effect p. 90); Goebel & Katz, *Fundamentals of Electric Propulsion* (JPL Space Science and Technology Series, free from JPL), Ch. 2 (rocket equation, p. 15) and Ch. 7 (Hall thrusters, §7.2, p. 329). Further reading: SMAD4, Ch. 18; Sutton & Biblarz, Ch. 2–4.]*

### 12.2.1 When propulsion is required

| Need | Typical $\Delta V$ | Example scenario | Timeline |
|------|-------------------|------------------|----------|
| **Orbit maintenance** (drag compensation) | 5–15 m/s per year | LEO below 400 km in solar maximum | Continuous low thrust |
| **Deorbit** (active disposal) | 50–150 m/s | Active disposal from > 600 km (FCC 5-year rule, Chapter 7 §7.3.2) | End of mission |
| **Collision avoidance** | 1–5 m/s per event | Conjunction avoidance, 2–5 events per year for LEO | On demand, within hours |
| **Constellation phasing** | 10–50 m/s | Spreading satellites into operational orbit slots | Weeks to months |
| **Orbit raising** | 50–200 m/s | Transfer from deployment orbit to operational orbit | Weeks to months |
| **Station-keeping** | 1–10 m/s per year | Maintain orbit altitude and phase | Periodic |

**When no propulsion is needed:**

- **Orbit < 500 km:** natural atmospheric decay provides FCC 5-year deorbit compliance (depends on ballistic coefficient and solar activity; see Chapter 7 §7.3.3)
- **Low-cost technology demonstration:** limited lifetime acceptable, no orbit maintenance needed
- **Constellation using differential drag for phasing** (e.g. Planet SuperDove adjusts its cross-section area to create differential drag, enabling free phasing manoeuvres)
- **Budget-constrained missions** where propulsion cost, risk and mass exceed the benefit

### 12.2.2 The Tsiolkovsky rocket equation — physics

The rocket equation is the fundamental relationship governing all propulsive manoeuvres. It derives from conservation of momentum: the momentum of the exhaust equals the momentum change of the spacecraft. Part V §V.3 gives the derivation; Figure 12.2 plots the result.

> **Key equations — Tsiolkovsky rocket equation**
>
> Starting from $F = \dot{m} v_e$ (thrust = mass flow rate × exhaust velocity) and integrating:
>
> $$\Delta V = v_e \ln\left(\frac{m_0}{m_f}\right) = I_{sp} \cdot g_0 \cdot \ln\left(\frac{m_0}{m_f}\right)$$
>
> Rearranged for propellant mass:
> $$m_{\text{propellant}} = m_{\text{dry}} \times \left(e^{\Delta V / (I_{sp} \cdot g_0)} - 1\right)$$
>
> where:
> - $v_e = I_{sp} \times g_0$ = effective exhaust velocity (m/s)
> - $I_{sp}$ = specific impulse (s), the "fuel efficiency" of the thruster. Physically: how many seconds a thruster can produce 1 N of thrust from 1 kg of propellant under standard gravity. Higher $I_{sp}$ = less propellant needed.
> - $g_0 = 9.80665$ m/s$^2$, the standard gravitational acceleration (conversion factor)
> - $m_0$ = initial (wet) mass (kg) = $m_f + m_{\text{propellant}}$
> - $m_f$ = final (dry) mass (kg) = spacecraft mass after all propellant is consumed
>
> **The tyranny of the rocket equation:** The propellant mass grows exponentially with $\Delta V / v_e$. For $\Delta V = v_e$ (one exhaust velocity's worth of $\Delta V$), 63 % of the initial mass must be propellant. For $\Delta V = 2 v_e$, 86 % must be propellant. High-$I_{sp}$ systems are therefore valuable for large-$\Delta V$ missions: they increase the $v_e$ in the denominator and so greatly reduce the mass ratio.

![Tsiolkovsky — Δv vs mass ratio for selected Isp.](../assets/figures/fig_tsiolkovsky.png)

**Figure 12.2** — The Tsiolkovsky relation: achievable $\Delta V$ against mass ratio $m_0/m_f$ for representative specific impulses from cold gas to electric propulsion. For the ~100 m/s of a CubeSat deorbit burn the curves are nearly linear and the mass ratio is close to 1; for the kilometres per second of an orbit transfer the exponential takes over.

### 12.2.3 CubeSat propulsion technologies — physics and comparison

Figure 12.3 places the five technology families compared in this section on a map of specific impulse against thrust: chemical systems sit at the bottom right (high thrust, low $I_{sp}$), electric systems at the top left (high $I_{sp}$, very low thrust), and the power each needs while firing decides which of them a CubeSat bus can actually feed.

![Log–log map of specific impulse versus thrust with labelled regions for cold gas, warm gas, green monopropellant, electrospray and Hall-effect thrusters and the three worked-example design points.](../assets/figures/fig_propulsion_map.png)

**Figure 12.3** — Specific impulse versus thrust for CubeSat propulsion options. Each shaded region spans an indicative $I_{sp}$ and thrust range for CubeSat-scale units of that family (the surveyed ranges are in the first table of §12.2.5) and is labelled with its power during firing; electrospray thrusters fit the 20–60 W a CubeSat can supply, whereas Hall-effect thrusters generally need more. The stars are the three §12.2.5 worked-example design points for a 112 m/s deorbit of a 5 kg spacecraft, at the $I_{sp}$ used in the example and a thrust representative of the products named in this section, annotated with the propellant mass each requires.

#### Cold gas propulsion

**Physics:** The propellant (nitrogen, xenon, or a refrigerant such as R-236fa that is stored as a self-pressurising liquid) is held in a tank at 1–30 MPa. Opening a valve lets the gas expand through a nozzle, and the expansion turns the stored pressure and heat into a directed exhaust. No combustion, heating or chemical reaction is involved, so the system is simple and safe.

**Thrust:** $F = \dot{m} v_e + (p_e - p_a) A_e$. For a small converging nozzle, $v_e \approx \sqrt{2 c_p T_0}$ where $T_0$ is the tank temperature. For N$_2$ at 300 K: $v_e \approx 500$–$750$ m/s, giving $I_{sp} \approx 50$–$75$ s.

**Advantages:** simplest system (no ignition, no power except the valve solenoid), fast response (millisecond valve opening), high reliability, no plume-contamination concerns.

**Disadvantages:** low $I_{sp}$ (large propellant mass for a given $\Delta V$), bulky high-pressure tank, limited total impulse.

**Products (representative):** VACCO standard MiPS (R-236fa or R134a, $I_{sp} \approx 40$ s, 0.4–1.5U), GomSpace/NanoSpace NanoProp (butane cold gas, flown on GOMX-4), and the cold-gas stage (R134a) of VACCO's hybrid ArgoMoon system.

**Missions using cold gas:** MarCO (6U, JPL; used R-236fa cold gas for trajectory correction and attitude control en route to Mars), many ISS-deployed CubeSats for collision avoidance.

#### Resistojet / warm gas

**Physics:** Similar to cold gas, but the propellant is electrically heated before expansion through the nozzle. Heating increases the gas temperature $T_0$, which increases the exhaust velocity ($v_e \propto \sqrt{T_0}$). Common propellants: butane (C$_4$H$_{10}$), water (H$_2$O), ammonia (NH$_3$).

**Butane propulsion:** Butane is stored as a liquid at its saturation pressure (~2 atm at 20 °C). When heated to 200–400 °C and expanded through a nozzle, it achieves $I_{sp} \approx 80$–$100$ s. The liquid storage is much denser than compressed gas, allowing more propellant in a smaller tank.

**Advantages:** higher $I_{sp}$ than cold gas (~2×), dense liquid storage, moderate complexity.

**Disadvantages:** requires electrical power for heating (5–15 W during firing), lower thrust than cold gas, potential for nozzle clogging if the propellant decomposes.

**Products (representative):** SSTL butane resistojet system (flown on several SSTL small satellites), Aurora Propulsion ARM-A (water resistojet, flown on AuroraSat-1 in 2022), Pale Blue water resistojets.

#### Green monopropellant

**Physics:** A liquid propellant is injected into a catalyst bed where it decomposes exothermically, producing hot gases that expand through a nozzle. "Green" propellants are alternatives to hydrazine (N$_2$H$_4$) that are less toxic and easier to handle.

| Propellant | Chemical | $I_{sp}$ (s) | Density (kg/m$^3$) | Toxicity | TRL | Heritage |
|-----------|----------|-------------|-------------------|---------|-----|---------|
| **Hydrazine** (N$_2$H$_4$) | Monopropellant, Shell 405 catalyst | 220–230 | 1010 | **Extremely toxic** (carcinogen) | 9 | 50+ years, thousands of missions |
| **AF-M315E (ASCENT)** | HAN-based ionic liquid | 235–250 | 1460 | Low toxicity | 8 | GPIM demonstration (2019, NASA) |
| **LMP-103S** | ADN-based ionic liquid | 225–235 | 1240 | Low toxicity | 8 | PRISMA demonstration (2010, SSC), SkySat |
| **HTP (H$_2$O$_2$ 90 %)** | Hydrogen peroxide + silver catalyst | 150–165 | 1400 | Moderate (oxidiser) | 7 | Various small satellites |

*[Source: Spores et al., "GPIM AF-M315E Propulsion System", AIAA Joint Propulsion Conference, 2014; Anflo & Crowe, AIAA 2011-5832; NASA, *State-of-the-Art Small Spacecraft Technology*, 2026, Ch. 4]*

**Advantages:** high thrust (0.1–1 N for CubeSat systems), good $I_{sp}$ (220+ s), proven technology (heritage from hydrazine systems).

**Disadvantages:** requires catalyst preheating (2–10 W, 10–30 min warm-up), higher system mass (tank + catalyst bed + valves + feed system), propellant-handling safety requirements (even "green" propellants require protective equipment), higher cost ($100K+ for flight units, indicative).

**Products (representative):** Aerojet Rocketdyne (now L3Harris) MPS-130 (AF-M315E/ASCENT, four 0.25–1 N thrusters, 1.7–2.8 kg wet in the 1U–2U versions), Busek BGT-X5 (ASCENT, 0.5 N, $I_{sp} = 220$–$225$ s), NanoAvionics EPSS (ADN blend, $I_{sp} \approx 213$ s), ECAPS 1 N HPGP (LMP-103S, 0.25–1 N, $I_{sp} = 204$–$235$ s).

#### Electric propulsion — electrospray (FEEP)

**Physics:** Field-emission electric propulsion (FEEP) uses a strong electric field (~$10^9$ V/m) at the tip of a needle or along the edge of a slit to ionise and extract metal atoms (typically indium or gallium) or ionic-liquid droplets. The ions are accelerated by an electric field to high velocities (10–50 km/s), producing very high $I_{sp}$.

**An indium FEEP thruster in operation.** The indium is launched as a solid and is melted on orbit by heating it just past 157 °C. Capillary forces then wick the liquid metal out to an array of sharp emitter tips. Between the tips and an extractor electrode sits a voltage of 1–10 kV, which concentrates the field at each tip until individual indium atoms are pulled off as ions (field evaporation). The same field accelerates them through the extractor into a beam of In$^+$ ions travelling at 20–40 km/s. Because the beam carries charge away, a neutraliser (a thermionic or carbon-nanotube electron emitter) adds electrons to it so that the spacecraft does not charge up.

**Performance:** $I_{sp} = 500$–$5000$ s (adjustable by varying the acceleration voltage), thrust = 0.01–1 mN, power = 20–60 W.

**Advantages:** extremely high $I_{sp}$ (minimal propellant consumption), no pressurised tanks, compact solid-propellant storage, precise thrust control (useful for formation flying).

**Disadvantages:** very low thrust (months-long burn times for significant $\Delta V$), requires significant power (20–60 W for ~0.5 mN thrust), plume contamination from metal ions (indium deposition on surfaces), limited heritage.

**Products (representative):** Enpulsion NANO R3 (indium FEEP, 0.35 mN nominal, $I_{sp} \approx 2500$ s at nominal thrust, < 1.3 kg dry, 30–50 W), Accion TILE 3 (ionic-liquid electrospray, 0.45 mN, $I_{sp} \approx 1650$ s).

**Missions using FEEP/electrospray:** LISA Pathfinder (ESA; NASA's colloid electrospray thrusters provided drag-free control), Enpulsion IFM Nano (first fired in orbit on a Planet Flock 3P CubeSat in 2018, later flown on ICEYE-X2).

#### Electric propulsion — Hall-effect thruster

**Physics:** A Hall-effect thruster uses crossed electric and magnetic fields to ionise a neutral propellant gas (xenon, krypton or iodine) and accelerate the resulting ions to high velocity.

**Inside the discharge channel.** Neutral gas (Xe or I$_2$) enters an annular channel at the anode end. Permanent magnets or coils set up a radial magnetic field across the channel exit, and electrons coming from an external cathode (a hollow or RF cathode) are caught in it: instead of reaching the anode they circle the annulus as a Hall current. This dense ring of electrons ionises the incoming neutral atoms by collision. The ions are far too heavy for the magnetic field to bend much, so the axial electric field, set by the 100–500 V between anode and cathode, accelerates them straight out of the channel. The same cathode supplies the electrons that neutralise the departing beam and keep the discharge going.

**Performance:** $I_{sp} = 800$–$3000$ s, thrust = 1–50 mN for CubeSat-scale systems, power = 50–300 W.

**Advantages:** higher thrust than FEEP (newton range for larger systems), excellent $I_{sp}$, well-proven technology (flight heritage: Safran PPS-1350 on ESA's SMART-1 in 2003; Busek BHT-200 on TacSat-2 in 2006 and FalconSat-5 and -6).

**Disadvantages:** requires significant power (> 50 W for CubeSat scale), heavy cathode assembly, xenon storage requires high-pressure tanks (100–300 bar), channel erosion limits lifetime.

**Products (representative):** Exotrail ExoMG-nano (about 2 mN, $I_{sp} \approx 800$ s, 50 W class), Busek BHT-200 (13 mN, $I_{sp} = 1370$ s, 1.0 kg, 200 W).

**Iodine propulsion:** Iodine (I$_2$) is emerging as an alternative to xenon for Hall thrusters and gridded ion engines. Iodine is solid at room temperature (stored without a pressure vessel), has a density of 4940 kg/m$^3$ (vs xenon at ~1600 kg/m$^3$ at 100 bar), and has a similar atomic mass (127 vs 131). ThrustMe's NPT30-I2 gridded ion thruster made the first in-orbit firing of an iodine electric thruster in November 2020 (Rafalskyi et al., 2021); Busek's BIT-3 iodine RF ion thruster flew on the Artemis I CubeSats Lunar IceCube and LunaH-Map in 2022, although neither mission was able to use it as planned.

### 12.2.4 No propulsion — passive deorbit strategies

For missions below ~500 km where propulsion is not needed for operations, passive deorbit can satisfy the FCC 5-year or IADC 25-year guidelines:

| Method | Mechanism | Mass | Volume | Effectiveness | TRL |
|--------|-----------|------|--------|--------------|-----|
| **Atmospheric drag (natural)** | Below 500 km, atmospheric drag naturally decays the orbit | 0 | 0 | Depends on ballistic coefficient and solar cycle | 9 |
| **Drag sail** | Deployable membrane increases cross-section area by 10–100× | 0.1–0.5 kg | 0.25–1U | Very effective above 600 km | 7–8 |
| **Electrodynamic tether** | Conducting tether interacts with the geomagnetic field to decelerate | 0.2–0.5 kg | 0.5U | Moderate effectiveness; depends on orbital inclination | 6–7 |

*[Source: examples — Cranfield University Icarus drag sails; NASA NanoSail-D2; Surrey Space Centre InflateSail]*

### 12.2.5 Propulsion system comparison

The comparison is made in two steps. The first table says what each family asks of a CubeSat bus; the second takes one flight-class unit from each family and tests it against a single reference manoeuvre, the 112 m/s deorbit of a 5.0 kg (dry) 3U used in the worked example below.

**Step 1: what each family asks of the bus**

| Family (propellants in CubeSat units) | Thrust, surveyed range | $I_{sp}$, surveyed range (s) | Power while firing, CubeSat-scale units (W) | Propellant storage |
|---|---|---|---|---|
| *Impulsive (chemical)* | | | | |
| Cold gas (N$_2$, butane, R-236fa, R134a) | 10 µN – 3.6 N | 40–110 | < 2 to < 12 in operation | Pressurised gas or self-pressurising liquid |
| Warm gas / resistojet (water, R134a, ammonia) | 0.1 mN – 1 N | 20–350 | 5–100 | Liquid at low pressure |
| Green monopropellant (ASCENT/AF-M315E, LMP-103S, ADN blends) | 0.05–1 N per thruster in CubeSat units | 190–225 in CubeSat units | 1.7–47 firing (≤ 20 in most 1U–2U units); ≈ 10 catalyst preheat | Liquid in a pressurised tank |
| *Low thrust (electric)* | | | | |
| Electrospray / FEEP (indium, gallium, ionic liquid) | 20 µN – 20 mN | 225–3000 | < 3 to 45 | Solid metal or liquid, unpressurised |
| Hall effect (xenon, krypton, iodine) | 0.25–55 mN | 200–1920 | 20–150 for units up to 4U | High-pressure gas (Xe, Kr) or solid (I$_2$) |

Electric propulsion rarely delivers more than about 75 mN of thrust per kilowatt, so a CubeSat that can spare 40 W for its thruster should expect about 3 mN at most, which is why every electric option in the second table takes days to weeks.

**Step 2: one reference manoeuvre, a 112 m/s deorbit of a 5.0 kg (dry) 3U**

| Family — representative unit | Unit thrust | Unit $I_{sp}$ (s) | Unit total impulse (N s) | Unit wet mass and size | Power (W) | Propellant needed (kg) | Impulse needed (N s) | Firing time | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| Cold gas — GomSpace NanoProp 6U (butane) | 0.1–10 mN per thruster (4) | 60–110 | 80 | 0.90 kg; 2 × 10 × 20 cm | < 2 | 1.05–0.55 | 620–590 | — | **Fails:** the unit holds about 13 % of the impulse |
| Warm gas — Bradford Comet-1000 (water) | 17 mN | 175 | 1150 | 1.55 kg; 2.3 L | ≤ 50 | 0.34 | 580 | 9.5 h | **Meets** on impulse, but 2.3 L and 50 W are a large share of a 3U |
| Green monopropellant — Busek BGT-X5 (ASCENT) | 0.5 N | 220–225 | 570 | 1.5 kg; 1U | 20 | 0.27–0.26 | 575 | ≈ 19 min | **Marginal:** about 1 % short |
| Electrospray / FEEP — Enpulsion NANO (indium) | 0.33 mN | 1500–3000 | > 3000 to > 5000 | 0.90 kg; 10 × 10 × 8.3 cm | 40 | 0.04–0.02 | 560 | ≈ 20 days continuous (≈ 19 kWh) | **Meets**; time and energy dominate |
| Hall effect — Exotrail spaceware nano (xenon) | 2.5 mN | 800 | 6000 | not published; 2.5U | 60 | 0.07 | 560 | ≈ 2.6 days continuous | **Meets** on impulse, but 2.5U and 60 W do not fit a 3U |

*[Source: unit data from NASA, *State-of-the-Art Small Spacecraft Technology* (2026), §4.6: Table 4-1 (surveyed thrust and $I_{sp}$ ranges, p. 66), Table 4-3 (green monopropellant units, pp. 106–107), Table 4-5 (cold gas, p. 109), Table 4-7 (electrothermal, p. 111), Table 4-8 (electrospray, p. 112), Table 4-10 (Hall effect, pp. 114–115); thrust-to-power limit, §4.5 p. 65. Wet masses are as listed there. Propellant mass, impulse needed and firing time are computed for this book with the rocket equation, $m_p = m_{\text{dry}}(e^{\Delta V/(g_0 I_{sp})} - 1)$, and $t = m_p g_0 I_{sp}/F$; the range in a cell follows the $I_{sp}$ range of the unit.]*

> **Worked example — propellant mass comparison for a propulsive deorbit (what-if)**
>
> EOSat-3U itself carries no propulsion: at 500 km it relies on natural decay, and Chapter 7 §7.3.3 shows that its orbital lifetime (≈ 5 yr) meets the disposal rule without a burn, so Chapter 18 defines no Manoeuvre mode for it. The question this example answers is therefore hypothetical: *if* a propulsive deorbit were required for a 3U at 600 km, what would it cost in mass?
>
> **Scenario:** 3U CubeSat, $m_{\text{dry}} = 5.0$ kg, deorbit from 600 km to a 200 km perigee ($\Delta V = 112$ m/s, Chapter 7 §7.5).
>
> **Cold gas** ($I_{sp} = 60$ s, $v_e = 588$ m/s):
> $m_{\text{prop}} = 5.0 \times (e^{112/588} - 1) = 5.0 \times (e^{0.190} - 1) = 5.0 \times 0.210 =$ **1.05 kg**
>
> Total system: 1.05 + 0.3 = 1.35 kg = **23 % of the 6 kg CubeSat mass limit**
>
> **Green monopropellant** ($I_{sp} = 235$ s, $v_e = 2305$ m/s):
> $m_{\text{prop}} = 5.0 \times (e^{112/2305} - 1) = 5.0 \times (e^{0.0486} - 1) = 5.0 \times 0.0498 =$ **0.249 kg**
>
> Total system: 0.249 + 3.0 = 3.25 kg = **54 % of mass limit** (the system is heavy even though the propellant is light)
>
> **Electrospray (FEEP)** ($I_{sp} = 1200$ s, $v_e = 11\,768$ m/s):
> $m_{\text{prop}} = 5.0 \times (e^{112/11768} - 1) = 5.0 \times (e^{0.00952} - 1) = 5.0 \times 0.00956 =$ **0.048 kg**
>
> Total system: 0.048 + 0.9 = 0.95 kg = **16 % of mass limit** (lightest total, but takes months to execute)
>
> **Trade-off summary:** The electrospray system is the lightest overall because the high $I_{sp}$ minimises propellant mass and the dry mass is moderate. Cold gas uses the most propellant but has the lowest dry mass. Green monopropellant is dominated by its heavy feed system. **The optimal choice depends on the mission timeline:** if deorbit must happen quickly (days), cold gas or monopropellant; if months are acceptable, electric propulsion wins on mass.

---

## 12.3 On-board data handling

### 12.3.1 OBC architecture — processor selection

The on-board computer (OBC) is the spacecraft's brain, managing all data handling, commanding, telemetry generation and FDIR (fault detection, isolation and recovery; Chapter 18). Processor selection involves a fundamental trade between radiation tolerance, processing power, power consumption and cost.

**Flight-heritage processors** (representative examples):

| Processor | Architecture | Clock (MHz) | RAM | Radiation tolerance | Power (W) | TRL (space) | Cost (CAD, illustrative, 2026) | Typical use |
|-----------|-------------|-------------|-----|---------------|-----------|------------|------|------------|
| **TI MSP430** | 16-bit RISC | 16–25 | 2–10 kB | Moderate (COTS, tested to 30 krad) | 0.005–0.01 | 9 | < 16 | Ultra-low-power housekeeping, safe-mode OBC |
| **ARM Cortex-M4** (STM32F4) | 32-bit ARM | 168 | 192 kB + ext | Low–moderate (COTS, 10–30 krad) | 0.05–0.20 | 8–9 | 16–32 | **Standard CubeSat OBC**, TM/TC handling, ADCS control loop |
| **ARM Cortex-M7** (STM32H7) | 32-bit ARM | 400–480 | 1 MB + ext | Low–moderate (COTS, 10–20 krad) | 0.1–0.5 | 7–8 | 24–47 | Higher-performance CubeSat OBC, on-board image processing |
| **ARM Cortex-A** (Linux-capable, e.g. NXP i.MX6) | 32/64-bit ARM | 500–1200 | 256 MB–1 GB DDR | Low (COTS, < 10 krad) | 1–3 | 6–7 | 32–79 | Payload processing, AI/ML inference, Linux OS |
| **Xilinx Zynq** (SoC: ARM + FPGA) | ARM Cortex-A9 + Artix-7 FPGA | 667 + programmable | 512 MB + FPGA fabric | Moderate (Zynq-7000) to high (Kintex rad-hard) | 2–5 | 7–8 | 160–790 | High-throughput data processing, software-defined radio, image compression |
| **LEON3/4** (rad-hard SPARC) | 32-bit SPARC | 50–250 | External | High (100–300 krad, SEL immune) | 1–3 | 9 | 16k–79k | ESA heritage missions, GEO, deep space |
| **RAD750** (BAE Systems) | 32-bit PowerPC | 200 | 128 MB | Very high (1 Mrad, SEL immune) | 5–10 | 9 | 320k+ | NASA flagship missions (MRO, Curiosity, JWST) |

*[Source: STMicroelectronics STM32 datasheets; AMD Xilinx Zynq-7000 data sheet; Frontgrade Gaisler (formerly Cobham Gaisler) LEON3 datasheet]*

### 12.3.2 Operating system and radiation effects

**RTOS vs bare-metal vs Linux:**

| Approach | OS | Pros | Cons | When to use |
|----------|-----|------|------|------------|
| **Bare-metal** | None (custom event loop) | Minimum overhead, deterministic timing, smallest code size | Hard to maintain, no task isolation, no file system | Ultra-simple 1U missions (MSP430) |
| **RTOS** (FreeRTOS, ChibiOS, Zephyr) | Real-time OS | Deterministic scheduling, task isolation, mature ecosystem, small footprint (10–50 kB) | More complex than bare-metal; requires task-priority design | **Standard for CubeSat C&DH**: ADCS loop, TM/TC, mode management |
| **Linux** (Yocto, Buildroot) | Full OS | Rich ecosystem (Python, networking, file system, device drivers), easy development | Non-deterministic (not suitable for hard real time), large footprint (50+ MB), power-hungry processor | Payload data processing, AI/ML, on-board image analysis |

**Radiation effects on processors:** The space radiation environment (Chapter 7 §7.6) causes two categories of effects:

1. **Total ionising dose (TID):** accumulated radiation damage from trapped protons/electrons and solar particles. Measured in rad(Si) or gray. Causes threshold-voltage shifts in CMOS transistors, increasing leakage current and eventually causing functional failure.
   - LEO (400–550 km): of the order of 1–3 krad/year behind 2–3 mm Al (6.7 krad/year behind 1 mm and 0.4 behind 5 mm at 500 km, 51°)
   - LEO SSO (800 km): ≈ 3.5–5.6 krad/year behind 2.5 mm Al, depending on the model
   - Orbits through the belts (e.g. 300 × 30 000 km): ≈ 1200 krad/year behind 2.5 mm Al
   - GEO: ≈ 260 krad/year behind 2.5 mm Al (AP9/AE9, 95 %), but ≈ 6 krad/year behind 5 mm (AP-8): shielding dominates
   - Values and their assumptions: Chapter 7 §7.6.1

2. **Single-event effects (SEE):** a single energetic particle (proton or heavy ion) deposits enough charge in a transistor to flip a bit (SEU, single-event upset), latch a transistor (SEL, single-event latch-up, potentially destructive), or burn out a power device (SEB, single-event burnout).
   - **SEU rate in LEO:** ~1–10 bit flips per day per GB of SRAM (highly variable with orbit and shielding)
   - **SEL mitigation:** current-limiting resistors on power lines, latch-up detection circuits, watchdog resets
   - **SEU mitigation:** error detection and correction (EDAC) on memory (Hamming codes; TMR, triple modular redundancy)

**CubeSat approach to radiation:** Most CubeSats in LEO (< 600 km, < 3-year mission) use COTS processors with EDAC on memory and a watchdog timer. Total dose over a 3-year LEO mission is typically 3–10 krad behind 2–3 mm of aluminium (Chapter 7 §7.6.1), which most COTS ARM Cortex-M processors survive (tested and characterised, even if not guaranteed). For longer missions, higher orbits or critical applications, rad-tolerant or rad-hard processors are needed.

### 12.3.3 Data storage sizing

> **Key equations — data storage**
>
> $$S_{\text{required}} = V_{\text{daily}} \times N_{\text{days}} \times f_{\text{safety}}$$
>
> where $V_{\text{daily}}$ = daily data generation (from the data budget, Chapter 11 §11.9), $N_{\text{days}}$ = days between full downlinks (typically 1–3 for LEO), $f_{\text{safety}} = 2$ (to handle missed passes, ground-station outages and safe-mode periods).
>
> **Storage technologies:**
>
> | Technology | Capacity | Write speed | Radiation tolerance | Power | CubeSat use |
> |-----------|----------|------------|---------------------|-------|------------|
> | NOR flash | 4–256 MB | 1–5 MB/s | Moderate (10–50 krad) | Low | Code storage, boot ROM, critical parameters |
> | NAND flash (SLC) | 1–128 GB | 10–50 MB/s | Low–moderate (5–20 krad) | Low | **Primary data storage** |
> | NAND flash (MLC/TLC) | 32–512 GB | 50–200 MB/s | Low (< 10 krad) | Low | Maximum capacity (use EDAC and scrubbing) |
> | SD card (industrial) | 4–128 GB | 10–50 MB/s | Low (< 5 krad) | Very low | Budget missions (risk: wear levelling + radiation = data loss) |
> | MRAM | 1–64 MB | 10–50 MB/s | High (> 100 krad) | Very low | Critical parameters, non-volatile log |

> **Worked example — storage for the 3U EO CubeSat**
>
> **Given:** daily generation = 720 MB and daily downlink capacity = 765 MB (Chapter 11 §11.9). The capacity exceeds generation, so in nominal operations the store empties every day; the storage must instead cover the *abnormal* case of several days without a successful downlink. Take $N_{\text{days}} = 3$ (a long weekend of ground-station outage, or a safe-mode period) and $f_{\text{safety}} = 2$:
>
> $S_{\text{required}} = 720 \times 3 \times 2 = 4320$ MB $\approx$ **4.3 GB**
>
> **Specify:** ≥ 8 GB NAND flash storage (the next standard size). The OBC selected in §12.5 (NanoMind Z7000) includes 32 GB of on-board storage, which covers the requirement without additional hardware. After a three-day outage the 2.2 GB backlog clears in $2160/(765 - 720) \approx 48$ days at the nominal downlink rate (Chapter 11 §11.9), which is why a safe-mode return procedure usually includes extra downlink passes.
>
> For a high-resolution imager generating 4.5 GB/day, the storage requirement is $4500 \times 3 \times 2 = 27$ GB. Specify ≥ 32 GB flash storage.

### 12.3.4 Flight software functions

| Function | Description | Typical execution rate | Criticality |
|----------|------------|----------------------|-------------|
| **Mode management** | Transition between Safe, Idle, Imaging, Downlink and Eclipse modes based on a state machine (Chapter 18) | Event-driven | **Critical** (incorrect transition = mission loss) |
| **ADCS control loop** | Read sensors (star tracker, gyro, magnetometer), compute attitude estimate (Kalman filter), command actuators (PID controller) | 1–10 Hz | **Critical** (loss of pointing = loss of mission) |
| **TM/TC handling** | Generate CCSDS telemetry packets, parse and execute telecommands | 1 Hz (TM), event-driven (TC) | **Critical** (loss of communication = loss of mission) |
| **Data handling** | Payload data acquisition, compression (JPEG2000, CCSDS 122.0), buffering, downlink queue management | On demand | Important |
| **FDIR** | Fault detection, isolation and recovery: watchdog timer, over-current protection, sensor consistency checks, autonomous safe-mode trigger | 1–10 Hz | **Critical** (must detect and recover from faults autonomously) |
| **Housekeeping** | Monitor temperatures, voltages, currents, wheel speeds; log to non-volatile memory | 0.1–1 Hz | Important |
| **Scheduling** | Time-tagged command execution: autonomous imaging over target, downlink preparation before ground pass, desaturation scheduling | 1 Hz | Important |
| **Thermal control** | Read temperature sensors, control heaters (on/off thermostat or PID) | 0.1 Hz | Moderate (for heater-equipped missions) |

---

## 12.4 From sizing to equipment: selecting components

The subsystem chapters (9–12) produce *sizes*: a solar-array area, a battery energy, a wheel momentum, a transmitter power, a storage capacity. The next step is to turn each size into a piece of hardware. Chapter 13 treats equipment selection and the bill of materials in full (make/buy/reuse, TRL, export control); this section gives the checks that belong with the sizing itself, because the budgets change as soon as real components replace parametric estimates.

**For each required category, select a component and verify:**
- Does it fit within the subsystem mass allocation of Chapter 8 §8.4?
- Is its power draw within the power budget for the operational modes in which it is on (Chapter 8 Table 8.5)?
- Is the interface compatible (PC/104, I²C, SPI, CAN, RS-422; Chapter 8 §8.3)?
- Is the RF chain consistent (transponder band = antenna band = ground-station band; Chapter 11)?
- Is the component qualified for the launch vibration environment of §12.1.5?
- Does the quantity make sense (e.g. 4 reaction wheels, 3 magnetorquers; Chapter 10)?

**Component trade study.** For contested selections, where two or three candidates are credible, run the formal tabular trade of Chapter 4 §4.5: define the criteria (mass, power, cost, TRL, heritage, performance), score each candidate on a 1–5 scale, apply weights, compute weighted scores and document the winner and the rationale.

**Illustrative example: a contested antenna selection.** The scores below are hypothetical and come from no real programme: a phased-array antenna for a large constellation spacecraft, with two credible suppliers:

| Criterion | Weight | Candidate A | Candidate B |
|-----------|--------|---------------------|----------------------|
| Performance | 0.30 | 4.5 | 4.0 |
| Mass | 0.20 | 3.5 | 4.0 |
| Cost | 0.20 | 3.0 | 4.5 |
| TRL | 0.15 | 5.0 | 4.0 |
| Schedule | 0.15 | 4.0 | 3.5 |
| **Weighted** | | **4.00** | **4.03** |

Suppose the programme nevertheless selects Candidate A for contractual reasons that lie outside the scored criteria. With scores this close, the trade study informs the decision and leaves the choice to the programme.

---

## 12.5 Budget closure check

Once every subsystem has real components, the engineering budgets of Chapter 8 are re-computed from the equipment list rather than from parametric estimates, and each one is checked against its limit. This is the natural end-point of the subsystem-design sequence and the entry condition for the integration and verification chapters that follow: a design in which any budget is negative is not ready to be verified.

### 12.5.1 Method

1. **Re-total every budget from the equipment list:** mass (with the two-level margin schedule of Chapter 8 Table 8.4), power per operational mode, link margin, data budget, pointing budget, structural margins and cost.
2. **Compare parametric estimates with equipment-based totals** and record the difference; a change of more than about 10 % in any subsystem is a signal that the parametric model, the equipment choice or both need a second look.
3. **Classify each budget** as green (margin comfortably above the phase requirement), amber (positive but below it) or red (negative).
4. **Resolve every red before proceeding,** and carry every amber into the risk register (Chapter 15) with an owner and a mitigation.

### 12.5.2 Worked example — EOSat-3U equipment list

> Mass, power and cost columns are **line totals** (unit value × quantity); the unit value is given in the component description where it differs. Masses and powers are datasheet values (references 20–33, 35 and 36); the power column is the datasheet maximum. Costs are illustrative CAD (no vendor publishes list prices), converted from euro estimates at 1.5782 CAD/EUR and rounded; line items are rounded, the total is not.
>
> | Category | Component (representative) | Qty | Mass (kg) | Power (W) | Cost (kCAD, illustrative) | Interface |
> |----------|-----------|-----|----------|----------|-------------|-----------|
> | EPS board | GomSpace NanoPower P31u (MPPT, 3.3 V/5 V/battery rails; 0.16 W own consumption) | 1 | 0.100 | 0.16 | 13 | I²C |
> | Battery | GomSpace NanoPower BP4 (2S2P, 43 Wh, four 3.0 Ah 18650 cells) | 1 | 0.270 | — | 8 | I²C (telemetry) |
> | Solar panels | MMA HaWK 17Z-36 deployable wings, 2 × (≈ 0.19 kg, 18 W BOL at normal incidence; 95 W/kg) | 2 | 0.379 | — | 35 | Direct to EPS |
> | OBC | GomSpace NanoMind Z7000 (Zynq-7030, dual Cortex-A9, Linux, 32 GB; ≈ 1.0 W idle, 2.3 W max) | 1 | 0.077 | 2.3 | 19 | I²C, SPI, UART |
> | Reaction wheels | Rocket Lab RW-0.01, 4 × (0.122 kg; 1 mN m, 10 mN m s nominal, 18 peak; 0.11 W steady at 5 mN m s, 0.25 W at 18 mN m s, 1.05 W at full torque) | 4 | 0.488 | 4.2 | 51 | UART |
> | Magnetorquers | CubeSpace CR0002 rod, 3 × (16.5 g; 0.2 A m$^2$ at 5 V; 51 Ω, so 0.49 W at full drive) | 3 | 0.050 | 1.47 | 14 | PWM from the A3200 H-bridges |
> | Star tracker | Blue Canyon NST (6 arcsec cross-boresight, 1σ; 5 Hz; < 1.5 W at 5 V) | 1 | 0.350 | 1.5 | 55 | RS-422/RS-485 |
> | Sun sensors | NewSpace NCSS-SA05, 6 × (< 5 g; 0.5° RMS; < 10 mA at 5 V) | 6 | 0.030 | 0.30 | 9 | Analogue |
> | Magnetometer | AAC Clyde Space MM200 (three-axis, ±800 µT, 1.18 nT/√Hz, up to 500 Hz; 12 g flanged; 0.5–10 mA, budgeted at 0.05 W; mounted off the stack, at the end of the frame away from the wheels and the battery) | 1 | 0.012 | 0.05 | 6 | I²C (to the A3200) |
> | ADCS computer | GomSpace NanoMind A3200, PWM-from-VAUX variant (AVR32 microcontroller; three H-bridge PWM outputs, 1 A each, that drive the magnetorquers; on-board gyro and magnetometer; 24 g; 0.17 W typical, 0.9 W max) | 1 | 0.024 | 0.9 | 9 | CAN/I²C (to the OBC) |
> | S-band transmitter | AAC Clyde Space PULSAR-HSTX-C (2.2–2.3 GHz; 24–30 dBm, operated at 30 dBm = 1 W RF; QPSK + convolutional r = 1/2; 8 Mbit/s channel rate = 4 Mbit/s information; < 100 g, < 5 W DC) | 1 | 0.100 | 5.0 | 19 | SPI (data), I²C |
> | S-band antenna | Endurosat S-band patch (> 7 dBi, circular polarisation; 6 dBi used in Chapter 11) | 1 | 0.064 | — | 5 | RF coax |
> | UHF TT&C radio | GomSpace NanoCom AX100 (telecommand uplink and beacon; 0.18 W receive, 2.64 W transmit at 30 dBm) | 1 | 0.025 | 2.64 (TX) / 0.18 (RX) | 13 | I²C/CAN |
> | UHF antenna | Deployable nitinol monopole ($\lambda/4$, in-house, as on UniSat-1) | 1 | 0.020 | — | 3 | RF coax |
> | Payload | Simera Sense MultiScape100 imager (95 mm aperture; 4.75 m GSD and 19.4 km swath at 500 km; seven VNIR bands, 450–900 nm, plus panchromatic, four used; 128 GB store; 7.0 W imaging, 3.25 W idle) | 1 | 1.260 | 7.0 | 92 | LVDS, SpaceWire |
> | Thermal | Kapton film heaters, thermistors, MLI on battery and payload | 1 | 0.050 | — (heaters in the mode table) | 5 | Via EPS |
> | Structure | ISIS 3U frame (primary + secondary structure) | 1 | 0.304 | — | 13 | Mechanical |
> | Harness | Custom cables, connectors, PC/104 stack | 1 | 0.150 | — | 8 | Various |
> | **TOTAL** | | | **3.75** | **see the mode table of §12.5.3** | **≈ 376** | |
>
> The PULSAR-HSTX-C datasheet gives < 5 W DC at its maximum 30 dBm output and < 100 g; both bounds are used as values. For comparison, 2 W (33 dBm) S-band units draw 11 W (EnduroSat transceiver) to 13 W (ISIS TXS): halving the RF power more than halves the DC power. The imager is switched off outside Imaging; its 3.25 W idle draw would otherwise dominate the nominal mode. The Z7000 datasheet lists no magnetorquer drivers, so the rods are driven by a separate ADCS computer: the A3200 runs the magnetic-control loops (B-dot detumbling, magnetic Sun-pointing in Safe and wheel desaturation) from the MM200 readings, independently of the OBC, while the fine-pointing loop with the star tracker and the wheels stays on the Z7000. The MM200 datasheet gives its current (0.5–10 mA) but not its supply voltage, so 10 mA at 5 V is budgeted.
>
> **Parametric estimate from Chapter 8:** 3.68 kg CBE. **Equipment total:** 3.75 kg. Difference: +2 % overall, but subsystem lines move by more than the 10 % of §12.5.1 in both directions: the AOCS is heavier (0.95 kg against 0.55 kg), mainly because real 10 mN m s wheels weigh about 120 g each, while the COTS imager (1.26 kg against 1.50 kg) and the S-band/UHF pair (0.21 kg against 0.25 kg) are lighter. A total that matches its estimate can still hide compensating errors.
>
> **Mass budget** (Phase A schedule of Chapter 8 Table 8.4, maturity margins applied item by item: 5 % on the flown, unmodified COTS units, 10 % on the imager, whose band set is configured for the mission, 20 % on the harness and thermal hardware, which are built for it):
> - CBE: 3.75 kg
> - + equipment margins: 4.03 kg
> - + 20 % system margin: 4.84 kg (MEV)
> - CDS limit: 6.0 kg
> - **Margin to limit: 1.16 kg (19.3 %)**: amber, just below the 20 % green threshold of Chapter 8.
>
> A uniform 20 % equipment margin (the simpler screen used for the first selection) gives 4.50 kg, 5.40 kg with the system margin and 0.60 kg (9.9 %): red. Even the amber status therefore rests on the maturity classes, and the review board will ask for the heritage evidence behind each 5 %.

### 12.5.3 Worked example — EOSat-3U closure table

The power entries need the mode table of Chapter 8 Table 8.5 re-run with the datasheet values. Wheels, star tracker and magnetorquers are counted at their datasheet maximum in the modes where they slew or drive; in nominal pointing and eclipse the wheels draw their 0.11 W steady-state value. Heater power is carried over from Table 8.5, since it is not an equipment-list item. The table also assumes four operating rules: slews to a target are made in Nominal before the imaging window, so during Imaging the wheels only hold the track (0.25 W each, the datasheet steady-state value at peak momentum) and the magnetorquers are off; there are no slews during a pass, since the 6 dBi patch is wide enough for nadir pointing; the imager is powered only in Imaging; and the OBC runs at full load (2.3 W) whenever it moves payload data, compressing in Imaging and framing the stream in Downlink. The UHF radio listens continuously (0.18 W) and sends a beacon at a 3 % duty (0.08 W average). The MM200 magnetometer (0.05 W) and the A3200 ADCS computer (0.17 W typical) run in every mode. The no-slew rule is tested in Chapter 19 §19.5.4 and does not hold as stated: the link budget of Chapter 11 §11.8.1 assumes that the patch faces the station, and with nadir pointing the margin at 10° elevation falls to about 0 dB (finding RF-08).

| Load (W) | Safe | Nominal | Imaging | Downlink | Eclipse |
|----------|------|---------|---------|----------|---------|
| OBC (Z7000) | 1.0 | 1.0 | 2.3 | 2.3 | 1.0 |
| EPS (P31u) | 0.16 | 0.16 | 0.16 | 0.16 | 0.16 |
| AOCS (sun sensors, MM200 and A3200 in every mode) | 1.99 (+ 3 MTQ) | 2.46 (+ ST + 4 RW steady) | 3.02 (+ ST + 4 RW holding the track) | 2.46 (+ ST + 4 RW steady) | 2.46 |
| Payload | 0 | 0 | 7.0 | 0 | 0 |
| Comms (UHF receive + beacon always; S-band TX in downlink) | 0.26 | 0.26 | 0.26 | 5.26 | 0.26 |
| Thermal (heaters, Table 8.5) | 0.5 | 1.0 | 0.5 | 1.0 | 0.5 |
| **Total (equipment-based)** | **3.9** | **4.9** | **13.2** | **11.2** | **4.4** |
| Allocation (Table 8.5) | 4.0 | 5.0 | 13.5 | 10.0 | 4.5 |

With the duty cycles of Chapter 8 §8.4.4 (nominal 45 %, imaging 10 %, downlink 7 %, eclipse 38 %) the orbit-average demand is 5.97 W, against 6.01 W allocated. Re-running the sizing chain of Chapter 9 §9.2 with the worst sunlit mode, $P_{\text{sun}} = 13.24$ W (imaging), and $P_{\text{ecl}} = 4.38$ W (same orbit, efficiencies and derating): $P_{\text{SA,EOL}} = 13.24/0.90 + 4.38 \times 35.8/(0.786 \times 58.8) = 14.71 + 3.39 = 18.10$ W, $P_{\text{SA,BOL}} = 18.10/0.862 = 21.0$ W and $A_{\text{SA}} = 21.0/304.7 = 0.069$ m². The battery (Chapter 9 §9.3) must supply $4.38 \times 0.597/0.95 = 2.75$ Wh per eclipse; 25 % DoD and the 20 % system margin give 13.2 Wh, but the 3-year cycle life (16 650 eclipses) limits NCA-type cells to about 14 % DoD, which sets the requirement at ≈ 20 Wh.

| Budget | Limit / requirement | Equipment-based value | Margin | Status | Source |
|--------|--------------------|----------------------|--------|--------|--------|
| Mass | 6.0 kg (CDS 3U) | MEV 4.84 kg (CBE 3.75 kg, item by item); 5.40 kg with a uniform 20 % | 1.16 kg (19.3 %); 0.60 kg (9.9 %) | Amber, just (red on the uniform screen) | §12.5.2, Table 8.4 |
| Power — array | 21.0 W BOL required (re-run above) | 36 W BOL rated (two HaWK 17Z-36 wings), 33.1 W at θ = 23° | 12.1 W (37 %) | Green (above the 20 % Phase A power margin of GSFC-STD-1000I) | Chapter 9 §9.2 |
| Power — imaging mode | 13.5 W allocation | 13.2 W (mode table above) | +0.3 W | Green | Chapter 8 Table 8.5 |
| Power — downlink mode | 10.0 W allocation | 11.2 W (OBC at full load 2.3 W, transmitter 5.0 W) | −1.2 W | **Red — open** | Chapter 8 Table 8.5 |
| Battery | ≥ 20 Wh (cycle-life driven) | 43 Wh (BP4, 2S2P); operating DoD 6.4 % | 23 Wh | Green | Chapter 9 §9.3 |
| Link margin | ≥ 3 dB at 10° elevation | 7.4 dB at 4 Mbit/s | 4.4 dB | Green | Chapter 11 §11.8.1 |
| Data budget | 720 MB/day generated | 765 MB/day capacity | 6 % | **Amber — open** | Chapter 11 §11.9 |
| Pointing | 0.1° (3σ) | 0.069° (3 × 0.023° RSS, 1σ) | 31 % | Green | Chapter 10 §10.4 |
| Structural | $f_1 > 40$ Hz; MoS ≥ 0 | ≈ 330 Hz global mode; MoS ≫ 0 | Large | Green (local modes to be verified by test) | §12.1.6–§12.1.7 |
| Hardware cost | 505 kCAD ceiling (assumed for the example) | ≈ 376 kCAD | 129 kCAD (26 %) | Green (above the 10 % Phase A cost reserve) | §12.5.2 |

The ≈ 376 kCAD hardware line is also the bottom-up hardware subtotal of the cost chapter (Chapter 16 §16.1.6: ≈ 889 kCAD mission total, against ≈ 777 kCAD for the catalogue-class parametric estimate), and Chapter 13 §13.6 uses the same figures.

**What the second iteration closed, and what it leaves open.** The first pass through this table, with the datasheet values of the first selection, was red on mass (2.6 % margin), on the imaging and downlink modes (16.6 W and 20.5 W against allocations of 8 W and 10 W) and on cost (≈ 494 kCAD, 2 % below the ceiling, with a custom telescope of ≈ 237 kCAD). Four changes produced the table above. A COTS multispectral imager replaced the custom telescope (−0.24 kg, −145 kCAD); it still meets the payload requirements of Chapter 5 §5.6.1, with 4.75 m GSD, red and NIR among its bands and a 95 mm aperture against the 80 mm of SSR-PL-002a. A 1 W S-band transmitter drawing < 5 W replaced a 2 W unit drawing 11 W, and a UHF radio took over telecommand, so the S-band side no longer listens all the time (−0.11 kg; −6 W in Downlink, −1 W in every mode). Smaller 36 W wings followed from the lower peaks. Finally, the operating rules above took the wheel slews and the magnetorquers out of Imaging and Downlink. Chapter 8 Table 8.5 was then re-baselined to allocations justified by this selection. Two items are deliberately left open, because they are what the next CDF session has to trade:

- **Downlink-mode power (red, −1.2 W).** The re-baselined allocation gives the OBC its idle 1.0 W in Downlink, as in every mode except Imaging, but the Z7000 runs at full load while it reads the store and frames a 4 Mbit/s stream. Nothing physical fails. The array is sized on the 13.5 W imaging peak, so the 11.2 W downlink load is covered in sunlight, and a pass in eclipse takes only ≈ 0.1 Wh more from the battery. But an allocation that its own subsystem exceeds is a broken contract: the thermal model and the battery sizing were built on the 1.0 W the allocation promised. The options are to re-baseline the downlink allocation to ≈ 11.2 W (cheap, since the array has margin, but it needs the thermal engineer's agreement); to take the stream off the OBC, with the transmitter reading the imager's store directly over its own data port; to inhibit the 1.0 W of heater power during the six-minute pass and ride on thermal mass (on its own this now leaves 0.2 W over); or to run the transmitter at 27 dBm (0.5 W RF), which still leaves 4.4 dB of link margin but needs the vendor's DC figure at that setting.
- **Data budget (amber, 6 % margin).** The power fix moved part of the problem into the data budget. The low-power transmitter offers only convolutional r = 1/2 coding and an 8 Mbit/s channel rate, so the information rate falls from 5 to 4 Mbit/s and the daily capacity from 956 to 765 MB, against 720 MB generated (Chapter 11 §11.9). The link has 7.4 dB of margin; the data budget has almost none, and the three-day outage of §12.3.3 now takes about 48 days to clear. The options are a second ground station or a higher-latitude one (six passes a day give 918 MB/day); a DVB-S2/LDPC transmitter of similar DC power (1.5 bit/s/Hz in the same 5 MHz channel, so 5 Mbit/s or more); stronger compression or on-board rejection of cloudy scenes; or a cap of four one-minute imaging windows a day written into the ConOps.

Mass was green after the second iteration (20.1 %), but only just: adding the magnetometer and the magnetorquer driver board that the first list had left out (+36 g) puts it at 19.3 %, amber (9.9 %, red, on the uniform screen). The next iteration has three known reserves, any one of which restores green (22–26 %): three orthogonal wheels instead of four (−0.12 kg, at the price of single-fault tolerance, Chapter 10 §10.3.2); a two-cell battery instead of the 43 Wh pack (≈ −0.13 kg; the 22 Wh of Chapter 9 §9.3 still passes the cycle-life check); or a 47 g miniature star tracker in place of the NST (−0.30 kg and −1.3 W, but its 0.02° (3σ) accuracy would have to be re-checked against the pointing budget of Chapter 10 §10.4; reference 34). The closure check is there to force these decisions.

### 12.5.4 If a budget does not close

| Budget | Common fix | Impact | Typical mass/power/cost trade |
|--------|-----------|--------|------------------------------|
| **Mass** (negative) | Remove propulsion; select lighter components; reduce redundancy; move to a larger form factor | Risk / performance trade | Removing propulsion saves 0.5–1.5 kg |
| **Power** (negative) | Add a deployable array; reduce payload duty cycle; select lower-power AOCS; schedule operations to avoid simultaneous loads | Cost / schedule trade | A pair of 3U deployable wings adds ~40 W BOL but costs ≈ 0.4 kg + ≈ 40 kCAD (illustrative) |
| **Link** (negative) | Increase TX power; use a higher-gain antenna; reduce data rate; upgrade coding; upgrade the ground station | Mass / power trade | 3 dB gain from coding is "free"; 3 dB from a bigger antenna costs mass |
| **Cost** (over ceiling) | Use COTS instead of rad-hard; remove propulsion; reduce the ground segment; use SatNOGS instead of commercial ground stations | Risk / capability trade | COTS vs rad-hard saves 10–100× on processor cost |
| **Pointing** (insufficient) | Upgrade the star tracker; improve alignment calibration; add vibration isolation for wheels; reduce thermal gradients | Cost / complexity trade | Alignment improvement is usually cheapest |

---

## 12.6 Returning to UniSat-1: structure, OBDH and equipment list

**CDS compliance for the 1U form factor.** The CubeSat Design Specification (CDS Rev 14) defines the 1U envelope:

| Parameter | 1U specification | UniSat-1 design | Compliance |
|-----------|-----------------|-----------------|------------|
| Dimensions | 100.0 × 100.0 × 113.5 mm | 100.0 × 100.0 × 113.5 mm (ISIS 1U frame) | **Pass** |
| Maximum mass | 2.0 kg (CDS Rev 14 Table 1; confirm with the dispenser provider) | 1.0 kg target (50 % margin to the 2 kg limit) | **Pass** |
| Rail material | Hard-anodised aluminium alloy | Standard (part of the ISIS frame, 7075-T6, Type III anodise) | **Pass** |
| Rail width | ≥ 8.5 mm | Standard (ISIS: 8.5 × 8.5 mm) | **Pass** |
| Deployment switches | At least 1 (CDS 2.3.2) | 2 switches (ISIS standard, on +X/−X rail faces) | **Pass** |
| RBF pin | Required | Included (ISIS standard, on −Z face) | **Pass** |
| CG offset | ≤ 2 cm from geometric centre | < 1 cm (symmetric PCB stack layout, battery centred) | **Pass** |
| Protrusions | ≤ 6.5 mm beyond the rail plane (stowed) | UHF monopole antenna stowed along the rail (spring-loaded, within envelope) | **Pass** |
| Fundamental frequency | > 40 Hz first mode | ~600 Hz (a 1U Al structure is extremely stiff) | **Pass** |

**Note on the CDS mass limit:** CDS Rev 14 gives 2.0 kg as the typical maximum mass of a 1U (Table 1) and tells developers to confirm the limit with the dispenser provider; some deployers still apply the 1.33 kg limit of the earlier CDS Rev 13. Always check the specific deployer ICD. UniSat-1 targets 1.0 kg, well within either limit.

**No propulsion:** At 400 km altitude, atmospheric drag provides natural deorbit. The ballistic coefficient for a 1U is

$$B = \frac{m}{C_D \times A} = \frac{1.0}{2.2 \times 0.01} = 45.5 \text{ kg/m}^2$$

Using the method of Chapter 7 §7.3.3 this gives an orbital lifetime of roughly 6–18 months depending on solar activity (F10.7 index). At solar maximum (F10.7 > 200) the denser atmosphere deorbits the satellite in about 6 months; at solar minimum (F10.7 ~ 70) the lifetime extends towards 18 months. Both are within the FCC 5-year rule and the IADC 25-year guideline without any propulsion system.

**OBC selection rationale:** UniSat-1 uses a custom board based on the TI MSP430 (safe mode / housekeeping) + STM32F4 Cortex-M4 (main OBC). The MSP430 runs bare-metal firmware handling the watchdog, power monitoring and safe-mode recovery. The STM32F4 runs FreeRTOS handling TM/TC, magnetometer data acquisition and scheduling. The dual-processor architecture provides redundancy: if the STM32F4 fails (SEU, latch-up), the MSP430 can maintain safe-mode operations and respond to ground commands.

**Data storage:** With 1.13 MB/day of magnetometer data (Chapter 11 §11.8.2) and 4800 bit/s useful downlink, on-board storage is not a bottleneck. A 4 MB NOR flash is adequate (it stores about 3.5 days of data as a buffer, enough to ride out the single-station contact shortfall identified in Chapter 11 while additional stations are brought in). No NAND flash and no SD card are needed.

**Complete 1U equipment list:**

> | # | Category | Component (representative) | Mass (g) | Power (W) | Cost (kCAD, illustrative) | Qty | Interface |
> |---|----------|-----------|----------|----------|-------------|-----|-----------|
> | 1 | Structure | ISIS 1U CubeSat structure (Al 7075-T6) | 200 | — | 6.3 | 1 | Mechanical |
> | 2 | EPS | GomSpace NanoPower P31u + two 2.6 Ah 18650 cells (2S1P, ≈ 19 Wh) | 196 | 0.16 (own consumption) | 18.9 | 1 | I²C |
> | 3 | Solar cells | Body-mounted triple-junction GaAs cells (5 faces) | 50 | — (generates power) | 12.6 | 5 | Direct to EPS |
> | 4 | OBC | Custom MSP430 + STM32F4 board (with 4 MB NOR flash) | 30 | 0.3 | 4.7 | 1 | I²C, SPI, UART |
> | 5 | Comms | UHF transceiver (GomSpace NanoCom AX100; 24–30 dBm, operated at 27 dBm = 0.5 W RF; 9600 bit/s) | 25 | 2.64 (TX, datasheet value at 30 dBm) / 0.18 (RX) | 12.6 | 1 | SPI |
> | 6 | Antenna | UHF monopole (deployable, $\lambda/4 = 17$ cm nitinol) | 20 | — | 3.2 | 1 | RF coax |
> | 7 | Payload | MEMS magnetometer (custom PCB, PNI RM3100 sensor) | 50 | 0.2 | 7.9 | 1 | SPI |
> | 8 | AOCS (passive) | Permanent magnet (AlNiCo, 0.5 A m$^2$) + 2 hysteresis rods (HyMu-80) | 30 | 0 | 1.6 | 1 | None (passive) |
> | 9 | Harness | Internal cables, connectors, PC/104 stack header | 50 | — | 1.6 | 1 | Various |
> | | **TOTAL** | | **651** | **≈ 3.3 (peak TX)** | **≈ 69** | | |
>
> **Mass budget** (Chapter 8 Table 8.4, Phase A):
>
> | Level | Mass (g) |
> |-------|----------|
> | CBE (current best estimate) | 651 |
> | + 20 % equipment margin | 781 |
> | + 20 % system margin | 937 |
> | **MEV (maximum expected value)** | **937** |
> | Mass limit (CDS Rev 14, 1U) | 2000 |
> | **Margin to limit** | **1063 g (53 %)** |
>
> **Power budget (worst case: TX mode in sunlight):**
>
> | Load | Power (W) |
> |------|----------|
> | OBC (STM32F4 + MSP430) | 0.3 |
> | EPS (P31u own consumption) | 0.16 |
> | UHF TX (AX100, 2.64 W DC at 30 dBm) | 2.64 |
> | Magnetometer | 0.2 |
> | **Total peak** | **3.3** |
> | Array available (orbit average, EOL — Chapter 9 §9.5) | 2.3 |
> | **Peak minus array** | **−1.0 W**, carried by the battery: ≈ 0.55 Wh per 10-minute pass, 3 % of the 19 Wh pack |
> | **Orbit-average margin** (demand 0.73 W, Chapter 8 §8.5) | **1.6 W (69 %)** |
>
> The AX100 datasheet gives the DC draw only at its 30 dBm maximum; at the 27 dBm used in the Chapter 11 link budget it draws less, so 2.64 W is a conservative budget value. The earlier figure of 0.5 W confused RF output with DC input.
>
> The entire UniSat-1 equipment list is 5 COTS components plus 2 custom boards (OBC and magnetometer PCB). Total hardware cost is ≈ 69 kCAD, an order of magnitude less than a typical 3U mission. With labour, integration and test, launch and operations, the total mission cost is ≈ 125–235 kCAD (Chapter 13 §13.6 gives the breakdown). A useful space mission can therefore be built for less than the cost of a mid-range car.

---

## Summary

| Topic | Key takeaway |
|-------|-------------|
| CDS compliance | Standard dimensions, Al 7075-T6 anodised rails (8.5 mm), deployment switches, RBF pin, CG limits |
| Structural materials | Al 7075-T6: $\sigma_y = 503$ MPa, $E = 72$ GPa; anodisation for wear/insulation; CFRP not suitable for rails |
| Launch loads | 6–12 g axial quasi-static, 6.8 g$_{\text{rms}}$ random vibration (20–2000 Hz; 9.6 g$_{\text{rms}}$ proto-flight), 500–2000 g shock; PCB solder joints are the weak point |
| Structural MoS | $\text{MoS} = \sigma_{\text{allow}}/(\sigma_{\text{design}} \times \text{FoS}) - 1 \geq 0$; FoS 1.25 yield / 1.5 ultimate (metallic) |
| Frequency requirement | First mode > 40 Hz; CubeSat Al structures easily exceed this (~330 Hz for a 3U box beam); local modes (PCBs, deployables) are the risk |
| Tsiolkovsky equation | $m_{\text{prop}} = m_{\text{dry}} \times (e^{\Delta V/(I_{sp} g_0)} - 1)$; exponential growth with $\Delta V / v_e$ |
| Cold gas | $I_{sp}$ 40–75 s; simple, fast, reliable; heavy propellant penalty for $\Delta V > 30$ m/s |
| Green monopropellant | $I_{sp}$ 225–250 s; high thrust (0.1–1 N); heavy feed system; AF-M315E and LMP-103S flight-proven |
| Electrospray (FEEP) | $I_{sp}$ 500–5000 s; minimal propellant; months-long burns; 20–60 W power; indium or ionic liquid |
| Hall thruster | $I_{sp}$ 800–3000 s; moderate thrust (1–50 mN); 50–300 W; iodine emerging as a xenon alternative |
| Propulsion trades | High $I_{sp}$: less propellant, more dry mass, long burns; low $I_{sp}$: more propellant, lighter system, fast burns |
| When to skip propulsion | Below 500 km (natural deorbit); technology demonstration; differential-drag constellation |
| OBC processors | MSP430 (0.01 W, safe mode), Cortex-M4 (0.2 W, standard CubeSat), Zynq (3 W, high throughput), LEON3 (rad-hard, ESA) |
| RTOS vs Linux | FreeRTOS for real-time C&DH (standard); Linux for payload processing (data-intensive) |
| Radiation effects | TID: ~1–6 krad/yr in LEO behind 2–3 mm Al (Chapter 7 §7.6.1); SEU: 1–10 bit flips/day/GB; mitigate with EDAC, watchdog, redundancy |
| Data storage | $S = V_{\text{daily}} \times N_{\text{days}} \times 2$; SLC NAND flash for primary storage; NOR flash for code and critical parameters |
| Equipment selection | Every selection re-checked against mass, power, interface and RF compatibility; trade study for contested selections |
| Budget closure | All margins must be positive before integration and verification begin; mass margin > 10 % at Phase A; equipment-based totals replace parametric estimates |

---

## Problems

1. **Rail stress and margin of safety.** A 6U CubeSat of 11 kg is launched with a 10 g axial quasi-static load and a dynamic amplification factor of 1.3. The load is shared by four Al 6061-T6 rails of 8.5 × 8.5 mm. Compute the design stress and the yield and ultimate margins of safety using the ECSS factors of §12.1.6. Then explain why a positive MoS of several hundred does not mean the structure is "over-designed".

2. **Fundamental frequency.** Repeat the box-beam estimate of §12.1.7 for a 6U CubeSat (226 × 100 mm cross-section, $L = 0.34$ m, 11 kg) with 1.0 mm walls, treating the section as a rectangular tube and bending about its weak axis. Compare with the 40 Hz and 90 Hz deployer requirements. Then estimate the first mode of a 350 g star tracker mounted on a 40 mm aluminium bracket of 2 mm thickness treated as a cantilever, and state which of the two modes drives the design.

3. **Rocket equation.** A 3U CubeSat with a 5.2 kg dry mass must provide 25 m/s of collision-avoidance ΔV over its life plus the 112 m/s deorbit burn of §12.2.5. Compute the propellant mass for butane ($I_{sp} = 85$ s), AF-M315E ($I_{sp} = 240$ s) and an iodine Hall thruster ($I_{sp} = 1000$ s), add the dry masses from the comparison table, and rank the options by total mass. Which would you choose if the deorbit must be complete within one month, and why?

4. **Burn time and power.** For the FEEP option of §12.2.5 (0.35 mN, 40 W), compute the total burn time for the 112 m/s deorbit of a 5 kg spacecraft and the energy consumed. Using the orbit-average power of Chapter 9 §9.2 for the 3U EO CubeSat, decide whether the thruster can run continuously or must be duty-cycled, and estimate the calendar time to complete the manoeuvre.

5. **Passive deorbit.** Using the ballistic-coefficient lifetime method of Chapter 7 §7.3.3, estimate the orbital lifetime of the EOSat-3U (5 kg, 0.03 m² frontal area) at 550 km, and the area of drag sail required to bring it below 5 years. Compare the sail's mass and stowed volume (table of §12.2.4) with the cold-gas system of §12.2.5 and recommend one.

6. **Processor selection.** A 3U Earth-observation CubeSat must run a 10 Hz attitude control loop, compress 240 Mbit/s of raw imagery to 10:1 in near-real time, and survive a 3-year mission at 550 km SSO. Using the processor table of §12.3.1, propose an OBC architecture (one or two processors), justify the operating-system choice for each, and list the radiation mitigations you would apply.

7. **Storage sizing.** A hyperspectral 6U CubeSat generates 60 GB/day and downlinks over X-band at 150 Mbit/s with six 8-minute passes per day at $\eta_{\text{protocol}} = 0.85$. Check whether the data budget closes (Chapter 11 §11.9), size the on-board storage for $N_{\text{days}} = 2$ and $f_{\text{safety}} = 2$, and select a storage technology from the table of §12.3.3 with a justification that mentions radiation.

8. **Equipment-based versus allocated budgets.** In §12.5.3 the equipment-based downlink-mode power exceeds its allocation. Starting from the equipment-based mode table of §12.5.3, confirm the 5.97 W orbit average with the duty cycles of Chapter 8 §8.4.4, and show whether the two 36 W wings would still close if the downlink allocation were simply raised to 11.2 W. Then evaluate two of the other options listed in §12.5.3 for bringing the downlink mode back within 10 W and state what each costs in another budget.

9. **Budget closure for a modified mission.** Starting from the EOSat-3U equipment list of §12.5.2, add a cold-gas propulsion system (1.35 kg, ≈ 24 kCAD, < 1 W) to meet a 5-year disposal requirement. Re-compute the mass budget with the Phase A margins of Chapter 8 Table 8.4 and the cost, re-classify each line of the closure table of §12.5.3, and state which fix from §12.5.4 you would apply first.

10. **UniSat-1 deployer change.** UniSat-1 is re-manifested on a deployer with a 1.33 kg limit and a 90 Hz first-mode requirement. Re-check every line of the compliance table of §12.6, recompute the mass margin, and identify the single component whose mass growth would most quickly threaten the new limit.

---

## References

1. Cal Poly, *CubeSat Design Specification (1U–12U)* (CDS Rev. 14.1), The CubeSat Program, California Polytechnic State University, 2022. [https://www.cubesat.org/s/CDS-REV14_1-2022-02-09.pdf](https://www.cubesat.org/s/CDS-REV14_1-2022-02-09.pdf)
2. Wertz, J. R., Everett, D. F. & Puschell, J. J. (eds.), *Space Mission Engineering: The New SMAD* (SMAD4), Microcosm Press, 2011, Ch. 18 (Propulsion), Ch. 20 (On-board processing) and §22.1 (Structures and mechanisms). Further reading. [https://search.worldcat.org/oclc/747731146](https://search.worldcat.org/oclc/747731146)
3. ECSS, *Space engineering — Structural general requirements* (ECSS-E-ST-32C Rev. 1), ECSS Secretariat, ESA-ESTEC, 2008. [https://ecss.nl/standard/ecss-e-st-32c-rev-1-structural-general-requirements/](https://ecss.nl/standard/ecss-e-st-32c-rev-1-structural-general-requirements/)
4. ECSS, *Space engineering — Structural factors of safety for spaceflight hardware* (ECSS-E-ST-32-10C Rev. 2 Corr. 1), ECSS Secretariat, ESA-ESTEC, 2019. [https://ecss.nl/standard/ecss-e-st-32-10c-rev-2-corr-1-structural-factors-of-safety-for-spaceflight-hardware-1-august-2019/](https://ecss.nl/standard/ecss-e-st-32-10c-rev-2-corr-1-structural-factors-of-safety-for-spaceflight-hardware-1-august-2019/)
5. ECSS, *Space engineering — Propulsion general requirements* (ECSS-E-ST-35C Rev. 1), ECSS Secretariat, ESA-ESTEC, 2009. [https://ecss.nl/standard/ecss-e-st-35c-rev-1-propulsion-general-requirements/](https://ecss.nl/standard/ecss-e-st-35c-rev-1-propulsion-general-requirements/)
6. ECSS, *Space engineering — Testing* (ECSS-E-ST-10-03C Rev. 1), ECSS Secretariat, ESA-ESTEC, 2022. [https://ecss.nl/standard/ecss-e-st-10-03c-rev-1-testing-31-may-2022/](https://ecss.nl/standard/ecss-e-st-10-03c-rev-1-testing-31-may-2022/)
7. Sarafin, T. P. (ed.), *Spacecraft Structures and Mechanisms: From Concept to Launch*, Microcosm Press and Kluwer Academic, 1995. Further reading. [https://link.springer.com/book/9780792334767](https://link.springer.com/book/9780792334767)
8. Sutton, G. P. & Biblarz, O., *Rocket Propulsion Elements*, 9th ed., Wiley, 2017, Ch. 2–4. Further reading.
9. Goebel, D. M. & Katz, I., *Fundamentals of Electric Propulsion: Ion and Hall Thrusters* (JPL Space Science and Technology Series), Jet Propulsion Laboratory / Wiley, 2008 (free PDF from JPL DESCANSO). [https://descanso.jpl.nasa.gov/SciTechBook/series1/Goebel__cmprsd_opt.pdf](https://descanso.jpl.nasa.gov/SciTechBook/series1/Goebel__cmprsd_opt.pdf)
10. Masse, R. K., Spores, R. A., Allen, M., Kimbrel, S. & McLean, C., "Enabling High Performance Green Propulsion for SmallSats", 29th Annual AIAA/USU Conference on Small Satellites, Utah State University, 2015. [https://digitalcommons.usu.edu/smallsat/2015/all2015/76/](https://digitalcommons.usu.edu/smallsat/2015/all2015/76/)
11. Anflo, K. & Crowe, B., "In-Space Demonstration of an ADN-based Propulsion System" (AIAA 2011-5832), 47th AIAA/ASME/SAE/ASEE Joint Propulsion Conference, AIAA, 2011.
12. Enpulsion, *NANO R3 datasheet*, ENPULSION GmbH, 2026 (representative example). [https://www.enpulsion.com/wp-content/uploads/DataSheet_Nano_20260319.pdf](https://www.enpulsion.com/wp-content/uploads/DataSheet_Nano_20260319.pdf)
13. VACCO Industries, *Standard Micro Propulsion System (MiPS)* (web page), accessed November 2026 (representative example). [https://cubesat-propulsion.com/standard-micro-propulsion-system/](https://cubesat-propulsion.com/standard-micro-propulsion-system/)
14. NASA Goddard Space Flight Center, *General Environmental Verification Standard (GEVS) for GSFC Flight Programs and Projects* (GSFC-STD-7000B), NASA, 2021. [https://standards.nasa.gov/standard/GSFC/GSFC-STD-7000](https://standards.nasa.gov/standard/GSFC/GSFC-STD-7000)
15. Frontgrade Gaisler (formerly Cobham Gaisler), *LEON3 processor datasheet*; STMicroelectronics, *STM32F4 datasheet*; AMD Xilinx, *Zynq-7000 SoC data sheet* (representative examples).
16. Yost, B. D. et al., *State-of-the-Art Small Spacecraft Technology* (NASA/TP−20260003140), NASA Ames Research Center, 2026, Ch. 4 (In-Space Propulsion). [https://www.nasa.gov/smallsat-institute/sst-soa/](https://www.nasa.gov/smallsat-institute/sst-soa/)
17. Rafalskyi, D. et al., "In-orbit demonstration of an iodine electric propulsion system", *Nature* 599, 411–415, Springer Nature, 2021. [https://doi.org/10.1038/s41586-021-04015-y](https://doi.org/10.1038/s41586-021-04015-y)
18. Spores, R. A., Masse, R., Kimbrel, S. & McLean, C., "GPIM AF-M315E Propulsion System", AIAA/ASME/SAE/ASEE Joint Propulsion Conference, AIAA, 2014. [https://ntrs.nasa.gov/citations/20140012587](https://ntrs.nasa.gov/citations/20140012587)
19. SpaceX, *Falcon User's Guide*, Space Exploration Technologies Corp., 2025. [https://www.spacex.com/assets/media/falcon-users-guide-2025-05-09.pdf](https://www.spacex.com/assets/media/falcon-users-guide-2025-05-09.pdf)
20. GomSpace, *NanoPower P31u* (datasheet DS 1009525, rev. 32), GomSpace A/S, 2023 (representative example). [https://gomspace.com/shop/subsystems/power/nanopower-p31u.aspx](https://gomspace.com/shop/subsystems/power/nanopower-p31u.aspx)
21. GomSpace, *NanoPower BP4* (datasheet DS 1013024, rev. 3.1), GomSpace A/S, 2023, and *NanoPower 18650 Li-ion cell* (gs-ds-nanopower-battery rev. 1.7), 2018 (representative examples). [https://gomspace.com/shop/subsystems/power/nanopower-bp4.aspx](https://gomspace.com/shop/subsystems/power/nanopower-bp4.aspx)
22. MMA Design, *HaWK solar array specifications* (web table: 17Z-36, 36 W BOL for two wings at AM0 and 28 °C, 95 W/kg; 17A-42, 42 W, 99 W/kg), accessed November 2026 (representative example). [https://mmadesignllc.com/specs-table](https://mmadesignllc.com/specs-table)
23. GomSpace, *NanoMind Z7000* (datasheet DS 1019292, rev. 1.5), GomSpace A/S, 2019 (representative example). [https://gomspace.com/wp-content/uploads/2025/12/gs-ds-nanomind-z7000-15-1.pdf](https://gomspace.com/wp-content/uploads/2025/12/gs-ds-nanomind-z7000-15-1.pdf)
24. Rocket Lab, *RW-0.01 reaction wheel* (datasheet v3.0, 2 August 2024), Rocket Lab USA (representative example). [https://rocketlabcorp.com/assets/Uploads/RW-0.01-Datasheet-v3.0.pdf](https://rocketlabcorp.com/assets/Uploads/RW-0.01-Datasheet-v3.0.pdf)
25. CubeSpace, *Gen 2 actuators* (CubeTorquer CR-series and CubeWheel data sheet), CubeSpace Satellite Systems, 2023 (representative example). [https://www.cubesatshop.com/wp-content/uploads/2023/05/CubeSpace-GEN-2-ACTUATORS-2023.pdf](https://www.cubesatshop.com/wp-content/uploads/2023/05/CubeSpace-GEN-2-ACTUATORS-2023.pdf)
26. Blue Canyon Technologies (now MDA Space), *NST nano star tracker* (data sheet), 2025 (representative example). [https://bluecanyontech.com/wp-content/uploads/NST-1_2025.pdf](https://bluecanyontech.com/wp-content/uploads/NST-1_2025.pdf)
27. NewSpace Systems, *Sun sensors* (NCSS-SA05 and NFSS-411 data sheet, 2020-10a) (representative example). [https://www.cubesatshop.com/wp-content/uploads/2020/11/NewSpace-Sun-Sensor_2020-10a.pdf](https://www.cubesatshop.com/wp-content/uploads/2020/11/NewSpace-Sun-Sensor_2020-10a.pdf)
28. EnduroSat, *Product catalogue* (S-band transmitter, S-band antenna, structures), 2022, and *S-band transceiver* (web page, accessed November 2026) (representative examples). [https://endurosat.com/products/s-band-transceiver](https://endurosat.com/products/s-band-transceiver)
29. ISISPACE, *3-Unit CubeSat structure* (web page), accessed November 2026 (representative example). [https://www.isispace.nl/?p=2271](https://www.isispace.nl/?p=2271)
30. GomSpace, *NanoCom AX100* (datasheet rev. 3.3), GomSpace ApS, 2016 (representative example). [https://gomspace.com/UserFiles/Subsystems/datasheet/gs-ds-nanocom-ax100-33.pdf](https://gomspace.com/UserFiles/Subsystems/datasheet/gs-ds-nanocom-ax100-33.pdf)
31. ISISPACE, *High data-rate S-band transmitter* (ISIS-TXS-DSH-0001, issue 2.0), 2020 (representative example). [https://www.isispace.nl/wp-content/uploads/2021/01/ISIS-TXS-DSH-0001-S_Band_Transmitter_Datasheet-02_00.pdf](https://www.isispace.nl/wp-content/uploads/2021/01/ISIS-TXS-DSH-0001-S_Band_Transmitter_Datasheet-02_00.pdf)
32. Simera Sense, *MultiScape100 CIS* (product page: 4.75 m GSD and 19.4 km swath at 500 km, 95 mm aperture, 1.26 kg, 7.0 W imaging, 3.25 W idle), accessed November 2026 (representative example). [https://simera-sense.com/products/multiscape100/](https://simera-sense.com/products/multiscape100/)
33. AAC Clyde Space, *PULSAR-HSTX S-band transmitter* (datasheet, released 6 June 2023: 24–30 dBm, < 5 W DC, < 100 g, up to 8 Mbit/s on the 2.2–2.3 GHz model) (representative example). [https://www.aac-clyde.space/wp-content/uploads/2023/08/Pulsar-HSTX-Datasheet.pdf](https://www.aac-clyde.space/wp-content/uploads/2023/08/Pulsar-HSTX-Datasheet.pdf)
34. CubeSpace, *ADCS sensors* (CubeStar miniature star tracker: 47 g, 0.165 W average, 0.02° cross-axis and 0.06° roll accuracy, 3σ), 2023 (representative example). [https://www.cubesatshop.com/wp-content/uploads/2023/06/CubeSpace-SENSORS-2023.pdf](https://www.cubesatshop.com/wp-content/uploads/2023/06/CubeSpace-SENSORS-2023.pdf)
35. AAC Clyde Space, *MM200 magnetometer* (datasheet, released 15 November 2021: 12 g flanged, ±800 µT, 1.18 nT/√Hz, 0.5–10 mA, I²C) (representative example). [https://www.aac-clyde.space/wp-content/uploads/2021/11/MM200.pdf](https://www.aac-clyde.space/wp-content/uploads/2021/11/MM200.pdf)
36. GomSpace, *NanoMind A3200* (datasheet DS 1006901, rev. 2.0), GomSpace A/S, 2025 (representative example). [https://gomspace.com/wp-content/uploads/2025/09/gs-ds-nanomind-a3200_1006901-2.0.pdf](https://gomspace.com/wp-content/uploads/2025/09/gs-ds-nanomind-a3200_1006901-2.0.pdf)
