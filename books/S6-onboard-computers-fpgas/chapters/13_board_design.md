# Chapter 13 — Board design for space

The earlier chapters chose a processor, memories, buses and a clock, and showed how each survives radiation. This chapter puts them on a printed circuit board that can be built, survives launch and vacuum, stays within its temperature and electrical ratings for three years, and passes a design review. The subject is the craft between the block diagram and the hardware: which grade of part to buy and how to justify a commercial one, how far below its ratings to run each part, how heat leaves the processor, how the board is laid up, grounded and assembled, and what number a reliability prediction gives and how far to trust it.

Three worked examples carry the chapter, all on EOSAT-1's OBC board. The first computes the GR712RC's junction temperature from the board temperatures the thermal model and the limits define. The second derates the board's power path on the 28.8 V battery bus, against the European and NASA rules side by side. The third sums a parts-count failure rate from MIL-HDBK-217F and feeds it into the redundancy model of Chapter 2. On the way it measures, in all three OBC modes, the heat-dissipation telemetry that Chapter 4 found to be seven times the board's power.

Volume D4, *Product Assurance and Reliability*, teaches parts selection, derating and reliability prediction as general methods, with examples across EOSAT-1. This chapter applies them to one board and adds what is particular to a computer: a 240-pin ceramic processor, a point-of-load supply chain and memory parts whose densities the 1991 handbook never saw.

## Learning objectives

By the end of this chapter, you will be able to:

1. Select EEE parts by quality level and radiation data, and justify a commercial part with screening and testing.
2. Apply derating rules to voltage, current, power and junction temperature, and compute a junction temperature from the board temperature.
3. Apply PCB design rules for space (stack-up, vias, thermal paths, conformal coating) and the workmanship standards for assembly.
4. Design grounding, filtering and shielding for electromagnetic compatibility and internal charging.
5. Estimate board reliability by parts count and state the method's limits.

---

## 13.1 EEE parts: classes, screening and commercial parts

### 13.1.1 Quality levels

An electrical, electronic or electromechanical (EEE) part bought for space comes with a quality level that says how it was made, screened and qualified. In the NASA system, EEE-INST-002 defines three levels: Level 1 for the highest reliability and longest missions, Level 2 for missions of moderate length and risk, Level 3 for short, low-cost missions that accept more risk, each with its screening and qualification requirements and its derating rules [EEE-INST-002]. NASA-STD-8739.10 sets the parts assurance requirements around those levels for NASA programmes [NASA-STD-8739.10]. The European system works through ESCC qualified parts and the ECSS-Q-ST-60 series, of which ECSS-Q-ST-60-15C covers radiation hardness assurance [ECSS-Q-ST-60-15C-R1]. Volume D4 sets EOSAT-1's parts policy: Level 2 for the OBC, the power distribution and the battery protection, Level 3 with upscreening elsewhere (D4 extension X5).

The levels map onto procurement grades that the reliability handbooks also use. Military and space microcircuits are procured to MIL-PRF-38535 classes (Class S or V for space, Class B or Q for military) with screening that includes burn-in, temperature cycling and hermeticity tests; commercial parts are screened by their makers to their own internal standards. The MIL-HDBK-217F quality factor $\pi_Q$ expresses the consequence for predicted failure rate: for microcircuits it is 0.25 for Class S, 1.0 for Class B and 10 for commercial parts or parts of unknown screening [MIL-HDBK-217F]. A factor of 40 between a Class S and a commercial part of the same type is the handbook's view of what screening buys.

### 13.1.2 Commercial parts on a small spacecraft

A small mission uses commercial parts because the space-grade equivalent does not exist at the needed density, costs one or two orders of magnitude more, or has a lead time longer than the programme. A 1 Gbit SDRAM is the clearest case on EOSAT-1's board. The decision is made part by part, ranked by how badly a failure would hurt and how well the architecture tolerates it. Dugan's NASA guidance for small missions sets out this risk-based approach: classify each part by its criticality and by the evidence available for it, and spend the screening and test budget where a failure ends the mission [Dugan-EEE-SmallSat].

Applied to EOSAT-1's OBC, the ranking is:

- **Processor and boot PROM: space grade.** A processor failure ends the unit, and the boot PROM is the one memory the OBC cannot recover from if it fails. The GR712RC's flight model is specified over a case temperature of −55 °C to +125 °C, tested to 300 krad(Si) and immune to latch-up to the highest LET tested [GR712RC-DS] [Sturesson-2011].
- **SDRAM and flash: commercial, upscreened and radiation tested.** Upsets are corrected by EDAC and scrubbing (Chapters 5 and 8), and the cold-redundant second OBC covers a permanent failure; the residual risks are latch-up, which the protection circuits of Chapter 8 handle, and total dose, which needs lot test data (Chapter 14).
- **Transceivers, regulators, oscillator: rad-tolerant where available, otherwise commercial with test data.** Each sits in the path of every function, so the radiation data review of R-OBC-05 (Chapter 1) concentrates on them.
- **Passives: established-reliability or MIL-specification grades.** They are cheap in any grade, and Section 13.6 shows that their number makes them the largest contributor to the predicted failure rate.

### 13.1.3 Screening and testing a commercial part

Upscreening subjects a commercial part to the screens a space-grade part would have had: external visual inspection, temperature cycling, burn-in with electrical tests before and after, and for plastic parts an acoustic microscopy check for delamination. EEE-INST-002 gives the screening flows for each part type and level [EEE-INST-002]. The radiation side follows ECSS-Q-ST-60-15C: identify the parts sensitive to total dose, displacement damage and single-event effects, obtain data from the same wafer lot where the part's behaviour depends on the lot, and test where no data exist [ECSS-Q-ST-60-15C-R1]. Chapter 14 sizes those tests.

Two cautions apply to every commercial part. A manufacturer can change the die, the process or the package without notice, so test data from one date code may not describe the next; buying the whole flight and spare quantity from one lot, and keeping samples, is the usual answer. And a commercial part's data sheet guarantees performance only over its stated temperature range, typically −40 °C to +85 °C for industrial grades; that range becomes the board's rating unless the part is characterised beyond it (Section 13.3.3).

## 13.2 Derating

### 13.2.1 The rules

