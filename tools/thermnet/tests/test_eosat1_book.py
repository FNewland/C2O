"""EOSAT-1: the tool reproduces the numbers books/S2's own scripts compute (read from their JSON
outputs, never by importing simulator code), and the example cases pass."""
import json
import math
from pathlib import Path

import numpy as np
import pytest

from thermnet_paths import EXAMPLES
from c2o_thermnet.cases import run_case, text
from c2o_thermnet.environment import ArrayModel, orbit_from_eosat1, orbit_loads, preset
from c2o_thermnet.solver import integrate, periodic, steady

WE63 = {"nominal_nocooler": ({"obc": 3, "structure": 3, "ttc": 5.75, "aocs": 9, "payload": 2.4}, "nominal"),
        "hot": ({"obc": 3, "structure": 18, "ttc": 5.75, "aocs": 9, "payload": 5.5}, "hot")}


@pytest.fixture(scope="module")
def we63(net, cfg):
    out = {}
    for case, (P, env) in WE63.items():
        L = orbit_loads(net, orbit_from_eosat1(cfg, math.radians(-30.44), 720), preset(env),
                        array=ArrayModel.from_eosat1(cfg))
        out[case] = (L, periodic(net, L, net.vector(P)))
    return out


def test_we63_reproduces_book_json(we63, book):
    js = book("ch06_network.json")
    for case, (L, r) in we63.items():
        b = js[case]
        st = r.stats_c()
        worst = max(abs(st[n][k] - b["nodes"][n][k]) for n in st for k in ("mean", "min", "max"))
        assert worst < 1e-6, case                                  # every node, mean/min/max
        assert r.orbits == b["orbits_to_converge"]                 # R1: 9 / 10
        assert r.duty == pytest.approx(b["heater_duty"], abs=1e-12)
        assert L.mean.sum() == pytest.approx(b["q_abs_orbit_avg_W"], rel=1e-12)
        assert L.q_el.mean(0).sum() == pytest.approx(b["q_el_orbit_avg_W"], rel=1e-12)


def test_we63_energy_closure_and_radau(we63, net, book):
    L, r = we63["nominal_nocooler"]
    assert abs(r.energy_closure_J) < 1e-6 and r.throughput_J == pytest.approx(1.678e6, rel=1e-3)   # R2
    # R3: Newton steady state in a handful of iterations
    P = r.P.copy()
    P[net.idx["battery"]] += 8.0 * r.duty["battery"]
    s = steady(net, L.mean, P)
    assert s.iterations <= 8
    ss = book("ch06_network.json")["nominal_nocooler"]["steady_orbit_avg_C"]
    assert max(abs(s.as_c()[n] - ss[n]) for n in ss) < 1e-6
    # R4: Radau (second integrator) against implicit Euler over one orbit, no heaters
    Pv = net.vector(WE63["nominal_nocooler"][0])
    r0 = periodic(net, L, Pv, heaters={})
    N = L.q_abs.shape[0]
    dt = L.orbit.period / N
    q = lambda t: L.q_abs[int(t / dt) % N]   # noqa: E731  zero-order hold, as the book
    rad = integrate(net, r0.T[-1], L.orbit.period - dt, dt, q_ext=q, P=Pv, method="radau", heaters={},
                    rtol=1e-8, atol=1e-6)
    d = np.abs(rad.T - np.vstack([r0.T[-1], r0.T[:-1]]))
    assert d.max() == pytest.approx(book("ch06_network.json")["radau_check_nominal_noheater"]["max_abs_diff_K"], abs=0.02)


