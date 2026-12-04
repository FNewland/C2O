"""Heater authority, time constants, required and installed power (books/S2 H5, Ch. 9)."""
import numpy as np
import pytest

from c2o_thermnet.heaters import (authority, installed_power, network_rise, required_power_hand,
                                  required_power_network, sink_temperature)
from c2o_thermnet.network import Link, Network


def test_authority_and_required_power(net, book):
    h5 = book("00_baseline_check.json")["H5_heaters"]
    b = authority(net, "battery", 8.0)
    assert b["authority_K"] == pytest.approx(h5["battery"]["authority_K"], rel=1e-12)       # 26.7 K
    assert b["tau_s"] == pytest.approx(h5["battery"]["tau_s"], rel=1e-12)                   # 1800 s
    o = authority(net, "obc", 4.0)
    assert o["authority_K"] == pytest.approx(h5["obc"]["authority_K"], rel=1e-12)           # 6.1 K
    assert o["authority_cond_only_K"] == pytest.approx(6.667, abs=1e-3)                     # tcs.yaml 6.7 K
    assert o["tau_s"] == pytest.approx(h5["obc"]["tau_s"], rel=1e-12)                        # 481 s
    c = authority(net, "thruster", 12.0, radiation=False)
    assert c["authority_K"] == pytest.approx(287.8, abs=0.05) and c["tau_s"] == pytest.approx(1199, abs=1)   # Ch. 9
    # network form against the hand form on a three-node case with held neighbours
    n3 = Network(["h", "a", "b"], np.ones(3), [Link("h", "a", 0.25), Link("h", "b", 0.05)])
    q = np.zeros(3)
    r = required_power_network(n3, q, np.zeros(3), "h", 278.15, fixed={"a": 263.15, "b": 253.15})
    Ts = sink_temperature(n3, np.array([0, 263.15, 253.15]), "h")
    assert Ts == pytest.approx((0.25 * 263.15 + 0.05 * 253.15) / 0.3)
    assert r["P_required_W"] == pytest.approx(required_power_hand(0.3, 278.15, Ts), rel=1e-9)
    assert required_power_hand(0.3, 250.0, 260.0) == 0.0
    assert installed_power(4.96, 0.7) == pytest.approx(7.09, abs=0.005)                     # Ch. 9: 4.96 -> 7.09 W
    with pytest.raises(ValueError):
        installed_power(1.0, 0.0)


def test_network_rise_exceeds_local_authority(net, cfg):
    """With the neighbours free, the battery rises more than P/G (S2 Ch. 9 9.1.1)."""
    import math
    from c2o_thermnet.environment import ArrayModel, orbit_from_eosat1, orbit_loads, preset
    L = orbit_loads(net, orbit_from_eosat1(cfg, math.radians(-30.44)), preset("cold"), "tumble",
                    ArrayModel.from_eosat1(cfg))
    r = network_rise(net, L.mean, net.vector({"obc": 3, "structure": 3, "ttc": 1.5}), "battery", 8.0)
    assert r["rise_K"] > 26.67 and r["rise_all_K"]["panel_py"] > 0
