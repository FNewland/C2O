"""Orbit determination: dynamics, STM, batch, EKF, manoeuvre plan, NIST solver benchmark."""
import math

import numpy as np
import pytest

import gnc_lab_testutil  # noqa: F401
from c2o_gnc_lab import benchfns as BF
from c2o_gnc_lab import manoeuvre as MN
from c2o_gnc_lab import mekf as M
from c2o_gnc_lab import montecarlo as MC
from c2o_gnc_lab import od as OD

X0 = OD.circular_state(513e3, math.radians(97.39), math.radians(120), 0.3)


def test_zonal_acceleration_is_potential_gradient():
    rng = np.random.default_rng(3)
    for _ in range(20):
        r = rng.normal(size=3)
        r = r / np.linalg.norm(r) * (OD.R_E + rng.uniform(300e3, 1500e3))
        for n in (2, 3, 4):
            a = OD.accel(r, n) - OD.accel(r, 0)
            g = np.array([(OD.zonal_potential(r + d, n) - OD.zonal_potential(r - d, n)) / 2 for d in np.eye(3)])
            assert np.abs(a - g).max() < 1e-10


def test_stm_against_finite_difference():
    _, phi = OD.propagate(X0, [3600.0], 4, stm=True)
    eps = np.array([1.0, 1.0, 1.0, 1e-3, 1e-3, 1e-3])
    fd = np.zeros((6, 6))
    for j in range(6):
        d = np.zeros(6)
        d[j] = eps[j]
        fd[:, j] = (OD.propagate(X0 + d, [3600.0], 4)[0] - OD.propagate(X0 - d, [3600.0], 4)[0]) / (2 * eps[j])
    assert phi[0] == pytest.approx(fd, rel=1e-5, abs=1e-6)


def test_two_body_invariants():
    xs = OD.propagate(X0, np.linspace(0, 10 * 5670, 11), 0)
    E = [0.5 * x[3:] @ x[3:] - OD.MU / np.linalg.norm(x[:3]) for x in xs]
    h = [np.cross(x[:3], x[3:]) for x in xs]
    assert np.ptp(E) / abs(E[0]) < 1e-10
    assert np.abs(np.array(h) - h[0]).max() / np.linalg.norm(h[0]) < 1e-10


def _gnss_case(n_hours=3.0, step=60.0, sigma=6.0, seed=1):
    t = np.arange(0.0, n_hours * 3600 + 1, step)
    truth = dict(zip(t.tolist(), OD.propagate(X0, t, 2)))
    meas = OD.simulate_measurements(lambda x: truth[x], t.tolist(), "gnss_pos", sigma, seed)
    return t, truth, meas


def test_batch_consistency():
    t, truth, meas = _gnss_case()
    guess = X0 + np.array([150.0, -100, 80, 0.1, -0.1, 0.05])
    b = OD.batch(meas, guess, 2)
    assert b.iterations <= 6 and 0.9 < b.normalised_rms < 1.1
    P = OD.covariance_analysis(meas, X0, 2)
    assert P == pytest.approx(b.P0, rel=1e-4, abs=1e-12)
    vals = []
    for s in MC.child_seeds(77, 20):
        m2 = OD.simulate_measurements(lambda x: truth[x], t.tolist(), "gnss_pos", 6.0, s)
        vals.append(OD.nees(OD.batch(m2, guess, 2).x0 - X0, P))
    lo, hi = M.chi2_band(6, 20)
    assert lo <= np.mean(vals) <= hi


def test_ekf_against_batch():
    guess = X0 + np.array([150.0, -100, 80, 0.1, -0.1, 0.05])
    nis = []
    for seed in (1, 2, 3, 4, 5):
        t, truth, meas = _gnss_case(2.0, 60.0, seed=seed)
        e = OD.ekf(meas, guess, np.diag([300.0 ** 2] * 3 + [0.3 ** 2] * 3), 1e-7, 2)
        nis.extend(e.nis[10:].tolist())
    lo, hi = M.chi2_band(3, len(nis))
    assert lo <= float(np.mean(nis)) <= hi          # NIS expectation = measurement dimension
    b = OD.batch(meas, guess, 2)
    xb, Pb = OD.map_covariance(b.P0, b.x0, float(e.times[-1]), 2)
    d = e.states[-1] - xb
    assert np.all(np.abs(d[:3]) < 3 * np.sqrt(np.diag(e.covariances[-1])[:3] + np.diag(Pb)[:3]))
    err = e.states[-1] - truth[float(e.times[-1])]
    assert np.linalg.norm(err[:3]) < 3 * math.sqrt(np.trace(e.covariances[-1][:3, :3]))


