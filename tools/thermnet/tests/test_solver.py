"""Steady and transient solvers against closed forms (books/S2 Ch. 6, App. B)."""
import math

import numpy as np
import pytest

from c2o_thermnet import analytic
from c2o_thermnet.benchcases import radiative_cooling_network, slab_network_theta, two_node_network
from c2o_thermnet.network import Link, Network, NetworkError, SIGMA, Surface
from c2o_thermnet.solver import SolverError, integrate, steady


def plate(C=1000.0, epsA=0.1):
    return Network(["n"], np.array([C]), [], surfaces=[Surface("n", epsA, 0.0, 1.0, (0, 0, 1))])


def test_steady_closed_forms():
    net = plate()
    r = steady(net, np.array([30.0]))
    assert r.T[0] == pytest.approx(analytic.equilibrium_temperature(30.0, 0.1), abs=1e-9)
    assert r.iterations < 30
    # two nodes, one held: the held node needs exactly what the other radiates
    n2 = Network(["a", "b"], np.ones(2), [Link("a", "b", 0.5)],
                 surfaces=[Surface("b", 0.2, 0.0, 1.0, (0, 0, 1))])
    s = steady(n2, np.zeros(2), fixed={"a": 300.0})
    assert s.held_power["a"] == pytest.approx(0.2 * SIGMA * s.T[1] ** 4, rel=1e-9)
    assert s.held_power["a"] == pytest.approx(0.5 * (300.0 - s.T[1]), rel=1e-9)


def test_transients_against_closed_forms():
    ex = analytic.two_node(100, 300, 0.5, 350, 250, 200)[0]
    assert two_node_network(100, 300, 0.5, 350, 250, 200, "implicit", 0.05) == pytest.approx(ex, abs=0.006)
    assert two_node_network(100, 300, 0.5, 350, 250, 200, "explicit", 0.05) == pytest.approx(ex, abs=0.006)
    assert two_node_network(100, 300, 0.5, 350, 250, 200, "bdf", 1.0) == pytest.approx(ex, abs=1e-4)
    # first order: halving the step halves the implicit error
    e1 = abs(two_node_network(100, 300, 0.5, 350, 250, 200, "implicit", 1.0) - ex)
    e2 = abs(two_node_network(100, 300, 0.5, 350, 250, 200, "implicit", 0.5) - ex)
    assert e1 / e2 == pytest.approx(2.0, rel=0.05)
    rc = analytic.radiative_cooling_temperature(1000, 0.1, 350, 3600)
    assert radiative_cooling_network(1000, 0.1, 350, 3600, "bdf") == pytest.approx(rc, abs=1e-3)
    assert radiative_cooling_network(1000, 0.1, 350, 3600, "radau") == pytest.approx(rc, abs=1e-3)
    # exact radiative time, both directions
    t = analytic.radiative_time(1000, 0.1, 350, 300)
    assert analytic.radiative_cooling_temperature(1000, 0.1, 350, t) == pytest.approx(300, abs=1e-9)
    te = analytic.equilibrium_temperature(30, 0.1)
    t_c = analytic.radiative_time(1000, 0.1, 320, 300, 30)
    r = integrate(plate(), 320.0, t_c, t_c / 4000, q_ext=np.array([30.0]), method="bdf")
    assert r.T[-1, 0] == pytest.approx(300.0, abs=1e-3) and 300 > te


def test_explicit_substeps_follow_the_simulator_rule(net):
    from c2o_thermnet.solver import explicit_substeps
    # 0.4 x smallest tau (panel_mz ~80 s at 300 K) -> 32 s, capped at 20 s: a 7.87 s step needs 1 sub-step
    assert explicit_substeps(net, 5669.29 / 720) == 1
    assert explicit_substeps(net, 60.0) == 3


def test_slab_convergence_matches_book(book):
    js = book("ch06_slab_benchmark.json")
    for k in (1, 2, 4, 10):
        assert analytic.slab_node1_error(k) == pytest.approx(js["errors"][str(k)]["err_node1"], rel=1e-9)   # L1
    ks = [4, 5, 6, 8, 10, 16, 32]
    order = np.polyfit(np.log(ks), np.log([analytic.slab_node1_error(k) for k in ks]), 1)[0]
    assert order == pytest.approx(js["fitted_order"], abs=1e-6)                                         # L2
    fo = np.linspace(0.05, 1.5, 300)
    assert np.max(np.abs(analytic.slab_lumped(1, fo) - np.exp(-2 * fo))) < 1e-12                         # L4
    # the network solver (BDF) on the same slab agrees with the matrix exponential
    assert slab_network_theta(4, 0.5) == pytest.approx(float(analytic.slab_lumped(4, [0.5])[0]), abs=1e-6)


def test_eigen_stiffness_matches_book(net, book):
    js = book("ch06_stiffness.json")
    e = net.eigen(288.15)
    assert e["lambda_max"] == pytest.approx(js["eigen"]["lambda_max_per_s"], rel=1e-9)      # S3
    assert e["slowest_tau_s"] == pytest.approx(js["eigen"]["slowest_time_constant_s"], rel=1e-9)  # S5
    assert e["stiffness_ratio"] == pytest.approx(js["eigen"]["stiffness_ratio"], rel=1e-9)  # S7
    assert e["all_real"]
    tau = net.time_constants(288.15)
    assert min(tau, key=tau.get) == "panel_mz" and tau["panel_mz"] == pytest.approx(js["tau_min_s"], rel=1e-9)  # S1
    assert tau["prop"] == pytest.approx(js["tau_max_s"], rel=1e-9)


def test_solver_errors():
    with pytest.raises(ValueError):
        integrate(plate(), 300.0, 10, 1, method="euler")
    from c2o_thermnet.network import Heater
    n = plate()
    with pytest.raises(SolverError):
        integrate(n, 300.0, 10, 1, method="bdf", heaters={"h": Heater("h", "n", 1.0, 280.0, 285.0)})
    with pytest.raises(NetworkError):
        Network(["a"], np.array([0.0]), [])
    with pytest.raises(NetworkError):
        Heater("h", "n", 1.0, 290.0, 280.0)
