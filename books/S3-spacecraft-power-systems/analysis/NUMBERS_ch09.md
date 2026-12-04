# S3 — Number log, chapter 9 (Power conditioning and charge control)

Pass 1, 2026-12-01. Every number quoted in `chapters/09_power_conditioning.md`, with the script that produces it,
its inputs and the independent check (DRAFTING_BRIEF §4). Labels: **C** calculated, **E** estimated, **A** assumed,
**R** read from config. Rerun from `analysis/`:

    python3 ch09_cell_model.py; python3 ch09_mppt_sim.py; python3 ch09_buck_design.py
    python3 ch09_cccv.py; python3 ch09_stability.py; python3 ch09_problems.py

(ch09_mppt_sim.py takes about 70 s; ch09_buck_design.py reads its output for the combined efficiency.)

## Assumptions in force (chapter 9)

- dVoc/dT = −6.0 mV/K and dJsc/dT = +0.010 mA/cm²/K per cell: EXT-S3-09 as proposed by chapter 5 [ASSUMPTION].
- Channel layout EXT-S3-10 (chapter 5): one buck per 18-cell string (4 wing, 2 ±X), boost for ±Y and +Z.
- [ASSUMPTION: shunt resistance 500 Ω per cell] — shapes the curve near Isc only.
- [ASSUMPTION: buck part set] f_s 150 kHz; Rds,on 50 mΩ (75 mΩ hot); 20 ns transitions; Qg 6 nC at 10 V; dead time 30 ns, 0.8 V body diode; DCR 0.15 Ω; core 0.04 W; channel control 0.08 W; Dmax 0.95; ripple 30 %.
- [ASSUMPTION: MOSFET voltage derating 0.75, to confirm against ECSS-Q-ST-30-11].
- [ASSUMPTION: wing thermal time constant 400 s; eclipse-exit −60 °C is EXT-S3-07].
- [ASSUMPTION: P&O update 10 Hz].
- [ASSUMPTION: RC pair 0.08 Ω / 300 s; C/20 cut-off; re-arm 0.2 V below EOCV].
- [ASSUMPTION: bus capacitance 220 µF / 50 mΩ; battery loop 0.5 µH; harness 30 mΩ; POL filter 10 µH / 22 µF damped by 0.5 Ω + 47 µF].
- [ASSUMPTION: cold charge limit C/5 below 10 °C] (problem 9.4 only).

## Numbers

