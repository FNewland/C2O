"""Magnetometer calibration and control design."""
import math

import numpy as np
import pytest

import gnc_lab_testutil  # noqa: F401
from gnc_lab_testutil import I_CFG
from c2o_gnc_lab import control as C
from c2o_gnc_lab import dynamics as Dy
from c2o_gnc_lab import magcal as MG
from c2o_gnc_lab import montecarlo as MC
from c2o_gnc_lab import quat as Q

DEG = Q.DEG


def _tumble_field(n=600):
    orb = Dy.CircularOrbit(513e3, math.radians(97.39))
    env = Dy.Environment(orb)
    B, Bn = [], []
    for t in np.arange(0, 6000, 6000 / n):
        r, _ = orb.state(t)
        b = env.b_eci(t, r)
        B.append(Q.dcm(Q.from_axis_angle([0.6, -0.5, 0.62], DEG * t)) @ b)
        Bn.append(np.linalg.norm(b))
    return np.array(B), np.array(Bn)


def test_magcal_recovers_bias_and_scale():
    B, Bn = _tumble_field()
    bias, scale = np.array([300e-9, -200e-9, 150e-9]), np.array([0.01, -0.02, 0.005])
    noise_free = MG.calibrate(MG.simulate(B, bias, 1e-15, 1, scale), Bn, 1e-12, scale=True)
    assert noise_free["bias"] == pytest.approx(bias, abs=1e-12)
    assert noise_free["scale"] == pytest.approx(scale, abs=1e-9)


def test_magcal_covariance_honest():
    """The formal sigmas equal the scatter of 40 seeded solutions (independent route)."""
    B, Bn = _tumble_field(400)
    bias, sig = np.array([300e-9, -200e-9, 150e-9]), 50e-9
    ref = MG.calibrate(MG.simulate(B, bias, sig, 1), Bn, sig)
    est = [MG.calibrate(MG.simulate(B, bias, sig, s), Bn, sig)["bias"] for s in MC.child_seeds(55, 40)]
    sd = np.std(est, axis=0, ddof=1)
    assert sd == pytest.approx(ref["sigma"], rel=0.3)
    assert 0.8 < ref["normalised_rms"] < 1.2


def test_loop_closed_form_against_integration():
    a = C.loop_axis("Y", 0.150, 0.040, 0.70)
    sim = C.closed_loop_step(0.150, 0.040, 0.70, theta0=1e-3, t_end=400, dt=0.01)
    assert sim["overshoot"] == pytest.approx(a.overshoot, rel=0.01)
    # 4/(zeta wn) is the envelope estimate of the 2 % time
    assert sim["settling_2pct_s"] == pytest.approx(a.settling_2pct_s, rel=0.05)
    assert a.omega_eff == pytest.approx(math.sqrt(2) * 0.040) and a.zeta_eff == pytest.approx(0.7 / math.sqrt(2))


def test_phase_margin_numeric():
    for wn, z in ((0.04, 0.7), (0.08, 0.75), (0.06, 0.9), (0.02, 0.7)):
        a = C.loop_axis("X", 0.180, wn, z, delay_s=0.75)
        L = (a.kd * 1j * a.crossover_rad_s + a.kp) / (0.180 * (1j * a.crossover_rad_s) ** 2)
        assert abs(L) == pytest.approx(1.0, rel=1e-12)
        pm = 180.0 + math.degrees(np.angle(L)) - math.degrees(a.crossover_rad_s * 0.75)
        assert pm == pytest.approx(a.phase_margin_delay_deg, abs=1e-9)
    gains = C.pd_gains(I_CFG, 0.04, 0.7)
    assert gains[0] == pytest.approx([5.76e-4, 4.80e-4, 1.92e-4]) and gains[1] == pytest.approx([1.008e-2, 8.4e-3, 3.36e-3])


def test_desat_planar_against_simulation():
    n = 1.1037e-3
    pl = C.desat_planar(0.002, 0.020, 0.005)
    assert pl["time_s"] == pytest.approx(1386.3, abs=0.1)
    series = C.desat_planar_simulate(0.002, 0.020, 2 * n, 6000.0)
    # mean decay rate: slope of ln|h| over several e-folds equals k/2 (eigenvalues of the
    # rotating-frame system -k/2 +- i sqrt(w^2 - k^2/4) for k < 2 w)
    t = np.arange(1, len(series) + 1) * 1.0
    slope = np.polyfit(t, np.log(series), 1)[0]
    assert -slope == pytest.approx(0.001, rel=0.03)
    # |h| oscillates about the mean decay, so the first crossing of 5 mN m s comes earlier
    # than ln(4)/(k/2) (1226 s against 1386 s; books/S4 3-D model 1163 s)
    assert C.time_to(series, 0.005) < pl["time_s"]
    assert C.desat_gain_optimum(n) == pytest.approx(4.41e-3, abs=1e-5)
    # the dipole law gives tau = -k h_perp
    h, B = np.array([0.01, 0.002, -0.004]), np.array([2e-5, -1e-5, 3e-5])
    m = C.desat_dipole(h, B, 0.002)
    hp = h - (h @ B) / (B @ B) * B
    assert np.cross(m, B) == pytest.approx(-0.002 * hp, rel=1e-12)


def test_bdot_closed_form_and_limits():
    cf = C.bdot_closed_form(I_CFG, 5e5, 1.6, 30e-6, 14 * DEG, 0.5 * DEG)
    assert cf["omega_sat_rad_s"] / DEG == pytest.approx(6.11, abs=0.005)
    assert (round(cf["t_sat_s"]), round(cf["tau_s"]), round(cf["t_lin_s"]), round(cf["t_total_s"])) == (775, 601, 1504, 2279)
    one_rod = C.bdot_closed_form(I_CFG, 5e5, 1.6, 30e-6, 14 * DEG, 0.5 * DEG, eta=1 / 3)
    assert one_rod["t_total_s"] == pytest.approx(2 * cf["t_total_s"], rel=1e-12)     # S4: 4558 s
    assert round(one_rod["t_total_s"]) == 4558
    assert C.bdot_gain_optimum(0.180, 39.0e-6, 2 * 1.1037e-3) == pytest.approx(5.22e5, rel=0.002)
    m = C.bdot_dipole([1e-6, -4e-6, 2e-6], 5e5, 1.6)
    assert np.abs(m).max() == pytest.approx(1.6) and m / np.linalg.norm(m) == pytest.approx(
        -np.array([1, -4, 2]) / math.sqrt(21))