Derating means operating every part below its ratings by a stated fraction, at the worst operating point the design can reach. It lowers the failure rate, leaves margin for transients and drift, and absorbs the degradation that radiation and ageing cause over the mission. Two standards define the fractions. ECSS-Q-ST-30-11C Rev.2 sets load ratios by part family [ECSS-Q-ST-30-11C-R2]; EEE-INST-002 sets derating factors in its Table 4 [EEE-INST-002]. D4 Chapter 10 tabulates both for the families an EOSAT-1 board uses; the ones this chapter needs are:

- **Ceramic capacitors.** Voltage (DC plus AC peak) at most 60 % of rated up to a case temperature of 85 °C in ECSS, falling to 40 % at 110 °C; factor 0.60 in EEE-INST-002, which also asks low-voltage applications of some styles to use parts rated at least 100 V.
- **Transistors (FETs).** Drain-source voltage 80 % (ECSS) or 75 % (EEE-INST-002); drain current 75 %; junction temperature at most 110 °C or 40 °C below the rated maximum, whichever is lower (ECSS).
- **Microcircuits.** Supply voltage within the maximum recommended value (ECSS); supply voltage at 0.9 (digital) or 0.8 (linear) of the rating (EEE-INST-002); junction temperature at most 110 °C or 40 °C below the maximum.
- **Chip resistors.** Power 50 % up to 85 °C case in ECSS, 60 % up to 70 °C in EEE-INST-002, both falling to zero at higher temperature.

Where the standards disagree the project picks one and applies it consistently. EOSAT-1 is a European-style project, and this chapter treats ECSS-Q-ST-30-11C as governing, with EEE-INST-002 as a second opinion that flags the parts worth a closer look.

### 13.2.2 The worst operating point

The electrical worst case comes from the battery. EOSAT-1's bus runs from 24.0 V with the battery empty to 33.6 V full, 28.8 V nominal (`eps.yaml`), and the ground monitors flag over-voltage at 34.0 V (`mcs/limits.yaml`, parameter 0x0105). Following D4, every part on the bus is derated at 34.0 V, the highest voltage any configuration file defines. The thermal worst case comes from the board temperature limits: yellow-high +60 °C, red-high +70 °C (`mcs/limits.yaml`, 0x0406), with the on-board FDIR sending the OBC to safe mode above +65 °C (`fdir.yaml`). This chapter checks thermal derating at the red-high limit, the highest board temperature at which the OBC is still expected to work.

### 13.2.3 The OBC power path

The OBC draws its power from the unswitchable `obc` line of the power distribution unit (`eps.yaml`, manual 04 §2.1) and converts it on the board to the GR712RC's two supplies: 3.3 V for input and output, 1.8 V for the core [GR712RC-DS]. A typical chain is an input filter and protection, a buck converter from the bus to 3.3 V, and a second regulator from 3.3 V to 1.8 V. Chapter 8 adds latch-up protection: per-part branches with fast current trips for the commercial memories, below a rail-level switch.

The second regulator is a design choice with consequences for the whole board. A linear regulator (LDO) is simple, quiet and has no switching node; it also dissipates the full voltage drop times the core current. Worked example 13.1 shows what that does to EOSAT-1's power budget.

> **Worked example 13.1. Derating the OBC power path.**
>
> **Inputs.** Bus 24.0 to 33.6 V, derating voltage 34.0 V (`eps.yaml`, `mcs/limits.yaml`); board allocation 3 W (`tcs.yaml default_dissipation_w.obc`; `eps.yaml obc_power_w` 6.0 W = OBC 3 W + PDU 3 W). GR712RC: core 15 mW/MHz maximum with one core active plus 50 mW static, so 1.25 W at 80 MHz; VDD 1.65 to 1.95 V recommended, 2.4 V absolute maximum; VDDIO 3.0 to 3.6 V recommended, 4.2 V absolute maximum [GR712RC-DS]. Assumed design: buck converter 85 % efficient with a 60 V input rating; core regulator rated 1.5 A; other 3.3 V loads (processor I/O 0.25 W, memories and transceivers 0.40 W); 3.3 V regulation ±3 %, 1.8 V ±2 %; rail switch P-MOSFET 20 V / 5 A tripping at twice the nominal rail current; 20 mΩ, 0.25 W sense resistor; regulator junction-to-board resistance 30 K/W; ceramic capacitors 63 V on the bus and 6.3 V on the 3.3 V rail [ASSUMPTION: a representative design with generic ratings, no specific parts named].
>
> **Method.** Compute the core current and the regulator losses for an LDO and for a second buck, the board input power for each, and the stress ratio applied/rated of each part parameter, compared with the ECSS and EEE-INST-002 limits (`analysis/ch13_derating.py`).
>
> **Result.** Core current 1.25 W / 1.8 V = 0.694 A. With an LDO the regulator dissipates (3.3 − 1.8) × 0.694 = 1.04 W, conversion losses total 1.56 W and the board draws 3.46 W from the bus, 0.46 W over its 3 W allocation. With a buck for the core the losses fall to 0.59 W and the board draws 2.49 W, leaving 0.51 W. The LDO's junction would reach 101.3 °C at a +70 °C board, 8.8 K inside the 110 °C limit; the power budget rules it out. EOSAT-1's OBC therefore uses a switching regulator for the core [EXTENSION, recorded in `analysis/EXTENSIONS_ch13.md`]. Table 13.1 lists the stress ratios.
>
> **Sanity check.** The board figures bracket the configuration's 3 W from both sides with plausible efficiencies, and the processor alone (1.25 W core plus 0.25 W I/O) is the product page's 1.5 W at 80 MHz [GR712RC], so the core estimate is consistent with the manufacturer's own number. Reversing the capacitor result: a 63 V part derated to 60 % allows 37.8 V, above 34.0 V; a 50 V part allows 30.0 V and fails at full charge, as D4 Chapter 10 found for the power distribution unit. Figure 13.1 shows the stress ratios against both sets of limits.

**Table 13.1** — Stress ratios on the OBC power path at the 34.0 V derating voltage and a +70 °C board (`analysis/ch13_derating.py`). "n/a": the standard sets no limit of that form for the parameter.

