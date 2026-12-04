# P2 — RF Payloads: tools

What the volume needs from software: the simulator capabilities that already exist in `sim/`, the
receiver tools of O2 (`satlink-rx`), and new C2O tools under `tools/<name>/` (MIT licence, YAML
inputs, CLI, tests that reproduce open benchmarks, per DRAFTING_BRIEF §8). `tools/TOOL_MAP.md`
does not exist yet, so ownership below is proposed, not settled (PLAN open question 5). The brief
for this volume says its tools are shared with S8 and satlink-rx, with possible GNU Radio exercises.

## 1. Existing capabilities used as they are

| Module | What P2 uses it for | Chapters |
|---|---|---|
| `smo_common.orbit.propagator` (`OrbitPropagator`, SGP4 from the EOSAT-1 TLE, look angles) and `smo_common.orbit.contacts` | Real EOSAT-1 passes over sea areas, Doppler curves including Earth rotation, Arctic revisit, specular and occultation geometry | 2, 6, 8, 10, 11, 15 |
| `smo_common.config.geometry` | Body-frame positions and boresights for antenna accommodation and FOV checks | 3 |
| `smo_rfsim.channel.link_budget` (`LinkBudget`) | Reference implementation of the dB chain; P2 checks its payload budgets against it with the TT&C inputs as a regression | 2 |
| `smo_rfsim.channel.noise`, `channel.fading`, `channel.sathack_impairments` (`doppler_ramp`, `oscillator_drift`, `iq_imbalance`, `dc_offset`, `cw`, `wideband` interferers) | Synthesised impaired signals for receiver tests and labs | 4, 6, 14 |
| `smo_rfsim.dsp.demodulator` and `pipeline.tx_chain` / `rx_chain` (BPSK…GMSK/GFSK, SRRC, Gray mapping) | GMSK bursts at 9600 bit/s for AIS PER curves and eye/spectrum figures (the pipeline's `gmsk_bt` is 0.5 in `rfsim.yaml`; the BT product AIS specifies in ITU-M1371 Annex 2 §2.3 is to be read from the standard and set to match) | 6, 14 |
| `smo_rfsim.recording.iq_recorder` | Writing IQ files the labs and satlink-rx read | 5, App. D |
| `smo_rfsim.blind` (receiver, sync, estimators, fast Viterbi) | Blind detection examples for spectrum monitoring | 8 |
| `sim/tools/link_budget_ladder.py` | TT&C margins that carry payload data (context for Ch. 5) | 5 |
| `sim/tools/pass_gap_analysis.py` | Contact gaps that set AIS data latency | 6, 15 |
| `sim/tools/power_budget.py` | Power profiles; a variant profile with the 3.5 W `rf_payload` line (E1) once a variant config exists | 1, 15 |
| `smo_planner` (budget tracker) | Day plan of AIS operations and dumps | 15 |
| satlink-rx (`C2O/satlink-rx/`, O2 Appendix C): `satlink-sim`, `satlink-awgn`, `satlink-bounds`, `satlink-look`, `satlink-g3ruh` | Simulated passes with ground truth, receivers compared with theoretical bounds, survey of recordings, AX.25/HDLC framing close to AIS's HDLC framing | 5, 6, 8, 14, App. D |

## 2. New tools

### 2.1 `tools/rfpayload/` (proposed owner: P2)

**Purpose.** Payload-side RF analysis in one small package: emitter-to-satellite link budgets over a
footprint, receiver cascades, AIS collision and detection model, ADS-B coverage and garbling,
radiometer equation and calibration budgets, SAR timing and NESZ.

**Inputs (YAML).** `orbit:` (altitude, Earth radius or a path to `orbit.yaml`); `emitter:` (power,
feeder loss, gain pattern, frequency, bandwidth); `receiver:` (antenna pattern or gain, cascade stages
as NF/gain/loss/IP3 list, T_ant, required C/N); `traffic:` (ship or aircraft density map, report
rates); `radiometer:` (T_sys, bandwidth, integration, calibration targets); `sar:` (frequency, antenna
L × W, peak power, duty, bandwidth, incidence range).

**Method.** Closed-form footprint geometry; dB link chain with Friis cross-check; Friis noise
cascade; slotted-collision Poisson model with D/U capture threshold for AIS, and pulse-overlap model
for 1090ES; radiometer equation with gain fluctuation term; SAR PRF window from range and azimuth
ambiguity constraints and NESZ from the SAR radar equation.

**CLI.** `rfpayload budget footprint.yaml`, `rfpayload cascade fe.yaml`, `rfpayload ais detect.yaml`,
`rfpayload adsb cover.yaml`, `rfpayload radiometer ch.yaml`, `rfpayload sar timing.yaml`.

**Validation benchmarks (open).**
- ITU-M2084: received power −111.7 dBm at 950 km horizon with 1.6 dBi; 80 %-detection capacity
  about 1420 ships for a single pass. Test: geometry chain within 0.5 dB; collision model within
  15 % of the ship capacity.
- ITU-M2413: noise −108.4 dBm (400 K, 2.6 MHz); C/N 25.7 dB at 500 km and 16.2 dB at 1500 km with
  11 dBi. Test: ±0.1 dB.
- BLACKWELL2018: TROPICS ΔT_rms 0.6–1.0 K given the published bandwidths; test that the radiometer
  equation with a stated T_sys and integration time reproduces the order (documented assumptions).
- MOREIRA2013: stripmap azimuth resolution L/2 and range resolution c/(2B) closed forms; Sentinel-1
  IW swath geometry from ESA-S1 (250 km at 693 km).
- MC-PSA4 / AD9361 cascade: hand-calculated T_sys in the test file.

**Chapters.** 2, 3, 4, 6, 7, 9, 12, 13, 14, App. C.

**Overlap.** The dB link chain and cascade are generic; if S8 builds a link-budget tool, `rfpayload`
should import its core and add only payload models. Until then it carries its own and a test that
reproduces `smo_rfsim.channel.link_budget` on the TT&C case.

### 2.2 `tools/geoloc/` (proposed owner: P2; O3 is a likely second user)

**Purpose.** RF emitter geolocation from one or more satellites: Doppler-curve positioning,
TDOA/FDOA solutions and Cramér–Rao bounds, error ellipses on the WGS-84 ellipsoid.

**Inputs.** Satellite ephemerides (TLE or `orbit.yaml` plus a formation offset), emitter position
and frequency, measurement noise (time, frequency, angle), clock and ephemeris errors.

**Method.** Nonlinear least squares (Gauss–Newton) on the ellipsoid; Fisher information for CRLB;
Monte Carlo for comparison.

**Validation benchmarks (open).** BARNES2017: sub-kilometre accuracy for AOA/TDOA/FDOA errors below
0.05°, 50 ns and 100 Hz in its CubeSat-cluster scenarios; reproduce one stated scenario. Internal:
Monte Carlo RMS within 10 % of the CRLB for a well-conditioned geometry.

**Chapters.** 8, App. C.

### 2.3 `tools/rfpayload/labs/` — GNU Radio and SDR exercises (shared with S8 and O2)

**Purpose.** Hands-on reception and decoding: AIS with an RTL-SDR and AIS-catcher, ADS-B with
pyModeS, synthetic AIS and ADS-B signals from `smo_rfsim` and `rfpayload`, SatNOGS recordings.

**Inputs.** IQ files (recorded or synthesised), flowgraph `.grc` files, YAML scenario files.

**Method.** GNU Radio flowgraphs (GNURADIO) for channelisation and GMSK demodulation; decoders
AISCATCHER and PYMODES; satlink-rx for blind analysis and the control-arm habit of O2.

**Validation.** Decode counts on a synthesised file with known ground truth (every frame logged by
the generator), as satlink-sim does; zero decodes on a noise-only control file.

**Chapters.** 5, 6, 7, 8, App. D.

## 3. Requests to other owners (not to be built by P2)

| To | Request |
|---|---|
| sim maintainers | A variant configuration `sim/configs/eosat1_ais/` with E1–E7 if the author approves (PLAN question 4); confirm the `gmsk_bt` setting can match the AIS value of ITU-M1371 |
| S8 | Agree where the shared link-budget/cascade core lives |
| O2 / satlink-rx | An AIS (HDLC, NRZI, GMSK per ITU-M1371) framing entry alongside the G3RUH/AX.25 driver |
