# Chapter 7 — Power Amplifiers and the Transmit Chain

> **Recommended background.** ECSS-Q-ST-30-11C Rev.2, *Derating — EEE components* (the transistor and RF device sections); ECSS-E-ST-20C Rev.2, *Electrical and electronic* (power interfaces); ITU-R SM.329-13, *Unwanted emissions in the spurious domain*; CCSDS 401.0-B-32, the sections on spurious emissions and RF power; Chapter 7 of Yuen (ed.), *Deep Space Telecommunications Systems Engineering*. Chapter 4 of this book for the modulated waveforms and their spectra, and Chapter 3 for the EIRP chain. The thermal design of the node that carries the transmitter belongs to S2, *Spacecraft Thermal Control*, and the power system that feeds it to S3, *Spacecraft Power Systems*.

The power amplifier (PA) is the part of the radio where most of the energy goes and most of the heat comes from. On EOSAT-1 the transmit chain draws 11 W from the `ttc_tx` line to radiate 2.0 W of RF, so 9.0 W ends up as heat in a 0.30 kg node that is coupled to the structure through 0.8 W/K. The PA also shapes the signal: driven hard, it compresses and distorts the modulated waveform and spreads its spectrum into neighbouring channels; driven gently, it wastes power. This chapter treats the PA as the meeting point of the RF, power and thermal budgets and shows how to choose and verify its operating point.

## Learning outcomes

By the end of this chapter you will be able to:

1. Compare PA classes and semiconductor technologies by efficiency, linearity and thermal behaviour, and choose one for a small-spacecraft TT&C transmitter.
2. Use the 1 dB compression point, saturation, AM/AM and AM/PM characteristics to choose an operating point and output back-off for a given modulation.
3. Compute DC power, dissipation, node temperature and junction temperature for a PA operating point and apply a derating rule.
4. Specify harmonic and spurious suppression and size the output filter.
5. Specify PA control, telemetry and protection, and check that the RF, power and thermal books describe the same operating point.

---

## 7.1 What the PA must do

The PA takes the modulated signal from the exciter (the modulator and up-converter) at a few milliwatts and delivers the RF power the link budget assumes, into the feed network, across the frequency band and temperature range, for the life of the mission. Its requirements come from four directions.

From the link budget it takes the output power: EOSAT-1's budget is built at 2.0 W (33 dBm), the reference power `pa_ref_power_w` at which `eirp_dbw` is quoted; with the 3.0 dBi patch this is an EIRP of 6.0 dBW. From the modulation and the spectrum rules it takes the linearity: the output must stay inside the occupied bandwidth computed in Chapter 4 and below the out-of-band and spurious limits of ITU_SM1541 and ITU_SM329. From the power system it takes the DC budget and the power-interface rules of ECSS-E-ST-20 [ECSS_E20]: `eps.yaml` bills the line at 11 W when transmitting at the top rung and 5 W otherwise. And from the thermal system it takes the dissipation limit: whatever is not radiated must be conducted away from a node whose PA temperature telemetry (0x050F) has a yellow limit of 55 °C and a red limit of 65 °C (`mcs/limits.yaml`).

The EnduroSat S-band transceiver on which these numbers are modelled offers output power from 24 to 33 dBm in 1 dB steps, draws 1.2 W receiving and 11 W transmitting at 33 dBm, and uses GFSK modulation [ES_SBAND]. Its maximum output is the EOSAT-1 reference power, which makes 2.0 W the top of what the reference hardware can do.

## 7.2 Classes and technologies

### 7.2.1 Amplifier classes

The class of an amplifier describes how long its transistor conducts during each RF cycle. In class A it conducts for the whole cycle, biased at the middle of its range; the output is a faithful copy of the input, and the ideal drain efficiency (RF output over DC drawn by the output stage) is 50 % at full output, falling in proportion to output power:

$$\eta_A = \frac{1}{2}\,\frac{P_{out}}{P_{sat}}$$

In class B it conducts for half the cycle, and a push-pull pair or a tuned output network restores the full waveform; the ideal efficiency is $\pi/4 \approx 78.5$ % at full output and falls with the square root of output power:

$$\eta_B = \frac{\pi}{4}\sqrt{\frac{P_{out}}{P_{sat}}}$$