| Part and parameter | Applied | Rated | Stress | ECSS-Q-ST-30-11C | EEE-INST-002 |
|---|---|---|---|---|---|
| Bus input capacitor 63 V, DC voltage | 34.0 V | 63 V | 0.54 | ≤ 0.60, passes | ≤ 0.60, passes |
| Bus input capacitor 50 V, DC voltage | 34.0 V | 50 V | 0.68 | fails | fails |
| Buck converter 60 V, input voltage | 34.0 V | 60 V | 0.57 | within max. recommended | ≤ 0.80, passes |
| Buck converter 40 V, input voltage | 34.0 V | 40 V | 0.85 | within max. recommended | ≤ 0.80, fails |
| GR712RC VDDIO (3.3 V + 3 %) | 3.40 V | 3.6 V rec. | 0.94 | within max. recommended | n/a |
| GR712RC VDDIO (3.3 V + 3 %) | 3.40 V | 4.2 V abs. | 0.81 | n/a | ≤ 0.90, passes |
| GR712RC VDD (1.8 V + 2 %) | 1.84 V | 1.95 V rec. | 0.94 | within max. recommended | n/a |
| GR712RC VDD (1.8 V + 2 %) | 1.84 V | 2.4 V abs. | 0.77 | n/a | ≤ 0.90, passes |
| Core regulator, output current | 0.694 A | 1.5 A | 0.46 | ≤ 0.80, passes | ≤ 0.80, passes |
| Rail switch P-MOSFET, $V_{DS}$ | 3.40 V | 20 V | 0.17 | ≤ 0.80, passes | ≤ 0.75, passes |
| Rail switch P-MOSFET, $I_D$ at trip | 1.29 A | 5 A | 0.26 | ≤ 0.75, passes | ≤ 0.75, passes |
| Sense resistor 20 mΩ, power at trip | 0.033 W | 0.25 W | 0.13 | ≤ 0.50, passes | ≤ 0.60, passes |
| Decoupling capacitor 6.3 V on 3.3 V | 3.40 V | 6.3 V | 0.54 | ≤ 0.60, passes | low-voltage rule asks for ≥ 100 V rating |

*[Source: rules as tabulated in D4 Chapter 10 from [ECSS-Q-ST-30-11C-R2] and [EEE-INST-002]; GR712RC ratings from [GR712RC-DS]; design values assumed as stated in Worked example 13.1.]*

![Figure 13.1](figures/out/fig_S6_13_1_derating.png)

**Figure 13.1** — Stress ratios of Table 13.1 against the ECSS (bar) and EEE-INST-002 (cross) limits; red bars fail at least one standard (`figures/scripts/fig_S6_13_1_derating.py`).

Three results deserve a comment. The 40 V buck converter passes ECSS, which asks only that the input stay within the maximum recommended operating voltage, and fails EEE-INST-002's 0.8 factor. A converter that is routinely run at 85 % of its absolute rating has little room for the bus transients that a load switching on the same line produces, so the 60 V part is the better choice under either standard. The supply rails of the GR712RC sit at 94 % of their maximum recommended values once regulator tolerance is included; that is normal for a digital supply, which must stay within a narrow band, and it puts the burden on the regulator's accuracy over temperature and dose. And the decoupling capacitors pass ECSS but meet an EEE-INST-002 rule written for older capacitor styles, which would ask for a 100 V rating on a 3.3 V rail; for small, high-value multilayer capacitors that rule cannot be met and a project under EEE-INST-002 records a deviation.

## 13.3 Thermal design of the board

### 13.3.1 From structure to board to junction

A board in vacuum loses heat only by conduction through its mounting and by radiation from its surfaces. A component's junction temperature is the sum of the temperature of whatever its heat finally reaches and the drops along the path:

$$T_j = T_s + \frac{P_{\mathrm{board}}}{G_{bs}} + P\left(\theta_{cb} + \theta_{jc}\right)$$

where $T_s$ is the structure temperature, $P_{\mathrm{board}}$ the board's total dissipation, $G_{bs}$ the board-to-structure conductance, $P$ the part's own dissipation, $\theta_{cb}$ the case-to-board thermal resistance and $\theta_{jc}$ the junction-to-case resistance from the data sheet. The board term is shared by every part on the board; the last term is the part's own. Figure 13.2 draws the network.

ECSS-Q-ST-30-11C defines junction temperature as the highest measured or predicted temperature at the junction, and accepts the case temperature plus $\theta_{jc}$ times the actual power as the prediction [ECSS-Q-ST-30-11C-R2], which is exactly the last step of the network. The steps before it are the thermal designer's: the board temperature comes from the spacecraft's thermal model, which volume S2, *Spacecraft Thermal Control*, owns.

In EOSAT-1's thermal network the OBC node represents the avionics stack: 0.35 kg with a heat capacity of 900 J/(kg·K), coupled to the structure by 0.6 W/K (`tcs.yaml`). With 3 W dissipated the node sits $3/0.6$ = 5.0 K above the structure in steady state, with a time constant of $0.35 \times 900/0.6$ = 525 s, about a tenth of an orbit; the stack follows the orbit-average structure temperature and smooths its swings. An explicit time integration of the node equation over ten time constants gives the same 5.0 K, which checks the closed form.

The 5.0 K is only as good as the 0.6 W/K, and the configuration gives that value without a joint design or a test behind it.

