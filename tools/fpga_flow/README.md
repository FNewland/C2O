# c2o_fpga_flow

Tool T17 of `tools/TOOL_MAP.md`: a reproducible open FPGA flow for small teaching designs, and
the single-event-upset (SEU), scrubbing, EDAC and TMR budgets that go with it. Owner volume S6
(*On-board Computers, Hardware and FPGAs*), Chapters 8, 10, 11, 12 and 14. MIT licence
(`tools/LICENSE`).

Python 3.11 or later. Runtime dependencies: `c2o-core` (`tools/c2o_core`), `numpy`, `scipy`,
`pyyaml`, `matplotlib` (figures only). The FPGA programs are external executables (see
"Licence boundary").

```
pip install -e tools/c2o_core -e tools/fpga_flow          # add --break-system-packages if needed
pip install yowasp-yosys yowasp-nextpnr-ice40             # optional: the builds S6 used
apt install ghdl iverilog verilator yosys nextpnr-ice40 fpga-icestorm   # optional: native builds
pytest tools/fpga_flow/tests                              # also runs without installing
c2o-fpga_flow validate --report md                        # validation appendix table
```

Without installing, a volume's `analysis/` script can put `tools/fpga_flow/src` on `sys.path`;
the package then finds `tools/c2o_core/src` by itself.

## What it does

| Area | Functions | Method |
|---|---|---|
| Flow | `flow.synth`, `pnr`, `bitstream`, `icetime`, `simulate`, `formal`, `extract` | Yosys `synth_ice40` with counts from `stat -json`; nextpnr-ice40 with `--report` (Fmax per clock, utilisation) over several seeds; IceStorm `icepack`; `icetime` as an independent timing estimate; Icarus Verilog, GHDL and Verilator testbenches with `-P`/`-g`/`-G` parameters; SymbiYosys proofs, including mutants made by exact text replacement |
| Report parsers | `parse_stat_json`, `parse_stat_text`, `parse_nextpnr_report`, `parse_nextpnr_log`, `parse_sby`, `parse_icetime` | pure functions, tested on S6's saved reports |
| Reference models | `models.watchdog_bites`, `watchdog_sizing`, `secded_encode`, `secded_decode`, `secded_exhaustive` | the second implementation an HDL simulation is compared with |
| SEU budget | `seu.device_upset_rate`, `essential_upset_rate`, `simplex_unavailability`, `tmr_failure_rate`, `p_tmr_defeat`, `period_for_*`, `readback_time`, `mc_tmr` | λ = σ_bit N Φ; L_e = N_c f_e λ; U = L_e T/2; TMR partition failure L_e² T/(3G) (S6 §11.2.2); Monte Carlo of the renewal process |
| TMR | `tmr.r_tmr`, `r_tmr_time`, `r_tmr_partitioned`, `optimum_partitions`, `mttf_tmr`, `crossover_time`, `voter_break_even_rate`, `register_fail_rate`, `mc_tmr_reliability`, `structural_estimate` | 3R² − 2R³; voter in series; beta-factor common cause; Lyons and Vanderkulk partitioning; 3λ²/f_clk for registers voted every clock |
| EDAC | `edac.ue_rate`, `max_scrub_period`, `symbol_code_ue_rate`, `mbe_rate`, `scrub_engine`, `scrub_campaign_expectation` | Poisson word model with scrubbing (S6 §8.2.1); Reed–Solomon-style symbol codes; scrub-engine timing; exact, closed-form and Monte Carlo expectations of an HDL fault-injection campaign |
| Campaign statistics | `stats.poisson_upper`, `zero_failure_trials`, `proportion_sample_size`, `flux_limit` | Poisson limits (Gehrels 1986), zero-failure demonstration, sample size, beam flux and fluence |
| Cases and CLI | `cases.run_case`, `c2o-fpga_flow` | YAML in, Markdown/JSON/YAML out, `NUMBERS.md` rows, exit status 1 when a check fails |

The code holds no device data: families, primitive cell names and device capacities are in
`src/c2o_fpga_flow/data/devices.yaml`, checked against `data/MANIFEST.yaml` (SHA-256).

## Command line

```
c2o-fpga_flow flow     --input examples/eosat1/eosat1_flow_ch12.yaml --out DIR
c2o-fpga_flow flow     --input examples/eosat1/eosat1_verify_ch12.yaml
c2o-fpga_flow flow     --input examples/eosat1/eosat1_tmr_overhead_ch11.yaml
c2o-fpga_flow seu      --input examples/eosat1/eosat1_seu_ch11.yaml [--plot]
c2o-fpga_flow edac     --input examples/eosat1/eosat1_edac_ch08.yaml
c2o-fpga_flow tmr      --input examples/eosat1/eosat1_tmr_ch08.yaml
c2o-fpga_flow campaign --input examples/eosat1/eosat1_campaign_ch11.yaml
c2o-fpga_flow run      --input <any case>            # dispatch on the schema line
c2o-fpga_flow tools                                  # programs found, build, version, licence
c2o-fpga_flow secded   --word 0x0801C000
c2o-fpga_flow validate [--report md|json|yaml]
```