Class AB lies between, with a small quiescent current to reduce the crossover distortion of class B, and is the usual choice for linear solid-state power amplifiers (SSPAs). Classes C, D, E and F use the transistor as a switch or near-switch with shaped voltage and current waveforms; class E or F can approach 100 % in principle, but only at saturation, and they pass only the phase of the input signal. They suit constant-envelope modulations such as GMSK and GFSK, where nothing is lost by discarding amplitude.

Section 7.4.1 plots the two ideal laws against output back-off and marks EOSAT-1's operating points on them. Real amplifiers fall well below the ideal curves because of transistor knee voltage, matching-network losses and the power drawn by bias circuits and the driver stage.

### 7.2.2 Technologies

Three semiconductor technologies dominate S-band SSPAs. Gallium arsenide (GaAs) pseudomorphic HEMTs are mature, low-noise and well characterised in radiation, and cover the watt level comfortably. Gallium nitride (GaN) HEMTs operate at higher drain voltages and power densities and tolerate higher junction temperatures, which makes them attractive where heat is the constraint; for a 2 W output both work, and GaN's advantage is efficiency at the same linearity and margin on temperature. Silicon LDMOS is common in terrestrial base stations below about 3 GHz and is used in some space products, though less often at S-band in small spacecraft. For higher powers and frequencies, travelling-wave tube amplifiers remain the efficient choice; they appear in X- and Ka-band payload downlinks and not in CubeSat TT&C.

The choice for EOSAT-1 is a single-chip or two-stage GaAs or GaN SSPA inside the transceiver. The spacecraft engineer rarely chooses the transistor; the engineer chooses the transceiver, and must then extract from its supplier the parameters this chapter uses: saturated output, P1dB, efficiency at the operating point, AM/AM and AM/PM curves, harmonic levels, and the thermal resistance from junction to mounting surface.

## 7.3 Linearity: compression, AM/AM, AM/PM and back-off

### 7.3.1 Behavioural models

A PA's distortion is described by two curves measured with a single tone: AM/AM, output amplitude against input amplitude, and AM/PM, output phase shift against input amplitude. For a solid-state amplifier, the Rapp model represents AM/AM well:

$$A_{out} = \frac{A_{in}}{\left[1 + (A_{in}/A_{sat})^{2p}\right]^{1/2p}}$$

where $A_{sat}$ is the saturation amplitude and the smoothness $p$ sets how sharply the curve bends; $p \to \infty$ is an ideal limiter. AM/PM can be modelled by a phase shift that grows with drive, $\phi(r) = \phi_s\,2r^2/(1+r^2)$ with $r = A_{in}/A_{sat}$. This chapter uses $p$ = 2 and $\phi_s$ = 8° [ASSUMPTION: illustrative values representative of an S-band SSPA, chosen for teaching and not taken from a datasheet]. Figure 7.1 shows both curves.

![Figure 7.1](figures/out/fig_s8_07_1_amam.png)

**Figure 7.1** — AM/AM and AM/PM of the illustrative SSPA model (Rapp, p = 2; AM/PM 8° at saturation drive). Output power is relative to the saturated output Psat, input power relative to the drive that reaches the saturation amplitude.

*[Source: `analysis/ch07_pa_operating_point.py`.]*

For this model, the gain falls by 1 dB at an input 1.17 dB below the saturation drive, where the output is 2.17 dB below $P_{sat}$; this output level is the P1dB. The AM/PM there is 6.9°. As the input goes to zero the gain tends to one, the small-signal limit. These relationships, P1dB about 2 dB below saturation for a smooth SSPA, are what a datasheet's two numbers mean; a datasheet that gives only one of them leaves the operating point undefined.

### 7.3.2 What compression does to a modulated signal

A modulated signal with a varying envelope passes through the curve at many amplitudes at once. Its peaks are compressed more than its average, and the compression and AM/PM act on the envelope like a mixer, generating products that fall outside the original band: spectral regrowth. The ratio of the power in the adjacent channel (a band of the same width next to the wanted one) to the power in the wanted channel, the adjacent-channel power ratio (ACPR), measures it.

The script generates QPSK and offset QPSK (OQPSK) with square-root raised-cosine filtering at roll-off 0.35, the EOSAT-1 shaping, and passes them through the PA model over a sweep of input back-off. Table 7.1 and Figure 7.2 give the results.

**Table 7.1** — Envelope and spectral regrowth of SRRC-filtered QPSK and OQPSK (roll-off 0.35) through the illustrative SSPA.