> **S6-DR-23. The 5.0 K rise of the avionics stack rests on a conductance that published measurements of spacer-mounted boards do not support.** *Finding:* `tcs.yaml` couples the stack to the structure by 0.6 W/K. EOSAT-1's boards are mounted on standoffs at their four corners (S1 Chapter 6; S2 Chapter 5, §5.5.3), and S2 shows that 0.6 W/K needs four to five boards in parallel, each with handbook joints of 0.26 W/K per screw [NASA-SOA-THERMAL, Table 7-6]. Measurements on stacks of this kind are far lower. A vacuum test of a two-board stack at TU Delft gave about 0.04 W/K for the spacers and connector together, 0.0125 W/K per spacer in the reduced model [PATADIA]. The thermal model of the MinXSS-1 3U CubeSat, correlated to its thermal balance test and to flight, has 0.05 W/K from the board carrier to the structure plate and 0.011 W/K through a board-to-board connector [MINXSS-TB]. The configured value is 12 times the 0.05 W/K figure and 48 times the per-spacer figure. *Analysis:* with 3 W and conduction only, the rise is $3/G$: 5 K at 0.6 W/K, 10 K at 0.3 W/K and 60 K at 0.05 W/K, with time constants of 525 s, 1 050 s and 6 300 s (`analysis/ch13_junction_temp.py`). Carried into Worked example 13.2 with the structure temperature unchanged, the predicted hot board moves from +33 °C to +38 °C or +88 °C, and at +88 °C the pad-and-vias processor reaches 106 °C, 4 K inside its derated limit, on a board above its +70 °C red limit and its +85 °C rating. The low end overstates the rise, because radiation from the boards, which a single conductor leaves out, carries a growing share as the conduction falls; it still shows that the conclusion "the rise is small" depends on the joint. *Options:* (a) measure it: a thermal balance test of the engineering-model stack in vacuum, with a known heater power on one board and thermocouples on that board and on the frame, gives the conductance as power over temperature difference, and V1 can run it as part of the thermal-vacuum campaign; (b) design the joint to the configured value, with a conduction path that is drawn and analysed (a strap or a clamped frame from the hot board to the structure) and then tested; (c) carry a range in the analysis, 0.05 to 0.6 W/K, until one of the first two closes it. Option (a) is the baseline. The configuration keeps 0.6 W/K by the author's ruling, so every temperature in this chapter is conditional on it. *Owner:* S2, *Spacecraft Thermal Control*, with V1 for the test; the series' thermal tools warn on this value and default new designs to the measured range.

The case-to-board resistance is the term the board designer controls. A ceramic quad flat package of 240 pins rests on its leads; the leads conduct well but are long and thin, and in vacuum the gap under the body conducts almost nothing. Three designs bracket the possibilities [ASSUMPTION: values representative of each technique, to be replaced by data-sheet figures]: leads only, about 20 K/W; a thermally conductive pad or underfill under the body onto a copper area stitched with vias to internal planes, about 8 K/W; a dedicated thermal strap from the package lid to the frame, about 3 K/W.

> **Worked example 13.2. Junction temperature of the GR712RC.**
>
> **Inputs.** Processor dissipation 1.5 W at 80 MHz [GR712RC], bracketed by 1.08 W typical and 1.5 W maximum from the data sheet's per-megahertz core figures plus 0.25 W of I/O [GR712RC-DS] [ASSUMPTION: I/O power]. $\theta_{jc}$ = 4 K/W; maximum junction temperature 150 °C; case rating −55 °C to +125 °C [GR712RC-DS]. $\theta_{cb}$ = 3, 8 or 20 K/W [ASSUMPTION, above]. Board temperatures: +33 °C predicted hot (the simulator network's prediction used by V1 [ASSUMPTION V1-X06]), +43 °C protoflight test hot (GEVS +10 K, computed with `tools/testlevels`), +60 °C yellow-high, +65 °C FDIR trip, +70 °C red-high. Derated limit $\min(110, 150 - 40)$ = 110 °C in both standards [ECSS-Q-ST-30-11C-R2] [EEE-INST-002].
>
> **Method.** $T_j = T_b + P(\theta_{jc} + \theta_{cb})$ for each board temperature and each design; the largest junction-to-board resistance that keeps $T_j$ at the limit is $(110 - T_b)/P$ (`analysis/ch13_junction_temp.py`).
>
> **Result.** Table 13.2. At the red-high limit the leads-only design reaches 106.0 °C, 4.0 K inside the limit; the pad-and-vias design reaches 88.0 °C (22.0 K margin); the strap 80.5 °C. The largest allowable junction-to-board resistance is 26.7 K/W at +70 °C and 51.3 K/W at the predicted hot case. A leads-only design reaches the derated limit at a board temperature of 74.0 °C; a pad-and-vias design at 92.0 °C. The case stays below its +125 °C rating by at least 25.0 K in every case.
>
> **Sanity check.** Limiting case $\theta_{cb}$ = 0: $T_j = 70 + 1.5 \times 4$ = 76.0 °C at red-high, the lowest any mounting can achieve, below every row of the table as it must be. Units: K/W × W = K. D4 Chapter 10 found 90 °C at +60 °C with a lumped 20 K/W junction-to-unit resistance, which lies between the pad-and-vias (78.0 °C) and leads-only (96.0 °C) rows at +60 °C.

**Table 13.2** — GR712RC junction temperature (°C) and margin to the 110 °C derated limit (K), by board temperature and case-to-board design, at 1.5 W (`analysis/ch13_junction_temp.py`).

| Board temperature | Strap, 3 K/W | Pad and vias, 8 K/W | Leads only, 20 K/W | Largest $\theta_{jb}$ (K/W) |
|---|---|---|---|---|
| +33 °C predicted hot | 43.5 (66.5) | 51.0 (59.0) | 69.0 (41.0) | 51.3 |
| +43 °C protoflight hot | 53.5 (56.5) | 61.0 (49.0) | 79.0 (31.0) | 44.7 |
| +60 °C yellow-high | 70.5 (39.5) | 78.0 (32.0) | 96.0 (14.0) | 33.3 |
| +65 °C FDIR trip | 75.5 (34.5) | 83.0 (27.0) | 101.0 (9.0) | 30.0 |
| +70 °C red-high | 80.5 (29.5) | 88.0 (22.0) | 106.0 (4.0) | 26.7 |

![Figure 13.2](figures/out/fig_S6_13_2_thermal_path.png)

**Figure 13.2** — Left: the thermal path from structure to the GR712RC junction as a resistor network. Right: junction temperature against board temperature for three case-to-board designs, with the 110 °C derated limit and EOSAT-1's temperature marks (`figures/scripts/fig_S6_13_2_thermal_path.py`, data from `analysis/results_ch13_junction.json`).

The design choice follows. A leads-only processor passes at every temperature the OBC is meant to work at, but by 4 K at the red limit, a margin smaller than the uncertainty of a pre-test thermal model. The pad-and-vias design gives 22 K for the cost of a thermal pad and a via field, and is EOSAT-1's baseline. The strap adds mass and an assembly step for 7.5 K more and is not needed.

### 13.3.2 EOSAT-1's avionics stack and what the telemetry says