| ID | Quantity | Value | Unit | Label | Script / inputs | Independent check |
|---|---|---|---|---|---|---|
| N9.1 | String Vmp / Voc, BOL 28 °C | 43.40 / 48.60 | V | C | ch09_cell_model.py; EXT-S3-01/02/03 | 18 × datasheet Vmp = 43.40 V, Voc = 48.60 V (exact) |
| N9.2 | String Vmp / Voc, BOL 65 °C | 39.27 / 44.60 | V | C | as N9.1, coefficients | 18 × (2.411 − 0.0062 × 37) = 39.27 V (fit reproduces the translated point) |
| N9.3 | String Vmp / Voc, EOL 65 °C | 37.30 / 42.37 | V | C | as N9.2 × 0.95 voltage | 39.27 × 0.95 = 37.31 V |
| N9.4 | String Vmp / Voc, BOL −60 °C | 53.22 / 58.10 | V | C | as N9.1, EXT-S3-07 | 18 × (2.700 + 0.0060 × 88) = 58.10 V |
| N9.5 | Effective fit parameters at 28 °C: n, Rs | 1.771, 0.2137 | —, Ω | C | ch09_cell_model.py | curve passes through Voc, Isc, MPP and dP/dV = 0 (residuals < 1e-9); FF 0.868 = EXT-S3-01 |
| N9.6 | Peak projected area, wing-string channel (= ±X channel) | 0.0562 | m² | C | ch09_buck_design.py; 0.060 m² × cos(−20.62°) | 0.060 × 0.936 |
| N9.7 | Peak converter input, BOL 65 °C / −60 °C | 16.86 / 21.41 | W | C | 0.0562 × 291.21/0.97; × 1.176/0.926 | ratio 1.270 = 1.176/0.926 |
| N9.8 | Temperature factors at 65 / −60 °C | 0.926 / 1.176 | — | C | 1 − 0.0020 (T − 28) | eps.yaml coefficient |
| N9.9 | Vin needed for 33.4 V at Dmax 0.95 | 35.16 | V | C | 33.4/0.95 | — |
| N9.10 | Headroom, EOL hot string | 2.15 | V | C | 37.30 − 35.16 | — |
| N9.11 | 17-cell hot EOL Vmp | 35.23 | V | C | 37.30 × 17/18 | sits at the 35.16 V limit |
| N9.12 | Cold BOL − hot EOL Vmp | 15.91 | V | C | 53.22 − 37.30 (unrounded) | — |
| N9.13 | Switch rating at 0.75 derating | 77.5 | V | C | 58.10/0.75 | → 100 V class |
| N9.14 | Inductor | 291.7 | µH | C | L = Vout(1 − D)/(0.3 Iout f) at OP1 | ripple 0.162 A = 0.29 × 0.553 A (ideal-duty formula, P9.1a) |
| N9.15 | OP1: Pin, Pout, Iout, Iin, D, ripple, losses (cond, sw, gate, dead, DCR), η | 16.86, 16.58, 0.553, 0.429, 0.767, 0.162, 0.023, 0.065, 0.018, 0.004, 0.046, 0.9836 | W, A, — | C | ch09_buck_design.py | Pin = Pout + Σlosses (iterated); Iin × Vin = 16.86 W; D > Vout/Vin = 0.764 |
| N9.16 | OP2 EOL hot at cap: Pin, Pout, D, ripple, loss, η | 15.47, 15.23, 0.898, 0.080, 0.239, 0.9845 | | C | as N9.15 | Pin − Pout = loss |
| N9.17 | OP3 cold exit: Pin, Pout, Iout, D, ripple, sw loss, loss, η, Icin,rms | 21.41, 21.06, 0.671, 0.593, 0.294, 0.107, 0.353, 0.9835, 0.329 | | C | as N9.15 | Icin = Iout √(D(1−D)) = 0.671 × 0.491 = 0.329 |
| N9.18 | OP4 quarter power: Pin, loss (of which fixed + gate 0.098), η | 4.21, 0.159, 0.9622 | | C | as N9.15 | limiting case: losses → 0 gives η → 1 |
| N9.19 | Orbit-weighted converter efficiency, EOL worst β | 0.9828 | — | C | ch09_buck_design.py; 4 wing + 2 ±X channels over the sunlit arc | lies between OP4 and OP2 values, as an average must |
| N9.20 | Output capacitor for 50 mV pp (no battery) | 4.9 | µF | C | ΔI/(8 f ΔV), ΔI 0.294 A | — |
| N9.21 | Penumbra ramp | 9.8 | s | C | ch09_mppt_sim.py; 0.533°/(360°/T)/cos β | order of magnitude: Sun diameter / orbital rate = 8.4 s |
| N9.22 | Ideal wing-string energy per sunlit arc | 14.829 | Wh | C | ch09_mppt_sim.py | average 14.66 W vs EOL hot value 15.47 W × cos-β share |
| N9.23 | P&O 0.1 / 0.3 / 1.0 V: efficiency | 99.98 / 99.84 / 99.11 | % | C | ch09_mppt_sim.py | loss ratio 1.0/0.1 V = 53.8 vs 100 for pure square law |
| N9.24 | P&O losses per orbit per channel | 0.002 / 0.024 / 0.132 | Wh | C | as N9.23 | — |
| N9.25 | First-10-min efficiency (0.1 / 0.3 / 1.0 V) | 99.95 / 99.48 / 99.21 | % | C | as N9.23 | penumbra excursion visible only in this window |
| N9.26 | Fixed 37.30 V tracker: efficiency, loss, first 10 min | 96.99 %, 0.447 Wh, 86.34 % | | C | as N9.23 | — |
| N9.27 | Fractional Voc, k 0.880: efficiency, first 10 min | 99.60 %, 98.63 % | | C | as N9.23; k = 37.30/42.37 | cold Vmp/Voc = 0.916 ≠ k explains the early loss |
| N9.28 | P&O excursion during penumbra | 54.9 → 29.1 V at 10 s, back by 18 s | V, s | C | out/ch09_po_traj.json | — |
| N9.29 | Shaded string: global / local maximum | 14.51 W at 28.20 V / 6.56 W at 42.52 V | | C | ch09_mppt_sim.py shaded_case | P&O settles 42.51 V, 6.56 W = 45.2 % of global |
| N9.30 | Converter × tracking | 0.9812 | — | C | 0.9828 × 0.9984 | vs simulator constant 0.97 (note N2) |
| N9.31 | Gen orbit average / sunlit average (EOL worst β) | 45.66 / 71.09 | W | C | ch09_cccv.py closed form | 00_baseline H3.2 numeric 45.67 W |
| N9.32 | Sunlit surplus; charge current at 31 V | 48.19 W; 1.554 A | | C | 71.09 − 22.9; /31 | < 3.4 A limit |
| N9.33 | Model A: SoC eclipse exit / entry; 90 % at; 99 % at | 86.97 / 99.86 %; 3.93 min; 35.05 min | | C | ch09_cccv.py | simulator nominal worst-β orbit minimum 86.86 % (power_budget.py) |
| N9.34 | Model B 33.6 V: exit / entry; CV at; end at; peak I; idle | 87.79 / 99.15 %; 9.22 min; 29.13 min; 1.507 A; 31.6 min | | C | ch09_cccv.py | Ah vs Wh SoC: 12.89 Wh / 32.5 V = 0.397 Ah → 11.4 % of 3.472 Ah; model swing 11.36 points |
| N9.35 | Model B 32.0 V: exit / entry; CV; end; peak I | 70.53 / 82.48 %; 9.20 min; 29.62 min; 1.582 A | | C | ch09_cccv.py | ceiling 83.33 % on the linear OCV |
| N9.36 | Offered / eclipse energy (model A orbit) | 45.83 / 12.89 | Wh | C | 48.19 × 60.70 min × 0.94; 22.9 × 33.79 min | taper discards the excess |
| N9.37 | Sunlit surplus, Sun-pointing survival | 68.02 | W | C | ch11_safe_mode: 80.16 − 12.14 | — |
| N9.38 | Constant-power input resistance: bus (26.5 W) / 15 W unit at 24 V | 21.74 / 38.4 | Ω | C | ch09_stability.py; V²/P | — |
| N9.39 | Masks (6 dB) | 10.87 / 19.2 | Ω | C | half of N9.38 | — |
| N9.40 | Bus impedance max: R0 0.32 / 0.05 | 0.350 / 0.080 | Ω | C | ch09_stability.py | low-f limit = R_bat + R_h exactly |
| N9.41 | Margin to |R_in|, bus | 35.9 / 48.7 | dB | C | 20 log(21.74/Zmax) | — |
| N9.42 | Filter: Z0, resonance; damped peak; margin | 0.674 Ω, 10.73 kHz; 0.676 Ω at 8.2 kHz; 35.1 dB | | C | ch09_stability.py | Z0 = √(L/C) exact |
| N9.43 | Bus impedance at 150 kHz; ripple per A pp | 0.048 Ω; 48 mV | | C | ch09_stability.py | tends to ESR 0.050 Ω |
| P9.1 | Ripple (a) 291.7 µH/150 kHz (b) 150 µH/300 kHz; switching loss if f doubles | 0.162, 0.157 A; 0.130 W | | C | ch09_problems.py | — |
| P9.2 | f where switching = conduction; ratio at 150 kHz | 52.8 kHz; 2.82 | | C | ch09_problems.py | — |
| P9.3 | Energy per year 1.0 vs 0.1 V, four wing channels; in days of load | 2887 Wh; 5.25 d | | C | ch09_problems.py | — |
| P9.4 | C/5 limit; restore time; sunlight left | 0.70 A; 38.6 min; 22.1 min | | C | ch09_problems.py | — |
| P9.5 | SoC ceiling; OCV at exit; above UV | 83.3 %; 30.77 V; 2.37 V | | C | ch09_problems.py | — |
| P9.6 | fr; L; Z0; dB below 38.4 Ω | 15 kHz; 5.12 µH; 0.48 Ω; 38.0 dB | | C | ch09_problems.py | — |
| P9.7 | POL heat payload; fixed loads | 0.66; 2.27 W | | C | ch09_problems.py | — |
| P9.8 | Wing temperature at 75 V × 0.75 | −42.8 | °C | C | ch09_problems.py, −6.0 mV/K | — |
| N9.44 | Bus ripple from one channel's OP3 ripple | 14.1 | mV pp | C | 0.294 A × 0.048 Ω | — |