| Quantity | QPSK | OQPSK |
|---|---|---|
| Peak-to-average power ratio, peak (dB) | 3.88 | 3.61 |
| Peak-to-average power ratio, 99.99 % level (dB) | 3.75 | 3.44 |
| Minimum envelope (relative to rms) | 0.000 | 0.430 |
| ACPR without PA (generator floor, dBc) | −55.8 | −56.0 |
| Output back-off for ACPR −30 dBc (dB) | 2.94 | 3.07 |
| Input back-off for ACPR −30 dBc (dB) | 1.92 | 2.18 |
| ACPR through an ideal hard limiter (dBc) | −16.3 | −19.0 |

*[Source: `analysis/ch07_pa_operating_point.py`.]*

![Figure 7.2](figures/out/fig_s8_07_2_regrowth.png)

**Figure 7.2** — Left: adjacent-channel power ratio against output back-off for SRRC-filtered QPSK and OQPSK through the illustrative PA. Right: QPSK spectrum at three output back-offs, showing the regrowth shoulders that appear as the PA is driven towards saturation.

*[Source: `analysis/ch07_pa_operating_point.py`.]*

The results correct a common oversimplification. OQPSK's envelope never passes through zero (its minimum is 0.430 of the rms, against zero for QPSK) and its peak-to-average ratio is 0.3 dB lower, but through a smooth amplifier backed off by 2 to 14 dB the two regrow almost identically; QPSK even needs 0.14 dB less back-off for −30 dBc in this model. OQPSK's advantage appears in saturation: through an ideal limiter, which discards amplitude completely, OQPSK's adjacent-channel ratio is 2.7 dB better, because its envelope has no deep nulls whose removal would spread the spectrum. The choice between QPSK and OQPSK therefore depends on where the PA operates. For a backed-off linear SSPA it makes little difference; for an amplifier run in saturation to save power it does, and a constant-envelope modulation does better still.

### 7.3.3 Choosing the back-off

The back-off is chosen so that the regrown spectrum meets its mask with margin. Taking −30 dBc ACPR as the design criterion for the HIGH rung's QPSK [ASSUMPTION: a design target; Chapter 4 relates it to the ITU_SM1541 out-of-band mask, and Chapter 13 to adjacent-mission protection], the PA must run 2.94 dB below saturation. Chapter 4's model, which omits AM/PM, gives 2.73 dB for the same criterion and 2.5 dB (here 2.7 dB) for OQPSK's advantage through a hard limiter; the AM/PM term accounts for the 0.2 dB, and both figures stand until the supplier's measured characteristic replaces the models. The cost is efficiency. At that back-off an ideal class A stage delivers 25.4 % and an ideal class B stage 56.0 %, against 50 % and 78.5 % at saturation. For the BPSK rungs the same back-off holds approximately, since filtered BPSK has a similar envelope; a mission that wanted to run its PA in saturation would choose GMSK or a filtered OQPSK with a constant-envelope approximation, which is what flight TT&C radios of the EnduroSat class do with GFSK [ES_SBAND], and what `ttc.yaml`'s own comment on the HIGH tier acknowledges.

The statement of the operating point must be complete: output power, output back-off from saturation, modulation and filter, and the resulting ACPR and error-vector magnitude (EVM). In this model QPSK at 2.94 dB back-off has an EVM close to 6 %. A specification that gives "2 W output" alone allows a supplier to meet it in saturation with a spectrum that fails the mask, which is the concern of finding S8-DR-06 (Chapter 4).

## 7.4 Efficiency, heat and derating

### 7.4.1 EOSAT-1's DC and heat books

The configuration states two numbers: 2.0 W RF (`ttc.yaml` `pa_ref_power_w`) and 11 W DC while transmitting at the top rung (`eps.yaml` `transponder_hi_power_w`). The DC-to-RF efficiency of the whole transmit chain is therefore 18.2 %, and 9.0 W becomes heat. `tcs.yaml` bills 85 % of the `ttc_tx` line into the TT&C node, 9.35 W at 11 W; the 0.35 W difference from 9.0 W is within the precision of a single heat-fraction parameter, and the thermal book is the conservative of the two.