The OBC shares the avionics stack with the power distribution electronics; the thermal network splits the `obc` power line's 6 W equally between the OBC node and the structure (`tcs.yaml dissipation.obc`: "OBC 3 W + PDU/EPS housekeeping 3 W"). The 3 W board allocation is consistent with Worked example 13.1's 2.49 W estimate with a switching core regulator.

The OBDH model in the simulator reports a different number. Parameter 0x031F, the OBC's heat dissipation, is computed in `obdh_basic.py` as 12 W plus 2 W per 10 % of CPU load plus a mode term of 3 W (NOMINAL), 0.5 W (SAFE) or 6 W (EMERGENCY). With the configured 35 % baseline load this gives 22.0 W in NOMINAL, 17.5 W in SAFE and 29.0 W in EMERGENCY. Running the full simulator headless for 300 s in each mode gives means of 22.05, 17.51 and 28.98 W (`analysis/ch13_heat_telemetry.py`), so the formula is what the console shows. The thermal network does not read this parameter, so no temperature in the simulator is wrong; the telemetry is.

Chapter 4 raised this as design-review finding S6-DR-04 from a reading of the code; the measurement here confirms it in all three modes and supplies the board figures for its recommended fix. A 22 W OBC would by itself consume three quarters of the spacecraft's 28.8 W nominal load (`eps.yaml`), so anyone who derives an OBC power from 0x031F gets a budget that cannot close. And a thermal analysis that took the parameter as its input would overpredict the stack temperature by tens of kelvin. Rescaled to Worked example 13.1, a model of the form 1.5 W plus a CPU-proportional term of about 1 W at full load plus a mode term of a few tenths of a watt would read about 2.9 W in NOMINAL, in line with the 3 W allocation.

### 13.3.3 The board's temperature rating

R-OBC-06 of Chapter 1 asks the OBC to work over a board range of −20 °C to +70 °C. The GR712RC is rated −55 °C to +125 °C at its case [GR712RC-DS], and the processor is not the limit at either end. The limiting parts are the industrial-grade commercial ones: memories, the oscillator, transceivers and regulators, typically specified −40 °C to +85 °C. This chapter therefore proposes an OBC unit rating of −40 °C to +85 °C board temperature [EXTENSION, `analysis/EXTENSIONS_ch13.md`], which answers V1's request to confirm the +85 °C hot rating its protoflight thermal-vacuum margins assume. Against the protoflight test range of −22.6 °C to +43.0 °C (Chapter 14) the rating leaves 17.4 K at the cold end and 42.0 K at the hot end. A part rated to +85 °C ambient on a board at the +70 °C red limit runs within its rating only if its own rise is below 15 K, which every low-power part on the board meets and which the review checklist of Section 13.7 asks the designer to show part by part. Volume S2 owns the related system-level finding that the ground red-high limit sits close to commercial part ratings.

## 13.4 PCB design rules and assembly workmanship

### 13.4.1 The stack-up

EOSAT-1's OBC is an 8-layer board in the PC/104-style avionics stack [EXTENSION E10], held at its four corner holes on the standoffs of the stack, the mounting S1 analyses for vibration (S1 Chapter 6) and S2 for conduction (S2 Chapter 5). Eight layers give the processor's memory bus room to route with controlled impedance and matched lengths, and give the board solid reference planes for every signal layer. Figure 13.3 shows a stack-up that meets those aims [ASSUMPTION: layer assignment and thicknesses are a representative design].

![Figure 13.3](figures/out/fig_S6_13_3_stackup.png)

**Figure 13.3** — Cross section of an 8-layer OBC stack-up: signal layers each next to a solid ground plane, a split 3.3 V / 1.8 V power plane, a heavier ground plane that carries heat to the four corner mounting pads, and thermal vias under the processor. Drawn for this book (`figures/scripts/fig_S6_13_3_stackup.py`).

The principles behind the choices:

- **Every signal layer has an adjacent solid plane.** The return current of a fast edge flows in the plane directly under its trace; a gap in that plane forces the return around it, which radiates and couples into neighbours. SDRAM address and data lines at 80 MHz are the fastest signals on the board and run on L3 between two ground planes.
- **Power planes are close to ground planes.** The capacitance between them supplies the first nanoseconds of the processor's switching current, before the decoupling capacitors respond.
- **Heat leaves through copper.** A heavier ground plane (L7 here, 70 µm) carries heat sideways to the four corner mounting pads, where the board bears on the stack's standoffs, and a smaller share leaves through the stack connector; the via field under the processor carries its heat down into the planes, which is what makes the 8 K/W case-to-board design of Section 13.3.1 possible. Corner standoffs are a long and narrow path, which is the subject of finding S6-DR-23. Boards held along their edges by wedge locks in a card cage conduct far better and are a different mechanical design, which EOSAT-1 does not use.
- **The design is symmetrical about its centre.** A board with copper weights balanced above and below its middle bows less in reflow and in thermal cycling, which protects the solder joints of large packages.

### 13.4.2 Design rules for space boards

ECSS-Q-ST-70-12C Rev.1 collects the design rules a space PCB must meet: track width and spacing for the voltages and currents carried, annular rings and via geometry, plating thicknesses, thermal relief, rules for buried and blind vias, and the design of thermal paths [ECSS-Q-ST-70-12C-R1]. Its purpose is to keep the board within the range of features that the qualified manufacturer can make reliably and that survive thermal cycling. Some of its rules matter early in a design. Microvias and high-density interconnect features shrink the board but may need a manufacturer qualified for them, which narrows the supplier list. And the plated through-hole is the board's weakest point in thermal cycling: copper and glass-epoxy expand at different rates through the board's thickness, the barrel is stretched on every cycle, and a thin or poorly plated barrel cracks. Plating thickness rules and limits on board thickness relative to hole diameter exist for this reason.

### 13.4.3 Assembly and workmanship

ECSS-Q-ST-70-61C sets the requirements for high-reliability assembly of surface-mount and through-hole parts: process qualification, solder alloys and fluxes, inspection criteria, rework limits [ECSS-Q-ST-70-61C]. NASA-STD-8739.6B is the NASA counterpart that invokes the workmanship standards for a NASA programme [NASA-STD-8739.6B]. Three items are particular to an OBC:

