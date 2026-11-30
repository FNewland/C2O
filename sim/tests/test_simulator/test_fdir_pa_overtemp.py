"""PA over-temperature FDIR backstop acts on the PA (2026-11-28).

configs/eosat1/subsystems/fdir.yaml used to answer `ttc.pa_temp > 75 C` with
`safe_mode_eps` (EPS SAFE), which does not cool the PA and contradicts S19
ea 4002 (PA off at the 60 C S12 alarm) and the fault-propagation cascade.
The author ruled (Book 2 baseline, ruling 3) that it acts on the TT&C side.
"""
from pathlib import Path

import yaml

from smo_simulator.engine import SimulationEngine

CONFIG = Path(__file__).resolve().parents[2] / "configs" / "eosat1"


def _pa_rule():
    rules = yaml.safe_load((CONFIG / "subsystems" / "fdir.yaml").read_text())["rules"]
    pa = [r for r in rules if r["parameter"] == "ttc.pa_temp"]
    assert len(pa) == 1
    return pa[0]


def test_pa_overtemp_rule_switches_the_pa_off_not_eps_safe():
    assert _pa_rule()["action"] == "pa_off"


def test_pa_off_callback_turns_the_pa_off_and_leaves_eps_mode_alone():
    eng = SimulationEngine(str(CONFIG))
    ttc, eps = eng.subsystems["ttc"], eng.subsystems["eps"]
    ttc._state.pa_on = True
    mode_before = eps._state.eps_mode
    eng._fdir_callbacks[_pa_rule()["action"]]()
    assert ttc._state.pa_on is False
    assert eps._state.eps_mode == mode_before