The whole-chain efficiency understates the efficiency of the PA itself. The 11 W also feeds the exciter (synthesiser, modulator, up-converter, transmit-side FPGA logic) and the driver stage. Extension E9 adopts a breakdown [ASSUMPTION: E9 basis; no datasheet gives it] of 2.0 W for the exciter, 1.0 W for the driver and 8.0 W for the final stage. The final stage then converts 8.0 W of DC into 2.0 W of RF at 25 % efficiency and dissipates 6.0 W, which is the number the junction-temperature analysis needs. The 25 % sits inside the 20 to 35 % range that `ttc.yaml` itself states for S-band SSPAs, and Figure 7.3 shows it well below the ideal class A curve, as real stages are.

![Figure 7.3](figures/out/fig_s8_07_3_efficiency.png)

**Figure 7.3** — PA efficiency against output back-off: ideal class A and class B laws, the ideal switching limit, the QPSK back-off for −30 dBc ACPR, and EOSAT-1's operating points: the final stage at 25 % (E9 breakdown), the whole transmit chain at 18.2 %, and the 45.5 % that the configured 5.0 W level would imply.

*[Source: `analysis/ch07_pa_operating_point.py`.]*

### 7.4.2 The TT&C node in a pass

The TT&C node in `tcs.yaml` has a mass of 0.30 kg and a specific heat of 900 J/(kg·K), a heat capacity $C$ of 270 J/K, and a conductance $G$ of 0.8 W/K to the structure. With a heat input $Q$ and a sink at $T_s$, the node follows

$$C\,\frac{dT}{dt} = Q - G\,(T - T_s)$$

with time constant $\tau = C/G$ = 337.5 s. The receiver's 1.5 W (the node's default dissipation) holds it $1.5/0.8$ = 1.9 K above the structure. Switching on the transmitter adds 9.35 W, and after a pass of duration $t_p$ the temperature is

$$T(t_p) = T_{rx} + \frac{Q_{tx}}{G}\left(1 - e^{-t_p/\tau}\right)$$

For a 600 s pass with the structure at 20 °C [ASSUMPTION; S2 owns the structure temperature], the node rises from 21.88 °C to 31.59 °C; the steady state if the transmitter stayed on would be 33.56 °C. An explicit time-stepping solution gives the same 31.59 °C, which is the check on the closed form. Three 600 s passes separated by 1200 s, a dense but realistic sequence for a polar network with 51.5 contacts per day, reach 31.64 °C: the node cools almost completely between passes because 1200 s is 3.6 time constants. With the structure at 40 °C every value moves up by 20 K, to 51.59 °C after one pass and 51.64 °C after three, still below the 55 °C yellow limit (Figure 7.4).

![Figure 7.4](figures/out/fig_s8_07_4_thermal_transient.png)

**Figure 7.4** — TT&C node temperature over three 10-minute passes 20 minutes apart, with the structure at 20 °C and 40 °C, against the PA temperature limits of `mcs/limits.yaml`. The node time constant is 337.5 s.

*[Source: `analysis/ch07_pa_thermal.py`.]*

The analysis treats the node as one lump, as the simulator's thermal model does. In the hardware, the PA die is hotter than the node by its own thermal resistance, which the next subsection adds.

### 7.4.3 Junction temperature and derating

The junction temperature of the final-stage transistor is

$$T_j = T_{node} + P_{diss}\,(\theta_{jc} + \theta_{cn})$$

where $\theta_{jc}$ is the junction-to-case thermal resistance from the device data and $\theta_{cn}$ the resistance from the case through the board and housing to the node. With 6.0 W dissipated, $\theta_{jc}$ = 6 K/W and $\theta_{cn}$ = 2 K/W [ASSUMPTION: values typical of a packaged watt-level GaN or GaAs device on a thermally vias-filled board], the junction is 48 K above the node: 103 °C with the node at its 55 °C yellow limit and 113 °C at the 65 °C red limit.

ECSS-Q-ST-30-11 sets derating rules for each component family, including maximum junction temperatures expressed against the manufacturer's rating, and the rule for the actual device must be read from the standard for the technology chosen [ECSS_Q30_11]. Taking 150 °C as the derated limit for this example [ASSUMPTION: to be confirmed against the relevant line of ECSS-Q-ST-30-11 for the selected part], the margin is 47 K at the yellow limit and 37 K at the red limit. The same equation turned around gives the dissipation at which the derated limit would be reached with the node at 65 °C: 10.6 W (problem 7.4). EOSAT-1's 2.0 W operating point is comfortably inside it; the 5.0 W level of the configuration, examined next, is not.