- **The ceramic processor package.** A large ceramic quad flat package on a glass-epoxy board sees a mismatch of thermal expansion at every joint; the long gull-wing leads absorb it, which is one reason this package type is used for space processors. Lead forming, coplanarity and the solder fillet are inspection points.
- **Ball-grid arrays.** Many commercial memories come only in ball-grid packages, whose joints cannot be inspected by eye. X-ray inspection and, where the process requires, underfill are the workmanship measures.
- **Conformal coating.** A coating protects against contamination and stops loose conductive debris from bridging fine-pitch leads, which matters in microgravity. It also changes the board's thermal and outgassing properties and must be compatible with rework.

Workmanship faults are not in a parts-count prediction (Section 13.6), and the vibration and thermal tests of Chapter 14 exist largely to find them.

## 13.5 EMC, grounding and internal charging

### 13.5.1 Electromagnetic compatibility

ECSS-E-ST-20-07C Rev.2 sets the spacecraft's electromagnetic compatibility requirements: limits on conducted and radiated emissions, susceptibility levels a unit must tolerate, and the grounding and bonding rules that make the system work together [ECSS-E-ST-20-07C-R2]. For an OBC the requirements flow down into board design as follows.

**Conducted emissions on the power input.** The buck converter switches at a few hundred kilohertz to a few megahertz and draws its input current in pulses; without filtering, those pulses flow back onto the 28.8 V bus and into every other unit. An input filter (an inductor and capacitors, sometimes a common-mode choke) reduces them to the limit the spacecraft's EMC plan sets for the line.

**Radiated emissions and susceptibility.** The fast edges of the memory bus and the clock are the board's strongest radiators. Keeping their return paths continuous (Section 13.4.1), slowing edges where timing allows, and enclosing the stack in a conductive housing are the measures. The same measures protect the board from the S-band transmitter, which on EOSAT-1 sits a few tens of centimetres away.

**Interfaces.** CAN and RS-422 are differential, which rejects common-mode noise, and their transceivers tolerate a common-mode range of several volts. The harness shields are terminated at the connector shell to the chassis.

### 13.5.2 Grounding

A small spacecraft usually adopts a single-point or distributed-single-point ground for its power return, so that the return current of one unit does not flow through the structure and appear as noise in another. On the OBC board the digital ground planes form one reference, connected to the power return at one point, and the chassis is connected to the board's ground through the mounting hardware or through a defined bond. The CAN bus, which runs between every unit on the spacecraft, is where a grounding mistake shows first: a second connection between grounds through the CAN reference conductor forms a loop that picks up magnetic field from the power harness, and the differential receiver sees it as common-mode voltage. The bus tolerates several volts of common-mode voltage, and the grounding plan should still not rely on that tolerance.

On a stack of bought boards the bond through the mounting hardware is not the designer's to draw, because each board arrives with its own treatment of its mounting holes. Makers' option sheets offer three: the holes tied directly to the board's 0 V, tied through a resistor of some hundreds of kilohms or more in parallel with capacitors, or left unconnected, and the default differs from one product to the next. On conductive standoffs each directly tied board is a connection between the power return and the structure. One such board can serve as the single-point ground. Two make a loop through the structure in parallel with the stack's ground pins, and a stack in which every board is isolated leaves the structure floating until a deliberate bond is added. The hole tie is therefore an item on the order form and on the grounding diagram, and it is measured when the board arrives: resistance and capacitance from each mounting hole to 0 V, before the board meets a stack. Chapter 6 (§6.9.5) lists the classes, and V1 Chapter 8 gives the expected readings and the criterion for the assembled stack. For EOSAT-1's own OBC board this book proposes holes tied to 0 V through a resistor and capacitor, with the single hard bond made at the power distribution board [ASSUMPTION: a choice for the grounding diagram of Section 13.7, to be agreed with S3].

### 13.5.3 Internal charging

Energetic electrons in the outer belt pass through thin shielding and stop inside dielectrics and floating conductors. Charge accumulates until it leaks away through the material's conductivity or discharges in an arc that can upset or damage nearby circuits. NASA-HDBK-4002B gives the design guidelines: ground every conductor, leave no metal floating (unused connector pins, spare cable conductors, unconnected copper pours on a board), use dielectrics with enough conductivity to bleed charge, and provide enough shielding to bring the electron flux below levels at which charging is a hazard [NASA-HDBK-4002B]. EOSAT-1's polar orbit crosses the outer belt's horns at high latitude several times an orbit, so the rules apply.

For a board, the rules translate into layout checks: no copper island without a connection to ground or to a defined potential, unused inputs tied off through resistors rather than left open, and spare harness conductors grounded at one end. The physics of a floating conductor is that of a capacitor charged by a current: a conductor of capacitance $C$ collecting a current $I$ rises at $\mathrm{d}V/\mathrm{d}t = I/C$, while a bleed resistance $R$ to ground holds it at $V = IR$. Problem 13.5 works an example.

## 13.6 Reliability prediction and its limits

### 13.6.1 Parts count

A parts-count prediction sums a generic failure rate over the parts list:

$$\lambda_{\mathrm{board}} = \sum_i N_i\,\lambda_{g,i}\,\pi_{Q,i}$$

where $N_i$ is the number of parts of type $i$, $\lambda_{g,i}$ the type's generic failure rate in the intended environment and $\pi_{Q,i}$ its quality factor [MIL-HDBK-217F]. MIL-HDBK-217F Notice 2 tabulates $\lambda_g$ for each part type and each of its environments in its Appendix A; for a spacecraft in orbit the environment is "space, flight" ($S_F$), whose microcircuit rates in the tables equal the ground-benign ones, evaluated at the default junction temperature of 50 °C. Volume D4 Chapter 4 explains the method and its parts-stress counterpart.