def test_range_only_observability():
    st = [OD.Station("Svalbard", math.radians(78.23), math.radians(15.41), 500.0, math.radians(5)),
          OD.Station("Troll", math.radians(-72.01), math.radians(2.53), 1270.0, math.radians(5))]
    t = np.arange(0.0, 8 * 3600 + 1, 20.0)
    truth = dict(zip(t.tolist(), OD.propagate(X0, t, 2)))
    meas = OD.simulate_measurements(lambda x: truth[x], t.tolist(), "range", 2.0, 5, st)
    assert len(meas) > 100
    b = OD.batch(meas, X0 + np.array([300.0, -200, 100, 0.2, 0.1, -0.1]), 2)
    assert np.linalg.norm(b.x0[:3] - X0[:3]) < 4 * math.sqrt(np.trace(b.P0[:3, :3]))


def test_manoeuvre_plan():
    a = OD.R_E + 513e3
    for da in (100.0, 1000.0, 5000.0):
        dv = MN.dv_for_da(a, da)
        h1, h2 = MN.hohmann_dv(a, a + da)
        assert dv == pytest.approx(h1 + h2, rel=1e-3)
        assert MN.da_for_dv(a, dv) == pytest.approx(da, rel=1e-12)
    assert MN.da_for_dv(6871928.9, 0.85) == pytest.approx(1533.9, abs=0.05)    # books/S5 F1
    P = np.diag([1.0] * 3 + [1e-6] * 3)
    plan = MN.plan_sma_correction(X0, P, OD.mean_semi_major_axis(X0) + 1000.0)
    assert plan["delta_a_m"] == pytest.approx(1000.0, abs=1e-6)
    assert sum(b["delta_v_m_s"] for b in plan["burns"]) == pytest.approx(plan["delta_v_total_m_s"])
    assert plan["burns"][1]["epoch_offset_s"] - plan["burns"][0]["epoch_offset_s"] == pytest.approx(plan["period_s"] / 2)
    arcs = MN.plan_sma_correction(X0, P, OD.mean_semi_major_axis(X0) + 1000.0, max_burn_dv=0.078)
    assert len(arcs["burns"]) % 2 == 0 and all(b["delta_v_m_s"] <= 0.078 for b in arcs["burns"])
    assert sum(b["delta_v_m_s"] for b in arcs["burns"]) == pytest.approx(plan["delta_v_total_m_s"])
    doc = MN.handoff_document(plan)
    assert doc["schema"] == "c2o.gnc_lab.manoeuvre_handoff/1" and doc["consumer"].startswith("dvbud")


def test_mean_sma_of_eosat1_tle(repo):
    """books/S5 P8.3: orbit-averaged osculating a of the orbit.yaml TLE orbit 6868.94 km
    (Brouwer 6868.88 km); orbit.yaml quotes 6868.9 km."""
    pytest.importorskip("sgp4")
    from c2o_core import eosat1, orbit as corb
    ob = eosat1.load().orbit
    r, v = corb.propagate_sgp4(ob.tle1, ob.tle2, [ob.epoch])
    a = OD.mean_semi_major_axis(np.concatenate([r[0], v[0]]), 4)
    assert a / 1e3 == pytest.approx(6868.9, abs=0.5)


def test_nist_misra1a_both_starts():
    for start in (1, 2):
        assert BF.misra1a(start, "b1") == pytest.approx(2.3894212918e2, rel=1e-8)
        assert BF.misra1a(start, "b2") == pytest.approx(5.5015643181e-4, rel=1e-8)
    assert BF.misra1a(1, "sd_b1") == pytest.approx(2.7070075241, rel=1e-7)
    assert BF.misra1a(1, "residual_sd") == pytest.approx(1.0187876330e-1, rel=1e-8)