The thermal check closes a loop that PA failures in orbit often trace back to. A PA running hot loses gain and efficiency, which raises its dissipation further; in a design with marginal heat sinking this can run away. The node analysis, the junction analysis and the efficiency at temperature from the supplier's data together show whether the loop is stable.

### 7.4.4 Design-review finding S8-DR-08: the 5.0 W PA level

`ttc.yaml` defines three PA levels for TTC_SET_TX_POWER: LOW 1.0 W, NOMINAL 2.0 W and HIGH 5.0 W (`pa_low_power_w`, `pa_nominal_power_w`, `pa_max_power_w`). Selecting HIGH raises the EIRP from 6.0 to 9.99 dBW in the model. The configuration file itself flags the problem as an open item, and the analysis here quantifies it:

- 5.0 W of RF from the 11 W line implies 45.5 % DC-to-RF efficiency for the whole chain, more than the ideal class A limit at saturation and far above the 20 to 35 % that real S-band SSPAs achieve.
- The reference transceiver's maximum output is 33 dBm, 2.0 W [ES_SBAND]; 5.0 W (37 dBm) is outside its range.
- At the E9 breakdown and a 25 % final stage, 5.0 W would need 20 W for the final stage and 23 W for the chain. The node would receive 18 W of heat and reach 40.57 °C after a 600 s pass from 21.88 °C with the structure at 20 °C, and 44.38 °C in steady state; with the structure at 40 °C it would pass the 55 °C yellow limit 295 s into the pass. The junction would see 15 W of final-stage dissipation, beyond the 10.6 W at which the assumed derated limit is reached at the red node temperature.

*Options.* (a) Adopt the researched ladder of extension E9, 0.25 / 1.0 / 2.0 W RF (EIRP −3.02 / 3.00 / 6.01 dBW, margin changes −9.03 / −3.01 / 0 dB against the reference), which the reference hardware can deliver and the books already support at 2.0 W. This is the recommended option. (b) Keep a 5 W level with a different, higher-power PA, and update `eps.yaml` (about 23 W while transmitting), `tcs.yaml` and the thermal design together. (c) Keep the command but cap the hardware at 2.0 W, so that HIGH equals NOMINAL; this is the cheapest change and the least honest, because the EIRP telemetry would report a power that is not radiated. The finding is recorded as S8-DR-08 and corresponds to open question Q7 of the plan.

## 7.5 Harmonics, spurious and the output filter

A PA driven towards compression generates harmonics of the carrier, at 4400 MHz and 6600 MHz for EOSAT-1's 2200 MHz downlink, and spurious products from the synthesiser and mixers. Their limits come from ITU_SM329 for the spurious domain and from CCSDS401's spurious emission section; the out-of-band domain close to the carrier is set by ITU_SM1541 [ITU_SM329; ITU_SM1541; CCSDS401]. This chapter uses a project requirement of −60 dBc for harmonics [ASSUMPTION: a design value], 14.0 dB tighter than the regulatory limit for a 2 W space station, which is 43 + 10 log₁₀ 2 = 46.0 dBc in a 4 kHz reference bandwidth [ITU_RR, Appendix 3] (`analysis/ch13_spurious_limit.py`; Chapter 13 applies the same rule to the beacon).

With an intrinsic second harmonic of −25 dBc and third of −30 dBc at the PA output [ASSUMPTION: typical of a class-AB SSPA near compression], the output filter must give 35 dB of rejection at 4400 MHz and 30 dB at 6600 MHz. For a low-pass filter with a 2500 MHz cut-off, the attenuation of an $n$-th order Butterworth response at frequency $f$ is $10\log_{10}[1 + (f/f_c)^{2n}]$ and of a Chebyshev response with ripple factor $\varepsilon$ is $10\log_{10}[1 + \varepsilon^2 \cosh^2(n\,\mathrm{arccosh}(f/f_c))]$. A Butterworth filter needs order 8 (39.28 dB at 4400 MHz, 67.46 dB at 6600 MHz), but its response is already falling in the passband: 0.53 dB at 2200 MHz and 0.95 dB at 2290 MHz, which would come straight out of the EIRP. A 0.1 dB-ripple Chebyshev filter does it with order 6 (38.41 dB and 62.39 dB) and at most 0.1 dB in the passband. The Chebyshev choice is the better one here, and in practice the diplexer's transmit filter (Chapter 12) is designed to do this job as well as separating transmit from receive.

