# Appendix C — Tool Validation Cases

The drafting brief of the open space book series asks each volume to use C2O engineering tools in its worked examples and to print the tools' validation cases in an appendix. S8 proposed three tools in TOOLS.md: `rflink`, a spacecraft-side link and frequency-plan calculator; `antpat`, an antenna pattern and accommodation calculator; and `spurscan`, a frequency-collision and EMC screen. None of the three exists yet in `tools/` (the tool map, `tools/TOOL_MAP.md`, records every C2O tool as planned). The worked examples of this edition were therefore computed by the volume's own analysis scripts, and this appendix does the next best thing: it runs the benchmark cases each tool will have to pass, using those scripts, so that when a tool is written its test suite already has expected values, sources and tolerances.

The cases are produced by `analysis/c_validation.py`, which reads the outputs of the chapter scripts and, for one case, runs the simulator's `sim/tools/link_budget_ladder.py` as a separate process (the GPL simulator is run as a separate process and never imported). Every case passes in the run recorded in `analysis/NUMBERS_ch15.md` (appendix section).

## C.1 How a case is written

Each case states the quantity, the reference value and where it comes from (a closed form, a published value, or an independent computation in another volume), the value computed, and a tolerance. The tolerance is chosen from the reference's own precision: a value published to one decimal place gets a tolerance of half a unit in that place, a closed form gets a tolerance set by numerical integration error, and a count gets zero. A case whose reference is another S8 or series number (NUMBERS N2, L1's H3) is a consistency check rather than an external benchmark; it is listed because a tool that disagrees with the book's numbers has to be investigated before either is trusted.

The tool map requires each tool to reproduce at least one published open case per method, and allows a method without a passing benchmark to be used only as an "engineering estimate". The external benchmarks below are closed forms that any antenna or communications textbook derives, and two published values from open sources (YUEN82 and CCSDS130_1) are listed in Section C.5 as cases still to be added.

## C.2 `antpat` cases

**Table C.1** — Antenna-pattern benchmark cases.

| Case | Reference | Computed | Tolerance | Source of reference |
|---|---|---|---|---|
| Half-wave dipole directivity (linear) | 1.64 | 1.6409 | 0.005 | closed form, numerical integration of $\cos^2(\frac{\pi}{2}\cos\theta)/\sin^2\theta$ |
| Half-wave dipole radiation resistance | 73.1 Ω | 73.130 Ω | 0.1 Ω | closed form, $60\int$ of the pattern |
| Same, by the $\mathrm{Cin}(2\pi)$ route | 73.130 Ω | 73.130 Ω | 0.01 Ω | second route: $30\,\mathrm{Cin}(2\pi)$ |
| Uniform hemisphere gain | 3.01 dBi | 3.0103 dBi | 0.005 dB | NUMBERS N6 |
| $\cos^q$ pattern, $q$ = 1.23: angle of 3.0 dBi | 58.6° | 58.67° | 0.1° | NUMBERS N6, E2 |
| $\cos^q$ pattern, $q$ = 1.23: boresight gain | 6.5 dBi | 6.493 dBi | 0.05 dB | E2 |
| $\cos^0$ pattern returns the hemisphere bound | 3.01 dBi | 3.0103 dBi | 0.005 dB | limiting case |
| Phase error across $D$ at $r = 2D^2/\lambda$ (6U body, 2200 MHz) | 22.5° | 22.47° | 0.5° | Fraunhofer criterion $\pi/8$ |

*[Source: `analysis/c_validation.py`]*

The dipole cases test the numerical integration of a pattern into a directivity, which every other `antpat` result depends on. The $\cos^q$ cases test the closed form $D_0 = 2(q+1)$ that E2 uses and the inversion that gives the 58.6° coverage cone of each EOSAT-1 patch; the computed angle (58.67°) differs from NUMBERS N6's 58.6° only by N6's rounding of $q$. The phase-error case tests the far-field distance routine of Chapter 14 with the exact path difference rather than the paraxial approximation.

## C.3 `rflink` cases

**Table C.2** — Link-budget benchmark cases.