Common options: `--format md|json|yaml`, `--lang en|fr`, `--eosat1 PATH`, `--out DIR` (writes
`<kind>_result.<fmt>`, appends rows to `DIR/NUMBERS.md` and keeps the flow's working files in
`DIR/work/`), `--plot`, `--toolchain auto|native|yowasp|native-only|yowasp-only`. Exit status 1
when a check of the case fails. A flow step whose program is not installed is reported as
skipped (the result is labelled incomplete) rather than failed.

### Case files

| Schema | Keys |
|---|---|
| `c2o.fpga_flow.flow/1` | `toolchain`, `sources_root`, `target {device, package, freq}`, `designs [{name, top, sources, options, params, derive, pnr, seeds, bitstream, icetime, expect}]`, `simulations [{name, simulator, sources, top, params, std, options, derive, extract, model, expect, timeout_s}]`, `formal [{name, sby, task, sources, derive, expect, expect_basecase}]`, `watchdog_sizing {timeout_ticks, tick, window, clock, design, extra_registers}`, `ratios [{name, num, den, expect}]` |
| `c2o.fpga_flow.seu/1` | `config_bits`, `essential_fraction`, `essential_fraction_range`, `upset_rates {name: rate or {cross_section, flux}}`, `central`, `orbit_period` (`eosat1` = from the TLE), `life`, `scrub_periods`, `partitions`, `targets {unavailability, tmr_life_probability}`, `port`, `blind_scrub`, `monte_carlo`, `checks` |
| `c2o.fpga_flow.edac/1` | `memory {words, word_bits}`, `rates`, `scrub_periods`, `durations`, `target {ue_rate, rate}`, `events`, `symbol_code {symbols, symbol_bits, correctable, rate_word_bits}`, `scrub_engine`, `mbe`, `monte_carlo`, `checks` |
| `c2o.fpga_flow.tmr/1` | `module_rate`, `voter_rate`, `mission`, `betas`, `register {upset_rate_per_bit, clock}`, `partitioned {r0, modules, voter_reliability, target}`, `monte_carlo`, `checks {min_reliability}` |
| `c2o.fpga_flow.campaign/1` | `zero_failure`, `proportion`, `poisson_upper`, `beam`, `exhaustive` |

Sources in a flow case are relative to `sources_root` (itself relative to the case file);
`pkg:<file>` names a design shipped in `src/c2o_fpga_flow/hdl/` and `case:<file>` a file beside
the case. Sources are copied into the working directory before a program runs, so book HDL is
read in place and never written. `expect` takes a value (equal), `[lo, hi]` or `{min, max}`.
`model` compares a simulation with a reference model: `watchdog`, `secded` or `scrub_campaign`.

### Conventions

* **Units.** SI inside. Rates are strings with a unit (`"1.25e-9 /day"`, `"1.5e-4 /s"`,
  `"2000 FIT"`), fluxes `"2 /cm2/s"`, times and frequencies `"20 min"`, `"12 MHz"`, or
  `{eosat1: <file.yaml:key>}` references. A bare number is refused for all of them. Counts and
  fractions are plain numbers. Reports print rates per day or per year and cross sections in cm²,
  as S6 does.
* **Year** is the Julian year (365.25 d), as `c2o_core.units` and the S6 scripts.
* **Toolchain.** Yosys, nextpnr, IceStorm and SymbiYosys are looked up as the YoWASP build first
  (`yowasp-yosys`, ...; the versions S6 used: Yosys 0.71, nextpnr 0.11), then the native build.
  `C2O_FPGA_TOOLCHAIN=native` reverses the order. Resource counts and Fmax depend on the version
  and seed; register counts, BRAM counts, proofs, bite times and error counts do not (S6
  Appendix C). The versions used are recorded in every flow result and in VALIDATION.md.
* **Determinism.** Every Monte Carlo takes a seed in the case file (principle 12).

## How S6 calls it

```python
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "fpga_flow" / "src"))
from c2o_fpga_flow import seu, tmr, edac, flow
from c2o_fpga_flow.cases import run_case

le = seu.essential_upset_rate(1e8, 0.10, 1.25e-9 / 86400)          # WE11.1, 0.0125 /day
p = seu.p_tmr_defeat(le, 60, 1, 3 * 365.25 * 86400)                 # 3.96e-5
u = edac.ue_rate(1.5e-4, 2**26, 1200)                               # WE8.1, MTBUE 1.58e5 yr
res = run_case(".../tools/fpga_flow/examples/eosat1/eosat1_flow_ch12.yaml")   # Ch 12 table
```

