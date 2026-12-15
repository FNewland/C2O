# S8 — Tools

What S8 needs from software, split into what already exists in this repository (`sim/`) and what C2O would have to build under `tools/<name>/` (MIT licence, YAML inputs, CLI, tests that reproduce an open benchmark). `tools/TOOL_MAP.md` does not exist yet and `tools/` holds only the licence, so no tool below is claimed by another volume on disk; O2's satlink-rx (kept in its own repository, `C2O/satlink-rx/`, not present in this checkout) is the one overlap, and the two are joined by a shared station file format so that neither duplicates the other.

## 1. Existing capabilities in `sim/` (read-only for S8)

| Module | What S8 uses it for | Chapters |
|---|---|---|
| `sim/packages/smo-simulator/src/smo_simulator/models/ttc_basic.py` — `TTCBasicModel.link_margin_for()`, the UHF beacon budget method, `_atmospheric_loss_at()`, `_gt_derate_db()`, `_effective_eirp_dbw()` | The flight model's link arithmetic; S8's `analysis/` scripts recompute the same margins independently and compare (NUMBERS.md N2, N4). PA-power scaling of EIRP for Ch 7. | 3, 7, 15 |
| `sim/tools/link_budget_ladder.py` | Per-rung, per-station margin table at 5/10/30/90°; occupied bandwidth per rung. Used as the cross-check in NUMBERS.md N2 and S1. | 3, 4 |
| `sim/tools/pass_gap_analysis.py` | Contact statistics (passes per day, pass length) for data-volume problems. | 3, 15 |
| `sim/tools/power_budget.py` | Orbit-average transmitter energy and duty for the PA chapter. | 7 |
| `sim/packages/smo-rfsim/src/smo_rfsim/ccsds/` — `convolutional.py`, `viterbi.py`, `reed_solomon.py`, `bch.py`, `scrambler.py`, `asm.py`, `tm_frame.py`, `tc_cltu.py`, `interleaver.py` | Reference encoders matching CCSDS131/231/132/232; Ch 5 worked examples encode an EOSAT-1 HK frame end to end and count the bit expansion that sets occupied bandwidth (S1). | 5 |
| `smo_rfsim/dsp/modulator.py`, `smo_rfsim/pipeline/tx_chain.py` (BPSK, QPSK, OQPSK, 8PSK, GMSK, GFSK with SRRC α 0.35 and GMSK BT 0.5) | Generate EOSAT-1 baseband for spectrum and constellation figures; spectral regrowth through a PA model (Ch 7) is applied to these samples. | 4, 7 |
| `smo_rfsim/channel/sathack_impairments.py` (`iq_imbalance`, `oscillator_drift`, `doppler_ramp`, `dc_offset`), `channel/noise.py`, `channel/fading.py` | Transmitter impairments (I/Q imbalance against CCSDS401 §2.4.12 limits, oscillator drift, Doppler) as seen at the receiver. | 4, 6 |
| `smo_rfsim/channel/link_budget.py`, `smo_mcs/link_prediction.py` | Ground-side prediction used in operations; S8 Ch 15 shows how the spacecraft RF data sheet feeds it. | 15 |
| `smo_rfsim/recording/iq_recorder.py` (SigMF IQ files) and the ZMQ sample port in `rfsim.yaml` | Recorded EOSAT-1 signals for the compatibility-test chapter (decode with satlink-rx or gr-satellites). | 14 |

Gaps in `sim/` that S8 does not fill (reported to the simulator owner; S8 leaves `sim/` untouched): no antenna-pattern model (gain is the scalar `sc_gain_dbi`); no PA non-linearity model; no on-board receiver model (uplink is a fixed Eb/N0 of 25 dB in `rfsim.yaml`).

## 2. New C2O tools proposed

### 2.1 `tools/rflink/` — spacecraft-side link and frequency-plan calculator