| Case | Reference | Computed | Tolerance | Source of reference |
|---|---|---|---|---|
| 15 station–rung margins at 5°, max difference from `link_budget_ladder.py` | 0 dB | 0.046 dB | 0.05 dB | TOOLS.md §2.1 benchmark (2); simulator tool printed to 0.1 dB |
| BPSK bit error rate at 9.6 dB, uncoded | 9.7 × 10⁻⁶ | 9.74 × 10⁻⁶ | 0.1 × 10⁻⁶ | NUMBERS N2 check (3); $\frac{1}{2}\mathrm{erfc}\sqrt{E_b/N_0}$ |
| Free-space loss, 2200 MHz, 2110.8 km | 165.79 dB | 165.785 dB | 0.01 dB | NUMBERS N1, handbook form |
| Article 21 PFD excess, SAFE | 24.8 dB | 24.82 dB | 0.05 dB | L1 NUMBERS H3 (independent computation) |
| Article 21 PFD excess, LOW | 15.2 dB | 15.17 dB | 0.05 dB | L1 NUMBERS H3 |
| Article 21 PFD excess, HIGH | 12.2 dB | 12.16 dB | 0.05 dB | L1 NUMBERS H3 |
| Zero-error BER test length, 10⁻⁶ at 90 % | 2.302585 × 10⁶ bits | 2.302585 × 10⁶ | 10⁻⁶ × 10⁶ | closed form $-\ln(0.1)/p$ |

*[Source: `analysis/c_validation.py`]*

The first case is the central one: a spacecraft-side link tool must reproduce the margins the simulator flies, for all fifteen station and rung combinations, to within the 0.05 dB TOOLS.md sets. The residual 0.046 dB is the simulator tool's one-decimal printing combined with its 6378.137 km Earth radius against the 6371.0 km of `orbit.yaml`. The three PFD cases compare this volume's Chapter 15 calculation with L1's, made independently from the same configuration and the 2024 Radio Regulations; the 0.03 dB residual on LOW and HIGH is L1's rounding.

## C.4 `spurscan` cases

**Table C.3** — Spur-screen benchmark cases.

| Case | Reference | Computed | Tolerance | Source of reference |
|---|---|---|---|---|
| Distinct two-tone products, order ≤ 3 | 12 | 12 | 0 | closed form $N^2 + N$ |
| Distinct two-tone products, order ≤ 5 | 30 | 30 | 0 | closed form |
| Distinct two-tone products, order ≤ 7 | 56 | 56 | 0 | closed form |
| Fifth-order hits within ±15 MHz of 2025 MHz and GPS L1 | 0 | 0 | 0 | NUMBERS S3 |
| Nearest UHF harmonic to 2025 MHz | 2187.5 MHz | 2187.5 MHz | 0 | hand calculation, $5 \times 437.5$ |
| Triangular ripple fundamental, FFT against $8/\pi^2 \times I_{pp}/2$ | 15.4796 mA | 15.4796 mA | 10⁻⁴ mA | closed form (Chapter 13) |

*[Source: `analysis/c_validation.py`]*

The product count tests the enumeration logic: with incommensurate tones every $(m, n)$ pair with $|m| + |n| \le N$, taken once per sign, gives a distinct positive frequency, and there are $N^2 + N$ of them. A screen that miscounts will either miss products or report duplicates. The FFT case tests the harmonic-level routine that turns a converter's ripple waveform into a conducted-emission spectrum.

## C.5 Cases to add before the tools are released

The following benchmarks are named in TOOLS.md and need their reference values transcribed from the open source before they can be coded:

1. `rflink`: the design control table example of YUEN82, Chapter 1, reproduced line by line [YUEN82].
2. `rflink`: required $E_b/N_0$ at a bit error rate of 10⁻⁵ for the CCSDS rate-1/2, constraint-length-7 convolutional code and the concatenated code, read from the curves of CCSDS 130.1-G-3 [CCSDS130_1]. Chapter 5 uses these curves as a check on the configured coding gains of 7.5 and 6.0 dB.
3. `rflink`: ITU-R P.676 zenith gaseous attenuation at 2.2 GHz for the standard atmosphere, against the configured 0.5 dB [ITU_P676].
4. `antpat`: the openEMS patch-antenna tutorial, re-run and compared for resonant frequency and boresight gain [OPENEMS], and the measured helix of CASTRO23 (about 7 dBi and 60° beamwidth) [CASTRO23].

Chapter 9's method-of-moments model of the UHF dipole on the body and Chapter 10's patch design provide further internal checks; their scripts and results are recorded in those chapters' NUMBERS files.

## C.6 Running the cases

```
python3 books/S8-spacecraft-communications/analysis/c_validation.py
```

prints one line per case with PASS or FAIL, the reference, the computed value and the tolerance, and writes `analysis/c_validation.json`. The script needs the chapter scripts of Chapters 13 to 15 to have been run first, since it reads their JSON outputs, and the simulator checkout for the `link_budget_ladder.py` case.