* **Ch 8:** `eosat1_edac_ch08.yaml` and `eosat1_tmr_ch08.yaml` reproduce `ch08_mitigation.py`
  (EDAC, scrub period, RS(12,8), MBE benchmark, TMR, register TMR).
* **Ch 10, 12:** `eosat1_flow_ch12.yaml` reproduces the synthesis, place-and-route, bitstream and
  parity results of `ch12_fpga_flow.py`, and links the watchdog counter to EOSAT-1's
  `obdh.yaml watchdog_period_ticks`; `eosat1_verify_ch12.yaml` reproduces the GHDL watchdog,
  SEC-DED, Verilator, scrub-campaign and formal results.
* **Ch 11:** `eosat1_seu_ch11.yaml` (WE11.1), `eosat1_campaign_ch11.yaml` (fault injection and
  beam planning) and `eosat1_tmr_overhead_ch11.yaml` (WE11.2, seeds 1–5).
* **Appendix C:** `c2o-fpga_flow validate --report md` gives the table for §C.2.

`tests/test_fpga_flow_eosat1.py` runs every example and compares it with the volume's results
files. With Yosys 0.71 and nextpnr 0.11 every resource count, logic-cell count and Fmax equals
the book's; with other versions only the version-independent values are compared.

### Findings for the S6 author

* **Scrub-campaign Monte Carlo (Ch 12, Table 12.2 and NUMBERS_ch12).** The book's Monte Carlo
  expectations (266.9, 553.4, 1 106.9 uncorrectable words for cases A, B, C) carry a sampling
  error of about 5 % that the book does not state. The exact expectation of the same model
  (even Hamming weight ≥ 2 after a Poisson number of random flips, from the weight Markov chain)
  is 289.7, 551.5 and 1 103.0. Case A's 266.9 is 1.8 standard errors of its own sampling below
  the exact value, so the HDL count 287 sits at −0.2σ from the exact value, not +1.2σ. The
  conclusions (the m² and T laws, agreement within 3σ) stand. The tool checks against the exact
  value and reports its own seeded Monte Carlo beside it.
* **Lyons and Vanderkulk (1962)** give "67 modules" for R = 0.95 with 0.999 voters from an
  approximation; the exact smallest number is 65. Not used by S6; recorded for Ch 11 if cited.

## Licence boundary

No module imports `sim/` code or a GPL/LGPL program (a test parses every import). GHDL,
Icarus Verilog (GPL-2.0) and Verilator (LGPL-3.0-only or Artistic-2.0) run only as separate
programs through `c2o_core.external.run_external`, as do Yosys, nextpnr, IceStorm and
SymbiYosys (ISC). The book's HDL (CC BY 4.0) is read in place, never copied into `tools/`; the
HDL in `src/c2o_fpga_flow/hdl/` and `examples/eosat1/hdl/` was written for this package (MIT).

## Validation

`VALIDATION.md` is the output of `c2o-fpga_flow validate --report md`: every benchmark
(Lyons and Vanderkulk 1962 for TMR, Sturesson et al. 2011 for the MBE rate and the per-bit cross
section, Gehrels 1986 for Poisson limits, closed-form and S6 consistency cases for the flow), the
status of each method and the independent second routes in the tests. Methods without a
published passing case (the configuration scrub laws, symbol-code EDAC) label their results
"engineering estimate".

## Not yet built

* **ECP5 and other families.** Only iCE40 (UP5K, HX1K, HX8K in `devices.yaml`) is wired end to
  end; ECP5 needs `nextpnr-ecp5`/`ecppack` arguments and cell classes.
* **VHDL synthesis** through the GHDL Yosys plug-in (VHDL is simulated with GHDL only).
* **cocotb testbenches** (S6 used one for SEC-DED; the tool uses an Icarus testbench instead).
* **Simulation speed comparison** (Icarus against Verilator on 10⁶ vectors): the Verilator run
  is in the example, the timing ratio is machine dependent and not checked.
* **Cycle-level fault-injection model** of S6 `ch11_tmr_overhead.py` part 2 (masked, corrected
  and failure shares of simplex, local and global TMR).
* **Heavy-ion and proton rate integrals** (Weibull cross section against an LET spectrum): these
  belong to T10 `radenv`; this tool takes per-bit rates or σ and Φ as inputs.
* **Markov model of SEC-DED with scrubbing** beyond the Poisson word model, and interleaving/MBU
  geometry.
* **Essential-bit report** of a placed design (the f_e input is an assumption until a vendor tool
  supplies it).