def test_baseline_h3_h4(net, cfg, book):
    js = book("00_baseline_check.json")
    a = ArrayModel.from_eosat1(cfg)
    for beta in (-31.2, -20.8):
        L = orbit_loads(net, orbit_from_eosat1(cfg, math.radians(beta), 3600), preset("nominal"), array=a, wings=False)
        h3 = js["H3_face_flux_nominal"][f"beta{beta:g}"]
        m = L.per_node_mean(net)
        assert sum(m.values()) == pytest.approx(h3["total_net_abs_W"], abs=1e-9)
        for face in ("panel_px", "panel_mx", "panel_py", "panel_my", "panel_pz", "panel_mz"):
            assert m[face] == pytest.approx(h3[face]["net_abs"], abs=1e-9)
        assert L.lit.mean() == pytest.approx(h3["sunlit_fraction"], abs=1e-12)
    wings = ["wing_py", "wing_my"]
    body = net.lump({"body": [n for n in net.names if n not in wings]}, drop=wings)
    h4 = js["H4_single_node"]
    assert body.C[0] == pytest.approx(h4["C_body_J_per_K"]) and body.emit[0] == pytest.approx(h4["epsA_body_m2"])
    for case, env, P in (("hot", "hot", 41.6), ("nominal", "nominal", 23.7), ("cold", "cold", 7.7)):
        L = orbit_loads(body, orbit_from_eosat1(cfg, math.radians(h4[case]["beta_deg"]), 3600), preset(env), array=a)
        assert L.mean[0] == pytest.approx(h4[case]["Q_env_avg_W"], abs=1e-9)
        T = steady(body, L.mean, np.array([P])).T[0] - 273.15
        assert T == pytest.approx(h4[case]["T_eq_orbit_avg_C"], abs=1e-9)
        r = periodic(body, L, np.array([P]), method="explicit", heaters={}, tol=1e-6).stats_c()["body"]
        # the book integrates 8 orbits from T_eq; the tool iterates to 1e-6 K: within 0.01 K
        assert r["mean"] == pytest.approx(h4[case]["T_transient_mean_C"], abs=0.01)
        assert r["min"] == pytest.approx(h4[case]["T_transient_min_C"], abs=0.01)
        assert r["max"] == pytest.approx(h4[case]["T_transient_max_C"], abs=0.01)


def test_we73_battery_blanket_variants(net, cfg, book):
    """WE7.3: the configured network, + the BPX radiative coupling, + a blanket (80 orbits, last orbit)."""
    from c2o_thermnet.network import Link, Network
    js = book("ch07_mli.json")["WE7_3"]
    L = orbit_loads(net, orbit_from_eosat1(cfg, math.radians(-30.44), 720), preset("cold"), "tumble",
                    ArrayModel.from_eosat1(cfg))
    P = net.vector({"obc": 3.0, "structure": 3.0, "ttc": 1.5})
    for tag, ea in (("configured", 0.0), ("with_radiation", js["epsA_m2"]), ("blanketed", js["epsA_blanket_m2"])):
        n2 = net if ea == 0 else Network(net.names, net.C, net.conductors, net.radiative + [Link("battery", "structure", ea)],
                                         net.surfaces, net.heaters)
        r = periodic(n2, L, P)
        v = js["variants"][tag]
        assert r.duty["battery"] == pytest.approx(v["duty_battery"], abs=1e-9), tag
        assert r.stats_c()["battery"]["mean"] == pytest.approx(v["battery"]["mean"], abs=1e-6), tag


def test_against_recorded_engine_run(we63, book, repo):
    """The simulator engine's recorded run (docs/plan_2026-11/obc_thermal/network_summary.json, produced by
    running sim/ as a separate program) against the tool: the residuals books/S2 R6/R7 explains (load
    allocation, array curtailment, battery heat), node by node."""
    summ = json.loads((repo / "docs/plan_2026-11/obc_thermal/network_summary.json").read_text(encoding="utf-8"))
    js = book("ch06_network.json")
    for case in ("nominal_nocooler", "hot"):
        st = we63[case][1].stats_c()
        for n, d_book in js[case]["diff_mean_vs_engine_K"].items():
            d = st[n]["mean"] - summ[case][n]["mean"]
            assert d == pytest.approx(d_book, abs=1e-6), (case, n)
        body = [n for n in js[case]["diff_mean_vs_engine_K"] if n not in ("battery", "aocs", "wing_py")]
        assert max(abs(st[n]["mean"] - summ[case][n]["mean"]) for n in body) < 1.0
    # solver against solver with identical inputs is books/S2 R5 (0.26 K worst, wings): the tool equals the
    # book's solver to 1e-6 K (test_we63_reproduces_book_json), so it inherits that 0.5 K agreement.
    assert js["nominal_nocooler"]["worst_diff_vs_sim_solver_K"] < 0.5


@pytest.mark.parametrize("path", sorted(EXAMPLES.glob("*.yaml")), ids=lambda p: p.stem)
def test_examples_pass(path, repo):
    r = run_case(path)
    bad = [f"{text(c.name)}: {text(c.detail)}" for c in r.checks if not c.passed]
    assert r.passed, bad
    assert any("reproduces" in text(c.name) for c in r.checks)