The UHF beacon's harmonics are a separate screen. Its fifth harmonic, 5 × 437.5 = 2187.5 MHz, falls 12.5 MHz below the S-band downlink and 162.5 MHz above the S-band receiver (NUMBERS.md S3). The beacon transmitter's own output filter must suppress it; Chapter 13 sets the level.

## 7.6 PA control: power levels, telemetry and protection

### 7.6.1 Power levels

TTC_SET_TX_POWER (Service 8, function 68) selects the PA level, and since the 2026-08 change described in `ttc.yaml` the EIRP follows the level: $\mathrm{EIRP}(P) = \mathrm{eirp\_dbw} + 10\log_{10}(P/P_{ref}) + G_{sc}$. A lower level saves DC power and heat when the margin allows it and raises the margin when the link is weak. The level ladder must be chosen from the link budget: EOSAT-1's 26.0 dB worst-case HIGH margin (23.4 dB with the corrected coding gain of Chapter 5) means that even the 0.25 W level of E9 closes every rung at 5° with more than 14 dB to spare. On such a link the power levels are a power and thermal tool more than a link tool.

### 7.6.2 Telemetry

The PA telemetry set should tell the ground in every pass whether the PA is producing the power commanded, whether it is healthy and whether it is running within its thermal limits. EOSAT-1 carries the commanded transmitter power (0x050D), the EIRP the model computes from it (0x052C), the PA temperature (0x050F) with yellow and red limits, and the transmitter gate and line state (0x0525, 0x052B). A flight PA should add a forward-power detector (a coupler and diode after the PA, calibrated over temperature), which turns the commanded power into a measured one, and the drain current of the final stage, the earliest indicator of degradation. A reflected-power detector is useful where the antenna's match can change, for instance after deployment.

### 7.6.3 Protection

Standard PA protection starts with thermal shutdown, which removes drive or bias when the PA temperature exceeds a hardware threshold set above the red limit. VSWR protection reduces drive when the reflected power rises, protecting the transistor from a failed antenna or connector. And a supply under-voltage lock-out prevents the PA from running at a drain voltage where its output and efficiency are undefined. Saturated output power of a voltage-limited stage scales roughly with the square of the drain voltage, so a 10 % droop from 12 V to 10.8 V costs 0.92 dB of saturated output (problem 7.7). EOSAT-1's load-shed order places `ttc_tx` third (`simulation.yaml`), which is the system-level protection of the battery against the transmitter.

The 300 s automatic transmitter hold after each accepted telecommand (`ttc.auto_tx_hold_s`, manual §2.2) is an operational protection: the transmitter cannot be left on by an operator who forgets to switch it off.

### 7.6.4 Design-review finding S8-DR-09: DC power keyed to rate, RF power keyed to level

The simulator bills the `ttc_tx` line by data rate: the EPS model draws `transponder_hi_power_w` (11 W) when the telemetry rate exceeds 32 kbit/s and `transponder_power_w` (5 W) otherwise (`eps_basic.py`). The link model sets the RF power by PA level, independently of rate. At the LOW rung with the NOMINAL 2.0 W level, which is the routine operations case, the books therefore describe a transmitter that produces 2.0 W of RF from 5 W of DC, an implied efficiency of 40.0 %, while at HIGH the same 2.0 W costs 11 W, 18.2 %. A PA's DC draw depends on its output power and operating point; the bit rate of the modulation it carries does not enter.

The size of the error follows from the contact statistics of the simulator's own power tool (`sim/tools/power_budget.py`, worst-beta case): 51.5 passes per day, a mean pass of 449 s and a transmitter duty of 33.2 % including the 300 s hold. While transmitting at LOW the simulator under-bills the line by 6.0 W; if all transmission were at LOW, the orbit-average under-billing would be 1.99 W. Duty times DC gives 1.66 W orbit average at 5 W and 3.65 W at 11 W (2.62 Wh and 5.77 Wh per orbit).

The sizing case is safe. The power tool's nominal profile bills the line at 3.60 W orbit average, which divided by the 33.2 % duty is an implied 10.84 W while transmitting, close to the 11 W level; the end-of-life power budget in O1's number log therefore already carries nearly the full transmitter draw. What is optimistic is the battery state of charge in the running simulator during LOW-rung operations, which is what trainees see.