> **Worked example 13.3. Parts-count reliability of one OBC.**
>
> **Inputs.** A representative parts list for one GR712RC OBC with the memories of E2 and E3, two CAN and one RS-422 transceiver, a TCXO, point-of-load conversion with a switching core regulator (Worked example 13.1), latch-up protection and supervision: 274 parts and about 2 600 reflow solder joints [ASSUMPTION: part counts for passives and joints estimated from comparable single-board computers]. Generic rates in the $S_F$ environment and quality factors from MIL-HDBK-217F Notice 2 Appendix A [MIL-HDBK-217F]: processor (MOS microprocessor, up to 32 bits) 0.19 per 10⁶ h with Class S $\pi_Q$ = 0.25; DRAM and PROM/flash (largest density listed, 256 kbit to 1 Mbit) 0.011 and 0.012, commercial $\pi_Q$ = 10, except the Class S boot PROM; linear MOS microcircuits 0.0095 to 0.033 by transistor count, Class B $\pi_Q$ = 1; ceramic chip capacitors 0.0017 and film chip resistors 0.0018 per part, MIL-specification $\pi_Q$ = 3.0; discrete FETs 0.049 and switching diodes 0.012, JANTXV $\pi_Q$ = 0.70; quartz crystal 0.016, non-MIL $\pi_Q$ = 2.1; rectangular connectors 0.025; surface-mount board 0.0025; reflow solder joints 3.5 × 10⁻⁵ each. Design life 3 years (series baseline) = 26 298 h.
>
> **Method.** Sum $N_i \lambda_{g,i} \pi_{Q,i}$ over the list; compute $R(t) = e^{-\lambda t}$ for one OBC, and the cold-standby pair of Chapter 2 with dormant factor $d$ = 0.1: $R = e^{-\lambda t}\left[1 + c\,(1 - e^{-d\lambda t})/d\right]$, with switch success $c$ = 1 and 0.99 (`analysis/ch13_parts_count.py`).
>
> **Result.** $\lambda$ = 2.528 per 10⁶ h = 2 528 FIT for one OBC board (MTBF 45.1 years). $R$(3 y) = 0.9357 for one unit; the cold pair reaches 0.99768 with a perfect switch and 0.99706 with $c$ = 0.99. Figure 13.4 ranks the contributors: ceramic capacitors 28.2 %, chip resistors 19.2 %, SDRAM 13.1 %, the oscillator's integrated circuit 6.7 %, the two flash memories 4.7 % each. The processor contributes 1.9 %.
>
> **Sanity check.** A Monte Carlo of 400 000 histories of the cold pair gives 0.99768 ± 0.00008, agreeing with the closed form. The same script with 1 500 FIT reproduces D4's cold-pair value of 0.99917 (D4 H2), which checks the formula against an independent volume. The result lies above both D4's planning value of 1 500 FIT and the 2 000 FIT assumed in Chapter 2, which lowers the cold pair's three-year reliability with $c$ = 0.99 from 0.99804 to 0.99706. The redundancy conclusions of Chapter 2 do not depend on the absolute rate, and requirement R-OBC-03 ($\ge$ 0.99 at three years) is still met.

![Figure 13.4](figures/out/fig_S6_13_4_parts_pareto.png)

**Figure 13.4** — The twelve largest contributors to the parts-count failure rate of one EOSAT-1 OBC board, MIL-HDBK-217F Notice 2, space-flight environment (`figures/scripts/fig_S6_13_4_parts_pareto.py`).

### 13.6.2 What the number means

The ranking is more useful than the total. Passives make up 47.5 % of the predicted rate because there are 236 of them, each with a small rate multiplied by the MIL-specification quality factor of 3.0. Buying established-reliability grades (factor 0.03 for level S) would cut the board's rate to 1 339 FIT; procuring the memories as Class B parts (factor 1 instead of 10) would cut it to 2 015 FIT. The processor, a Class S part, is already a small contributor. The prediction therefore points the parts budget at passive grades and memory screening, which is where Section 13.1.2's risk ranking sent it.

### 13.6.3 Limits of the method

The handbook's limits are well known, and D4 Chapter 4 discusses them in general. Four matter for this board.

- **The data are old.** Notice 2 dates from 1995. Its largest memory category is 1 Mbit; the board's SDRAM devices are 1 Gbit, a thousand times denser, and the handbook offers no rate for them. Using the largest listed category is a convention with no measurement behind it.
- **The rates are constant.** A parts-count prediction assumes exponential lifetimes, with no infant mortality and no wear-out. Burn-in and environmental testing address the first; the three-year design life is short enough that wear-out of electronics is not expected to dominate, although flash endurance (Chapter 5) is a wear-out mechanism the model does not include.
- **Radiation is not in it.** Total dose degradation and latch-up are separate analyses (Chapters 7, 8 and 14).
- **Design, workmanship and software faults are not in it.** Field data on small spacecraft show early failures dominated by such faults; D4 Chapter 4 compares EOSAT-1's predicted reliability with published CubeSat survival data and explains why the two differ.

The prediction is a tool for comparing designs and allocating effort, and it supplies the input the redundancy model of Chapter 2 asks for; it does not forecast how long EOSAT-1's OBC will last.

## 13.7 Design reviews for an OBC board

The ECSS project reviews that a unit passes through (preliminary design review, critical design review, qualification and acceptance reviews) ask for evidence that grows with the design's maturity; Chapter 10 mapped them onto a small mission's FPGA. Table 13.3 lists what an OBC board review should find, with the section of this chapter or this book that produces each item.

**Table 13.3** — Review checklist for the EOSAT-1 OBC board.

| Item | Preliminary design review | Critical design review | Where in S6 |
|---|---|---|---|
| Parts list with quality level and radiation data per part | draft, critical parts identified | complete, every part with a source of data | §13.1, Ch 7 |
| Derating analysis at 34.0 V and +70 °C | power path and processor | every part, by reference designator | §13.2, Table 13.1 |
| Junction temperatures of parts above 0.1 W | processor | all, with the as-designed $\theta_{cb}$ and a stated basis for the board-to-structure conductance (S6-DR-23) | §13.3, Table 13.2 |
| Board power budget against the 3 W allocation | estimate | from schematic, with regulator efficiencies | Worked example 13.1 |
| Stack-up, impedance and length-matching plan | proposed | as laid out, with manufacturer's confirmation | §13.4 |
| Manufacturing and assembly to ECSS-Q-ST-70-12C and -70-61C | supplier identified | process qualification status | §13.4 |
| EMC: input filter, grounding diagram with the hole tie of every board, harness shields | concept | analysis or EM test results; hole-to-0 V measurements | §13.5 |
| Internal charging: floating-metal check | rules stated | layout checked | §13.5.3 |
| Reliability prediction and FMEA | parts count | parts stress, FMEA with the unit's failure modes | §13.6, Ch 2, Ch 8 |
| Latch-up protection: thresholds and response times | concept | circuit analysis and test plan | Ch 8 |
| Memory map, watchdog contract, time hardware for S7 | draft | frozen, under configuration control | Ch 4, Ch 5, Ch 9, §14.6 |
| Verification plan with test levels | outline | complete, with pass criteria | Ch 14 |