- **Purpose.** One YAML description of a spacecraft RF chain (PA, feed losses, antenna pattern reference, receiver noise figure) and a ground station; computes uplink and downlink budgets against elevation or a pass, Doppler and Doppler rate, coherent turnaround frequencies, occupied bandwidth after coding, and margin statistics (worst case and RSS/Monte Carlo per ECSS/NASA practice).
- **Inputs.** `spacecraft.yaml` (frequencies, PA levels, losses, antenna id or pattern file, receiver NF, codes), `station.yaml` (G/T, EIRP, mask), `orbit` (altitude or TLE), `run.yaml` (elevations or pass). Can read `sim/configs/eosat1/` directly.
- **Method.** Closed-form budget (FSPL, cosec atmospheric law or ITU-R P.676 gaseous attenuation, polarisation mismatch from axial ratios, G/T), BER/FER lookup from CCSDS130_1 curves, Doppler from spherical-Earth geometry or SGP4 if a TLE is given (skyfield already used by O2/O3).
- **Validation benchmark (open, citable).** (1) YUEN82 Ch 1 design control table example, reproduced line by line; (2) NUMBERS.md N2: must match `sim/tools/link_budget_ladder.py` to 0.05 dB for all 15 station–rung pairs; (3) ITU_P676 Annex 2 zenith attenuation at 2.2 GHz for the standard atmosphere; (4) CCSDS130_1 required Eb/N0 at BER 10⁻⁵ for r = ½ K = 7 and concatenated codes.
- **Overlap.** O2's satlink-rx owns ground reception and measured-pass comparison; `rflink` owns the spacecraft side and the prediction. The two share the station YAML format; agree it with O2 before coding.
- **Chapters.** 2, 3, 5, 6, 11, 15; Appendix C.

### 2.2 `tools/antpat/` — antenna pattern and accommodation calculator

- **Purpose.** Analytic patterns for the antennas a small spacecraft flies (short and half-wave dipole, monopole over finite ground, turnstile, rectangular patch by the cavity model, axial-mode helix, uniform and tapered arrays), polarisation (axial ratio, RHCP/LHCP split), superposition of several antennas on a body with phase (two-patch interference), and coverage statistics over attitude (gain exceedance over the sphere). Writes pattern files `rflink` reads.
- **Inputs.** `antennas.yaml` (type, dimensions, εr, feed, position and boresight as in geometry.yaml), `attitude.yaml` (nadir pointing or tumbling distribution).
- **Method.** Closed forms (dipole, cavity-model patch, Kraus helix), array factor, numerical directivity by integration on a θ–φ grid; optional export to openEMS (OPENEMS) or NEC (NEC4) decks for full-wave cross-checks.
- **Validation benchmark.** (1) Half-wave dipole directivity 1.64 (2.15 dBi) and radiation resistance 73 Ω, the textbook closed forms; (2) uniform hemisphere 3.01 dBi (NUMBERS.md N6); (3) the openEMS patch-antenna tutorial (OPENEMS), rerun and compared for resonant frequency and boresight gain; (4) CASTRO23 measured helix: about 7 dBi and 60° beamwidth for the published geometry.
- **Chapters.** 8, 9, 10, 11, 14; Appendix C.

### 2.3 `tools/spurscan/` — frequency-collision and EMC screen

- **Purpose.** List every harmonic and intermodulation product of the on-board transmitters (and of clocks named in other volumes: OBC, imager, DC/DC converters) that falls inside a receiver passband or a protected band, with levels estimated from PA harmonic suppression and isolation between antennas.
- **Inputs.** `emitters.yaml` (frequency, power, harmonic levels), `victims.yaml` (centre, bandwidth, sensitivity from rflink), `coupling.yaml` (antenna-to-antenna isolation).
- **Method.** Enumerate m·f₁ + n·f₂ (+ k·f₃) to a chosen order; level = emitter − suppression − isolation; compare with the E11 desense criterion.
- **Validation benchmark.** NUMBERS.md S3 (no hits to fifth order for EOSAT-1); a hand-worked GPS L1 case; the order-counting rule checked against the closed-form number of products for two tones.
- **Chapters.** 13; Appendix C.

## 3. What S8 will not build

A full-wave solver (openEMS and NEC exist), a demodulator or decoder (satlink-rx, gr-satellites and `smo_rfsim` exist), or a licensing-form generator (L1's subject).

## 4. Note of 15 December 2026: what the tools would read from the GenCube core

When the tools are built, `rflink`, `antpat` and `spurscan` would read part records for radios and antennas (bands, power steps, supply range, control and data ports, completeness status) and the mission file (orbit, stations, frequencies) from `gencube.core`, imported lazily so that the tools still run on EOSAT-1's configuration without GenCube installed. The link, pattern and spur calculations and the PFD check stay the tools' own. A supply-range check against the bus (finding S8-DR-24) belongs in `rflink`'s interface report as a warning that does not fail the EOSAT-1 example. Nothing was built in this pass.