*Options.* (a) Key the DC draw to the PA level. With the E9 breakdown and a constant 25 % final stage as a first approximation, the levels 0.25 / 1.0 / 2.0 / 5.0 W draw 4.0 / 7.0 / 11.0 / 23.0 W; a supplier's measured table would replace this. This is the recommended option and removes the inconsistency at its root. (b) Keep rate keying and set the LOW value to 11 W, which is correct only for the NOMINAL level. The finding is recorded as S8-DR-09; the EPS model is S3's and the simulator owner's to change.

## 7.7 EOSAT-1's PA ladder: worked examples

### Worked Example 7.1 — Efficiency and heat at the reference point

*Inputs.* `ttc.yaml` `pa_ref_power_w` 2.0 W; `eps.yaml` `transponder_hi_power_w` 11 W; `tcs.yaml` heat fraction `ttc_tx: {ttc: 0.85}`; E9 breakdown.

*Method.* Efficiency = RF out / DC in; heat = DC − RF; final-stage efficiency from the breakdown.

*Result.* Chain efficiency 18.2 %; heat 9.0 W (9.35 W in the thermal model); final stage 25 % with 6.0 W dissipated.

*Sanity check.* The breakdown sums to 11.0 W. The final-stage efficiency lies inside the 20 to 35 % range stated in `ttc.yaml` and below the ideal class A value at saturation, as a real stage must.

### Worked Example 7.2 — The 5.0 W level

*Inputs.* `ttc.yaml` `pa_max_power_w` 5.0 W; 11 W line; reference part ceiling 33 dBm.

*Result.* Implied efficiency 45.5 %. A physically plausible 25 % final stage would need 23 W for the chain and put 18 W into the node: 40.57 °C after one 600 s pass from a 20 °C structure. Finding S8-DR-08.

*Sanity check.* The implied efficiency exceeds the ideal class A maximum of 50 % only slightly, but it is a whole-chain figure that includes the exciter and driver; no SSPA chain reaches it.

### Worked Example 7.3 — Orbit-average transmitter energy

*Inputs.* `sim/tools/power_budget.py --profile all` (run 2026-12-01, stored in `analysis/ch07_power_budget_run.json`): TX duty 33.2 %, 51.5 passes per day; DC 5 W and 11 W.

*Result.* 1.66 W (2.62 Wh per orbit) at 5 W; 3.65 W (5.77 Wh per orbit) at 11 W. The tool's nominal profile bills 3.60 W, an implied 10.84 W while transmitting. The flying EPS model bills 5 W at LOW, an under-billing of 6.0 W while transmitting (finding S8-DR-09).

*Sanity check.* The tool's line average divided by its duty must lie between the 5 W and 11 W levels for any profile that mixes rungs; it does for every profile except the "worst" case, which includes extra commanding duty (the tool's own comment explains it), and "manoeuvre", at 11.86 W.

### Worked Example 7.4 — Junction temperature at the yellow limit

*Inputs.* Node at 55 °C (0x050F yellow limit); final-stage dissipation 6.0 W; $\theta_{jc}$ 6 K/W and $\theta_{cn}$ 2 K/W [ASSUMPTION]; derated limit 150 °C [ASSUMPTION, to be confirmed against ECSS-Q-ST-30-11].

*Result.* $T_j$ = 103 °C; margin 47 K. At the red limit, 113 °C and 37 K.

*Sanity check.* With zero dissipation the junction equals the node temperature; the junction-to-node rise of 48 K is the product of 6.0 W and 8 K/W.

## 7.8 Verification

The PA is verified by test at unit level and by analysis at system level. Unit tests in a conducted set-up measure output power and DC current at each level over the operating temperature range (the thermal-vacuum sequence of Chapter 14), from which efficiency and dissipation follow; the AM/AM and AM/PM curves with a single tone, to confirm P1dB and saturation; the spectrum with the flight modulation at the operating point, against the mask and the ACPR target; harmonics and spurious emissions out to at least the fifth harmonic; and the response of each protection (thermal, VSWR, under-voltage) to its trigger. The junction temperature is verified by analysis from the measured case temperature and the supplier's thermal resistance, or by infrared thermography of an engineering model with its lid removed. The consistency of the RF, power and thermal books, the subject of findings S8-DR-08 and S8-DR-09, is verified by review: one table of PA levels, each with its RF output, DC draw and heat, signed off by the RF, power and thermal engineers together.

## Summary

