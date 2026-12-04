# Proposed simulator patch: external on-board software bridge

`0001-external-obsw-bridge.patch` is a proposal for the maintainers of `sim/` (GPL-3.0). The
C2O tools may not edit `sim/`, so nothing here is applied to the checkout. The patch is GPL-3.0
like the files it changes; the rest of `tools/fsw_sil/` is MIT and talks to the patched simulator
only over TCP.

## What it changes

| File | Change |
|---|---|
| `packages/smo-simulator/src/smo_simulator/obsw_bridge.py` (new) | `ObswBridge`: listens on the bus port, speaks `c2o.fsw_sil.bus/1` (newline-delimited JSON, one OBSW at a time), forwards telecommands, applies the OBSW's `tm`, `dispatch` and `actuate` messages on the tick thread, publishes a `sensors` frame every tick |
| `.../smo_simulator/server.py` | `--tc-port`, `--tm-port` (also `$SMO_SIM_TC_PORT`, `$SMO_SIM_TM_PORT`; the ports were fixed at 8001/8002 in `main()`), `--obsw-bus-port` (`$SMO_OBSW_BUS_PORT`); starts the bridge when asked |
| `.../smo_simulator/engine.py` | `obsw_bridge` attribute (None by default); `_drain_tc_queue` sends every TC that passed the uplink gate to a connected OBSW instead of `_dispatch_tc`; the bridge ticks right after the TC drain; `_emit_hk_packets` skips SIDs the OBSW owns; `_emit_event` drops the TM of events the OBSW owns (their S19 actions too, since the OBSW's FDIR owns them) |

About 200 added lines, no line of existing behaviour changed while no OBSW is connected: with
`--obsw-bus-port` absent the bridge is never created, and with it present but no OBSW connected
every hook is a no-op.

## Apply and run

```bash
cd sim                       # a copy, or the maintainers' working tree
patch -p1 < ../tools/fsw_sil/sim_patch/0001-external-obsw-bridge.patch
python -m smo_simulator.server --config configs/eosat1/ --host 127.0.0.1 --obsw-bus-port 8110 --no-vr
# other shell
c2o-fsw_sil obsw --config tools/fsw_sil/examples/eosat1/obsw_eps.yaml --mode replace --bus-port 8110
# the MCS connects to the simulator's 8001/8002 exactly as today
```

The harness runs a patched copy with `C2O_FSW_SIL_SIM_ROOT=/path/to/patched/sim` or
`c2o-fsw_sil sil --input ... --mode replace`. `tests/test_fsw_sil_sim.py` builds a patched copy of
`sim/packages/smo-common`, `smo-simulator` and `configs` in a temporary directory with the
`patch` program and runs the COM-001 SIL case in replace mode (skipped when `patch` is missing;
`$C2O_FSW_SIL_PATCHED_SIM` points the test at an existing patched tree instead).

## Tested

On 2026-12-04 against the checkout's `sim/` (`server.py` and `engine.py` blob SHAs are recorded
in each SIL result under `sim`): the patch applies cleanly; `sil_com001_eps_checkout.yaml` passes
18/18 steps in replace mode, with every TC reaching the OBSW only after the simulator's uplink
gate and all OBSW TM leaving through the simulator's downlink gate. The simulator's own test
suite was not run on the patched copy; the maintainers should do so before merging.

## Not in the patch (follow-ups for the maintainers)

* A `step` message for lock-step runs (the simulator waits for the OBSW before the next tick).
* Suppressing the simulator's own S12 monitors and EPS load shedding for the subsystem the OBSW
  owns. Today only events and HK are withheld, so in a low-SoC scenario the simulator's model
  still sheds lines next to the OBSW's FDIR (limitation L5 in the README).
* The defects found by the compatibility tests (findings PUS-01, PUS-07 to PUS-10 in
  `tools/fsw_sil/VALIDATION.md` §5) are separate changes, not part of this patch.