A review is only as good as its reviewers' independence and the time they have to read the evidence. For a board this size, the most effective single review activity is a schematic walk-through in which someone who did not draw the schematic reads every net aloud against the parts' data sheets; it finds wrong pin assignments, missing pull-ups and supply sequencing errors that no analysis checks.

## Summary

EEE parts on EOSAT-1's OBC are chosen part by part by criticality: the GR712RC processor and boot PROM at space grade, the memories commercial with screening and lot radiation data, the passives at MIL-specification or better. Derated at the 34.0 V over-voltage limit and a +70 °C board, the power path passes ECSS-Q-ST-30-11C Rev.2 with a 63 V bus capacitor and a 60 V buck converter; a 50 V capacitor fails both standards and a 40 V converter fails EEE-INST-002. A linear core regulator would push the board to 3.46 W against its 3 W allocation, so the core supply is switched, and the board draws 2.49 W. The GR712RC's junction reaches 88.0 °C at the red-high board limit with a thermal pad and vias under the package, 22.0 K inside the 110 °C derated limit; with the leads alone the margin is 4.0 K. Those temperatures assume the configured 0.6 W/K between the stack and the structure, which puts the board 5.0 K above the structure; published measurements of boards on corner standoffs are near 0.05 W/K, where the same 3 W would give 60 K, so the joint has to be measured or designed before the thermal case is closed (S6-DR-23). The mounting-hole tie of every bought board is an order option and an incoming measurement, since two directly tied boards put the structure in the return path. A parts count to MIL-HDBK-217F gives 2 528 FIT for one board, and the cold-redundant pair reaches 0.99768 at three years with a perfect switch and 0.99706 with $c$ = 0.99, with passives contributing 47.5 % of the rate; the method's data are dated and exclude workmanship, design and radiation, so its value is in the ranking. The simulator's OBC heat-dissipation telemetry reads 22.0 W in NOMINAL against the 3 W the thermal model uses, which confirms finding S6-DR-04.

## Problems

**13.1** In Worked example 13.2 a copper heat spreader is added between the processor's case and the board, reducing $\theta_{cb}$ from 20 K/W to 12 K/W. What is the junction temperature at the +70 °C red-high limit, and the margin to 110 °C?

**13.2** A connector contact rated 3 A carries the OBC's input current. Using Worked example 13.1's 2.49 W board at the 24.0 V empty-battery voltage and an assumed 50 % current derating for contacts, what is the stress ratio, and does it pass?

**13.3** A plated via of 0.3 mm drill diameter, 25 µm plating and 1.6 mm length carries current from a plane to the processor's core supply. Take copper resistivity as 1.72 × 10⁻⁸ Ω·m. (a) What is its resistance? (b) How many vias in parallel keep the drop below 5 mV at the 0.694 A core current?

**13.4** A commercial 1 Gbit SDRAM is offered for EOSAT-1. List, in order, the screening and test steps you would ask for before flight, and state which of them uses the flight lot.

**13.5** A floating copper island of 50 pF on a board collects a deposited electron current of 0.1 pA (an illustrative problem value). (a) How long until it reaches 500 V? (b) What bleed resistance to ground holds it below 1 V?

**13.6** A ground loop between two units on the CAN harness encloses 0.02 m² near a power cable carrying a current that changes by 2 A in 1 µs. Assume the mutual inductance of the loop to the cable is 20 nH. What common-mode voltage appears in the loop during the change?

**13.7** Using the parts-count result, compute the cold-pair reliability at three years if the memories are bought as Class B parts (2 015 FIT) and with a perfect switch, and compare with the baseline 0.99768.

**13.8** Give four checklist items from Table 13.3 that a critical design review would reject as incomplete if presented at preliminary design review maturity, and say why each matters for the OBC.

### Answers

**13.1** $T_j$ = 70 + 1.5 × (4 + 12) = 94.0 °C; margin 16.0 K.

**13.2** Current 2.49 W / 24.0 V = 0.104 A; stress 0.104/3 = 0.035, far below 0.5; passes.

**13.3** (a) Barrel cross section $\pi[(0.15 + 0.025)^2 - 0.15^2]$ mm² = 0.0255 mm²; $R = 1.72\times10^{-8} \times 1.6\times10^{-3} / 2.55\times10^{-8}$ = 1.08 mΩ. (b) One via drops 0.75 mV at 0.694 A, so one via suffices for 5 mV; in practice several are used for current sharing and heat.

**13.4** External visual and data review; destructive physical analysis on samples of the flight lot; temperature cycling and burn-in with electrical tests before and after (all flight parts); total dose test on samples of the flight lot; heavy-ion and proton single-event test (latch-up, upsets, functional interrupts) on the same die revision, preferably the same lot; acoustic microscopy if plastic. The destructive analysis and the dose test use the flight lot.

**13.5** (a) $t = CV/I$ = 50 × 10⁻¹² × 500 / 10⁻¹³ = 2.5 × 10⁵ s, about 2.9 days. (b) $R = V/I$ = 1 / 10⁻¹³ = 10¹³ Ω; any practical bleed resistor (megohms) holds the island at microvolts.

**13.6** $V = M\,\mathrm{d}I/\mathrm{d}t$ = 20 × 10⁻⁹ × 2 / 10⁻⁶ = 0.04 V.

**13.7** 0.99851 with 2 015 FIT, against 0.99768 for the baseline.

**13.8** Any four of: derating by reference designator (a single overstressed part on the power path can disable the unit); junction temperatures with as-designed thermal resistances (the 4 K leads-only margin shows the result is design-dependent); the board power from the schematic (the core regulator choice moved it by 0.97 W); latch-up thresholds and response times from circuit analysis (Chapter 8 shows the EPS cannot detect a latch-up on the OBC line); the frozen memory map and watchdog contract (S7 builds on them); process qualification of the board manufacturer (thermal-cycling reliability of plated holes depends on it).