The PA links three budgets. On EOSAT-1 it radiates 2.0 W from 11 W, an 18.2 % chain efficiency that leaves 9.0 W of heat (9.35 W in the thermal model) in a node with a 337.5 s time constant; a 600 s pass raises the node from 21.88 °C to 31.59 °C with the structure at 20 °C, and the final-stage junction runs 48 K above the node. Linearity sets the back-off: with SRRC-filtered QPSK the illustrative SSPA must run 2.94 dB below saturation for −30 dBc ACPR, and OQPSK helps only when the amplifier is driven into saturation, where its adjacent-channel ratio is 2.7 dB better. A sixth-order 0.1 dB Chebyshev filter brings the harmonics to −60 dBc without costing the 0.5 to 1 dB of passband loss that an eighth-order Butterworth would.

Two findings concern the configuration. The 5.0 W level implies 45.5 % efficiency and exceeds the reference part; a real 5 W stage would need about 23 W and overheat the node, so the E9 ladder of 0.25 / 1.0 / 2.0 W is recommended (S8-DR-08). And the simulator bills DC power by data rate while setting RF power by PA level, under-billing the routine LOW-rung case by 6.0 W while transmitting (S8-DR-09).

## Problems

1. **QPSK or OQPSK.** From Table 7.1, what output back-off does each modulation need for −30 dBc ACPR through the illustrative PA, and what ACPR does each give through an ideal limiter? Which would you choose for a PA run in saturation?
2. **DC power.** A 1 W stage has 25 % efficiency. What DC power does it draw and what does it dissipate (ignore the input drive)?
3. **Harmonic filter.** A PA has an intrinsic second harmonic of −20 dBc and the requirement is −60 dBc. What orders of Butterworth and 0.1 dB Chebyshev low-pass filter with a 2500 MHz cut-off meet it at 4400 MHz, and what attenuation does the Chebyshev filter give there?
4. **Thermal limit.** With $\theta_{jc} + \theta_{cn}$ = 8 K/W and the node at its 65 °C red limit, what final-stage dissipation reaches a 150 °C derated junction limit?
5. **A power ladder.** For levels of 0.25, 1.0 and 2.0 W with a 3.0 dBi antenna, give the EIRP of each and its margin change relative to 2.0 W.
6. **PA telemetry check.** After a 600 s pass at the reference point with the structure at 20 °C, what PA node temperature should the ground expect, and how far is it below the yellow limit?
7. **Supply droop.** A voltage-limited PA runs from 12 V. The bus droops to 10.8 V. Estimate the change in saturated output power.
8. **A real 5 W stage.** At the 5.0 W level with the E9 breakdown and a 25 % final stage, what heat enters the node, and what are the node temperature after a 600 s pass and in steady state, starting from receive-only equilibrium with the structure at 20 °C?

### Answers

1. QPSK 2.94 dB, OQPSK 3.07 dB; limiter −16.3 dBc and −19.0 dBc. OQPSK (or a constant-envelope modulation) for a saturated PA.
2. 4.0 W; 3.0 W.
3. Butterworth order 9, Chebyshev order 7; 48.5 dB.
4. 10.6 W.
5. −3.02, 3.00 and 6.01 dBW; −9.03, −3.01 and 0 dB.
6. 31.59 °C; 23.41 K below 55 °C.
7. −0.92 dB.
8. 18.0 W; 40.57 °C after 600 s; 44.38 °C steady.

*[Source: `analysis/ch07_problems.py`.]*

## References

- [CCSDS401] CCSDS 401.0-B-32, *Radio Frequency and Modulation Systems — Part 1*, 2021.
- [ECSS_E20] ECSS-E-ST-20C Rev.2, *Electrical and electronic*, 2022.
- [ECSS_Q30_11] ECSS-Q-ST-30-11C Rev.2, *Derating — EEE components*, 2021.
- [ES_SBAND] EnduroSat, "S-Band Transceiver" product page.
- [ITU_SM1541] ITU-R SM.1541-7, *Unwanted emissions in the out-of-band domain*, 2024.
- [ITU_RR] ITU, *Radio Regulations*, Edition of 2024 (Appendix 3).
- [ITU_SM329] ITU-R SM.329-13, *Unwanted emissions in the spurious domain*, 2024.
- [YUEN82] Yuen, J. H. (ed.), *Deep Space Telecommunications Systems Engineering*, JPL Publication 82-76, 1982.
